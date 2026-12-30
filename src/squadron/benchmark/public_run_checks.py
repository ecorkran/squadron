"""Planning checks ``sq benchmark run`` makes for public benchmarks (slice 429 D7, D10).

They run before the bound is printed and before any sandbox exists, and read only stored
records and the pipeline definition.
"""

from __future__ import annotations

from collections.abc import Iterable, Mapping

from squadron.benchmark.public_runner import FIX_REVIEWED_PIPELINE
from squadron.benchmark.replay_review_loop import refuse_changed_reviewer
from squadron.benchmark.run_services import RunServices
from squadron.benchmark.slice_runner import SLICE_PIPELINE
from squadron.metrology.benchmark_models import BenchmarkCase, CaseKind
from squadron.metrology.benchmark_replay_models import ImplementationReplay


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


#: The pipeline whose ``review-model`` default is the reviewer of each kind's loop replays.
LOOP_PIPELINES = {CaseKind.PUBLIC: FIX_REVIEWED_PIPELINE, CaseKind.SLICE: SLICE_PIPELINE}


def check_loop_reviewer(
    services: RunServices, benchmark_id: str, cases: Mapping[str, BenchmarkCase]
) -> None:
    """Refuse when the benchmark's recorded loop-on replays of a case kind used a different
    reviewer than that kind's pipeline now reviews with.

    The reviewer is looked up only for a kind that has such a replay, so a benchmark with none
    never loads a pipeline.
    """
    by_kind: dict[CaseKind, list[ImplementationReplay]] = {}
    for _, replay in services.store.replays_for(benchmark_id):
        case = cases.get(replay.case_id)
        if replay.review_loop is not None and case is not None:
            by_kind.setdefault(case.kind, []).append(replay)
    for kind, loops in by_kind.items():
        refuse_changed_reviewer(LOOP_PIPELINES[kind], services.loop_reviewer(kind), loops)
