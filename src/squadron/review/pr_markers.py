"""The hidden markers squadron writes on a pull request, and the finding id (387 D4, D5, D12).

Pure functions: no host, no filesystem. Nothing here imports ``codehost`` or ``pr_comment``,
so the thread modules built on it stay free of the host's models.
``docs/PR-MARKERS.md`` is the contract; this module is its one implementation.
"""

from __future__ import annotations

import hashlib
import re
from dataclasses import dataclass

from squadron.review.models import Verdict

#: The only place each marker's shape is written. Neither contains 384's summary prefix
#: (``pr_comment.MARKER_PREFIX``), so one kind never matches another's discovery.
THREAD_MARKER_PREFIX = "<!-- squadron-finding:"
REVIEWED_MARKER_PREFIX = "<!-- squadron-reviewed:"

_MARKER_CLOSE = "-->"
_FINDING_ID_LENGTH = 12
#: Joins a path and a summary before hashing. A newline cannot occur in a path, so
#: ``("a", "b c")`` and ``("a b", "c")`` hash differently.
_ID_SEPARATOR = "\n"
_WHITESPACE_RUN = re.compile(r"\s+")


def neutralize_marker(text: str) -> str:
    """Break any occurrence of the comment opener so composed content can
    never contain a second marker (384 D4).

    A zero-width space inside the opener defeats the substring match
    ``find_marked_comments`` performs, without altering how the text renders.
    """
    return text.replace("<!--", "<\u200b!--")


@dataclass(frozen=True)
class ThreadMarker:
    """A parsed thread marker."""

    pr_key: str
    sha: str
    finding_id: str


@dataclass(frozen=True)
class ReviewedMarker:
    """A parsed reviewed marker."""

    pr_key: str
    sha: str
    #: ``None`` on a marker written by 0.26.0, which did not record it. Not "clean".
    verdict: str | None


def thread_marker_query(pr_key: str) -> str:
    """The marker up to and including the space after the key (D4).

    The trailing space keeps PR #4 from matching a thread of PR #42.
    """
    return f"{THREAD_MARKER_PREFIX} {pr_key} "


def thread_marker(pr_key: str, sha: str, finding_id: str) -> str:
    """The first line of a thread's first comment."""
    return f"{thread_marker_query(pr_key)}sha={sha} id={finding_id} {_MARKER_CLOSE}"


def reviewed_marker(pr_key: str, sha: str, verdict: Verdict) -> str:
    """The summary's hidden last line: the reviewed head and how the review came out (D12).

    Written only once every thread is posted, so a reader never takes a head for
    reviewed while its threads are missing.
    """
    return f"{REVIEWED_MARKER_PREFIX} {pr_key} sha={sha} verdict={verdict.value} {_MARKER_CLOSE}"


def _fields(line: str, prefix: str) -> tuple[str, dict[str, str]] | None:
    """The key and ``name=value`` fields of a one-line marker, or ``None``.

    Lenient about spacing; unknown names are returned for the caller to ignore.
    """
    stripped = line.strip()
    if not stripped.startswith(prefix):
        return None
    inner = stripped[len(prefix) :]
    if inner.endswith(_MARKER_CLOSE):
        inner = inner[: -len(_MARKER_CLOSE)]
    parts = _WHITESPACE_RUN.split(inner.strip())
    if not parts or not parts[0]:
        return None
    fields: dict[str, str] = {}
    for part in parts[1:]:
        name, found, value = part.partition("=")
        if found and name:
            fields[name] = value
    return parts[0], fields


def parse_thread_marker(body: str) -> ThreadMarker | None:
    """The thread marker on the **first line** of ``body``, or ``None``.

    A marker quoted later in the body is not one (D4). A missing ``sha`` or ``id`` is
    ``None``: a marker that cannot say what it is about is not used.
    """
    first_line = body.split("\n", 1)[0]
    parsed = _fields(first_line, THREAD_MARKER_PREFIX)
    if parsed is None:
        return None
    key, fields = parsed
    sha, found_id = fields.get("sha"), fields.get("id")
    if not sha or not found_id:
        return None
    return ThreadMarker(pr_key=key, sha=sha, finding_id=found_id)


def parse_reviewed_marker(line: str) -> ReviewedMarker | None:
    """The reviewed marker in ``line``, or ``None``. 388 reads this to tell a reviewed head."""
    parsed = _fields(line, REVIEWED_MARKER_PREFIX)
    if parsed is None:
        return None
    key, fields = parsed
    sha = fields.get("sha")
    if not sha:
        return None
    return ReviewedMarker(pr_key=key, sha=sha, verdict=fields.get("verdict") or None)


def finding_id(path: str, summary: str) -> str:
    """A finding's stable id: 12 hex characters over its path and normalized summary (D5).

    Not the run's ``F001`` number, the line, or the category: each changes between runs
    for the same problem.
    """
    normalized = _WHITESPACE_RUN.sub(" ", summary.lower()).strip()
    digest = hashlib.sha256(f"{path}{_ID_SEPARATOR}{normalized}".encode()).hexdigest()
    return digest[:_FINDING_ID_LENGTH]
