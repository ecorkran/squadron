"""``list_runs`` (slice 483): ``sq runs list --json`` with a limit."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from squadron.mcp_server.tool_spec import DEFAULT_LIMIT, MAX_LIMIT, ToolErrorKind
from squadron.pipeline.executor import ExecutionStatus
from squadron.pipeline.start_failure_kind import StartFailureKind
from squadron.pipeline.state import StateManager
from tests.cli.background.support import ONE_CALL, WITH_WORD, Scratch
from tests.mcp_server.support import connected_to_squadron
from tests.pipeline.run_listing_support import end


def _begin(project: Path, pipeline: str) -> str:
    root = str(project.resolve())
    return StateManager().init_run(pipeline, {}, working_directory=root, project_root=root)


@pytest.mark.parametrize(
    ("options", "arguments", "everywhere"),
    [
        (["--project", "."], {"directory": "."}, False),
        (["--project", ".", "--all"], {"directory": ".", "include_finished": True}, False),
        (["--project", ".", "--pipeline", ONE_CALL], {"directory": ".", "pipeline": ONE_CALL}, False),
        (["--all"], {"include_finished": True}, True),
        ([], {}, True),
    ],
)
async def test_it_equals_the_command(
    scratch: Scratch, options: list[str], arguments: dict[str, object], everywhere: bool
) -> None:
    _begin(scratch.project, ONE_CALL)
    _begin(scratch.project, WITH_WORD)
    end(StateManager(), _begin(scratch.project, WITH_WORD), ExecutionStatus.COMPLETED)
    printed = json.loads(scratch.run_sq("runs", "list", "--json", *options).stdout)
    if "directory" in arguments:
        arguments = {**arguments, "directory": str(scratch.project)}
    async with connected_to_squadron() as caller:
        document = await caller.call("list_runs", decoy_allowed=everywhere, **arguments)
    assert document == {"runs": printed, "omitted": 0}
    assert printed


async def test_the_newest_runs_are_kept(tmp_path: Path) -> None:
    run_ids = [_begin(tmp_path, ONE_CALL) for _ in range(DEFAULT_LIMIT + 2)]
    newest = run_ids[::-1]
    async with connected_to_squadron() as caller:
        default = await caller.call("list_runs", directory=str(tmp_path))
        three = await caller.call("list_runs", directory=str(tmp_path), limit=3)
    assert [run["run_id"] for run in default["runs"]] == newest[:DEFAULT_LIMIT]
    assert default["omitted"] == 2
    assert [run["run_id"] for run in three["runs"]] == newest[:3]
    assert three["omitted"] == DEFAULT_LIMIT - 1


@pytest.mark.parametrize("limit", [0, MAX_LIMIT + 1])
async def test_a_limit_out_of_range_is_refused(limit: int) -> None:
    async with connected_to_squadron() as caller:
        kind, message = await caller.failure("list_runs", limit=limit)
    assert kind == ToolErrorKind.INVALID_ARGUMENTS
    assert "limit: " in message


async def test_without_git_the_project_cannot_be_found(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    empty = tmp_path / "bin"
    empty.mkdir()
    monkeypatch.setenv("PATH", str(empty))
    async with connected_to_squadron() as caller:
        kind, message = await caller.failure("list_runs", directory=str(tmp_path))
    assert kind == StartFailureKind.GIT_FAILED
    assert str(tmp_path) in message
