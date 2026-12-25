"""Machine-readable run outcome for ``sq runs wait --json`` (#244, Amoeba S10).

The run-state file is internal; this is the stable shape an external caller reads
instead. Keys are documented in docs/COMMANDS.md. A key that does not apply, or
that cannot be determined, is ``None``: a reader treats it as unknown and never
substitutes a default. No prompt text is emitted.
"""

from __future__ import annotations

import logging
from datetime import UTC, datetime
from pathlib import Path

from squadron.pipeline.actions import ActionType
from squadron.pipeline.actions.review_outputs import ReviewOutputKey
from squadron.pipeline.convergence import NotConvergingPause, severity_counts
from squadron.pipeline.executor import ExecutionStatus, resolve_placeholders
from squadron.pipeline.failure_kind import (
    AGENT_QUESTION_KEY,
    AGENT_REPLY_KEY,
    AGENT_TEXT_KEY,
    USAGE_LIMIT_RESETS_AT_KEY,
)
from squadron.pipeline.models import PipelineDefinition
from squadron.pipeline.pause_kind import (
    CheckpointKind,
    action_metadata,
    action_outputs,
    checkpoint_kind,
    failed_action,
    failure_kind_of,
    last_step,
    paused_step,
)
from squadron.pipeline.run_liveness import RunLiveness
from squadron.pipeline.run_resume import DefinitionCache, DefinitionLoader, run_definition_loader
from squadron.pipeline.run_wait import WaitOutcome
from squadron.pipeline.state import CheckpointState, RunState, StepState
from squadron.pipeline.steps import StepTypeName

_logger = logging.getLogger(__name__)


def run_outcome(
    run_id: str,
    outcome: WaitOutcome,
    state: RunState | None,
    load_definition: DefinitionLoader | None = None,
    *,
    liveness: RunLiveness | None = None,
    unrecorded_directory: Path | None = None,
) -> dict[str, object]:
    """The outcome document for *run_id*; *state* is ``None`` when it could not be read.

    *liveness* is what the wait last saw of a run still ``running``.
    *unrecorded_directory* is where the pipeline of a run without a directory is looked
    up; without one, ``RunDirectoryUnknownError`` is raised for such a run (481 D8).
    """
    load = load_definition or run_definition_loader(unrecorded_directory)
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
        definition = _definition_of(state, DefinitionCache(load))
        step, kind = paused_step(state), checkpoint_kind(state)
        doc["checkpoint"] = checkpoint_document(state, step, state.checkpoint, kind, definition)
    elif state.status == ExecutionStatus.FAILED.value:
        doc["failure"] = _failure(state)
    return doc


def _definition_of(state: RunState, definitions: DefinitionCache) -> PipelineDefinition | None:
    """The run's pipeline; one that cannot be loaded is a warning naming the run and cause."""
    definition = definitions.get(state)
    if definition is None:
        _logger.warning(
            "run %s: pipeline %s cannot be loaded: %s",
            state.run_id,
            state.load_target,
            definitions.failures[state.load_target],
        )
    return definition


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
    outputs = action_outputs(action)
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


def usage_limit_resets_at(state: RunState) -> str | None:
    """When the usage limit behind a paused *state* resets (UTC ISO 8601), if it records one."""
    step = paused_step(state)
    return _usage_limit_resets_at(step) if step is not None else None


def checkpoint_document(
    state: RunState,
    step: StepState | None,
    recorded: CheckpointState | None,
    kind: CheckpointKind | None,
    definition: PipelineDefinition | None,
) -> dict[str, object]:
    """The ``checkpoint`` object of a pause; ``sq runs list --json`` reuses it (#303).

    *step* is the step that paused and *recorded* what the run saved about it. Without
    the run's *definition*, ``max_rounds`` is unknown.
    """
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
        "paused_at": recorded.paused_at.isoformat() if recorded else None,
        "resets_at": _usage_limit_resets_at(step) if step is not None else None,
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


def _failure(state: RunState) -> dict[str, object]:
    kind = failure_kind_of(state)
    if state.halt_message is not None:
        return {
            "kind": kind,
            "step": state.halt_step,
            "message": state.halt_message,
            "agent_text": None,
        }
    step = last_step(state, None, ExecutionStatus.FAILED.value)
    failed = failed_action(step) if step is not None else None
    message = failed.get("error") if failed is not None else None
    agent_text = action_metadata(failed).get(AGENT_TEXT_KEY) if failed is not None else None
    return {
        "kind": kind,
        "step": step.step_name if step is not None else None,
        "message": message if isinstance(message, str) else None,
        "agent_text": agent_text if isinstance(agent_text, str) else None,
    }
