"""Slice-case records (slice 426, Database / Storage Schema).

A ``DiffJudgment`` is one pair of implementation diffs judged in both orders (or forfeited);
an ``OverSizePair`` says one pair's judge prompt exceeded the limit, so that pair was not
judged. These live beside ``benchmark_models`` (already past 300 lines) and import its shared enums.
"""

from __future__ import annotations

import hashlib
import json
from datetime import datetime
from enum import StrEnum
from typing import Self

from pydantic import BaseModel, ConfigDict, field_validator, model_validator

from squadron.core.usage import UsageRecord
from squadron.metrology.replay_models import JudgeCall, JudgeRef, PairOutcome

DIFF_JUDGMENT_ID_PREFIX = "diffjudge-"
OVER_SIZE_PAIR_ID_PREFIX = "oversizepair-"
JUDGE_CHECK_ID_PREFIX = "judgecheck-"
_BENCHMARK_SEGMENT = slice(6, 18)  # after "bench-"
_CASE_SEGMENT = slice(5, 17)  # after "case-"
_PAIR_DIGITS = 12
#: Bounds on a judge's stated reasons (D8); a value over a bound is rejected, never cut.
MAX_JUDGE_REASONS = 5
MAX_REASON_TEXT_CHARS = 1000
MAX_REASON_QUOTE_CHARS = 4000
#: The outcomes a forfeited pair can have: the other side wins, or both sides were absent.
FORFEIT_OUTCOMES = (PairOutcome.A, PairOutcome.B, PairOutcome.TIE)


class SliceCandidateRejection(StrEnum):
    """Why a slice candidate is not a case; the values the slice-case build prints."""

    NO_DESIGN_AT_FORK = "no_design_at_fork"
    NO_TASKS_AT_FORK = "no_tasks_at_fork"
    NO_GUIDE_AT_FORK = "no_guide_at_fork"
    NO_CODE_CHANGE = "no_code_change"


class JudgeReason(BaseModel):
    """One difference the judge named, with the lines it quoted from each side (D8).

    A quote is ``None`` when the judge gave none for that side; ``*_found`` says whether the
    quoted lines occur in that side's normalized diff.
    """

    model_config = ConfigDict(frozen=True)

    text: str
    quote_a: str | None
    quote_b: str | None
    quote_a_found: bool
    quote_b_found: bool

    @field_validator("text")
    @classmethod
    def _text_bounded(cls, value: str) -> str:
        if len(value) > MAX_REASON_TEXT_CHARS:
            raise ValueError(f"reason text is {len(value)} chars; the limit is {MAX_REASON_TEXT_CHARS}")
        return value

    @field_validator("quote_a", "quote_b")
    @classmethod
    def _quote_bounded(cls, value: str | None) -> str | None:
        if value is not None and len(value) > MAX_REASON_QUOTE_CHARS:
            raise ValueError(
                f"reason quote is {len(value)} chars; the limit is {MAX_REASON_QUOTE_CHARS}"
            )
        return value


def _reasons_bounded(value: tuple[JudgeReason, ...]) -> tuple[JudgeReason, ...]:
    if len(value) > MAX_JUDGE_REASONS:
        raise ValueError(f"{len(value)} reasons; the limit is {MAX_JUDGE_REASONS}")
    return value


class DiffJudgment(BaseModel):
    """One pair of implementation diffs judged in both orders, or forfeited (D12, D15)."""

    model_config = ConfigDict(frozen=True)

    benchmark_id: str
    case_id: str
    judge: JudgeRef  # prompt_hash of pairwise-diff-judge.md
    a: str  # replay record id or "reference:<sha>"
    b: str
    a_diff: str | None  # normalized diff sidecar sha256; None for an absent side
    b_diff: str | None
    forfeit: bool
    first_call: JudgeCall | None  # None on a forfeit
    second_call: JudgeCall | None
    outcome: PairOutcome | None
    first_usage: UsageRecord | None
    second_usage: UsageRecord | None
    max_prompt_chars: int  # the limit in effect
    created_at: datetime
    #: The reasons each call gave, and how many it gave beyond the bound or over a size bound.
    first_reasons: tuple[JudgeReason, ...] = ()
    second_reasons: tuple[JudgeReason, ...] = ()
    first_reasons_dropped: int = 0
    second_reasons_dropped: int = 0

    _first_bounded = field_validator("first_reasons")(_reasons_bounded)
    _second_bounded = field_validator("second_reasons")(_reasons_bounded)

    @model_validator(mode="after")
    def _forfeit_matches_fields(self) -> Self:
        if self.forfeit:
            self._check_forfeit()
        else:
            self._check_judged()
        return self

    def _check_forfeit(self) -> None:
        if self.first_call is not None or self.second_call is not None:
            raise ValueError("a forfeit makes no judge call")
        if self.first_usage is not None or self.second_usage is not None:
            raise ValueError("a forfeit has no usage")
        if self.outcome not in FORFEIT_OUTCOMES:
            raise ValueError("a forfeit's outcome is A, B or TIE")

    def _check_judged(self) -> None:
        if self.first_call is None or self.second_call is None:
            raise ValueError("a judged pair needs both calls")
        if self.outcome is None:
            raise ValueError("a judged pair needs an outcome")

    @property
    def record_id(self) -> str:
        return diff_judgment_id(self.benchmark_id, self.case_id, (self.a, self.b), self.judge)


