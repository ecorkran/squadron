"""The worker, driven by a socket of the test instead of a launcher (slice 482 D1, D3)."""

from __future__ import annotations

import signal
import socket
import subprocess
import sys
import time
from collections.abc import Iterator
from dataclasses import dataclass
from pathlib import Path

import pytest

from squadron.cli.background.messages import Message, MessageName, MessageReader, NoMessage, send
from squadron.cli.background.worker import WorkerArgument
from tests.cli.background.support import (
    NEEDS_CF,
    ONE_CALL,
    PATIENCE_S,
    WORKER_MODULE,
    CfMode,
    Scratch,
    wait_for_end,
)

RUN = "worker-run"


@dataclass
class Driven:
    process: subprocess.Popen[bytes]
    connection: socket.socket
    reader: MessageReader

    def receive(self) -> Message | NoMessage:
        return self.reader.receive(time.monotonic() + PATIENCE_S)

    def go(self) -> None:
        assert send(self.connection, Message(MessageName.GO))

    def wait(self) -> int:
        return self.process.wait(PATIENCE_S)


class Driver:
    """Starts workers as the launcher does, each in a session of its own."""

    def __init__(self, scratch: Scratch) -> None:
        self.scratch = scratch
        self.log = scratch.runs_dir / f"{RUN}.log"
        self._connections: list[socket.socket] = []

    def start(self, *arguments: str) -> Driven:
        ours, theirs = socket.socketpair()
        self._connections.append(ours)
        argument = WorkerArgument(theirs.fileno(), RUN, str(self.log)).to_json()
        with theirs, self.log.open("ab") as log:
            process = subprocess.Popen(
                [sys.executable, "-u", "-P", "-m", WORKER_MODULE, argument, *arguments],
                cwd=self.scratch.project,
                stdin=subprocess.DEVNULL,
                stdout=log,
                stderr=log,
                pass_fds=[theirs.fileno()],
                start_new_session=True,
            )
        return Driven(process, ours, MessageReader(ours))

    def close(self) -> None:
        for connection in self._connections:
            connection.close()


@pytest.fixture
def driver(scratch: Scratch) -> Iterator[Driver]:
    made = Driver(scratch)
    yield made
    made.close()


def test_a_failure_is_sent_and_the_worker_ends(driver: Driver) -> None:
    worker = driver.start("run", "nosuch")
    received = worker.receive()
    assert isinstance(received, Message) and received.failure is not None
    assert received.failure["kind"] == "unknown_pipeline"
    assert worker.receive() is NoMessage.CLOSED
    assert worker.wait() == 1
    assert "Pipeline 'nosuch' not found." in driver.log.read_text()


def test_a_command_without_the_hook_closes_without_a_message(driver: Driver) -> None:
    worker = driver.start("--version")
    assert worker.receive() is NoMessage.CLOSED
    assert worker.wait() == 0
    assert driver.log.read_text().startswith("squadron ")


def test_a_launcher_that_closes_instead_of_go_gets_no_run(driver: Driver) -> None:
    worker = driver.start("run", ONE_CALL)
    assert worker.receive() == Message(MessageName.READY)
    worker.connection.close()
    assert worker.wait() == -signal.SIGKILL
    assert not driver.scratch.manager.has_record(RUN)
    assert driver.scratch.model.requests == 0


def test_a_launcher_that_closes_while_cf_hangs_ends_both(driver: Driver) -> None:
    driver.scratch.cf.set(CfMode.HANG)
    worker = driver.start("run", NEEDS_CF)
    cf = driver.scratch.cf.wait_for_hanging()
    worker.connection.close()
    assert worker.wait() == -signal.SIGKILL
    wait_for_end(cf)
    assert not driver.scratch.manager.has_record(RUN)


def test_a_launcher_that_closes_after_go_leaves_the_run(driver: Driver) -> None:
    worker = driver.start("run", ONE_CALL)
    assert worker.receive() == Message(MessageName.READY)
    worker.go()
    worker.connection.close()
    assert worker.wait() == 0, driver.log.read_text()
    state = driver.scratch.manager.load(RUN)
    assert state.status == "completed"
    assert state.log_path == str(driver.log)


def test_the_projects_own_modules_are_not_imported(driver: Driver) -> None:
    (driver.scratch.project / "json.py").write_text("raise RuntimeError('the wrong json')\n")
    worker = driver.start("--version")
    assert worker.receive() is NoMessage.CLOSED
    assert worker.wait() == 0, driver.log.read_text()


def test_the_worker_watches_before_the_application_is_loaded() -> None:
    """Its module loads without the application, whose imports take most of the start."""
    code = f"import sys, {WORKER_MODULE}; print('squadron.cli.app' in sys.modules)"
    result = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, check=True)
    assert result.stdout == "False\n"


def test_the_socket_is_not_passed_on(tmp_path: Path) -> None:
    """The application meets a descriptor that nothing it starts can inherit."""
    code = (
        "import json, os, sys, types\n"
        "from squadron.cli.background import worker\n"
        "descriptor = json.loads(sys.argv[1])['descriptor']\n"
        "stub = types.ModuleType('squadron.cli.app')\n"
        "stub.app = lambda **_: print(os.get_inheritable(descriptor), sys.argv[1:])\n"
        "sys.modules['squadron.cli.app'] = stub\n"
        "worker.main()\n"
    )
    ours, theirs = socket.socketpair()
    with ours, theirs:
        argument = WorkerArgument(theirs.fileno(), RUN, str(tmp_path / "x.log")).to_json()
        result = subprocess.run(
            [sys.executable, "-c", code, argument, "run", "x"],
            pass_fds=[theirs.fileno()],
            capture_output=True,
            text=True,
            check=True,
        )
    assert result.stdout == "False ['run', 'x']\n"
