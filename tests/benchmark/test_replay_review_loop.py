"""A loop-on replay: usage over every round, ``review_failed`` and the loop summary (slice 429 D7)."""

from __future__ import annotations

import logging

import pytest

from squadron.benchmark.bench_configs import bench_config
from squadron.benchmark.bench_plan import BenchmarkRefusal
from squadron.benchmark.replay_outcome import classify_producer_run, spent_usd
from squadron.benchmark.replay_review_loop import (
    MAX_REVISIONS_PARAM,
    MODEL_JOIN,
    REVIEW_MODEL_PARAM,
    LoopReviewer,
    ReviewLoopStateError,
    classify_shipped_reviewer,
    refuse_changed_reviewer,
    resolve_loop_reviewer,
    review_loop_outcome,
)
from squadron.metrology.benchmark_replay_enums import AbsenceClass, ProducerOutcome, ReplayArm
from squadron.metrology.benchmark_replay_models import ReviewLoopOutcome
from squadron.pipeline.failure_kind import FailureKind
from squadron.pipeline.loader import load_pipeline
from squadron.pipeline.models import PipelineDefinition
from squadron.pipeline.state import RunState
from squadron.recipes.model_ref import RecipeRef
from squadron.review.models import Verdict
from tests.benchmark.test_replay_outcome import (
    AFTER,
    BEFORE,
    ISSUE_SHA,
    RECORD_ID,
    fix_context,
    fix_run,
    process,
)
from tests.metrology.test_benchmark_replay_models import _replay as make_replay
from tests.stats.producer_support import action, run, step, usage

REVIEWER_ALIAS = "haiku-line-pass"
REVIEW_COST = 0.01
FIX_COST = 0.4
REVISION_COST = 0.3


def write(cost: float = FIX_COST, **kwargs: object) -> dict[str, object]:
    return action(
        "dispatch",
        model="claude-opus",
        profile="sdk",
        usage_record=usage(cost=cost, effort="high"),
        **kwargs,
    )  # type: ignore[arg-type]


def review(
    verdict: str | None = "FAIL", *, success: bool = True, cost: float | None = REVIEW_COST
) -> dict[str, object]:
    return action(
        "review",
        model="claude-haiku-5-5",
        requested=REVIEWER_ALIAS,
        verdict=verdict,
        success=success,
        error=None if success else "reviewer unreachable",
        usage_record=None if cost is None else usage(cost=cost, effort="low"),
        effort_stamp="low",
    )


def revision(cost: float = REVISION_COST, **kwargs: object) -> list[dict[str, object]]:
    return [write(cost, **kwargs), action("commit")]


def loop_on(
    rounds: list[list[dict[str, object]]],
    *,
    first_review: dict[str, object] | None = None,
    status: str = "completed",
    params: dict[str, object] | None = None,
    context: dict[str, object] | None = None,
    exhausted: bool = False,
) -> RunState:
    """A ``fix-reviewed`` state: the fix step with its review, then a loop of *rounds*."""
    fix = step(
        "fix-0", "fix", [context or fix_context(), write(), action("commit"), first_review or review()]
    )
    loop = step(
        "revise-code",
        "loop",
        rounds[-1],
        prior_rounds=rounds[:-1],
        iteration=len(rounds),
        status=status,
        exhausted=exhausted,
    )
    state = run(RECORD_ID, [fix, loop], pipeline="fix-reviewed", status=status)
    declared = {REVIEW_MODEL_PARAM: REVIEWER_ALIAS, MAX_REVISIONS_PARAM: "2"}
    return state.model_copy(update={"params": declared if params is None else params})


def two_revisions(last_verdict: str = "PASS") -> RunState:
    return loop_on(
        [[*revision(), review("CONCERNS")], [*revision(), review(last_verdict)]],
    )


def classify(state: RunState, *, after: str = AFTER):  # type: ignore[no-untyped-def]
    return classify_producer_run(process(), state, BEFORE, after, ISSUE_SHA)


class TestUsageOverEveryRound:
    def test_cost_and_turns_sum_the_fix_every_revision_and_every_review(self) -> None:
        result = classify(two_revisions())
        assert result.outcome is ProducerOutcome.COMMITTED
        assert result.cost_usd == pytest.approx(FIX_COST + 2 * REVISION_COST + 3 * REVIEW_COST)
        assert result.turns == 6  # each of the six priced calls reports one turn

    def test_the_per_replay_cap_sees_the_earlier_rounds(self) -> None:
        assert spent_usd(two_revisions()) == pytest.approx(1.03)

    def test_a_producer_only_state_costs_and_classifies_as_before(self) -> None:
        result = classify(fix_run())
        assert result.cost_usd == pytest.approx(FIX_COST)
        assert result.turns == 1
        assert result.review_loop is None


