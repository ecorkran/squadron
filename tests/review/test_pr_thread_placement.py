"""Placement of a finding on an added line, or the reason it stays in the summary (387 D3)."""

from __future__ import annotations

import pytest

from squadron.review.cited_paths import UNVERIFIED_LOCATION
from squadron.review.models import Severity, StructuredFinding
from squadron.review.pr_thread_placement import SummaryOnlyReason, place_finding
from squadron.review.rounds.changed_lines import ChangedLines, parse_hunk_headers

PATH = "src/foo.py"


def _finding(
    location: str | None, severity: str = "concern", *, verified: bool | None = None
) -> StructuredFinding:
    return StructuredFinding(
        id="F001",
        severity=severity,
        category="logic",
        summary="s",
        location=location,
        location_verified=verified,
    )


def _added(*ranges: tuple[int, int], path: str = PATH) -> ChangedLines:
    return ChangedLines(paths=frozenset({path}), ranges={path: list(ranges)})


def test_cited_range_with_one_added_line_places_on_it() -> None:
    assert place_finding(_finding(f"{PATH}:40-50"), _added((44, 44))) == (PATH, 44)


def test_first_cited_added_line_wins() -> None:
    assert place_finding(_finding(f"{PATH}:40-50"), _added((42, 43), (46, 47))) == (PATH, 42)


def test_two_below_the_last_added_line_places_on_that_line() -> None:
    assert place_finding(_finding(f"{PATH}:46"), _added((40, 44))) == (PATH, 44)


def test_ten_away_is_outside_the_diff() -> None:
    result = place_finding(_finding(f"{PATH}:54"), _added((40, 44)))
    assert result is SummaryOnlyReason.OUTSIDE_DIFF


def test_nearest_wins_and_an_earlier_line_wins_a_tie() -> None:
    assert place_finding(_finding(f"{PATH}:20"), _added((10, 18), (22, 30))) == (PATH, 18)


def test_line_next_to_a_deletion_only_hunk_is_outside_the_diff() -> None:
    diff = f"--- a/{PATH}\n+++ b/{PATH}\n@@ -50,2 +49,0 @@\n-x\n-y\n"
    added = ChangedLines(paths=frozenset({PATH}), ranges=parse_hunk_headers(diff, added_only=True))
    assert place_finding(_finding(f"{PATH}:49"), added) is SummaryOnlyReason.OUTSIDE_DIFF


def test_ambiguous_suffix_path_is_outside_the_diff() -> None:
    added = ChangedLines(
        paths=frozenset({"src/foo.py", "lib/foo.py"}),
        ranges={"src/foo.py": [(1, 5)], "lib/foo.py": [(1, 5)]},
    )
    assert place_finding(_finding("foo.py:2"), added) is SummaryOnlyReason.OUTSIDE_DIFF


def test_path_with_no_hunk_is_outside_the_diff() -> None:
    added = ChangedLines(paths=frozenset({PATH}))
    assert place_finding(_finding(f"{PATH}:3"), added) is SummaryOnlyReason.OUTSIDE_DIFF


def test_the_diffs_path_is_used_not_the_cited_one() -> None:
    assert place_finding(_finding("foo.py:2"), _added((1, 5))) == (PATH, 2)


def test_severity_floor() -> None:
    added = _added((1, 5))
    assert place_finding(_finding(f"{PATH}:2", "pass"), added) is SummaryOnlyReason.NOT_A_PROBLEM
    assert place_finding(_finding(f"{PATH}:2", "note"), added) is SummaryOnlyReason.NOTE
    assert place_finding(_finding(f"{PATH}:2", "fail"), added) == (PATH, 2)


def test_symbol_anchor_has_no_line() -> None:
    assert place_finding(_finding(f"{PATH}#bar"), _added((1, 5))) is SummaryOnlyReason.NO_LINE


@pytest.mark.parametrize("location", [None, UNVERIFIED_LOCATION, ""])
def test_no_usable_location(location: str | None) -> None:
    assert place_finding(_finding(location), _added((1, 5))) is SummaryOnlyReason.NO_LOCATION


def test_an_unverified_citation_flag_does_not_block_placement() -> None:
    assert place_finding(_finding(f"{PATH}:2", verified=False), _added((1, 5))) == (PATH, 2)


def test_level_maps_each_severity_and_rejects_an_unknown_one() -> None:
    for name, member in (
        ("pass", Severity.PASS),
        ("note", Severity.NOTE),
        ("concern", Severity.CONCERN),
        ("fail", Severity.FAIL),
    ):
        assert _finding(None, name).level is member
    with pytest.raises(ValueError):
        _ = _finding(None, "bogus").level
