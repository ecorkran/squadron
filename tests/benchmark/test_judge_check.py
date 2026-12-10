"""The PM's judge check: sampling, presentation and the question loop (slice 428 D10)."""

from __future__ import annotations

from collections.abc import Iterator
from datetime import UTC, datetime

import pytest

from squadron.benchmark.judge_check import (
    CheckStatus,
    check_id_of,
    present,
    run_check,
    sample_pairs,
)
from squadron.metrology.replay_models import PairOutcome
from squadron.metrology.slice_case_models import DiffJudgment, JudgeCheck
from tests.benchmark.slice_case_support import forfeit_judgment, judgment, reason

NOW = datetime(2026, 12, 8, tzinfo=UTC)
WRITER_REFS = ("implreplay-sonnet-secret", "reference:" + "e" * 40)


def pick_pairs(count: int) -> list[DiffJudgment]:
    return [judgment(a=f"implreplay-{index:04d}", first_reasons=(reason(),)) for index in range(count)]


class Keys:
    """Scripted answers; closes the input (EOFError) when they run out."""

    def __init__(self, *answers: str | type[BaseException]) -> None:
        self._answers: Iterator[str | type[BaseException]] = iter(answers)
        self.prompts: list[str] = []

    def __call__(self, prompt: str) -> str:
        self.prompts.append(prompt)
        answer = next(self._answers, EOFError)
        if isinstance(answer, str):
            return answer
        raise answer


def run(pairs: list[DiffJudgment], keys: Keys) -> tuple[list[JudgeCheck], list[str], CheckStatus]:
    saved: list[JudgeCheck] = []
    shown: list[str] = []
    result = run_check(pairs, ask=keys, say=shown.append, save=saved.append, clock=lambda: NOW)
    return saved, shown, result.status


def test_sample_holds_only_picks() -> None:
    picks = pick_pairs(3)
    others = [
        judgment(a="implreplay-tie", outcome=PairOutcome.TIE),
        judgment(a="implreplay-inc", outcome=PairOutcome.INCONSISTENT),
        judgment(a="implreplay-inv", outcome=PairOutcome.INVALID),
        forfeit_judgment(),
    ]

    drawn = sample_pairs([*others, *picks], 10, seed=1)

    assert sorted(item.record_id for item in drawn) == sorted(item.record_id for item in picks)


def test_sample_is_seeded_and_continues_past_checked_pairs() -> None:
    pairs = pick_pairs(20)
    first = sample_pairs(pairs, 20, seed=7)

    assert [item.record_id for item in first] == [
        item.record_id for item in sample_pairs(list(reversed(pairs)), 20, seed=7)
    ]
    assert [item.record_id for item in first] != [
        item.record_id for item in sample_pairs(pairs, 20, seed=8)
    ]
    done = {check_id_of(item) for item in first[:5]}
    assert sample_pairs(pairs, 20, seed=7, checked=done) == first[5:]


def test_fewer_pairs_than_count_takes_all() -> None:
    assert len(sample_pairs(pick_pairs(3), 20, seed=1)) == 3


def test_shown_text_names_no_writer_config_or_shipped_code() -> None:
    pair = judgment(
        a=WRITER_REFS[0],
        b=WRITER_REFS[1],
        first_reasons=(reason(quote_b="return None"), reason("Second.", quote_a_found=False)),
    )

    text = "\n".join(present(pair))

    assert "Reason 1: B drops the retry loop." in text
    assert "return None" in text
    assert "NOT FOUND" in text
    for forbidden in (*WRITER_REFS, "sonnet", "reference:", "implreplay", "gpt-judge"):
        assert forbidden not in text


def test_marks_are_recorded_per_reason_then_same_pick() -> None:
    pair = judgment(first_reasons=(reason(), reason("Second.")))

    saved, _, status = run([pair], Keys("y", "n", "n", "y", "y"))

    assert status is CheckStatus.DONE
    [check] = saved
    assert [(mark.true, mark.matters) for mark in check.reason_marks] == [(True, False), (False, True)]
    assert check.same_pick is True
    assert check.record_id.removeprefix("judgecheck-") == pair.record_id.removeprefix("diffjudge-")


def test_key_not_offered_is_asked_again_and_not_recorded() -> None:
    pair = judgment(first_reasons=(reason(),))
    keys = Keys("maybe", "", "y", "y", "n")

    saved, shown, _ = run([pair], keys)

    assert len(keys.prompts) == 5
    assert sum("is not one of" in line for line in shown) == 2
    assert [mark.true for mark in saved[0].reason_marks] == [True]

    nothing, _, _ = run([pair], Keys("maybe", "q"))
    assert nothing == []


def test_pair_without_reasons_asks_only_same_pick() -> None:
    keys = Keys("n")

    saved, shown, _ = run([judgment()], keys)

    assert len(keys.prompts) == 1
    assert "same pick" in keys.prompts[0]
    assert saved[0].reason_marks == ()
    assert saved[0].same_pick is False
    assert "The judge gave no reasons." in shown


def test_skip_records_nothing_and_quit_keeps_earlier_pairs() -> None:
    pairs = [judgment(a=f"implreplay-{n}") for n in range(3)]

    saved, _, status = run(pairs, Keys("y", "s", "q"))

    assert status is CheckStatus.QUIT
    assert len(saved) == 1


@pytest.mark.parametrize("stop", [EOFError, KeyboardInterrupt])
def test_closed_or_interrupted_input_drops_only_the_pair_in_hand(stop: type[BaseException]) -> None:
    pairs = [judgment(a=f"implreplay-{n}", first_reasons=(reason(),)) for n in range(3)]

    saved, _, status = run(pairs, Keys("y", "y", "y", "y", stop))

    assert status is CheckStatus.INTERRUPTED
    assert len(saved) == 1
