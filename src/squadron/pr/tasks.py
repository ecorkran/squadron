"""Parse checkbox state out of a task file's markdown.

The first checkbox reader in the codebase. ``review.template_inputs._task_files``
passes task files to the review template as bare paths for injection; nothing
in the tree reads their checkbox state until this module.
"""

from __future__ import annotations

import re
from dataclasses import dataclass

from squadron.core.block_reasons import BLOCK_REASON_WORDING as BLOCK_REASON_WORDING
from squadron.core.block_reasons import BLOCKED_MARKER as BLOCKED_MARKER
from squadron.core.block_reasons import BlockReason as BlockReason
from squadron.core.block_reasons import block_reasons_sentence as block_reasons_sentence

# Any indent, any bullet (-, *, +), a checkbox marker, then the item text.
# Leniently matches the project's real task-file formatting rather than one
# exact layout, per the project's parsing rules.
_CHECKBOX_RE = re.compile(r"^\s*[-*+]\s+\[( |x|X)\]\s*(.*?)\s*$")

# The word an agent writes under a task it cannot finish without the Project Manager
# (slice 947 D2). Uppercase only, so prose like "blocked by" never matches.

# Reported for a marker written with no reason, so the pause message never reads ": .".
NO_REASON_GIVEN = "(no reason given)"

# Lenient prefix (any indent, `>` quote marks, a list bullet with an optional checkbox,
# `*`/`_` emphasis), the marker word, then a required `:` or dash (emphasis allowed around
# it) before the text. A bare space is not enough: a task titled "BLOCKED tasks cleanup"
# must not stop a run.
_BLOCKED_RE = re.compile(
    r"^\s*(?:>\s*)*(?:[-*+]\s+(?:\[[ xX]\]\s*)?)?[*_]*"
    + re.escape(BLOCKED_MARKER)
    + r"(?![A-Za-z0-9])[*_]*\s*[:—–-]+[*_]*\s*(.*?)\s*$"
)


@dataclass(frozen=True)
class TaskItems:
    """Checkbox items from a task file, grouped by state, in document order."""

    checked: tuple[str, ...]
    unchecked: tuple[str, ...]


def parse_task_items(text: str) -> TaskItems:
    """Parse every checkbox list item in *text*, regardless of indent depth.

    A checked parent with an unchecked child yields one of each — each item
    is attributed to its own state, not its parent's.
    """
    checked: list[str] = []
    unchecked: list[str] = []
    for line in text.splitlines():
        match = _CHECKBOX_RE.match(line)
        if match is None:
            continue
        marker, item_text = match.group(1), match.group(2)
        if marker in ("x", "X"):
            checked.append(item_text)
        else:
            unchecked.append(item_text)
    return TaskItems(checked=tuple(checked), unchecked=tuple(unchecked))


def parse_blocked_markers(text: str) -> tuple[str, ...]:
    """The text after each ``BLOCKED`` marker line in *text*, in file order.

    Matches the formatting agents actually write: a blockquote
    (``> BLOCKED: ...``), a list item or checkbox item, bold, or a plain line,
    with ``:`` or a dash after the word. A marker with no text after it yields
    ``NO_REASON_GIVEN``.
    """
    matches = (_BLOCKED_RE.match(line) for line in text.splitlines())
    return tuple(match.group(1) or NO_REASON_GIVEN for match in matches if match is not None)


# A marker that opens with the reason's own name ("access: ...") names that reason.
_LABEL_END = r"[*_]*\s*[:—–-]"

# What each reason looks like in an agent's own words, matched anywhere in the marker
# text: agents name the reason, they do not use a fixed keyword. A word that also
# appears in ordinary work ("push", "token", "scope", "permanently") counts only with
# the object that makes it one of the five (audit 2026-12-22 F10).
_REASON_PATTERNS: dict[BlockReason, re.Pattern[str]] = {
    BlockReason.SPEND: re.compile(
        r"\bspend|\bbudget|cost cap|\bmoney\b|\bbilling|\bpaid\b|\bpurchase|\$\d"
    ),
    BlockReason.ACCESS: re.compile(
        rf"^[*_]*access{_LABEL_END}|credential|api key|password|\bsecret\b|\blog ?in\b"
        r"|\b(?:auth|access|api|bearer|oauth|pypi|npm|github|gh)\s+token\b"
        r"|\bno\s+(?:\w+\s+)?token\b|\btoken\s+(?:is\s+)?(?:missing|expired|invalid|revoked)\b"
        r"|permission denied|not authori[sz]ed|\b401\b|\b403\b"
    ),
    BlockReason.RELEASE: re.compile(
        rf"^[*_]*release{_LABEL_END}|\bdeploy\w*\b"
        r"|\b(?:cut|tag|publish)\w*\s+(?:a\s+|the\s+)?release\b"
        r"|\bpublish\w*\s+to\s+(?:pypi|npm|the registry)\b"
        r"|\b(?:push|merg)\w*\b[^.]{0,40}\b(?:in)?to\s+`?(?:origin[/ ])?main\b"
    ),
    BlockReason.IRREVERSIBLE: re.compile(
        r"(?:cannot|can't|can not|could not|couldn't) be undone|irreversib|not reversible"
        r"|\bdestructive|data loss|permanently (?:delete|remove|drop)"
    ),
    BlockReason.CONTRACT: re.compile(
        rf"^[*_]*scope{_LABEL_END}|out of scope|scope change|change (?:of|to|in) (?:the )?scope"
        r"|\b(?:widen|expand|extend|enlarg|chang)\w*\s+(?:the\s+|its\s+)?(?:slice(?:'s)?\s+)?scope\b"
        r"|\bcontract|another slice|other slices?\b|\bslice \d+'s"
        r"|another repo|other repos?\b"
    ),
}


def block_reason(marker_text: str) -> BlockReason | None:
    """The first guide reason *marker_text* names, or ``None`` when it names none."""
    lowered = marker_text.strip().lower()
    for reason, pattern in _REASON_PATTERNS.items():
        if pattern.search(lowered):
            return reason
    return None