class TestOutcomes:
    def test_a_failed_review_after_the_fix_commit_is_review_failed_harness(self) -> None:
        state = loop_on([[*revision(), review(None, success=False, cost=None)]], status="failed")
        result = classify(state)
        assert (result.outcome, result.absence) == (ProducerOutcome.REVIEW_FAILED, AbsenceClass.HARNESS)
        assert "reviewer unreachable" in (result.failure_detail or "")

    def test_a_failed_review_with_no_commit_is_not_review_failed(self) -> None:
        state = loop_on([[]], first_review=review(None, success=False), status="failed")
        assert classify(state, after=BEFORE).outcome is ProducerOutcome.PRODUCER_FAILED

    def test_reaching_the_cap_in_a_revision_is_cost_cap_config(self) -> None:
        capped = write(0.9, success=False, error="budget", failure_kind=FailureKind.COST_CAP.value)
        state = loop_on([[capped]], status="failed")
        result = classify(state)
        assert (result.outcome, result.absence) == (ProducerOutcome.COST_CAP, AbsenceClass.CONFIG)

    def test_a_cost_cap_wins_over_a_failed_review(self) -> None:
        capped = write(0.9, success=False, error="budget", failure_kind=FailureKind.COST_CAP.value)
        state = loop_on([[capped]], first_review=review(None, success=False), status="failed")
        assert classify(state).outcome is ProducerOutcome.COST_CAP


class TestSummary:
    def test_counts_verdict_and_review_cost_come_from_the_state(self) -> None:
        outcome = review_loop_outcome(two_revisions("PASS"))
        assert outcome is not None
        assert outcome.reviewer_alias == REVIEWER_ALIAS
        assert outcome.reviewer_model == "claude-haiku-5-5"
        assert outcome.effort_sent == "low"
        assert outcome.max_revisions == 2
        assert (outcome.reviews_run, outcome.revisions_run) == (3, 2)
        assert outcome.final_verdict is Verdict.PASS
        assert outcome.review_cost_usd == pytest.approx(3 * REVIEW_COST)

    def test_a_review_that_passes_at_once_ran_no_revision(self) -> None:
        state = loop_on([[]], first_review=review("PASS"))
        outcome = review_loop_outcome(state)
        assert outcome is not None
        assert (outcome.reviews_run, outcome.revisions_run) == (1, 0)
        assert outcome.final_verdict is Verdict.PASS

    def test_the_final_verdict_is_the_last_one_a_review_gave(self) -> None:
        state = loop_on([[*revision(), review(None, success=False, cost=None)]], status="failed")
        outcome = review_loop_outcome(state)
        assert outcome is not None
        assert outcome.reviews_run == 2
        assert outcome.final_verdict is Verdict.FAIL

    def test_unpriced_reviews_leave_the_cost_none(self) -> None:
        state = loop_on([[]], first_review=review("PASS", cost=None))
        outcome = review_loop_outcome(state)
        assert outcome is not None and outcome.review_cost_usd is None

    def test_a_run_with_no_review_has_no_summary(self) -> None:
        assert review_loop_outcome(fix_run()) is None

    def test_the_classification_carries_the_summary(self) -> None:
        assert classify(two_revisions()).review_loop == review_loop_outcome(two_revisions())

    @pytest.mark.parametrize("missing", [REVIEW_MODEL_PARAM, MAX_REVISIONS_PARAM])
    def test_a_missing_param_fails_explicitly(self, missing: str) -> None:
        params = {REVIEW_MODEL_PARAM: REVIEWER_ALIAS, MAX_REVISIONS_PARAM: "2"}
        del params[missing]
        with pytest.raises(ReviewLoopStateError, match=missing):
            review_loop_outcome(loop_on([[]], params=params))

    def test_a_non_integer_max_revisions_fails_explicitly(self) -> None:
        params = {REVIEW_MODEL_PARAM: REVIEWER_ALIAS, MAX_REVISIONS_PARAM: "many"}
        with pytest.raises(ReviewLoopStateError, match="not an integer"):
            review_loop_outcome(loop_on([[]], params=params))

    def test_a_first_review_with_no_model_uses_the_alias_and_warns(
        self, caplog: pytest.LogCaptureFixture
    ) -> None:
        bare = action("review", verdict="PASS")
        with caplog.at_level(logging.WARNING):
            outcome = review_loop_outcome(loop_on([[]], first_review=bare))
        assert outcome is not None and outcome.reviewer_model == REVIEWER_ALIAS
        assert any("recorded no model" in record.message for record in caplog.records)


# --- The loop reviewer, resolved by pipeline name (slice 428 D5) ---

FIX_REVIEWED = "fix-reviewed"
SLICE_PIPELINE = "P6"
REVIEWER = LoopReviewer("haiku-line-pass", "claude-haiku-5-5", False)


def _with_default(default: str) -> PipelineDefinition:
    return PipelineDefinition(name="x", description="", params={"review-model": default}, steps=[])


def test_the_built_in_default_is_a_recipe_resolved_to_its_reviewers_models() -> None:
    reviewer = resolve_loop_reviewer(
        FIX_REVIEWED, load_pipeline, classify_shipped_reviewer, bench_config
    )

    recipe = classify_shipped_reviewer(reviewer.alias)
    assert isinstance(recipe, RecipeRef)
    models = [bench_config(alias).model for alias in recipe.recipe.reviewers]
    assert reviewer == LoopReviewer(recipe.recipe.name, MODEL_JOIN.join(models), True)


