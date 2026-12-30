"""The reasons a judge gives with its pick, and whether its quotes are in the diffs (slice 428 D8).

The prompt asks for up to five ``REASON n:`` blocks, each with an ``A:`` and a ``B:`` block of
quoted lines, then the final ``WINNER:`` line. Parsing is lenient: any casing, emphasis
marks, fenced or indented quotes, a side left out. A reason or quote over its bound is
dropped and counted, never shortened; so is any reason past the fifth. Each quote is looked
up in the diff of the side it was made about, which costs no call.
"""

from __future__ import annotations

import re
import textwrap
from typing import NamedTuple

from squadron.metrology.slice_case_models import (
    MAX_JUDGE_REASONS,
    MAX_REASON_QUOTE_CHARS,
    MAX_REASON_TEXT_CHARS,
    JudgeReason,
)

_EMPHASIS = re.compile(r"[*_`]+")
_REASON_HEADER = re.compile(r"^\s{0,3}#*\s*reason\b\s*\d*\s*[:.)\-]*\s*(.*)$", re.IGNORECASE)
_SIDE_MARKER = re.compile(r"^\s{0,3}(?:implementation\s+)?([ab])\s*:\s*(.*)$", re.IGNORECASE)
_WINNER = re.compile(r"^\W*winner\b", re.IGNORECASE)
_FENCE = re.compile(r"^\s*(```|~~~)")
_INDENTED = re.compile(r"^(?: {4}|\t)")
_ELLIPSIS_LINE = re.compile(r"^[.…\s]+$")
_SIDES = ("a", "b")


class ParsedReason(NamedTuple):
    """One reason as the judge wrote it; a side it left out is ``None``."""

    text: str
    quote_a: str | None
    quote_b: str | None


class _Block:
    """The lines of one reason while it is being read."""

    def __init__(self, headline: str) -> None:
        self.text_lines = [headline] if headline.strip() else []
        self.quotes: dict[str, list[str]] = {side: [] for side in _SIDES}
        self.side: str | None = None

    def add(self, line: str) -> None:
        if self.side is None:
            self.text_lines.append(line.strip())
        else:
            self.quotes[self.side].append(line)

    def side_is_empty(self) -> bool:
        """A side is open and has no quoted line yet."""
        return self.side is not None and not any(line.strip() for line in self.quotes[self.side])

    def result(self) -> ParsedReason | None:
        text = " ".join(part for part in self.text_lines if part)
        quote_a, quote_b = (_quote_text(self.quotes[side]) for side in _SIDES)
        if not (text or quote_a or quote_b):
            return None
        return ParsedReason(text, quote_a, quote_b)


def _quote_text(lines: list[str]) -> str | None:
    """The quoted lines without their common indentation; ``None`` when empty."""
    text = textwrap.dedent("\n".join(lines)).strip("\n")
    return text if text.strip() else None


def _blocks(reply: str) -> list[_Block]:
    """Split the reply into reason blocks; a quote's own lines never open a marker."""
    blocks: list[_Block] = []
    in_fence = False
    for line in reply.splitlines():
        if _FENCE.match(line):
            # A fence is a quote's own only when it opens a side's block; a fence anywhere else
            # (the reply wrapped in one, say) is ignored.
            if in_fence:
                in_fence = False
            elif blocks and blocks[-1].side_is_empty():
                in_fence = True
            continue
        plain = _EMPHASIS.sub("", line)
        quoted = in_fence or _INDENTED.match(line) is not None
        if not quoted and _WINNER.match(plain):
            break
        header = None if quoted else _REASON_HEADER.match(plain)
        if header is not None:
            blocks.append(_Block(header.group(1)))
            continue
        if not blocks:
            continue
        marker = None if quoted else _SIDE_MARKER.match(plain)
        if marker is not None:
            blocks[-1].side = marker.group(1).lower()
            if marker.group(2).strip():
                blocks[-1].add(marker.group(2))
            continue
        blocks[-1].add(line)
    return blocks


def _within_bounds(reason: ParsedReason) -> bool:
    quotes = (reason.quote_a, reason.quote_b)
    return len(reason.text) <= MAX_REASON_TEXT_CHARS and all(
        quote is None or len(quote) <= MAX_REASON_QUOTE_CHARS for quote in quotes
    )


def parse_reasons(reply: str) -> tuple[list[ParsedReason], int]:
    """The reasons kept from *reply* and how many were dropped.

    Keeps the first ``MAX_JUDGE_REASONS``; a reason whose text or quote is over its bound is
    dropped, and so is every reason past the limit. Both count as dropped.
    """
    parsed = [reason for block in _blocks(reply) if (reason := block.result()) is not None]
    candidates = parsed[:MAX_JUDGE_REASONS]
    kept = [reason for reason in candidates if _within_bounds(reason)]
    return kept, len(parsed) - len(kept)


def _collapse(text: str) -> str:
    return " ".join(text.split())


def find_quote(quote: str | None, normalized_diff: str) -> bool:
    """True when every quoted line is in the diff, comparing with whitespace collapsed.

    A line matches inside a diff line, so a quote that leaves off the diff's leading ``+`` or
    ``-`` is still found. No quote, or one with nothing but ellipsis lines, is not found.
    """
    if quote is None:
        return False
    wanted = [
        collapsed
        for line in quote.splitlines()
        if (collapsed := _collapse(line)) and not _ELLIPSIS_LINE.match(collapsed)
    ]
    if not wanted:
        return False
    available = [_collapse(line) for line in normalized_diff.splitlines()]
    return all(any(need in line for line in available) for need in wanted)


class CallReasons(NamedTuple):
    reasons: tuple[JudgeReason, ...]
    dropped: int


def reasons_of_call(reply: str, diff_a: str, diff_b: str) -> CallReasons:
    """The stored reasons of one call; ``diff_a`` and ``diff_b`` are the diffs as it was shown."""
    parsed, dropped = parse_reasons(reply)
    reasons = tuple(
        JudgeReason(
            text=reason.text,
            quote_a=reason.quote_a,
            quote_b=reason.quote_b,
            quote_a_found=find_quote(reason.quote_a, diff_a),
            quote_b_found=find_quote(reason.quote_b, diff_b),
        )
        for reason in parsed
    )
    return CallReasons(reasons, dropped)
