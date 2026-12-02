"""Public qualification and grade records and their store (slice 429 Task 9)."""

from __future__ import annotations

import hashlib
import json
import logging
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import pytest
from pydantic import ValidationError

from squadron.metrology.benchmark_models import QualificationOutcome
from squadron.metrology.benchmark_replay_enums import AbsenceClass, ReplayArm
from squadron.metrology.benchmark_store import BenchmarkRecordStore
from squadron.metrology.errors import MetrologyStoreError
from squadron.metrology.grade_models import GradeAbsence
from squadron.metrology.models import (
    RECORD_TYPE_PUBLIC_GRADE,
    RECORD_TYPE_PUBLIC_QUALIFICATION,
    MetrologyRecord,
)
from squadron.metrology.public_case_models import (
    FINAL_REJECTIONS,
    PassCount,
    PublicGrade,
    PublicQualification,
    PublicRejection,
    public_candidate_key,
)
from squadron.metrology.public_case_store import PublicCaseRecordStore, public_grade_id
from squadron.metrology.replay_models import ProducerConfigRef
from squadron.metrology.store import MetrologyStore

NOW = datetime(2026, 12, 2, 12, 0, tzinfo=UTC)
INSTANCE = "sympy__sympy-20590"
ROW_DIGEST = "a" * 64
IMAGE_REFERENCE = "docker.io/swebench/sweb.eval.x86_64.sympy_1776_sympy-20590:latest"
HARNESS_VERSION = "5.0.2"
ENVIRONMENT_DIGEST = "e" * 64
GRADER_DIGEST = "9" * 64
BENCHMARK_ID = "bench-0123456789abcdef"
REPLAY_ID = "implreplay-0123456789ab-0123456789ab-01234567-s0"
CASE_ID = "case-0123456789abcdef"


def qualification(**update: Any) -> PublicQualification:
    fields: dict[str, Any] = {
        "instance_id": INSTANCE,
        "row_digest": ROW_DIGEST,
        "image_reference": IMAGE_REFERENCE,
        "image_id": "sha256:" + "1" * 64,
        "environment_digest": ENVIRONMENT_DIGEST,
        "harness_version": HARNESS_VERSION,
        "dataset_revision": "rev-1",
        "distribution_name": "sympy",
        "wall_seconds": 1500.0,
        "outcome": QualificationOutcome.QUALIFIED,
        "case_id": CASE_ID,
        "created_at": NOW,
    }
    fields.update(update)
    return PublicQualification(**fields)


def rejection(reason: PublicRejection = PublicRejection.GOLD_NOT_RESOLVED) -> PublicQualification:
    return qualification(
        outcome=QualificationOutcome.REJECTED,
        case_id=None,
        rejection=reason,
        detail="gold patch left the instance unresolved",
    )


def config() -> ProducerConfigRef:
    return ProducerConfigRef(
        alias="opus",
        model="claude-opus-5-5",
        profile="sdk",
        effort_sent="high",
        tool_use=True,
        max_output_tokens=None,
    )


def grade(**update: Any) -> PublicGrade:
    fields: dict[str, Any] = {
        "benchmark_id": BENCHMARK_ID,
        "replay_id": REPLAY_ID,
        "case_id": CASE_ID,
        "config": config(),
        "arm": ReplayArm.PRODUCER_ONLY,
        "sample": 0,
        "grader_digest": GRADER_DIGEST,
        "resolved": True,
        "fail_to_pass": PassCount(passed=2, total=2),
        "pass_to_pass": PassCount(passed=40, total=41),
        "test_files_edited": 0,
        "absence": None,
        "detail": None,
        "harness_version": HARNESS_VERSION,
        "image_id": "sha256:" + "1" * 64,
        "wall_seconds": 61.5,
        "created_at": NOW,
    }
    fields.update(update)
    return PublicGrade(**fields)


def absent_grade(**update: Any) -> PublicGrade:
    fields: dict[str, Any] = {
        "resolved": None,
        "fail_to_pass": None,
        "pass_to_pass": None,
        "absence": GradeAbsence.GRADER_INFRA_FAILURE,
        "detail": "no report.json for the instance",
    }
    fields.update(update)
    return grade(**fields)


@pytest.fixture
def metrology(tmp_path: Path) -> MetrologyStore:
    return MetrologyStore(store_dir=tmp_path / "store")


@pytest.fixture
def store(metrology: MetrologyStore) -> PublicCaseRecordStore:
    return PublicCaseRecordStore(BenchmarkRecordStore(metrology))


class TestRejections:
    def test_the_final_rejections_are_the_four_a_retry_cannot_change(self) -> None:
        assert FINAL_REJECTIONS == {
            PublicRejection.GOLD_NOT_RESOLVED,
            PublicRejection.NO_EDITABLE_DISTRIBUTION,
            PublicRejection.SEVERAL_EDITABLE_DISTRIBUTIONS,
            PublicRejection.INSTRUCTION_FILE_TRACKED,
        }

    def test_the_retryable_rejections_are_not_final(self) -> None:
        retryable = set(PublicRejection) - FINAL_REJECTIONS
        assert retryable == {
            PublicRejection.PULL_FAILED,
            PublicRejection.PULL_TIMEOUT,
            PublicRejection.SANDBOX_FAILED,
            PublicRejection.GOLD_TIMEOUT,
            PublicRejection.HARNESS_FAILED,
        }


