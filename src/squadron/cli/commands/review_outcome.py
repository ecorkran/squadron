"""``sq review outcome``: read and record what happened to a review's findings (955 D5).

For the findings no reviser answered, such as those of a loop's last review. The records
are the ones a pipeline review opens; nothing here creates one.
"""

from __future__ import annotations

import json
from collections.abc import Generator
from contextlib import contextmanager
from pathlib import Path

import typer

from squadron.metrology.errors import MetrologyIdentityError, MetrologyStoreError
from squadron.metrology.review_outcome_edit import (
    OutcomeRefusedError,
    first_replaced,
    no_record_message,
    records_for,
    replaced_message,
    set_finding_outcome,
)
from squadron.metrology.review_outcome_models import OutcomeFinding, ReviewOutcomes
from squadron.metrology.review_outcome_store import metrology_outcome_store
from squadron.review.outcomes.vocabulary import ANSWERABLE_OUTCOMES, AuthorOutcome

outcome_app = typer.Typer(
    name="outcome",
    help="What the author did with each finding of a pipeline review.",
    no_args_is_help=True,
)

_OUTCOME_NAMES = "|".join(outcome.value for outcome in ANSWERABLE_OUTCOMES)


def _fail(reason: str) -> typer.Exit:
    typer.echo(f"Error: {reason}", err=True)
    return typer.Exit(code=1)


@contextmanager
def _store_errors() -> Generator[None]:
    """Exit 1 with the reason for a refusal, a missing project identity or an unusable store."""
    try:
        yield
    except (OutcomeRefusedError, MetrologyIdentityError, MetrologyStoreError, OSError) as exc:
        raise _fail(str(exc)) from exc


def _finding_lines(finding: OutcomeFinding) -> list[str]:
    where = f" ({finding.location})" if finding.location else ""
    source = f" [{finding.source.value}]" if finding.source else ""
    reason = finding.reason or finding.answer_text
    detail = f" - {reason}" if reason else ""
    return [
        f"  {finding.number}. {finding.severity.value} {finding.title}{where}",
        f"     {finding.outcome.value}{source}{detail}",
    ]


def _warn_replaced(newest: ReviewOutcomes, review_file: str) -> None:
    """Say on stderr when the file on disk is not the review *newest* was opened for."""
    try:
        number = first_replaced(newest, Path.cwd())
    except OutcomeRefusedError as exc:
        typer.echo(f"Warning: {exc}", err=True)
        return
    if number is not None:
        typer.echo(f"Warning: {replaced_message(review_file, number)}", err=True)


@outcome_app.command("show")
def show(
    review_file: str = typer.Argument(..., help="The saved review file."),
    as_json: bool = typer.Option(False, "--json", help="Print the records as a JSON list."),
) -> None:
    """Every outcome record for a review file, oldest first."""
    with _store_errors():
        records = records_for(metrology_outcome_store(str(Path.cwd())), Path.cwd(), review_file)
    if not records:
        raise _fail(no_record_message(review_file))
    _warn_replaced(records[-1], review_file)
    if as_json:
        typer.echo(json.dumps([r.model_dump(mode="json") for r in records], indent=2))
        return
    for record in records:
        typer.echo(f"{record.run_id}  {record.step_name}  iteration {record.iteration}")
        for finding in record.findings:
            typer.echo("\n".join(_finding_lines(finding)))


@outcome_app.command("set")
def set_outcome(
    review_file: str = typer.Argument(..., help="The saved review file."),
    number: int = typer.Argument(..., help="The finding's number, as `show` lists it."),
    outcome: str = typer.Argument(..., help=_OUTCOME_NAMES),
    reason: str = typer.Option(..., "--reason", help="Why, in one line."),
    as_json: bool = typer.Option(False, "--json", help="Print the finding as recorded, as JSON."),
) -> None:
    """Record a finding's outcome on the file's newest record."""
    if outcome not in ANSWERABLE_OUTCOMES:
        raise typer.BadParameter(f"'{outcome}' is not one of {_OUTCOME_NAMES}")
    with _store_errors():
        store = metrology_outcome_store(str(Path.cwd()))
        finding = set_finding_outcome(
            store, Path.cwd(), review_file, number, AuthorOutcome(outcome), reason
        )
    if as_json:
        typer.echo(json.dumps(finding.model_dump(mode="json"), indent=2))
        return
    typer.echo(f"finding {number}: {outcome}")
