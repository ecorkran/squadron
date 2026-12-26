"""``report_usage``: four reports of ``sq stats`` in one tool (slice 483 D2 to D4)."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from enum import StrEnum
from typing import Annotated, Self, cast

from pydantic import Field, model_validator

from squadron.mcp_server.tool_spec import (
    DEFAULT_LIMIT,
    MAX_LIMIT,
    READ_ONLY,
    Directory,
    Document,
    Limit,
    OneOf,
    RunId,
    ToolArguments,
    ToolErrorKind,
    ToolFailure,
    ToolSpec,
    in_thread,
)
from squadron.pipeline.start_failure_kind import StartFailureKind
from squadron.pipeline.state import StateManager
from squadron.review.persistence import REVIEWS_DIR
from squadron.stats.effort_report import slice_effort_report
from squadron.stats.git_history import GitHistoryError, load_history
from squadron.stats.planning_docs import UnknownSliceError
from squadron.stats.report_json import reviews_report_json, run_report_json
from squadron.stats.reviews_report import reviews_usage_report
from squadron.stats.usage_report import RunUsageLoadError, run_usage_report, runs_usage_report


class UsageReport(StrEnum):
    RUN = "run"
    RUNS = "runs"
    REVIEWS = "reviews"
    SLICE = "slice"


class ReportUsageArguments(ToolArguments):
    report: Annotated[UsageReport, OneOf(tuple(UsageReport))]
    run_id: RunId | None = None
    directory: Directory | None = None
    slice: Annotated[
        int | str | None, Field(description="A slice's index; for reviews also its name.")
    ] = None
    pipeline: str | None = None
    limit: Limit | None = None

    @model_validator(mode="after")
    def _fit_the_report(self) -> Self:
        form = _FORMS[self.report]
        given = {
            name
            for name in type(self).model_fields
            if name != "report" and getattr(self, name) is not None
        }
        problems = [f"{name}: the report {self.report} needs it" for name in form.needs - given]
        problems += [
            f"{name}: the report {self.report} does not take it"
            for name in given - form.needs - form.takes
        ]
        if self.slice is not None and not form.slice_names and self.slice_index is None:
            problems.append(f"slice: the report {self.report} takes an index, not '{self.slice}'")
        if problems:
            raise ValueError("; ".join(sorted(problems)))
        return self

    @property
    def slice_index(self) -> int | None:
        text = str(self.slice)
        return int(text) if text.isdecimal() else None


async def _report_usage(arguments: ReportUsageArguments) -> Document:
    usage, omitted = await in_thread(lambda: _usage(arguments), finish_if_cancelled=False)
    return {"report": arguments.report.value, "usage": usage, "omitted": omitted}


def _usage(arguments: ReportUsageArguments) -> tuple[Document, int]:
    """The document of the ``sq stats`` command, and how many of its rows were left out."""
    form = _FORMS[arguments.report]
    try:
        usage = form.build(arguments)
    except RunUsageLoadError as exc:
        missing = exc.missing
        kind = StartFailureKind.RUN_NOT_FOUND if missing else StartFailureKind.RUN_UNREADABLE
        raise ToolFailure(kind, str(exc)) from exc
    except (GitHistoryError, UnknownSliceError) as exc:
        raise ToolFailure(ToolErrorKind.REPORT_FAILED, str(exc)) from exc
    if form.newest is None:
        return usage, 0
    rows = cast("list[Document]", usage["rows"])
    kept = form.newest(rows, arguments.limit or DEFAULT_LIMIT)
    return {**usage, "rows": kept}, len(rows) - len(kept)


def _run(arguments: ReportUsageArguments) -> Document:
    assert arguments.run_id is not None  # the form needs it
    return run_report_json(run_usage_report(arguments.run_id, StateManager()))


def _runs(arguments: ReportUsageArguments) -> Document:
    report = runs_usage_report(
        slice_index=arguments.slice_index, pipeline=arguments.pipeline, state_manager=StateManager()
    )
    return report.to_json_dict()


def _reviews(arguments: ReportUsageArguments) -> Document:
    assert arguments.directory is not None  # the form needs it
    slice_filter = None if arguments.slice is None else str(arguments.slice)
    return reviews_report_json(reviews_usage_report(arguments.directory / REVIEWS_DIR, slice_filter))


def _slice(arguments: ReportUsageArguments) -> Document:
    assert arguments.directory is not None and arguments.slice_index is not None  # needed
    report = slice_effort_report(
        arguments.slice_index,
        project_root=arguments.directory,
        history=load_history(arguments.directory),
        state_manager=StateManager(),
    )
    return report.to_json_dict()


def _first(rows: list[Document], limit: int) -> list[Document]:
    return rows[:limit]


def _last(rows: list[Document], limit: int) -> list[Document]:
    return rows[-limit:]


def _latest_dates(rows: list[Document], limit: int) -> list[Document]:
    """Newest first; the report itself is in the order of the file names. Undated rows last."""
    return sorted(rows, key=lambda row: str(row["date"] or ""), reverse=True)[:limit]


@dataclass(frozen=True)
class _Form:
    """What one report needs, what else it takes, and how it is made."""

    build: Callable[[ReportUsageArguments], Document]
    needs: frozenset[str] = frozenset()
    takes: frozenset[str] = frozenset()
    slice_names: bool = False
    #: Picks the newest rows. ``None`` for a report that has none and takes no ``limit``.
    newest: Callable[[list[Document], int], list[Document]] | None = None


_FORMS = {
    UsageReport.RUN: _Form(_run, needs=frozenset({"run_id"}), takes=frozenset({"limit"}), newest=_last),
    UsageReport.RUNS: _Form(_runs, takes=frozenset({"pipeline", "slice", "limit"}), newest=_first),
    UsageReport.REVIEWS: _Form(
        _reviews,
        needs=frozenset({"directory"}),
        takes=frozenset({"slice", "limit"}),
        slice_names=True,
        newest=_latest_dates,
    ),
    UsageReport.SLICE: _Form(_slice, needs=frozenset({"directory", "slice"})),
}


REPORT_USAGE = ToolSpec(
    name="report_usage",
    details=(
        "report run: each action of one run; needs run_id. report runs: one row per run of every "
        "project on this machine; pipeline and slice narrow it. report reviews: the reviews saved "
        "in the project at directory that no run made; slice narrows it. report slice: planned "
        "and actual effort of one slice; needs directory, the project's root, and slice. limit "
        f"(default {DEFAULT_LIMIT}, at most {MAX_LIMIT}) keeps the newest rows and omitted counts "
        "the rest; the totals cover all of them. The report slice takes no limit."
    ),
    arguments=ReportUsageArguments,
    output_keys=("report", "usage", "omitted"),
    hints=READ_ONLY,
    run=_report_usage,
)
