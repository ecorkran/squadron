"""The public report (slice 429 Task 34, D9)."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pytest

from squadron.benchmark.report_public import build_public_report
from squadron.benchmark.report_public_models import TRAINING_DATA_LINE, PublicReport
from squadron.benchmark.report_public_render import render_public_json, render_public_text
from squadron.metrology.benchmark_replay_enums import (
    AbsenceClass,
    LeakVerdict,
    ProducerOutcome,
    ReplayArm,
)
from squadron.metrology.benchmark_replay_models import LeakScanResult, ReviewLoopOutcome
from squadron.metrology.grade_models import GradeAbsence
from squadron.metrology.public_case_models import PassCount, PublicGrade
from squadron.metrology.replay_models import ProducerConfigRef
from squadron.review.models import Verdict
from tests.benchmark.public_grade_support import NOW, GradeEnv, make_grade_env
from tests.metrology.test_benchmark_replay_models import _config  # pyright: ignore

OPUS = _config()
SONNET = ProducerConfigRef(
    alias="sonnet",
    model="claude-sonnet-5-5",
    profile="sdk",
    effort_sent="high",
    tool_use=True,
    max_output_tokens=None,
)
LOOP, SOLO = ReplayArm.REVIEW_LOOP, ReplayArm.PRODUCER_ONLY
INSTANCES = ("i-1", "i-2", "i-3", "i-4", "i-5")


class Fixture:
    """A public benchmark of two configs under both arms, one sample, with grades."""

    def __init__(self, tmp_path: Path, instances: tuple[str, ...] = INSTANCES[:3]) -> None:
        self.env: GradeEnv = make_grade_env(tmp_path)
        self.env.benchmark = self.env.benchmark.model_copy(
            update={"configs": (OPUS, SONNET), "samples": 1}
        )
        self.instances = instances
        self.grades: list[PublicGrade] = []
        self.replay_ids: dict[tuple[str, str, ReplayArm], str] = {}

    def add(
        self,
        instance: str,
        config: ProducerConfigRef,
        arm: ReplayArm,
        *,
        resolved: bool = True,
        cost: float | None = 1.0,
        review_cost: float | None = None,
        edited_tests: int = 0,
        graded: bool = True,
        absence: GradeAbsence | None = None,
        sample: int = 0,
    ) -> str:
        # The env's replay id carries no config, so two configs of one case would collide.
        env_id = self.env.replay(instance, arm=arm, config=config, sample=sample)
        replay_id = f"{env_id}-{config.alias}"
        index = next(i for i, (rid, _) in enumerate(self.env.replays) if rid == env_id)
        loop = (
            ReviewLoopOutcome(
                reviewer_alias="haiku",
                reviewer_model="claude-haiku-5-5",
                effort_sent=None,
                max_revisions=2,
                reviews_run=1,
                revisions_run=0,
                final_verdict=Verdict.PASS,
                review_cost_usd=review_cost,
            )
            if arm is LOOP
            else None
        )
        replay = self.env.replays[index][1].model_copy(update={"cost_usd": cost, "review_loop": loop})
        self.env.replays[index] = (replay_id, replay)
        self.replay_ids[(instance, config.alias, arm)] = replay_id
        if graded:
            self.grades.append(
                self.grade(replay_id, instance, config, arm, sample, resolved, edited_tests, absence)
            )
        return replay_id

    def grade(
        self,
        replay_id: str,
        instance: str,
        config: ProducerConfigRef,
        arm: ReplayArm,
        sample: int,
        resolved: bool,
        edited_tests: int,
        absence: GradeAbsence | None,
        digest: str | None = None,
    ) -> PublicGrade:
        case_id = next(
            c.case_id for c in self.env.cases.values() if instance in c.provenance.source_ref
        )
        counts: dict[str, Any] = (
            {"resolved": None, "fail_to_pass": None, "pass_to_pass": None}
            if absence
            else {
                "resolved": resolved,
                "fail_to_pass": PassCount(passed=int(resolved), total=1),
                "pass_to_pass": PassCount(passed=3, total=3),
            }
        )
        return PublicGrade(
            benchmark_id=self.env.benchmark.benchmark_id,
            replay_id=replay_id,
            case_id=case_id,
            config=config,
            arm=arm,
            sample=sample,
            grader_digest=digest or self.env.grader.digest,
            test_files_edited=edited_tests,
            absence=absence,
            detail="the harness failed" if absence else None,
            harness_version=self.env.grader.harness_version,
            image_id=None,
            wall_seconds=1.0,
            created_at=NOW,
            **counts,
        )

    def add_loop_arm(self, config: ProducerConfigRef) -> None:
        """The config's loop-on replays, so a test of the loop-off arm has every row planned."""
        for instance in self.instances:
            self.add(instance, config, LOOP)

    def fill(self, resolved: dict[tuple[str, ReplayArm], bool] | None = None) -> None:
        """Every instance under every config and arm; *resolved* picks the failures."""
        resolved = resolved or {}
        for instance in self.instances:
            for config in (OPUS, SONNET):
                for arm in (SOLO, LOOP):
                    self.add(
                        instance,
                        config,
                        arm,
                        resolved=resolved.get((config.alias, arm), True),
                        review_cost=0.25 if arm is LOOP else None,
                    )

    def report(self) -> PublicReport:
        return build_public_report(
            self.env.benchmark,
            self.env.cases,
            self.env.replays,
            self.grades,
            self.env.grader,
        )


