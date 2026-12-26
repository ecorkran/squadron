"""``sq run --resume <run id> --background`` (slice 482 D1, D8, D9).

Why a resume is refused has a case per kind in ``background/resume_failure_cases.py``.
"""

from __future__ import annotations

import json
import os
import signal
import subprocess
import sys
from datetime import UTC, datetime, timedelta
from pathlib import Path

import pytest
from typer.testing import CliRunner

from squadron.cli.app import app
from squadron.cli.commands.run_background import REFUSED_WITH_RESUME
from squadron.pipeline.executor import ExecutionStatus, PipelineResult
from squadron.pipeline.owned_record import RunOwner
from squadron.pipeline.run_claim import claim_lock
from squadron.pipeline.state import StateManager
from tests.cli.background.resume_failure_cases import CLAIM
from tests.cli.background.stand_in import COMMAND, StandIn
from tests.cli.background.support import (
    NO_MODEL,
    ONE_CALL,
    OTHER_ALIAS,
    PAUSING,
    PAUSING_ON_MODEL,
    Finished,
    Scratch,
    finish,
    wait_for_end,
    wait_until,
)

RUN = "run-1"


# --- what is refused before there is a worker --------------------------------


def _refusal(*arguments: str) -> dict[str, object]:
    result = CliRunner().invoke(app, ["run", *arguments, "--background"])
    if result.exception is not None and not isinstance(result.exception, SystemExit):
        raise result.exception
    assert (result.exit_code, result.stderr) == (1, "")
    failure = json.loads(result.stdout)["failure"]
    assert isinstance(failure, dict)
    return failure


def _record(directory: Path | None, owner: RunOwner | None = None) -> StateManager:
    manager = StateManager()
    where = None if directory is None else str(directory)
    manager.init_run(ONE_CALL, {}, RUN, owner=owner, working_directory=where)
    return manager


@pytest.mark.usefixtures("no_worker")
def test_an_id_that_is_a_path_is_never_used(monkeypatch: pytest.MonkeyPatch) -> None:
    manager = _record(None)
    (manager.runs_dir / f"{RUN}.json").rename(manager.runs_dir.parent / "x.json")

    def fail(*_: object) -> None:
        raise AssertionError("a record was read")

    monkeypatch.setattr(StateManager, "load", fail)
    assert _refusal("--resume", "../x")["kind"] == "invalid_run_id"
    assert list(manager.runs_dir.iterdir()) == []


@pytest.mark.usefixtures("no_worker")
@pytest.mark.parametrize("flag", REFUSED_WITH_RESUME.values())
def test_an_option_of_a_new_run(flag: str) -> None:
    failure = _refusal("--resume", RUN, flag, *(["other"] if flag == "--run-id" else []))
    assert (failure["kind"], failure["message"]) == (
        "invalid_parameter",
        f"{flag} cannot be combined with --resume.",
    )


@pytest.mark.usefixtures("no_worker")
def test_a_missing_and_an_unreadable_record(tmp_path: Path) -> None:
    assert _refusal("--resume", RUN)["kind"] == "run_not_found"
    (_record(tmp_path).runs_dir / f"{RUN}.json").write_text("{")
    assert _refusal("--resume", RUN)["kind"] == "run_unreadable"


@pytest.mark.usefixtures("no_worker")
def test_a_live_run(tmp_path: Path) -> None:
    _record(tmp_path, RunOwner.current(30))
    failure = _refusal("--resume", RUN)
    assert failure["kind"] == "run_live"
    assert failure["holder"] == {"pid": os.getpid(), "run_id": RUN}


@pytest.mark.usefixtures("no_worker")
def test_a_stale_run_is_left_to_a_plain_resume(tmp_path: Path) -> None:
    manager = _record(tmp_path, RunOwner.current(1))
    path = manager.runs_dir / f"{RUN}.json"
    record = json.loads(path.read_text())
    record["heartbeat_at"] = (datetime.now(UTC) - timedelta(hours=1)).isoformat()
    path.write_text(json.dumps(record))
    failure = _refusal("--resume", RUN)
    assert failure["kind"] == "run_live"
    assert failure["holder"] == {"pid": os.getpid(), "run_id": RUN}
    assert f"To take the run over: sq run --resume {RUN}" in str(failure["message"])


@pytest.mark.usefixtures("no_worker")
def test_a_run_whose_directory_is_gone(tmp_path: Path) -> None:
    gone = tmp_path / "gone"
    manager = _record(gone)
    manager.finalize(RUN, PipelineResult(ONE_CALL, ExecutionStatus.FAILED, []))
    (manager.runs_dir / f"{RUN}.log").write_text("earlier output\n")
    before = {path.name: path.read_bytes() for path in manager.runs_dir.glob(f"{RUN}.*")}

    failure = _refusal("--resume", RUN)

    assert (failure["kind"], failure["message"]) == (
        "directory_missing",
        f"run {RUN} started in {gone}, which no longer exists.",
    )
    assert {path.name: path.read_bytes() for path in manager.runs_dir.glob(f"{RUN}.*")} == before


