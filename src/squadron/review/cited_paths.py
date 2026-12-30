"""What a finding's location says, and whether it is real (slices 904 and 917).

How a location is read is one rule for the whole review domain: the parser, the command
review, the round rules and the findings gate all use this module.
"""

from __future__ import annotations

import logging
import re
from pathlib import Path

from squadron.review.models import ReviewFinding

logger = logging.getLogger(__name__)

# Sentinel for findings whose location cannot be determined or
# is reported as a non-specific placeholder by the model.
UNVERIFIED_LOCATION = "unverified"

# Captures the path portion of a location value: everything up to (but not
# including) the first ':', '#', whitespace, or end of string. Used by
# diff-membership and path-existence checks. Stopping at whitespace drops
# trailing prose annotations models sometimes append (e.g. "foo.py (and
# related)"), which is never a valid path character on any target platform.
# Returns None for UNVERIFIED_LOCATION callers (handled by guard at the call
# site) and for any value that does not look like a path (e.g. starts with
# '<' from leftover prompt examples).
_LOCATION_PATH_RE = re.compile(r"^([^:#<>\s][^:#\s]*)")


def location_path(location: str) -> str | None:
    """Extract the path portion of a finding's location string.

    Returns the substring before the first ':' or '#' (e.g. 'src/foo.py'
    from 'src/foo.py:42' or 'src/foo.py#sym'). Returns None for the
    UNVERIFIED_LOCATION sentinel and for values that do not begin with a
    plausible path character.

    Public because how a finding location is read is a review-domain concept:
    consumers outside this module (the findings-addressed gate) need the same
    answer, and a second implementation would drift from this one.
    """
    if location == UNVERIFIED_LOCATION:
        return None
    match = _LOCATION_PATH_RE.match(location)
    if match is None:
        return None
    return match.group(1).strip() or None


# The line portion of a location: ':42' or ':42-50' immediately after the path.
# A '#symbol' anchor names no line, and neither does a bare path.
_LOCATION_LINE_RE = re.compile(r"^[^:#<>\s][^:#\s]*:(\d+)(?:-(\d+))?(?:\s|$)")


def location_span(location: str) -> tuple[int, int] | None:
    """The first and last line a location cites, or None when it cites none.

    ``path:42`` yields ``(42, 42)`` and ``path:42-50`` yields ``(42, 50)``. A
    ``path#symbol`` anchor, a bare ``path``, and the UNVERIFIED_LOCATION sentinel
    are whole-file citations and yield None.
    """
    if location == UNVERIFIED_LOCATION:
        return None
    match = _LOCATION_LINE_RE.match(location)
    if match is None:
        return None
    first = int(match.group(1))
    return first, int(match.group(2) or first)


def location_line(location: str) -> int | None:
    """The last line number a location cites, or None when it cites none.

    ``path:42`` yields 42 and ``path:42-50`` yields 50 — the last cited line
    is the one that must exist for the range to be real.

    A sibling of :func:`location_path`, which is unchanged: the
    findings-addressed gate depends on its exact contract.
    """
    span = location_span(location)
    return None if span is None else span[1]


def _resolve_under(root: Path, path: str) -> Path | None:
    """The resolved path *path* names under *root*, or None if nothing does.

    A review model is given document *content*, not repository paths, so it
    cites documents the only way it can — by bare filename (e.g.
    ``172-tasks.foo.md``). Those live in a subdirectory of the document root
    (``tasks/``, ``slices/``, ``reviews/``, …), so an exact ``root / path``
    join misses them and the check fires on findings that cite real files.

    Multi-segment paths are treated as root-relative and joined exactly:
    a model that supplies a directory is taken at its word. Only a bare
    filename triggers the search, and only its basename is matched — an
    invented filename still resolves nowhere, so the hallucination defense
    this check exists for is preserved.
    """
    direct = root / path
    if direct.exists():
        return direct
    # Only bare filenames get the search; a cited directory is honored as given.
    if "/" in path or "\\" in path:
        return None
    return next(iter(root.rglob(path)), None)


#: Largest file the line-bounds check will read. A citation into something
#: bigger is left unverified rather than streaming an arbitrary blob on the
#: parse path — the check is a cheap sanity test, not an indexing pass.
_MAX_LINE_CHECK_BYTES = 4 * 1024 * 1024

