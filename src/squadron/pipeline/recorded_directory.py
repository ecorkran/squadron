"""The run to resume and the directory it recorded (slice 483 D9).

Two functions, because ``sq run --resume --background`` refuses prompt-only and live runs
between them. The MCP server resumes a run through the same two.
"""

from __future__ import annotations

from pathlib import Path

from squadron.pipeline.resume_command import resume_command
from squadron.pipeline.start_failure_kind import StartFailureKind
from squadron.pipeline.state import STATE_READ_ERRORS, RunState, StateManager


class RecordedRunError(Exception):
    """The run cannot be resumed from its record; *kind* says why."""

    def __init__(self, kind: StartFailureKind, message: str) -> None:
        super().__init__(message)
        self.kind = kind


def load_recorded_run(run_id: str, state_manager: StateManager) -> RunState:
    """The record of *run_id*.

    Raises:
        RecordedRunError: there is no record, or it cannot be read.
    """
    try:
        return state_manager.load(run_id)
    except FileNotFoundError:
        raise RecordedRunError(StartFailureKind.RUN_NOT_FOUND, f"Run '{run_id}' not found.") from None
    except STATE_READ_ERRORS as exc:
        raise RecordedRunError(
            StartFailureKind.RUN_UNREADABLE, f"The record of run '{run_id}' cannot be read: {exc}"
        ) from exc


def recorded_directory(state: RunState) -> Path:
    """The directory the run of *state* started in.

    Raises:
        RecordedRunError: the run recorded none, or it no longer exists.
    """
    if state.working_directory is None:
        raise RecordedRunError(
            StartFailureKind.DIRECTORY_UNKNOWN,
            f"Run '{state.run_id}' did not record its directory. "
            f"In the project's directory, use: {resume_command(state.run_id)}",
        )
    directory = Path(state.working_directory)
    if not directory.is_dir():
        raise RecordedRunError(
            StartFailureKind.DIRECTORY_MISSING,
            f"run {state.run_id} started in {state.working_directory}, which no longer exists.",
        )
    return directory
