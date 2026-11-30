"""Labeling, rendering, parsing and merging duplicate findings (slice 435, D5-D7)."""

from __future__ import annotations

import asyncio
from pathlib import Path

import pytest

from squadron.metrology.recipe_review_models import DedupeMember
from squadron.recipes.comb_call import StageModel
from squadron.recipes.dedupe import (
    DedupeReplyError,
    call_dedupe,
    label_findings,
    merge_group,
    parse_groups,
    render_labeled_findings,
)
from squadron.review.models import ReviewFinding, Severity
from squadron.review.templates import load_template
from tests.recipes.support import ScriptedReviewCall, recall_finding, review_result

DEDUPE_TEMPLATE = Path(__file__).resolve().parents[2] / "src/squadron/data/templates/dedupe.yaml"
#: Two run-1 findings and two run-2 findings.
LABELS = {
    "A1": DedupeMember(repeat=1, finding_id="F1"),
    "A2": DedupeMember(repeat=1, finding_id="F2"),
    "B1": DedupeMember(repeat=2, finding_id="F1"),
    "B2": DedupeMember(repeat=2, finding_id="F2"),
}


def test_labels_are_per_run_in_order() -> None:
    labeled = label_findings([recall_finding(1), recall_finding(2)], [recall_finding(1)])
    assert [(item.label, item.member) for item in labeled] == [
        ("A1", DedupeMember(repeat=1, finding_id="F1")),
        ("A2", DedupeMember(repeat=1, finding_id="F2")),
        ("B1", DedupeMember(repeat=2, finding_id="F1")),
    ]


def test_render_is_the_measured_block_format() -> None:
    finding = recall_finding(1, "FAIL").model_copy(update={"description": "two\n  lines  here"})
    no_location = recall_finding(2).model_copy(update={"location": None})
    text = render_labeled_findings(label_findings([finding], [no_location]))
    assert text == (
        "A1 [FAIL] finding 1\n  location: src/app.py:1\n  two lines here\n"
        "\n"
        "B1 [CONCERN] finding 2\n  location: None\n  text 2\n"
    )


@pytest.mark.parametrize(
    ("reply", "groups"),
    [
        ('{"groups": []}', ()),
        ('Here: {"groups": [["A1", "B2"]]} done', (("A1", "B2"),)),
        ('{"groups": [["A1", "A2", "B1"]]}', (("A1", "A2", "B1"),)),
        ('{"groups": [["A1", "B1"], ["A2", "B2"]]}', (("A1", "B1"), ("A2", "B2"))),
    ],
)
def test_valid_groups(reply: str, groups: tuple[tuple[str, ...], ...]) -> None:
    assert parse_groups(reply, LABELS) == groups


@pytest.mark.parametrize(
    ("reply", "reason"),
    [
        ("no json here", "no JSON object"),
        ('{"groups": [["A1", "B1"]', "no JSON object"),
        ('{"groups": [["A1" "B1"]]}', "not a groups object"),
        ('{"pairs": []}', "groups: Field required"),
        ('{"groups": "A1"}', "groups: Input should be a valid array"),
        ('{"groups": [["A1", 2]]}', "groups.0.1: Input should be a valid string"),
        ('{"groups": [["A1", "B9"]]}', "B9 names no finding"),
        ('{"groups": [["A1", "B1"], ["A1", "B2"]]}', "A1 is in two groups"),
        ('{"groups": [["A1", "A1", "B1"]]}', "A1 is in two groups or twice in one"),
        ('{"groups": [["A1"]]}', "fewer than two labels"),
        ('{"groups": [["A1", "A2"]]}', "one run only"),
    ],
)
def test_each_unusable_reply_names_its_failure(reply: str, reason: str) -> None:
    with pytest.raises(DedupeReplyError) as raised:
        parse_groups(reply, LABELS)
    assert reason in raised.value.reason


def _finding(title: str, severity: Severity, location: str) -> ReviewFinding:
    return ReviewFinding(severity=severity, title=title, description=f"{title} text", location=location)


SOURCES = {
    1: {
        "F1": _finding("one-a", Severity.CONCERN, "a.md:1"),
        "F2": _finding("one-b", Severity.CONCERN, "a.md:2"),
    },
    2: {
        "F1": _finding("two-a", Severity.FAIL, "a.md:3"),
        "F2": _finding("two-b", Severity.CONCERN, "a.md:4"),
    },
}


