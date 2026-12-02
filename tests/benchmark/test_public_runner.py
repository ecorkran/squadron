"""The public case runner: argv per arm, requalification and the loop reviewer (slice 429 Task 27)."""

from __future__ import annotations

import logging
from datetime import UTC, datetime
from pathlib import Path
from types import SimpleNamespace
from typing import Any

import pytest

from squadron.benchmark import public_harness
from squadron.benchmark.bench_configs import bench_config
from squadron.benchmark.bench_plan import BenchConfig, BenchmarkRefusal
from squadron.benchmark.case_runners import (
    COMMIT_TO_CURRENT,
    ISSUE_FILE_NAME,
    NO_PAUSE_HOOK,
    PRODUCER_BRANCH,
    PRODUCER_ONLY_FLAG,
)
from squadron.benchmark.public_import import GoldEvaluation, build_public_case, row_bytes, row_digest
from squadron.benchmark.public_run_checks import check_loop_reviewer
from squadron.benchmark.public_runner import (
    FIX_REVIEWED_PIPELINE,
    MODEL_JOIN,
    PUBLIC_ISSUE_NUMBER,
    LoopReviewer,
    PublicCaseRunner,
    classify_shipped_reviewer,
    refuse_changed_reviewer,
    resolve_loop_reviewer,
)
from squadron.benchmark.replay_one import _requalified  # pyright: ignore[reportPrivateUsage]
from squadron.metrology.benchmark_models import BenchmarkCase, QualificationOutcome
from squadron.metrology.benchmark_replay_enums import ReplayArm
from squadron.metrology.benchmark_replay_models import ReviewLoopOutcome
from squadron.metrology.benchmark_store import BenchmarkRecordStore
from squadron.metrology.public_case_models import (
    PublicQualification,
    PublicRejection,
    public_candidate_key,
)
from squadron.metrology.public_case_store import PublicCaseRecordStore
from squadron.metrology.store import MetrologyStore
from squadron.pipeline.loader import load_pipeline
from squadron.pipeline.models import PipelineDefinition
from squadron.recipes.model_ref import AliasRef, RecipeRef
from squadron.review.models import Verdict
from tests.benchmark.public_support import public_row
from tests.benchmark.test_fix_case_runner import CAPS, CONFIG, SQ_PATH, FakeSandbox, RecordingInvoker
from tests.metrology.test_benchmark_models import environment
from tests.metrology.test_benchmark_replay_models import _replay as make_replay

NOW = datetime(2026, 12, 2, tzinfo=UTC)
RECORD_ID = "implreplay-0123456789ab-0123456789ab-01234567-s0"
REVIEWER = LoopReviewer("haiku-line-pass", "claude-haiku-5-5")


class GoldDouble:
    """The gold function: records its calls and returns what the test set."""

    def __init__(self) -> None:
        self.rows: list[dict[str, Any]] = []
        self.result = GoldEvaluation(None, "")

    def __call__(self, row: Any) -> GoldEvaluation:
        self.rows.append(dict(row))
        return self.result


class World:
    def __init__(self, tmp_path: Path) -> None:
        self.tmp_path = tmp_path
        self.records = BenchmarkRecordStore(MetrologyStore(store_dir=tmp_path / "store"))
        self.store = PublicCaseRecordStore(self.records)
        self.row = public_row()
        digest = row_digest(self.row)
        self.store.rows.put(row_bytes(self.row))
        self.case: BenchmarkCase = build_public_case(self.row, digest, "rev-1", NOW)
        self.records.write_case(self.case)
        self.sandbox = FakeSandbox(tmp_path)
        self.invoker = RecordingInvoker(self.sandbox)
        self.gold = GoldDouble()
        self.ticks = iter(range(0, 1000, 5))
        self.stored = self.qualify(environment())

    def qualify(self, identity: Any) -> PublicQualification:
        record = PublicQualification(
            instance_id=public_harness.instance_id(self.row),
            row_digest=row_digest(self.row),
            image_reference=public_harness.image_reference(self.row),
            image_id=identity.lockfile_sha256,
            environment_digest=identity.identity_digest,
            harness_version=public_harness.PUBLIC_HARNESS_VERSION,
            dataset_revision="rev-1",
            distribution_name="sympy",
            wall_seconds=1.0,
            outcome=QualificationOutcome.QUALIFIED,
            case_id=self.case.case_id,
            created_at=NOW,
        )
        self.store.write_qualification(record)
        return record

    def runner(self, **overrides: Any) -> PublicCaseRunner:
        arguments: dict[str, Any] = {
            "sq_path": SQ_PATH,
            "invoker": self.invoker,
            "store": self.store,
            "gold": self.gold,
            "pipelines": lambda name: PipelineDefinition(
                name=name,
                description="",
                params={"review-model": REVIEWER.alias, "max-revisions": "2"},
                steps=[],
            ),
            "classify_reviewer": lambda name: AliasRef(name),
            "config_for": lambda alias: BenchConfig(alias, REVIEWER.model, "sdk", None),
            "clock": lambda: NOW,
            "timer": lambda: float(next(self.ticks)),
        }
        arguments.update(overrides)
        return PublicCaseRunner(**arguments)


