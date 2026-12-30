"""Branch action — enter, update or merge a slice's branch (slices 196 D4-D6, 204 D6).

A thin wrapper: the git logic lives in ``pipeline/branch_ops.py`` and
``pipeline/branch_update.py``, which the hidden
``sq _branch`` command calls too, so SDK and prompt-only runs do the same thing.
"""

from __future__ import annotations

import asyncio
import logging
from collections.abc import Callable, Mapping
from functools import partial

from squadron.pipeline.actions import ActionType, register_action
from squadron.pipeline.branch_ops import (
    BRANCH_OUTPUT,
    FAILURE_OUTPUT,
    MERGED_OUTPUT,
    TARGET_OUTPUT,
    BranchFailure,
    MergeFailedError,
    MergeOutcome,
    dirty_paths,
    enter_slice_branch,
    merge_slice_branch,
)
from squadron.pipeline.branch_update import update_slice_branch
from squadron.pipeline.commit_plan import SLICE_PARAM
from squadron.pipeline.git_ops import (
    ConfigReader,
    NoDesignFileError,
    SliceNotInPlanError,
    parse_slice_index,
)
from squadron.pipeline.loop_config import LoopCondition
from squadron.pipeline.merge_gate import GATE_PROBLEMS_OUTPUT
from squadron.pipeline.models import SKIPPED_KEY, ActionContext, ActionResult, ValidationError
from squadron.pipeline.steps.branch import (
    ACCEPT_PARAM,
    OP_PARAM,
    WHEN_PARAM,
    BranchOp,
    parse_accept,
    parse_when,
)
from squadron.pipeline.writer_trailer import writer_models

_logger = logging.getLogger(__name__)


class BranchAction:
    """Pipeline action that moves the checkout onto or off a slice's branch."""

    @property
    def action_type(self) -> str:
        return ActionType.BRANCH

    def validate(self, config: dict[str, object]) -> list[ValidationError]:
        """The step type validates ``op``; nothing more is checkable before run time."""
        return []

    def preflight(self, params: Mapping[str, object], cwd: str, cf_client: ConfigReader) -> None:
        """Refuse a fresh run whose enter would meet a dirty tree, before any step spends (#256).

        Raises:
            ValueError: this is an enabled enter and the working tree is not clean.
        """
        if params.get(OP_PARAM) != BranchOp.ENTER or not parse_when(params.get(WHEN_PARAM)):
            return
        if paths := dirty_paths(cwd):
            raise ValueError(
                f"working tree not clean: {paths}. This pipeline enters a slice branch; "
                "commit or remove them, then rerun."
            )

    async def execute(self, context: ActionContext) -> ActionResult:
        try:
            op = BranchOp(str(context.params.get(OP_PARAM)))
            slice_index = parse_slice_index(context.params.get(SLICE_PARAM))
            enabled = parse_when(context.params.get(WHEN_PARAM))
            # An op that is switched off needs no other parameter.
            run_op = _operation(op, slice_index, context) if enabled else None
        except ValueError as exc:
            return self._failure(str(exc))
        if run_op is None:
            _logger.info("branch %s for slice %d skipped: when is false", op, slice_index)
            return ActionResult(success=True, action_type=self.action_type, outputs={SKIPPED_KEY: True})

        try:
            # git and cf run as subprocesses; keep them off the event loop.
            outputs = await asyncio.to_thread(run_op)
        except MergeFailedError as exc:
            failed = self._failure(str(exc), exc.failure)
            if exc.failure is BranchFailure.GATE:
                failed.outputs[GATE_PROBLEMS_OUTPUT] = [p.kind.value for p in exc.problems]
            return failed
        except (NoDesignFileError, SliceNotInPlanError) as exc:
            # This item failed, but the next one may succeed. Environment faults raise
            # past here and end the run.
            return self._failure(str(exc))
        return ActionResult(success=True, action_type=self.action_type, outputs=outputs)

    def _failure(self, error: str, failure: BranchFailure = BranchFailure.OTHER) -> ActionResult:
        """An item failure, classified so the flag kind is set without reading ``error``."""
        return ActionResult(
            success=False,
            action_type=self.action_type,
            outputs={FAILURE_OUTPUT: failure},
            error=error,
            # Unfinished work waits on a person; it is not broken (D6).
            awaits_human=failure is BranchFailure.UNFINISHED_TASKS,
        )


def _operation(
    op: BranchOp, slice_index: int, context: ActionContext
) -> Callable[[], dict[str, object]]:
    """The git work of ``op``, ready to run in a thread; it returns the action's outputs.

    Raises ValueError for a merge without a usable ``accept``.
    """
    match op:
        case BranchOp.ENTER:
            return partial(_enter, slice_index, context)
        case BranchOp.UPDATE:
            return partial(_update, slice_index, context)
        case BranchOp.MERGE:
            accept = parse_accept(context.params.get(ACCEPT_PARAM))
            return partial(_merge, slice_index, accept, context)


def _enter(slice_index: int, context: ActionContext) -> dict[str, object]:
    entered = enter_slice_branch(slice_index, context.cwd, context.cf_client)
    return {
        BRANCH_OUTPUT: entered.branch,
        TARGET_OUTPUT: entered.target,
        "created": entered.created,
    }


def _update(slice_index: int, context: ActionContext) -> dict[str, object]:
    writers = writer_models(context.prior_outputs)
    updated = update_slice_branch(slice_index, context.cwd, context.cf_client, writers)
    outputs: dict[str, object] = {BRANCH_OUTPUT: updated.branch, TARGET_OUTPUT: updated.target}
    if updated.already_merged:
        outputs[MERGED_OUTPUT] = MergeOutcome.ALREADY
    return outputs


def _merge(slice_index: int, accept: LoopCondition, context: ActionContext) -> dict[str, object]:
    result = merge_slice_branch(slice_index, context.cwd, context.cf_client, accept=accept)
    return {
        BRANCH_OUTPUT: result.branch,
        TARGET_OUTPUT: result.target,
        MERGED_OUTPUT: result.outcome,
    }


register_action(ActionType.BRANCH, BranchAction())
