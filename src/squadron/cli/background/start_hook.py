"""How a command that runs in a background worker reports its start (slice 482 D3, D4).

A plain command has no hook, and everything here then changes nothing. In a worker the
``StartHook`` is Click's context object: the command calls ``ready()`` when only the
recording is left, ``started()`` when the run is recorded and owned, and its failures
before that reach ``failed()`` through ``reports_start_failure``.
"""

from __future__ import annotations

import asyncio
from collections.abc import Callable, Mapping
from functools import wraps
from typing import Protocol

import click

from squadron.cli.background.messages import Message, MessageName
from squadron.cli.background.start_failure import StartFailure
from squadron.pipeline.start_failure_kind import StartFailureKind


class LauncherLink(Protocol):
    """The worker's side of the exchange with the launcher."""

    def send(self, message: Message) -> None:
        """Send *message*. A launcher that is gone is not an error."""
        ...

    def wait_for_go(self) -> bool:
        """Block until the launcher says go; ``False`` when it is gone instead."""
        ...

    def close(self) -> None: ...


class StartHook:
    """Reports the start of one background run, once."""

    def __init__(self, launcher: LauncherLink, run_id: str, log_path: str) -> None:
        self.run_id = run_id
        self.log_path = log_path
        self._launcher = launcher
        self._reported = False

    async def ready(self) -> None:
        """Say that every check passed, and wait until the launcher lets the run be recorded.

        Raises:
            StartFailure: the launcher is gone, so nothing may be recorded.
        """
        self._launcher.send(Message(MessageName.READY))
        if not await asyncio.to_thread(self._launcher.wait_for_go):
            raise StartFailure(
                StartFailureKind.START_FAILED, "the command that was starting this run is gone"
            )

    def started(self) -> None:
        """Say that the run is recorded. From here on it reports through its record."""
        self._reported = True
        self._launcher.send(Message(MessageName.STARTED))
        self._launcher.close()

    def failed(self, failure: StartFailure) -> None:
        """Report why the run did not start; only the first report counts."""
        if self._reported:
            return
        self._reported = True
        self._launcher.send(Message(MessageName.FAILED, failure.document()))


def current_start_hook() -> StartHook | None:
    """The hook of the command that is running; ``None`` for a plain command."""
    context = click.get_current_context(silent=True)
    return None if context is None else context.find_object(StartHook)


def report_start_failure(kind: StartFailureKind, exc: Exception) -> None:
    """Report *exc* for a place that lets it through; without a hook, do nothing."""
    if (hook := current_start_hook()) is not None:
        hook.failed(StartFailure(kind, _text(exc)))


def reports_start_failure[**P, R](
    kinds: Mapping[type[Exception], StartFailureKind],
) -> Callable[[Callable[P, R]], Callable[P, R]]:
    """Decorate a command so that its hook, if any, learns why it did not start.

    A ``StartFailure`` is reported as it is, an exception whose exact type is in *kinds*
    with that kind. Either is raised again, so a command exits as it does without a hook.
    A subclass is not reported: ``typer.Exit`` itself is a ``RuntimeError``.
    """

    def decorate(command: Callable[P, R]) -> Callable[P, R]:
        @wraps(command)
        def reporting(*args: P.args, **kwargs: P.kwargs) -> R:
            try:
                return command(*args, **kwargs)
            except StartFailure as failure:
                if (hook := current_start_hook()) is not None:
                    hook.failed(failure)
                raise
            except tuple(kinds) as exc:
                if (kind := kinds.get(type(exc))) is not None:
                    report_start_failure(kind, exc)
                raise

        return reporting

    return decorate


def _text(exc: Exception) -> str:
    return exc.format_message() if isinstance(exc, click.ClickException) else str(exc)
