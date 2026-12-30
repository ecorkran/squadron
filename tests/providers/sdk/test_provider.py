"""Tests for ClaudeSDKProvider — options mapping, defaults, and credentials."""

from __future__ import annotations

import json
import logging
from unittest.mock import MagicMock, patch

import pytest
from claude_agent_sdk import ClaudeAgentOptions, PermissionResultDeny

from squadron.core.models import AgentConfig, Effort
from squadron.providers.errors import ProviderError
from squadron.providers.sdk.provider import ClaudeSDKProvider

# Patch target: the deferred import inside create_agent resolves from this module.
_AGENT_PATCH = "squadron.providers.sdk.agent.ClaudeSDKAgent"


@pytest.fixture
def provider() -> ClaudeSDKProvider:
    return ClaudeSDKProvider()


# ---------------------------------------------------------------------------
# provider_type
# ---------------------------------------------------------------------------


def test_provider_type(provider: ClaudeSDKProvider) -> None:
    assert provider.provider_type == "sdk"


# ---------------------------------------------------------------------------
# create_agent — option mapping
# ---------------------------------------------------------------------------


class TestCreateAgent:
    @pytest.mark.asyncio
    async def test_minimal_config(self, provider: ClaudeSDKProvider) -> None:
        config = AgentConfig(name="basic", agent_type="sdk", provider="sdk")
        with patch(
            _AGENT_PATCH,
            create=True,
        ) as mock_cls:
            mock_cls.return_value = MagicMock()
            await provider.create_agent(config)

            mock_cls.assert_called_once()
            _, kwargs = mock_cls.call_args
            assert kwargs["name"] == "basic"
            assert kwargs["mode"] == "query"
            # Options should have default permission_mode only
            opts = kwargs["options"]
            assert opts.permission_mode == "acceptEdits"

    @pytest.mark.asyncio
    async def test_full_sdk_config(self, provider: ClaudeSDKProvider) -> None:
        config = AgentConfig(
            name="full",
            agent_type="sdk",
            provider="sdk",
            instructions="You are a code reviewer.",
            model="claude-opus-4-20250514",
            allowed_tools=["read_file", "bash"],
            cwd="/workspace",
            setting_sources=["project"],
            permission_mode="bypassPermissions",
        )
        with patch(
            _AGENT_PATCH,
            create=True,
        ) as mock_cls:
            mock_cls.return_value = MagicMock()
            await provider.create_agent(config)

            opts = mock_cls.call_args.kwargs["options"]
            assert opts.system_prompt == "You are a code reviewer."
            assert opts.model == "claude-opus-4-20250514"
            # Canonical names are translated to Claude vocabulary at the config-build edge.
            assert opts.allowed_tools == ["Read", "Bash"]
            assert opts.cwd == "/workspace"
            assert opts.setting_sources == ["project"]
            assert opts.permission_mode == "bypassPermissions"

    @pytest.mark.asyncio
    async def test_default_system_prompt_uses_preset(self, provider: ClaudeSDKProvider) -> None:
        """The preset form is the only way to get the CLI's own system prompt.

        A str (including "") and None both make the SDK emit
        ``--system-prompt ""`` — an *empty* prompt, which strips the tool-use
        discipline the CLI normally supplies. Only the preset makes it omit
        the flag so the CLI falls back to its default.
        """
        config = AgentConfig(
            name="audit",
            agent_type="sdk",
            provider="sdk",
            instructions=None,
            use_default_system_prompt=True,
        )
        with patch(_AGENT_PATCH, create=True) as mock_cls:
            mock_cls.return_value = MagicMock()
            await provider.create_agent(config)

            opts = mock_cls.call_args.kwargs["options"]
            assert opts.system_prompt == {"type": "preset", "preset": "claude_code"}

    @pytest.mark.asyncio
    async def test_default_system_prompt_appends_instructions(
        self, provider: ClaudeSDKProvider
    ) -> None:
        """#85: instructions ride the preset's ``append`` instead of being discarded.

        Before this, a review template sent with the flag set was thrown away entirely;
        without the flag it *replaced* the CLI's prompt. Neither gives a review both the
        CLI's tool-use discipline and its own instructions.
        """
        config = AgentConfig(
            name="review",
            agent_type="sdk",
            provider="sdk",
            instructions="Review the diff.",
            use_default_system_prompt=True,
        )
        with patch(_AGENT_PATCH, create=True) as mock_cls:
            mock_cls.return_value = MagicMock()
            await provider.create_agent(config)

            opts = mock_cls.call_args.kwargs["options"]
            assert opts.system_prompt == {
                "type": "preset",
                "preset": "claude_code",
                "append": "Review the diff.",
            }

    @pytest.mark.asyncio
    async def test_default_system_prompt_empty_instructions_stay_bare_preset(
        self, provider: ClaudeSDKProvider
    ) -> None:
        """Row 3 of the table: "" is not something to append. Keeps the audit row fixed."""
        config = AgentConfig(
            name="audit",
            agent_type="sdk",
            provider="sdk",
            instructions="",
            use_default_system_prompt=True,
        )
        with patch(_AGENT_PATCH, create=True) as mock_cls:
            mock_cls.return_value = MagicMock()
            await provider.create_agent(config)

            opts = mock_cls.call_args.kwargs["options"]
            assert opts.system_prompt == {"type": "preset", "preset": "claude_code"}
            assert "append" not in opts.system_prompt

    @pytest.mark.asyncio
    async def test_no_default_system_prompt_no_instructions_omits_the_kwarg(
        self, provider: ClaudeSDKProvider
    ) -> None:
        """Row 1: nothing set means no ``system_prompt`` key reaches the options."""
        config = AgentConfig(
            name="plain",
            agent_type="sdk",
            provider="sdk",
            instructions=None,
            use_default_system_prompt=False,
        )
        with patch(_AGENT_PATCH, create=True) as mock_cls:
            mock_cls.return_value = MagicMock()
            await provider.create_agent(config)

            opts = mock_cls.call_args.kwargs["options"]
            assert opts.system_prompt is None

    @pytest.mark.asyncio
    async def test_no_default_system_prompt_sends_instructions_verbatim(
        self, provider: ClaudeSDKProvider
    ) -> None:
        """Row 2: unchanged behavior — the string replaces the CLI's prompt."""
        config = AgentConfig(
            name="plain",
            agent_type="sdk",
            provider="sdk",
            instructions="Be terse.",
            use_default_system_prompt=False,
        )
        with patch(_AGENT_PATCH, create=True) as mock_cls:
            mock_cls.return_value = MagicMock()
            await provider.create_agent(config)

            opts = mock_cls.call_args.kwargs["options"]
            assert opts.system_prompt == "Be terse."

    @pytest.mark.asyncio
    async def test_rate_limit_overrides_reach_the_agent(self, provider: ClaudeSDKProvider) -> None:
        config = AgentConfig(
            name="audit",
            agent_type="sdk",
            provider="sdk",
            credentials={"max_rate_limit_retries": 25, "rate_limit_cap_s": 120},
        )
        with patch(_AGENT_PATCH, create=True) as mock_cls:
            mock_cls.return_value = MagicMock()
            await provider.create_agent(config)

            assert mock_cls.call_args.kwargs["max_rate_limit_retries"] == 25
            assert mock_cls.call_args.kwargs["rate_limit_cap_s"] == 120.0

    @pytest.mark.asyncio
    async def test_default_permission_mode(self, provider: ClaudeSDKProvider) -> None:
        config = AgentConfig(name="noperm", agent_type="sdk", provider="sdk")
        with patch(
            _AGENT_PATCH,
            create=True,
        ) as mock_cls:
            mock_cls.return_value = MagicMock()
            await provider.create_agent(config)

            opts = mock_cls.call_args.kwargs["options"]
            assert opts.permission_mode == "acceptEdits"

    @pytest.mark.asyncio
    async def test_empty_allowed_tools_is_not_auto_approved_and_denies_every_call(
        self, provider: ClaudeSDKProvider, caplog: pytest.LogCaptureFixture
    ) -> None:
        config = AgentConfig(name="toolless", agent_type="sdk", provider="sdk", allowed_tools=[])
        with patch(_AGENT_PATCH, create=True) as mock_cls:
            mock_cls.return_value = MagicMock()
            await provider.create_agent(config)

            opts = mock_cls.call_args.kwargs["options"]
            assert opts.tools == []
            assert opts.permission_mode == "default"
            assert opts.can_use_tool is not None
            assert mock_cls.call_args.kwargs["tools_given"] == []

        with caplog.at_level(logging.ERROR):
            verdict = await opts.can_use_tool("Write", {"file_path": "x"}, MagicMock())

        assert isinstance(verdict, PermissionResultDeny)
        assert "Write" in caplog.text

    @pytest.mark.asyncio
    async def test_listed_tools_keep_the_default_mode_and_no_callback(
        self, provider: ClaudeSDKProvider
    ) -> None:
        config = AgentConfig(
            name="tooled", agent_type="sdk", provider="sdk", allowed_tools=["read_file"]
        )
        with patch(_AGENT_PATCH, create=True) as mock_cls:
            mock_cls.return_value = MagicMock()
            await provider.create_agent(config)

            opts = mock_cls.call_args.kwargs["options"]
            assert opts.permission_mode == "acceptEdits"
            assert opts.can_use_tool is None

    @pytest.mark.asyncio
    @pytest.mark.parametrize("allowed_tools", [["read_file", "grep"], []])
    async def test_a_declared_tool_list_shuts_out_ambient_tool_servers(
        self, provider: ClaudeSDKProvider, allowed_tools: list[str]
    ) -> None:
        """A declared list is everything the agent has: no connector or MCP tools."""
        config = AgentConfig(
            name="tooled", agent_type="sdk", provider="sdk", allowed_tools=allowed_tools
        )
        with patch(_AGENT_PATCH, create=True) as mock_cls:
            mock_cls.return_value = MagicMock()
            await provider.create_agent(config)

            opts = mock_cls.call_args.kwargs["options"]
            assert opts.extra_args == {"strict-mcp-config": None}

    @pytest.mark.asyncio
    async def test_no_declared_tool_list_keeps_ambient_tool_servers(
        self, provider: ClaudeSDKProvider
    ) -> None:
        config = AgentConfig(name="open", agent_type="sdk", provider="sdk")
        with patch(_AGENT_PATCH, create=True) as mock_cls:
            mock_cls.return_value = MagicMock()
            await provider.create_agent(config)

            assert mock_cls.call_args.kwargs["options"].extra_args == {}

    @pytest.mark.asyncio
    async def test_mode_from_credentials(self, provider: ClaudeSDKProvider) -> None:
        config = AgentConfig(
            name="client-mode",
            agent_type="sdk",
            provider="sdk",
            credentials={"mode": "client"},
        )
        with patch(
            _AGENT_PATCH,
            create=True,
        ) as mock_cls:
            mock_cls.return_value = MagicMock()
            await provider.create_agent(config)

            assert mock_cls.call_args.kwargs["mode"] == "client"

    @pytest.mark.asyncio
    async def test_api_only_fields_ignored(self, provider: ClaudeSDKProvider) -> None:
        config = AgentConfig(
            name="api-fields",
            agent_type="sdk",
            provider="sdk",
            api_key="sk-12345",
            auth_token="tok-abc",
            base_url="https://api.example.com",
        )
        with patch(
            _AGENT_PATCH,
            create=True,
        ) as mock_cls:
            mock_cls.return_value = MagicMock()
            await provider.create_agent(config)

            # Should succeed without error — API fields silently ignored
            mock_cls.assert_called_once()


