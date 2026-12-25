"""The per-checkout run lock (slice 197 D11; D12 lock rows)."""

from __future__ import annotations

import logging
import os
import subprocess
import sys
import time
from contextlib import nullcontext
from pathlib import Path
from unittest.mock import patch

import pytest

from squadron.pipeline.git_ops import GitEnvironmentError
from squadron.pipeline.run_lock import GitMissingError, RunLockError, RunLockHeldError, project_run_lock
from tests.conftest import run_test_git


def _errors(caplog: pytest.LogCaptureFixture, text: str) -> bool:
    return any(r.levelno == logging.ERROR and text in r.getMessage() for r in caplog.records)


def test_the_lock_lives_in_the_git_dir(temp_git_repo: Path) -> None:
    with project_run_lock(str(temp_git_repo)) as path:
        assert path == (temp_git_repo / ".git" / "squadron-run.flock").resolve()


def test_a_second_holder_is_refused_with_the_message(
    temp_git_repo: Path, caplog: pytest.LogCaptureFixture
) -> None:
    caplog.set_level(logging.ERROR)
    with project_run_lock(str(temp_git_repo)):
        with pytest.raises(RunLockHeldError, match="another squadron run holds the project lock"):
            with project_run_lock(str(temp_git_repo)):
                pass

    assert _errors(caplog, "one mutating run per project at a time")
    with project_run_lock(str(temp_git_repo)):  # released when the holder exits
        pass


def test_a_killed_holder_releases_the_lock(temp_git_repo: Path) -> None:
    holder = subprocess.Popen(
        [
            sys.executable,
            "-c",
            "import sys, time\n"
            "from squadron.pipeline.run_lock import project_run_lock\n"
            "with project_run_lock(sys.argv[1]):\n"
            "    print('held', flush=True)\n"
            "    time.sleep(60)\n",
            str(temp_git_repo),
        ],
        stdout=subprocess.PIPE,
        text=True,
    )
    try:
        assert holder.stdout is not None
        assert holder.stdout.readline().strip() == "held"
        with pytest.raises(RunLockHeldError):
            with project_run_lock(str(temp_git_repo)):
                pass
    finally:
        holder.kill()
        holder.wait()

    deadline = time.monotonic() + 5
    while True:
        try:
            with project_run_lock(str(temp_git_repo)):
                break
        except RunLockHeldError:
            if time.monotonic() > deadline:
                raise
            time.sleep(0.05)


def test_separate_worktrees_lock_independently(temp_git_repo: Path, tmp_path: Path) -> None:
    linked = tmp_path / "linked"
    run_test_git(temp_git_repo, "worktree", "add", "-q", "-b", "other", str(linked))

    with project_run_lock(str(temp_git_repo)), project_run_lock(str(linked)):
        pass


@pytest.mark.parametrize("timeout", [True, False])
def test_a_failed_git_dir_read_is_an_environment_error(
    tmp_path: Path, timeout: bool, caplog: pytest.LogCaptureFixture
) -> None:
    caplog.set_level(logging.ERROR)
    with patch("squadron.pipeline.run_lock.run_git", return_value=None) if timeout else nullcontext():
        # Not a repo when git answers; no answer at all when it times out.
        with pytest.raises(GitEnvironmentError, match="cannot find the git dir"):
            with project_run_lock(str(tmp_path)):
                pass

    assert _errors(caplog, "cannot find the git dir for the project run lock")


def test_an_open_failure_names_the_path(temp_git_repo: Path, caplog: pytest.LogCaptureFixture) -> None:
    caplog.set_level(logging.ERROR)
    with patch.object(Path, "open", side_effect=PermissionError(13, "Permission denied")):
        with pytest.raises(RunLockError, match="squadron-run.flock: cannot open: Permission denied"):
            with project_run_lock(str(temp_git_repo)):
                pass

    assert _errors(caplog, "squadron-run.flock: cannot open")


# -- who holds the lock (slice 482 D7) -------------------------------------------------------


def _lock_file(repo: Path) -> Path:
    return repo / ".git" / "squadron-run.flock"


def _refused(repo: Path) -> RunLockHeldError:
    with pytest.raises(RunLockHeldError) as refused:
        with project_run_lock(str(repo)):
            pass
    return refused.value


def test_the_file_holds_only_the_new_holders_id(temp_git_repo: Path) -> None:
    _lock_file(temp_git_repo).write_text("123456789\n")

    with project_run_lock(str(temp_git_repo)):
        assert _lock_file(temp_git_repo).read_text() == f"{os.getpid()}\n"
        assert _refused(temp_git_repo).holder_pid == os.getpid()


@pytest.mark.parametrize("left", [b"", b"text", b"0", b"-4", b"12 34", b"9" * 5000, b"\xff\xfe"])
def test_a_file_without_one_process_id_names_nobody(temp_git_repo: Path, left: bytes) -> None:
    with project_run_lock(str(temp_git_repo)):
        _lock_file(temp_git_repo).write_bytes(left)

        assert _refused(temp_git_repo).holder_pid is None


def test_a_file_that_cannot_be_read_names_nobody(
    temp_git_repo: Path, caplog: pytest.LogCaptureFixture
) -> None:
    with project_run_lock(str(temp_git_repo)):
        with patch.object(Path, "read_text", side_effect=PermissionError(13, "Permission denied")):
            assert _refused(temp_git_repo).holder_pid is None

    assert "cannot read the holder" in caplog.text


def test_an_id_that_cannot_be_written_is_a_warning(
    temp_git_repo: Path, caplog: pytest.LogCaptureFixture
) -> None:
    with patch("squadron.pipeline.run_lock.os.write", side_effect=OSError(28, "No space left")):
        with project_run_lock(str(temp_git_repo)):
            assert _refused(temp_git_repo).holder_pid is None

    [warning] = [r for r in caplog.records if r.levelno == logging.WARNING]
    assert "cannot write the holder" in warning.getMessage()


def test_only_an_absent_git_is_git_missing(
    temp_git_repo: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    outside = tmp_path / "outside"
    outside.mkdir()
    with pytest.raises(GitEnvironmentError) as not_a_repository:
        with project_run_lock(str(outside)):
            pass
    with patch("squadron.pipeline.run_lock.run_git", return_value=None):
        with pytest.raises(GitEnvironmentError) as timed_out:
            with project_run_lock(str(temp_git_repo)):
                pass
    monkeypatch.setenv("PATH", str(outside))
    with pytest.raises(GitMissingError, match="cannot find the git dir"):
        with project_run_lock(str(temp_git_repo)):
            pass

    assert not isinstance(not_a_repository.value, GitMissingError)
    assert not isinstance(timed_out.value, GitMissingError)
