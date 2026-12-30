"""Lenient YAML frontmatter read/update helpers.

Leniency is modeled on ``metrology.identity.read_review_frontmatter``: tolerate
a BOM and leading blank lines before the opening ``---`` fence, split on the
closing ``---``, and ``yaml.safe_load`` the block.
"""

from __future__ import annotations

import re
from pathlib import Path
from typing import cast

import yaml

from squadron.core.file_write import write_new_file
from squadron.documents.schema import STATUS_ALIASES, DocumentStatus

_FENCE = "---"
#: The closing fence is a line of its own. Three dashes inside a value (a recorded
#: search such as ``grep ^# --- Slice``) do not end the block.
_CLOSING_FENCE = re.compile(r"^---[ \t\r]*$", re.MULTILINE)


class FrontmatterError(Exception):
    """Raised when a document's YAML frontmatter block is malformed or absent."""


def _validate_status_if_present(data: dict[str, object], *, context: str) -> None:
    """Raise if a top-level ``status`` key is present and not a valid value.

    Present-and-invalid only — never required. Machine artifacts legitimately
    omit ``status`` entirely, and a nested ``findingStatuses`` entry carries a
    ``FindingStatus``, not a document status, so only the top-level key is
    checked.
    """
    if "status" not in data:
        return
    status_value = str(data["status"])
    valid_values = {member.value for member in DocumentStatus} | set(STATUS_ALIASES)
    if status_value not in valid_values:
        accepted = ", ".join(member.value for member in DocumentStatus)
        raise FrontmatterError(
            f"Invalid status {status_value!r} in {context} — accepted values: {accepted}"
        )


def split_document(text: str) -> tuple[str, str, str] | None:
    """Split ``text`` into ``(leading, raw_frontmatter, body)``.

    ``leading`` is any BOM/blank-line prefix before the opening fence;
    ``raw_frontmatter`` is the unparsed block between the fences; ``body`` is
    everything after the closing fence, verbatim. Returns ``None`` when there
    is no opening fence or the block is never closed.
    """
    stripped = text.lstrip("﻿ \n")
    leading = text[: len(text) - len(stripped)]
    if not stripped.startswith(_FENCE):
        return None
    closing = _CLOSING_FENCE.search(stripped, len(_FENCE))
    if closing is None:
        return None
    raw_block = stripped[len(_FENCE) : closing.start()]
    body = stripped[closing.start() + len(_FENCE) :]
    return leading, raw_block, body


def read_frontmatter(path: Path) -> dict[str, object] | None:
    """Parse the YAML frontmatter block of ``path``.

    Returns ``None`` when there is no block or it does not parse to a
    mapping — callers decide whether that absence is meaningful.
    """
    return parse_frontmatter(path.read_text(encoding="utf-8"))


def parse_frontmatter(text: str) -> dict[str, object] | None:
    """Parse the YAML frontmatter block of document ``text``.

    The same ``None`` rules as ``read_frontmatter``, for text that is not on disk
    (for example the output of ``git show``).
    """
    split = split_document(text)
    if split is None:
        return None
    _, raw_block, _ = split
    try:
        loaded = yaml.safe_load(raw_block)
    except (yaml.YAMLError, ValueError):  # ValueError: an impossible date such as 2026-02-30
        return None
    if not isinstance(loaded, dict):
        return None
    return {str(key): value for key, value in cast("dict[object, object]", loaded).items()}


def frontmatter_problem(text: str, name: str) -> str | None:
    """Why ``parse_frontmatter`` finds nothing in *text*, or ``None`` when it reads.

    For invalid YAML it is the parser's own error, with *name* and the line numbers of
    the document, not of the block.
    """
    split = split_document(text)
    if split is None:
        return "the block must open and close with a `---` line"
    leading, raw_block, _ = split
    try:
        # The lines before the block are kept as blank ones, so the parser counts them.
        loader = yaml.SafeLoader("\n" * leading.count("\n") + raw_block)
        loader.name = name
        loaded = loader.get_single_data()
    except (yaml.YAMLError, ValueError) as exc:
        return f"the block is not valid YAML: {exc}"
    if not isinstance(loaded, dict):
        return "the block must parse to a mapping of keys to values"
    return None


