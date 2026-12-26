"""runs command group — what can I resume, and is it done yet? (slice 199)."""

from __future__ import annotations

import json
import socket
from datetime import UTC, datetime, timedelta
from pathlib import Path

import typer

from squadron.cli.run_views import (
    hidden_reviews_summary,
    render_prune_preview,
    render_review_status,
    render_run_listing,
    render_run_status,
    unavailable_details,
    unavailable_summary,
    unplaced_summary,
)
from squadron.pipeline.background_review import BackgroundReview, BackgroundReviewStore
from squadron.pipeline.run_listing import listing_document
from squadron.pipeline.run_liveness import LivenessAssessment, assess_liveness
from squadron.pipeline.run_outcome import run_outcome
from squadron.pipeline.run_prune import (
    DEFAULT_CATEGORIES,
    DURATION_FORM,
    PruneCategory,
    PruneUsageError,
    apply_prune,
    parse_duration,
    plan_prune,
)
from squadron.pipeline.run_resume import run_definition_loader
from squadron.pipeline.run_wait import WAIT_EXIT_CODES, WaitOutcome, orphaned_message, wait_for_run
from squadron.pipeline.state import RunState, StateManager
from squadron.pipeline.work_records import KindFilter, count_reviews, find_store, list_work
from squadron.review.git_utils import checkout_root

runs_app = typer.Typer(
    name="runs",
    help="List, wait on and prune pipeline runs.",
    no_args_is_help=True,
)


@runs_app.command("list")
def list_runs(
    include_all: bool = typer.Option(
        False, "--all", help="Include completed runs with nothing to resume."
    ),
    pipeline: str | None = typer.Option(None, "--pipeline", help="Only runs of this pipeline."),
    project: Path | None = typer.Option(
        None,
        "--project",
        metavar="DIR",
        exists=True,
        file_okay=False,
        help="Only runs of the git checkout that holds DIR. Another worktree is another checkout.",
    ),
    kind: KindFilter = typer.Option(
        KindFilter.RUN, "--kind", help="List pipeline runs, background reviews, or both."
    ),
    verbose: bool = typer.Option(
        False, "-v", "--verbose", help="Name each unavailable pipeline and why it failed to load."
    ),
    as_json: bool = typer.Option(
        False,
        "--json",
        help="Print the runs as JSON on stdout (run id, pipeline, status, working "
        "directory, checkpoint).",
    ),
) -> None:
    """List running and resumable runs, newest first: where each is, or where it resumes."""
    reviews = BackgroundReviewStore()
    project_root = _project_root(project) if project is not None else None
    listing = list_work(
        StateManager(),
        reviews,
        kind,
        pipeline=pipeline,
        include_all=include_all,
        project_root=project_root,
        unrecorded_directory=Path.cwd(),
    )
    if as_json:
        typer.echo(json.dumps(listing_document(listing), indent=2))
    else:
        render_run_listing(listing.rows, include_all=include_all, kind=kind)
        if kind is KindFilter.RUN and pipeline is None:
            hidden = count_reviews(reviews, include_all=include_all, project_root=project_root)
            if hidden:
                typer.echo(hidden_reviews_summary(hidden), err=True)
    if listing.unplaced_runs or listing.unplaced_reviews:
        typer.echo(unplaced_summary(listing), err=True)
    if listing.unavailable:
        typer.echo(unavailable_summary(listing), err=True)
        if verbose:
            for line in unavailable_details(listing):
                typer.echo(line, err=True)


def _project_root(directory: Path) -> Path:
    """The checkout ``--project`` names; exit 1 when git cannot be run to find it."""
    root = checkout_root(directory)
    if root is None:
        typer.echo(f"Error: git cannot be run in {directory} to find its project.", err=True)
        raise typer.Exit(1)
    return root


# Outcomes where the run left `running` and its state is readable, so its panel prints.
_STATUS_PANEL_OUTCOMES = frozenset(
    {WaitOutcome.COMPLETED, WaitOutcome.FAILED, WaitOutcome.PAUSED, WaitOutcome.UNKNOWN_STATUS}
)


_WAIT_HELP = (
    "Block until a run or a background review leaves 'running', then print its status.\n\nExit codes: "
    + ", ".join(f"{code} {outcome}" for outcome, code in WAIT_EXIT_CODES.items())
)


