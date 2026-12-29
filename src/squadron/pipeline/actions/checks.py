"""Checks action — run the project's configured commands before a merge (slice 204 D4).

A thin wrapper: ``pipeline/checks.py`` runs the commands and keeps the record. The hidden
``sq _checks`` command calls this action too, so both modes run and record the same thing.
"""

from __future__ import annotations

import asyncio
import logging
from collections.abc import Mapping
from dataclasses import dataclass

from squadron.config.keys import CHECKS_COMMANDS_KEY, CHECKS_TIMEOUT_KEY
from squadron.config.manager import get_positive_int_config, read_check_commands
from squadron.core.process_runner import SubprocessRunner
from squadron.pipeline.actions import ActionType, register_action
from squadron.pipeline.branch_ops import MERGED_OUTPUT
from squadron.pipeline.checks import (
    ChecksRecord,
    read_record,
    record_path,
    reusable,
    run_checks,
    write_record,
)
from squadron.pipeline.models import SKIPPED_KEY, ActionContext, ActionResult, ValidationError
from squadron.review.code_content import working_code_tree
from squadron.review.git_utils import DiffRangeUnresolvedError

_logger = logging.getLogger(__name__)

# The action's outputs: the record's own fields by name, and whether it was an earlier one.
STATUS_OUTPUT = "status"
TREE_OUTPUT = "tree"
COMMANDS_OUTPUT = "commands"
CREATED_FILES_OUTPUT = "created_files"
REUSED_OUTPUT = "reused"

NO_CHECKS_TEXT = f"no checks configured ({CHECKS_COMMANDS_KEY})"


@dataclass(frozen=True)
class _Outcome:
    record: ChecksRecord
    reused: bool
    error: str | None


class ChecksAction:
    """Pipeline action that proves the configured commands pass on the current code."""

    @property
    def action_type(self) -> str:
        return ActionType.CHECKS

    def validate(self, config: dict[str, object]) -> list[ValidationError]:
        """The action takes no params."""
        return []

    async def execute(self, context: ActionContext) -> ActionResult:
        if _already_merged(context.prior_outputs):
            _logger.info("checks skipped: the slice branch is already merged")
            return ActionResult(
                success=True,
                action_type=self.action_type,
                outputs={SKIPPED_KEY: "the slice branch is already merged"},
            )
        try:
            # git and the commands run as subprocesses; keep them off the event loop.
            outcome = await asyncio.to_thread(_check, context.cwd)
        except (ValueError, DiffRangeUnresolvedError, OSError) as exc:
            _logger.error("checks did not run: %s", exc)
            return ActionResult(
                success=False,
                action_type=self.action_type,
                outputs={},
                error=f"checks did not run: {exc}",
            )
        if outcome.error is not None:
            _logger.error("%s", outcome.error)
        return ActionResult(
            success=outcome.error is None,
            action_type=self.action_type,
            outputs=_outputs(outcome),
            error=outcome.error,
        )


def _already_merged(prior_outputs: Mapping[str, ActionResult]) -> bool:
    """Whether the last branch step found or made a merge: the checkout is on the target."""
    branch_steps = [r for r in prior_outputs.values() if r.action_type == ActionType.BRANCH]
    return bool(branch_steps) and MERGED_OUTPUT in branch_steps[-1].outputs


def _check(cwd: str) -> _Outcome:
    """Reuse the checkout's record when it still proves the code, else run the commands."""
    commands = read_check_commands(cwd)
    timeout_s = get_positive_int_config(CHECKS_TIMEOUT_KEY, cwd=cwd)
    if not commands:
        _logger.warning(NO_CHECKS_TEXT)
    record = read_record(cwd)
    if record is not None and reusable(record, commands, working_code_tree(cwd), cwd):
        _logger.info("checks: reusing the passing record of tree %s", record.tree)
        return _Outcome(record, reused=True, error=None)

    record, error = run_checks(commands, cwd, SubprocessRunner(), timeout_s=timeout_s)
    try:
        write_record(record, cwd)
    except OSError as exc:
        # The merge would find no record, or an older one.
        problem = f"the check record {_path_text(cwd)} cannot be written: {exc}"
        error = problem if error is None else f"{error}; {problem}"
    return _Outcome(record, reused=False, error=error)


def _path_text(cwd: str) -> str:
    try:
        return str(record_path(cwd))
    except OSError:
        return "(no git directory)"  # the write's own error already says why


def _outputs(outcome: _Outcome) -> dict[str, object]:
    record = outcome.record
    return {
        STATUS_OUTPUT: record.status.value,
        TREE_OUTPUT: record.tree,
        COMMANDS_OUTPUT: [result.model_dump(mode="json") for result in record.commands],
        CREATED_FILES_OUTPUT: list(record.created_files),
        REUSED_OUTPUT: outcome.reused,
    }


register_action(ActionType.CHECKS, ChecksAction())
