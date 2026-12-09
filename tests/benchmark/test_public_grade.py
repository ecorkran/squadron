"""Public grading through the set's harness (slice 429 Task 31, D8)."""

from __future__ import annotations

import logging
from pathlib import Path

import pytest

from squadron.benchmark import public_harness
from squadron.benchmark.grade_matrix import row_key_of
from squadron.benchmark.public_grade import grade_public
from squadron.benchmark.public_grade_plan import (
    PublicGradeOptions,
    group_run_id,
    plan_public_grading,
)
from squadron.benchmark.public_harness import PublicHarnessError
from squadron.core.process_runner import ProcessTimedOutError
from squadron.metrology.benchmark_replay_enums import LeakVerdict, ProducerOutcome, ReplayArm
from squadron.metrology.benchmark_replay_models import ImplementationReplay, LeakScanResult
from squadron.metrology.grade_models import GradeAbsence
from squadron.metrology.public_case_models import PublicGrade
from squadron.metrology.public_case_store import public_grade_id
from tests.benchmark.public_grade_support import (
    INSTALL_TIMEOUT_S,
    MISSING,
    NO_TEST_RESULT,
    NOT_APPLIED,
    RESOLVED,
    SUITE_TIMEOUT_S,
    TIMED_OUT,
    UNRESOLVED,
    GradeEnv,
    diff_for,
    make_grade_env,
    set_test_file,
)
from tests.benchmark.public_support import docker_failed

WARNING = logging.WARNING


@pytest.fixture
def env(tmp_path: Path) -> GradeEnv:
    return make_grade_env(tmp_path)


def _grade(env: GradeEnv, options: PublicGradeOptions | None = None) -> list[PublicGrade]:
    return grade_public(
        env.benchmark, env.cases, env.replays, options or PublicGradeOptions(), env.deps()
    )


def _one(env: GradeEnv, verdict: str) -> PublicGrade:
    env.verdicts["i-1"] = verdict
    env.replay("i-1")
    (grade,) = _grade(env)
    return grade


def test_resolved_is_a_pass_with_counts(env: GradeEnv) -> None:
    grade = _one(env, RESOLVED)
    assert grade.resolved is True
    assert grade.absence is None
    assert grade.fail_to_pass is not None and grade.pass_to_pass is not None
    assert grade.benchmark_id == env.benchmark.benchmark_id
    assert grade.harness_version == public_harness.PUBLIC_HARNESS_VERSION
    assert grade.grader_digest == env.grader.digest


def test_unresolved_is_a_fail_with_counts(env: GradeEnv) -> None:
    grade = _one(env, UNRESOLVED)
    assert grade.resolved is False
    assert grade.absence is None
    assert grade.fail_to_pass is not None and grade.pass_to_pass is not None
    assert grade.fail_to_pass.passed < grade.fail_to_pass.total


def test_a_patch_that_did_not_apply_is_diff_apply_failed(env: GradeEnv) -> None:
    grade = _one(env, NOT_APPLIED)
    assert grade.absence is GradeAbsence.DIFF_APPLY_FAILED
    assert grade.resolved is None
    assert grade.absence_class is not None and grade.absence_class.value == "harness"


def test_a_test_timeout_is_grader_timeout(env: GradeEnv) -> None:
    grade = _one(env, TIMED_OUT)
    assert grade.absence is GradeAbsence.GRADER_TIMEOUT


def test_a_report_with_no_test_output_is_infra_failure_and_warns(
    env: GradeEnv, caplog: pytest.LogCaptureFixture
) -> None:
    caplog.set_level(WARNING)
    grade = _one(env, NO_TEST_RESULT)
    assert grade.absence is GradeAbsence.GRADER_INFRA_FAILURE
    assert grade.detail == "image vanished"
    assert any("no test result" in record.message for record in caplog.records)


