"""Commits and merges run the repository's hooks, so they get their own timeout (#381)."""

from __future__ import annotations

import subprocess
from pathlib import Path

import pytest

from squadron.config.manager import set_config
from squadron.pipeline import branch_ops
from squadron.pipeline.actions.commit import _run_or_unknown
from squadron.pipeline.executor import ExecutionStatus, PipelineResult
from squadron.pipeline.failure_kind import FailureKind
from squadron.pipeline.git_ops import GIT_WRITE_TIMEOUT_KEY, GitStateUnknownError
from squadron.pipeline.models import PipelineDefinition
from squadron.pipeline.run_outcome import run_outcome
from squadron.pipeline.run_wait import WaitOutcome
from squadron.pipeline.state import StateManager
from squadron.review import git_utils


def _git(root: Path, *args: str) -> str:
    return subprocess.run(["git", *args], cwd=root, check=True, capture_output=True, text=True).stdout


@pytest.fixture
def slow_hook_repo(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """A repo whose pre-commit hook outlasts the (shortened) read timeout."""
    monkeypatch.setattr(git_utils, "GIT_COMMAND_TIMEOUT_SECONDS", 1)
    _git(tmp_path, "init", "-b", "main")
    _git(tmp_path, "config", "user.email", "test@example.com")
    _git(tmp_path, "config", "user.name", "Test")
    _git(tmp_path, "commit", "--allow-empty", "-m", "initial")
    hook = tmp_path / ".git" / "hooks" / "pre-commit"
    hook.write_text("#!/bin/sh\nsleep 2\n")
    hook.chmod(0o755)
    (tmp_path / "100-slice.example.md").write_text("work\n")
    return tmp_path


def test_commit_outlasts_the_read_timeout(slow_hook_repo: Path) -> None:
    assert branch_ops.commit_item_leftovers(["100"], "main", str(slow_hook_repo))

    assert "preserve interrupted work" in _git(slow_hook_repo, "log", "-1", "--format=%s")


def test_write_timeout_is_configurable(slow_hook_repo: Path) -> None:
    set_config(GIT_WRITE_TIMEOUT_KEY, "1", project=True, cwd=str(slow_hook_repo))
    _git(slow_hook_repo, "add", "100-slice.example.md")

    with pytest.raises(GitStateUnknownError, match="timed out.*index.lock (exists|is not)"):
        _run_or_unknown(["commit", "-m", "slow"], str(slow_hook_repo), "git commit")


def test_a_halting_git_fault_is_reported_in_the_run_failure(tmp_path: Path) -> None:
    manager = StateManager(runs_dir=tmp_path)
    run_id = manager.init_run("p6", {})
    manager.observer(run_id)
    result = PipelineResult(pipeline_name="p6", status=ExecutionStatus.FAILED, step_results=[])

    manager.finalize(run_id, result, halt_message="git commit timed out")

    state = manager.load(run_id)
    failure = run_outcome(run_id, WaitOutcome.FAILED, state, _no_definition, runs_dir=tmp_path)[
        "failure"
    ]
    assert failure == {
        "kind": FailureKind.GIT_ENVIRONMENT.value,
        "step": None,
        "message": "git commit timed out",
        "agent_text": None,
    }


def _no_definition(_: str) -> PipelineDefinition:
    raise FileNotFoundError("not needed for a failed run")
