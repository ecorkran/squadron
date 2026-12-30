"""A reproducible sample of a case set, spread across projects (slice 428 D13).

Projects in name order; within a project the cases are ordered by the same seeded hash the
public import orders candidates with; one case per project per round until *count* are taken.
A larger count with the same seed therefore keeps every case of the smaller sample.
"""

from __future__ import annotations

from collections import defaultdict
from collections.abc import Callable, Sequence
from itertools import zip_longest

from squadron.benchmark.build_errors import halt
from squadron.benchmark.public_import import order_key
from squadron.metrology.benchmark_models import BenchmarkCase, CaseSet
from squadron.metrology.benchmark_store import BenchmarkRecordStore
from squadron.metrology.errors import MetrologyStoreError


def sample_cases(cases: Sequence[BenchmarkCase], count: int, seed: int) -> list[BenchmarkCase]:
    """Up to *count* cases, round-robin over projects; fewer cases than *count* takes all."""
    if count < 1:
        raise ValueError(f"sample count must be at least 1, got {count}")
    by_project: dict[str, list[BenchmarkCase]] = defaultdict(list)
    for case in cases:
        by_project[case.project_id.value].append(case)
    queues = [
        sorted(by_project[project], key=lambda case: order_key(seed, case.case_id))
        for project in sorted(by_project)
    ]
    rounds = (case for round_ in zip_longest(*queues) for case in round_ if case is not None)
    return [case for _, case in zip(range(count), rounds, strict=False)]


def write_sample(
    store: BenchmarkRecordStore,
    source_set: str,
    name: str,
    count: int,
    seed: int,
    on_line: Callable[[str], None],
    exclude: Sequence[str] = (),
) -> CaseSet:
    """Sample the latest version of *source_set* into the set *name* and print what was chosen.

    *exclude* names cases to leave out, such as slices a sandbox cannot replay (#413). An id
    the source set does not hold halts: a mistyped id would silently keep its case.
    """
    source = store.get_case_set(source_set)
    if source is None:
        raise halt(f"no case set named '{source_set}'")
    unknown = sorted(set(exclude) - set(source.case_ids))
    if unknown:
        raise halt(f"set '{source_set}' has no case {', '.join(unknown)}")
    cases = [_load(store, case_id) for case_id in source.case_ids if case_id not in exclude]
    chosen = sample_cases(cases, count, seed)
    if len(chosen) < count:
        on_line(f"set '{source_set}' v{source.version} has {len(cases)} cases: taking all of them")
    per_project: dict[str, int] = defaultdict(int)
    for case in chosen:
        per_project[case.project_id.value] += 1
    for project in sorted(per_project):
        on_line(f"{project}  {per_project[project]} cases")
    try:
        written = store.write_case_set(name, sorted(case.case_id for case in chosen))
    except MetrologyStoreError as exc:
        raise halt(f"could not write case set '{name}': {exc}") from exc
    on_line(f"case set {written.name} v{written.version}")
    return written


def _load(store: BenchmarkRecordStore, case_id: str) -> BenchmarkCase:
    case = store.get_case(case_id)
    if case is None:
        raise halt(f"case set names unknown case id {case_id}")
    return case
