"""The hidden list of unthreaded concerns (387 D15)."""

from __future__ import annotations

import json

import pytest

from squadron.review.finding_sort import FindingSort, SortAnswer, SortDecision
from squadron.review.models import StructuredFinding
from squadron.review.pr_markers import THREAD_MARKER_PREFIX
from squadron.review.pr_thread_placement import SummaryOnlyReason
from squadron.review.pr_threads import AlreadyPosted, SummaryOnly, ThreadPlan, plan_threads
from squadron.review.pr_unthreaded import (
    ALREADY_POSTED_REASON,
    UNTHREADED_DESCRIPTION_MAX_CHARS,
    UNTHREADED_MARKER_PREFIX,
    UnthreadedBudgetError,
    unthreaded_block,
)
from squadron.review.rounds.changed_lines import ChangedLines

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


# --- a sorted review (390 D7) ------------------------------------------------------------


def _finding(
    finding_id: str, severity: str = "concern", location: str = "x/y.py:3"
) -> StructuredFinding:
    return StructuredFinding(
        id=finding_id,
        severity=severity,
        category="logic",
        summary=f"summary of {finding_id}",
        location=location,
        description="d",
    )


def _outside(finding: StructuredFinding) -> SummaryOnly:
    return SummaryOnly(finding, SummaryOnlyReason.OUTSIDE_DIFF, f"id-{finding.id}")


def _listed(plan: ThreadPlan, **answers: SortAnswer) -> list[tuple[object, object, object]]:
    sort = FindingSort("judge", {fid: SortDecision(answer) for fid, answer in answers.items()})
    block = unthreaded_block(KEY, SHA, plan, BIG_BUDGET, sort)
    if block is None:
        return []
    return [(item["id"], item["reason"], item["blocks"]) for item in _parse(block)]


def test_a_block_comes_before_a_fail_that_is_only_worth_fixing() -> None:
    coverage = _finding("F003")
    plan = ThreadPlan(
        (), (), (_outside(_finding("F001", "fail")), _outside(_finding("F002")), _outside(coverage))
    )

    # F003 was not sent to the judge.
    assert _listed(plan, F001=SortAnswer.FIX, F002=SortAnswer.BLOCK) == [
        ("id-F002", "outside-diff", True),
        ("id-F001", "outside-diff", False),
    ]


def test_an_undecided_finding_is_listed_as_one_that_does_not_block() -> None:
    plan = ThreadPlan((), (), (_outside(_finding("F001")),))

    assert _listed(plan, F001=SortAnswer.UNDECIDED) == [("id-F001", "outside-diff", False)]


def test_a_block_that_has_a_thread_is_listed_and_a_fix_that_has_one_is_not() -> None:
    posted = tuple(AlreadyPosted(_finding(fid), ("u",), f"id-{fid}") for fid in ("F001", "F002"))
    plan = ThreadPlan((), posted, (_outside(_finding("F003")), _outside(_finding("F004"))))

    listed = _listed(
        plan,
        F001=SortAnswer.BLOCK,
        F002=SortAnswer.FIX,
        F003=SortAnswer.FIX,
        F004=SortAnswer.BLOCK,
    )

    assert listed == [
        ("id-F004", "outside-diff", True),
        ("id-F001", ALREADY_POSTED_REASON, True),
        ("id-F003", "outside-diff", False),
    ]


@pytest.mark.parametrize("location", ["x/y.py:3", "src/a.py:5"], ids=["outside", "on-an-added-line"])
def test_a_skip_is_not_listed(location: str) -> None:
    added = ChangedLines(paths=frozenset({"src/a.py"}), ranges={"src/a.py": [(1, 10)]})
    sort = FindingSort("judge", {"F001": SortDecision(SortAnswer.SKIP)})
    plan = plan_threads([_finding("F001", location=location)], added, [], KEY, SHA, "m", sort)

    assert _listed(plan, F001=SortAnswer.SKIP) == []


def test_without_a_sort_no_entry_says_whether_it_blocks() -> None:
    block = unthreaded_block(KEY, SHA, _plan(_entry("c")), BIG_BUDGET)
    assert block is not None
    assert "blocks" not in _parse(block)[0]