def test_a_recipe_of_two_reviewers_names_both_models() -> None:
    definition = _with_default(REVIEWER_ALIAS)

    reviewer = resolve_loop_reviewer(
        "x", lambda _name: definition, classify_shipped_reviewer, bench_config
    )

    models = [bench_config(alias).model for alias in ("haiku-xhigh", "haiku")]
    assert reviewer == LoopReviewer(REVIEWER_ALIAS, MODEL_JOIN.join(models), True)


def test_an_alias_default_resolves_to_its_model_and_is_not_a_recipe() -> None:
    reviewer = resolve_loop_reviewer(
        SLICE_PIPELINE,
        lambda name: _with_default("opus"),
        classify_shipped_reviewer,
        bench_config,
    )

    assert reviewer == LoopReviewer("opus", bench_config("opus").model, False)


def test_each_pipeline_resolves_from_its_own_default() -> None:
    declared = {FIX_REVIEWED: "opus", SLICE_PIPELINE: "sonnet"}

    def resolve(name: str) -> LoopReviewer:
        return resolve_loop_reviewer(
            name,
            lambda pipeline: _with_default(declared[pipeline]),
            classify_shipped_reviewer,
            bench_config,
        )

    assert resolve(FIX_REVIEWED).alias == "opus"
    assert resolve(SLICE_PIPELINE).alias == "sonnet"


def test_the_shipped_pipelines_declare_a_review_model() -> None:
    for name in (FIX_REVIEWED, SLICE_PIPELINE):
        assert resolve_loop_reviewer(name, load_pipeline, classify_shipped_reviewer, bench_config).alias


def _loop_replay(reviewer: LoopReviewer) -> object:
    outcome = ReviewLoopOutcome(
        reviewer_alias=reviewer.alias,
        reviewer_model=reviewer.model,
        effort_sent=None,
        max_revisions=2,
        reviews_run=1,
        revisions_run=0,
        final_verdict=Verdict.PASS,
        review_cost_usd=None,
    )
    return make_replay().model_copy(update={"arm": ReplayArm.REVIEW_LOOP, "review_loop": outcome})


def test_a_changed_reviewer_is_refused_naming_both_and_the_pipeline() -> None:
    recorded = _loop_replay(LoopReviewer("old-alias", "old-model", False))

    with pytest.raises(BenchmarkRefusal) as caught:
        refuse_changed_reviewer(SLICE_PIPELINE, REVIEWER, [recorded])  # type: ignore[list-item]

    text = str(caught.value)
    assert "old-alias" in text and "old-model" in text
    assert REVIEWER.alias in text and REVIEWER.model in text
    assert f"but {SLICE_PIPELINE} now reviews" in text


def test_a_same_alias_with_another_recorded_model_is_not_a_change() -> None:
    # A review call records the model that answered, which can differ from the one asked for.
    answered = _loop_replay(LoopReviewer(REVIEWER.alias, "dated-model-build", False))

    refuse_changed_reviewer(SLICE_PIPELINE, REVIEWER, [answered])  # type: ignore[list-item]


def test_an_unchanged_reviewer_runs() -> None:
    replays = [_loop_replay(REVIEWER), make_replay()]

    refuse_changed_reviewer(SLICE_PIPELINE, REVIEWER, replays)  # type: ignore[list-item]


# --- A slice replay names its reviewer from the pipeline's default (slice 428 D5) ---


def _classify_with(reviewer: LoopReviewer | None):  # type: ignore[no-untyped-def]
    return classify_producer_run(process(), two_revisions(), BEFORE, AFTER, ISSUE_SHA, reviewer)


def test_a_recipe_reviewer_names_the_recipe_and_its_joined_models_and_sends_no_effort() -> None:
    recipe = LoopReviewer("haiku-line-pass", f"claude-haiku-5-5{MODEL_JOIN}claude-haiku-5-5", True)

    loop = _classify_with(recipe).review_loop

    assert loop is not None
    assert (loop.reviewer_alias, loop.reviewer_model) == (recipe.alias, recipe.model)
    assert loop.effort_sent is None


def test_an_alias_reviewer_names_its_model_and_keeps_the_effort_the_call_sent() -> None:
    alias = LoopReviewer("haiku-xhigh", "claude-haiku-5-5", False)

    loop = _classify_with(alias).review_loop

    assert loop is not None
    assert (loop.reviewer_alias, loop.reviewer_model) == ("haiku-xhigh", "claude-haiku-5-5")
    assert loop.effort_sent == "low"  # what the scripted review call recorded


def test_with_no_reviewer_the_summary_reads_the_run_as_before() -> None:
    loop = _classify_with(None).review_loop

    assert loop is not None
    assert loop.reviewer_alias == REVIEWER_ALIAS
    assert loop.effort_sent == "low"
