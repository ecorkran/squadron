"""One claim of a run at a time (slice 482 D8).

A resume reads a run's record, checks that nobody is working on it and writes itself in as
the owner. It does so while it holds the lock on one file in the runs directory, so of two
resumes at the same moment only the first gets the run.
Imports nothing from ``state.py``, which imports this module.
"""

from __future__ import annotations

import time
from collections.abc import Generator
from contextlib import contextmanager
from pathlib import Path
from typing import TYPE_CHECKING

from squadron.core.file_lock import lock_exclusive_nowait

if TYPE_CHECKING:
    from squadron.pipeline.state import RunOwner

CLAIM_LOCK_NAME = "claim.flock"
#: The lock is held for one read and one write, so a longer wait means that a holder hangs.
CLAIM_WAIT_S = 2.0
CLAIM_RETRY_S = 0.05


class RunLiveError(RuntimeError):
    """The run to claim is being worked on, or another resume is claiming a run.

    *owner* is ``None`` when only the lock was held: then the record was not read.
    """

    def __init__(self, run_id: str, owner: RunOwner | None = None) -> None:
        super().__init__(live_run_text(run_id, owner))
        self.run_id = run_id
        self.owner = owner


def live_run_text(run_id: str, owner: RunOwner | None) -> str:
    """The one sentence that says why *run_id* cannot be resumed now."""
    if owner is None:
        return f"Run '{run_id}' cannot be claimed: another resume is claiming a run."
    return f"Run '{run_id}' is still running under pid {owner.pid} on {owner.hostname}."


@contextmanager
def claim_lock(runs_dir: Path, run_id: str) -> Generator[None]:
    """Hold the claim lock of *runs_dir* while *run_id* is claimed.

    Waits up to ``CLAIM_WAIT_S`` for another claim to finish. It blocks its thread, so a
    caller on an event loop runs it in another one.

    Raises:
        RunLiveError: the lock was held for the whole wait.
        OSError: the lock file cannot be opened or locked.
    """
    deadline = time.monotonic() + CLAIM_WAIT_S
    with (runs_dir / CLAIM_LOCK_NAME).open("a", encoding="utf-8") as lock_file:
        while True:
            try:
                lock_exclusive_nowait(lock_file)
                break
            except BlockingIOError:
                if time.monotonic() >= deadline:
                    raise RunLiveError(run_id) from None
                time.sleep(CLAIM_RETRY_S)
        yield  # closing the file drops the lock
