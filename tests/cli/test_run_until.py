"""``sq run --until STEP`` on dry, fresh and resumed runs (slice 428 Task 6, D5)."""

from __future__ import annotations

import io
from collections.abc import Iterator
from pathlib import Path
from typing import Any
from unittest.mock import AsyncMock, MagicMock, patch

import click
import pytest
from click.testing import Result
from typer.testing import CliRunner

from squadron.cli.app import app
from squadron.cli.commands.run import _load_run_definition
from squadron.pipeline.control_params import RUN_UNTIL
from squadron.pipeline.executor import ExecutionStatus, PipelineResult, execute_pipeline
from squadron.pipeline.models import ActionResult
from squadron.pipeline.state import StateManager
from tests.conftest import run_test_git
from tests.pipeline.conftest import phase_artifact_cf_client

runner = CliRunner()

COMMIT_SHA = "abc1234"
UNTIL_STEPS = ["branch-0", "implement-1", "close-out", "revise-code"]
LATER_STEPS = ("devlog-4", "branch-5", "summary-6")


def _text(result: Result) -> str:
    # Typer forces colour in CI, so strip styling and normalise wrapping before matching.
    return " ".join(click.unstyle(result.output).split())


def _ok(action_type: str, **outputs: object) -> ActionResult:
    return ActionResult(success=True, action_type=action_type, outputs=dict(outputs))


def _review(verdict: str) -> ActionResult:
    return ActionResult(success=True, action_type="review", outputs={}, verdict=verdict)


class _Harness:
    """Fake actions for every P6 action type; each is an AsyncMock the tests can script."""

    def __init__(self) -> None:
        self.branch = AsyncMock(return_value=_ok("branch"))
        self.cf_op = AsyncMock(return_value=_ok("cf-op"))
        self.dispatch = AsyncMock(return_value=_ok("dispatch"))
        self.commit = AsyncMock(return_value=_ok("commit", committed=True, sha=COMMIT_SHA))
        self.review = AsyncMock(return_value=_review("PASS"))
        self.devlog = AsyncMock(return_value=_ok("devlog"))
        self.summary = AsyncMock(return_value=_ok("summary"))

    def registry(self) -> dict[str, object]:
        def action(execute: AsyncMock) -> MagicMock:
            mock = MagicMock()
            mock.execute = execute
            return mock

        return {
            "branch": action(self.branch),
            "cf-op": action(self.cf_op),
            "dispatch": action(self.dispatch),
            "commit": action(self.commit),
            "review": action(self.review),
            "checkpoint": action(self.cf_op),
            "devlog": action(self.devlog),
            "summary": action(self.summary),
        }

    def later_steps_ran(self) -> bool:
        return any(m.await_count for m in (self.devlog, self.summary))


@pytest.fixture
def harness() -> Iterator[_Harness]:
    fakes = _Harness()
    real_execute = execute_pipeline

    async def execute_with_fakes(*args: Any, **kwargs: Any) -> PipelineResult:
        kwargs["_action_registry"] = fakes.registry()
        return await real_execute(*args, **kwargs)

    cf_client = phase_artifact_cf_client(7, "7-slice.x.md", "7-tasks.x.md")
    with (
        patch("squadron.cli.commands.run.execute_pipeline", execute_with_fakes),
        patch("squadron.cli.commands.run.ContextForgeClient", return_value=cf_client),
        patch("squadron.cli.commands.run._check_cf"),
    ):
        yield fakes


