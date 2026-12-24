"""Record what Claude Code's ``/code-review`` sends through the Agent SDK (slice 957 Task 4).

Run from the repository root; it makes live calls on the Claude login::

    uv run python -m tests.providers.sdk.fixtures.record_command_streams RAW_DIR [NAME ...]

Each stream is one command run in a scratch repository, with the options a command review
uses. The raw messages go to ``RAW_DIR`` (keep it outside the repository) and a sanitized
copy to ``command_<name>.jsonl`` beside this file. This is a script; pytest never collects it.
"""

from __future__ import annotations

import asyncio
import json
import os
import re
import subprocess
import sys
import tempfile
from collections.abc import AsyncIterator
from pathlib import Path
from typing import Any

from claude_agent_sdk import ClaudeAgentOptions, ClaudeSDKClient, Transport
from claude_agent_sdk._internal.transport.subprocess_cli import SubprocessCLITransport

from squadron.core.models import Effort
from squadron.providers.base import ProfileName
from squadron.providers.profiles import get_profile
from squadron.providers.sdk.provider import ClaudeSDKProvider
from squadron.review.command_review.config import command_agent_config
from squadron.review.command_review.request import CODE_REVIEW_COMMAND, command_line

FIXTURES = Path(__file__).parent
VERSION_FILE = FIXTURES / "command_stream_version.json"
MODEL = "claude-sonnet-5-6"
EFFORT = Effort.high
SCRATCH_PATH = "/scratch/repo"
_LOGIN_VARIABLES = ("ANTHROPIC_API_KEY", "CLAUDE_CODE_OAUTH_TOKEN")

GOOD, UNREAD, TOP_LEVEL, LOGIN = "good", "diff_not_read", "top_level", "login_failure"
STREAMS = (GOOD, UNREAD, TOP_LEVEL, LOGIN)
#: Edited from the good stream: no live run could be made to end without an answer.
NO_ANSWER = "no_answer"
_ANSWER_TOOL = "StructuredOutput"

_BEFORE = '''"""Order totals."""


def average(values: list[float]) -> float:
    if not values:
        return 0.0
    return sum(values) / len(values)
'''
_AFTER = '''"""Order totals."""


def average(values: list[float]) -> float:
    return sum(values) / len(values)


def last_page(count: int, size: int) -> int:
    return count // size + 1
'''


class RecordingTransport(Transport):
    """The SDK's own subprocess transport, keeping every message it reads."""

    def __init__(self, options: ClaudeAgentOptions) -> None:
        self._inner = SubprocessCLITransport(prompt=_no_prompt(), options=options)
        self.messages: list[dict[str, Any]] = []

    async def connect(self) -> None:
        await self._inner.connect()

    async def write(self, data: str) -> None:
        await self._inner.write(data)

    async def read_messages(self) -> AsyncIterator[dict[str, Any]]:  # pyright: ignore[reportIncompatibleMethodOverride]
        async for message in self._inner.read_messages():
            self.messages.append(message)
            yield message

    async def close(self) -> None:
        await self._inner.close()

    def is_ready(self) -> bool:
        return self._inner.is_ready()

    async def end_input(self) -> None:
        await self._inner.end_input()


async def _no_prompt() -> AsyncIterator[dict[str, Any]]:
    return
    yield {}


def _git(repo: Path, *args: str) -> None:
    identity = ("-c", "user.name=Scratch", "-c", "user.email=scratch@example.com")
    subprocess.run(["git", *identity, *args], cwd=repo, check=True, capture_output=True)


def scratch_repository(repo: Path) -> None:
    """Two commits; the second removes a guard and adds an off-by-one."""
    _git(repo, "init", "-q", "-b", "main")
    for text, subject in ((_BEFORE, "add totals"), (_AFTER, "add paging")):
        (repo / "totals.py").write_text(text)
        _git(repo, "add", "totals.py")
        _git(repo, "commit", "-q", "-m", subject)


async def record(name: str, repo: Path) -> list[dict[str, Any]]:
    """Every raw message of one run of the command in *repo*."""
    config = command_agent_config(
        cwd=str(repo),
        profile=get_profile(ProfileName.SDK),
        model=MODEL,
        model_allows_tools=True,
        effort=EFFORT,
    )
    agent = await ClaudeSDKProvider().create_agent(config)
    options = agent._options  # pyright: ignore[reportPrivateUsage]
    diff_range = "no-such-base...HEAD" if name == UNREAD else "HEAD~1...HEAD"
    line = command_line(effort=EFFORT, diff_range=diff_range, exclusions=["*.md"])
    if name == TOP_LEVEL:
        line = line.replace(f"/{CODE_REVIEW_COMMAND}", "/no-such-review", 1)
    transport = RecordingTransport(options)
    async with ClaudeSDKClient(options, transport=transport) as client:
        await client.query(line)
        async for _ in client.receive_response():
            pass
    return transport.messages