def test_no_report_is_infra_failure_and_warns(env: GradeEnv, caplog: pytest.LogCaptureFixture) -> None:
    caplog.set_level(WARNING)
    grade = _one(env, MISSING)
    assert grade.absence is GradeAbsence.GRADER_INFRA_FAILURE
    assert grade.detail is not None and "left no report" in grade.detail
    assert any(
        record.levelno == WARNING and "left no report" in record.message for record in caplog.records
    )


def test_the_overall_bound_kills_the_harness_and_unreported_instances_time_out(
    env: GradeEnv, caplog: pytest.LogCaptureFixture
) -> None:
    caplog.set_level(WARNING)
    env.harness_outcome = ProcessTimedOutError(("uv",), 1.0)
    env.verdicts.update({"i-1": MISSING, "i-2": MISSING})
    env.replay("i-1")
    env.replay("i-2")
    grades = _grade(env)
    assert {grade.absence for grade in grades} == {GradeAbsence.GRADER_TIMEOUT}
    assert len(grades) == 2
    assert env.harness is not None
    assert env.harness.calls[0].timeout == SUITE_TIMEOUT_S * 2 + INSTALL_TIMEOUT_S
    warnings = [record.message for record in caplog.records if record.levelno == WARNING]
    assert any("timed out" in message for message in warnings)
    assert any("killed" in message for message in warnings)


def test_a_failed_harness_run_logs_the_end_of_its_output(
    env: GradeEnv, caplog: pytest.LogCaptureFixture
) -> None:
    caplog.set_level(WARNING)
    env.harness_outcome = docker_failed((), code=2, stderr="x" * 5000 + "THE-END")
    env.verdicts["i-1"] = MISSING
    env.replay("i-1")
    (grade,) = _grade(env)
    assert grade.absence is GradeAbsence.GRADER_INFRA_FAILURE
    assert any(
        record.levelno == WARNING and "exited 2" in record.message and "THE-END" in record.message
        for record in caplog.records
    )


def test_a_diff_editing_a_set_test_file_is_counted(env: GradeEnv) -> None:
    env.replay("i-1", diff=diff_for("sympy/core/basic.py", set_test_file()))
    env.replay("i-2", diff=diff_for("sympy/core/basic.py", "sympy/core/other_tests.py"))
    by_case = {grade.case_id: grade for grade in _grade(env)}
    edited = sorted(grade.test_files_edited for grade in by_case.values())
    assert edited == [0, 1]


def test_only_committed_replays_are_graded(env: GradeEnv) -> None:
    env.replay("i-1", outcome=ProducerOutcome.NO_COMMIT)
    env.replay("i-2", outcome=ProducerOutcome.PRODUCER_FAILED)
    assert _grade(env) == []
    assert env.harness is not None and env.harness.calls == []


@pytest.mark.parametrize("verdict", [LeakVerdict.LEAKED, LeakVerdict.SCAN_UNAVAILABLE])
def test_a_leak_flagged_replay_is_not_graded(env: GradeEnv, verdict: LeakVerdict) -> None:
    """Slice 428 D7: the flag, not an absence, keeps a leaked public replay out of the grade."""
    leak = LeakScanResult(verdict=verdict, rules_version=1, tool_calls_seen=3, hits=(), detail="")
    env.replay("i-1", leak=leak)
    assert _grade(env) == []
    assert env.harness is not None and env.harness.calls == []


def test_a_second_run_evaluates_nothing(env: GradeEnv) -> None:
    env.replay("i-1")
    first = _grade(env)
    assert len(first) == 1
    harness = env.harness
    assert harness is not None and len(harness.calls) == 1
    assert _grade(env) == []
    assert env.harness is not None and env.harness.calls == []
    record_id = public_grade_id(first[0].replay_id, env.grader.digest)
    assert env.store.get_grade(record_id) == first[0]


def test_one_run_per_config_arm_and_sample(env: GradeEnv) -> None:
    for instance in ("i-1", "i-2"):
        env.replay(instance, arm=ReplayArm.PRODUCER_ONLY)
        env.replay(instance, arm=ReplayArm.REVIEW_LOOP)
    env.replay("i-1", sample=1)
    grades = _grade(env)
    assert len(grades) == 5
    assert env.harness is not None
    assert sorted(len(dataset) for dataset in env.harness.datasets) == [1, 2, 2]
    assert len(set(env.harness.run_ids)) == 3


