"""The recipe review record built from the runner's stages (slice 434 D8, 435 D2)."""

from __future__ import annotations

from datetime import UTC, datetime

from squadron.metrology.models import RECORD_TYPE_RECIPE_REVIEW, MetrologyRecord
from squadron.metrology.project_id import ProjectId, ProjectIdSource
from squadron.metrology.recall_run_models import CombDecision, CombVerdict, StageKind
from squadron.metrology.recipe_review_models import DedupeMember
from squadron.recipes.recipe import Recipe, ReviewerOptions
from squadron.recipes.recipe_outcome import RecipeStageResult
from squadron.recipes.recipe_record import (
    RecipeRecordContext,
    RecipeRecordFacts,
    build_recipe_record,
)
from squadron.review.models import Verdict
from tests.recipes.support import STAGE_CONFIG, recall_finding, stage

NOW = datetime(2026, 11, 29, 12, 0, tzinfo=UTC)
GROUP = (DedupeMember(repeat=1, finding_id="F1"), DedupeMember(repeat=2, finding_id="F1"))


def _record(stages: list[RecipeStageResult] | None = None) -> MetrologyRecord:
    recipe = Recipe(
        name="x2",
        reviewers=("rev-a",),
        reviewer_options={"rev-a": ReviewerOptions(repeat=2)},
        dedupe="haiku",
    )
    stages = stages or [
        stage(
            StageKind.REVIEW, "rev-a", repeat=1, repeat_count=2, findings=(recall_finding(1),), raw="r1"
        ),
        stage(
            StageKind.REVIEW, "rev-a", repeat=2, repeat_count=2, findings=(recall_finding(1),), raw="r2"
        ),
        stage(StageKind.DEDUPE, "haiku", groups=(GROUP,), raw="{}"),
    ]
    facts = RecipeRecordFacts(
        record_id="rrev-x",
        recipe=recipe,
        template_name="slice",
        template_hash="h",
        planned=[STAGE_CONFIG] * len(stages),
        stages=stages,
        verdict=Verdict.CONCERNS,
        complete=True,
    )
    context = RecipeRecordContext(
        project_id=lambda: ProjectId(value="github.com/x/y", source=ProjectIdSource.REMOTE),
        clock=lambda: NOW,
    )
    record, _raw = build_recipe_record(facts, context)
    return MetrologyRecord(
        schema_version=1, record_type=RECORD_TYPE_RECIPE_REVIEW, recipe_review=record
    )


def test_record_carries_repeat_and_groups() -> None:
    review = _record().recipe_review
    assert review is not None
    assert [s.repeat for s in review.stages] == [1, 2, 1]
    assert review.stages[2].kind is StageKind.DEDUPE
    assert review.stages[2].groups == [list(GROUP)]


def test_record_round_trips() -> None:
    envelope = _record()
    assert MetrologyRecord.model_validate_json(envelope.model_dump_json()) == envelope


def test_a_verify_stage_round_trips_at_the_same_schema_version() -> None:
    decisions = {"F1": CombDecision(verdict=CombVerdict.DROP, reason="wrong")}
    facts_stage = stage(
        StageKind.VERIFY,
        "rev-a",
        chain=("v1",),
        findings=(recall_finding(1),),
        decisions=decisions,
        raw="F1: DROP",
    )
    envelope = _record([facts_stage])

    read = MetrologyRecord.model_validate_json(envelope.model_dump_json())

    assert read.schema_version == 1
    assert read.recipe_review is not None
    (stored,) = read.recipe_review.stages
    assert stored.kind is StageKind.VERIFY
    assert stored.findings == [recall_finding(1)]
    assert stored.decisions == decisions
