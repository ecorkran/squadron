"""Run a resumed pipeline in the directory it started in (#398).

Every resume path (``--resume`` and its ``--item`` / ``--flagged`` / ``--prompt-only
--next`` forms, and ``--step-done``) reads ``os.getcwd()`` for its agents, its cf
lookups and its pause hook. A resume from another checkout would run the slice against
the wrong project, so the process moves to the run's recorded ``working_directory``
before any of them looks.
"""

from __future__ import annotations

import os
from pathlib import Path

import typer
from rich import print as rprint
from rich.markup import escape

from squadron.pipeline.state import STATE_READ_ERRORS, StateManager


def enter_run_directory(run_id: str, state_mgr: StateManager | None = None) -> None:
    """Change to *run_id*'s recorded working directory, or exit 1 if it is gone.

    A run recorded before #303 has no directory and resumes where the shell is.
    """
    manager = state_mgr if state_mgr is not None else StateManager()
    try:
        state = manager.load(run_id)
    except (FileNotFoundError, *STATE_READ_ERRORS):
        # Not handled here: each resume path loads the run itself and reports the error.
        return
    recorded = state.working_directory
    if recorded is None:
        return
    target = Path(recorded)
    if not target.is_dir():
        rprint(
            f"[red]Error: run {escape(run_id)} started in {escape(recorded)}, "
            "which no longer exists.[/red]"
        )
        raise typer.Exit(1)
    if target.resolve() == Path.cwd().resolve():
        return
    os.chdir(target)
    typer.echo(f"Resuming {run_id} in {recorded}, where it started.", err=True)
