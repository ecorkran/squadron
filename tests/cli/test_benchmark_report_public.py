"""``sq benchmark report`` on a public benchmark (slice 429 Task 34, D9)."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pytest
import typer
from typer.testing import CliRunner

from squadron.benchmark.report_public_models import TRAINING_DATA_LINE
from squadron.cli.commands.benchmark_grade import make_grade_command, make_report_command
from tests.cli.test_benchmark_grade_public import PublicCli


class ReportCli(PublicCli):
    def report(self, *args: str) -> Any:
        app = typer.Typer()
        app.command("report")(make_report_command(self.services))
        app.callback()(lambda: None)
        return CliRunner().invoke(app, ["report", self.benchmark, "--repo", str(self.repo_dir), *args])

    def grade(self) -> Any:
        app = typer.Typer()
        app.command("grade")(make_grade_command(self.services))
        app.callback()(lambda: None)
        return CliRunner().invoke(
            app, ["grade", self.benchmark, "--repo", str(self.repo_dir), "--max-cost", "1"]
        )


@pytest.fixture
def cli(tmp_path: Path) -> ReportCli:
    return ReportCli(tmp_path)


def test_a_public_benchmark_with_no_425_grades_prints_the_public_report(cli: ReportCli) -> None:
    result = cli.report()
    assert result.exit_code == 0, result.output
    assert result.output.splitlines()[0] == TRAINING_DATA_LINE
    assert "Paired comparison" in result.output
    # Nothing is graded yet, so no case can be compared.
    assert "0 compared of 2 planned" in result.output


def test_a_graded_public_benchmark_counts_its_compared_cases(cli: ReportCli) -> None:
    assert cli.grade().exit_code == 0
    result = cli.report("--json")
    assert result.exit_code == 0, result.output
    payload = json.loads(result.output)
    assert payload["benchmark_id"] == cli.benchmark
    assert payload["training_data_notice"] == TRAINING_DATA_LINE
    # The two stored replays are two different cases, each missing the other rows.
    assert payload["counts"]["planned"] == 2
