"""``sq run --background``: the side that starts the worker and returns (slice 482).

Checks only what has to be known before there is a worker and a log. The worker runs the
same command line as an ordinary ``sq run`` and makes every other check itself (D1).
"""

from __future__ import annotations

import os
import socket
import sys
from collections.abc import Mapping
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path
from typing import Any, NoReturn

from squadron.cli.background.launcher import (
    StartInterruptedError,
    StartResult,
    WorkerStart,
    start_worker,
)
from squadron.cli.background.start import check_platform, print_start, start_failure
from squadron.cli.background.start_failure import StartFailure
from squadron.cli.commands.run_background_checks import NEW_FLAG
from squadron.pipeline.resume_command import resume_command
from squadron.pipeline.run_claim import live_run_text
from squadron.pipeline.run_holder import run_holder
from squadron.pipeline.run_liveness import RunLiveness, assess_liveness
from squadron.pipeline.run_log import RunLogHeldError, locked_run_log, remove_run_log, run_log_path
from squadron.pipeline.start_failure_kind import StartFailureKind
from squadron.pipeline.state import (
    STATE_READ_ERRORS,
    ExecutionMode,
    RunState,
    StateManager,
    check_run_id,
    new_run_id,
)

#: ``kind`` of the start document.
_KIND = "run"

#: The options of ``sq run`` that run nothing, drive a session, or run one item at a time
#: (D8), by the name of their parameter.
REFUSED_OPTIONS = {
    "dry_run": "--dry-run",
    "validate_only": "--validate",
    "explain": "--explain",
    "status": "--status",
    "prompt_only": "--prompt-only",
    "next_step": "--next",
    "step_done": "--step-done",
    "item": "--item",
    "flagged": "--flagged",
}
#: The options that only mean something for a new run.
REFUSED_WITH_RESUME = {"new_run_id": "--run-id", "start_new": NEW_FLAG}


def run_in_background(options: Mapping[str, Any], pipeline: str | None) -> NoReturn:
    """Start the command line of this process in a worker, print the start document, exit.

    *options* are the values of ``sq run``'s parameters, by name. *pipeline* is the name a
    new run is recorded under, ``None`` when no pipeline was given.
    """
    resumed_run: str | None = options["resume"]
    try:
        check_platform()
        _check_options(options)
        if resumed_run is not None:
            attempt = _resume(resumed_run)
        elif pipeline is not None:
            attempt = _start_new_run(pipeline, options["new_run_id"])
        else:
            raise StartFailure(
                StartFailureKind.INVALID_PARAMETER,
                "--background needs the pipeline to run, or --resume.",
            )
    except StartFailure as failure:
        attempt = _Attempt(failure=failure.document())
    if resumed_run is not None:
        keys = _resume_keys(resumed_run)
    else:
        keys = _keys(attempt.run_id, pipeline, os.getcwd(), attempt.log_path, resumed=False)
    print_start(_KIND, keys, pid=attempt.pid, failure=attempt.failure)


@dataclass(frozen=True)
class _Attempt:
    """How a start ended."""

    run_id: str | None = None  # None when this start neither recorded nor claimed a run
    log_path: Path | None = None
    pid: int | None = None  # set for a receipt
    failure: dict[str, object] | None = None  # set without one


def _keys(
    run_id: str | None,
    pipeline: str | None,
    working_directory: str | None,
    log_path: Path | None,
    *,
    resumed: bool,
) -> dict[str, object]:
    """The keys of the start document that describe the run."""
    return {
        "run_id": run_id,
        "pipeline": pipeline,
        "resumed": resumed,
        "working_directory": working_directory,
        "log_path": None if log_path is None else str(log_path),
    }


def _resume_keys(run_id: str) -> dict[str, object]:
    """The keys for a resume, started or not: from the run's record, as far as it can be read."""
    state: RunState | None = None
    log_path: Path | None = None
    try:
        check_run_id(run_id)
        manager = StateManager()
        path = run_log_path(manager.runs_dir, run_id)
        log_path = path if path.is_file() else None
        state = manager.load(run_id)
    except (ValueError, *STATE_READ_ERRORS):
        pass  # the failure says what is wrong with the id or the record
    if state is None:
        return _keys(run_id, None, None, log_path, resumed=True)
    return _keys(run_id, state.pipeline, state.working_directory, log_path, resumed=True)


def _check_options(options: Mapping[str, Any]) -> None:
    refused = [
        (flag, "--background") for name, flag in REFUSED_OPTIONS.items() if _given(options[name])
    ]
    if options["resume"] is not None:
        refused += [
            (flag, "--resume") for name, flag in REFUSED_WITH_RESUME.items() if _given(options[name])
        ]
    if refused:
        flag, other = refused[0]
        raise StartFailure(
            StartFailureKind.INVALID_PARAMETER, f"{flag} cannot be combined with {other}."
        )


def _given(value: object) -> bool:
    return value not in (None, False)


def _check_id(run_id: str) -> None:
    """Refuse an id that no path may be built from."""
    try:
        check_run_id(run_id)
    except ValueError as exc:
        raise StartFailure(StartFailureKind.INVALID_RUN_ID, str(exc)) from None