class TestQualificationValidators:
    def test_a_qualified_record_needs_a_case_id(self) -> None:
        with pytest.raises(ValidationError, match="case_id is set exactly when"):
            qualification(case_id=None)

    def test_a_rejected_record_needs_a_rejection_and_no_case_id(self) -> None:
        with pytest.raises(ValidationError, match="rejection is set exactly when"):
            qualification(outcome=QualificationOutcome.REJECTED, case_id=None)
        with pytest.raises(ValidationError, match="case_id is set exactly when"):
            qualification(
                outcome=QualificationOutcome.REJECTED,
                rejection=PublicRejection.GOLD_NOT_RESOLVED,
            )

    def test_a_qualified_record_cannot_carry_a_rejection(self) -> None:
        with pytest.raises(ValidationError, match="rejection is set exactly when"):
            qualification(rejection=PublicRejection.GOLD_NOT_RESOLVED)

    def test_an_oversized_detail_is_refused(self) -> None:
        with pytest.raises(ValidationError, match="detail is"):
            qualification(detail="x" * 2000)


class TestGradeValidators:
    def test_a_graded_replay_needs_its_result(self) -> None:
        with pytest.raises(ValidationError, match="resolved and both test counts"):
            grade(resolved=None)

    def test_an_absent_grade_carries_no_result_and_a_detail(self) -> None:
        with pytest.raises(ValidationError, match="carries no result"):
            absent_grade(resolved=False)
        with pytest.raises(ValidationError, match="needs a detail"):
            absent_grade(detail="")

    def test_a_count_cannot_pass_more_than_its_total(self) -> None:
        with pytest.raises(ValidationError, match="not within total"):
            PassCount(passed=3, total=2)

    def test_absence_class_comes_from_the_one_table(self) -> None:
        assert grade().absence_class is None
        assert absent_grade().absence_class is AbsenceClass.HARNESS


class TestIds:
    def test_the_same_instance_with_a_changed_row_digest_gets_a_new_id(self) -> None:
        assert qualification().record_id != qualification(row_digest="b" * 64).record_id

    @pytest.mark.parametrize(
        "update",
        [
            {"image_reference": IMAGE_REFERENCE + "-other"},
            {"harness_version": "5.0.3"},
            {"environment_digest": "f" * 64},
            {"environment_digest": None},
        ],
    )
    def test_each_identity_field_changes_the_id(self, update: dict[str, Any]) -> None:
        assert qualification().record_id != qualification(**update).record_id

    def test_a_record_with_no_sandbox_has_the_pre_segment(self) -> None:
        assert (
            rejection(PublicRejection.PULL_FAILED)
            .model_copy(update={"environment_digest": None})
            .record_id.endswith("-pre")
        )

    def test_grade_id_holds_the_replay_stem_and_the_grader_digest(self) -> None:
        assert public_grade_id(REPLAY_ID, GRADER_DIGEST) == (
            "pubgrade-0123456789ab-0123456789ab-01234567-s0-99999999"
        )

    def test_grade_id_refuses_a_foreign_replay_id(self) -> None:
        with pytest.raises(ValueError, match="does not start with"):
            public_grade_id("other-id", GRADER_DIGEST)


class TestRoundTrips:
    def test_qualification_round_trips_through_the_store(self, store: PublicCaseRecordStore) -> None:
        record_id = store.write_qualification(qualification())

        assert store.get_qualification(record_id) == qualification()

    def test_a_rejection_round_trips(self, store: PublicCaseRecordStore) -> None:
        item = rejection()
        assert store.get_qualification(store.write_qualification(item)) == item

    def test_grade_round_trips_through_the_store(self, store: PublicCaseRecordStore) -> None:
        record_id = store.write_grade(grade())

        assert record_id == public_grade_id(REPLAY_ID, GRADER_DIGEST)
        assert store.get_grade(record_id) == grade()

    def test_an_absent_grade_round_trips_through_the_envelope(self) -> None:
        record = MetrologyRecord(
            schema_version=1, record_type=RECORD_TYPE_PUBLIC_GRADE, public_grade=absent_grade()
        )
        assert MetrologyRecord.model_validate_json(record.model_dump_json()) == record

    def test_missing_ids_are_absent(self, store: PublicCaseRecordStore) -> None:
        assert store.get_qualification("pubqual-nothing") is None
        assert store.get_grade("pubgrade-nothing") is None


