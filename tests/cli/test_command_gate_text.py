"""The shipped commands stop on the Project Manager only for the five BLOCKED reasons.

Audit 2026-12-22 (04): each command file and its Codex twin under ``commands/agents`` is read
by an agent as its instructions, so a stop written there is a stop in every session.
"""

from __future__ import annotations

from pathlib import Path

import pytest

from squadron.pipeline.failure_kind import FailureKind
from squadron.pipeline.pause_kind import CheckpointKind
from squadron.pipeline.run_wait import WAIT_EXIT_CODES, WaitOutcome

COMMANDS = Path(__file__).resolve().parents[2] / "commands"
MONITOR = ["sq/monitor.md", "agents/sq-monitor/SKILL.md"]
RUN = ["sq/run.md", "agents/sq-run/SKILL.md"]
REVIEW = ["sq/review.md", "agents/sq-review/SKILL.md"]
ONBOARD = ["sq/onboard.md", "agents/sq-onboard/SKILL.md"]
UNDERSTAND = ["analysis/understand.md", "analysis/agents/analysis-understand/SKILL.md"]

HOLD_LIST_REASONS = 5
PLAIN_RESUME = "`sq run --resume <run-id>`"
BACK_TO_WAIT = "go back to Step 2"


def _text(relative: str) -> str:
    # Twins wrap at different widths; compare on single-spaced text.
    return " ".join((COMMANDS / relative).read_text(encoding="utf-8").split())


def _section(relative: str, start: str, end: str) -> str:
    return (COMMANDS / relative).read_text(encoding="utf-8").split(start, 1)[1].split(end, 1)[0]


def _step3_branch(relative: str, marker: str) -> str:
    """The one-line Step 3 branch of monitor that starts at *marker*."""
    step3 = _section(relative, "## Step 3", "## Step 4")
    _, found, rest = step3.partition(marker)
    assert found, f"{relative}: Step 3 has no branch for {marker}"
    return rest.split("\n", 1)[0]


@pytest.mark.parametrize("relative", MONITOR)
def test_monitor_hold_list_is_the_five_reasons(relative: str) -> None:
    hold = _section(relative, "**Hold list.**", "\n\n")
    items = [line for line in hold.splitlines() if line.startswith("- ")]
    assert len(items) == HOLD_LIST_REASONS, f"{relative}: {items}"
    assert "outside this machine" not in _text(relative), relative


@pytest.mark.parametrize("relative", MONITOR)
def test_monitor_push_ban_names_the_target_and_main(relative: str) -> None:
    step5 = _section(relative, "## Step 5", "## Step 6")
    assert "Never push." not in step5, f"{relative}: the push ban names no branch"
    assert "Do not push the target or `main`." in step5, relative


@pytest.mark.parametrize("relative", MONITOR)
def test_monitor_waits_out_a_usage_limit_and_resumes(relative: str) -> None:
    branch = _step3_branch(relative, f"`kind` is `{CheckpointKind.USAGE_LIMIT}`")
    step3 = _section(relative, "## Step 3", "## Step 4")
    limit = step3.split(branch, 1)[1].split("`kind` is `awaits_human`", 1)[0]
    assert "`resets_at` is set" in limit, relative
    assert PLAIN_RESUME in limit and BACK_TO_WAIT in limit, relative
    assert "`resets_at` is null" in limit, f"{relative}: no branch for a limit with no reset time"


@pytest.mark.parametrize("relative", MONITOR)
def test_monitor_answers_an_agent_question(relative: str) -> None:
    branch = _step3_branch(relative, f"`kind` is `{CheckpointKind.AGENT_QUESTION}`, otherwise")
    assert '--instructions "<answer>"' in branch, relative
    assert BACK_TO_WAIT in branch, relative


@pytest.mark.parametrize("relative", MONITOR)
def test_monitor_has_a_branch_for_a_checkpoint_it_cannot_answer(relative: str) -> None:
    branch = _step3_branch(relative, f"`kind` is `{CheckpointKind.INTERACTIVE_CHECKPOINT}`")
    assert "Step 7" in branch, relative


