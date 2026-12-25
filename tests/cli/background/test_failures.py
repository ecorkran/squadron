"""One case for each reason a background start can fail (slice 482 D4).

Each runs the real command, and the real worker unless it has a ``stand_in``. Whatever the
reason: exit 1, a complete document, no worker, and nothing recorded or left behind.
"""

from __future__ import annotations

import shutil
import sys
from collections.abc import Callable
from dataclasses import dataclass

import pytest
from typer.testing import CliRunner

from squadron.cli.app import app
from squadron.cli.background import launcher
from squadron.pipeline.run_lock import project_run_lock
from squadron.pipeline.start_failure_kind import StartFailureKind as Kind
from squadron.pipeline.state import StateManager
from tests.cli.background.stand_in import COMMAND, StandIn
from tests.cli.background.support import (
    LOCKING,
    NEEDS_CF,
    ONE_CALL,
    OWN_MODEL,
    WITH_WORD,
    CfMode,
    Finished,
    Scratch,
)

RUN = "run-1"
#: Their cases come with Tasks 17 and 18.
LATER = {
    Kind.RUN_NOT_FOUND,
    Kind.RUN_UNREADABLE,
    Kind.PROMPT_ONLY_RUN,
    Kind.RUN_LIVE,
    Kind.NEEDS_TERMINAL,
    Kind.NOTHING_TO_RESUME,
    Kind.DIRECTORY_MISSING,
    Kind.DIRECTORY_UNKNOWN,
    Kind.PAUSED_RUN_EXISTS,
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


def _recorded(_: Scratch, __: pytest.MonkeyPatch) -> None:
    StateManager().init_run(ONE_CALL, {}, RUN)


def _path(value: str) -> Arrange:
    return lambda _, monkeypatch: monkeypatch.setenv("PATH", value)


def _pipeline(text: str) -> Arrange:
    def write(scratch: Scratch, _: pytest.MonkeyPatch) -> None:
        directory = scratch.project / "project-documents" / "user" / "pipelines"
        (directory / "special.yaml").write_text(text)

    return write


def _config_is_no_toml(scratch: Scratch, _: pytest.MonkeyPatch) -> None:
    (scratch.runs_dir.parent / "config.toml").write_text("this is no toml\n")


def _profiles_are_a_directory(scratch: Scratch, _: pytest.MonkeyPatch) -> None:
    path = scratch.runs_dir.parent / "providers.toml"
    path.unlink()
    path.mkdir()


def _log_is_a_directory(scratch: Scratch, _: pytest.MonkeyPatch) -> None:
    (scratch.runs_dir / f"{RUN}.log").mkdir()


def _no_platform(_: Scratch, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr("squadron.cli.background.start.SUPPORTED_PLATFORMS", {})


READY = "say('ready'); incoming.readline()\n"
#: Records the run as the worker would, and says nothing more.
RECORD = (
    READY + "from squadron.pipeline.state import RunOwner, StateManager\n"
    "StateManager().init_run('one-call', {}, argument['run_id'], owner=RunOwner.current(30),"
    " log_path=argument['log_path'])\n"
)
SLEEP = "time.sleep(600)\n"

CASES = {
    "platform": Case(
        Kind.UNSUPPORTED_PLATFORM, [ONE_CALL], "works on", _no_platform, stand_in="sys.exit(9)\n"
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
    "locked": Case(Kind.CHECKOUT_LOCKED, [LOCKING], "holds the project lock"),
    "no git": Case(Kind.GIT_MISSING, [LOCKING], "cannot find the git dir", _path("/nowhere")),
    "no repository": Case(
        Kind.GIT_FAILED,
        [LOCKING],
        "not a git repository",
        lambda scratch, _: shutil.rmtree(scratch.project / ".git"),
    ),
    "no cf": Case(
        Kind.CF_MISSING, [NEEDS_CF], "npm install -g @context-forge/cli", _path("/usr/bin:/bin")
    ),
    "cf refuses": Case(
        Kind.CF_FAILED, [NEEDS_CF], "no project here", lambda scratch, _: scratch.cf.set(CfMode.FAIL)
    ),
    "no log": Case(Kind.LOG_FAILED, [ONE_CALL, "--run-id", RUN], "Is a directory", _log_is_a_directory),
    "an error without a kind": Case(
        Kind.START_FAILED, [ONE_CALL], "Error: Expected '='", _config_is_no_toml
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
        Kind.START_UNCONFIRMED, [ONE_CALL], "sq run --resume ", stand_in=RECORD + "sys.exit(3)\n"
    ),
    "silent after the record": Case(
        Kind.START_UNCONFIRMED, [ONE_CALL], "sq run --resume ", stand_in=RECORD + SLEEP
    ),
}


def _run(case: Case, scratch: Scratch, monkeypatch: pytest.MonkeyPatch) -> Finished:
    arguments = ["run", *case.arguments, "--background"]
    if case.kind is Kind.CHECKOUT_LOCKED:
        with project_run_lock(str(scratch.project)):
            return scratch.run_sq(*arguments)
    if case.stand_in is None:
        return scratch.run_sq(*arguments)
    monkeypatch.setattr(COMMAND, StandIn(case.stand_in))
    # Long enough for a loaded machine to start Python and to write a record.
    monkeypatch.setattr(launcher, "READY_TIMEOUT_S", 3.0)
    monkeypatch.setattr(launcher, "END_TIMEOUT_S", 30.0)
    monkeypatch.setattr(sys, "argv", ["sq", *arguments])
    result = CliRunner().invoke(app, arguments)
    return Finished(result.exit_code, result.stdout, result.stderr)


def _contents(scratch: Scratch) -> dict[str, bytes | None]:
    return {
        path.name: path.read_bytes() if path.is_file() else None
        for path in scratch.runs_dir.iterdir()
        if path.suffix in (".json", ".log")
    }


def test_every_kind_has_a_case() -> None:
    assert {case.kind for case in CASES.values()} == set(Kind) - LATER


@pytest.mark.parametrize("case", CASES.values(), ids=CASES)
def test_a_start_that_fails(case: Case, scratch: Scratch, monkeypatch: pytest.MonkeyPatch) -> None:
    with monkeypatch.context() as during:  # PATH must be back for the ``ps`` below
        case.arrange(scratch, during)
        before = _contents(scratch)
        result = _run(case, scratch, during)

    assert (result.code, result.stderr) == (1, "")
    document = result.document
    failure = document["failure"]
    assert isinstance(failure, dict)
    assert failure["kind"] == case.kind, failure
    assert case.message in failure["message"]
    assert (failure["holder"] is None) is (case.kind is not Kind.CHECKOUT_LOCKED)
    assert failure["paused_run"] is None
    assert (document["started"], document["pid"], document["resumed"]) == (False, None, False)
    assert document["pipeline"] == case.arguments[0]
    assert document["working_directory"] == str(scratch.project)
    assert scratch.workers() == []
    if case.kind is not Kind.START_UNCONFIRMED:
        assert (document["run_id"], document["log_path"]) == (None, None)
        assert _contents(scratch) == before
        return
    run_id = document["run_id"]
    assert document["log_path"] == str(scratch.runs_dir / f"{run_id}.log")
    assert scratch.files() == {f"{run_id}.json", f"{run_id}.log"}
    assert f"sq run --resume {run_id}" in failure["message"]
