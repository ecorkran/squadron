"""Tests for DispatchAction — SDK session dispatch path."""

from __future__ import annotations

import logging
from unittest.mock import AsyncMock, MagicMock

import pytest

from squadron.pipeline.actions.dispatch import DispatchAction
from squadron.pipeline.context_ceiling import ContextGauge
from squadron.pipeline.failure_kind import FailureKind
from squadron.pipeline.models import ActionContext
from squadron.pipeline.resolver import ResolvedModel
from squadron.pipeline.sdk_session import DispatchStalledError, SDKExecutionSession
from squadron.pipeline.step_notice import with_pipeline_step_notice
from squadron.pipeline.usage_capture import UsageCapture
from squadron.providers.errors import BudgetExhaustedError, ProviderError
from tests.pipeline.conftest import session_reply


def _make_resolver(model_id: str = "claude-haiku-4-5-20251001") -> MagicMock:
    resolver = MagicMock()
    resolver.resolve.return_value = (model_id, None)
    resolver.resolve_full.return_value = ResolvedModel(model_id, None)
    return resolver


def _make_session(response: str = "session response") -> AsyncMock:
    session = AsyncMock(spec=SDKExecutionSession)
    session.set_model = AsyncMock()
    session.dispatch = AsyncMock(return_value=session_reply(response))
    session.background_tasks_waited = 0
    session.background_tasks_stopped = 0
    session.background_shells_running = 0
    session.effort = None
    session.context_gauge = ContextGauge()
    return session


def _make_context(
    session: AsyncMock | None = None,
    params: dict[str, object] | None = None,
    model_id: str = "claude-haiku-4-5-20251001",
) -> ActionContext:
    return ActionContext(
        pipeline_name="test-pipeline",
        run_id="run-abcdef12",
        params=params or {"prompt": "do the thing"},
        step_name="design",
        step_index=0,
        prior_outputs={},
        resolver=_make_resolver(model_id),
        cf_client=MagicMock(),
        usage_capture=UsageCapture(set()),
        cwd="/tmp/test",
        sdk_session=session,
    )


@pytest.fixture
def action() -> DispatchAction:
    return DispatchAction()


# ---------------------------------------------------------------------------
# Routing
# ---------------------------------------------------------------------------


@pytest.mark.asyncio
async def test_routes_to_session_path_when_session_present(
    action: DispatchAction,
) -> None:
    session = _make_session()
    ctx = _make_context(session=session)
    result = await action.execute(ctx)
    session.dispatch.assert_called_once()
    assert result.success is True


@pytest.mark.asyncio
async def test_routes_to_agent_path_when_session_none(
    action: DispatchAction,
) -> None:
    """When sdk_session is None, the agent path is used (not session)."""
    from unittest.mock import patch

    from squadron.providers.profiles import ProviderProfile
    from tests.pipeline.actions.dispatch_helpers import make_agent_mock, make_registry

    ctx = _make_context(session=None)
    mock_agent = make_agent_mock("agent response")
    mock_registry = make_registry(mock_agent)
    sdk_profile = ProviderProfile(name="sdk", provider="sdk", api_key_env=None, description="test")

    with (
        patch(
            "squadron.pipeline.actions.dispatch.get_registry",
            return_value=mock_registry,
        ),
        patch("squadron.pipeline.actions.dispatch.get_profile", return_value=sdk_profile),
        patch("squadron.pipeline.actions.dispatch.ensure_provider_loaded"),
    ):
        result = await action.execute(ctx)

    assert result.success is True
    assert result.outputs["response"] == "agent response"


# ---------------------------------------------------------------------------
# Session path — model resolution and set_model
# ---------------------------------------------------------------------------


@pytest.mark.asyncio
async def test_session_dispatch_calls_set_model_with_resolved_id(
    action: DispatchAction,
) -> None:
    session = _make_session()
    ctx = _make_context(session=session, model_id="claude-haiku-4-5-20251001")
    await action.execute(ctx)
    session.set_model.assert_called_once_with("claude-haiku-4-5-20251001")


@pytest.mark.asyncio
async def test_session_dispatch_calls_dispatch_with_prompt(
    action: DispatchAction,
) -> None:
    session = _make_session()
    ctx = _make_context(session=session, params={"prompt": "design the slice"})
    await action.execute(ctx)
    session.dispatch.assert_called_once_with(with_pipeline_step_notice("design the slice"))


@pytest.mark.asyncio
async def test_session_dispatch_returns_action_result_with_response(
    action: DispatchAction,
) -> None:
    session = _make_session(response="the design output")
    ctx = _make_context(session=session)
    result = await action.execute(ctx)
    assert result.success is True
    assert result.outputs["response"] == "the design output"
    assert result.metadata["model"] == "claude-haiku-4-5-20251001"


