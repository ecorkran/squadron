"""``sq overview`` — print the page that tells an AI agent what squadron is for."""

from __future__ import annotations

import sys

import typer

from squadron.bundled import bundled_path

OVERVIEW_PAGE = "docs/AGENT-OVERVIEW.md"


def overview() -> None:
    """Print what squadron does and which command to use when, for AI agents."""
    page = bundled_path(OVERVIEW_PAGE)
    if page is None or not page.is_file():
        typer.echo(f"Error: this install of squadron has no {OVERVIEW_PAGE}.", err=True)
        raise typer.Exit(code=1)
    # Bytes, not text: rich would wrap the page and echo would add a newline.
    sys.stdout.buffer.write(page.read_bytes())
    sys.stdout.buffer.flush()
