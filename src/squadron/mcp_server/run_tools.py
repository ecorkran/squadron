"""The tools that read pipelines, runs and what they cost (slice 483 D2 to D4, D6)."""

from __future__ import annotations

from squadron.mcp_server.tool_spec import (
    READ_ONLY,
    Directory,
    Document,
    ToolArguments,
    ToolSpec,
    in_thread,
)
from squadron.pipeline.pipeline_listing import pipelines_document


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
