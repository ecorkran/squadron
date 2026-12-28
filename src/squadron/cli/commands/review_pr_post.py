"""The ``--post`` step of ``sq review pr``: one summary comment on the pull request (slice 384)."""

from __future__ import annotations

import logging

import typer
from rich.console import Console
from rich.markup import escape

from squadron.cli.commands.pr import render_code_host_error
from squadron.cli.commands.review_pr_inline import (
    build_inline_plan,
    counts_text,
    print_dry_run,
    report_other_logins,
    review_body,
    thread_drafts,
)
from squadron.codehost.errors import CodeHostError
from squadron.codehost.models import (
    FetchedRange,
    HostComment,
    PullRequestRecord,
    RepositoryLocator,
    ResolvedPullRequest,
)
from squadron.codehost.protocol import CodeHost
from squadron.codehost.targets import PullRequestTarget, TargetForm
from squadron.review.postable_review import PostableReview
from squadron.review.pr_comment import compose_summary, marker_for

_logger = logging.getLogger(__name__)

#: Placeholder for ``RepositoryLocator.remote_name`` when reconstructing one
#: to re-resolve a PR already identified by number. ``resolve_pull_request``
#: only reads ``remote_name`` to look up a branch's PR when ``target.number``
#: is absent (see ``_branch_for``/``_number_for_branch`` in ``github_cli.py``);
#: since ``_resolve_live`` always supplies ``target.number``, that path
#: never runs and this value is never consulted. Named rather than an inline
#: literal so a reader does not mistake it for a real remote.
_UNUSED_REMOTE_NAME = "unused"


def _resolve_live(host: CodeHost, record: PullRequestRecord, *, cwd: str) -> ResolvedPullRequest:
    """The pull request as it is at post time, for its current head sha (D7) and its author.

    Not the record captured at resolution — that is the reviewed sha, and
    comparing it to itself means the staleness line could never fire (F001).
    """
    locator = RepositoryLocator(
        host=record.host,
        owner=record.owner,
        repository=record.repository,
        remote_name=_UNUSED_REMOTE_NAME,
    )
    target = PullRequestTarget(form=TargetForm.NUMBER, number=record.number)
    return host.resolve_pull_request(locator, target, cwd=cwd)


def _read_operator_summaries(
    host: CodeHost, record: PullRequestRecord, console: Console
) -> tuple[str, list[HostComment]]:
    """Identity and discovery: the operator's login and their own summary comments, oldest first.

    Reports every marked comment that will be left untouched.
    """
    try:
        # Resolved first and separately from discovery (D1): the identity
        # refusal is a clean early exit rather than a failure discovered
        # mid-discovery. OperatorUnidentifiedError's fix_hint already carries
        # the `gh auth login --hostname` remedy (D5's row exists to require
        # this reads distinctly, not to add a second code path).
        operator = host.identify_operator(record.host)
    except CodeHostError as exc:
        render_code_host_error(exc)
        raise typer.Exit(code=1) from exc

    try:
        marked = host.find_marked_comments(record, marker=marker_for(record))
    except CodeHostError as exc:
        render_code_host_error(exc)
        raise typer.Exit(code=1) from exc

    # Oldest first (the adapter's ordering): mine[0], if present, is the
    # earliest and therefore the one updated; any further entries are the
    # operator's own duplicates, reported exactly like another author's.
    mine = [comment for comment in marked if comment.author_login == operator.login]
    theirs = [comment for comment in marked if comment.author_login != operator.login]
    for comment in theirs + mine[1:]:
        # author_login is "" when the host reports no user object — a comment
        # from a since-deleted account. Named explicitly so the report line
        # never reads as a blank, mid-sentence gap.
        author = comment.author_login or "an unknown author"
        _logger.info("marked comment by %s left untouched: %s", author, comment.url)
        console.print(
            f"[dim]Marked comment by {escape(str(author))}, "
            f"left untouched: {escape(str(comment.url))}[/dim]"
        )
    return operator.login, mine


