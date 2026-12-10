"""Expansion of tool group names into canonical tool names.

A group (``read``, ``write``, ``shell``) is shorthand a pipeline author writes in a step's
``allowed_tools``. It is expanded where that field is read and never reaches a provider,
template, telemetry record or ``AgentConfig``.
"""

from __future__ import annotations

from collections.abc import Sequence

from squadron.tools.builtin import TOOL_GROUPS, ToolGroup

__all__ = ["expand_tool_names", "group_of"]


def expand_tool_names(declared: Sequence[str]) -> list[str]:
    """Replace each group name with its members, without duplicates, first-seen order.

    Any other entry is kept as is: load-time validation rejects unknown names.
    """
    expanded: dict[str, None] = {}
    for name in declared:
        members = TOOL_GROUPS[ToolGroup(name)] if name in ToolGroup else (name,)
        expanded.update(dict.fromkeys(members))
    return list(expanded)


def group_of(tool_name: str) -> ToolGroup | None:
    """The group *tool_name* belongs to, or ``None`` for a tool in no group."""
    return next((group for group, names in TOOL_GROUPS.items() if tool_name in names), None)
