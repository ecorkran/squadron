"""Benchmark id, config key and replay record ids (slice 424 Task 22)."""

from __future__ import annotations

import inspect
import re

import pytest

from squadron.benchmark.bench_plan import (
    BenchConfig,
    ReplayIdError,
    benchmark_id,
    build_plan,
    config_key,
    replay_record_id,
)
from squadron.metrology.benchmark_replay_enums import ReplayArm
from tests.benchmark.support import producer_only_arms

OPUS = BenchConfig(alias="opus", model="claude-opus-5-5", profile="sdk", effort_configured="high")
SOL = BenchConfig(alias="sol", model="sol-model", profile="openai-oauth", effort_configured=None)
CASE_ID = "case-0123456789abcdef"
ARM = ReplayArm.PRODUCER_ONLY


def _id(**changes: object) -> str:
    args: dict[str, object] = {
        "set_name": "fixes",
        "set_version": 1,
        "config_keys": [config_key(OPUS), config_key(SOL)],
        "samples": 3,
    }
    args.update(changes)
    return benchmark_id(**args)  # type: ignore[arg-type]


class TestConfigKey:
    def test_is_canonical_json_of_the_four_fields(self) -> None:
        assert config_key(OPUS) == (
            '{"alias":"opus","effort_configured":"high","model":"claude-opus-5-5","profile":"sdk"}'
        )

    def test_none_fields_are_kept_distinct_from_values(self) -> None:
        assert config_key(SOL) != config_key(
            SOL.__class__(**{**SOL.__dict__, "effort_configured": "low"})
        )
        assert '"effort_configured":null' in config_key(SOL)


class TestBenchmarkId:
    def test_has_prefix_and_sixteen_hex_digits(self) -> None:
        assert re.fullmatch(r"bench-[0-9a-f]{16}", _id())

    def test_stable_across_calls_and_config_order(self) -> None:
        reversed_keys = [config_key(SOL), config_key(OPUS)]
        assert _id() == _id() == _id(config_keys=reversed_keys)

    @pytest.mark.parametrize(
        "changes",
        [
            {"samples": 4},
            {"set_version": 2},
            {"set_name": "other"},
            {"config_keys": [config_key(OPUS)]},
            {
                "config_keys": [
                    config_key(OPUS),
                    config_key(BenchConfig("sol2", "sol-model", "openai-oauth", None)),
                ]
            },
            {
                "config_keys": [
                    config_key(OPUS),
                    config_key(BenchConfig("sol", "sol-model", "openai-oauth", "low")),
                ]
            },
            {
                "config_keys": [
                    config_key(OPUS),
                    config_key(BenchConfig("sol", "sol-model", "sdk", None)),
                ]
            },
        ],
        ids=["samples", "set-version", "set-name", "fewer-configs", "alias", "effort", "profile"],
    )
    def test_each_identity_input_changes_the_id(self, changes: dict[str, object]) -> None:
        assert _id(**changes) != _id()

    def test_no_cap_can_enter_the_identity(self) -> None:
        names = inspect.signature(benchmark_id).parameters
        assert not [name for name in names if "cap" in name or "cost" in name]


