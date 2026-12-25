"""What every command with ``--background`` shares (slice 482 D2, D4).

The platform check, why a worker did not start, and the one JSON object on stdout that a
background start prints. What the object says about the run itself is the command's own.
"""

from __future__ import annotations

import json
import sys
from collections.abc import Mapping
from pathlib import Path
from typing import NoReturn

import typer

from squadron.cli.background.launcher import StartResult, WorkerStart
from squadron.cli.background.start_failure import StartFailure
from squadron.pipeline.start_failure_kind import StartFailureKind

#: Where a process can leave its caller's session (D2), by ``sys.platform``.
SUPPORTED_PLATFORMS = {"darwin": "macOS", "linux": "Linux"}
LOG_TAIL_LINES = 20


def check_platform() -> None:
    """Refuse a system on which a worker would end with its caller."""
    if sys.platform not in SUPPORTED_PLATFORMS:
        raise StartFailure(
            StartFailureKind.UNSUPPORTED_PLATFORM,
            f"--background works on {' and '.join(SUPPORTED_PLATFORMS.values())}, "
            f"not on {sys.platform}.",
        )


def start_failure(start: WorkerStart, log_path: Path, log_offset: int) -> dict[str, object]:
    """The ``failure`` object for a *start* without a receipt.

    The worker's own words count when it sent any. Otherwise the log says what happened;
    *log_offset* is its size before this start.
    """
    if start.failure is not None:
        return start.failure
    written = _log_tail(log_path, log_offset)
    if start.result is StartResult.TIMED_OUT:
        stopped = "The start took too long and was stopped. Nothing was started."
        message = f"{stopped}\n{written}" if written else stopped
        return StartFailure(StartFailureKind.START_TIMEOUT, message).document()
    silent = f"The worker ended with exit code {start.exit_code} and wrote nothing."
    return StartFailure(StartFailureKind.START_FAILED, written or silent).document()


def _log_tail(log_path: Path, offset: int) -> str:
    """The last lines written to the log from *offset* on; empty when there are none."""
    try:
        with log_path.open("rb") as log_file:
            log_file.seek(offset)
            written = log_file.read()
    except OSError as exc:
        return f"The log cannot be read: {exc}"  # the start failed; this must not hide that
    # What an agent or git prints need not be UTF-8.
    lines = written.decode("utf-8", errors="replace").strip().splitlines()
    return "\n".join(lines[-LOG_TAIL_LINES:])


def print_start(
    kind: str,
    keys: Mapping[str, object],
    *,
    pid: int | None = None,
    failure: Mapping[str, object] | None = None,
) -> NoReturn:
    """Print the start document and exit: 0 for a receipt, 1 when there is a *failure*.

    *kind* names what was to be started and *keys* describe it. A receipt has the *pid*.
    """
    started = failure is None
    document = {"kind": kind, "started": started, **keys, "pid": pid, "failure": failure}
    typer.echo(json.dumps(document, indent=2))
    raise typer.Exit(0 if started else 1)