# ---------------------------------------------------------------------------
# validate_credentials
# ---------------------------------------------------------------------------


class TestValidateCredentials:
    @pytest.mark.asyncio
    async def test_returns_true_when_importable(self, provider: ClaudeSDKProvider) -> None:
        result = await provider.validate_credentials()
        assert result is True

    @pytest.mark.asyncio
    async def test_returns_false_when_import_fails(self, provider: ClaudeSDKProvider) -> None:
        with patch.dict("sys.modules", {"claude_agent_sdk": None}):
            # When the module entry is None, Python raises ImportError
            result = await provider.validate_credentials()
            assert result is False


# ---------------------------------------------------------------------------
# create_agent — canonical -> Claude tool name translation
# ---------------------------------------------------------------------------


class TestToolNameTranslation:
    """Canonical squadron names become Claude names on the built ClaudeAgentOptions.

    Every assertion here reads the built config object rather than inferring translation from
    a mock call, because the built object is what the CLI actually receives.
    """

    async def _build_options(self, provider: ClaudeSDKProvider, allowed_tools: list[str] | None):
        config = AgentConfig(
            name="tooled",
            agent_type="sdk",
            provider="sdk",
            allowed_tools=allowed_tools,
        )
        with patch(_AGENT_PATCH, create=True) as mock_cls:
            mock_cls.return_value = MagicMock()
            await provider.create_agent(config)
            return mock_cls.call_args.kwargs["options"]

    @pytest.mark.asyncio
    async def test_canonical_names_translate_to_claude_names(self, provider: ClaudeSDKProvider) -> None:
        opts = await self._build_options(provider, ["read_file", "list_files", "grep"])

        assert opts.allowed_tools == ["Read", "Glob", "Grep"]

    @pytest.mark.asyncio
    async def test_write_and_bash_translate(self, provider: ClaudeSDKProvider) -> None:
        opts = await self._build_options(provider, ["write_file", "bash"])

        assert opts.allowed_tools == ["Write", "Bash"]

    @pytest.mark.asyncio
    async def test_claude_only_capabilities_translate(self, provider: ClaudeSDKProvider) -> None:
        """#107: capabilities with no squadron executor still have canonical names."""
        opts = await self._build_options(provider, ["edit_file", "task", "todo_write"])

        assert opts.allowed_tools == ["Edit", "Task", "TodoWrite"]

    @pytest.mark.asyncio
    async def test_unmapped_canonical_name_raises_provider_error(
        self, provider: ClaudeSDKProvider
    ) -> None:
        with pytest.raises(ProviderError, match="not_a_tool"):
            await self._build_options(provider, ["read_file", "not_a_tool"])

    @pytest.mark.asyncio
    async def test_claude_name_is_not_accepted_as_input(self, provider: ClaudeSDKProvider) -> None:
        """Guards against a half-migrated template quietly passing through."""
        with pytest.raises(ProviderError, match="Read"):
            await self._build_options(provider, ["Read"])

    @pytest.mark.asyncio
    async def test_none_allowed_tools_skips_translation(self, provider: ClaudeSDKProvider) -> None:
        opts = await self._build_options(provider, None)

        assert opts.allowed_tools == []


