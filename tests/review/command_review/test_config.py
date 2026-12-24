"""A command review's agent config, through the SDK provider (slice 957 D7)."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pytest

from squadron.core.models import AgentConfig, Effort
from squadron.providers.profiles import get_profile
from squadron.providers.sdk.provider import ClaudeSDKProvider
from squadron.providers.sdk.settings import AUTO_MEMORY_DISABLE_ENV
from squadron.review.command_review.answer import answer_schema
from squadron.review.command_review.config import command_agent_config


def _config(cwd: Path, **overrides: Any) -> AgentConfig:
    options: dict[str, Any] = {
        "cwd": str(cwd),
        "profile": get_profile("sdk"),
        "model": "claude-sonnet-5-6",
        "model_allows_tools": True,
        "effort": Effort.high,
    }
    return command_agent_config(**(options | overrides))


async def test_the_limits_reach_the_sdk_options(tmp_path: Path) -> None:
    agent = await ClaudeSDKProvider().create_agent(_config(tmp_path))
    options = agent._options

    assert options.tools == ["Read", "Grep", "Glob", "Bash"]
    assert options.allowed_tools == ["Read", "Grep", "Glob"]
    assert options.permission_mode == "dontAsk"
    assert json.loads(str(options.settings)) == {
        "permissions": {"blockReadsOutsideWorkingDirectories": True}
    }
    assert options.output_format == {"type": "json_schema", "schema": answer_schema()}
    assert options.setting_sources == []
    assert options.env[AUTO_MEMORY_DISABLE_ENV] == "1"
    assert options.extra_args == {"strict-mcp-config": None}
    assert options.system_prompt == {"type": "preset", "preset": "claude_code"}
    assert options.cwd == str(tmp_path)
    assert options.can_use_tool is None
    assert agent._mode == "client"
    assert agent._tools_given == ["read_file", "grep", "list_files", "bash"]


async def test_the_effort_reaches_the_sdk_options(tmp_path: Path) -> None:
    agent = await ClaudeSDKProvider().create_agent(_config(tmp_path, effort=Effort.medium))

    assert agent._options.effort == "medium"


def test_a_model_without_tools_is_refused(tmp_path: Path) -> None:
    with pytest.raises(ValueError, match="reads the diff with tools"):
        _config(tmp_path, model_allows_tools=False)
