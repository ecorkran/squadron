"""Machine-readable run outcome for ``sq runs wait --json`` (#244, Amoeba S10).

The run-state file is internal; this is the stable shape an external caller reads
instead. Keys are documented in docs/COMMANDS.md. A key that does not apply, or
that cannot be determined, is ``None``: a reader treats it as unknown and never
substitutes a default. No prompt text is emitted.
"""

from __future__ import annotations

import logging
from collections.abc import Callable
from datetime import UTC, datetime
from enum import StrEnum

import yaml
from pydantic import ValidationError

from squadron.pipeline.actions import ActionType
from squadron.pipeline.actions.review_outputs import ReviewOutputKey
from squadron.pipeline.convergence import NotConvergingPause, severity_counts
from squadron.pipeline.executor import ExecutionStatus, resolve_placeholders
from squadron.pipeline.failure_kind import (
    AGENT_QUESTION_KEY,
    AGENT_REPLY_KEY,
    AGENT_TEXT_KEY,
    AWAITS_ANSWER_KINDS,
    FAILURE_KIND_KEY,
    USAGE_LIMIT_RESETS_AT_KEY,
    FailureKind,
)
from squadron.pipeline.loader import load_pipeline
from squadron.pipeline.models import PipelineDefinition
from squadron.pipeline.run_liveness import RunLiveness
from squadron.pipeline.run_wait import WaitOutcome
from squadron.pipeline.state import CheckpointState, RunState, StepState
from squadron.pipeline.steps import StepTypeName

_logger = logging.getLogger(__name__)

DefinitionLoader = Callable[[str], PipelineDefinition]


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


def run_outcome(
    run_id: str,
    outcome: WaitOutcome,
    state: RunState | None,
    load_definition: DefinitionLoader = load_pipeline,
    *,
    liveness: RunLiveness | None = None,
) -> dict[str, object]:
    """The outcome document for *run_id*; *state* is ``None`` when it could not be read.

    *liveness* is what the wait last saw of a run still ``running``.
    """
    doc: dict[str, object] = {"run_id": run_id, "outcome": outcome.value}
    if state is None:
        return doc
    doc |= {
        "status": state.status,
        "pipeline": state.pipeline,
        "started_at": state.started_at.isoformat(),
        "updated_at": state.updated_at.isoformat(),
        "liveness": None if liveness is None else liveness.value,
        "checkpoint": None,
        "failure": None,
        "reviews": _reviews(state),
    }
    if state.status == ExecutionStatus.PAUSED.value:
        doc["checkpoint"] = checkpoint_document(state, load_definition)
    elif state.status == ExecutionStatus.FAILED.value:
        doc["failure"] = _failure(state)
    return doc


def _reviews(state: RunState) -> list[dict[str, object]]:
    """Every review the run recorded, in the order written (#244 follow-up, Amoeba S13).

    A loop step's earlier rounds come before its final round; a resumed step
    contributes again as its own recorded step.
    """
    found: list[dict[str, object]] = []
    for step in state.completed_steps:
        rounds = [*step.prior_round_results, step.action_results]
        first_round = step.iteration - len(rounds) + 1
        for offset, actions in enumerate(rounds):
            round_number = first_round + offset if step.step_type == StepTypeName.LOOP else None
            found += [_review_entry(step, a, round_number) for a in actions if _is_review(a)]
    return found


def _is_review(action: dict[str, object]) -> bool:
    return action.get("action_type") == ActionType.REVIEW


def _review_entry(
    step: StepState, action: dict[str, object], round_number: int | None
) -> dict[str, object]:
    outputs = _outputs(action)
    path = outputs.get(ReviewOutputKey.REVIEW_FILE)
    parts = outputs.get(ReviewOutputKey.REVIEW_FILES)
    metadata = action.get("metadata")
    template = metadata.get("template") if isinstance(metadata, dict) else None  # type: ignore[union-attr]
    verdict = action.get("verdict")
    return {
        "path": path if isinstance(path, str) and path else None,
        "paths": [p for p in parts if isinstance(p, str)] if isinstance(parts, list) else None,  # type: ignore[union-attr]
        "template": template if isinstance(template, str) else None,
        "verdict": verdict if isinstance(verdict, str) else None,
        "step": step.step_name,
        "round": round_number,
        "counts": _severity_counts(step, action),
    }


