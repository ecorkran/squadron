"""Reading a command run's answer from its subagent's messages (slice 957 D3)."""

from __future__ import annotations

import copy
from typing import Any

import pytest

from squadron.providers.sdk.command_answer import STRUCTURED_OUTPUT_TOOL, CommandAnswerReader
from tests.providers.sdk.command_streams import (
    CommandStream,
    parse_stream,
    raw_stream,
    recorded_version,
)


def _read(raw: list[dict[str, Any]]) -> CommandAnswerReader:
    reader = CommandAnswerReader()
    for message in parse_stream(raw):
        reader.read(message)
    return reader


def _answer_and_result(raw: list[dict[str, Any]]) -> tuple[dict[str, Any], dict[str, Any]]:
    """The answering call and the tool result that follows it."""
    index = next(
        index
        for index, message in enumerate(raw)
        if message["type"] == "assistant"
        and message["message"]["content"][0].get("name") == STRUCTURED_OUTPUT_TOOL
    )
    return raw[index], raw[index + 1]


def test_the_good_stream() -> None:
    raw = raw_stream(CommandStream.GOOD)

    reader = _read(raw)

    call, _ = _answer_and_result(raw)
    assert reader.answer == call["message"]["content"][0]["input"]
    assert reader.models == ["claude-sonnet-5-6"]
    assert reader.cli_version == recorded_version()
    subagent_ids = {
        message["message"]["id"]
        for message in raw
        if message["type"] == "assistant" and message["parent_tool_use_id"]
    }
    # Fewer than the messages: one reply with several blocks arrives as several messages.
    assert reader.turns == len(subagent_ids) == 3


@pytest.mark.parametrize(
    "stream", [CommandStream.TOP_LEVEL, CommandStream.NO_ANSWER, CommandStream.LOGIN_FAILURE]
)
def test_streams_with_no_subagent_answer(stream: CommandStream) -> None:
    assert _read(raw_stream(stream)).answer is None


def test_a_top_level_answer_never_replaces_the_subagents() -> None:
    good = raw_stream(CommandStream.GOOD)
    top_level_call, _ = _answer_and_result(raw_stream(CommandStream.TOP_LEVEL))

    reader = _read([*good, top_level_call])

    assert reader.answer == _answer_and_result(good)[0]["message"]["content"][0]["input"]


def _with_second_answer(*, refused: int) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    """The good stream with two answers, one of them refused, and the two inputs."""
    raw = raw_stream(CommandStream.GOOD)
    first = _answer_and_result(raw)
    second = copy.deepcopy(first)
    second[0]["message"]["content"][0] |= {"id": "id-second", "input": {"diff_read": False}}
    second[1]["message"]["content"][0]["tool_use_id"] = "id-second"
    pairs = [first, second]
    pairs[refused][1]["message"]["content"][0]["is_error"] = True
    index = raw.index(first[1]) + 1
    inputs = [call["message"]["content"][0]["input"] for call, _ in pairs]
    return [*raw[:index], *second, *raw[index:]], inputs


def test_of_two_answers_the_one_that_was_not_refused_is_kept() -> None:
    raw, inputs = _with_second_answer(refused=0)
    assert _read(raw).answer == inputs[1]

    raw, inputs = _with_second_answer(refused=1)
    assert _read(raw).answer == inputs[0]


def test_reset_forgets_the_run_and_keeps_the_version() -> None:
    reader = _read(raw_stream(CommandStream.GOOD))

    reader.reset()

    assert (reader.answer, reader.models, reader.turns) == (None, [], 0)
    assert reader.cli_version == recorded_version()
