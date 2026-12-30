"""ClaudeSDKProvider implementation. Creates and manages SDK-based agents."""

from __future__ import annotations

from typing import TYPE_CHECKING

from claude_agent_sdk import ClaudeAgentOptions, PermissionResultDeny, ToolPermissionContext

from squadron.core.models import AgentConfig, Effort
from squadron.logging import get_logger
from squadron.providers.base import ProviderCapabilities, ProviderType
from squadron.providers.errors import ProviderError
from squadron.providers.sdk.confinement import confined_cli_options
from squadron.providers.sdk.settings import SDK_MAX_BUFFER_BYTES, cli_settings, sdk_settings_options
from squadron.providers.sdk.tool_names import translate_tool_names

if TYPE_CHECKING:
    from squadron.providers.sdk.agent import ClaudeSDKAgent

_log = get_logger("squadron.providers.sdk.provider")

# Default permission mode for programmatic agents — interactive mode hangs.
_DEFAULT_PERMISSION_MODE = "acceptEdits"
# Asks `can_use_tool` about every tool call; used for a step that declared no tools (#299).
_TOOL_LESS_PERMISSION_MODE = "default"
# CLI flag (no value): use only MCP servers passed with --mcp-config, and squadron
# passes none. Applied whenever a step declares its tool list.
_NO_AMBIENT_TOOL_SERVERS: dict[str, str | None] = {"strict-mcp-config": None}


async def deny_every_tool(
    tool_name: str, tool_input: dict[str, object], context: ToolPermissionContext
) -> PermissionResultDeny:
    """``can_use_tool`` callback for a step that declared ``allowed_tools: []`` (#299).

    With an empty tool list the model has nothing to call, so reaching here means the
    isolation leaked. Deny the call so nothing runs unchecked, and say so at ERROR.
    """
    _log.error("tool-less SDK step was offered tool %r; denied (isolation leak)", tool_name)
    return PermissionResultDeny(message="This step runs without tools.")


def sdk_effort_options(effort: Effort | None) -> dict[str, object]:
    """``ClaudeAgentOptions`` entries for ``effort`` (slice 931 D1).

    ``none`` has no SDK effort level; it disables thinking instead. Every other level is
    one the SDK accepts as-is. Unset sends neither, so the backend default applies.
    """
    if effort is None:
        return {}
    if effort is Effort.none:
        return {"thinking": {"type": "disabled"}}
    return {"effort": effort.value}


