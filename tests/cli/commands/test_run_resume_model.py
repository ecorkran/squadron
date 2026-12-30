"""The model of a resume (#429): ``--model`` replaces the run's own, and the run keeps it."""

from __future__ import annotations

import json
from pathlib import Path
from unittest.mock import AsyncMock, patch

import pytest
from typer.testing import CliRunner

from squadron.cli.app import app
from squadron.cli.commands.run import _resume_question  # pyright: ignore[reportPrivateUsage]
from squadron.pipeline.executor import ExecutionStatus, PipelineResult
from squadron.pipeline.owned_record import RunOwner
from squadron.pipeline.state import ExecutionMode, StateManager

_PIPELINE = """\
description: d
params:
  model: haiku
steps:
  - dispatch:
      name: ask
      model: "{model}"
      prompt: hello
"""
_RUN = "run-1"


@pytest.fixture
def manager(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> StateManager:
    directory = tmp_path / "project-documents" / "user" / "pipelines"
    directory.mkdir(parents=True)
    (directory / "asks.yaml").write_text(_PIPELINE, encoding="utf-8")
    monkeypatch.chdir(tmp_path)
    return StateManager()


def _record(manager: StateManager, mode: ExecutionMode = ExecutionMode.SDK) -> None:
    manager.init_run(
        "asks", {"model": "haiku"}, _RUN, execution_mode=mode, working_directory=str(Path.cwd())
    )


def _next_model(*arguments: str) -> object:
    result = CliRunner().invoke(app, ["run", "--prompt-only", "--next", "--resume", _RUN, *arguments])
    assert result.exit_code == 0, result.output
    return json.loads(result.stdout)["actions"][0]["model"]


def test_a_resume_gives_its_model_to_the_model_param(manager: StateManager) -> None:
    _record(manager)
    manager.finalize(_RUN, PipelineResult("asks", ExecutionStatus.FAILED, []))
    done = PipelineResult("asks", ExecutionStatus.COMPLETED, [])
    body = AsyncMock(return_value=done)
    with patch("squadron.cli.commands.run._run_pipeline_sdk", body):
        assert CliRunner().invoke(app, ["run", "--resume", _RUN, "--model", "sonnet"]).exit_code == 0
        assert CliRunner().invoke(app, ["run", "--resume", _RUN]).exit_code == 0
    given = [(call.args[1]["model"], call.kwargs["model_override"]) for call in body.await_args_list]
    # The second resume is of a run that the first never claimed, so it has its first model.
    assert given == [("sonnet", "sonnet"), ("haiku", "haiku")]


def test_prompt_only_steps_use_the_model_and_later_ones_keep_it(manager: StateManager) -> None:
    _record(manager, ExecutionMode.PROMPT_ONLY)
    first = _next_model()
    other = _next_model("--model", "sonnet")
    assert other != first
    assert _next_model() == other
    assert _next_model("--model", "haiku") == first
    assert _next_model() == first


def test_a_model_that_cannot_be_resolved_does_not_stay(manager: StateManager) -> None:
    _record(manager, ExecutionMode.PROMPT_ONLY)
    first = _next_model()
    command = ["run", "--prompt-only", "--next", "--resume", _RUN, "--model", "pool:nosuch"]
    assert CliRunner().invoke(app, command).exit_code == 1
    assert _next_model() == first


def test_the_claim_records_the_model_and_the_params_stay(manager: StateManager) -> None:
    _record(manager)
    manager.finalize(_RUN, PipelineResult("asks", ExecutionStatus.PAUSED, []))
    manager.claim(_RUN, RunOwner.current(30), model="sonnet")
    state = manager.load(_RUN)
    assert state.resume_params() == {"model": "sonnet"}
    assert state.resume_params("opus") == {"model": "opus"}
    # The params say what was started: the same command must still find the paused run.
    assert state.params == {"model": "haiku"}


def test_an_older_record_has_no_model_of_a_resume(manager: StateManager) -> None:
    _record(manager)
    path = manager.runs_dir / f"{_RUN}.json"
    record = json.loads(path.read_text())
    record.pop("resume_model", None)
    path.write_text(json.dumps(record))
    assert manager.load(_RUN).resume_params() == {"model": "haiku"}


def test_the_kept_model_is_shown(manager: StateManager) -> None:
    _record(manager)
    status = ["run", "--status", _RUN]
    assert "set by a resume" not in CliRunner().invoke(app, status).output
    manager.record_resume_model(_RUN, "sonnet")
    assert "sonnet (set by a resume)" in CliRunner().invoke(app, status).output
    state = manager.load(_RUN)
    assert "Resume on sonnet, the model of its last resume?" in _resume_question(state, None)
    assert _resume_question(state, "opus").endswith(" Resume?")


@pytest.mark.parametrize("mode", [["--prompt-only", "--next"], []], ids=["next", "plain"])
def test_an_empty_model_is_refused(manager: StateManager, mode: list[str]) -> None:
    _record(manager)
    result = CliRunner().invoke(app, ["run", *mode, "--resume", _RUN, "--model", ""])
    assert result.exit_code == 2
    assert "--model needs a model alias" in result.output
    assert manager.load(_RUN).resume_model is None
