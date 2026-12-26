"""One way to refuse a command: a WARNING in the log and a red line on stderr."""

from __future__ import annotations

import logging

import typer
from rich.console import Console
from rich.markup import escape

from squadron.cli.background.start_failure import StartFailure
from squadron.pipeline.start_failure_kind import StartFailureKind

_logger = logging.getLogger(__name__)


def refuse(message: str, kind: StartFailureKind | None = None) -> typer.Exit:
    """Log ``message`` at WARNING, print it in red on stderr, and return the exit to raise.

    With *kind* the exit is a ``StartFailure``, for a refusal before a background start.
    Printed unwrapped, so a path or a retry command in the message can be copied whole.
    """
    _logger.warning(message)
    Console(stderr=True).print(f"[red]{escape(message)}[/red]", soft_wrap=True)
    return typer.Exit(code=1) if kind is None else StartFailure(kind, message)
