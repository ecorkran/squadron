"""``open_check``: which earlier findings stay open in a later round (954 D6)."""

from __future__ import annotations

import logging
from pathlib import Path
from unittest.mock import AsyncMock, patch

import pytest

from squadron.core.usage import CostBasis, TokenUsage, UsageRecord
from squadron.pipeline.actions import ActionType
from squadron.pipeline.actions.review_open_check import OpenCheck, open_check
from squadron.pipeline.actions.review_rounds import RoundPlan
from squadron.providers.errors import ProviderAPIError, ProviderTimeoutError
from squadron.review.addressed.judge import JudgeLegResult
from squadron.review.addressed.models import (
    FindingOutcome,
    FindingRecord,
    FindingStatus,
    SettlingScreen,
)
from squadron.review.cited_paths import UNVERIFIED_LOCATION
from squadron.review.models import ReviewResult, Verdict
from tests.pipeline.actions.round_check_support import (
    earlier_finding,
    git,
    later_round_repo,
    round_context,
    round_plan,
)

_CHECK = "squadron.pipeline.actions.review_open_check"
_TRANSPORT = "squadron.review.addressed.judge.run_review_with_profile"
_UNTOUCHED = "src/other.py:1"


def _record(finding_id: str, location: str) -> FindingRecord:
    return FindingRecord(finding_id, "CONCERN", "correctness", location, f"new {finding_id}")


def _outcome(finding_id: str, status: FindingStatus, successor: str | None = None) -> FindingOutcome:
    return FindingOutcome(finding_id, status, SettlingScreen.JUDGE, successor_id=successor)


@pytest.fixture
def repo(tmp_path: Path) -> Path:
    return later_round_repo(tmp_path / "repo")


@pytest.fixture
def earlier_end(repo: Path) -> str:
    return git(repo, "rev-parse", "HEAD~1")


async def _check(
    repo: Path,
    plan: RoundPlan,
    new: list[FindingRecord],
    judge: JudgeLegResult | None = None,
) -> tuple[OpenCheck, AsyncMock]:
    stub = AsyncMock(return_value=judge or JudgeLegResult())
    with patch(f"{_CHECK}.judge_residue", stub):
        checked = await open_check(round_context(repo), plan, new, judge_model="judge-alias")
    return checked, stub


@pytest.mark.asyncio
async def test_an_empty_round_leaves_every_earlier_finding_open_and_asks_no_judge(repo: Path) -> None:
    head = git(repo, "rev-parse", "HEAD")
    plan = round_plan(repo, [earlier_finding("F001", "src/app.py:2")], head)

    checked, judge = await _check(repo, plan, [])

    assert [f.open for f in checked.earlier] == [True]
    assert checked.earlier[0].screen is SettlingScreen.BYTE_IDENTICAL
    judge.assert_not_awaited()


@pytest.mark.asyncio
async def test_a_finding_raised_again_is_a_repeat_and_stays_open(repo: Path, earlier_end: str) -> None:
    plan = round_plan(repo, [earlier_finding("F001", "src/app.py:2")], earlier_end)

    checked, judge = await _check(repo, plan, [_record("F001", "src/app.py:2")])

    assert checked.repeats == frozenset({"F001"})
    assert checked.earlier[0].open is True
    assert checked.earlier[0].screen is SettlingScreen.EXACT_MATCH
    judge.assert_not_awaited()


@pytest.mark.asyncio
async def test_addressed_over_a_file_the_round_did_not_touch_is_disputed_and_open(
    repo: Path, earlier_end: str
) -> None:
    plan = round_plan(repo, [earlier_finding("F001", _UNTOUCHED)], earlier_end)
    leg = JudgeLegResult(outcomes=[_outcome("F001", FindingStatus.ADDRESSED)])

    checked, _ = await _check(repo, plan, [], leg)

    assert checked.earlier[0].open is True
    assert checked.earlier[0].note is not None
    assert "untouched" in checked.earlier[0].note


@pytest.mark.asyncio
async def test_moved_to_a_successor_that_is_not_a_new_gating_finding_stays_open(
    repo: Path, earlier_end: str
) -> None:
    plan = round_plan(repo, [earlier_finding("F001", "src/app.py:2")], earlier_end)
    leg = JudgeLegResult(outcomes=[_outcome("F001", FindingStatus.MOVED, successor="F009")])

    checked, _ = await _check(repo, plan, [_record("F002", "src/app.py:9")], leg)

    assert checked.earlier[0].open is True


@pytest.mark.asyncio
async def test_moved_to_a_new_gating_finding_closes(repo: Path, earlier_end: str) -> None:
    plan = round_plan(repo, [earlier_finding("F001", "src/app.py:2")], earlier_end)
    leg = JudgeLegResult(outcomes=[_outcome("F001", FindingStatus.MOVED, successor="F002")])

    checked, _ = await _check(repo, plan, [_record("F002", "src/app.py:9")], leg)

    assert checked.earlier[0].open is False


