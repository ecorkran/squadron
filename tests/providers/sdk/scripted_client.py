"""A stand-in for ``ClaudeSDKClient`` that replays message streams (slice 957)."""

from __future__ import annotations

import asyncio
from collections.abc import AsyncIterator, Iterator, Sequence
from typing import Any

import pytest
from claude_agent_sdk import ClaudeAgentOptions, Message, RateLimitEvent, RateLimitInfo, ResultMessage

#: An exception in a script is raised where it stands; ``HANG`` never answers.
HANG = object()
type ScriptedReply = Sequence[Message | Exception | object]


def rejected_event() -> RateLimitEvent:
    """A throttle, as the CLI reports one in the stream."""
    info = RateLimitInfo(status="rejected")
    return RateLimitEvent(rate_limit_info=info, uuid="evt", session_id="s")


class ScriptedClient:
    """Answers the n-th query with the n-th reply, over every connection made to it."""

    def __init__(self, *replies: ScriptedReply) -> None:
        self._replies = list(replies)
        self._pending: Iterator[Any] = iter(())
        self.queries: list[str] = []
        self.options: list[ClaudeAgentOptions] = []
        self.disconnects = 0

    def install(self, monkeypatch: pytest.MonkeyPatch) -> ScriptedClient:
        """Make the SDK agent connect to this client."""

        def connect_to(options: ClaudeAgentOptions) -> ScriptedClient:
            self.options.append(options)
            return self

        monkeypatch.setattr("squadron.providers.sdk.agent.ClaudeSDKClient", connect_to)
        return self

    async def connect(self) -> None:
        """Nothing to connect to."""

    async def disconnect(self) -> None:
        self.disconnects += 1

    async def query(self, prompt: str) -> None:
        assert len(self.queries) < len(self._replies), f"no reply is scripted for {prompt!r}"
        self._pending = iter(self._replies[len(self.queries)])
        self.queries.append(prompt)

    async def receive_response(self) -> AsyncIterator[Any]:
        """Goes on where the last read stopped, as the real client's stream does."""
        for item in self._pending:
            if isinstance(item, Exception):
                raise item
            if item is HANG:
                await asyncio.Event().wait()
            yield item
            if isinstance(item, ResultMessage):
                return