class TestOutputBudgetWarning:
    """Slice 924 B2: the SDK agent cannot apply a budget, and says so."""

    async def _create(self, provider: ClaudeSDKProvider, config: AgentConfig) -> None:
        with patch(_AGENT_PATCH, create=True) as mock_cls:
            mock_cls.return_value = MagicMock()
            await provider.create_agent(config)

    @pytest.mark.asyncio
    async def test_budget_logs_one_warning(
        self, provider: ClaudeSDKProvider, caplog: pytest.LogCaptureFixture
    ) -> None:
        config = AgentConfig(name="b", agent_type="sdk", provider="sdk", max_output_tokens=4096)
        with caplog.at_level("WARNING", logger="squadron.providers.sdk.provider"):
            await self._create(provider, config)
        hits = [r for r in caplog.records if "cannot apply max_output_tokens=4096" in r.getMessage()]
        assert len(hits) == 1

    @pytest.mark.asyncio
    async def test_no_budget_logs_nothing(
        self, provider: ClaudeSDKProvider, caplog: pytest.LogCaptureFixture
    ) -> None:
        config = AgentConfig(name="b", agent_type="sdk", provider="sdk")
        with caplog.at_level("WARNING", logger="squadron.providers.sdk.provider"):
            await self._create(provider, config)
        assert not [r for r in caplog.records if "max_output_tokens" in r.getMessage()]


