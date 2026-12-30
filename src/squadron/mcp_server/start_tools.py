"""The tools that start a run or a review in the background (slice 483 D2, D3, D6, D9; 484 D9)."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Annotated, Self

from pydantic import AfterValidator, Field, model_validator

from squadron.mcp_server.sq_command import run_start
from squadron.mcp_server.tool_spec import (
    JUDGE_MODEL_TEXT,
    STARTS_A_RUN,
    Directory,
    Document,
    NonBlank,
    OneOf,
    RunId,
    ToolArguments,
    ToolFailure,
    ToolSpec,
    in_thread,
)
from squadron.pipeline.background_review import ReviewType
from squadron.pipeline.batch_report import ItemDecision
from squadron.pipeline.recorded_directory import (
    RecordedRunError,
    load_recorded_run,
    recorded_directory,
)
from squadron.pipeline.state import StateManager

#: Not a ``type`` statement, which would put a ``$ref`` into the published schema.
ParamValue = str | int | float | bool

#: The keys of 482's start document.
_START_KEYS = (
    "kind",
    "started",
    "run_id",
    "pipeline",
    "resumed",
    "review",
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
        "a second run beside it. A pipeline can change files, commit and merge in directory. "
        f"{JUDGE_MODEL_TEXT}"
    ),
    arguments=StartPipelineArguments,
    output_keys=_START_KEYS,
    hints=STARTS_A_RUN,
    run=_start_pipeline,
    server_time_limit=False,
)


class ResumeRunArguments(ToolArguments):
    run_id: RunId
    instructions: Annotated[
        NonBlank | None,
        Field(description="The answer, for an option whose argument is --instructions."),
    ] = None
    decision: Annotated[
        Annotated[ItemDecision, OneOf((ItemDecision.ACCEPT,))] | None,
        Field(description="For an option whose argument is --decision."),
    ] = None
    max_cost_usd: MaxCostUsd | None = None


async def _resume_run(arguments: ResumeRunArguments) -> Document:
    # ``sq`` reads the project's ``.env`` where it starts, so it starts in the run's directory.
    directory = await in_thread(lambda: _directory_of(arguments.run_id), finish_if_cancelled=False)
    options = [f"--resume={arguments.run_id}"]
    if arguments.instructions is not None:
        options.append(f"--instructions={arguments.instructions}")
    if arguments.decision is not None:
        options.append(f"--decision={arguments.decision}")
    return await run_start(
        ["run", "--background", *options, *_max_cost(arguments.max_cost_usd)], directory
    )


def _directory_of(run_id: str) -> Path:
    try:
        return recorded_directory(load_recorded_run(run_id, StateManager()))
    except RecordedRunError as exc:
        raise ToolFailure(exc.kind, str(exc)) from exc


RESUME_RUN = ToolSpec(
    name="resume_run",
    details=(
        f"{_AFTER_A_START} Use one of the resume_options that check_run or list_runs gives: "
        "instructions for the argument --instructions, decision for --decision, neither for a "
        "plain resume. An option with --flagged or needs_terminal cannot be run here. The run "
        "goes on in its own directory, with what it has already done kept. max_cost_usd replaces "
        "the run's cap."
    ),
    arguments=ResumeRunArguments,
    output_keys=_START_KEYS,
    hints=STARTS_A_RUN,
    run=_resume_run,
    server_time_limit=False,
)


@dataclass(frozen=True)
class _Takes:
    """What ``sq review`` takes for one type, beside what every type has."""

    options: tuple[str, ...] = ()
    needs_target: bool = False


#: By type; the arguments' names are those of the options.
_REVIEWS = {
    ReviewType.SLICE: _Takes(("against",), needs_target=True),
    ReviewType.TASKS: _Takes(("against",), needs_target=True),
    ReviewType.ARCH: _Takes(needs_target=True),
    ReviewType.CODE: _Takes(("diff",)),
    ReviewType.PR: _Takes(("post", "inline")),  # sq says itself that it needs a target
}
#: The arguments that not every type has.
_OWN_OPTIONS = ("against", "diff", "post", "inline")


class StartReviewArguments(ToolArguments):
    directory: Directory
    review_type: Annotated[ReviewType, OneOf(tuple(ReviewType))]
    target: Annotated[
        NonBlank | None,
        Field(
            description="A slice number, for arch an initiative number; the path of a document; "
            "or a pull request, by number or URL."
        ),
    ] = None
    against: Annotated[
        NonBlank | None,
        Field(description="slice and tasks: the parent document, when target is a path."),
    ] = None
    diff: Annotated[NonBlank | None, Field(description="code: a git ref or range.")] = None
    model: Annotated[NonBlank | None, Field(description="A model alias or a recipe.")] = None
    post: Annotated[bool, Field(description="pr: publish the review on the pull request.")] = False
    inline: Annotated[
        bool, Field(description="pr: with post, also publish the findings beside the code.")
    ] = False

    @model_validator(mode="after")
    def _fit_the_type(self) -> Self:
        takes = _REVIEWS[self.review_type]
        # ``post: false`` asks for nothing, so it is no mistake for any type.
        given = [name for name in _OWN_OPTIONS if getattr(self, name)]
        if unused := [name for name in given if name not in takes.options]:
            raise ValueError(f"a review of type {self.review_type} has no {', '.join(unused)}")
        if takes.needs_target and self.target is None:
            raise ValueError(f"a review of type {self.review_type} needs a target")
        return self


async def _start_review(arguments: StartReviewArguments) -> Document:
    named = {"against": arguments.against, "diff": arguments.diff, "model": arguments.model}
    options = [f"--{name}={value}" for name, value in named.items() if value is not None]
    options += [f"--{name}" for name in ("post", "inline") if getattr(arguments, name) is True]
    # After ``--`` a target cannot be read as an option, such as one that posts.
    positional = [] if arguments.target is None else [arguments.target]
    return await run_start(
        ["review", arguments.review_type.value, "--background", *options, "--", *positional],
        arguments.directory,
    )


START_REVIEW = ToolSpec(
    name="start_review",
    details=(
        "The call returns when the review has started, not when it ends; follow it with check_run, "
        "which then names the saved file for read_review. The file replaces that of an earlier "
        "review of the same target. slice, tasks and arch need a target; code reviews a slice's "
        "changes or a diff; pr needs a pull request as its target. post publishes the review to "
        "the pull request under the user's account: set it only when the user asked for that. "
        "While a review of the target is going on, the error review_running names it."
    ),
    arguments=StartReviewArguments,
    output_keys=_START_KEYS,
    hints=STARTS_A_RUN,
    run=_start_review,
    server_time_limit=False,
)