class TestQualificationLookups:
    def test_a_candidate_key_finds_a_record_whatever_its_environment_digest(
        self, store: PublicCaseRecordStore
    ) -> None:
        store.write_qualification(qualification(environment_digest="1" * 64))
        store.write_qualification(qualification(environment_digest="2" * 64))
        key = public_candidate_key(INSTANCE, ROW_DIGEST, IMAGE_REFERENCE, HARNESS_VERSION)

        assert len(store.qualifications_for_candidate(key)) == 2

    def test_a_candidate_key_with_a_changed_row_finds_nothing(
        self, store: PublicCaseRecordStore
    ) -> None:
        store.write_qualification(qualification())
        key = public_candidate_key(INSTANCE, "b" * 64, IMAGE_REFERENCE, HARNESS_VERSION)

        assert store.qualifications_for_candidate(key) == []

    def test_qualifications_for_case_returns_only_that_cases_records(
        self, store: PublicCaseRecordStore
    ) -> None:
        store.write_qualification(qualification())
        store.write_qualification(qualification(instance_id="other__repo-1", case_id="case-b"))
        store.write_qualification(rejection().model_copy(update={"instance_id": "third__repo-3"}))

        found = store.qualifications_for_case(CASE_ID)

        assert [item.instance_id for item in found] == [INSTANCE]


class TestGradeLookups:
    def test_grades_for_matches_the_benchmark_id_exactly(self, store: PublicCaseRecordStore) -> None:
        # The other benchmark's id has this one's as a prefix, and its replay id shares a stem.
        other = grade(benchmark_id=BENCHMARK_ID + "0", replay_id=REPLAY_ID.replace("-s0", "-s1"))
        store.write_grade(grade())
        store.write_grade(other)

        assert [item.benchmark_id for _, item in store.grades_for(BENCHMARK_ID)] == [BENCHMARK_ID]

    def test_a_grade_under_another_grader_has_its_own_id(self, store: PublicCaseRecordStore) -> None:
        first = store.write_grade(grade())
        second = store.write_grade(grade(grader_digest="8" * 64))

        assert first != second
        assert len(store.grades_for(BENCHMARK_ID)) == 2

    def test_delete_grades_removes_named_records_only(self, store: PublicCaseRecordStore) -> None:
        kept = store.write_grade(grade())
        dropped = store.write_grade(absent_grade(replay_id=REPLAY_ID.replace("-s0", "-s1")))

        assert store.delete_grades([dropped, "pubgrade-nothing"]) == 1
        assert [record_id for record_id, _ in store.grades_for(BENCHMARK_ID)] == [kept]


class TestFailures:
    def test_a_foreign_record_under_a_qualification_id_raises(
        self, metrology: MetrologyStore, store: PublicCaseRecordStore
    ) -> None:
        metrology.write_record(
            qualification().record_id,
            MetrologyRecord(schema_version=1, record_type="sample"),
        )

        with pytest.raises(MetrologyStoreError, match="not a public qualification"):
            store.get_qualification(qualification().record_id)

    def test_a_foreign_record_under_a_grade_id_raises_on_get_and_delete(
        self, metrology: MetrologyStore, store: PublicCaseRecordStore
    ) -> None:
        record_id = public_grade_id(REPLAY_ID, GRADER_DIGEST)
        metrology.write_record(
            record_id, MetrologyRecord(schema_version=1, record_type=RECORD_TYPE_PUBLIC_QUALIFICATION)
        )

        with pytest.raises(MetrologyStoreError, match="not a public grade"):
            store.get_grade(record_id)
        with pytest.raises(MetrologyStoreError, match="not a public grade"):
            store.delete_grades([record_id])

    @pytest.mark.parametrize("writer", ["qualification", "grade"])
    def test_a_failing_write_logs_error_and_raises(
        self,
        writer: str,
        metrology: MetrologyStore,
        store: PublicCaseRecordStore,
        monkeypatch: pytest.MonkeyPatch,
        caplog: pytest.LogCaptureFixture,
    ) -> None:
        def refuse(record_id: str, record: MetrologyRecord) -> None:
            raise MetrologyStoreError("disk full")

        monkeypatch.setattr(metrology, "write_record", refuse)

        with caplog.at_level(logging.ERROR), pytest.raises(MetrologyStoreError, match="disk full"):
            if writer == "qualification":
                store.write_qualification(qualification())
            else:
                store.write_grade(grade())

        assert any(
            record.levelno == logging.ERROR and "public-case record" in record.getMessage()
            for record in caplog.records
        )


class TestRowSidecar:
    def test_the_row_sidecar_is_content_addressed(self, store: PublicCaseRecordStore) -> None:
        data = json.dumps({"instance_id": INSTANCE}, sort_keys=True).encode()

        digest = store.rows.put(data)

        assert digest == hashlib.sha256(data).hexdigest()
        assert store.rows.put(data) == digest
        assert store.rows.get(digest) == data

    def test_the_row_sidecar_lives_in_its_own_directory_with_a_json_suffix(
        self, tmp_path: Path, store: PublicCaseRecordStore
    ) -> None:
        digest = store.rows.put(b"{}")

        assert (tmp_path / "store" / "sidecars" / "public_rows" / f"{digest}.json").is_file()

    def test_a_tampered_row_sidecar_fails_on_read(
        self, tmp_path: Path, store: PublicCaseRecordStore
    ) -> None:
        digest = store.rows.put(b"{}")
        (tmp_path / "store" / "sidecars" / "public_rows" / f"{digest}.json").write_bytes(b"[]")

        with pytest.raises(MetrologyStoreError, match="does not match its sha256"):
            store.rows.get(digest)
