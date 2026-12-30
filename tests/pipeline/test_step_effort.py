"""The effort a step asks for, as its action reads it (slice 958 Task 6)."""

from __future__ import annotations

import logging
from pathlib import Path
from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from squadron.core.models import AgentConfig, Effort
from squadron.models.aliases import EffortRefusedError
from squadron.pipeline.actions.dispatch import DispatchAction
from squadron.pipeline.actions.review import ReviewAction
from squadron.pipeline.actions.summary import SummaryAction
from squadron.pipeline.context_ceiling import ContextGauge
from squadron.pipeline.models import ActionContext, ActionResult
from squadron.pipeline.resolver import ModelResolver
from squadron.pipeline.sdk_session import SDKExecutionSession
from squadron.pipeline.step_effort import EFFORT_KEY, STEP_EFFORT_KEY, asked_effort
from squadron.pipeline.usage_capture import EFFORT_SENT_KEY
from squadron.review.models import ReviewResult, Verdict
from squadron.review.templates import ReviewTemplate
from tests.pipeline.actions.dispatch_helpers import (
    DISPATCH_MODULE,
    make_agent_mock,
    make_context,
    make_registry,
)
from tests.pipeline.conftest import session_reply

REVIEW_MODULE = "squadron.pipeline.actions.review"
SUMMARY_MODULE = "squadron.pipeline.actions.summary"
SONNET_REFUSAL = "does not take effort 'none'; it takes low, medium, high, xhigh"


@pytest.mark.parametrize("config", [{}, {EFFORT_KEY: None}, {EFFORT_KEY: ""}])
def test_no_level_is_asked(config: dict[str, object]) -> None:
    assert asked_effort(config, EFFORT_KEY) is None


@pytest.mark.parametrize("level", list(Effort))
def test_each_level_is_read(level: Effort) -> None:
    assert asked_effort({EFFORT_KEY: level.value}, EFFORT_KEY) is level


@pytest.mark.parametrize("raw", ["hgh", 3, True, ["low"]])
def test_anything_else_is_refused(raw: object) -> None:
    with pytest.raises(EffortRefusedError) as refused:
        asked_effort({EFFORT_KEY: raw}, EFFORT_KEY)
    assert str(refused.value) == f"unknown effort '{raw}'; valid: none, low, medium, high, xhigh"


def _context(
    params: dict[str, object], session: AsyncMock | None = None, **resolver: str
) -> ActionContext:
    return make_context(
        params={"prompt": "p", **params},
        resolver=ModelResolver(**resolver),  # type: ignore[arg-type]
        sdk_session=session,
        step_name="work",
    )


def _session(effort: Effort | None) -> AsyncMock:
    session = AsyncMock(spec=SDKExecutionSession)
    session.dispatch = AsyncMock(return_value=session_reply("done"))
    session.capture_summary = AsyncMock(return_value=session_reply("summary"))
    session.background_tasks_waited = 0
    session.background_tasks_stopped = 0
    session.background_shells_running = 0
    session.current_model = "claude-sonnet-5-6"
    session.effort = effort
    session.context_gauge = ContextGauge()
    return session


async def _dispatched(context: ActionContext) -> tuple[ActionResult, AgentConfig | None]:
    registry = make_registry(make_agent_mock("done"))
    with patch(f"{DISPATCH_MODULE}.get_registry", return_value=registry):
        result = await DispatchAction().execute(context)
    return result, registry.spawn.call_args[0][0] if registry.spawn.called else None


async def _reviewed(
    context: ActionContext, template_model: str | None = None
) -> tuple[ActionResult, AsyncMock]:
    template = MagicMock(spec=ReviewTemplate)
    template.configure_mock(
        name="slice",
        required_inputs=[],
        optional_inputs=[],
        judge=None,
        is_judge=False,
        model=template_model,
        profile=None,
    )
    reply = ReviewResult(Verdict.PASS, [], "## Summary\nPASS\n", "slice", {})
    with (
        patch(f"{REVIEW_MODULE}.load_all_templates"),
        patch(f"{REVIEW_MODULE}.get_template", return_value=template),
        patch(f"{REVIEW_MODULE}.save_review_result", return_value=Path("/tmp/review.md")),
        patch(f"{REVIEW_MODULE}.run_review_with_profile", AsyncMock(return_value=reply)) as call,
    ):
        return await ReviewAction().execute(context), call


async def _summarized(context: ActionContext) -> tuple[ActionResult, AsyncMock]:
    with patch(
        f"{SUMMARY_MODULE}.capture_summary_via_profile_with_telemetry",
        AsyncMock(return_value=("text", {})),
    ) as call:
        return await SummaryAction().execute(context), call


def _failed_quietly(result: ActionResult, message: str, caplog: pytest.LogCaptureFixture) -> None:
    assert result.success is False
    assert message in (result.error or "")
    assert not [record for record in caplog.records if record.exc_info]


# --- the level reaches the call ---


@pytest.mark.asyncio
@pytest.mark.parametrize(("asked", "sent"), [("low", Effort.low), (None, Effort.medium)])
async def test_one_shot_dispatch_runs_at_the_asked_level(asked: str | None, sent: Effort) -> None:
    result, config = await _dispatched(_context({"model": "neon-medium", STEP_EFFORT_KEY: asked}))

    assert result.success, result.error
    assert config is not None and config.effort is sent


