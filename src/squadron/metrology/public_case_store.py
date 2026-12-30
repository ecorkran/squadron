"""Public-case records over the benchmark store (slice 429, Database / Storage Schema).

``PublicCaseRecordStore`` adds the public qualification and grade methods beside 421's
``BenchmarkRecordStore``, and owns the ``public_rows`` sidecars that hold a set's dataset
rows. A write that fails is logged at ERROR and raises the store's error; a record of
another type under one of these ids raises rather than being read as absent.
"""

from __future__ import annotations

import json
import logging
from collections.abc import Sequence
from typing import Any, NoReturn

from squadron.metrology.benchmark_replay_models import REPLAY_ID_PREFIX
from squadron.metrology.benchmark_store import BenchmarkRecordStore
from squadron.metrology.content_sidecars import ContentSidecars, SidecarKind
from squadron.metrology.errors import MetrologyStoreError
from squadron.metrology.models import (
    RECORD_TYPE_PUBLIC_GRADE,
    RECORD_TYPE_PUBLIC_QUALIFICATION,
    MetrologyRecord,
)
from squadron.metrology.public_case_models import (
    PublicCandidateKey,
    PublicGrade,
    PublicQualification,
)
from squadron.metrology.store import SchemaVersionError

_logger = logging.getLogger(__name__)

PUBLIC_GRADE_ID_PREFIX = "pubgrade-"
_SCHEMA_VERSION = 1
_GRADER_DIGITS = 8


def public_grade_id(replay_id: str, grader_digest: str) -> str:
    """``pubgrade-<replay id without its prefix>-<grader digest 8>``."""
    if not replay_id.startswith(REPLAY_ID_PREFIX):
        raise ValueError(f"replay id {replay_id!r} does not start with {REPLAY_ID_PREFIX!r}")
    stem = replay_id.removeprefix(REPLAY_ID_PREFIX)
    return f"{PUBLIC_GRADE_ID_PREFIX}{stem}-{grader_digest[:_GRADER_DIGITS]}"


class PublicCaseRecordStore:
    """Public qualifications, public grades and the dataset-row sidecars."""

    def __init__(self, records: BenchmarkRecordStore) -> None:
        self._store = records.metrology_store
        #: A set's dataset rows as JSON, content-addressed below the store root.
        self.rows = ContentSidecars(self._store.store_dir, SidecarKind.PUBLIC_ROWS)

    def row(self, digest: str) -> dict[str, Any]:
        """The stored dataset row with sha256 *digest*; the sidecar verifies its bytes."""
        row: dict[str, Any] = json.loads(self.rows.get(digest))
        return row

    # --------------------------------------------------------- qualifications

    def write_qualification(self, qualification: PublicQualification) -> str:
        """Persist *qualification*; a newer result under the same id replaces the older."""
        return self._write(
            qualification.record_id,
            MetrologyRecord(
                schema_version=_SCHEMA_VERSION,
                record_type=RECORD_TYPE_PUBLIC_QUALIFICATION,
                public_qualification=qualification,
            ),
        )

    def get_qualification(self, record_id: str) -> PublicQualification | None:
        record = self._load(record_id)
        if record is None:
            return None
        if (
            record.record_type != RECORD_TYPE_PUBLIC_QUALIFICATION
            or record.public_qualification is None
        ):
            self._not_a(record_id, "public qualification")
        return record.public_qualification

    def qualifications_for_candidate(self, key: PublicCandidateKey) -> list[PublicQualification]:
        """Records matching the four pre-pull fields, whatever their environment digest."""
        return [item for item in self._qualifications() if item.candidate_key == key]

    def qualifications_for_case(self, case_id: str) -> list[PublicQualification]:
        """The qualified records that produced *case_id*."""
        return [item for item in self._qualifications() if item.case_id == case_id]

    def _qualifications(self) -> list[PublicQualification]:
        found = [
            record.public_qualification
            for _, record in self._store.iter_records()
            if record.public_qualification is not None
        ]
        return sorted(found, key=lambda item: item.record_id)

    # ----------------------------------------------------------------- grades

    def write_grade(self, grade: PublicGrade) -> str:
        record_id = public_grade_id(grade.replay_id, grade.grader_digest)
        return self._write(
            record_id,
            MetrologyRecord(
                schema_version=_SCHEMA_VERSION,
                record_type=RECORD_TYPE_PUBLIC_GRADE,
                public_grade=grade,
            ),
        )

    def get_grade(self, record_id: str) -> PublicGrade | None:
        record = self._load(record_id)
        if record is None:
            return None
        if record.record_type != RECORD_TYPE_PUBLIC_GRADE or record.public_grade is None:
            self._not_a(record_id, "public grade")
        return record.public_grade

    def grades_for(self, benchmark_id: str) -> list[tuple[str, PublicGrade]]:
        """``(record_id, grade)`` of one benchmark, matching its id exactly, sorted by id."""
        found = [
            (record_id, record.public_grade)
            for record_id, record in self._store.iter_records()
            if record.public_grade is not None and record.public_grade.benchmark_id == benchmark_id
        ]
        return sorted(found, key=lambda item: item[0])

    def delete_grades(self, record_ids: Sequence[str]) -> int:
        """Remove the named public grades (``--retry-harness``); returns how many existed.

        A record of any other type under a named id raises.
        """
        removed = 0
        for record_id in record_ids:
            if self.get_grade(record_id) is not None and self._store.delete_record(record_id):
                removed += 1
        return removed

    # ---------------------------------------------------------------- helpers

    def _write(self, record_id: str, record: MetrologyRecord) -> str:
        try:
            self._store.write_record(record_id, record)
        except MetrologyStoreError:
            _logger.exception("Failed to write public-case record %s", record_id)
            raise
        return record_id

    def _load(self, record_id: str) -> MetrologyRecord | None:
        """Absent is ``None``; unreadable, tampered or foreign raises."""
        try:
            return self._store.load_record(record_id)
        except FileNotFoundError:
            return None
        except (ValueError, SchemaVersionError, OSError) as exc:
            _logger.exception("unreadable public-case record %s", record_id)
            raise MetrologyStoreError(f"Unreadable public-case record {record_id}: {exc}") from exc

    @staticmethod
    def _not_a(record_id: str, kind: str) -> NoReturn:
        _logger.error("record %s is not a %s", record_id, kind)
        raise MetrologyStoreError(f"Record {record_id} is not a {kind}")
