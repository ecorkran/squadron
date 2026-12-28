"""``sq run`` starts the on-pause command only for a paused run (#302), and saves with the
pause whether it is left to the command (slice 481 D6, #451)."""

from __future__ import annotations

import asyncio
import json
import logging
from collections.abc import Callable, Iterator
from contextlib import contextmanager
from pathlib import Path
from typing import Any
from unittest.mock import AsyncMock, MagicMock, patch

import pytest
import typer
from typer.testing import CliRunner

from squadron.cli.app import app
from squadron.cli.commands.run import _finish_run, _run_pipeline
from squadron.config.keys import ON_PAUSE_COMMAND_KEY, ON_PAUSE_KINDS_KEY
from squadron.config.manager import project_config_path, set_config
from squadron.pipeline.batch_report import FlagKind
from squadron.pipeline.executor import ExecutionStatus, PipelineResult, execute_pipeline
from squadron.pipeline.pause_hook import command_takes_pause, start_pause_command
from squadron.pipeline.state import RunState, StateManager
from tests.pipeline.item_resume_support import make_project, ok_action
from tests.pipeline.pause_support import (
    PIPELINE,
    WORK_STEP,
    action,
    asked_result,
    begin_run,
    plain_pause,
    single,
    write_definition,
)

_RUN = "squadron.cli.commands.run"
_START = f"{_RUN}.start_pause_command"
_COMMAND = "answer-the-pause"

runner = CliRunner()


