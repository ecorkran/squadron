"""Review-file sections for the round rules (954 D2, D7).

Kept out of ``review/persistence.py``, which is over 1200 lines. Every cell goes through
``review/table_cells.py`` so no row is ever read as a finding when the file is parsed.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from squadron.review.table_cells import table

if TYPE_CHECKING:
    from squadron.review.rounds.gating_scope import OutsideChange

OUTSIDE_CHANGE_HEADING = "## Outside the change"
OUTSIDE_CHANGE_COLUMNS = ("Reason", "Severity", "Category", "Location", "Title")
VERDICT_BEFORE_LINE = "Verdict before these findings were moved: {verdict}."


def outside_change_cells(outside: OutsideChange) -> list[tuple[str, str, str | None, str | None, str]]:
    """One row per moved finding, in the order of ``OUTSIDE_CHANGE_COLUMNS``."""
    return [
        (
            entry.reason.value,
            entry.finding.severity.value,
            entry.finding.category,
            entry.finding.location,
            entry.finding.title,
        )
        for entry in outside.findings
    ]


def outside_change_section(outside: OutsideChange) -> list[str]:
    """The "Outside the change" section: the verdict line when the move lowered it, a table."""
    lines = [OUTSIDE_CHANGE_HEADING]
    if outside.verdict_before is not None:
        lines.extend(["", VERDICT_BEFORE_LINE.format(verdict=outside.verdict_before.value)])
    lines.extend(table(OUTSIDE_CHANGE_COLUMNS, outside_change_cells(outside)))
    lines.append("")
    return lines
