"""Workers that misbehave on purpose, in place of the real one (slice 482 D3)."""

from __future__ import annotations

import sys
from collections.abc import Sequence

from squadron.cli.background.worker import WorkerArgument
from tests.cli.background.support import WORKER_MODULE

COMMAND = "squadron.cli.background.launcher.worker_command"

_PRELUDE = """
import json, os, signal, socket, subprocess, sys, time
argument = json.loads(sys.argv[1])
os.set_inheritable(argument["descriptor"], False)  # as the worker does
connection = socket.socket(fileno=argument["descriptor"])
incoming = connection.makefile()

def say(name, **more):
    connection.sendall(json.dumps({"message": name, **more}).encode() + b"\\n")

def ignore_sigterm():
    signal.signal(signal.SIGTERM, signal.SIG_IGN)
"""


class StandIn:
    """Replaces ``worker_command()``: a Python script that starts with the prelude above.

    Unlike the worker it does not watch the socket, so only the launcher can end it.
    """

    def __init__(self, script: str) -> None:
        self._script = _PRELUDE + script

    def __call__(self, argument: WorkerArgument, arguments: Sequence[str]) -> list[str]:
        # The module's name is there for Scratch.workers(), which finds a worker by it.
        command = [sys.executable, "-u", "-c", self._script, argument.to_json(), WORKER_MODULE]
        return [*command, *arguments]
