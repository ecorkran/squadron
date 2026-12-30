"""Slice-case records: enums, round trips and the validators that keep them honest (slice 426)."""

from __future__ import annotations

import pytest
from pydantic import ValidationError

from squadron.metrology.replay_models import PairOutcome
from squadron.metrology.slice_case_models import (
    MAX_JUDGE_REASONS,
    MAX_REASON_QUOTE_CHARS,
    MAX_REASON_TEXT_CHARS,
    DiffJudgment,
    JudgeReason,
    OverSizePair,
    SliceCandidateRejection,
    over_size_pair_id,
)
from squadron.pipeline.text_tail import FINAL_TEXT_TAIL_CHARS
from tests.benchmark.slice_case_support import (
    BENCHMARK_ID,
    CASE_ID,
    judge_ref,
    judgment,
    over_size,
)

MAX_JUDGMENT_BYTES = 4096


def test_the_rejection_values_are_the_ones_the_build_prints() -> None:
    assert {rejection.value for rejection in SliceCandidateRejection} == {
        "no_design_at_fork",
        "no_tasks_at_fork",
        "no_guide_at_fork",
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


def test_over_size_pair_is_a_plain_record() -> None:
    record = over_size(limit=1000)
    assert isinstance(record, OverSizePair)
    assert record.prompt_chars > record.max_prompt_chars


def _reason(text: str = "x", quote_a: str | None = "a", quote_b: str | None = "b") -> JudgeReason:
    return JudgeReason(
        text=text, quote_a=quote_a, quote_b=quote_b, quote_a_found=True, quote_b_found=False
    )


def test_a_judgment_with_reasons_round_trips() -> None:
    record = judgment().model_copy(
        update={
            "first_reasons": (_reason("one"), _reason("two", quote_b=None)),
            "second_reasons": (_reason("three"),),
            "second_reasons_dropped": 2,
        }
    )

    assert DiffJudgment.model_validate_json(record.model_dump_json()) == record


def test_a_judgment_stored_without_the_reason_fields_loads_with_defaults() -> None:
    data = judgment().model_dump(mode="json")
    for name in ("first_reasons", "second_reasons", "first_reasons_dropped", "second_reasons_dropped"):
        data.pop(name)

    loaded = DiffJudgment.model_validate(data)

    assert loaded.first_reasons == loaded.second_reasons == ()
    assert loaded.first_reasons_dropped == loaded.second_reasons_dropped == 0


@pytest.mark.parametrize(
    "build",
    [
        lambda: _reason(text="t" * (MAX_REASON_TEXT_CHARS + 1)),
        lambda: _reason(quote_a="q" * (MAX_REASON_QUOTE_CHARS + 1)),
        lambda: _reason(quote_b="q" * (MAX_REASON_QUOTE_CHARS + 1)),
        lambda: DiffJudgment.model_validate(
            {
                **judgment().model_dump(mode="json"),
                "first_reasons": [_reason().model_dump()] * (MAX_JUDGE_REASONS + 1),
            }
        ),
    ],
    ids=["text", "quote_a", "quote_b", "count"],
)
def test_a_reason_over_a_bound_raises(build) -> None:  # type: ignore[no-untyped-def]
    with pytest.raises(ValidationError, match="the limit is"):
        build()


def test_reasons_at_their_bounds_are_accepted() -> None:
    reason = _reason(text="t" * MAX_REASON_TEXT_CHARS, quote_a="q" * MAX_REASON_QUOTE_CHARS)
    record = judgment().model_copy(update={"first_reasons": (reason,) * MAX_JUDGE_REASONS})

    assert len(DiffJudgment.model_validate_json(record.model_dump_json()).first_reasons) == 5


def test_over_size_pair_id_is_stable_for_either_ref_order() -> None:
    judge = judge_ref()
    forward = over_size_pair_id(BENCHMARK_ID, CASE_ID, ("x", "y"), judge)

    assert forward == over_size_pair_id(BENCHMARK_ID, CASE_ID, ("y", "x"), judge)
    assert forward == over_size(a="y", b="x").record_id
    assert forward.startswith("oversizepair-3f9c0a1b2c3d-0123456789ab-")
    assert forward != over_size_pair_id(BENCHMARK_ID, CASE_ID, ("x", "z"), judge)
    assert forward != over_size_pair_id(BENCHMARK_ID, CASE_ID, ("x", "y"), judge_ref(alias="other"))
