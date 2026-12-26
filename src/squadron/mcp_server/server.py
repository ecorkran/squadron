"""The MCP server: a call becomes a result or an error in one place (slice 483 D1, D4 to D6)."""

from __future__ import annotations

import json
import logging
import math
import time
from collections.abc import Mapping, Sequence
from typing import Any

import anyio
from mcp import MCPError
from mcp.server.context import ServerRequestContext
from mcp.server.lowlevel import Server
from mcp.types import (
    INVALID_PARAMS,
    CallToolRequestParams,
    CallToolResult,
    ListToolsResult,
    PaginatedRequestParams,
    TextContent,
    Tool,
)
from pydantic import ValidationError

from squadron import __version__
from squadron.capabilities import CapabilityCatalog
from squadron.mcp_server.tool_spec import (
    Document,
    ToolArguments,
    ToolErrorKind,
    ToolFailure,
    ToolSpec,
    in_thread,
    input_schema,
    output_schema,
)

_logger = logging.getLogger(__name__)

SERVER_NAME = "squadron"
#: How long a read may take. The slowest one measured took 3.5 seconds.
READ_LIMIT_S = 45.0

#: How a call that the client cancelled is logged; it has no result.
_CANCELLED = "cancelled"
_OK = "ok"


def build_server(tools: Sequence[ToolSpec[Any]], capabilities: CapabilityCatalog) -> Server[Any]:
    """The server that publishes *tools*.

    Raises:
        ValueError: a tool has no sentence in *capabilities*.
    """
    published = _published(tools, capabilities)
    specs = {spec.name: spec for spec in tools}

    async def list_tools(
        _: ServerRequestContext[Any], __: PaginatedRequestParams | None
    ) -> ListToolsResult:
        return ListToolsResult(tools=published)

    async def call_tool(_: ServerRequestContext[Any], params: CallToolRequestParams) -> CallToolResult:
        spec = specs.get(params.name)
        if spec is None:
            raise MCPError(code=INVALID_PARAMS, message=f"Unknown tool: {params.name}")
        return await _answer(spec, params.arguments or {})

    return Server(SERVER_NAME, version=__version__, on_list_tools=list_tools, on_call_tool=call_tool)


def _published(tools: Sequence[ToolSpec[Any]], capabilities: CapabilityCatalog) -> list[Tool]:
    sentences = {
        tool.name: tool.sentence
        for capability in capabilities.capabilities
        for tool in capability.tools
    }
    if missing := [spec.name for spec in tools if spec.name not in sentences]:
        raise ValueError(f"the capability file has no sentence for the tools: {', '.join(missing)}")
    return [
        Tool(
            name=spec.name,
            description=f"{sentences[spec.name]}\n\n{spec.details}",
            input_schema=input_schema(spec.arguments),
            output_schema=output_schema(spec.output_keys),
            annotations=spec.hints,
        )
        for spec in tools
    ]


async def _answer(spec: ToolSpec[Any], arguments: Mapping[str, object]) -> CallToolResult:
    """The result of one call, whatever happens in it. Logs one line, without the arguments."""
    started = time.monotonic()
    ended = _CANCELLED
    try:
        result = _success(await _run(spec, arguments))
        ended = _OK
        return result
    except ToolFailure as failure:
        ended = failure.kind
        return _error(failure)
    except Exception as exc:
        # The boundary of one call: the traceback is logged and the server keeps serving.
        _logger.exception("tool %s failed unexpectedly", spec.name)
        ended = ToolErrorKind.INTERNAL_ERROR
        message = f"{type(exc).__name__}: {exc}. The server's log has the details."
        return _error(ToolFailure(ToolErrorKind.INTERNAL_ERROR, message))
    finally:
        _logger.info("tool %s: %s in %.2fs", spec.name, ended, time.monotonic() - started)


async def _run(spec: ToolSpec[Any], arguments: Mapping[str, object]) -> Document:
    with anyio.CancelScope(deadline=anyio.current_time() + READ_LIMIT_S) as limit:
        # In a thread, because the check looks at the disk.
        checked = await in_thread(lambda: _checked(spec, arguments), finish_if_cancelled=False)
        if not spec.server_time_limit:
            limit.deadline = math.inf
        return await spec.run(checked)
    raise ToolFailure(
        ToolErrorKind.NO_ANSWER, f"{spec.name} gave no answer within {READ_LIMIT_S:g} seconds"
    )


def _checked(spec: ToolSpec[Any], arguments: Mapping[str, object]) -> ToolArguments:
    try:
        return spec.arguments.model_validate(arguments)
    except ValidationError as exc:
        problems = [
            ": ".join([*(str(part) for part in error["loc"]), error["msg"]]) for error in exc.errors()
        ]
        raise ToolFailure(ToolErrorKind.INVALID_ARGUMENTS, "; ".join(problems)) from exc


def _success(document: Document) -> CallToolResult:
    text, structured = _json(document)
    return CallToolResult(content=[TextContent(text=text)], structured_content=structured)


def _error(failure: ToolFailure) -> CallToolResult:
    """``{kind}: {message}``, followed by the whole document when the failure has one."""
    line = _encodable(f"{failure.kind}: {failure}")
    if failure.document is None:
        _, structured = _json({"failure": {"kind": failure.kind, "message": str(failure)}})
        text = line
    else:
        body, structured = _json(failure.document)
        text = f"{line}\n{body}"
    return CallToolResult(
        content=[TextContent(text=text)], structured_content=structured, is_error=True
    )


def _json(document: Document) -> tuple[str, Document]:
    """The document as text, and read back from it, so both forms of a result are the same."""
    text = _encodable(json.dumps(document, ensure_ascii=False))
    return text, json.loads(text)


def _encodable(text: str) -> str:
    """*text* with ``?`` for half a surrogate pair, which cannot be sent. Text that a model
    wrote and something else cut can have one."""
    return text.encode("utf-8", "replace").decode("utf-8")
