"""The lines a diff range added or changed, read from ``git diff -U0`` hunk headers (954 D1)."""

from __future__ import annotations

import logging
import re
import subprocess
from collections.abc import Sequence
from dataclasses import dataclass, field
from typing import TypeGuard

from squadron.review.git_utils import SUBMODULE_POINTERS_ONLY, run_git
from squadron.review.persistence import REVIEWS_DIR

_logger = logging.getLogger(__name__)

#: Lines of context git shows around a hunk by default. A finding within this many lines
#: of a changed range counts as inside the change: a reviewer often cites the function's
#: first line or a neighbouring line (954 D1).
CHANGED_LINES_MARGIN = 3

#: Flags that pin the diff's format whatever the user's git configuration says, so the
#: hunk parser always reads ``+++ b/<path>`` and plain text (no color, no external
#: diff, no text conversion, which would move the line numbers), and hunks are never joined
#: over unchanged lines. The lines of context are the caller's to set.
DIFF_FORMAT_FLAGS = (
    "--no-ext-diff",
    "--no-textconv",
    "--no-color",
    "--src-prefix=a/",
    "--dst-prefix=b/",
    "--inter-hunk-context=0",
    SUBMODULE_POINTERS_ONLY,
)
#: Paths are printed as they are, not octal-escaped.
_PLAIN_PATHS = ("-c", "core.quotepath=false")
_NEW_FILE_LINE = re.compile(r"^\+\+\+ (?:b/)?(?P<path>.*?)\s*$")
_HUNK_HEADER = re.compile(
    r"^@@\s+-\d+(?:,(?P<old_count>\d+))?\s+\+(?P<start>\d+)(?:,(?P<count>\d+))?\s+@@"
)
_NO_FILE = "/dev/null"

type LineRange = tuple[int, int]


@dataclass(frozen=True)
class ChangedLines:
    """What a diff range changed: every path it lists, and the new-side ranges per path.

    ``ranges`` holds inclusive ``(first, last)`` line ranges. By default a path in
    ``paths`` with no entry in ``ranges`` has no hunk (a binary file, a mode change): it
    is wholly changed. Computed with ``added_only``, a listed path with no ranges may
    also be one whose hunks only delete, which has no added line.
    """

    paths: frozenset[str]
    ranges: dict[str, list[LineRange]] = field(default_factory=dict[str, list[LineRange]])


def parse_hunk_headers(diff_text: str, *, added_only: bool = False) -> dict[str, list[LineRange]]:
    """Read ``git diff -U0`` output into new-side inclusive ranges per path.

    A hunk that only deletes lines (count 0) gives ``(c, c + 1)``: the line before the
    deletion point and the one after. With ``added_only`` such a hunk adds no range, so
    the ranges are lines the diff added or changed and nothing else. Parsing is lenient:
    a missing count means 1, a ``\\ No newline`` line and the text after a header's
    closing ``@@`` are ignored.
    """
    ranges: dict[str, list[LineRange]] = {}
    current: str | None = None
    body_left = 0  # hunk body lines still to read: they may start with "+++ " or "--- "
    for line in diff_text.splitlines():
        if body_left > 0 and line[:1] in ("+", "-", " "):
            body_left -= 1
            continue
        if line.startswith("\\"):  # "\ No newline at end of file" belongs to the body
            continue
        body_left = 0
        if line.startswith("+++ "):
            match = _NEW_FILE_LINE.match(line)
            path = match.group("path") if match else ""
            current = None if not path or path == _NO_FILE else path
            continue
        if current is None:
            continue
        hunk = _HUNK_HEADER.match(line)
        if hunk is None:
            continue
        start = int(hunk.group("start"))
        count = 1 if hunk.group("count") is None else int(hunk.group("count"))
        old_count = 1 if hunk.group("old_count") is None else int(hunk.group("old_count"))
        body_left = count + old_count
        if count == 0 and added_only:
            continue
        span = (start, start + 1) if count == 0 else (start, start + count - 1)
        ranges.setdefault(current, []).append(span)
    return ranges


def _answered(
    done: subprocess.CompletedProcess[str] | None,
) -> TypeGuard[subprocess.CompletedProcess[str]]:
    """True when git ran and succeeded (``None``: it did not run; non-zero: it refused)."""
    return done is not None and done.returncode == 0


def compute_changed_lines(
    diff_range: str, cwd: str, exclude: Sequence[str] = (), *, added_only: bool = False
) -> ChangedLines | None:
    """The changed lines of ``diff_range``, or ``None`` when git could not answer.

    ``exclude`` adds ``-- . :!<path>`` pathspecs. The whole range passes none (D1: a
    changed file the template hides from the reviewer is still changed); a round range
    passes the reviews directory (D5). ``added_only`` leaves deletion-only hunks out of
    the ranges (387 D3); ``paths`` still lists their files.
    """
    pathspec = ["--", ".", *(f":!{path}" for path in exclude)] if exclude else []
    hunks = run_git([*_PLAIN_PATHS, "diff", "-U0", *DIFF_FORMAT_FLAGS, diff_range, *pathspec], cwd=cwd)
    names = run_git(
        [*_PLAIN_PATHS, "diff", "--name-only", "--no-ext-diff", "--no-color", diff_range, *pathspec],
        cwd=cwd,
    )
    if not _answered(hunks) or not _answered(names):
        _logger.debug("git diff of %r could not be read for changed lines", diff_range)
        return None
    listed = frozenset(line.strip() for line in names.stdout.splitlines() if line.strip())
    return ChangedLines(paths=listed, ranges=parse_hunk_headers(hunks.stdout, added_only=added_only))


def round_exclusions() -> tuple[str, ...]:
    """Pathspecs every round measurement leaves out: the reviews directory (D5).

    Relative to the ``cwd`` git runs in, which is where a pipeline review saves its file.
    """
    return (str(REVIEWS_DIR),)


def range_end(diff_range: str) -> str | None:
    """The right-hand ref of ``a..b`` or ``a...b``; ``None`` for a range with no end."""
    separator = "..." if "..." in diff_range else ".."
    _, found, end = diff_range.partition(separator)
    return (end.strip() or None) if found else None
