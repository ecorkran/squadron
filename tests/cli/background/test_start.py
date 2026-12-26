"""What every command with ``--background`` shares (slice 482 D2, D4)."""

from __future__ import annotations

import json
import os
import sys
from collections.abc import Callable
from pathlib import Path
from typing import BinaryIO

import pytest
import typer

from squadron.cli.background import start as start_module
from squadron.cli.background.launcher import StartInterruptedError, StartResult, WorkerStart
from squadron.cli.background.messages import Description
from squadron.cli.background.start import (
    BackgroundStart,
    check_platform,
    print_start,
    start_failure,
)
from squadron.cli.background.start_failure import StartFailure
from squadron.pipeline.background_review import BackgroundReviewStore
from squadron.pipeline.start_failure_kind import StartFailureKind
from tests.pipeline.review_record_support import review_record

LOST = WorkerStart(StartResult.LOST, 7, go_sent=False, exit_code=3)
TIMED_OUT = WorkerStart(StartResult.TIMED_OUT, 7, go_sent=False, exit_code=-15)


@pytest.mark.parametrize("platform", ["darwin", "linux"])
def test_a_supported_platform(monkeypatch: pytest.MonkeyPatch, platform: str) -> None:
    monkeypatch.setattr(sys, "platform", platform)
    check_platform()


