"""The inline half of ``sq review pr --post --inline`` (slice 387).

Reads the operator's existing threads and the PR's added lines, plans the threads, and
renders the summary body (visible text, hidden unthreaded list, reviewed marker). The
writes stay in ``review_pr_post``: this module's functions only read and format.
"""

from __future__ import annotations

import logging
from collections import Counter
from dataclasses import dataclass

import typer
from rich.console import Console
from rich.markup import escape

from squadron.cli.commands.pr import render_code_host_error
from squadron.codehost.errors import CodeHostError
from squadron.codehost.models import FetchedRange, PullRequestRecord, ThreadDraft
from squadron.codehost.protocol import CodeHost
from squadron.review.postable_review import PostableReview
from squadron.review.pr_comment import HOST_COMMENT_MAX_CHARS, UNKNOWN_MODEL, compose_summary
from squadron.review.pr_markers import reviewed_marker, thread_marker_query
from squadron.review.pr_thread_placement import SummaryOnlyReason
from squadron.review.pr_threads import ThreadPlan, plan_threads
from squadron.review.pr_unthreaded import UnthreadedBudgetError, unthreaded_block
from squadron.review.rounds.changed_lines import compute_changed_lines

_logger = logging.getLogger(__name__)

#: Joins the summary's three parts: visible text, hidden list, reviewed marker.
_PART_JOIN = "\n"


@dataclass(frozen=True)
class InlinePlan:
    """Everything an inline post will write, computed from reads alone."""

    plan: ThreadPlan
    #: The summary as written before the threads exist: no reviewed marker.
    unmarked_body: str
    #: The summary as it ends up, reviewed marker last.
    summary_body: str
    other_login_threads: int


def _fail(message: str) -> typer.Exit:
    """Log ``message`` at WARNING, print it, and return the exit to raise (D9)."""
    _logger.warning(message)
    Console(stderr=True).print(f"[red]{escape(message)}[/red]")
    return typer.Exit(code=1)


def _summary_body(
    review: PostableReview,
    record: PullRequestRecord,
    fetched: FetchedRange,
    plan: ThreadPlan,
    live_head_sha: str,
    own_pull_request: bool,
) -> tuple[str, str]:
    """D12/D15: visible text, the hidden unthreaded list when there is one, reviewed marker last.

    Returns the body without the marker and with it; the size limit is checked with it.
    """
    visible = compose_summary(
        review, record, live_head_sha=live_head_sha, own_pull_request=own_pull_request
    )
    marker = reviewed_marker(record.key, fetched.head_sha, review.verdict)
    budget = HOST_COMMENT_MAX_CHARS - len(visible) - len(marker) - 2 * len(_PART_JOIN)
    try:
        block = unthreaded_block(record.key, fetched.head_sha, plan, budget, review.sort)
    except UnthreadedBudgetError as exc:
        raise _fail(f"cannot post the summary: {exc}") from exc
    unmarked = _PART_JOIN.join([visible, *([block] if block else [])])
    body = _PART_JOIN.join([unmarked, marker])
    if len(body) > HOST_COMMENT_MAX_CHARS:  # the block's budget check does not run without one
        raise _fail(
            f"cannot post the summary: it is {len(body)} characters and the host takes "
            f"{HOST_COMMENT_MAX_CHARS}"
        )
    return unmarked, body


def build_inline_plan(
    host: CodeHost,
    record: PullRequestRecord,
    review: PostableReview,
    fetched: FetchedRange,
    *,
    operator_login: str,
    live_head_sha: str,
    own_pull_request: bool,
    cwd: str,
) -> InlinePlan:
    """The reads after 384's three, then the plan and the summary body (D9 rows 1-2).

    Any failure here exits 1 with nothing written.
    """
    try:
        marked = host.list_marked_threads(record, marker=thread_marker_query(record.key))
    except CodeHostError as exc:
        render_code_host_error(exc)
        raise typer.Exit(code=1) from exc
    added = compute_changed_lines(fetched.diff_range, cwd, added_only=True)
    if added is None:
        raise _fail(f"could not read the changed lines of {fetched.diff_range}")
    mine = [thread for thread in marked if thread.author_login == operator_login]
    plan = plan_threads(
        review.findings,
        added,
        mine,
        record.key,
        fetched.head_sha,
        review.model or UNKNOWN_MODEL,
        review.sort,
    )
    unmarked, body = _summary_body(review, record, fetched, plan, live_head_sha, own_pull_request)
    return InlinePlan(plan, unmarked, body, len(marked) - len(mine))


def thread_drafts(plan: ThreadPlan) -> list[ThreadDraft]:
    return [ThreadDraft(t.path, t.line, t.body) for t in plan.planned]


def review_body(sha: str, summary_url: str) -> str:
    """The review's own body: one line naming the reviewed sha and linking the summary (D1)."""
    return f"Squadron review of `{sha[:7]}`: findings as threads. Summary: {summary_url}"


def counts_text(plan: ThreadPlan, *, would: bool) -> str:
    """The ``Threads:`` line, with the summary-only reasons below it when there are any."""
    posted = f"{len(plan.planned)} {'would be posted' if would else 'posted'}"
    line = (
        f"Threads: {posted}, {len(plan.already_posted)} already on the pull request, "
        f"{len(plan.summary_only)} in the summary only"
    )
    reasons = Counter(entry.reason for entry in plan.summary_only)
    named = [f"{reasons[reason]} {reason.value}" for reason in SummaryOnlyReason if reasons[reason]]
    return f"{line}\n  ({', '.join(named)})" if named else line


def report_other_logins(count: int, console: Console) -> None:
    if count:
        console.print(
            f"[dim]{count} squadron thread(s) by other logins on this pull request, ignored[/dim]"
        )


def print_dry_run(inline: InlinePlan) -> None:
    """D11's stdout: the summary body, then one block per planned thread."""
    print(inline.summary_body)
    for thread in inline.plan.planned:
        print(f"--- thread: {thread.path}:{thread.line} ---")
        print(thread.body)
