"""Pin the ``openai_codex`` surface squadron uses against the real SDK types.

D1's pin is loose (``>=0.159.3,<1``), so this is the drift alarm.
"""

from __future__ import annotations

import inspect

from squadron.core.models import Effort


def test_client_and_config_names() -> None:
    from openai_codex import AsyncCodex, CodexConfig

    assert CodexConfig(codex_bin="/usr/local/bin/codex").codex_bin == "/usr/local/bin/codex"
    assert CodexConfig().codex_bin is None
    for method in ("thread_start", "login_chatgpt", "login_chatgpt_device_code", "account", "logout"):
        assert callable(getattr(AsyncCodex, method)), method


def test_thread_start_keywords() -> None:
    from openai_codex import AsyncCodex

    params = inspect.signature(AsyncCodex.thread_start).parameters
    for name in (
        "model",
        "sandbox",
        "cwd",
        "approval_mode",
        "base_instructions",
        "ephemeral",
        "config",
    ):
        assert params[name].kind is inspect.Parameter.KEYWORD_ONLY, name


def test_the_config_the_runtime_resolved_can_be_read() -> None:
    """``reviewer_limits`` asks for the MCP servers through the private client."""
    from openai_codex.async_client import AsyncCodexClient
    from openai_codex.generated.v2_all import Config, ConfigReadResponse

    assert "response_model" in inspect.signature(AsyncCodexClient.request).parameters
    config = Config.model_validate({"mcp_servers": {"files": {"command": "x"}}})
    assert config.model_dump()["mcp_servers"] == {"files": {"command": "x"}}
    assert "config" in ConfigReadResponse.model_fields


def test_turn_api() -> None:
    from openai_codex import AsyncThread, AsyncTurnHandle

    assert "effort" in inspect.signature(AsyncThread.turn).parameters
    assert callable(AsyncTurnHandle.run)
    assert callable(AsyncTurnHandle.interrupt)
    assert callable(AsyncTurnHandle.stream)


def test_turn_result_collector() -> None:
    """``turn_result.collect_turn`` calls the SDK's own collector, which is not public (#370)."""
    from openai_codex._run import (
        _collect_async_turn_result,  # pyright: ignore[reportPrivateUsage]
    )

    params = inspect.signature(_collect_async_turn_result).parameters
    assert list(params) == ["stream", "turn_id"]
    assert params["turn_id"].kind is inspect.Parameter.KEYWORD_ONLY


def test_enums() -> None:
    from openai_codex import ApprovalMode, Sandbox
    from openai_codex.types import ReasoningEffort, TurnStatus

    assert Sandbox.read_only.value == "read-only"
    assert ApprovalMode.deny_all
    assert TurnStatus.completed
    assert TurnStatus.interrupted
    for effort in Effort:
        assert ReasoningEffort(effort.value).value == effort.value


def test_error_types() -> None:
    from openai_codex import (
        CodexError,
        CodexRpcError,
        RetryLimitExceededError,
        ServerBusyError,
        TransportClosedError,
    )

    assert issubclass(TransportClosedError, CodexError)
    assert issubclass(CodexRpcError, CodexError)
    assert issubclass(ServerBusyError, CodexRpcError)
    assert issubclass(RetryLimitExceededError, ServerBusyError)


def test_turn_usage_fields() -> None:
    from openai_codex.types import ThreadTokenUsage

    last_fields = ThreadTokenUsage.model_fields["last"].annotation.model_fields  # type: ignore[union-attr]
    for name in ("input_tokens", "cached_input_tokens", "output_tokens", "reasoning_output_tokens"):
        assert name in last_fields, name
