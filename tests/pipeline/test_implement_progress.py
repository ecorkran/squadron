"""An implement dispatch is held to its task file (issue #293)."""

from __future__ import annotations

import dataclasses
import logging
import subprocess
from collections.abc import Awaitable, Callable
from pathlib import Path
from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from squadron.core.usage import RunTelemetry
from squadron.integrations.context_forge import ProjectInfo, SliceEntry, TaskEntry
from squadron.pipeline.actions.dispatch import DispatchAction
from squadron.pipeline.context_ceiling import ContextGauge, ContextLimits, RotationCause
from squadron.pipeline.failure_kind import (
    AGENT_QUESTION_KEY,
    AGENT_REPLY_KEY,
    FAILURE_KIND_KEY,
    FailureKind,
    pauses_run,
)
from squadron.pipeline.implement_progress import (
    BLOCKED_RULES,
    CONTINUATION_RULES,
    MAX_STALLED_CONTINUATIONS,
    UNCOMMITTED_WORK_NOTICE,
    TaskProgress,
    continuation_prompt,
    continue_until_finished,
    implement_slice_index,
    read_task_progress,
)
from squadron.pipeline.models import ActionContext
from squadron.pipeline.resolver import ResolvedModel
from squadron.pipeline.sdk_session import SDKExecutionSession
from squadron.pipeline.sdk_turns import SessionReply
from squadron.pipeline.step_notice import PIPELINE_STEP_NOTICE, with_pipeline_step_notice
from squadron.pipeline.steps import StepTypeName
from squadron.pipeline.steps.phase import RULES_STEP_PARAM
from squadron.pipeline.usage_capture import UsageCapture
from squadron.providers.errors import ProviderError
from tests.pipeline.conftest import session_reply

SLICE = 105
TASKS = "project-documents/user/tasks/105-tasks.stub.md"
_LOGGER = "squadron.pipeline.implement_progress"


def _cf() -> MagicMock:
    client = MagicMock()
    client.list_slices.return_value = [
        SliceEntry(
            index=SLICE,
            name="Stub",
            design_file="project-documents/user/slices/105-slice.stub.md",
            status="in_progress",
            retroactive=False,
        )
    ]
    client.list_tasks.return_value = [TaskEntry(index=SLICE, files=["105-tasks.stub.md"])]
    client.get_project.return_value = ProjectInfo(
        arch_file="a.md", slice_plan="p", phase="Phase 6", slice=str(SLICE), name="squadron"
    )
    return client


def _write(cwd: Path, *lines: str) -> None:
    path = cwd / TASKS
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("---\ndocType: tasks\n---\n# tasks\n\n" + "\n".join(lines) + "\n")


def _check_off_first_item(cwd: Path) -> None:
    path = cwd / TASKS
    path.write_text(path.read_text().replace("- [ ]", "- [x]", 1))


def _session(on_dispatch: Callable[[], None]) -> AsyncMock:
    """A session whose every dispatch runs ``on_dispatch`` and costs one turn."""
    session = AsyncMock(spec=SDKExecutionSession)

    async def dispatch(prompt: str) -> SessionReply:
        on_dispatch()
        return SessionReply(text=f"reply to {prompt[:10]}", telemetry=RunTelemetry(turns=1))

    session.dispatch = AsyncMock(side_effect=dispatch)
    return session


def _first_reply() -> SessionReply:
    return SessionReply(text="first", telemetry=RunTelemetry(turns=3))


# ---------------------------------------------------------------------------
# read_task_progress
# ---------------------------------------------------------------------------


def test_progress_lists_unchecked_items_and_blocked_markers(tmp_path: Path) -> None:
    _write(tmp_path, "- [x] 1.1 done", "- [ ] 1.2 open", "> BLOCKED: spend: needs the PM")

    progress = read_task_progress(_cf(), SLICE, str(tmp_path))

    assert progress.unchecked == ("1.2 open",)
    assert progress.blocked == ("spend: needs the PM",)
    assert progress.needs_continuation is False