def _start_new_run(pipeline: str, given_id: str | None) -> _Attempt:
    """Start a run that has no record yet, while holding the lock on its log (D9)."""
    if given_id is not None:
        _check_id(given_id)
    try:
        manager = StateManager()
        run_id = given_id if given_id is not None else new_run_id(pipeline)
        _refuse_recorded(manager, run_id)
        with locked_run_log(manager.runs_dir, run_id) as lock:
            # Another start may have recorded the run before this one got the lock.
            _refuse_recorded(manager, run_id)
            lock.truncate(0)
            attempt = _attempt(manager, run_id)
            if attempt.run_id is None:
                remove_run_log(manager.runs_dir, run_id)
            return attempt
    except RunLogHeldError as exc:
        raise StartFailure(StartFailureKind.RUN_EXISTS, str(exc)) from None
    except OSError as exc:
        raise _log_failed(exc) from None


def _refuse_recorded(manager: StateManager, run_id: str) -> None:
    if manager.has_record(run_id):
        raise StartFailure(StartFailureKind.RUN_EXISTS, f"run '{run_id}' already exists")


def _log_failed(exc: OSError) -> StartFailure:
    return StartFailure(StartFailureKind.LOG_FAILED, f"cannot write the run's log: {exc}")


def _resume(run_id: str) -> _Attempt:
    """Continue a recorded run. Its log is appended to, and stays whatever happens (D9)."""
    _check_id(run_id)
    try:
        manager = StateManager()
    except OSError as exc:
        raise _log_failed(exc) from None
    _check_record(manager, run_id)
    try:
        return _attempt(manager, run_id)
    except OSError as exc:
        raise _log_failed(exc) from None


def _check_record(manager: StateManager, run_id: str) -> None:
    """Refuse a run whose record already says that no worker can continue it."""
    try:
        state = manager.load(run_id)
    except FileNotFoundError:
        raise StartFailure(StartFailureKind.RUN_NOT_FOUND, f"Run '{run_id}' not found.") from None
    except STATE_READ_ERRORS as exc:
        raise StartFailure(
            StartFailureKind.RUN_UNREADABLE, f"The record of run '{run_id}' cannot be read: {exc}"
        ) from None
    if state.execution_mode is ExecutionMode.PROMPT_ONLY:
        raise StartFailure(
            StartFailureKind.PROMPT_ONLY_RUN,
            f"Run '{run_id}' is driven by a session through /sq:run, so no process can continue it.",
        )
    _refuse_owned(state)
    if state.working_directory is None:
        raise StartFailure(
            StartFailureKind.DIRECTORY_UNKNOWN,
            f"Run '{run_id}' did not record its directory. "
            f"In the project's directory, use: {resume_command(run_id)}",
        )


def _refuse_owned(state: RunState) -> None:
    """Refuse a run that is being worked on, or may be: nobody watches this resume (D8)."""
    assessment = assess_liveness(state, now=datetime.now(UTC), hostname=socket.gethostname())
    if assessment is None or assessment.liveness not in (RunLiveness.LIVE, RunLiveness.STALE):
        return
    message = live_run_text(state.run_id, state.owner)
    if assessment.liveness is RunLiveness.STALE:
        message += (
            " Its heartbeat is overdue, so that process may hang. "
            f"To take the run over: {resume_command(state.run_id)}"
        )
    holder = run_holder(state.run_id, state.owner)
    raise StartFailure(
        StartFailureKind.RUN_LIVE, message, holder=None if holder is None else holder.document()
    )


def _attempt(manager: StateManager, run_id: str) -> _Attempt:
    """Start a worker for this process's own command line, writing to the log of *run_id*.

    Raises:
        OSError: the log cannot be opened.
    """
    log_path = run_log_path(manager.runs_dir, run_id)
    # An open of its own: the worker must not get the one that holds the lock.
    with log_path.open("ab") as log_file:
        offset = log_file.tell()
        try:
            start = start_worker(sys.argv[1:], run_id, log_file)
        except StartInterruptedError as interrupt:
            start = interrupt.start
            failure = _failed_start("Interrupted. Nothing was started.")
        except OSError as exc:
            return _Attempt(failure=_failed_start(f"The worker cannot be started: {exc}"))
        else:
            if start.receipt:
                return _Attempt(run_id, log_path, pid=start.pid)
            failure = start_failure(start, log_path, offset)
    if start.go_sent and _is_recorded_by(start, manager, run_id):
        return _Attempt(run_id, log_path, failure=_unconfirmed(start, run_id))
    return _Attempt(failure=failure)


def _is_recorded_by(start: WorkerStart, manager: StateManager, run_id: str) -> bool:
    """Whether the worker of *start*, which has ended, made the run its own."""
    try:
        owner = manager.load(run_id).owner
    except FileNotFoundError:
        return False
    except STATE_READ_ERRORS:
        return True  # there is a record; saying that nothing was started could be wrong
    return owner is not None and (owner.pid, owner.hostname) == (start.pid, socket.gethostname())


def _failed_start(message: str) -> dict[str, object]:
    return StartFailure(StartFailureKind.START_FAILED, message).document()


def _unconfirmed(start: WorkerStart, run_id: str) -> dict[str, object]:
    return StartFailure(
        StartFailureKind.START_UNCONFIRMED,
        f"Run {run_id} was recorded, but its start was not confirmed: {_why_unconfirmed(start)}. "
        f"Its log may say more. To continue it: {resume_command(run_id)}",
    ).document()


def _why_unconfirmed(start: WorkerStart) -> str:
    """Who ended the worker of *start*, and why: often this command, not the worker."""
    if start.result is StartResult.INTERRUPTED:
        return "this command was interrupted and stopped the worker"
    if start.result is StartResult.TIMED_OUT:
        return "the worker took too long to confirm it and was stopped"
    if start.failure is not None:
        return f"the worker reported {start.failure['kind']} ({start.failure['message']})"
    return f"the worker ended with exit code {start.exit_code}"
