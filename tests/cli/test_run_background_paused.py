"""A background start while a run of the same work is paused, and ``--new`` (slice 482 D5)."""

from __future__ import annotations

from pathlib import Path

import pytest
from typer.testing import CliRunner

from squadron.cli.app import app
from squadron.pipeline.run_lock import project_run_lock
from squadron.pipeline.state import StateManager
from tests.cli.background.failure_cases import RUN, record_paused
from tests.cli.background.support import LOCKING, PAUSING, Finished, Scratch
from tests.conftest import run_test_git

NEW = "run-2"


def _failure(result: Finished) -> dict[str, object]:
    assert (result.code, result.stderr) == (1, "")
    failure = result.document["failure"]
    assert isinstance(failure, dict)
    return failure


def _start_new(scratch: Scratch, *arguments: str, cwd: Path | None = None) -> None:
    """Start ``PAUSING`` as ``NEW`` beside the paused ``RUN``, which must stay as it is."""
    path = scratch.runs_dir / f"{RUN}.json"
    before = path.read_bytes()
    result = scratch.run_sq("run", PAUSING, "--background", "--run-id", NEW, *arguments, cwd=cwd)
    assert result.document["failure"] is None
    scratch.wait_for_status(NEW, "paused")
    assert path.read_bytes() == before


def test_the_document_of_the_paused_run(scratch: Scratch) -> None:
    record_paused(scratch)
    failure = _failure(scratch.run_sq("run", PAUSING, "--background"))
    assert failure["kind"] == "paused_run_exists"
    assert RUN in str(failure["message"]) and "--new" in str(failure["message"])
    paused = failure["paused_run"]
    assert len(str(paused)) > 65536
    assert paused == scratch.run_sq("runs", "wait", RUN, "--json").document
    assert scratch.files() == {f"{RUN}.json"}


def test_a_pipeline_given_as_a_file(scratch: Scratch) -> None:
    file = str(scratch.project / "project-documents" / "user" / "pipelines" / f"{PAUSING}.yaml")
    assert scratch.run_sq("run", file, "--background", "--run-id", RUN).code == 0
    scratch.wait_for_status(RUN, "paused")
    failure = _failure(scratch.run_sq("run", file, "--background"))
    assert failure["kind"] == "paused_run_exists"


def test_it_is_found_before_the_lock(scratch: Scratch) -> None:
    StateManager().init_run(LOCKING, {}, RUN, project_root=str(scratch.project))
    path = scratch.runs_dir / f"{RUN}.json"
    path.write_text(path.read_text().replace('"status": "running"', '"status": "paused"'))
    with project_run_lock(str(scratch.project)):
        failure = _failure(scratch.run_sq("run", LOCKING, "--background"))
    assert failure["kind"] == "paused_run_exists"


def test_paused_in_another_project(scratch: Scratch, tmp_path: Path) -> None:
    record_paused(scratch, directory=tmp_path)
    _start_new(scratch)


def test_paused_in_a_separate_worktree(scratch: Scratch, tmp_path: Path) -> None:
    record_paused(scratch)
    tree = tmp_path / "tree"
    run_test_git(scratch.project, "worktree", "add", "-q", str(tree))
    _start_new(scratch, cwd=tree)


def test_paused_with_another_parameter(scratch: Scratch) -> None:
    record_paused(scratch, word="goodbye")
    _start_new(scratch)


def test_new_starts_a_second_run(scratch: Scratch) -> None:
    record_paused(scratch)
    _start_new(scratch, "--new")


def test_a_plain_run_without_a_terminal_starts_a_second_run(scratch: Scratch) -> None:
    record_paused(scratch)
    scratch.run_sq("run", PAUSING, "--run-id", NEW)
    assert {run.run_id for run in scratch.manager.list_runs(status="paused")} == {RUN, NEW}


@pytest.mark.parametrize("arguments", [[PAUSING], ["--resume", RUN]])
def test_new_alone_is_a_usage_error(arguments: list[str]) -> None:
    result = CliRunner().invoke(app, ["run", *arguments, "--new"])
    assert (result.exit_code, result.stdout) == (2, "")
    assert "--background" in result.stderr


def test_every_project_counts_without_git(
    scratch: Scratch, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    record_paused(scratch, directory=tmp_path)
    with monkeypatch.context() as during:  # the clean-up needs ``ps``
        during.setenv("PATH", "/nowhere")
        failure = _failure(scratch.run_sq("run", PAUSING, "--background"))
    assert failure["kind"] == "paused_run_exists"
