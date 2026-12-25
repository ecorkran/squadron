"""Fixtures of the tests that start real ``sq`` processes (slice 482)."""

from __future__ import annotations

import os
from collections.abc import Iterator
from pathlib import Path

import pytest

from tests.cli.background.support import (
    Scratch,
    StandInCf,
    StubModel,
    write_home,
    write_pipelines,
)
from tests.conftest import run_test_git


@pytest.fixture
def scratch(temp_git_repo: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Iterator[Scratch]:
    """A project whose ``sq`` processes meet a stub model and a stand-in ``cf``.

    ``HOME`` is the one ``hermetic_environment`` made; the processes inherit it.
    """
    model = StubModel()
    write_home(Path.home(), model)
    write_pipelines(temp_git_repo)
    run_test_git(temp_git_repo, "add", "-A")
    run_test_git(temp_git_repo, "commit", "-q", "-m", "pipelines")
    cf = StandInCf(tmp_path / "bin")
    monkeypatch.setenv("PATH", f"{cf.directory}{os.pathsep}{os.environ['PATH']}")
    monkeypatch.chdir(temp_git_repo)
    made = Scratch(temp_git_repo, model, cf)
    try:
        yield made
    finally:
        made.clean_up()
