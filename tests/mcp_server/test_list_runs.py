"""``list_runs`` (slices 483 and 484): ``sq runs list --kind all --json`` with a limit."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pytest

from squadron.mcp_server.tool_spec import DEFAULT_LIMIT, MAX_LIMIT, ToolErrorKind
from squadron.pipeline.background_review import BackgroundReviewStore
from squadron.pipeline.executor import ExecutionStatus
from squadron.pipeline.start_failure_kind import StartFailureKind
from squadron.pipeline.state import StateManager
from tests.cli.background.support import ONE_CALL, WITH_WORD, Scratch
from tests.mcp_server.support import connected_to_squadron, review_record_in
from tests.pipeline.review_record_support import make_completed, make_failed
from tests.pipeline.run_listing_support import end


def _begin(project: Path, pipeline: str) -> str:
    root = str(project.resolve())
    return StateManager().init_run(pipeline, {}, working_directory=root, project_root=root)


def _failed_review(project: Path) -> str:
    store = BackgroundReviewStore()
    return make_failed(store, review_record_in(store, project))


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
    reviews = BackgroundReviewStore()
    failed = _failed_review(scratch.project)
    make_completed(reviews, review_record_in(reviews, scratch.project))
    command = ("runs", "list", "--kind", "all", "--json", *options)
    printed = json.loads(scratch.run_sq(*command).stdout)
    if "directory" in arguments:
        arguments = {**arguments, "directory": str(scratch.project)}
    async with connected_to_squadron() as caller:
        document = await caller.call("list_runs", decoy_allowed=everywhere, **arguments)
    assert document == {"runs": printed, "omitted": 0}
    listed = {entry["run_id"]: entry["kind"] for entry in printed}
    assert "run" in listed.values()
    assert (listed.get(failed) == "review") is ("pipeline" not in arguments)


def _kinds(document: dict[str, Any]) -> list[str]:
    return [entry["kind"] for entry in document["runs"]]


async def test_the_newest_of_both_kinds_are_kept(tmp_path: Path) -> None:
    makes = [lambda: _begin(tmp_path, ONE_CALL), lambda: _failed_review(tmp_path)]
    run_ids = [makes[number % 2]() for number in range(DEFAULT_LIMIT + 2)]
    newest = run_ids[::-1]
    async with connected_to_squadron() as caller:
        default = await caller.call("list_runs", directory=str(tmp_path))
        three = await caller.call("list_runs", directory=str(tmp_path), limit=3)
    assert [run["run_id"] for run in default["runs"]] == newest[:DEFAULT_LIMIT]
    assert default["omitted"] == 2
    assert [run["run_id"] for run in three["runs"]] == newest[:3]
    assert three["omitted"] == DEFAULT_LIMIT - 1
    assert _kinds(three) == ["review", "run", "review"]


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