class ClaudeSDKProvider:
    """Creates SDK-based agents backed by claude-agent-sdk."""

    @property
    def provider_type(self) -> str:
        return ProviderType.SDK

    @property
    def capabilities(self) -> ProviderCapabilities:
        return ProviderCapabilities(
            can_read_files=True,
            supports_system_prompt=True,
            supports_streaming=True,
            applies_effort=True,
            honors_empty_tools=True,
        )

    async def create_agent(self, config: AgentConfig) -> ClaudeSDKAgent:
        """Build ``ClaudeAgentOptions`` from *config* and return agent."""
        kwargs: dict[str, object] = {}
        # Slice 924 B2: the SDK agent sends no per-request budget, so say so rather
        # than drop it silently. Warned here because the agent never sees the config.
        if config.max_output_tokens is not None:
            _log.warning(
                "SDK agent cannot apply max_output_tokens=%d; the backend default applies",
                config.max_output_tokens,
            )

        # The preset form is the only way to get the CLI's default system
        # prompt: the SDK emits no --system-prompt flag for it, so the CLI
        # falls back to its own. A str (including "") or None both send
        # --system-prompt "", which is an *empty* prompt, not the default.
        # ``append`` carries the caller's instructions *alongside* the preset
        # rather than replacing it (#85): a review template sent as the entire
        # system prompt discards the CLI's tool-use discipline, which is the
        # whole reason the preset is used here.
        if config.use_default_system_prompt:
            preset: dict[str, str] = {"type": "preset", "preset": "claude_code"}
            if config.instructions:
                preset["append"] = config.instructions
            kwargs["system_prompt"] = preset
        elif config.instructions is not None:
            kwargs["system_prompt"] = config.instructions
        if config.model is not None:
            kwargs["model"] = config.model
        if config.unapproved_tools and config.allowed_tools is None:
            raise ProviderError(
                "unapproved_tools needs allowed_tools: without it every tool is offered"
            )
        # Canonical names (pre-translation), so tool telemetry (issue #110) is stamped in
        # the same vocabulary the OpenAI agent uses — callers never see Claude's names.
        offered_tools = (
            None if config.allowed_tools is None else [*config.allowed_tools, *config.unapproved_tools]
        )
        if config.allowed_tools is not None and offered_tools is not None:
            # Canonical -> Claude vocabulary happens here and only here; see tool_names.
            # Both are set deliberately: they answer different questions. `tools`
            # is what exists at all, `allowed_tools` what is pre-approved. Setting
            # only the latter left the CLI's full default set reachable, so a
            # review declaring three read-only tools could still run Bash
            # (issue #69). An allowlist is used rather than `disallowed_tools`
            # because a denylist must be re-audited every time the CLI's defaults
            # grow, and drifts silently when nobody does. The two differ only by
            # `unapproved_tools`, which exist but are left to the permission mode (957 D7).
            kwargs["tools"] = translate_tool_names(offered_tools)
            kwargs["allowed_tools"] = translate_tool_names(config.allowed_tools)
            # `tools` only limits the built-in set. Without this the CLI still loads
            # every MCP server and claude.ai connector the user has (mail, drive,
            # calendar), which a bypass-permissions step could call, and whose
            # definitions cost about 55k tokens of context on every turn.
            kwargs["extra_args"] = dict(_NO_AMBIENT_TOOL_SERVERS)
        if config.cwd is not None:
            kwargs["cwd"] = config.cwd
        # Auto-memory is an explicit per-path choice (slice 932 D11), always
        # applied; setting_sources only when given (a caller may leave it None).
        settings = sdk_settings_options(
            config.setting_sources or [],
            auto_memory=config.auto_memory,
            base_env=kwargs.get("env"),  # type: ignore[arg-type]
        )
        kwargs["env"] = settings["env"]
        if config.setting_sources is not None:
            kwargs["setting_sources"] = settings["setting_sources"]
        claude_settings = cli_settings(config.claude_settings, reads_only_cwd=config.reads_only_cwd)
        if claude_settings is not None:
            kwargs["settings"] = claude_settings
        kwargs.update(
            confined_cli_options(
                cwd=config.cwd or ".",
                setting_sources=config.setting_sources,
                claude_settings=claude_settings,
            )
        )
        if config.command_output_schema is not None:
            kwargs["output_format"] = {"type": "json_schema", "schema": config.command_output_schema}

        # A tool-less step is not auto-approved (#299): the default mode asks
        # `can_use_tool` about every call, and that callback denies them all.
        tool_less = config.allowed_tools == []
        if tool_less:
            kwargs["can_use_tool"] = deny_every_tool
        default_mode = _TOOL_LESS_PERMISSION_MODE if tool_less else _DEFAULT_PERMISSION_MODE
        kwargs["permission_mode"] = (
            config.permission_mode if config.permission_mode is not None else default_mode
        )

        hooks = config.credentials.get("hooks")
        if hooks is not None:
            kwargs["hooks"] = hooks

        kwargs.update(sdk_effort_options(config.effort))
        kwargs["max_buffer_size"] = SDK_MAX_BUFFER_BYTES

        options = ClaudeAgentOptions(**kwargs)  # type: ignore[arg-type]
        mode = config.credentials.get("mode", "query")

        # Deferred import to avoid circular / stub-state issues at module load.
        from squadron.providers.sdk.agent import ClaudeSDKAgent

        _log.debug("Creating SDK agent %r (mode=%s)", config.name, mode)
        agent_kwargs: dict[str, object] = {}
        retries = config.credentials.get("max_rate_limit_retries")
        if retries is not None:
            agent_kwargs["max_rate_limit_retries"] = int(retries)  # pyright: ignore[reportArgumentType]
        cap_s = config.credentials.get("rate_limit_cap_s")
        if cap_s is not None:
            agent_kwargs["rate_limit_cap_s"] = float(cap_s)  # pyright: ignore[reportArgumentType]
        if offered_tools is not None:
            agent_kwargs["tools_given"] = offered_tools
        return ClaudeSDKAgent(name=config.name, options=options, mode=mode, **agent_kwargs)  # pyright: ignore[reportArgumentType]

    async def validate_credentials(self) -> bool:
        """Return ``True`` if ``claude_agent_sdk`` is importable."""
        try:
            __import__("claude_agent_sdk")
        except ImportError:
            return False
        return True