@pytest.mark.asyncio
async def test_every_finding_addressed_on_touched_files_closes_all_and_returns_the_judges_spend(
    repo: Path, earlier_end: str
) -> None:
    plan = round_plan(
        repo,
        [earlier_finding("F001", "src/app.py:2"), earlier_finding("F002", "src/app.py#add")],
        earlier_end,
    )
    spend = UsageRecord(
        model="m",
        alias="a",
        profile="sdk",
        effort=None,
        turns=1,
        duration_seconds=1.0,
        usage=TokenUsage(prompt=5),
        cost_usd=0.01,
        cost_basis=None,
    )
    leg = JudgeLegResult(
        outcomes=[_outcome("F001", FindingStatus.ADDRESSED), _outcome("F002", FindingStatus.ADDRESSED)],
        usage=spend,
    )

    checked, judge = await _check(repo, plan, [], leg)

    assert [f.open for f in checked.earlier] == [False, False]
    assert checked.usage is spend
    assert judge.await_args.kwargs["model"] == "judge-alias"
    assert judge.await_args.kwargs["action_type"] == ActionType.REVIEW


@pytest.mark.asyncio
async def test_addressed_on_an_unverified_location_stays_open(repo: Path, earlier_end: str) -> None:
    plan = round_plan(repo, [earlier_finding("F001", UNVERIFIED_LOCATION)], earlier_end)
    leg = JudgeLegResult(outcomes=[_outcome("F001", FindingStatus.ADDRESSED)])

    checked, _ = await _check(repo, plan, [], leg)

    assert checked.earlier[0].open is True


@pytest.mark.asyncio
async def test_only_concern_and_fail_findings_are_checked(repo: Path, earlier_end: str) -> None:
    plan = round_plan(
        repo,
        [
            earlier_finding("F001", "src/app.py:2", severity="note"),
            earlier_finding("F002", "src/app.py:2"),
        ],
        earlier_end,
    )
    leg = JudgeLegResult(outcomes=[_outcome("F002", FindingStatus.ADDRESSED)])

    checked, _ = await _check(repo, plan, [], leg)

    assert [f.finding_id for f in checked.earlier] == ["F002"]


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "failure", [ProviderAPIError("provider down"), ProviderTimeoutError("review.call_timeout_s hit")]
)
async def test_a_judge_that_errors_or_times_out_leaves_the_residue_open(
    repo: Path, earlier_end: str, failure: Exception, caplog: pytest.LogCaptureFixture
) -> None:
    plan = round_plan(repo, [earlier_finding("F001", "src/app.py:2")], earlier_end)

    with (
        patch(_TRANSPORT, AsyncMock(side_effect=failure)),
        caplog.at_level(logging.WARNING),
    ):
        checked = await open_check(round_context(repo), plan, [], judge_model="judge-alias")

    assert [f.open for f in checked.earlier] == [True]
    assert checked.usage is None
    assert any("the judge failed" in r.getMessage() for r in caplog.records)


@pytest.mark.asyncio
async def test_a_judge_answer_that_is_read_closes_through_the_real_transport(
    repo: Path, earlier_end: str
) -> None:
    plan = round_plan(repo, [earlier_finding("F001", "src/app.py:2")], earlier_end)
    answer = ReviewResult(
        verdict=Verdict.UNKNOWN,
        findings=[],
        template_name="judge.findings-addressed",
        input_files={},
        raw_output="F001: addressed",
        turns=3,
        cost_usd=0.12,
        cost_basis=CostBasis.PROVIDER,
    )

    with patch(_TRANSPORT, AsyncMock(return_value=answer)):
        checked = await open_check(round_context(repo), plan, [], judge_model="judge-alias")

    assert [f.open for f in checked.earlier] == [False]
    assert checked.usage is not None


@pytest.mark.asyncio
async def test_a_round_diff_that_cannot_be_computed_leaves_all_open_and_asks_no_judge(
    repo: Path, caplog: pytest.LogCaptureFixture
) -> None:
    plan = round_plan(repo, [earlier_finding("F001", "src/app.py:2")], "0" * 40)

    with caplog.at_level(logging.WARNING):
        checked, judge = await _check(repo, plan, [])

    assert [f.open for f in checked.earlier] == [True]
    assert checked.earlier[0].screen is None
    judge.assert_not_awaited()
    assert any("round diff unavailable" in r.getMessage() for r in caplog.records)


@pytest.mark.asyncio
async def test_an_earlier_review_with_nothing_to_check_makes_no_git_call(repo: Path) -> None:
    plan = round_plan(repo, [], "0" * 40)
    checked, judge = await _check(repo, plan, [])
    assert checked == OpenCheck(earlier=(), repeats=frozenset(), usage=None)
    judge.assert_not_awaited()
