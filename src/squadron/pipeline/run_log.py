"""The log file of a background run (slice 482 D9).

One file per run, beside its record: ``<runs directory>/<run id>.log``. While a new run
starts, the launcher holds an exclusive lock on it, so two starts cannot share an id.
Imports nothing from ``state.py``, which imports this module.
"""

from __future__ import annotations

import logging
import os
import time
from collections.abc import Callable, Generator
from contextlib import contextmanager
from pathlib import Path
from typing import TextIO

from squadron.core.file_lock import lock_exclusive_nowait

_logger = logging.getLogger(__name__)

LOG_SUFFIX = ".log"
#: A log without a record is left only by a launcher that was killed. A start takes seconds,
#: so one this old belongs to none that is still going on.
STRAY_LOG_AGE_S = 3600.0


class RunLogHeldError(Exception):
    """Another start holds the log of this run id."""

    def __init__(self, run_id: str) -> None:
        super().__init__(f"run '{run_id}' is being started by another command")
        self.run_id = run_id


def run_log_path(runs_dir: Path, run_id: str) -> Path:
    """Where the log of *run_id* is."""
    return runs_dir / f"{run_id}{LOG_SUFFIX}"


@contextmanager
def locked_run_log(runs_dir: Path, run_id: str) -> Generator[TextIO]:
    """Hold the exclusive lock on the log of *run_id*, creating the file if needed.

    What the file holds is kept. The handle carries the lock; use it only to empty the
    file, and open the path again to write.

    Raises:
        RunLogHeldError: another open file holds the lock.
        OSError: the log cannot be opened or locked.
    """
    log_file = _lock_current(run_log_path(runs_dir, run_id), run_id)
    try:
        yield log_file
    finally:
        log_file.close()  # drops the lock


def _lock_current(path: Path, run_id: str) -> TextIO:
    """Lock the file that is at *path* now.

    Between the open and the lock, a start that is cleaning up can remove the file. The
    lock would then be on a file nobody else can find, so the path is opened again.
    """
    while True:
        log_file = path.open("a", encoding="utf-8")
        try:
            lock_exclusive_nowait(log_file)
            if _is_at(log_file, path):
                return log_file
        except BlockingIOError:
            log_file.close()
            raise RunLogHeldError(run_id) from None
        except BaseException:
            log_file.close()
            raise
        log_file.close()


def _is_at(log_file: TextIO, path: Path) -> bool:
    try:
        return os.path.samestat(os.fstat(log_file.fileno()), path.stat())
    except FileNotFoundError:
        return False  # removed since it was opened


def remove_run_log(runs_dir: Path, run_id: str) -> None:
    """Delete the log of *run_id*; a run without one is fine."""
    run_log_path(runs_dir, run_id).unlink(missing_ok=True)


def remove_stray_logs(runs_dir: Path, has_record: Callable[[str], bool]) -> None:
    """Delete each old log that no run record goes with and no start holds."""
    for path in runs_dir.glob(f"*{LOG_SUFFIX}"):
        run_id = path.name.removesuffix(LOG_SUFFIX)
        try:
            if has_record(run_id) or time.time() - path.stat().st_mtime <= STRAY_LOG_AGE_S:
                continue
            with locked_run_log(runs_dir, run_id):
                # Again under the lock: a start with this id may have finished meanwhile.
                if not has_record(run_id):
                    remove_run_log(runs_dir, run_id)
        except (RunLogHeldError, FileNotFoundError):
            continue  # a start is using it, or it is gone already
        except OSError as exc:
            # Housekeeping of another run's leftovers must not stop the new run.
            _logger.warning("cannot remove the stray log %s: %s", path, exc)
