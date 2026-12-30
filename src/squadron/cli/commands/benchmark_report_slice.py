"""``sq benchmark report`` for a benchmark of slice cases (slice 428 D11, Task 32).

Reads stored records only: replays, judgments, over-size pairs, judge checks and grades. No
repository, model or sandbox is touched, so the command takes no ``--repo``.
"""

from __future__ import annotations

import logging
from collections.abc import Callable

from pydantic import ValidationError

from squadron.benchmark.grade_plan import GradeRefusal
from squadron.benchmark.grade_services import GradeServices
from squadron.benchmark.h2h_report import H2HInputs, build_h2h_report
from squadron.benchmark.h2h_report_render import render_json, render_text
from squadron.metrology.benchmark_models import BenchmarkCase
from squadron.metrology.benchmark_replay_models import BenchmarkRun, ImplementationReplay
from squadron.metrology.errors import MetrologyStoreError
from squadron.metrology.slice_case_store import SliceCaseRecordStore
from squadron.metrology.snapshot_models import CodeSnapshot

_logger = logging.getLogger(__name__)


def judge_alias_for(
    slice_store: SliceCaseRecordStore, benchmark_id: str, flag: str | None
) -> str | None:
    """The judge the report is about: the flag, or the only judge the benchmark holds.

    Two judges and no flag is a refusal naming both; no judging yet is ``None``.
    """
    judgments = slice_store.diff_judgments_for(benchmark_id, flag)
    over_size = slice_store.over_size_pairs_for(benchmark_id, flag)
    aliases = sorted({j.judge.alias for j in judgments} | {o.judge.alias for o in over_size})
    if len(aliases) > 1:
        raise GradeRefusal(
            f"benchmark {benchmark_id} holds judgments by {' and '.join(aliases)}; "
            f"pass --judge-model to choose one"
        )
    return aliases[0] if aliases else flag


def _reader(
    services: GradeServices,
) -> tuple[Callable[[str], bytes | None], Callable[[str], CodeSnapshot | None]]:
    def read_diff(sha256: str) -> bytes | None:
        try:
            return services.store.diffs.get(sha256)
        except MetrologyStoreError:
            # A missing sidecar is reported by the pair that needed it; the report goes on.
            _logger.warning("diff sidecar %s is unreadable", sha256)
            return None

    def read_snapshot(sha256: str) -> CodeSnapshot | None:
        try:
            return CodeSnapshot.model_validate_json(services.store.snapshots.get(sha256))
        except (MetrologyStoreError, ValidationError):
            # An unreadable or schema-mismatched snapshot leaves its measures unmeasured.
            _logger.warning("snapshot sidecar %s is unreadable", sha256)
            return None

    return read_diff, read_snapshot


def slice_report_text(
    services: GradeServices,
    run: BenchmarkRun,
    cases: dict[str, BenchmarkCase],
    replays: list[tuple[str, ImplementationReplay]],
    as_json: bool,
    judge_model: str | None,
) -> str:
    """The head-to-head report of a slice benchmark, as text or JSON."""
    slice_store = SliceCaseRecordStore(services.store)
    alias = judge_alias_for(slice_store, run.benchmark_id, judge_model)
    read_diff, read_snapshot = _reader(services)
    report = build_h2h_report(
        H2HInputs(
            run=run,
            cases=cases,
            replays=replays,
            judgments=slice_store.diff_judgments_for(run.benchmark_id, alias),
            over_size=slice_store.over_size_pairs_for(run.benchmark_id, alias),
            checks=slice_store.judge_checks_for(run.benchmark_id, alias),
            grades=[grade for _, grade in services.grade_store.grades_for(run.benchmark_id)],
            reference_grades=services.grade_store.reference_grades_for(set(cases)),
            read_diff=read_diff,
            read_snapshot=read_snapshot,
            judge_alias=alias,
        )
    )
    return render_json(report) if as_json else render_text(report)
