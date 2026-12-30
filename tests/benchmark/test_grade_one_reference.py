"""``grade_one`` for a reference: the shipped code measured, and its floor (slices 425, 428)."""

from __future__ import annotations

import logging
from dataclasses import replace
from pathlib import Path

import pytest

from squadron.benchmark.adapter import NodeOutcome
from squadron.benchmark.grade_budget import GradeCapReached, ReviewBudget
from squadron.benchmark.grade_one import grade_one
from squadron.benchmark.grade_review import ReviewFailed
from squadron.metrology.grade_models import GradeAbsence, ReviewOutcome
from squadron.metrology.grade_records import ReferenceGrade
from squadron.review.models import Severity
from tests.benchmark.grade_support import (
    OTHER_ENVIRONMENT,
    World,
    make_world,
    passing_suite,
)
from tests.benchmark.grading_fixtures import START_TEST_IDS, GradingRepo
from tests.benchmark.test_grade_identity import finding


def outcome(count: int, cost: float | None = 0.1) -> ReviewOutcome:
    return ReviewOutcome(
        findings=tuple(finding(Severity.CONCERN, i) for i in range(count)),
        unnormalized_count=0,
        cost_usd=cost,
        rules_hash=None,
    )


class FloorReviewer:
    """Returns a scripted number of findings per call; records each call's tree HEAD."""

    def __init__(self, counts: list[int], fail_on: int | None = None) -> None:
        self._counts = counts
        self._fail_on = fail_on
        self.calls = 0

    def __call__(self, tree: Path, base: str) -> ReviewOutcome:
        self.calls += 1
        if self.calls == self._fail_on:
            raise ReviewFailed("the review timed out")
        return outcome(self._counts[self.calls - 1])


def reference_world(tmp_path: Path, repo: GradingRepo, **kwargs: object) -> World:
    options: dict[str, object] = {
        "reviewer": FloorReviewer([2, 4, 3]),
        "suites": passing_suite(),
    }
    options.update(kwargs)
    return make_world(tmp_path, repo, **options)  # type: ignore[arg-type]


def test_the_floor_runs_review_floor_runs_times_and_reduces_their_findings(
    tmp_path: Path, grading_repo: GradingRepo
) -> None:
    reviewer = FloorReviewer([2, 4, 3])
    world = reference_world(tmp_path, grading_repo, reviewer=reviewer)
    record = grade_one(world.case, world.reference_target(), world.deps)
    assert isinstance(record, ReferenceGrade)
    assert reviewer.calls == world.deps.grader.review_floor_runs == 3
    assert record.review_floor is not None
    assert (record.review_floor.min, record.review_floor.max, record.review_floor.mean) == (2, 4, 3.0)
    assert record.result is not None
    assert len(record.result.reviews) == 3
    assert record.grading_cost_usd == pytest.approx(0.3)


def test_one_failing_floor_run_is_review_failed_with_no_floor(
    tmp_path: Path, grading_repo: GradingRepo, caplog: pytest.LogCaptureFixture
) -> None:
    world = reference_world(tmp_path, grading_repo, reviewer=FloorReviewer([2, 4, 3], fail_on=2))
    with caplog.at_level(logging.ERROR):
        record = grade_one(world.case, world.reference_target(), world.deps)
    assert isinstance(record, ReferenceGrade)
    assert record.absence is GradeAbsence.REVIEW_FAILED
    assert record.review_floor is None
    assert record.result is None
    assert any(r.levelno == logging.ERROR for r in caplog.records)


def test_a_cap_reached_after_the_second_floor_run_stops_before_the_third(
    tmp_path: Path, grading_repo: GradingRepo
) -> None:
    budget = ReviewBudget(cap_usd=0.15, per_review_usd=0.1)
    reviewer = FloorReviewer([2, 4, 3])
    world = reference_world(tmp_path, grading_repo, reviewer=reviewer, budget=budget)
    with pytest.raises(GradeCapReached):
        grade_one(world.case, world.reference_target(), world.deps)
    assert reviewer.calls == 2
    assert world.store.grades_for("bench-1") == []
    assert (
        world.store.get_reference_grade(
            world.case.case_id,
            world.deps.grader.digest,
            world.factory.identity.identity_digest,
        )
        is None
    )


def test_a_reference_whose_suite_fails_is_graded_and_kept(
    tmp_path: Path, grading_repo: GradingRepo
) -> None:
    """Slice 428 D9 reverses ``..._is_reference_failed_grade``: the failure no longer makes the
    reference an absence; its record keeps the measured counts and the stored case stays usable."""
    failing = START_TEST_IDS[0]
    world = reference_world(
        tmp_path, grading_repo, suites=passing_suite(outcomes={failing: NodeOutcome.FAILED})
    )
    record = grade_one(world.case, world.reference_target(), world.deps)
    assert isinstance(record, ReferenceGrade)
    assert record.absence is None
    assert record.result is not None
    assert (record.result.suite_passed, record.result.suite_failed) == (1, 1)
    assert record.review_floor is not None
    stored = world.store.get_reference_grade(
        world.case.case_id, world.deps.grader.digest, world.factory.identity.identity_digest
    )
    assert stored == record


def test_the_reference_is_measured_by_the_same_suite_counts_as_a_replay(
    tmp_path: Path, grading_repo: GradingRepo
) -> None:
    world = reference_world(tmp_path, grading_repo)
    record = grade_one(world.case, world.reference_target(), world.deps)
    assert isinstance(record, ReferenceGrade)
    assert record.result is not None
    assert record.result.suite_passed == len(START_TEST_IDS)
    assert (record.result.suite_failed, record.result.suite_errors) == (0, 0)
    assert (record.result.producer_new_passed, record.result.producer_new_failed) == (0, 0)


def test_a_reference_is_written_once_per_case_grader_and_environment(
    tmp_path: Path, grading_repo: GradingRepo
) -> None:
    world = reference_world(tmp_path, grading_repo)
    record = grade_one(world.case, world.reference_target(), world.deps)
    digest = world.factory.identity.identity_digest
    assert (
        world.store.get_reference_grade(world.case.case_id, world.deps.grader.digest, digest) == record
    )

    other_world = reference_world(tmp_path / "other", grading_repo, identity=OTHER_ENVIRONMENT)
    other_world.deps = replace(other_world.deps, store=world.store)
    other = grade_one(
        other_world.case, other_world.reference_target(OTHER_ENVIRONMENT), other_world.deps
    )
    assert isinstance(other, ReferenceGrade)
    assert other.environment_digest == OTHER_ENVIRONMENT.identity_digest
    grader = world.deps.grader.digest
    assert (
        world.store.get_reference_grade(world.case.case_id, grader, OTHER_ENVIRONMENT.identity_digest)
        == other
    )
    assert world.store.get_reference_grade(world.case.case_id, grader, digest) == record
