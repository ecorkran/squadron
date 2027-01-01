"""Why a run paused or failed, read from its recorded state (slice 481).

Needs no pipeline definition. The outcome document, the ways to continue a run and the
benchmark all ask these questions, so the answers live in one place.
"""

from __future__ import annotations

from collections.abc import Mapping
from enum import StrEnum

from squadron.pipeline.executor import ExecutionStatus
from squadron.pipeline.failure_kind import AWAITS_ANSWER_KINDS, FAILURE_KIND_KEY, FailureKind
from squadron.pipeline.state import CheckpointState, RunState, StepState


class CheckpointKind(StrEnum):
    """Why a run paused; each routes differently for a caller."""

    LOOP_EXHAUSTED = "loop_exhausted"  # a loop ran out of rounds (on_exhaust: checkpoint)
    INTERACTIVE_CHECKPOINT = "interactive_checkpoint"  # a checkpoint: prompt took exit
    AWAITS_HUMAN = "awaits_human"  # an action handed off to a person (e.g. a BLOCKED task)
    USAGE_LIMIT = "usage_limit"  # the account's usage limit is used up; resume after resets_at
    AGENT_QUESTION = "agent_question"  # the agent stopped to wait; resume with --instructions
    # A review says the document contradicts a parent file; answer with --instructions.
    PARENT_CONFLICT = "parent_conflict"
    # A loop's latest review is no better than the one before; resuming rarely helps.
    NOT_CONVERGING = "not_converging"
    OTHER = "other"


def last_step(state: RunState, name: str | None, status: str) -> StepState | None:
    """The latest recorded step with *status*, of the step *name* when one is given."""
    for step in reversed(state.completed_steps):
        if step.status == status and (name is None or step.step_name == name):
            return step
    return None


def paused_step(state: RunState) -> StepState | None:
    """The step a paused run stopped at; ``None`` when the state is not paused."""
    if state.status != ExecutionStatus.PAUSED.value:
        return None
    recorded = state.checkpoint
    return last_step(state, recorded.step if recorded else None, ExecutionStatus.PAUSED.value)


def checkpoint_kind(state: RunState) -> CheckpointKind | None:
    """Why *state* paused; ``None`` when it is not paused. Needs no pipeline loader."""
    step = paused_step(state)
    return _checkpoint_kind(step, state.checkpoint) if step is not None else None


def unfinished_pause(state: RunState, step_name: str) -> StepState | None:
    """The pause of *step_name* that the run has not finished since, whatever its status.

    An answer is not saved, so a resume that died before the step was recorded again
    still owes it (481 D2). ``None`` when the step's latest record is not a pause.
    """
    latest = next((s for s in reversed(state.completed_steps) if s.step_name == step_name), None)
    if latest is None or latest.status != ExecutionStatus.PAUSED.value:
        return None
    return latest


def recorded_pause_of(state: RunState, step_name: str) -> CheckpointState | None:
    """The run's saved checkpoint, if it is *step_name*'s: a resume keeps the last one."""
    recorded = state.checkpoint
    return recorded if recorded is not None and recorded.step == step_name else None


def unfinished_pause_kind(state: RunState, step_name: str) -> CheckpointKind | None:
    """Why *step_name* paused, while that pause is still its latest record; else ``None``."""
    step = unfinished_pause(state, step_name)
    return _checkpoint_kind(step, recorded_pause_of(state, step_name)) if step is not None else None


def _checkpoint_kind(step: StepState, recorded: CheckpointState | None) -> CheckpointKind:
    actions = step.action_results
    kinds = {action_metadata(a).get(FAILURE_KIND_KEY) for a in actions}
    if FailureKind.USAGE_LIMIT.value in kinds:
        return CheckpointKind.USAGE_LIMIT
    if kinds & AWAITS_ANSWER_KINDS:
        return CheckpointKind.AGENT_QUESTION
    if any(a.get("awaits_human") is True for a in actions):
        return CheckpointKind.AWAITS_HUMAN
    if any(action_outputs(a).get("checkpoint") == "paused" for a in actions):
        return CheckpointKind.INTERACTIVE_CHECKPOINT
    # Ahead of exhaustion: a conflict at the last round asks the Project Manager first.
    if recorded is not None and recorded.parent_conflict:
        return CheckpointKind.PARENT_CONFLICT
    if recorded is not None and recorded.not_converging:
        return CheckpointKind.NOT_CONVERGING
    if step.exhausted:
        return CheckpointKind.LOOP_EXHAUSTED
    return CheckpointKind.OTHER


def failed_action(step: StepState) -> dict[str, object] | None:
    """The step's last action that did not succeed; ``None`` when none failed."""
    return next((a for a in reversed(step.action_results) if a.get("success") is False), None)


def failure_kind_of(state: RunState) -> str | None:
    """What kind of failure ended *state*; ``None`` for a failure without a kind.

    A git fault that halted the run comes ahead of any failed step it recorded.
    """
    if state.halt_message is not None:
        return FailureKind.GIT_ENVIRONMENT.value
    step = last_step(state, None, ExecutionStatus.FAILED.value)
    failed = failed_action(step) if step is not None else None
    kind = action_metadata(failed).get(FAILURE_KIND_KEY) if failed is not None else None
    return kind if isinstance(kind, str) else None


def action_metadata(action: dict[str, object]) -> dict[str, object]:
    metadata = action.get("metadata")
    return metadata if isinstance(metadata, dict) else {}  # type: ignore[return-value]


def action_outputs(action: Mapping[str, object]) -> dict[str, object]:
    outputs = action.get("outputs")
    return outputs if isinstance(outputs, dict) else {}  # type: ignore[return-value]
