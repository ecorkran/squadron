"""Sandbox selection by case kind and the public runner's registration (slice 429 Task 30)."""

from __future__ import annotations

from datetime import UTC, datetime
from pathlib import Path

import pytest

from squadron.benchmark import case_runners, public_harness
from squadron.benchmark.case_repos import CaseRepos
from squadron.benchmark.case_runners import case_runner_for
from squadron.benchmark.container_sandbox import ContainerSandbox
from squadron.benchmark.production_deps import _Sandboxes  # pyright: ignore[reportPrivateUsage]
from squadron.benchmark.public_import import build_public_case, row_bytes, row_digest
from squadron.benchmark.public_runner import PublicCaseRunner
from squadron.benchmark.public_runner_wiring import PublicSandboxes, register_public_runner
from squadron.benchmark.sandbox import BenchmarkSandbox
from squadron.core.process_runner import SubprocessRunner
from squadron.metrology.benchmark_models import BenchmarkCase, CaseKind, QualificationOutcome
from squadron.metrology.public_case_models import PublicQualification
from squadron.metrology.public_case_store import PublicCaseRecordStore
from tests.benchmark.public_support import public_row
from tests.benchmark.runner_support import fix_case
from tests.benchmark.support import public_store_in

NOW = datetime(2026, 12, 2, tzinfo=UTC)
IMAGE_FROM_QUALIFICATION = "registry.example/images/recorded:latest"


def public_case(store: PublicCaseRecordStore) -> BenchmarkCase:
    row = public_row()
    store.rows.put(row_bytes(row))
    case = build_public_case(row, row_digest(row), "rev-1", NOW)
    store.write_qualification(
        PublicQualification(
            instance_id=public_harness.instance_id(row),
            row_digest=row_digest(row),
            image_reference=IMAGE_FROM_QUALIFICATION,
            image_id="sha256:image",
            environment_digest="e" * 64,
            harness_version=public_harness.PUBLIC_HARNESS_VERSION,
            dataset_revision="rev-1",
            distribution_name="sympy",
            wall_seconds=1.0,
            outcome=QualificationOutcome.QUALIFIED,
            case_id=case.case_id,
            created_at=NOW,
        )
    )
    return case


@pytest.fixture
def store(tmp_path: Path) -> PublicCaseRecordStore:
    return public_store_in(tmp_path / "store")


def sandboxes(tmp_path: Path, store: PublicCaseRecordStore) -> _Sandboxes:
    runner = SubprocessRunner()
    public = PublicSandboxes(runner=runner, store=store, install_timeout_s=5, suite_timeout_s=5)
    return _Sandboxes(CaseRepos({"proj": tmp_path / "checkout"}), runner, 5, 5, public)


def test_a_public_case_gets_a_container_sandbox_on_its_recorded_image(
    tmp_path: Path, store: PublicCaseRecordStore
) -> None:
    case = public_case(store)
    made = sandboxes(tmp_path, store).for_case(case)
    assert isinstance(made, ContainerSandbox)
    assert made._image_ref == IMAGE_FROM_QUALIFICATION  # pyright: ignore[reportPrivateUsage]


def test_a_fix_case_gets_a_benchmark_sandbox(tmp_path: Path, store: PublicCaseRecordStore) -> None:
    made = sandboxes(tmp_path, store).for_case(fix_case())
    assert isinstance(made, BenchmarkSandbox)


def test_a_kept_public_sandbox_is_listed(tmp_path: Path, store: PublicCaseRecordStore) -> None:
    case = public_case(store)
    everything = sandboxes(tmp_path, store)
    made = everything.for_case(case)
    assert everything.kept() == []
    made.tree.mkdir(parents=True)
    try:
        assert [kept.tree for kept in everything.kept()] == [made.tree]
    finally:
        made.tree.rmdir()


def test_a_public_case_with_no_qualification_fails_explicitly(
    tmp_path: Path, store: PublicCaseRecordStore
) -> None:
    row = public_row()
    store.rows.put(row_bytes(row))
    case = build_public_case(row, row_digest(row), "rev-1", NOW)
    with pytest.raises(ValueError, match="no stored qualification"):
        sandboxes(tmp_path, store).for_case(case)


def test_registration_makes_the_public_runner_the_one_for_public_cases(
    store: PublicCaseRecordStore, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(case_runners, "_RUNNERS", {})
    registered = register_public_runner(
        sq_path="/abs/sq", runner=SubprocessRunner(), store=store, suite_timeout_s=5
    )
    assert isinstance(registered, PublicCaseRunner)
    assert case_runner_for(CaseKind.PUBLIC) is registered
    assert case_runner_for(CaseKind.FIX) is None
