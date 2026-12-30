"""What a loop makes of its rounds' action results (slice 204 D6, D7).

The executor runs the rounds and asks these functions; they only read results and config.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from typing import cast

from squadron.pipeline.actions import ActionType
from squadron.pipeline.branch_ops import FAILURE_OUTPUT, MERGED_OUTPUT, BranchFailure
from squadron.pipeline.loop_config import LoopCondition, LoopConfig, last_with_verdict
from squadron.pipeline.models import ActionResult, StepConfig
from squadron.pipeline.steps import StepTypeName
from squadron.pipeline.steps.branch import OP_PARAM, WHEN_PARAM, BranchOp, parse_when
from squadron.pipeline.steps.utils import unpack_inner_steps

#: Why an action of the merge loop is skipped once ``branch_already_merged``.
ALREADY_MERGED = "the slice branch is already merged"


def loop_body(step: StepConfig) -> list[StepConfig]:
    """The steps a ``loop:`` step repeats."""
    steps = step.config.get("steps")
    return unpack_inner_steps(cast("list[dict[str, object]]", steps)) if isinstance(steps, list) else []


def is_merge_loop(step: StepConfig) -> bool:
    """Whether ``step`` is a loop that waits on ``action.success`` and merges a slice."""
    return (
        step.step_type == StepTypeName.LOOP
        and step.config.get("until") == LoopCondition.ACTION_SUCCESS
        and any(
            inner.step_type == StepTypeName.BRANCH and inner.config.get(OP_PARAM) == BranchOp.MERGE
            for inner in loop_body(step)
        )
    )


def loop_is_on(resolved_config: Mapping[str, object]) -> bool:
    """Whether a ``loop:`` step runs at all: its ``when``, on unless it says ``false``.

    Raises:
        ValueError: ``when`` is neither true nor false, such as an unresolved ``{param}``.
    """
    return parse_when(resolved_config.get(WHEN_PARAM))


def branch_already_merged(prior_outputs: Mapping[str, ActionResult]) -> bool:
    """Whether the last ``branch`` action found or made the merge: the checkout is on the target.

    ``prior_outputs`` is in execution order. Nothing is left for a check or a review to do.
    """
    branch = [r for r in prior_outputs.values() if r.action_type == ActionType.BRANCH]
    return bool(branch) and MERGED_OUTPUT in branch[-1].outputs


def first_failure(results: Sequence[ActionResult]) -> ActionResult | None:
    return next((result for result in results if not result.success), None)


def failed_dispatch_error(results: Sequence[ActionResult]) -> str | None:
    """The error of a dispatch action that failed, else ``None``."""
    failed = first_failure([r for r in results if r.action_type == ActionType.DISPATCH])
    return None if failed is None else _error_text(failed)


def round_ending_error(results: Sequence[ActionResult]) -> str | None:
    """Why a body step's *results* end the loop at once, naming the action; else ``None``.

    A failed dispatch changed nothing, so a later review must not satisfy ``until`` or
    ``accept_if`` (issue 200). A failed ``branch`` leaves the checkout where the next steps
    do not expect it. A merge the gate refused is the exception: the next round answers it.
    Any other failure is transient and the round goes on.
    """
    if (error := failed_dispatch_error(results)) is not None:
        return f"{ActionType.DISPATCH} failed: {error}"
    for result in results:
        if (
            result.action_type == ActionType.BRANCH
            and not result.success
            and result.outputs.get(FAILURE_OUTPUT) != BranchFailure.GATE
        ):
            return f"{ActionType.BRANCH} failed: {_error_text(result)}"
    return None


def exhaust_reason(loop_config: LoopConfig, results: Sequence[ActionResult]) -> str:
    """Why a loop ran out of rounds, from its last round's *results*."""
    if loop_config.until is LoopCondition.ACTION_SUCCESS:
        failed = first_failure(results)
        why = "no action ran" if failed is None else f"{failed.action_type}: {_error_text(failed)}"
        return f"loop exhausted: {why}"
    final = last_with_verdict(list(results))
    reason = f"loop exhausted at {final.verdict if final is not None else 'no verdict'}"
    if loop_config.accept_if is not None:
        reason += f" (accept: {loop_config.accept_if.value})"
    return reason


def accept_completes_loop(loop_config: LoopConfig) -> bool:
    """Whether ``--decision accept`` ends the loop without a round.

    It settles a review. A loop that waits on ``action.success`` still has its actions to
    do, so it runs the round it stopped at, on the accepted review.
    """
    return loop_config.until is not LoopCondition.ACTION_SUCCESS


def is_failed_checks(result: ActionResult | None) -> bool:
    return result is not None and result.action_type == ActionType.CHECKS and not result.success


def _error_text(failed: ActionResult) -> str:
    return failed.error or f"{failed.action_type} failed with no error text"
