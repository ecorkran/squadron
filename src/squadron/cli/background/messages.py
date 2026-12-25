"""What a launcher and its worker say to each other (slice 482 D3).

One JSON object per line, over a socket pair. ``ready`` and ``started`` come from the
worker, ``go`` from the launcher; ``failed`` carries the ``failure`` object of the start
document.
"""

from __future__ import annotations

import json
import logging
import socket
import time
from dataclasses import dataclass
from enum import Enum, StrEnum, auto
from typing import cast

_logger = logging.getLogger(__name__)

_NAME_KEY = "message"
_FAILURE_KEY = "failure"
_READ_BYTES = 65536


class MessageName(StrEnum):
    READY = "ready"
    GO = "go"
    STARTED = "started"
    FAILED = "failed"


@dataclass(frozen=True)
class Message:
    name: MessageName
    failure: dict[str, object] | None = None  # set for FAILED only


class NoMessage(Enum):
    """Why nothing was received."""

    CLOSED = auto()  # the other side is gone
    INVALID = auto()  # it sent a line that is not a known message
    TIMED_OUT = auto()  # the deadline passed


def send(connection: socket.socket, message: Message) -> bool:
    """Send *message*; ``False`` when the other side is gone."""
    body: dict[str, object] = {_NAME_KEY: message.name.value}
    if message.failure is not None:
        body[_FAILURE_KEY] = message.failure
    try:
        connection.sendall(json.dumps(body).encode() + b"\n")
    except OSError as exc:
        # The caller decides what a peer that is gone means; for a worker after `go`, nothing.
        _logger.warning("start message %s not delivered: %s", message.name, exc)
        return False
    return True


class MessageReader:
    """Reads the messages that arrive on one socket. Only one thread may use it."""

    def __init__(self, connection: socket.socket) -> None:
        self._connection = connection
        self._buffer = bytearray()

    def receive(self, deadline: float | None = None) -> Message | NoMessage:
        """The next message; waits until *deadline*, a ``time.monotonic()`` value, if given."""
        while (end := self._buffer.find(b"\n")) < 0:
            data = self._read(deadline)
            if isinstance(data, NoMessage):
                return data
            self._buffer += data
        line = bytes(self._buffer[:end])
        del self._buffer[: end + 1]
        return _parse(line)

    def _read(self, deadline: float | None) -> bytes | NoMessage:
        remaining = None if deadline is None else deadline - time.monotonic()
        if remaining is not None and remaining <= 0:
            return NoMessage.TIMED_OUT  # settimeout(0) would mean "do not wait", not this
        try:
            self._connection.settimeout(remaining)
            return self._connection.recv(_READ_BYTES) or NoMessage.CLOSED
        except TimeoutError:
            return NoMessage.TIMED_OUT
        except OSError as exc:
            # A failing socket and a closed one mean the same: the other side is gone (D3).
            _logger.warning("start messages: cannot read: %s", exc)
            return NoMessage.CLOSED


def _parse(line: bytes) -> Message | NoMessage:
    try:
        body: object = json.loads(line)
    except ValueError:  # not JSON, or not UTF-8
        _logger.warning("start messages: not JSON: %.200r", line)
        return NoMessage.INVALID
    fields = cast(dict[str, object], body) if isinstance(body, dict) else {}
    name, failure = fields.get(_NAME_KEY), fields.get(_FAILURE_KEY)
    known = name in MessageName.__members__.values()
    if not known or isinstance(failure, dict) is not (name == MessageName.FAILED):
        _logger.warning("start messages: not a known message: %.200r", line)
        return NoMessage.INVALID
    return Message(MessageName(str(name)), cast(dict[str, object] | None, failure))
