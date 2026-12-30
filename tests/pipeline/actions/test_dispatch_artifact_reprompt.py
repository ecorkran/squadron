"""A phase step that wrote no artifact is sent back once before the run pauses on its
text (audit 2026-12-22 F12)."""

from __future__ import annotations

import logging
import os
import time
from collections.abc import Callable
from pathlib import Path
from unittest.mock import AsyncMock, MagicMock

import pytest

from squadron.core.usage import RunTelemetry
from squadron.events.builtin.dispatch_artifact import MAX_ARTIFACT_REPROMPTS
from squadron.integrations.context_forge import ProjectInfo, SliceEntry, TaskEntry
from squadron.pipeline.actions.dispatch import DispatchAction
from squadron.pipeline.context_ceiling import ContextGauge
from squadron.pipeline.models import ActionContext
from squadron.pipeline.resolver import ResolvedModel
from squadron.pipeline.sdk_session import SDKExecutionSession
from squadron.pipeline.sdk_turns import SessionReply
from squadron.pipeline.steps.phase import ARTIFACT_KIND_PARAM, ArtifactKind
from squadron.pipeline.usage_capture import UsageCapture
from squadron.pr.tasks import block_reasons_sentence

SLICE = 105
DESIGN = "project-documents/user/slices/105-slice.stub.md"


def _cf() -> MagicMock:
    client = MagicMock()
    client.list_slices.return_value = [
        SliceEntry(
            index=SLICE, name="Stub", design_file=DESIGN, status="in_progress", retroactive=False
        )
    ]
    client.list_tasks.return_value = [TaskEntry(index=SLICE, files=[])]
    client.get_project.return_value = ProjectInfo(
        arch_file="a.md", slice_plan="p", phase="Phase 4", slice=str(SLICE), name="squadron"
    )
    return client


def _write_design(cwd: Path) -> None:
    path = cwd / DESIGN
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("---\ndocType: slice\n---\n# design\n")


def _session(on_dispatch: Callable[[int], None], text: str = "which name should I use") -> AsyncMock:
    """A session whose Nth dispatch (from 1) runs ``on_dispatch(N)`` and replies *text*."""
    session = AsyncMock(spec=SDKExecutionSession)
    calls = 0

    async def dispatch(prompt: str) -> SessionReply:
        nonlocal calls
        calls += 1
        on_dispatch(calls)
        return SessionReply(text=text, telemetry=RunTelemetry(turns=1))

    session.dispatch = AsyncMock(side_effect=dispatch)
    session.set_model = AsyncMock()
    session.effort = None
    session.background_tasks_waited = 0
    session.background_tasks_stopped = 0
    session.background_shells_running = 0
    session.context_gauge = ContextGauge()
    return session


def _context(session: AsyncMock, cwd: Path, *, iteration: int = 0) -> ActionContext:
    resolver = MagicMock()
    resolver.resolve.return_value = ("claude-sonnet-4-5", None)
    resolver.resolve_full.return_value = ResolvedModel("claude-sonnet-4-5", None)
    return ActionContext(
        pipeline_name="p",
        run_id="run-1",
        params={
            "prompt": "write the design",
            "slice": str(SLICE),
            ARTIFACT_KIND_PARAM: ArtifactKind.DESIGN,
        },
        step_name="design",
        step_index=1,
        prior_outputs={},
        resolver=resolver,
        cf_client=_cf(),
        cwd=str(cwd),
        usage_capture=UsageCapture(set()),
        sdk_session=session,
        iteration=iteration,
    )


def _write_on(turn: int, cwd: Path) -> Callable[[int], None]:
    def on_dispatch(call: int) -> None:
        if call == turn:
            _write_design(cwd)

    return on_dispatch


@pytest.mark.asyncio
async def test_a_step_that_wrote_no_artifact_is_sent_back_and_writes_it(
    tmp_path: Path, caplog: pytest.LogCaptureFixture
) -> None:
    session = _session(_write_on(2, tmp_path))

    with caplog.at_level(logging.WARNING):
        result = await DispatchAction().execute(_context(session, tmp_path))

    assert result.success is True
    assert session.dispatch.await_count == 2
    follow_up = session.dispatch.await_args_list[1].args[0]
    assert "You wrote no design file for slice 105." in follow_up
    assert "Decide the open point yourself and write the file." in follow_up
    assert f"End on a question only when going on needs {block_reasons_sentence()}" in follow_up
    assert result.outputs["response"] == "which name should I use\n\nwhich name should I use"
    assert any("design artifact: the agent wrote no artifact" in r.getMessage() for r in caplog.records)


