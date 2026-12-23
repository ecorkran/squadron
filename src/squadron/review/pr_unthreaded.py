"""The summary's hidden list of concerns that got no thread (387 D15).

Pure functions. A tool that answers reviews reads threads, so a concern with no thread
would never reach it; this block carries them in a form it can read without parsing the
visible text.
"""

from __future__ import annotations

import json

from squadron.review.models import Severity
from squadron.review.pr_thread_placement import SummaryOnlyReason
from squadron.review.pr_threads import SummaryOnly, ThreadPlan

#: A finding's description is cut to this many characters in the block (D15).
UNTHREADED_DESCRIPTION_MAX_CHARS = 600

UNTHREADED_MARKER_PREFIX = "<!-- squadron-unthreaded:"
_CLOSE = "-->"
#: Only these reasons are listed: a note or a pass never is (D15).
_LISTED_REASONS = frozenset(
    {SummaryOnlyReason.NO_LOCATION, SummaryOnlyReason.NO_LINE, SummaryOnlyReason.OUTSIDE_DIFF}
)
#: Most severe first when the budget cannot hold every entry.
_SEVERITY_RANK = (Severity.FAIL, Severity.CONCERN)


class UnthreadedBudgetError(ValueError):
    """Even the block with no entries does not fit the room the summary has left."""


def _entry_json(entry: SummaryOnly) -> str:
    finding = entry.finding
    description = finding.description
    cut = description[:UNTHREADED_DESCRIPTION_MAX_CHARS]
    return json.dumps(
        {
            "id": entry.finding_id,
            "severity": finding.severity,
            "category": finding.category,
            "summary": finding.summary,
            "location": finding.location,
            "reason": entry.reason.value,
            "description": cut,
            "description_truncated": len(cut) < len(description),
        },
        separators=(",", ":"),
    )


def _escape_angle_brackets(text: str) -> str:
    """So no string can close the comment or hold a second marker."""
    return text.replace("<", "\\u003c").replace(">", "\\u003e")


def _render(pr_key: str, sha: str, entries: list[str], omitted: int) -> str:
    first = f"{UNTHREADED_MARKER_PREFIX} {pr_key} sha={sha}"
    if omitted:
        first += f" omitted={omitted}"
    array = _escape_angle_brackets("[" + ",".join(entries) + "]")
    return "\n".join([first, array, _CLOSE])


def _listed(plan: ThreadPlan) -> list[SummaryOnly]:
    """The entries the block lists: fails first, then concerns, plan order within each."""
    eligible = [
        entry
        for entry in plan.summary_only
        if entry.reason in _LISTED_REASONS and entry.finding.level in _SEVERITY_RANK
    ]
    return sorted(eligible, key=lambda entry: _SEVERITY_RANK.index(entry.finding.level))


def unthreaded_block(pr_key: str, sha: str, plan: ThreadPlan, budget: int) -> str | None:
    """The hidden block, never longer than ``budget`` characters; ``None`` when empty.

    Entries are added until the next would not fit; the first line then ends
    `` omitted={count}``. Raises ``UnthreadedBudgetError`` when even the empty block
    (with that suffix) exceeds ``budget``, never dropping entries silently.
    """
    listed = _listed(plan)
    if not listed:
        return None
    texts = [_entry_json(entry) for entry in listed]
    total = len(texts)
    block = _render(pr_key, sha, [], total)
    if len(block) > budget:
        raise UnthreadedBudgetError(
            f"the unthreaded-concerns block needs {len(block)} characters but only "
            f"{budget} are left in the summary comment"
        )
    for kept in range(1, total + 1):
        candidate = _render(pr_key, sha, texts[:kept], total - kept)
        if len(candidate) > budget:
            break
        block = candidate
    return block
