"""The error boundary of the MCP server (slice 483 D4 to D6), and its table of tools."""

from __future__ import annotations

import logging

import anyio
import pytest
from mcp import MCPError

from squadron.capabilities import CapabilityCatalog
from squadron.mcp_server import server as server_module
from squadron.mcp_server.server import build_server
from squadron.mcp_server.tool_spec import (
    READ_ONLY,
    Document,
    ToolArguments,
    ToolErrorKind,
    ToolFailure,
    ToolSpec,
)
from tests.mcp_server.support import Mode, connected, text_of

_LOGGER = "squadron.mcp_server.server"
_SENTENCE = "Says what it was given."


class _Arguments(ToolArguments):
    word: str = "hello"


async def _echo(arguments: _Arguments) -> Document:
    match arguments.word:
        case "raise":
            raise RuntimeError("unforeseen")
        case "hang":
            await anyio.sleep_forever()
        case "refuse":
            raise ToolFailure(
                "from_sq", "no", {"started": False, "failure": {"kind": "from_sq", "message": "no"}}
            )
        case "unprintable":
            return {"word": object()}
        case _:
            pass
    return {"word": arguments.word}


def _spec(name: str = "echo", *, server_time_limit: bool = True) -> ToolSpec[_Arguments]:
    return ToolSpec(
        name=name,
        details="More about it.",
        arguments=_Arguments,
        output_keys=("word",),
        hints=READ_ONLY,
        run=_echo,
        server_time_limit=server_time_limit,
    )


def _catalog(*tools: str) -> CapabilityCatalog:
    return CapabilityCatalog.model_validate(
        {
            "capability": [
                {
                    "name": "one",
                    "does": "Does it.",
                    "use_when": "Use it.",
                    "commands": ["sq one"],
                    "tools": dict.fromkeys(tools, _SENTENCE),
                }
            ]
        }
    )


@pytest.mark.parametrize("mode", ["legacy", "auto"])
async def test_a_tool_is_listed_and_answers(mode: Mode) -> None:
    async with connected(build_server([_spec()], _catalog("echo")), mode) as caller:
        tool = caller.tools["echo"]
        assert tool.description == f"{_SENTENCE}\n\nMore about it."
        assert tool.annotations == READ_ONLY
        assert await caller.call("echo", word="é") == {"word": "é"}
        # Half a surrogate pair cannot be sent.
        assert await caller.call("echo", word="a\ud83d") == {"word": "a?"}


@pytest.mark.parametrize("word", ["raise", "unprintable"])
async def test_an_unexpected_error_is_logged_and_the_next_call_answered(
    word: str, caplog: pytest.LogCaptureFixture
) -> None:
    async with connected(build_server([_spec()], _catalog("echo"))) as caller:
        kind, message = await caller.failure("echo", word=word)
        assert kind == ToolErrorKind.INTERNAL_ERROR
        assert "Error: " in message
        assert await caller.call("echo") == {"word": "hello"}
    (error,) = [r for r in caplog.records if r.levelno == logging.ERROR]
    assert error.exc_info is not None


async def test_a_failure_with_a_document_keeps_it() -> None:
    async with connected(build_server([_spec()], _catalog("echo"))) as caller:
        result = await caller.result("echo", word="refuse")
    assert result.is_error
    assert result.structured_content == {
        "started": False,
        "failure": {"kind": "from_sq", "message": "no"},
    }
    first, body = text_of(result).split("\n", 1)
    assert first == "from_sq: no"
    assert body.startswith('{"started": false')


async def test_a_read_that_takes_too_long_is_given_up(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(server_module, "READ_LIMIT_S", 0.3)
    async with connected(build_server([_spec()], _catalog("echo"))) as caller:
        kind, message = await caller.failure("echo", word="hang")
        assert (kind, "within 0.3 seconds" in message) == (ToolErrorKind.NO_ANSWER, True)
        assert await caller.call("echo") == {"word": "hello"}


async def test_the_limit_can_be_left_to_the_tool(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(server_module, "READ_LIMIT_S", 0.3)
    server = build_server([_spec(server_time_limit=False)], _catalog("echo"))
    async with connected(server) as caller:
        with anyio.move_on_after(1) as waiting:
            await caller.result("echo", word="hang")
        assert waiting.cancelled_caught


async def test_every_wrong_argument_is_named() -> None:
    async with connected(build_server([_spec()], _catalog("echo"))) as caller:
        kind, message = await caller.failure("echo", word=1, colour="red")
    assert kind == ToolErrorKind.INVALID_ARGUMENTS
    assert "word: " in message and "colour: " in message


async def test_one_line_is_logged_per_call_without_arguments(caplog: pytest.LogCaptureFixture) -> None:
    async with connected(build_server([_spec()], _catalog("echo"))) as caller:
        with caplog.at_level(logging.INFO, logger=_LOGGER):
            await caller.call("echo", word="private")
            await caller.failure("echo", word="refuse")
            await caller.failure("echo", private="x")
    lines = [r.getMessage() for r in caplog.records if r.name == _LOGGER]
    assert [line.split(" in ")[0] for line in lines] == [
        "tool echo: ok",
        "tool echo: from_sq",
        "tool echo: invalid_arguments",
    ]
    assert "private" not in caplog.text


async def test_an_unknown_tool_is_an_error_of_the_protocol() -> None:
    async with connected(build_server([_spec()], _catalog("echo"))) as caller:
        with pytest.raises(MCPError, match="Unknown tool: other"):
            await caller.client.call_tool("other", {})


def test_a_tool_without_a_sentence_stops_the_server() -> None:
    with pytest.raises(ValueError, match="no sentence for the tools: second"):
        build_server([_spec(), _spec("second")], _catalog("echo"))