@pytest.fixture
def fx(tmp_path: Path) -> Fixture:
    return Fixture(tmp_path)


def test_two_configs_and_two_arms_give_four_rows(fx: Fixture) -> None:
    fx.fill()
    report = fx.report()
    assert sorted(row.label for row in report.rows) == [
        "opus producer_only",
        "opus review_loop",
        "sonnet producer_only",
        "sonnet review_loop",
    ]
    assert all(row.cases == 3 and row.samples == 1 for row in report.rows)
    assert report.counts.compared == 3 and report.counts.dropped == 0


def test_each_configs_loop_pair_is_listed_first(fx: Fixture) -> None:
    fx.fill()
    pairs = fx.report().pairs
    assert len(pairs) == 6
    assert [pair.loop_pair for pair in pairs] == [True, True, False, False, False, False]
    first = {(p.comparison.label_a, p.comparison.label_b) for p in pairs[:2]}
    assert first == {
        ("opus review_loop", "opus producer_only"),
        ("sonnet review_loop", "sonnet producer_only"),
    }


def test_a_harness_absence_in_a_grade_drops_the_case_from_every_row(fx: Fixture) -> None:
    fx.fill()
    lost = fx.replay_ids["i-2", "sonnet", LOOP]
    fx.grades = [g for g in fx.grades if g.replay_id != lost]
    fx.grades.append(
        fx.grade(lost, "i-2", SONNET, LOOP, 0, False, 0, GradeAbsence.GRADER_INFRA_FAILURE)
    )
    report = fx.report()
    assert report.counts.dropped == 1 and report.counts.compared == 2
    assert all(row.cases == 2 for row in report.rows)


def test_a_patch_that_does_not_apply_drops_the_case_and_is_counted(fx: Fixture) -> None:
    fx.fill()
    lost = fx.replay_ids["i-2", "sonnet", LOOP]
    fx.grades = [g for g in fx.grades if g.replay_id != lost]
    fx.grades.append(fx.grade(lost, "i-2", SONNET, LOOP, 0, False, 0, GradeAbsence.DIFF_APPLY_FAILED))
    report = fx.report()
    assert report.counts.dropped == 1 and report.counts.compared == 2
    assert all(row.cases == 2 for row in report.rows)


def test_a_harness_absence_in_a_replay_drops_the_case(fx: Fixture) -> None:
    fx.fill()
    replay_id = fx.replay_ids["i-1", "opus", SOLO]
    index = next(i for i, (rid, _) in enumerate(fx.env.replays) if rid == replay_id)
    broken = fx.env.replays[index][1].model_copy(
        update={"absence": AbsenceClass.HARNESS, "outcome": ProducerOutcome.ENVIRONMENT_FAILED}
    )
    fx.env.replays[index] = (replay_id, broken)
    report = fx.report()
    assert report.counts.dropped == 1
    assert all(row.cases == 2 for row in report.rows)


