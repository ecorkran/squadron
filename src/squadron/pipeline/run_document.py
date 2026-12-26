"""What ``sq runs wait --json`` and ``sq runs list --json`` say alike about a run (slice 481).

The pause a run stopped at, the ways to continue it, and which keys hold text from
outside. Both documents are built from here, so they cannot disagree about a run.
"""

from __future__ import annotations

from datetime import UTC, datetime

from squadron.pipeline.actions.review_outputs import ReviewOutputKey
from squadron.pipeline.background_review import BackgroundReview
from squadron.pipeline.convergence import NotConvergingPause
from squadron.pipeline.executor import ExecutionStatus, resolve_placeholders
from squadron.pipeline.failure_kind import (
    AGENT_QUESTION_KEY,
    AGENT_REPLY_KEY,
    USAGE_LIMIT_RESETS_AT_KEY,
)
from squadron.pipeline.models import PipelineDefinition
from squadron.pipeline.pause_kind import (
    CheckpointKind,
    action_metadata,
    action_outputs,
    checkpoint_kind,
    failed_action,
    paused_step,
    recorded_pause_of,
    unfinished_pause,
    unfinished_pause_kind,
)
from squadron.pipeline.resume_options import resume_options
from squadron.pipeline.run_resume import ResumePoint
from squadron.pipeline.state import CheckpointState, RunState, StepState
from squadron.pipeline.steps import StepTypeName
from squadron.review.parts import worst_verdict

#: The keys of a pause whose text can come from a model, a document or a provider (D4).
UNTRUSTED_PAUSE_TEXT = tuple(
    f"{pause}.{key}"
    for pause in ("checkpoint", "unfinished_pause")
    for key in ("reason", "message", "question", "reply")
)


def review_document(review: BackgroundReview) -> dict[str, object]:
    """The ``review`` object of a background review (484 D7); a run has ``None`` there."""
    return {
        "type": review.review_type.value,
        "target": review.target,
        "model": review.model,
        "post": None if review.post is None else review.post.value,
    }


def listed_review_document(review: BackgroundReview) -> dict[str, object]:
    """``review`` in a listing entry: with the worst verdict of its files (484 D8)."""
    verdicts = [saved.verdict.value for saved in review.reviews]
    return review_document(review) | {"verdict": worst_verdict(verdicts) if verdicts else None}


def resume_options_document(
    state: RunState, resume: ResumePoint | None
) -> list[dict[str, object]] | None:
    options = resume_options(state, resume)
    return None if options is None else [option.document() for option in options]


def usage_limit_resets_at(state: RunState) -> str | None:
    """When the usage limit behind a paused *state* resets (UTC ISO 8601), if it records one."""
    step = paused_step(state)
    return _usage_limit_resets_at(step) if step is not None else None


def checkpoint_document(
    state: RunState, definition: PipelineDefinition | None
) -> dict[str, object] | None:
    """The ``checkpoint`` object of a paused run; ``None`` for any other run.

    Without the run's *definition*, ``max_rounds`` is unknown.
    """
    if state.status != ExecutionStatus.PAUSED.value:
        return None
    kind = checkpoint_kind(state)
    return _pause_document(state, paused_step(state), state.checkpoint, kind, definition)


def unfinished_pause_document(
    state: RunState, resume: ResumePoint | None, definition: PipelineDefinition | None
) -> dict[str, object] | None:
    """The same object for a pause that a failed or orphaned run still answers for (D2)."""
    if state.status == ExecutionStatus.PAUSED.value or resume is None:
        return None
    step = unfinished_pause(state, resume.step_name)
    if step is None:
        return None
    recorded = recorded_pause_of(state, resume.step_name)
    kind = unfinished_pause_kind(state, resume.step_name)
    return _pause_document(state, step, recorded, kind, definition)


