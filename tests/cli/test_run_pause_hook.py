"""``sq run`` starts the on-pause command only for a paused run (#302)."""

from __future__ import annotations

from pathlib import Path
from unittest.mock import patch

import pytest
import typer

from squadron.cli.commands.run import _finish_run
from squadron.pipeline.executor import ExecutionStatus, PipelineResult
from squadron.pipeline.pause_kind import CheckpointKind
from squadron.pipeline.state import StateManager
from tests.pipeline.pause_support import PIPELINE, begin_run, paused_run

_START = "squadron.cli.commands.run.start_pause_command"


@pytest.fixture
def sm(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> StateManager:
    """The state manager ``sq run`` makes itself (HOME is a per-test directory)."""
    monkeypatch.chdir(tmp_path)
    return StateManager()


def _ended(sm: StateManager, status: ExecutionStatus) -> PipelineResult:
    """The result of a run that ended with *status*, and its saved state."""
    if status == ExecutionStatus.PAUSED:
        run_id, _ = paused_run(sm, CheckpointKind.OTHER)
        return PipelineResult(PIPELINE, status, [], run_id=run_id)
    run_id = begin_run(sm)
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
