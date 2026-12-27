"""``sq overview`` prints the page for agents unchanged, and ``sq --help`` names it."""

from __future__ import annotations

import os
import subprocess
import sys
import tomllib
from pathlib import Path

import pytest
import typer
from typer.core import TyperGroup
from typer.main import get_command
from typer.testing import CliRunner

from squadron import bundled
from squadron.cli.app import app
from squadron.cli.commands.overview import OVERVIEW_PAGE
from tests.plain_output import unstyle

_REPO_ROOT = Path(__file__).resolve().parents[2]
_PAGE = _REPO_ROOT / OVERVIEW_PAGE


def test_prints_the_page_byte_for_byte() -> None:
    result = CliRunner().invoke(app, ["overview"])
    assert result.exit_code == 0
    assert result.stdout_bytes == _PAGE.read_bytes()


def test_a_narrow_terminal_and_a_pipe_change_nothing() -> None:
    result = subprocess.run(
        [sys.executable, "-c", "from squadron.cli.app import app; app()", "overview"],
        capture_output=True,
        env={**os.environ, "COLUMNS": "40"},
        check=True,
    )
    assert result.stdout == _PAGE.read_bytes()


def test_a_missing_page_is_an_error(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    package = tmp_path / "src" / "squadron"
    monkeypatch.setattr(bundled, "_package_root", lambda: package)
    result = CliRunner().invoke(app, ["overview"])
    assert result.exit_code == 1
    assert OVERVIEW_PAGE in result.stderr
    assert result.stdout_bytes == b""


def test_the_top_level_help_names_the_command() -> None:
    result = CliRunner().invoke(app, ["--help"])
    assert result.exit_code == 0
    assert "sq overview" in " ".join(unstyle(result.output).split())


def test_overview_heads_the_command_list() -> None:
    group = get_command(app)
    assert isinstance(group, TyperGroup)
    assert group.list_commands(typer.Context(group))[0] == "overview"


def test_the_wheel_ships_the_page() -> None:
    config = tomllib.loads((_REPO_ROOT / "pyproject.toml").read_text(encoding="utf-8"))
    shipped = config["tool"]["hatch"]["build"]["targets"]["wheel"]["force-include"]
    assert shipped[OVERVIEW_PAGE] == f"squadron/{OVERVIEW_PAGE}"
    assert _PAGE.is_file()
