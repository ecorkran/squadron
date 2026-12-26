"""What only a background start checks, in the worker, before anything is recorded (slice 482).

A plain ``sq run`` makes none of these checks. Each raises ``StartFailure``, printed like
every other error, so the log says it too.
"""

from __future__ import annotations

from pathlib import Path

from squadron.cli.background.credentials import check_profile
from squadron.cli.background.start_failure import printed_failure
from squadron.pipeline.classification import PipelineClassification
from squadron.pipeline.models import PipelineDefinition
from squadron.pipeline.resume_options import resume_options
from squadron.pipeline.run_outcome import run_outcome
from squadron.pipeline.run_resume import ResumeKind, ResumePoint
from squadron.pipeline.run_wait import WaitOutcome
from squadron.pipeline.start_failure_kind import StartFailureKind
from squadron.pipeline.state import RunState, StateManager
from squadron.review.git_utils import checkout_root

#: Starts a run although one of the same work is paused (D5).
NEW_FLAG = "--new"


def check_no_paused_run(
    state_manager: StateManager, recorded_name: str, params: dict[str, object]
) -> None:
    """Refuse a new run while one of the same work is paused in this checkout (D5).

    *recorded_name* and *params* are what the new run would be recorded with. When git
    cannot name this checkout, a paused run of any project counts.
    """
    here = Path.cwd()
    paused = state_manager.find_matching_run(recorded_name, params, project_root=checkout_root(here))
    if paused is None:
        return
    raise printed_failure(
        StartFailureKind.PAUSED_RUN_EXISTS,
        f"run {paused.run_id} of this pipeline with the same parameters is paused. "
        f"Continue it, or start another one with {NEW_FLAG}.",
        # What `sq runs wait --json` prints for it here.
        paused_run=run_outcome(
            paused.run_id,
            WaitOutcome.PAUSED,
            paused,
            runs_dir=state_manager.runs_dir,
            unrecorded_directory=here,
        ),
    )


def check_from_step(definition: PipelineDefinition, from_step: str | None) -> None:
    """Refuse a step the pipeline does not have; a plain run finds out only once recorded (D8)."""
    names = [step.name for step in definition.steps]
    if from_step is not None and from_step not in names:
        raise printed_failure(
            StartFailureKind.INVALID_PARAMETER,
            f"--from: pipeline '{definition.name}' has no step '{from_step}'. "
            f"Its steps: {', '.join(names)}",
        )


def check_credentials(
    classification: PipelineClassification, definition: PipelineDefinition, from_step: str | None
) -> None:
    """Refuse a run when a step from *from_step* on has no credential for its model (D6).

    *from_step* is a step of *definition*, or ``None`` for a run from the first one.
    """
    names = [step.name for step in definition.steps]
    first = 0 if from_step is None else names.index(from_step)
    for step in classification.steps:
        if step.step_index < first:
            continue
        for profile in step.run_profiles:
            check_profile(profile, f"step '{step.step_name}'")


def check_terminal_not_needed(state: RunState, step_name: str) -> None:
    """Refuse a run that can only be continued at a terminal: it would just pause again (D8).

    *step_name* is where the run resumes. A run with no way to continue is not refused here.
    """
    options = resume_options(state, ResumePoint(ResumeKind.STEP, step_name)) or []
    if options and all(option.needs_terminal for option in options):
        raise printed_failure(
            StartFailureKind.NEEDS_TERMINAL,
            f"run {state.run_id} can only be continued at a terminal. Use: {options[0].command}",
        )
