"""Fixtures of the MCP server's tests (slice 483)."""

from __future__ import annotations

import shlex
import sys
from collections.abc import Iterator
from pathlib import Path

import pytest

from tests.cli.background.support import SQ, Scratch, scratch_project
from tests.conftest import run_test_git
from tests.mcp_server.support import RecordedSq, make_decoy, save_review_file


@pytest.fixture(autouse=True)
def decoy(tmp_path_factory: pytest.TempPathFactory, monkeypatch: pytest.MonkeyPatch) -> Path:
    """The server's own current directory, whose contents no tool may use."""
    project = make_decoy(tmp_path_factory.mktemp("elsewhere"))
    monkeypatch.chdir(project)
    return project


@pytest.fixture
def scratch(
    decoy: Path, temp_git_repo: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> Iterator[Scratch]:
    """482's project for real ``sq`` processes. The current directory stays the decoy."""
    with scratch_project(temp_git_repo, tmp_path / "bin", monkeypatch) as made:
        monkeypatch.chdir(decoy)
        yield made


@pytest.fixture
def reviewed_project(scratch: Scratch) -> Path:
    """The scratch project with an identity and a saved review of one finding."""
    run_test_git(scratch.project, "remote", "add", "origin", "https://example.com/a/b.git")
    save_review_file(scratch.project)
    return scratch.project


@pytest.fixture
def recorded_sq(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> RecordedSq:
    """The real ``sq`` for the server, through a script that keeps its arguments and output."""
    directory = tmp_path / "recorded-sq"
    directory.mkdir()
    script = directory / "sq"
    script.write_text(
        f"#!/bin/sh\nhere={shlex.quote(str(directory))}\n"
        'printf "%s\\0" "$@" > "$here/arguments"\n'
        f'{shlex.quote(str(SQ))} "$@" > "$here/output"\n'
        'code=$?; cat "$here/output"; exit $code\n'
    )
    script.chmod(0o755)
    monkeypatch.setattr(sys, "executable", str(directory / "python"))
    return RecordedSq(directory)