def test_a_run_without_a_directory(scratch: Scratch, no_worker: None) -> None:
    manager = _record(None)
    manager.finalize(RUN, PipelineResult(ONE_CALL, ExecutionStatus.FAILED, []))
    failure = _refusal("--resume", RUN)
    assert failure["kind"] == "directory_unknown"
    assert f"sq run --resume {RUN}" in str(failure["message"])

    assert scratch.run_sq("run", "--resume", RUN).code == 0
    assert manager.load(RUN).status == "completed"


# --- with real processes -----------------------------------------------------


def _pause(scratch: Scratch, pipeline: str = PAUSING) -> None:
    """Leave ``RUN`` paused, after one model request, with its first worker gone."""
    receipt = scratch.run_sq("run", pipeline, "--background", "--run-id", RUN).document
    scratch.wait_for_status(RUN, "paused")
    wait_for_end(int(str(receipt["pid"])))


def _failure(result: Finished) -> dict[str, object]:
    assert (result.code, result.stderr) == (1, "")
    failure = result.document["failure"]
    assert isinstance(failure, dict)
    return failure


def _wait(scratch: Scratch, *arguments: str) -> dict[str, object]:
    return scratch.run_sq("runs", "wait", RUN, "--json", *arguments).document


def _log(scratch: Scratch) -> Path:
    return scratch.runs_dir / f"{RUN}.log"


def _assert_resumed_in_its_project(receipt: dict[str, object], scratch: Scratch) -> None:
    """The receipt is for a resume in the run's own directory, not in the caller's."""
    assert receipt["failure"] is None
    assert (receipt["started"], receipt["resumed"]) == (True, True)
    assert receipt["working_directory"] == str(scratch.project)


def test_an_accepted_pause_goes_on_from_another_directory(scratch: Scratch, tmp_path: Path) -> None:
    _pause(scratch)
    earlier = _log(scratch).read_text()
    result = scratch.run_sq(
        "run", "--resume", RUN, "--decision", "accept", "--background", cwd=tmp_path
    )
    assert (result.code, result.stderr) == (0, "")
    receipt = result.document
    assert receipt == {
        "kind": "run",
        "started": True,
        "run_id": RUN,
        "pipeline": PAUSING,
        "resumed": True,
        "review": None,
        "working_directory": str(scratch.project),
        "log_path": str(_log(scratch)),
        "pid": receipt["pid"],
        "failure": None,
    }
    assert _wait(scratch)["status"] == "completed"
    assert scratch.model.requests == 1  # accepting asks the model nothing
    log = _log(scratch).read_text()
    assert earlier and log.startswith(earlier)
    assert f"Resuming {RUN} in {scratch.project}" in log[len(earlier) :]


def test_a_paused_run_with_another_model(scratch: Scratch, tmp_path: Path) -> None:
    _pause(scratch, PAUSING_ON_MODEL)
    resume = ["run", "--resume", RUN, "--model", OTHER_ALIAS, "--background"]
    _assert_resumed_in_its_project(scratch.run_sq(*resume, cwd=tmp_path).document, scratch)
    assert _wait(scratch)["status"] == "paused"  # the loop ran again and is exhausted again
    assert scratch.model.asked == ["stub-model", "other-model"]

    # The run keeps that model: the next resume does not have to name it (#429).
    assert scratch.run_sq("run", "--resume", RUN).code == 0
    assert scratch.model.asked[2:] == ["other-model"]


def test_the_old_pause_is_gone_with_the_receipt(scratch: Scratch, tmp_path: Path) -> None:
    _pause(scratch)
    scratch.model.hold()
    resume = ["run", "--resume", RUN, "--instructions", "try again", "--background"]
    receipt = scratch.run_sq(*resume, cwd=tmp_path).document
    _assert_resumed_in_its_project(receipt, scratch)
    now = _wait(scratch, "--timeout", "0")
    assert (now["status"], now["liveness"], now["checkpoint"]) == ("running", "live", None)
    scratch.model.wait_for_request(2)

    failure = _failure(scratch.run_sq(*resume))
    assert failure["kind"] == "run_live"
    assert failure["holder"] == {"pid": receipt["pid"], "run_id": RUN}

    scratch.model.release()
    after = _wait(scratch)
    assert after["status"] == "paused"
    assert str(after["updated_at"]) > str(now["updated_at"])


