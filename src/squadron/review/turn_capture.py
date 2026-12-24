"""Collecting a review agent's reply and telemetry across one or more turns.

The recovery prompt below is sent when the first turn ended without a review. It names no
verdict or finding: the model's own instructions already define the format, and any
example here is what a model with nothing left to say would copy.

A review normally takes one ``handle_message`` call. The recovery turn (#92) sends a second
on the same agent, so the prose and telemetry both have to accumulate rather than be
overwritten: prose parts append, per-call counts sum, and the stop reason is the latest.
"""

from __future__ import annotations

import asyncio
import logging
from contextlib import aclosing
from dataclasses import dataclass, field
from typing import Any

from squadron.config.keys import REVIEW_CALL_TIMEOUT_KEY
from squadron.core.models import (
    NON_PROSE_SDK_TYPES,
    SDK_RESULT_TYPE,
    Effort,
    Message,
    MessageType,
)
from squadron.core.tool_calls import TOOL_CALLS_KEY, ToolCallRecord
from squadron.core.usage import TokenUsage, add_optional, add_optional_float
from squadron.providers.base import (
    ANSWERING_MODELS_KEY,
    CLI_VERSION_KEY,
    COMMAND_ANSWER_KEY,
    COST_USD_KEY,
    FAILED_TOOL_CALLS_KEY,
    TOOL_CALLS_MADE_KEY,
    TOOLS_GIVEN_KEY,
    TURNS_KEY,
    USAGE_KEY,
)
from squadron.providers.errors import EmptyFinalTurnError, ProviderTimeoutError
from squadron.review.models import ReviewResult, Verdict

_logger = logging.getLogger(__name__)

FINISH_REVIEW_PROMPT = (
    "Your previous reply ended before the review was written. If you still need to read "
    "something, use your tools now. This reply must end with the complete review in the "
    "output structure your instructions require, stating the verdict and every finding."
)

#: Stop reasons meaning the output budget ran out: "length" from OpenAI-compatible
#: backends, "max_tokens" from Anthropic via the SDK (slice 924 D2). The only place
#: these strings live in src/.
OUTPUT_BUDGET_STOP_REASONS = frozenset({"length", "max_tokens"})


def budget_exhausted(stop_reason: str | None) -> bool:
    """Did the turn stop because it hit its output budget? ``None`` (Codex) is not."""
    return stop_reason in OUTPUT_BUDGET_STOP_REASONS


def describe_effort(effort: Effort | None) -> str:
    """The one wording for an effort: its level, or ``"backend default"`` when none was sent."""
    return "backend default" if effort is None else effort.value


def describe_budget(max_output_tokens: int | None) -> str:
    """The one wording for a budget: ``"N tokens"``, or ``"backend default"`` when none was sent."""
    if max_output_tokens is None:
        return "backend default"
    return f"{max_output_tokens} tokens"


@dataclass
class TurnCapture:
    """Everything a review reads back from its agent, accumulated across turns.

    ``None`` means "not reported" and survives to ``ReviewResult`` as such — never
    fabricated into a plausible-looking value (slice 918).
    """

    text_parts: list[str] = field(default_factory=list[str])
    tools_given: list[str] | None = None
    tool_calls_made: int | None = None
    # Every tool call in order (#382); None until a provider stamps a record.
    tool_calls: list[ToolCallRecord] | None = None
    suppressed_reason: str | None = None
    stop_reason: str | None = None
    reasoning_chars: int | None = None
    failed_tool_calls: int | None = None
    # Distinct model ids reported across every turn, in first-seen order (slice 927
    # D8, D12). Accumulates across the #92 recovery turn, unlike the counts above,
    # which sum — a model id is identity, not a quantity to add.
    answering_models: list[str] = field(default_factory=list[str])
    # Requests sent and tokens spent, summed across calls (slice 931 D8). Only
    # providers that stamp them report them; the rest leave None. ``cost_usd`` is
    # the provider-reported cost (SDK, slice 175 D3).
    turns: int | None = None
    usage: TokenUsage = field(default_factory=TokenUsage)
    cost_usd: float | None = None
    # What a command run stamps (slice 957 D3): its subagent's structured answer and the
    # Claude Code version. ``result_text`` is the SDK's last result message, which is
    # otherwise skipped as a duplicate of the prose; None means none arrived.
    command_answer: dict[str, Any] | None = None
    cli_version: str | None = None
    result_text: str | None = None

    @property
    def raw_output(self) -> str:
        return "\n".join(self.text_parts)


def ended_mid_task(result: ReviewResult) -> bool:
    """Did the model say something, yet emit no review the parser could read? (#92)

    Every captured case ended with a clean stop partway through the work: a narrated next
    step, or the model's own tool-call markup written as text. An empty response never
    reaches the parser: the provider raises ``EmptyFinalTurnError`` (#84, slice 924 D7).
    """
    return result.verdict is Verdict.UNKNOWN and not result.findings and bool(result.raw_output.strip())


