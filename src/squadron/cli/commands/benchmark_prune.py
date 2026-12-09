"""``sq benchmark prune-legacy`` (slice 428 D3): remove records the new code cannot load.

Without ``--yes`` it prints what it would remove and deletes nothing.
"""

from __future__ import annotations

from collections.abc import Callable
from pathlib import Path
from typing import Annotated

import typer

from squadron.benchmark.legacy_prune import (
    Doomed,
    PruneOutcome,
    PrunePlan,
    Reason,
    apply_plan,
    plan_prune,
)
from squadron.cli.commands.benchmark_common import open_store
from squadron.metrology.store import MetrologyStore

StoreOpener = Callable[[Path], MetrologyStore]


def _real_store(command_dir: Path) -> MetrologyStore:
    return open_store(command_dir).metrology_store


def _table(items: tuple[Doomed, ...]) -> list[str]:
    counts = PrunePlan(items, ()).counts()
    width = max((len(record_type) for record_type in counts), default=0)
    return [
        f"  {record_type:<{width}}  {row[Reason.LEGACY]} legacy, {row[Reason.DEPENDENT]} dependent"
        for record_type, row in counts.items()
    ]


def _echo_unreadable(plan: PrunePlan) -> None:
    if plan.unreadable:
        typer.echo(f"{len(plan.unreadable)} record file(s) are not readable JSON; left alone.")


def _list(plan: PrunePlan) -> None:
    typer.echo(f"{len(plan.doomed)} record(s) to remove.")
    for line in _table(plan.doomed):
        typer.echo(line)
    _echo_unreadable(plan)
    if plan.doomed:
        typer.echo("Nothing was deleted; rerun with --yes to delete them.")


def _report(plan: PrunePlan, outcome: PruneOutcome) -> int:
    typer.echo(f"Removed {len(outcome.removed)} of {len(plan.doomed)} record(s).")
    for line in _table(outcome.removed):
        typer.echo(line)
    _echo_unreadable(plan)
    for item, message in outcome.failed:
        typer.echo(f"Error: could not delete {item.record_type} {item.record_id}: {message}", err=True)
    if outcome.failed:
        typer.echo(f"{len(outcome.failed)} record(s) remain; rerun to continue.", err=True)
        return 1
    return 0


def make_prune_command(open_store_for: StoreOpener) -> Callable[..., None]:
    """The ``prune-legacy`` command, with *open_store_for* as its store."""

    def prune_legacy_command(
        yes: Annotated[
            bool, typer.Option("--yes", help="Delete the records; without it nothing is deleted.")
        ] = False,
    ) -> None:
        """List the benchmark records the head-to-head code cannot load; --yes deletes them."""
        store = open_store_for(Path.cwd())
        plan = plan_prune(store)
        if not yes:
            _list(plan)
            return
        code = _report(plan, apply_plan(store, plan))
        if code != 0:
            raise typer.Exit(code)

    return prune_legacy_command


prune_legacy_command = make_prune_command(_real_store)
