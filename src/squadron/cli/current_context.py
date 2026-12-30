"""The context of the command that is running, for code that is not handed one.

typer has its own copy of click and no public way to ask for the current context, so the
command class notes it.
"""

from __future__ import annotations

from collections.abc import Generator
from contextlib import contextmanager
from contextvars import ContextVar
from typing import Any

import typer
from typer.core import TyperCommand

_current: ContextVar[typer.Context | None] = ContextVar("current_command_context", default=None)


def current_context() -> typer.Context | None:
    """The running command's context; ``None`` outside a :class:`ContextCommand`."""
    return _current.get()


def command_context() -> typer.Context:
    """The running command's context, for code that only a :class:`ContextCommand` runs."""
    context = current_context()
    if context is None:
        raise RuntimeError("no command is running: is its class ContextCommand?")
    return context


@contextmanager
def running(context: typer.Context) -> Generator[None]:
    """Make *context* the current one."""
    token = _current.set(context)
    try:
        yield
    finally:
        _current.reset(token)


class ContextCommand(TyperCommand):
    """A command whose code finds its context with :func:`current_context`."""

    def invoke(self, ctx: typer.Context) -> Any:  # pyright: ignore[reportIncompatibleMethodOverride]
        with running(ctx):
            return super().invoke(ctx)
