"""Minimal stdio MCP server used as a real peer for bridge tests.

Run as ``python tests/tools/fake_mcp_server.py [--pid-file PATH]``. It exists only to give
:mod:`squadron.tools.mcp_bridge` a genuine subprocess to talk to, so the round-trip and
failure-mode tests exercise the transport rather than a mock. The low-level ``Server`` API is
used instead of ``MCPServer`` because these tools must return hand-built ``CallToolResult``
values (``is_error``, zero content blocks, non-text blocks) that the high-level API hides.
"""

from __future__ import annotations

import argparse
import asyncio
import os
from pathlib import Path

import mcp.types as types
from mcp import MCPError
from mcp.server import Server, ServerRequestContext
from mcp.server.stdio import stdio_server

# A 1x1 transparent PNG, the smallest realistic non-text block payload.
_TINY_PNG_B64 = (
    "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNkYPhfDwAChwGA60e6kgAAAABJRU5ErkJggg=="
)

_TOOLS = [
    types.Tool(
        name="echo",
        description="Return the supplied text.",
        input_schema={
            "type": "object",
            "properties": {"text": {"type": "string"}},
            "required": ["text"],
        },
    ),
    types.Tool(
        name="fail",
        description="Return a result flagged is_error.",
        input_schema={"type": "object", "properties": {}},
    ),
    types.Tool(
        name="sleep",
        description="Sleep before responding.",
        input_schema={
            "type": "object",
            "properties": {"seconds": {"type": "number"}},
            "required": ["seconds"],
        },
    ),
    types.Tool(
        name="empty",
        description="Return a result with zero content blocks.",
        input_schema={"type": "object", "properties": {}},
    ),
    types.Tool(
        name="nontext",
        description="Return a result containing a non-text block.",
        input_schema={"type": "object", "properties": {}},
    ),
]


async def list_tools(
    ctx: ServerRequestContext, params: types.PaginatedRequestParams | None
) -> types.ListToolsResult:
    return types.ListToolsResult(tools=_TOOLS)


async def call_tool(
    ctx: ServerRequestContext, params: types.CallToolRequestParams
) -> types.CallToolResult:
    name, arguments = params.name, params.arguments or {}
    if name == "echo":
        return types.CallToolResult(
            content=[types.TextContent(type="text", text=str(arguments["text"]))]
        )
    if name == "fail":
        return types.CallToolResult(
            content=[types.TextContent(type="text", text="fake server refused the call")],
            is_error=True,
        )
    if name == "sleep":
        await asyncio.sleep(float(arguments["seconds"]))
        return types.CallToolResult(content=[types.TextContent(type="text", text="awake")])
    if name == "empty":
        return types.CallToolResult(content=[])
    if name == "nontext":
        return types.CallToolResult(
            content=[
                types.TextContent(type="text", text="see attachment"),
                types.ImageContent(type="image", data=_TINY_PNG_B64, mime_type="image/png"),
            ]
        )
    raise MCPError(types.INVALID_PARAMS, f"fake server has no tool '{name}'")


server = Server("fake-mcp-server", on_list_tools=list_tools, on_call_tool=call_tool)


async def serve() -> None:
    async with stdio_server() as (read_stream, write_stream):
        await server.run(read_stream, write_stream, server.create_initialization_options())


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--pid-file")
    args = parser.parse_args()
    if args.pid_file:
        # Written before the event loop starts so the timeout test can read the PID and
        # assert this process is reaped when the client tears the session down.
        Path(args.pid_file).write_text(str(os.getpid()))
    asyncio.run(serve())


if __name__ == "__main__":
    main()
