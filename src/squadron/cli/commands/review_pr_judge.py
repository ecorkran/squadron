"""``sq review pr --post --judge``: the CLI side of the PR judge (slice 389).

``recipes/pr_judge.py`` asks the question. This module checks the options, gives the judge
a worktree and a review call, and says and saves what it decided. ``run_judge`` and
``apply_judgement`` raise ``JudgeError`` and never exit, so a caller posting many PRs can
go on to the next.
"""

from __future__ import annotations

import asyncio
import hashlib
import logging
import shlex
import uuid
from contextlib import ExitStack
from dataclasses import replace
from functools import partial
from pathlib import Path

import typer
from rich.console import Console
from rich.markup import escape

from squadron.cli.commands.refusal import refuse
from squadron.codehost.models import FetchedRange, PullRequestRecord
from squadron.codehost.worktree import ScratchWorktree, WorktreeError
from squadron.config.keys import REVIEW_PR_JUDGE_MODEL_KEY
from squadron.config.manager import get_config
from squadron.core.file_write import write_new_file
from squadron.core.process_runner import ProcessRunner, ProcessTimedOutError
from squadron.metrology.recall_run_models import CombVerdict
from squadron.pipeline.start_failure_kind import StartFailureKind
from squadron.recipes.comb_call import StageModel
from squadron.recipes.model_ref import missing_key_reason, unusable_alias_reason
from squadron.recipes.pr_judge import (
    JudgeError,
    Judgement,
    JudgeRecord,
    judge_record_path,
    judge_review,
    judged_findings,
)
from squadron.recipes.stage_config import stage_model
from squadron.review.models import Verdict
from squadron.review.parsers import verdict_from_severities
from squadron.review.persistence import archive_existing_review
from squadron.review.postable_review import PostableReview
from squadron.review.review_client import run_review_with_profile
from squadron.review.saved_pr_review import drop_findings

_logger = logging.getLogger(__name__)

_ROLE = "judge"
#: The verdicts whose findings get a line of their own (D8).
_LISTED_VERDICTS = (CombVerdict.DROP, CombVerdict.UNDECIDED)
_JSON_SUFFIX = ".json"


def check_judge_options(*, judge: bool, post: bool, checkout_cwd: str) -> StageModel | None:
    """The judge's model, or ``None`` without ``--judge``.

    Every refusal here comes before any host or model call, so a review is never paid for
    and then left unposted (D6).
    """
    if not judge:
        return None
    if not post:
        raise refuse("--judge requires --post", StartFailureKind.INVALID_PARAMETER)
    # Read from the operator's checkout, so nothing a PR changes can pick the judge (D4).
    configured = get_config(REVIEW_PR_JUDGE_MODEL_KEY, cwd=checkout_cwd)
    alias = configured.strip() if isinstance(configured, str) else ""
    if not alias:
        raise refuse(
            f"--judge needs a model: {REVIEW_PR_JUDGE_MODEL_KEY} is unset. Set it with "
            f"`sq config set {REVIEW_PR_JUDGE_MODEL_KEY} ALIAS`.",
            StartFailureKind.INVALID_PARAMETER,
        )
    if (reason := unusable_alias_reason(_ROLE, alias)) is not None:
        raise refuse(reason, StartFailureKind.INVALID_PARAMETER)
    if (reason := missing_key_reason(_ROLE, alias)) is not None:
        raise refuse(reason, StartFailureKind.MISSING_CREDENTIAL)
    return stage_model(alias)


def run_judge(
    review: PostableReview,
    *,
    model: StageModel,
    runner: ProcessRunner,
    record: PullRequestRecord,
    fetched: FetchedRange,
    checkout_cwd: str,
    worktree: Path | None = None,
) -> Judgement:
    """Judge *review* reading the code in *worktree*, or in a scratch one made for the call.

    Synchronous: a caller with a running event loop calls it through ``asyncio.to_thread``.
    Raises ``JudgeError``.
    """
    if not judged_findings(review):
        return Judgement.nothing_to_judge(model)
    # D4: code from the worktree; conventions and config from the operator's checkout.
    review_call = partial(
        run_review_with_profile, convention_root=checkout_cwd, setting_sources_override=[]
    )

    def _judge_in(directory: Path) -> Judgement:
        return asyncio.run(
            judge_review(
                review,
                worktree=directory,
                changed_paths=fetched.changed_paths,
                model=model,
                review_call=review_call,
            )
        )

    if worktree is not None:
        return _judge_in(worktree)
    run_id = uuid.uuid4().hex[:8]
    scratch = ScratchWorktree(runner, record, fetched.head_ref, run_id, checkout_cwd)
    # The try wraps entry alone, so a failure in the call itself is not mistaken for one of
    # the worktree; the stack owns removal. The error's fix hint offers --no-tools, which
    # would not give the judge any code to read.
    with ExitStack() as stack:
        try:
            entered = stack.enter_context(scratch)
        except (WorktreeError, ProcessTimedOutError) as exc:
            raise JudgeError(f"no worktree for the judge to read the code in: {exc}") from exc
        return _judge_in(entered.path)


