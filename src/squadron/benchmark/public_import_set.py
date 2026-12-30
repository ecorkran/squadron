"""Import a case set of borrowed public instances (slice 429 D3).

``import_cases`` sweeps orphans, exports the dataset's rows, qualifies candidates in seed
order until the wanted number qualify, and writes the case set. Nothing is written when the
candidates run out, so a failed import leaves only its qualification records, which a rerun
reuses.
"""

from __future__ import annotations

import logging
import tempfile
from collections import Counter
from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path

from squadron.benchmark.public_import import PublicImportDeps, order_candidates, qualify_candidate
from squadron.metrology.benchmark_models import QualificationOutcome
from squadron.metrology.public_case_models import PublicQualification

_logger = logging.getLogger(__name__)

EXPORT_FILE = "rows.json"
BOUND_LINE = "{count} candidates in seed order; import makes no model calls, bound $0.00"
CANDIDATE_LINE = "{instance}: {result} in {seconds:.0f}s"
RUN_OUT_MESSAGE = (
    "only {qualified} of {wanted} candidates qualified, and no candidates are left"
    " (rejections: {rejections})"
)


class PublicImportError(RuntimeError):
    """Import could not produce the set; nothing was written to it."""


@dataclass(frozen=True)
class ImportedCase:
    case_id: str
    instance_id: str


def import_cases(
    set_name: str, count: int, seed: int, repos: Sequence[str], deps: PublicImportDeps
) -> list[ImportedCase]:
    """Write the next version of *set_name* from the first *count* qualified candidates.

    An export that fails or times out raises ``PublicHarnessError`` naming it; running out of
    candidates raises ``PublicImportError`` with the qualified count and the rejections by
    reason. In both cases no case set is written.
    """
    deps.sweep(deps.runner, deps.root)
    with tempfile.TemporaryDirectory(prefix="sq-export-") as scratch:
        exported = deps.export(deps.runner, Path(scratch) / EXPORT_FILE, deps.pull_timeout_s)
    candidates = order_candidates(exported.rows, seed, repos)
    deps.report(BOUND_LINE.format(count=len(candidates)))
    qualified: list[ImportedCase] = []
    rejections: Counter[str] = Counter()
    for row in candidates:
        if len(qualified) == count:
            break
        record = qualify_candidate(row, exported.dataset_revision, deps)
        deps.report(_line(record))
        if record.case_id is not None:
            qualified.append(ImportedCase(record.case_id, record.instance_id))
        elif record.rejection is not None:
            rejections[record.rejection.value] += 1
    if len(qualified) < count:
        message = RUN_OUT_MESSAGE.format(
            qualified=len(qualified),
            wanted=count,
            rejections=_summary(rejections),
        )
        _logger.error("public import of %s failed: %s", set_name, message)
        raise PublicImportError(message)
    deps.records.write_case_set(set_name, [item.case_id for item in qualified])
    return qualified


def _line(record: PublicQualification) -> str:
    if record.outcome is QualificationOutcome.QUALIFIED:
        result = f"qualified {record.case_id}"
    else:
        reason = record.rejection.value if record.rejection else record.outcome.value
        result = f"{reason} ({record.detail})" if record.detail else reason
    return CANDIDATE_LINE.format(
        instance=record.instance_id, result=result, seconds=record.wall_seconds
    )


def _summary(rejections: Counter[str]) -> str:
    if not rejections:
        return "none"
    return ", ".join(f"{reason}: {number}" for reason, number in sorted(rejections.items()))
