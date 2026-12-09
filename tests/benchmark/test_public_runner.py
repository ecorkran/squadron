"""The public case runner: argv per arm and the loop reviewer (slice 429 Task 27)."""

from __future__ import annotations

from datetime import UTC, datetime
from pathlib import Path
from types import SimpleNamespace
from typing import Any

import pytest

from squadron.benchmark import public_harness
from squadron.benchmark.bench_plan import BenchConfig, BenchmarkRefusal
from squadron.benchmark.case_runners import (
    COMMIT_TO_CURRENT,
    ISSUE_FILE_NAME,
    NO_PAUSE_HOOK,
    PRODUCER_BRANCH,
    PRODUCER_ONLY_FLAG,
)
from squadron.benchmark.public_import import build_public_case, row_bytes, row_digest
from squadron.benchmark.public_run_checks import check_loop_reviewer
from squadron.benchmark.public_runner import (
    FIX_REVIEWED_PIPELINE,
    PUBLIC_ISSUE_NUMBER,
    PublicCaseRunner,
)
from squadron.benchmark.replay_review_loop import LoopReviewer
from squadron.metrology.benchmark_models import BenchmarkCase, CaseKind, QualificationOutcome
from squadron.metrology.benchmark_replay_enums import ReplayArm
from squadron.metrology.benchmark_replay_models import ReviewLoopOutcome
from squadron.metrology.benchmark_store import BenchmarkRecordStore
from squadron.metrology.public_case_models import (
    PublicQualification,
)
from squadron.metrology.public_case_store import PublicCaseRecordStore
from squadron.metrology.store import MetrologyStore
from squadron.pipeline.models import PipelineDefinition
from squadron.recipes.model_ref import AliasRef
from squadron.review.models import Verdict
from tests.benchmark.public_support import public_row
from tests.benchmark.runner_support import CAPS, CONFIG, SQ_PATH, FakeSandbox, RecordingInvoker
from tests.metrology.test_benchmark_models import environment
from tests.metrology.test_benchmark_replay_models import _replay as make_replay

NOW = datetime(2026, 12, 2, tzinfo=UTC)
RECORD_ID = "implreplay-0123456789ab-0123456789ab-01234567-s0"
REVIEWER = LoopReviewer("haiku-line-pass", "claude-haiku-5-5", False)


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
            "pipelines": lambda name: PipelineDefinition(
                name=name,
                description="",
                params={"review-model": REVIEWER.alias, "max-revisions": "2"},
                steps=[],
            ),
            "classify_reviewer": lambda name: AliasRef(name),
            "config_for": lambda alias: BenchConfig(alias, REVIEWER.model, "sdk", None),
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


class TestLoopReviewer:
    def test_it_resolves_the_pipelines_review_model_default(self, world: World) -> None:
        assert world.runner().loop_reviewer() == REVIEWER

    def test_a_pipeline_without_the_param_fails_explicitly(self, world: World) -> None:
        bare = PipelineDefinition(name="x", description="", params={}, steps=[])
        with pytest.raises(ValueError, match="review-model"):
            world.runner(pipelines=lambda name: bare).loop_reviewer()


class TestReviewerChange:
    def test_the_reviewer_is_not_looked_up_when_no_loop_on_replay_is_recorded(
        self, world: World
    ) -> None:
        world.records.write_replay(RECORD_ID, make_replay())

        def forbidden(kind: CaseKind) -> LoopReviewer:
            raise AssertionError("no loop-on replay is recorded, so no lookup")

        services = SimpleNamespace(store=world.records, loop_reviewer=forbidden)
        cases = {make_replay().case_id: world.case}
        check_loop_reviewer(services, make_replay().benchmark_id, cases)  # type: ignore[arg-type]

    def test_a_recorded_loop_on_replay_with_another_reviewer_refuses_at_planning(
        self, world: World
    ) -> None:
        recorded = loop_replay(LoopReviewer("old-alias", "old-model", False))
        world.records.write_replay(RECORD_ID, recorded)
        services = SimpleNamespace(store=world.records, loop_reviewer=lambda kind: REVIEWER)
        cases = {recorded.case_id: world.case}
        with pytest.raises(BenchmarkRefusal, match=f"old-alias.*{FIX_REVIEWED_PIPELINE}"):
            check_loop_reviewer(services, recorded.benchmark_id, cases)  # type: ignore[arg-type]

    def test_a_changed_p6_reviewer_refuses_slice_replays_naming_p6(self, world: World) -> None:
        slice_case = BenchmarkCase.build(
            project_id=world.case.project_id,
            kind=CaseKind.SLICE,
            start_sha="a" * 40,
            reference_sha="b" * 40,
            task_text="slice task",
            hidden_tests=(),
            hidden_fixtures=(),
            superseded_tests=(),
            excluded_tests=(),
            grader_commands=(),
            provenance=world.case.provenance,
        )
        recorded = loop_replay(LoopReviewer("old-alias", "old-model", False))
        world.records.write_replay(RECORD_ID, recorded)
        services = SimpleNamespace(store=world.records, loop_reviewer=lambda kind: REVIEWER)
        cases = {recorded.case_id: slice_case}
        with pytest.raises(BenchmarkRefusal) as caught:
            check_loop_reviewer(services, recorded.benchmark_id, cases)  # type: ignore[arg-type]
        assert "old-alias" in str(caught.value) and "haiku-line-pass" in str(caught.value)
        assert "P6" in str(caught.value)
