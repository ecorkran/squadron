"""``sq benchmark report`` for a benchmark of slice cases: the head-to-head report (slice 428 Task 32).

A public benchmark's report is covered by ``test_benchmark_report_public``.
"""

from __future__ import annotations

import json
import subprocess
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import pytest
import typer
from typer.testing import CliRunner

from squadron.benchmark.grade_services import GradeServices
from squadron.benchmark.h2h_report import build_h2h_report
from squadron.cli.commands.benchmark_grade import make_report_command
from squadron.core.process_runner import SubprocessRunner
from squadron.metrology.benchmark_store import BenchmarkRecordStore
from squadron.metrology.grade_store import GradeRecordStore
from squadron.metrology.replay_models import PairOutcome
from squadron.metrology.slice_case_store import SliceCaseRecordStore
from squadron.metrology.store import MetrologyStore
from tests.benchmark.h2h_support import World
from tests.benchmark.slice_case_support import BENCHMARK_ID, judge_ref


class Harness:
    """A stored slice benchmark (the h2h world written to a temp store) and the report command."""

    def __init__(self, tmp_path: Path, world: World) -> None:
        self.world = world
        self.records = BenchmarkRecordStore(MetrologyStore(store_dir=tmp_path / "store"))
        self.slice_store = SliceCaseRecordStore(self.records)
        for case in world.cases.values():
            self.records.write_case(case)
        self.records.write_case_set(world.run.case_set, list(world.cases))
        self.records.write_run(world.run)
        for record_id, replay in world.replays:
            self.records.write_replay(record_id, replay)
        for raw in world.diffs.values():
            self.records.diffs.put(raw)
        for judgment in world.judgments:
            self.slice_store.write_diff_judgment(judgment)
        self.repo_dir = tmp_path / "repo"
        self.repo_dir.mkdir()
        subprocess.run(["git", "init", "-q", str(self.repo_dir)], check=True)

    def services(self, command_dir: Path) -> GradeServices:
        def unused(*args: Any, **kwargs: Any) -> Any:
            raise AssertionError("the report command uses neither grading nor config")

        return GradeServices(
            command_dir=command_dir,
            store=self.records,
            grade_store=GradeRecordStore(self.records),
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

    def invoke(self, *args: str, benchmark: str = BENCHMARK_ID) -> Any:
        app = typer.Typer()
        app.command("report")(make_report_command(self.services))
        app.callback()(lambda: None)
        return CliRunner().invoke(app, ["report", benchmark, *args])


@pytest.fixture
def harness(tmp_path: Path) -> Harness:
    world = World(cases=2)
    world.replay_everyone()
    world.judge_all({("opus", "sonnet"): PairOutcome.A})
    return Harness(tmp_path, world)


def test_the_text_holds_each_section(harness: Harness) -> None:
    result = harness.invoke()

    assert result.exit_code == 0, result.output
    for heading in (
        "head-to-head",
        "ranking",
        "against shipped",
        "effect of review",
        "measures",
        "footer · judge gpt-judge",
        "noise share",
        "PM check",
    ):
        assert heading in result.output
    assert result.output.index("opus") < result.output.index("sonnet")
    assert "shipped" in result.output


def test_the_json_parses_and_matches_the_model(harness: Harness) -> None:
    result = harness.invoke("--json")

    assert result.exit_code == 0, result.output
    shown = json.loads(result.output)
    expected = json.loads(build_h2h_report(harness.world.inputs()).model_dump_json())
    assert shown == expected
    assert shown["footer"]["cases_ranked"] == 2


def test_two_judges_and_no_flag_is_refused_naming_both(harness: Harness) -> None:
    other = harness.world.judgments[0].model_copy(update={"judge": judge_ref(alias="other-judge")})
    harness.slice_store.write_diff_judgment(other)

    refused = harness.invoke()
    assert refused.exit_code == 1
    assert "gpt-judge" in refused.output and "other-judge" in refused.output
    assert "Traceback" not in refused.output

    chosen = harness.invoke("--judge-model", "gpt-judge")
    assert chosen.exit_code == 0, chosen.output


def test_a_pick_with_no_reasons_is_counted(harness: Harness) -> None:
    result = harness.invoke("--json")

    footer = json.loads(result.output)["footer"]
    assert footer["picks_without_reasons"] == footer["pairs"]["judged"] > 0


def test_a_benchmark_not_yet_judged_reports_its_cases_as_incomplete(tmp_path: Path) -> None:
    world = World(cases=2)
    world.replay_everyone()
    result = Harness(tmp_path, world).invoke("--json")

    footer = json.loads(result.output)["footer"]
    assert (footer["cases_ranked"], footer["cases_incomplete"]) == (0, 2)
    assert footer["judge_alias"] is None


def test_an_unknown_benchmark_id_exits_1_naming_it(harness: Harness) -> None:
    result = harness.invoke(benchmark="bench-nope")
    assert result.exit_code == 1
    assert "bench-nope" in result.output
    assert "Traceback" not in result.output


def test_a_snapshot_that_does_not_match_the_schema_reads_as_not_measured(
    caplog: pytest.LogCaptureFixture,
) -> None:
    from types import SimpleNamespace

    from squadron.cli.commands.benchmark_report_slice import (
        _reader,  # pyright: ignore[reportPrivateUsage]
    )

    snapshots = SimpleNamespace(get=lambda _sha: b'{"not": "a snapshot"}')
    services = SimpleNamespace(store=SimpleNamespace(snapshots=snapshots))
    _, read_snapshot = _reader(services)  # pyright: ignore[reportArgumentType]

    with caplog.at_level("WARNING"):
        assert read_snapshot("ab" * 32) is None

    assert "unreadable" in caplog.text
