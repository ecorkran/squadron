"""Tests for resuming a run in the directory it started in (#398)."""

from __future__ import annotations

import os
from collections.abc import Callable
from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest
import typer
from click.testing import Result
from typer.testing import CliRunner

from squadron.cli.app import app
from squadron.cli.commands.run_directory import enter_run_directory
from squadron.pipeline.executor import ExecutionStatus, PipelineResult
from squadron.pipeline.models import PipelineDefinition, StepConfig
from squadron.pipeline.state import StateManager
from tests.conftest import run_test_git


@pytest.fixture
def state_mgr(tmp_path: Path) -> StateManager:
    return StateManager(runs_dir=tmp_path / "runs")


@pytest.fixture
def shell_dir(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    elsewhere = tmp_path / "other-checkout"
    elsewhere.mkdir()
    monkeypatch.chdir(elsewhere)
    return elsewhere


def _run(state_mgr: StateManager, working_directory: str | None) -> str:
    return state_mgr.init_run("p5", {"slice": "262"}, working_directory=working_directory)


def test_resume_moves_to_the_recorded_directory(
    state_mgr: StateManager,
    shell_dir: Path,
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
) -> None:
    project = tmp_path / "amoeba"
    project.mkdir()
    run_id = _run(state_mgr, str(project))

    enter_run_directory(run_id, state_mgr)

    assert Path.cwd().resolve() == project.resolve()
    assert f"Resuming {run_id} in {project}" in capsys.readouterr().err


def test_resume_in_the_recorded_directory_stays_quiet(
    state_mgr: StateManager, shell_dir: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    run_id = _run(state_mgr, str(shell_dir))

    enter_run_directory(run_id, state_mgr)

    assert Path.cwd().resolve() == shell_dir.resolve()
    assert capsys.readouterr().err == ""


def test_a_recorded_directory_that_is_gone_exits_1(
    state_mgr: StateManager, shell_dir: Path, tmp_path: Path
) -> None:
    run_id = _run(state_mgr, str(tmp_path / "deleted"))

    with pytest.raises(typer.Exit) as exc:
        enter_run_directory(run_id, state_mgr)

    assert exc.value.exit_code == 1
    assert Path.cwd().resolve() == shell_dir.resolve()


def test_a_run_from_before_303_resumes_where_the_shell_is(
    state_mgr: StateManager, shell_dir: Path
) -> None:
    run_id = _run(state_mgr, None)

    enter_run_directory(run_id, state_mgr)

    assert Path.cwd().resolve() == shell_dir.resolve()


def test_an_unknown_run_is_left_to_the_resume_path_to_report(
    state_mgr: StateManager, shell_dir: Path
) -> None:
    enter_run_directory("run-missing", state_mgr)

    assert Path.cwd().resolve() == shell_dir.resolve()


@pytest.mark.parametrize("flag", ["--resume", "--step-done"])
def test_every_resume_entry_enters_the_run_directory(flag: str) -> None:
    cwd = os.getcwd()
    with patch("squadron.cli.commands.run.enter_run_directory", side_effect=typer.Exit(7)) as entered:
        result = CliRunner().invoke(app, ["run", flag, "run-abc"])

    entered.assert_called_once_with("run-abc")
    assert result.exit_code == 7
    assert os.getcwd() == cwd


class TestTheOfferToResumeAPausedRun:
    """A plain ``sq run`` offers only a paused run of this checkout (#474)."""

    def _definition(self, step: str = "tasks") -> PipelineDefinition:
        return PipelineDefinition(
            name="p5",
            description="",
            params={"slice": "required"},
            steps=[StepConfig(step_type="phase", name=step, config={})],
        )

    def _start(
        self,
        state_mgr: StateManager,
        answer: str,
        load: Callable[[str], PipelineDefinition] | None = None,
    ) -> tuple[Result, MagicMock]:
        with (
            patch(
                "squadron.cli.commands.run.load_pipeline",
                side_effect=load or (lambda _name: self._definition()),
            ),
            patch("squadron.cli.commands.run.StateManager", return_value=state_mgr),
            patch("squadron.cli.commands.run._check_cf"),
            patch("squadron.cli.commands.run.sys") as mock_sys,
            patch("squadron.cli.commands.run._run_pipeline_sdk", new_callable=MagicMock) as started,
            patch("squadron.cli.commands.run._locked", side_effect=typer.Exit(7)),
        ):
            mock_sys.stdin.isatty.return_value = True
            result = CliRunner().invoke(app, ["run", "p5", "262"], input=answer)
        return result, started

    def _paused(self, state_mgr: StateManager, directory: Path, root: Path | None = None) -> str:
        run_id = state_mgr.init_run(
            "p5",
            {"slice": "262"},
            working_directory=str(directory),
            project_root=str(root.resolve()) if root is not None else None,
        )
        state_mgr.finalize(run_id, PipelineResult("p5", ExecutionStatus.PAUSED, []))
        return run_id

    def test_a_run_of_another_checkout_is_not_offered(
        self, state_mgr: StateManager, shell_dir: Path, tmp_path: Path
    ) -> None:
        project = tmp_path / "amoeba"
        project.mkdir()
        self._paused(state_mgr, project, project)

        result, started = self._start(state_mgr, "y\n")

        assert "Found a paused run" not in result.output
        started.assert_called_once()
        assert started.call_args.kwargs.get("run_id") is None

    def test_a_run_of_this_checkout_resumes_where_it_started(
        self, state_mgr: StateManager, shell_dir: Path
    ) -> None:
        run_test_git(shell_dir, "init", "-q")
        started_in = shell_dir / "sub"
        started_in.mkdir()
        run_id = self._paused(state_mgr, started_in, shell_dir)

        result, started = self._start(state_mgr, "y\n")

        assert f"Found a paused run ({run_id})" in result.output
        assert started.call_args.kwargs["run_id"] == run_id
        assert Path.cwd().resolve() == started_in.resolve()

    def test_a_run_whose_directory_is_gone_does_not_resume_here(
        self, state_mgr: StateManager, shell_dir: Path, tmp_path: Path
    ) -> None:
        run_id = self._paused(state_mgr, tmp_path / "deleted")

        result, started = self._start(state_mgr, "y\n")

        assert f"Found a paused run ({run_id})" in result.output
        assert result.exit_code == 1
        started.assert_not_called()

    def test_the_step_comes_from_the_pipeline_of_the_run_directory(
        self, state_mgr: StateManager, shell_dir: Path
    ) -> None:
        """Project pipelines are found from the working directory, so the two can differ."""
        run_test_git(shell_dir, "init", "-q")
        started_in = shell_dir / "sub"
        started_in.mkdir()
        self._paused(state_mgr, started_in, shell_dir)

        def load(_name: str) -> PipelineDefinition:
            in_run_directory = Path.cwd().resolve() == started_in.resolve()
            return self._definition("override" if in_run_directory else "tasks")

        _, started = self._start(state_mgr, "y\n", load)

        assert started.call_args.kwargs["from_step"] == "override"

    def test_a_run_with_nothing_left_does_not_move_the_new_one(
        self, state_mgr: StateManager, shell_dir: Path
    ) -> None:
        run_test_git(shell_dir, "init", "-q")
        started_in = shell_dir / "sub"
        started_in.mkdir()
        self._paused(state_mgr, started_in, shell_dir)

        with patch.object(state_mgr, "first_unfinished_step", return_value=None):
            _, started = self._start(state_mgr, "y\n")

        assert started.call_args.kwargs.get("run_id") is None
        assert Path.cwd().resolve() == shell_dir.resolve()
