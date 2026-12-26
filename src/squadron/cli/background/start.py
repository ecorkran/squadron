"""What every command with ``--background`` shares (slice 482 D2, D4; slice 484 D1).

The platform check, the start of a worker for a recorded piece of work, why it did not
start, and the one JSON object on stdout that a background start prints. What the object
says about the work itself is the command's own.
"""

from __future__ import annotations

import json
import socket
import sys
from collections.abc import Callable, Mapping
from dataclasses import dataclass
from pathlib import Path
from typing import NoReturn, Protocol

import typer

from squadron.cli.background.launcher import (
    StartInterruptedError,
    StartResult,
    WorkerStart,
    start_worker,
)
from squadron.cli.background.messages import Description
from squadron.cli.background.start_failure import StartFailure
from squadron.pipeline.owned_record import OwnedRecord, RecordKind
from squadron.pipeline.run_log import RunLogHeldError, locked_run_log, remove_run_log, run_log_path
from squadron.pipeline.start_failure_kind import StartFailureKind
from squadron.pipeline.state import STATE_READ_ERRORS

#: Where a process can leave its caller's session (D2), by ``sys.platform``.
SUPPORTED_PLATFORMS = {"darwin": "macOS", "linux": "Linux"}
LOG_TAIL_LINES = 20


def check_platform() -> None:
    """Refuse a system on which a worker would end with its caller."""
    if sys.platform not in SUPPORTED_PLATFORMS:
        raise StartFailure(
            StartFailureKind.UNSUPPORTED_PLATFORM,
            f"--background works on {' and '.join(SUPPORTED_PLATFORMS.values())}, "
            f"not on {sys.platform}.",
        )


@dataclass(frozen=True)
class Attempt:
    """How a start ended."""

    run_id: str | None = None  # None when this start neither recorded nor claimed anything
    log_path: Path | None = None
    pid: int | None = None  # set for a receipt
    failure: dict[str, object] | None = None  # set without one
    description: Description | None = None  # what the worker said about the work


class RecordStore(Protocol):
    """What a start asks of the records of its kind."""

    @property
    def kind(self) -> RecordKind: ...

    def has_record(self, run_id: str, /) -> bool: ...

    def load(self, run_id: str, /) -> OwnedRecord: ...


@dataclass(frozen=True)
class BackgroundStart:
    """Starts a worker for this process's own command line, for one record of *store*."""

    store: RecordStore
    directory: Path  # holds the records and their logs
    continue_command: Callable[[str], str] | None = None  # None when nothing continues one

    def new(self, run_id: str) -> Attempt:
        """Start work that has no record yet, while holding the lock on its log (482 D9).

        Raises:
            StartFailure: the id is taken, or the log cannot be written.
        """
        try:
            self._refuse_recorded(run_id)
            with locked_run_log(self.directory, run_id) as lock:
                # Another start may have recorded it before this one got the lock.
                self._refuse_recorded(run_id)
                lock.truncate(0)
                attempt = self._attempt(run_id)
                if attempt.run_id is None:
                    remove_run_log(self.directory, run_id)
                return attempt
        except RunLogHeldError as exc:
            raise StartFailure(StartFailureKind.RUN_EXISTS, str(exc)) from None
        except OSError as exc:
            raise log_failed(self.store.kind, exc) from None

    def again(self, run_id: str) -> Attempt:
        """Continue recorded work. Its log is appended to, and stays whatever happens (482 D9).

        Raises:
            StartFailure: the log cannot be written.
        """
        try:
            return self._attempt(run_id)
        except OSError as exc:
            raise log_failed(self.store.kind, exc) from None

    def _refuse_recorded(self, run_id: str) -> None:
        if self.store.has_record(run_id):
            raise StartFailure(
                StartFailureKind.RUN_EXISTS, f"{self.store.kind} '{run_id}' already exists"
            )

    def _attempt(self, run_id: str) -> Attempt:
        """Start a worker that writes to the log of *run_id*.

        Raises:
            OSError: the log cannot be opened.
        """
        log_path = run_log_path(self.directory, run_id)
        # An open of its own: the worker must not get the one that holds the lock.
        with log_path.open("ab") as log_file:
            offset = log_file.tell()
            try:
                start = start_worker(sys.argv[1:], run_id, log_file)
            except StartInterruptedError as interrupt:
                start = interrupt.start
                failure = _failed_start("Interrupted. Nothing was started.")
            except OSError as exc:
                return Attempt(failure=_failed_start(f"The worker cannot be started: {exc}"))
            else:
                if start.receipt:
                    return Attempt(run_id, log_path, start.pid, description=start.description)
                failure = start_failure(start, log_path, offset)
        if start.go_sent and self._is_recorded_by(start, run_id):
            unconfirmed = self._unconfirmed(start, run_id)
            return Attempt(run_id, log_path, failure=unconfirmed, description=start.description)
        return Attempt(failure=failure, description=start.description)

    def _is_recorded_by(self, start: WorkerStart, run_id: str) -> bool:
        """Whether the worker of *start*, which has ended, made the record its own."""
        try:
            owner = self.store.load(run_id).owner
        except FileNotFoundError:
            return False
        except STATE_READ_ERRORS:
            return True  # there is a record; saying that nothing was started could be wrong
        return owner is not None and (owner.pid, owner.hostname) == (start.pid, socket.gethostname())

    def _unconfirmed(self, start: WorkerStart, run_id: str) -> dict[str, object]:
        message = (
            f"{self.store.kind.capitalize()} {run_id} was recorded, but its start was not "
            f"confirmed: {_why_unconfirmed(start)}. Its log may say more."
        )
        if self.continue_command is not None:
            message += f" To continue it: {self.continue_command(run_id)}"
        return StartFailure(StartFailureKind.START_UNCONFIRMED, message).document()


