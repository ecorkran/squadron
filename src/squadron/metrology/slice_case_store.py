"""Slice-case records over the benchmark store (slice 426, Database / Storage Schema).

``SliceCaseRecordStore`` adds the diff judgment and over-size record
methods beside 421's ``BenchmarkRecordStore``, as ``GradeRecordStore`` does for grades. A
write that fails is logged at ERROR and raises the store's error; a record of another type
under a slice-case id raises rather than being read as absent.
"""

from __future__ import annotations

import logging
from collections.abc import Iterator

from squadron.metrology.benchmark_store import BenchmarkRecordStore
from squadron.metrology.errors import MetrologyStoreError
from squadron.metrology.models import (
    RECORD_TYPE_DIFF_JUDGMENT,
    RECORD_TYPE_JUDGE_CHECK,
    RECORD_TYPE_OVER_SIZE_PAIR,
    MetrologyRecord,
)
from squadron.metrology.slice_case_models import (
    DiffJudgment,
    JudgeCheck,
    OverSizePair,
)

_logger = logging.getLogger(__name__)
_SCHEMA_VERSION = 1


class SliceCaseRecordStore:
    """Diff judgments, over-size pairs and the PM's judge checks."""

    def __init__(self, records: BenchmarkRecordStore) -> None:
        self._store = records.metrology_store

    # -------------------------------------------------------- diff judgments

    def write_diff_judgment(self, judgment: DiffJudgment) -> str:
        """Persist *judgment*; the id carries the pair and the judge, so a rerun cannot duplicate."""
        return self._write(
            judgment.record_id,
            MetrologyRecord(
                schema_version=_SCHEMA_VERSION,
                record_type=RECORD_TYPE_DIFF_JUDGMENT,
                diff_judgment=judgment,
            ),
        )

    def diff_judgments_for(
        self, benchmark_id: str, judge_alias: str | None = None
    ) -> list[DiffJudgment]:
        """One benchmark's judgments, of one judge alias when given, sorted by record id."""
        found = [
            judgment
            for judgment in self._judgments()
            if judgment.benchmark_id == benchmark_id
            and (judge_alias is None or judgment.judge.alias == judge_alias)
        ]
        return sorted(found, key=lambda item: item.record_id)

    def diff_judgments_by(self, judge_alias: str) -> list[DiffJudgment]:
        """Every benchmark's judgments by one judge alias, sorted by record id (one store scan)."""
        found = [item for item in self._judgments() if item.judge.alias == judge_alias]
        return sorted(found, key=lambda item: item.record_id)

    def _judgments(self) -> Iterator[DiffJudgment]:
        for _, record in self._store.iter_records():
            if record.diff_judgment is not None:
                yield record.diff_judgment

    # ------------------------------------------------------- over-size pairs

    def write_over_size_pair(self, over_size: OverSizePair) -> str:
        """Persist *over_size*; written again under the same id it is replaced (the limit moved)."""
        return self._write(
            over_size.record_id,
            MetrologyRecord(
                schema_version=_SCHEMA_VERSION,
                record_type=RECORD_TYPE_OVER_SIZE_PAIR,
                over_size_pair=over_size,
            ),
        )

    def over_size_pairs_for(
        self, benchmark_id: str, judge_alias: str | None = None
    ) -> list[OverSizePair]:
        """One benchmark's over-size records, of one judge alias when given, sorted by id."""
        found = [
            record.over_size_pair
            for _, record in self._store.iter_records()
            if record.over_size_pair is not None
            and record.over_size_pair.benchmark_id == benchmark_id
            and (judge_alias is None or record.over_size_pair.judge.alias == judge_alias)
        ]
        return sorted(found, key=lambda item: item.record_id)

    # ---------------------------------------------------------- judge checks

    def write_judge_check(self, check: JudgeCheck) -> str:
        """Persist *check*; a second check of the same pair and judge replaces the first."""
        return self._write(
            check.record_id,
            MetrologyRecord(
                schema_version=_SCHEMA_VERSION,
                record_type=RECORD_TYPE_JUDGE_CHECK,
                judge_check=check,
            ),
        )

    def judge_checks_for(self, benchmark_id: str, judge_alias: str | None = None) -> list[JudgeCheck]:
        """One benchmark's PM checks, of one judge alias when given, sorted by record id."""
        found = [
            record.judge_check
            for _, record in self._store.iter_records()
            if record.judge_check is not None
            and record.judge_check.benchmark_id == benchmark_id
            and (judge_alias is None or record.judge_check.judge.alias == judge_alias)
        ]
        return sorted(found, key=lambda item: item.record_id)

    # ---------------------------------------------------------------- helpers

    def _write(self, record_id: str, record: MetrologyRecord) -> str:
        """Write one record; a failure is logged at ERROR and re-raised."""
        try:
            self._store.write_record(record_id, record)
        except MetrologyStoreError:
            _logger.exception("Failed to write slice-case record %s", record_id)
            raise
        return record_id
