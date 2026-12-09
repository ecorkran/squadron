"""``run_grading``: resume and retry-harness (slice 425 Task 36; the estimate went in 428)."""

from __future__ import annotations

import logging
from pathlib import Path

import pytest

from squadron.benchmark.grade_plan import GradePlan
from squadron.benchmark.grade_runner import GradeSummary
from squadron.metrology.benchmark_models import BenchmarkCase
from squadron.metrology.benchmark_replay_enums import AbsenceClass
from squadron.metrology.benchmark_replay_models import ImplementationReplay
from squadron.metrology.errors import MetrologyStoreError
from squadron.metrology.grade_models import GradeAbsence
from tests.benchmark.grade_support import World, make_world
from tests.benchmark.grading_fixtures import GradingRepo
from tests.benchmark.test_grade_plan import make_replay, plan
from tests.benchmark.test_grade_records import make_implementation, make_reference
from tests.benchmark.test_grade_runner import Calls, FakeGrader, run
from tests.metrology.test_benchmark_store import make_case


def replays_for_two_configs(
    cases: list[BenchmarkCase], samples: int = 3
) -> list[tuple[str, ImplementationReplay]]:
    out: list[tuple[str, ImplementationReplay]] = []
    for case in cases:
        for alias in ("opus", "sol"):
            for sample in range(samples):
                record_id, replay = make_replay(case, sample)
                config = replay.config.model_copy(update={"alias": alias, "model": f"{alias}-model"})
                out.append((f"{record_id}-{alias}", replay.model_copy(update={"config": config})))
    return out


def start(
    tmp_path: Path, repo: GradingRepo, cases: list[BenchmarkCase], replays, **plan_kwargs: object
) -> tuple[World, GradePlan]:
    world = make_world(tmp_path, repo)
    return world, plan(world.store, cases, replays, **plan_kwargs)  # type: ignore[arg-type]


def grade(
    world: World, grade_plan: GradePlan, tmp_path: Path, **kwargs: object
) -> tuple[GradeSummary, Calls, list[str]]:
    calls: Calls = []
    lines: list[str] = []
    grader = FakeGrader(world, calls, on_call=kwargs.pop("on_call", None))  # type: ignore[arg-type]
    summary = run(world, grade_plan, grader, lines, tmp_path / "locks")
    return summary, calls, lines


def test_a_second_run_grades_nothing_new(tmp_path: Path, grading_repo: GradingRepo) -> None:
    case = make_case()
    replays = [make_replay(case, 0), make_replay(case, 1)]
    world, first_plan = start(tmp_path, grading_repo, [case], replays)
    _, first_calls, _ = grade(world, first_plan, tmp_path)
    assert len(first_calls) == 3  # one reference and two replays

    second_plan = plan(world.store, [case], replays)
    assert (second_plan.references, second_plan.replays) == ((), ())
    _, second_calls, lines = grade(world, second_plan, tmp_path)
    assert second_calls == []
    assert "nothing to grade" in lines[0]


def test_a_harness_absent_grade_is_skipped_then_retried_and_the_deleted_count_is_reported(
    tmp_path: Path, grading_repo: GradingRepo
) -> None:
    case = make_case()
    record_id, replay = make_replay(case, 0)
    world, base = start(tmp_path, grading_repo, [case], [(record_id, replay)])
    grader_identity = base.grader
    digest = replay.environment.identity_digest  # type: ignore[union-attr]
    world.store.write_grade(
        make_implementation(
            replay_id=record_id,
            grader=grader_identity,
            result=None,
            absence=GradeAbsence.REVIEW_FAILED,
            absence_class=AbsenceClass.HARNESS,
        )
    )
    world.store.write_reference_grade(
        make_reference(
            case_id=case.case_id,
            grader=grader_identity,
            environment_digest=digest,
            result=None,
            absence=GradeAbsence.ENVIRONMENT_FAILED,
            baseline_nodes=None,
            baseline_snapshot=None,
            review_floor=None,
        )
    )

    skipped = plan(world.store, [case], [(record_id, replay)])
    assert (skipped.references, skipped.replays) == ((), ())

    retried = plan(world.store, [case], [(record_id, replay)], retry_harness=True)
    summary, calls, lines = grade(world, retried, tmp_path)
    assert summary.deleted_stale == 2
    assert any("removed 2 harness-absent grade records" in line for line in lines)
    assert [kind for kind, _ in calls] == ["reference", "replay"]  # the reference graded again
    stored = [g for _, g in world.store.grades_for("bench-3f9c")]
    assert [g.absence for g in stored] == [None]


def test_an_interrupted_grade_leaves_no_record_and_the_rerun_grades_it(
    tmp_path: Path, grading_repo: GradingRepo
) -> None:
    case = make_case()
    replays = [make_replay(case, 0)]
    world, first_plan = start(tmp_path, grading_repo, [case], replays)

    def die_on_the_replay(count: int) -> None:
        if count == 2:
            raise RuntimeError("killed mid-grade")

    with pytest.raises(RuntimeError, match="killed"):
        grade(world, first_plan, tmp_path, on_call=die_on_the_replay)
    assert world.store.grades_for("bench-3f9c") == []

    rerun = plan(world.store, [case], replays)
    assert rerun.references == ()  # the reference finished before the interruption
    assert len(rerun.replays) == 1
    _, calls, _ = grade(world, rerun, tmp_path)
    assert [kind for kind, _ in calls] == ["replay"]
    assert len(world.store.grades_for("bench-3f9c")) == 1


def test_a_store_write_failure_stops_the_run_with_an_error_log(
    tmp_path: Path, grading_repo: GradingRepo, caplog: pytest.LogCaptureFixture
) -> None:
    case = make_case()
    world, grade_plan = start(tmp_path, grading_repo, [case], [make_replay(case, 0)])
    inner = world.store._store  # pyright: ignore[reportPrivateUsage]

    def boom(record_id: str, record: object) -> None:
        raise MetrologyStoreError("disk full")

    inner.write_record = boom  # type: ignore[method-assign]
    with caplog.at_level(logging.ERROR), pytest.raises(MetrologyStoreError, match="disk full"):
        grade(world, grade_plan, tmp_path)
    assert any("Failed to write grade record" in r.getMessage() for r in caplog.records)
    assert not list((tmp_path / "locks").glob("*.lock"))  # the lock is released


def test_the_summary_counts_outcomes_and_absence_kinds(
    tmp_path: Path, grading_repo: GradingRepo
) -> None:
    case = make_case()
    world, grade_plan = start(tmp_path, grading_repo, [case], [make_replay(case, 0)])
    summary, _, _ = grade(world, grade_plan, tmp_path)
    assert summary.references_graded == 1
    assert summary.replays_graded == 1
    assert summary.passed == 2
    assert summary.failed == 0
    assert sum(summary.absences.values()) == 0
