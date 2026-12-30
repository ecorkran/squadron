"""Tests for the generic MCP stdio transport helper.

These are real subprocess round-trips against ``fake_mcp_server.py`` — no mocks — so the
transport, the timeout guard, and the SDK's process-group teardown are all exercised for
real. Every failure-mode row from the slice design asserts its observable WARNING.
"""

from __future__ import annotations

import logging
import os
import time
from pathlib import Path

import pytest
from mcp import ClientSession, MCPError, StdioServerParameters
from mcp.types import METHOD_NOT_FOUND, CallToolResult

from squadron.tools.mcp_bridge import call_mcp_tool
from tests.tools.conftest import fake_server_params

# Generous enough that a cold interpreter start never trips it, short enough to keep the
# suite quick.
ROUND_TRIP_TIMEOUT_S = 30


@pytest.mark.asyncio
async def test_echo_round_trip() -> None:
    result = await call_mcp_tool(
        fake_server_params(), "echo", {"text": "round trip"}, ROUND_TRIP_TIMEOUT_S
    )

    assert result.is_error is False
    assert result.content == "round trip"


@pytest.mark.asyncio
async def test_server_is_error_maps_to_error_result(caplog: pytest.LogCaptureFixture) -> None:
    with caplog.at_level(logging.WARNING, logger="squadron.tools.mcp_bridge"):
        result = await call_mcp_tool(fake_server_params(), "fail", {}, ROUND_TRIP_TIMEOUT_S)

    assert result.is_error is True
    assert "refused" in result.content
    assert any("reported an error" in record.getMessage() for record in caplog.records)


@pytest.mark.asyncio
async def test_empty_result_is_explicit_error(caplog: pytest.LogCaptureFixture) -> None:
    """Zero content blocks must never look like an empty success (slice-909 lesson)."""
    with caplog.at_level(logging.WARNING, logger="squadron.tools.mcp_bridge"):
        result = await call_mcp_tool(fake_server_params(), "empty", {}, ROUND_TRIP_TIMEOUT_S)

    assert result.is_error is True
    assert "no content blocks" in result.content
    assert any("no content blocks" in record.getMessage() for record in caplog.records)


@pytest.mark.asyncio
async def test_nontext_block_noted_by_type() -> None:
    """Non-text blocks are named, not dropped, so the model is told the whole truth."""
    result = await call_mcp_tool(fake_server_params(), "nontext", {}, ROUND_TRIP_TIMEOUT_S)

    assert result.is_error is False
    assert "see attachment" in result.content
    assert "image" in result.content


@pytest.mark.asyncio
async def test_unknown_tool_name(caplog: pytest.LogCaptureFixture) -> None:
    """The protocol-error row: a bad tool name returns an error result, never an exception.

    The server answers with an error of the protocol, so this is the real ``MCPError`` path. The
    signal the failure-mode table requires is a WARNING naming the tool.
    """
    with caplog.at_level(logging.WARNING, logger="squadron.tools.mcp_bridge"):
        result = await call_mcp_tool(fake_server_params(), "no_such_tool", {}, ROUND_TRIP_TIMEOUT_S)

    assert result.is_error is True
    assert "protocol error" in result.content.lower()
    assert any("no_such_tool" in record.getMessage() for record in caplog.records)


def _process_alive(pid: int) -> bool:
    """Return True if *pid* still names a live process."""
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return False
    except PermissionError:
        # The process exists but belongs to another user — impossible for a child we spawned,
        # so treat it as alive rather than hiding a real leak.
        return True
    return True


@pytest.mark.asyncio
async def test_timeout_cancels_and_reaps_server(
    tmp_path: Path, caplog: pytest.LogCaptureFixture
) -> None:
    """A hung call times out, and the SDK's process-group teardown reaps the server."""
    pid_file = tmp_path / "server.pid"
    timeout_s = 2

    started = time.monotonic()
    with caplog.at_level(logging.WARNING, logger="squadron.tools.mcp_bridge"):
        result = await call_mcp_tool(
            fake_server_params(pid_file=pid_file),
            "sleep",
            {"seconds": 30},
            timeout_s,
        )
    elapsed = time.monotonic() - started

    assert result.is_error is True
    assert "timed out" in result.content
    assert any("timed out" in record.getMessage() for record in caplog.records)

    # The call returns near the deadline; teardown adds the SDK's SIGTERM-then-SIGKILL
    # escalation window, so the bound is the timeout plus that margin, not the 30s sleep.
    assert elapsed < timeout_s + 10

    pid = int(pid_file.read_text())
    assert not _process_alive(pid), f"fake MCP server pid {pid} survived timeout teardown"


