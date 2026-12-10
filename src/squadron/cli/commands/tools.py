"""``sq tools``: the names a pipeline step's ``allowed_tools`` accepts (slice 268 D3)."""

from __future__ import annotations

import typer

# Imported by name: a module-level ``tools`` would be shadowed by the command below.
from squadron.tools import list_tools, lookup
from squadron.tools.builtin import TOOL_GROUPS
from squadron.tools.groups import group_of

__all__ = ["tools"]


def tools() -> None:
    """List tool groups and registered tools for a step's allowed_tools."""
    group_width = max(len(group) for group in TOOL_GROUPS)
    typer.echo("Groups")
    for group, members in TOOL_GROUPS.items():
        typer.echo(f"  {group:<{group_width}}  {', '.join(members)}")

    names = list_tools()
    name_width = max(len(name) for name in names)
    typer.echo("\nTools")
    for name in names:
        descriptor = lookup(name)
        assert descriptor is not None  # list_tools() names only registered tools
        summary = descriptor.description.strip().partition("\n")[0]
        typer.echo(f"  {name:<{name_width}}  {group_of(name) or '':<{group_width}}  {summary}")
