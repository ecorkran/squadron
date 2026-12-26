"""``check_run`` (slice 483 D4 to D6, 484 D9): ``sq runs wait --json``, with a short wait."""

from __future__ import annotations

import os
import threading
import time
from collections.abc import Callable
from pathlib import Path
from typing import Any

import anyio
import pytest

from squadron.mcp_server import run_tools
from squadron.mcp_server.tool_spec import ToolErrorKind
from squadron.pipeline.background_review import BackgroundReviewStore
from squadron.pipeline.executor import ExecutionStatus
from squadron.pipeline.owned_record import RunOwner
from squadron.pipeline.pause_kind import CheckpointKind
from squadron.pipeline.run_wait import WAIT_POLL_INTERVAL_SECONDS, WaitOutcome, WaitResult
from squadron.pipeline.start_failure_kind import StartFailureKind
from squadron.pipeline.state import StateManager
from tests.cli.background.support import ONE_CALL, Scratch
from tests.mcp_server.support import connected_to_squadron, review_record_in
from tests.pipeline.liveness_support import exited_pid
from tests.pipeline.pause_support import paused_run
from tests.pipeline.review_record_support import (
    damage,
    make_completed,
    make_failed,
    make_live,
    make_orphaned,
)
from tests.pipeline.run_listing_support import begin, end, fail_at, pause_at


def _begin(project: Path, *, pid: int) -> str:
    owner = RunOwner.current(30).model_copy(update={"pid": pid})
    root = str(project.resolve())
    return StateManager().init_run(ONE_CALL, {}, working_directory=root, project_root=root, owner=owner)


def _completed(project: Path) -> str:
    run_id = _begin(project, pid=os.getpid())
    end(StateManager(), run_id, ExecutionStatus.COMPLETED)
    return run_id


def _failed(project: Path) -> str:
    run_id = _begin(project, pid=os.getpid())
    fail_at(StateManager(), run_id, "ask")
    return run_id


def _paused(_: Path) -> str:
    return paused_run(StateManager(), CheckpointKind.LOOP_EXHAUSTED)[0]


def _orphaned(project: Path) -> str:
    return _begin(project, pid=exited_pid())


def _running(project: Path) -> str:
    return _begin(project, pid=os.getpid())


def _completed_review(project: Path) -> str:
    store = BackgroundReviewStore()
    return make_completed(store, review_record_in(store, project))


def _failed_review(project: Path) -> str:
    store = BackgroundReviewStore()
    return make_failed(store, review_record_in(store, project))


def _orphaned_review(project: Path) -> str:
    store = BackgroundReviewStore()
    return make_orphaned(store, review_record_in(store, project))


def _running_review(project: Path) -> str:
    store = BackgroundReviewStore()
    return make_live(store, review_record_in(store, project))[0]


@pytest.fixture
def made_run(request: pytest.FixtureRequest, scratch: Scratch) -> str:
    """A run made outside the test's event loop, which ``paused_run`` needs."""
    make: Callable[[Path], str] = request.param
    return make(scratch.project)


@pytest.mark.parametrize(
    ("made_run", "outcome"),
    [
        (_completed, WaitOutcome.COMPLETED),
        (_failed, WaitOutcome.FAILED),
        (_paused, WaitOutcome.PAUSED),
        (_orphaned, WaitOutcome.ORPHANED),
        (_running, WaitOutcome.TIMED_OUT),
        (_completed_review, WaitOutcome.COMPLETED),
        (_failed_review, WaitOutcome.FAILED),
        (_orphaned_review, WaitOutcome.ORPHANED),
        (_running_review, WaitOutcome.TIMED_OUT),
    ],
    indirect=["made_run"],
)
async def test_it_equals_the_command(scratch: Scratch, made_run: str, outcome: WaitOutcome) -> None:
    printed = scratch.run_sq("runs", "wait", made_run, "--json", "--timeout", "0").document
    async with connected_to_squadron() as caller:
        document = await caller.call("check_run", run_id=made_run)
    assert document == printed
    assert document["outcome"] == outcome


