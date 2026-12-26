"""--resume refuses a run still owned by a live process and takes over an orphaned one (#195)."""

from __future__ import annotations

from pathlib import Path
from unittest.mock import patch

import pytest
import typer
from typer.testing import CliRunner

from squadron.cli.app import app
from squadron.cli.commands.run import _refuse_live_run  # pyright: ignore[reportPrivateUsage]
from squadron.pipeline.executor import ExecutionStatus, PipelineResult
from squadron.pipeline.owned_record import RUNNING_STATUS, RunOwner
from squadron.pipeline.run_claim import claim_lock
from squadron.pipeline.state import StateManager
from tests.pipeline.liveness_support import exited_pid
from tests.pipeline.pause_support import PIPELINE, WORK_STEP, plain_pause, single, write_definition


@pytest.fixture
def manager(tmp_path: Path) -> StateManager:
    return StateManager(runs_dir=tmp_path)


def test_a_live_run_exits_1_naming_its_owner(
    manager: StateManager, capsys: pytest.CaptureFixture[str]
) -> None:
    owner = RunOwner.current(30)
    state = manager.load(manager.init_run("p", {}, owner=owner))

    with pytest.raises(typer.Exit) as exc_info:
        _refuse_live_run(state)

    assert exc_info.value.exit_code == 1
    assert f"still running under pid {owner.pid}" in capsys.readouterr().out


def test_an_orphaned_run_resumes(manager: StateManager) -> None:
    dead = RunOwner.current(30).model_copy(update={"pid": exited_pid()})
    state = manager.load(manager.init_run("p", {}, owner=dead))

    _refuse_live_run(state)


def test_a_failed_run_resumes(manager: StateManager) -> None:
    run_id = manager.init_run("p", {}, owner=RunOwner.current(30))
    failed = PipelineResult(pipeline_name="p", status=ExecutionStatus.FAILED, step_results=[])
    manager.finalize(run_id, failed)

    _refuse_live_run(manager.load(run_id))


# -- another resume claims the run after the check (slice 482 D8) ---------------------------


@pytest.fixture
def paused(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> tuple[StateManager, str]:
    """A paused run of a project pipeline in the current directory, as ``sq run`` finds it."""
    monkeypatch.chdir(tmp_path)
    write_definition(tmp_path, single(WORK_STEP, "work"))
    manager = StateManager()
    run_id = manager.init_run(PIPELINE, {}, working_directory=str(tmp_path))
    manager.record_step_completed(run_id, plain_pause(WORK_STEP))
    return manager, run_id


def _resume(run_id: str) -> str:
    with patch("squadron.cli.commands.run._check_cf"):
        result = CliRunner().invoke(app, ["run", "--resume", run_id])
    assert result.exit_code == 1, result.output
    assert isinstance(result.exception, SystemExit)  # an exit, not an error that got out
    return result.output


def test_a_claim_refused_for_its_owner_prints_one_error(paused: tuple[StateManager, str]) -> None:
    manager, run_id = paused
    owner = RunOwner.current(30)

    def claimed_meanwhile(*_: object) -> None:
        manager.claim(run_id, owner)

    with patch("squadron.cli.commands.run._refuse_live_run", claimed_meanwhile):
        output = _resume(run_id)

    assert output.count("Error") == 1 and "Traceback" not in output
    assert f"is still running under pid {owner.pid}" in " ".join(output.split())
    state = manager.load(run_id)
    assert (state.status, state.owner) == (RUNNING_STATUS, owner)


def test_a_claim_refused_for_the_lock_prints_one_error(paused: tuple[StateManager, str]) -> None:
    manager, run_id = paused
    before = manager.load(run_id)

    with claim_lock(manager.runs_dir, run_id):
        output = _resume(run_id)

    assert output.count("Error") == 1 and "Traceback" not in output
    assert "another resume is claiming a run" in " ".join(output.split())
    assert manager.load(run_id) == before
