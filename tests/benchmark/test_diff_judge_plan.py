"""The judge plan's pairs, forfeits and counts (slice 426, Task 32)."""

from __future__ import annotations

from pathlib import Path

from squadron.benchmark.diff_judge_runner import judge_lock_path
from squadron.metrology.benchmark_replay_enums import ProducerOutcome
from tests.benchmark.diff_judge_run_support import (
    ScriptedDispatcher,
    World,
    case_named,
    make_world,
    plan_of,
    run_plan,
)
from tests.benchmark.diff_judge_support import diff_text

# A hand-built run:
#   case "fits":   opus and sol at k = 2, no absence  -> 2 cross + 4 reference pairs = 6, no forfeit
#   case "forfeit": opus k = 1, sol absent (no_commit) -> 1 cross + 2 reference pairs = 3, all forfeits
#                   except opus vs reference
#   case "big":    its reference diff is huge          -> over size
#   case "harness": sol has a harness absence          -> sol's 3 pairs skipped, opus judged
# No replay stored a before-review diff, so every before/after pair is unknown (a harness-
# absent replay's is skipped).
CASES = {
    "fits": {"opus": 2, "sol": 2},
    "forfeit": {"opus": 1},
    "big": {"opus": 1, "sol": 1},
    "harness": {"opus": 1},
}
ABSENT = {
    "forfeit": {"sol": ProducerOutcome.NO_COMMIT},
    "harness": {"sol": ProducerOutcome.NO_RUN_STATE},
}
SMALL_LIMIT = 4000


def _world(tmp_path: Path) -> World:
    world = make_world(tmp_path, cases=CASES, absent=ABSENT)
    huge = b"".join(diff_text(f"huge{n}") for n in range(200))
    world.reference_diffs[case_named(world, 2).case_id] = huge
    return world


def test_the_plan_counts_match_a_hand_built_run(tmp_path: Path) -> None:
    world = _world(tmp_path)

    plan = plan_of(world, limit=SMALL_LIMIT)

    assert [cp.case.case_id for cp in plan.cases] == [case_named(world, n).case_id for n in range(4)]
    # "big": its two pairs against the huge shipped diff are over size; its writers' pair is planned.
    assert [c.case_id for c, _ in plan.over_size] == [case_named(world, 2).case_id] * 2
    fits, forfeit, big, harness = plan.cases
    assert len(big.pairs) == 1
    assert len(harness.pairs) == 1 and harness.forfeits == 0
    assert len(fits.pairs) == 2 + 4 and fits.forfeits == 0
    assert len(forfeit.pairs) == 1 + 2 and forfeit.forfeits == 2  # sol's two pairs are forfeits
    assert plan.pairs == 11 and plan.forfeits == 2
    assert plan.calls == 2 * (11 - 2)
    assert (plan.skipped, plan.unchanged, plan.unknown) == (3, 0, 9)
    assert plan.case_count == 4


def test_a_recorded_pair_is_excluded_from_the_pairs_needing_calls(tmp_path: Path) -> None:
    world = _world(tmp_path)
    first = plan_of(world, limit=SMALL_LIMIT)
    result, _ = run_plan(world, first, ScriptedDispatcher(), lock_root=tmp_path / "locks")
    assert result.summary.judged > 0

    again = plan_of(world, limit=SMALL_LIMIT)

    assert again.pairs == 0 and again.calls == 0
    assert [cp.case.case_id for cp in again.cases] == [cp.case.case_id for cp in first.cases]


def test_a_case_whose_limit_now_fits_is_planned_for_judging(tmp_path: Path) -> None:
    world = _world(tmp_path)
    big = case_named(world, 2)

    tight = plan_of(world, limit=SMALL_LIMIT)
    roomy = plan_of(world)

    assert big.case_id in {c.case_id for c, _ in tight.over_size}
    assert big.case_id not in {c.case_id for c, _ in roomy.over_size}
    assert big.case_id in {cp.case.case_id for cp in roomy.cases}


def test_the_plan_names_each_over_size_pair_with_its_length_and_refs(tmp_path: Path) -> None:
    plan = plan_of(_world(tmp_path), limit=SMALL_LIMIT)

    assert len(plan.over_size) == 2
    for _, over in plan.over_size:
        assert over.prompt_chars > SMALL_LIMIT
        assert over.refs[1].startswith("reference:")  # the shipped code is the huge side


def test_a_judged_pair_is_not_counted_over_size_after_the_limit_drops(tmp_path: Path) -> None:
    world = _world(tmp_path)
    big = case_named(world, 2)
    first = plan_of(world)
    run_plan(world, first, ScriptedDispatcher(), lock_root=tmp_path / "locks")

    again = plan_of(world, limit=1)  # everything is over the limit now, but all is judged

    assert not [c for c, _ in again.over_size if c.case_id == big.case_id]


def test_the_lock_file_is_the_judges_own(tmp_path: Path) -> None:
    path = judge_lock_path(tmp_path, "bench-3f9c0a1b2c3d4e5f")

    assert path.name == "bench-3f9c0a1b2c3d4e5f.judge.lock"
