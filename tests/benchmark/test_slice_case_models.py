"""Slice-case records: enums, round trips and the validators that keep them honest (slice 426)."""

from __future__ import annotations

import pytest
from pydantic import ValidationError

from squadron.metrology.replay_models import PairOutcome
from squadron.metrology.slice_case_models import (
    DiffJudgment,
    OverSizeCase,
    SliceCandidateRejection,
)
from squadron.pipeline.text_tail import FINAL_TEXT_TAIL_CHARS
from tests.benchmark.slice_case_support import (
    judgment,
    over_size,
)

MAX_JUDGMENT_BYTES = 4096


def test_the_rejection_values_are_the_three_the_build_prints() -> None:
    assert {rejection.value for rejection in SliceCandidateRejection} == {
        "no_design_at_fork",
        "no_tasks_at_fork",
        "no_code_change",
    }


def test_each_record_round_trips_through_json() -> None:
    records = [
        judgment(),
        over_size(),
    ]

    for record in records:
        assert type(record).model_validate_json(record.model_dump_json()) == record


def test_a_forfeit_has_no_calls_and_an_outcome() -> None:
    forfeit = DiffJudgment.model_validate(
        judgment().model_dump()
        | {
            "forfeit": True,
            "first_call": None,
            "second_call": None,
            "first_usage": None,
            "second_usage": None,
            "a_diff": None,
            "outcome": PairOutcome.B,
        }
    )
    assert forfeit.first_call is None and forfeit.outcome is PairOutcome.B
    for broken in (
        {"first_call": judgment().first_call},
        {"first_usage": judgment().first_usage},
        {"outcome": None},
        {"outcome": PairOutcome.INCONSISTENT},
    ):
        with pytest.raises(ValidationError):
            DiffJudgment.model_validate(forfeit.model_dump() | broken)


def test_a_judged_pair_needs_both_calls_and_an_outcome() -> None:
    assert judgment().first_call is not None
    for broken in ({"first_call": None}, {"second_call": None}, {"outcome": None}):
        with pytest.raises(ValidationError):
            DiffJudgment.model_validate(judgment().model_dump() | broken)


def test_a_realistic_judgment_serializes_under_4096_bytes() -> None:
    """Realistic tails are 177's: each call keeps at most FINAL_TEXT_TAIL_CHARS plus a mark
    (the task's "two 2 KB tails" alone would be 4096 bytes, so it cannot be the bound)."""
    record = judgment()

    assert record.first_call is not None
    assert len(record.first_call.raw_tail) == FINAL_TEXT_TAIL_CHARS + 1
    assert len(record.model_dump_json().encode()) < MAX_JUDGMENT_BYTES


def test_over_size_case_is_a_plain_record() -> None:
    record = over_size(limit=1000)
    assert isinstance(record, OverSizeCase)
    assert record.longest_prompt_chars > record.max_prompt_chars