@pytest.mark.asyncio
async def test_spawn_failure_is_error_result(caplog: pytest.LogCaptureFixture) -> None:
    bad = StdioServerParameters(command="definitely-not-a-command")

    with caplog.at_level(logging.WARNING, logger="squadron.tools.mcp_bridge"):
        result = await call_mcp_tool(bad, "echo", {"text": "x"}, ROUND_TRIP_TIMEOUT_S)

    assert result.is_error is True
    assert "definitely-not-a-command" in result.content
    assert "unavailable" in result.content
    assert any("could not launch" in record.getMessage() for record in caplog.records)


@pytest.mark.asyncio
async def test_protocol_error_maps_to_error_result(
    monkeypatch: pytest.MonkeyPatch, caplog: pytest.LogCaptureFixture
) -> None:
    """An ``MCPError`` raised mid-call becomes an error result, not an exception."""

    async def raise_protocol_error(
        self: ClientSession, *args: object, **kwargs: object
    ) -> CallToolResult:
        raise MCPError(METHOD_NOT_FOUND, "method not found")

    monkeypatch.setattr(ClientSession, "call_tool", raise_protocol_error)

    with caplog.at_level(logging.WARNING, logger="squadron.tools.mcp_bridge"):
        result = await call_mcp_tool(fake_server_params(), "echo", {"text": "x"}, ROUND_TRIP_TIMEOUT_S)

    assert result.is_error is True
    assert "protocol error" in result.content.lower()
    assert "method not found" in result.content
    assert any("protocol error" in record.getMessage() for record in caplog.records)


@pytest.mark.asyncio
async def test_unexpected_exception_maps_to_error_result(
    monkeypatch: pytest.MonkeyPatch, caplog: pytest.LogCaptureFixture
) -> None:
    """The process-boundary handler: an unclassified failure still reaches the model as a value.

    Executors must never raise into the agentic loop (261 contract), so even a bug or an
    unforeseen SDK failure has to come back as ``is_error=True`` — logged with a traceback so
    the cause is not lost.
    """

    async def raise_unexpected(self: ClientSession, *args: object, **kwargs: object) -> CallToolResult:
        raise RuntimeError("unclassified SDK failure")

    monkeypatch.setattr(ClientSession, "call_tool", raise_unexpected)

    with caplog.at_level(logging.WARNING, logger="squadron.tools.mcp_bridge"):
        result = await call_mcp_tool(fake_server_params(), "echo", {"text": "x"}, ROUND_TRIP_TIMEOUT_S)

    assert result.is_error is True
    assert "unexpected failure" in result.content
    assert "unclassified SDK failure" in result.content
    records = [r for r in caplog.records if "unexpected failure" in r.getMessage()]
    assert records, "the process-boundary handler must log the failure"
    assert records[0].exc_info is not None, "logger.exception must attach the traceback"


@pytest.mark.asyncio
async def test_grouped_timeout_is_not_reported_as_spawn_failure(
    monkeypatch: pytest.MonkeyPatch, caplog: pytest.LogCaptureFixture
) -> None:
    """TimeoutError subclasses OSError, so classification order is load-bearing.

    If the spawn-failure check ran first, a timeout surfacing inside the SDK's task group
    would be reported as an unlaunchable server — the wrong cause and the wrong remediation.
    """

    async def raise_timeout(self: ClientSession, *args: object, **kwargs: object) -> CallToolResult:
        raise TimeoutError("read timed out")

    monkeypatch.setattr(ClientSession, "call_tool", raise_timeout)

    with caplog.at_level(logging.WARNING, logger="squadron.tools.mcp_bridge"):
        result = await call_mcp_tool(fake_server_params(), "echo", {"text": "x"}, ROUND_TRIP_TIMEOUT_S)

    assert result.is_error is True
    assert "timed out" in result.content
    assert "could not launch" not in result.content