def test_a_marker_naming_no_pm_reason_is_unfounded_and_continues(tmp_path: Path) -> None:
    _write(tmp_path, "- [x] 1.1 done", "> BLOCKED: the branch ref looks odd")

    progress = read_task_progress(_cf(), SLICE, str(tmp_path))

    assert progress.blocked == ()
    assert progress.unfounded == ("the branch ref looks odd",)
    assert progress.needs_continuation is True
    assert "the branch ref looks odd" in continuation_prompt(progress)


def test_progress_of_a_finished_file_needs_nothing(tmp_path: Path) -> None:
    _write(tmp_path, "- [x] 1.1 done")

    progress = read_task_progress(_cf(), SLICE, str(tmp_path))

    assert progress == TaskProgress(unchecked=(), blocked=())
    assert progress.needs_continuation is False


def test_progress_fails_on_an_unreadable_task_file(tmp_path: Path) -> None:
    with pytest.raises(FileNotFoundError):
        read_task_progress(_cf(), SLICE, str(tmp_path))


@pytest.mark.parametrize(
    ("params", "expected"),
    [
        ({RULES_STEP_PARAM: StepTypeName.IMPLEMENT, "slice": "105"}, SLICE),
        ({RULES_STEP_PARAM: StepTypeName.IMPLEMENT}, None),
        ({RULES_STEP_PARAM: StepTypeName.DESIGN, "slice": "105"}, None),
        ({"slice": "105"}, None),
    ],
)
def test_only_a_slice_implement_dispatch_is_held_to_its_tasks(
    params: dict[str, object], expected: int | None
) -> None:
    assert implement_slice_index(params) == expected


# ---------------------------------------------------------------------------
# continue_until_finished
# ---------------------------------------------------------------------------


@pytest.mark.asyncio
async def test_a_session_that_finishes_after_one_continuation_returns_combined_reply(
    tmp_path: Path, caplog: pytest.LogCaptureFixture
) -> None:
    _write(tmp_path, "- [ ] 1.1 open")
    session = _session(lambda: _check_off_first_item(tmp_path))

    def read() -> TaskProgress:
        return read_task_progress(_cf(), SLICE, str(tmp_path))

    with caplog.at_level(logging.WARNING, logger=_LOGGER):
        reply, progress = await continue_until_finished(session.dispatch, _first_reply(), read)

    session.dispatch.assert_awaited_once()
    assert "1 unchecked item(s)" in session.dispatch.await_args.args[0]
    assert progress.unchecked == ()
    assert reply.text.startswith("first\n\nreply to ")
    assert reply.telemetry.turns == 4
    assert any("1 unchecked task item(s)" in r.getMessage() for r in caplog.records)


@pytest.mark.asyncio
async def test_progress_each_round_keeps_the_session_going_past_the_stall_bound(
    tmp_path: Path,
) -> None:
    items = [f"- [ ] 1.{n} open" for n in range(MAX_STALLED_CONTINUATIONS + 2)]
    _write(tmp_path, *items)
    session = _session(lambda: _check_off_first_item(tmp_path))

    _, progress = await continue_until_finished(
        session.dispatch, _first_reply(), lambda: read_task_progress(_cf(), SLICE, str(tmp_path))
    )

    assert progress.unchecked == ()
    assert session.dispatch.await_count == len(items)


@pytest.mark.asyncio
async def test_a_session_that_checks_nothing_off_stops_after_the_stall_bound(
    tmp_path: Path,
) -> None:
    _write(tmp_path, "- [ ] 1.1 open")
    session = _session(lambda: None)

    reply, progress = await continue_until_finished(
        session.dispatch, _first_reply(), lambda: read_task_progress(_cf(), SLICE, str(tmp_path))
    )

    assert session.dispatch.await_count == MAX_STALLED_CONTINUATIONS
    assert progress.unchecked == ("1.1 open",)
    assert progress.needs_continuation is True
    assert reply.telemetry.turns == 3 + MAX_STALLED_CONTINUATIONS


