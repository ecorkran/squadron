"""New background runs with real processes, and what ends or stops them (slice 482 D2, D3, D7)."""

from __future__ import annotations

import json
import os
import pty
import signal
import subprocess
import sys
from pathlib import Path

import pytest

from squadron.pipeline.run_lock import project_run_lock
from tests.cli.background.support import (
    LOCKING,
    NEEDS_CF,
    ONE_CALL,
    PAUSING,
    SQ,
    TWO_CALLS,
    CfMode,
    Finished,
    Scratch,
    finish,
    wait_for_end,
    wait_until,
)


def _failure(result: Finished) -> dict[str, object]:
    assert (result.code, result.stderr) == (1, "")
    failure = result.document["failure"]
    assert isinstance(failure, dict)
    return failure


def test_the_receipt_comes_before_the_answer_from_one_worker(scratch: Scratch) -> None:
    scratch.model.hold()
    # Reads the output to its end, which a worker that held it too would keep from coming.
    receipt = scratch.run_sq("run", ONE_CALL, "--background").document
    scratch.model.wait_for_request()
    assert scratch.workers() == [receipt["pid"]]
    assert scratch.manager.load(str(receipt["run_id"])).status == "running"
    scratch.model.release()
    scratch.wait_for_status(str(receipt["run_id"]), "completed")
    assert scratch.model.requests == 1


#: Takes the terminal on its input as its own, starts a run and stays, as a shell would.
_CALLER = """
import fcntl, pathlib, subprocess, sys, termios, time
fcntl.ioctl(0, termios.TIOCSCTTY, 0)
done = subprocess.run(sys.argv[2:], stdout=subprocess.PIPE)
target = pathlib.Path(sys.argv[1])
target.with_suffix(".part").write_bytes(done.stdout)
target.with_suffix(".part").rename(target)
time.sleep(600)
"""


def test_the_run_outlives_its_caller_and_the_terminal(scratch: Scratch, tmp_path: Path) -> None:
    scratch.model.hold()
    written = tmp_path / "receipt.json"
    ours, theirs = pty.openpty()
    caller = subprocess.Popen(
        [sys.executable, "-c", _CALLER, str(written), str(SQ), "run", ONE_CALL, "--background"],
        stdin=theirs,
        stdout=theirs,
        stderr=theirs,
        start_new_session=True,
    )
    os.close(theirs)
    try:
        wait_until(written.exists, "the receipt")
        receipt = json.loads(written.read_text())
        assert receipt["started"] is True
        scratch.model.wait_for_request()
    finally:
        os.killpg(caller.pid, signal.SIGKILL)
        caller.wait()
        os.close(ours)
    assert scratch.workers() == [receipt["pid"]]
    scratch.model.release()
    scratch.wait_for_status(receipt["run_id"], "completed")


def test_a_killed_launcher_leaves_only_a_log(scratch: Scratch) -> None:
    scratch.cf.set(CfMode.HANG)
    launcher = scratch.start_sq("run", NEEDS_CF, "--background", "--run-id", "again")
    hanging = scratch.cf.wait_for_hanging()
    (worker,) = scratch.workers()
    launcher.kill()
    wait_for_end(worker)
    wait_for_end(hanging)
    assert scratch.files() == {"again.log"}

    scratch.cf.set(CfMode.ANSWER)
    assert scratch.run_sq("run", NEEDS_CF, "--background", "--run-id", "again").code == 0
    scratch.wait_for_status("again", "completed")


def test_ctrl_c_leaves_nothing(scratch: Scratch) -> None:
    scratch.cf.set(CfMode.HANG)
    launcher = scratch.start_sq("run", NEEDS_CF, "--background")
    hanging = scratch.cf.wait_for_hanging()
    launcher.send_signal(signal.SIGINT)
    failure = _failure(finish(launcher))
    assert (failure["kind"], failure["message"]) == (
        "start_failed",
        "Interrupted. Nothing was started.",
    )
    wait_for_end(hanging)
    assert (scratch.workers(), scratch.files()) == ([], set())


def test_one_of_two_starts_gets_the_checkout(scratch: Scratch) -> None:
    scratch.model.hold()
    both = [scratch.start_sq("run", LOCKING, "--background") for _ in range(2)]
    refused, started = sorted((finish(start) for start in both), key=lambda each: -each.code)
    receipt, failure = started.document, _failure(refused)
    assert receipt["started"] is True
    assert failure["kind"] == "checkout_locked"
    holder = failure["holder"]
    assert isinstance(holder, dict) and holder["pid"] == receipt["pid"]

    third = _failure(scratch.run_sq("run", LOCKING, "--background"))
    assert third["kind"] == "checkout_locked"
    assert third["holder"] == {"pid": receipt["pid"], "run_id": receipt["run_id"]}
    assert scratch.files() == {f"{receipt['run_id']}{suffix}" for suffix in (".json", ".log")}


def test_the_checkout_is_held_by_no_run(scratch: Scratch) -> None:
    with project_run_lock(str(scratch.project)):
        failure = _failure(scratch.run_sq("run", LOCKING, "--background"))
    assert failure["kind"] == "checkout_locked"
    assert failure["holder"] == {"pid": os.getpid(), "run_id": None}


def test_until_stops_after_its_step(scratch: Scratch) -> None:
    receipt = scratch.run_sq("run", TWO_CALLS, "--background", "--until", "ask").document
    state = scratch.wait_for_status(str(receipt["run_id"]), "completed")
    assert [step.step_name for step in state.completed_steps] == ["ask"]
    assert scratch.model.requests == 1


def test_from_starts_at_its_step(scratch: Scratch) -> None:
    receipt = scratch.run_sq("run", TWO_CALLS, "--background", "--from", "again").document
    state = scratch.wait_for_status(str(receipt["run_id"]), "completed")
    assert [step.step_name for step in state.completed_steps] == ["again"]


@pytest.mark.parametrize("arguments", [[], ["--no-pause-hook"]])
def test_a_pause_starts_the_pause_command(scratch: Scratch, arguments: list[str]) -> None:
    config = Path.home() / ".config" / "squadron" / "config.toml"
    config.write_text('"pipeline.on_pause_command" = "touch"\n')
    receipt = scratch.run_sq("run", PAUSING, "--background", *arguments).document
    run_id = str(receipt["run_id"])
    scratch.wait_for_status(run_id, "paused")
    wait_for_end(int(str(receipt["pid"])))
    marker = scratch.project / run_id  # the command gets the run's id, in the run's directory
    if arguments:
        assert not marker.exists()
    else:
        wait_until(marker.exists, "the pause command")
