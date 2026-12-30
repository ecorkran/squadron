"""Starts a worker that outlives its caller, and waits until it has started (slice 482 D2, D3).

It knows nothing about runs: it gets a command line, an id and a log, exchanges the messages
of ``messages.py`` with the worker, and stops the worker on every way out but a receipt.
"""

from __future__ import annotations

import logging
import os
import signal
import socket
import subprocess
import sys
import time
from collections.abc import Sequence
from dataclasses import dataclass
from enum import Enum, auto
from typing import BinaryIO

from squadron.cli.background.messages import (
    Description,
    Message,
    MessageName,
    MessageReader,
    NoMessage,
    send,
)
from squadron.cli.background.worker import WorkerArgument

_logger = logging.getLogger(__name__)

WORKER_MODULE = "squadron.cli.background.worker"
# Together with the launcher's own start they keep the command under 35 seconds (D3).
READY_TIMEOUT_S = 20.0  # from the start of the worker to `ready`
STARTED_TIMEOUT_S = 5.0  # from `go` to `started`; only local files are left to write
END_TIMEOUT_S = 1.0  # from the worker's last word to its end, before it gets SIGTERM
TERMINATE_TIMEOUT_S = 5.0  # from SIGTERM to SIGKILL


class StartResult(Enum):
    STARTED = auto()
    FAILED = auto()  # the worker said why
    TIMED_OUT = auto()
    LOST = auto()  # the worker is gone, or sent something that is no message
    INTERRUPTED = auto()  # Ctrl-C in the launcher, which stopped the worker


@dataclass(frozen=True)
class WorkerStart:
    """How a start ended. Unless it is ``STARTED``, no process of the worker is left."""

    result: StartResult
    pid: int
    go_sent: bool  # the worker may have recorded something
    failure: dict[str, object] | None = None  # set for FAILED
    exit_code: int | None = None  # None while the worker runs
    description: Description | None = None  # the last one the worker sent

    @property
    def receipt(self) -> bool:
        return self.result is StartResult.STARTED


class StartInterruptedError(KeyboardInterrupt):
    """Ctrl-C while the worker was starting. The worker is stopped."""

    def __init__(self, start: WorkerStart) -> None:
        super().__init__()
        self.start = start


def worker_command(argument: WorkerArgument, arguments: Sequence[str]) -> list[str]:
    """The command line of a worker for the ``sq`` command line *arguments*."""
    # -u keeps the log current; -P keeps the project's own Python files from being imported.
    return [sys.executable, "-u", "-P", "-m", WORKER_MODULE, argument.to_json(), *arguments]


def start_worker(arguments: Sequence[str], run_id: str, log_file: BinaryIO) -> WorkerStart:
    """Start ``sq`` with *arguments* in a process of its own, and wait for its start.

    Raises:
        OSError: the process could not be created.
        StartInterruptedError: the user pressed Ctrl-C.
    """
    ready_by = time.monotonic() + READY_TIMEOUT_S
    ours, theirs = socket.socketpair()
    with ours:
        with theirs:
            argument = WorkerArgument(theirs.fileno(), run_id, str(log_file.name))
            process = subprocess.Popen(
                worker_command(argument, arguments),
                stdin=subprocess.DEVNULL,
                stdout=log_file,
                stderr=log_file,
                pass_fds=[theirs.fileno()],
                start_new_session=True,
            )
        return _Start(process, ours).wait(ready_by)


class _Start:
    """One worker, from its creation to its receipt or its end."""

    def __init__(self, process: subprocess.Popen[bytes], connection: socket.socket) -> None:
        self._process = process
        self._connection = connection
        self._go_sent = False
        self._description: Description | None = None

    def wait(self, ready_by: float) -> WorkerStart:
        try:
            received = self._exchange(ready_by)
            result = self._result(received)
            if result is StartResult.FAILED or received is NoMessage.CLOSED:
                self._let_end()
        except KeyboardInterrupt:
            self._stop()
            raise StartInterruptedError(self._ended(StartResult.INTERRUPTED)) from None
        except BaseException:
            self._stop()
            raise
        if result is not StartResult.STARTED:
            self._stop()
        return self._ended(result, received.failure if isinstance(received, Message) else None)

    def _exchange(self, ready_by: float) -> Message | NoMessage:
        """The message that decides, or why there is none."""
        reader = MessageReader(self._connection)
        received = self._receive(reader, ready_by)
        if not isinstance(received, Message) or received.name is not MessageName.READY:
            return received
        self._go_sent = True  # before it is sent: an interrupt may come in between
        if not send(self._connection, Message(MessageName.GO)):
            return NoMessage.CLOSED
        return self._receive(reader, time.monotonic() + STARTED_TIMEOUT_S)

    def _receive(self, reader: MessageReader, deadline: float) -> Message | NoMessage:
        received = reader.receive(deadline)
        if isinstance(received, Message) and received.description is not None:
            self._description = received.description
        return received

    def _result(self, received: Message | NoMessage) -> StartResult:
        if received == Message(MessageName.STARTED) and self._go_sent:
            return StartResult.STARTED
        if isinstance(received, Message) and received.name is MessageName.FAILED:
            return StartResult.FAILED
        return StartResult.TIMED_OUT if received is NoMessage.TIMED_OUT else StartResult.LOST

    def _let_end(self) -> None:
        """Give a worker that is ending by itself a moment, for its exit code and its log."""
        try:
            self._process.wait(END_TIMEOUT_S)
        except subprocess.TimeoutExpired:
            pass  # it is stopped like any other

    def _ended(self, result: StartResult, failure: dict[str, object] | None = None) -> WorkerStart:
        return WorkerStart(
            result,
            self._process.pid,
            self._go_sent,
            failure,
            self._process.returncode,
            self._description,
        )

    def _stop(self) -> None:
        """End the worker and everything it started, and reap it.

        A process nobody waited on still looks alive to whoever reads the run's owner.
        """
        self._connection.close()  # a worker that has no `go` ends itself on this
        try:
            self._signal_group(signal.SIGTERM)
            self._process.wait(TERMINATE_TIMEOUT_S)
        except subprocess.TimeoutExpired:
            _logger.warning("worker %d ignored SIGTERM; killing it", self._process.pid)
        finally:
            # Also after the worker ended: what it started may still be there.
            self._signal_group(signal.SIGKILL)
            self._process.wait()

    def _signal_group(self, signal_number: signal.Signals) -> None:
        try:
            os.killpg(self._process.pid, signal_number)
        except (ProcessLookupError, PermissionError):
            pass  # nothing is left of the group; macOS says so with PermissionError
