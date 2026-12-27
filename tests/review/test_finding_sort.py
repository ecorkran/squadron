"""The judge's answers for a review's findings (slice 390)."""

from __future__ import annotations

import pytest

from squadron.review.finding_sort import SortAnswer, SortDecision


@pytest.mark.parametrize("answer", list(SortAnswer))
def test_only_a_missing_answer_is_treated_as_another(answer: SortAnswer) -> None:
    expected = SortAnswer.FIX if answer is SortAnswer.UNDECIDED else answer

    assert SortDecision(answer).treated_as is expected
