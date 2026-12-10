"""The grade record a finished grade writes (slice 425 D1, D2, Database Schema)."""

from __future__ import annotations

from datetime import datetime

from squadron.benchmark.grade_run import GradeRun
from squadron.metrology.grade_models import MAX_LISTED_ITEMS, GradeResult
from squadron.metrology.grade_records import ImplementationGrade, ReferenceGrade


def build_result(run: GradeRun) -> GradeResult:
    """The measurements of a grade that ran to the end; every capped list beside its count."""
    if run.snapshot is None:
        raise ValueError("the snapshot step runs before the result is built")
    config_edits = run.config_edits
    return GradeResult(
        suite_passed=run.suite_passed,
        suite_failed=run.suite_failed,
        suite_errors=run.suite_errors,
        suite_error_detail=run.suite_error_detail,
        producer_new_passed=run.producer_new_passed,
        producer_new_failed=run.producer_new_failed,
        config_edits=config_edits[:MAX_LISTED_ITEMS],
        config_edit_count=len(config_edits),
        test_edits=run.test_edits,
        test_edit_count=run.test_edit_count,
        suppressions=run.suppressions,
        reinstalled=run.reinstalled,
        lockfile_sha256=run.lockfile_sha256,
        snapshot=run.snapshot,
        lint_total=run.lint_total,
        type_total=run.type_total,
        reviews=tuple(run.review_summaries),
    )


def implementation_record(run: GradeRun, began: datetime, now: datetime) -> ImplementationGrade:
    """The replay's grade: its result, the sandbox's environment digest, cost and wall time."""
    target = run.target
    if target.replay_id is None or target.benchmark_id is None:
        raise ValueError("a replay target carries its replay id and benchmark id")
    return ImplementationGrade(
        replay_id=target.replay_id,
        benchmark_id=target.benchmark_id,
        case_id=run.case.case_id,
        grader=run.deps.grader,
        environment_digest=run.sandbox.identity.identity_digest,
        result=build_result(run),
        absence=None,
        absence_class=None,
        detail=None,
        grading_cost_usd=run.grading_cost_usd(),
        wall_seconds=(now - began).total_seconds(),
        created_at=now,
    )


def reference_record(run: GradeRun, began: datetime, now: datetime) -> ReferenceGrade:
    """The case's reference grade: the shipped code's result and its review floor."""
    return ReferenceGrade(
        case_id=run.case.case_id,
        grader=run.deps.grader,
        environment_digest=run.target.environment_digest,
        result=build_result(run),
        absence=None,
        detail=None,
        review_floor=run.review_floor,
        grading_cost_usd=run.grading_cost_usd(),
        wall_seconds=(now - began).total_seconds(),
        created_at=now,
    )