def _write_summary(
    host: CodeHost, record: PullRequestRecord, mine: list[HostComment], body: str
) -> HostComment:
    """Create the summary, or update the operator's earliest one in place."""
    try:
        if mine:
            return host.update_comment(record, mine[0].id, body)
        return host.post_comment(record, body)
    except CodeHostError as exc:
        render_code_host_error(exc)
        raise typer.Exit(code=1) from exc


def _would_line(mine: list[HostComment]) -> str:
    action = "would update" if mine else "would create"
    target_url = mine[0].url if mine else None
    return f"[dim]{escape(str(action))}{f' {escape(str(target_url))}' if target_url else ''}[/dim]"


def _post_inline(
    host: CodeHost,
    record: PullRequestRecord,
    review: PostableReview,
    fetched: FetchedRange,
    *,
    operator_login: str,
    mine: list[HostComment],
    live_head_sha: str,
    own_pull_request: bool,
    dry_run: bool,
    cwd: str,
    console: Console,
) -> None:
    """D1: the summary first, then one review holding the threads (D9's failure table).

    With threads to post, the summary gets its reviewed marker only after they are up
    (#425). A failure in between leaves the head unmarked, so it is reviewed again.
    """
    inline = build_inline_plan(
        host,
        record,
        review,
        fetched,
        operator_login=operator_login,
        live_head_sha=live_head_sha,
        own_pull_request=own_pull_request,
        cwd=cwd,
    )
    report_other_logins(inline.other_login_threads, console)
    if dry_run:
        console.print(_would_line(mine))
        console.print(escape(counts_text(inline.plan, would=True)))
        print_dry_run(inline)
        return

    first_body = inline.unmarked_body if inline.plan.planned else inline.summary_body
    summary = _write_summary(host, record, mine, first_body)
    console.print(f"[green]{escape(str(summary.url))}[/green]")
    if inline.plan.planned:
        try:
            posted = host.post_review_threads(
                record,
                commit_sha=fetched.head_sha,
                body=review_body(fetched.head_sha, summary.url),
                threads=thread_drafts(inline.plan),
            )
        except CodeHostError as exc:
            render_code_host_error(exc)
            raise typer.Exit(code=1) from exc
        console.print(f"[green]{escape(str(posted.url))}[/green]")
        _write_summary(host, record, [summary], inline.summary_body)
    console.print(escape(counts_text(inline.plan, would=False)))


def post_review(
    host: CodeHost,
    record: PullRequestRecord,
    review: PostableReview,
    *,
    dry_run: bool,
    cwd: str,
    inline: bool,
    fetched: FetchedRange,
) -> None:
    """Identity, discovery, decide, write or print — the whole of D5's table.

    Reads before the write: identity, discovery, and the post-time head read (and, with
    ``inline``, the thread listing and the changed lines). Any ``CodeHostError`` from a
    read refuses the post with no write (D8). Without ``inline`` the calls and output are
    exactly 384's.
    """
    console = Console(stderr=True)
    operator_login, mine = _read_operator_summaries(host, record, console)

    try:
        live = _resolve_live(host, record, cwd=cwd)
    except CodeHostError as exc:
        render_code_host_error(exc)
        raise typer.Exit(code=1) from exc

    live_head_sha = live.record.head_sha
    own_pull_request = live.author_login == operator_login
    if inline:
        _post_inline(
            host,
            record,
            review,
            fetched,
            operator_login=operator_login,
            mine=mine,
            live_head_sha=live_head_sha,
            own_pull_request=own_pull_request,
            dry_run=dry_run,
            cwd=cwd,
            console=console,
        )
        return

    body = compose_summary(
        review, record, live_head_sha=live_head_sha, own_pull_request=own_pull_request
    )
    if dry_run:
        console.print(_would_line(mine))
        print(body)
        return

    comment = _write_summary(host, record, mine, body)
    console.print(f"[green]{escape(str(comment.url))}[/green]")