@runs_app.command("wait", help=_WAIT_HELP)
def wait(
    run_id: str = typer.Argument(..., help="The run or background review to wait on."),
    timeout: float | None = typer.Option(
        None,
        "--timeout",
        min=0.0,
        help=f"Give up after SECONDS (exit {WAIT_EXIT_CODES[WaitOutcome.TIMED_OUT]}). "
        "An orphaned run ends the wait; a stale one (heartbeat overdue, process "
        "not provably gone) keeps waiting, so this is the bound for that case.",
    ),
    as_json: bool = typer.Option(
        False,
        "--json",
        help="Print the outcome as JSON on stdout (status, liveness, checkpoint, failure). "
        "Exit codes are unchanged.",
    ),
    after: str | None = typer.Option(
        None,
        "--after",
        metavar="UPDATED_AT",
        help="The updated_at of a paused or finished state already seen (from --json). "
        "That state is not reported again: use it for the wait that follows a plain "
        "resume run as a shell's background job, so the wait does not return the old "
        "pause. A resume with --background does not need it.",
    ),
) -> None:
    state_manager = StateManager()
    store = find_store(run_id, state_manager, BackgroundReviewStore())
    result = wait_for_run(store, run_id, timeout=timeout, after=_seen_at(after))
    outcome = result.outcome
    if as_json:
        document = run_outcome(
            run_id,
            outcome,
            result.state,
            runs_dir=state_manager.runs_dir,
            liveness=result.liveness,
            unrecorded_directory=Path.cwd(),
        )
        typer.echo(json.dumps(document, indent=2))
    elif outcome in _STATUS_PANEL_OUTCOMES and result.state is not None:
        if isinstance(result.state, BackgroundReview):
            render_review_status(result.state)
        else:
            render_run_status(result.state)
    code = WAIT_EXIT_CODES[outcome]
    if outcome is WaitOutcome.ORPHANED:
        typer.echo(orphaned_message(run_id, result.state, store.kind), err=True)
    elif code != 0:
        typer.echo(f"sq runs wait: {store.kind} {run_id} {outcome}", err=True)
    raise typer.Exit(code)


def _seen_at(value: str | None) -> datetime | None:
    """``--after`` as a timezone-aware time; a value that is not one is a usage error."""
    if value is None:
        return None
    try:
        seen = datetime.fromisoformat(value)
    except ValueError:
        raise typer.BadParameter(f"not an ISO 8601 time: {value}", param_hint="--after") from None
    if seen.tzinfo is None:
        raise typer.BadParameter(f"no UTC offset in: {value}", param_hint="--after")
    return seen


def _older_than(value: str | None) -> timedelta | None:
    if value is None:
        return None
    try:
        return parse_duration(value)
    except ValueError as exc:
        raise typer.BadParameter(str(exc)) from None


_PRUNE_DEFAULT_HELP = ", ".join(sorted(DEFAULT_CATEGORIES))


@runs_app.command("prune")
def prune(
    run_ids: list[str] | None = typer.Argument(
        None, help="Prune exactly these runs (any category except a live run)."
    ),
    statuses: list[PruneCategory] | None = typer.Option(
        None,
        "--status",
        help=f"Category to prune; repeatable. Replaces the default set ({_PRUNE_DEFAULT_HELP}).",
    ),
    pipeline: str | None = typer.Option(None, "--pipeline", help="Only runs of this pipeline."),
    older_than: str | None = typer.Option(
        None, "--older-than", help=f"Only runs last updated longer ago than {DURATION_FORM}."
    ),
    yes: bool = typer.Option(False, "--yes", help="Delete. Without it, only preview."),
) -> None:
    """Remove dead run-state files and their reports. Previews unless --yes."""
    age = _older_than(older_than)
    state_manager = StateManager()
    now = datetime.now(UTC)
    hostname = socket.gethostname()

    def assess(state: RunState) -> LivenessAssessment | None:
        return assess_liveness(state, now=now, hostname=hostname)

    try:
        plan = plan_prune(
            state_manager.scan_runs(),
            runs_dir=state_manager.runs_dir,
            statuses=None if not statuses else frozenset(statuses),
            run_ids=run_ids or [],
            pipeline=pipeline,
            older_than=age,
            now=now,
            load_definition=run_definition_loader(Path.cwd()),
            assess=assess,
        )
    except PruneUsageError as exc:
        typer.echo(f"Error: {exc}", err=True)
        raise typer.Exit(2) from None
    for refusal in plan.refusals:
        typer.echo(f"sq runs prune: run {refusal.run_id}: {refusal.reason}", err=True)
    failed = 0
    if not plan.candidates:
        typer.echo("No runs to prune.")
    else:
        render_prune_preview(plan.candidates)
        count = len(plan.candidates)
        if yes:
            result = apply_prune(plan, state_manager.runs_dir)
            failed = result.failed
            typer.echo(f"Removed {result.removed} run(s).")
        else:
            typer.echo(f"{count} run(s) would be removed. Re-run with --yes to delete.")
    if plan.refusals or failed:
        raise typer.Exit(1)