#: Wide enough that safe_dump never folds a long value across lines. Folding is
#: valid YAML but makes an artifact harder to read and to grep.
FRONTMATTER_LINE_WIDTH = 4096


def yaml_safe(value: object) -> object:
    """Coerce a value to a type ``yaml.safe_dump`` can represent.

    The enums these artifacts carry (Verdict, Resolution, SettlingScreen,
    FindingStatus) are ``str`` subclasses, and SafeDumper dispatches on the
    exact type — an uncoerced member raises rather than serializing.
    """
    if value is None or isinstance(value, bool | int):
        return value
    return str(value)


def render_frontmatter_block(data: dict[str, object]) -> str:
    """The fenced YAML frontmatter block for *data*, without a trailing newline.

    Serialization goes through ``yaml.safe_dump``, never an f-string. These
    artifacts embed arbitrary model-authored text — a colon-space, a leading
    ``#`` or ``-``, or an embedded newline would corrupt a hand-rendered block,
    and the whole point of the block is that a machine can read it back.

    Raises:
        FrontmatterError: a top-level ``status`` key is present and not a
            valid ``DocumentStatus`` (or alias). Absent ``status`` is fine —
            machine artifacts legitimately have none.
    """
    _validate_status_if_present(data, context="frontmatter block")
    dumped = yaml.safe_dump(
        data,
        sort_keys=False,
        default_flow_style=False,
        allow_unicode=True,
        width=FRONTMATTER_LINE_WIDTH,
    )
    return f"---\n{dumped.rstrip(chr(10))}\n---"


def _unquoted_date(value: object) -> object:
    """An all-digit date string as an int, so ``yaml.safe_dump`` writes it unquoted.

    cf and agents write ``dateUpdated: 20261017``, which YAML reads as an int;
    dumping the string form would quote it and flip the type on every stamp.
    """
    return int(value) if isinstance(value, str) and value.isdigit() else value


def update_frontmatter(path: Path, fields: dict[str, object], *, today: str) -> None:
    """Merge ``fields`` into the frontmatter block of ``path``.

    Existing key order is preserved; new keys are appended to the end of the
    block. The document body is preserved byte-for-byte.

    Also stamps ``dateUpdated`` to ``today``, unless ``fields`` already
    supplies that key — the caller is then asserting a specific date and must
    win. ``today`` is a required keyword rather than a clock call inside this
    function so the behavior stays testable and this primitives module stays
    free of ambient state. This is squadron's only in-place document edit, so
    stamping it here is what makes the "dateUpdated tracks every edit" rule
    hold for callers that do not exist yet, rather than a convention every
    future author has to remember.

    Raises:
        FrontmatterError: the file has no frontmatter block, the block is not
            closed, it does not parse to a YAML mapping, or the merged result
            carries a top-level ``status`` that is present and invalid.
    """
    text = path.read_text(encoding="utf-8")
    split = split_document(text)
    if split is None:
        raise FrontmatterError(f"No YAML frontmatter block found in {path}")
    leading, raw_block, body = split

    try:
        loaded = yaml.safe_load(raw_block)
    except yaml.YAMLError as exc:
        raise FrontmatterError(f"Frontmatter is not valid YAML in {path}: {exc}") from exc
    if not isinstance(loaded, dict):
        raise FrontmatterError(f"Frontmatter did not parse to a mapping in {path}")

    merged: dict[str, object] = {
        str(key): value for key, value in cast("dict[object, object]", loaded).items()
    }
    merged.update(fields)
    if "dateUpdated" not in fields:
        merged["dateUpdated"] = today
    merged["dateUpdated"] = _unquoted_date(merged["dateUpdated"])
    _validate_status_if_present(merged, context=str(path))

    dumped = yaml.safe_dump(merged, sort_keys=False, default_flow_style=False, allow_unicode=True)
    # Temp file then rename: a process killed mid-write must not truncate the document.
    write_new_file(path, f"{leading}---\n{dumped}---{body}".encode(), force=True)