@pytest.fixture
def world(tmp_path: Path) -> World:
    return World(tmp_path)


def expected_argv(world: World, arm: ReplayArm) -> list[str]:
    return [
        SQ_PATH, "run", FIX_REVIEWED_PIPELINE, str(PUBLIC_ISSUE_NUMBER),
        "-m", CONFIG.alias,
        *([PRODUCER_ONLY_FLAG] if arm is ReplayArm.PRODUCER_ONLY else []),
        "--max-cost", str(CAPS.per_replay_cap_usd),
        "-p", f"issue-file={ISSUE_FILE_NAME}",
        "-p", f"commit-to={COMMIT_TO_CURRENT}",
        "--io-dir", str(world.sandbox.output_dir),
        "--run-id", RECORD_ID,
        NO_PAUSE_HOOK,
    ]  # fmt: skip


class TestRun:
    @pytest.mark.parametrize("arm", list(ReplayArm))
    def test_the_branch_is_checked_out_before_dispatch_and_argv_is_exact(
        self, world: World, arm: ReplayArm
    ) -> None:
        world.runner().run(world.case, CONFIG, world.sandbox, CAPS, RECORD_ID, arm)
        assert world.invoker.branches_at_start == [PRODUCER_BRANCH]
        assert world.invoker.calls[0]["argv"] == expected_argv(world, arm)
        assert world.invoker.calls[0]["cwd"] == world.sandbox.tree

    @pytest.mark.parametrize("arm", list(ReplayArm))
    def test_the_prompt_file_holds_the_issue_text_and_no_instance_number(
        self, world: World, arm: ReplayArm
    ) -> None:
        world.runner().run(world.case, CONFIG, world.sandbox, CAPS, RECORD_ID, arm)
        # Bytes: the issue text carries CRLF line ends that a text read would fold.
        written = (world.sandbox.output_dir / ISSUE_FILE_NAME).read_bytes()
        assert written == world.case.task_text.encode("utf-8")
        number = public_harness.instance_id(world.row).rsplit("-", 1)[1]
        assert not any(number in argument for argument in world.invoker.calls[0]["argv"])

    def test_the_record_names_the_pipeline_and_both_arms(self, world: World) -> None:
        runner = world.runner()
        assert (runner.pipeline, runner.producer_step) == (FIX_REVIEWED_PIPELINE, "fix")
        assert runner.arms == (ReplayArm.PRODUCER_ONLY, ReplayArm.REVIEW_LOOP)


class TestRequalify:
    def test_a_stored_qualification_for_this_environment_is_reused(self, world: World) -> None:
        verdict = world.runner().requalify(world.case, environment())
        assert verdict == world.stored
        assert world.gold.rows == []

    def test_none_matching_reruns_the_gold_evaluation_and_stores_the_result(self, world: World) -> None:
        other = environment("o" * 64)
        verdict = world.runner().requalify(world.case, other)
        assert isinstance(verdict, PublicQualification)
        assert verdict.outcome is QualificationOutcome.QUALIFIED
        assert verdict.environment_digest == other.identity_digest
        assert verdict.image_id == other.lockfile_sha256
        assert world.gold.rows == [world.row]
        assert world.store.get_qualification(verdict.record_id) == verdict
        assert world.runner().requalify(world.case, other) == verdict

    def test_a_failing_rerun_drops_the_case_with_its_reason(self, world: World) -> None:
        world.gold.result = GoldEvaluation(PublicRejection.GOLD_NOT_RESOLVED, "it did not resolve")
        runner = world.runner()
        deps = SimpleNamespace(requalify_cache={})
        sandbox = SimpleNamespace(identity=environment("o" * 64))
        drop = _requalified(deps, runner, world.case, sandbox)  # type: ignore[arg-type]
        assert drop is not None
        assert drop.reason is PublicRejection.GOLD_NOT_RESOLVED
        key = public_candidate_key(
            public_harness.instance_id(world.row),
            row_digest(world.row),
            public_harness.image_reference(world.row),
            public_harness.PUBLIC_HARNESS_VERSION,
        )
        stored = world.store.qualifications_for_candidate(key)
        assert any(q.rejection is PublicRejection.GOLD_NOT_RESOLVED for q in stored)

    @pytest.mark.parametrize(
        "rejection", [PublicRejection.GOLD_TIMEOUT, PublicRejection.HARNESS_FAILED]
    )
    def test_a_transient_rejection_drops_the_case_but_is_not_stored(
        self, world: World, caplog: pytest.LogCaptureFixture, rejection: PublicRejection
    ) -> None:
        world.gold.result = GoldEvaluation(rejection, "the harness timed out")
        stored_before = len(world.store.qualifications_for_case(world.case.case_id))
        deps = SimpleNamespace(requalify_cache={})
        sandbox = SimpleNamespace(identity=environment("o" * 64))
        with caplog.at_level(logging.WARNING):
            drop = _requalified(deps, world.runner(), world.case, sandbox)  # type: ignore[arg-type]
        assert drop is not None and drop.reason is rejection
        # Import skips a candidate with a stored record, so storing this would end its retries.
        assert len(world.store.qualifications_for_case(world.case.case_id)) == stored_before
        assert any(
            r.levelno == logging.WARNING and rejection.value in r.message for r in caplog.records
        )

    def test_a_resolving_rerun_lets_the_replay_run(self, world: World) -> None:
        deps = SimpleNamespace(requalify_cache={})
        sandbox = SimpleNamespace(identity=environment("o" * 64))
        assert _requalified(deps, world.runner(), world.case, sandbox) is None  # type: ignore[arg-type]

    def test_a_case_with_no_stored_qualification_fails_explicitly(self, tmp_path: Path) -> None:
        world = World(tmp_path)
        other = BenchmarkRecordStore(MetrologyStore(store_dir=tmp_path / "empty"))
        runner = world.runner(store=PublicCaseRecordStore(other))
        with pytest.raises(ValueError, match="no stored qualification"):
            runner.requalify(world.case, environment())