@pytest.fixture
def slice_repo(temp_git_repo: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    run_test_git(temp_git_repo, "checkout", "-q", "-b", "7-slice.x")
    monkeypatch.chdir(temp_git_repo)
    return temp_git_repo


def _only_run_id() -> str:
    runs = StateManager().list_runs()
    assert len(runs) == 1
    return runs[0].run_id


def test_until_revise_code_runs_four_steps_and_no_devlog_or_summary(
    slice_repo: Path, harness: _Harness
) -> None:
    result = runner.invoke(app, ["run", "P6", "7", "--until", "revise-code", "--max-cost", "5"])

    assert result.exit_code == 0, result.output
    state = StateManager().load(_only_run_id())
    assert [step.step_name for step in state.completed_steps] == UNTIL_STEPS
    assert state.params[RUN_UNTIL] == "revise-code"
    assert harness.branch.await_count == 1  # branch-0 only; branch-5 is cut
    assert not harness.later_steps_ran()


def test_a_run_paused_in_the_loop_and_resumed_still_stops_after_revise_code(
    slice_repo: Path, harness: _Harness
) -> None:
    # implement's own review fails and so do both loop rounds: the loop runs out of rounds.
    harness.review.side_effect = [_review("FAIL")] * 3
    first = runner.invoke(
        app, ["run", "P6", "7", "--until", "revise-code", "--max-cost", "5", "--no-pause-hook"]
    )
    run_id = _only_run_id()
    assert StateManager().load(run_id).status == ExecutionStatus.PAUSED.value, first.output

    harness.review.side_effect = None
    harness.review.return_value = _review("PASS")
    resumed = runner.invoke(app, ["run", "--resume", run_id, "--no-pause-hook"])

    assert resumed.exit_code == 0, resumed.output
    state = StateManager().load(run_id)
    assert state.status == ExecutionStatus.COMPLETED.value
    assert not harness.later_steps_ran()
    assert "revise-code" in [step.step_name for step in state.completed_steps]
    assert not any(step.step_name in LATER_STEPS for step in state.completed_steps)


@pytest.mark.parametrize("name", ["review", "revise", "no-such-step"])
def test_a_loop_body_or_unknown_step_is_refused_before_any_action(
    slice_repo: Path, harness: _Harness, name: str
) -> None:
    result = runner.invoke(app, ["run", "P6", "7", "--until", name])

    assert result.exit_code == 2
    assert name in _text(result)
    assert "top-level steps" in _text(result)
    for fake in (harness.branch, harness.cf_op, harness.dispatch, harness.commit):
        fake.assert_not_called()
    assert StateManager().list_runs() == []


def test_until_with_producer_only_is_refused_before_anything_runs(
    slice_repo: Path, harness: _Harness
) -> None:
    result = runner.invoke(app, ["run", "P6", "7", "--until", "revise-code", "--producer-only"])

    assert result.exit_code == 2
    assert "--until cannot be combined with --producer-only" in _text(result)
    harness.dispatch.assert_not_called()
    assert StateManager().list_runs() == []


def test_the_run_until_param_is_refused_as_a_reserved_key(slice_repo: Path) -> None:
    result = runner.invoke(app, ["run", "P6", "7", "-p", "run_until=x", "--model", "haiku"])

    assert result.exit_code == 2
    assert "'run_until' is reserved; use --until" in _text(result).replace("│", " ")


def test_a_dry_run_lists_the_four_steps_and_nothing_after(slice_repo: Path) -> None:
    result = runner.invoke(app, ["run", "P6", "7", "--until", "revise-code", "--dry-run"])

    assert result.exit_code == 0, result.output
    steps = _text(result).split("Steps:")[1]
    for kept in UNTIL_STEPS:
        assert kept in steps
    for cut in LATER_STEPS:
        assert cut not in steps


def test_resume_when_the_stored_step_is_no_longer_top_level_reports_a_changed_pipeline(
    tmp_path: Path,
) -> None:
    from click.exceptions import Exit

    manager = StateManager(runs_dir=tmp_path)
    run_id = manager.init_run("p6", {"slice": "7", RUN_UNTIL: "a-step-that-is-gone"})
    out = io.StringIO()

    with pytest.raises(Exit) as raised:
        _load_run_definition(manager.load(run_id), file=out)

    assert raised.value.exit_code == 1
    assert "the pipeline changed shape since the run started" in out.getvalue()
    assert "a-step-that-is-gone" in out.getvalue()
