"""Tests for the SDK ``ResultMessage`` usage reader (slice 175 D1, D2)."""

from __future__ import annotations

import logging
from typing import Any

import pytest
from claude_agent_sdk import AssistantMessage, ResultMessage

from squadron.core.usage import TokenUsage
from squadron.providers.sdk.usage import (
    SessionCostMeter,
    SessionTokenMeter,
    read_command_usage,
    read_context_tokens,
    read_context_window,
    read_result_usage,
)
from tests.providers.sdk.command_streams import CommandStream, command_stream
from tests.providers.sdk.result_fixture import real_result_fields, real_result_message


def test_real_fixture_maps_to_d1_sums() -> None:
    fields = real_result_fields()
    usage: dict[str, Any] = fields["usage"]

    tokens, turns, cost = read_result_usage(real_result_message())

    assert tokens == TokenUsage(
        prompt=usage["input_tokens"]
        + usage["cache_read_input_tokens"]
        + usage["cache_creation_input_tokens"],
        cached=usage["cache_read_input_tokens"],
        cache_write=usage["cache_creation_input_tokens"],
        completion=usage["output_tokens"],
        reasoning=None,
    )
    assert turns == fields["num_turns"]
    assert cost == fields["total_cost_usd"]


def test_no_cache_keys_leave_cache_fields_none() -> None:
    msg = real_result_message(usage={"input_tokens": 40, "output_tokens": 3})

    tokens, _, _ = read_result_usage(msg)

    assert tokens == TokenUsage(prompt=40, cached=None, cache_write=None, completion=3)


def test_missing_input_tokens_leaves_prompt_none() -> None:
    msg = real_result_message(usage={"cache_read_input_tokens": 9, "output_tokens": 3})

    tokens, _, _ = read_result_usage(msg)

    assert tokens is not None
    assert tokens.prompt is None
    assert tokens.cached == 9


def test_usage_none_still_reads_turns_and_cost() -> None:
    msg = real_result_message(usage=None, num_turns=4, total_cost_usd=0.5)

    assert read_result_usage(msg) == (None, 4, 0.5)


def test_malformed_value_is_none_with_warning(caplog: pytest.LogCaptureFixture) -> None:
    msg = real_result_message(
        usage={"input_tokens": 10, "cache_read_input_tokens": "12", "output_tokens": 2}
    )

    with caplog.at_level(logging.WARNING, logger="squadron.providers.sdk.usage"):
        tokens, _, _ = read_result_usage(msg)

    assert tokens == TokenUsage(prompt=10, cached=None, completion=2)
    warnings = [r.getMessage() for r in caplog.records if r.levelno == logging.WARNING]
    assert len(warnings) == 1
    assert "cache_read_input_tokens" in warnings[0]


def test_bool_count_is_not_an_int() -> None:
    msg = real_result_message(usage={"input_tokens": True, "output_tokens": 2})

    tokens, _, _ = read_result_usage(msg)

    assert tokens is not None and tokens.prompt is None


def test_wrong_typed_turns_and_cost_read_as_none() -> None:
    msg = real_result_message(num_turns="3", total_cost_usd="0.1")

    _, turns, cost = read_result_usage(msg)

    assert turns is None and cost is None


class TestSessionCostMeter:
    def test_charges_the_increase_since_the_last_total(self) -> None:
        meter = SessionCostMeter()

        assert meter.charge(4.73) == pytest.approx(4.73)
        assert meter.charge(5.34) == pytest.approx(0.61)

    def test_unreported_total_charges_nothing_and_keeps_the_baseline(self) -> None:
        meter = SessionCostMeter()
        meter.charge(1.0)

        assert meter.charge(None) is None
        assert meter.charge(1.5) == pytest.approx(0.5)

    def test_a_lower_total_is_a_reset_and_is_charged_in_full(self) -> None:
        meter = SessionCostMeter()
        meter.charge(3.0)

        assert meter.charge(0.4) == pytest.approx(0.4)


def _model_usage(uncached: Any, read: int, write: int, output: int) -> dict[str, Any]:
    return {
        "inputTokens": uncached,
        "cacheReadInputTokens": read,
        "cacheCreationInputTokens": write,
        "outputTokens": output,
        "costUSD": 0.1,
    }


