"""Scaffolding for the ``sq review pr --post --inline`` CLI tests (387).

The scripted repository's diff adds ``src/a.py:1`` and nothing else. ``read_script`` holds
the four reads after resolution (identity, summary discovery, live head, threads), in the
order the post path makes them; the writes follow.
"""

from __future__ import annotations

import json
from typing import Any

from squadron.review.models import ReviewFinding, Severity
from squadron.review.pr_markers import finding_id, thread_marker
from tests.cli.pr_post_support import (
    HEAD_SHA,
    MARKER,
    RECORD,
    Script,
    arm,
    comment,
    comments_page,
    fixture,
    ok,
    post_result,
    pr_resolve_payload,
    resolve_script,
    runner_of,
)
from tests.codehost.fake_runner import RecordedCall

OPERATOR = "ecorkran"
SUMMARY_COMMENT_URL = "https://example/c1"


def finding(
    title: str,
    location: str | None,
    severity: Severity = Severity.CONCERN,
    description: str = "Because.",
) -> ReviewFinding:
    return ReviewFinding(
        severity=severity,
        title=title,
        description=description,
        category="logic",
        location=location,
    )


def threads_page(*nodes: dict[str, Any]) -> str:
    """One ``reviewThreads`` page, as the GraphQL read returns it."""
    connection = {"pageInfo": {"hasNextPage": False, "endCursor": None}, "nodes": list(nodes)}
    return json.dumps({"data": {"repository": {"pullRequest": {"reviewThreads": connection}}}})


def marked_body(summary: str, *, path: str = "src/a.py", sha: str = HEAD_SHA) -> str:
    """The first comment of a thread squadron posted for the finding titled ``summary``."""
    return f"{thread_marker(RECORD.key, sha, finding_id(path, summary))}\n**[concern]** body"


def thread_node(
    body: str,
    *,
    author: str = OPERATOR,
    path: str = "src/a.py",
    line: int | None = 1,
    resolved: bool = False,
    outdated: bool = False,
    thread_id: str = "PRRT_1",
) -> dict[str, Any]:
    """One thread node: the host's ``line`` is null for an outdated thread."""
    return {
        "id": thread_id,
        "isResolved": resolved,
        "isOutdated": outdated,
        "comments": {
            "nodes": [
                {
                    "path": path,
                    "line": None if outdated else line,
                    "author": {"login": author},
                    "body": body,
                    "url": f"https://example/{thread_id}",
                }
            ]
        },
    }


def read_script(
    *, threads: str | None = None, live_head: str = HEAD_SHA, summaries: str | None = None
) -> Script:
    """The four reads after resolution; the second graphql is the live head, the third threads."""
    return [
        (["gh", "api", "graphql", "-f"], ok(fixture("viewer.json"))),
        (["gh", "api", "--paginate"], ok(summaries if summaries is not None else comments_page())),
        (["gh", "api", "graphql"], ok(pr_resolve_payload(live_head))),
        (["gh", "api", "graphql"], ok(threads if threads is not None else threads_page())),
    ]


def summary_write() -> Script:
    return [
        (
            ["gh", "api", "-X", "POST"],
            ok(post_result({"id": 1, "html_url": SUMMARY_COMMENT_URL})),
        )
    ]


def review_write(payload: str | None = None) -> Script:
    return [(["gh", "api", "-X", "POST"], ok(payload or fixture("review-post.json")))]


def summary_update() -> Script:
    """The second summary write, adding the reviewed marker once the threads are up."""
    return [(["gh", "api", "-X", "PATCH"], ok(post_result({"id": 1, "html_url": SUMMARY_COMMENT_URL})))]


def write_script() -> Script:
    """The summary write alone: what a run with no new threads does."""
    return summary_write()


def arm_reads(patched_host: dict[str, object], *tail: tuple[list[str], Any]) -> None:
    arm(patched_host, *read_script(), *tail)


def existing_summary() -> str:
    """The operator's earlier summary comment, which a second run updates in place."""
    return comments_page(
        comment(7, OPERATOR, f"{MARKER}\nold summary", "2026-04-01T00:00:00Z"),
    )


def summary_calls(patched_host: dict[str, object]) -> list[RecordedCall]:
    """The writes that are not the review post: the summary create or update."""
    return [
        c for c in runner_of(patched_host).write_calls() if "pulls/83/reviews" not in " ".join(c.argv)
    ]


def review_calls(patched_host: dict[str, object]) -> list[RecordedCall]:
    return [c for c in runner_of(patched_host).write_calls() if "pulls/83/reviews" in " ".join(c.argv)]


def posted_summary(patched_host: dict[str, object]) -> str:
    """The summary as the run left it: the last write of it."""
    calls = summary_calls(patched_host)
    assert calls, "no summary write recorded"
    return json.loads(calls[-1].stdin or "{}")["body"]


def review_payload_of(patched_host: dict[str, object]) -> dict[str, Any]:
    calls = review_calls(patched_host)
    assert len(calls) == 1, f"expected one review post, saw {len(calls)}"
    return json.loads(calls[0].stdin or "{}")


def arm_from(patched_host: dict[str, object], *tail: tuple[list[str], Any]) -> None:
    """The script of a ``--from`` run: resolution without the discussions query, then the reads.

    A run with ``--from`` never assembles the PR prompt, so an unscripted discussions call
    must fail the test; leaving that query in the script would also let it answer the
    live-head read.
    """
    holder = patched_host["script_holder"]
    holder["script"] = [*resolve_script()[:-1], *read_script(), *tail]  # type: ignore[index]