def test_a_leak_flagged_replay_drops_the_case_as_a_harness_absence_did(fx: Fixture) -> None:
    """Slice 428 D7: the flag (no absence on the record) reports as it did before."""
    fx.fill()
    replay_id = fx.replay_ids["i-1", "opus", SOLO]
    index = next(i for i, (rid, _) in enumerate(fx.env.replays) if rid == replay_id)
    leak = LeakScanResult(
        verdict=LeakVerdict.LEAKED, rules_version=1, tool_calls_seen=3, hits=(), detail=""
    )
    leaked = fx.env.replays[index][1].model_copy(update={"leak": leak})
    assert leaked.absence is None
    fx.env.replays[index] = (replay_id, leaked)
    report = fx.report()
    assert report.counts.dropped == 1
    assert all(row.cases == 2 for row in report.rows)


def test_a_config_absence_counts_as_a_fail_and_is_listed_by_kind(fx: Fixture) -> None:
    fx.fill()
    replay_id = fx.replay_ids["i-1", "opus", SOLO]
    index = next(i for i, (rid, _) in enumerate(fx.env.replays) if rid == replay_id)
    failed = fx.env.replays[index][1].model_copy(
        update={
            "absence": AbsenceClass.CONFIG,
            "outcome": ProducerOutcome.NO_COMMIT,
            "diff": None,
            "commit_sha": None,
        }
    )
    fx.env.replays[index] = (replay_id, failed)
    fx.grades = [g for g in fx.grades if g.replay_id != replay_id]
    row = next(r for r in fx.report().rows if r.label == "opus producer_only")
    assert row.cases == 3
    assert row.resolved_fraction == pytest.approx(2 / 3)
    assert row.config_absences == {ProducerOutcome.NO_COMMIT.value: 1}
    assert "no_commit 1" in render_public_text(fx.report())


def test_a_row_shows_how_many_set_test_files_its_diffs_edit(fx: Fixture) -> None:
    fx.add("i-1", OPUS, SOLO, edited_tests=2)
    fx.add("i-2", OPUS, SOLO, edited_tests=1)
    fx.add("i-3", OPUS, SOLO)
    fx.add_loop_arm(OPUS)
    fx.env.benchmark = fx.env.benchmark.model_copy(update={"configs": (OPUS,)})
    row = next(r for r in fx.report().rows if r.arm is SOLO)
    assert (row.test_files_edited, row.replays_editing_tests) == (3, 2)
    assert "set test files edited: 3 (replays: 2)" in render_public_text(fx.report())


def test_a_committed_replay_without_a_grade_leaves_the_case_incomplete(fx: Fixture) -> None:
    fx.fill()
    ungraded = fx.replay_ids["i-3", "opus", LOOP]
    fx.grades = [g for g in fx.grades if g.replay_id != ungraded]
    report = fx.report()
    assert report.counts.incomplete == 1 and report.counts.compared == 2


def test_a_missing_replay_leaves_the_case_incomplete(fx: Fixture) -> None:
    fx.fill()
    fx.env.replays = [
        (rid, r) for rid, r in fx.env.replays if rid != fx.replay_ids["i-1", "sonnet", SOLO]
    ]
    assert fx.report().counts.incomplete == 1


def test_a_grade_under_another_grader_is_not_read(fx: Fixture) -> None:
    fx.fill()
    first = fx.grades[0]
    fx.grades[0] = first.model_copy(update={"grader_digest": "0" * 64})
    assert fx.report().counts.incomplete == 1


def test_a_second_replay_of_one_sample_is_refused(fx: Fixture) -> None:
    fx.fill()
    replay_id, replay = fx.env.replays[0]
    fx.env.replays.append((f"{replay_id}-again", replay))
    with pytest.raises(ValueError, match="recorded twice"):
        fx.report()


