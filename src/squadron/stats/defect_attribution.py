"""Charge lines changed by fix commits to the writers of those lines (slice 427 D5).

``attribute`` reads one repository through a ``DefectSource`` and tallies per writer;
``pool`` sums projects. Rates are computed here, once, so the table and ``--json`` agree.
"""

from __future__ import annotations

from collections import defaultdict
from collections.abc import Callable, Iterable
from dataclasses import dataclass
from datetime import datetime, timedelta
from pathlib import Path
from typing import Protocol

from squadron.stats.defect_git import DefectCommit
from squadron.stats.json_support import to_json_dict

LINES_PER_RATE = 1000
CAVEATS = (
    "Observational: writers had different work at different times.",
    "Moved code counts as written by the commit that moved it.",
    "Tests, documents and data files are not counted.",
    "A line deleted by a non-fix commit inside the window stays in the written count.",
)


class DefectSource(Protocol):
    def commits(self) -> list[DefectCommit]: ...

    def fixed_lines(self, fix: DefectCommit) -> list[str]: ...


@dataclass(frozen=True)
class WriterRow:
    writer: str
    commits: int  # commits that add at least one counted line
    lines_written: int
    lines_fixed: int
    lines_fixed_in_window: int  # of matured lines, fixed within the window
    matured_lines: int
    lines_too_recent: int
    rate_per_1k: float | None  # None: no matured lines, or no fix commit to measure by


@dataclass(frozen=True)
class ProjectAttribution:
    name: str
    path: Path
    head_date: datetime
    commits: int
    fix_commits: int
    writers: list[WriterRow]


@dataclass(frozen=True)
class DefectReport:
    window_days: int
    projects: list[ProjectAttribution]
    pooled: list[WriterRow]
    caveats: tuple[str, ...] = CAVEATS

    def to_json_dict(self) -> dict[str, object]:
        return to_json_dict(self)


@dataclass
class _Tally:
    commits: int = 0
    lines_written: int = 0
    lines_fixed: int = 0
    lines_fixed_in_window: int = 0
    matured_lines: int = 0
    lines_too_recent: int = 0
    rated_lines: int = 0  # matured lines in projects that have fix commits

    def add(self, row: WriterRow, project_has_fixes: bool) -> None:
        self.commits += row.commits
        self.lines_written += row.lines_written
        self.lines_fixed += row.lines_fixed
        self.lines_fixed_in_window += row.lines_fixed_in_window
        self.matured_lines += row.matured_lines
        self.lines_too_recent += row.lines_too_recent
        if project_has_fixes:
            self.rated_lines += row.matured_lines


def attribute(
    source: DefectSource,
    *,
    name: str,
    path: Path,
    head_date: datetime,
    window_days: int,
    on_fix_count: Callable[[int], None] | None = None,
) -> ProjectAttribution:
    """Tally one repository: lines written per writer, and lines later fixed."""
    commits = source.commits()
    by_sha = {commit.sha: commit for commit in commits}
    fixes = [commit for commit in commits if commit.is_fix]
    if on_fix_count is not None:
        on_fix_count(len(fixes))
    window = timedelta(days=window_days)
    cutoff = head_date - window
    tallies: defaultdict[str, _Tally] = defaultdict(_Tally)
    for commit in commits:
        if commit.lines_added == 0:
            continue
        tally = tallies[commit.writer]
        tally.commits += 1
        tally.lines_written += commit.lines_added
        if commit.authored_at <= cutoff:
            tally.matured_lines += commit.lines_added
        else:
            tally.lines_too_recent += commit.lines_added
    for fix in fixes:
        for sha in source.fixed_lines(fix):
            written = by_sha.get(sha)
            if written is None or sha == fix.sha:
                continue  # a merge commit wrote it: no writer to charge
            tally = tallies[written.writer]
            tally.lines_fixed += 1
            if written.authored_at <= cutoff and fix.authored_at - written.authored_at <= window:
                tally.lines_fixed_in_window += 1
    has_fixes = bool(fixes)
    rows = [
        _row(writer, tally, tally.matured_lines if has_fixes else 0)
        for writer, tally in tallies.items()
    ]
    return ProjectAttribution(name, path, head_date, len(commits), len(fixes), _ordered(rows))


def pool(projects: Iterable[ProjectAttribution]) -> list[WriterRow]:
    """Writer rows summed across projects; a project with no fix commit adds no rate."""
    tallies: defaultdict[str, _Tally] = defaultdict(_Tally)
    for project in projects:
        for row in project.writers:
            tallies[row.writer].add(row, project.fix_commits > 0)
    return _ordered([_row(writer, tally, tally.rated_lines) for writer, tally in tallies.items()])


def build_report(projects: list[ProjectAttribution], window_days: int) -> DefectReport:
    return DefectReport(window_days=window_days, projects=projects, pooled=pool(projects))


def _row(writer: str, tally: _Tally, rated_lines: int) -> WriterRow:
    rate = LINES_PER_RATE * tally.lines_fixed_in_window / rated_lines if rated_lines else None
    return WriterRow(
        writer=writer,
        commits=tally.commits,
        lines_written=tally.lines_written,
        lines_fixed=tally.lines_fixed,
        lines_fixed_in_window=tally.lines_fixed_in_window,
        matured_lines=tally.matured_lines,
        lines_too_recent=tally.lines_too_recent,
        rate_per_1k=rate,
    )


def _ordered(rows: list[WriterRow]) -> list[WriterRow]:
    return sorted(rows, key=lambda row: (-row.lines_written, row.writer))
