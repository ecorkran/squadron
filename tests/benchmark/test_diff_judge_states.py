"""Judging pair by pair: forfeits, skips and unchanged pairs (slice 428 D8, D14).

These pin the reversal of 426's whole-case refusal: one absent replay no longer stops its
case, and each absence affects only its own pairs.
"""

from __future__ import annotations

from pathlib import Path

import pytest

from squadron.metrology.benchmark_replay_enums import ProducerOutcome
from squadron.metrology.replay_models import PairOutcome
from tests.benchmark.diff_judge_run_support import (
    ScriptedDispatcher,
    World,
    case_named,
    make_world,
    plan_of,
    run_plan,
)
from tests.benchmark.diff_judge_support import diff_text, replay_input


def _stored(world: World) -> list[tuple[str, str, bool, PairOutcome | None]]:
    """``(a label, b label, forfeit, outcome)`` of every stored judgment."""
    label = {item.record_id: item.replay.config.alias for item in world.inputs}
    return sorted(
        (
            label.get(j.a, j.a.split(":")[0]),
            label.get(j.b, j.b.split(":")[0]),
            j.forfeit,
            j.outcome,
        )
        for j in world.store.diff_judgments_for(world.run.benchmark_id)
    )


def test_a_review_that_passed_first_time_is_unchanged_no_call_and_no_record(tmp_path: Path) -> None:
    world = make_world(tmp_path, cases={"one": {"opus": 1}})
    item = world.inputs[0]
    assert item.diff is not None
    world.inputs[0] = replay_input(case_named(world), "opus", 1, first_review=item.diff)

    plan = plan_of(world)
    dispatcher = ScriptedDispatcher()
    result, _ = run_plan(world, plan, dispatcher, lock_root=tmp_path / "locks")

    assert plan.unchanged == 1 and plan.unknown == 0
    assert result.summary.judged == 1  # only opus against the shipped code
    assert len(dispatcher.prompts) == 2
    assert [(a, b) for a, b, _, _ in _stored(world)] == [("opus", "reference")]


def test_a_revised_result_is_judged_against_its_before_review_result(tmp_path: Path) -> None:
    world = make_world(tmp_path, cases={"one": {"opus": 1}})
    world.inputs[0] = replay_input(case_named(world), "opus", 1, first_review=diff_text("opus1-before"))

    plan = plan_of(world)
    result, lines = run_plan(world, plan, ScriptedDispatcher(), lock_root=tmp_path / "locks")

    assert result.summary.judged == 2
    assert any("opus s1 before review vs opus s1" in line for line in lines)


def test_a_replay_with_no_before_review_result_has_no_before_after_pair(tmp_path: Path) -> None:
    world = make_world(tmp_path, cases={"one": {"opus": 1}})

    plan = plan_of(world)

    assert plan.unknown == 1
    assert plan.pairs == 1  # opus against the shipped code; the case is still planned


def test_a_cost_capped_writer_loses_its_pairs_and_the_rest_are_judged(tmp_path: Path) -> None:
    world = make_world(
        tmp_path,
        cases={"one": {"opus": 1}},
        absent={"one": {"sol": ProducerOutcome.COST_CAP}},
    )

    plan = plan_of(world)
    result, _ = run_plan(world, plan, ScriptedDispatcher(), lock_root=tmp_path / "locks")

    stored = _stored(world)
    assert result.summary.forfeits == 2 and result.summary.judged == 1
    assert ("opus", "sol", True, PairOutcome.A) in stored or (
        "sol",
        "opus",
        True,
        PairOutcome.B,
    ) in stored
    assert ("opus", "reference", False, PairOutcome.INCONSISTENT) in stored
    assert ("reference", "sol", True, PairOutcome.A) in stored or (
        "sol",
        "reference",
        True,
        PairOutcome.B,
    ) in stored


@pytest.mark.parametrize("outcome", [ProducerOutcome.ENVIRONMENT_FAILED, ProducerOutcome.REVIEW_FAILED])
def test_a_harness_absent_writer_has_its_pairs_skipped_and_the_rest_are_judged(
    tmp_path: Path, outcome: ProducerOutcome
) -> None:
    world = make_world(tmp_path, cases={"one": {"opus": 1}}, absent={"one": {"sol": outcome}})

    plan = plan_of(world)
    result, _ = run_plan(world, plan, ScriptedDispatcher(), lock_root=tmp_path / "locks")

    assert plan.skipped == 3  # sol against opus, against the shipped code, and before/after
    assert (result.summary.forfeits, result.summary.judged) == (0, 1)
    assert all("sol" not in (a, b) for a, b, _, _ in _stored(world))
    assert result.skipped == 3


def test_a_retried_harness_replay_has_its_pairs_planned_afresh(tmp_path: Path) -> None:
    world = make_world(
        tmp_path,
        cases={"one": {"opus": 1}},
        absent={"one": {"sol": ProducerOutcome.ENVIRONMENT_FAILED}},
    )
    first = plan_of(world)
    run_plan(world, first, ScriptedDispatcher(), lock_root=tmp_path / "locks")
    assert all("sol" not in (a, b) for a, b, _, _ in _stored(world))

    # `run --retry-harness` replaces the absent replay with a committed one.
    index = next(i for i, item in enumerate(world.inputs) if item.replay.config.alias == "sol")
    world.inputs[index] = replay_input(case_named(world), "sol", 1)
    again = plan_of(world)
    result, _ = run_plan(world, again, ScriptedDispatcher(), lock_root=tmp_path / "locks")

    assert again.skipped == 0
    assert again.pairs == 2  # sol against opus and against the shipped code
    assert result.summary.judged == 2
    assert any("sol" in (a, b) for a, b, _, _ in _stored(world))
