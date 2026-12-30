"""The tally, the window and pooling (slice 427 D5), on a fake source."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import UTC, datetime, timedelta
from pathlib import Path

from squadron.stats.defect_attribution import ProjectAttribution, WriterRow, attribute, pool
from squadron.stats.defect_git import DefectCommit

HEAD = datetime(2026, 6, 1, tzinfo=UTC)
WINDOW = 30


def _commit(
    sha: str, days_before_head: float, writer: str, lines: int, fix: bool = False
) -> DefectCommit:
    return DefectCommit(
        sha=sha,
        parent="p",
        authored_at=HEAD - timedelta(days=days_before_head),
        writer=writer,
        is_fix=fix,
        lines_added=lines,
    )


@dataclass
class FakeSource:
    log: list[DefectCommit]
    blamed: dict[str, list[str]] = field(default_factory=lambda: {})

    def commits(self) -> list[DefectCommit]:
        return self.log

    def fixed_lines(self, fix: DefectCommit) -> list[str]:
        return self.blamed.get(fix.sha, [])


def _attribute(source: FakeSource) -> ProjectAttribution:
    return attribute(source, name="p", path=Path("/p"), head_date=HEAD, window_days=WINDOW)


def _row(project: ProjectAttribution, writer: str) -> WriterRow:
    return next(row for row in project.writers if row.writer == writer)


def test_window_boundary_and_too_recent_lines() -> None:
    source = FakeSource(
        [
            _commit("old", 100, "a", 100),
            _commit("fix-in", 70, "x", 0, fix=True),  # exactly 30 days after "old"
            _commit("fix-late", 60, "x", 0, fix=True),  # 40 days after: fixed, not in window
            _commit("new", 5, "a", 50),
        ],
        {"fix-in": ["old", "old"], "fix-late": ["old"]},
    )
    row = _row(_attribute(source), "a")
    assert (row.lines_written, row.matured_lines, row.lines_too_recent) == (150, 100, 50)
    assert (row.lines_fixed, row.lines_fixed_in_window) == (3, 2)
    assert row.rate_per_1k == 20.0


def test_unknown_sha_is_not_charged() -> None:
    source = FakeSource(
        [_commit("old", 100, "a", 10), _commit("fix", 90, "x", 0, fix=True)],
        {"fix": ["merge-sha", "old"]},
    )
    assert _row(_attribute(source), "a").lines_fixed == 1


def test_project_without_fix_commits_has_no_rate_and_adds_none_to_pool() -> None:
    no_fixes = _attribute(FakeSource([_commit("c", 100, "a", 1000)]))
    with_fixes = _attribute(
        FakeSource([_commit("c2", 100, "a", 100), _commit("f", 90, "x", 0, fix=True)], {"f": ["c2"]})
    )
    assert _row(no_fixes, "a").rate_per_1k is None
    pooled = next(row for row in pool([no_fixes, with_fixes]) if row.writer == "a")
    assert pooled.lines_written == 1100
    assert pooled.rate_per_1k == 10.0


def test_rows_ordered_by_lines_written() -> None:
    project = _attribute(FakeSource([_commit("s", 50, "small", 1), _commit("b", 50, "big", 9)]))
    assert [row.writer for row in project.writers] == ["big", "small"]
