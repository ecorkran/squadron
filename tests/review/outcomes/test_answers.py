"""The answer-line parser and finding numbering (slice 955, D2, D3)."""

from __future__ import annotations

from collections.abc import Collection
from pathlib import Path

import pytest

from squadron.review.outcomes.answers import (
    ParsedAnswer,
    answerable,
    finding_label,
    numbered,
    outcome_instruction,
    parse_answers,
)
from squadron.review.outcomes.vocabulary import ANSWERABLE_OUTCOMES, AuthorOutcome
from squadron.review.task_gate import INPUT_KEY, MergeStepLine, merge_gate_results

#: The reply a sonnet reviser gave in a real ``fix-reviewed`` run (slice 955 D3). The
#: review it answered had CONCERNs numbered 1 and 2.
_REAL_REPLY = Path(__file__).parent / "fixtures" / "revise_reply.txt"


def _one(reply: str, number: int = 2, numbers: Collection[int] = (2,)) -> ParsedAnswer:
    return parse_answers(reply, numbers)[number]


@pytest.mark.parametrize(
    ("text", "outcome"),
    [
        ("FIXED - done", AuthorOutcome.FIXED),
        ("**Wrong** - no", AuthorOutcome.WRONG),
        ("`intended` - by design", AuthorOutcome.INTENDED),
        ("not worth fixing - tiny", AuthorOutcome.NOT_WORTH_FIXING),
        ("not_worth_fixing - tiny", AuthorOutcome.NOT_WORTH_FIXING),
        ("__not-worth-fixing__", AuthorOutcome.NOT_WORTH_FIXING),
    ],
)
def test_outcome_spellings(text: str, outcome: AuthorOutcome) -> None:
    assert _one(f"Finding 2: {text}").outcome is outcome


@pytest.mark.parametrize(
    "line",
    [
        "Finding 2: resolved - the parser now strips",
        "Finding 2: fixedness of the parser",
        "Finding 2: wrongly assumed the input is sorted",
    ],
)
def test_unknown_keeps_the_line(line: str) -> None:
    answer = _one(line)
    assert answer.outcome is AuthorOutcome.UNKNOWN
    assert answer.answer_text == line


def test_reason_follows_the_outcome() -> None:
    assert _one("Finding 2: fixed (parser.py:40)") == ParsedAnswer(
        AuthorOutcome.FIXED, "(parser.py:40)"
    )
    assert _one("Finding 2: wrong, the case cannot occur") == ParsedAnswer(
        AuthorOutcome.WRONG, "the case cannot occur"
    )


def test_last_answerable_line_wins() -> None:
    reply = "Finding 2: wrong - no\nFinding 2: fixed - yes\nFinding 2: resolved"
    assert _one(reply).outcome is AuthorOutcome.FIXED


@pytest.mark.parametrize(
    "line",
    [
        "Finding 2 — fixed - x",
        "Finding 2 – wrong x",
        "Finding 2 : fixed",
        "- **Finding 2**: fixed",
        "3. Finding #2: fixed",
        "finding 2 - fixed",
        "Finding 2 [concern]: fixed - x",
        "Finding 2 (concern): fixed",
        "**Finding 2** [FAIL] - wrong",
    ],
)
def test_answer_line_forms(line: str) -> None:
    assert _one(line).outcome is not AuthorOutcome.UNANSWERED


@pytest.mark.parametrize(
    "reply", ["Finding 2 was about the parser", "1. Updated the parser", "No answers here."]
)
def test_prose_is_no_answer(reply: str) -> None:
    assert _one(reply) == ParsedAnswer()


def test_lines_for_other_numbers_are_ignored() -> None:
    parsed = parse_answers("Finding 1: fixed\nFinding 9: wrong", [2])
    assert parsed == {2: ParsedAnswer()}


def _finding(severity: str) -> dict[str, object]:
    return {"severity": severity, "category": "bug"}


def test_numbers_count_dict_entries_only() -> None:
    findings: list[object] = [
        _finding("note"),
        "not a finding",
        _finding("concern"),
        _finding("note"),
        _finding("fail"),
    ]
    assert [n for n, _ in answerable(numbered(findings))] == [2, 4]


def test_task_gate_findings_are_not_answerable() -> None:
    hit = MergeStepLine(line_number=3, text="- [ ] merge to main", rule="merge")
    (result,) = merge_gate_results([({INPUT_KEY: "tasks.md"}, [hit])]).values()
    findings = result.to_dict()["findings"]
    assert isinstance(findings, list) and findings
    assert answerable(numbered(findings)) == []


def test_instruction_names_exactly_the_answerable_outcomes() -> None:
    text = outcome_instruction()
    for outcome in AuthorOutcome:
        assert (f"- {outcome.value}:" in text) is (outcome in ANSWERABLE_OUTCOMES)
    assert finding_label(3) == "Finding 3"


def test_reply_captured_from_a_real_revise_dispatch() -> None:
    # The reply also discusses each finding in a bulleted list whose lines open with
    # "Finding 1:" and no outcome; the answer lines at the end win.
    answers = parse_answers(_REAL_REPLY.read_text(encoding="utf-8"), (1, 2))

    assert answers == {
        1: ParsedAnswer(
            AuthorOutcome.FIXED, reason="out-of-range fractions now raise ValueError, with a test."
        ),
        2: ParsedAnswer(
            AuthorOutcome.FIXED,
            reason="percentile sorts a copy instead of the caller's list, with a test.",
        ),
    }
