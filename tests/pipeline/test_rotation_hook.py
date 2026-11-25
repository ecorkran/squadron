"""Tests for the PostToolUse rotation hook (slice 951 D4)."""

from __future__ import annotations

import logging
from typing import Any
from unittest.mock import patch

import pytest
from claude_agent_sdk import HookContext

from squadron.pipeline.context_ceiling import (
    STOP_EXPLAINED,
    ContextGauge,
    ContextLimits,
    RotationCause,
    rotation_hook,
)

LIMITS = ContextLimits(rotate_tokens=200, ceiling_tokens=500, warn_share=0.8)
READ_HEAD = "squadron.pipeline.context_ceiling.read_head"
CONTEXT = HookContext(signal=None)


def _gauge(head: str | None = "aaa") -> ContextGauge:
    gauge = ContextGauge()
    gauge.begin_dispatch(LIMITS, head=head)
    return gauge


def _bash(**extra: Any) -> dict[str, Any]:
    """Hook input shaped as scripts/probes/context_ceiling.py prints it."""
    return {"hook_event_name": "PostToolUse", "tool_name": "Bash", **extra}


async def _run(gauge: ContextGauge, hook_input: Any, *, head: str | None) -> Any:
    hook = rotation_hook(gauge, "/work")
    with patch(READ_HEAD, return_value=head):
        return await hook(hook_input, "tool-1", CONTEXT)


class TestStops:
    async def test_ceiling_stops_on_any_main_thread_tool(self) -> None:
        gauge = _gauge()
        gauge.stop_requested = True

        result = await _run(gauge, {"tool_name": "Read"}, head="aaa")

        assert result["continue_"] is False
        assert "stopReason" in result
        assert gauge.stopped
        assert gauge.stop_cause is RotationCause.CEILING

    async def test_subagent_call_never_stops(self) -> None:
        gauge = _gauge()
        gauge.stop_requested = True

        result = await _run(gauge, {"tool_name": "Read", "agent_id": "sub-1"}, head="aaa")

        assert result == {}
        assert not gauge.stopped

    async def test_commit_past_rotate_line_stops(self) -> None:
        gauge = _gauge()
        gauge.rotate_wanted = True

        result = await _run(gauge, _bash(), head="bbb")

        assert result["continue_"] is False
        assert gauge.stop_cause is RotationCause.COMMIT
        assert gauge.head == "bbb"

    @pytest.mark.parametrize("cause", list(RotationCause))
    async def test_the_stop_reason_tells_the_agent_its_session_is_being_replaced(
        self, cause: RotationCause
    ) -> None:
        gauge = _gauge()
        gauge.stop_requested = cause is RotationCause.CEILING
        gauge.rotate_wanted = cause is RotationCause.COMMIT

        result = await _run(gauge, _bash(), head="bbb")

        assert gauge.stop_cause is cause
        assert result["stopReason"].startswith(STOP_EXPLAINED)

    async def test_commit_without_rotate_wanted_only_refreshes_head(self) -> None:
        gauge = _gauge()

        result = await _run(gauge, _bash(), head="bbb")

        assert result == {}
        assert gauge.head == "bbb"
        assert not gauge.stopped

    async def test_bash_that_does_not_move_head_does_nothing(self) -> None:
        gauge = _gauge()
        gauge.rotate_wanted = True

        assert await _run(gauge, _bash(), head="aaa") == {}

    async def test_non_bash_tool_does_not_read_head(self) -> None:
        gauge = _gauge()
        gauge.rotate_wanted = True

        hook = rotation_hook(gauge, "/work")
        with patch(READ_HEAD, return_value="bbb") as read_head:
            result = await hook({"tool_name": "Edit"}, "tool-1", CONTEXT)

        assert result == {}
        read_head.assert_not_called()


class TestSubagentCommits:
    async def test_subagent_commit_refreshes_head_without_stopping(self) -> None:
        gauge = _gauge()
        gauge.rotate_wanted = True

        result = await _run(gauge, _bash(agent_id="sub-1"), head="bbb")

        assert result == {}
        assert gauge.head == "bbb"

    async def test_later_main_thread_bash_without_new_commit_is_not_a_move(self) -> None:
        gauge = _gauge()
        gauge.rotate_wanted = True
        await _run(gauge, _bash(agent_id="sub-1"), head="bbb")

        assert await _run(gauge, _bash(), head="bbb") == {}
        assert not gauge.stopped


class TestUnreadableHead:
    async def test_unreadable_head_warns_once_and_never_stops(
        self, caplog: pytest.LogCaptureFixture
    ) -> None:
        gauge = _gauge()
        gauge.rotate_wanted = True

        with caplog.at_level(logging.WARNING):
            first = await _run(gauge, _bash(), head=None)
            second = await _run(gauge, _bash(), head=None)

        assert first == second == {}
        assert len([r for r in caplog.records if "HEAD cannot be read" in r.message]) == 1
        assert "/work" in caplog.text

    async def test_unreadable_head_still_stops_at_the_ceiling(self) -> None:
        gauge = _gauge()
        gauge.stop_requested = True

        result = await _run(gauge, _bash(), head=None)

        assert result["continue_"] is False
        assert gauge.stop_cause is RotationCause.CEILING

    async def test_baseline_survives_a_transient_failure(self) -> None:
        gauge = _gauge()
        gauge.rotate_wanted = True
        await _run(gauge, _bash(), head=None)

        result = await _run(gauge, _bash(), head="bbb")

        assert result["continue_"] is False
        assert gauge.stop_cause is RotationCause.COMMIT


class TestMalformedInput:
    @pytest.mark.parametrize("hook_input", [{}, {"hook_event_name": "PostToolUse"}, None, "text"])
    async def test_missing_keys_return_empty_without_raising(self, hook_input: Any) -> None:
        assert await _run(_gauge(), hook_input, head="bbb") == {}

    async def test_two_malformed_calls_log_one_warning(self, caplog: pytest.LogCaptureFixture) -> None:
        gauge = _gauge()

        with caplog.at_level(logging.WARNING):
            await _run(gauge, {}, head="aaa")
            await _run(gauge, {}, head="aaa")

        assert len([r for r in caplog.records if "no tool_name" in r.message]) == 1

    async def test_malformed_input_still_stops_at_the_ceiling(self) -> None:
        gauge = _gauge()
        gauge.stop_requested = True

        result = await _run(gauge, {}, head="aaa")

        assert result["continue_"] is False
