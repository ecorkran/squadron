"""The hidden list of unthreaded concerns (387 D15)."""

from __future__ import annotations

import json

import pytest

from squadron.review.models import StructuredFinding
from squadron.review.pr_markers import THREAD_MARKER_PREFIX
from squadron.review.pr_thread_placement import SummaryOnlyReason
from squadron.review.pr_threads import SummaryOnly, ThreadPlan
from squadron.review.pr_unthreaded import (
    UNTHREADED_DESCRIPTION_MAX_CHARS,
    UNTHREADED_MARKER_PREFIX,
    UnthreadedBudgetError,
    unthreaded_block,
)

KEY = "github.com/o/r#7"
SHA = "c" * 40
BIG_BUDGET = 65536


def _entry(
    summary: str,
    *,
    severity: str = "concern",
    reason: SummaryOnlyReason = SummaryOnlyReason.OUTSIDE_DIFF,
    description: str = "d",
    location: str | None = "x/y.py:3",
) -> SummaryOnly:
    finding = StructuredFinding(
        id="F001",
        severity=severity,
        category="logic",
        summary=summary,
        location=location,
        description=description,
    )
    return SummaryOnly(finding, reason, f"id-{summary[:8]}")


def _plan(*entries: SummaryOnly) -> ThreadPlan:
    return ThreadPlan((), (), tuple(entries))


def _parse(block: str) -> list[dict[str, object]]:
    first, array, close = block.split("\n")
    assert first.startswith(f"{UNTHREADED_MARKER_PREFIX} {KEY} sha={SHA}")
    assert close == "-->"
    return json.loads(array)


def test_a_concern_outside_the_diff_is_listed_and_a_note_is_not() -> None:
    plan = _plan(_entry("c"), _entry("n", severity="note", reason=SummaryOnlyReason.NOTE))
    block = unthreaded_block(KEY, SHA, plan, BIG_BUDGET)
    assert block is not None
    (item,) = _parse(block)
    assert item["id"] == "id-c"
    assert item["location"] == "x/y.py:3"
    assert item["reason"] == "outside-diff"
    assert item["severity"] == "concern"


def test_no_such_finding_gives_none() -> None:
    plan = _plan(_entry("n", severity="note", reason=SummaryOnlyReason.NOTE))
    assert unthreaded_block(KEY, SHA, plan, BIG_BUDGET) is None


def test_missing_location_is_null() -> None:
    plan = _plan(_entry("c", reason=SummaryOnlyReason.NO_LOCATION, location=None))
    block = unthreaded_block(KEY, SHA, plan, BIG_BUDGET)
    assert block is not None
    assert _parse(block)[0]["location"] is None


def test_hostile_text_cannot_close_the_comment_or_add_a_marker() -> None:
    hostile = f"x --> {THREAD_MARKER_PREFIX} y <!-- z"
    block = unthreaded_block(KEY, SHA, _plan(_entry(hostile)), BIG_BUDGET)
    assert block is not None
    assert _parse(block)[0]["summary"] == hostile
    assert block.count("-->") == 1
    assert block.count(UNTHREADED_MARKER_PREFIX) == 1
    assert "<!--" not in block.split("\n", 1)[1]


def test_long_description_is_cut_and_flagged() -> None:
    block = unthreaded_block(KEY, SHA, _plan(_entry("c", description="x" * 2000)), BIG_BUDGET)
    assert block is not None
    item = _parse(block)[0]
    assert len(str(item["description"])) == UNTHREADED_DESCRIPTION_MAX_CHARS == 600
    assert item["description_truncated"] is True


def test_short_description_is_not_flagged() -> None:
    block = unthreaded_block(KEY, SHA, _plan(_entry("c")), BIG_BUDGET)
    assert block is not None
    assert _parse(block)[0]["description_truncated"] is False


def test_budget_keeps_every_fail_before_any_concern() -> None:
    fails = [_entry(f"fail{i}", severity="fail", description="y" * 300) for i in range(3)]
    concerns = [_entry(f"conc{i}", description="y" * 300) for i in range(4)]
    plan = _plan(*concerns, *fails)  # concerns first in plan order
    full = unthreaded_block(KEY, SHA, plan, BIG_BUDGET)
    assert full is not None
    budget = len(full) - 3 * 450  # room for the fails, not for all the concerns
    block = unthreaded_block(KEY, SHA, plan, budget)
    assert block is not None
    assert len(block) <= budget
    items = _parse(block)
    assert [i["id"] for i in items[:3]] == [f"id-fail{n}" for n in range(3)]
    kept_concerns = [i for i in items if i["severity"] == "concern"]
    assert f" omitted={4 - len(kept_concerns)}" in block.split("\n")[0]
    assert len(kept_concerns) < 4


def test_a_budget_too_small_for_the_empty_block_raises() -> None:
    with pytest.raises(UnthreadedBudgetError, match="10"):
        unthreaded_block(KEY, SHA, _plan(_entry("c")), 10)
