"""Which process is in the way of a start, and which run it is working on (slice 482 D7)."""

from __future__ import annotations

import dataclasses
import socket
from dataclasses import dataclass

from squadron.pipeline.owned_record import RUNNING_STATUS, RunOwner
from squadron.pipeline.run_liveness import process_alive
from squadron.pipeline.state import StateManager


@dataclass(frozen=True)
class Holder:
    """The process that holds the checkout or a run."""

    pid: int
    run_id: str | None  # None when the process has no run, or has not recorded it yet

    def document(self) -> dict[str, object]:
        """The ``holder`` object of a start document."""
        return dataclasses.asdict(self)


def lock_holder(holder_pid: int | None, state_manager: StateManager) -> Holder | None:
    """Who holds the project run lock, from the process id its file has.

    ``None`` without an id, and when that process is gone: an earlier holder left the id,
    and the one that holds the lock now has not written its own yet.
    """
    if holder_pid is None or process_alive(holder_pid) is False:
        return None
    host = socket.gethostname()
    for state in state_manager.list_runs(status=RUNNING_STATUS):
        owner = state.owner
        if owner is not None and owner.hostname == host and owner.pid == holder_pid:
            return Holder(holder_pid, state.run_id)
    return Holder(holder_pid, None)


def run_holder(run_id: str, owner: RunOwner | None) -> Holder | None:
    """Who works on *run_id*, from the owner its record names."""
    return None if owner is None else Holder(owner.pid, run_id)
