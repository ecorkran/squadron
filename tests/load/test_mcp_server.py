"""Load test: calls that wait do not hold up the others of the MCP server (slice 483 D6)."""

from __future__ import annotations

import os
import sys
import time
from pathlib import Path
from typing import Any

import anyio
import pytest
from mcp import Client, StdioServerParameters

from squadron.pipeline.loader import project_pipelines_dir
from squadron.pipeline.state import StateManager
from tests.pipeline.run_listing_support import (
    begin_owned,
    hundred_runs,
    write_batch_pipeline,
    write_step_pipeline,
)

pytestmark = pytest.mark.timing

SQ_MCP = Path(sys.executable).parent / "sq-mcp"
WAITS = 20
WAIT_S = 5
WAIT_LIMIT_S = 6.0
LISTINGS = 10
LISTING_LIMIT_S = 2.0


async def test_listings_are_answered_while_twenty_calls_wait(tmp_path: Path) -> None:
    write_step_pipeline(project_pipelines_dir(tmp_path), "steps")
    write_batch_pipeline(project_pipelines_dir(tmp_path), "batch")
    manager = StateManager()
    # First, because beginning a run prunes the older finished ones of its pipeline.
    running = begin_owned(manager, "steps", os.getpid())
    recorded = len(hundred_runs(manager)) + 1
    waits: list[float] = []
    listings: list[float] = []
    # The project is the server's own directory, because these runs recorded none.
    server = StdioServerParameters(command=str(SQ_MCP), env=dict(os.environ), cwd=tmp_path)

    async with Client(server, mode="legacy") as client:

        async def call(tool: str, times: list[float], **arguments: Any) -> dict[str, Any]:
            started = time.monotonic()
            result = await client.call_tool(tool, arguments)
            times.append(time.monotonic() - started)
            assert not result.is_error, result.content
            return result.structured_content

        async def wait() -> None:
            run = await call(
                "check_run", waits, run_id=running, wait_seconds=WAIT_S, directory=str(tmp_path)
            )
            assert run["outcome"] == "timed_out"

        async def list_all() -> None:
            listed = await call("list_runs", listings, include_finished=True, limit=50)
            assert len(listed["runs"]) + listed["omitted"] == recorded

        async with anyio.create_task_group() as calls:
            for _ in range(WAITS):
                calls.start_soon(wait)
            await anyio.sleep(0.5)
            await list_all()
            assert waits == []  # answered while all of them waited
            for _ in range(LISTINGS - 1):
                await list_all()

    assert max(listings) < LISTING_LIMIT_S
    assert len(waits) == WAITS
    assert WAIT_S <= min(waits) and max(waits) < WAIT_LIMIT_S
