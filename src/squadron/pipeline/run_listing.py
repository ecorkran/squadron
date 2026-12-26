"""Run listing — which runs can be resumed, and where (slice 199).

Builds typed row data from run state and batch reports for ``sq runs list``. Read-only
and lock-free: a live run is read as a snapshot, and its liveness is assessed, never
written (slice 174 D4). Rendering lives in ``cli/run_views``.
Every status comparison goes through ``RUNNING_STATUS`` or ``ExecutionStatus``; this
module adds no status literals (D10).
"""

from __future__ import annotations

import socket
from dataclasses import dataclass
from datetime import UTC, datetime
from functools import cache
from pathlib import Path

from squadron.pipeline.background_review import BackgroundReview
from squadron.pipeline.batch_report import BatchReport
from squadron.pipeline.executor import ExecutionStatus
from squadron.pipeline.models import PipelineDefinition
from squadron.pipeline.owned_record import RUNNING_STATUS, RecordKind
from squadron.pipeline.run_document import (
    UNTRUSTED_PAUSE_TEXT,
    checkpoint_document,
    listed_review_document,
    resume_options_document,
    unfinished_pause_document,
)
from squadron.pipeline.run_liveness import (
    LivenessAssessment,
    ProcessCheck,
    assess_liveness,
    process_alive,
)
from squadron.pipeline.run_project import run_checkout_root
from squadron.pipeline.run_resume import (
    DefinitionCache,
    DefinitionLoader,
    ReportLoader,
    ResumePoint,
    ResumeProblem,
    RunDirectoryUnknownError,
    resolve_resume,
    run_definition_loader,
)
from squadron.pipeline.state import ActiveItem, RunState, StateManager
from squadron.review.git_utils import checkout_root


@dataclass(frozen=True)
class RunSummary:
    """One row: a run, or the background review in ``review`` (slice 484)."""

    run_id: str
    pipeline: str | None  # this and params are None for a review
    params: dict[str, object] | None
    status: str  # RunState.status (D10)
    resume: ResumePoint | None
    problem: ResumeProblem | None  # set only when resume is None
    started_at: datetime
    working_directory: str | None  # None for runs recorded before #303
    checkpoint: dict[str, object] | None  # `sq runs wait --json`'s object; paused runs only
    # Set only for running runs (slice 174 D3).
    liveness: LivenessAssessment | None = None
    active_step: str | None = None
    active_item: ActiveItem | None = None
    # As in `sq runs wait --json` (slice 481).
    resume_options: list[dict[str, object]] | None = None
    unfinished_pause: dict[str, object] | None = None
    project_root: str | None = None  # None for runs recorded before slice 481
    log_path: str | None = None  # None for a run that never was in the background
    review: BackgroundReview | None = None


@dataclass(frozen=True)
class RunListing:
    """The listing's rows, and why each unavailable pipeline could not be loaded (D10)."""

    rows: list[RunSummary]
    unavailable: dict[str, str]  # pipeline -> loader message
    # Left out by a project filter: their checkout cannot be told.
    unplaced_runs: int = 0
    unplaced_reviews: int = 0

    @property
    def unavailable_runs(self) -> int:
        """Rows whose pipeline could not be loaded."""
        return sum(1 for row in self.rows if row.problem is ResumeProblem.PIPELINE_UNAVAILABLE)


def list_run_summaries(
    state_manager: StateManager,
    *,
    pipeline: str | None,
    include_all: bool,
    project_root: Path | None = None,
    load_definition: DefinitionLoader | None = None,
    unrecorded_directory: Path | None = None,
    load_report: ReportLoader = BatchReport.load,
    now: datetime | None = None,
    hostname: str | None = None,
    process_alive: ProcessCheck = process_alive,
) -> RunListing:
    """One summary per run, newest first.

    Unless *include_all*, only running runs and runs with a resume point or a
    problem are kept: a problem means resumability could not be determined, which
    is never hidden, and a running run is the one a user most wants to check on.

    With *project_root*, as ``checkout_root()`` gives it, only the runs of that checkout.

    *unrecorded_directory* is where the pipeline of a run without a directory is looked
    up (481 D8).
    """
    definitions = DefinitionCache(load_definition or run_definition_loader(unrecorded_directory))
    runs = state_manager.list_runs(pipeline=pipeline.lower() if pipeline else None)
    unplaced = 0
    if project_root is not None:
        runs, unplaced = _runs_of_project(runs, project_root)
    assessed_at = datetime.now(UTC) if now is None else now
    host = socket.gethostname() if hostname is None else hostname
    summaries: list[RunSummary] = []
    for state in runs:
        running = state.status == RUNNING_STATUS
        paused = state.status == ExecutionStatus.PAUSED.value
        assessment = (
            assess_liveness(state, now=assessed_at, hostname=host, process_alive=process_alive)
            if running
            else None
        )
        liveness = assessment.liveness if assessment is not None else None
        try:
            resume, problem = resolve_resume(
                state, state_manager.runs_dir, definitions, load_report, liveness
            )
            definition = definitions.get(state) if paused or resume is not None else None
        except RunDirectoryUnknownError:
            # One old run must not fail the list; its row says what is missing (481 D8).
            resume, problem, definition = None, ResumeProblem.DIRECTORY_UNKNOWN, None
        if include_all or running or resume is not None or problem is not None:
            summaries.append(_summary(state, resume, problem, assessment, definition))
    return RunListing(summaries, definitions.failures, unplaced)


def _runs_of_project(runs: list[RunState], project_root: Path) -> tuple[list[RunState], int]:
    """The runs of one checkout, and how many runs cannot be told to be of any (481 D7)."""
    find_root = cache(checkout_root)
    roots = [(state, run_checkout_root(state, find_root)) for state in runs]
    unplaced = sum(1 for _, root in roots if root is None)
    return [state for state, root in roots if root == project_root], unplaced


def listing_document(listing: RunListing) -> list[dict[str, object]]:
    """``sq runs list --json``: one entry per row, keys documented in docs/COMMANDS.md."""
    return [
        {
            "kind": (RecordKind.RUN if row.review is None else RecordKind.REVIEW).value,
            "review": None if row.review is None else listed_review_document(row.review),
            "run_id": row.run_id,
            "pipeline": row.pipeline,
            "params": row.params,
            "status": row.status,
            "started_at": row.started_at.isoformat(),
            "active_step": row.active_step,
            "liveness": row.liveness.liveness.value if row.liveness is not None else None,
            "working_directory": row.working_directory,
            "project_root": row.project_root,
            "log_path": row.log_path,
            "checkpoint": row.checkpoint,
            "resume_options": row.resume_options,
            "unfinished_pause": row.unfinished_pause,
            "untrusted_text": list(UNTRUSTED_PAUSE_TEXT) if row.review is None else [],
        }
        for row in listing.rows
    ]


def _summary(
    state: RunState,
    resume: ResumePoint | None,
    problem: ResumeProblem | None,
    liveness: LivenessAssessment | None,
    definition: PipelineDefinition | None,
) -> RunSummary:
    running = liveness is not None
    return RunSummary(
        run_id=state.run_id,
        pipeline=state.pipeline,
        params=dict(state.params),
        status=state.status,
        resume=resume,
        problem=problem,
        started_at=state.started_at,
        working_directory=state.working_directory,
        checkpoint=checkpoint_document(state, definition),
        liveness=liveness,
        active_step=state.active_step if running else None,
        active_item=state.active_item if running else None,
        resume_options=resume_options_document(state, resume),
        unfinished_pause=unfinished_pause_document(state, resume, definition),
        project_root=state.project_root,
        log_path=state.log_path,
    )
