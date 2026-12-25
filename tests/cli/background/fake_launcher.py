"""A launcher that is not there: it keeps what a hook sends (slice 482)."""

from __future__ import annotations

from squadron.cli.background.messages import Message, MessageName


class FakeLauncher:
    """The other side of the exchange; *present* says whether it is still there for ``go``."""

    def __init__(self, *, present: bool = True) -> None:
        self.present = present
        self.messages: list[Message] = []
        self.closed = False

    @property
    def names(self) -> list[MessageName]:
        return [message.name for message in self.messages]

    def send(self, message: Message) -> None:
        assert not self.closed
        self.messages.append(message)

    def wait_for_go(self) -> bool:
        return self.present

    def close(self) -> None:
        self.closed = True
