"""How each reason a background resume can fail to start is caused (slice 482 D8)."""

from __future__ import annotations

import json
from collections.abc import Callable

import pytest

from squadron.pipeline.executor import ExecutionStatus, PipelineResult, StepResult
from squadron.pipeline.owned_record import RunOwner
from squadron.pipeline.run_log import run_log_path
from squadron.pipeline.start_failure_kind import StartFailureKind as Kind
from squadron.pipeline.state import ExecutionMode, StateManager
from tests.cli.background.failure_cases import (
    READY,
    RUN,
    SLEEP,
    Arrange,
    Case,
    config_is_no_toml,
)
from tests.cli.background.support import ONE_CALL, OWN_MODEL, Scratch
from tests.pipeline.pause_support import held_checkpoint_result

#: In the log of every recorded run below, before the resume.
EARLIER_OUTPUT = "what an earlier start wrote\n"
#: The kinds of a run without a record that can be read.
NO_RECORD = {Kind.RUN_NOT_FOUND, Kind.RUN_UNREADABLE, Kind.INVALID_RUN_ID}

_RESUME = ["--resume", RUN]


def _run_of_one_call(
    scratch: Scratch,
    *,
    step: ExecutionStatus | None = ExecutionStatus.FAILED,
    owner: RunOwner | None = None,
    mode: ExecutionMode = ExecutionMode.SDK,
    directory: str | None = None,
) -> StateManager:
    """Record ``RUN``, whose one step ended as *step*, or that still runs without one."""
    manager = StateManager()
    where = directory or str(scratch.project)
    manager.init_run(ONE_CALL, {}, RUN, execution_mode=mode, owner=owner, working_directory=where)
    run_log_path(manager.runs_dir, RUN).write_text(EARLIER_OUTPUT)
    if step is not None:
        paused = [held_checkpoint_result()] if step is ExecutionStatus.PAUSED else []
        result = StepResult("ask", "dispatch", step, action_results=paused)
        manager.record_step_completed(RUN, result)
        if step is not ExecutionStatus.PAUSED:
            manager.finalize(RUN, PipelineResult(ONE_CALL, step, [result]))
    return manager


def _failed(scratch: Scratch, _: pytest.MonkeyPatch) -> None:
    _run_of_one_call(scratch)


def _done(scratch: Scratch, _: pytest.MonkeyPatch) -> None:
    _run_of_one_call(scratch, step=ExecutionStatus.COMPLETED)


def _at_a_checkpoint(scratch: Scratch, _: pytest.MonkeyPatch) -> None:
    _run_of_one_call(scratch, step=ExecutionStatus.PAUSED)


def _live(scratch: Scratch, _: pytest.MonkeyPatch) -> None:
    _run_of_one_call(scratch, step=None, owner=RunOwner.current(30))


def _prompt_only(scratch: Scratch, _: pytest.MonkeyPatch) -> None:
    _run_of_one_call(scratch, step=None, mode=ExecutionMode.PROMPT_ONLY)


def _directory_is_gone(scratch: Scratch, _: pytest.MonkeyPatch) -> None:
    _run_of_one_call(scratch, directory="/nowhere/at/all")


def _changed(change: Callable[[dict[str, object]], object]) -> Arrange:
    """The failed run, with its record edited by *change*."""

    def arrange(scratch: Scratch, _: pytest.MonkeyPatch) -> None:
        path = _run_of_one_call(scratch).runs_dir / f"{RUN}.json"
        record = json.loads(path.read_text())
        change(record)
        path.write_text(json.dumps(record))

    return arrange


def _failed_without_config(scratch: Scratch, monkeypatch: pytest.MonkeyPatch) -> None:
    _run_of_one_call(scratch)
    config_is_no_toml(scratch, monkeypatch)


#: Claims the run as the worker would, and says nothing more.
CLAIM = (
    READY + "from squadron.pipeline.owned_record import RunOwner\n"
    "from squadron.pipeline.state import StateManager\n"
    "StateManager().claim(argument['run_id'], RunOwner.current(30), log_path=argument['log_path'])\n"
)

RESUME_CASES = {
    "id is a path": Case(Kind.INVALID_RUN_ID, ["--resume", "../x"], "invalid run id"),
    "with a run id": Case(
        Kind.INVALID_PARAMETER,
        [*_RESUME, "--run-id", "other"],
        "--run-id cannot be combined with --resume.",
        _failed,
    ),
    "with from": Case(
        Kind.INVALID_PARAMETER, [*_RESUME, "--from", "ask"], "--resume and --from cannot", _failed
    ),
    "accept without a loop": Case(
        Kind.INVALID_PARAMETER, [*_RESUME, "--decision", "accept"], "needs a run paused", _failed
    ),
    "no record": Case(Kind.RUN_NOT_FOUND, _RESUME, f"Run '{RUN}' not found."),
    "another schema": Case(
        Kind.RUN_UNREADABLE,
        _RESUME,
        "cannot be read",
        _changed(lambda record: record.update(schema_version=99)),
    ),
    "prompt-only": Case(Kind.PROMPT_ONLY_RUN, _RESUME, "/sq:run", _prompt_only),
    "live": Case(Kind.RUN_LIVE, _RESUME, "is still running under pid", _live),
    "at a checkpoint": Case(
        Kind.NEEDS_TERMINAL, _RESUME, f"Use: sq run --resume {RUN}", _at_a_checkpoint
    ),
    "done": Case(Kind.NOTHING_TO_RESUME, _RESUME, "Nothing to resume.", _done),
    "directory is gone": Case(
        Kind.DIRECTORY_MISSING, _RESUME, "/nowhere/at/all, which no longer exists", _directory_is_gone
    ),
    "no directory": Case(
        Kind.DIRECTORY_UNKNOWN,
        _RESUME,
        f"use: sq run --resume {RUN}",
        _changed(lambda record: record.update(working_directory=None)),
    ),
    "no key": Case(
        Kind.MISSING_CREDENTIAL,
        _RESUME,
        "no credential found",
        _changed(lambda record: record.update(pipeline=OWN_MODEL, params={"model": "gpt54"})),
    ),
    "an error without a kind": Case(
        Kind.START_FAILED, _RESUME, "Error: Expected '='", _failed_without_config
    ),
    "no ready": Case(Kind.START_TIMEOUT, _RESUME, "took too long", _failed, stand_in=SLEEP),
    "dies after go": Case(
        Kind.START_FAILED, _RESUME, "exit code 3", _failed, stand_in=READY + "sys.exit(3)\n"
    ),
    "dies after the claim": Case(
        Kind.START_UNCONFIRMED, _RESUME, "sq run --resume ", _failed, stand_in=CLAIM + "sys.exit(3)\n"
    ),
}
