"""A public case's leak facts come from the public store, with no git call (slice 429 Task 29)."""

from __future__ import annotations

from datetime import UTC, datetime
from pathlib import Path
from types import SimpleNamespace
from typing import Any

import pytest

from squadron.benchmark import public_harness
from squadron.benchmark.bench_plan import BenchmarkRefusal
from squadron.benchmark.case_repos import CaseRepos
from squadron.benchmark.leak_rule_source import LeakRuleSource, installed_package_location
from squadron.benchmark.public_import import build_public_case, row_bytes, row_digest
from squadron.benchmark.public_leak_facts import public_leak_facts
from squadron.benchmark.public_run_checks import check_public_facts
from squadron.metrology.benchmark_models import CaseKind, QualificationOutcome
from squadron.metrology.benchmark_store import BenchmarkRecordStore
from squadron.metrology.public_case_models import PublicQualification
from squadron.metrology.public_case_store import PublicCaseRecordStore
from squadron.metrology.store import MetrologyStore
from tests.benchmark.public_support import public_row
from tests.benchmark.runner_support import slice_case
from tests.benchmark.support import RunnerCall, ScriptedRunner, public_store_in

NOW = datetime(2026, 12, 2, tzinfo=UTC)


def no_command(call: RunnerCall) -> Any:
    raise AssertionError(f"a public case must run no command, got {call.argv}")


class World:
    def __init__(self, tmp_path: Path, *, qualified: bool = True, row: dict[str, Any] | None = None):
        self.tmp_path = tmp_path
        self.records = BenchmarkRecordStore(MetrologyStore(store_dir=tmp_path / "store"))
        self.store = PublicCaseRecordStore(self.records)
        self.row = row if row is not None else public_row()
        digest = row_digest(self.row)
        self.store.rows.put(row_bytes(self.row))
        self.case = build_public_case(self.row, digest, "rev-1", NOW)
        if qualified:
            self.store.write_qualification(
                PublicQualification(
                    instance_id=public_harness.instance_id(self.row),
                    row_digest=digest,
                    image_reference=public_harness.image_reference(self.row),
                    image_id="sha256:image",
                    environment_digest="e" * 64,
                    harness_version=public_harness.PUBLIC_HARNESS_VERSION,
                    dataset_revision="rev-1",
                    distribution_name="Sympy_Dist",
                    wall_seconds=1.0,
                    outcome=QualificationOutcome.QUALIFIED,
                    case_id=self.case.case_id,
                    created_at=NOW,
                )
            )

    def source(self) -> LeakRuleSource:
        return LeakRuleSource(
            runner=ScriptedRunner(no_command),
            repos=CaseRepos({"proj": self.tmp_path / "checkout"}),
            host=SimpleNamespace(),  # type: ignore[arg-type]
            public_store=self.store,
            real_home=self.tmp_path / "home",
            install_location=installed_package_location(),
            uv_cache=Path("/cache/uv"),
            timeout_s=5,
        )


def sandbox(tmp_path: Path) -> Any:
    return SimpleNamespace(
        tree=tmp_path / "sbx", home=tmp_path / "sbx.home", output_dir=tmp_path / "sbx.out"
    )


def test_the_production_source_builds_public_rules_without_any_command(tmp_path: Path) -> None:
    world = World(tmp_path)
    rules = world.source().rules_for(sandbox(tmp_path), world.case)
    owner, name = public_harness.repository(world.row).split("/")
    assert (rules.host_owner, rules.host_repo) == (owner, name)
    assert rules.distribution_name == "sympy-dist"  # PEP 503 normalised
    assert rules.dataset_path == public_harness.dataset_path()


def test_a_public_case_is_checked_before_the_slice_and_fix_branches(tmp_path: Path) -> None:
    world = World(tmp_path)
    assert world.case.kind is CaseKind.PUBLIC
    world.source().check_public_facts(world.case)


class TestMissingFacts:
    def test_a_missing_qualification_is_refused_naming_the_case(self, tmp_path: Path) -> None:
        world = World(tmp_path, qualified=False)
        with pytest.raises(BenchmarkRefusal, match=world.case.case_id):
            world.source().check_public_facts(world.case)

    def test_a_qualification_without_a_distribution_is_refused(self, tmp_path: Path) -> None:
        world = World(tmp_path)
        bare = world.store.qualifications_for_case(world.case.case_id)[0]
        world.store.write_qualification(bare.model_copy(update={"distribution_name": None}))
        with pytest.raises(BenchmarkRefusal, match="distribution"):
            public_leak_facts(world.case, world.store)

    def test_a_missing_row_sidecar_is_refused(self, tmp_path: Path) -> None:
        world = World(tmp_path)
        empty = public_store_in(tmp_path / "other")
        with pytest.raises(BenchmarkRefusal, match="stored row is unusable"):
            public_leak_facts(world.case, empty)

    def test_a_repository_that_is_not_owner_and_name_is_refused(self, tmp_path: Path) -> None:
        world = World(tmp_path, row=public_row(repo="not-a-repository"))
        with pytest.raises(BenchmarkRefusal, match="not <owner>/<name>"):
            public_leak_facts(world.case, world.store)


class TestPlanningCheck:
    def test_only_public_cases_are_checked(self, tmp_path: Path) -> None:
        world = World(tmp_path)
        checked: list[str] = []
        services = SimpleNamespace(check_public_facts=lambda case: checked.append(case.case_id))
        check_public_facts(services, [slice_case(), world.case])  # type: ignore[arg-type]
        assert checked == [world.case.case_id]

    def test_a_refusal_propagates(self, tmp_path: Path) -> None:
        world = World(tmp_path, qualified=False)
        services = SimpleNamespace(check_public_facts=world.source().check_public_facts)
        with pytest.raises(BenchmarkRefusal, match="no qualification"):
            check_public_facts(services, [world.case])  # type: ignore[arg-type]
