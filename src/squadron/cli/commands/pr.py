"""``sq pr`` — pull-request commands over the code-host adapter.

This slice ships ``show``: resolve a target, fetch its endpoints, and report
the range. Read-only against the host and against the working tree. 385 adds
``create`` here.
"""

from __future__ import annotations

import asyncio
import json
import logging
import sys
from collections.abc import Generator
from contextlib import contextmanager

import typer
from rich.console import Console
from rich.markup import escape
from rich.panel import Panel
from rich.table import Table

from squadron.cli.commands.cwd_resolution import resolve_repo_cwd
from squadron.codehost.errors import RENDERED_BY_CALLER, CodeHostError, TargetUnresolvableError
from squadron.codehost.git_refs import GIT_QUERY_TIMEOUT_SECONDS
from squadron.codehost.github_cli import build_github_host
from squadron.codehost.models import FetchedRange, RepositoryLocator, ResolvedPullRequest
from squadron.codehost.protocol import CodeHost
from squadron.codehost.remotes import list_remotes, select_remote
from squadron.codehost.targets import PullRequestTarget, parse_target
from squadron.core.process_runner import ProcessRunner, SubprocessRunner
from squadron.integrations.context_forge import ContextForgeClient
from squadron.pr.assembly import PrFacts, assemble_facts
from squadron.pr.base import protected_branches, select_base
from squadron.pr.body import BodyIncompleteError, check_body_complete, compose_body
from squadron.pr.composer import CompositionError, compose_one_shot
from squadron.pr.inputs import (
    EmptyCommitRangeError,
    find_latest_in_range_review,
    gather_commits_and_slice,
)
from squadron.pr.preconditions import plan_head_push, push_head, refuse_protected_head
from squadron.pr.title import resolve_title
from squadron.providers.base import ProfileName
from squadron.review.git_utils import GitRangeUnavailableError

pr_app = typer.Typer(
    name="pr",
    help="Inspect and review pull requests.",
    no_args_is_help=True,
)


def resolve_locator(
    target: str | None, repo_cwd: str, runner: ProcessRunner | None = None
) -> tuple[CodeHost, RepositoryLocator, PullRequestTarget]:
    """Build the host and resolve *target* to the repository it names.

    Returns the parsed target too, so a caller that goes on to resolve a
    pull request does not parse it a second time.

    The first three steps ``resolve_and_fetch_pull_request`` performs before
    it resolves an *existing* pull request. ``create`` (385) needs only
    these — host, remotes, locator — not an existing PR's refs, so this is
    extracted as the shared prefix rather than duplicated (D6).

    *runner* makes the host's process calls; without one it is a ``SubprocessRunner``.

    Raises ``CodeHostError`` on any adapter failure.
    """
    host = build_github_host(runner or SubprocessRunner())
    parsed = parse_target(target)
    # Git work goes through the host's own runner, not a second one: the
    # factory is the single seam, so substituting the host has to redirect
    # every process call a caller makes, not only the gh ones.
    remotes = list_remotes(host.runner, repo_cwd)
    locator = select_remote(parsed, remotes, host.serves_host)
    return host, locator, parsed


def resolve_pull_request_target(
    target: str | None, repo_cwd: str, runner: ProcessRunner | None = None
) -> tuple[CodeHost, RepositoryLocator, ResolvedPullRequest]:
    """Resolve *target* to a pull request, without fetching its commits.

    The first half of ``resolve_and_fetch_pull_request``: parse the target, pick the
    serving remote, resolve the pull request. *runner* is the one the host works with.

    Raises ``CodeHostError`` on any adapter failure.
    """
    host, locator, parsed = resolve_locator(target, repo_cwd, runner)
    return host, locator, host.resolve_pull_request(locator, parsed, cwd=repo_cwd)


def fetch_pull_request(
    host: CodeHost, locator: RepositoryLocator, resolved: ResolvedPullRequest, repo_cwd: str
) -> FetchedRange:
    """Fetch the base and head of *resolved*, the second half of the same sequence.

    Also prints each ``RefAdjustment`` once, on stderr. It lives here, not in the
    callers, so every command sharing this fetch prints it exactly once and none
    can forget.

    Raises ``CodeHostError`` on any adapter failure.
    """
    fetched = host.fetch_pull_request_refs(resolved, remote_name=locator.remote_name, cwd=repo_cwd)
    _print_adjustments(fetched)
    return fetched


