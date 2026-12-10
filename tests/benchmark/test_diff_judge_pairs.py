"""Contestants, pairing, pair states and forfeits (slice 426 Task 27; slice 428 D8, D14)."""

from __future__ import annotations

from dataclasses import replace
from datetime import UTC, datetime
from math import comb

import pytest

from squadron.benchmark.diff_pairs import (
    FIRST_REVIEW_SUFFIX,
    REFERENCE_PREFIX,
    ContestantKind,
    Pair,
    PairState,
    ReferenceAbsentError,
    ReplayInput,
    contestants_for,
    forfeit_for,
    forfeit_judgment,
    pair_state,
    pairs_for,
)
from squadron.metrology.benchmark_replay_enums import AbsenceClass, ProducerOutcome
from squadron.metrology.replay_models import PairOutcome
from tests.benchmark.diff_judge_support import (
    CONFIG_ABSENCES,
    HARNESS_ABSENCES,
    diff_text,
    grid,
    replay_input,
)
from tests.benchmark.slice_case_support import judge_ref
from tests.benchmark.slice_runner_support import slice_case

CASE = slice_case()
REFERENCE_DIFF = diff_text("reference")


def _pairs(aliases: dict[str, int]) -> list[Pair]:
    """The writer pairs and the shipped-code pairs; before/after pairs are tested below."""
    pairs = pairs_for(contestants_for(CASE, grid(CASE, aliases), REFERENCE_DIFF))
    return [pair for pair in pairs if not pair.before_after]


def test_two_configs_at_k3_give_nine_pairs() -> None:
    assert len(_pairs({"opus": 3, "sol": 3})) == 9


@pytest.mark.parametrize("configs, k", [(2, 2), (3, 2), (3, 3), (4, 1)])
def test_c_configs_at_k_samples_give_the_designs_count(configs: int, k: int) -> None:
    aliases = {f"cfg{n}": k for n in range(configs)}

    assert len(_pairs(aliases)) == k * comb(configs, 2) + k * configs


def test_no_pair_is_within_one_config() -> None:
    for pair in _pairs({"opus": 3, "sol": 2}):
        assert pair.a.config != pair.b.config


def test_cross_config_pairs_match_sample_numbers() -> None:
    cross = [p for p in _pairs({"opus": 3, "sol": 3}) if p.between_writers]

    assert [(p.a.sample, p.b.sample) for p in cross] == [(1, 1), (2, 2), (3, 3)]


def test_each_replay_appears_against_the_reference_once() -> None:
    pairs = _pairs({"opus": 2, "sol": 2})
    against_reference = [p.a.ref for p in pairs if p.versus_reference]

    assert len(against_reference) == len(set(against_reference)) == 4
    assert all(
        p.b.ref == f"{REFERENCE_PREFIX}{CASE.reference_sha}" for p in pairs if p.versus_reference
    )


def test_pair_order_is_deterministic() -> None:
    inputs = grid(CASE, {"opus": 2, "sol": 2})
    forward = pairs_for(contestants_for(CASE, inputs, REFERENCE_DIFF))
    backward = pairs_for(contestants_for(CASE, list(reversed(inputs)), REFERENCE_DIFF))

    assert [(p.a.ref, p.b.ref) for p in forward] == [(p.a.ref, p.b.ref) for p in backward]


def test_a_config_with_a_missing_sample_number_pairs_only_the_samples_that_exist() -> None:
    inputs = [*grid(CASE, {"opus": 3}), *[replay_input(CASE, "sol", s) for s in (1, 3)]]

    cross = [p for p in pairs_for(contestants_for(CASE, inputs, REFERENCE_DIFF)) if p.between_writers]

    assert sorted((p.a.sample, p.b.sample) for p in cross) == [(1, 1), (3, 3)]


@pytest.mark.parametrize("absence", CONFIG_ABSENCES)
def test_each_config_absence_forfeits_to_the_other_side(absence: object) -> None:
    inputs = [
        replay_input(CASE, "opus", 1),
        replay_input(CASE, "sol", 1, outcome=absence),  # type: ignore[arg-type]
    ]
    pairs = pairs_for(contestants_for(CASE, inputs, REFERENCE_DIFF))
    cross = next(p for p in pairs if p.between_writers)
    against_reference = next(p for p in pairs if p.versus_reference and p.a.label == "sol")

    assert cross.a.label == "opus" or cross.b.label == "opus"
    winner = PairOutcome.A if cross.a.label == "opus" else PairOutcome.B
    assert forfeit_for(cross) is winner
    assert forfeit_for(against_reference) is PairOutcome.B  # the reference wins


