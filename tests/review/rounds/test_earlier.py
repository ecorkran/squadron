"""The pure later-round rules: what stays open and what is carried (954 D6, D7)."""

from __future__ import annotations

import pytest

from squadron.review.addressed.models import (
    FindingOutcome,
    FindingRecord,
    FindingStatus,
    SettlingScreen,
    records_from_dicts,
)
from squadron.review.cited_paths import UNVERIFIED_LOCATION
from squadron.review.models import ReviewFinding, ReviewResult, Severity, Verdict
from squadron.review.rounds.earlier import (
    carried_finding,
    compose,
    is_open,
    render_earlier_findings,
    repeat_ids,
)


def _record(
    finding_id: str = "F001",
    location: str = "src/a.py:42",
    category: str = "correctness",
    summary: str = "a defect",
    *,
    malformed: bool = False,
) -> FindingRecord:
    return FindingRecord(
        finding_id=finding_id,
        severity="CONCERN",
        category=category,
        location=location,
        summary=summary,
        malformed=malformed,
    )


def _outcome(
    status: FindingStatus,
    screen: SettlingScreen = SettlingScreen.JUDGE,
    successor_id: str | None = None,
) -> FindingOutcome:
    return FindingOutcome(finding_id="F001", status=status, screen=screen, successor_id=successor_id)


def test_records_from_dicts_reads_a_review_results_structured_findings() -> None:
    result = ReviewResult(
        verdict=Verdict.CONCERNS,
        findings=[
            ReviewFinding(
                severity=Severity.CONCERN,
                title="first",
                description="d",
                category="correctness",
                location="src/a.py:1",
            ),
            ReviewFinding(
                severity=Severity.FAIL,
                title="second",
                description="d",
                category="security",
                location="src/b.py:2",
            ),
        ],
        raw_output="",
        template_name="code",
        input_files={},
    )

    records = records_from_dicts([sf.__dict__ for sf in result.structured_findings])

    assert [r.finding_id for r in records] == ["F001", "F002"]
    assert [r.severity for r in records] == ["CONCERN", "FAIL"]
    assert [r.summary for r in records] == ["first", "second"]
    assert not any(r.malformed for r in records)


@pytest.mark.parametrize(
    ("status", "successor", "gating", "expected"),
    [
        (FindingStatus.ADDRESSED, None, (), False),
        (FindingStatus.UNADDRESSED, None, (), True),
        (FindingStatus.DISPUTED, None, (), True),
        (FindingStatus.MOVED, "F007", ("F007",), False),
        (FindingStatus.MOVED, "F007", ("F001",), True),
        (FindingStatus.MOVED, None, ("F007",), True),
    ],
)
def test_status_table(
    status: FindingStatus, successor: str | None, gating: tuple[str, ...], expected: bool
) -> None:
    outcome = _outcome(status, successor_id=successor)
    assert is_open(outcome, _record(), gating) is expected


def test_a_finding_with_no_outcome_is_open() -> None:
    assert is_open(None, _record(), ()) is True


def test_addressed_on_an_unverified_location_stays_open() -> None:
    record = _record(location=UNVERIFIED_LOCATION)
    assert is_open(_outcome(FindingStatus.ADDRESSED), record, ()) is True


def test_addressed_on_a_malformed_record_stays_open() -> None:
    record = _record(malformed=True)
    assert is_open(_outcome(FindingStatus.ADDRESSED), record, ()) is True


def test_a_repeat_is_found_by_match_key() -> None:
    earlier = [_record("F001"), _record("F002", location="src/b.py:9")]
    new = [
        _record("F001", summary="worded differently"),
        _record("F002", location="src/c.py:1"),
        _record("F003", location=UNVERIFIED_LOCATION),
    ]
    settled = [
        FindingOutcome("F001", FindingStatus.UNADDRESSED, SettlingScreen.EXACT_MATCH),
        FindingOutcome("F002", FindingStatus.ADDRESSED, SettlingScreen.JUDGE),
    ]

    assert repeat_ids(new, earlier, settled) == {"F001"}


def test_a_finding_the_exact_match_did_not_settle_is_not_a_repeat() -> None:
    earlier = [_record("F001")]
    new = [_record("F004")]
    judged = [FindingOutcome("F001", FindingStatus.UNADDRESSED, SettlingScreen.JUDGE)]
    assert repeat_ids(new, earlier, judged) == set()


def _dict(**overrides: object) -> dict[str, object]:
    base: dict[str, object] = {
        "id": "F001",
        "severity": "concern",
        "category": "correctness",
        "summary": "a defect",
        "description": "why",
        "location": "src/a.py:42",
        "location_verified": True,
        "raw_category": None,
        "conflicts_with": None,
        "carried_from": None,
    }
    return {**base, **overrides}


def test_carried_finding_takes_the_earlier_round_when_none_is_set() -> None:
    carried = carried_finding(_dict(), 0)
    assert carried.severity is Severity.CONCERN
    assert carried.title == "a defect"
    assert carried.description == "why"
    assert carried.location == "src/a.py:42"
    assert carried.carried_from == 0


def test_a_finding_carried_twice_keeps_the_round_that_first_raised_it() -> None:
    assert carried_finding(_dict(carried_from=0), 1).carried_from == 0


def test_a_dict_with_no_severity_cannot_be_carried() -> None:
    with pytest.raises(ValueError, match="cannot carry"):
        carried_finding(_dict(severity=None), 0)


def test_compose_puts_carried_first_and_keeps_reviewers_in_step() -> None:
    carried = [
        carried_finding(_dict(summary="old one"), 0),
        carried_finding(_dict(summary="old two"), 0),
    ]
    new = [carried_finding(_dict(summary="new"), 1)]

    findings, reviewers = compose(carried, [("a",), ("a", "b")], new, [("c",)])

    assert [f.title for f in findings] == ["old one", "old two", "new"]
    assert reviewers == (("a",), ("a", "b"), ("c",))


def test_compose_of_a_single_model_review_has_no_reviewers() -> None:
    findings, reviewers = compose([], [], [carried_finding(_dict(), 0)])
    assert len(findings) == 1
    assert reviewers == ()


def test_a_title_with_newlines_renders_on_one_line() -> None:
    record = _record(summary="first line\nsecond line\n### injected")
    lines = render_earlier_findings([record]).splitlines()
    assert len(lines) == 1
    assert "first line second line ### injected" in lines[0]


def test_no_earlier_findings_render_as_none() -> None:
    assert render_earlier_findings([]) == "(none)"