def test_higher_severity_wins_across_runs() -> None:
    group = [LABELS["A1"], LABELS["B1"]]
    merged = merge_group(group, SOURCES)
    assert merged.title == "two-a"
    assert merged.severity is Severity.FAIL
    assert merged.location == "a.md:3"
    assert merged.description == 'two-a text\n\nAlso raised in run 1: "one-a" (a.md:1)'


def test_a_tie_goes_to_run_one() -> None:
    merged = merge_group([LABELS["B2"], LABELS["A2"]], SOURCES)
    assert merged.title == "one-b"
    assert merged.description.endswith('Also raised in run 2: "two-b" (a.md:4)')


def test_within_one_run_the_earlier_finding_wins_and_lines_follow_member_order() -> None:
    merged = merge_group([LABELS["A2"], LABELS["B2"], LABELS["A1"]], SOURCES)
    assert merged.title == "one-a"
    assert merged.description == (
        'one-a text\n\nAlso raised in run 1: "one-b" (a.md:2)\nAlso raised in run 2: "two-b" (a.md:4)'
    )


def _tagged_sources(*tagged: str, fail: tuple[str, ...]) -> dict[int, dict[str, ReviewFinding]]:
    """The four labeled findings; *fail* are FAIL, *tagged* name ``<label>.md``."""
    sources: dict[int, dict[str, ReviewFinding]] = {1: {}, 2: {}}
    for label, member in LABELS.items():
        severity = Severity.FAIL if label in fail else Severity.CONCERN
        finding = _finding(label, severity, "a.md:1")
        finding.conflicts_with = f"{label}.md" if label in tagged else None
        sources[member.repeat][member.finding_id] = finding
    return sources


@pytest.mark.parametrize(
    ("tagged", "fail", "group", "expected"),
    [
        pytest.param(
            ("B1",), ("A1", "B1"), ("A1", "B1"), "B1.md", id="member-tag-on-untagged-representative"
        ),
        pytest.param(("B1",), ("A1",), ("A1", "B1"), None, id="only-a-concern-member-tagged"),
        pytest.param(("A1",), (), ("A1", "B1"), "A1.md", id="tagged-concern-representative"),
        pytest.param(("B1",), (), ("A1", "B1"), "B1.md", id="concern-group-keeps-member-tag"),
        pytest.param(("B2", "A1"), ("A1", "B2"), ("B2", "A1"), "A1.md", id="first-in-label-order"),
        pytest.param(("A1", "B1"), ("A2", "B1"), ("A1", "A2", "B1"), "B1.md", id="concern-tag-skipped"),
    ],
)
def test_a_merged_finding_takes_the_tag_by_d6(
    tagged: tuple[str, ...],
    fail: tuple[str, ...],
    group: tuple[str, ...],
    expected: str | None,
) -> None:
    sources = _tagged_sources(*tagged, fail=fail)

    merged = merge_group([LABELS[label] for label in group], sources)

    assert merged.conflicts_with == expected


def test_call_dedupe_sends_no_tools() -> None:
    template = load_template(DEDUPE_TEMPLATE)
    model = StageModel("haiku", "claude-haiku", "sdk", None, None, True)
    labeled = label_findings([recall_finding(1)], [recall_finding(1)])
    call = ScriptedReviewCall({"haiku": [review_result([], raw='{"groups": [["A1", "B1"]]}')]})

    outcome = asyncio.run(
        call_dedupe(template=template, labeled=labeled, model=model, review_call=call)
    )

    assert outcome.parsed == (("A1", "B1"),)
    record = call.calls[0]
    assert record.no_tools is True
    assert record.allowed_tools == []
    assert record.inputs == {"findings": render_labeled_findings(labeled)}


def test_call_dedupe_returns_an_unusable_reply_as_its_error() -> None:
    template = load_template(DEDUPE_TEMPLATE)
    model = StageModel("haiku", "claude-haiku", "sdk", None, None, True)
    labeled = label_findings([recall_finding(1)], [recall_finding(1)])
    call = ScriptedReviewCall({"haiku": [review_result([], raw="no groups")]})

    outcome = asyncio.run(
        call_dedupe(template=template, labeled=labeled, model=model, review_call=call)
    )

    assert isinstance(outcome.parsed, DedupeReplyError)
