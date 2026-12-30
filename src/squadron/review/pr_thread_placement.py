"""Which line a finding's thread goes on, or why it stays in the summary (387 D3).

Pure functions over a finding and the PR's added lines. No host import.
"""

from __future__ import annotations

from enum import StrEnum

from squadron.review.addressed.verification import paths_match
from squadron.review.cited_paths import location_path, location_span
from squadron.review.models import Severity, StructuredFinding
from squadron.review.rounds.changed_lines import CHANGED_LINES_MARGIN, ChangedLines, LineRange


class SummaryOnlyReason(StrEnum):
    """Why a finding has no thread.

    Declaration order is the order counts are printed in: the reasons that hide a
    problem first, then those that are not one (the design's examples read
    ``2 outside-diff, 1 no-location`` and ``1 outside-diff, 1 note``).
    """

    OUTSIDE_DIFF = "outside-diff"
    NO_LOCATION = "no-location"
    NO_LINE = "no-line"
    #: The PR judge answered Skip (390 D7); ``plan_threads`` decides it, not ``place_finding``.
    SKIPPED = "skipped"
    NOTE = "note"
    NOT_A_PROBLEM = "not-a-problem"


type Placement = tuple[str, int]


def place_finding(finding: StructuredFinding, added: ChangedLines) -> Placement | SummaryOnlyReason:
    """``(diff_path, line)`` for the finding's thread, or the reason it has none.

    Applies D3's rows in order. ``location_verified`` is deliberately not read: it is
    checked against the review's working directory, which for ``--no-tools`` is the
    operator's checkout. The diff decides instead.
    """
    level = finding.level
    if level is Severity.PASS:
        return SummaryOnlyReason.NOT_A_PROBLEM
    if level is Severity.NOTE:
        return SummaryOnlyReason.NOTE
    location = finding.location
    cited = location_path(location) if location else None
    if location is None or cited is None:
        return SummaryOnlyReason.NO_LOCATION
    diff_path = matching_diff_path(cited, added)
    if diff_path is None:
        return SummaryOnlyReason.OUTSIDE_DIFF
    span = location_span(location)
    if span is None:
        return SummaryOnlyReason.NO_LINE
    line = _line_for(span, added.ranges.get(diff_path, []))
    return SummaryOnlyReason.OUTSIDE_DIFF if line is None else (diff_path, line)


def matching_diff_path(cited: str, added: ChangedLines) -> str | None:
    """The one diff path ``cited`` names, or ``None`` for zero or several matches."""
    matches = [path for path in added.paths if paths_match(path, cited)]
    return matches[0] if len(matches) == 1 else None


def _line_for(span: tuple[int, int], ranges: list[LineRange]) -> int | None:
    """The first cited line that was added, else the nearest added line within the margin."""
    first, last = span
    overlapping = [max(start, first) for start, end in ranges if max(start, first) <= min(end, last)]
    if overlapping:
        return min(overlapping)
    # (distance, line): the nearest added line of each range, then the closest, earlier on a tie.
    nearest = [(start - last, start) if start > last else (first - end, end) for start, end in ranges]
    within = [candidate for candidate in nearest if candidate[0] <= CHANGED_LINES_MARGIN]
    return min(within)[1] if within else None
