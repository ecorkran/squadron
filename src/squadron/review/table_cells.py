"""Escaped markdown tables for review files (437 D6).

Shared by the recipe stage section (``recipes/recipe_merge.py``) and the review file's
"Outside the change" and "Earlier findings" sections (954), so every table cell is
escaped the same way and no row is ever read as a finding when the file is parsed.
"""

from __future__ import annotations

from collections.abc import Sequence

#: A table cell with no value.
NO_VALUE = "—"
#: Characters a table cell escapes so the review parser, which scans the whole file when
#: the Findings section holds no finding, never reads a cell as a finding (437 D6).
ESCAPED_CELL_CHARS = ("\\", "|", "[", "#")


def cell(value: str | None) -> str:
    """A table cell: a backslash before every ``\\``, ``|``, ``[`` and ``#``; one line."""
    if not value:
        return NO_VALUE
    text = " ".join(value.split())
    return "".join(f"\\{char}" if char in ESCAPED_CELL_CHARS else char for char in text)


def table(columns: Sequence[str], rows: Sequence[Sequence[str | None]]) -> list[str]:
    """A table led by a blank line, every cell escaped; nothing when there are no rows."""
    if not rows:
        return []
    lines = ["", "| " + " | ".join(columns) + " |", "|" + "---|" * len(columns)]
    lines.extend("| " + " | ".join(cell(value) for value in row) + " |" for row in rows)
    return lines