def fold_empty_turn(capture: TurnCapture, error: EmptyFinalTurnError) -> None:
    """Fold an empty turn's telemetry, which rode the error, into ``capture`` (D7).

    The run's totals ride ``error.telemetry`` (slice 931 D8); ``error.reasoning_chars``
    is only the empty turn's own, so it is used only when no telemetry came along.
    """
    capture.stop_reason = error.finish_reason
    telemetry = error.telemetry
    if telemetry is None:
        capture.reasoning_chars = add_optional(capture.reasoning_chars, error.reasoning_chars)
    else:
        capture.reasoning_chars = add_optional(capture.reasoning_chars, telemetry.reasoning_chars)
        capture.turns = add_optional(capture.turns, telemetry.turns)
        capture.usage = capture.usage.plus(telemetry.usage)
        capture.cost_usd = add_optional_float(capture.cost_usd, telemetry.cost_usd)
    capture.tool_calls_made = add_optional(capture.tool_calls_made, error.tool_calls_made)
    capture.failed_tool_calls = add_optional(capture.failed_tool_calls, error.failed_tool_calls)


async def collect_turn(
    agent: Any, *, content: str, recipient: str, capture: TurnCapture, deadline_s: float
) -> None:
    """Send ``content`` to ``agent`` and fold its reply into ``capture``.

    The whole call must finish within ``deadline_s`` (#354): a provider that stops
    answering would otherwise hang the review, and a pipeline's step and run with it.
    Past the deadline the reply stream is closed and ``ProviderTimeoutError`` is raised.

    Telemetry rides the final Message's metadata (design D4), and is read from every
    response rather than only the prose ones, because the filtered-out SDK result message
    can be the last one yielded. Within one call the last stamped value wins; across calls
    counts sum, since each provider stamps per-``handle_message`` counts.
    """
    message = Message(
        sender="review-system",
        recipients=[recipient],
        content=content,
        message_type=MessageType.chat,
    )
    turn_calls: int | None = None
    turn_records: list[ToolCallRecord] | None = None
    turn_failures: int | None = None
    turn_reasoning: int | None = None
    turn_count: int | None = None
    turn_usage: TokenUsage | None = None
    turn_cost: float | None = None
    try:
        async with asyncio.timeout(deadline_s), aclosing(agent.handle_message(message)) as stream:
            async for response in stream:
                metadata: dict[str, Any] = response.metadata
                given = metadata.get(TOOLS_GIVEN_KEY)
                if given is not None:
                    capture.tools_given = given
                    turn_calls = metadata.get(TOOL_CALLS_MADE_KEY, 0)
                if metadata.get(TOOL_CALLS_KEY) is not None:
                    turn_records = list(metadata[TOOL_CALLS_KEY])
                # Guarded per key rather than on one of them: a later response that stamps nothing
                # must not erase what an earlier one reported. Counts are checked against None, not
                # truthiness — a stamped 0 is a real answer.
                if metadata.get("tools_suppressed_reason") is not None:
                    capture.suppressed_reason = metadata["tools_suppressed_reason"]
                if metadata.get("stop_reason") is not None:
                    capture.stop_reason = metadata["stop_reason"]
                if metadata.get("reasoning_chars") is not None:
                    turn_reasoning = metadata["reasoning_chars"]
                if metadata.get(FAILED_TOOL_CALLS_KEY) is not None:
                    turn_failures = metadata[FAILED_TOOL_CALLS_KEY]
                if metadata.get(TURNS_KEY) is not None:
                    turn_count = metadata[TURNS_KEY]
                if metadata.get(USAGE_KEY) is not None:
                    turn_usage = metadata[USAGE_KEY]
                if metadata.get(COST_USD_KEY) is not None:
                    turn_cost = metadata[COST_USD_KEY]
                for model in metadata.get(ANSWERING_MODELS_KEY) or ():
                    if model not in capture.answering_models:
                        capture.answering_models.append(model)
                if metadata.get(COMMAND_ANSWER_KEY) is not None:
                    capture.command_answer = metadata[COMMAND_ANSWER_KEY]
                if metadata.get(CLI_VERSION_KEY) is not None:
                    capture.cli_version = metadata[CLI_VERSION_KEY]
                if metadata.get("sdk_type") == SDK_RESULT_TYPE:
                    capture.result_text = response.content
                if metadata.get("sdk_type") in NON_PROSE_SDK_TYPES:
                    continue
                capture.text_parts.append(response.content)
    except TimeoutError as exc:
        _logger.warning("review call to %s got no complete reply within %g s", recipient, deadline_s)
        raise ProviderTimeoutError(
            f"review call got no complete reply within {deadline_s:g} s ({REVIEW_CALL_TIMEOUT_KEY})"
        ) from exc

    capture.tool_calls_made = add_optional(capture.tool_calls_made, turn_calls)
    if turn_records is not None:
        capture.tool_calls = (capture.tool_calls or []) + turn_records
    capture.failed_tool_calls = add_optional(capture.failed_tool_calls, turn_failures)
    capture.reasoning_chars = add_optional(capture.reasoning_chars, turn_reasoning)
    capture.turns = add_optional(capture.turns, turn_count)
    capture.cost_usd = add_optional_float(capture.cost_usd, turn_cost)
    if turn_usage is not None:
        capture.usage = capture.usage.plus(turn_usage)