class TestLoopReviewer:
    def test_it_resolves_the_pipelines_review_model_default(self, world: World) -> None:
        assert world.runner().loop_reviewer() == REVIEWER

    def test_the_built_in_default_is_a_recipe_resolved_to_its_reviewers_models(self) -> None:
        reviewer = resolve_loop_reviewer(load_pipeline, classify_shipped_reviewer, bench_config)
        recipe = classify_shipped_reviewer(reviewer.alias)
        assert isinstance(recipe, RecipeRef)
        models = [bench_config(alias).model for alias in recipe.recipe.reviewers]
        assert reviewer == LoopReviewer(recipe.recipe.name, MODEL_JOIN.join(models))
        assert len(models) > 1

    def test_an_alias_default_resolves_to_its_model(self, world: World) -> None:
        reviewer = resolve_loop_reviewer(
            lambda name: PipelineDefinition(
                name=name, description="", params={"review-model": "opus"}, steps=[]
            ),
            classify_shipped_reviewer,
            bench_config,
        )
        assert reviewer == LoopReviewer("opus", bench_config("opus").model)

    def test_a_pipeline_without_the_param_fails_explicitly(self, world: World) -> None:
        bare = PipelineDefinition(name="x", description="", params={}, steps=[])
        with pytest.raises(ValueError, match="review-model"):
            world.runner(pipelines=lambda name: bare).loop_reviewer()


def loop_replay(reviewer: LoopReviewer) -> Any:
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


class TestReviewerChange:
    def test_a_changed_reviewer_is_refused_naming_both(self) -> None:
        recorded = loop_replay(LoopReviewer("old-alias", "old-model"))
        with pytest.raises(BenchmarkRefusal) as caught:
            refuse_changed_reviewer(REVIEWER, [recorded])
        text = str(caught.value)
        assert "old-alias" in text and "old-model" in text
        assert REVIEWER.alias in text and REVIEWER.model in text

    def test_a_same_alias_with_another_recorded_model_is_not_a_change(self) -> None:
        # A review call records the model that answered, which can differ from the one asked for.
        answered = loop_replay(LoopReviewer(REVIEWER.alias, "dated-model-build"))
        refuse_changed_reviewer(REVIEWER, [answered])

    def test_an_unchanged_reviewer_runs(self) -> None:
        refuse_changed_reviewer(REVIEWER, [loop_replay(REVIEWER), make_replay()])

    def test_the_reviewer_is_not_looked_up_when_no_loop_on_replay_is_recorded(
        self, world: World
    ) -> None:
        world.records.write_replay(RECORD_ID, make_replay())

        def forbidden() -> LoopReviewer:
            raise AssertionError("no loop-on replay is recorded, so no lookup")

        services = SimpleNamespace(store=world.records, loop_reviewer=forbidden)
        check_loop_reviewer(services, make_replay().benchmark_id)  # type: ignore[arg-type]

    def test_a_recorded_loop_on_replay_with_another_reviewer_refuses_at_planning(
        self, world: World
    ) -> None:
        recorded = loop_replay(LoopReviewer("old-alias", "old-model"))
        world.records.write_replay(RECORD_ID, recorded)
        services = SimpleNamespace(store=world.records, loop_reviewer=lambda: REVIEWER)
        with pytest.raises(BenchmarkRefusal, match="old-alias"):
            check_loop_reviewer(services, recorded.benchmark_id)  # type: ignore[arg-type]