_OUTSIDE_ROOT_REASON = "resolves outside the review root"
_IS_DIRECTORY_REASON = "is a directory, not a file"
_TOO_LARGE_REASON = f"is larger than the {_MAX_LINE_CHECK_BYTES}-byte line-check limit"
_UNREADABLE_REASON = "could not be read"


def _count_lines(root: Path, resolved: Path) -> tuple[int | None, str | None]:
    """Count the lines in *resolved*, or say why the count could not be taken.

    Returns ``(count, None)`` on success and ``(None, reason)`` otherwise.
    Deliberately does not log: it has no finding identifier, and every WARNING
    on this path must name the finding it concerns. The caller iterating
    findings owns the message.

    Containment is checked before the file is ever opened, so a ``../``
    citation cannot make the parser read outside the review root. Lines are
    counted from raw bytes, so no decode can fail on a file that happens not
    to be UTF-8; a final unterminated line still counts.
    """
    try:
        real_root = root.resolve()
        real_path = resolved.resolve()
    except OSError:
        return None, _UNREADABLE_REASON

    if not real_path.is_relative_to(real_root):
        return None, _OUTSIDE_ROOT_REASON

    try:
        stat = real_path.stat()
    except OSError:
        return None, _UNREADABLE_REASON
    if real_path.is_dir():
        return None, _IS_DIRECTORY_REASON
    if stat.st_size > _MAX_LINE_CHECK_BYTES:
        return None, _TOO_LARGE_REASON

    newlines = 0
    last_byte = b""
    try:
        with real_path.open("rb") as handle:
            while chunk := handle.read(65536):
                newlines += chunk.count(b"\n")
                last_byte = chunk[-1:]
    except OSError:
        return None, _UNREADABLE_REASON

    if last_byte and last_byte != b"\n":
        newlines += 1  # a final line with no trailing newline still exists
    return newlines, None


def check_cited_paths(
    findings: list[ReviewFinding],
    cwd: Path,
    *,
    template_name: str,
) -> None:
    """Check each finding's cited path exists, and its cited line is in bounds.

    One pass, because resolving a citation is the expensive part: a bare
    filename — which is how a model cites a document, having been given content
    rather than paths — falls back to ``rglob`` over the whole review root, and
    a hallucinated name walks the tree to exhaustion. Two passes meant two full
    walks per phantom citation, on the parse path the pipeline awaits.

    Existence is a WARNING only, as it has always been. The line check also
    records its result on the finding (``location_verified``): a line past the
    end of a file is the deterministic signature of a hallucinated citation,
    and a WARNING alone was ignored on every #91 phantom.
    """
    for index, finding in enumerate(findings, start=1):
        if finding.location is None:
            continue
        path = location_path(finding.location)
        if path is None:
            continue

        resolved = _resolve_under(cwd, path)
        if resolved is None:
            logger.warning(
                "Finding F%03d (%r) in %s review cites %r which does not "
                "exist on disk (relative to %s).",
                index,
                finding.title,
                template_name,
                path,
                cwd,
            )
            # Verifiably absent. Only meaningful for a line-bearing citation:
            # a whole-file citation of a missing file is already covered by the
            # WARNING above, and location_verified speaks about the line.
            if location_line(finding.location) is not None:
                finding.location_verified = False
            continue

        span = location_span(finding.location)
        if span is None:
            continue  # whole-file citation: nothing to bounds-check
        first, line = span

        count, reason = _count_lines(cwd, resolved)
        if count is None:
            logger.warning(
                "Finding F%03d (%r) in %s review cites %r, but its line count "
                "could not be taken: the file %s. Location left unverified.",
                index,
                finding.title,
                template_name,
                finding.location,
                reason,
            )
            continue

        # A range that starts in the file and ends one line past it is a "to end of file"
        # span counted as newlines + 1: sloppy, not a phantom citation (#196).
        if line > count and not (first <= count and line == count + 1):
            logger.warning(
                "Finding F%03d (%r) in %s review cites line %d of %r, which has only %d line(s).",
                index,
                finding.title,
                template_name,
                line,
                path,
                count,
            )
            finding.location_verified = False
        else:
            finding.location_verified = True
