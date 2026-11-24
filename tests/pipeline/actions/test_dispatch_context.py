"""The dispatch action's context ceiling: the ``context`` block and rotation (slice 951)."""

from __future__ import annotations

from pathlib import Path
from typing import Any
from unittest.mock import AsyncMock, MagicMock

import pytest

from squadron.config.keys import (
    COMPACT_TEMPLATE_KEY,
    CONTEXT_CEILING_TOKENS_KEY,
    CONTEXT_ROTATE_TOKENS_KEY,
)
from squadron.config.manager import set_config
from squadron.pipeline.actions.dispatch import DispatchAction
from squadron.pipeline.context_ceiling import (
    ContextGauge,
    ContextLimits,
    RotationCause,
    rotation_hook,
)
from squadron.pipeline.failure_kind import FAILURE_KIND_KEY, FailureKind
from squadron.pipeline.models import ActionContext
from squadron.pipeline.resolver import ResolvedModel
from squadron.pipeline.sdk_session import SDKExecutionSession
from squadron.pipeline.usage_capture import UsageCapture
from squadron.providers.base import USAGE_KEY
from squadron.providers.errors import ContextCeilingError, ProviderError
from tests.pipeline.conftest import (
    ScriptedClient,
    ToolCall,
    failing_reconnect_patch,
    scripted_session,
    sdk_context_message,
    sdk_result,
    sdk_text,
    session_reply,
)

CONTEXT_KEY = "context"
BLOCK_KEYS = {
    "window_tokens",
    "rotate_tokens",
    "ceiling_tokens",
    "warn_tokens",
    "requests",
    "peak_tokens",
    "mean_tokens",
    "last_tokens",
    "rotations",
    "ceiling_rotations",
}
LIMITS = ContextLimits(rotate_tokens=200, ceiling_tokens=500, warn_share=0.8)
OVER_CEILING = 600


@pytest.fixture(autouse=True)
def lines(patch_config_paths: dict[str, Path]) -> None:
    set_config(CONTEXT_ROTATE_TOKENS_KEY, "200")
    set_config(CONTEXT_CEILING_TOKENS_KEY, "500")


def _context(session: Any, params: dict[str, object] | None = None) -> ActionContext:
    resolver = MagicMock()
    resolver.resolve.return_value = ("claude-haiku-4-5-20251001", None)
    resolver.resolve_full.return_value = ResolvedModel("claude-haiku-4-5-20251001", None)
    return ActionContext(
        pipeline_name="p",
        run_id="run-abcdef12",
        params=params or {"prompt": "do the thing"},
        step_name="design",
        step_index=0,
        prior_outputs={},
        resolver=resolver,
        cf_client=MagicMock(),
        usage_capture=UsageCapture(set()),
        cwd="/tmp/test",
        sdk_session=session,
    )


def _mock_session() -> AsyncMock:
    session = AsyncMock(spec=SDKExecutionSession)
    session.set_model = AsyncMock()
    session.dispatch = AsyncMock(return_value=session_reply("done"))
    session.background_tasks_waited = 0
    session.background_tasks_stopped = 0
    session.background_shells_running = 0
    session.effort = None
    session.context_gauge = ContextGauge()
    return session


def _hooked_session(client: ScriptedClient) -> SDKExecutionSession:
    """A real session whose scripted client runs the real rotation hook on a ``ToolCall``."""
    session = scripted_session(client)
    client.hooks.append(rotation_hook(session.context_gauge, "."))
    return session


def _stopping_script(*, dispatch_cost: float, capture_cost: float) -> list[list[object]]:
    """A dispatch that passes the ceiling and is stopped, then the summary capture."""
    return [
        [
            sdk_context_message(100, "a"),  # a small first request: the prompt fits
            sdk_context_message(OVER_CEILING, "b"),
            ToolCall({"tool_name": "Read"}),
            sdk_result(total_cost_usd=dispatch_cost),
        ],
        [sdk_text("THE SUMMARY"), sdk_result(total_cost_usd=capture_cost)],
    ]


async def _run(session: Any) -> Any:
    return await DispatchAction().execute(_context(session))


