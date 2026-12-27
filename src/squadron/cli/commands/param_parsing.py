"""Shared ``--param key=value`` parsing for the commands that take ``-p``, and which
options a caller gave."""

from __future__ import annotations

from typing import Any

import typer

from squadron.cli.current_context import ContextCommand

PARAM_OPTION_NAME = "param"
# The name of the source typer gives a value that nobody passed; its enum is private.
_DEFAULT_SOURCE = "DEFAULT"


def param_pairs(param_list: list[str] | None) -> list[tuple[str, str]]:
    """Split ``--param`` entries into (key, value) pairs.

    One entry may hold several comma-separated pairs (``-p a=1,b=2``, #207). A pair
    with no key or no ``=`` is an error, never a silently empty value. A single trailing
    comma is dropped (``-p a=1, b=2`` reaches here as ``a=1,``); ``a=1,,b=2`` still errors.
    """
    pairs: list[tuple[str, str]] = []
    for entry in param_list or []:
        for pair in entry.rstrip().removesuffix(",").split(","):
            key, sep, value = pair.partition("=")
            if not key.strip() or not sep:
                raise typer.BadParameter(
                    f"Invalid --param '{pair.strip()}' in '{entry}': expected key=value"
                )
            pairs.append((key.strip(), value.strip()))
    return pairs


def with_stray_pairs(param_list: list[str] | None, extra_args: list[str]) -> list[str] | None:
    """Fold stray ``key=value`` arguments into *param_list*.

    ``-p a=1, b=2`` reaches the CLI as ``-p "a=1,"`` plus a bare ``b=2``; the bare
    one is the next param. That only holds when a ``-p`` entry ended with a comma;
    any other extra argument, or one that is not ``key=value``, is an error.
    """
    if not extra_args:
        return param_list
    continues = any(entry.rstrip().endswith(",") for entry in param_list or [])
    for extra in extra_args:
        if not continues or "=" not in extra:
            raise typer.BadParameter(f"Unexpected extra argument '{extra}'")
    return [*(param_list or []), *extra_args]


def was_passed(ctx: typer.Context, name: str) -> bool:
    """Whether the caller gave the parameter *name*. ``False`` for one the command lacks."""
    source = ctx.get_parameter_source(name)
    return source is not None and source.name != _DEFAULT_SOURCE


class StrayParamCommand(ContextCommand):
    """A command whose stray ``key=value`` arguments continue a ``-p`` list (#291).

    The command must declare its param option as ``param``.
    """

    def parse_args(  # pyright: ignore[reportIncompatibleMethodOverride]
        self, ctx: typer.Context, args: list[str]
    ) -> list[str]:
        remaining = super().parse_args(ctx, args)
        if PARAM_OPTION_NAME not in ctx.params:
            raise RuntimeError(f"{ctx.command.name}: no '{PARAM_OPTION_NAME}' option to extend")
        ctx.params[PARAM_OPTION_NAME] = with_stray_pairs(ctx.params[PARAM_OPTION_NAME], ctx.args)
        ctx.args = []
        return remaining


# Keyword arguments for ``@app.command(...)`` on commands taking ``-p``.
STRAY_PARAM_COMMAND: dict[str, Any] = {
    "cls": StrayParamCommand,
    "context_settings": {"allow_extra_args": True},
}
