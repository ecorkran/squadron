"""Find the records the head-to-head benchmark cannot load, and remove them (slice 428 D3).

Records written by slices 421-427 are read raw here (``json.loads`` of the file, record type
and the ids in the payload), because the models that wrote the oldest ones are gone. A record
is *legacy* when its type is retired or its payload fails today's check; it is *dependent*
when it needs a record that is legacy or already gone. Each plan is recomputed from the store,
so a run killed half way is finished by the next one.
"""

from __future__ import annotations

import json
import logging
from dataclasses import dataclass
from enum import StrEnum
from typing import Any, cast

from pydantic import ValidationError

from squadron.metrology.benchmark_models import BenchmarkCase
from squadron.metrology.errors import MetrologyStoreError
from squadron.metrology.grade_models import GRADER_VERSION
from squadron.metrology.models import (
    RECORD_TYPE_BENCHMARK_CASE,
    RECORD_TYPE_BENCHMARK_RUN,
    RECORD_TYPE_CASE_SET,
    RECORD_TYPE_DIFF_JUDGMENT,
    RECORD_TYPE_IMPLEMENTATION_GRADE,
    RECORD_TYPE_IMPLEMENTATION_REPLAY,
    RECORD_TYPE_JUDGE_CHECK,
    RECORD_TYPE_OVER_SIZE_PAIR,
    RECORD_TYPE_REFERENCE_GRADE,
)
from squadron.metrology.store import MetrologyStore

_logger = logging.getLogger(__name__)

# Record types no code writes or reads any more; named here and nowhere else.
LEGACY_RECORD_TYPES = frozenset(
    {"fix_qualification", "slice_qualification", "over_size_case", "sample_size_estimate"}
)
_GRADE_TYPES = frozenset({RECORD_TYPE_REFERENCE_GRADE, RECORD_TYPE_IMPLEMENTATION_GRADE})
# Records of one case and one benchmark run.
_RUN_BOUND_TYPES = frozenset(
    {
        RECORD_TYPE_IMPLEMENTATION_REPLAY,
        RECORD_TYPE_IMPLEMENTATION_GRADE,
        RECORD_TYPE_DIFF_JUDGMENT,
        RECORD_TYPE_OVER_SIZE_PAIR,
        RECORD_TYPE_JUDGE_CHECK,
    }
)
# Deleted in this order, so an interrupted run leaves records the next plan still recognises.
_DELETE_ORDER = (RECORD_TYPE_BENCHMARK_CASE, RECORD_TYPE_CASE_SET, RECORD_TYPE_BENCHMARK_RUN)


class Reason(StrEnum):
    LEGACY = "legacy"
    DEPENDENT = "dependent"


@dataclass(frozen=True)
class Doomed:
    record_id: str
    record_type: str
    reason: Reason


@dataclass(frozen=True)
class PrunePlan:
    doomed: tuple[Doomed, ...]
    #: Files that are not JSON objects; the prune leaves them alone.
    unreadable: tuple[str, ...]

    def counts(self) -> dict[str, dict[Reason, int]]:
        """Records to remove per record type, split by reason; types in name order."""
        table: dict[str, dict[Reason, int]] = {}
        for item in self.doomed:
            row = table.setdefault(item.record_type, {reason: 0 for reason in Reason})
            row[item.reason] += 1
        return dict(sorted(table.items()))


@dataclass(frozen=True)
class PruneOutcome:
    removed: tuple[Doomed, ...]
    #: Each record that could not be deleted, with the store's message.
    failed: tuple[tuple[Doomed, str], ...]


@dataclass(frozen=True)
class _Raw:
    record_id: str
    record_type: str
    #: The payload under the record type's key; empty when it is absent or not an object.
    body: dict[str, Any]

    def text(self, key: str) -> str | None:
        value = self.body.get(key)
        return value if isinstance(value, str) else None


def _as_object(value: object) -> dict[str, Any] | None:
    """*value* as a JSON object, ``None`` when it is anything else."""
    return cast("dict[str, Any]", value) if isinstance(value, dict) else None


