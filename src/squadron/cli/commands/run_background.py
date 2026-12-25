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
from pathlib import Path
from typing import Any, NoReturn

from squadron.cli.background.launcher import StartInterruptedError, WorkerStart, start_worker
from squadron.cli.background.start import check_platform, print_start, start_failure
from squadron.cli.background.start_failure import StartFailure
from squadron.pipeline.resume_command import resume_command
from squadron.pipeline.run_log import RunLogHeldError, locked_run_log, remove_run_log, run_log_path
from squadron.pipeline.start_failure_kind import StartFailureKind
from squadron.pipeline.state import STATE_READ_ERRORS, StateManager, check_run_id, new_run_id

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
    "resume": "--resume",
}


def run_in_background(options: Mapping[str, Any], pipeline: str | None) -> NoReturn:
    """Start the command line of this process in a worker, print the start document, exit.

    *options* are the values of ``sq run``'s parameters, by name. *pipeline* is the name a
    new run is recorded under, ``None`` when no pipeline was given.
    """
    try:
        check_platform()
        _check_options(options)
        if pipeline is None:
            raise StartFailure(
                StartFailureKind.INVALID_PARAMETER, "--background needs the pipeline to run."
            )
        attempt = _start_new_run(pipeline, _checked_run_id(options["new_run_id"]))
    except StartFailure as failure:
        attempt = _Attempt(failure=failure.document())
    keys = {
        "run_id": attempt.run_id,
        "pipeline": pipeline,
        "resumed": False,
        "working_directory": os.getcwd(),
        "log_path": None if attempt.log_path is None else str(attempt.log_path),
    }
    print_start(_KIND, keys, pid=attempt.pid, failure=attempt.failure)


@dataclass(frozen=True)
class _Attempt:
    """How a start ended, in the terms of the start document."""

    run_id: str | None = None  # None when this start recorded no run, and then no log is left
    log_path: Path | None = None
    pid: int | None = None  # set for a receipt
    failure: dict[str, object] | None = None  # set without one


def _check_options(options: Mapping[str, Any]) -> None:
    for name, flag in REFUSED_OPTIONS.items():
        if options[name] not in (None, False):
            raise StartFailure(
                StartFailureKind.INVALID_PARAMETER, f"{flag} cannot be combined with --background."
            )


def _checked_run_id(run_id: str | None) -> str | None:
    """*run_id*, once it is safe to build a path from it."""
    if run_id is not None:
        try:
            check_run_id(run_id)
        except ValueError as exc:
            raise StartFailure(StartFailureKind.INVALID_RUN_ID, str(exc)) from None
    return run_id


def _start_new_run(pipeline: str, given_id: str | None) -> _Attempt:
    """Start a run that has no record yet, while holding the lock on its log (D9)."""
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
        raise StartFailure(StartFailureKind.LOG_FAILED, f"cannot write the run's log: {exc}") from None


def _refuse_recorded(manager: StateManager, run_id: str) -> None:
    if manager.has_record(run_id):
        raise StartFailure(StartFailureKind.RUN_EXISTS, f"run '{run_id}' already exists")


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
        return _Attempt(run_id, log_path, failure=_unconfirmed(run_id))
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


def _unconfirmed(run_id: str) -> dict[str, object]:
    return StartFailure(
        StartFailureKind.START_UNCONFIRMED,
        f"Run {run_id} was recorded, but its worker ended before it confirmed the start. "
        f"Its log may say why. To continue it: {resume_command(run_id)}",
    ).document()
