"""Agent and AgentProvider Protocols — contracts for all provider implementations."""

from __future__ import annotations

from collections.abc import AsyncIterator
from dataclasses import dataclass
from enum import StrEnum
from typing import Protocol, runtime_checkable

from squadron.core.models import AgentConfig, AgentState, Message

# Tool-use telemetry keys providers stamp on a response's metadata. Defined once;
# every producer and consumer references these.
TOOLS_GIVEN_KEY = "tools_given"
TOOL_CALLS_MADE_KEY = "tool_calls_made"
FAILED_TOOL_CALLS_KEY = "failed_tool_calls"
FIRST_TOOL_ERROR_KEY = "first_tool_error"

# Usage telemetry keys stamped on a call's final message (slices 931 D8, 175 D4):
# requests sent, ``TokenUsage``, and the provider-reported cost in USD.
USAGE_KEY = "usage"
TURNS_KEY = "turns"
COST_USD_KEY = "cost_usd"
ANSWERING_MODELS_KEY = "answering_models"

# Stamped on the final message of a command run only (slice 957 D3): the structured answer
# its subagent gave (absent when it gave none), and the Claude Code version that ran it.
COMMAND_ANSWER_KEY = "command_answer"
CLI_VERSION_KEY = "cli_version"


class ProviderType(StrEnum):
    """Registered provider type identifiers."""

    OPENAI = "openai"
    SDK = "sdk"
    OPENAI_OAUTH = "openai-oauth"


class ProfileName(StrEnum):
    """Built-in profile identifiers."""

    OPENAI = "openai"
    OPENROUTER = "openrouter"
    LOCAL = "local"
    GEMINI = "gemini"
    SDK = "sdk"
    OPENAI_OAUTH = "openai-oauth"


class AuthType(StrEnum):
    """Authentication strategy identifiers."""

    API_KEY = "api_key"
    SESSION = "session"
    OAUTH = "oauth"


@dataclass(frozen=True)
class ProviderCapabilities:
    """Declared capabilities of a provider.

    Callers adapt based on capabilities, not provider identity.
    """

    can_read_files: bool = False
    """Agent can read project files directly (e.g. SDK, Codex sandbox)."""

    supports_system_prompt: bool = True
    """Agent accepts a system prompt via config."""

    supports_streaming: bool = False
    """Agent yields incremental response chunks."""

    applies_output_budget: bool = False
    """Agent sends ``AgentConfig.max_output_tokens`` on its requests (slice 924)."""

    applies_effort: bool = False
    """Agent sends ``AgentConfig.effort`` on its requests (slice 931 D4)."""

    runs_squadron_tools: bool = False
    """Agent executes squadron's own tools from ``AgentConfig.allowed_tools`` (slice 945)."""

    honors_empty_tools: bool = False
    """``AgentConfig.allowed_tools == []`` leaves the agent with no tools at all (#299).

    Only meaningful for a provider that brings tools of its own (``can_read_files``): it
    says the provider can be told to drop them, and shows it by refusing any tool use.
    """


@runtime_checkable
class Agent(Protocol):
    """A participant that can receive and produce messages."""

    @property
    def name(self) -> str:
        """Agent display name."""
        ...

    @property
    def agent_type(self) -> str:
        """Execution model identifier."""
        ...

    @property
    def state(self) -> AgentState:
        """Current lifecycle state."""
        ...

    def handle_message(self, message: Message) -> AsyncIterator[Message]:
        """Process an incoming message and yield response messages."""
        ...

    async def shutdown(self) -> None:
        """Gracefully shut down the agent."""
        ...


@runtime_checkable
class AgentProvider(Protocol):
    """Creates and manages agents of a specific type."""

    @property
    def provider_type(self) -> str:
        """Provider identifier."""
        ...

    @property
    def capabilities(self) -> ProviderCapabilities:
        """Declared capabilities of this provider."""
        ...

    async def create_agent(self, config: AgentConfig) -> Agent:
        """Create an agent from configuration."""
        ...

    async def validate_credentials(self) -> bool:
        """Check that credentials are valid and the provider is reachable."""
        ...