#: What is kept of the messages whose other fields name the machine, account or time.
_REPLY_KEYS = ("type", "message", "parent_tool_use_id", "session_id", "uuid")
_KEPT_KEYS = {
    "init": ("type", "subtype", "session_id", "model", "claude_code_version"),
    "user": _REPLY_KEYS,
    "assistant": _REPLY_KEYS,
    "result": (
        "type",
        "subtype",
        "duration_ms",
        "duration_api_ms",
        "is_error",
        "num_turns",
        "stop_reason",
        "session_id",
        "total_cost_usd",
        "usage",
        "modelUsage",
        "result",
        "structured_output",
        "uuid",
    ),
}
_DROPPED_KEYS = frozenset({"written_at", "run_id"})
#: Claude Code's text, which squadron keeps no copy of.
_COMMAND_PROMPT = "(the command's own prompt)"
_ID_KEYS = frozenset(
    {
        "id",
        "uuid",
        "session_id",
        "parent_tool_use_id",
        "tool_use_id",
        "task_id",
        "request_id",
        "agentId",
    }
)


def _ids(value: Any) -> list[str]:
    """Every id in *value*, in order, once each."""
    found: dict[str, None] = {}

    def walk(node: Any) -> None:
        if isinstance(node, dict):
            for key, child in node.items():
                if key in _ID_KEYS and isinstance(child, str):
                    found[child] = None
                walk(child)
        elif isinstance(node, list):
            for child in node:
                walk(child)

    walk(value)
    return list(found)


def _reduced(message: dict[str, Any]) -> dict[str, Any]:
    """*message* with only the fields the fixtures need."""
    kind = message["type"]
    if kind == "system" and message.get("subtype") == "init":
        kind = "init"
    kept_keys = _KEPT_KEYS.get(kind)
    kept = {
        key: value
        for key, value in message.items()
        if (key in kept_keys if kept_keys else key not in _DROPPED_KEYS)
    }
    if "prompt" in kept:
        kept["prompt"] = _COMMAND_PROMPT
    if "output_file" in kept:
        kept["output_file"] = "/scratch/task.output"
    if kind == "rate_limit_event":
        kept["rate_limit_info"] = {"status": message["rate_limit_info"]["status"], "resetsAt": 0}
    if kind == "user":
        blocks = message["message"]["content"]
        if isinstance(blocks, list) and any(block["type"] == "text" for block in blocks):
            prompt = [{"type": "text", "text": _COMMAND_PROMPT}]
            kept["message"] = {**message["message"], "content": prompt}
    return kept


def sanitize(messages: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """*messages* without control traffic, and with placeholders for what names a machine,
    an account or a run. Each distinct id keeps a distinct placeholder."""
    repo = next(message["cwd"] for message in messages if message.get("subtype") == "init")
    kept = [_reduced(m) for m in messages if not str(m["type"]).startswith("control_")]
    text = "\n".join(json.dumps(message, ensure_ascii=False) for message in kept)
    for number, identifier in enumerate(_ids(kept), start=1):
        text = text.replace(identifier, f"id-{number:03d}")
    # The resolved form first: on macOS /var/... is /private/var/... to the CLI.
    for path in (repo, repo.removeprefix("/private")):
        text = text.replace(path, SCRATCH_PATH)
    text = text.replace(str(Path.home()), "/home/user")
    text = re.sub(r'"signature": "[^"]*"', '"signature": ""', text)
    return [json.loads(line) for line in text.split("\n")]


def without_answer(messages: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """The stream with the answering tool call and its result taken out."""
    calls: set[str] = set()
    kept: list[dict[str, Any]] = []
    for message in messages:
        content = message.get("message", {}).get("content", [])
        answers = {block["id"] for block in content if block.get("name") == _ANSWER_TOOL}
        calls |= answers
        if answers or any(block.get("tool_use_id") in calls for block in content):
            continue
        kept.append(message)
    return kept


def _set_environment(name: str, empty_config: Path) -> None:
    """The caller's own Claude Code session must not reach the recorded one."""
    for key in list(os.environ):
        if key.startswith(("CLAUDE_CODE_", "CLAUDECODE")) and key not in _LOGIN_VARIABLES:
            del os.environ[key]
    if name == LOGIN:
        for key in _LOGIN_VARIABLES:
            os.environ.pop(key, None)
        os.environ["CLAUDE_CONFIG_DIR"] = str(empty_config)


def _write(path: Path, messages: list[dict[str, Any]]) -> None:
    lines = [json.dumps(message, ensure_ascii=False) + "\n" for message in messages]
    path.write_text("".join(lines), encoding="utf-8")


def main(raw_dir: Path, names: list[str]) -> None:
    raw_dir.mkdir(parents=True, exist_ok=True)
    # The login failure is last: it changes the environment for what follows it.
    for name in sorted(names, key=STREAMS.index):
        with tempfile.TemporaryDirectory() as repo, tempfile.TemporaryDirectory() as config:
            _set_environment(name, Path(config))
            scratch_repository(Path(repo))
            messages = asyncio.run(record(name, Path(repo)))
            _write(raw_dir / f"{name}.jsonl", messages)
            clean = sanitize(messages)
            _write(FIXTURES / f"command_{name}.jsonl", clean)
        if name == GOOD:
            _write(FIXTURES / f"command_{NO_ANSWER}.jsonl", without_answer(clean))
            version = next(m["claude_code_version"] for m in clean if "claude_code_version" in m)
            VERSION_FILE.write_text(json.dumps({"claude_code_version": version}) + "\n")
        print(f"{name}: {len(clean)} messages")


if __name__ == "__main__":
    main(Path(sys.argv[1]), sys.argv[2:] or list(STREAMS))
