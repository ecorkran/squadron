"""``sq review pr --from FILE``: post or sort a saved review instead of running one (387 D14).

No review runs. Without ``--judge`` no model is called and nothing is saved. The file's PR
must be the target's, and its ``reviewed_sha`` is the reviewed sha everywhere the post step
uses one.
"""

from __future__ import annotations

from collections.abc import Sequence
from pathlib import Path

import typer

from squadron.cli.commands.param_parsing import was_passed
from squadron.cli.commands.pr import render_code_host_error, resolve_and_fetch_pull_request
from squadron.cli.commands.refusal import refuse
from squadron.cli.commands.review_pr_judge import (
    apply_judgement,
    judge_failure,
    run_judge,
    saved_review_retry,
)
from squadron.cli.commands.review_pr_post import post_review
from squadron.codehost.errors import CodeHostError
from squadron.codehost.models import pr_key
from squadron.recipes.comb_call import StageModel
from squadron.recipes.pr_judge import JudgeError
from squadron.review.saved_pr_review import (
    SAVE_HINT,
    SavedReviewError,
    drop_findings,
    load,
)

#: The options that only shape a review run or its output and save, as (parameter name,
#: flag). Nothing is reviewed or saved under ``--from``, so each would be silently ignored.
REVIEW_RUN_OPTIONS: tuple[tuple[str, str], ...] = (
    ("model", "--model"),
    ("effort", "--effort"),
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


def check_from_options(
    ctx: typer.Context,
    *,
    post: bool,
    judge: bool,
    from_file: Path | None,
    drop: Sequence[str] | None,
) -> None:
    """The refusals that need no host call and no file read (D14's first two rows)."""
    if drop and from_file is None:
        raise refuse("--drop requires --from")
    if from_file is None:
        return
    if not post and not judge:
        raise refuse("--from requires --post or --judge")
    for name, flag in REVIEW_RUN_OPTIONS:
        if was_passed(ctx, name):
            raise refuse(f"{flag} cannot be used with --from: no review runs, so it would do nothing")


def drop_ids(values: Sequence[str] | None) -> list[str]:
    """``--drop`` values as ids: comma-separated or repeated, stripped, empties left out."""
    return [part.strip() for value in values or () for part in value.split(",") if part.strip()]


def post_saved_review(
    target: str | None,
    checkout_cwd: str,
    *,
    from_file: Path,
    drop: Sequence[str] | None,
    post: bool,
    dry_run: bool,
    inline: bool,
    judge_model: StageModel | None,
) -> None:
    """Load, drop, fetch the PR, check it is the file's, then the post step when *post* is set.

    With *judge_model*, the judge first sorts what is left (390).
    """
    try:
        saved = load(from_file)
        review = drop_findings(saved.review, drop_ids(drop))
    except SavedReviewError as exc:
        raise refuse(str(exc)) from exc
    if judge_model is not None and review.complete is None:
        raise refuse(f"{from_file} does not say whether its review is complete. {SAVE_HINT}")

    try:
        host, resolved, fetched = resolve_and_fetch_pull_request(target, checkout_cwd)
    except CodeHostError as exc:
        render_code_host_error(exc)
        raise typer.Exit(code=1) from exc

    record = resolved.record
    file_key = pr_key(saved.host, saved.owner, saved.repository, saved.number)
    if file_key != record.key:
        raise refuse(f"{from_file} is a review of {file_key}, not of {record.key}")
    if judge_model is not None and fetched.head_sha != review.reviewed_sha:
        # The judge checks claims against the code, so it must be the code that was reviewed.
        raise refuse(
            f"--judge needs the pull request at the reviewed commit: {from_file} reviewed "
            f"{review.reviewed_sha}, the pull request is at {fetched.head_sha}. Run a new review."
        )
    if inline and fetched.head_sha != review.reviewed_sha:
        raise refuse(
            f"--inline needs the pull request at the reviewed commit: {from_file} reviewed "
            f"{review.reviewed_sha}, the pull request is at {fetched.head_sha}. "
            "Run a new review, or post without --inline."
        )
    if judge_model is not None:
        try:
            judgement = run_judge(
                review,
                model=judge_model,
                runner=host.runner,
                record=record,
                fetched=fetched,
                checkout_cwd=checkout_cwd,
                fetch_submodules=not resolved.is_cross_repository,
            )
            review = apply_judgement(review, judgement, review_file=from_file, dry_run=dry_run)
        except JudgeError as exc:
            raise judge_failure(exc, retry=saved_review_retry(from_file)) from exc
    if post:
        post_review(
            host,
            record,
            review,
            dry_run=dry_run,
            cwd=checkout_cwd,
            inline=inline,
            fetched=fetched,
        )