def log_failed(kind: RecordKind, exc: OSError) -> StartFailure:
    """The failure of a start whose log, or the directory for it, cannot be written."""
    return StartFailure(StartFailureKind.LOG_FAILED, f"cannot write the {kind}'s log: {exc}")


def _failed_start(message: str) -> dict[str, object]:
    return StartFailure(StartFailureKind.START_FAILED, message).document()


def _why_unconfirmed(start: WorkerStart) -> str:
    """Who ended the worker of *start*, and why: often this command, not the worker."""
    if start.result is StartResult.INTERRUPTED:
        return "this command was interrupted and stopped the worker"
    if start.result is StartResult.TIMED_OUT:
        return "the worker took too long to confirm it and was stopped"
    if start.failure is not None:
        return f"the worker reported {start.failure['kind']} ({start.failure['message']})"
    return f"the worker ended with exit code {start.exit_code}"


def start_failure(start: WorkerStart, log_path: Path, log_offset: int) -> dict[str, object]:
    """The ``failure`` object for a *start* without a receipt.

    The worker's own words count when it sent any. Otherwise the log says what happened;
    *log_offset* is its size before this start.
    """
    if start.failure is not None:
        return start.failure
    written = _log_tail(log_path, log_offset)
    if start.result is StartResult.TIMED_OUT:
        stopped = "The start took too long and was stopped. Nothing was started."
        message = f"{stopped}\n{written}" if written else stopped
        return StartFailure(StartFailureKind.START_TIMEOUT, message).document()
    silent = f"The worker ended with exit code {start.exit_code} and wrote nothing."
    return StartFailure(StartFailureKind.START_FAILED, written or silent).document()


def _log_tail(log_path: Path, offset: int) -> str:
    """The last lines written to the log from *offset* on; empty when there are none."""
    try:
        with log_path.open("rb") as log_file:
            log_file.seek(offset)
            written = log_file.read()
    except OSError as exc:
        return f"The log cannot be read: {exc}"  # the start failed; this must not hide that
    # What an agent or git prints need not be UTF-8.
    lines = written.decode("utf-8", errors="replace").strip().splitlines()
    return "\n".join(lines[-LOG_TAIL_LINES:])


def print_start(
    kind: str,
    keys: Mapping[str, object],
    *,
    pid: int | None = None,
    failure: Mapping[str, object] | None = None,
) -> NoReturn:
    """Print the start document and exit: 0 for a receipt, 1 when there is a *failure*.

    *kind* names what was to be started and *keys* describe it. A receipt has the *pid*.
    """
    started = failure is None
    document = {"kind": kind, "started": started, **keys, "pid": pid, "failure": failure}
    typer.echo(json.dumps(document, indent=2))
    raise typer.Exit(0 if started else 1)
