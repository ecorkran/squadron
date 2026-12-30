"""One claim of a run at a time (slice 482 D8)."""

from __future__ import annotations

import subprocess
import sys
import time
from pathlib import Path

import pytest

from squadron.core.file_lock import lock_exclusive_nowait
from squadron.pipeline.executor import ExecutionStatus, PipelineResult
from squadron.pipeline.owned_record import RunOwner
from squadron.pipeline.run_claim import CLAIM_LOCK_NAME, CLAIM_WAIT_S, RunLiveError, claim_lock
from squadron.pipeline.state import StateManager

ROUNDS = 20

# Claims each run named on stdin when told to, says how it went, and stays alive to the
# end, so that a run it claimed has a live owner.
CLAIMER = """
import sys
from pathlib import Path
from squadron.pipeline.run_claim import RunLiveError
from squadron.pipeline.owned_record import RunOwner
from squadron.pipeline.state import StateManager

manager = StateManager(runs_dir=Path(sys.argv[1]))
print("up", flush=True)
for line in sys.stdin:
    try:
        manager.claim(line.strip(), RunOwner.current(30))
        print("claimed", flush=True)
    except RunLiveError:
        print("live", flush=True)
"""


def _paused_run(manager: StateManager, run_id: str) -> str:
    manager.init_run("p", {}, run_id)
    manager.finalize(run_id, PipelineResult("p", ExecutionStatus.PAUSED, []))
    return run_id


def test_of_two_processes_that_claim_at_once_one_succeeds(tmp_path: Path) -> None:
    manager = StateManager(runs_dir=tmp_path)
    claimers = [
        subprocess.Popen(
            [sys.executable, "-c", CLAIMER, str(tmp_path)],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            text=True,
        )
        for _ in range(2)
    ]
    try:
        for claimer in claimers:
            assert claimer.stdout is not None and claimer.stdout.readline() == "up\n"
        for number in range(ROUNDS):
            run_id = _paused_run(manager, f"run-{number}")
            for claimer in claimers:
                assert claimer.stdin is not None
                claimer.stdin.write(f"{run_id}\n")
                claimer.stdin.flush()
            answers = [c.stdout.readline().strip() for c in claimers if c.stdout is not None]

            assert sorted(answers) == ["claimed", "live"]
            owner = manager.load(run_id).owner
            assert owner is not None and owner.pid == claimers[answers.index("claimed")].pid
    finally:
        for claimer in claimers:
            claimer.kill()
            claimer.communicate()


def test_a_held_lock_refuses_the_claim_after_the_wait_and_changes_nothing(tmp_path: Path) -> None:
    manager = StateManager(runs_dir=tmp_path)
    run_id = _paused_run(manager, "run-a")
    before = (tmp_path / "run-a.json").read_bytes()

    with (tmp_path / CLAIM_LOCK_NAME).open("a") as holder:
        lock_exclusive_nowait(holder)
        started = time.monotonic()
        with pytest.raises(RunLiveError, match="another resume") as refused:
            manager.claim(run_id, RunOwner.current(30))

    assert time.monotonic() - started >= CLAIM_WAIT_S
    assert (refused.value.run_id, refused.value.owner) == (run_id, None)
    assert (tmp_path / "run-a.json").read_bytes() == before


def test_the_lock_is_free_again_after_a_claim_and_after_an_error(tmp_path: Path) -> None:
    with pytest.raises(KeyError), claim_lock(tmp_path, "run-a"):
        raise KeyError("in the block")

    with claim_lock(tmp_path, "run-a"):
        pass


@pytest.mark.parametrize(
    ("given", "recorded"), [("/runs/new.log", "/runs/new.log"), (None, "/runs/old.log")]
)
def test_a_claim_records_its_log_or_keeps_the_one_there(
    tmp_path: Path, given: str | None, recorded: str
) -> None:
    manager = StateManager(runs_dir=tmp_path)
    run_id = manager.init_run("p", {}, log_path="/runs/old.log")
    manager.finalize(run_id, PipelineResult("p", ExecutionStatus.PAUSED, []))

    manager.claim(run_id, RunOwner.current(30), log_path=given)

    assert manager.load(run_id).log_path == recorded


def test_the_lock_file_is_not_a_run(tmp_path: Path) -> None:
    """What ``sq runs list`` and ``sq runs prune`` read leaves the lock file out."""
    manager = StateManager(runs_dir=tmp_path)
    with claim_lock(tmp_path, "run-a"):
        pass

    scan = manager.scan_runs()

    assert (tmp_path / CLAIM_LOCK_NAME).exists()
    assert (scan.states, scan.unreadable, manager.list_runs()) == ([], [], [])
