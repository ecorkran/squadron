"""``sq stats defects`` end to end on the design's walkthrough repository (slice 427)."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pytest
from typer.testing import CliRunner

from squadron.cli.app import app
from tests.stats.repo_support import StatsRepo

runner = CliRunner()
TEN = "".join(f"a{n}\n" for n in range(1, 11))
FIVE = "".join(f"b{n}\n" for n in range(1, 6))


@pytest.fixture
def demo(tmp_path: Path) -> Path:
    repo = StatsRepo(tmp_path / "defects-demo")
    repo.commit(
        "feat: add app\n\nCo-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>",
        {"app.py": TEN},
        "2026-01-01T12:00:00+00:00",
    )
    repo.commit(
        "feat: extend app\n\nCo-Authored-By: Claude Opus 5.5 (1M context) <noreply@anthropic.com>",
        {"app.py": TEN + FIVE},
        "2026-01-05T12:00:00+00:00",
    )
    fixed = TEN.replace("a2\n", "a2 fixed\n").replace("a3\n", "a3 fixed\n")
    repo.commit(
        "fix: correct three lines",
        {"app.py": fixed + FIVE.replace("b1", "b1 fixed")},
        "2026-03-01T12:00:00+00:00",
    )
    return repo.root


def _writers(output: str) -> dict[str, dict[str, Any]]:
    report = json.loads(output)
    return {row["writer"]: row for row in report["projects"][0]["writers"]}


def test_json_figures_match_the_hand_computed_answer(demo: Path) -> None:
    result = runner.invoke(app, ["stats", "defects", str(demo), "--window-days", "59", "--json"])
    assert result.exit_code == 0, result.output
    writers = _writers(result.stdout)
    sonnet, opus, untagged = (
        writers["claude-sonnet-5-5"],
        writers["claude-opus-5-5"],
        writers["(no trailer)"],
    )
    assert (sonnet["lines_written"], sonnet["lines_fixed"], sonnet["lines_fixed_in_window"]) == (
        10,
        2,
        2,
    )
    assert sonnet["rate_per_1k"] == 200.0
    assert (opus["lines_written"], opus["lines_fixed"], opus["lines_too_recent"]) == (5, 1, 5)
    assert opus["rate_per_1k"] is None
    assert (untagged["lines_written"], untagged["lines_fixed"]) == (3, 0)
    assert json.loads(result.stdout)["caveats"]


def test_table_names_the_window_and_the_writers(demo: Path) -> None:
    result = runner.invoke(app, ["stats", "defects", str(demo), "--window-days", "30"])
    assert result.exit_code == 0, result.output
    assert "window 30 days to 2026-03-01" in result.stdout
    assert "claude-sonnet-5-5" in result.stdout
    assert "Observational" in result.stdout


def test_same_repository_twice_is_read_once(demo: Path) -> None:
    result = runner.invoke(app, ["stats", "defects", str(demo), str(demo), "--json"])
    assert len(json.loads(result.stdout)["projects"]) == 1


def test_path_outside_a_repository_exits_1_with_no_stdout(tmp_path: Path) -> None:
    outside = tmp_path / "plain"
    outside.mkdir()
    result = runner.invoke(app, ["stats", "defects", str(outside)])
    assert result.exit_code == 1
    assert result.stdout == ""
    assert "not in a git repository" in result.stderr


def test_window_below_one_is_a_usage_error(demo: Path) -> None:
    assert runner.invoke(app, ["stats", "defects", str(demo), "--window-days", "0"]).exit_code == 2
