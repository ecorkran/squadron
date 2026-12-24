"""The SDK agent in a command run, replaying recorded streams (slice 957 D3)."""

from __future__ import annotations

import dataclasses
from typing import Any
from unittest.mock import AsyncMock

import pytest
from claude_agent_sdk import AssistantMessage, ClaudeAgentOptions, ResultMessage, TextBlock
from claude_agent_sdk import Message as SdkMessage

from squadron.core.models import Message
from squadron.core.tool_calls import TOOL_CALLS_KEY
from squadron.providers.base import (
    ANSWERING_MODELS_KEY,
    CLI_VERSION_KEY,
    COMMAND_ANSWER_KEY,
    COST_USD_KEY,
    FAILED_TOOL_CALLS_KEY,
    TOOL_CALLS_MADE_KEY,
    TURNS_KEY,
    USAGE_KEY,
)
from squadron.providers.errors import ProviderAuthError, ProviderError
from squadron.providers.sdk.agent import ClaudeSDKAgent
from squadron.providers.sdk.usage import read_command_usage
from tests.providers.sdk.command_streams import (
    CommandStream,
    command_stream,
    parse_stream,
    raw_stream,
    recorded_version,
)
from tests.providers.sdk.scripted_client import ScriptedClient, ScriptedReply, rejected_event

_COMMAND_OPTIONS = ClaudeAgentOptions(output_format={"type": "json_schema", "schema": {}})
#: Bash, Bash, Glob and Grep in the good stream; its StructuredOutput call is no tool use.
_GOOD_TOOL_CALLS = ["bash", "bash", "list_files", "grep"]


@pytest.fixture(autouse=True)
def no_waiting(monkeypatch: pytest.MonkeyPatch) -> AsyncMock:
    sleep = AsyncMock()
    monkeypatch.setattr("squadron.providers.sdk.agent.asyncio.sleep", sleep)
    return sleep


def _agent(options: ClaudeAgentOptions = _COMMAND_OPTIONS, **kwargs: Any) -> ClaudeSDKAgent:
    return ClaudeSDKAgent(
        "reviewer", options, mode="client", tools_given=["read_file", "bash"], **kwargs
    )


async def _send(agent: ClaudeSDKAgent) -> list[Message]:
    message = Message(sender="review", recipients=["reviewer"], content="/code-review high x")
    return [reply async for reply in agent.handle_message(message)]


def _result(messages: list[SdkMessage]) -> ResultMessage:
    result = messages[-1]
    assert isinstance(result, ResultMessage)
    return result


@pytest.mark.asyncio
async def test_the_final_message_carries_the_subagents_run(monkeypatch: pytest.MonkeyPatch) -> None:
    good = command_stream(CommandStream.GOOD)
    ScriptedClient(good).install(monkeypatch)

    final = (await _send(_agent()))[-1].metadata

    assert final[COMMAND_ANSWER_KEY]["diff_read"] is True
    assert final[CLI_VERSION_KEY] == recorded_version()
    assert final[ANSWERING_MODELS_KEY] == ["claude-sonnet-5-6"]
    assert final[TURNS_KEY] == 3
    assert final[USAGE_KEY] == read_command_usage(_result(good))
    assert final[COST_USD_KEY] == _result(good).total_cost_usd
    assert final[TOOL_CALLS_MADE_KEY] == len(_GOOD_TOOL_CALLS)
    assert [record.tool for record in final[TOOL_CALLS_KEY]] == _GOOD_TOOL_CALLS


@pytest.mark.asyncio
async def test_a_refused_answer_is_no_failed_tool_call(monkeypatch: pytest.MonkeyPatch) -> None:
    raw = raw_stream(CommandStream.GOOD)
    results = [m for m in raw if m["type"] == "user" and "tool_use_id" in m["message"]["content"][0]]
    results[-1]["message"]["content"][0]["is_error"] = True
    ScriptedClient(parse_stream(raw)).install(monkeypatch)

    final = (await _send(_agent()))[-1].metadata

    assert final[COMMAND_ANSWER_KEY] is None
    assert final[FAILED_TOOL_CALLS_KEY] == 0


@pytest.mark.asyncio
async def test_a_subagents_api_error_is_the_runs_own(monkeypatch: pytest.MonkeyPatch) -> None:
    failed = AssistantMessage(
        content=[TextBlock("Please run /login")],
        model="<synthetic>",
        parent_tool_use_id="id-007",
        error="authentication_failed",
    )
    script: ScriptedReply = [failed, *command_stream(CommandStream.NO_ANSWER)]

    ScriptedClient(script).install(monkeypatch)
    with pytest.raises(ProviderAuthError, match="Please run /login"):
        await _send(_agent())

    # In every other run it reaches the parent model as a tool result.
    ScriptedClient(script).install(monkeypatch)
    assert await _send(_agent(ClaudeAgentOptions()))


@pytest.mark.asyncio
async def test_a_second_command_reports_only_its_own_spend(monkeypatch: pytest.MonkeyPatch) -> None:
    first = command_stream(CommandStream.GOOD)
    result = _result(first)
    assert result.model_usage is not None and result.total_cost_usd is not None
    doubled: Any = {
        model: {key: value * 2 if isinstance(value, int) else value for key, value in entry.items()}
        for model, entry in result.model_usage.items()
    }
    total = dataclasses.replace(result, model_usage=doubled, total_cost_usd=result.total_cost_usd + 0.5)
    init_less = [m for m in first[:-1] if getattr(m, "subtype", None) != "init"]
    client = ScriptedClient(first, [*init_less, total]).install(monkeypatch)
    agent = _agent()

    before = (await _send(agent))[-1].metadata
    after = (await _send(agent))[-1].metadata

    assert len(client.options) == 1
    assert after[USAGE_KEY] == before[USAGE_KEY] == read_command_usage(result)
    assert after[COST_USD_KEY] == pytest.approx(0.5)
    assert after[TURNS_KEY] == before[TURNS_KEY]
    assert after[CLI_VERSION_KEY] == recorded_version()


@pytest.mark.asyncio
@pytest.mark.parametrize("position", [0, -1], ids=["before the answer", "after the answer"])
async def test_a_throttle_goes_on_reading_the_same_command(
    monkeypatch: pytest.MonkeyPatch, no_waiting: AsyncMock, position: int
) -> None:
    script = list(command_stream(CommandStream.GOOD))
    script.insert(position, rejected_event())
    client = ScriptedClient(script).install(monkeypatch)

    replies = await _send(_agent())

    assert len(client.queries) == 1
    no_waiting.assert_awaited_once()
    assert [bool(m.metadata.get(COMMAND_ANSWER_KEY)) for m in replies].count(True) == 1


@pytest.mark.asyncio
async def test_throttles_past_the_retries_are_a_plain_provider_error(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    ScriptedClient([rejected_event()] * 3).install(monkeypatch)

    with pytest.raises(ProviderError) as caught:
        await _send(_agent(max_rate_limit_retries=2))

    assert type(caught.value) is ProviderError


@pytest.mark.asyncio
async def test_no_answer_is_stamped_without_a_result(monkeypatch: pytest.MonkeyPatch) -> None:
    ScriptedClient(command_stream(CommandStream.GOOD)[:-1]).install(monkeypatch)

    replies = await _send(_agent())

    assert not any(COMMAND_ANSWER_KEY in reply.metadata for reply in replies)
