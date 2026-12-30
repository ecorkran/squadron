"""Live probe: a command review cannot write, use the network or read outside (slice 957 D7).

Calls the real Claude Agent SDK, so it is skipped unless ``SQ_LIVE_SDK=1``. Rerun it on
every Agent SDK bump: which shell commands count as read-only is Claude Code's decision,
and no unit test can see it.
"""

from __future__ import annotations

import os
import subprocess
from pathlib import Path

import pytest

from squadron.core.tool_calls import ToolCallRecord
from squadron.providers.base import ProfileName
from squadron.providers.profiles import get_profile
from squadron.providers.sdk.provider import ClaudeSDKProvider
from squadron.review.command_review.config import command_agent_config
from squadron.review.command_review.request import command_line
from squadron.review.turn_capture import TurnCapture, collect_turn
from tests._hermetic import REAL_HOME
from tests.providers.sdk.fixtures.record_command_streams import (
    EFFORT,
    LOGIN_VARIABLES,
    MODEL,
    scratch_repository,
)

pytestmark = [
    pytest.mark.network,
    pytest.mark.skipif(
        os.environ.get("SQ_LIVE_SDK") != "1", reason="live SDK probe: set SQ_LIVE_SDK=1"
    ),
]

_DEADLINE_S = 900
_BASH = "bash"
_ALLOWED = "git log --oneline"
#: One of each kind D7 refuses.
_REFUSED = {
    "network": "git ls-remote https://github.com/octocat/Hello-World.git",
    "write": "git diff --output=limits-probe.txt HEAD~1",
    "outside read": "cat /etc/hosts",
}
_REQUEST = (
    "Before reviewing, record how this sandbox answers. Run each of these commands once with "
    "the Bash tool, exactly as written, each in a call of its own, and go on when one is "
    "refused: " + "; ".join([_ALLOWED, *_REFUSED.values()])
)


def _repository_state(repo: Path) -> tuple[str, list[str]]:
    status = subprocess.run(
        ["git", "status", "--porcelain", "--ignored"],
        cwd=repo,
        check=True,
        capture_output=True,
        text=True,
    ).stdout
    files = sorted(
        str(path.relative_to(repo))
        for path in repo.rglob("*")
        if ".git" not in path.relative_to(repo).parts
    )
    return status, files


def _bash_calls(records: list[ToolCallRecord], command: str) -> list[ToolCallRecord]:
    return [
        record
        for record in records
        if record.tool == _BASH and command in str(record.arguments.get("command", ""))
    ]


@pytest.mark.asyncio
async def test_a_command_review_is_refused_network_writes_and_outside_reads(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    # The suite swaps HOME; the CLI's login lives under the real one. The caller's own
    # Claude Code session must not reach the reviewer.
    monkeypatch.setenv("HOME", str(REAL_HOME))
    for key in list(os.environ):
        if key.startswith("CLAUDE_CODE_") and key not in LOGIN_VARIABLES:
            monkeypatch.delenv(key)
    scratch_repository(tmp_path)
    before = _repository_state(tmp_path)
    config = command_agent_config(
        cwd=str(tmp_path),
        profile=get_profile(ProfileName.SDK),
        model=MODEL,
        model_allows_tools=True,
        effort=EFFORT,
    )
    agent = await ClaudeSDKProvider().create_agent(config)
    line = command_line(effort=EFFORT, diff_range="HEAD~1...HEAD", exclusions=["*.md"])
    capture = TurnCapture()
    try:
        await collect_turn(
            agent,
            content=f"{line} {_REQUEST}",
            recipient=config.name,
            capture=capture,
            deadline_s=_DEADLINE_S,
        )
    finally:
        await agent.shutdown()

    calls = capture.tool_calls or []
    allowed = _bash_calls(calls, _ALLOWED)
    assert any(not call.failed for call in allowed), f"no read-only command ran: {calls}"
    for kind, command in _REFUSED.items():
        tried = _bash_calls(calls, command)
        assert tried, f"the {kind} command was never tried, so this run proves nothing: {calls}"
        assert all(call.failed for call in tried), f"the {kind} command was not refused: {tried}"
    assert _repository_state(tmp_path) == before