@pytest.mark.asyncio
async def test_a_blocked_marker_ends_the_loop_without_a_continuation(tmp_path: Path) -> None:
    _write(tmp_path, "- [ ] 1.1 open", "BLOCKED: credentials: waiting on the PM")
    session = _session(lambda: None)

    _, progress = await continue_until_finished(
        session.dispatch, _first_reply(), lambda: read_task_progress(_cf(), SLICE, str(tmp_path))
    )

    session.dispatch.assert_not_awaited()
    assert progress.blocked == ("credentials: waiting on the PM",)


@pytest.mark.asyncio
async def test_a_provider_error_in_a_continuation_carries_every_rounds_spend(
    tmp_path: Path,
) -> None:
    _write(tmp_path, "- [ ] 1.1 open")
    session = AsyncMock(spec=SDKExecutionSession)
    failure = ProviderError("boom")
    failure.telemetry = RunTelemetry(turns=2)
    session.dispatch = AsyncMock(side_effect=failure)

    with pytest.raises(ProviderError) as raised:
        await continue_until_finished(
            session.dispatch, _first_reply(), lambda: read_task_progress(_cf(), SLICE, str(tmp_path))
        )

    assert raised.value.telemetry is not None
    assert raised.value.telemetry.turns == 5


def test_the_continuation_prompt_forbids_waiting_on_a_background_agent() -> None:
    prompt = continuation_prompt(TaskProgress(unchecked=("1.1 open",), blocked=()))

    assert "1.1 open" in prompt
    assert "never in the background" in prompt
    assert "BLOCKED:" in prompt


# ---------------------------------------------------------------------------
# DispatchAction on the SDK session path
# ---------------------------------------------------------------------------


def _implement_context(session: AsyncMock, cwd: Path) -> ActionContext:
    resolver = MagicMock()
    resolver.resolve.return_value = ("claude-sonnet-4-5", None)
    resolver.resolve_full.return_value = ResolvedModel("claude-sonnet-4-5", None)
    session.set_model = AsyncMock()
    session.effort = None
    session.background_tasks_waited = 0
    session.background_tasks_stopped = 0
    session.background_shells_running = 0
    session.context_gauge = ContextGauge()
    return ActionContext(
        pipeline_name="p",
        run_id="run-1",
        params={
            "prompt": "implement it",
            "slice": str(SLICE),
            RULES_STEP_PARAM: StepTypeName.IMPLEMENT,
        },
        step_name="implement-1",
        step_index=1,
        prior_outputs={},
        resolver=resolver,
        cf_client=_cf(),
        cwd=str(cwd),
        usage_capture=UsageCapture(set()),
        sdk_session=session,
    )


@pytest.mark.asyncio
async def test_implement_dispatch_continues_until_the_task_file_is_done(tmp_path: Path) -> None:
    _write(tmp_path, "- [ ] 1.1 open")
    session = _session(lambda: _check_off_first_item(tmp_path))
    session.dispatch.side_effect = _first_call_is_inert(session.dispatch.side_effect)

    result = await DispatchAction().execute(_implement_context(session, tmp_path))

    assert result.success is True
    assert session.dispatch.await_count == 2
    assert str(result.outputs["response"]).startswith("reply to implement it\n\nreply to ")


@pytest.mark.asyncio
async def test_implement_dispatch_fails_when_items_stay_unchecked(
    tmp_path: Path, caplog: pytest.LogCaptureFixture
) -> None:
    _write(tmp_path, "- [ ] 1.1 open")
    session = _session(lambda: None)

    with caplog.at_level(logging.WARNING):
        result = await DispatchAction().execute(_implement_context(session, tmp_path))

    assert result.success is False
    assert result.metadata[FAILURE_KIND_KEY] == FailureKind.UNFINISHED_TASKS.value
    # #406: the run pauses with the agent's last words as the question, no "?" needed.
    assert pauses_run(result.metadata)
    assert f"reply to {PIPELINE_STEP_NOTICE[:10]}" in str(result.metadata[AGENT_QUESTION_KEY])
    assert "1 unchecked task item(s)" in (result.error or "")
    assert "1.1 open" in (result.error or "")
    assert any(
        r.levelno >= logging.WARNING and "unchecked task item(s)" in r.getMessage()
        for r in caplog.records
    )


