"""Machine-readable run outcome for ``sq runs wait --json`` (#244, Amoeba S10).

The run-state file is internal; this is the stable shape an external caller reads
instead. Keys are documented in docs/COMMANDS.md. A key that does not apply, or
that cannot be determined, is ``None``: a reader treats it as unknown and never
substitutes a default. No prompt text is emitted.
"""

from __future__ import annotations

import logging
from pathlib import Path

from squadron.pipeline.actions import ActionType
from squadron.pipeline.actions.checks import STATUS_OUTPUT, command_results
from squadron.pipeline.actions.review_outputs import ReviewOutputKey
from squadron.pipeline.background_review import BackgroundReview, SavedReview
from squadron.pipeline.batch_report import BatchReport
from squadron.pipeline.branch_ops import BRANCH_OUTPUT
from squadron.pipeline.checks import ChecksStatus, CommandResult
from squadron.pipeline.convergence import severity_counts
from squadron.pipeline.executor import ExecutionStatus
from squadron.pipeline.failure_kind import (
    AGENT_TEXT_KEY,
)
from squadron.pipeline.models import is_skipped
from squadron.pipeline.owned_record import RecordKind
from squadron.pipeline.pause_kind import (
    action_metadata,
    action_outputs,
    failed_action,
    failure_kind_of,
    last_step,
)
from squadron.pipeline.run_document import (
    UNTRUSTED_PAUSE_TEXT,
    checkpoint_document,
    resume_options_document,
    review_document,
    unfinished_pause_document,
)
from squadron.pipeline.run_liveness import RunLiveness
from squadron.pipeline.run_resume import (
    DefinitionCache,
    DefinitionLoader,
    ResumeProblem,
    resolve_resume,
    run_definition_loader,
)
from squadron.pipeline.run_wait import WaitOutcome
from squadron.pipeline.state import RunState, StepState
from squadron.pipeline.steps import StepTypeName

_logger = logging.getLogger(__name__)

#: The keys whose text can come from a model, a document or a provider (481 D4).
UNTRUSTED_TEXT = (
    *UNTRUSTED_PAUSE_TEXT,
    "failure.message",
    "failure.agent_text",
    "checks.error",
    "checks.commands",
)
#: ``checks.status`` when the commands could not be run at all.
CHECKS_NOT_RUN = "not_run"
#: A review never pauses and has no agent (484 D7).
UNTRUSTED_REVIEW_TEXT = ("failure.message",)


def run_outcome(
    run_id: str,
    outcome: WaitOutcome,
    state: RunState | BackgroundReview | None,
    load_definition: DefinitionLoader | None = None,
    *,
    runs_dir: Path,
    liveness: RunLiveness | None = None,
    unrecorded_directory: Path | None = None,
) -> dict[str, object]:
    """The outcome document for *run_id*; *state* is ``None`` when it could not be read.

    A background review has every key of a run (484 D7). It needs only *liveness*.

    *runs_dir* holds the batch reports of completed runs. *liveness* is what the wait last
    saw of a run still ``running``.
    *unrecorded_directory* is where the pipeline of a run without a directory is looked
    up; without one, ``RunDirectoryUnknownError`` is raised for such a run (481 D8).
    """
    doc: dict[str, object] = {"run_id": run_id, "outcome": outcome.value}
    if state is None:
        return doc
    if isinstance(state, BackgroundReview):
        return doc | _review_outcome(state, liveness)
    definitions = DefinitionCache(load_definition or run_definition_loader(unrecorded_directory))
    resume, problem = resolve_resume(state, runs_dir, definitions, BatchReport.load, liveness)
    if problem is not None:
        warn_of_problem(problem, state, definitions)
    paused = state.status == ExecutionStatus.PAUSED.value
    # Loaded by now for any run that is paused or has a resume point; no other needs it.
    definition = definitions.get(state) if paused or resume is not None else None
    return doc | {
        "kind": RecordKind.RUN.value,
        "review": None,
        "status": state.status,
        "pipeline": state.pipeline,
        "started_at": state.started_at.isoformat(),
        "updated_at": state.updated_at.isoformat(),
        "liveness": None if liveness is None else liveness.value,
        "log_path": state.log_path,
        "checkpoint": checkpoint_document(state, definition),
        "failure": _failure(state) if state.status == ExecutionStatus.FAILED.value else None,
        "resume_options": resume_options_document(state, resume),
        "unfinished_pause": unfinished_pause_document(state, resume, definition),
        "reviews": _reviews(state),
        "checks": _checks(state),
        "untrusted_text": list(UNTRUSTED_TEXT),
    }


