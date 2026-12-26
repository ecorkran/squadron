"""Starting, waiting for and stopping a worker, with stand-ins (slice 482 D2, D3)."""

from __future__ import annotations

import json
import os
import signal
import subprocess
import sys
import threading
import time
from collections.abc import Iterator
from pathlib import Path

import pytest

from squadron.cli.background import launcher
from squadron.cli.background.launcher import (
    StartInterruptedError,
    StartResult,
    WorkerStart,
    start_worker,
)
from squadron.cli.background.messages import Description
from squadron.pipeline.run_liveness import process_alive
from tests.cli.background.stand_in import COMMAND, StandIn
from tests.cli.background.support import wait_for_end, wait_until

RECEIPT = "say('ready'); incoming.readline(); say('started')\n"
SLEEP = "time.sleep(600)\n"
#: A child in the worker's group, whose id the log gets.
WITH_CHILD = "print(subprocess.Popen(['sleep', '600']).pid)\n"


class Harness:
    """Runs one stand-in and keeps its log; whatever it leaves is killed after the test."""

    def __init__(self, directory: Path, monkeypatch: pytest.MonkeyPatch) -> None:
        self.log = directory / "run-1.log"
        self._monkeypatch = monkeypatch
        self._pids: list[int] = []

    def start(self, script: str) -> WorkerStart:
        self._monkeypatch.setattr(COMMAND, StandIn(script))
        with self.log.open("ab") as log_file:
            start = start_worker(["run", "x"], "run-1", log_file)
        self._pids.append(start.pid)
        return start

    def lines(self) -> list[str]:
        return self.log.read_text().splitlines()

    def child(self) -> int:
        """The process id that ``WITH_CHILD`` wrote."""
        return int(self.lines()[0])

    def close(self) -> None:
        for pid in self._pids:
            try:
                os.killpg(pid, signal.SIGKILL)
                os.waitpid(pid, 0)
            except (ProcessLookupError, PermissionError, ChildProcessError):
                pass  # already gone, as it should be