def test_both_sides_absent_is_a_tie() -> None:
    inputs = [
        replay_input(CASE, "opus", 1, outcome=CONFIG_ABSENCES[0]),
        replay_input(CASE, "sol", 1, outcome=CONFIG_ABSENCES[1]),
    ]
    cross = next(
        p for p in pairs_for(contestants_for(CASE, inputs, REFERENCE_DIFF)) if p.between_writers
    )

    assert forfeit_for(cross) is PairOutcome.TIE


def test_two_present_sides_are_not_a_forfeit() -> None:
    assert all(forfeit_for(p) is None for p in _pairs({"opus": 1, "sol": 1}))


def test_an_absent_reference_raises() -> None:
    contestants = contestants_for(CASE, grid(CASE, {"opus": 1}), REFERENCE_DIFF)
    reference = next(c for c in contestants if c.kind is ContestantKind.REFERENCE)
    broken = [c for c in contestants if c is not reference] + [
        type(reference)(**{**reference.__dict__, "diff": None, "absence": None})
    ]
    pair = next(p for p in pairs_for(broken) if p.versus_reference)

    with pytest.raises(ReferenceAbsentError):
        forfeit_for(pair)


def test_a_forfeit_validates_as_a_judgment_with_no_calls() -> None:
    inputs = [replay_input(CASE, "opus", 1), replay_input(CASE, "sol", 1, outcome=CONFIG_ABSENCES[0])]
    pair = next(
        p for p in pairs_for(contestants_for(CASE, inputs, REFERENCE_DIFF)) if p.between_writers
    )
    outcome = forfeit_for(pair)
    assert outcome is not None

    judgment = forfeit_judgment(
        benchmark_id="bench-3f9c0a1b2c3d4e5f",
        case_id=CASE.case_id,
        pair=pair,
        outcome=outcome,
        diff_hashes={pair.a.ref: "a" * 64, pair.b.ref: "b" * 64},
        judge=judge_ref(),
        max_prompt_chars=400000,
        created_at=datetime(2026, 11, 15, tzinfo=UTC),
    )

    assert judgment.forfeit and judgment.first_call is None and judgment.second_call is None
    present = pair.a if pair.a.present else pair.b
    absent = pair.b if pair.a.present else pair.a
    hashes = {pair.a.ref: judgment.a_diff, pair.b.ref: judgment.b_diff}
    assert hashes[present.ref] is not None
    assert hashes[absent.ref] is None


def test_contestants_refuse_a_committed_replay_with_no_diff() -> None:
    committed = replay_input(CASE, "opus", 1)
    with pytest.raises(ValueError, match="no diff"):
        contestants_for(CASE, [committed._replace(diff=None)], REFERENCE_DIFF)


def test_a_harness_absent_replay_is_a_contestant_carrying_its_absence() -> None:
    harness = replay_input(CASE, "opus", 1, outcome=HARNESS_ABSENCES[0])

    replay = next(
        c for c in contestants_for(CASE, [harness], REFERENCE_DIFF) if c.kind is ContestantKind.REPLAY
    )

    assert (replay.absence, replay.absence_class) == (HARNESS_ABSENCES[0], AbsenceClass.HARNESS)
    assert replay.diff is None


# --- Slice 428 D8, D14: before-review contestants, pair order and pair states ---


def _states(inputs: list[ReplayInput]) -> list[tuple[Pair, PairState]]:
    return [
        (pair, pair_state(pair)) for pair in pairs_for(contestants_for(CASE, inputs, REFERENCE_DIFF))
    ]


def _kinds(pairs: list[Pair]) -> list[str]:
    return [
        "before_after" if p.before_after else "shipped" if p.versus_reference else "writers"
        for p in pairs
    ]


def _with_first_reviews(aliases: dict[str, int]) -> list[ReplayInput]:
    return [
        replay_input(CASE, alias, s, first_review=diff_text(f"{alias}{s}-before"))
        for alias, k in aliases.items()
        for s in range(1, k + 1)
    ]


def test_pairs_come_in_the_fixed_order_four_writers_give_6_4_and_4() -> None:
    pairs = pairs_for(
        contestants_for(
            CASE,
            _with_first_reviews({"a": 1, "b": 1, "c": 1, "d": 1}),
            REFERENCE_DIFF,
        )
    )

    kinds = _kinds(pairs)

    assert kinds == ["writers"] * 6 + ["shipped"] * 4 + ["before_after"] * 4
    assert kinds.count("writers") == comb(4, 2)


def test_a_before_review_result_is_its_own_contestant_kind_paired_with_its_replay() -> None:
    inputs = _with_first_reviews({"opus": 1, "sol": 1})
    pairs = pairs_for(contestants_for(CASE, inputs, REFERENCE_DIFF))

    for pair in (p for p in pairs if p.before_after):
        assert pair.a.kind is ContestantKind.FIRST_REVIEW
        assert pair.a.ref == f"{pair.b.ref}{FIRST_REVIEW_SUFFIX}"
        assert pair.b.kind is ContestantKind.REPLAY
        assert pair.a.config == pair.b.config and pair.a.sample == pair.b.sample
    assert not any(p.between_writers and p.a.kind is ContestantKind.FIRST_REVIEW for p in pairs)


