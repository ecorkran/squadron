"""The lifecycle of one review call (slice 957 D4)."""

from __future__ import annotations

import asyncio
from unittest.mock import AsyncMock, MagicMock

import pytest

from squadron.core.models import AgentConfig, Effort
from squadron.core.usage import RunTelemetry
from squadron.providers.base import Agent, ProviderCapabilities, ProviderType
from squadron.providers.errors import ProviderError
from squadron.review.agent_call import run_agent_call
from squadron.review.models import ReviewResult, Verdict
from squadron.review.turn_capture import TurnCapture

_CONFIG = AgentConfig(
    name="review-x",
    agent_type=ProviderType.SDK,
    provider=ProviderType.SDK,
    model="claude-sonnet-5-6",
    effort=Effort.high,
)


def _provider(agent: MagicMock) -> MagicMock:
    provider = MagicMock()
    provider.capabilities = ProviderCapabilities(applies_effort=True)
    provider.create_agent = AsyncMock(return_value=agent)
    return provider


def _agent() -> MagicMock:
    agent = MagicMock()
    agent.shutdown = AsyncMock()
    return agent


async def _run(agent: MagicMock, turns: object) -> ReviewResult:
    return await run_agent_call(
        _provider(agent),
        _CONFIG,
        turns,  # type: ignore[arg-type]
        review_name="x",
        alias=None,
        pricing_warned=None,
    )


@pytest.mark.asyncio
async def test_a_finished_call_is_shut_down_and_stamped() -> None:
    agent = _agent()

    async def turns(_: Agent, capture: TurnCapture, deadline_s: float) -> ReviewResult:
        assert deadline_s > 0
        capture.turns, capture.cost_usd = 3, 0.25
        capture.answering_models.append("claude-haiku-5-5")
        return ReviewResult(
            verdict=Verdict.PASS, findings=[], raw_output="", template_name="x", input_files={}
        )

    result = await _run(agent, turns)

    agent.shutdown.assert_awaited_once()
    assert (result.turns, result.cost_usd, result.effort) == (3, 0.25, Effort.high)
    assert (result.requested_model, result.model) == ("claude-sonnet-5-6", "claude-haiku-5-5")
    assert result.duration_seconds is not None


@pytest.mark.asyncio
async def test_a_provider_error_is_shut_down_timed_and_priced() -> None:
    agent = _agent()

    async def turns(*_: object) -> ReviewResult:
        error = ProviderError("gone")
        error.telemetry = RunTelemetry(cost_usd=0.5)
        raise error

    with pytest.raises(ProviderError) as caught:
        await _run(agent, turns)

    agent.shutdown.assert_awaited_once()
    assert caught.value.cost_usd == 0.5
    assert caught.value.duration_seconds is not None


@pytest.mark.asyncio
async def test_a_cancelled_call_is_shut_down() -> None:
    agent = _agent()
    started = asyncio.Event()

    async def turns(*_: object) -> ReviewResult:
        started.set()
        await asyncio.Event().wait()
        raise AssertionError

    call = asyncio.create_task(_run(agent, turns))
    await started.wait()
    call.cancel()
    with pytest.raises(asyncio.CancelledError):
        await call

    agent.shutdown.assert_awaited_once()
