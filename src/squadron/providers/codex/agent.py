"""CodexAgent — agentic provider via the official Codex Python SDK (``openai_codex``)."""

from __future__ import annotations

import asyncio
import os
import time
from collections.abc import AsyncIterator
from typing import TYPE_CHECKING, Any

from squadron.config.keys import CODEX_PERSIST_THREADS_KEY
from squadron.config.manager import get_typed_config
from squadron.core.models import AgentConfig, AgentState, Message, MessageType
from squadron.core.teardown import close_best_effort
from squadron.core.usage import TokenUsage
from squadron.logging import get_logger
from squadron.providers.base import TURNS_KEY, USAGE_KEY, ProviderType
from squadron.providers.codex.auth import OAuthFileStrategy
from squadron.providers.codex.reviewer_limits import RUNTIME_ENV, reviewer_thread_config
from squadron.providers.codex.turn_result import collect_turn
from squadron.providers.errors import ProviderError, ProviderTimeoutError
from squadron.tools.builtin import READ_TOOL_NAMES

if TYPE_CHECKING:
    from openai_codex import AsyncCodex, AsyncThread, AsyncTurnHandle, Sandbox, TurnResult

_log = get_logger("squadron.providers.codex.agent")

_SANDBOX_KEY = "sandbox"
_TURN_TIMEOUT_KEY = "codex.turn_timeout_s"
_RPC_TIMEOUT_KEY = "codex.account_timeout_s"

# D2 refusals; each names the fix.
_TOOLS_REFUSAL = (
    "Codex does not run squadron's tools beyond reading files ({accepted}); remove {refused} "
    "from `allowed_tools` (Codex writes through its own sandbox) or use a profile that "
    "supports them."
)
_READ_ONLY_WRITES_REFUSAL = (
    "profile `{profile}` runs Codex with a read-only sandbox; this step must write files. "
    'Set `sandbox = "workspace-write"` in the profile credentials.'
)
_WRITE_STEP_SANDBOX_INFO = (
    "Codex profile `%s` sets no sandbox; this write step runs with workspace-write "
    '(set `sandbox = "read-only"` in the profile to refuse write steps instead)'
)
_PINNED_SANDBOX_REVIEW = (
    "Codex profile `%s` pins the sandbox %s, so this review is not limited to reading its "
    "directory; remove `sandbox` from the profile credentials to limit it"
)


def _tool_list(names: list[str]) -> str:
    return ", ".join(f"`{name}`" for name in names)