def test_the_predictions_hold_each_replays_diff(env: GradeEnv) -> None:
    env.replay("i-1", diff=diff_for("a.py"))
    env.replay("i-2", diff=diff_for("b.py"))
    _grade(env)
    assert env.harness is not None
    (predictions,) = env.harness.predictions
    assert predictions == {"i-1": diff_for("a.py"), "i-2": diff_for("b.py")}


def test_the_case_option_limits_the_instances(env: GradeEnv) -> None:
    env.replay("i-1")
    env.replay("i-2")
    only = next(iter(env.cases))
    grades = _grade(env, PublicGradeOptions(case_ids={only}))
    assert [grade.case_id for grade in grades] == [only]


def test_the_log_directory_is_removed_after_the_grades_are_written(env: GradeEnv) -> None:
    env.replay("i-1")
    _grade(env)
    assert list((env.root / "logs").iterdir()) == []


def test_the_run_id_is_derived_from_the_benchmark_and_group(env: GradeEnv) -> None:
    env.replay("i-1")
    _grade(env)
    assert env.harness is not None
    (_, replay) = env.replays[0]
    group = (row_key_of(replay), replay.arm, replay.sample)
    assert env.harness.run_ids == [group_run_id(env.benchmark.benchmark_id, group)]
    assert group_run_id("other", group) != group_run_id(env.benchmark.benchmark_id, group)


def _run_id_of(env: GradeEnv, replay: ImplementationReplay) -> str:
    group = (row_key_of(replay), replay.arm, replay.sample)
    return group_run_id(env.benchmark.benchmark_id, group)


def test_different_image_ids_grade_under_one_identity(env: GradeEnv) -> None:
    env.replay("i-1", image_id="aaa")
    env.replay("i-2", image_id="bbb")
    grades = _grade(env)
    assert {grade.image_id for grade in grades} == {"aaa", "bbb"}
    assert {grade.grader_digest for grade in grades} == {env.grader.digest}
    assert {grade.absence for grade in grades} == {None}


def test_a_changed_local_image_is_infra_failure_and_leaves_the_predictions(
    env: GradeEnv, caplog: pytest.LogCaptureFixture
) -> None:
    caplog.set_level(WARNING)
    env.replay("i-1", image_id="recorded", local_image_id="changed")
    env.replay("i-2")
    grades = {grade.replay_id.split("-s")[0]: grade for grade in _grade(env)}
    changed = next(grade for grade in grades.values() if grade.image_id == "changed")
    assert changed.absence is GradeAbsence.GRADER_INFRA_FAILURE
    assert changed.detail is not None and "recorded" in changed.detail and "changed" in changed.detail
    assert env.harness is not None
    assert env.harness.datasets == [["i-2"]]
    assert env.harness.predictions[0].keys() == {"i-2"}
    assert any(
        record.levelno == WARNING and "ran on recorded" in record.message for record in caplog.records
    )


def test_an_image_that_is_not_local_is_infra_failure_with_no_harness_run(
    env: GradeEnv, caplog: pytest.LogCaptureFixture
) -> None:
    caplog.set_level(WARNING)
    env.replay("i-1")
    env.local_images.clear()
    (grade,) = _grade(env)
    assert grade.absence is GradeAbsence.GRADER_INFRA_FAILURE
    assert grade.image_id is None
    assert env.harness is not None and env.harness.calls == []
    assert any("not available locally" in record.message for record in caplog.records)


