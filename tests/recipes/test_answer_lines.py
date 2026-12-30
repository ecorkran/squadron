"""The generic answer-line reader with the PR judge's words (slice 390, D10)."""

from __future__ import annotations

import pytest

from squadron.recipes.decisions import AnswerLines, read_answer_lines
from squadron.review.finding_sort import SortAnswer

BLOCK, FIX, SKIP, DROP = SortAnswer.BLOCK, SortAnswer.FIX, SortAnswer.SKIP, SortAnswer.DROP
WORDS = {answer.value.lower(): answer for answer in (BLOCK, FIX, SKIP, DROP)}


def _read(raw: str, *ids: str) -> AnswerLines[SortAnswer]:
    return read_answer_lines(raw, ids, WORDS, needs_separator=True)


@pytest.mark.parametrize(
    ("line", "answer", "reason"),
    [
        ("F2: Block size is computed wrong — SKIP", SKIP, "Block size is computed wrong"),
        ("F2: Block-size is wrong — SKIP", SKIP, "Block-size is wrong"),
        ("**F2**: fix — reason", FIX, "reason"),
        ("**F2**: **fix:** reason", FIX, "reason"),
        ("F2: Drop - reason", DROP, "reason"),
        ("F2: Block: reason", BLOCK, "reason"),
        ("F2: skip.", SKIP, None),
        ("F2: BLOCK", BLOCK, None),
        ("F2: FIX the reason", FIX, "the reason"),
    ],
)
def test_a_word_of_the_title_is_not_an_answer(
    line: str, answer: SortAnswer, reason: str | None
) -> None:
    assert _read(line, "F2").answers == {"F2": (answer, reason)}


@pytest.mark.parametrize("line", ["F2: Skip list grows", "F2: Fix.me is read as a path"])
def test_a_title_that_begins_with_an_answer_word_is_no_answer(line: str) -> None:
    lines = _read(line, "F2")

    assert lines.answers == {}
    assert not lines.any_line


def test_without_the_separator_rule_the_first_word_counts() -> None:
    lines = read_answer_lines("F2: Skip list grows", ["F2"], WORDS, needs_separator=False)

    assert lines.answers == {"F2": (SKIP, "list grows")}


def test_the_first_answer_counts_and_the_second_is_a_duplicate() -> None:
    lines = _read("F1: SKIP — first\nF1: BLOCK — second\n", "F1")

    assert lines.answers == {"F1": (SKIP, "first")}
    assert lines.duplicates == 1


def test_an_unknown_id_is_counted_and_is_still_an_answer_line() -> None:
    lines = _read("F9: DROP — nobody asked\n", "F1")

    assert lines.answers == {}
    assert (lines.unknown_ids, lines.any_line) == (1, True)
