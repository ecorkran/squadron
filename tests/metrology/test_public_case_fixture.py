"""A public case as 0.25.2 stored it still loads, with the id it was written under (slice 428 D2)."""

from __future__ import annotations

from pathlib import Path

from squadron.metrology.benchmark_models import IDENTITY_FIELDS, CaseKind, compute_case_id
from squadron.metrology.models import MetrologyRecord

FIXTURE = Path(__file__).parent / "fixtures" / "public_case_v0_25_2.json"


def _stored_case():
    record = MetrologyRecord.model_validate_json(FIXTURE.read_text(encoding="utf-8"))
    assert record.benchmark_case is not None
    return record.benchmark_case


def test_the_fixture_loads_under_the_current_model() -> None:
    case = _stored_case()

    assert case.kind is CaseKind.PUBLIC
    assert case.hidden_tests == case.superseded_tests == case.excluded_tests == ()


def test_the_fixture_id_equals_the_id_of_its_content() -> None:
    case = _stored_case()

    recomputed = compute_case_id(**{name: getattr(case, name) for name in IDENTITY_FIELDS})

    assert case.case_id == recomputed
