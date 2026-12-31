"""``sq review pr --judge``: the CLI side of the PR judge (slices 389 and 390).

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
from collections import Counter
from collections.abc import Sequence
from contextlib import ExitStack
from functools import partial
from pathlib import Path

import typer
from rich.console import Console
from rich.markup import escape

from squadron.cli.commands.refusal import refuse
from squadron.codehost.git_refs import GIT_QUERY_TIMEOUT_SECONDS
from squadron.codehost.models import FetchedRange, PullRequestRecord
from squadron.codehost.worktree import ScratchWorktree, WorktreeError
from squadron.config.manager import get_typed_config
from squadron.core.file_write import write_new_file
from squadron.core.process_runner import ProcessRunner, ProcessTimedOutError
from squadron.pipeline.start_failure_kind import StartFailureKind
from squadron.recipes.comb_call import StageModel
from squadron.recipes.model_ref import (
    RecipeRef,
    ReviewModelError,
    classify_review_model,
    missing_key_reason,
    unusable_alias_reason,
)
from squadron.recipes.pr_judge import (
    JudgeError,
    Judgement,
    JudgeRecord,
    judge_record_path,
    judge_review,
    judged_findings,
)
from squadron.recipes.recipe_search import production_recipe_dirs
from squadron.recipes.sort_call import change_input
from squadron.recipes.stage_config import stage_model
from squadron.review.config_only import template_for_config_only
from squadron.review.default_reviewer import PR_JUDGE_MODEL
from squadron.review.diff_files import size_diff
from squadron.review.finding_sort import SortAnswer
from squadron.review.git_utils import changed_paths
from squadron.review.models import StructuredFinding
from squadron.review.persistence import archive_existing_review
from squadron.review.postable_review import PostableReview
from squadron.review.review_client import run_review_with_profile
from squadron.review.rounds.changed_lines import DIFF_FORMAT_FLAGS
from squadron.review.saved_pr_review import apply_sort
from squadron.review.templates import get_template, load_all_templates

_logger = logging.getLogger(__name__)

_ROLE = "judge"
#: The answers in the order their findings are printed (390 D9).
_PRINT_ORDER = (
    SortAnswer.BLOCK,
    SortAnswer.FIX,
    SortAnswer.UNDECIDED,
    SortAnswer.SKIP,
    SortAnswer.DROP,
)
_JSON_SUFFIX = ".json"
#: Git's own default, whatever ``diff.context`` says.
_CONTEXT_FLAG = "--unified=3"
#: The template a pull request is reviewed with.
_REVIEW_TEMPLATE = "code"
_TOTAL_LIMIT_KEY = "review.max_total_injection_bytes"


def check_judge_options(
    *, judge: bool, judge_model: str | None, checkout_cwd: str
) -> StageModel | None:
    """The judge's model, or ``None`` without ``--judge``: *judge_model*, or the default (390 D3).

    Every refusal here comes before any host or model call, so a review is never paid for
    and then left unsorted (389 D6).
    """
    if not judge:
        if judge_model is not None:
            raise refuse("--judge-model requires --judge", StartFailureKind.INVALID_PARAMETER)
        return None
    alias = PR_JUDGE_MODEL if judge_model is None else judge_model
    if (reason := _not_an_alias_reason(alias, checkout_cwd)) is not None:
        raise refuse(reason, StartFailureKind.INVALID_PARAMETER)
    if (reason := unusable_alias_reason(_ROLE, alias)) is not None:
        raise refuse(reason, StartFailureKind.INVALID_PARAMETER)
    if (reason := missing_key_reason(_ROLE, alias)) is not None:
        raise refuse(reason, StartFailureKind.MISSING_CREDENTIAL)
    return stage_model(alias)


def _not_an_alias_reason(name: str, checkout_cwd: str) -> str | None:
    """Why *name* is not a model alias, or ``None``. A recipe is many calls; the judge is one."""
    search_dirs = production_recipe_dirs(Path(checkout_cwd))
    try:
        ref = classify_review_model(name, profile_source=False, search_dirs=search_dirs)
    except ReviewModelError as exc:
        return f"the judge needs a model alias, not '{name}': {exc}"
    if isinstance(ref, RecipeRef):
        return f"the judge needs a model alias, not '{name}', which is a recipe ({ref.path})"
    return None


def run_judge(
    review: PostableReview,
    *,
    model: StageModel,
    runner: ProcessRunner,
    record: PullRequestRecord,
    fetched: FetchedRange,
    checkout_cwd: str,
    fetch_submodules: bool,
    worktree: Path | None = None,
) -> Judgement:
    """Judge *review* reading the code in *worktree*, or in a scratch one made for the call.

    *fetch_submodules* is for the scratch one: false for a pull request from a fork.

    Synchronous: a caller with a running event loop calls it through ``asyncio.to_thread``.
    Raises ``JudgeError``.
    """
    if not judged_findings(review):
        return Judgement.nothing_to_judge(model)
    change = _change(runner, fetched, checkout_cwd)
    # D4: code from the worktree; conventions and config from the operator's checkout.
    review_call = partial(
        run_review_with_profile, convention_root=checkout_cwd, setting_sources_override=[]
    )

    def _judge_in(directory: Path) -> Judgement:
        return asyncio.run(
            judge_review(
                review,
                worktree=directory,
                change=change,
                model=model,
                review_call=review_call,
            )
        )

    if worktree is not None:
        return _judge_in(worktree)
    run_id = uuid.uuid4().hex[:8]
    scratch = ScratchWorktree(
        runner,
        record,
        fetched.head_ref,
        run_id,
        checkout_cwd,
        fetch_submodules=fetch_submodules,
    )
    # The try wraps entry alone, so a failure in the call itself is not mistaken for one of
    # the worktree; the stack owns removal. The error's fix hint offers --no-tools, which
    # would not give the judge any code to read.
    with ExitStack() as stack:
        try:
            entered = stack.enter_context(scratch)
        except WorktreeError as exc:
            raise JudgeError(f"no worktree for the judge to read the code in: {exc}") from exc
        return _judge_in(entered.path)


def _change(runner: ProcessRunner, fetched: FetchedRange, checkout_cwd: str) -> str:
    """The diff of the reviewed range as the judge is sent it (390 D4), or ``JudgeError``."""
    patterns, hidden = _hidden_files(fetched, checkout_cwd)
    # The operator's git settings must not change what the judge is sent.
    argv = ["git", "diff", *DIFF_FORMAT_FLAGS, _CONTEXT_FLAG, fetched.diff_range]
    if patterns:
        argv += ["--", ".", *(f":!{pattern}" for pattern in patterns)]
    try:
        result = runner.run(argv, cwd=checkout_cwd, timeout=GIT_QUERY_TIMEOUT_SECONDS)
    except ProcessTimedOutError as exc:
        raise _no_diff(f"git diff {fetched.diff_range} exceeded {exc.timeout}s") from exc
    if result.returncode != 0:
        raise _no_diff(f"git diff {fetched.diff_range} failed: {result.stderr.strip()}")
    if not result.stdout.strip():
        raise _no_diff(f"git diff {fetched.diff_range} is empty")
    try:
        max_file = get_typed_config("review.max_file_size_bytes", int, cwd=checkout_cwd)
        max_total = get_typed_config(_TOTAL_LIMIT_KEY, int, cwd=checkout_cwd)
    except ValueError as exc:
        raise _no_diff(str(exc)) from exc
    sized = size_diff(result.stdout, max_file_chars=max_file, max_total_chars=max_total)
    if sized.text is None:
        Console(stderr=True).print(
            f"[yellow]The judge was not shown the diff, only the names of its files: it is over "
            f"{_TOTAL_LIMIT_KEY} ({max_total}).[/yellow]",
            soft_wrap=True,
        )
    return change_input(sized, hidden=hidden)


def _hidden_files(fetched: FetchedRange, checkout_cwd: str) -> tuple[list[str], list[str]]:
    """The patterns that hide files from the reviewer, and the changed files they hide.

    Both empty when they would hide every file, as a review then shows them all, and when git
    cannot say: the judge's own ``git diff`` then gives the reason.
    """
    load_all_templates()
    template = get_template(_REVIEW_TEMPLATE)
    if template is None:
        return [], []
    template = template_for_config_only(template, fetched.diff_range, checkout_cwd)
    patterns = template.diff_exclude_patterns or []
    shown = changed_paths(fetched.diff_range, checkout_cwd, patterns)
    changed = changed_paths(fetched.diff_range, checkout_cwd, None)
    if not shown or changed is None:
        return [], []
    return patterns, [path for path in changed if path not in set(shown)]


def _no_diff(reason: str) -> JudgeError:
    message = f"no diff to show the judge: {reason}"
    _logger.warning(message)
    return JudgeError(message)


def apply_judgement(
    review: PostableReview, judgement: Judgement, *, review_file: Path | None, dry_run: bool
) -> PostableReview:
    """Sort *review* as the judge decided, say so, and save the answers beside the review.

    Raises ``JudgeError`` when the review was saved and its record cannot be written (D6).
    """
    console = Console(stderr=True)
    if not judgement.sort.decisions:
        console.print(escape(f"Judge ({judgement.alias}): nothing to judge"), soft_wrap=True)
        return review
    judged = apply_sort(review, judgement.sort)
    # From the review before the sort, which still has the dropped findings.
    _print_judgement(console, judgement, review.findings)
    console.print(f"Verdict: {judged.verdict.value}")
    if len(judged.coverage) < len(review.coverage):
        for finding in review.coverage:
            console.print(escape(f"  {finding.summary}"), soft_wrap=True)
    if not dry_run:
        if review_file is None:
            message = "Judge verdicts not saved: there is no saved review to put them beside."
            _logger.warning(message)
            console.print(f"[yellow]{message}[/yellow]", soft_wrap=True)
        else:
            path = _write_record(judged, judgement, review_file)
            console.print(f"Saved judge verdicts to {escape(str(path))}", soft_wrap=True)
    return judged


def _print_judgement(
    console: Console, judgement: Judgement, findings: Sequence[StructuredFinding]
) -> None:
    """The count of each answer, then every finding sent with its answer and reason (390 D9)."""
    sent = [(f, judgement.sort.decisions[f.id]) for f in findings if f.id in judgement.sort.decisions]
    counts = Counter(decision.answer for _, decision in sent)
    counted = ", ".join(f"{counts[answer]} {answer.value.lower()}" for answer in SortAnswer)
    cost = judgement.cost.cost_text()
    lines = [f"Judge ({judgement.alias}): {len(sent)} sorted: {counted}; cost {cost}"]
    for answer in _PRINT_ORDER:
        for finding, decision in sent:
            if decision.answer is not answer:
                continue
            where = f" {finding.location}" if finding.location else ""
            lines.append(f"  {finding.id} {answer.value}{where} — {finding.summary}")
            if decision.reason:
                lines.append(f"    {decision.reason}")
    for line in lines:
        console.print(escape(line), soft_wrap=True)


def _write_record(judged: PostableReview, judgement: Judgement, review_file: Path) -> Path:
    """Write the judge record beside *review_file*, archiving an earlier one first (D7)."""
    path = judge_record_path(review_file)
    try:
        record = JudgeRecord.of(
            judgement,
            review_file=review_file.name,
            review_sha256=hashlib.sha256(review_file.read_bytes()).hexdigest(),
            reviewed_sha=judged.reviewed_sha,
            verdict=judged.verdict,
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


def new_review_retry(
    saved: Path | None,
    *,
    url: str,
    judge_model: str | None,
    post: bool,
    inline: bool,
    dry_run: bool,
) -> str:
    """How to retry after a judge failed on a new review saved at *saved*, if it was.

    The command repeats the options as they were given, so a retry never posts what was not to
    be posted.
    """
    if saved is None:
        return "The review was not saved, so a retry is a new review."
    if saved.suffix != _JSON_SUFFIX:
        return (
            f"The review is saved at {saved}. --from reads only a --json review, "
            "so a retry is a new review."
        )
    flags = ["--from", shlex.quote(str(saved)), "--judge"]
    if judge_model is not None:
        flags += ["--judge-model", shlex.quote(judge_model)]
    if post:
        flags.insert(0, "--post")
    if inline:
        flags.append("--inline")
    if dry_run:
        flags.append("--dry-run")
    command = " ".join(["sq review pr", shlex.quote(url), *flags])
    return f"The review is saved at {saved}. Retry without a second review: {command}"


def saved_review_retry(from_file: Path) -> str:
    """How to retry after a judge failed on ``--from``: the same command, ``--drop`` and all."""
    return f"{from_file} is unchanged: run the same command again."
