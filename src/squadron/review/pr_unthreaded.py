"""The summary's hidden list of concerns that got no thread (387 D15, 390 D7).

Pure functions. A tool that answers reviews reads threads, so a concern with no thread
would never reach it; this block carries them in a form it can read without parsing the
visible text.

Without a sort the list is chosen by severity. With one it is chosen by the judge's answer:
what blocks or is worth fixing and has no thread, and every Block that already has one, whose
thread may still say that it does not block.
"""

from __future__ import annotations

import json
from dataclasses import dataclass

from squadron.review.finding_sort import FindingSort, SortAnswer
from squadron.review.models import Severity, StructuredFinding
from squadron.review.pr_thread_placement import SummaryOnlyReason
from squadron.review.pr_threads import ThreadPlan

#: A finding's description is cut to this many characters in the block (D15).
UNTHREADED_DESCRIPTION_MAX_CHARS = 600

UNTHREADED_MARKER_PREFIX = "<!-- squadron-unthreaded:"
#: The reason of a Block that has a thread from an earlier post. Not a ``SummaryOnlyReason``:
#: the finding does have a thread.
ALREADY_POSTED_REASON = "already-posted"
_CLOSE = "-->"
#: Only these reasons are listed: a note or a pass never is (D15).
_LISTED_REASONS = frozenset(
    {SummaryOnlyReason.NO_LOCATION, SummaryOnlyReason.NO_LINE, SummaryOnlyReason.OUTSIDE_DIFF}
)
#: Most severe first when the budget cannot hold every entry.
_SEVERITY_RANK = (Severity.FAIL, Severity.CONCERN)


class UnthreadedBudgetError(ValueError):
    """Even the block with no entries does not fit the room the summary has left."""


@dataclass(frozen=True)
class _Entry:
    """One listed finding. ``blocks`` is ``None``, and not written, without a sort."""

    finding: StructuredFinding
    finding_id: str
    reason: str
    blocks: bool | None = None


def _entry_json(entry: _Entry) -> str:
    finding = entry.finding
    description = finding.description
    cut = description[:UNTHREADED_DESCRIPTION_MAX_CHARS]
    fields: dict[str, object] = {
        "id": entry.finding_id,
        "severity": finding.severity,
        "category": finding.category,
        "summary": finding.summary,
        "location": finding.location,
        "reason": entry.reason,
        "description": cut,
        "description_truncated": len(cut) < len(description),
    }
    if entry.blocks is not None:
        fields["blocks"] = entry.blocks
    return json.dumps(fields, separators=(",", ":"))


def _escape_angle_brackets(text: str) -> str:
    """So no string can close the comment or hold a second marker."""
    return text.replace("<", "\\u003c").replace(">", "\\u003e")


def _render(pr_key: str, sha: str, entries: list[str], omitted: int) -> str:
    first = f"{UNTHREADED_MARKER_PREFIX} {pr_key} sha={sha}"
    if omitted:
        first += f" omitted={omitted}"
    array = _escape_angle_brackets("[" + ",".join(entries) + "]")
    return "\n".join([first, array, _CLOSE])


def _by_severity(plan: ThreadPlan) -> list[_Entry]:
    """The entries without a sort: fails first, then concerns, plan order within each."""
    eligible = [
        _Entry(entry.finding, entry.finding_id, entry.reason.value)
        for entry in plan.summary_only
        if entry.reason in _LISTED_REASONS and entry.finding.level in _SEVERITY_RANK
    ]
    return sorted(eligible, key=lambda entry: _SEVERITY_RANK.index(entry.finding.level))


def _by_answer(plan: ThreadPlan, sort: FindingSort) -> list[_Entry]:
    """The entries of a sorted review: Blocks with no thread, Blocks with one, then Fixes."""
    without_thread: dict[SortAnswer | None, list[_Entry]] = {}
    for entry in plan.summary_only:
        answer = sort.treated_as(entry.finding.id)
        listed = _Entry(
            entry.finding, entry.finding_id, entry.reason.value, blocks=answer is SortAnswer.BLOCK
        )
        without_thread.setdefault(answer, []).append(listed)
    with_thread = [
        _Entry(entry.finding, entry.finding_id, ALREADY_POSTED_REASON, blocks=True)
        for entry in plan.already_posted
        if sort.treated_as(entry.finding.id) is SortAnswer.BLOCK
    ]
    blocks = without_thread.get(SortAnswer.BLOCK, [])
    return [*blocks, *with_thread, *without_thread.get(SortAnswer.FIX, [])]


def unthreaded_block(
    pr_key: str, sha: str, plan: ThreadPlan, budget: int, sort: FindingSort | None = None
) -> str | None:
    """The hidden block, never longer than ``budget`` characters; ``None`` when empty.

    Entries are added until the next would not fit; the first line then ends
    `` omitted={count}``. Raises ``UnthreadedBudgetError`` when even the empty block
    (with that suffix) exceeds ``budget``, never dropping entries silently.
    """
    listed = _by_severity(plan) if sort is None else _by_answer(plan, sort)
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
