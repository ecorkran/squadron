"""The recorded streams come from the Claude Code the installed SDK runs (slice 957 D8)."""

from __future__ import annotations

import pytest
from claude_agent_sdk import AssistantMessage, ResultMessage, ToolUseBlock
from claude_agent_sdk._cli_version import __cli_version__

from squadron.review.command_review.answer import CommandAnswer
from tests.providers.sdk.command_streams import CommandStream, command_stream, recorded_version


@pytest.mark.locked_versions
def test_the_streams_come_from_the_installed_version() -> None:
    assert __cli_version__ == recorded_version(), (
        "claude-agent-sdk now runs another Claude Code than the one the /code-review streams "
        "were recorded with. Record them again (tests/providers/sdk/fixtures/README.md) and "
        "repeat the live checks: steps 1 to 5 of slice 957's Verification Walkthrough."
    )


def _answers(stream: CommandStream) -> list[tuple[bool, CommandAnswer]]:
    """Every structured answer in the stream, with whether a subagent gave it."""
    return [
        (message.parent_tool_use_id is not None, CommandAnswer.model_validate(block.input))
        for message in command_stream(stream)
        if isinstance(message, AssistantMessage)
        for block in message.content
        if isinstance(block, ToolUseBlock) and block.name == "StructuredOutput"
    ]


def test_the_streams_are_what_their_names_say() -> None:
    [(from_subagent, good)] = _answers(CommandStream.GOOD)
    assert from_subagent and good.diff_read and good.findings
    [(from_subagent, unread)] = _answers(CommandStream.DIFF_NOT_READ)
    assert from_subagent and not unread.diff_read
    [(from_subagent, _)] = _answers(CommandStream.TOP_LEVEL)
    assert not from_subagent
    assert _answers(CommandStream.NO_ANSWER) == []
    assert _answers(CommandStream.LOGIN_FAILURE) == []


@pytest.mark.parametrize("stream", CommandStream)
def test_each_stream_ends_with_its_result(stream: CommandStream) -> None:
    last = command_stream(stream)[-1]
    assert isinstance(last, ResultMessage)
    if stream is CommandStream.LOGIN_FAILURE:
        assert last.result == "Not logged in · Please run /login"