def _severity_counts(step: StepState, action: dict[str, object]) -> dict[str, int] | None:
    """The review's findings per severity; ``None`` when they cannot be counted."""
    findings = action.get("findings")
    if not isinstance(findings, list):
        _logger.warning("step %s: a stored review has no findings list", step.step_name)
        return None
    try:
        return severity_counts(findings)  # type: ignore[arg-type]
    except ValueError as exc:
        # An uncountable finding: report the counts as unknown, never as a partial tally.
        _logger.warning("step %s: cannot count a review's findings: %s", step.step_name, exc)
        return None


def _last_step(state: RunState, name: str | None, status: str) -> StepState | None:
    for step in reversed(state.completed_steps):
        if step.status == status and (name is None or step.step_name == name):
            return step
    return None


def _paused_step(state: RunState) -> StepState | None:
    """The step a paused run stopped at; ``None`` when the state is not paused."""
    if state.status != ExecutionStatus.PAUSED.value:
        return None
    recorded = state.checkpoint
    return _last_step(state, recorded.step if recorded else None, ExecutionStatus.PAUSED.value)


def checkpoint_kind(state: RunState) -> CheckpointKind | None:
    """Why *state* paused; ``None`` when it is not paused. Needs no pipeline loader."""
    step = _paused_step(state)
    return _checkpoint_kind(step, state.checkpoint) if step is not None else None


def usage_limit_resets_at(state: RunState) -> str | None:
    """When the usage limit behind a paused *state* resets (UTC ISO 8601), if it records one."""
    step = _paused_step(state)
    return _usage_limit_resets_at(step) if step is not None else None


def checkpoint_document(state: RunState, load_definition: DefinitionLoader) -> dict[str, object]:
    """The ``checkpoint`` object for a paused run; ``sq runs list --json`` reuses it (#303)."""
    recorded = state.checkpoint
    step = _paused_step(state)
    kind = checkpoint_kind(state)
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
        "max_rounds": _max_rounds(state, step.step_name, load_definition)
        if is_loop and step is not None
        else None,
        "verdict": recorded.verdict if recorded else None,
        "review_file": review_path,
        "reason": recorded.reason if recorded else None,
        "paused_at": recorded.paused_at.isoformat() if recorded else None,
        "resets_at": usage_limit_resets_at(state),
        "question": question,
        "reply": _agent_metadata(step, AGENT_REPLY_KEY) if step is not None else None,
        "convergence": _convergence(stalled) if stalled is not None else None,
    }


def _convergence(pause: NotConvergingPause) -> dict[str, object]:
    """The ``checkpoint.convergence`` object of a not-converging pause (952 D5)."""
    return {
        "compared_reviews": [{"verdict": r.verdict, **r.counts} for r in pause.compared_reviews],
        "document": {"path": pause.document_path, "lines": pause.document_lines},
        "max_lines": pause.max_lines,
        "split_advised": pause.split_advised,
    }


def _checkpoint_kind(step: StepState, recorded: CheckpointState | None) -> CheckpointKind:
    actions = step.action_results
    kinds = {_metadata(a).get(FAILURE_KIND_KEY) for a in actions}
    if FailureKind.USAGE_LIMIT.value in kinds:
        return CheckpointKind.USAGE_LIMIT
    if kinds & AWAITS_ANSWER_KINDS:
        return CheckpointKind.AGENT_QUESTION
    if any(a.get("awaits_human") is True for a in actions):
        return CheckpointKind.AWAITS_HUMAN
    if any(_outputs(a).get("checkpoint") == "paused" for a in actions):
        return CheckpointKind.INTERACTIVE_CHECKPOINT
    # Ahead of exhaustion: a conflict at the last round asks the Project Manager first.
    if recorded is not None and recorded.parent_conflict:
        return CheckpointKind.PARENT_CONFLICT
    if recorded is not None and recorded.not_converging:
        return CheckpointKind.NOT_CONVERGING
    if step.exhausted:
        return CheckpointKind.LOOP_EXHAUSTED
    return CheckpointKind.OTHER


