"""One review call: from creating its agent to a result that says what the call spent.

What every kind of review does around its own prompt (slice 957 D4). ``review_client`` runs
a prompt and at most one recovery turn in it; a command review runs its attempts.
"""

from __future__ import annotations

import logging
import time
from collections.abc import Awaitable, Callable

from squadron.config.keys import REVIEW_CALL_TIMEOUT_KEY
from squadron.config.manager import get_positive_int_config
from squadron.core.models import AgentConfig, describe_setting_sources, describe_system_prompt
from squadron.models.aliases import resolve_cost
from squadron.providers.base import Agent, AgentProvider, ProviderType
from squadron.providers.errors import ProviderError
from squadron.review.models import ReviewResult
from squadron.review.turn_capture import TurnCapture, budget_exhausted

_logger = logging.getLogger(__name__)

#: What a review does with its agent: the agent, where its replies are kept, and the
#: seconds each turn may take.
type ReviewTurns = Callable[[Agent, TurnCapture, float], Awaitable[ReviewResult]]


def sent_output_budget(provider: AgentProvider, config: AgentConfig) -> int | None:
    """The output budget the request carries, or None when the provider cannot send one.

    SDK and Codex agents cannot (they log a WARNING and the backend default applies), so
    the artifact must not claim it.
    """
    return config.max_output_tokens if provider.capabilities.applies_output_budget else None


async def run_agent_call(
    provider: AgentProvider,
    config: AgentConfig,
    turns: ReviewTurns,
    *,
    review_name: str,
    alias: str | None,
    pricing_warned: set[str] | None,
) -> ReviewResult:
    """Run *turns* on a new agent and stamp what the call was and cost on their result.

    A ``ProviderError`` leaves with its duration and, when it carries telemetry, its cost.
    ``alias`` and ``pricing_warned`` are ``run_review_with_profile``'s.
    """
    # Slice 931 D9: wall-clock from agent creation through the last turn, for every
    # provider. A failure carries it on the error to its artifact.
    deadline_s = get_positive_int_config(REVIEW_CALL_TIMEOUT_KEY, config.cwd or ".")
    started = time.monotonic()
    capture = TurnCapture()
    warned = pricing_warned if pricing_warned is not None else set[str]()
    try:
        agent = await provider.create_agent(config)
        try:
            result = await turns(agent, capture, deadline_s)
        finally:
            await agent.shutdown()
    except ProviderError as exc:
        exc.duration_seconds = time.monotonic() - started
        failed = exc.telemetry
        if failed is not None:
            exc.cost_usd, exc.cost_basis = resolve_cost(alias, failed.usage, failed.cost_usd, warned)
        raise
    # Read after shutdown, as the failure path's is, so the two artifacts measure one span.
    result.duration_seconds = time.monotonic() - started
    result.cost_usd, result.cost_basis = resolve_cost(alias, capture.usage, capture.cost_usd, warned)
    _stamp_capture(result, capture)
    _stamp_config(result, provider, config)
    _stamp_models(result, capture, config.model, review_name)
    return result


def _stamp_capture(result: ReviewResult, capture: TurnCapture) -> None:
    """What the agent reported over every turn."""
    result.turns = capture.turns
    result.usage = capture.usage
    result.output_budget_exhausted = budget_exhausted(capture.stop_reason)
    result.tools_given = capture.tools_given
    result.tool_calls_made = capture.tool_calls_made
    result.tool_calls = capture.tool_calls
    result.failed_tool_calls = capture.failed_tool_calls
    result.tools_suppressed_reason = capture.suppressed_reason
    result.stop_reason = capture.stop_reason
    result.reasoning_chars = capture.reasoning_chars


def _stamp_config(result: ReviewResult, provider: AgentProvider, config: AgentConfig) -> None:
    """What the call was sent, read from the config itself so the two share one rule."""
    # Slice 266: the gate's own reason is authoritative; SDK providers do not stamp it.
    if config.tools_suppressed_reason:
        result.tools_suppressed_reason = config.tools_suppressed_reason
    result.max_output_tokens = sent_output_budget(provider, config)
    # Slice 931 D4: likewise, the artifact never claims an effort that was not sent.
    result.effort = config.effort if provider.capabilities.applies_effort else None
    result.system_prompt_mode = describe_system_prompt(config)
    result.setting_sources = describe_setting_sources(
        config.setting_sources, is_sdk=config.provider == ProviderType.SDK
    )


def _stamp_models(
    result: ReviewResult, capture: TurnCapture, requested: str | None, review_name: str
) -> None:
    """The model that answered, not the one squadron asked for (slice 927 D8, D10-D12).

    ``result.model`` keeps the requested id (D11) when no provider stamped anything
    (Codex never does).
    """
    result.requested_model = requested
    result.answering_models = list(capture.answering_models)
    if result.answering_models:
        result.model = result.answering_models[-1]
    if result.model_substituted:
        _logger.warning(
            "%s review requested model %s but %s answered",
            review_name,
            result.requested_model,
            result.model,
        )
    if len(result.answering_models) > 1:
        _logger.warning(
            "%s review (model=%s) received answers from more than one model: %s",
            review_name,
            requested or "(default)",
            ", ".join(result.answering_models),
        )