def apply_judgement(
    review: PostableReview, judgement: Judgement, *, review_file: Path | None, dry_run: bool
) -> PostableReview:
    """Say what the judge decided, save it beside the review, and leave the dropped out.

    Raises ``JudgeError`` when the review was saved and its record cannot be written (D6).
    """
    console = Console(stderr=True)
    _print_judgement(console, judgement)
    if judgement.decisions and not dry_run:
        if review_file is None:
            message = "Judge verdicts not saved: there is no saved review to put them beside."
            _logger.warning(message)
            console.print(f"[yellow]{message}[/yellow]", soft_wrap=True)
        else:
            path = _write_record(review, judgement, review_file)
            console.print(f"Saved judge verdicts to {escape(str(path))}", soft_wrap=True)
    judged = drop_findings(review, judgement.dropped_ids)
    if review.complete is False:
        # D5: an incomplete review never becomes PASS, whatever was dropped from it.
        verdict = verdict_from_severities(finding.level for finding in judged.findings)
        return replace(judged, verdict=Verdict.UNKNOWN if verdict is Verdict.PASS else Verdict.FAIL)
    return judged


def _print_judgement(console: Console, judgement: Judgement) -> None:
    label = f"Judge ({judgement.alias})"
    if not judgement.decisions:
        console.print(escape(f"{label}: nothing to judge"), soft_wrap=True)
        return
    verdicts = [decision.verdict for decision in judgement.decisions.values()]
    console.print(
        escape(
            f"{label}: {len(verdicts)} judged, {verdicts.count(CombVerdict.DROP)} dropped, "
            f"{verdicts.count(CombVerdict.UNDECIDED)} undecided; cost {judgement.cost.cost_text()}"
        ),
        soft_wrap=True,
    )
    for finding_id, decision in judgement.decisions.items():
        if decision.verdict not in _LISTED_VERDICTS:
            continue
        reason = f" — {decision.reason}" if decision.reason else ""
        console.print(escape(f"  {finding_id} {decision.verdict.value}{reason}"), soft_wrap=True)


def _write_record(review: PostableReview, judgement: Judgement, review_file: Path) -> Path:
    """Write the judge record beside *review_file*, archiving an earlier one first (D7)."""
    path = judge_record_path(review_file)
    try:
        record = JudgeRecord.of(
            judgement,
            review_file=review_file.name,
            review_sha256=hashlib.sha256(review_file.read_bytes()).hexdigest(),
            reviewed_sha=review.reviewed_sha,
        )
        if not archive_existing_review(path):
            raise JudgeError(f"cannot write the judge record {path}: the earlier one is not archived")
        content = f"{record.model_dump_json(indent=2)}\n".encode()
        write_new_file(path, content, force=True)
    except OSError as exc:
        raise JudgeError(f"cannot write the judge record {path}: {exc}") from exc
    return path


def judge_failure(error: JudgeError, *, retry: str) -> typer.Exit:
    """The exit for a judge that could not answer: nothing was posted, and how to retry."""
    return refuse(f"Judge failed: {error}. Nothing was posted. {retry}")


def new_review_retry(saved: Path | None, *, url: str, inline: bool, dry_run: bool) -> str:
    """How to retry after a judge failed on a new review saved at *saved*, if it was."""
    if saved is None:
        return "The review was not saved, so a retry is a new review."
    if saved.suffix != _JSON_SUFFIX:
        return (
            f"The review is saved at {saved}. --from reads only a --json review, "
            "so a retry is a new review."
        )
    flags = ["--post", "--from", shlex.quote(str(saved)), "--judge"]
    if inline:
        flags.append("--inline")
    # A preview must not be retried as a real post.
    if dry_run:
        flags.append("--dry-run")
    command = " ".join(["sq review pr", shlex.quote(url), *flags])
    return f"The review is saved at {saved}. Retry without a second review: {command}"


def saved_review_retry(from_file: Path) -> str:
    """How to retry after a judge failed on ``--from``: the same command, ``--drop`` and all."""
    return f"{from_file} is unchanged: run the same command again."