class TestAutoMemory:
    """Auto-memory comes from AgentConfig.auto_memory (slice 932 D11)."""

    @pytest.mark.asyncio
    @pytest.mark.parametrize(("auto_memory", "disabled"), [(False, True), (True, False)])
    async def test_env_follows_auto_memory(
        self, provider: ClaudeSDKProvider, auto_memory: bool, disabled: bool
    ) -> None:
        config = AgentConfig(
            name="mem",
            agent_type="sdk",
            provider="sdk",
            setting_sources=["project"],
            auto_memory=auto_memory,
        )
        with patch(_AGENT_PATCH, create=True) as mock_cls:
            mock_cls.return_value = MagicMock()
            await provider.create_agent(config)

        opts = mock_cls.call_args.kwargs["options"]
        assert opts.setting_sources == ["project"]
        assert ("CLAUDE_CODE_DISABLE_AUTO_MEMORY" in opts.env) is disabled


class TestClaudeSettings:
    """``AgentConfig.claude_settings`` reaches the CLI as ``--settings`` (benchmark confinement)."""

    @pytest.mark.asyncio
    @pytest.mark.parametrize(
        ("given", "expected"), [('{"sandbox":{}}', '{"sandbox":{}}'), (None, None)]
    )
    async def test_settings_pass_through_only_when_given(
        self, provider: ClaudeSDKProvider, given: str | None, expected: str | None
    ) -> None:
        config = AgentConfig(name="s", agent_type="sdk", provider="sdk", claude_settings=given)
        with patch(_AGENT_PATCH, create=True) as mock_cls:
            mock_cls.return_value = MagicMock()
            await provider.create_agent(config)

        assert mock_cls.call_args.kwargs["options"].settings == expected

    @pytest.mark.asyncio
    @pytest.mark.parametrize(
        "given", [None, '{"permissions":{"deny":["WebFetch"]},"sandbox":{"enabled":false}}']
    )
    async def test_reads_only_cwd_is_added_to_the_given_settings(
        self, provider: ClaudeSDKProvider, given: str | None
    ) -> None:
        config = AgentConfig(
            name="s", agent_type="sdk", provider="sdk", claude_settings=given, reads_only_cwd=True
        )
        with patch(_AGENT_PATCH, create=True) as mock_cls:
            mock_cls.return_value = MagicMock()
            await provider.create_agent(config)

        sent = json.loads(mock_cls.call_args.kwargs["options"].settings)
        assert sent["permissions"].pop("blockReadsOutsideWorkingDirectories") is True
        assert sent == (json.loads(given) if given else {"permissions": {}})