@pytest.mark.asyncio
async def test_session_dispatch_uses_the_model_param(
    action: DispatchAction,
) -> None:
    session = _make_session()
    resolver = _make_resolver("claude-opus-4-6")
    ctx = ActionContext(
        pipeline_name="p",
        run_id="r",
        params={"prompt": "go", "model": "opus"},
        step_name="design",
        step_index=0,
        prior_outputs={},
        resolver=resolver,
        cf_client=MagicMock(),
        usage_capture=UsageCapture(set()),
        cwd="/tmp",
        sdk_session=session,
    )
    await action.execute(ctx)
    # _dispatch calls resolver once for routing; _dispatch_via_session calls it
    # again for the model switch — both with the same args.
    resolver.resolve.assert_any_call("opus")
    session.set_model.assert_called_once_with("claude-opus-4-6")


# ---------------------------------------------------------------------------
# Session path — error handling
# ---------------------------------------------------------------------------


@pytest.mark.asyncio
async def test_session_dispatch_failure_returns_action_result_false(
    action: DispatchAction,
) -> None:
    session = _make_session()
    session.dispatch.side_effect = ProviderError("connection dropped")
    ctx = _make_context(session=session)
    result = await action.execute(ctx)
    assert result.success is False
    assert "connection dropped" in (result.error or "")
    assert result.metadata["failure_kind"] == FailureKind.PROVIDER_ERROR.value


@pytest.mark.asyncio
async def test_set_model_failure_fails_the_step_with_one_line(
    action: DispatchAction, caplog: pytest.LogCaptureFixture
) -> None:
    """Issue 230: a rejected model switch fails the step naming step, alias and model; no traceback."""
    session = _make_session()
    session.set_model.side_effect = ProviderError(
        "could not switch to model claude-opus-5-5: Couldn't confirm model"
    )
    ctx = _make_context(session=session, params={"prompt": "go", "model": "opus"})
    with caplog.at_level(logging.ERROR):
        result = await action.execute(ctx)
    assert result.success is False
    assert result.error == (
        "model opus: could not switch to model claude-opus-5-5: Couldn't confirm model"
    )
    assert result.metadata["failure_kind"] == FailureKind.PROVIDER_ERROR.value
    session.dispatch.assert_not_called()
    assert "step design failed" in caplog.text
    assert all(record.exc_info is None for record in caplog.records)


@pytest.mark.asyncio
async def test_a_model_switch_with_no_budget_left_is_a_cost_cap_failure(action: DispatchAction) -> None:
    """The switch replaces an unusable session first, which the spent cap refuses (#488)."""
    session = _make_session()
    session.set_model.side_effect = BudgetExhaustedError("run budget $5.00 is spent")

    result = await action.execute(_make_context(session=session))

    assert result.success is False
    assert result.metadata["failure_kind"] == FailureKind.COST_CAP.value


@pytest.mark.asyncio
async def test_session_dispatch_cli_error_response_returns_failure(
    action: DispatchAction,
) -> None:
    """CLI API errors surfaced as text (e.g. '500 Internal Server Error') must
    not be treated as successful dispatch — executor uses result.success for
    flow control and must not proceed to review/checkpoint on a failed call."""
    error_text = (
        'API Error: 500 {"type":"error","error":{"type":"api_error","message":"Internal server error"}}'
    )
    session = _make_session(response=error_text)
    ctx = _make_context(session=session)
    result = await action.execute(ctx)
    assert result.success is False
    assert result.error == error_text
    assert result.outputs["response"] == error_text


# ---------------------------------------------------------------------------
# SDK is_error path (T11)
# ---------------------------------------------------------------------------


@pytest.mark.asyncio
async def test_sdk_session_is_error_message_fails_action(
    action: DispatchAction,
) -> None:
    """SDKExecutionSession.dispatch raising ProviderAPIError returns success=False."""
    from squadron.providers.errors import ProviderAPIError

    session = _make_session()
    session.dispatch.side_effect = ProviderAPIError(
        "SDK reported is_error=True: error_during_generation"
    )
    ctx = _make_context(session=session)

    result = await action.execute(ctx)

    assert result.success is False
    assert result.error is not None
    assert "is_error" in result.error or "error_during_generation" in result.error


@pytest.mark.asyncio
async def test_no_artifact_written_on_sdk_error(
    action: DispatchAction,
) -> None:
    """On SDK error, outputs is empty and error is set — no artifact written."""
    from squadron.providers.errors import ProviderAPIError

    session = _make_session()
    session.dispatch.side_effect = ProviderAPIError(
        "SDK reported is_error=True: error_during_generation"
    )
    ctx = _make_context(session=session)

    result = await action.execute(ctx)

    assert result.success is False
    assert result.error is not None
    # outputs should be empty dict (no artifact written)
    assert result.outputs == {}


