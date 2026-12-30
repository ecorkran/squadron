"""``sq benchmark report`` for a public benchmark (slice 429 D9).

A public benchmark is reported from its replays and ``PublicGrade`` records, so 425's grades
are not read and their absence is not a refusal.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence

from squadron.benchmark.grade_services import GradeServices
from squadron.benchmark.public_grade_plan import public_grader_identity
from squadron.benchmark.report_public import build_public_report
from squadron.benchmark.report_public_render import render_public_json, render_public_text
from squadron.metrology.benchmark_models import BenchmarkCase
from squadron.metrology.benchmark_replay_models import BenchmarkRun, ImplementationReplay
from squadron.metrology.public_case_store import PublicCaseRecordStore


def public_report_text(
    services: GradeServices,
    run: BenchmarkRun,
    cases: Mapping[str, BenchmarkCase],
    replays: Sequence[tuple[str, ImplementationReplay]],
    as_json: bool,
) -> str:
    """The report of a public benchmark, as text or JSON."""
    store = PublicCaseRecordStore(services.store)
    grader = public_grader_identity(store, cases.values())
    grades = [grade for _, grade in store.grades_for(run.benchmark_id)]
    report = build_public_report(run, cases, replays, grades, grader)
    return render_public_json(report) if as_json else render_public_text(report)