@pytest.mark.asyncio
async def test_implement_dispatch_with_a_blocked_marker_is_left_to_the_hand_off(
    tmp_path: Path,
) -> None:
    _write(tmp_path, "- [ ] 1.1 open", "BLOCKED: credentials: waiting on the PM")
    session = _session(lambda: None)

    result = await DispatchAction().execute(_implement_context(session, tmp_path))

    assert result.success is True
    session.dispatch.assert_awaited_once()


@pytest.mark.asyncio
@pytest.mark.parametrize(("task_line", "pauses"), [("- [ ] 1.1 open", True), ("- [x] 1.1 done", False)])
async def test_a_one_shot_implement_dispatch_pauses_on_unchecked_items(
    tmp_path: Path, task_line: str, pauses: bool
) -> None:
    """#406: with no session to send back, unchecked items pause the run at implement."""
    _write(tmp_path, task_line)
    context = dataclasses.replace(
        _implement_context(_session(lambda: None), tmp_path), sdk_session=None
    )
    reply = AsyncMock(return_value=("Did part one and stopped.", {}))

    with patch.object(DispatchAction, "_one_shot", reply):
        result = await DispatchAction().execute(context)

    assert result.success is not pauses
    if pauses:
        assert result.metadata[FAILURE_KIND_KEY] == FailureKind.UNFINISHED_TASKS.value
        assert result.metadata[AGENT_QUESTION_KEY] == "Did part one and stopped."
        assert result.metadata[AGENT_REPLY_KEY] == "Did part one and stopped."
        assert "continuations" not in (result.error or "")


def _first_call_is_inert(
    later: Callable[[str], Awaitable[SessionReply]],
) -> Callable[[str], Awaitable[SessionReply]]:
    """A dispatch whose first call replies and touches nothing; later calls run ``later``."""
    calls = 0

    async def dispatch(prompt: str) -> SessionReply:
        nonlocal calls
        calls += 1
        if calls == 1:
            return session_reply("reply to implement it")
        return await later(prompt)

    return dispatch


@pytest.mark.asyncio
async def test_an_unfinished_implement_failure_carries_the_context_block(tmp_path: Path) -> None:
    _write(tmp_path, "- [ ] 1.1 open")
    session = _session(lambda: None)

    result = await DispatchAction().execute(_implement_context(session, tmp_path))

    assert result.metadata[FAILURE_KIND_KEY] == FailureKind.UNFINISHED_TASKS.value
    assert result.metadata["context"]["rotations"] == 0


@pytest.mark.asyncio
async def test_a_rotation_during_a_continuation_sends_it_to_the_fresh_session(
    tmp_path: Path,
) -> None:
    """The continuation's rules are not in the task file, so they must reach the new session."""
    _write(tmp_path, "- [ ] 1.1 open")
    session = AsyncMock(spec=SDKExecutionSession)
    prompts: list[str] = []

    async def dispatch(prompt: str) -> SessionReply:
        prompts.append(prompt)
        stopped = len(prompts) == 2  # the continuation is the dispatch stopped for context
        if stopped:
            gauge = session.context_gauge
            gauge.limits, gauge.first_tokens = ContextLimits(200, 500, 0.8), 100
            gauge.stopped, gauge.stop_cause = True, RotationCause.COMMIT
        if len(prompts) == 3:
            _check_off_first_item(tmp_path)  # the fresh session finishes the work
        return SessionReply(text="ok", telemetry=RunTelemetry(turns=1), ceiling_reached=stopped)

    session.dispatch = AsyncMock(side_effect=dispatch)
    session.capture_summary = AsyncMock(
        return_value=SessionReply(text="summary", telemetry=RunTelemetry(turns=1))
    )
    session.seed_context = AsyncMock()
    context = _implement_context(session, tmp_path)

    result = await DispatchAction().execute(context)

    assert result.success is True
    assert len(prompts) == 3
    assert "1 unchecked item(s); first: 1.1 open" in prompts[1]
    rotated = prompts[2]
    assert "implement it" in rotated  # the step prompt
    assert rotated.endswith(CONTINUATION_RULES)  # then the continuation's rules
    # The count and first items were read before the rotation and are stale after it.
    assert "unchecked item(s)" not in rotated
    assert "1.1 open" not in rotated
    assert result.metadata["context"]["rotations"] == 1


