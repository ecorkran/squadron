"""Issue references a slice design says it closes, for the slice's merge commit (#411).

A design names its issues in prose, e.g. "Closes `ecorkran/amoeba#44` and `#40`." The
merge commit repeats each one as a ``Closes <ref>`` line, so a push to the default branch
closes them on GitHub.
"""

from __future__ import annotations

import re

# GitHub's closing keywords; any of them in a design means the same thing to GitHub.
_KEYWORD = re.compile(r"\b(?:close[sd]?|fix(?:e[sd])?|resolve[sd]?)\b[*_:\s]*", re.IGNORECASE)
_REF = re.compile(r"`?((?:[\w.-]+/[\w.-]+)?#\d+)`?")
_SEPARATOR = re.compile(r"\s*(?:,|&|\band\b)?\s*(?:\band\b)?\s*", re.IGNORECASE)
_FENCE = re.compile(r"^\s*(```|~~~)")

CLOSING_KEYWORD = "Closes"


def _prose(text: str) -> str:
    """The text without fenced code blocks, where a ``Closes #n`` is only an example."""
    kept: list[str] = []
    in_fence = False
    for line in text.splitlines():
        if _FENCE.match(line):
            in_fence = not in_fence
            continue
        if not in_fence:
            kept.append(line)
    return "\n".join(kept)


def _refs_after(text: str, pos: int) -> list[str]:
    """The run of references starting at ``pos``, joined by commas, '&' or 'and'."""
    refs: list[str] = []
    while ref := _REF.match(text, pos):
        refs.append(ref.group(1))
        separator = _SEPARATOR.match(text, ref.end())
        pos = separator.end() if separator else ref.end()
    return refs


def closing_refs(text: str) -> list[str]:
    """Every issue reference that follows a closing keyword, in order, without repeats."""
    prose = _prose(text)
    found: list[str] = []
    for keyword in _KEYWORD.finditer(prose):
        for ref in _refs_after(prose, keyword.end()):
            if ref not in found:
                found.append(ref)
    return found


def closing_lines(text: str) -> str:
    """The merge commit body: one ``Closes <ref>`` line per reference, or ''."""
    return "\n".join(f"{CLOSING_KEYWORD} {ref}" for ref in closing_refs(text))
