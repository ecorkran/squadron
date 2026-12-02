"""Planning checks ``sq benchmark run`` makes for public benchmarks (slice 429 D7, D10).

They run before the bound is printed and before any sandbox exists, and read only stored
records and the pipeline definition.
"""

from __future__ import annotations

from collections.abc import Iterable

from squadron.benchmark.public_runner import refuse_changed_reviewer
from squadron.benchmark.run_services import RunServices
from squadron.metrology.benchmark_models import BenchmarkCase, CaseKind


def has_public_cases(cases: Iterable[BenchmarkCase]) -> bool:
    return any(case.kind is CaseKind.PUBLIC for case in cases)


def check_public_preflight(services: RunServices, cases: Iterable[BenchmarkCase]) -> None:
    """Refuse, before planning, a public set that Docker or ``uv`` cannot serve."""
    if has_public_cases(cases):
        services.preflight_public()


def check_public_facts(services: RunServices, cases: Iterable[BenchmarkCase]) -> None:
    """Refuse a set whose public case lacks a leak fact, before the bound is printed."""
    for case in cases:
        if case.kind is CaseKind.PUBLIC:
            services.check_public_facts(case)


def check_loop_reviewer(services: RunServices, benchmark_id: str) -> None:
    """Refuse when the benchmark's recorded loop-on replays used a different reviewer.

    The reviewer is looked up only when such a replay exists, so a benchmark with none (every
    fix and slice benchmark) never loads ``fix-reviewed``.
    """
    loops = [
        replay
        for _, replay in services.store.replays_for(benchmark_id)
        if replay.review_loop is not None
    ]
    if loops:
        refuse_changed_reviewer(services.loop_reviewer(), loops)