def resolve_and_fetch_pull_request(
    target: str | None, repo_cwd: str
) -> tuple[CodeHost, ResolvedPullRequest, FetchedRange]:
    """Resolve *target* to a pull request and fetch its base/head endpoints.

    The exact sequence ``sq pr show`` established. ``sq review pr`` makes the same two
    calls itself, so the commands stay identical up to the point their behavior diverges.

    Raises ``CodeHostError`` on any adapter failure; callers render it the
    same way ``pr show`` does.
    """
    host, locator, resolved = resolve_pull_request_target(target, repo_cwd)
    return host, resolved, fetch_pull_request(host, locator, resolved, repo_cwd)


def _print_adjustments(fetched: FetchedRange) -> None:
    """Say, once each, where the range reviewed differs from what the host first reported."""
    errors = Console(stderr=True)
    for adjustment in fetched.adjustments:
        errors.print(f"[dim]{escape(adjustment.describe())}[/dim]")


def render_code_host_error(exc: CodeHostError) -> None:
    """Print a CodeHostError the way every code-host command reports one.

    Errors go to stderr so a command piped into a parser (e.g. ``--json``)
    stays parseable when the command fails. Shared so ``sq review pr``
    reports adapter failures identically to ``sq pr show`` (Task G.7).
    """
    errors = Console(stderr=True)
    errors.print(f"[red]{escape(str(exc))}[/red]")
    if exc.fix_hint:
        errors.print(f"[dim]{escape(str(exc.fix_hint))}[/dim]")


_CODE_HOST_LOGGER = "squadron.codehost"

#: From this verbosity up, records the command also renders are kept in the log.
_TAGGED_RECORDS_VERBOSITY = 2

_VERBOSITY_LEVELS = {0: logging.WARNING, 1: logging.INFO}


class _CodeHostLogHandler(logging.StreamHandler):  # type: ignore[type-arg]
    """The stderr handler ``code_host_logging`` installs; a type so nesting can find it."""


class _RenderedRecordFilter(logging.Filter):
    """Drops records the command renders itself, below ``-vv``."""

    def __init__(self, verbosity: int) -> None:
        super().__init__()
        self._verbosity = verbosity

    def filter(self, record: logging.LogRecord) -> bool:
        if self._verbosity >= _TAGGED_RECORDS_VERBOSITY:
            return True
        return not getattr(record, RENDERED_BY_CALLER, False)


@contextmanager
def code_host_logging(verbosity: int) -> Generator[None]:
    """Print ``squadron.codehost`` diagnostics once, and leave nothing behind.

    The adapter logs every failure at WARNING before raising, and the command then
    renders the same fact, so without this a failure prints twice (#186). The
    handler drops only records tagged ``RENDERED_BY_CALLER``; every other codehost
    diagnostic still reaches stderr. ``propagate`` is untouched, so root handlers
    (and ``caplog``) still see every record. The logger is process-global, so the
    handler is removed and the level restored on exit, including a raised
    ``typer.Exit``. A nested entry is a no-op.
    """
    logger = logging.getLogger(_CODE_HOST_LOGGER)
    if any(isinstance(handler, _CodeHostLogHandler) for handler in logger.handlers):
        yield
        return
    previous_level = logger.level
    handler = _CodeHostLogHandler(sys.stderr)
    handler.setFormatter(logging.Formatter("%(levelname)s %(name)s: %(message)s"))
    handler.addFilter(_RenderedRecordFilter(verbosity))
    logger.addHandler(handler)
    logger.setLevel(_VERBOSITY_LEVELS.get(verbosity, logging.DEBUG))
    try:
        yield
    finally:
        logger.removeHandler(handler)
        logger.setLevel(previous_level)


@pr_app.command("show")
def show(
    ctx: typer.Context,
    target: str | None = typer.Argument(
        None,
        help=(
            "Pull request to show: a number, owner/repo#number, repo#number, "
            "a pull-request URL, or a branch. Omit to use the current branch."
        ),
    ),
    cwd: str | None = typer.Option(None, "--cwd", help="Repository to resolve against."),
    json_output: bool = typer.Option(False, "--json", help="Emit machine-readable JSON."),
) -> None:
    """Resolve a pull request, fetch its endpoints, and report the range."""
    repo_cwd = resolve_repo_cwd(cwd)
    # No -v here: render each failure once, and keep untagged diagnostics visible (#186).
    ctx.with_resource(code_host_logging(0))

    try:
        _host, resolved, fetched = resolve_and_fetch_pull_request(target, repo_cwd)
    except CodeHostError as exc:
        # Every adapter failure has already been logged once at WARNING or
        # above by the layer that raised it; this is the operator-facing half.
        render_code_host_error(exc)
        raise typer.Exit(code=1) from exc

    if json_output:
        _render_json(resolved, fetched)
        return
    _render_terminal(resolved, fetched)


