"""Why ``pyproject.toml`` keeps ``typer`` below 0.26."""

from __future__ import annotations

import click
import typer


def test_typer_runs_on_the_click_package() -> None:
    """``run --background`` and the option checks of ``review`` take the command's context and
    the types of its options from ``click``. With a copy of its own in ``typer``, the first
    crashes and the others are wrong."""
    assert issubclass(typer.Context, click.Context)
    assert issubclass(typer.BadParameter, click.ClickException)