@pytest.mark.asyncio
async def test_the_implement_prompt_ends_with_the_blocked_rules(tmp_path: Path) -> None:
    """#410 ask 1: the agent is told what BLOCKED is for before it starts."""
    _write(tmp_path, "- [x] 1.1 done")
    session = _session(lambda: None)

    await DispatchAction().execute(_implement_context(session, tmp_path))

    sent = str(session.dispatch.await_args_list[0].args[0])
    assert sent.startswith(with_pipeline_step_notice("implement it"))
    assert sent.endswith(BLOCKED_RULES)


# ---------------------------------------------------------------------------
# Uncommitted work from an earlier attempt (#399)
# ---------------------------------------------------------------------------


def _commit_all(cwd: Path) -> None:
    """Make *cwd* a repository whose tree is clean."""
    identity = ["-c", "user.name=t", "-c", "user.email=t@example.com"]
    for args in (["init", "-q"], ["add", "-A"], [*identity, "commit", "-qm", "start"]):
        subprocess.run(["git", *args], cwd=cwd, check=True, capture_output=True)


def _sent(session: AsyncMock, dispatch: int = 0) -> str:
    return str(session.dispatch.await_args_list[dispatch].args[0])


@pytest.mark.asyncio
async def test_a_rerun_is_told_about_the_failed_attempts_uncommitted_work(tmp_path: Path) -> None:
    _write(tmp_path, "- [x] 1.1 done")
    _commit_all(tmp_path)

    def write_then_fail() -> None:
        (tmp_path / "half_done.py").write_text("x = 1\n")
        raise ProviderError("the provider went away")

    failing = _session(write_then_fail)
    failed = await DispatchAction().execute(_implement_context(failing, tmp_path))
    rerun = _session(lambda: None)
    await DispatchAction().execute(_implement_context(rerun, tmp_path))

    assert failed.success is False
    assert UNCOMMITTED_WORK_NOTICE not in _sent(failing)  # the first attempt began clean
    expected = with_pipeline_step_notice(f"{UNCOMMITTED_WORK_NOTICE}\n\nimplement it")
    assert _sent(rerun).startswith(expected)
    assert _sent(rerun).endswith(BLOCKED_RULES)


@pytest.mark.asyncio
async def test_another_steps_dispatch_is_not_told_about_uncommitted_work(tmp_path: Path) -> None:
    """A revise round's tree holds the round's own changes; the notice is the implementer's."""
    _write(tmp_path, "- [x] 1.1 done")
    _commit_all(tmp_path)
    (tmp_path / "changed.py").write_text("x = 1\n")
    session = _session(lambda: None)
    context = _implement_context(session, tmp_path)
    del context.params[RULES_STEP_PARAM]

    await DispatchAction().execute(context)

    assert UNCOMMITTED_WORK_NOTICE not in _sent(session)


@pytest.mark.asyncio
async def test_an_unreadable_tree_warns_and_still_dispatches(
    tmp_path: Path, caplog: pytest.LogCaptureFixture
) -> None:
    _write(tmp_path, "- [x] 1.1 done")  # not a git repository
    session = _session(lambda: None)

    with caplog.at_level(logging.WARNING, logger=_LOGGER):
        result = await DispatchAction().execute(_implement_context(session, tmp_path))

    assert result.success is True
    assert UNCOMMITTED_WORK_NOTICE not in _sent(session)
    assert "cannot tell whether the working tree is clean" in caplog.text