def test_a_failed_run_with_another_model_and_then_a_plain_resume(
    scratch: Scratch, tmp_path: Path
) -> None:
    manager = scratch.manager
    manager.init_run(NO_MODEL, {}, RUN, working_directory=str(scratch.project))
    manager.finalize(RUN, PipelineResult(NO_MODEL, ExecutionStatus.FAILED, []))
    scratch.model.hold()
    resume = ["run", "--resume", RUN, "--model", "stub"]
    receipt = scratch.run_sq(*resume, "--background", cwd=tmp_path).document
    _assert_resumed_in_its_project(receipt, scratch)
    assert receipt["pipeline"] == NO_MODEL
    scratch.model.wait_for_request()
    os.kill(int(str(receipt["pid"])), signal.SIGKILL)
    wait_for_end(int(str(receipt["pid"])))
    assert _wait(scratch, "--timeout", "0")["liveness"] == "orphaned"

    scratch.model.release()
    assert scratch.run_sq(*resume).code == 0
    outcome = _wait(scratch)
    assert (outcome["status"], outcome["log_path"]) == ("completed", str(_log(scratch)))


def test_a_killed_run_goes_on_in_the_background(scratch: Scratch) -> None:
    scratch.model.hold()
    receipt = scratch.run_sq("run", ONE_CALL, "--background", "--run-id", RUN).document
    scratch.model.wait_for_request()
    os.kill(int(str(receipt["pid"])), signal.SIGKILL)
    wait_for_end(int(str(receipt["pid"])))
    scratch.model.release()
    assert scratch.run_sq("run", "--resume", RUN, "--background").document["started"] is True
    assert _wait(scratch)["status"] == "completed"


def test_one_of_two_background_resumes_gets_the_run(scratch: Scratch) -> None:
    _pause(scratch)
    scratch.model.hold()
    both = [scratch.start_sq("run", "--resume", RUN, "--background") for _ in range(2)]
    refused, started = sorted((finish(resume) for resume in both), key=lambda each: -each.code)
    assert started.document["started"] is True
    assert _failure(refused)["kind"] == "run_live"
    assert scratch.workers() == [started.document["pid"]]
    scratch.model.release()
    assert _wait(scratch)["status"] == "paused"
    assert scratch.model.requests == 2


def test_a_background_and_a_plain_resume(scratch: Scratch) -> None:
    _pause(scratch)
    scratch.model.hold()
    plain = scratch.start_sq("run", "--resume", RUN)
    background = finish(scratch.start_sq("run", "--resume", RUN, "--background"))
    if background.code == 0:
        assert finish(plain).code == 1
        scratch.model.release()
    else:
        assert _failure(background)["kind"] == "run_live"
        scratch.model.wait_for_request(2)
        assert plain.poll() is None
        scratch.model.release()
        _ended(plain)
    assert _wait(scratch)["status"] == "paused"
    assert scratch.model.requests == 2


def _ended(process: subprocess.Popen[str]) -> None:
    assert "still running" not in finish(process).stdout


def test_a_claim_that_waits_too_long(scratch: Scratch) -> None:
    _pause(scratch)
    before = (scratch.runs_dir / f"{RUN}.json").read_bytes()
    with claim_lock(scratch.runs_dir, "another"):
        failure = _failure(scratch.run_sq("run", "--resume", RUN, "--background"))
    assert (failure["kind"], failure["holder"]) == ("run_live", None)
    assert "another resume is claiming a run" in str(failure["message"])
    assert (scratch.runs_dir / f"{RUN}.json").read_bytes() == before


def test_an_unconfirmed_resume_offers_the_old_pause(
    scratch: Scratch, monkeypatch: pytest.MonkeyPatch
) -> None:
    _pause(scratch)
    paused = _wait(scratch)
    arguments = ["run", "--resume", RUN, "--background"]
    monkeypatch.setattr(COMMAND, StandIn(CLAIM + "sys.exit(3)\n"))
    monkeypatch.setattr(sys, "argv", ["sq", *arguments])
    result = CliRunner().invoke(app, arguments)
    failure = _failure(Finished(result.exit_code, result.stdout, result.stderr))
    assert failure["kind"] == "start_unconfirmed"

    outcome = _wait(scratch, "--timeout", "0")
    assert (outcome["status"], outcome["liveness"]) == ("running", "orphaned")
    assert paused["resume_options"]
    assert outcome["resume_options"] == paused["resume_options"]


def test_a_second_pause_starts_the_pause_command(scratch: Scratch) -> None:
    _pause(scratch)
    marker = scratch.project / RUN
    assert not marker.exists()
    config = Path.home() / ".config" / "squadron" / "config.toml"
    config.write_text('"pipeline.on_pause_command" = "touch"\n')
    assert scratch.run_sq("run", "--resume", RUN, "--background").code == 0
    wait_until(marker.exists, "the pause command")
    assert scratch.manager.load(RUN).status == "paused"