def _current_branch(host: CodeHost, *, cwd: str) -> str:
    """The branch HEAD is on, read through the host's own runner.

    Matches ``GitHubCli._branch_for``'s pattern for the current-branch
    target form: reading through ``host.runner`` rather than a second
    process-execution path keeps this call inside the same seam every other
    call on this path uses, so a test can fake every process call through
    one factory (D6, D8).
    """
    result = host.runner.run(
        ["git", "rev-parse", "--abbrev-ref", "HEAD"], cwd=cwd, timeout=GIT_QUERY_TIMEOUT_SECONDS
    )
    branch = result.stdout.strip()
    if result.returncode != 0 or not branch or branch == "HEAD":
        raise TargetUnresolvableError(
            "HEAD is detached, so there is no branch to open a pull request from",
            fix_hint="Check out a branch first.",
        )
    return branch


def _local_head_sha(host: CodeHost, *, cwd: str) -> str:
    """The local HEAD commit, or a refusal when git cannot name one.

    Checked here so an unreadable HEAD is its own failure, not a confusing
    "local is at ''" from the pushed-branch precondition.
    """
    result = host.runner.run(["git", "rev-parse", "HEAD"], cwd=cwd, timeout=GIT_QUERY_TIMEOUT_SECONDS)
    sha = result.stdout.strip()
    if result.returncode != 0 or not sha:
        raise TargetUnresolvableError(
            f"Could not read the local HEAD commit: {result.stderr.strip()}",
            fix_hint="Check that the branch has at least one commit.",
        )
    return sha


def _gather_facts(locator: RepositoryLocator, *, base: str, head: str, cwd: str) -> PrFacts:
    """Gather and assemble the body's facts, rendering a range refusal as exit 1.

    The host confirmed the base exists there, not in this clone — and
    ``--base`` is taken verbatim — so the local range is its own refusal.
    """
    errors = Console(stderr=True)
    try:
        inputs = gather_commits_and_slice(ContextForgeClient(), base=base, head=head, cwd=cwd)
        review = find_latest_in_range_review(
            base=base,
            head=head,
            cwd=cwd,
            host=locator.host,
            owner=locator.owner,
            repository=locator.repository,
        )
    except GitRangeUnavailableError as exc:
        errors.print(f"[red]{escape(str(exc))}[/red]")
        errors.print(f"[dim]Fetch {base} into this clone, or pass --base.[/dim]")
        raise typer.Exit(code=1) from exc
    except EmptyCommitRangeError as exc:
        errors.print(f"[red]{escape(str(exc))}[/red]")
        raise typer.Exit(code=1) from exc
    return assemble_facts(inputs, review)


async def _compose_title_and_body(
    facts: PrFacts, *, title_flag: str | None, model: str | None, profile: str
) -> tuple[str, str]:
    """Resolve the title and compose the body through one shared composer.

    Both calls use the same profile-bound composer, and both are resolved
    before dry-run and the real create path diverge, so the two paths share
    one title and one body rather than composing twice (D8).
    """

    async def composer(prompt: str) -> str:
        return await compose_one_shot(prompt, model=model, profile=profile)

    resolved_title = await resolve_title(
        title_flag=title_flag,
        design_text=facts.slice_design_text,
        commits=facts.commits,
        compose=composer,
    )
    body = await compose_body(facts, compose=composer)
    return resolved_title, body


