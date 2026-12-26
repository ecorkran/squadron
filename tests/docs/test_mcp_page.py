"""docs/MCP.md against the server (slice 483)."""

from __future__ import annotations

import re
from pathlib import Path
from typing import Any

import pytest

from squadron.mcp_server.server import TOOLS
from squadron.mcp_server.tool_spec import ToolErrorKind, ToolSpec

_TEXT = (Path(__file__).resolve().parents[2] / "docs" / "MCP.md").read_text(encoding="utf-8")


def _rows(header: str) -> list[list[str]]:
    """The cells of the table under *header*."""
    _, _, rest = _TEXT.partition(f"{header}\n")
    table = rest.partition("\n\n")[0].splitlines()[1:]
    assert table, header
    return [[cell.strip() for cell in line.strip("|").split("|")] for line in table]


_TOOL_ROWS = {row[0].strip("`"): row[1] for row in _rows("| Tool | Arguments | Result |")}


def test_the_table_has_every_published_tool() -> None:
    assert set(_TOOL_ROWS) == {tool.name for tool in TOOLS}


@pytest.mark.parametrize("tool", TOOLS, ids=lambda tool: tool.name)
def test_the_arguments_of_a_tool(tool: ToolSpec[Any]) -> None:
    fields = tool.arguments.model_fields
    expected = [name if field.is_required() else f"{name}?" for name, field in fields.items()]
    assert re.findall(r"`([^`]+)`", _TOOL_ROWS[tool.name]) == expected


def test_every_error_kind_of_the_server_has_its_cause() -> None:
    assert [row[0].strip("`") for row in _rows("| Kind | Cause |")] == list(ToolErrorKind)