async def test_a_run_that_cannot_be_read_is_an_error(tmp_path: Path) -> None:
    damaged = _running(tmp_path)
    (StateManager().runs_dir / f"{damaged}.json").write_text("{")
    async with connected_to_squadron() as caller:
        missing = await caller.failure("check_run", run_id="run-20260101-none-00000000")
        unreadable = await caller.failure("check_run", run_id=damaged)
        path = await caller.failure("check_run", run_id="../x")
        too_long = await caller.failure("check_run", run_id=damaged, wait_seconds=31)
    assert missing[0] == StartFailureKind.RUN_NOT_FOUND
    assert "run-20260101-none-00000000" in missing[1]
    assert unreadable[0] == StartFailureKind.RUN_UNREADABLE
    assert path[0] == ToolErrorKind.INVALID_ARGUMENTS
    assert "run_id: " in path[1]
    assert too_long[0] == ToolErrorKind.INVALID_ARGUMENTS
    assert "wait_seconds: " in too_long[1]


async def test_a_review_that_cannot_be_read_is_an_error(tmp_path: Path) -> None:
    damaged = _running_review(tmp_path)
    damage(BackgroundReviewStore(), damaged)
    async with connected_to_squadron() as caller:
        kind, message = await caller.failure("check_run", run_id=damaged)
    assert kind == StartFailureKind.RUN_UNREADABLE
    assert damaged in message


async def test_a_run_without_a_directory_asks_for_one(tmp_path: Path) -> None:
    manager = StateManager()
    run_id = begin(manager, ONE_CALL)
    pause_at(manager, run_id, "ask")
    async with connected_to_squadron() as caller:
        kind, message = await caller.failure("check_run", run_id=run_id)
        document = await caller.call("check_run", run_id=run_id, directory=str(tmp_path))
    assert kind == StartFailureKind.DIRECTORY_UNKNOWN
    assert "argument directory" in message
    assert document["outcome"] == WaitOutcome.PAUSED


async def test_a_wait_does_not_hold_up_another_call(tmp_path: Path) -> None:
    run_id = _running(tmp_path)
    took: dict[str, float] = {}
    documents: dict[str, dict[str, Any]] = {}

    async def timed(tool: str, **arguments: object) -> None:
        started = time.monotonic()
        documents[tool] = await caller.call(tool, **arguments)
        took[tool] = time.monotonic() - started

    async with connected_to_squadron() as caller, anyio.create_task_group() as calls:
        calls.start_soon(lambda: timed("check_run", run_id=run_id, wait_seconds=2))
        await anyio.sleep(0.2)
        calls.start_soon(lambda: timed("list_pipelines", directory=str(tmp_path)))
    assert documents["check_run"]["outcome"] == WaitOutcome.TIMED_OUT
    assert 2 <= took["check_run"] < 3
    assert took["list_pipelines"] < 1


async def test_a_run_that_stops_during_the_wait_is_reported(tmp_path: Path) -> None:
    run_id = _running(tmp_path)
    async with connected_to_squadron() as caller, anyio.create_task_group() as others:

        async def finish() -> None:
            await anyio.sleep(0.3)
            end(StateManager(), run_id, ExecutionStatus.COMPLETED)

        others.start_soon(finish)
        started = time.monotonic()
        document = await caller.call("check_run", run_id=run_id, wait_seconds=30)
    assert document["outcome"] == WaitOutcome.COMPLETED
    assert time.monotonic() - started < WAIT_POLL_INTERVAL_SECONDS + 1


async def test_a_cancelled_call_leaves_no_thread(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run_id = _running(tmp_path)
    waiting, ended = threading.Event(), threading.Event()
    wait_for_run = run_tools.wait_for_run

    def watched(*args: Any, **kwargs: Any) -> WaitResult:
        waiting.set()
        try:
            return wait_for_run(*args, **kwargs)
        finally:
            ended.set()

    monkeypatch.setattr(run_tools, "wait_for_run", watched)
    async with connected_to_squadron() as caller:
        with anyio.move_on_after(0.5) as call:
            await caller.result("check_run", run_id=run_id, wait_seconds=30)
        assert call.cancelled_caught
        assert waiting.is_set()
        assert await anyio.to_thread.run_sync(ended.wait, 1)
