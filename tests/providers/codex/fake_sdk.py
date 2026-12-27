"""A fake ``openai_codex`` SDK for tests, installed at the import boundary.

Tests that exercise SDK calls patch this fake into ``sys.modules`` so no real
Codex runtime is spawned.
"""

from __future__ import annotations

import types
from collections.abc import AsyncIterator, Iterator
from contextlib import contextmanager
from dataclasses import dataclass, field
from enum import StrEnum
from unittest.mock import AsyncMock, MagicMock, patch


class Sandbox(StrEnum):
    read_only = "read-only"
    workspace_write = "workspace-write"
    full_access = "full-access"


class ApprovalMode(StrEnum):
    deny_all = "deny_all"
    auto_review = "auto_review"


class ReasoningEffort(StrEnum):
    none = "none"
    minimal = "minimal"
    low = "low"
    medium = "medium"
    high = "high"
    xhigh = "xhigh"
    max = "max"


class TurnStatus(StrEnum):
    completed = "completed"
    interrupted = "interrupted"
    failed = "failed"


class CodexError(Exception):
    pass


class TransportClosedError(CodexError):
    pass


class JsonRpcError(CodexError):
    pass


class CodexRpcError(JsonRpcError):
    pass


class ServerBusyError(CodexRpcError):
    pass


class RetryLimitExceededError(ServerBusyError):
    pass


@dataclass
class CodexConfig:
    codex_bin: str | None = None
    env: dict[str, str] | None = None


@dataclass
class Usage:
    input_tokens: int = 0
    cached_input_tokens: int = 0
    output_tokens: int = 0
    reasoning_output_tokens: int = 0


@dataclass
class ThreadTokenUsage:
    last: Usage = field(default_factory=Usage)


@dataclass
class TurnResult:
    final_response: str | None = "Codex response"
    status: TurnStatus = TurnStatus.completed
    usage: ThreadTokenUsage | None = None


@dataclass
class TurnErrorInfo:
    """``CodexErrorInfo``: a root model whose root is an enum value."""

    root: StrEnum


@dataclass
class TurnError:
    message: str
    codex_error_info: TurnErrorInfo | None = None


@dataclass
class Turn:
    id: str
    error: TurnError | None = None


@dataclass
class TurnCompletedNotification:
    turn: Turn


@dataclass
class Notification:
    payload: object


@dataclass
class FakeSdk:
    """Handles on the fake SDK objects a test configures or asserts on.

    ``events`` is what the turn's stream yields. ``turn.run`` still decides the result:
    the fake collector drains the stream and then awaits it, so a test sets a return
    value or a side effect on ``turn.run`` as it would for the real ``run()``.
    """

    module: types.ModuleType
    async_codex: MagicMock
    client: AsyncMock
    thread: AsyncMock
    turn: AsyncMock
    events: list[Notification] = field(default_factory=lambda: [])


TURN_ID = "turn-1"


def _build_fake_sdk() -> FakeSdk:
    turn = AsyncMock()
    turn.id = TURN_ID
    turn.run = AsyncMock(return_value=TurnResult())
    thread = AsyncMock()
    thread.run = turn.run
    thread.turn = AsyncMock(return_value=turn)
    client = AsyncMock()
    client.thread_start = AsyncMock(return_value=thread)
    client.__aenter__ = AsyncMock(return_value=client)
    async_codex = MagicMock(return_value=client)

    module = types.ModuleType("openai_codex")
    sdk_types = types.ModuleType("openai_codex.types")
    for name, value in {
        "AsyncCodex": async_codex,
        "CodexConfig": CodexConfig,
        "Sandbox": Sandbox,
        "ApprovalMode": ApprovalMode,
        "CodexError": CodexError,
        "TransportClosedError": TransportClosedError,
        "CodexRpcError": CodexRpcError,
        "ServerBusyError": ServerBusyError,
        "RetryLimitExceededError": RetryLimitExceededError,
    }.items():
        setattr(module, name, value)
    sdk_types.ReasoningEffort = ReasoningEffort  # type: ignore[attr-defined]
    sdk_types.TurnStatus = TurnStatus  # type: ignore[attr-defined]
    sdk_types.TurnCompletedNotification = TurnCompletedNotification  # type: ignore[attr-defined]
    module.types = sdk_types  # type: ignore[attr-defined]
    sdk = FakeSdk(module=module, async_codex=async_codex, client=client, thread=thread, turn=turn)

    async def stream() -> AsyncIterator[Notification]:
        for event in sdk.events:
            yield event

    async def collect(events: AsyncIterator[Notification], *, turn_id: str) -> TurnResult:
        async for _ in events:
            pass
        return await turn.run()

    turn.stream = stream
    run_module = types.ModuleType("openai_codex._run")
    run_module._collect_async_turn_result = collect  # type: ignore[attr-defined]
    module._run = run_module  # type: ignore[attr-defined]
    # What the runtime answers to "config/read": a test sets its MCP servers here.
    client._client.request.return_value.config = MagicMock()
    client._client.request.return_value.config.model_dump.return_value = {}
    generated = types.ModuleType("openai_codex.generated.v2_all")
    generated.ConfigReadResponse = MagicMock()  # type: ignore[attr-defined]
    module.generated = generated  # type: ignore[attr-defined]
    return sdk


@contextmanager
def installed_fake_sdk() -> Iterator[FakeSdk]:
    """Install a fresh fake SDK in place of ``openai_codex``."""
    sdk = _build_fake_sdk()
    with patch.dict(
        "sys.modules",
        {
            "openai_codex": sdk.module,
            "openai_codex.types": sdk.module.types,
            "openai_codex._run": sdk.module._run,
            "openai_codex.generated": types.ModuleType("openai_codex.generated"),
            "openai_codex.generated.v2_all": sdk.module.generated,
        },
    ):
        yield sdk
