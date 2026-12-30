"""A client connected to the MCP server, and the decoy project it runs in (slice 483)."""

from __future__ import annotations

import json
from collections.abc import AsyncGenerator, Mapping
from contextlib import asynccontextmanager
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Literal, cast

import jsonschema
from mcp import Client
from mcp.server.lowlevel import Server
from mcp.types import CallToolResult, TextContent, Tool

from squadron.capabilities import Capability, CapabilityCatalog, load_capabilities
from squadron.mcp_server.server import TOOLS, build_server
from squadron.pipeline.background_review import BackgroundReview, BackgroundReviewStore
from squadron.pipeline.state import StateManager
from tests.conftest import run_test_git
from tests.pipeline.actions.review_outcome_support import REVIEW_FILE
from tests.pipeline.review_record_support import make_live, review_record

#: In the name and the text of everything the decoy project has. The server's own current
#: directory is that project, so this in a result means that a tool used it.
DECOY = "decoy-7f3a"

type Mode = Literal["legacy", "auto"]


class Caller:
    """Calls tools and checks what every result must have."""

    def __init__(self, client: Client, tools: Mapping[str, Tool]) -> None:
        self.client = client
        self.tools = tools

    async def result(
        self, tool: str, *, decoy_allowed: bool = False, **arguments: Any
    ) -> CallToolResult:
        """The result of one call. Only a tool that covers every project may show the decoy."""
        result = await self.client.call_tool(tool, arguments)
        if not decoy_allowed:
            assert DECOY not in result.model_dump_json()
        return result

    async def call(self, tool: str, *, decoy_allowed: bool = False, **arguments: Any) -> dict[str, Any]:
        """The document of a call that succeeds, after checking it against the tool's schema."""
        result = await self.result(tool, decoy_allowed=decoy_allowed, **arguments)
        assert not result.is_error, text_of(result)
        document = cast("dict[str, Any]", result.structured_content)
        assert json.loads(text_of(result)) == document
        schema = self.tools[tool].output_schema
        assert schema is not None
        jsonschema.validate(document, schema)
        assert set(document) <= set(schema["properties"])
        return document

    async def failure(self, tool: str, **arguments: Any) -> tuple[str, str]:
        """The kind and the message of a call that fails."""
        result = await self.result(tool, **arguments)
        assert result.is_error, text_of(result)
        failure = result.structured_content["failure"]
        first_line = f"{failure['kind']}: {failure['message']}"
        assert text_of(result).startswith(first_line)
        return failure["kind"], failure["message"]


@dataclass(frozen=True)
class RecordedSq:
    """The last ``sq`` that a tool ran: its arguments, and what it printed."""

    directory: Path

    @property
    def started(self) -> bool:
        return (self.directory / "arguments").exists()

    @property
    def arguments(self) -> list[str]:
        return (self.directory / "arguments").read_text().split("\0")[:-1]

    @property
    def document(self) -> dict[str, Any]:
        return json.loads((self.directory / "output").read_text())


def text_of(result: CallToolResult) -> str:
    (block,) = result.content
    assert isinstance(block, TextContent)
    return block.text


@asynccontextmanager
async def connected(server: Server[Any], mode: Mode = "legacy") -> AsyncGenerator[Caller]:
    """A client connected to *server* in memory. ``legacy`` sends real protocol messages."""
    async with Client(server, mode=mode) as client:
        listed = await client.list_tools()
        yield Caller(client, {tool.name: tool for tool in listed.tools})


@asynccontextmanager
async def connected_to_squadron() -> AsyncGenerator[Caller]:
    """A client connected to the server that ``sq-mcp`` runs."""
    async with connected(build_server(TOOLS, load_capabilities())) as caller:
        yield caller


def catalog_with(tools: Mapping[str, str]) -> CapabilityCatalog:
    """The shipped catalog, and one more capability with *tools*, given with their sentences."""
    shipped = load_capabilities()
    more = Capability.model_validate(
        {
            "name": "one",
            "does": "Does it.",
            "use_when": "Use it.",
            "commands": ["sq one"],
            "tools": tools,
        }
    )
    return shipped.model_copy(update={"capabilities": (*shipped.capabilities, more)})


def save_review_file(project: Path, *, findings: int = 1, text: str = "Body.") -> None:
    """Save a review with that many findings, ``F001`` on, titled as ``outcome_finding()`` does."""
    path = project / REVIEW_FILE
    path.parent.mkdir(parents=True, exist_ok=True)
    listed = "".join(
        f"  - id: F{number:03d}\n    severity: concern\n    summary: title {number}\n"
        for number in range(1, findings + 1)
    )
    path.write_text(
        f"---\ndocType: review\nreviewType: code\nverdict: CONCERNS\nfindings:\n{listed}---\n\n{text}"
    )


def review_record_in(
    store: BackgroundReviewStore, project: Path, *, target: str = "484"
) -> BackgroundReview:
    """The record of a review in *project*, not written yet."""
    root = str(project.resolve())
    return review_record(store, target=target, project_root=root, working_directory=root)


def make_decoy(directory: Path) -> Path:
    """A project with a pipeline, a review, a run and a background review, all named :data:`DECOY`."""
    project = directory / DECOY
    user = project / "project-documents" / "user"
    (user / "pipelines").mkdir(parents=True)
    (user / "reviews").mkdir()
    (user / "pipelines" / f"{DECOY}.yaml").write_text(
        f"description: {DECOY}\nparams: {{}}\nsteps:\n  - devlog: {{mode: auto}}\n"
    )
    (user / "reviews" / f"1-review.code.{DECOY}.md").write_text(
        f"---\ndocType: review\nverdict: PASS\naiModel: {DECOY}\n---\n{DECOY}\n"
    )
    run_test_git(project, "init", "-q", "-b", "main")
    run_test_git(project, "remote", "add", "origin", f"https://example.com/{DECOY}/x.git")
    StateManager().init_run(
        DECOY, {}, working_directory=str(project), project_root=str(project.resolve())
    )
    store = BackgroundReviewStore()
    make_live(store, review_record_in(store, project, target=DECOY))
    return project
