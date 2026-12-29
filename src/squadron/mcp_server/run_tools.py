"""The tools that read pipelines, runs and background reviews (slice 483 D2 to D4, D6; 484 D9)."""

from __future__ import annotations

import threading
from collections.abc import Callable
from typing import Annotated

from anyio import CapacityLimiter
from pydantic import Field

from squadron.mcp_server.tool_spec import (
    DEFAULT_LIMIT,
    JUDGE_MODEL_TEXT,
    MAX_LIMIT,
    READ_ONLY,
    Directory,
    Document,
    Limit,
    RunId,
    ToolArguments,
    ToolFailure,
    ToolSpec,
    in_thread,
)
from squadron.pipeline.background_review import BackgroundReviewStore
from squadron.pipeline.pipeline_listing import pipelines_document
from squadron.pipeline.run_listing import listing_document
from squadron.pipeline.run_outcome import run_outcome
from squadron.pipeline.run_resume import RunDirectoryUnknownError
from squadron.pipeline.run_wait import WaitOutcome, wait_for_run
from squadron.pipeline.start_failure_kind import StartFailureKind
from squadron.pipeline.state import StateManager
from squadron.pipeline.work_records import KindFilter, find_store, list_work
from squadron.review.git_utils import checkout_root

MAX_WAIT_S = 30
#: Waits have threads of their own, so that they never use up those of the other calls.
WAITING_THREADS = 64
_waiting = CapacityLimiter(WAITING_THREADS)


class ListPipelinesArguments(ToolArguments):
    directory: Directory


async def _list_pipelines(arguments: ListPipelinesArguments) -> Document:
    pipelines = await in_thread(
        lambda: pipelines_document(arguments.directory), finish_if_cancelled=False
    )
    return {"pipelines": pipelines}


LIST_PIPELINES = ToolSpec(
    name="list_pipelines",
    details=(
        "directory is the project's root. The list has squadron's own pipelines, the user's and "
        "the project's; source says which. Each entry of params has required, or a default. The "
        "target of start_pipeline is the value of the first required parameter."
    ),
    arguments=ListPipelinesArguments,
    output_keys=("pipelines",),
    hints=READ_ONLY,
    run=_list_pipelines,
)


class ListRunsArguments(ToolArguments):
    directory: Directory | None = None
    pipeline: str | None = None
    include_finished: bool = False
    limit: Limit = DEFAULT_LIMIT


async def _list_runs(arguments: ListRunsArguments) -> Document:
    return await in_thread(lambda: _runs_document(arguments), finish_if_cancelled=False)


def _runs_document(arguments: ListRunsArguments) -> Document:
    directory = arguments.directory
    project_root = None
    if directory is not None:
        project_root = checkout_root(directory)
        if project_root is None:
            raise ToolFailure(
                StartFailureKind.GIT_FAILED,
                f"git cannot be run in {directory} to find its project",
            )
    listing = list_work(
        StateManager(),
        BackgroundReviewStore(),
        KindFilter.ALL,
        pipeline=arguments.pipeline,
        include_all=arguments.include_finished,
        project_root=project_root,
        unrecorded_directory=directory,
    )
    runs = listing_document(listing)
    kept = runs[: arguments.limit]
    return {"runs": kept, "omitted": len(runs) - len(kept)}


LIST_RUNS = ToolSpec(
    name="list_runs",
    details=(
        "kind says which is a run and which a review. With directory, only those of the git "
        "checkout that holds it; another worktree is another checkout. Without it, those of every "
        "project. Old runs that cannot be placed in a project are listed only without directory. "
        "With pipeline, runs only. include_finished adds what completed. "
        f"The newest limit entries are returned (default {DEFAULT_LIMIT}, at most {MAX_LIMIT}), "
        f"and omitted counts the rest. {JUDGE_MODEL_TEXT}"
    ),
    arguments=ListRunsArguments,
    output_keys=("runs", "omitted"),
    hints=READ_ONLY,
    run=_list_runs,
)


class CheckRunArguments(ToolArguments):
    run_id: RunId
    wait_seconds: Annotated[float, Field(ge=0, le=MAX_WAIT_S)] = 0
    directory: Directory | None = None


class _CallEndedError(Exception):
    """Ends the thread of a wait whose call has no caller any more."""


async def _check_run(arguments: CheckRunArguments) -> Document:
    ended = threading.Event()

    def sleep(seconds: float) -> None:
        if ended.wait(seconds):
            raise _CallEndedError

    try:
        return await in_thread(
            lambda: _run_document(arguments, sleep), finish_if_cancelled=False, limiter=_waiting
        )
    finally:
        ended.set()


#: Where ``sq runs wait --json`` prints a document without a run, the tool fails (D4).
_NO_RUN = {
    WaitOutcome.NOT_FOUND: (StartFailureKind.RUN_NOT_FOUND, "there is no run or review {run_id}"),
    WaitOutcome.UNREADABLE: (
        StartFailureKind.RUN_UNREADABLE,
        "the record of {run_id} cannot be read; the server's log has the reason",
    ),
}


def _run_document(arguments: CheckRunArguments, sleep: Callable[[float], None]) -> Document:
    state_manager = StateManager()
    run_id = arguments.run_id
    store = find_store(run_id, state_manager, BackgroundReviewStore())
    result = wait_for_run(store, run_id, timeout=arguments.wait_seconds, sleep=sleep)
    if result.outcome in _NO_RUN:
        kind, message = _NO_RUN[result.outcome]
        raise ToolFailure(kind, message.format(run_id=run_id))
    try:
        return run_outcome(
            run_id,
            result.outcome,
            result.state,
            runs_dir=state_manager.runs_dir,
            liveness=result.liveness,
            unrecorded_directory=arguments.directory,
        )
    except RunDirectoryUnknownError as exc:
        raise ToolFailure(
            StartFailureKind.DIRECTORY_UNKNOWN, f"{exc}, as the argument directory"
        ) from exc


CHECK_RUN = ToolSpec(
    name="check_run",
    details=(
        "Answers at once, or waits up to wait_seconds (default 0, at most "
        f"{MAX_WAIT_S}) for it to end. The outcome timed_out means that it is still running; "
        "liveness then says whether its process is there. When a run is paused, checkpoint has "
        "the reason and resume_options the ways to go on. Each entry of reviews names its file in "
        "path, for read_review. checks says how the project's own commands, which a merge needs, "
        "last went, with a failed one's output: fix the cause and resume; accepting a review does "
        "not cover them. If the call fails with directory_unknown, the run is an old one "
        f"that did not record its directory: give it as directory. {JUDGE_MODEL_TEXT}"
    ),
    arguments=CheckRunArguments,
    output_keys=(
        "run_id",
        "outcome",
        "kind",
        "review",
        "status",
        "pipeline",
        "started_at",
        "updated_at",
        "liveness",
        "log_path",
        "checkpoint",
        "failure",
        "resume_options",
        "unfinished_pause",
        "reviews",
        "checks",
        "untrusted_text",
    ),
    hints=READ_ONLY,
    run=_check_run,
)
