"""``sq review ... --background`` (slice 484): the decorator of the commands that have it.

In the caller's process it starts a worker and returns, after checking only what has to be
known before there is a worker and a log. The worker runs the same command line as an
ordinary review and makes every other check itself. It also works out what is reviewed,
and sends that for the start document (D1).
"""

from __future__ import annotations

import sys
from collections.abc import Callable
from functools import wraps
from pathlib import Path
from typing import NoReturn

import typer

from squadron.cli.background.start import (
    Attempt,
    BackgroundStart,
    check_platform,
    log_failed,
    log_tail,
    print_start,
)
from squadron.cli.background.start_failure import StartFailure
from squadron.cli.background.start_hook import (
    StartHook,
    current_start_hook,
    reports_start_failure,
)
from squadron.cli.commands.param_parsing import was_passed
from squadron.cli.commands.review_output import OutputMode
from squadron.cli.commands.review_progress import current_review_job, described_review
from squadron.cli.current_context import command_context
from squadron.pipeline.background_review import BackgroundReviewStore, ReviewType, new_review_id
from squadron.pipeline.owned_record import RecordKind
from squadron.pipeline.run_log import run_log_path
from squadron.pipeline.start_failure_kind import StartFailureKind

OPTION_HELP = (
    "Start the review in a process of its own, print a JSON object about the start, "
    "and return. macOS and Linux."
)

#: The options that revise what is reviewed, or that leave nothing to find afterwards (D3),
#: by the name of their parameter. No command has all of them.
REFUSED_OPTIONS = {
    "max_rounds": "--max",
    "revise_model": "--revise-model",
    "no_save": "--no-save",
    "from_file": "--from",
    "drop": "--drop",
    "dry_run": "--dry-run",
}

#: A ``StartFailure`` brings its own kind.
_reports_start = reports_start_failure({typer.BadParameter: StartFailureKind.INVALID_PARAMETER})


def background_review[**P, R](
    review_type: ReviewType,
) -> Callable[[Callable[P, R]], Callable[P, R]]:
    """Decorate a review command that has a ``--background`` option, named ``background``."""

    def decorate(command: Callable[P, R]) -> Callable[P, R]:
        as_worker = _ends_its_job(_reports_start(command))

        @wraps(command)
        def review(*args: P.args, **kwargs: P.kwargs) -> R:
            # The worker has the option on its command line too; its hook tells it apart.
            if current_start_hook() is not None:
                return as_worker(*args, **kwargs)
            context = command_context()
            if context.params["background"]:
                start_review(review_type, context)
            return command(*args, **kwargs)

        return review

    return decorate


def _ends_its_job[**P, R](command: Callable[P, R]) -> Callable[P, R]:
    """Let the record say how *command* ended, once it had a job. It ends as it would."""

    @wraps(command)
    def ending(*args: P.args, **kwargs: P.kwargs) -> R:
        try:
            result = command(*args, **kwargs)
        except BaseException as exc:
            _end_job(exc)
            raise
        _end_job(None)
        return result

    return ending


def _end_job(ending: BaseException | None) -> None:
    """End the job, if the review got that far. *ending* is what left the command."""
    hook, job = current_start_hook(), current_review_job()
    if hook is None or job is None:
        return
    if isinstance(ending, StartFailure):
        job.failed(ending.kind, ending.message)
    job.end(_end_message(hook, ending))


def _end_message(hook: StartHook, ending: BaseException | None) -> str:
    """What to say about a failure that nothing else describes."""
    if ending is not None and not isinstance(ending, (typer.Exit, SystemExit)):
        return f"{type(ending).__name__}: {ending}"
    # An exit has printed why, to the log.
    sys.stdout.flush()
    sys.stderr.flush()
    return log_tail(Path(hook.log_path)) or "the review ended early and wrote nothing"


def start_review(review_type: ReviewType, ctx: typer.Context) -> NoReturn:
    """Start the command line of this process in a worker, print the start document, exit.

    *ctx* is the context of the review command.
    """
    try:
        check_platform()
        _check_options(ctx)
        if review_type is ReviewType.PR:
            _check_named(ctx.params["target"])
        attempt = _start(review_type)
    except StartFailure as failure:
        attempt = Attempt(failure=failure.document())
    print_start(
        RecordKind.REVIEW, _keys(review_type, attempt), pid=attempt.pid, failure=attempt.failure
    )


def _keys(review_type: ReviewType, attempt: Attempt) -> dict[str, object]:
    """The keys of the start document that describe the review, as far as the worker did."""
    described = attempt.description
    return {
        "run_id": attempt.run_id,
        "pipeline": None,
        "resumed": False,
        "review": described_review(review_type, None) if described is None else described.review,
        "working_directory": None if described is None else described.working_directory,
        "log_path": None if attempt.log_path is None else str(attempt.log_path),
    }


def _check_options(ctx: typer.Context) -> None:
    for name, flag in REFUSED_OPTIONS.items():
        if was_passed(ctx, name):
            raise _invalid(f"{flag} cannot be combined with --background.")
    # In the foreground these two fail once the model has answered.
    output = ctx.params["output"]
    if output not in list(OutputMode):
        raise _invalid(f"--output is one of {', '.join(OutputMode)}, not '{output}'.")
    if output == OutputMode.FILE and not ctx.params["output_path"]:
        raise _invalid("--output file needs --output-path.")


def _invalid(message: str) -> StartFailure:
    return StartFailure(StartFailureKind.INVALID_PARAMETER, message)


def _check_named(pull_request: str | None) -> None:
    """Refuse the pull request of the current branch: nobody sees which one was taken (D3)."""
    if pull_request is None or not pull_request.strip():
        raise StartFailure(
            StartFailureKind.MISSING_PARAMETER, "--background needs the pull request to review."
        )


def _start(review_type: ReviewType) -> Attempt:
    store = BackgroundReviewStore()
    try:
        store.records_dir.mkdir(parents=True, exist_ok=True)
    except OSError as exc:
        raise log_failed(RecordKind.REVIEW, exc) from None
    return BackgroundStart(store, store.records_dir).new(_unused_id(store, review_type))


def _unused_id(store: BackgroundReviewStore, review_type: ReviewType) -> str:
    """An id with neither a record nor a log, which another start may be writing to."""
    while True:
        review_id = new_review_id(review_type)
        if not (store.has_record(review_id) or run_log_path(store.records_dir, review_id).exists()):
            return review_id
