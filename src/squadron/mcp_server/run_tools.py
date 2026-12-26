"""The tools that read pipelines, runs and what they cost (slice 483 D2 to D4, D6)."""

from __future__ import annotations

from squadron.mcp_server.tool_spec import (
    DEFAULT_LIMIT,
    JUDGE_MODEL_TEXT,
    MAX_LIMIT,
    READ_ONLY,
    Directory,
    Document,
    Limit,
    ToolArguments,
    ToolFailure,
    ToolSpec,
    in_thread,
)
from squadron.pipeline.pipeline_listing import pipelines_document
from squadron.pipeline.run_listing import list_run_summaries, listing_document
from squadron.pipeline.start_failure_kind import StartFailureKind
from squadron.pipeline.state import StateManager
from squadron.review.git_utils import checkout_root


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
    listing = list_run_summaries(
        StateManager(),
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
        "With directory, only the runs of the git checkout that holds it; another worktree is "
        "another checkout. Without it, the runs of every project. Old runs that cannot be placed "
        "in a project are listed only without directory. include_finished adds completed runs. "
        f"The newest limit runs are returned (default {DEFAULT_LIMIT}, at most {MAX_LIMIT}), and "
        f"omitted counts the rest. {JUDGE_MODEL_TEXT}"
    ),
    arguments=ListRunsArguments,
    output_keys=("runs", "omitted"),
    hints=READ_ONLY,
    run=_list_runs,
)
