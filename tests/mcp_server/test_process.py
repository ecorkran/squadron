"""``sq-mcp`` as a client starts it: a process of its own, over stdio (slice 483 D10)."""

from __future__ import annotations

import json
import os
import subprocess
import sys
import time
from collections.abc import Mapping
from pathlib import Path
from typing import Any

import pytest
from mcp import Client, StdioServerParameters

from squadron.capabilities import load_capabilities
from squadron.mcp_server.instructions import build_instructions
from squadron.pipeline.owned_record import RunOwner
from squadron.pipeline.state import StateManager
from tests.mcp_server.support import DECOY, Mode

_READ = {"read_only_hint": True, "open_world_hint": False}
_START = {
    "read_only_hint": False,
    "destructive_hint": True,
    "idempotent_hint": False,
    "open_world_hint": True,
}
#: The tools of the design's D8 with the hints of its D2.
_HINTS = {
    "list_pipelines": _READ,
    "start_pipeline": _START,
    "resume_run": _START,
    "start_review": _START,
    "list_runs": _READ,
    "check_run": _READ,
    "read_review": _READ,
    "record_finding_outcome": {
        "read_only_hint": False,
        "destructive_hint": True,
        "idempotent_hint": True,
        "open_world_hint": False,
    },
    "report_usage": _READ,
}

SQ_MCP = Path(sys.executable).parent / "sq-mcp"
#: How soon the process must end after its input closes.
EXIT_LIMIT_S = 2.0

#: The server with one more tool, which prints, and with text printed at exit.
_PRINTING_SERVER = """
import atexit, os
from squadron.capabilities import Capability, load_capabilities
from squadron.mcp_server.server import build_server, serve
from squadron.mcp_server.tool_spec import READ_ONLY, ToolArguments, ToolSpec

async def noisy(arguments):
    print("stray text")
    os.write(1, b"stray bytes\\n")
    return {"done": True}

spec = ToolSpec("noisy", "Prints.", ToolArguments, ("done",), READ_ONLY, noisy)
shipped = load_capabilities()
more = Capability.model_validate({
    "name": "one", "does": "Does it.", "use_when": "Use it.", "commands": ["sq one"],
    "tools": {"noisy": "Prints."}})
catalog = shipped.model_copy(update={"capabilities": (*shipped.capabilities, more)})
atexit.register(print, "stray text at exit")
serve(build_server([spec], catalog))
"""


class Wire:
    """A server process and the protocol's lines, without a client between."""

    def __init__(self, *command: str) -> None:
        self.process = subprocess.Popen(
            command,
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            encoding="utf-8",
        )
        self.lines: list[str] = []
        self._last_id = 0
        self.request(
            "initialize",
            protocolVersion="2025-11-25",
            capabilities={},
            clientInfo={"name": "test", "version": "0"},
        )
        self.answer()
        self._send({"method": "notifications/initialized"})

    def request(self, method: str, **params: Any) -> None:
        self._last_id += 1
        self._send({"id": self._last_id, "method": method, "params": params})

    def answer(self) -> dict[str, Any]:
        assert self.process.stdout is not None
        line = self.process.stdout.readline()
        self.lines.append(line)
        return json.loads(line)

    def call(self, tool: str, **arguments: object) -> dict[str, Any]:
        self.request("tools/call", name=tool, arguments=arguments)
        return self.answer()

    def close(self) -> tuple[float, str]:
        """Close the input. How long the process then took to end, and its stderr."""
        started = time.monotonic()
        rest, errors = self.process.communicate(timeout=30)
        self.lines += rest.splitlines()
        return time.monotonic() - started, errors

    def _send(self, message: Mapping[str, object]) -> None:
        assert self.process.stdin is not None
        self.process.stdin.write(json.dumps({"jsonrpc": "2.0", **message}) + "\n")
        self.process.stdin.flush()


@pytest.mark.parametrize("mode", ["legacy", "auto"])
async def test_a_client_gets_the_instructions_and_the_tools(
    mode: Mode, decoy: Path, tmp_path: Path
) -> None:
    server = StdioServerParameters(command=str(SQ_MCP), env=dict(os.environ), cwd=decoy)
    async with Client(server, mode=mode) as client:
        listed = await client.list_tools()
        result = await client.call_tool("list_pipelines", {"directory": str(tmp_path)})
        assert client.instructions == build_instructions(load_capabilities())
    hints = {tool.name: tool.annotations for tool in listed.tools}
    assert {
        name: given.model_dump(exclude_none=True) if given else None for name, given in hints.items()
    } == _HINTS
    assert not result.is_error
    assert result.structured_content["pipelines"]
    assert DECOY not in result.model_dump_json()


def test_only_the_protocol_is_on_stdout() -> None:
    wire = Wire(sys.executable, "-c", _PRINTING_SERVER)
    assert wire.call("noisy")["result"]["structuredContent"] == {"done": True}
    assert wire.call("noisy", colour="red")["result"]["isError"] is True
    assert "error" in wire.call("no-such-tool")
    _, errors = wire.close()
    assert wire.process.returncode == 0, errors
    for line in wire.lines:
        assert json.loads(line)["jsonrpc"] == "2.0"
    # The text went to stderr, so the test did print.
    for stray in ("stray text\n", "stray bytes\n", "stray text at exit\n"):
        assert stray in errors


def test_the_process_ends_when_its_input_closes(tmp_path: Path) -> None:
    wire = Wire(str(SQ_MCP))
    assert "result" in wire.call("list_pipelines", directory=str(tmp_path))
    took, errors = wire.close()
    assert wire.process.returncode == 0, errors
    assert took < EXIT_LIMIT_S
    assert "tool list_pipelines: ok" in errors
    assert str(tmp_path) not in errors


def test_the_process_ends_during_a_wait(tmp_path: Path) -> None:
    run_id = StateManager().init_run(
        "one", {}, working_directory=str(tmp_path), owner=RunOwner.current(30)
    )
    wire = Wire(str(SQ_MCP))
    wire.request("tools/call", name="check_run", arguments={"run_id": run_id, "wait_seconds": 30})
    # This answer shows that the wait has begun: calls are taken in their order.
    assert wire.call("list_pipelines", directory=str(tmp_path))["result"]["isError"] is False
    took, errors = wire.close()
    assert wire.process.returncode == 0, errors
    assert took < EXIT_LIMIT_S