@pytest.mark.parametrize("relative", MONITOR)
def test_monitor_fixes_a_failed_run_and_resumes_it(relative: str) -> None:
    branch = _step3_branch(relative, f"**{WAIT_EXIT_CODES[WaitOutcome.FAILED]}, failed:**")
    assert "never guess" in branch, relative
    assert PLAIN_RESUME in branch and BACK_TO_WAIT in branch, relative
    assert f"`{FailureKind.COST_CAP}`" in branch, f"{relative}: a cost-cap failure must be held"


@pytest.mark.parametrize("relative", MONITOR)
def test_monitor_resumes_an_orphaned_run_once(relative: str) -> None:
    branch = _step3_branch(relative, f"**{WAIT_EXIT_CODES[WaitOutcome.ORPHANED]}, orphaned:**")
    assert PLAIN_RESUME in branch and BACK_TO_WAIT in branch, relative
    unknown = sorted(
        WAIT_EXIT_CODES[outcome]
        for outcome in (WaitOutcome.NOT_FOUND, WaitOutcome.UNREADABLE, WaitOutcome.UNKNOWN_STATUS)
    )
    marker = f"**{unknown[0]}, {unknown[1]} or {unknown[2]}"
    assert "resume" in _step3_branch(relative, marker), f"{relative}: must say not to resume"


@pytest.mark.parametrize("relative", MONITOR)
def test_monitor_picks_up_the_one_paused_run(relative: str) -> None:
    step1 = _section(relative, "## Step 1", "## Step 2")
    assert "a paused run is waiting on someone" not in step1, relative
    assert "`status` is `paused`" in step1, relative


@pytest.mark.parametrize("relative", RUN)
def test_run_clears_a_review_checkpoint_without_asking(relative: str) -> None:
    text = _text(relative)
    assert "Continue or abort?" not in text, relative
    assert "Wait for the user's response before proceeding." not in text, relative
    checkpoint = _section(relative, "### checkpoint", "### commit")
    assert "hold list" in checkpoint, relative
    assert "`always`: stop" in checkpoint, f"{relative}: an `always` checkpoint must still stop"


@pytest.mark.parametrize("relative", RUN)
def test_run_does_not_wait_for_a_model_switch(relative: str) -> None:
    dispatch = _section(relative, "### dispatch", "### review")
    assert "Do not wait for the switch" in dispatch, relative


def test_run_retries_a_fix_commit_refused_for_a_report_defect() -> None:
    commit = _section("sq/run.md", "### commit", "### summary")
    assert "run the command once more" in commit
    assert "any other refusal" in commit


@pytest.mark.parametrize("relative", REVIEW)
def test_review_failed_post_does_not_rerun_the_review(relative: str) -> None:
    text = _text(relative)
    assert "Do not re-run the review to retry the post" in text, relative
    # V1 is kept as it is: posting to a public PR needs the operator's own flag.
    assert "**Pass `--post` only when the operator typed it.**" in text, relative


@pytest.mark.parametrize("relative", ONBOARD)
def test_onboard_runs_what_it_used_to_hand_to_the_user(relative: str) -> None:
    text = _text(relative)
    assert "tell the user to run `sq skills install analysis`" not in text, relative
    assert "tell the user to fix the cause" not in text, relative
    handoff = " ".join(_section(relative, "### Step: handoff", "### Step:").split())
    assert "Then run the command that `next.handoff` names" in handoff, relative


@pytest.mark.parametrize("relative", UNDERSTAND)
def test_understand_never_asks_before_writing(relative: str) -> None:
    text = _text(relative)
    assert "ask the Project Manager whether to proceed" not in text, relative
    assert "Then ask whether to write the document." not in text, relative
    assert "defaults to not writing" not in text, relative
    assert "say so explicitly and stop" not in text, relative
    assert "write `model: unknown`" in text, relative