def _review_outcome(review: BackgroundReview, liveness: RunLiveness | None) -> dict[str, object]:
    failure = review.failure
    return {
        "kind": RecordKind.REVIEW.value,
        "review": review_document(review),
        "status": review.status,
        "pipeline": None,
        "started_at": review.started_at.isoformat(),
        "updated_at": review.updated_at.isoformat(),
        "liveness": None if liveness is None else liveness.value,
        "log_path": review.log_path,
        "checkpoint": None,
        "failure": None
        if failure is None
        else {"kind": failure.kind, "step": None, "message": failure.message, "agent_text": None},
        "resume_options": None,
        "unfinished_pause": None,
        "reviews": [_saved_review_entry(review, saved) for saved in review.reviews],
        "checks": None,
        "untrusted_text": list(UNTRUSTED_REVIEW_TEXT),
    }


def _saved_review_entry(review: BackgroundReview, saved: SavedReview) -> dict[str, object]:
    return {
        "path": saved.path,
        "paths": None,
        "template": review.review_type.template.value,
        "verdict": saved.verdict.value,
        "step": None,
        "round": None,
        "counts": saved.counts,
    }


def warn_of_problem(problem: ResumeProblem, state: RunState, definitions: DefinitionCache) -> None:
    """Say why a run's ways to continue are ``null``; ``resolve_resume`` logs the other problems."""
    match problem:
        case ResumeProblem.PIPELINE_UNAVAILABLE:
            cause = f"cannot be loaded: {definitions.failures[state.load_target]}"
            _logger.warning("run %s: pipeline %s %s", state.run_id, state.load_target, cause)
        case ResumeProblem.PIPELINE_CHANGED:
            _logger.warning(
                "run %s: pipeline %s no longer has the steps this run was limited to",
                state.run_id,
                state.load_target,
            )
        case ResumeProblem.DIRECTORY_GONE:
            _logger.warning(
                "run %s: its directory %s is gone, so it cannot be resumed",
                state.run_id,
                state.working_directory,
            )
        case _:
            pass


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


def _checks(state: RunState) -> dict[str, object] | None:
    """What the project's check commands last did in the run; ``None`` when none were due.

    A caller without a shell sees here why a merge was held, so a command that failed
    comes with the end of its output. A batch checks several slices: the last one whose
    latest checks did not pass comes ahead of any that passed.
    """
    latest: dict[str | None, dict[str, object]] = {}
    branch: str | None = None  # of the slice in hand; its branch steps come before its checks
    for step in state.completed_steps:
        rounds = [*step.prior_round_results, step.action_results]
        first_round = step.iteration - len(rounds) + 1
        for offset, action in ((n, a) for n, actions in enumerate(rounds) for a in actions):
            if action.get("action_type") == ActionType.BRANCH:
                named = action_outputs(action).get(BRANCH_OUTPUT)
                branch = named if isinstance(named, str) else branch
            elif action.get("action_type") == ActionType.CHECKS and not is_skipped(
                action_outputs(action)
            ):
                round_number = first_round + offset if step.step_type == StepTypeName.LOOP else None
                latest.pop(branch, None)  # so that the order is that of the latest checks
                latest[branch] = _checks_entry(step, action, branch, round_number)
    entries = list(latest.values())
    held = [entry for entry in entries if entry["status"] != ChecksStatus.PASSED.value]
    return next(reversed(held or entries), None)


def _checks_entry(
    step: StepState, action: dict[str, object], branch: str | None, round_number: int | None
) -> dict[str, object]:
    outputs = action_outputs(action)
    status = outputs.get(STATUS_OUTPUT)
    if not isinstance(status, str):
        status = CHECKS_NOT_RUN  # the error says why
    elif action.get("success") is not True:
        status = ChecksStatus.FAILED.value  # also when all passed but the record was not saved
    error = action.get("error")
    return {
        "status": status,
        "step": step.step_name,
        "branch": branch,
        "round": round_number,
        "error": error if isinstance(error, str) else None,
        "commands": [_command_entry(result) for result in command_results(outputs)],
    }


def _command_entry(result: CommandResult) -> dict[str, object]:
    return {
        "command": result.command,
        "passed": result.passed,
        "reason": None if result.passed else result.reason,
        "output_tail": None if result.passed else result.output_tail,
    }


def _is_review(action: dict[str, object]) -> bool:
    """Whether a review ran: a skipped one read nothing and has no verdict (#476)."""
    return action.get("action_type") == ActionType.REVIEW and not is_skipped(action_outputs(action))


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
