"""The recorded ``/code-review`` message streams, as SDK messages (slice 957 Task 4)."""

from __future__ import annotations

import json
from enum import StrEnum
from pathlib import Path
from typing import Any

from claude_agent_sdk import Message
from claude_agent_sdk._internal.message_parser import parse_message

_FIXTURES = Path(__file__).parent / "fixtures"


class CommandStream(StrEnum):
    """The recorded streams; ``fixtures/README.md`` says how each came about."""

    GOOD = "good"
    DIFF_NOT_READ = "diff_not_read"
    NO_ANSWER = "no_answer"
    TOP_LEVEL = "top_level"
    LOGIN_FAILURE = "login_failure"


def raw_stream(stream: CommandStream) -> list[dict[str, Any]]:
    """The stream's messages as the CLI wrote them, for a test that edits one."""
    path = _FIXTURES / f"command_{stream.value}.jsonl"
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]


def parse_stream(messages: list[dict[str, Any]]) -> list[Message]:
    """*messages* through the SDK's own parser, which skips types it does not know."""
    parsed = (parse_message(message) for message in messages)
    return [message for message in parsed if message is not None]


def command_stream(stream: CommandStream) -> list[Message]:
    """One recorded stream, parsed."""
    return parse_stream(raw_stream(stream))


def recorded_version() -> str:
    """The Claude Code version the streams were recorded with."""
    version = json.loads((_FIXTURES / "command_stream_version.json").read_text(encoding="utf-8"))
    return version["claude_code_version"]