class OverSizePair(BaseModel):
    """A pair not judged because its prompt exceeded the limit (D8)."""

    model_config = ConfigDict(frozen=True)

    benchmark_id: str
    case_id: str
    a: str  # replay record id or "reference:<sha>"
    b: str
    judge: JudgeRef
    prompt_chars: int
    max_prompt_chars: int  # the limit in effect
    created_at: datetime

    @property
    def record_id(self) -> str:
        return over_size_pair_id(self.benchmark_id, self.case_id, (self.a, self.b), self.judge)


class ReasonMark(BaseModel):
    """The PM's two marks on one reason: is it true, does it matter (D10)."""

    model_config = ConfigDict(frozen=True)

    true: bool
    matters: bool


class JudgeCheck(BaseModel):
    """The PM's check of one judged pair's first-call reasons (D10); one per pair and judge.

    ``reason_marks`` has one mark per reason the first call gave, in order; it is empty when
    the call gave none. A second check of the same pair replaces the first.
    """

    model_config = ConfigDict(frozen=True)

    benchmark_id: str
    case_id: str
    a: str  # replay record id or "reference:<sha>"
    b: str
    judge: JudgeRef
    reason_marks: tuple[ReasonMark, ...]
    same_pick: bool
    checked_at: datetime

    @field_validator("reason_marks")
    @classmethod
    def _marks_bounded(cls, value: tuple[ReasonMark, ...]) -> tuple[ReasonMark, ...]:
        if len(value) > MAX_JUDGE_REASONS:
            raise ValueError(f"{len(value)} marks; the limit is {MAX_JUDGE_REASONS}")
        return value

    @property
    def record_id(self) -> str:
        return judge_check_id(self.benchmark_id, self.case_id, (self.a, self.b), self.judge)


def _sha256_hex(*parts: object) -> str:
    """sha256 of the canonical JSON of *parts*; never ``hash()``, which varies per process."""
    return hashlib.sha256(json.dumps(parts, separators=(",", ":")).encode("utf-8")).hexdigest()


def diff_judgment_id(benchmark_id: str, case_id: str, refs: tuple[str, str], judge: JudgeRef) -> str:
    """``diffjudge-<benchmark[6:18]>-<case[5:17]>-<sha256(sorted refs, prompt hash, alias)[:12]>``."""
    pair = _sha256_hex(sorted(refs), judge.prompt_hash, judge.alias)[:_PAIR_DIGITS]
    return (
        f"{DIFF_JUDGMENT_ID_PREFIX}{benchmark_id[_BENCHMARK_SEGMENT]}-{case_id[_CASE_SEGMENT]}-{pair}"
    )


def over_size_pair_id(benchmark_id: str, case_id: str, refs: tuple[str, str], judge: JudgeRef) -> str:
    """``oversizepair-<benchmark[6:18]>-<case[5:17]>-<sha256(sorted refs, prompt hash, alias)[:12]>``"""
    pair = _sha256_hex(sorted(refs), judge.prompt_hash, judge.alias)[:_PAIR_DIGITS]
    return (
        f"{OVER_SIZE_PAIR_ID_PREFIX}{benchmark_id[_BENCHMARK_SEGMENT]}-{case_id[_CASE_SEGMENT]}-{pair}"
    )


def judge_check_id(benchmark_id: str, case_id: str, refs: tuple[str, str], judge: JudgeRef) -> str:
    """``judgecheck-<benchmark[6:18]>-<case[5:17]>-<sha256(sorted refs, prompt hash, alias)[:12]>``"""
    pair = _sha256_hex(sorted(refs), judge.prompt_hash, judge.alias)[:_PAIR_DIGITS]
    return f"{JUDGE_CHECK_ID_PREFIX}{benchmark_id[_BENCHMARK_SEGMENT]}-{case_id[_CASE_SEGMENT]}-{pair}"
