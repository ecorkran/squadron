"""What a review command tells the ``ReviewJob`` of its background process (slice 484 D6).

A foreground review has no job, and everything here then does nothing.
"""

from __future__ import annotations

from collections.abc import Generator, Iterable
from contextlib import contextmanager
from pathlib import Path
from typing import cast

import click
import typer

from squadron.cli.commands.review_start_checks import code_host_message
from squadron.codehost.errors import CodeHostError
from squadron.core.process_runner import ProcessTimedOutError
from squadron.pipeline.convergence import severity_counts
from squadron.pipeline.review_job import FailureKind, ReviewJob
from squadron.review.models import ReviewResult

#: Where the job is in ``ctx.meta``, which a command shares with every function it calls.
REVIEW_JOB_META = "squadron.review_job"


def current_review_job() -> ReviewJob | None:
    """The job of the command that is running; ``None`` for a foreground review."""
    context = click.get_current_context(silent=True)
    if context is None:
        return None
    return cast("ReviewJob | None", context.meta.get(REVIEW_JOB_META))


def note_saved(result: ReviewResult, paths: Iterable[Path]) -> None:
    """Note the files that hold *result*. None at all means that it could not be written."""
    if (job := current_review_job()) is None:
        return
    # Absolute, for a reader that works in another directory.
    files = [path.absolute() for path in paths]
    if not files:
        job.not_saved("the review file could not be written")
    counts = severity_counts([{"severity": finding.severity} for finding in result.findings])
    for file in files:
        job.saved(file, result.verdict, counts)


def note_not_saved(error: OSError) -> None:
    """Note why a file could not be written."""
    if (job := current_review_job()) is not None:
        job.not_saved(str(error))


def note_failed(kind: FailureKind | None, message: str | None) -> None:
    """Note what is about to end the review. An empty *message* counts as none."""
    if (job := current_review_job()) is not None:
        job.failed(kind, message or None)


def note_posted() -> None:
    """Note that the review is on the pull request."""
    if (job := current_review_job()) is not None:
        job.posted()


def note_end() -> None:
    """Note that the command came to its last step."""
    if (job := current_review_job()) is not None:
        job.reached_end()


@contextmanager
def failing_as(kind: FailureKind) -> Generator[None]:
    """Note any exception that leaves the block as a failure of *kind*, and let it go on."""
    try:
        yield
    except Exception as exc:
        note_failed(kind, _reason(exc))
        raise


def _reason(exc: BaseException) -> str | None:
    """The text of *exc*. An exit has none: it is that of its cause, or ``None``."""
    if isinstance(exc, typer.Exit):
        return None if exc.__cause__ is None else _reason(exc.__cause__)
    if isinstance(exc, (CodeHostError, ProcessTimedOutError)):
        return code_host_message(exc)
    return str(exc) or type(exc).__name__