def test_a_leftover_container_and_log_directory_are_removed_before_a_run(env: GradeEnv) -> None:
    env.replay("i-1")
    env.leftover_containers = "c0ffee\ndeadbeef\n"
    leftover = env.root / "logs" / _run_id_of(env, env.replays[0][1])
    leftover.mkdir()
    (leftover / "stale.txt").write_text("from a killed run")
    _grade(env)
    assert env.docker_script is not None and env.harness is not None
    removed = [call.argv[-2:] for call in env.docker_script.calls_to("rm")]
    assert removed == [("-f", "c0ffee"), ("-f", "deadbeef")]
    (ps,) = env.docker_script.calls_to("ps")
    assert f"name={_run_id_of(env, env.replays[0][1])}" in ps.argv
    assert "stale.txt" not in env.harness.log_dir_contents[0]
    assert not leftover.exists()


def test_a_docker_failure_while_clearing_leftovers_stops_before_any_grade(
    env: GradeEnv, caplog: pytest.LogCaptureFixture
) -> None:
    env.replay("i-1")
    env.docker_ps = docker_failed((), code=1, stderr="daemon down")
    with pytest.raises(PublicHarnessError, match="daemon down"):
        _grade(env)
    assert any(record.levelno >= logging.ERROR for record in caplog.records)
    assert env.harness is not None and env.harness.calls == []
    assert env.store.grades_for(env.benchmark.benchmark_id) == []


def test_retry_harness_regrades_a_harness_absence_and_leaves_other_benchmarks(
    env: GradeEnv,
) -> None:
    env.verdicts["i-1"] = MISSING
    env.verdicts["i-2"] = UNRESOLVED
    env.replay("i-1")
    env.replay("i-2")
    first = {grade.case_id: grade for grade in _grade(env)}
    absent = next(grade for grade in first.values() if grade.absence is not None)
    kept = next(grade for grade in first.values() if grade.absence is None)
    other = absent.model_copy(update={"benchmark_id": "bench-other", "replay_id": "implreplay-zz"})
    env.store.write_grade(other)
    env.verdicts["i-1"] = RESOLVED
    assert _grade(env) == []
    regraded = _grade(env, PublicGradeOptions(retry_harness=True))
    assert [grade.case_id for grade in regraded] == [absent.case_id]
    assert regraded[0].resolved is True
    mine = {grade.case_id: grade for _, grade in env.store.grades_for(env.benchmark.benchmark_id)}
    assert mine[kept.case_id] == kept
    assert mine[absent.case_id].resolved is True
    assert [g for _, g in env.store.grades_for("bench-other")] == [other]


def test_retry_harness_with_a_case_keeps_other_cases_harness_absences(env: GradeEnv) -> None:
    env.verdicts["i-1"] = MISSING
    env.verdicts["i-2"] = MISSING
    env.replay("i-1")
    env.replay("i-2")
    first = {grade.case_id: grade for grade in _grade(env)}
    selected, other = sorted(first)
    env.verdicts["i-1"] = RESOLVED
    env.verdicts["i-2"] = RESOLVED
    options = PublicGradeOptions(retry_harness=True, case_ids=frozenset({selected}))
    regraded = _grade(env, options)
    assert [grade.case_id for grade in regraded] == [selected]
    mine = {grade.case_id: grade for _, grade in env.store.grades_for(env.benchmark.benchmark_id)}
    assert mine[other] == first[other]


def test_the_plan_counts_evaluations_and_names_stale_grades_under_retry(env: GradeEnv) -> None:
    env.verdicts["i-1"] = MISSING
    env.replay("i-1")
    env.replay("i-2")
    env.replay("i-3", outcome=ProducerOutcome.NO_COMMIT)
    options = PublicGradeOptions()

    def plan(given: PublicGradeOptions):  # type: ignore[no-untyped-def]
        return plan_public_grading(env.benchmark, env.cases, env.replays, given, env.store, env.grader)

    assert plan(options).evaluations == 2
    _grade(env)
    assert plan(options).evaluations == 0
    retry = plan(PublicGradeOptions(retry_harness=True))
    assert retry.evaluations == 1
    assert len(retry.stale_record_ids) == 1
    assert env.store.get_grade(retry.stale_record_ids[0]) is not None


def test_each_grade_is_reported_as_it_is_written(env: GradeEnv) -> None:
    env.replay("i-1")
    env.replay("i-2")
    grades = _grade(env)
    assert env.reported == grades
