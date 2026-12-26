"""How each reason a new background run can fail to start is caused (slice 482 D4)."""

from __future__ import annotations

import shutil
import sys
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path

import pytest
from typer.testing import CliRunner

from squadron.cli.app import app
from squadron.cli.background import launcher
from squadron.pipeline.executor import ExecutionStatus, StepResult
from squadron.pipeline.failure_kind import AGENT_QUESTION_KEY
from squadron.pipeline.start_failure_kind import StartFailureKind as Kind
from squadron.pipeline.state import StateManager
from tests.cli.background.stand_in import COMMAND, StandIn
from tests.cli.background.support import (
    LOCKING,
    NEEDS_CF,
    ONE_CALL,
    OWN_MODEL,
    PAUSING,
    WITH_WORD,
    CfMode,
    Finished,
    Scratch,
)
from tests.pipeline.pause_support import asked_result

RUN = "run-1"

#: Kinds that only a review has (slice 484 D3); ``review_failure_cases.py`` has their cases.
REVIEW_KINDS = {
    Kind.TARGET_NOT_FOUND,
    Kind.NOTHING_TO_REVIEW,
    Kind.REVIEW_RUNNING,
    Kind.GH_MISSING,
    Kind.HOST_FAILED,
}

Arrange = Callable[[Scratch, pytest.MonkeyPatch], None]


@dataclass
class Case:
    kind: Kind
    arguments: list[str]
    message: str  # a part of it
    arrange: Arrange = lambda *_: None
    #: Runs in place of the worker, with the command in the test's own process.
    stand_in: str | None = None


def run_case(
    case: Case, arguments: list[str], scratch: Scratch, monkeypatch: pytest.MonkeyPatch
) -> Finished:
    """Run ``sq`` with *arguments*; in the test's own process when *case* has a stand-in worker."""
    if case.stand_in is None:
        return scratch.run_sq(*arguments)
    monkeypatch.setattr(COMMAND, StandIn(case.stand_in))
    # Long enough for a loaded machine to start Python and to write a record.
    monkeypatch.setattr(launcher, "READY_TIMEOUT_S", 3.0)
    monkeypatch.setattr(launcher, "END_TIMEOUT_S", 30.0)
    monkeypatch.setattr(sys, "argv", ["sq", *arguments])
    result = CliRunner().invoke(app, arguments)
    return Finished(result.exit_code, result.stdout, result.stderr)


def _recorded(_: Scratch, __: pytest.MonkeyPatch) -> None:
    StateManager().init_run(ONE_CALL, {}, RUN)


def _paused(scratch: Scratch, _: pytest.MonkeyPatch) -> None:
    record_paused(scratch)


def record_paused(scratch: Scratch, *, directory: Path | None = None, word: str = "hello") -> None:
    """Record ``RUN`` of ``PAUSING``, paused on a question too long for one read of a socket."""
    where = str(directory or scratch.project)
    manager = StateManager()
    manager.init_run(PAUSING, {"word": word}, RUN, working_directory=where, project_root=where)
    asked = asked_result()
    asked.metadata[AGENT_QUESTION_KEY] = "Which one? " * 10_000
    manager.record_step_completed(
        RUN, StepResult("rounds", "loop", ExecutionStatus.PAUSED, action_results=[asked])
    )


def on_path(value: str) -> Arrange:
    return lambda _, monkeypatch: monkeypatch.setenv("PATH", value)


def _pipeline(text: str) -> Arrange:
    def write(scratch: Scratch, _: pytest.MonkeyPatch) -> None:
        directory = scratch.project / "project-documents" / "user" / "pipelines"
        (directory / "special.yaml").write_text(text)

    return write


def config_is_no_toml(scratch: Scratch, _: pytest.MonkeyPatch) -> None:
    (scratch.runs_dir.parent / "config.toml").write_text("this is no toml\n")


def _profiles_are_a_directory(scratch: Scratch, _: pytest.MonkeyPatch) -> None:
    path = scratch.runs_dir.parent / "providers.toml"
    path.unlink()
    path.mkdir()


def _log_is_a_directory(scratch: Scratch, _: pytest.MonkeyPatch) -> None:
    (scratch.runs_dir / f"{RUN}.log").mkdir()


