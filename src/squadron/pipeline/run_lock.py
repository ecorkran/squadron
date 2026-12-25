"""One mutating run per checkout (slice 197 D11).

Batches and item resumes check out branches and move cf's slice. Two of them in one
checkout would interleave, and race on ``report.json``. ``project_run_lock`` takes an
exclusive, non-blocking lock on ``{git dir}/squadron-run.flock``: ``flock`` on POSIX,
``msvcrt.locking`` on Windows (``core/file_lock.py``). The git dir is per worktree, so
separate registered worktrees still run in parallel.

It never waits: a held lock fails at once, so the caller decides when to retry. A
killed holder releases the lock when the OS closes its file, so nothing goes stale.

The file holds the process id of the last holder (slice 482 D7). It is read only to say who
holds a lock that was refused; the lock alone decides.

The lock module is imported only when the lock is taken, so this module imports on any
platform, and taking the lock where the module is missing raises ``RunLockError``.
"""

from __future__ import annotations

import logging
import os
import re
import shutil
import sys
from collections.abc import Generator
from contextlib import contextmanager
from pathlib import Path
from typing import TextIO, cast

from squadron.core import file_lock
from squadron.pipeline.git_ops import GitEnvironmentError
from squadron.pipeline.models import PipelineDefinition, StepConfig
from squadron.pipeline.steps import StepTypeName
from squadron.pipeline.steps.utils import unpack_inner_steps
from squadron.review.git_utils import run_git

_logger = logging.getLogger(__name__)

_LOCK_FILENAME = "squadron-run.flock"
# Longer than any system's ids, and short enough for a system call to take.
_PROCESS_ID_RE = re.compile(r"[1-9][0-9]{0,8}")


# Steps that commit or move cf's arch, slice or phase. A loop mutates when it commits
# each round; every other step mutates only through what it nests.
_MUTATING_STEP_TYPES = frozenset(
    {
        StepTypeName.DESIGN,
        StepTypeName.TASKS,
        StepTypeName.IMPLEMENT,
        StepTypeName.DEVLOG,
        StepTypeName.BRANCH,
    }
)
_COMMIT_EACH_ITERATION = "commit_each_iteration"


def pipeline_mutates(definition: PipelineDefinition) -> bool:
    """Whether any step, nested steps included, commits or moves cf state (D11)."""
    return any(_step_mutates(s) for s in definition.steps)


def _step_mutates(step: StepConfig) -> bool:
    if step.step_type in _MUTATING_STEP_TYPES:
        return True
    if step.step_type == StepTypeName.LOOP and step.config.get(_COMMIT_EACH_ITERATION) is True:
        return True
    nested = step.config.get("steps")
    if not isinstance(nested, list):
        return False
    raw_steps = [cast(dict[str, object], s) for s in cast(list[object], nested) if isinstance(s, dict)]
    return any(_step_mutates(inner) for inner in unpack_inner_steps(raw_steps))


class RunLockError(Exception):
    """The project run lock could not be taken; nothing ran."""


class RunLockHeldError(RunLockError):
    """Another squadron run in this checkout holds the lock.

    *holder_pid* is the process id in the lock file, ``None`` when there is none to read.
    An earlier holder can have left it.
    """

    def __init__(self, message: str, holder_pid: int | None = None) -> None:
        super().__init__(message)
        self.holder_pid = holder_pid


class GitMissingError(GitEnvironmentError):
    """The lock lives in the git dir, and there is no ``git`` on ``PATH``."""


@contextmanager
def project_run_lock(cwd: str) -> Generator[Path]:
    """Hold the checkout's run lock for the ``with`` body; yields the lock path.

    Raises:
        GitMissingError: there is no ``git`` on ``PATH``.
        GitEnvironmentError: ``git rev-parse --git-dir`` failed or timed out.
        RunLockHeldError: another run holds the lock.
        RunLockError: no lock module, or the lock file could not be opened or locked.
    """
    lock_path = _git_dir(cwd) / _LOCK_FILENAME
    lock_file = _open(lock_path)
    try:
        _acquire(lock_file, lock_path)
    except BaseException:
        lock_file.close()
        raise
    try:
        _write_holder(lock_file, lock_path)
        yield lock_path
    finally:
        # Closing the descriptor drops the lock.
        lock_file.close()


def _git_dir(cwd: str) -> Path:
    result = run_git(["rev-parse", "--path-format=absolute", "--git-dir"], cwd=cwd)
    if result is None or result.returncode != 0:
        detail = result.stderr.strip() if result is not None else "git timed out or could not run"
        message = f"cannot find the git dir for the project run lock: {detail}"
        _logger.error(message)
        missing = result is None and shutil.which("git") is None
        raise GitMissingError(message) if missing else GitEnvironmentError(message)
    return Path(result.stdout.strip())


def _write_holder(lock_file: TextIO, lock_path: Path) -> None:
    """Replace what the lock file holds with this process's id."""
    # Past the file object's buffer: text that could not be written would stay in it, and
    # closing the file would fail on it again.
    try:
        os.ftruncate(lock_file.fileno(), 0)
        os.write(lock_file.fileno(), f"{os.getpid()}\n".encode())
    except OSError as exc:
        # The lock is held either way; only a refused run cannot say who holds it.
        _logger.warning("project run lock %s: cannot write the holder: %s", lock_path, exc)


def _read_holder(lock_path: Path) -> int | None:
    """The process id in the lock file; ``None`` unless it holds one positive number."""
    try:
        text = lock_path.read_text(encoding="utf-8").strip()
    except (OSError, UnicodeDecodeError) as exc:
        _logger.warning("project run lock %s: cannot read the holder: %s", lock_path, exc)
        return None
    return int(text) if _PROCESS_ID_RE.fullmatch(text) else None


def _open(lock_path: Path) -> TextIO:
    try:
        file_lock.check_lock_support()
    except ImportError as exc:
        message = (
            f"project run lock {lock_path}: {file_lock.LOCK_MODULE} is unavailable on {sys.platform!r}"
        )
        _logger.error(message)
        raise RunLockError(message) from exc
    try:
        return lock_path.open("a")
    except OSError as exc:
        message = f"project run lock {lock_path}: cannot open: {exc.strerror}"
        _logger.error(message)
        raise RunLockError(message) from exc


def _acquire(lock_file: TextIO, lock_path: Path) -> None:
    try:
        file_lock.lock_exclusive_nowait(lock_file)
    except BlockingIOError:
        message = (
            f"another squadron run holds the project lock ({lock_path}); "
            "one mutating run per project at a time"
        )
        _logger.error(message)
        raise RunLockHeldError(message, _read_holder(lock_path)) from None
    except OSError as exc:
        message = f"project run lock {lock_path}: flock failed: {exc.strerror}"
        _logger.error(message)
        raise RunLockError(message) from exc
