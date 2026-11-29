"""Stage labels and recipe completeness with repeats and dedupe (slice 435, D2, D7)."""

from __future__ import annotations

import pytest

from squadron.metrology.recall_run_models import StageKind, StageOutcome
from squadron.recipes.recipe_outcome import RecipeProgress, RecipeStageResult
from tests.recipes.support import stage

FAILED = StageOutcome.HARNESS_FAILURE


def test_labels() -> None:
    assert stage(StageKind.REVIEW, "rev-a").label == "review rev-a"
    comb = stage(StageKind.COMB, "rev-a", chain=("comb-1", "comb-2"))
    assert comb.label == "comb rev-a > comb-1 > comb-2"
    assert stage(StageKind.REVIEW, "rev-a", repeat=2, repeat_count=2).label == "review rev-a, 2 of 2"
    assert stage(StageKind.DEDUPE, "haiku").label == "dedupe haiku"


def _repeat(n: int, outcome: StageOutcome = StageOutcome.OK) -> RecipeStageResult:
    return stage(StageKind.REVIEW, "rev-a", repeat=n, repeat_count=2, outcome=outcome)


@pytest.mark.parametrize(
    ("stages", "complete"),
    [
        ([_repeat(1, FAILED), _repeat(2)], True),
        ([_repeat(1, FAILED), _repeat(2, FAILED)], False),
        ([_repeat(1), _repeat(2), stage(StageKind.DEDUPE, "haiku", outcome=FAILED)], True),
        ([stage(StageKind.REVIEW, "rev-a"), stage(StageKind.REVIEW, "rev-b", outcome=FAILED)], False),
        (
            [
                stage(StageKind.REVIEW, "rev-a"),
                stage(StageKind.COMB, "rev-a", chain=("comb-1",), outcome=FAILED),
            ],
            False,
        ),
    ],
    ids=[
        "one repeat failed",
        "both repeats failed",
        "dedupe failed",
        "a reviewer failed",
        "comb failed",
    ],
)
def test_complete(stages: list[RecipeStageResult], complete: bool) -> None:
    assert RecipeProgress(stages=stages).complete is complete
