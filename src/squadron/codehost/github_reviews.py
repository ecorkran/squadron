"""Review threads and review posts over GitHub's responses (387 D7).

Split out of ``github_cli.py`` (already past the size guideline): shaping the thread
listing and the review request is a different job from issuing a call. Nothing here
runs a process.
"""

from __future__ import annotations

import json
from collections.abc import Mapping, Sequence
from typing import Any, cast

from squadron.codehost.errors import HostRequestRejectedError, ReviewPostRejectedError
from squadron.codehost.github_parse import dig_list, error_entry_text
from squadron.codehost.models import ReviewThread, ThreadDraft

#: The status a refused review post carries (D9).
REVIEW_REJECTED_STATUS = 422

#: D9's remedy: the two causes a re-run cannot fix.
REVIEW_REJECTED_HINT = (
    "A pending review of yours on this pull request must be submitted or discarded on "
    "the host first. A line the host refuses is not fixed by running again: post "
    "without --inline."
)


def _nested_str(node: Mapping[str, Any], key: str, inner: str) -> str:
    value = node.get(key)
    if not isinstance(value, dict):
        return ""
    return str(cast(Mapping[str, Any], value).get(inner) or "")


def to_review_threads(page: Mapping[str, Any]) -> list[ReviewThread]:
    """Every thread of one ``reviewThreads`` page, with its first comment's fields.

    ``line`` is ``None`` when the thread is outdated or the host sends ``null``. A thread
    with no comment is skipped: it has no body to carry a marker.
    """
    threads: list[ReviewThread] = []
    for node in dig_list(page, ("nodes",)):
        comments = dig_list(node, ("comments", "nodes"))
        if not comments:
            continue
        first = comments[0]
        outdated = bool(node.get("isOutdated"))
        raw_line = first.get("line")
        threads.append(
            ReviewThread(
                id=str(node.get("id") or ""),
                path=str(first.get("path") or ""),
                line=None if outdated or raw_line is None else int(raw_line),
                resolved=bool(node.get("isResolved")),
                outdated=outdated,
                author_login=_nested_str(first, "author", "login"),
                body=str(first.get("body") or ""),
                url=str(first.get("url") or ""),
            )
        )
    return threads


def marked_threads(pages: Sequence[Mapping[str, Any]], marker: str) -> list[ReviewThread]:
    """The threads whose first comment's raw body **starts with** ``marker``, any author.

    Letter case is ignored, as in ``find_marked_comments``.
    """
    wanted = marker.casefold()
    return [
        thread
        for page in pages
        for thread in to_review_threads(page)
        if thread.body.casefold().startswith(wanted)
    ]


def review_payload(commit_sha: str, body: str, threads: Sequence[ThreadDraft]) -> str:
    """The JSON body of a comment-type review with one line comment per thread (D7)."""
    return json.dumps(
        {
            "commit_id": commit_sha,
            "event": "COMMENT",
            "body": body,
            "comments": [
                {"path": t.path, "line": t.line, "side": "RIGHT", "body": t.body} for t in threads
            ],
        }
    )


def review_rejection(error: HostRequestRejectedError, stdout: str) -> ReviewPostRejectedError:
    """A refused review post as ``ReviewPostRejectedError``, with each ``errors[]`` entry.

    The classified error keeps only the host's top-level message ("Validation Failed"); the
    entries that say which line or state was refused are read from ``stdout`` here.
    """
    entries: list[str] = []
    try:
        parsed = json.loads(stdout)
    except json.JSONDecodeError:
        # Not JSON: gh wrote prose, so there are no entries to read and the host's
        # message alone is reported.
        parsed = None
    if isinstance(parsed, dict):
        raw = cast(dict[str, Any], parsed).get("errors")
        if isinstance(raw, list):
            entries = [error_entry_text(entry) for entry in cast(list[object], raw)]
    return ReviewPostRejectedError(str(error), entries, fix_hint=REVIEW_REJECTED_HINT)
