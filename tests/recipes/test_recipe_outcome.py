"""Stage labels and recipe completeness with repeats and dedupe (slice 435, D2, D7)."""

from __future__ import annotations

import pytest

from squadron.metrology.recall_run_models import StageKind, StageOutcome
from squadron.recipes.recipe_outcome import (
    RecipeProgress,
    RecipeStageResult,
    recall_findings,
    recall_findings_from_structured,
)
from squadron.review.models import Severity
from tests.recipes.support import review_finding, review_result, stage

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


def test_structured_findings_recall_as_the_reviews_own_findings_do() -> None:
    """389: the PR judge is sent the text a comb is, under the review's own ids."""
    result = review_result(
        [
            review_finding("a fail", Severity.FAIL, "logic"),
            review_finding("a historical one", category="error-handling"),
            review_finding("an untagged one"),
        ]
    )

    structured = recall_findings_from_structured(result.structured_findings)
    original = recall_findings(result.findings)

    assert [f.finding_id for f in structured] == [f.id for f in result.structured_findings]
    assert [f.model_copy(update={"finding_id": ""}) for f in structured] == [
        f.model_copy(update={"finding_id": ""}) for f in original
    ]
    assert original[1].category is not None and original[2].category is None
