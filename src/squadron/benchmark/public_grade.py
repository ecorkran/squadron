"""Grading a public benchmark with the set's own harness (slice 429 D8).

One harness run per (config, arm, sample) group: a predictions file with one entry per
committed replay, evaluated against a dataset file written from the stored rows. Each
instance's report becomes a ``PublicGrade``. Nothing here runs 425's sandbox grader, and no
model is called. What to grade is decided by ``public_grade_plan``.

The harness is bounded by ``suite_timeout_s`` per instance and ``suite_timeout_s`` times the
group's instances plus ``install_timeout_s`` overall. An instance with no report is a
timeout when the harness was killed and an infrastructure failure otherwise, and either one
is logged at WARNING and recorded, never silent.
"""

from __future__ import annotations

import logging
import shutil
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

from squadron.benchmark import public_harness
from squadron.benchmark.public_grade_docker import local_image_id, remove_leftovers
from squadron.benchmark.public_grade_plan import (
    GroupKey,
    Member,
    PublicGradeOptions,
    PublicGradePlan,
    PublicGraderIdentity,
    group_run_id,
    plan_public_grading,
)
from squadron.benchmark.public_grade_verdict import Verdict, image_problem, verdict_of
from squadron.benchmark.public_harness import HarnessRun, InstanceReport, InstanceVerdict
from squadron.benchmark.public_import import EvaluateFunction, ReadReportsFunction
from squadron.core.process_runner import ProcessRunner
from squadron.metrology.benchmark_models import BenchmarkCase
from squadron.metrology.benchmark_replay_models import BenchmarkRun, ImplementationReplay
from squadron.metrology.benchmark_store import BenchmarkRecordStore
from squadron.metrology.public_case_models import PublicGrade
from squadron.metrology.public_case_store import PublicCaseRecordStore

_logger = logging.getLogger(__name__)

DATASET_FILE = "dataset.json"
PREDICTIONS_FILE = "predictions.jsonl"


@dataclass(frozen=True)
class PublicGradeDeps:
    """Everything grading touches outside itself."""

    runner: ProcessRunner
    store: PublicCaseRecordStore
    records: BenchmarkRecordStore
    evaluate: EvaluateFunction
    read_reports: ReadReportsFunction
    grader: PublicGraderIdentity
    #: The directory each group's log directory is made in.
    log_root: Path
    suite_timeout_s: float
    install_timeout_s: float
    clock: Callable[[], datetime]
    #: Receives each grade as it is written.
    report: Callable[[PublicGrade], None]


def grade_public(
    benchmark: BenchmarkRun,
    cases: Mapping[str, BenchmarkCase],
    replays: Sequence[tuple[str, ImplementationReplay]],
    options: PublicGradeOptions,
    deps: PublicGradeDeps,
) -> list[PublicGrade]:
    """Plan, then grade; the grades written are returned in group order."""
    plan = plan_public_grading(benchmark, cases, replays, options, deps.store, deps.grader)
    return run_public_grading(plan, deps)


def run_public_grading(plan: PublicGradePlan, deps: PublicGradeDeps) -> list[PublicGrade]:
    """Grade every planned replay. A group's grades are written together after its harness
    run, and its log directory is removed then."""
    removed = deps.store.delete_grades(plan.stale_record_ids)
    if plan.stale_record_ids:
        _logger.info(
            "--retry-harness removed %d harness-absent grades of %s",
            removed,
            plan.benchmark.benchmark_id,
        )
    grades: list[PublicGrade] = []
    for group, members in sorted(
        plan.groups().items(), key=lambda item: group_run_id(plan.benchmark.benchmark_id, item[0])
    ):
        grades.extend(_grade_group(plan.benchmark, group, members, deps))
    return grades