class CodexAgent:
    """Agentic provider backed by the official Codex Python SDK.

    ``openai-codex`` bundles the Codex runtime binary; the SDK locates it itself.

    The SDK client is started lazily on first ``handle_message()`` call and
    reused; subsequent messages continue the same thread.
    """

    def __init__(self, name: str, config: AgentConfig) -> None:
        self._name = name
        self._config = config
        self._state = AgentState.idle
        # Codex ignores allowed_tools. Read tools are covered by its native file access
        # (every review template declares them); any other tool is refused, since a step
        # must not report success on a grant it never got (D2, #211).
        refused = sorted(set(config.allowed_tools or ()) - READ_TOOL_NAMES)
        if refused:
            raise ProviderError(
                _TOOLS_REFUSAL.format(
                    accepted=_tool_list(sorted(READ_TOOL_NAMES)), refused=_tool_list(refused)
                )
            )
        # Slice 924 B2: Codex sends no per-request budget; say so rather than drop it.
        if config.max_output_tokens is not None:
            _log.warning(
                "Codex agent cannot apply max_output_tokens=%d; the backend default applies",
                config.max_output_tokens,
            )
        self._codex: AsyncCodex | None = None
        self._thread: AsyncThread | None = None

    @property
    def name(self) -> str:
        return self._name

    @property
    def agent_type(self) -> str:
        return ProviderType.OPENAI_OAUTH

    @property
    def state(self) -> AgentState:
        return self._state

    async def handle_message(self, message: Message) -> AsyncIterator[Message]:
        """Send a message to the Codex agent and yield response Messages."""
        self._state = AgentState.processing
        try:
            response_text, usage = await self._run_prompt(message.content)
            # Same telemetry keys the OpenAI agent stamps, read by review's collect_turn.
            yield Message(
                sender=self._name,
                recipients=[],
                content=response_text,
                message_type=MessageType.chat,
                metadata={TURNS_KEY: 1, USAGE_KEY: usage},
            )
        except ProviderError:
            raise
        except Exception as exc:
            raise ProviderError(f"Codex agent error: {exc}") from exc
        finally:
            self._state = AgentState.idle

    async def shutdown(self) -> None:
        """Tear down the SDK client."""
        await self._close_client()
        self._state = AgentState.terminated

    async def _close_client(self) -> None:
        """Close the SDK client (if any) and forget it and its thread."""
        if self._codex is not None:
            await close_best_effort(self._codex.close, _log, "CodexAgent")
        self._codex = None
        self._thread = None

    async def _run_prompt(self, prompt: str) -> tuple[str, TokenUsage]:
        """Send prompt via SDK and return the response text and the turn's usage."""
        if self._config.model is None:
            raise ProviderError(
                "model is required for Codex agents. Specify --model or use a model alias (e.g. sol)."
            )
        if self._thread is None:
            await self._start_thread(self._config.model)
        result = await self._run_turn_translating_errors(prompt)
        return self._checked_response(result), _turn_usage(result)

    async def _run_turn_translating_errors(self, prompt: str) -> TurnResult:
        """Run a turn, mapping SDK errors to ``ProviderError`` (Failure Modes)."""
        from openai_codex import (
            CodexRpcError,
            ServerBusyError,
            TransportClosedError,
        )

        try:
            return await self._run_turn(prompt)
        except TransportClosedError as exc:
            # The runtime is gone; drop it so the next message starts a new one.
            self._codex = None
            self._thread = None
            raise ProviderError(f"Codex runtime connection closed: {exc}") from exc
        except ServerBusyError as exc:  # includes RetryLimitExceededError
            raise ProviderError(f"Codex server busy: {exc}") from exc
        except CodexRpcError as exc:
            raise ProviderError(
                f"Codex rejected the request: {exc}. {OAuthFileStrategy().setup_hint}."
            ) from exc

    async def _run_turn(self, prompt: str) -> TurnResult:
        """Run one turn under ``codex.turn_timeout_s``; interrupt it on expiry."""
        timeout_s = get_typed_config(_TURN_TIMEOUT_KEY, int)
        if self._thread is None:
            raise ProviderError("Codex turn requested before the thread started")
        turn: AsyncTurnHandle | None = None
        try:
            async with asyncio.timeout(timeout_s):
                turn = await self._thread.turn(prompt, **self._turn_options())
                return await collect_turn(turn)
        except TimeoutError as exc:
            if turn is not None:
                await self._interrupt(turn)
            raise ProviderTimeoutError(f"Codex turn timed out after {timeout_s} s") from exc
        except RuntimeError as exc:
            # The SDK reports a failed turn (and a missing completion event)
            # as a bare RuntimeError carrying the runtime's error message. A turn that
            # failed on a used-up limit left collect_turn as UsageLimitReached instead.
            raise ProviderError(f"Codex turn failed: {exc}") from exc

    def _turn_options(self) -> dict[str, Any]:
        """Per-turn SDK options: effort maps by name to ``ReasoningEffort`` (D5)."""
        if self._config.effort is None:
            return {}
        from openai_codex.types import ReasoningEffort

        return {"effort": ReasoningEffort(self._config.effort.value)}

    async def _interrupt(self, turn: AsyncTurnHandle) -> None:
        """Best-effort interrupt of a timed-out turn, bounded so a hung runtime cannot block."""
        from openai_codex import CodexError

        try:
            async with asyncio.timeout(get_typed_config(_RPC_TIMEOUT_KEY, int)):
                await turn.interrupt()
        except (TimeoutError, CodexError, RuntimeError):
            # The turn already failed with a timeout, which is what gets raised;
            # shutdown() tears down the runtime either way.
            _log.warning("Codex turn interrupt after timeout did not complete", exc_info=True)

    @staticmethod
    def _checked_response(result: TurnResult) -> str:
        """Return the turn's response text, or raise for an interrupted or empty turn."""
        from openai_codex.types import TurnStatus

        if result.status == TurnStatus.interrupted:
            raise ProviderError("Codex turn interrupted")
        text = result.final_response
        if text is None or not text.strip():
            raise ProviderError("Codex turn completed with no response text")
        return text

    async def _start_thread(self, model: str) -> None:
        """Start the SDK client and open a thread (first message only)."""
        from openai_codex import (
            ApprovalMode,
            AsyncCodex,
            CodexConfig,
            CodexError,
        )

        sandbox = self._resolve_sandbox()
        self._check_sandbox_allows_writes(sandbox)
        limit_reads = self._limits_reads(sandbox)

        started = time.monotonic()
        codex = AsyncCodex(CodexConfig(env=RUNTIME_ENV if limit_reads else None))
        try:
            # Spawn + initialize: CodexError from the protocol, OSError when the
            # binary cannot run, RuntimeError from initialize-metadata checks.
            self._codex = await codex.__aenter__()
        except (CodexError, OSError, RuntimeError) as exc:
            raise ProviderError(f"Codex runtime failed to start: {exc}") from exc
        _log.debug("Codex runtime started in %.2fs", time.monotonic() - started)
        cwd = self._config.cwd or os.getcwd()
        try:
            config = (
                await reviewer_thread_config(self._codex, cwd, limit_reads=limit_reads)
                if self._config.reads_only_cwd
                else None
            )
            self._thread = await self._codex.thread_start(
                model=model,
                sandbox=None if limit_reads else sandbox,
                config=config,
                cwd=cwd,
                approval_mode=ApprovalMode.deny_all,
                base_instructions=self._config.instructions or None,
                # A saved thread is listed in the Codex and ChatGPT desktop apps: one
                # sidebar entry per squadron call.
                ephemeral=not get_typed_config(CODEX_PERSIST_THREADS_KEY, bool),
            )
        except CodexError as exc:
            await self._close_client()
            raise ProviderError(f"Codex thread start failed: {exc}") from exc
        _log.debug("Codex thread started: model=%s", model)

    def _check_sandbox_allows_writes(self, sandbox: Sandbox) -> None:
        """Refuse a write-required step on a read-only sandbox (D2).

        Runs before the runtime starts, so a refusal costs no model call. The profile name
        is not on ``AgentConfig``; the provider id stands in for it. A step that does not
        write (review) is correctly read-only, so nothing is logged for it (#224).
        """
        from openai_codex import Sandbox

        if sandbox == Sandbox.read_only and self._config.requires_writes:
            raise ProviderError(_READ_ONLY_WRITES_REFUSAL.format(profile=self._config.provider))

    def _limits_reads(self, sandbox: Sandbox) -> bool:
        """Whether the permission profile that reads only ``cwd`` replaces *sandbox*."""
        from openai_codex import Sandbox

        if not self._config.reads_only_cwd:
            return False
        if sandbox == Sandbox.read_only:
            return True
        _log.warning(_PINNED_SANDBOX_REVIEW, self._config.provider, sandbox.value)
        return False

    def _resolve_sandbox(self) -> Sandbox:
        """Validate ``credentials["sandbox"]`` against the SDK enum.

        Unset, a write-required step gets workspace-write (approvals stay deny-all) and
        anything else read-only; only a profile that pins read-only refuses a write step.
        """
        from openai_codex import Sandbox

        raw = self._config.credentials.get(_SANDBOX_KEY)
        if raw is None:
            if not self._config.requires_writes:
                return Sandbox.read_only
            _log.info(_WRITE_STEP_SANDBOX_INFO, self._config.provider)
            return Sandbox.workspace_write
        try:
            return Sandbox(raw)
        except ValueError as exc:
            valid = ", ".join(member.value for member in Sandbox)
            raise ProviderError(f"Invalid Codex sandbox {raw!r}; valid values: {valid}") from exc


def _turn_usage(result: object) -> TokenUsage:
    """Map ``TurnResult.usage.last`` to ``TokenUsage`` (D6); unreported fields stay ``None``."""
    usage = getattr(result, "usage", None)
    if usage is None:
        _log.debug("Codex turn reported no token usage")
        return TokenUsage()
    last = usage.last
    return TokenUsage(
        prompt=getattr(last, "input_tokens", None),
        cached=getattr(last, "cached_input_tokens", None),
        completion=getattr(last, "output_tokens", None),
        reasoning=getattr(last, "reasoning_output_tokens", None),
    )
