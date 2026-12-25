"""An exit that says why nothing was started (slice 482 D4)."""

from __future__ import annotations

from typing import TextIO

import typer
from rich import print as rprint
from rich.markup import escape

from squadron.pipeline.start_failure_kind import StartFailureKind


class StartFailure(typer.Exit):
    """A ``typer.Exit`` that also carries the kind and the message of the failure.

    A foreground command prints its error and exits with *code*, as with any other exit. A
    background start puts the rest in its document: *holder* is the process in the way
    (D7), *paused_run* the outcome document of the paused run (D5).
    """

    def __init__(
        self,
        kind: StartFailureKind,
        message: str,
        code: int = 1,
        *,
        holder: dict[str, object] | None = None,
        paused_run: dict[str, object] | None = None,
    ) -> None:
        super().__init__(code)
        self.kind = kind
        self.message = message
        self.holder = holder
        self.paused_run = paused_run

    def __str__(self) -> str:
        return f"{self.kind}: {self.message}"

    def document(self) -> dict[str, object]:
        """The ``failure`` object of a start document."""
        return {
            "kind": self.kind.value,
            "message": self.message,
            "holder": self.holder,
            "paused_run": self.paused_run,
        }


def printed_failure(
    kind: StartFailureKind,
    message: str,
    code: int = 1,
    *,
    file: TextIO | None = None,
    holder: dict[str, object] | None = None,
    paused_run: dict[str, object] | None = None,
) -> StartFailure:
    """Print ``Error: <message>`` in red to *file*, or stdout, and return the failure to raise."""
    rprint(f"[red]Error: {escape(message)}[/red]", file=file)
    return StartFailure(kind, message, code, holder=holder, paused_run=paused_run)
