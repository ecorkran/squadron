"""What the records of runs and of background reviews have in common (slice 484).

A record says which process owns the work and when that process last gave a sign of life.
``run_liveness.py`` and ``run_wait.py`` read only this part. Imports nothing from
``state.py``, which imports this module.
"""

from __future__ import annotations

import os
import socket
from datetime import UTC, datetime
from enum import StrEnum

from pydantic import BaseModel

# Status of a record whose work is going on. Not an ExecutionStatus member; typing
# RunState.status as an enum that includes it is a schema change (slice 199 D10).
RUNNING_STATUS = "running"


class RecordKind(StrEnum):
    """The ``kind`` of a record in every document that squadron prints about one."""

    RUN = "run"
    REVIEW = "review"


class RunOwner(BaseModel):
    """The process that owns a running run (slice 174 D2)."""

    pid: int
    hostname: str
    claimed_at: datetime
    heartbeat_interval_s: int  # the writer's interval; readers judge staleness by it

    @classmethod
    def current(cls, heartbeat_interval_s: int) -> RunOwner:
        """An owner record for this process, claimed now."""
        return cls(
            pid=os.getpid(),
            hostname=socket.gethostname(),
            claimed_at=datetime.now(UTC),
            heartbeat_interval_s=heartbeat_interval_s,
        )


class OwnedRecord(BaseModel):
    """The shared part of a record that a process owns while it works."""

    status: str  # RUNNING_STATUS or an ExecutionStatus value
    updated_at: datetime  # the last change; a heartbeat is none

    # Liveness and progress (run-state schema v5, slice 174 D2). None in v3/v4 run files.
    owner: RunOwner | None = None
    heartbeat_at: datetime | None = None
    progress_at: datetime | None = None  # last step start, item start or step completion