@pytest.mark.asyncio
@pytest.mark.parametrize(("asked", "sent"), [("low", Effort.low), (None, Effort.medium)])
async def test_one_shot_summary_runs_at_the_asked_level(asked: str | None, sent: Effort) -> None:
    result, call = await _summarized(_context({"model": "neon-medium", STEP_EFFORT_KEY: asked}))

    assert result.success, result.error
    assert call.await_args is not None and call.await_args.kwargs["effort"] is sent


@pytest.mark.asyncio
@pytest.mark.parametrize(("asked", "sent"), [("low", Effort.low), (None, Effort.xhigh)])
@pytest.mark.parametrize("named_by", ["step", "template"])
async def test_a_review_runs_at_the_asked_level(asked: str | None, sent: Effort, named_by: str) -> None:
    """With no model on the step, the default reviewer gets the level too."""
    params: dict[str, object] = {"template": "slice", STEP_EFFORT_KEY: asked}
    if named_by == "step":
        params["model"] = "haiku-xhigh"
    template_model = "haiku-xhigh" if named_by == "template" else None

    result, call = await _reviewed(_context(params), template_model)

    assert result.success, result.error
    assert call.await_args is not None and call.await_args.kwargs["effort"] is sent


@pytest.mark.asyncio
async def test_the_level_reaches_a_recipe() -> None:
    params: dict[str, object] = {"template": "slice", "model": "haiku", STEP_EFFORT_KEY: "low"}
    with patch(f"{REVIEW_MODULE}.resolve_review_model_ref", return_value=None) as classify:
        await _reviewed(_context(params))
        assert classify.call_args.kwargs["effort"] is Effort.low

        await _reviewed(_context({"template": "slice", "model": "haiku"}))
        assert "effort" not in classify.call_args.kwargs


# --- the shared session ---


@pytest.mark.asyncio
@pytest.mark.parametrize("opened", [Effort.high, None])
async def test_a_dispatch_at_another_level_than_its_session_fails_before_the_call(
    opened: Effort | None, caplog: pytest.LogCaptureFixture
) -> None:
    session = _session(opened)

    result, _ = await _dispatched(_context({"model": "sonnet", STEP_EFFORT_KEY: "low"}, session))

    _failed_quietly(result, "step 'work' asks for effort low", caplog)
    assert ("at effort high" if opened else "without an effort") in (result.error or "")
    session.set_model.assert_not_called()
    session.dispatch.assert_not_called()


@pytest.mark.asyncio
@pytest.mark.parametrize("model", ["sonnet", None])
async def test_a_summary_at_another_level_than_its_session_fails_before_the_call(
    model: str | None, caplog: pytest.LogCaptureFixture
) -> None:
    session = _session(Effort.high)

    result, _ = await _summarized(_context({"model": model, STEP_EFFORT_KEY: "low"}, session))

    _failed_quietly(result, "asks for effort low", caplog)
    session.capture_summary.assert_not_called()


@pytest.mark.asyncio
@pytest.mark.parametrize("kind", ["dispatch", "summary"])
async def test_the_session_level_itself_runs_without_a_warning(
    kind: str, caplog: pytest.LogCaptureFixture
) -> None:
    context = _context({"model": "opus-high", STEP_EFFORT_KEY: "low"}, _session(Effort.low))
    with caplog.at_level(logging.WARNING):
        result, _ = await (_dispatched(context) if kind == "dispatch" else _summarized(context))

    assert result.success, result.error
    assert result.metadata[EFFORT_SENT_KEY] == "low"
    assert "effort is fixed when the session opens" not in caplog.text


@pytest.mark.asyncio
async def test_a_no_tools_dispatch_runs_at_its_own_level_beside_a_session() -> None:
    session = _session(Effort.high)
    params: dict[str, object] = {"model": "sonnet", "allowed_tools": [], STEP_EFFORT_KEY: "low"}

    result, config = await _dispatched(_context(params, session))

    assert result.success, result.error
    assert config is not None and config.effort is Effort.low
    session.dispatch.assert_not_called()


# --- refusals ---


@pytest.mark.asyncio
@pytest.mark.parametrize("kind", ["dispatch", "review", "summary"])
@pytest.mark.parametrize(
    ("asked", "message"), [("none", SONNET_REFUSAL), ("hgh", "unknown effort 'hgh'")]
)
async def test_a_refused_level_fails_the_step_with_its_reason(
    kind: str, asked: str, message: str, caplog: pytest.LogCaptureFixture
) -> None:
    session = None if kind == "review" else _session(None)
    context = _context({"model": "sonnet", "template": "default", STEP_EFFORT_KEY: asked}, session)
    match kind:
        case "dispatch":
            result, call = await _dispatched(context)
            assert call is None
        case "review":
            result, called = await _reviewed(context)
            called.assert_not_called()
        case _:
            result, called = await _summarized(context)
            called.assert_not_called()

    _failed_quietly(result, message, caplog)


@pytest.mark.asyncio
async def test_a_refused_review_model_is_not_replaced_by_the_default_reviewer(
    caplog: pytest.LogCaptureFixture,
) -> None:
    context = _context({"template": "slice", "model": "gemma4", STEP_EFFORT_KEY: "low"})

    result, call = await _reviewed(context, template_model="haiku")

    _failed_quietly(result, "squadron does not know which effort levels gemma4", caplog)
    call.assert_not_called()