@pytest.mark.asyncio
async def test_session_dispatch_records_background_task_counts(action: DispatchAction) -> None:
    session = _make_session()
    session.background_tasks_waited = 2
    session.background_tasks_stopped = 0
    session.background_shells_running = 1

    result = await action.execute(_make_context(session=session))

    assert result.success is True
    assert result.metadata["background_tasks_waited"] == 2
    assert result.metadata["background_tasks_stopped"] == 0
    assert result.metadata["background_shells_running"] == 1


@pytest.mark.asyncio
async def test_session_path_rejects_step_system_prompt(action: DispatchAction) -> None:
    session = _make_session()
    ctx = _make_context(session=session, params={"prompt": "p", "system_prompt": "Be terse."})

    result = await action.execute(ctx)

    assert result.success is False
    assert "declares 'system_prompt'" in (result.error or "")
    assert "fixed at connect time" in (result.error or "")
    session.set_model.assert_not_called()
    session.dispatch.assert_not_called()


@pytest.mark.asyncio
@pytest.mark.parametrize(("seeded", "mode"), [(False, "preset"), (True, "preset+append")])
async def test_session_dispatch_records_prompt_and_settings(
    action: DispatchAction, seeded: bool, mode: str
) -> None:
    session = _make_session()
    session.seeded = seeded
    session.setting_sources = ["project"]
    session.auto_memory = True

    result = await action.execute(_make_context(session=session))

    assert result.metadata["system_prompt_mode"] == mode
    assert result.metadata["setting_sources"] == "project"
    assert result.metadata["auto_memory"] is True


@pytest.mark.asyncio
async def test_session_dispatch_records_sdk_native_project_rules(action: DispatchAction) -> None:
    """Slice 935 D4: the session loads project files itself; its record says so."""
    result = await action.execute(_make_context(session=_make_session()))

    assert result.metadata["project_rules"] == {"conventions": "sdk-native"}


@pytest.mark.asyncio
@pytest.mark.parametrize("usable", [True, False])
async def test_stalled_dispatch_fails_step_with_warning_and_no_traceback(
    action: DispatchAction, caplog: pytest.LogCaptureFixture, usable: bool
) -> None:
    session = _make_session()
    session.dispatch.side_effect = DispatchStalledError(1800, session_usable=usable)
    ctx = _make_context(session=session)

    with caplog.at_level(logging.WARNING, logger="squadron.pipeline.actions.dispatch"):
        result = await action.execute(ctx)

    assert result.success is False
    assert result.error == "dispatch stalled: no output for 1800s; turn interrupted"
    assert result.metadata["stalled"] is True
    assert result.metadata["failure_kind"] == FailureKind.STALL.value
    assert result.metadata["session_usable"] is usable
    assert "prompt" in result.metadata
    records = [r for r in caplog.records if r.levelno >= logging.WARNING]
    assert len(records) == 1
    assert records[0].levelno == logging.WARNING
    assert records[0].exc_info is None


@pytest.mark.asyncio
async def test_provider_error_fails_step_with_one_error_line_and_no_traceback(
    action: DispatchAction, caplog: pytest.LogCaptureFixture
) -> None:
    session = _make_session()
    session.dispatch.side_effect = ProviderError("SDK session unusable: reconnect failed")
    ctx = _make_context(session=session)

    with caplog.at_level(logging.ERROR, logger="squadron.pipeline.actions.dispatch"):
        result = await action.execute(ctx)

    assert result.success is False
    assert result.error == "SDK session unusable: reconnect failed"
    errors = [r for r in caplog.records if r.levelno >= logging.ERROR]
    assert len(errors) == 1
    assert errors[0].exc_info is None


@pytest.mark.asyncio
async def test_successful_dispatch_records_prompt_identity(action: DispatchAction) -> None:
    ctx = _make_context(session=_make_session(), params={"prompt": "do the thing"})

    result = await action.execute(ctx)

    prompt = result.metadata["prompt"]
    assert isinstance(prompt, dict)
    assert prompt["source"] == "explicit"  # type: ignore[index]
    assert set(prompt) == {  # type: ignore[arg-type]
        "sha256",
        "source",
        "squadron_version",
        "cf_version",
        "guide_version",
    }


@pytest.mark.asyncio
async def test_a_usage_limit_stamps_its_kind_and_reset_time(action: DispatchAction) -> None:
    """Issue 248: the executor pauses on this kind; the reset time rides the result."""
    from squadron.pipeline.failure_kind import USAGE_LIMIT_RESETS_AT_KEY
    from squadron.providers.sdk.rate_limit import UsageLimitReached

    session = _make_session()
    session.dispatch.side_effect = UsageLimitReached("five_hour", 1792547400)
    result = await action.execute(_make_context(session=session))

    assert result.success is False
    assert result.metadata["failure_kind"] == FailureKind.USAGE_LIMIT.value
    assert result.metadata[USAGE_LIMIT_RESETS_AT_KEY] == 1792547400
    assert result.error == "usage limit reached (five_hour); resets at 2026-10-21T01:50+00:00"
