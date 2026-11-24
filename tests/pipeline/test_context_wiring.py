"""The context gauge is wired through the session, its hook and the turn tracker (slice 951)."""

from __future__ import annotations

import logging
from typing import Any
from unittest.mock import MagicMock, patch

import pytest
from claude_agent_sdk import HookContext

from squadron.pipeline import sdk_session
from squadron.pipeline.context_ceiling import RotationCause
from tests.pipeline.conftest import (
    ScriptedClient,
    scripted_session,
    sdk_context_message,
    sdk_result,
    sdk_text,
)

_HOOK_CONTEXT: HookContext = {"signal": None}


async def _open_session() -> tuple[sdk_session.SDKExecutionSession, dict[str, Any]]:
    """``open_pipeline_session`` with the SDK client patched; returns it and the options built."""
    captured: dict[str, Any] = {}

    async def connected() -> None:
        return None

    def fake_client(*, options: Any) -> MagicMock:
        captured["options"] = options
        client = MagicMock()
        client.connect = MagicMock(side_effect=connected)
        return client

    with (
        patch.object(sdk_session, "ClaudeSDKClient", side_effect=fake_client),
        patch.object(sdk_session, "get_typed_config", return_value=False),
    ):
        session = await sdk_session.open_pipeline_session()
    return session, captured


@pytest.mark.asyncio
async def test_the_installed_post_tool_use_hook_reads_the_sessions_gauge() -> None:
    session, captured = await _open_session()
    (matcher,) = captured["options"].hooks["PostToolUse"]
    (hook,) = matcher.hooks

    session.context_gauge.stop_requested = True
    result = await hook({"tool_name": "Read"}, "tool-1", _HOOK_CONTEXT)

    assert result["continue_"] is False
    assert session.context_gauge.stop_cause is RotationCause.CEILING


@pytest.mark.asyncio
async def test_main_agent_stream_feeds_the_gauge_by_distinct_request() -> None:
    client = ScriptedClient(
        [
            sdk_context_message(1000, "req-1"),
            sdk_context_message(1000, "req-1"),  # same request, second content block
            sdk_context_message(900, "sub-req", parent_tool_use_id="toolu_sub"),  # a subagent
            sdk_context_message(1500, "req-2"),
            sdk_result(),
        ]
    )
    session = scripted_session(client)

    await session.dispatch("p", enforce_ceiling=False)

    gauge = session.context_gauge
    assert gauge.requests == 2
    assert gauge.tokens_sum == 2500
    assert gauge.peak_tokens == 1500
    assert gauge.last_tokens == 1500


@pytest.mark.asyncio
async def test_a_malformed_usage_field_on_several_messages_warns_once(
    caplog: pytest.LogCaptureFixture,
) -> None:
    messages: list[object] = []
    for index in range(3):
        message = sdk_context_message(1000, f"req-{index}")
        message.usage["cache_read_input_tokens"] = "oops"  # type: ignore[attr-defined]
        messages.append(message)
    session = scripted_session(ScriptedClient([*messages, sdk_text("done"), sdk_result()]))

    with caplog.at_level(logging.WARNING):
        await session.dispatch("p", enforce_ceiling=False)

    warnings = [r for r in caplog.records if "malformed field" in r.getMessage()]
    assert len(warnings) == 1
