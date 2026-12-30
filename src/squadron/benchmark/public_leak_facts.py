"""The facts a public case's leak rules need, read from the public store (slice 429 D10).

Nothing here reads squadron's checkout or runs a command: the repository comes from the stored
row, the distribution from the case's qualification and the dataset path from
``public_harness``. A missing fact refuses naming it, so planning stops before any producer.
"""

from __future__ import annotations

from dataclasses import dataclass

from squadron.benchmark import public_harness
from squadron.benchmark.bench_plan import BenchmarkRefusal
from squadron.metrology.benchmark_models import BenchmarkCase
from squadron.metrology.errors import MetrologyStoreError
from squadron.metrology.public_case_store import PublicCaseRecordStore

_REPOSITORY_PARTS = 2


@dataclass(frozen=True)
class PublicLeakFacts:
    host_owner: str
    host_repo: str
    distribution_name: str
    dataset_path: tuple[str, str]


def public_leak_facts(case: BenchmarkCase, store: PublicCaseRecordStore) -> PublicLeakFacts:
    """The case's leak facts; raises ``BenchmarkRefusal`` naming each one that is missing."""
    try:
        row = store.row(case.reference_sha)
        repository = public_harness.repository(row)
    except (MetrologyStoreError, public_harness.PublicRowError) as exc:
        raise BenchmarkRefusal(
            f"public case {case.case_id}: its stored row is unusable: {exc}"
        ) from exc
    parts = repository.split("/")
    if len(parts) != _REPOSITORY_PARTS or not all(parts):
        raise BenchmarkRefusal(
            f"public case {case.case_id}: its row's repository {repository!r} is not <owner>/<name>"
        )
    distributions = [
        found.distribution_name
        for found in store.qualifications_for_case(case.case_id)
        if found.distribution_name
    ]
    if not distributions:
        raise BenchmarkRefusal(
            f"public case {case.case_id} has no qualification naming its distribution; import it again"
        )
    return PublicLeakFacts(parts[0], parts[1], distributions[0], public_harness.dataset_path())
