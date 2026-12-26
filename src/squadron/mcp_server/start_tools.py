"""The tools that start a run: ``sq run --background`` (slice 483 D2, D3, D6, D9)."""

from __future__ import annotations

from typing import Annotated

from pydantic import AfterValidator, Field

from squadron.mcp_server.sq_command import run_start
from squadron.mcp_server.tool_spec import (
    STARTS_A_RUN,
    Directory,
    Document,
    NonBlank,
    ToolArguments,
    ToolSpec,
)

#: Not a ``type`` statement, which would put a ``$ref`` into the published schema.
ParamValue = str | int | float | bool

#: The keys of 482's start document.
_START_KEYS = (
    "kind",
    "started",
    "run_id",
    "pipeline",
    "resumed",
    "working_directory",
    "log_path",
    "pid",
    "failure",
)

_AFTER_A_START = (
    "The call returns when the run has started, not when it ends; follow it with check_run."
)


def _params(params: dict[str, ParamValue]) -> dict[str, ParamValue]:
    """Refuse what ``sq`` would split into something else (``param_pairs()``)."""
    for name, value in params.items():
        if not name.strip():
            raise ValueError("a name must not be empty")
        if "=" in name:
            raise ValueError(f"the name '{name}' must not have a '='")
        if "," in name or "," in str(value):
            raise ValueError(f"'{name}' must not have a comma in its name or value")
    return params


MaxCostUsd = Annotated[
    float,
    Field(gt=0, allow_inf_nan=False, description="The run stops when it has cost this much."),
]


class StartPipelineArguments(ToolArguments):
    directory: Directory
    pipeline: Annotated[NonBlank, Field(description="A name from list_pipelines.")]
    target: Annotated[
        NonBlank | None,
        Field(description="The value of the pipeline's first required parameter, such as a slice."),
    ] = None
    params: Annotated[
        dict[str, ParamValue],
        AfterValidator(_params),
        Field(description="Other parameters by name. No name or value may have a comma."),
    ] = {}
    start_new: bool = False
    max_cost_usd: MaxCostUsd | None = None


async def _start_pipeline(arguments: StartPipelineArguments) -> Document:
    options = [f"--param={name}={_text(value)}" for name, value in arguments.params.items()]
    if arguments.start_new:
        options.append("--new")
    # After ``--`` no value can be read as an option.
    positional = [arguments.pipeline, *([arguments.target] if arguments.target else [])]
    return await run_start(
        ["run", "--background", *options, *_max_cost(arguments.max_cost_usd), "--", *positional],
        arguments.directory,
    )


def _text(value: ParamValue) -> str:
    return str(value).lower() if isinstance(value, bool) else str(value)


def _max_cost(max_cost_usd: float | None) -> list[str]:
    return [] if max_cost_usd is None else [f"--max-cost={max_cost_usd}"]


START_PIPELINE = ToolSpec(
    name="start_pipeline",
    details=(
        f"{_AFTER_A_START} When a paused run of the same work exists, nothing starts: the error "
        "paused_run_exists has that run and its resume_options, for resume_run. start_new starts "
        "a second run beside it. A pipeline can change files, commit and merge in directory."
    ),
    arguments=StartPipelineArguments,
    output_keys=_START_KEYS,
    hints=STARTS_A_RUN,
    run=_start_pipeline,
    server_time_limit=False,
)