def _read(store: MetrologyStore, record_id: str) -> _Raw | None:
    try:
        loaded = json.loads(store.record_location(record_id).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        # Not readable JSON: it has no envelope to act on, so the prune leaves it alone.
        return None
    envelope = _as_object(loaded)
    if envelope is None:
        return None
    record_type = envelope.get("record_type")
    if not isinstance(record_type, str):
        return None
    return _Raw(record_id, record_type, _as_object(envelope.get(record_type)) or {})


def _read_all(store: MetrologyStore) -> tuple[list[_Raw], list[str]]:
    records: list[_Raw] = []
    unreadable: list[str] = []
    for path in sorted(store.store_dir.glob("*.json")):
        raw = _read(store, path.stem)
        if raw is None:
            unreadable.append(path.stem)
        else:
            records.append(raw)
    return records, unreadable


def _case_loads(raw: _Raw) -> bool:
    """The case validates, its id matches its content, and it is stored under that id."""
    try:
        case = BenchmarkCase.model_validate(raw.body)
    except ValidationError:
        # A legacy or tampered case is exactly what the prune looks for.
        return False
    return case.case_id == raw.record_id


def _old_grader(raw: _Raw) -> bool:
    grader = _as_object(raw.body.get("grader")) or {}
    version = grader.get("grader_version")
    return not isinstance(version, int) or version < GRADER_VERSION


def _set_key(raw: _Raw) -> tuple[str | None, object]:
    return raw.text("name"), raw.body.get("version")


def _run_set_key(raw: _Raw) -> tuple[str | None, object]:
    return raw.text("case_set"), raw.body.get("case_set_version")


def _set_loads(raw: _Raw, case_ids: set[str]) -> bool:
    listed = raw.body.get("case_ids")
    if not isinstance(listed, list):
        return False
    return all(item in case_ids for item in cast("list[object]", listed))


def plan_prune(store: MetrologyStore) -> PrunePlan:
    """What to remove from *store* now; reads every record file and changes nothing."""
    records, unreadable = _read_all(store)
    doomed: dict[str, Doomed] = {}

    def doom(raw: _Raw, reason: Reason) -> None:
        doomed.setdefault(raw.record_id, Doomed(raw.record_id, raw.record_type, reason))

    case_ids: set[str] = set()
    for raw in records:
        if raw.record_type in LEGACY_RECORD_TYPES:
            doom(raw, Reason.LEGACY)
        elif raw.record_type == RECORD_TYPE_BENCHMARK_CASE:
            if _case_loads(raw):
                case_ids.add(raw.record_id)
            else:
                doom(raw, Reason.LEGACY)
        elif raw.record_type in _GRADE_TYPES and _old_grader(raw):
            doom(raw, Reason.LEGACY)

    sets: set[tuple[str | None, object]] = set()
    for raw in records:
        if raw.record_type != RECORD_TYPE_CASE_SET:
            continue
        if _set_loads(raw, case_ids):
            sets.add(_set_key(raw))
        else:
            doom(raw, Reason.DEPENDENT)

    runs: set[str] = set()
    for raw in records:
        if raw.record_type != RECORD_TYPE_BENCHMARK_RUN:
            continue
        benchmark_id = raw.text("benchmark_id")
        if _run_set_key(raw) in sets and benchmark_id is not None:
            runs.add(benchmark_id)
        else:
            doom(raw, Reason.DEPENDENT)

    for raw in records:
        if raw.record_type == RECORD_TYPE_REFERENCE_GRADE and raw.text("case_id") not in case_ids:
            doom(raw, Reason.DEPENDENT)
        elif raw.record_type in _RUN_BOUND_TYPES and (
            raw.text("case_id") not in case_ids or raw.text("benchmark_id") not in runs
        ):
            doom(raw, Reason.DEPENDENT)

    return PrunePlan(_in_delete_order(list(doomed.values())), tuple(unreadable))


def _in_delete_order(items: list[Doomed]) -> tuple[Doomed, ...]:
    def rank(item: Doomed) -> int:
        if item.record_type in _DELETE_ORDER:
            return _DELETE_ORDER.index(item.record_type)
        return len(_DELETE_ORDER)

    return tuple(sorted(items, key=lambda item: (rank(item), item.record_id)))


def apply_plan(store: MetrologyStore, plan: PrunePlan) -> PruneOutcome:
    """Delete each planned record; a failed delete is logged and the rest still go.

    Only files the plan read are touched; diff and other sidecars below the store are left.
    """
    removed: list[Doomed] = []
    failed: list[tuple[Doomed, str]] = []
    for item in plan.doomed:
        try:
            if store.delete_record(item.record_id):
                removed.append(item)
        except MetrologyStoreError as exc:
            _logger.exception("could not delete %s record %s", item.record_type, item.record_id)
            failed.append((item, str(exc)))
    return PruneOutcome(tuple(removed), tuple(failed))