def _pause_document(
    state: RunState,
    step: StepState | None,
    recorded: CheckpointState | None,
    kind: CheckpointKind | None,
    definition: PipelineDefinition | None,
) -> dict[str, object]:
    """*step* is the step that paused and *recorded* what the run saved about it."""
    is_loop = step is not None and step.step_type == StepTypeName.LOOP
    # A parent-conflict pause records its own question, review and round: a pause
    # before a round has no action results to read them from (slice 438 D5).
    conflict = recorded if recorded is not None and recorded.parent_conflict else None
    # A not-converging pause records its review and round for the same reason (952 D5).
    stalled = recorded.not_converging_pause() if recorded is not None else None
    round_number = step.iteration if is_loop and step is not None else None
    review_path = _review_file(step) if step is not None else None
    question = _agent_question(step) if step is not None else None
    if conflict is not None:
        round_number = conflict.resume_round
        review_path = conflict.review_file
        question = conflict.question
    if stalled is not None:
        round_number = stalled.resume_round
        review_path = stalled.review_file
    return {
        "kind": kind.value if kind is not None else None,
        "step": step.step_name if step is not None else (recorded.step if recorded else None),
        "step_type": step.step_type if step is not None else None,
        "is_loop": is_loop if step is not None else None,
        "round": round_number,
        "max_rounds": _max_rounds(state, step.step_name, definition)
        if is_loop and step is not None and definition is not None
        else None,
        "verdict": recorded.verdict if recorded else None,
        "review_file": review_path,
        "reason": recorded.reason if recorded else None,
        "message": _failed_message(step) if step is not None else None,
        "paused_at": recorded.paused_at.isoformat() if recorded else None,
        "has_pause_command": recorded.has_pause_command if recorded else None,
        "resets_at": _usage_limit_resets_at(step) if step is not None else None,
        "question": question,
        "reply": _agent_metadata(step, AGENT_REPLY_KEY) if step is not None else None,
        "convergence": _convergence(stalled) if stalled is not None else None,
    }


def _failed_message(step: StepState) -> str | None:
    """The error of the step's last failed action, such as a ``BLOCKED:`` line (D4)."""
    failed = failed_action(step)
    message = failed.get("error") if failed is not None else None
    return message if isinstance(message, str) else None


def _convergence(pause: NotConvergingPause) -> dict[str, object]:
    """The ``checkpoint.convergence`` object of a not-converging pause (952 D5)."""
    return {
        "compared_reviews": [{"verdict": r.verdict, **r.counts} for r in pause.compared_reviews],
        "document": {"path": pause.document_path, "lines": pause.document_lines},
        "max_lines": pause.max_lines,
        "split_advised": pause.split_advised,
    }


def _usage_limit_resets_at(step: StepState) -> str | None:
    """When the usage limit that paused *step* resets, as UTC ISO 8601 (#248)."""
    for action in reversed(step.action_results):
        resets_at = action_metadata(action).get(USAGE_LIMIT_RESETS_AT_KEY)
        if isinstance(resets_at, int):
            return datetime.fromtimestamp(resets_at, UTC).isoformat()
    return None


def _agent_question(step: StepState) -> str | None:
    """What the agent asked when it paused *step* by ending on a question (#249)."""
    return _agent_metadata(step, AGENT_QUESTION_KEY)


def _agent_metadata(step: StepState, key: str) -> str | None:
    """The newest string an action of *step* stored under *key*: the question or whole reply."""
    for action in reversed(step.action_results):
        value = action_metadata(action).get(key)
        if isinstance(value, str):
            return value
    return None


def _review_file(step: StepState) -> str | None:
    """The review artifact behind the step's last verdict."""
    for action in reversed(step.action_results):
        path = action_outputs(action).get(ReviewOutputKey.REVIEW_FILE)
        if isinstance(path, str) and path:
            return path
    return None


def _max_rounds(state: RunState, step_name: str, definition: PipelineDefinition) -> int | None:
    """The loop's configured ``max``, resolved against the run's params; ``None`` if unknown."""
    step = next((s for s in definition.steps if s.name == step_name), None)
    if step is None:
        return None
    params = {**definition.params, **state.params}
    raw = resolve_placeholders({"max": step.config.get("max")}, params)["max"]
    try:
        return int(str(raw))
    except ValueError:
        return None