@pytest.fixture
def sm(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> StateManager:
    """The state manager ``sq run`` makes itself (HOME is a per-test directory)."""
    monkeypatch.chdir(tmp_path)
    return StateManager()


def _ended(sm: StateManager, status: ExecutionStatus) -> PipelineResult:
    """The result of a run that ended with *status*, and its saved state."""
    run_id = begin_run(sm)
    if status == ExecutionStatus.PAUSED:
        sm.record_step_completed(run_id, plain_pause(WORK_STEP), lambda _: False)
    result = PipelineResult(PIPELINE, status, [], run_id=run_id)
    sm.finalize(run_id, result)
    return result


def _finish(result: PipelineResult, pause_hook: bool) -> int:
    with pytest.raises(typer.Exit) as exit_info:
        _finish_run(result, pause_hook)
    return exit_info.value.exit_code


@pytest.mark.parametrize(
    ("status", "pause_hook", "starts", "exit_code"),
    [
        (ExecutionStatus.PAUSED, True, True, 0),
        (ExecutionStatus.PAUSED, False, False, 0),
        (ExecutionStatus.COMPLETED, True, False, 0),
        (ExecutionStatus.FAILED, True, False, 1),
    ],
)
def test_hook_fires_only_for_paused_runs(
    sm: StateManager, status: ExecutionStatus, pause_hook: bool, starts: bool, exit_code: int
) -> None:
    result = _ended(sm, status)

    with patch(_START) as start:
        assert _finish(result, pause_hook) == exit_code

    assert start.called is starts


def test_a_result_without_a_run_id_starts_nothing(
    sm: StateManager, capsys: pytest.CaptureFixture[str]
) -> None:
    with patch(_START) as start:
        assert _finish(PipelineResult(PIPELINE, ExecutionStatus.PAUSED, []), True) == 0

    assert not start.called
    captured = capsys.readouterr()
    assert "sq run --resume" not in captured.out
    assert captured.err == ""


# -- what is saved with the pause (slice 481 D6) ------------------------------------------


@pytest.fixture
def pausing_pipeline(sm: StateManager) -> Iterator[str]:
    """A project pipeline of the current directory whose one step asks a question."""
    write_definition(Path.cwd(), single(WORK_STEP, "work"))
    with patch(f"{_RUN}._check_cf"):
        yield PIPELINE


@contextmanager
def _actions(registry: dict[str, object]) -> Iterator[None]:
    """``sq run`` executes its pipeline with the actions of *registry*."""

    async def execute(*args: Any, **kwargs: Any) -> PipelineResult:
        kwargs["_action_registry"] = registry
        return await execute_pipeline(*args, **kwargs)

    with patch(f"{_RUN}.execute_pipeline", execute):
        yield


def _asking() -> dict[str, object]:
    return {"work": action([asked_result()])}


def _configure(command: str = _COMMAND) -> None:
    set_config(ON_PAUSE_COMMAND_KEY, command, project=True, cwd=str(Path.cwd()))


def _run_until_pause(pipeline: str) -> PipelineResult:
    return asyncio.run(_run_pipeline(pipeline, {}, _action_registry=_asking(), pause_hook=True))


def _saved_flag(sm: StateManager, run_id: str) -> bool | None:
    state = sm.load(run_id)
    assert state.status == ExecutionStatus.PAUSED.value
    assert state.checkpoint is not None
    return state.checkpoint.has_pause_command


def _only_run_id(sm: StateManager) -> str:
    (run,) = sm.list_runs()
    return run.run_id


def _record_writes(monkeypatch: pytest.MonkeyPatch) -> list[dict[str, Any]]:
    """Every state document that is written from now on."""
    written: list[dict[str, Any]] = []
    write: Callable[[StateManager, Path, str], None] = StateManager._write_atomic

    def record(self: StateManager, path: Path, data: str) -> None:
        written.append(json.loads(data))
        write(self, path, data)

    monkeypatch.setattr(StateManager, "_write_atomic", record)
    return written


def test_no_write_shows_the_pause_without_the_flag(
    sm: StateManager, pausing_pipeline: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    _configure()
    written = _record_writes(monkeypatch)

    _run_until_pause(pausing_pipeline)

    paused = [doc for doc in written if doc["status"] == ExecutionStatus.PAUSED.value]
    assert paused
    assert all(doc["checkpoint"]["has_pause_command"] is True for doc in paused)


def test_a_broken_config_saves_the_pause_without_a_command(
    sm: StateManager, pausing_pipeline: str, caplog: pytest.LogCaptureFixture
) -> None:
    def break_config_and_check(cwd: str, state: RunState) -> bool:
        # Broken only now: the events around the action read the same file.
        project_config_path(cwd).write_text("not = = toml")
        return command_takes_pause(cwd, state)

    with (
        caplog.at_level(logging.WARNING, logger="squadron.pipeline.pause_hook"),
        patch(f"{_RUN}.command_takes_pause", break_config_and_check),
    ):
        result = _run_until_pause(pausing_pipeline)

    assert result.run_id is not None and _saved_flag(sm, result.run_id) is False
    assert ON_PAUSE_COMMAND_KEY in caplog.text


@pytest.mark.parametrize(("options", "starts"), [([], True), (["--no-pause-hook"], False)])
def test_a_fresh_run_saves_whether_its_pause_starts_the_command(
    sm: StateManager, pausing_pipeline: str, options: list[str], starts: bool
) -> None:
    _configure()

    with _actions(_asking()), patch(_START) as start:
        result = runner.invoke(app, ["run", pausing_pipeline, *options])

    assert result.exit_code == 0, result.output
    assert _saved_flag(sm, _only_run_id(sm)) is starts
    assert start.called is starts


def test_a_resumed_run_that_pauses_again_starts_the_command(
    sm: StateManager, pausing_pipeline: str
) -> None:
    with _actions(_asking()):
        runner.invoke(app, ["run", pausing_pipeline])
    run_id = _only_run_id(sm)
    assert _saved_flag(sm, run_id) is False
    _configure()

    with _actions(_asking()), patch(_START) as start:
        result = runner.invoke(app, ["run", "--resume", run_id])

    assert result.exit_code == 0, result.output
    assert _saved_flag(sm, run_id) is True
    start.assert_called_once_with(run_id, str(Path.cwd()))


def test_a_command_that_does_not_exist_leaves_the_saved_pause_alone(
    sm: StateManager,
    pausing_pipeline: str,
    monkeypatch: pytest.MonkeyPatch,
    caplog: pytest.LogCaptureFixture,
) -> None:
    _configure("/no/such/binary-481")
    result = _run_until_pause(pausing_pipeline)
    written = _record_writes(monkeypatch)

    with (
        caplog.at_level(logging.WARNING, logger="squadron.pipeline.pause_hook"),
        patch(_START, side_effect=start_pause_command) as start,
    ):
        assert _finish(result, True) == 0

    start.assert_called_once()
    assert "/no/such/binary-481" in caplog.text
    assert written == []
    assert result.run_id is not None and _saved_flag(sm, result.run_id) is True


def test_the_command_starts_for_a_pause_that_is_not_its_own(
    sm: StateManager, pausing_pipeline: str
) -> None:
    """One that only notifies sees every pause; the flag says that this one is not its own."""
    _configure()
    set_config(ON_PAUSE_KINDS_KEY, "awaits_human", project=True, cwd=str(Path.cwd()))

    with _actions(_asking()), patch(_START) as start:
        result = runner.invoke(app, ["run", pausing_pipeline])

    assert result.exit_code == 0, result.output
    run_id = _only_run_id(sm)
    assert _saved_flag(sm, run_id) is False
    start.assert_called_once_with(run_id, str(Path.cwd()))


def test_an_item_that_pauses_starts_no_command(
    temp_git_repo: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.chdir(temp_git_repo)
    # The user's config: a project one would leave the working tree dirty.
    set_config(ON_PAUSE_COMMAND_KEY, _COMMAND)
    sm = StateManager()
    project = make_project(temp_git_repo, sm.runs_dir)
    written = _record_writes(monkeypatch)
    dispatch = MagicMock()
    dispatch.execute = AsyncMock(return_value=asked_result())
    registry: dict[str, object] = {
        name: ok_action(name) for name in ("branch", "review", "cf-op", "commit", "devlog", "summary")
    }
    registry |= {"dispatch": dispatch, "checkpoint": ok_action("checkpoint")}

    with (
        _actions(registry),
        patch(f"{_RUN}._check_cf"),
        patch(f"{_RUN}.ContextForgeClient", return_value=project.cf),
        patch(f"{_RUN}_item.ContextForgeClient", return_value=project.cf),
        patch(_START) as start,
    ):
        result = runner.invoke(
            app, ["run", "--resume", project.run_id, "--item", "404", "--decision", "retry"]
        )

    assert project.record("404").flag_kind == FlagKind.PAUSED, result.output
    start.assert_not_called()
    pauses = [doc["checkpoint"] for doc in written if doc["checkpoint"] is not None]
    assert pauses
    assert all(pause["has_pause_command"] is False for pause in pauses)
