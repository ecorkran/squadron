"""Review-file sections for the round rules (954 D2, D7).

Kept out of ``review/persistence.py``, which is over 1200 lines. Every cell goes through
``review/table_cells.py`` so no row is ever read as a finding when the file is parsed.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from squadron.review.table_cells import table

if TYPE_CHECKING:
    from collections.abc import Sequence

    from squadron.review.rounds.earlier import EarlierFinding
    from squadron.review.rounds.gating_scope import OutsideChange

EARLIER_FINDINGS_HEADING = "## Earlier findings"
EARLIER_FINDINGS_COLUMNS = ("Id", "Severity", "Location", "Title", "Result", "Decided by", "Note")
ROUND_DIFF_LINE = "Round diff: {diff_range}."
EARLIER_FINDINGS_SUMMARY = "**Earlier findings:** carried {carried}, new {new}, closed {closed}"
#: A later round that changed no reviewable file calls no reviewer: this stands where the
#: reviewer's response would be, and is the ``raw_output`` of that round's result.
NO_REVIEWER_CALLED_LINE = "No reviewer was called: the round changed no reviewable file."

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


def earlier_findings_section(round_diff: str | None, earlier: Sequence[EarlierFinding]) -> list[str]:
    """The "Earlier findings" section: the round's diff range, then a table of each result."""
    lines = [EARLIER_FINDINGS_HEADING]
    if round_diff:
        lines.extend(["", ROUND_DIFF_LINE.format(diff_range=round_diff)])
    rows = [
        (
            entry.finding_id,
            entry.severity,
            entry.location,
            entry.title,
            "open" if entry.open else "closed",
            None if entry.screen is None else entry.screen.value,
            entry.note,
        )
        for entry in earlier
    ]
    lines.extend(table(EARLIER_FINDINGS_COLUMNS, rows))
    lines.append("")
    return lines
