"""Waiting on a run until it leaves ``running`` (slice 199 D13).

Backs ``sq runs wait``. Reads run state only. Each poll that sees ``running``
assesses liveness (slice 174 D8): an orphaned run ends the wait; a stale one is
only suspect, so it is logged once and the wait goes on to ``--timeout``. The
result names the last liveness seen, so a caller whose wait timed out can tell a
run that is being driven from one that is not.
"""

from __future__ import annotations

import logging
import socket
import time
from collections.abc import Callable
from dataclasses import dataclass, field
from datetime import UTC, datetime
from enum import StrEnum
from typing import Protocol

from squadron.pipeline.executor import ExecutionStatus
from squadron.pipeline.owned_record import RUNNING_STATUS, OwnedRecord, RecordKind
from squadron.pipeline.run_liveness import (
    LivenessAssessment,
    ProcessCheck,
    RunLiveness,
    assess_liveness,
    format_duration,
    process_alive,
)
from squadron.pipeline.state import STATE_READ_ERRORS

_logger = logging.getLogger(__name__)

WAIT_POLL_INTERVAL_SECONDS = 2.0


class WaitOutcome(StrEnum):
    COMPLETED = "completed"
    FAILED = "failed"
    PAUSED = "paused"
    TIMED_OUT = "timed_out"
    NOT_FOUND = "not_found"
    UNREADABLE = "unreadable"
    UNKNOWN_STATUS = "unknown_status"
    ORPHANED = "orphaned"


# The single definition of `sq runs wait` exit codes. 2 is left to Typer usage errors.
WAIT_EXIT_CODES: dict[WaitOutcome, int] = {
    WaitOutcome.COMPLETED: 0,
    WaitOutcome.FAILED: 1,
    WaitOutcome.PAUSED: 3,
    WaitOutcome.TIMED_OUT: 4,
    WaitOutcome.NOT_FOUND: 5,
    WaitOutcome.UNREADABLE: 6,
    WaitOutcome.UNKNOWN_STATUS: 7,
    WaitOutcome.ORPHANED: 8,
}

_TERMINAL_OUTCOMES: dict[str, WaitOutcome] = {
    ExecutionStatus.COMPLETED.value: WaitOutcome.COMPLETED,
    ExecutionStatus.FAILED.value: WaitOutcome.FAILED,
    ExecutionStatus.PAUSED.value: WaitOutcome.PAUSED,
}


class RecordStore[RecordT: OwnedRecord](Protocol):
    """Where a wait reads records from.

    ``load()`` raises ``FileNotFoundError`` for an id without a record, and one of
    ``STATE_READ_ERRORS`` for a record that cannot be read.
    """

    @property
    def kind(self) -> RecordKind: ...

    def load(self, run_id: str) -> RecordT: ...


@dataclass(frozen=True)
class WaitResult[RecordT: OwnedRecord]:
    outcome: WaitOutcome
    state: RecordT | None  # the last state read; None when it could not be read
    liveness: RunLiveness | None = None  # at the last poll; None unless the run was ``running``


def wait_for_run[RecordT: OwnedRecord](
    store: RecordStore[RecordT],
    run_id: str,
    *,
    timeout: float | None,
    poll_interval: float = WAIT_POLL_INTERVAL_SECONDS,
    clock: Callable[[], float] = time.monotonic,
    sleep: Callable[[float], None] = time.sleep,
    now: Callable[[], datetime] = lambda: datetime.now(UTC),
    hostname: str | None = None,
    process_alive: ProcessCheck = process_alive,
    after: datetime | None = None,
) -> WaitResult[RecordT]:
    """Re-read *run_id*'s state every *poll_interval* until it leaves ``running``.

    ``timeout=None`` waits indefinitely; a caller that needs a bound passes one.
    An orphaned run ends the wait; *hostname* defaults to this host's name.

    *after* is the ``updated_at`` of a finished or paused state the caller has
    already seen. Such a state is not an outcome: a caller that has just started a
    resume waits here until the resumed process has written a newer state.
    """
    host = socket.gethostname() if hostname is None else hostname
    watch = _LivenessWatch(store.kind, run_id)
    deadline = None if timeout is None else clock() + timeout
    while True:
        outcome, state = _poll(store, run_id)
        liveness: RunLiveness | None = None
        if _already_seen(outcome, state, after):
            outcome = None
        elif outcome is None and state is not None:
            assessment = assess_liveness(state, now=now(), hostname=host, process_alive=process_alive)
            liveness = None if assessment is None else assessment.liveness
            outcome = watch.observe(assessment)
        if outcome is None and deadline is not None and clock() >= deadline:
            outcome = WaitOutcome.TIMED_OUT
        if outcome is not None:
            if outcome is not WaitOutcome.COMPLETED:
                _logger.warning("wait on %s %s ended: %s", store.kind, run_id, outcome)
            return WaitResult(outcome, state, liveness)
        # The last sleep before a deadline is cut short so the timeout is not overshot.
        sleep(poll_interval if deadline is None else min(poll_interval, deadline - clock()))


def _already_seen(
    outcome: WaitOutcome | None, state: OwnedRecord | None, after: datetime | None
) -> bool:
    """True when *state* is the finished or paused state the caller saw at *after*."""
    if after is None or state is None or outcome not in _TERMINAL_OUTCOMES.values():
        return False
    return state.updated_at <= after


def _poll[RecordT: OwnedRecord](
    store: RecordStore[RecordT], run_id: str
) -> tuple[WaitOutcome | None, RecordT | None]:
    """The run's outcome (``None`` while it is still running) and the state read."""
    try:
        state = store.load(run_id)
    except FileNotFoundError:
        return WaitOutcome.NOT_FOUND, None
    except STATE_READ_ERRORS as exc:
        # Files are replaced atomically, so a failed read is a real fault, not a race.
        _logger.warning("%s %s state unreadable: %s", store.kind, run_id, exc)
        return WaitOutcome.UNREADABLE, None
    if state.status == RUNNING_STATUS:
        return None, state
    return _TERMINAL_OUTCOMES.get(state.status, WaitOutcome.UNKNOWN_STATUS), state


@dataclass
class _LivenessWatch:
    """Applies D8's policy across polls: orphaned ends the wait; stale is logged once."""

    kind: RecordKind
    run_id: str
    stale: bool = field(default=False)

    def observe(self, assessment: LivenessAssessment | None) -> WaitOutcome | None:
        if assessment is None:
            return None
        match assessment.liveness:
            case RunLiveness.ORPHANED:
                return WaitOutcome.ORPHANED
            case RunLiveness.STALE if not self.stale:
                self.stale = True
                overdue = assessment.heartbeat_age
                _logger.warning(
                    "%s %s heartbeat overdue by %s; still waiting",
                    self.kind,
                    self.run_id,
                    "unknown" if overdue is None else format_duration(overdue),
                )
            case RunLiveness.LIVE if self.stale:
                self.stale = False
                _logger.info("%s %s heartbeat resumed", self.kind, self.run_id)
            case _:
                pass  # unowned, live, or still stale: keep waiting as before
        return None


def orphaned_message(run_id: str, state: OwnedRecord | None, kind: RecordKind = RecordKind.RUN) -> str:
    """The stderr line for an orphaned wait: names the process that is gone."""
    pid = "unknown" if state is None or state.owner is None else str(state.owner.pid)
    return f"sq runs wait: {kind} {run_id} orphaned (process {pid} gone)"
