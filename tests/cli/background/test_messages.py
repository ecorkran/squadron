"""The messages between a launcher and its worker (slice 482 D3)."""

from __future__ import annotations

import socket
import threading
import time
from collections.abc import Iterator

import pytest

from squadron.cli.background.messages import (
    Description,
    Message,
    MessageName,
    MessageReader,
    NoMessage,
    send,
)

FAILURE: dict[str, object] = {"kind": "x", "message": "é\nsecond line", "holder": None}
DESCRIPTION = Description({"type": "slice", "target": "é"}, "/a/project")


@pytest.fixture
def pair() -> Iterator[tuple[socket.socket, socket.socket]]:
    here, there = socket.socketpair()
    with here, there:
        yield here, there


def _soon() -> float:
    return time.monotonic() + 10


def test_each_message_arrives_as_it_was_sent(pair: tuple[socket.socket, socket.socket]) -> None:
    here, there = pair
    sent = [Message(name) for name in MessageName if name is not MessageName.FAILED]
    sent.append(Message(MessageName.READY, description=DESCRIPTION))
    sent.append(Message(MessageName.FAILED, FAILURE))
    sent.append(Message(MessageName.FAILED, FAILURE, DESCRIPTION))
    for message in sent:
        assert send(here, message)
    reader = MessageReader(there)  # one read can bring several messages
    assert [reader.receive(_soon()) for _ in sent] == sent


def test_a_message_larger_than_a_read(pair: tuple[socket.socket, socket.socket]) -> None:
    here, there = pair
    large = Message(MessageName.FAILED, {**FAILURE, "paused_run": {"question": "?" * 500_000}})
    sender = threading.Thread(target=send, args=(here, large))
    sender.start()
    assert MessageReader(there).receive(_soon()) == large
    sender.join()


def test_a_message_in_pieces(pair: tuple[socket.socket, socket.socket]) -> None:
    here, there = pair
    reader = MessageReader(there)
    here.sendall(b'{"mess')
    assert reader.receive(time.monotonic() + 0.05) is NoMessage.TIMED_OUT
    here.sendall(b'age": "go"}\n')  # what came before the deadline is not lost
    assert reader.receive(_soon()) == Message(MessageName.GO)


def test_a_closed_socket(pair: tuple[socket.socket, socket.socket]) -> None:
    here, there = pair
    here.sendall(b'{"message": "go"}')  # without its end it is no message
    here.close()
    assert MessageReader(there).receive() is NoMessage.CLOSED


@pytest.mark.parametrize(
    "line",
    [
        b"",
        b"hello",
        b"\xff",
        b"[]",
        b"{}",
        b'{"message": "stop"}',
        b'{"message": ["go"]}',
        b'{"message": "failed"}',
        b'{"message": "go", "failure": {}}',
        b'{"message": "ready", "description": null}',
        b'{"message": "ready", "description": {"review": {}}}',
        b'{"message": "ready", "description": {"review": 1, "working_directory": "/x"}}',
        b'{"message": "started", "description": {"review": {}, "working_directory": "/x"}}',
    ],
)
def test_a_line_that_is_no_message(pair: tuple[socket.socket, socket.socket], line: bytes) -> None:
    here, there = pair
    here.sendall(line + b"\n")
    assert MessageReader(there).receive(_soon()) is NoMessage.INVALID


@pytest.mark.parametrize("ago", [0, 5])
def test_a_deadline_that_has_passed(pair: tuple[socket.socket, socket.socket], ago: int) -> None:
    assert MessageReader(pair[1]).receive(time.monotonic() - ago) is NoMessage.TIMED_OUT


def test_sending_to_a_side_that_is_gone(pair: tuple[socket.socket, socket.socket]) -> None:
    here, there = pair
    there.close()
    assert send(here, Message(MessageName.READY)) is False