def test_a_row_with_nothing_resolved_says_no_resolved_case(fx: Fixture) -> None:
    fx.fill({("opus", SOLO): False})
    report = fx.report()
    row = next(r for r in report.rows if r.label == "opus producer_only")
    assert row.cost_per_resolved_usd is None and row.resolved_replays == 0
    text = render_public_text(report)
    assert "per resolved case no resolved case" in text
    assert "per resolved case $1.00" in text


def test_cost_figures_and_the_review_share(fx: Fixture) -> None:
    fx.fill()
    solo = next(r for r in fx.report().rows if r.label == "opus producer_only")
    loop = next(r for r in fx.report().rows if r.label == "opus review_loop")
    assert (solo.total_cost_usd, solo.mean_cost_usd) == (3.0, 1.0)
    assert solo.cost_per_resolved_usd == 1.0 and solo.review_share is None
    assert loop.review_share == pytest.approx(0.25)


def test_an_unpriced_replay_is_counted_and_left_out_of_the_cost(fx: Fixture) -> None:
    fx.add("i-1", OPUS, SOLO, cost=None)
    fx.add("i-2", OPUS, SOLO, cost=2.0)
    fx.add("i-3", OPUS, SOLO, cost=4.0)
    fx.add_loop_arm(OPUS)
    fx.env.benchmark = fx.env.benchmark.model_copy(update={"configs": (OPUS,)})
    row = next(r for r in fx.report().rows if r.arm is SOLO)
    assert (row.unpriced_replays, row.mean_cost_usd, row.total_cost_usd) == (1, 3.0, 6.0)


def test_the_mean_paired_cost_difference_is_per_case(fx: Fixture) -> None:
    for instance in fx.instances:
        fx.add(instance, OPUS, LOOP, cost=3.0, review_cost=1.0)
        fx.add(instance, OPUS, SOLO, cost=2.0)
    fx.env.benchmark = fx.env.benchmark.model_copy(update={"configs": (OPUS,)})
    (pair,) = fx.report().pairs
    assert pair.mean_cost_difference_usd == pytest.approx(1.0)
    assert pair.comparison.mean_difference == 0.0
    assert "cost difference +$1.00" in render_public_text(fx.report())


def test_two_cases_are_too_few_to_judge_a_pair(tmp_path: Path) -> None:
    fx = Fixture(tmp_path, INSTANCES[:2])
    fx.fill()
    text = render_public_text(fx.report())
    assert text.count("too few cases (2)") == 6


def test_enough_cases_give_an_interval_and_a_verdict(tmp_path: Path) -> None:
    fx = Fixture(tmp_path, INSTANCES)
    fx.fill({("opus", SOLO): False})
    text = render_public_text(fx.report())
    assert "opus review_loop vs opus producer_only: +1.00 [+1.00, +1.00]" in text
    assert "opus review_loop ahead" in text
    assert "too few cases" not in text


def test_the_text_opens_with_the_training_data_line(fx: Fixture) -> None:
    fx.fill()
    assert render_public_text(fx.report()).splitlines()[0] == TRAINING_DATA_LINE


def test_the_json_carries_the_same_model_and_no_composite(fx: Fixture) -> None:
    fx.fill()
    report = fx.report()
    payload = json.loads(render_public_json(report))
    assert PublicReport.model_validate(payload) == report
    names: set[str] = set()

    def collect(node: Any) -> None:
        if isinstance(node, dict):
            for key, value in node.items():  # pyright: ignore[reportUnknownVariableType]
                names.add(str(key))  # pyright: ignore[reportUnknownArgumentType]
                collect(value)
        elif isinstance(node, list):
            for value in node:  # pyright: ignore[reportUnknownVariableType]
                collect(value)

    collect(payload)
    assert not {n for n in names if any(w in n for w in ("composite", "overall", "score", "rank"))}
    assert payload["training_data_notice"] == TRAINING_DATA_LINE


def test_a_benchmark_with_no_replay_reports_every_case_incomplete(fx: Fixture) -> None:
    fx.env.case("i-1")
    report = fx.report()
    assert report.counts.incomplete == 1 and report.counts.compared == 0
    assert len(report.rows) == 4 and all(row.resolved_fraction is None for row in report.rows)
    assert "too few cases (0)" in render_public_text(report)
