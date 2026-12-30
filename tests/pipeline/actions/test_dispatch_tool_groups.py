"""Tool groups in a dispatch step's ``allowed_tools`` at run time (slice 268 D1)."""

from __future__ import annotations

from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from squadron.core.models import AgentConfig
from squadron.pipeline.actions import ActionType
from squadron.pipeline.actions.dispatch import DispatchAction
from squadron.pipeline.actions.review_outputs import ReviewOutputKey
from squadron.pipeline.actions.tool_support import resolve_allowed_tools
from squadron.pipeline.loop_resolve import resolve_step
from squadron.pipeline.models import ActionContext, ActionResult
from squadron.pipeline.resolver import ResolvedModel
from squadron.providers.profiles import ProviderProfile
from squadron.providers.sdk.provider import ClaudeSDKProvider
from tests.pipeline.actions.dispatch_helpers import DISPATCH_MODULE as _P
from tests.pipeline.actions.dispatch_helpers import (
    make_agent_mock,
    make_context,
    make_registry,
    openrouter_profile,
    sdk_profile,
)


def _context(profile: str | None, **overrides: object) -> ActionContext:
    resolver = MagicMock()
    resolver.resolve.return_value = ("some-model", profile)
    resolver.resolve_full.return_value = ResolvedModel("some-model", profile)
    return make_context(resolver=resolver, **overrides)


async def _spawned_config(context: ActionContext, profile: ProviderProfile) -> AgentConfig:
    """Run a one-shot dispatch and return the config its agent was spawned with."""
    registry = make_registry(make_agent_mock("ok"))
    with (
        patch(f"{_P}.get_registry", return_value=registry),
        patch(f"{_P}.get_profile", return_value=profile),
        patch(f"{_P}.ensure_provider_loaded"),
    ):
        await DispatchAction().execute(context)
    return registry.spawn.call_args[0][0]


def test_resolve_allowed_tools_returns_concrete_names() -> None:
    context = make_context(params={"allowed_tools": ["read", "write"]})

    assert resolve_allowed_tools(context, ActionType.DISPATCH) == [
        "read_file",
        "list_files",
        "grep",
        "write_file",
    ]


@pytest.mark.asyncio
async def test_loop_resolve_dispatch_gets_concrete_names() -> None:
    review = ActionResult(
        success=True,
        action_type=ActionType.REVIEW,
        outputs={ReviewOutputKey.REVIEW_FILE: "reviews/r.md"},
        verdict="CONCERNS",
        findings=[{"severity": "concern", "summary": "Fix it"}],
    )
    step = resolve_step({"allowed_tools": ["read", "write"]}, review)
    context = _context("openrouter", params=step.config, prior_outputs={"review-0": review})

    config = await _spawned_config(context, openrouter_profile())

    assert config.allowed_tools == ["read_file", "list_files", "grep", "write_file"]


@pytest.mark.asyncio
async def test_group_on_a_session_step_fails_as_any_declared_tools_do() -> None:
    context = _context(None, params={"prompt": "x", "allowed_tools": ["read"]})
    session = AsyncMock()
    context.sdk_session = session

    result = await DispatchAction().execute(context)

    assert result.success is False
    assert "declares 'allowed_tools'" in (result.error or "")
    session.dispatch.assert_not_called()


@pytest.mark.asyncio
async def test_group_on_a_one_shot_sdk_step_is_translated_to_claude_names() -> None:
    context = _context(None, params={"prompt": "x", "allowed_tools": ["read", "shell"]})

    config = await _spawned_config(context, sdk_profile())
    with patch("squadron.providers.sdk.provider.ClaudeAgentOptions") as options:
        await ClaudeSDKProvider().create_agent(config)

    assert options.call_args.kwargs["tools"] == ["Read", "Glob", "Grep", "Bash"]