def test_review_passed_first_time_makes_an_unchanged_before_after_pair() -> None:
    same = diff_text("opus1")
    inputs = [replay_input(CASE, "opus", 1, first_review=same)]

    (pair, state), *_ = [ps for ps in _states(inputs) if ps[0].before_after]

    assert state is PairState.UNCHANGED


def test_a_revised_result_is_a_judged_before_after_pair() -> None:
    inputs = [replay_input(CASE, "opus", 1, first_review=diff_text("opus1-before"))]

    states = [state for pair, state in _states(inputs) if pair.before_after]

    assert states == [PairState.JUDGE]


def test_a_replay_with_no_before_review_diff_has_an_unknown_before_after_pair() -> None:
    inputs = [replay_input(CASE, "opus", 1)]

    states = {
        pair.versus_reference: state for pair, state in _states(inputs) if not pair.between_writers
    }

    assert [s for p, s in _states(inputs) if p.before_after] == [PairState.UNKNOWN]
    assert states[True] is PairState.JUDGE


@pytest.mark.parametrize("absence", CONFIG_ABSENCES)
def test_a_config_absence_forfeits_its_writer_and_shipped_pairs_but_not_its_before_after(
    absence: ProducerOutcome,
) -> None:
    inputs = [
        replay_input(CASE, "opus", 1, first_review=diff_text("o-before")),
        replay_input(CASE, "sol", 1, outcome=absence, first_review=diff_text("s-before")),
    ]

    by_kind = {}
    for pair, state in _states(inputs):
        label = pair.a.label if pair.versus_reference or pair.before_after else "cross"
        by_kind[(_kinds([pair])[0], label)] = state

    assert by_kind[("writers", "cross")] is PairState.FORFEIT
    assert by_kind[("shipped", "sol")] is PairState.FORFEIT
    assert by_kind[("shipped", "opus")] is PairState.JUDGE
    assert by_kind[("before_after", "opus")] is PairState.JUDGE
    # A cost_cap replay that stored a before-review diff: still unknown, never a forfeit.
    assert by_kind[("before_after", "sol")] is PairState.UNKNOWN


@pytest.mark.parametrize("absence", HARNESS_ABSENCES)
def test_a_harness_absence_skips_all_its_pairs_and_leaves_the_others_judged(
    absence: ProducerOutcome,
) -> None:
    inputs = [
        replay_input(CASE, "opus", 1, first_review=diff_text("o-before")),
        replay_input(CASE, "sol", 1, outcome=absence),
    ]

    for pair, state in _states(inputs):
        touches_sol = "sol" in (pair.a.label, pair.b.label)
        assert (state is PairState.SKIPPED) == touches_sol, (pair.a.ref, pair.b.ref, state)


def test_two_config_absences_are_a_tie_forfeit_and_a_config_with_a_harness_absence_is_skipped() -> None:
    both = [
        replay_input(CASE, "opus", 1, outcome=ProducerOutcome.COST_CAP),
        replay_input(CASE, "sol", 1, outcome=ProducerOutcome.COST_CAP),
    ]
    mixed = [
        replay_input(CASE, "opus", 1, outcome=ProducerOutcome.COST_CAP),
        replay_input(CASE, "sol", 1, outcome=ProducerOutcome.ENVIRONMENT_FAILED),
    ]

    (tie_pair, tie_state) = next(ps for ps in _states(both) if ps[0].between_writers)
    (mixed_pair, mixed_state) = next(ps for ps in _states(mixed) if ps[0].between_writers)

    assert tie_state is PairState.FORFEIT and forfeit_for(tie_pair) is PairOutcome.TIE
    assert mixed_state is PairState.SKIPPED


def test_identical_writer_diffs_are_unchanged() -> None:
    inputs = [replay_input(CASE, "opus", 1), replay_input(CASE, "sol", 1)]
    sol = inputs[1]
    inputs[1] = sol._replace(diff=inputs[0].diff)

    state = next(s for p, s in _states(inputs) if p.between_writers)

    assert state is PairState.UNCHANGED


def test_an_absent_reference_diff_raises_when_the_state_is_taken() -> None:
    contestants = contestants_for(CASE, grid(CASE, {"opus": 1}), REFERENCE_DIFF)
    broken = [replace(c, diff=None) if c.kind is ContestantKind.REFERENCE else c for c in contestants]
    pair = next(p for p in pairs_for(broken) if p.versus_reference)

    with pytest.raises(ReferenceAbsentError):
        pair_state(pair)
