"""``sq run --background``: the side that starts the worker and returns (slice 482).

Checks only what has to be known before there is a worker and a log. The worker runs the
same command line as an ordinary ``sq run`` and makes every other check itself (D1).
"""

from __future__ import annotations

import os
import socket
from collections.abc import Mapping
from datetime import UTC, datetime
from pathlib import Path
from typing import Any, NoReturn

from squadron.cli.background.start import (
    Attempt,
    BackgroundStart,
    check_platform,
    log_failed,
    print_start,
)
from squadron.cli.background.start_failure import StartFailure
from squadron.cli.commands.run_background_checks import NEW_FLAG
from squadron.pipeline.owned_record import RecordKind
from squadron.pipeline.recorded_directory import (
    RecordedRunError,
    load_recorded_run,
    recorded_directory,
)
from squadron.pipeline.resume_command import resume_command
from squadron.pipeline.run_claim import live_run_text
from squadron.pipeline.run_holder import run_holder
from squadron.pipeline.run_liveness import RunLiveness, assess_liveness
from squadron.pipeline.run_log import run_log_path
from squadron.pipeline.start_failure_kind import StartFailureKind
from squadron.pipeline.state import (
    STATE_READ_ERRORS,
    ExecutionMode,
    RunState,
    StateManager,
    check_run_id,
    new_run_id,
)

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
        attempt = Attempt(failure=failure.document())
    if resumed_run is not None:
        keys = _resume_keys(resumed_run)
    else:
        keys = _keys(attempt.run_id, pipeline, os.getcwd(), attempt.log_path, resumed=False)
    print_start(RecordKind.RUN, keys, pid=attempt.pid, failure=attempt.failure)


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
        "review": None,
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


def _start_new_run(pipeline: str, given_id: str | None) -> Attempt:
    if given_id is not None:
        _check_id(given_id)
    run_id = given_id if given_id is not None else new_run_id(pipeline)
    return _background_start(_manager()).new(run_id)


def _resume(run_id: str) -> Attempt:
    _check_id(run_id)
    manager = _manager()
    _check_record(manager, run_id)
    return _background_start(manager).again(run_id)


def _manager() -> StateManager:
    try:
        return StateManager()
    except OSError as exc:  # it makes the runs directory
        raise log_failed(RecordKind.RUN, exc) from None


def _background_start(manager: StateManager) -> BackgroundStart:
    return BackgroundStart(manager, manager.runs_dir, resume_command)


def _check_record(manager: StateManager, run_id: str) -> None:
    """Refuse a run whose record already says that no worker can continue it."""
    try:
        state = load_recorded_run(run_id, manager)
        _refuse_driven(state)
        recorded_directory(state)
    except RecordedRunError as exc:
        raise StartFailure(exc.kind, str(exc)) from None


def _refuse_driven(state: RunState) -> None:
    """Refuse a run that a session or another process drives."""
    if state.execution_mode is ExecutionMode.PROMPT_ONLY:
        raise StartFailure(
            StartFailureKind.PROMPT_ONLY_RUN,
            f"Run '{state.run_id}' is driven by a session through /sq:run, "
            "so no process can continue it.",
        )
    _refuse_owned(state)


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