def _grade_group(
    benchmark: BenchmarkRun, group: GroupKey, members: Sequence[Member], deps: PublicGradeDeps
) -> list[PublicGrade]:
    instances = [member.instance for member in members]
    if len(set(instances)) != len(instances):
        raise ValueError(f"a group holds one instance twice: {sorted(instances)}")
    run_id = group_run_id(benchmark.benchmark_id, group)
    log_dir = deps.log_root / run_id
    remove_leftovers(deps.runner, run_id, log_dir)
    images = _images(members, deps)
    runnable = [member for member in members if images[member.replay_id].problem is None]
    overall_s = deps.suite_timeout_s * len(runnable) + deps.install_timeout_s
    run, reports = _evaluate(run_id, log_dir, runnable, overall_s, deps)
    grades = [
        _grade(
            benchmark,
            member,
            images[member.replay_id].problem
            or verdict_of(member.instance, reports[member.instance], run, overall_s),
            images[member.replay_id].local_id,
            run.wall_seconds / len(members),
            deps,
        )
        for member in members
    ]
    for grade in grades:
        deps.store.write_grade(grade)
        deps.report(grade)
    if log_dir.exists():
        shutil.rmtree(log_dir)
    return grades


@dataclass(frozen=True)
class _Image:
    #: The local image's id, ``None`` when it could not be read.
    local_id: str | None
    #: Set when the replay's image is not the local one; the replay is not evaluated.
    problem: Verdict | None


def _images(members: Sequence[Member], deps: PublicGradeDeps) -> dict[str, _Image]:
    """Each replay's recorded image id against the local image's, one inspect per image."""
    local: dict[str, str | None] = {}
    checked: dict[str, _Image] = {}
    for member in members:
        reference = public_harness.image_reference(member.row)
        if reference not in local:
            local[reference] = local_image_id(deps.runner, reference)
        recorded = (
            None if member.replay.environment is None else member.replay.environment.lockfile_sha256
        )
        same = local[reference] is not None and local[reference] == recorded
        problem = (
            None if same else image_problem(member.instance, reference, recorded, local[reference])
        )
        checked[member.replay_id] = _Image(local[reference], problem)
    return checked


def _evaluate(
    run_id: str,
    log_dir: Path,
    members: Sequence[Member],
    overall_s: float,
    deps: PublicGradeDeps,
) -> tuple[HarnessRun, dict[str, InstanceReport | None]]:
    """One harness run over *members*; with none to run, nothing is started."""
    if not members:
        return HarnessRun(None, False, 0.0, ""), {}
    log_dir.mkdir(parents=True)
    public_harness.write_dataset_file(log_dir / DATASET_FILE, [member.row for member in members])
    public_harness.write_predictions_file(
        log_dir / PREDICTIONS_FILE,
        {member.instance: _diff_text(member.replay, deps) for member in members},
    )
    run = deps.evaluate(
        deps.runner,
        log_dir / DATASET_FILE,
        log_dir / PREDICTIONS_FILE,
        run_id,
        log_dir,
        deps.suite_timeout_s,
        overall_s,
    )
    instances = [member.instance for member in members]
    return run, deps.read_reports(log_dir, run_id, instances)


def _diff_text(replay: ImplementationReplay, deps: PublicGradeDeps) -> str:
    if replay.diff is None:
        raise ValueError("a gradable replay carries a stored diff")
    return deps.records.diffs.get(replay.diff.sha256).decode("utf-8")


def _grade(
    benchmark: BenchmarkRun,
    member: Member,
    verdict: Verdict,
    image_id: str | None,
    wall_seconds: float,
    deps: PublicGradeDeps,
) -> PublicGrade:
    replay, report = member.replay, verdict.report
    edited = set(public_harness.diff_files(_diff_text(replay, deps)))
    return PublicGrade(
        benchmark_id=benchmark.benchmark_id,
        replay_id=member.replay_id,
        case_id=replay.case_id,
        config=replay.config,
        arm=replay.arm,
        sample=replay.sample,
        grader_digest=deps.grader.digest,
        resolved=None if report is None else report.verdict is InstanceVerdict.RESOLVED,
        fail_to_pass=None if report is None else report.fail_to_pass,
        pass_to_pass=None if report is None else report.pass_to_pass,
        test_files_edited=len(edited.intersection(public_harness.patched_test_files(member.row))),
        absence=verdict.absence,
        detail=verdict.detail,
        harness_version=deps.grader.harness_version,
        image_id=image_id,
        wall_seconds=wall_seconds,
        created_at=deps.clock(),
    )
