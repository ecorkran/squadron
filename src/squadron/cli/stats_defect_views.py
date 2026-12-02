"""The tables for ``sq stats defects`` (slice 427 Implementation Details)."""

from __future__ import annotations

from rich.console import Console
from rich.text import Text

from squadron.cli.columns import Column, available_width, render_rows
from squadron.cli.run_views import print_lines
from squadron.stats.defect_attribution import DefectReport, ProjectAttribution, WriterRow

POOLED_TITLE = "All projects"
NO_RATE = "n/a"
NO_FIX_COMMITS = "no fix commits, so no rate"


def _columns(window_days: int) -> list[Column]:
    return [
        Column("Writer", shrinkable=True),
        Column("Commits", shrinkable=False),
        Column("Written", shrinkable=False),
        Column("Fixed", shrinkable=False),
        Column(f"Fixed ≤{window_days}d", shrinkable=False),
        Column(f"Per 1k ≤{window_days}d", shrinkable=False),
        Column("Too recent", shrinkable=False),
    ]


def render_defects_report(report: DefectReport, console: Console) -> None:
    for project in report.projects:
        console.print(Text(_project_header(project, report.window_days)))
        _render_rows(project.writers, report.window_days, console)
    if len(report.projects) > 1:
        console.print(Text(f"{POOLED_TITLE}: window {report.window_days} days"))
        _render_rows(report.pooled, report.window_days, console)
    for line in report.caveats:
        console.print(Text(line))


def _project_header(project: ProjectAttribution, window_days: int) -> str:
    fixes = f"{project.fix_commits} fix commits" if project.fix_commits else NO_FIX_COMMITS
    return (
        f"{project.name}: {project.commits} commits, {fixes}, "
        f"window {window_days} days to {project.head_date.date().isoformat()}"
    )


def _render_rows(rows: list[WriterRow], window_days: int, console: Console) -> None:
    console.print()
    cells = [[Text(cell) for cell in _cells(row)] for row in rows]
    print_lines(render_rows(_columns(window_days), cells, available=available_width(console)), console)
    console.print()


def _cells(row: WriterRow) -> list[str]:
    rate = NO_RATE if row.rate_per_1k is None else f"{row.rate_per_1k:.1f}"
    return [
        row.writer,
        str(row.commits),
        str(row.lines_written),
        str(row.lines_fixed),
        str(row.lines_fixed_in_window),
        rate,
        str(row.lines_too_recent),
    ]