class TestContextBlock:
    @pytest.mark.asyncio
    async def test_success_carries_the_block(self) -> None:
        result = await _run(_mock_session())

        assert result.success
        assert set(result.metadata[CONTEXT_KEY]) == BLOCK_KEYS

    @pytest.mark.asyncio
    async def test_provider_failure_carries_the_block(self) -> None:
        session = _mock_session()
        session.dispatch.side_effect = ProviderError("boom")

        result = await _run(session)

        assert not result.success
        assert set(result.metadata[CONTEXT_KEY]) == BLOCK_KEYS

    @pytest.mark.asyncio
    async def test_cli_error_result_carries_the_block(self) -> None:
        session = _mock_session()
        session.dispatch.return_value = session_reply("API Error: overloaded")

        result = await _run(session)

        assert not result.success
        assert set(result.metadata[CONTEXT_KEY]) == BLOCK_KEYS

    @pytest.mark.asyncio
    async def test_a_failed_model_switch_carries_none(self) -> None:
        session = _mock_session()
        session.set_model.side_effect = ProviderError("rejected")

        result = await _run(session)

        assert not result.success
        assert CONTEXT_KEY not in result.metadata

    @pytest.mark.asyncio
    async def test_a_context_ceiling_error_is_stamped_with_its_failure_kind(self) -> None:
        session = _mock_session()
        session.dispatch.side_effect = ContextCeilingError("first request over the ceiling")

        result = await _run(session)

        assert result.metadata[FAILURE_KIND_KEY] == FailureKind.CONTEXT_CEILING.value
        assert set(result.metadata[CONTEXT_KEY]) == BLOCK_KEYS

    @pytest.mark.asyncio
    async def test_a_missing_summary_template_fails_through_the_provider_failure(self) -> None:
        set_config(COMPACT_TEMPLATE_KEY, "no-such-template")

        result = await _run(_mock_session())

        assert not result.success
        assert "no-such-template" in (result.error or "")
        assert result.metadata[FAILURE_KIND_KEY] == FailureKind.PROVIDER_ERROR.value
        assert set(result.metadata[CONTEXT_KEY]) == BLOCK_KEYS


class TestBackgroundCounters:
    @pytest.mark.asyncio
    async def test_the_first_calls_agents_are_reported_after_a_continuation_with_none(self) -> None:
        session = _mock_session()
        calls = 0

        async def dispatch(prompt: str, **_: object) -> Any:
            nonlocal calls
            calls += 1
            first = calls == 1
            session.background_tasks_waited = 2 if first else 0
            gauge = session.context_gauge
            if first:
                gauge.limits, gauge.first_tokens = LIMITS, 100
                gauge.stopped, gauge.stop_cause = True, RotationCause.COMMIT
            reply = session_reply("done")
            return type(reply)(text=reply.text, telemetry=reply.telemetry, ceiling_reached=first)

        async def capture(instructions: str) -> Any:
            session.background_tasks_waited = 0  # the capture is a dispatch: it resets the counters
            return session_reply("summary")

        session.dispatch.side_effect = dispatch
        session.capture_summary = AsyncMock(side_effect=capture)
        session.seed_context = AsyncMock()

        result = await _run(session)

        assert result.success
        assert result.metadata["background_tasks_waited"] == 2


class TestRotationOnARealSession:
    @pytest.mark.asyncio
    async def test_a_rotation_continues_the_step_and_records_every_capture(self) -> None:
        client = ScriptedClient(*_stopping_script(dispatch_cost=1.0, capture_cost=1.5))
        session = _hooked_session(client)
        fresh = ScriptedClient([sdk_text("finished"), sdk_result(total_cost_usd=2.0)])

        with _fresh_client(fresh):
            result = await _run(session)

        assert result.success, result.error
        assert "finished" in result.outputs["response"]
        assert "THE SUMMARY" not in result.outputs["response"]
        block = result.metadata[CONTEXT_KEY]
        assert (block["rotations"], block["ceiling_rotations"]) == (1, 1)
        # 1.0 for the stopped dispatch, 0.5 for the capture, 2.0 for the fresh session.
        assert result.metadata[USAGE_KEY]["cost_usd"] == pytest.approx(3.5)

    @pytest.mark.asyncio
    async def test_a_rotation_into_an_exhausted_budget_fails_as_cost_cap(self) -> None:
        client = ScriptedClient(*_stopping_script(dispatch_cost=0.4, capture_cost=1.0))
        session = _hooked_session(client)
        session.base_options = _with_budget(session, 1.0)

        result = await _run(session)

        assert not result.success
        assert result.metadata[FAILURE_KIND_KEY] == FailureKind.COST_CAP.value
        assert set(result.metadata[CONTEXT_KEY]) == BLOCK_KEYS
        assert session.client is client  # the refused rotation left the working client in place

    @pytest.mark.asyncio
    async def test_a_reconnect_failure_carries_the_block_and_the_spend(self) -> None:
        client = ScriptedClient(*_stopping_script(dispatch_cost=1.0, capture_cost=1.5))
        session = _hooked_session(client)

        with failing_reconnect_patch("spawn failed: E2BIG"):  # type: ignore[attr-defined]
            result = await _run(session)

        assert not result.success
        assert "spawn failed" in (result.error or "")
        assert result.metadata[FAILURE_KIND_KEY] == FailureKind.PROVIDER_ERROR.value
        assert set(result.metadata[CONTEXT_KEY]) == BLOCK_KEYS
        assert result.metadata[USAGE_KEY]["cost_usd"] == pytest.approx(1.5)  # capture included


def _fresh_client(client: ScriptedClient) -> Any:
    from unittest.mock import patch

    return patch("squadron.pipeline.sdk_session.ClaudeSDKClient", return_value=client)


def _with_budget(session: SDKExecutionSession, budget: float) -> Any:
    import dataclasses

    return dataclasses.replace(session.base_options, max_budget_usd=budget)
