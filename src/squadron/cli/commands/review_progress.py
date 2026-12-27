"""The start of a background review in its own process, and what the command tells its job.

A command says what it reviews with ``review_start()`` and that every check passed with
``mark_started()`` (slice 484 D2). From then on there is a ``ReviewJob``, and the ``note``
functions tell it what happened (D6). A foreground review has neither, and everything here
then does nothing.
"""

from __future__ import annotations

from collections.abc import Generator, Iterable
from contextlib import contextmanager
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path
from typing import TYPE_CHECKING, cast

import typer

from squadron.cli.background.credentials import check_profile
from squadron.cli.background.start_failure import printed_failure
from squadron.cli.background.start_hook import StartHook, current_start_hook
from squadron.cli.commands.review_start_checks import code_host_message
from squadron.cli.current_context import command_context, current_context
from squadron.codehost.errors import CodeHostError
from squadron.core.process_runner import ProcessTimedOutError
from squadron.pipeline.background_review import (
    BackgroundReview,
    BackgroundReviewStore,
    PostState,
    ReviewRecordWriter,
    ReviewRunningError,
    ReviewType,
)
from squadron.pipeline.convergence import severity_counts
from squadron.pipeline.owned_record import RUNNING_STATUS, RunOwner
from squadron.pipeline.review_job import FailureKind, ReviewJob
from squadron.pipeline.run_heartbeat import heartbeat_interval_s
from squadron.pipeline.run_holder import run_holder
from squadron.pipeline.run_liveness import RunLiveness
from squadron.pipeline.start_failure_kind import StartFailureKind
from squadron.review.git_utils import checkout_root
from squadron.review.models import ReviewResult
from squadron.review.rules import RulesSource
from squadron.review.save_target import UnnamedTarget

if TYPE_CHECKING:
    from squadron.cli.commands.review import ResolvedReviewer

#: Where the job is in ``ctx.meta``, which a command shares with every function it calls.
REVIEW_JOB_META = "squadron.review_job"


@dataclass(frozen=True)
class ReviewStart:
    """What a background review is about to review."""

    hook: StartHook
    review_type: ReviewType
    target: str
    named: bool  # whether target is a name, so that two reviews of it write one file (D4)
    working_directory: Path
    post: bool


def described_review(review_type: ReviewType, target: str | None) -> dict[str, object]:
    """The ``review`` of a start document. *target* is ``None`` until it is known."""
    return {"type": review_type.value, "target": target}


def review_start(
    review_type: ReviewType, target: str, *, named: bool, directory: str, post: bool = False
) -> ReviewStart | None:
    """Tell the launcher what is reviewed in *directory*; ``None`` for a foreground review.

    From here on a failed start names the target too. *post* says that a post was asked for.
    """
    if (hook := current_start_hook()) is None:
        return None
    working_directory = Path(directory).resolve()
    hook.describe(described_review(review_type, target), str(working_directory))
    return ReviewStart(hook, review_type, target, named, working_directory, post)


def unnamed_target(document: str | None, cwd: str, rules_source: RulesSource) -> UnnamedTarget | None:
    """What a review without a name is saved as; ``None`` in the foreground, which saves none.

    Nobody sees the terminal of a background review, so its findings need a file (D5).
    """
    if (hook := current_start_hook()) is None:
        return None
    return UnnamedTarget(hook.run_id, document, cwd, rules_source)


def mark_started(start: ReviewStart | None, reviewer: ResolvedReviewer | None) -> None:
    """Record the review and tell the launcher that it runs; only the first call counts.

    Every check that needs no model comes before this, and the first model call after it.
    *reviewer* is ``None`` for a review that is decided without a model.

    Raises:
        StartFailure: a credential is missing, the target is being reviewed, or the start
            cannot be recorded.
    """
    if start is None or current_review_job() is not None:
        return
    profiles = () if reviewer is None else reviewer.profiles
    for alias, profile in profiles:
        check_profile(profile, "the review" if alias is None else f"model '{alias}'")
    # Before ready: once the launcher says go, little may still take time.
    directory = start.working_directory
    interval = heartbeat_interval_s(str(directory))
    project_root = checkout_root(directory)
    start.hook.ready_blocking()
    now = datetime.now(UTC)
    writer = _create(
        BackgroundReview(
            run_id=start.hook.run_id,
            status=RUNNING_STATUS,
            started_at=now,
            updated_at=now,
            heartbeat_at=now,
            owner=RunOwner.current(interval),
            review_type=start.review_type,
            target=start.target,
            named=start.named,
            model=None if reviewer is None else reviewer.name,
            working_directory=str(directory),
            project_root=None if project_root is None else str(project_root),
            log_path=start.hook.log_path,
            post=PostState.PENDING if start.post else None,
        )
    )
    job = ReviewJob(writer, interval)
    job.start()
    command_context().meta[REVIEW_JOB_META] = job
    start.hook.started()


def _create(record: BackgroundReview) -> ReviewRecordWriter:
    try:
        return BackgroundReviewStore().create(record)
    except ReviewRunningError as exc:
        holder = run_holder(exc.review.run_id, exc.review.owner)
        raise printed_failure(
            StartFailureKind.REVIEW_RUNNING,
            _running_text(exc),
            holder=None if holder is None else holder.document(),
        ) from None
    except BlockingIOError:
        raise printed_failure(
            StartFailureKind.START_FAILED,
            "the review cannot be recorded: another start has kept its lock on the records.",
        ) from None
    except OSError as exc:
        raise printed_failure(
            StartFailureKind.START_FAILED, f"the review cannot be recorded: {exc}"
        ) from exc


def _running_text(error: ReviewRunningError) -> str:
    """Which review is in the way, and what can be done about it (D4)."""
    review = error.review
    text = f"Review '{review.run_id}' of the same target is still running"
    if review.owner is not None:
        text += f" under pid {review.owner.pid} on {review.owner.hostname}"
    if error.liveness is RunLiveness.STALE:
        return (
            f"{text}. Its heartbeat is overdue, so that process may hang. "
            f"End the process first, then free the target: sq runs prune {review.run_id} --yes"
        )
    return f"{text}. To wait for it: sq runs wait {review.run_id}"


def current_review_job() -> ReviewJob | None:
    """The job of the command that is running; ``None`` for a foreground review."""
    context = current_context()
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
