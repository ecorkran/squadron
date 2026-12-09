"""Builders for slice-case records in tests (slice 426)."""

from __future__ import annotations

from datetime import UTC, datetime

from squadron.core.usage import CostBasis, TokenUsage, UsageRecord
from squadron.metrology.benchmark_environment import EnvironmentIdentity
from squadron.metrology.project_id import ProjectId, ProjectIdSource
from squadron.metrology.replay_models import JudgeCall, JudgePick, JudgeRef, PairOutcome
from squadron.metrology.slice_case_models import (
    DiffJudgment,
    JudgeCheck,
    JudgeReason,
    OverSizePair,
    ReasonMark,
)
from squadron.metrology.snapshot_models import SourceLanguage
from squadron.pipeline.text_tail import tail_text

PROJECT = ProjectId(value="github.com/manta/example-repo", source=ProjectIdSource.REMOTE)
CREATED = datetime(2026, 11, 15, 12, 0, tzinfo=UTC)
FORK = "f" * 40
TIP = "a" * 40
LANDING = "b" * 40
BENCHMARK_ID = "bench-3f9c0a1b2c3d4e5f"
CASE_ID = "case-0123456789abcdef"
# A judge reply as long as a real one; the call keeps 177's tail of it (400 characters).
LONG_REPLY = "The first implementation covers the task and the second does not. " * 60


def environment(lock_sha: str = "1" * 64) -> EnvironmentIdentity:
    return EnvironmentIdentity(
        language=SourceLanguage.PYTHON,
        lockfile_path="uv.lock",
        lockfile_sha256=lock_sha,
        interpreter_version="Python 3.12.1",
        installer_version="uv 0.5.0",
        platform="darwin-arm64",
        scrub_spec_version=1,
    )


def judge_ref(alias: str = "gpt-judge", prompt_hash: str = "4b1d" * 16) -> JudgeRef:
    return JudgeRef(alias=alias, model="gpt-x", prompt_hash=prompt_hash, effort_sent=None)


def usage(cost: float | None = 0.04) -> UsageRecord:
    return UsageRecord(
        model="gpt-x",
        alias="gpt-judge",
        profile="openai-oauth",
        effort=None,
        turns=1,
        duration_seconds=3.0,
        usage=TokenUsage(prompt=1200, completion=80),
        cost_usd=cost,
        cost_basis=CostBasis.PROVIDER,
    )


def judgment(
    *,
    a: str = "implreplay-aaaa",
    b: str = "reference:" + TIP,
    judge: JudgeRef | None = None,
    case_id: str = CASE_ID,
    outcome: PairOutcome = PairOutcome.A,
    cost: float | None = 0.04,
    first_reasons: tuple[JudgeReason, ...] = (),
) -> DiffJudgment:
    pick = JudgePick(outcome.value) if outcome in (PairOutcome.A, PairOutcome.B) else JudgePick.TIE
    return DiffJudgment(
        benchmark_id=BENCHMARK_ID,
        case_id=case_id,
        judge=judge or judge_ref(),
        a=a,
        b=b,
        a_diff="c" * 64,
        b_diff="d" * 64,
        forfeit=False,
        first_call=JudgeCall(pick=pick, raw_tail=tail_text(LONG_REPLY)),
        second_call=JudgeCall(pick=pick, raw_tail=tail_text(LONG_REPLY)),
        outcome=outcome,
        first_usage=usage(cost),
        second_usage=usage(cost),
        max_prompt_chars=400000,
        created_at=CREATED,
        first_reasons=first_reasons,
    )


def reason(
    text: str = "B drops the retry loop.",
    *,
    quote_a: str | None = "for attempt in range(3):",
    quote_b: str | None = None,
    quote_a_found: bool = True,
) -> JudgeReason:
    return JudgeReason(
        text=text,
        quote_a=quote_a,
        quote_b=quote_b,
        quote_a_found=quote_a_found,
        quote_b_found=quote_b is not None,
    )


def forfeit_judgment(*, a: str = "implreplay-fff", b: str = "reference:" + TIP) -> DiffJudgment:
    return DiffJudgment(
        benchmark_id=BENCHMARK_ID,
        case_id=CASE_ID,
        judge=judge_ref(),
        a=a,
        b=b,
        a_diff=None,
        b_diff="d" * 64,
        forfeit=True,
        first_call=None,
        second_call=None,
        outcome=PairOutcome.B,
        first_usage=None,
        second_usage=None,
        max_prompt_chars=400000,
        created_at=CREATED,
    )


def over_size(
    *, judge: JudgeRef | None = None, limit: int = 1000, a: str = "x", b: str = "y"
) -> OverSizePair:
    return OverSizePair(
        benchmark_id=BENCHMARK_ID,
        case_id=CASE_ID,
        judge=judge or judge_ref(),
        a=a,
        b=b,
        prompt_chars=limit + 1,
        max_prompt_chars=limit,
        created_at=CREATED,
    )


def judge_check(
    *, judge: JudgeRef | None = None, same_pick: bool = True, a: str = "implreplay-aaaa"
) -> JudgeCheck:
    return JudgeCheck(
        benchmark_id=BENCHMARK_ID,
        case_id=CASE_ID,
        judge=judge or judge_ref(),
        a=a,
        b="reference:" + TIP,
        reason_marks=(ReasonMark(true=True, matters=False),),
        same_pick=same_pick,
        checked_at=CREATED,
    )
