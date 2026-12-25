"""``sq run --background`` for a new run (slice 482 D1, D4, D8, D9)."""

from __future__ import annotations

import json
import os
from pathlib import Path

import pytest
import typer.main
from click.testing import Result
from typer.testing import CliRunner

from squadron.cli.app import app
from squadron.cli.commands import run_background
from squadron.cli.commands.run_background import REFUSED_OPTIONS
from squadron.pipeline.run_log import locked_run_log
from squadron.pipeline.state import StateManager
from tests.cli.background.support import ONE_CALL, Scratch

KEYS = [
    "kind",
    "started",
    "run_id",
    "pipeline",
    "resumed",
    "working_directory",
    "log_path",
    "pid",
    "failure",
]


def test_a_receipt_and_the_run_behind_it(scratch: Scratch) -> None:
    scratch.model.hold()
    result = scratch.run_sq("run", ONE_CALL, "--background", "-v")
    assert (result.code, result.stderr) == (0, "")
    receipt = result.document
    run_id, pid = str(receipt["run_id"]), receipt["pid"]
    log = scratch.runs_dir / f"{run_id}.log"
    assert list(receipt) == KEYS
    assert receipt == {
        "kind": "run",
        "started": True,
        "run_id": run_id,
        "pipeline": ONE_CALL,
        "resumed": False,
        "working_directory": str(scratch.project),
        "log_path": str(log),
        "pid": pid,
        "failure": None,
    }

    state = scratch.manager.load(run_id)
    assert state.owner is not None and state.owner.pid == pid
    assert (state.status, state.log_path) == ("running", str(log))
    assert state.working_directory == str(scratch.project)

    scratch.model.wait_for_request()
    with locked_run_log(scratch.runs_dir, run_id):
        pass  # the launcher has exited, and the worker never had the lock
    waiting = scratch.start_sq("runs", "wait", run_id, "--json")
    scratch.model.release()
    out, _ = waiting.communicate(timeout=60)
    outcome = json.loads(out)
    assert (outcome["status"], outcome["log_path"]) == ("completed", str(log))
    assert run_id in log.read_text()
    assert scratch.files() == {f"{run_id}.json", f"{run_id}.log"}


# --- what is refused before there is a worker --------------------------------


@pytest.fixture
def no_worker(monkeypatch: pytest.MonkeyPatch) -> None:
    def fail(*_: object) -> None:
        raise AssertionError("a worker was started")

    monkeypatch.setattr(run_background, "start_worker", fail)


@pytest.fixture
def runs_dir() -> Path:
    return StateManager().runs_dir


def _start(*arguments: str) -> Result:
    result = CliRunner().invoke(app, ["run", *arguments, "--background"])
    if result.exception is not None and not isinstance(result.exception, SystemExit):
        raise result.exception
    return result


def _refusal(*arguments: str) -> tuple[str, str]:
    """The kind and the message of a start that must fail; checks the rest of the document."""
    result = _start(*arguments)
    assert (result.exit_code, result.stderr) == (1, "")
    document = json.loads(result.stdout)
    failure = document["failure"]
    assert list(document) == KEYS
    assert [document[key] for key in ("started", "run_id", "log_path", "pid")] == [
        False,
        None,
        None,
        None,
    ]
    assert document["working_directory"] == os.getcwd()
    return failure["kind"], failure["message"]


#: The options that take a value.
VALUES = {"--status": ["latest"], "--step-done": ["r"], "--item": ["1"], "--resume": ["r"]}


@pytest.mark.usefixtures("no_worker")
@pytest.mark.parametrize("flag", REFUSED_OPTIONS.values())
def test_a_refused_option_is_named(flag: str) -> None:
    kind, message = _refusal(ONE_CALL, flag, *VALUES.get(flag, []))
    assert (kind, message) == (
        "invalid_parameter",
        f"{flag} cannot be combined with --background.",
    )


def test_the_table_of_refused_options_names_parameters_of_the_command() -> None:
    command = typer.main.get_command(app).commands["run"]  # type: ignore[attr-defined]
    flags = {parameter.name: parameter.opts for parameter in command.params}
    assert all(flag in flags[name] for name, flag in REFUSED_OPTIONS.items())


