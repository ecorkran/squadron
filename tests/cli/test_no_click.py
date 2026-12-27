"""``typer`` has its own copy of click, so nothing here may use the ``click`` package.

Its context, option and error types are not typer's: with them ``sq run --background`` failed
with "There is no active click context".
"""

from __future__ import annotations

import re
from pathlib import Path

import squadron

_IMPORTS_CLICK = re.compile(r"^\s*(?:import click|from click)\b", re.MULTILINE)
_IMPORTS_PRIVATE = re.compile(r"^\s*(?:import|from) typer\._", re.MULTILINE)


def test_squadron_uses_neither_click_nor_typers_private_copy() -> None:
    sources = Path(squadron.__file__).parent.rglob("*.py")
    found = [
        path.name
        for path in sources
        if _IMPORTS_CLICK.search(text := path.read_text(encoding="utf-8"))
        or _IMPORTS_PRIVATE.search(text)
    ]
    assert found == []
