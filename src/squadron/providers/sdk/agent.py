"""ClaudeSDKAgent — wraps claude-agent-sdk for task execution."""

from __future__ import annotations

import asyncio
from collections.abc import AsyncIterator
from typing import Any

from claude_agent_sdk import (
    AssistantMessage,
    ClaudeAgentOptions,
    ClaudeSDKClient,
    ClaudeSDKError,
    CLIConnectionError,
    CLIJSONDecodeError,
    CLINotFoundError,
    ProcessError,
    RateLimitEvent,
    ResultMessage,
    ThinkingBlock,
    ToolResultBlock,
    ToolUseBlock,
    UserMessage,
)
from claude_agent_sdk import (
    query as sdk_query,
)
from claude_agent_sdk._errors import (  # pyright: ignore[reportPrivateUsage]
    MessageParseError,
)

from squadron.core.models import AgentState, Message
from squadron.core.teardown import close_best_effort
from squadron.core.tool_calls import TOOL_CALLS_KEY, ToolCallRecord, compact_arguments
from squadron.core.usage import RunTelemetry
from squadron.logging import get_logger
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
from squadron.providers.errors import (
    ProviderAPIError,
    ProviderAuthError,
    ProviderError,
    ProviderRateLimitError,
)
from squadron.providers.sdk.api_error import api_error_from_reply
from squadron.providers.sdk.command_answer import SYNTHETIC_MODEL, CommandAnswerReader
from squadron.providers.sdk.rate_limit import (
    MAX_RATE_LIMIT_RETRIES,
    RATE_LIMIT_MAX_BACKOFF_S,
    RateLimitRejected,
    RateLimitStats,
    event_blocks,
    is_throttle,
    rate_limit_backoff_s,
)
from squadron.providers.sdk.tool_names import canonical_tool_name
from squadron.providers.sdk.translation import translate_sdk_message
from squadron.providers.sdk.usage import (
    SessionCostMeter,
    SessionTokenMeter,
    read_command_usage,
    read_result_usage,
)


