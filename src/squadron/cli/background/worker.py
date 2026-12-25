"""The process a background command runs in (slice 482 D1, D3).

Started by ``launcher.py`` as ``python -m``, always as the leader of a process group of its
own. Its first argument is a ``WorkerArgument``; the rest is the caller's own ``sq`` command
line, which it runs through the same application with a ``StartHook`` as Click's object.
"""

from __future__ import annotations

import dataclasses
import json
import logging
import os
import signal
import socket
import sys
import threading
from dataclasses import dataclass
from typing import Self

from squadron.cli.background.messages import Message, MessageName, MessageReader, send

_logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class WorkerArgument:
    """What the launcher tells its worker, as the JSON object of the first argument."""

    descriptor: int  # the worker's end of the socket pair
    run_id: str
    log_path: str

    def to_json(self) -> str:
        return json.dumps(dataclasses.asdict(self))

    @classmethod
    def from_json(cls, text: str) -> Self:
        return cls(**json.loads(text))


class LauncherSocket:
    """The worker's end of the exchange; a ``LauncherLink``.

    One thread is the only reader, from the first moment on. The launcher sends ``go`` and
    nothing else, so whatever comes first decides: ``go`` ends the thread, and anything else
    means that the launcher gave this start up. The thread then kills the whole process
    group, since a ``cf`` or a model session that hangs would keep the worker for ever.
    Nothing is recorded before ``go``, so nothing is lost.
    """

    def __init__(self, connection: socket.socket) -> None:
        self._connection = connection
        self._go = threading.Event()

    def watch(self) -> None:
        threading.Thread(target=self._read, name="launcher-watch", daemon=True).start()

    def send(self, message: Message) -> None:
        send(self._connection, message)

    def wait_for_go(self) -> bool:
        self._go.wait()  # without a launcher the process ends here instead
        return True

    def close(self) -> None:
        self._connection.close()

    def _read(self) -> None:
        received = MessageReader(self._connection).receive()
        if isinstance(received, Message) and received.name is MessageName.GO:
            self._go.set()
            return
        _logger.warning("the command that was starting this run is gone; ending")
        os.killpg(os.getpgrp(), signal.SIGKILL)


def main() -> None:
    argument = WorkerArgument.from_json(sys.argv.pop(1))
    # First of all, so that nothing this process starts can keep the socket open.
    os.set_inheritable(argument.descriptor, False)
    launcher = LauncherSocket(socket.socket(fileno=argument.descriptor))
    launcher.watch()

    # Only now: loading the application takes most of a second.
    from squadron.cli.app import app
    from squadron.cli.background.start_hook import StartHook

    app(prog_name="sq", obj=StartHook(launcher, argument.run_id, argument.log_path))


if __name__ == "__main__":
    main()