def _usage_limit_resets_at(step: StepState) -> str | None:
    """When the usage limit that paused *step* resets, as UTC ISO 8601 (#248)."""
    for action in reversed(step.action_results):
        resets_at = _metadata(action).get(USAGE_LIMIT_RESETS_AT_KEY)
        if isinstance(resets_at, int):
            return datetime.fromtimestamp(resets_at, UTC).isoformat()
    return None


def _agent_question(step: StepState) -> str | None:
    """What the agent asked when it paused *step* by ending on a question (#249)."""
    return _agent_metadata(step, AGENT_QUESTION_KEY)


def _agent_metadata(step: StepState, key: str) -> str | None:
    """The newest string an action of *step* stored under *key*: the question or whole reply."""
    for action in reversed(step.action_results):
        value = _metadata(action).get(key)
        if isinstance(value, str):
            return value
    return None


def _metadata(action: dict[str, object]) -> dict[str, object]:
    metadata = action.get("metadata")
    return metadata if isinstance(metadata, dict) else {}  # type: ignore[return-value]


def _outputs(action: dict[str, object]) -> dict[str, object]:
    outputs = action.get("outputs")
    return outputs if isinstance(outputs, dict) else {}  # type: ignore[return-value]


def _review_file(step: StepState) -> str | None:
    """The review artifact behind the step's last verdict."""
    for action in reversed(step.action_results):
        path = _outputs(action).get(ReviewOutputKey.REVIEW_FILE)
        if isinstance(path, str) and path:
            return path
    return None


def _max_rounds(state: RunState, step_name: str, load_definition: DefinitionLoader) -> int | None:
    """The loop's configured ``max``, resolved against the run's params; ``None`` if unknown."""
    try:
        definition = load_definition(state.load_target)
    except (FileNotFoundError, ValidationError, yaml.YAMLError, OSError, UnicodeDecodeError) as exc:
        # The outcome is still reportable; the round limit is reported as unknown.
        _logger.warning(
            "run %s: cannot reload %s for max_rounds: %s", state.run_id, state.load_target, exc
        )
        return None
    step = next((s for s in definition.steps if s.name == step_name), None)
    if step is None:
        return None
    params = {**definition.params, **state.params}
    raw = resolve_placeholders({"max": step.config.get("max")}, params)["max"]
    try:
        return int(str(raw))
    except ValueError:
        return None


def _failure(state: RunState) -> dict[str, object]:
    if state.halt_message is not None:
        return {
            "kind": FailureKind.GIT_ENVIRONMENT.value,
            "step": state.halt_step,
            "message": state.halt_message,
            "agent_text": None,
        }
    step = _last_step(state, None, ExecutionStatus.FAILED.value)
    failed = (
        next((a for a in reversed(step.action_results) if a.get("success") is False), None)
        if step is not None
        else None
    )
    metadata = failed.get("metadata") if failed is not None else None
    kind = metadata.get(FAILURE_KIND_KEY) if isinstance(metadata, dict) else None  # type: ignore[union-attr]
    message = failed.get("error") if failed is not None else None
    agent_text = metadata.get(AGENT_TEXT_KEY) if isinstance(metadata, dict) else None  # type: ignore[union-attr]
    return {
        "kind": kind if isinstance(kind, str) else None,
        "step": step.step_name if step is not None else None,
        "message": message if isinstance(message, str) else None,
        "agent_text": agent_text if isinstance(agent_text, str) else None,
    }