class TestCommandUsage:
    def test_a_recorded_command_run_is_read_from_model_usage(self) -> None:
        result = command_stream(CommandStream.GOOD)[-1]
        assert isinstance(result, ResultMessage) and result.model_usage is not None
        [entry] = result.model_usage.values()

        tokens = read_command_usage(result)

        assert read_result_usage(result)[0] == TokenUsage(0, 0, 0, 0)
        assert tokens is not None
        assert tokens.completion == entry["outputTokens"] > 0
        assert tokens.cached == entry["cacheReadInputTokens"]
        assert tokens.cache_write == entry["cacheCreationInputTokens"]
        assert tokens.prompt == (
            entry["inputTokens"] + entry["cacheReadInputTokens"] + entry["cacheCreationInputTokens"]
        )

    def test_models_are_summed(self) -> None:
        msg = real_result_message(
            model_usage={"a": _model_usage(1, 10, 100, 5), "b": _model_usage(2, 20, 200, 6)}
        )

        assert read_command_usage(msg) == TokenUsage(333, 30, 300, 11)

    @pytest.mark.parametrize("reported", [None, {}])
    def test_nothing_reported(self, reported: dict[str, Any] | None) -> None:
        assert read_command_usage(real_result_message(model_usage=reported)) is None

    def test_a_malformed_part_warns_and_keeps_the_rest(self, caplog: pytest.LogCaptureFixture) -> None:
        msg = real_result_message(model_usage={"a": "many", "b": _model_usage("x", 20, 200, 6)})

        with caplog.at_level(logging.WARNING, logger="squadron.providers.sdk.usage"):
            tokens = read_command_usage(msg)

        assert tokens == TokenUsage(None, 20, 200, 6)
        assert "model_usage for a" in caplog.text and "inputTokens" in caplog.text


class TestSessionTokenMeter:
    def test_the_second_total_charges_only_its_own_tokens(self) -> None:
        meter = SessionTokenMeter()

        assert meter.charge(TokenUsage(100, 40, 50, 9)) == TokenUsage(100, 40, 50, 9)
        assert meter.charge(None) is None
        assert meter.charge(TokenUsage(130, 60, 55, 12)) == TokenUsage(30, 20, 5, 3)

    def test_a_lower_total_is_a_reset(self) -> None:
        meter = SessionTokenMeter()
        meter.charge(TokenUsage(100, 40, 50, 9))

        assert meter.charge(TokenUsage(30, 10, 5, 2)) == TokenUsage(30, 10, 5, 2)


def _assistant(usage: dict[str, Any] | None) -> AssistantMessage:
    return AssistantMessage(content=[], model="test-model", usage=usage, message_id="msg_1")


def test_context_tokens_sum_all_three_fields(caplog: pytest.LogCaptureFixture) -> None:
    msg = _assistant(
        {
            "input_tokens": 10,
            "cache_read_input_tokens": 200,
            "cache_creation_input_tokens": 3000,
            "output_tokens": 7,
        }
    )

    with caplog.at_level(logging.DEBUG):
        assert read_context_tokens(msg) == (3210, False)
    assert caplog.records == []


def test_context_tokens_without_cache_keys() -> None:
    assert read_context_tokens(_assistant({"input_tokens": 40})) == (40, False)


def test_context_tokens_without_usage() -> None:
    assert read_context_tokens(_assistant(None)) == (None, False)


def test_context_tokens_without_input_tokens() -> None:
    msg = _assistant({"cache_read_input_tokens": 9})

    assert read_context_tokens(msg) == (None, False)


def test_context_tokens_non_int_input_is_malformed() -> None:
    assert read_context_tokens(_assistant({"input_tokens": "10"})) == (None, True)


def test_context_tokens_malformed_cache_adds_nothing(caplog: pytest.LogCaptureFixture) -> None:
    msg = _assistant(
        {"input_tokens": 10, "cache_read_input_tokens": "12", "cache_creation_input_tokens": 5}
    )

    with caplog.at_level(logging.DEBUG):
        assert read_context_tokens(msg) == (15, True)
    assert caplog.records == []


@pytest.mark.parametrize(
    ("response", "expected"),
    [
        ({"rawMaxTokens": 1_000_000}, 1_000_000),
        ({"rawMaxTokens": 0}, None),
        ({"rawMaxTokens": -5}, None),
        ({}, None),
        ({"rawMaxTokens": "1000000"}, None),
        ({"rawMaxTokens": True}, None),
    ],
)
def test_context_window(response: dict[str, Any], expected: int | None) -> None:
    assert read_context_window(response) == expected
