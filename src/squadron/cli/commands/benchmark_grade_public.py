"""``sq benchmark grade`` for a public benchmark (slice 429 D8).

A public benchmark is graded by the set's own harness, so nothing of 425's sandbox grader
runs: no reviewer, no review time limit, no project repository. No model is called either, so
``--max-cost`` is still required (every grade states a bound) but the bound is ``$0.00``, and
the options that steer a review or keep a sandbox are refused.
"""

from __future__ import annotations

import logging
import tempfile
from collections import Counter
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path

import typer

from squadron.benchmark import public_harness
from squadron.benchmark.bench_lock import BenchmarkLock
from squadron.benchmark.bench_plan import BenchmarkRefusal
from squadron.benchmark.grade_plan import (
    REVIEW_COST_FLAG,
    REVIEW_MODEL_FLAG,
    RUN_CAP_FLAG,
    GradeRefusal,
)
from squadron.benchmark.grade_runner import GRADE_LOCK_SUFFIX
from squadron.benchmark.grade_services import GradeServices
from squadron.benchmark.public_grade import PublicGradeDeps, run_public_grading
from squadron.benchmark.public_grade_plan import (
    PublicGradeOptions,
    PublicGradePlan,
    plan_public_grading,
    public_grader_identity,
)
from squadron.metrology.benchmark_models import BenchmarkCase, CaseKind
from squadron.metrology.benchmark_replay_models import BenchmarkRun, ImplementationReplay
from squadron.metrology.public_case_models import PublicGrade
from squadron.metrology.public_case_store import PublicCaseRecordStore

_logger = logging.getLogger(__name__)

KEEP_FLAG = "--keep"
#: In the system temporary directory, one directory per harness run while it runs. It is not
#: below the benchmark root: a sweep from ``sq benchmark run`` there would remove the logs of
#: a grade in progress as an orphaned sandbox.
LOG_DIRECTORY = "squadron-public-grade-logs"


@dataclass(frozen=True)
class PublicGradeRequest:
    """The grade command's options, as given."""

    max_cost: float | None
    review_model: str | None
    review_cost: float | None
    keep: bool
    only_cases: Sequence[str] | None
    retry_harness: bool


def refuse_unusable_options(request: PublicGradeRequest) -> float:
    """The run cap, once options are checked: it is required, and the options that control a
    review or a kept sandbox have no meaning here."""
    if request.max_cost is None:
        raise GradeRefusal(f"grading needs {RUN_CAP_FLAG}; a public benchmark's bound is $0.00")
    unused = [
        flag
        for flag, given in (
            (REVIEW_MODEL_FLAG, request.review_model is not None),
            (REVIEW_COST_FLAG, request.review_cost is not None),
            (KEEP_FLAG, request.keep),
        )
        if given
    ]
    if unused:
        raise GradeRefusal(
            f"{', '.join(unused)} cannot be used with a public benchmark: "
            "its grading runs no review and keeps no sandbox"
        )
    return request.max_cost


def grade_public_benchmark(
    services: GradeServices,
    run: BenchmarkRun,
    cases: Mapping[str, BenchmarkCase],
    replays: Sequence[tuple[str, ImplementationReplay]],
    request: PublicGradeRequest,
) -> int:
    """Grade a public benchmark and print the bound, one line per grade and a summary."""
    max_cost = refuse_unusable_options(request)
    try:
        services.preflight_public()
    except BenchmarkRefusal as exc:
        raise GradeRefusal(str(exc)) from exc
    store = PublicCaseRecordStore(services.store)
    grader = public_grader_identity(store, cases.values())
    try:
        lock = BenchmarkLock.acquire(
            services.lock_root, f"{run.benchmark_id}{GRADE_LOCK_SUFFIX}", services.process_runner
        )
    except BenchmarkRefusal as exc:
        raise GradeRefusal(str(exc)) from exc
    with lock:
        services.container_sweep(services.process_runner, services.lock_root)
        options = PublicGradeOptions(request.only_cases, request.retry_harness)
        plan = plan_public_grading(run, cases, replays, options, store, grader)
        typer.echo(bound_lines(plan, max_cost))
        grades = run_public_grading(plan, _deps(services, store, plan))
    for line in summary_lines(grades):
        typer.echo(line)
    return 0


def _deps(
    services: GradeServices, store: PublicCaseRecordStore, plan: PublicGradePlan
) -> PublicGradeDeps:
    return PublicGradeDeps(
        runner=services.process_runner,
        store=store,
        records=services.store,
        evaluate=public_harness.evaluate,
        read_reports=public_harness.read_reports,
        grader=plan.grader,
        log_root=Path(tempfile.gettempdir()) / LOG_DIRECTORY,
        suite_timeout_s=services.suite_timeout_s,
        install_timeout_s=services.install_timeout_s,
        clock=services.clock,
        report=lambda grade: typer.echo(grade_line(grade)),
    )


def bound_lines(plan: PublicGradePlan, max_cost: float) -> str:
    """The block printed before the first harness run."""
    header = (
        f"grade {plan.benchmark.benchmark_id}  public set  harness "
        f"{plan.grader.harness_version}  dataset {plan.grader.dataset_revision}"
    )
    if plan.evaluations == 0:
        return f"{header}\nnothing to grade"
    return (
        f"{header}\n{plan.evaluations} evaluations\n"
        f"bound: $0.00 (no model is called; run cap ${max_cost:.2f} is not spent)"
    )


def grade_line(grade: PublicGrade) -> str:
    """One grade: the replay, its arm and what the harness found."""
    if grade.absence is not None:
        found = f"absent ({grade.absence.value}): {grade.detail}"
    elif grade.fail_to_pass is None or grade.pass_to_pass is None:
        raise ValueError(f"grade of {grade.replay_id} has neither an absence nor test counts")
    else:
        found = (
            f"{'resolved' if grade.resolved else 'unresolved'}  "
            f"fail-to-pass {grade.fail_to_pass.passed}/{grade.fail_to_pass.total}  "
            f"pass-to-pass {grade.pass_to_pass.passed}/{grade.pass_to_pass.total}"
        )
    return f"{grade.replay_id}  {grade.arm.value}  {found}"


def split_public(cases: Mapping[str, BenchmarkCase]) -> bool:
    """Whether the benchmark is public; a benchmark that mixes kinds is refused."""
    public = [case for case in cases.values() if case.kind is CaseKind.PUBLIC]
    if public and len(public) != len(cases):
        raise GradeRefusal("the benchmark mixes public cases with other kinds")
    return bool(public)


def summary_lines(grades: Sequence[PublicGrade]) -> list[str]:
    graded = [grade for grade in grades if grade.absence is None]
    resolved = sum(1 for grade in graded if grade.resolved)
    lines = [f"graded {len(graded)} replays: {resolved} resolved, {len(graded) - resolved} unresolved"]
    absent = Counter(grade.absence for grade in grades if grade.absence is not None)
    if absent:
        kinds = ", ".join(f"{kind.value} {count}" for kind, count in sorted(absent.items()))
        lines.append(f"absent: {kinds}")
    return lines
