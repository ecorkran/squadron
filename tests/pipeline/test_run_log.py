"""The log file of a background run (slice 482 D9)."""

from __future__ import annotations

import logging
import os
import subprocess
import sys
import time
from pathlib import Path

import pytest

from squadron.pipeline import run_log
from squadron.pipeline.run_log import (
    STRAY_LOG_AGE_S,
    RunLogHeldError,
    locked_run_log,
    remove_run_log,
    remove_stray_logs,
    run_log_path,
)

_LOCK_IN_ANOTHER_PROCESS = """
import sys
from pathlib import Path
from squadron.pipeline.run_log import RunLogHeldError, locked_run_log
try:
    with locked_run_log(Path(sys.argv[1]), "r1"):
        print("locked")
except RunLogHeldError:
    print("held")
"""


def _lock_elsewhere(runs_dir: Path) -> str:
    done = subprocess.run(
        [sys.executable, "-c", _LOCK_IN_ANOTHER_PROCESS, str(runs_dir)],
        capture_output=True,
        text=True,
        check=True,
    )
    return done.stdout.strip()


def _age(path: Path, seconds: float) -> None:
    then = time.time() - seconds
    os.utime(path, (then, then))


def test_locking_keeps_what_the_log_holds(tmp_path: Path) -> None:
    path = run_log_path(tmp_path, "r1")
    path.write_text("earlier\n")
    with locked_run_log(tmp_path, "r1"):
        assert path.read_text() == "earlier\n"


def test_the_handle_empties_the_log(tmp_path: Path) -> None:
    path = run_log_path(tmp_path, "r1")
    path.write_text("earlier\n")
    with locked_run_log(tmp_path, "r1") as log_file:
        log_file.truncate(0)
    assert path.read_text() == ""


def test_a_second_lock_is_refused_until_the_first_closes(tmp_path: Path) -> None:
    with locked_run_log(tmp_path, "r1"):
        with pytest.raises(RunLogHeldError), locked_run_log(tmp_path, "r1"):
            pass
        assert _lock_elsewhere(tmp_path) == "held"
    with locked_run_log(tmp_path, "r1"):
        pass
    assert _lock_elsewhere(tmp_path) == "locked"


def test_a_log_replaced_before_the_lock_is_opened_again(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    path = run_log_path(tmp_path, "r1")
    real_lock = run_log.lock_exclusive_nowait
    calls: list[int] = []

    def replace_then_lock(log_file: object) -> None:
        calls.append(1)
        if len(calls) == 1:
            path.unlink()
            path.write_text("new file\n")
        elif len(calls) == 2:
            path.unlink()
        real_lock(log_file)  # type: ignore[arg-type]

    monkeypatch.setattr(run_log, "lock_exclusive_nowait", replace_then_lock)
    with locked_run_log(tmp_path, "r1") as log_file:
        assert len(calls) == 3
        assert os.path.samestat(os.fstat(log_file.fileno()), path.stat())
        monkeypatch.undo()
        assert _lock_elsewhere(tmp_path) == "held"


def test_a_directory_that_is_not_writable_raises(tmp_path: Path) -> None:
    if os.geteuid() == 0:
        pytest.skip("root writes anywhere")
    tmp_path.chmod(0o500)
    try:
        with pytest.raises(OSError), locked_run_log(tmp_path, "r1"):
            pass
    finally:
        tmp_path.chmod(0o700)


def test_removing_a_log_that_is_not_there_is_fine(tmp_path: Path) -> None:
    remove_run_log(tmp_path, "r1")


def test_only_old_unlocked_logs_without_a_record_are_strays(tmp_path: Path) -> None:
    old = STRAY_LOG_AGE_S + 60
    for run_id in ("stray", "locked", "recorded", "recent"):
        run_log_path(tmp_path, run_id).write_text("x")
        _age(run_log_path(tmp_path, run_id), 0 if run_id == "recent" else old)
    claim = tmp_path / "claim.flock"
    claim.write_text("")
    _age(claim, old)

    with locked_run_log(tmp_path, "locked"):
        remove_stray_logs(tmp_path, lambda run_id: run_id == "recorded")

    left = sorted(path.name for path in tmp_path.iterdir())
    assert left == ["claim.flock", "locked.log", "recent.log", "recorded.log"]


def test_a_stray_that_cannot_be_removed_is_a_warning(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, caplog: pytest.LogCaptureFixture
) -> None:
    run_log_path(tmp_path, "stray").write_text("x")
    _age(run_log_path(tmp_path, "stray"), STRAY_LOG_AGE_S + 60)

    def refuse(runs_dir: Path, run_id: str) -> None:
        raise PermissionError("no")

    monkeypatch.setattr(run_log, "remove_run_log", refuse)
    with caplog.at_level(logging.WARNING):
        remove_stray_logs(tmp_path, lambda run_id: False)
    assert "stray.log" in caplog.text