@pytest.mark.asyncio
async def test_a_step_that_wrote_its_artifact_is_not_sent_back(tmp_path: Path) -> None:
    session = _session(_write_on(1, tmp_path), text="done")

    result = await DispatchAction().execute(_context(session, tmp_path))

    assert result.success is True
    session.dispatch.assert_awaited_once()


@pytest.mark.asyncio
async def test_a_step_that_never_writes_is_sent_back_only_the_bounded_number_of_times(
    tmp_path: Path,
) -> None:
    session = _session(lambda call: None)

    result = await DispatchAction().execute(_context(session, tmp_path))

    # The dispatch still succeeds: the post-condition pauses the run on the final text.
    assert result.success is True
    assert session.dispatch.await_count == 1 + MAX_ARTIFACT_REPROMPTS


@pytest.mark.asyncio
async def test_a_silent_step_is_not_sent_back(tmp_path: Path) -> None:
    session = _session(lambda call: None, text="  ")

    await DispatchAction().execute(_context(session, tmp_path))

    session.dispatch.assert_awaited_once()


@pytest.mark.asyncio
async def test_a_revise_round_that_leaves_its_document_alone_is_not_sent_back(
    tmp_path: Path,
) -> None:
    """The document may have been written earlier in the run; the post-condition decides."""
    _write_design(tmp_path)
    earlier = time.time() - 600
    os.utime(tmp_path / DESIGN, (earlier, earlier))
    session = _session(lambda call: None, text="no change needed")

    await DispatchAction().execute(_context(session, tmp_path, iteration=2))

    session.dispatch.assert_awaited_once()


@pytest.mark.asyncio
async def test_a_first_write_step_with_only_a_stale_document_is_sent_back(tmp_path: Path) -> None:
    _write_design(tmp_path)
    earlier = time.time() - 600
    os.utime(tmp_path / DESIGN, (earlier, earlier))
    session = _session(lambda call: None)

    await DispatchAction().execute(_context(session, tmp_path))

    assert session.dispatch.await_count == 2


# --- frontmatter that does not parse (#442) ---

# The shape that failed run-20261227-p5-c631a240: an unquoted ` #` in a folded value.
_BROKEN = (
    "---\ndocType: slice\nprojectState: 0.26.6 released; #424 fixed (PR 440). 389 shipped the\n"
    "  keep-or-drop judge\n---\n# design\n"
)


def _write_broken(cwd: Path) -> None:
    _write_design(cwd)
    (cwd / DESIGN).write_text(_BROKEN)


@pytest.mark.asyncio
async def test_unreadable_frontmatter_is_sent_back_with_the_parsers_error(tmp_path: Path) -> None:
    def on_dispatch(call: int) -> None:
        if call == 1:
            _write_broken(tmp_path)
        else:
            _write_design(tmp_path)

    session = _session(on_dispatch, text="done")

    result = await DispatchAction().execute(_context(session, tmp_path))

    assert result.success is True
    assert session.dispatch.await_count == 2
    follow_up = session.dispatch.await_args_list[1].args[0]
    assert DESIGN in follow_up
    assert "line 4" in follow_up  # the document's line
    assert "change nothing else" in follow_up


@pytest.mark.asyncio
async def test_unreadable_frontmatter_is_sent_back_only_once(tmp_path: Path) -> None:
    session = _session(lambda call: _write_broken(tmp_path), text="done")

    await DispatchAction().execute(_context(session, tmp_path))

    assert session.dispatch.await_count == 1 + MAX_ARTIFACT_REPROMPTS


@pytest.mark.asyncio
async def test_a_missing_artifact_then_written_with_bad_frontmatter_gets_both_follow_ups(
    tmp_path: Path,
) -> None:
    def on_dispatch(call: int) -> None:
        if call == 2:
            _write_broken(tmp_path)
        elif call == 3:
            _write_design(tmp_path)

    session = _session(on_dispatch)

    await DispatchAction().execute(_context(session, tmp_path))

    assert session.dispatch.await_count == 3
