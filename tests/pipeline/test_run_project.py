"""Which checkout a run belongs to (slice 481 D7)."""

from __future__ import annotations

import asyncio
import json
import logging
from pathlib import Path
from unittest.mock import patch

import pytest

from squadron.cli.commands.run import _handle_prompt_only_init, _run_pipeline
from squadron.pipeline.executor import ExecutionStatus
from squadron.pipeline.run_project import run_checkout_root
from squadron.pipeline.state import RunState, StateManager
from tests.pipeline.pause_support import (
    PIPELINE,
    WORK_STEP,
    action,
    asked_result,
    single,
    write_definition,
)


@pytest.fixture
def sm(tmp_path: Path) -> StateManager:
    return StateManager(runs_dir=tmp_path / "runs")


def _state(sm: StateManager, directory: Path | None, root: Path | None = None) -> RunState:
    run_id = sm.init_run(
        PIPELINE,
        {},
        working_directory=str(directory) if directory is not None else None,
        project_root=str(root) if root is not None else None,
    )
    return sm.load(run_id)


def _no_lookup(directory: Path) -> Path | None:
    raise AssertionError(f"looked up {directory}")


def test_a_recorded_root_wins_even_when_its_directory_is_gone(sm: StateManager, tmp_path: Path) -> None:
    root = tmp_path / "gone"

    assert run_checkout_root(_state(sm, root / "sub", root), _no_lookup) == root


def test_an_older_record_is_looked_up_from_its_directory(sm: StateManager, temp_git_repo: Path) -> None:
    directory = temp_git_repo / "sub"
    directory.mkdir()

    assert run_checkout_root(_state(sm, directory)) == temp_git_repo.resolve()


def test_an_older_record_without_a_directory_cannot_be_placed(sm: StateManager, tmp_path: Path) -> None:
    assert run_checkout_root(_state(sm, tmp_path / "gone"), _no_lookup) is None
    assert run_checkout_root(_state(sm, None), _no_lookup) is None


def test_a_file_without_the_key_reads_as_none(sm: StateManager, tmp_path: Path) -> None:
    run_id = _state(sm, tmp_path, tmp_path).run_id
    path = sm.runs_dir / f"{run_id}.json"
    raw = json.loads(path.read_text())
    del raw["project_root"]
    path.write_text(json.dumps(raw))

    assert sm.load(run_id).project_root is None


# -- what a new run records ---------------------------------------------------------------


@pytest.fixture
def started_in(temp_git_repo: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """A subdirectory of a checkout that holds the test pipeline; the current directory."""
    directory = temp_git_repo / "sub"
    directory.mkdir()
    write_definition(directory, single(WORK_STEP, "work"))
    monkeypatch.chdir(directory)
    return directory


def _run(sm: StateManager, run_id: str | None = None) -> RunState:
    """Start a run in the current directory, or resume *run_id*, up to its pause."""
    with patch("squadron.cli.commands.run._check_cf"):
        result = asyncio.run(
            _run_pipeline(
                PIPELINE,
                {},
                runs_dir=sm.runs_dir,
                run_id=run_id,
                _action_registry={"work": action([asked_result()])},
            )
        )
    assert result.run_id is not None
    state = sm.load(result.run_id)
    assert state.status == ExecutionStatus.PAUSED.value
    return state


def test_a_run_records_the_root_of_its_checkout(
    sm: StateManager, started_in: Path, temp_git_repo: Path
) -> None:
    assert _run(sm).project_root == str(temp_git_repo.resolve())


def test_a_prompt_only_run_records_the_root_of_its_checkout(
    started_in: Path, temp_git_repo: Path
) -> None:
    with patch("squadron.cli.commands.run._render_prompt_only_step"):
        _handle_prompt_only_init(PIPELINE, None, None, None)

    (run,) = StateManager().list_runs()
    assert run.project_root == str(temp_git_repo.resolve())


def test_a_resume_from_another_directory_keeps_the_root(
    sm: StateManager, started_in: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    first = _run(sm)
    elsewhere = tmp_path / "elsewhere"
    elsewhere.mkdir()
    write_definition(elsewhere, single(WORK_STEP, "work"))
    monkeypatch.chdir(elsewhere)

    assert _run(sm, first.run_id).project_root == first.project_root


def test_without_git_a_run_records_no_root_and_warns(
    sm: StateManager,
    started_in: Path,
    monkeypatch: pytest.MonkeyPatch,
    caplog: pytest.LogCaptureFixture,
) -> None:
    monkeypatch.setenv("PATH", "")

    with caplog.at_level(logging.WARNING, logger="squadron.pipeline.run_project"):
        state = _run(sm)

    assert state.project_root is None
    assert "git cannot be run" in caplog.text
