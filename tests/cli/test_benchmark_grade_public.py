"""``sq benchmark grade`` on a public benchmark (slice 429 Task 33, D8)."""

from __future__ import annotations

import subprocess
import tempfile
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import pytest
import typer
from typer.testing import CliRunner

from squadron.benchmark.bench_plan import BenchmarkRefusal
from squadron.benchmark.grade_plan import GradeRefusal
from squadron.benchmark.grade_services import GradeServices
from squadron.cli.commands.benchmark_grade import make_grade_command
from squadron.cli.commands.benchmark_grade_public import split_public
from squadron.metrology.benchmark_models import CaseKind
from squadron.metrology.benchmark_replay_enums import ReplayArm
from tests.benchmark.public_grade_support import (
    MISSING,
    UNRESOLVED,
    GradeEnv,
    make_grade_env,
)
from tests.metrology.test_benchmark_store import make_case


class PublicCli:
    """Fake services over a real store seeded with a public benchmark of two replays."""

    def __init__(self, tmp_path: Path) -> None:
        self.env: GradeEnv = make_grade_env(tmp_path)
        self.env.verdicts["i-2"] = UNRESOLVED
        self.env.replay("i-1")
        self.env.replay("i-2", arm=ReplayArm.REVIEW_LOOP)
        self.benchmark = self.env.seed()
        self.preflight_error: Exception | None = None
        self.sweeps: list[Path] = []
        self.repo_dir = tmp_path / "repo"
        self.repo_dir.mkdir()
        subprocess.run(["git", "init", "-q", str(self.repo_dir)], check=True)

    def services(self, command_dir: Path) -> GradeServices:
        def unused(*args: Any, **kwargs: Any) -> Any:
            raise AssertionError("a public grade runs nothing of 425's grader")

        def preflight() -> None:
            if self.preflight_error is not None:
                raise self.preflight_error

        deps = self.env.deps()
        return GradeServices(
            command_dir=command_dir,
            store=self.env.records,
            grade_store=unused,
            process_runner=deps.runner,
            lock_root=self.env.root / "locks",
            sweep=unused,
            container_sweep=lambda runner, root: self.sweeps.append(root),
            preflight_public=preflight,
            suite_timeout_s=deps.suite_timeout_s,
            install_timeout_s=deps.install_timeout_s,
            clock=lambda: datetime(2026, 12, 2, tzinfo=UTC),
            read_config=unused,
            resolve_reviewer=unused,
            project_id_of=unused,
            make_deps=unused,
            grade=unused,
            kept_sandboxes=unused,
        )

    def invoke(self, *args: str) -> Any:
        app = typer.Typer()
        app.command("grade")(make_grade_command(self.services))
        app.callback()(lambda: None)
        return CliRunner().invoke(app, ["grade", self.benchmark, "--repo", str(self.repo_dir), *args])

    def grades(self) -> int:
        return len(self.env.store.grades_for(self.benchmark))


@pytest.fixture
def cli(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> PublicCli:
    # The command keeps its logs in the machine's temporary folder, under a name these tests share.
    monkeypatch.setattr(tempfile, "tempdir", str(tmp_path))
    return PublicCli(tmp_path)


def test_without_max_cost_it_is_refused_before_anything_runs(cli: PublicCli) -> None:
    result = cli.invoke()
    assert result.exit_code == 1
    assert "Error:" in result.output and "--max-cost" in result.output
    assert cli.grades() == 0 and cli.sweeps == []


@pytest.mark.parametrize("flag", [["--review-model", "x"], ["--review-cost", "1"], ["--keep"]])
def test_review_options_and_keep_are_refused(cli: PublicCli, flag: list[str]) -> None:
    result = cli.invoke("--max-cost", "1", *flag)
    assert result.exit_code == 1
    assert flag[0] in result.output and "public benchmark" in result.output
    assert cli.grades() == 0


def test_docker_not_running_is_refused_with_no_grade_written(cli: PublicCli) -> None:
    cli.preflight_error = BenchmarkRefusal("Docker is not running or not reachable")
    result = cli.invoke("--max-cost", "1")
    assert result.exit_code == 1
    assert "Docker is not running" in result.output
    assert cli.grades() == 0 and cli.sweeps == []


def test_it_prints_the_bound_one_line_per_grade_and_a_summary(cli: PublicCli) -> None:
    result = cli.invoke("--max-cost", "1")
    assert result.exit_code == 0, result.output
    lines = result.output.splitlines()
    assert "2 evaluations" in result.output
    assert "bound: $0.00" in result.output
    assert any("producer_only  resolved  fail-to-pass" in line for line in lines)
    assert any("review_loop  unresolved" in line for line in lines)
    assert "graded 2 replays: 1 resolved, 1 unresolved" in result.output
    assert cli.grades() == 2
    assert len(cli.sweeps) == 1


def test_a_second_run_has_nothing_to_grade(cli: PublicCli) -> None:
    assert cli.invoke("--max-cost", "1").exit_code == 0
    result = cli.invoke("--max-cost", "1")
    assert result.exit_code == 0
    assert "nothing to grade" in result.output
    assert cli.grades() == 2


def test_an_absence_is_listed_in_the_summary(cli: PublicCli) -> None:
    cli.env.verdicts["i-1"] = MISSING
    result = cli.invoke("--max-cost", "1")
    assert result.exit_code == 0, result.output
    assert "absent: grader_infra_failure 1" in result.output


def test_a_benchmark_mixing_kinds_is_refused(cli: PublicCli) -> None:
    fix = make_case(task="a fix case")
    assert fix.kind is not CaseKind.PUBLIC
    with pytest.raises(GradeRefusal, match="mixes"):
        split_public({**cli.env.cases, fix.case_id: fix})


def test_the_harness_logs_are_not_below_the_benchmark_root(cli: PublicCli) -> None:
    # Found by the walkthrough: a sweep of the benchmark root removed the log directory as an
    # orphaned sandbox, which would delete a grade's logs while it runs.
    result = cli.invoke("--max-cost", "1")
    assert result.exit_code == 0, result.output
    harness = cli.env.harness
    assert harness is not None and harness.calls
    lock_root = (cli.env.root / "locks").resolve()
    for call in harness.calls:
        assert call.cwd is not None
        assert lock_root not in Path(call.cwd).resolve().parents
    assert "removing orphaned" not in result.output