@pytest.fixture
def harness(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Iterator[Harness]:
    made = Harness(tmp_path, monkeypatch)
    yield made
    made.close()


def _set(monkeypatch: pytest.MonkeyPatch, *names: str, to: float = 0.5) -> None:
    for name in names:
        monkeypatch.setattr(launcher, name, to)


def test_a_receipt_is_for_a_process_nothing_of_the_callers_can_close(harness: Harness) -> None:
    start = harness.start(
        "print(json.dumps([os.getpid(), os.getsid(0), os.getpgrp(), sys.stdin.read(),"
        " os.path.samestat(os.fstat(0), os.stat('/dev/null'))]))\n"
        "try: os.open('/dev/tty', os.O_RDWR)\n"
        "except OSError: print('no terminal')\n"
        "print(sys.argv[3:], argument['run_id'], argument['log_path'])\n" + RECEIPT + SLEEP
    )
    assert start == WorkerStart(StartResult.STARTED, start.pid, go_sent=True)
    assert process_alive(start.pid)
    facts, terminal, given = harness.lines()
    assert json.loads(facts) == [start.pid, start.pid, start.pid, "", True]
    assert terminal == "no terminal"
    assert given == f"['run', 'x'] run-1 {harness.log}"
    assert start.pid != os.getsid(0)


def test_the_callers_output_closes_while_the_worker_runs(tmp_path: Path) -> None:
    caller = (
        "from pathlib import Path\n"
        "from squadron.cli.background import launcher\n"
        "from tests.cli.background.stand_in import StandIn\n"
        f"launcher.worker_command = StandIn({RECEIPT + SLEEP!r})\n"
        f"with Path({str(tmp_path / 'x.log')!r}).open('ab') as log:\n"
        "    print(launcher.start_worker([], 'x', log).pid)\n"
    )
    root = Path(__file__).parents[3]
    # Reads the output to its end, which never comes if the worker holds it too.
    done = subprocess.run(
        [sys.executable, "-c", caller],
        cwd=root,
        capture_output=True,
        text=True,
        timeout=60,
        check=True,
    )
    pid = int(done.stdout)
    assert process_alive(pid)
    os.killpg(pid, signal.SIGKILL)


@pytest.mark.parametrize(
    ("script", "result", "go_sent"),
    [
        pytest.param(SLEEP, StartResult.TIMED_OUT, False, id="no ready"),
        pytest.param("say('ready')\n" + SLEEP, StartResult.TIMED_OUT, True, id="no started"),
        pytest.param("sys.exit(3)\n", StartResult.LOST, False, id="ends before ready"),
        pytest.param(
            "say('ready'); incoming.readline(); sys.exit(3)\n",
            StartResult.LOST,
            True,
            id="ends before started",
        ),
        pytest.param(
            "connection.sendall(b'hello\\n')\n" + SLEEP, StartResult.LOST, False, id="no message"
        ),
        pytest.param("say('started')\n" + SLEEP, StartResult.LOST, False, id="wrong message"),
    ],
)
def test_no_receipt_leaves_no_process(
    harness: Harness,
    monkeypatch: pytest.MonkeyPatch,
    script: str,
    result: StartResult,
    go_sent: bool,
) -> None:
    _set(monkeypatch, "READY_TIMEOUT_S", "STARTED_TIMEOUT_S", to=3)
    _set(monkeypatch, "END_TIMEOUT_S", to=30)  # a loaded machine must not change the exit code
    start = harness.start(WITH_CHILD + script)
    assert (start.result, start.go_sent, start.failure) == (result, go_sent, None)
    assert start.exit_code == (3 if "sys.exit(3)" in script else -signal.SIGTERM)
    assert process_alive(start.pid) is False
    wait_for_end(harness.child())


@pytest.mark.parametrize("before", ["", "say('ready'); incoming.readline()\n"])
def test_a_failure_brings_its_payload(harness: Harness, before: str) -> None:
    failure = {"kind": "run_live", "message": "m", "holder": None, "paused_run": None}
    start = harness.start(f"{before}say('failed', failure=json.loads({json.dumps(failure)!r}))\n")
    assert (start.result, start.go_sent) == (StartResult.FAILED, bool(before))
    assert start.failure == failure
    assert process_alive(start.pid) is False


DESCRIBE = """
def described(target):
    return {"review": {"type": "slice", "target": target}, "working_directory": "/x"}
"""


@pytest.mark.parametrize(
    ("script", "target"),
    [
        pytest.param("say('ready', description=described('1')); incoming.readline()", "1", id="ready"),
        pytest.param("say('failed', failure={}, description=described('2'))", "2", id="failed"),
        pytest.param(
            "say('ready', description=described('1')); incoming.readline()\n"
            "say('failed', failure={}, description=described('2'))",
            "2",
            id="the last one",
        ),
        pytest.param(
            "say('ready', description=described('1')); incoming.readline()\nsay('failed', failure={})",
            "1",
            id="only the first has one",
        ),
        pytest.param("say('failed', failure={})", None, id="none"),
    ],
)
def test_what_the_worker_described(harness: Harness, script: str, target: str | None) -> None:
    start = harness.start(DESCRIBE + script + "\n")
    expected = None if target is None else Description({"type": "slice", "target": target}, "/x")
    assert start.description == expected


def test_a_receipt_has_the_description(harness: Harness) -> None:
    start = harness.start(
        DESCRIBE + "say('ready', description=described('1')); incoming.readline()\n"
        "say('started')\n" + SLEEP
    )
    try:
        assert (start.result, start.go_sent) == (StartResult.STARTED, True)
        assert start.description == Description({"type": "slice", "target": "1"}, "/x")
    finally:
        os.killpg(start.pid, signal.SIGKILL)
        os.waitpid(start.pid, 0)


def test_a_worker_that_ignores_sigterm_is_killed(
    harness: Harness, monkeypatch: pytest.MonkeyPatch
) -> None:
    _set(monkeypatch, "READY_TIMEOUT_S", to=3)
    _set(monkeypatch, "TERMINATE_TIMEOUT_S")
    start = harness.start("ignore_sigterm()\n" + WITH_CHILD + SLEEP)
    assert (start.result, start.exit_code) == (StartResult.TIMED_OUT, -signal.SIGKILL)
    wait_for_end(harness.child())


def test_ctrl_c_stops_the_worker_and_is_raised_again(harness: Harness) -> None:
    def interrupt() -> None:
        wait_until(lambda: harness.log.exists() and harness.lines(), "the worker to run")
        os.kill(os.getpid(), signal.SIGINT)

    thread = threading.Thread(target=interrupt)
    thread.start()
    with pytest.raises(StartInterruptedError) as raised:
        harness.start(WITH_CHILD + SLEEP)
    thread.join()
    assert isinstance(raised.value, KeyboardInterrupt)
    start = raised.value.start
    assert start.result is StartResult.INTERRUPTED
    assert start.go_sent is False and process_alive(start.pid) is False
    wait_for_end(harness.child())


def test_a_later_child_of_the_worker_does_not_hold_the_socket(harness: Harness) -> None:
    child = (
        "import os, sys\n"
        "try: os.fstat(int(sys.argv[1])); print('open')\n"
        "except OSError: print('closed')"
    )
    harness.start(
        RECEIPT + f"subprocess.run([sys.executable, '-c', {child!r}, str(argument['descriptor'])],"
        " close_fds=False)\n" + SLEEP
    )
    wait_until(harness.lines, "the child's answer")
    assert harness.lines() == ["closed"]


def test_the_bounds_keep_the_command_under_35_seconds() -> None:
    bounds = (
        launcher.READY_TIMEOUT_S,
        launcher.STARTED_TIMEOUT_S,
        launcher.END_TIMEOUT_S,
        launcher.TERMINATE_TIMEOUT_S,
    )
    assert bounds == (20, 5, 1, 5)


def test_the_bound_counts_from_the_start_of_the_worker(
    harness: Harness, monkeypatch: pytest.MonkeyPatch
) -> None:
    _set(monkeypatch, "READY_TIMEOUT_S", to=1)
    before = time.monotonic()
    assert harness.start(SLEEP).result is StartResult.TIMED_OUT
    assert time.monotonic() - before < 4
