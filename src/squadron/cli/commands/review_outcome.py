"""``sq review outcome``: read and record what happened to a review's findings (955 D5).

For the findings no reviser answered, such as those of a loop's last review. The records
are the ones a pipeline review opens; nothing here creates one.
"""

from __future__ import annotations

import json
from collections.abc import Generator
from contextlib import contextmanager
from datetime import UTC, datetime
from pathlib import Path

import typer

from squadron.metrology.errors import MetrologyIdentityError, MetrologyStoreError
from squadron.metrology.identity import derive_project_id
from squadron.metrology.review_outcome_models import (
    OutcomeFinding,
    OutcomeStore,
    ReviewOutcomes,
    review_file_key,
)
from squadron.metrology.review_outcome_store import metrology_outcome_store
from squadron.review.outcomes.vocabulary import (
    ANSWERABLE_OUTCOMES,
    AuthorOutcome,
    FixCheck,
    OutcomeSource,
)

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
    """Exit 1 with the reason for a missing project identity or an unusable store."""
    try:
        yield
    except (MetrologyIdentityError, MetrologyStoreError, OSError) as exc:
        raise _fail(str(exc)) from exc


def _records_for(review_file: str) -> tuple[OutcomeStore, list[ReviewOutcomes]]:
    """The store and the file's records, oldest first; exits 1 when there is none."""
    cwd = str(Path.cwd())
    store = metrology_outcome_store(cwd)
    records = store.for_review_file(derive_project_id(cwd), review_file_key(review_file, cwd))
    if not records:
        raise _fail(
            f"no outcome record for {review_file}. Records are written for a pipeline "
            "review with a CONCERN or FAIL finding."
        )
    return store, records


def _finding_lines(finding: OutcomeFinding) -> list[str]:
    where = f" ({finding.location})" if finding.location else ""
    source = f" [{finding.source.value}]" if finding.source else ""
    reason = finding.reason or finding.answer_text
    detail = f" - {reason}" if reason else ""
    return [
        f"  {finding.number}. {finding.severity.value} {finding.title}{where}",
        f"     {finding.outcome.value}{source}{detail}",
    ]


@outcome_app.command("show")
def show(
    review_file: str = typer.Argument(..., help="The saved review file."),
    as_json: bool = typer.Option(False, "--json", help="Print the records as a JSON list."),
) -> None:
    """Every outcome record for a review file, oldest first."""
    with _store_errors():
        _, records = _records_for(review_file)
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
) -> None:
    """Record a finding's outcome on the file's newest record."""
    if outcome not in ANSWERABLE_OUTCOMES:
        raise typer.BadParameter(f"'{outcome}' is not one of {_OUTCOME_NAMES}")
    with _store_errors():
        store, records = _records_for(review_file)
        # The newest record is the review the file on disk holds.
        record = records[-1]
        finding = next((f for f in record.findings if f.number == number), None)
        if finding is None:
            raise _fail(f"the newest record for {review_file} has no finding {number}")
        if finding.source is OutcomeSource.REVISER and finding.outcome in ANSWERABLE_OUTCOMES:
            raise _fail(
                f"finding {number} has the reviser's answer ({finding.outcome.value}: "
                f"{finding.reason}); it is not replaced"
            )
        _set_after_run(finding, AuthorOutcome(outcome), reason)
        record.updated = datetime.now(UTC)
        store.save(record)
    typer.echo(f"finding {number}: {outcome}")


def _set_after_run(finding: OutcomeFinding, outcome: AuthorOutcome, reason: str) -> None:
    finding.outcome = outcome
    finding.reason = reason
    finding.answer_text = None
    finding.source = OutcomeSource.AFTER_RUN
    # No round's diff to check a fix against.
    finding.fix_check = FixCheck.NOT_CHECKED if outcome is AuthorOutcome.FIXED else None
