"""Tests for CompactAction — true-CLI rotate and prompt-only /compact dispatch."""

from __future__ import annotations

import asyncio
import logging
from collections.abc import AsyncIterator
from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from squadron.core.models import Effort
from squadron.models.aliases import resolve_model_alias
from squadron.pipeline.actions.compact import CompactAction
from squadron.pipeline.models import ActionContext
from squadron.pipeline.resolver import ModelResolver
from squadron.pipeline.usage_capture import EFFORT_SENT_KEY, UsageCapture, UsageCaptureMissingError
from tests.pipeline.conftest import session_reply

_SDK = "claude_agent_sdk"


@pytest.fixture
def action() -> CompactAction:
    return CompactAction()


def _make_context(
    sdk_session: object = None,
    params: dict[str, object] | None = None,
) -> ActionContext:
    return ActionContext(
        pipeline_name="test-pipeline",
        run_id="run-abc123",
        params=params or {},
        step_name="compact-step",
        step_index=1,
        prior_outputs={},
        resolver=ModelResolver(),
        cf_client=MagicMock(),
        cwd="/tmp",
        sdk_session=sdk_session,
        usage_capture=UsageCapture(set()),
    )


# ---------------------------------------------------------------------------
# action_type and validate
# ---------------------------------------------------------------------------


def test_action_type(action: CompactAction) -> None:
    assert action.action_type == "compact"


def test_validate_no_params(action: CompactAction) -> None:
    assert action.validate({}) == []


def test_validate_instructions_string(action: CompactAction) -> None:
    assert action.validate({"instructions": "keep recent work verbatim"}) == []


def test_validate_instructions_non_string(action: CompactAction) -> None:
    errors = action.validate({"instructions": 42})
    assert len(errors) == 1
    assert errors[0].field == "instructions"


def test_validate_model_string(action: CompactAction) -> None:
    assert action.validate({"model": "sonnet"}) == []


def test_validate_model_non_string(action: CompactAction) -> None:
    errors = action.validate({"model": 99})
    assert len(errors) == 1
    assert errors[0].field == "model"


# ---------------------------------------------------------------------------
# T5 — True CLI rotate branch
# ---------------------------------------------------------------------------


@pytest.mark.asyncio
async def test_true_cli_calls_sdk_compact(action: CompactAction) -> None:
    session = MagicMock()
    session.current_model = "claude-sonnet-4-20250514"
    session.compact = AsyncMock(return_value=session_reply("summary text"))
    ctx = _make_context(sdk_session=session)

    result = await action.execute(ctx)

    assert result.success is True
    session.compact.assert_awaited_once()


@pytest.mark.asyncio
async def test_true_cli_forwards_instructions(action: CompactAction) -> None:
    session = MagicMock()
    session.current_model = None
    session.compact = AsyncMock(return_value=session_reply("summary"))
    ctx = _make_context(sdk_session=session, params={"instructions": "keep recent work"})

    await action.execute(ctx)

    call_kwargs = session.compact.call_args
    assert call_kwargs.kwargs.get("instructions") == "keep recent work"


@pytest.mark.asyncio
async def test_true_cli_forwards_model(action: CompactAction) -> None:
    session = MagicMock()
    session.current_model = "claude-opus-4"
    session.compact = AsyncMock(return_value=session_reply("summary"))
    ctx = _make_context(sdk_session=session, params={"model": "haiku"})

    await action.execute(ctx)

    call_kwargs = session.compact.call_args
    assert call_kwargs.kwargs.get("summary_model") == resolve_model_alias("haiku")[0]


@pytest.mark.asyncio
async def test_true_cli_gives_claude_the_model_id_not_the_alias(action: CompactAction) -> None:
    """Claude knows no `opus-high`; a name like `haiku` would hide it (#433)."""
    from tests.pipeline.conftest import ScriptedClient, scripted_session, sdk_result, sdk_text

    client = ScriptedClient([sdk_text("summary"), sdk_result(total_cost_usd=0.1)])
    client.set_model = AsyncMock()  # type: ignore[method-assign]
    session = scripted_session(client)

    await action.execute(_make_context(sdk_session=session, params={"model": "opus-high"}))

    model_id = resolve_model_alias("opus-high")[0]
    assert model_id != "opus-high"
    client.set_model.assert_awaited_once_with(model_id)


