"""BenchmarkCase identity and CaseSet validation (slice 421 D1, D2)."""

from __future__ import annotations

import hashlib
import json
from datetime import UTC, datetime
from typing import Any

import pytest
from pydantic import ValidationError

from squadron.benchmark.adapter import EnvironmentIdentity
from squadron.metrology.benchmark_models import (
    BenchmarkCase,
    CaseKind,
    CaseProvenance,
    CaseSet,
    QualificationOutcome,
    case_set_record_id,
)
from squadron.metrology.project_id import ProjectId, ProjectIdSource
from squadron.metrology.snapshot_models import SourceLanguage

NOW = datetime(2026, 11, 6, tzinfo=UTC)


def provenance(ref: str = "issue-1") -> CaseProvenance:
    return CaseProvenance(source_ref=ref, created_at=NOW, built_by="test")


def base_fields() -> dict[str, Any]:
    return {
        "project_id": ProjectId(value="proj", source=ProjectIdSource.RECORDED),
        "kind": CaseKind.SLICE,
        "start_sha": "a" * 40,
        "reference_sha": "b" * 40,
        "task_text": "fix it",
        "provenance": provenance(),
    }


def build(**overrides: Any) -> BenchmarkCase:
    return BenchmarkCase.build(**{**base_fields(), **overrides})


CHANGES: dict[str, Any] = {
    "project_id": ProjectId(value="other", source=ProjectIdSource.RECORDED),
    "kind": CaseKind.PUBLIC,
    "start_sha": "c" * 40,
    "reference_sha": "d" * 40,
    "task_text": "different",
}


@pytest.mark.parametrize("field", sorted(CHANGES))
def test_each_identity_field_changes_the_case_id(field: str) -> None:
    assert build(**{field: CHANGES[field]}).case_id != build().case_id


def test_case_id_shape() -> None:
    case_id = build().case_id
    assert case_id.startswith("case-")
    assert len(case_id) == len("case-") + 16


def test_provenance_does_not_change_the_id() -> None:
    assert build(provenance=provenance("issue-2")).case_id == build().case_id


def test_json_round_trip_equals_original() -> None:
    case = build()
    assert BenchmarkCase.model_validate_json(case.model_dump_json()) == case


def legacy_case_data(superseded: list[str]) -> dict[str, Any]:
    """A slice case as 426 stored it: id hashed with the retired test-set keys, one non-empty."""
    case = build()
    payload = {
        "project_id": case.project_id.value,
        "kind": case.kind.value,
        "start_sha": case.start_sha,
        "reference_sha": case.reference_sha,
        "task_text": case.task_text,
        "hidden_tests": [],
        "hidden_fixtures": [],
        "superseded_tests": superseded,
        "excluded_tests": [],
        "grader_commands": [],
    }
    canonical = json.dumps(payload, sort_keys=True, separators=(",", ":"))
    digest = hashlib.sha256(canonical.encode("utf-8")).hexdigest()
    data = case.model_dump(mode="json")
    data["case_id"] = f"case-{digest[:16]}"
    data["superseded_tests"] = superseded
    return data


def test_a_case_with_empty_retired_fields_keeps_its_old_id() -> None:
    data = legacy_case_data([])
    assert BenchmarkCase.model_validate(data).case_id == data["case_id"] == build().case_id


def test_a_426_case_with_superseded_tests_fails_validation() -> None:
    with pytest.raises(ValidationError, match="does not match"):
        BenchmarkCase.model_validate(legacy_case_data(["t/old.py::x"]))


def test_wrong_stored_case_id_fails_validation() -> None:
    data = build().model_dump()
    data["case_id"] = "case-0000000000000000"
    with pytest.raises(ValidationError, match="does not match"):
        BenchmarkCase.model_validate(data)


def test_case_set_rejects_bad_slug_version_and_duplicates() -> None:
    with pytest.raises(ValidationError, match="slug"):
        CaseSet(name="Bad Name", version=1, case_ids=(), created_at=NOW)
    with pytest.raises(ValidationError, match="version"):
        CaseSet(name="ok", version=0, case_ids=(), created_at=NOW)
    with pytest.raises(ValidationError, match="duplicates"):
        CaseSet(name="ok", version=1, case_ids=("a", "a"), created_at=NOW)


def test_case_set_sorts_ids_and_derives_record_id() -> None:
    case_set = CaseSet(name="ok", version=2, case_ids=("b", "a"), created_at=NOW)
    assert case_set.case_ids == ("a", "b")
    assert case_set.record_id == case_set_record_id("ok", 2)
    assert case_set.record_id.startswith("caseset-")
    assert case_set.record_id.endswith("-v2")


# --- Shared builders ---

PROJECT = ProjectId(value="proj", source=ProjectIdSource.RECORDED)


def environment(lock_hash: str = "l" * 64) -> EnvironmentIdentity:
    return EnvironmentIdentity(
        language=SourceLanguage.PYTHON,
        lockfile_path="uv.lock",
        lockfile_sha256=lock_hash,
        interpreter_version="3.12.1",
        installer_version="uv 0.5",
        platform="darwin-arm64",
        scrub_spec_version=1,
    )


def test_outcome_values_match_the_design() -> None:
    assert {member.value for member in QualificationOutcome} == {
        "qualified",
        "rejected",
        "harness_error",
    }