class TestReplayRecordId:
    def test_segments_have_the_exact_lengths(self) -> None:
        record_id = replay_record_id(_id(), CASE_ID, config_key(OPUS), 0, ARM)
        assert re.fullmatch(r"implreplay-[0-9a-f]{12}-[0-9a-f]{12}-[0-9a-f]{8}-s0", record_id)

    def test_segments_come_from_the_benchmark_and_case_ids(self) -> None:
        benchmark = _id()
        record_id = replay_record_id(benchmark, CASE_ID, config_key(OPUS), 2, ARM)
        assert record_id.startswith(f"implreplay-{benchmark[6:18]}-{CASE_ID[5:17]}-")
        assert record_id.endswith("-s2")

    def test_two_samples_differ_only_in_the_suffix(self) -> None:
        first = replay_record_id(_id(), CASE_ID, config_key(OPUS), 0, ARM)
        second = replay_record_id(_id(), CASE_ID, config_key(OPUS), 1, ARM)
        assert first != second
        assert first.rsplit("-s", 1)[0] == second.rsplit("-s", 1)[0]

    def test_different_configs_differ_in_the_config_segment(self) -> None:
        opus = replay_record_id(_id(), CASE_ID, config_key(OPUS), 0, ARM)
        sol = replay_record_id(_id(), CASE_ID, config_key(SOL), 0, ARM)
        assert opus.split("-")[3] != sol.split("-")[3]

    def test_stable_across_calls(self) -> None:
        args = (_id(), CASE_ID, config_key(OPUS), 0, ARM)
        assert replay_record_id(*args) == replay_record_id(*args)

    @pytest.mark.parametrize("case_id", ["case-0123456789a", "case-", "", "0123456789abcdef0123"])
    def test_short_or_unprefixed_case_id_raises_a_clear_error(self, case_id: str) -> None:
        with pytest.raises(ReplayIdError, match="case id"):
            replay_record_id(_id(), case_id, config_key(OPUS), 0, ARM)

    def test_short_benchmark_id_raises_a_clear_error(self) -> None:
        with pytest.raises(ReplayIdError, match="benchmark id"):
            replay_record_id("bench-0123", CASE_ID, config_key(OPUS), 0, ARM)

    def test_producer_only_id_is_the_id_made_before_arms_existed(self) -> None:
        # Pinned from the pre-arm implementation: every stored record keeps this id.
        benchmark = benchmark_id("fixes", 1, [config_key(OPUS)], 3)
        assert benchmark == "bench-20627a8e46736dd1"
        assert replay_record_id(benchmark, CASE_ID, config_key(OPUS), 0, ARM) == (
            "implreplay-20627a8e4673-0123456789ab-b50bb3b0-s0"
        )

    def test_review_loop_id_appends_the_arm_value(self) -> None:
        base = replay_record_id(_id(), CASE_ID, config_key(OPUS), 1, ReplayArm.PRODUCER_ONLY)
        loop = replay_record_id(_id(), CASE_ID, config_key(OPUS), 1, ReplayArm.REVIEW_LOOP)
        assert loop == f"{base}-{ReplayArm.REVIEW_LOOP.value}"


def _both_arms(case_id: str) -> tuple[ReplayArm, ...]:
    return (ReplayArm.PRODUCER_ONLY, ReplayArm.REVIEW_LOOP)


class TestPlanArms:
    def _plan(self, arms_for):  # type: ignore[no-untyped-def]
        return build_plan(
            set_name="fixes",
            set_version=1,
            case_ids=[CASE_ID, "case-fedcba9876543210"],
            configs=[OPUS, SOL],
            samples=2,
            existing_record_ids=(),
            arms_for=arms_for,
        )

    def test_producer_only_plan_keeps_order_and_record_ids(self) -> None:
        plan = self._plan(producer_only_arms)
        assert len(plan.replays) == 8
        assert plan.benchmark_id == _id(samples=2)
        expected = [
            replay_record_id(plan.benchmark_id, case_id, config_key(config), sample, ARM)
            for case_id in (CASE_ID, "case-fedcba9876543210")
            for sample in range(2)
            for config in (OPUS, SOL)
        ]
        assert [r.record_id for r in plan.replays] == expected
        assert {r.arm for r in plan.replays} == {ARM}

    def test_both_arms_double_the_replays_arm_innermost_and_keep_the_benchmark_id(self) -> None:
        single = self._plan(producer_only_arms)
        both = self._plan(_both_arms)
        assert both.benchmark_id == single.benchmark_id
        assert len(both.replays) == 2 * len(single.replays)
        assert [r.arm for r in both.replays[:4]] == [
            ReplayArm.PRODUCER_ONLY,
            ReplayArm.REVIEW_LOOP,
            ReplayArm.PRODUCER_ONLY,
            ReplayArm.REVIEW_LOOP,
        ]
        assert [r.record_id for r in both.replays if r.arm is ARM] == [
            r.record_id for r in single.replays
        ]

    def test_arms_are_chosen_per_case(self) -> None:
        plan = self._plan(lambda case_id: _both_arms(case_id) if case_id == CASE_ID else (ARM,))
        assert len(plan.replays) == 4 * 2 + 4