def no_platform(_: Scratch, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr("squadron.cli.background.start.SUPPORTED_PLATFORMS", {})


READY = "say('ready'); incoming.readline()\n"
#: Records the run as the worker would, and says nothing more.
RECORD = (
    READY + "from squadron.pipeline.owned_record import RunOwner\n"
    "from squadron.pipeline.state import StateManager\n"
    "StateManager().init_run('one-call', {}, argument['run_id'], owner=RunOwner.current(30),"
    " log_path=argument['log_path'])\n"
)
SLEEP = "time.sleep(600)\n"

NEW_RUN_CASES = {
    "platform": Case(
        Kind.UNSUPPORTED_PLATFORM, [ONE_CALL], "works on", no_platform, stand_in="sys.exit(9)\n"
    ),
    "id is a path": Case(Kind.INVALID_RUN_ID, [ONE_CALL, "--run-id", "../x"], "invalid run id"),
    "id is taken": Case(
        Kind.RUN_EXISTS, [ONE_CALL, "--run-id", RUN], f"run '{RUN}' already exists", _recorded
    ),
    "unknown pipeline": Case(Kind.UNKNOWN_PIPELINE, ["nosuch"], "Pipeline 'nosuch' not found."),
    "not yaml": Case(
        Kind.INVALID_PIPELINE, ["special"], "while parsing a flow node", _pipeline("description: [\n")
    ),
    "not valid": Case(
        Kind.INVALID_PIPELINE,
        ["special"],
        "has validation errors",
        _pipeline("description: d\nparams: {}\nsteps:\n  - nosuchstep: {}\n"),
    ),
    "no target": Case(Kind.MISSING_PARAMETER, [WITH_WORD], "requires a 'word' argument"),
    "a param without a value": Case(
        Kind.INVALID_PARAMETER, [ONE_CALL, "--param", "x"], "Invalid --param 'x'"
    ),
    "a refused option": Case(Kind.INVALID_PARAMETER, [ONE_CALL, "--explain"], "--explain cannot be"),
    "from an unknown step": Case(
        Kind.INVALID_PARAMETER, [ONE_CALL, "--from", "nosuch"], "has no step 'nosuch'"
    ),
    "producer-only without a producer": Case(
        Kind.INVALID_PARAMETER, [ONE_CALL, "--producer-only"], "producer"
    ),
    "producer-only and until": Case(
        Kind.INVALID_PARAMETER,
        [ONE_CALL, "--producer-only", "--until", "ask"],
        "--until cannot be combined with --producer-only.",
    ),
    "unknown alias": Case(
        Kind.CLASSIFICATION_FAILED, [OWN_MODEL, "--model", "nosuch"], "classification failed"
    ),
    "no key": Case(Kind.MISSING_CREDENTIAL, [OWN_MODEL, "--model", "gpt54"], "no credential found"),
    "paused": Case(Kind.PAUSED_RUN_EXISTS, [PAUSING], f"run {RUN} of this pipeline", _paused),
    "locked": Case(Kind.CHECKOUT_LOCKED, [LOCKING], "holds the project lock"),
    "no git": Case(Kind.GIT_MISSING, [LOCKING], "cannot find the git dir", on_path("/nowhere")),
    "no repository": Case(
        Kind.GIT_FAILED,
        [LOCKING],
        "not a git repository",
        lambda scratch, _: shutil.rmtree(scratch.project / ".git"),
    ),
    "no cf": Case(
        Kind.CF_MISSING, [NEEDS_CF], "npm install -g @context-forge/cli", on_path("/usr/bin:/bin")
    ),
    "cf refuses": Case(
        Kind.CF_FAILED, [NEEDS_CF], "no project here", lambda scratch, _: scratch.cf.set(CfMode.FAIL)
    ),
    "no log": Case(Kind.LOG_FAILED, [ONE_CALL, "--run-id", RUN], "Is a directory", _log_is_a_directory),
    "an error without a kind": Case(
        Kind.START_FAILED, [ONE_CALL], "Error: Expected '='", config_is_no_toml
    ),
    "an exception": Case(Kind.START_FAILED, [ONE_CALL], "IsADirectoryError", _profiles_are_a_directory),
    "no ready": Case(Kind.START_TIMEOUT, [ONE_CALL], "took too long", stand_in=SLEEP),
    "no started": Case(Kind.START_TIMEOUT, [ONE_CALL], "took too long", stand_in=READY + SLEEP),
    "dies after ready": Case(
        Kind.START_FAILED, [ONE_CALL], "exit code 3", stand_in="say('ready'); sys.exit(3)\n"
    ),
    "dies after go": Case(
        Kind.START_FAILED, [ONE_CALL], "out of luck", stand_in=READY + "sys.exit('out of luck')\n"
    ),
    "dies after the record": Case(
        Kind.START_UNCONFIRMED, [ONE_CALL], "ended with exit code 3", stand_in=RECORD + "sys.exit(3)\n"
    ),
    "silent after the record": Case(
        Kind.START_UNCONFIRMED, [ONE_CALL], "took too long to confirm it", stand_in=RECORD + SLEEP
    ),
    "interrupted after the record": Case(
        Kind.START_UNCONFIRMED,
        [ONE_CALL],
        "this command was interrupted",
        stand_in=RECORD + "os.kill(os.getppid(), signal.SIGINT)\n" + SLEEP,
    ),
    "reports a failure after the record": Case(
        Kind.START_UNCONFIRMED,
        [ONE_CALL],
        "the worker reported log_failed (disk full)",
        stand_in=RECORD + "say('failed', failure={'kind': 'log_failed', 'message': 'disk full'})\n",
    ),
}
