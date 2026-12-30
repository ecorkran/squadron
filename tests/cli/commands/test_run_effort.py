"""``sq run`` with an ``effort`` param: refused before a run exists, or kept (slice 958 D2, D4)."""

from __future__ import annotations

import json
from pathlib import Path
from unittest.mock import AsyncMock, patch

import pytest
from typer.testing import CliRunner, Result

from squadron.cli.app import app
from squadron.pipeline.executor import ExecutionStatus, PipelineResult
from squadron.pipeline.state import ExecutionMode, StateManager

_RUN = "run-1"
_ASKS = """\
description: d
params:
  model: minimax4
  effort: ""
steps:
  - dispatch:
      name: ask
      model: "{model}"
      effort: "{effort}"
      prompt: hello
"""
_PLAIN = """\
description: d
params:
  model: minimax4
steps:
  - dispatch:
      name: ask
      model: "{model}"
      prompt: hello
"""
_NO_MODEL = """\
description: d
steps:
  - dispatch:
      name: ask
      effort: low
      prompt: hello
"""


@pytest.fixture
def manager(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> StateManager:
    directory = tmp_path / "project-documents" / "user" / "pipelines"
    directory.mkdir(parents=True)
    for name, text in {"asks": _ASKS, "plain": _PLAIN, "no-model": _NO_MODEL}.items():
        (directory / f"{name}.yaml").write_text(text, encoding="utf-8")
    monkeypatch.chdir(tmp_path)
    return StateManager()


def _sq(*arguments: str) -> Result:
    return CliRunner().invoke(app, ["run", *arguments])


def _paused(manager: StateManager, mode: ExecutionMode = ExecutionMode.SDK) -> None:
    params: dict[str, object] = {"model": "minimax4", "effort": "low"}
    manager.init_run("asks", params, _RUN, execution_mode=mode, working_directory=str(Path.cwd()))
    manager.finalize(_RUN, PipelineResult("asks", ExecutionStatus.PAUSED, []))


@pytest.mark.parametrize("mode", [["--dry-run"], ["--explain"], ["--prompt-only"], []])
def test_an_unknown_level_is_refused_before_a_run_exists(
    manager: StateManager, mode: list[str]
) -> None:
    result = _sq("asks", *mode, "-p", "effort=hgh")

    assert result.exit_code == 1
    shown = " ".join(result.output.split())
    assert "unknown effort 'hgh'; valid: none, low, medium, high, xhigh" in shown
    assert manager.list_runs() == []


@pytest.mark.parametrize("mode", [["--dry-run"], ["--prompt-only"], []])
def test_an_effort_param_the_pipeline_lacks_is_refused(manager: StateManager, mode: list[str]) -> None:
    result = _sq("plain", *mode, "-p", "effort=low")

    assert result.exit_code == 1
    assert "pipeline 'plain' has no 'effort' param" in " ".join(result.output.split())
    assert manager.list_runs() == []


def test_a_shipped_pipeline_takes_no_effort_param(manager: StateManager) -> None:
    result = _sq("P6", "958", "--dry-run", "-p", "effort=low", "--model", "minimax4")
    assert result.exit_code == 1
    assert "has no 'effort' param" in " ".join(result.output.split())


@pytest.mark.parametrize("mode", [[], ["--prompt-only", "--next"]], ids=["plain", "next"])
def test_a_resume_refuses_an_effort_param(manager: StateManager, mode: list[str]) -> None:
    _paused(manager, ExecutionMode.PROMPT_ONLY if mode else ExecutionMode.SDK)
    before = manager.load(_RUN)

    result = _sq(*mode, "--resume", _RUN, "-p", "effort=high")

    assert result.exit_code == 1
    assert "the run keeps the level it was started with" in " ".join(result.output.split())
    assert manager.load(_RUN) == before


def test_an_item_resume_applies_the_param(manager: StateManager) -> None:
    """``--item`` reads ``-p``, so the plain resume's refusal is not for it."""
    _paused(manager)
    arguments = ["--resume", _RUN, "--item", "1", "--decision", "retry", "-p", "effort=high"]
    assert "the run keeps the level" not in " ".join(_sq(*arguments).output.split())


def test_a_resume_uses_the_stored_level(manager: StateManager) -> None:
    _paused(manager)
    done = AsyncMock(return_value=PipelineResult("asks", ExecutionStatus.COMPLETED, []))
    with patch("squadron.cli.commands.run._run_pipeline_sdk", done):
        assert _sq("--resume", _RUN).exit_code == 0
    assert done.await_args is not None
    assert done.await_args.args[1]["effort"] == "low"


def test_a_prompt_only_command_carries_the_level(manager: StateManager) -> None:
    result = _sq("asks", "--prompt-only", "-p", "effort=low")
    assert result.exit_code == 0, result.output
    assert "--effort low" in json.loads(result.stdout)["actions"][0]["command"]


@pytest.mark.parametrize("arguments", [["asks", "-p", "effort=low", "--model", "sonnet"], ["no-model"]])
def test_prompt_only_refuses_a_level_in_the_users_session(
    manager: StateManager, arguments: list[str]
) -> None:
    result = _sq(*arguments, "--prompt-only")

    assert result.exit_code == 1
    assert "in prompt-only mode" in " ".join(result.output.split())
    assert manager.list_runs() == []


def test_a_prompt_only_run_resumed_on_a_model_without_levels_fails_the_step(
    manager: StateManager,
) -> None:
    """This path does not classify, so the action itself refuses the level (D4)."""
    _paused(manager, ExecutionMode.PROMPT_ONLY)

    result = _sq("--resume", _RUN, "--model", "gemma4")

    assert result.exit_code == 1
    assert "does not know which effort levels gemma4" in " ".join(result.output.split())
    assert "Traceback" not in result.output
    assert manager.load(_RUN).status == ExecutionStatus.FAILED