@pytest.mark.asyncio
async def test_true_cli_keeps_the_session_model_when_the_run_model_is_not_claude(
    action: CompactAction, caplog: pytest.LogCaptureFixture
) -> None:
    session = MagicMock()
    session.current_model = "claude-opus-4"
    session.compact = AsyncMock(return_value=session_reply("summary"))
    ctx = _make_context(sdk_session=session, params={"model": "minimax31-flash"})

    with caplog.at_level(logging.WARNING):
        result = await action.execute(ctx)

    assert result.success is True
    assert session.compact.call_args.kwargs["summary_model"] is None
    assert "minimax31-flash" in caplog.text


@pytest.mark.asyncio
async def test_true_cli_passes_restore_model(action: CompactAction) -> None:
    session = MagicMock()
    session.current_model = "claude-sonnet-4"
    session.compact = AsyncMock(return_value=session_reply("summary"))
    ctx = _make_context(sdk_session=session)

    await action.execute(ctx)

    call_kwargs = session.compact.call_args
    assert call_kwargs.kwargs.get("restore_model") == "claude-sonnet-4"


@pytest.mark.asyncio
async def test_true_cli_returns_failed_on_exception(action: CompactAction) -> None:
    session = MagicMock()
    session.current_model = None
    session.compact = AsyncMock(side_effect=RuntimeError("sdk blew up"))
    ctx = _make_context(sdk_session=session)

    result = await action.execute(ctx)

    assert result.success is False
    assert "sdk blew up" in (result.error or "")


# ---------------------------------------------------------------------------
# T6 — Prompt-only /compact dispatch branch
# ---------------------------------------------------------------------------


def _make_compact_boundary_message() -> object:
    """Build a synthetic SystemMessage(subtype='compact_boundary')."""
    from claude_agent_sdk import SystemMessage

    return SystemMessage(
        subtype="compact_boundary",
        data={"compact_metadata": {"pre_tokens": 5000, "trigger": "manual"}},
    )


@pytest.mark.asyncio
async def test_prompt_only_dispatches_compact(action: CompactAction) -> None:
    ctx = _make_context(sdk_session=None)

    async def _gen(*a: object, **kw: object) -> AsyncIterator[object]:
        yield _make_compact_boundary_message()

    with patch(f"{_SDK}.query", side_effect=_gen):
        result = await action.execute(ctx)

    assert result.success is True
    assert result.outputs["pre_tokens"] == 5000
    assert result.outputs["trigger"] == "manual"
    assert "compacted_at" in result.outputs


@pytest.mark.asyncio
async def test_prompt_only_includes_instructions_in_prompt(
    action: CompactAction,
) -> None:
    ctx = _make_context(sdk_session=None, params={"instructions": "keep recent context"})
    captured_prompt: list[str] = []

    async def _gen(prompt: str, **kw: object) -> AsyncIterator[object]:
        captured_prompt.append(prompt)
        yield _make_compact_boundary_message()

    with patch(f"{_SDK}.query", side_effect=_gen):
        await action.execute(ctx)

    assert len(captured_prompt) == 1
    assert captured_prompt[0].startswith("/compact")
    assert "keep recent context" in captured_prompt[0]


@pytest.mark.asyncio
async def test_prompt_only_no_instructions_sends_bare_compact(
    action: CompactAction,
) -> None:
    ctx = _make_context(sdk_session=None)
    captured_prompt: list[str] = []

    async def _gen(prompt: str, **kw: object) -> AsyncIterator[object]:
        captured_prompt.append(prompt)
        yield _make_compact_boundary_message()

    with patch(f"{_SDK}.query", side_effect=_gen):
        await action.execute(ctx)

    assert captured_prompt[0] == "/compact"


@pytest.mark.asyncio
async def test_prompt_only_waits_for_boundary_after_other_messages(
    action: CompactAction,
) -> None:
    """Action must not return until compact_boundary arrives."""
    from claude_agent_sdk import AssistantMessage, SystemMessage, TextBlock

    ctx = _make_context(sdk_session=None)

    async def _gen(*a: object, **kw: object) -> AsyncIterator[object]:
        yield AssistantMessage(content=[TextBlock(text="compacting...")], model="claude-sonnet-4")
        yield SystemMessage(subtype="other_event", data={})
        yield _make_compact_boundary_message()

    with patch(f"{_SDK}.query", side_effect=_gen):
        result = await action.execute(ctx)

    assert result.success is True
    assert result.outputs["pre_tokens"] == 5000


