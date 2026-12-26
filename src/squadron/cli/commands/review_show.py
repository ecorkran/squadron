"""``sq review show``: read a saved review, with what was done about its findings (483 D7)."""

from __future__ import annotations

import json
from pathlib import Path

import typer

from squadron.cli.commands.review import review_app
from squadron.metrology.review_outcome_edit import with_outcomes
from squadron.metrology.review_outcome_store import metrology_outcome_store
from squadron.review.saved_review import SavedReviewError, read_saved_review


@review_app.command("show")
def review_show(
    review_file: str = typer.Argument(..., help="The saved review file."),
    as_json: bool = typer.Option(
        False, "--json", help="Print the verdict, findings, outcomes and text as one JSON object."
    ),
) -> None:
    """Print a saved review."""
    try:
        review = read_saved_review(Path(review_file))
    except SavedReviewError as exc:
        typer.echo(f"Error: {exc}", err=True)
        raise typer.Exit(code=1) from exc
    if not as_json:
        typer.echo(review["text"].rstrip("\n"))
        return
    directory = Path.cwd()
    document = with_outcomes(review, metrology_outcome_store(str(directory)), directory)
    typer.echo(json.dumps(document, indent=2))
