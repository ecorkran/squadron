"""``sq review pr --post --from FILE``: post a saved review instead of running one (387 D14).

No review runs, no model is called and nothing is saved. The file's PR must be the target's,
and its ``reviewed_sha`` is the reviewed sha everywhere the post step uses one.
"""

from __future__ import annotations

import logging
from collections.abc import Sequence
from pathlib import Path

import click
import typer
from rich.console import Console
from rich.markup import escape

from squadron.cli.commands.pr import render_code_host_error, resolve_and_fetch_pull_request
from squadron.cli.commands.review_pr_post import post_review
from squadron.codehost.errors import CodeHostError
from squadron.codehost.models import pr_key
from squadron.review.saved_pr_review import SavedReviewError, drop_findings, load

_logger = logging.getLogger(__name__)

#: The options that only shape a review run or its output and save, as (parameter name,
#: flag). Nothing is reviewed or saved under ``--from``, so each would be silently ignored.
REVIEW_RUN_OPTIONS: tuple[tuple[str, str], ...] = (
    ("model", "--model"),
    ("profile", "--profile"),
    ("rules", "--rules"),
    ("rules_dir_flag", "--rules-dir"),
    ("no_rules", "--no-rules"),
    ("no_tools", "--no-tools"),
    ("output", "--output"),
    ("output_path", "--output-path"),
    ("reviews_dir_flag", "--reviews-dir"),
    ("use_json", "--json"),
    ("no_save", "--no-save"),
)


def _refuse(message: str) -> typer.Exit:
    """Log ``message`` at WARNING, print it in red on stderr, and return the exit to raise."""
    _logger.warning(message)
    Console(stderr=True).print(f"[red]{escape(message)}[/red]")
    return typer.Exit(code=1)


def _was_passed(ctx: typer.Context, name: str) -> bool:
    source = ctx.get_parameter_source(name)
    return source is not None and source is not click.core.ParameterSource.DEFAULT


def check_from_options(
    ctx: typer.Context, *, post: bool, from_file: Path | None, drop: Sequence[str] | None
) -> None:
    """The refusals that need no host call and no file read (D14's first two rows)."""
    if drop and from_file is None:
        raise _refuse("--drop requires --from")
    if from_file is None:
        return
    if not post:
        raise _refuse("--from requires --post")
    for name, flag in REVIEW_RUN_OPTIONS:
        if _was_passed(ctx, name):
            raise _refuse(f"{flag} cannot be used with --from: no review runs, so it would do nothing")


def drop_ids(values: Sequence[str] | None) -> list[str]:
    """``--drop`` values as ids: comma-separated or repeated, stripped, empties left out."""
    return [part.strip() for value in values or () for part in value.split(",") if part.strip()]


def post_saved_review(
    target: str | None,
    checkout_cwd: str,
    *,
    from_file: Path,
    drop: Sequence[str] | None,
    dry_run: bool,
    inline: bool,
) -> None:
    """Load, drop, fetch the PR, check it is the file's, then the post step unchanged."""
    try:
        saved = load(from_file)
        review = drop_findings(saved.review, drop_ids(drop))
    except SavedReviewError as exc:
        raise _refuse(str(exc)) from exc

    try:
        host, resolved, fetched = resolve_and_fetch_pull_request(target, checkout_cwd)
    except CodeHostError as exc:
        render_code_host_error(exc)
        raise typer.Exit(code=1) from exc

    record = resolved.record
    file_key = pr_key(saved.host, saved.owner, saved.repository, saved.number)
    if file_key != record.key:
        raise _refuse(f"{from_file} is a review of {file_key}, not of {record.key}")
    if inline and fetched.head_sha != review.reviewed_sha:
        raise _refuse(
            f"--inline needs the pull request at the reviewed commit: {from_file} reviewed "
            f"{review.reviewed_sha}, the pull request is at {fetched.head_sha}. "
            "Run a new review, or post without --inline."
        )
    post_review(
        host,
        record,
        review,
        dry_run=dry_run,
        cwd=checkout_cwd,
        inline=inline,
        fetched=fetched,
    )