@pr_app.command("create")
def create(
    ctx: typer.Context,
    base: str | None = typer.Option(None, "--base", help="Base branch."),
    dry_run: bool = typer.Option(False, "--dry-run", help="Print title and body without creating."),
    model: str | None = typer.Option(None, "--model", help="Model for the one-shot composer."),
    profile: str = typer.Option(
        ProfileName.SDK, "--profile", help="Provider profile for the one-shot composer."
    ),
    cwd: str | None = typer.Option(None, "--cwd", help="Repository to resolve against."),
    title: str | None = typer.Option(None, "--title", help="PR title, overriding the slice's name."),
) -> None:
    """Open a pull request with a description assembled from the branch's own artifacts.

    Every refusal decidable without a model call happens before the model
    call (D8): identity, then the head-branch precondition, then base
    selection, all before input gathering, assembly, and composition.

    A head branch the host lacks, or holds an ancestor of, is pushed here
    (never forced, never a protected branch, never on ``--dry-run``).
    """
    repo_cwd = resolve_repo_cwd(cwd)
    ctx.with_resource(code_host_logging(0))  # as ``show``: no -v, render each failure once
    errors = Console(stderr=True)

    try:
        host, locator, _parsed = resolve_locator(None, repo_cwd)
        head = _current_branch(host, cwd=repo_cwd)
        host.identify_operator(locator.host)

        local_sha = _local_head_sha(host, cwd=repo_cwd)
        push = plan_head_push(host, locator, head=head, local_sha=local_sha, cwd=repo_cwd)

        selection = select_base(host, locator, base_flag=base)
        if push is not None:
            refuse_protected_head(push, protected_branches(host, locator, selection))
            destination = (
                f"{push.head} to {push.remote_name} "
                f"({locator.host}/{locator.owner}/{locator.repository})"
            )
            if dry_run:
                errors.print(f"[dim]dry run: a real run would push {escape(destination)}[/dim]")
            else:
                push_head(host, push, cwd=repo_cwd)
                errors.print(f"[dim]pushed {escape(destination)}[/dim]")
    except CodeHostError as exc:
        render_code_host_error(exc)
        raise typer.Exit(code=1) from exc

    errors.print(f"[dim]base: {selection.base} (source: {selection.source})[/dim]")

    facts = _gather_facts(locator, base=selection.base, head=head, cwd=repo_cwd)

    try:
        resolved_title, body = asyncio.run(
            _compose_title_and_body(facts, title_flag=title, model=model, profile=profile)
        )
        check_body_complete(body, facts)
    except (CompositionError, BodyIncompleteError) as exc:
        errors.print(f"[red]{escape(str(exc))}[/red]")
        raise typer.Exit(code=1) from exc

    if dry_run:
        print(resolved_title)
        print(body)
        return

    try:
        record = host.open_pull_request(
            locator, base=selection.base, head=head, title=resolved_title, body=body
        )
    except CodeHostError as exc:
        render_code_host_error(exc)
        raise typer.Exit(code=1) from exc

    console = Console()
    console.print(f"[green]{escape(str(record.url))}[/green]")


def _render_json(resolved: ResolvedPullRequest, fetched: FetchedRange) -> None:
    """One object with ``record``, ``resolved``, and ``fetched``.

    Shaped for 386's parity test, following ``doctor.py``'s JSON convention.
    """
    record = resolved.record
    output = {
        "record": {
            "host": record.host,
            "owner": record.owner,
            "repository": record.repository,
            "number": record.number,
            "key": record.key,
            "base_ref": record.base_ref,
            "head_ref": record.head_ref,
            "head_sha": record.head_sha,
            "url": record.url,
        },
        "resolved": {
            "title": resolved.title,
            "body": resolved.body,
            "state": str(resolved.state),
            "author_login": resolved.author_login,
            "base_sha": resolved.base_sha,
            "is_cross_repository": resolved.is_cross_repository,
            "head_repository": resolved.head_repository,
            "linked_issue_numbers": list(resolved.linked_issue_numbers),
        },
        "fetched": {
            "base_ref": fetched.base_ref,
            "head_ref": fetched.head_ref,
            "base_sha": fetched.base_sha,
            "head_sha": fetched.head_sha,
            "merge_base": fetched.merge_base,
            "diff_range": fetched.diff_range,
            "changed_paths": list(fetched.changed_paths),
        },
    }
    print(json.dumps(output, indent=2))


def _render_terminal(resolved: ResolvedPullRequest, fetched: FetchedRange) -> None:
    """The record, then what was fetched and the range it describes."""
    console = Console()
    record = resolved.record

    header = Table.grid(padding=(0, 2))
    header.add_column(style="dim")
    header.add_column()
    header.add_row("repository", f"{record.host}/{record.owner}/{record.repository}")
    header.add_row("number", f"#{record.number}")
    header.add_row("state", str(resolved.state))
    header.add_row("title", escape(resolved.title))
    header.add_row("author", escape(resolved.author_login))
    header.add_row("url", record.url)
    header.add_row("base", f"{record.base_ref} @ {resolved.base_sha}")
    header.add_row("head", f"{record.head_ref} @ {record.head_sha}")
    if resolved.is_cross_repository:
        header.add_row("fork", resolved.head_repository)
    console.print(Panel(header, title=record.key, expand=False))

    fetched_table = Table.grid(padding=(0, 2))
    fetched_table.add_column(style="dim")
    fetched_table.add_column()
    fetched_table.add_row("base ref", f"{fetched.base_ref} @ {fetched.base_sha}")
    fetched_table.add_row("head ref", f"{fetched.head_ref} @ {fetched.head_sha}")
    fetched_table.add_row("merge base", fetched.merge_base)
    fetched_table.add_row("diff range", fetched.diff_range)
    console.print(fetched_table)

    console.print()
    if not fetched.changed_paths:
        console.print("  No changed paths.", style="dim")
        return
    console.print(f"  {len(fetched.changed_paths)} changed paths:", style="dim")
    for path in fetched.changed_paths:
        console.print(f"    {escape(str(path))}")
