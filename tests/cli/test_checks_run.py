"""Tests for the hidden ``sq _checks`` command (slice 204 D9)."""

from __future__ import annotations

from pathlib import Path

import pytest
from typer.testing import CliRunner

from squadron.cli.app import app
from tests.pipeline.merge_support import configure_checks, python_check

runner = CliRunner()

PASSING = python_check("print('fine')")
FAILING = python_check("import sys; print('broken'); sys.exit(3)")


@pytest.fixture
def in_repo(temp_git_repo: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    monkeypatch.chdir(temp_git_repo)
    return temp_git_repo


def test_passed_then_reused(in_repo: Path) -> None:
    configure_checks(in_repo, PASSING, PASSING)

    first = runner.invoke(app, ["_checks"])
    second = runner.invoke(app, ["_checks"])

    assert (first.exit_code, first.output.strip()) == (0, "2 passed")
    assert second.exit_code == 0
    assert second.output.strip() == "2 passed (reused the passing record of this code)"


def test_not_configured(in_repo: Path) -> None:
    result = runner.invoke(app, ["_checks"])

    assert result.exit_code == 0
    assert result.stdout.strip() == "no checks configured (checks.commands)"


def test_failed_shows_each_failed_command_and_its_output(in_repo: Path) -> None:
    configure_checks(in_repo, FAILING, PASSING)

    result = runner.invoke(app, ["_checks"])

    assert result.exit_code == 1
    assert result.stdout.strip() == f"FAILED: {FAILING} (exit code 3)\nbroken"
    assert "Error: checks failed" in result.stderr


def test_an_invalid_config_exits_one(in_repo: Path) -> None:
    (in_repo / ".squadron.toml").write_text('"checks.commands" = "pytest"\n')

    result = runner.invoke(app, ["_checks"])

    assert result.exit_code == 1
    assert "checks.commands" in result.stderr