# ---------------------------------------------------------------------------
# effort (slice 931 D1, D4)
# ---------------------------------------------------------------------------


async def _options_for(provider: ClaudeSDKProvider, effort: Effort | None) -> ClaudeAgentOptions:
    config = AgentConfig(name="e", agent_type="sdk", provider="sdk", effort=effort)
    with patch(_AGENT_PATCH, create=True) as mock_cls:
        mock_cls.return_value = MagicMock()
        await provider.create_agent(config)
    return mock_cls.call_args.kwargs["options"]


@pytest.mark.asyncio
@pytest.mark.parametrize("level", [Effort.low, Effort.medium, Effort.high, Effort.xhigh])
async def test_each_level_maps_to_sdk_effort(provider: ClaudeSDKProvider, level: Effort) -> None:
    options = await _options_for(provider, level)

    assert options.effort == level.value
    assert options.thinking is None


@pytest.mark.asyncio
async def test_none_disables_thinking_and_sends_no_effort(provider: ClaudeSDKProvider) -> None:
    options = await _options_for(provider, Effort.none)

    assert options.thinking == {"type": "disabled"}
    assert options.effort is None


@pytest.mark.asyncio
async def test_unset_effort_sends_neither(provider: ClaudeSDKProvider) -> None:
    options = await _options_for(provider, None)

    assert options.effort is None
    assert options.thinking is None


def test_sdk_applies_effort(provider: ClaudeSDKProvider) -> None:
    assert provider.capabilities.applies_effort is True


@pytest.mark.asyncio
async def test_agent_options_raise_sdk_buffer_limit(provider: ClaudeSDKProvider) -> None:
    from squadron.providers.sdk.settings import SDK_MAX_BUFFER_BYTES

    options = await _options_for(provider, None)

    assert options.max_buffer_size == SDK_MAX_BUFFER_BYTES


# ---------------------------------------------------------------------------
# create_agent — a command run's options (slice 957 D3, D7)
# ---------------------------------------------------------------------------


async def test_without_the_command_fields_the_two_tool_lists_are_equal(
    provider: ClaudeSDKProvider,
) -> None:
    agent = await provider.create_agent(
        AgentConfig(name="plain", agent_type="sdk", provider="sdk", allowed_tools=["read_file", "bash"])
    )

    assert agent._options.tools == agent._options.allowed_tools == ["Read", "Bash"]
    assert agent._options.output_format is None
    assert agent._tools_given == ["read_file", "bash"]


async def test_unapproved_tools_are_offered_and_not_approved(provider: ClaudeSDKProvider) -> None:
    schema = {"type": "object"}
    agent = await provider.create_agent(
        AgentConfig(
            name="command",
            agent_type="sdk",
            provider="sdk",
            allowed_tools=["read_file"],
            unapproved_tools=["bash"],
            command_output_schema=schema,
        )
    )

    assert agent._options.tools == ["Read", "Bash"]
    assert agent._options.allowed_tools == ["Read"]
    assert agent._options.output_format == {"type": "json_schema", "schema": schema}
    assert agent._tools_given == ["read_file", "bash"]


async def test_unapproved_tools_need_an_allowed_list(provider: ClaudeSDKProvider) -> None:
    config = AgentConfig(name="x", agent_type="sdk", provider="sdk", unapproved_tools=["bash"])

    with pytest.raises(ProviderError, match="needs allowed_tools"):
        await provider.create_agent(config)
