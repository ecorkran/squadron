"""``sq benchmark report`` for a benchmark of slice cases (slice 428 Task 20).

The old report is gone; until Task 32 the command names that and exits 1. A public benchmark's
report is covered by ``test_benchmark_report_public``.
"""

from __future__ import annotations

import subprocess
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import pytest
import typer
from typer.testing import CliRunner

from squadron.benchmark.grade_services import GradeServices
from squadron.cli.commands.benchmark_grade import NO_SLICE_REPORT, make_report_command
from squadron.core.process_runner import SubprocessRunner
from squadron.metrology.benchmark_store import BenchmarkRecordStore
from squadron.metrology.store import MetrologyStore
from tests.benchmark.report_support import ReportWorld, fixture_world

BENCHMARK = "bench-3f9c"


class Harness:
    def __init__(self, tmp_path: Path, world: ReportWorld) -> None:
        self.world = world
        self.records = BenchmarkRecordStore(MetrologyStore(store_dir=tmp_path / "store"))
        for case in world.cases.values():
            self.records.write_case(case)
        self.records.write_case_set(world.run.case_set, list(world.cases))
        self.records.write_run(world.run)
        for record_id, replay in world.replays:
            self.records.write_replay(record_id, replay)
        for grade in world.grades:
            world.store.write_grade(grade)
        self.repo_dir = tmp_path / "repo"
        self.repo_dir.mkdir()
        subprocess.run(["git", "init", "-q", str(self.repo_dir)], check=True)

    def services(self, command_dir: Path) -> GradeServices:
        def unused(*args: Any, **kwargs: Any) -> Any:
            raise AssertionError("the report command uses neither grading nor config")

        return GradeServices(
            command_dir=command_dir,
            store=self.records,
            grade_store=self.world.store,
            process_runner=SubprocessRunner(),
            lock_root=self.repo_dir,
            sweep=unused,
            container_sweep=unused,
            preflight_public=unused,
            suite_timeout_s=60.0,
            install_timeout_s=60.0,
            clock=lambda: datetime(2026, 11, 14, tzinfo=UTC),
            read_config=unused,
            resolve_reviewer=unused,
            project_id_of=unused,
            make_deps=unused,
            grade=unused,
            kept_sandboxes=unused,
        )

    def invoke(self, *args: str, benchmark: str = BENCHMARK) -> Any:
        app = typer.Typer()
        app.command("report")(make_report_command(self.services))
        app.callback()(lambda: None)
        return CliRunner().invoke(app, ["report", benchmark, *args])


@pytest.fixture
def harness(tmp_path: Path) -> Harness:
    return Harness(tmp_path, fixture_world(tmp_path / "world"))


def test_a_slice_benchmark_has_no_report_yet_and_exits_1_saying_so(harness: Harness) -> None:
    result = harness.invoke()
    assert result.exit_code == 1
    assert NO_SLICE_REPORT in result.output
    assert "Traceback" not in result.output


def test_the_json_flag_gets_the_same_refusal(harness: Harness) -> None:
    result = harness.invoke("--json")
    assert result.exit_code == 1 and NO_SLICE_REPORT in result.output


def test_an_unknown_benchmark_id_exits_1_naming_it(harness: Harness) -> None:
    result = harness.invoke(benchmark="bench-nope")
    assert result.exit_code == 1
    assert "bench-nope" in result.output
    assert "Traceback" not in result.output
