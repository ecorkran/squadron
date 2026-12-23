"""Review threads and review posts over GitHub's responses (387 D7).

Split out of ``github_cli.py`` (already past the size guideline): shaping the thread
listing and the review request is a different job from issuing a call. Nothing here
runs a process.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from typing import Any, cast

from squadron.codehost.github_parse import dig_list
from squadron.codehost.models import ReviewThread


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
    """The threads whose first comment's raw body **starts with** ``marker``, any author."""
    return [
        thread for page in pages for thread in to_review_threads(page) if thread.body.startswith(marker)
    ]
