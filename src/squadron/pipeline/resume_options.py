"""The ways to continue a run (slice 481 D1, D2).

One table says what each kind of pause offers. ``sq runs wait --json``, ``sq runs list
--json`` and the end of ``sq run`` all read it, so they cannot disagree.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass
from enum import StrEnum

from squadron.pipeline.actions import ActionType
from squadron.pipeline.batch_report import ItemDecision
from squadron.pipeline.executor import ExecutionStatus
from squadron.pipeline.failure_kind import FailureKind
from squadron.pipeline.pause_kind import (
    CheckpointKind,
    checkpoint_kind,
    failure_kind_of,
    paused_step,
    recorded_pause_of,
    unfinished_pause,
    unfinished_pause_kind,
)
from squadron.pipeline.resume_command import resume_command
from squadron.pipeline.run_resume import ResumeKind, ResumePoint
from squadron.pipeline.state import CheckpointState, RunState, StepState
from squadron.pipeline.steps import StepTypeName

_INSTRUCTIONS = "--instructions"
_DECISION = "--decision"
_FLAGGED = "--flagged"
#: Stands for the caller's own text in the command of an ``answer``.
ANSWER_PLACEHOLDER = "<answer>"


class ResumeAction(StrEnum):
    """What an option does; callers match on this."""

    RESUME = "resume"
    ANSWER = "answer"
    ACCEPT = "accept"
    RETRY_FLAGGED = "retry_flagged"


@dataclass(frozen=True)
class ResumeOption:
    """One way to continue a run. ``command`` never holds text from the run."""

    action: ResumeAction
    argument: str | None  # added to `sq run --resume <run-id>`; None for a plain resume
    value: str | None  # the argument's fixed value; None for an answer, which the caller writes
    needs_terminal: bool
    description: str
    command: str

    def document(self) -> dict[str, object]:
        return {**asdict(self), "action": self.action.value}


@dataclass(frozen=True)
class _Offer:
    """A row of the table: an option before it belongs to a run."""

    action: ResumeAction
    description: str
    needs_terminal: bool = False


#: What each action adds to the command, and the fixed value of that argument.
_ARGUMENTS: dict[ResumeAction, tuple[str | None, str | None]] = {
    ResumeAction.RESUME: (None, None),
    ResumeAction.ANSWER: (_INSTRUCTIONS, None),
    ResumeAction.ACCEPT: (_DECISION, ItemDecision.ACCEPT.value),
    ResumeAction.RETRY_FLAGGED: (_FLAGGED, None),
}

_RESUME, _ANSWER, _ACCEPT = ResumeAction.RESUME, ResumeAction.ANSWER, ResumeAction.ACCEPT
_PLAIN_RESUME = (_Offer(_RESUME, "Resume the run"),)
#: A paused merge loop: accepting its review never covers its failed checks.
_MERGE_LOOP = (
    _Offer(_RESUME, "Run the round again, once the cause is fixed"),
    _Offer(_ACCEPT, "Accept the review and run the round again; the checks must still pass"),
)
_COST_CAP = (_Offer(_RESUME, "Resume and spend up to the cost cap again"),)
_OPEN_ITEMS = (_Offer(ResumeAction.RETRY_FLAGGED, "Retry the flagged and unfinished items"),)

PAUSE_OFFERS: dict[CheckpointKind, tuple[_Offer, ...]] = {
    CheckpointKind.AGENT_QUESTION: (
        _Offer(_ANSWER, "Answer the agent"),
        _Offer(_RESUME, "Send the agent back without an answer"),
    ),
    CheckpointKind.PARENT_CONFLICT: (
        _Offer(_ANSWER, "Give a ruling and run the round"),
        _Offer(_RESUME, "Run the round without a ruling"),
        _Offer(_ACCEPT, "Accept the document as is"),
    ),
    CheckpointKind.NOT_CONVERGING: (
        _Offer(_RESUME, "Run one more round anyway"),
        _Offer(_ACCEPT, "Accept the document as is"),
    ),
    CheckpointKind.LOOP_EXHAUSTED: (
        _Offer(_RESUME, "Run the last round again"),
        _Offer(_ACCEPT, "Accept the last result and continue"),
    ),
    CheckpointKind.USAGE_LIMIT: (_Offer(_RESUME, "Resume after the limit resets"),),
    CheckpointKind.AWAITS_HUMAN: (_Offer(_RESUME, "Resume once the blocker is resolved"),),
    CheckpointKind.INTERACTIVE_CHECKPOINT: (
        _Offer(_RESUME, "Resume and answer the checkpoint at a terminal", needs_terminal=True),
    ),
    CheckpointKind.OTHER: _PLAIN_RESUME,
}


def resume_options(state: RunState, resume: ResumePoint | None) -> list[ResumeOption] | None:
    """The ways to continue *state* from *resume*, in the order the terminal prints them.

    ``None`` when there is no resume point. An empty list means the run is paused and
    should not be resumed.
    """
    if resume is None:
        return None
    return [_option(state.run_id, offer) for offer in _offers(state, resume)]


def _offers(state: RunState, resume: ResumePoint) -> tuple[_Offer, ...]:
    if resume.kind is ResumeKind.ITEMS:
        return _OPEN_ITEMS
    if state.status == ExecutionStatus.PAUSED.value:
        step, kind, recorded = paused_step(state), checkpoint_kind(state), state.checkpoint
    else:
        # Failed or orphaned: it still owes the answer to a pause its step never got past.
        step = unfinished_pause(state, resume.step_name)
        kind = unfinished_pause_kind(state, resume.step_name)
        recorded = recorded_pause_of(state, resume.step_name)
    if kind is None:
        return _COST_CAP if _hit_cost_cap(state) else _PLAIN_RESUME
    if kind is CheckpointKind.NOT_CONVERGING and _split_advised(recorded):
        return ()
    if kind is CheckpointKind.LOOP_EXHAUSTED and step is not None and _is_merge_loop(step):
        return _MERGE_LOOP
    # `sq run` refuses `--decision accept` for a step that is not a loop.
    is_loop = step is not None and step.step_type == StepTypeName.LOOP
    return tuple(o for o in PAUSE_OFFERS[kind] if is_loop or o.action is not _ACCEPT)


def _is_merge_loop(step: StepState) -> bool:
    """Whether *step*'s last round ran checks and a branch step, as only a merge loop does."""
    types = {action.get("action_type") for action in step.action_results}
    return {ActionType.CHECKS, ActionType.BRANCH} <= types


def _hit_cost_cap(state: RunState) -> bool:
    failed = state.status == ExecutionStatus.FAILED.value
    return failed and failure_kind_of(state) == FailureKind.COST_CAP.value


def _split_advised(recorded: CheckpointState | None) -> bool:
    stalled = recorded.not_converging_pause() if recorded is not None else None
    return stalled is not None and stalled.split_advised


def _option(run_id: str, offer: _Offer) -> ResumeOption:
    argument, value = _ARGUMENTS[offer.action]
    text = argument
    if offer.action is _ANSWER:
        text = f'{argument} "{ANSWER_PLACEHOLDER}"'
    elif value is not None:
        text = f"{argument} {value}"
    return ResumeOption(
        action=offer.action,
        argument=argument,
        value=value,
        needs_terminal=offer.needs_terminal,
        description=offer.description,
        command=resume_command(run_id, text),
    )