class ClaudeSDKAgent:
    """An autonomous agent backed by claude-agent-sdk."""

    def __init__(
        self,
        name: str,
        options: ClaudeAgentOptions,
        mode: str = "query",
        max_rate_limit_retries: int = MAX_RATE_LIMIT_RETRIES,
        rate_limit_cap_s: float = RATE_LIMIT_MAX_BACKOFF_S,
        tools_given: list[str] | None = None,
    ) -> None:
        self._name = name
        self._options = options
        self._mode = mode
        self._max_rate_limit_retries = max_rate_limit_retries
        self._rate_limit_cap_s = rate_limit_cap_s
        self._state = AgentState.idle
        self._client: ClaudeSDKClient | None = None
        self._log = get_logger(f"squadron.providers.sdk.agent.{name}")
        # Cumulative across the agent's life, so a caller can report what a
        # run actually cost in throttling rather than leaving it anecdotal.
        self._rate_limit_stats = RateLimitStats()
        # Canonical squadron tool names (design D5 parity with the OpenAI agent's
        # ``_tools_given``): what the run was offered, independent of whether it was used.
        # None when no tool list was configured, so a caller can tell "offered but unused"
        # apart from "never offered" (issue #110); [] is a declared tool-less run (#299).
        self._tools_given: list[str] | None = None if tools_given is None else list(tools_given)
        self._tool_calls_made = 0
        self._failed_tool_calls = 0
        # Each call by its SDK id, in call order, so a later result can mark it failed (#382).
        self._tool_calls: dict[str, ToolCallRecord] = {}
        self._reasoning_chars = 0
        # Distinct top-level answering model ids, in first-seen order (slice 927 D8,
        # D12). Reset per handle_message call, like the counters above.
        self._answering_models: list[str] = []
        # Turns, tokens, and cost summed over every ResultMessage in one handle_message
        # call (slice 175 D2); never per-message usage.
        self._telemetry = RunTelemetry()
        self._usage_warned = False
        # Results report the CLI session's running totals; one meter per connection.
        self._cost_meter = SessionCostMeter()
        self._token_meter = SessionTokenMeter()
        # Set in a command run, whose answer comes from a subagent (slice 957 D3). Only an
        # ``AgentConfig.command_output_schema`` sets the output format.
        self._command = CommandAnswerReader() if options.output_format is not None else None

    # -- Protocol properties ------------------------------------------------

    @property
    def name(self) -> str:
        return self._name

    @property
    def agent_type(self) -> str:
        return "sdk"

    @property
    def rate_limit_stats(self) -> RateLimitStats:
        """Throttling absorbed so far, for the caller's run summary."""
        return self._rate_limit_stats

    @property
    def state(self) -> AgentState:
        return self._state

    # -- Message handling ---------------------------------------------------

    async def handle_message(self, message: Message) -> AsyncIterator[Message]:
        """Route to query or client mode based on configuration."""
        # Per-message, matching the OpenAI-compatible agent: a caller sending a second
        # message on the same agent (the #92 review recovery turn) sums the two counts.
        self._tool_calls_made = 0
        self._failed_tool_calls = 0
        self._tool_calls = {}
        self._answering_models = []
        self._telemetry = RunTelemetry()
        self._usage_warned = False
        if self._command is not None:
            self._command.reset()
        stream = (
            self._handle_client_mode(message)
            if self._mode == "client"
            else self._handle_query_mode(message)
        )
        try:
            async for msg in stream:
                yield msg
        except ProviderError as exc:
            # A failed call still spent what its completed results reported (D5).
            if exc.telemetry is None:
                exc.telemetry = self._telemetry.snapshot()
            raise

    async def _skip_unparseable(self, stream: AsyncIterator[Any]) -> AsyncIterator[Any]:
        """Yield SDK messages, handling two distinct concerns.

        1. **An unparseable message.** The bundled CLI can emit a message
           type newer than the installed SDK's parser knows. The parser
           raises ``MessageParseError``, which terminates the SDK's
           generator permanently — the next ``__anext__`` raises
           ``StopAsyncIteration``. There is nothing to resume; the skip
           below just ends iteration cleanly (WARNING, then return) instead
           of propagating an exception over a message that carried nothing
           the caller needed.
        2. **A typed ``RateLimitEvent``.** The stream stays alive when one
           arrives — it parses like any other message. A ``rejected``
           status is a genuine throttle: this raises ``RateLimitRejected``,
           which the caller's retry loop catches via ``is_throttle``. An
           informational status (``allowed``/``allowed_warning``) is logged
           at DEBUG and yielded through unchanged, reaching translation the
           same way any other message type does — it must not be dropped.

        Connection errors, process failures, and every other
        ``ClaudeSDKError`` propagate untouched.
        """
        iterator = stream.__aiter__()
        while True:
            try:
                sdk_msg = await iterator.__anext__()
            except StopAsyncIteration:
                return
            except MessageParseError as exc:
                self._log.warning(
                    "Skipping SDK message this version cannot parse (%s); stream continues.",
                    exc,
                )
                continue
            if isinstance(sdk_msg, RateLimitEvent):
                if event_blocks(sdk_msg):
                    raise RateLimitRejected(
                        f"rate_limit_event status={sdk_msg.rate_limit_info.status!r}"
                    )
                self._log.debug(
                    "Informational rate-limit event (%s); passing through.",
                    sdk_msg.rate_limit_info.status,
                )
            if isinstance(sdk_msg, AssistantMessage):
                api_error = api_error_from_reply(sdk_msg, subagent_answers=self._command is not None)
                if api_error is not None:
                    # Raised before translation so the CLI's notice never reaches the
                    # caller as the model's reply, and no retry or recovery turn follows.
                    self._state = AgentState.failed
                    raise api_error
            yield sdk_msg

    def _translate_and_track(self, sdk_msg: Any) -> list[Message]:
        """Translate one SDK message, updating tool-use counters and stamping telemetry.

        Mirrors the OpenAI agent's ``_stamp_tool_telemetry`` (design D5 parity, issue
        #110): a caller must be able to tell "offered tools, used none" apart from "never
        offered any." Counters accumulate across the whole stream; the ``ResultMessage`` is
        the SDK's own end-of-turn signal, so telemetry is stamped there rather than on the
        last yielded ``Message`` — buffering to find "the last message" would require
        holding the whole stream in memory first.
        """
        command = self._command
        if command is not None:
            command.read(sdk_msg)
        if isinstance(sdk_msg, AssistantMessage):
            for block in sdk_msg.content:
                if isinstance(block, ToolUseBlock):
                    if command is not None and command.is_answer(block):
                        continue
                    self._tool_calls_made += 1
                    self._tool_calls[block.id] = ToolCallRecord(
                        canonical_tool_name(block.name), compact_arguments(block.input)
                    )
                elif isinstance(block, ThinkingBlock):
                    self._reasoning_chars += len(block.thinking)
            # Top-level only (slice 927 D8): a subagent spawned through the Task tool
            # can legitimately run another model and did not write the review.
            # <synthetic> is the CLI's placeholder assistant-message model, not a
            # real answer.
            if (
                sdk_msg.parent_tool_use_id is None
                and sdk_msg.model != SYNTHETIC_MODEL
                and sdk_msg.model not in self._answering_models
            ):
                self._answering_models.append(sdk_msg.model)
        elif isinstance(sdk_msg, UserMessage) and isinstance(sdk_msg.content, list):
            # The SDK delivers tool results inside a UserMessage's content, never as a
            # top-level message (D4). String content carries no blocks.
            failed = [
                block
                for block in sdk_msg.content
                if isinstance(block, ToolResultBlock)
                and block.is_error
                and not (command is not None and command.is_answer(block))
            ]
            self._failed_tool_calls += len(failed)
            for block in failed:
                if (record := self._tool_calls.get(block.tool_use_id)) is not None:
                    record.failed = True

        if isinstance(sdk_msg, ResultMessage):
            self._fold_result(sdk_msg)
        translated = translate_sdk_message(sdk_msg, sender=self._name)
        if isinstance(sdk_msg, ResultMessage) and translated:
            final = translated[-1]
            final.metadata["stop_reason"] = sdk_msg.stop_reason
            final.metadata["reasoning_chars"] = self._reasoning_chars
            final.metadata[FAILED_TOOL_CALLS_KEY] = self._failed_tool_calls
            final.metadata[ANSWERING_MODELS_KEY] = list(
                self._answering_models if command is None else command.models
            )
            if command is not None:
                final.metadata[COMMAND_ANSWER_KEY] = command.answer
                final.metadata[CLI_VERSION_KEY] = command.cli_version
            final.metadata[TURNS_KEY] = self._telemetry.turns
            final.metadata[USAGE_KEY] = (
                self._telemetry.usage if self._telemetry.usage.reported else None
            )
            final.metadata[COST_USD_KEY] = self._telemetry.cost_usd
            # `is not None`, not truthiness: a tool-less step (#299) reports 0 calls made,
            # which is how the dispatch notices a model that used a tool anyway.
            if self._tools_given is not None:
                final.metadata[TOOLS_GIVEN_KEY] = list(self._tools_given)
                final.metadata[TOOL_CALLS_MADE_KEY] = self._tool_calls_made
                final.metadata[TOOL_CALLS_KEY] = list(self._tool_calls.values())
        return translated

    def _fold_result(self, sdk_msg: ResultMessage) -> None:
        """Add one result's turns, tokens, and cost to this call's telemetry."""
        usage, turns, cost = read_result_usage(sdk_msg)
        if self._command is not None:
            # A command run reports no turns and all-zero usage of its own.
            turns = self._command.turns
            usage = self._token_meter.charge(read_command_usage(sdk_msg))
        if usage is None and not self._usage_warned:
            self._usage_warned = True
            self._log.warning("SDK result reported no token usage; usage will not be recorded")
        self._telemetry.fold_result(turns=turns, usage=usage, cost_usd=self._cost_meter.charge(cost))

    async def _handle_query_mode(self, message: Message) -> AsyncIterator[Message]:
        """One-shot execution via ``sdk_query``.

        Retries the full query on a ``rate_limit_event``, waiting an
        exponentially increasing delay first. The delay is not optional:
        retrying immediately hammers the limiter and can cause the very
        limit it is trying to survive.
        """
        self._state = AgentState.processing
        retries = 0
        while True:
            try:
                # Each query is a new CLI process.
                self._cost_meter = SessionCostMeter()
                self._token_meter = SessionTokenMeter()
                stream = sdk_query(prompt=message.content, options=self._options)
                async for sdk_msg in self._skip_unparseable(stream):
                    for translated in self._translate_and_track(sdk_msg):
                        yield translated
                self._state = AgentState.idle
                return
            except CLINotFoundError as exc:
                self._state = AgentState.failed
                raise ProviderAuthError(str(exc)) from exc
            except ProcessError as exc:
                self._state = AgentState.failed
                raise ProviderAPIError(str(exc), status_code=getattr(exc, "exit_code", None)) from exc
            except ClaudeSDKError as exc:
                if is_throttle(exc) and retries < self._max_rate_limit_retries:
                    retries += 1
                    delay = rate_limit_backoff_s(retries, self._rate_limit_cap_s)
                    self._log.warning(
                        "Rate limited (attempt %d/%d); waiting %.0fs before retry.",
                        retries,
                        self._max_rate_limit_retries,
                        delay,
                    )
                    self._rate_limit_stats.record(delay)
                    await asyncio.sleep(delay)
                    continue
                self._state = AgentState.failed
                if is_throttle(exc):
                    raise ProviderRateLimitError(str(exc)) from exc
                raise ProviderError(str(exc)) from exc

    async def _handle_client_mode(self, message: Message) -> AsyncIterator[Message]:
        """Multi-turn execution via ``ClaudeSDKClient``.

        Includes rate-limit retry logic: a ``rejected`` ``RateLimitEvent``
        raises ``RateLimitRejected`` (see ``_skip_unparseable``). We wait an
        exponentially increasing delay, then restart ``receive_response()``
        on the same session (the underlying channel remains intact), up to
        ``MAX_RATE_LIMIT_RETRIES`` times.
        """
        self._state = AgentState.processing
        try:
            if self._client is None:
                self._client = ClaudeSDKClient(options=self._options)
                self._cost_meter = SessionCostMeter()
                self._token_meter = SessionTokenMeter()
                await self._client.connect()
            await self._client.query(prompt=message.content)
            retries = 0
            while True:
                progressed = False
                try:
                    async for sdk_msg in self._skip_unparseable(self._client.receive_response()):
                        progressed = True
                        for translated in self._translate_and_track(sdk_msg):
                            yield translated
                    break  # normal completion
                except ClaudeSDKError as exc:
                    # A throttle that arrives *after* work came through is a
                    # fresh event, not another attempt at the same blocked
                    # call. Without this reset the budget is a cap on
                    # throttles-per-run rather than on consecutive failures,
                    # so a long audit exhausts it while still making progress.
                    if progressed:
                        retries = 0
                    if is_throttle(exc) and retries < self._max_rate_limit_retries:
                        retries += 1
                        delay = rate_limit_backoff_s(retries, self._rate_limit_cap_s)
                        self._log.warning(
                            "Rate limited (attempt %d/%d); waiting %.0fs before retry.",
                            retries,
                            self._max_rate_limit_retries,
                            delay,
                        )
                        self._rate_limit_stats.record(delay)
                        await asyncio.sleep(delay)
                        continue
                    raise
            self._state = AgentState.idle
        except CLINotFoundError as exc:
            self._state = AgentState.failed
            raise ProviderAuthError(str(exc)) from exc
        except ProcessError as exc:
            self._state = AgentState.failed
            raise ProviderAPIError(str(exc), status_code=getattr(exc, "exit_code", None)) from exc
        except (CLIConnectionError, CLIJSONDecodeError, ClaudeSDKError) as exc:
            self._state = AgentState.failed
            raise ProviderError(str(exc)) from exc

    # -- Lifecycle ----------------------------------------------------------

    async def shutdown(self) -> None:
        """Disconnect client if in multi-turn mode."""
        if self._client is not None:
            await close_best_effort(self._client.disconnect, self._log, "SDKAgent.shutdown")
            self._client = None
        self._state = AgentState.terminated
