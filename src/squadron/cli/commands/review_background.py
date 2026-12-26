"""``sq review ... --background``: the side that starts the worker and returns (slice 484).

Checks only what has to be known before there is a worker and a log. The worker runs the
same command line as an ordinary review and makes every other check itself. It also works
out what is reviewed, and sends that for the start document (D1).
"""

from __future__ import annotations

from typing import NoReturn

import typer

from squadron.cli.background.start import (
    Attempt,
    BackgroundStart,
    check_platform,
    log_failed,
    print_start,
)
from squadron.cli.background.start_failure import StartFailure
from squadron.cli.commands.param_parsing import was_passed
from squadron.cli.commands.review_output import OutputMode
from squadron.pipeline.background_review import BackgroundReviewStore, ReviewType, new_review_id
from squadron.pipeline.owned_record import RecordKind
from squadron.pipeline.run_log import run_log_path
from squadron.pipeline.start_failure_kind import StartFailureKind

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
        "review": review_document(review_type, None) if described is None else described.review,
        "working_directory": None if described is None else described.working_directory,
        "log_path": None if attempt.log_path is None else str(attempt.log_path),
    }


def review_document(review_type: ReviewType, target: str | None) -> dict[str, object]:
    """The ``review`` of a start document. *target* is ``None`` until it is known."""
    return {"type": review_type.value, "target": target}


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
