"""``SDKExecutionSession.dispatch`` stops at the context ceiling (slice 951 Data Flow 1-7)."""

from __future__ import annotations

from pathlib import Path
from unittest.mock import patch

import pytest

from squadron.config.keys import CONTEXT_CEILING_TOKENS_KEY, CONTEXT_ROTATE_TOKENS_KEY
from squadron.config.manager import set_config
from squadron.pipeline.context_ceiling import RotationCause, rotation_hook
from squadron.pipeline.sdk_session import SDKExecutionSession
from squadron.providers.errors import ProviderError
from tests.pipeline.conftest import (
    ScriptedClient,
    ToolCall,
    scripted_session,
    sdk_context_message,
    sdk_result,
    sdk_session_state,
    sdk_task_notification,
    sdk_task_started,
    sdk_text,
)

READ_HEAD = "squadron.pipeline.context_ceiling.read_head"
ROTATE, CEILING = 200, 500
READ_TOOL = ToolCall({"tool_name": "Read"})
BASH_TOOL_CALL = ToolCall({"tool_name": "Bash"})


@pytest.fixture(autouse=True)
def lines(patch_config_paths: dict[str, Path]) -> None:
    set_config(CONTEXT_ROTATE_TOKENS_KEY, str(ROTATE))
    set_config(CONTEXT_CEILING_TOKENS_KEY, str(CEILING))


def _session(client: ScriptedClient) -> SDKExecutionSession:
    """A session whose client runs the real rotation hook on every ``ToolCall``."""
    session = scripted_session(client)
    client.hooks.append(rotation_hook(session.context_gauge, "."))
    return session


@pytest.mark.asyncio
async def test_a_stream_past_the_ceiling_stops_at_the_next_tool_call() -> None:
    client = ScriptedClient([sdk_context_message(CEILING + 1, "a"), READ_TOOL, sdk_result()])
    session = _session(client)

    reply = await session.dispatch("p")

    assert reply.ceiling_reached
    assert session.context_gauge.stop_cause is RotationCause.CEILING


@pytest.mark.asyncio
async def test_a_stream_under_the_lines_is_not_stopped() -> None:
    client = ScriptedClient([sdk_context_message(ROTATE - 1, "a"), READ_TOOL, sdk_result()])

    reply = await _session(client).dispatch("p")

    assert not reply.ceiling_reached


@pytest.mark.asyncio
async def test_the_pre_check_sends_no_query_and_zeroes_the_background_counters() -> None:
    client = ScriptedClient()
    session = _session(client)
    session.context_gauge.last_tokens = CEILING
    session.background_tasks_waited = 2  # left by a previous dispatch that waited on agents
    session.background_tasks_stopped = 1
    session.background_shells_running = 1

    reply = await session.dispatch("p")

    assert reply.ceiling_reached
    assert reply.text == ""
    client.query.assert_not_called()
    assert (
        session.background_tasks_waited,
        session.background_tasks_stopped,
        session.background_shells_running,
    ) == (0, 0, 0)


@pytest.mark.asyncio
async def test_a_commit_past_the_rotate_line_stops_with_cause_commit() -> None:
    client = ScriptedClient([sdk_context_message(ROTATE + 100, "a"), BASH_TOOL_CALL, sdk_result()])
    session = _session(client)

    with patch(READ_HEAD, side_effect=["aaa", "bbb"]):  # dispatch start, then the Bash call
        reply = await session.dispatch("p")

    assert reply.ceiling_reached
    assert session.context_gauge.stop_cause is RotationCause.COMMIT


@pytest.mark.asyncio
async def test_a_bash_call_that_commits_nothing_is_not_a_stop() -> None:
    client = ScriptedClient([sdk_context_message(ROTATE + 100, "a"), BASH_TOOL_CALL, sdk_result()])
    session = _session(client)

    with patch(READ_HEAD, return_value="aaa"):
        reply = await session.dispatch("p")

    assert not reply.ceiling_reached


@pytest.mark.asyncio
async def test_a_stop_still_waits_for_a_background_agent() -> None:
    client = ScriptedClient(
        [
            sdk_task_started("t1", "local_agent"),
            sdk_context_message(CEILING + 1, "a"),
            READ_TOOL,
            sdk_session_state("running"),
            sdk_result(),
        ],
        [sdk_task_notification("t1"), sdk_text("agent done"), sdk_result(injected=True)],
        [sdk_session_state("idle")],
    )
    session = _session(client)

    reply = await session.dispatch("p")

    assert reply.ceiling_reached
    assert session.background_tasks_waited == 1
    assert "agent done" in reply.text


class TestSummaryCapture:
    @pytest.mark.asyncio
    async def test_a_capture_over_the_ceiling_sends_its_query_and_is_not_stopped(self) -> None:
        client = ScriptedClient([sdk_text("the summary"), READ_TOOL, sdk_result()])
        session = _session(client)
        session.context_gauge.last_tokens = CEILING + 100

        reply = await session.capture_summary("summarise")

        client.query.assert_called_once_with("summarise")
        assert not reply.ceiling_reached
        assert "the summary" in reply.text

    @pytest.mark.asyncio
    async def test_a_capture_succeeds_when_the_window_cannot_be_read(self) -> None:
        client = ScriptedClient([sdk_text("the summary"), sdk_result()])
        client.get_context_usage.side_effect = Exception("control request timed out")

        reply = await _session(client).capture_summary("summarise")

        assert "the summary" in reply.text
        client.get_context_usage.assert_not_called()

    @pytest.mark.asyncio
    async def test_a_capture_succeeds_with_a_rotate_line_above_the_ceiling(self) -> None:
        set_config(CONTEXT_ROTATE_TOKENS_KEY, str(CEILING + 1))
        client = ScriptedClient([sdk_text("the summary"), sdk_result()])

        reply = await _session(client).capture_summary("summarise")

        assert "the summary" in reply.text


class TestFailures:
    @pytest.mark.asyncio
    async def test_a_window_read_that_raises_fails_the_dispatch(self) -> None:
        client = ScriptedClient()
        client.get_context_usage.side_effect = Exception("control request timed out")

        with pytest.raises(ProviderError, match="context window"):
            await _session(client).dispatch("p")

        client.query.assert_not_called()

    @pytest.mark.asyncio
    async def test_a_response_with_no_window_fails_the_dispatch(self) -> None:
        client = ScriptedClient()
        client.get_context_usage.return_value = {}

        with pytest.raises(ProviderError, match="rawMaxTokens"):
            await _session(client).dispatch("p")

    @pytest.mark.asyncio
    async def test_a_rotate_line_above_the_ceiling_fails_naming_both_keys(self) -> None:
        set_config(CONTEXT_ROTATE_TOKENS_KEY, str(CEILING + 1))

        with pytest.raises(ProviderError) as raised:
            await _session(ScriptedClient()).dispatch("p")

        assert CONTEXT_ROTATE_TOKENS_KEY in str(raised.value)
        assert CONTEXT_CEILING_TOKENS_KEY in str(raised.value)