@pytest.mark.usefixtures("no_worker")
def test_no_pipeline() -> None:
    assert _refusal() == ("invalid_parameter", "--background needs the pipeline to run.")


@pytest.mark.usefixtures("no_worker")
def test_another_platform(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr("squadron.cli.background.start.SUPPORTED_PLATFORMS", {})
    assert _refusal(ONE_CALL, "--dry-run")[0] == "unsupported_platform"


@pytest.mark.usefixtures("no_worker")
@pytest.mark.parametrize("arguments", [["--no-such-option"], ["--max-cost", "0"]])
def test_what_sq_cannot_parse_is_a_usage_error(arguments: list[str]) -> None:
    result = _start(ONE_CALL, *arguments)
    assert (result.exit_code, result.stdout) == (2, "")
    assert result.stderr


@pytest.mark.usefixtures("no_worker")
def test_an_id_that_is_a_path_is_never_used(runs_dir: Path) -> None:
    outside = runs_dir.parent / "x.json"
    outside.write_text("not a record")
    before = sorted(runs_dir.parent.rglob("*"))
    assert _refusal(ONE_CALL, "--run-id", "../x")[0] == "invalid_run_id"
    assert sorted(runs_dir.parent.rglob("*")) == before


@pytest.mark.usefixtures("no_worker")
@pytest.mark.parametrize("log", [None, "what the run wrote\n"])
def test_an_id_that_is_taken(runs_dir: Path, log: str | None) -> None:
    StateManager().init_run(ONE_CALL, {}, "taken")
    if log is not None:
        (runs_dir / "taken.log").write_text(log)
    before = {path.name: path.read_bytes() for path in runs_dir.iterdir()}
    assert _refusal(ONE_CALL, "--run-id", "taken") == (
        "run_exists",
        "run 'taken' already exists",
    )
    assert {path.name: path.read_bytes() for path in runs_dir.iterdir()} == before


@pytest.mark.usefixtures("no_worker")
def test_an_id_that_is_being_started(runs_dir: Path) -> None:
    with locked_run_log(runs_dir, "taken") as log:
        log.write("the other start\n")
        log.flush()
        assert _refusal(ONE_CALL, "--run-id", "taken")[0] == "run_exists"
        assert (runs_dir / "taken.log").read_text() == "the other start\n"


@pytest.mark.usefixtures("no_worker")
def test_a_run_recorded_before_the_lock_was_taken(
    runs_dir: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    (runs_dir / "taken.log").write_text("the other start\n")
    answers = iter([False, True])
    monkeypatch.setattr(StateManager, "has_record", lambda *_: next(answers))
    assert _refusal(ONE_CALL, "--run-id", "taken")[0] == "run_exists"
    assert (runs_dir / "taken.log").read_text() == "the other start\n"


@pytest.mark.skipif(os.geteuid() == 0, reason="root ignores file permissions")
@pytest.mark.usefixtures("no_worker")
def test_a_runs_directory_that_cannot_be_written(runs_dir: Path) -> None:
    runs_dir.chmod(0o500)
    try:
        kind, message = _refusal(ONE_CALL)
    finally:
        runs_dir.chmod(0o700)
    assert kind == "log_failed"
    assert str(runs_dir) in message


@pytest.mark.usefixtures("no_worker")
def test_a_runs_directory_that_cannot_be_created(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    (tmp_path / "file").write_text("")
    monkeypatch.setenv("HOME", str(tmp_path / "file"))
    assert _refusal(ONE_CALL)[0] == "log_failed"


def test_a_worker_that_cannot_be_created(runs_dir: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    def fail(*_: object) -> None:
        raise BlockingIOError("no more processes")

    monkeypatch.setattr(run_background, "start_worker", fail)
    assert _refusal(ONE_CALL) == (
        "start_failed",
        "The worker cannot be started: no more processes",
    )
    assert list(runs_dir.iterdir()) == []