@pytest.mark.asyncio
async def test_prompt_only_timeout_raises(action: CompactAction) -> None:
    """TimeoutError raised when compact_boundary never arrives."""
    ctx = _make_context(sdk_session=None, params={"_compact_timeout_s": 0.05})

    async def _gen(*a: object, **kw: object) -> AsyncIterator[object]:
        await asyncio.sleep(10)  # never delivers boundary
        yield  # unreachable

    with patch(f"{_SDK}.query", side_effect=_gen):
        with pytest.raises(TimeoutError):
            await action.execute(ctx)


# ---------------------------------------------------------------------------
# Reconnect failure on a real session (slice 932, D13)
# ---------------------------------------------------------------------------


@pytest.mark.asyncio
async def test_compact_reconnect_failure_fails_step(action: CompactAction) -> None:
    from tests.pipeline.conftest import (
        ScriptedClient,
        failing_reconnect_patch,
        scripted_session,
        sdk_result,
        sdk_text,
    )

    session = scripted_session(ScriptedClient([sdk_text("SUM"), sdk_result("SUM")]))
    with failing_reconnect_patch():
        result = await action.execute(_make_context(sdk_session=session))

    assert result.success is False
    assert "E2BIG" in (result.error or "")


# ---------------------------------------------------------------------------
# Usage records (slice 175 D4, D6)
# ---------------------------------------------------------------------------


@pytest.mark.asyncio
async def test_capture_turn_records_usage(action: CompactAction) -> None:
    from squadron.core.usage import RunTelemetry, TokenUsage, UsageRecord
    from squadron.pipeline.sdk_turns import SessionReply
    from squadron.providers.base import USAGE_KEY

    telemetry = RunTelemetry(turns=1, usage=TokenUsage(prompt=80, completion=8), cost_usd=0.02)
    session = MagicMock()
    session.current_model = None
    session.effort = Effort.high
    session.compact = AsyncMock(return_value=SessionReply("summary", telemetry))

    result = await action.execute(_make_context(sdk_session=session, params={"model": "haiku"}))

    record = UsageRecord.from_dict(result.metadata[USAGE_KEY])  # type: ignore[arg-type]
    assert (record.turns, record.cost_usd, record.alias) == (1, 0.02, "haiku")
    assert record.model == resolve_model_alias("haiku")[0]
    assert record.effort == "high"
    assert result.metadata[EFFORT_SENT_KEY] == "high"
    assert record.duration_seconds is not None


@pytest.mark.asyncio
async def test_compact_with_no_session_effort_records_none(action: CompactAction) -> None:
    from squadron.core.usage import RunTelemetry, TokenUsage, UsageRecord
    from squadron.pipeline.sdk_turns import SessionReply
    from squadron.providers.base import USAGE_KEY

    telemetry = RunTelemetry(turns=1, usage=TokenUsage(prompt=5))
    session = MagicMock()
    session.current_model = None
    session.effort = None
    session.compact = AsyncMock(return_value=SessionReply("summary", telemetry))

    result = await action.execute(_make_context(sdk_session=session))

    assert UsageRecord.from_dict(result.metadata[USAGE_KEY]).effort is None  # type: ignore[arg-type]
    assert result.metadata[EFFORT_SENT_KEY] is None


@pytest.mark.asyncio
async def test_compact_alias_with_a_different_effort_warns_once(
    action: CompactAction, caplog: pytest.LogCaptureFixture
) -> None:
    from squadron.core.usage import RunTelemetry, TokenUsage
    from squadron.pipeline.sdk_turns import SessionReply

    telemetry = RunTelemetry(turns=1, usage=TokenUsage(prompt=5))
    session = MagicMock()
    session.current_model = None
    session.effort = Effort.low
    session.compact = AsyncMock(return_value=SessionReply("summary", telemetry))
    context = _make_context(sdk_session=session, params={"model": "opus-high"})

    with caplog.at_level(logging.WARNING):
        await action.execute(context)
        await action.execute(context)

    warnings = [r for r in caplog.records if "#216" in r.getMessage()]
    assert len(warnings) == 1
    assert "opus-high" in warnings[0].getMessage()