def test_another_platform(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(sys, "platform", "win32")
    with pytest.raises(StartFailure) as raised:
        check_platform()
    assert raised.value.kind is StartFailureKind.UNSUPPORTED_PLATFORM
    assert raised.value.message == "--background works on macOS and Linux, not on win32."


@pytest.mark.parametrize(
    ("before", "written", "message"),
    [
        pytest.param(b"", b"one\ntwo\n", "one\ntwo", id="fewer than 20 lines"),
        pytest.param(
            b"",
            "".join(f"line {n}\n" for n in range(30)).encode(),
            "\n".join(f"line {n}" for n in range(10, 30)),
            id="more",
        ),
        pytest.param(b"an earlier start\n", b"\nthis one\n\n", "this one", id="offset"),
        pytest.param(b"", b"caf\xe9\n", "caf\ufffd", id="not UTF-8"),
        pytest.param(
            b"an earlier start\n",
            b"",
            "The worker ended with exit code 3 and wrote nothing.",
            id="none",
        ),
    ],
)
def test_the_message_comes_from_the_log(
    tmp_path: Path, before: bytes, written: bytes, message: str
) -> None:
    log = tmp_path / "run-1.log"
    log.write_bytes(before + written)
    assert start_failure(LOST, log, len(before)) == {
        "kind": "start_failed",
        "message": message,
        "holder": None,
        "paused_run": None,
    }


@pytest.mark.parametrize(("written", "more"), [(b"", ""), (b"asking cf\n", "\nasking cf")])
def test_a_timeout_says_so(tmp_path: Path, written: bytes, more: str) -> None:
    log = tmp_path / "run-1.log"
    log.write_bytes(written)
    failure = start_failure(TIMED_OUT, log, 0)
    assert failure["kind"] == "start_timeout"
    assert failure["message"] == (
        f"The start took too long and was stopped. Nothing was started.{more}"
    )


def test_the_workers_own_words_come_first(tmp_path: Path) -> None:
    said = StartFailure(StartFailureKind.RUN_LIVE, "m", holder={"pid": 1, "run_id": "r"}).document()
    log = tmp_path / "run-1.log"
    log.write_text("Error: m\n")
    start = WorkerStart(StartResult.FAILED, 7, go_sent=True, failure=said, exit_code=1)
    assert start_failure(start, log, 0) == said


def test_a_log_that_cannot_be_read_is_named(tmp_path: Path) -> None:
    failure = start_failure(LOST, tmp_path / "gone.log", 0)
    assert failure["kind"] == "start_failed"
    assert "gone.log" in str(failure["message"])


def test_a_receipt(capsys: pytest.CaptureFixture[str]) -> None:
    with pytest.raises(typer.Exit) as raised:
        print_start("run", {"run_id": "r"}, pid=7)
    assert raised.value.exit_code == 0
    out, err = capsys.readouterr()
    document = {"kind": "run", "started": True, "run_id": "r", "pid": 7, "failure": None}
    assert (out, err) == (json.dumps(document, indent=2) + "\n", "")
    assert list(json.loads(out)) == list(document)


def test_a_failure(capsys: pytest.CaptureFixture[str]) -> None:
    failure = StartFailure(StartFailureKind.START_FAILED, "[red]m[/red]").document()
    with pytest.raises(typer.Exit) as raised:
        print_start("run", {"run_id": None}, failure=failure)
    assert raised.value.exit_code == 1
    assert json.loads(capsys.readouterr().out) == {
        "kind": "run",
        "started": False,
        "run_id": None,
        "pid": None,
        "failure": failure,
    }


# --- BackgroundStart (slice 484 D1), with the records of reviews ----------------

REVIEW = "review-1"
DESCRIPTION = Description({"type": "slice", "target": "484"}, "/a/project")


def _starting(
    monkeypatch: pytest.MonkeyPatch, store: BackgroundReviewStore, worker: Callable[[], WorkerStart]
) -> BackgroundStart:
    store.records_dir.mkdir()

    def start_worker(arguments: object, run_id: str, log_file: BinaryIO) -> WorkerStart:
        assert run_id == REVIEW
        assert log_file.tell() == 0
        log_file.write(b"from the worker\n")
        log_file.flush()
        return worker()

    monkeypatch.setattr(start_module, "start_worker", start_worker)
    return BackgroundStart(store, store.records_dir)


@pytest.fixture
def store(tmp_path: Path) -> BackgroundReviewStore:
    return BackgroundReviewStore(tmp_path / "records")


@pytest.mark.parametrize("description", [DESCRIPTION, None])
def test_a_started_worker(
    store: BackgroundReviewStore, monkeypatch: pytest.MonkeyPatch, description: Description | None
) -> None:
    started = WorkerStart(StartResult.STARTED, 7, go_sent=True, description=description)
    starting = _starting(monkeypatch, store, lambda: started)
    log = store.records_dir / f"{REVIEW}.log"
    log.write_text("left by a start that was killed\n")
    attempt = starting.new(REVIEW)
    assert (attempt.run_id, attempt.log_path, attempt.pid) == (REVIEW, log, 7)
    assert (attempt.failure, attempt.description) == (None, description)
    assert log.read_text() == "from the worker\n"


@pytest.mark.parametrize("description", [DESCRIPTION, None])
@pytest.mark.parametrize("interrupted", [False, True])
def test_a_failed_start_leaves_no_log(
    store: BackgroundReviewStore,
    monkeypatch: pytest.MonkeyPatch,
    description: Description | None,
    interrupted: bool,
) -> None:
    lost = WorkerStart(StartResult.LOST, 7, go_sent=True, exit_code=3, description=description)

    def worker() -> WorkerStart:
        if interrupted:
            raise StartInterruptedError(lost)
        return lost

    attempt = _starting(monkeypatch, store, worker).new(REVIEW)
    assert (attempt.run_id, attempt.log_path, attempt.pid) == (None, None, None)
    assert attempt.failure is not None
    assert attempt.failure["kind"] == "start_failed"
    message = "Interrupted. Nothing was started." if interrupted else "from the worker"
    assert attempt.failure["message"] == message
    assert attempt.description == description
    assert list(store.records_dir.iterdir()) == []


@pytest.mark.parametrize("own", [True, False])
def test_a_recorded_start_without_a_receipt(
    store: BackgroundReviewStore, monkeypatch: pytest.MonkeyPatch, own: bool
) -> None:
    def worker() -> WorkerStart:
        store.create(review_record(store, run_id=REVIEW))  # owned by this process
        pid = os.getpid() if own else os.getpid() + 1
        return WorkerStart(StartResult.LOST, pid, True, exit_code=3, description=DESCRIPTION)

    attempt = _starting(monkeypatch, store, worker).new(REVIEW)
    assert attempt.description == DESCRIPTION
    assert attempt.failure is not None
    if not own:
        assert (attempt.run_id, attempt.failure["kind"]) == (None, "start_failed")
        return
    assert (attempt.run_id, attempt.failure["kind"]) == (REVIEW, "start_unconfirmed")
    assert attempt.failure["message"] == (
        f"Review {REVIEW} was recorded, but its start was not confirmed: "
        "the worker ended with exit code 3. Its log may say more."
    )
    assert attempt.log_path is not None and attempt.log_path.is_file()
