"""The ``--post`` step of ``sq review pr``: one summary comment on the pull request (slice 384)."""

from __future__ import annotations

import logging

import typer
from rich.console import Console
from rich.markup import escape

from squadron.cli.commands.pr import render_code_host_error
from squadron.codehost.errors import CodeHostError
from squadron.codehost.models import PullRequestRecord, RepositoryLocator
from squadron.codehost.protocol import CodeHost
from squadron.codehost.targets import PullRequestTarget, TargetForm
from squadron.review.postable_review import PostableReview
from squadron.review.pr_comment import compose_summary, marker_for

_logger = logging.getLogger(__name__)

#: Placeholder for ``RepositoryLocator.remote_name`` when reconstructing one
#: to re-resolve a PR already identified by number. ``resolve_pull_request``
#: only reads ``remote_name`` to look up a branch's PR when ``target.number``
#: is absent (see ``_branch_for``/``_number_for_branch`` in ``github_cli.py``);
#: since ``_resolve_live_head`` always supplies ``target.number``, that path
#: never runs and this value is never consulted. Named rather than an inline
#: literal so a reader does not mistake it for a real remote.
_UNUSED_REMOTE_NAME = "unused"


def _resolve_live_head(host: CodeHost, record: PullRequestRecord, *, cwd: str) -> str:
    """Re-resolve the pull request at post time, returning its current head sha (D7).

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
    resolved = host.resolve_pull_request(locator, target, cwd=cwd)
    return resolved.record.head_sha


def post_review(
    host: CodeHost,
    record: PullRequestRecord,
    review: PostableReview,
    *,
    dry_run: bool,
    cwd: str,
) -> None:
    """Identity, discovery, decide, write or print — the whole of D5's table.

    Reads before the write: identity, discovery, and the post-time head read.
    Any ``CodeHostError`` from any of the four host calls this makes refuses
    the post with no write (D8).
    """
    console = Console(stderr=True)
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

    try:
        live_head_sha = _resolve_live_head(host, record, cwd=cwd)
    except CodeHostError as exc:
        render_code_host_error(exc)
        raise typer.Exit(code=1) from exc

    body = compose_summary(review, record, live_head_sha=live_head_sha)

    if dry_run:
        action = "would update" if mine else "would create"
        target_url = mine[0].url if mine else None
        console.print(
            f"[dim]{escape(str(action))}{f' {escape(str(target_url))}' if target_url else ''}[/dim]"
        )
        print(body)
        return

    try:
        if mine:
            comment = host.update_comment(record, mine[0].id, body)
        else:
            comment = host.post_comment(record, body)
    except CodeHostError as exc:
        render_code_host_error(exc)
        raise typer.Exit(code=1) from exc

    console.print(f"[green]{escape(str(comment.url))}[/green]")