@pytest.mark.asyncio
async def test_compact_alias_that_sets_no_effort_logs_no_warning(
    action: CompactAction, caplog: pytest.LogCaptureFixture
) -> None:
    from squadron.core.usage import RunTelemetry, TokenUsage
    from squadron.pipeline.sdk_turns import SessionReply

    telemetry = RunTelemetry(turns=1, usage=TokenUsage(prompt=5))
    session = MagicMock()
    session.current_model = None
    session.effort = Effort.high
    session.compact = AsyncMock(return_value=SessionReply("summary", telemetry))

    with caplog.at_level(logging.WARNING):
        await action.execute(_make_context(sdk_session=session, params={"model": "haiku"}))

    assert not [r for r in caplog.records if "#216" in r.getMessage()]


@pytest.mark.asyncio
async def test_failed_compact_stamps_the_session_effort(action: CompactAction) -> None:
    session = MagicMock()
    session.current_model = None
    session.effort = Effort.medium
    session.compact = AsyncMock(side_effect=RuntimeError("sdk blew up"))

    result = await action.execute(_make_context(sdk_session=session))

    assert result.success is False
    assert result.metadata[EFFORT_SENT_KEY] == "medium"


@pytest.mark.asyncio
async def test_compact_with_nothing_spent_records_nothing(action: CompactAction) -> None:
    from squadron.providers.base import USAGE_KEY

    session = MagicMock()
    session.current_model = None
    session.compact = AsyncMock(return_value=session_reply("supplied summary"))

    result = await action.execute(_make_context(sdk_session=session))

    assert USAGE_KEY not in result.metadata


@pytest.mark.asyncio
async def test_compact_without_capture_is_a_clear_error(action: CompactAction) -> None:
    session = MagicMock()
    session.current_model = None
    ctx = _make_context(sdk_session=session)
    ctx.usage_capture = None

    with pytest.raises(UsageCaptureMissingError, match="compact"):
        await action.execute(ctx)


@pytest.mark.asyncio
async def test_a_rotation_refused_at_the_budget_fails_as_cost_cap_and_records_the_capture(
    action: CompactAction,
) -> None:
    from claude_agent_sdk import ClaudeAgentOptions

    from squadron.pipeline.failure_kind import FAILURE_KIND_KEY, FailureKind
    from squadron.providers.base import USAGE_KEY
    from tests.pipeline.conftest import ScriptedClient, scripted_session, sdk_result, sdk_text

    # The capture's result reports a total that leaves nothing of the $1 budget.
    client = ScriptedClient([sdk_text("summary"), sdk_result(total_cost_usd=1.0)])
    session = scripted_session(client)
    session.base_options = ClaudeAgentOptions(
        cwd=".", permission_mode="bypassPermissions", max_budget_usd=1.0
    )

    result = await action.execute(_make_context(sdk_session=session))

    assert result.success is False
    assert result.metadata[FAILURE_KIND_KEY] == FailureKind.COST_CAP.value
    assert USAGE_KEY in result.metadata  # the capture's spend counts toward the run's cap
    assert session.client is client  # the refused rotation left the working client in place


@pytest.mark.asyncio
async def test_a_failed_rotation_that_carries_spend_records_it(action: CompactAction) -> None:
    """Any failure after the capture, not only the budget one: the capture was paid for."""
    from squadron.core.usage import RunTelemetry, TokenUsage
    from squadron.providers.base import USAGE_KEY
    from squadron.providers.errors import ProviderError

    failure = ProviderError("could not switch to model sonnet-id")
    failure.telemetry = RunTelemetry(turns=1, usage=TokenUsage(prompt=10, completion=2), cost_usd=0.4)
    session = MagicMock()
    session.current_model = None
    session.effort = None
    session.compact = AsyncMock(side_effect=failure)

    result = await action.execute(_make_context(sdk_session=session))

    assert result.success is False
    assert USAGE_KEY in result.metadata
