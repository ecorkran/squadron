"""Tests for SummaryAction (T7, T8, T9)."""

from __future__ import annotations

from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from squadron.core.models import Effort
from squadron.core.usage import TokenUsage, UsageRecord
from squadron.pipeline.actions.summary import SummaryAction
from squadron.pipeline.emit import EmitDestination, EmitKind, EmitResult
from squadron.pipeline.failure_kind import FAILURE_KIND_KEY, FailureKind
from squadron.pipeline.models import ActionContext
from squadron.pipeline.resolver import ResolvedModel
from squadron.pipeline.usage_capture import EFFORT_SENT_KEY, UsageCapture
from squadron.providers.base import TURNS_KEY, USAGE_KEY
from squadron.providers.errors import BudgetExhaustedError
from tests.pipeline.conftest import session_reply


def _make_action() -> SummaryAction:
    return SummaryAction()


def _make_context(
    params: dict[str, object] | None = None,
    sdk_session: object = None,
    cwd: str = "/tmp",
    step_index: int = 0,
    step_name: str = "test-step",
    prior_outputs: dict | None = None,
) -> MagicMock:
    ctx = MagicMock(spec=ActionContext)
    ctx.params = params or {}
    ctx.sdk_session = sdk_session
    ctx.cwd = cwd
    ctx.step_index = step_index
    ctx.step_name = step_name
    ctx.prior_outputs = prior_outputs if prior_outputs is not None else {}
    ctx.resolver = MagicMock()
    ctx.resolver.resolve.return_value = ("resolved-model-id", None)
    ctx.resolver.resolve_full.return_value = ResolvedModel("resolved-model-id", None)
    ctx.usage_capture = UsageCapture(set())
    ctx.run_id = "run-test"
    return ctx


# ---------------------------------------------------------------------------
# T7 — SummaryAction class and validation
# ---------------------------------------------------------------------------


def test_summary_action_type() -> None:
    assert _make_action().action_type == "summary"


def test_validate_valid_template() -> None:
    errors = _make_action().validate({"template": "minimal-sdk"})
    assert errors == []


def test_validate_template_non_string() -> None:
    errors = _make_action().validate({"template": 42})
    assert len(errors) == 1
    assert errors[0].field == "template"


def test_validate_model_non_string() -> None:
    errors = _make_action().validate({"model": 42})
    assert len(errors) == 1
    assert errors[0].field == "model"


def test_validate_emit_unknown_kind() -> None:
    errors = _make_action().validate({"emit": ["banana"]})
    assert len(errors) == 1
    assert errors[0].field == "emit"
    assert "banana" in errors[0].message


def test_validate_emit_valid_file() -> None:
    errors = _make_action().validate({"emit": [{"file": "/tmp/x"}]})
    assert errors == []


# ---------------------------------------------------------------------------
# T8 — _execute_summary helper
# ---------------------------------------------------------------------------


def _make_emit_result(ok: bool = True, destination: str = "stdout") -> EmitResult:
    return EmitResult(destination=destination, ok=ok, detail="")


async def _fake_emit_ok(text: str, dest: EmitDestination, ctx: object) -> EmitResult:
    return EmitResult(destination=dest.display(), ok=True, detail="")


async def _fake_emit_fail(text: str, dest: EmitDestination, ctx: object) -> EmitResult:
    return EmitResult(destination=dest.display(), ok=False, detail="emit failed")


@pytest.mark.asyncio
async def test_execute_summary_stdout_emit_calls_capture_and_emit() -> None:
    from squadron.pipeline.actions.summary import _execute_summary

    session = AsyncMock()
    session.current_model = "sonnet-id"
    session.capture_summary = AsyncMock(return_value=session_reply("SUMMARY TEXT"))
    ctx = _make_context(sdk_session=session)

    dests = [EmitDestination(kind=EmitKind.STDOUT)]
    with patch("squadron.pipeline.actions.summary.get_emit", return_value=_fake_emit_ok):
        result = await _execute_summary(
            context=ctx,
            instructions="summarize",
            summary_model_alias=None,
            emit_destinations=dests,
            action_type="summary",
        )

    assert result.success is True
    assert isinstance(result.outputs.get("emit_results"), list)
    emit_results = result.outputs["emit_results"]
    assert isinstance(emit_results, list) and len(emit_results) == 1
    assert emit_results[0]["ok"] is True  # type: ignore[index]


@pytest.mark.asyncio
async def test_execute_summary_multiple_emits_in_order() -> None:
    from squadron.pipeline.actions.summary import _execute_summary

    session = AsyncMock()
    session.current_model = "sonnet-id"
    session.capture_summary = AsyncMock(return_value=session_reply("SUMMARY"))
    ctx = _make_context(sdk_session=session)

    call_order: list[str] = []

    async def ordered_emit(text: str, dest: EmitDestination, c: object) -> EmitResult:
        call_order.append(dest.display())
        return EmitResult(destination=dest.display(), ok=True, detail="")

    dests = [
        EmitDestination(kind=EmitKind.STDOUT),
        EmitDestination(kind=EmitKind.FILE, arg="/tmp/x"),
        EmitDestination(kind=EmitKind.CLIPBOARD),
    ]
    with patch("squadron.pipeline.actions.summary.get_emit", return_value=ordered_emit):
        result = await _execute_summary(
            context=ctx,
            instructions="summarize",
            summary_model_alias=None,
            emit_destinations=dests,
            action_type="summary",
        )

    assert result.success is True
    assert call_order == ["stdout", "file:/tmp/x", "clipboard"]
    emit_results = result.outputs["emit_results"]
    assert isinstance(emit_results, list) and len(emit_results) == 3


@pytest.mark.asyncio
async def test_execute_summary_sdk_profile_without_session_fails() -> None:
    """SDK profile (alias=None → profile=None) without a session fails."""
    from squadron.pipeline.actions.summary import _execute_summary

    ctx = _make_context(sdk_session=None)
    # alias=None means profile=None, which is_sdk_profile treats as SDK
    result = await _execute_summary(
        context=ctx,
        instructions="x",
        summary_model_alias=None,
        emit_destinations=[EmitDestination(kind=EmitKind.STDOUT)],
        action_type="summary",
    )

    assert result.success is False
    assert result.error is not None
    assert "SDK" in result.error


@pytest.mark.asyncio
async def test_execute_summary_capture_exception_returns_failure() -> None:
    from squadron.pipeline.actions.summary import _execute_summary

    session = AsyncMock()
    session.current_model = "sonnet-id"
    session.capture_summary = AsyncMock(side_effect=RuntimeError("network fail"))
    ctx = _make_context(sdk_session=session)

    result = await _execute_summary(
        context=ctx,
        instructions="x",
        summary_model_alias=None,
        emit_destinations=[EmitDestination(kind=EmitKind.STDOUT)],
        action_type="summary",
    )

    assert result.success is False
    assert "network fail" in (result.error or "")


@pytest.mark.asyncio
async def test_execute_summary_non_rotate_emit_failure_still_succeeds() -> None:
    from squadron.pipeline.actions.summary import _execute_summary

    session = AsyncMock()
    session.current_model = "sonnet-id"
    session.capture_summary = AsyncMock(return_value=session_reply("SUMMARY"))
    ctx = _make_context(sdk_session=session)

    async def bad_emit(text: str, dest: EmitDestination, c: object) -> EmitResult:
        return EmitResult(destination=dest.display(), ok=False, detail="disk full")

    dests = [EmitDestination(kind=EmitKind.FILE, arg="/tmp/x")]
    with patch("squadron.pipeline.actions.summary.get_emit", return_value=bad_emit):
        result = await _execute_summary(
            context=ctx,
            instructions="x",
            summary_model_alias=None,
            emit_destinations=dests,
            action_type="summary",
        )

    assert result.success is True  # non-rotate failure doesn't fail the action
    emit_results = result.outputs["emit_results"]
    assert isinstance(emit_results, list)
    assert emit_results[0]["ok"] is False  # type: ignore[index]


@pytest.mark.asyncio
async def test_execute_summary_rotate_failure_fails_action() -> None:
    from squadron.pipeline.actions.summary import _execute_summary

    session = AsyncMock()
    session.current_model = "sonnet-id"
    session.capture_summary = AsyncMock(return_value=session_reply("SUMMARY"))
    ctx = _make_context(sdk_session=session)

    async def rotate_fail(text: str, dest: EmitDestination, c: object) -> EmitResult:
        return EmitResult(destination=dest.display(), ok=False, detail="rotate error")

    dests = [EmitDestination(kind=EmitKind.ROTATE)]
    with patch("squadron.pipeline.actions.summary.get_emit", return_value=rotate_fail):
        result = await _execute_summary(
            context=ctx,
            instructions="x",
            summary_model_alias=None,
            emit_destinations=dests,
            action_type="summary",
        )

    assert result.success is False
    assert "rotate error" in (result.error or "")


@pytest.mark.asyncio
async def test_execute_summary_captures_once_for_stdout_and_rotate() -> None:
    """Summary is captured ONCE even when multiple emits are configured."""
    from squadron.pipeline.actions.summary import _execute_summary

    session = AsyncMock()
    session.current_model = "sonnet-id"
    session.capture_summary = AsyncMock(return_value=session_reply("SHARED SUMMARY"))
    ctx = _make_context(sdk_session=session)

    received_texts: list[str] = []

    async def recording_emit(text: str, dest: EmitDestination, c: object) -> EmitResult:
        received_texts.append(text)
        return EmitResult(destination=dest.display(), ok=True, detail="")

    dests = [
        EmitDestination(kind=EmitKind.STDOUT),
        EmitDestination(kind=EmitKind.ROTATE),
    ]
    with patch("squadron.pipeline.actions.summary.get_emit", return_value=recording_emit):
        await _execute_summary(
            context=ctx,
            instructions="x",
            summary_model_alias=None,
            emit_destinations=dests,
            action_type="summary",
        )

    session.capture_summary.assert_called_once()
    assert all(t == "SHARED SUMMARY" for t in received_texts)


@pytest.mark.asyncio
async def test_execute_summary_resolves_model_alias() -> None:
    from squadron.pipeline.actions.summary import _execute_summary

    session = AsyncMock()
    session.current_model = "sonnet-id"
    session.capture_summary = AsyncMock(return_value=session_reply("SUMMARY"))
    ctx = _make_context(sdk_session=session)
    ctx.resolver.resolve.return_value = ("haiku-resolved", None)
    ctx.resolver.resolve_full.return_value = ResolvedModel("haiku-resolved", None)
    with patch("squadron.pipeline.actions.summary.get_emit", return_value=_fake_emit_ok):
        await _execute_summary(
            context=ctx,
            instructions="x",
            summary_model_alias="haiku",
            emit_destinations=[EmitDestination(kind=EmitKind.STDOUT)],
            action_type="summary",
        )

    ctx.resolver.resolve_full.assert_called_once_with(action_model="haiku")
    session.capture_summary.assert_called_once()
    call_kwargs = session.capture_summary.call_args.kwargs
    assert call_kwargs["summary_model"] == "haiku-resolved"


@pytest.mark.asyncio
async def test_execute_summary_outputs_include_step_info() -> None:
    from squadron.pipeline.actions.summary import _execute_summary

    session = AsyncMock()
    session.current_model = "sonnet-id"
    session.capture_summary = AsyncMock(return_value=session_reply("SUMMARY"))
    ctx = _make_context(sdk_session=session, step_index=3, step_name="my-step")

    with patch("squadron.pipeline.actions.summary.get_emit", return_value=_fake_emit_ok):
        result = await _execute_summary(
            context=ctx,
            instructions="x",
            summary_model_alias=None,
            emit_destinations=[EmitDestination(kind=EmitKind.STDOUT)],
            action_type="summary",
        )

    assert result.outputs["source_step_index"] == 3
    assert result.outputs["source_step_name"] == "my-step"


@pytest.mark.asyncio
async def test_execute_summary_extensibility_custom_emit_fn() -> None:
    """Custom EmitFn registered via register_emit is called through _execute_summary."""
    from squadron.pipeline.actions.summary import _execute_summary
    from squadron.pipeline.emit import EmitKind, register_emit

    session = AsyncMock()
    session.current_model = "sonnet-id"
    session.capture_summary = AsyncMock(return_value=session_reply("CUSTOM SUMMARY"))
    ctx = _make_context(sdk_session=session)

    captured_text: list[str] = []
    captured_dest: list[EmitDestination] = []

    async def custom_emit_fn(text: str, dest: EmitDestination, c: object) -> EmitResult:
        captured_text.append(text)
        captured_dest.append(dest)
        return EmitResult(destination=dest.display(), ok=True, detail="custom ok")

    register_emit(EmitKind.STDOUT, custom_emit_fn)  # type: ignore[arg-type]
    try:
        dests = [EmitDestination(kind=EmitKind.STDOUT)]
        result = await _execute_summary(
            context=ctx,
            instructions="x",
            summary_model_alias=None,
            emit_destinations=dests,
            action_type="summary",
        )

        assert captured_text == ["CUSTOM SUMMARY"]
        assert captured_dest == [EmitDestination(kind=EmitKind.STDOUT)]
        assert result.success is True
    finally:
        # Restore built-in stdout emit
        from squadron.pipeline.emit import _emit_stdout

        register_emit(EmitKind.STDOUT, _emit_stdout)  # type: ignore[arg-type]


# ---------------------------------------------------------------------------
# T9 — SummaryAction.execute() wired to _execute_summary
# ---------------------------------------------------------------------------


@pytest.mark.asyncio
async def test_execute_loads_template_and_passes_instructions() -> None:
    session = AsyncMock()
    session.current_model = "sonnet-id"
    session.capture_summary = AsyncMock(return_value=session_reply("SUMMARY"))
    ctx = _make_context(params={"template": "minimal-sdk"}, sdk_session=session)

    with patch("squadron.pipeline.actions.summary.get_emit", return_value=_fake_emit_ok):
        result = await _make_action().execute(ctx)

    assert result.success is True
    session.capture_summary.assert_called_once()
    instructions = session.capture_summary.call_args.kwargs["instructions"]
    assert isinstance(instructions, str) and len(instructions) > 0


@pytest.mark.asyncio
async def test_execute_missing_template_returns_failure() -> None:
    session = AsyncMock()
    session.current_model = "sonnet-id"
    ctx = _make_context(params={"template": "does-not-exist"}, sdk_session=session)

    result = await _make_action().execute(ctx)

    assert result.success is False
    assert result.error is not None
    assert "does-not-exist" in result.error


@pytest.mark.asyncio
async def test_execute_default_emit_is_stdout() -> None:
    session = AsyncMock()
    session.current_model = "sonnet-id"
    session.capture_summary = AsyncMock(return_value=session_reply("SUMMARY"))
    ctx = _make_context(params={}, sdk_session=session)

    emitted_to: list[str] = []

    async def capturing_emit(text: str, dest: EmitDestination, c: object) -> EmitResult:
        emitted_to.append(dest.display())
        return EmitResult(destination=dest.display(), ok=True, detail="")

    with patch("squadron.pipeline.actions.summary.get_emit", return_value=capturing_emit):
        result = await _make_action().execute(ctx)

    assert result.success is True
    assert emitted_to == ["stdout"]


@pytest.mark.asyncio
async def test_execute_invalid_emit_param_returns_failure() -> None:
    session = AsyncMock()
    ctx = _make_context(params={"emit": ["banana"]}, sdk_session=session)

    result = await _make_action().execute(ctx)

    assert result.success is False
    assert result.error is not None
    assert "banana" in result.error


# ---------------------------------------------------------------------------
# T7 (slice 164) — profile branching tests
# ---------------------------------------------------------------------------


@pytest.mark.asyncio
async def test_execute_summary_routes_non_sdk_profile_via_oneshot() -> None:
    """Non-SDK profile routes through capture_summary_via_profile, not sdk_session."""
    from unittest.mock import patch

    from squadron.pipeline.actions.summary import _execute_summary

    ctx = _make_context(sdk_session=None)
    ctx.resolver.resolve.return_value = ("minimax-01", "openrouter")
    ctx.resolver.resolve_full.return_value = ResolvedModel("minimax-01", "openrouter")
    with patch(
        "squadron.pipeline.actions.summary.capture_summary_via_profile_with_telemetry",
        new=AsyncMock(return_value=("ONESHOT SUMMARY", {})),
    ) as mock_oneshot:
        with patch("squadron.pipeline.actions.summary.get_emit", return_value=_fake_emit_ok):
            result = await _execute_summary(
                context=ctx,
                instructions="summarize",
                summary_model_alias="minimax31-flash",
                emit_destinations=[EmitDestination(kind=EmitKind.STDOUT)],
                action_type="summary",
            )

    assert result.success is True
    assert result.outputs.get("summary") == "ONESHOT SUMMARY"
    mock_oneshot.assert_called_once_with(
        instructions="summarize",
        model_id="minimax-01",
        profile="openrouter",
        allowed_tools=None,
        model_allows_tools=True,
        cwd=ctx.cwd,
        effort=None,
        max_output_tokens=None,
        usage_metadata={},
    )


@pytest.mark.asyncio
async def test_execute_summary_rotate_only_without_session_is_skipped() -> None:
    """Rotate-only emit with no SDK session skips before any model call (#148)."""
    from unittest.mock import patch

    from squadron.pipeline.actions.summary import _execute_summary

    ctx = _make_context(sdk_session=None)
    ctx.resolver.resolve_full.return_value = ResolvedModel("minimax-01", "openrouter")
    with patch(
        "squadron.pipeline.actions.summary.capture_summary_via_profile_with_telemetry",
        new=AsyncMock(return_value=("SHOULD NOT REACH", {})),
    ) as mock_oneshot:
        result = await _execute_summary(
            context=ctx,
            instructions="summarize",
            summary_model_alias="minimax31-flash",
            emit_destinations=[EmitDestination(kind=EmitKind.ROTATE)],
            action_type="summary",
        )

    assert result.success is True
    assert result.outputs == {"skipped": "no SDK session to rotate"}
    mock_oneshot.assert_not_called()
    ctx.resolver.resolve_full.assert_not_called()


@pytest.mark.asyncio
async def test_execute_summary_non_sdk_profile_with_rotate_and_file_fails() -> None:
    """Rotate mixed with another emit still fails on a non-SDK profile: the file
    output was asked for, so the step cannot be skipped, and rotate cannot run."""
    from unittest.mock import patch

    from squadron.pipeline.actions.summary import _execute_summary

    ctx = _make_context(sdk_session=None)
    ctx.resolver.resolve.return_value = ("minimax-01", "openrouter")
    ctx.resolver.resolve_full.return_value = ResolvedModel("minimax-01", "openrouter")
    with patch(
        "squadron.pipeline.actions.summary.capture_summary_via_profile_with_telemetry",
        new=AsyncMock(return_value=("SHOULD NOT REACH", {})),
    ) as mock_oneshot:
        result = await _execute_summary(
            context=ctx,
            instructions="summarize",
            summary_model_alias="minimax31-flash",
            emit_destinations=[
                EmitDestination(kind=EmitKind.ROTATE),
                EmitDestination(kind=EmitKind.FILE),
            ],
            action_type="summary",
        )

    assert result.success is False
    assert result.error is not None
    assert "rotate" in result.error.lower()
    mock_oneshot.assert_not_called()


@pytest.mark.asyncio
async def test_execute_summary_sdk_profile_path_unchanged() -> None:
    """SDK profile still calls sdk_session.capture_summary as before."""
    from squadron.pipeline.actions.summary import _execute_summary

    session = AsyncMock()
    session.current_model = "sonnet-id"
    session.capture_summary = AsyncMock(return_value=session_reply("SDK SUMMARY"))
    ctx = _make_context(sdk_session=session)
    ctx.resolver.resolve.return_value = ("haiku-resolved", "sdk")
    ctx.resolver.resolve_full.return_value = ResolvedModel("haiku-resolved", "sdk")
    with patch("squadron.pipeline.actions.summary.get_emit", return_value=_fake_emit_ok):
        result = await _execute_summary(
            context=ctx,
            instructions="summarize",
            summary_model_alias="haiku",
            emit_destinations=[EmitDestination(kind=EmitKind.STDOUT)],
            action_type="summary",
        )

    assert result.success is True
    session.capture_summary.assert_called_once()
    assert session.capture_summary.call_args.kwargs["summary_model"] == "haiku-resolved"


@pytest.mark.asyncio
async def test_execute_summary_unannotated_alias_uses_sdk_path() -> None:
    """Resolver returning profile=None (unannotated alias) uses the SDK path."""
    from squadron.pipeline.actions.summary import _execute_summary

    session = AsyncMock()
    session.current_model = "sonnet-id"
    session.capture_summary = AsyncMock(return_value=session_reply("SDK SUMMARY"))
    ctx = _make_context(sdk_session=session)
    ctx.resolver.resolve.return_value = ("some-resolved-id", None)
    ctx.resolver.resolve_full.return_value = ResolvedModel("some-resolved-id", None)
    with patch("squadron.pipeline.actions.summary.get_emit", return_value=_fake_emit_ok):
        result = await _execute_summary(
            context=ctx,
            instructions="summarize",
            summary_model_alias="some-alias",
            emit_destinations=[EmitDestination(kind=EmitKind.STDOUT)],
            action_type="summary",
        )

    assert result.success is True
    session.capture_summary.assert_called_once()
    assert session.capture_summary.call_args.kwargs["summary_model"] == "some-resolved-id"


# ---------------------------------------------------------------------------
# T4 (slice 191) — context injection integration tests
# ---------------------------------------------------------------------------


@pytest.mark.asyncio
async def test_non_sdk_summary_injects_prior_context() -> None:
    """Non-SDK summary prepends assembled pipeline context to instructions."""
    from squadron.pipeline.actions.summary import _execute_summary
    from squadron.pipeline.models import ActionResult

    dispatch_result = ActionResult(
        success=True,
        action_type="dispatch",
        outputs={"response": "The web server uses a layered architecture."},
    )
    ctx = _make_context(
        sdk_session=None,
        prior_outputs={"design": dispatch_result},
    )
    ctx.resolver.resolve.return_value = ("minimax-01", "openrouter")
    ctx.resolver.resolve_full.return_value = ResolvedModel("minimax-01", "openrouter")
    with patch(
        "squadron.pipeline.actions.summary.capture_summary_via_profile_with_telemetry",
        new=AsyncMock(return_value=("SUMMARY WITH CONTEXT", {})),
    ) as mock_oneshot:
        with patch("squadron.pipeline.actions.summary.get_emit", return_value=_fake_emit_ok):
            result = await _execute_summary(
                context=ctx,
                instructions="Please summarize.",
                summary_model_alias="minimax31-flash",
                emit_destinations=[EmitDestination(kind=EmitKind.STDOUT)],
                action_type="summary",
            )

    assert result.success is True
    mock_oneshot.assert_called_once()
    injected_instructions = mock_oneshot.call_args.kwargs["instructions"]
    assert "--- Pipeline Context" in injected_instructions
    assert "The web server uses a layered architecture." in injected_instructions
    assert "Please summarize." in injected_instructions


@pytest.mark.asyncio
async def test_sdk_summary_does_not_inject_context() -> None:
    """SDK path does not prepend pipeline context — sdk_session has full history."""
    from squadron.pipeline.actions.summary import _execute_summary
    from squadron.pipeline.models import ActionResult

    dispatch_result = ActionResult(
        success=True,
        action_type="dispatch",
        outputs={"response": "Should not appear in SDK instructions."},
    )
    session = AsyncMock()
    session.current_model = "haiku-id"
    session.capture_summary = AsyncMock(return_value=session_reply("SDK SUMMARY"))

    ctx = _make_context(
        sdk_session=session,
        prior_outputs={"design": dispatch_result},
    )
    ctx.resolver.resolve.return_value = ("haiku-resolved", None)
    ctx.resolver.resolve_full.return_value = ResolvedModel("haiku-resolved", None)
    with patch("squadron.pipeline.actions.summary.get_emit", return_value=_fake_emit_ok):
        result = await _execute_summary(
            context=ctx,
            instructions="Please summarize.",
            summary_model_alias="haiku",
            emit_destinations=[EmitDestination(kind=EmitKind.STDOUT)],
            action_type="summary",
        )

    assert result.success is True
    session.capture_summary.assert_called_once()
    sdk_instructions = session.capture_summary.call_args.kwargs["instructions"]
    assert "--- Pipeline Context" not in sdk_instructions


# ---------------------------------------------------------------------------
# T8 — restore mode
# ---------------------------------------------------------------------------


def _make_prior_summary_result() -> object:
    from squadron.pipeline.models import ActionResult

    return ActionResult(
        success=True,
        action_type="summary",
        outputs={
            "summary": "the prior session summary text",
            "instructions": "compact",
        },
    )


@pytest.mark.asyncio
async def test_restore_injects_prior_summary_via_sdk_session() -> None:

    prior = _make_prior_summary_result()
    session = MagicMock()
    session.seed_context = AsyncMock()

    ctx = _make_context(
        params={"restore": True},
        sdk_session=session,
        prior_outputs={"summary-0": prior},
    )

    result = await _make_action().execute(ctx)

    assert result.success is True
    assert result.outputs.get("restored") is True
    assert result.outputs.get("summary") == "the prior session summary text"
    from squadron.pipeline.sdk_session import SeedSource

    # Raw text: seed_context does the framing (slice 932 D3).
    session.seed_context.assert_awaited_once_with("the prior session summary text", SeedSource.RESTORE)


@pytest.mark.asyncio
async def test_a_restore_with_no_budget_left_is_a_cost_cap_failure() -> None:
    session = MagicMock()
    session.seed_context = AsyncMock(side_effect=BudgetExhaustedError("run budget $5.00 is spent"))
    ctx = _make_context(
        params={"restore": True},
        sdk_session=session,
        prior_outputs={"summary-0": _make_prior_summary_result()},
    )

    result = await _make_action().execute(ctx)

    assert result.success is False
    assert result.metadata[FAILURE_KIND_KEY] == FailureKind.COST_CAP.value


@pytest.mark.asyncio
async def test_restore_frames_summary_exactly_once() -> None:
    from unittest.mock import patch

    from squadron.pipeline.sdk_session import (
        _SEED_FRAMING_PREFIX,  # pyright: ignore[reportPrivateUsage]
    )
    from tests.pipeline.conftest import ScriptedClient, scripted_session

    session = scripted_session(ScriptedClient())
    ctx = _make_context(
        params={"restore": True},
        sdk_session=session,
        prior_outputs={"summary-0": _make_prior_summary_result()},
    )
    fresh = ScriptedClient()
    with patch("squadron.pipeline.sdk_session.ClaudeSDKClient", return_value=fresh) as ctor:
        result = await _make_action().execute(ctx)

    assert result.success is True
    append = ctor.call_args.kwargs["options"].system_prompt["append"]
    assert append.count(_SEED_FRAMING_PREFIX) == 1
    assert append.endswith("the prior session summary text")
    fresh.query.assert_not_called()


@pytest.mark.asyncio
async def test_restore_no_prior_summary_returns_error() -> None:
    ctx = _make_context(params={"restore": True}, prior_outputs={})

    result = await _make_action().execute(ctx)

    assert result.success is False
    assert "no prior summary" in (result.error or "")


@pytest.mark.asyncio
async def test_restore_prompt_only_no_sdk_session_returns_success() -> None:
    """Prompt-only mode (no sdk_session): restore succeeds with summary in outputs."""
    prior = _make_prior_summary_result()
    ctx = _make_context(
        params={"restore": True},
        sdk_session=None,
        prior_outputs={"summary-0": prior},
    )

    result = await _make_action().execute(ctx)

    assert result.success is True
    assert result.outputs.get("restored") is True
    assert result.outputs.get("summary") == "the prior session summary text"


@pytest.mark.asyncio
async def test_restore_uses_most_recent_prior_summary() -> None:
    """When multiple prior summary results exist, the most recent wins."""
    from squadron.pipeline.models import ActionResult

    old = ActionResult(
        success=True,
        action_type="summary",
        outputs={"summary": "old summary"},
    )
    new = ActionResult(
        success=True,
        action_type="summary",
        outputs={"summary": "new summary"},
    )
    session = MagicMock()
    session.seed_context = AsyncMock()
    ctx = _make_context(
        params={"restore": True},
        sdk_session=session,
        prior_outputs={"summary-0": old, "summary-1": new},
    )

    result = await _make_action().execute(ctx)

    assert result.outputs["summary"] == "new summary"


@pytest.mark.asyncio
async def test_normal_summarize_does_not_enter_restore_path() -> None:
    """Without restore:true, seed_context is never called."""
    prior = _make_prior_summary_result()
    session = MagicMock()
    session.seed_context = AsyncMock()

    ctx = _make_context(
        params={},  # no restore param
        sdk_session=session,
        prior_outputs={"summary-0": prior},
    )

    # We don't care if the normal summarize path succeeds or fails in this test;
    # we only care that seed_context (restore path) was NOT called.
    with patch("squadron.pipeline.actions.summary._execute_summary", new_callable=AsyncMock):
        await _make_action().execute(ctx)

    session.seed_context.assert_not_awaited()


def test_validate_restore_bool() -> None:
    errors = _make_action().validate({"restore": True})
    assert errors == []


def test_validate_restore_non_bool() -> None:
    errors = _make_action().validate({"restore": "yes"})
    assert len(errors) == 1
    assert errors[0].field == "restore"


# ---------------------------------------------------------------------------
# allowed_tools wiring (slice 265)
# ---------------------------------------------------------------------------


def test_validate_rejects_unknown_tool() -> None:
    """A pipeline `summary:` step with a bad tool name fails before any model call."""
    from squadron.pipeline.models import StepConfig
    from squadron.pipeline.steps.summary import SummaryStepType

    step = StepConfig(step_type="summary", name="s", config={"allowed_tools": ["read_fil"]})
    errors = SummaryStepType().validate(step)

    assert [e.field for e in errors] == ["allowed_tools"]
    assert "read_fil" in errors[0].message


def test_validate_accepts_registered_tools() -> None:
    from squadron.pipeline.models import StepConfig
    from squadron.pipeline.steps.summary import SummaryStepType

    step = StepConfig(step_type="summary", name="s", config={"allowed_tools": ["read_file", "grep"]})

    assert SummaryStepType().validate(step) == []


def test_expand_forwards_allowed_tools_to_action() -> None:
    from squadron.pipeline.models import StepConfig
    from squadron.pipeline.steps.summary import SummaryStepType

    step = StepConfig(step_type="summary", name="s", config={"allowed_tools": ["read_file"]})
    actions = SummaryStepType().expand(step)

    assert actions[0][1]["allowed_tools"] == ["read_file"]


def test_expand_omits_allowed_tools_when_absent() -> None:
    from squadron.pipeline.models import StepConfig
    from squadron.pipeline.steps.summary import SummaryStepType

    step = StepConfig(step_type="summary", name="s", config={})
    actions = SummaryStepType().expand(step)

    assert "allowed_tools" not in actions[0][1]


@pytest.mark.asyncio
async def test_summary_passes_allowed_tools_to_agent_config() -> None:
    """The resolved list reaches capture_summary_via_profile, along with a cwd to jail it to."""
    from squadron.pipeline.actions.summary import _execute_summary

    ctx = _make_context(params={"allowed_tools": ["read_file", "grep"]}, sdk_session=None)
    ctx.resolver.resolve.return_value = ("minimax-01", "openrouter")
    ctx.resolver.resolve_full.return_value = ResolvedModel("minimax-01", "openrouter")
    with patch(
        "squadron.pipeline.actions.summary.capture_summary_via_profile_with_telemetry",
        new=AsyncMock(return_value=("SUMMARY", {})),
    ) as mock_oneshot:
        with patch("squadron.pipeline.actions.summary.get_emit", return_value=_fake_emit_ok):
            result = await _execute_summary(
                context=ctx,
                instructions="summarize",
                summary_model_alias="minimax31-flash",
                emit_destinations=[EmitDestination(kind=EmitKind.STDOUT)],
                action_type="summary",
            )

    assert result.success is True
    assert mock_oneshot.call_args.kwargs["allowed_tools"] == ["read_file", "grep"]
    assert mock_oneshot.call_args.kwargs["cwd"] == ctx.cwd


@pytest.mark.asyncio
async def test_summary_expands_a_tool_group() -> None:
    from squadron.pipeline.actions.summary import _execute_summary

    ctx = _make_context(params={"allowed_tools": ["read"]}, sdk_session=None)
    ctx.resolver.resolve.return_value = ("minimax-01", "openrouter")
    ctx.resolver.resolve_full.return_value = ResolvedModel("minimax-01", "openrouter")
    with (
        patch(
            "squadron.pipeline.actions.summary.capture_summary_via_profile_with_telemetry",
            new=AsyncMock(return_value=("SUMMARY", {})),
        ) as mock_oneshot,
        patch("squadron.pipeline.actions.summary.get_emit", return_value=_fake_emit_ok),
    ):
        await _execute_summary(
            context=ctx,
            instructions="summarize",
            summary_model_alias="minimax31-flash",
            emit_destinations=[EmitDestination(kind=EmitKind.STDOUT)],
            action_type="summary",
        )

    assert mock_oneshot.call_args.kwargs["allowed_tools"] == ["read_file", "list_files", "grep"]


@pytest.mark.asyncio
async def test_summary_without_allowed_tools_leaves_field_none() -> None:
    from squadron.pipeline.actions.summary import _execute_summary

    ctx = _make_context(sdk_session=None)
    ctx.resolver.resolve.return_value = ("minimax-01", "openrouter")
    ctx.resolver.resolve_full.return_value = ResolvedModel("minimax-01", "openrouter")
    with patch(
        "squadron.pipeline.actions.summary.capture_summary_via_profile_with_telemetry",
        new=AsyncMock(return_value=("SUMMARY", {})),
    ) as mock_oneshot:
        with patch("squadron.pipeline.actions.summary.get_emit", return_value=_fake_emit_ok):
            await _execute_summary(
                context=ctx,
                instructions="summarize",
                summary_model_alias="minimax31-flash",
                emit_destinations=[EmitDestination(kind=EmitKind.STDOUT)],
                action_type="summary",
            )

    assert mock_oneshot.call_args.kwargs["allowed_tools"] is None


@pytest.mark.asyncio
async def test_capture_summary_via_profile_defaults_stay_tool_less() -> None:
    """Regression guard: the no-tools call still builds today's exact AgentConfig."""
    from squadron.pipeline import summary_oneshot

    captured: dict[str, object] = {}

    async def _create_agent(config: object) -> MagicMock:
        captured["config"] = config
        agent = MagicMock()
        agent.shutdown = AsyncMock()

        async def _handle(message: object):
            return
            yield  # pragma: no cover — empty async generator

        agent.handle_message = _handle
        return agent

    provider = MagicMock()
    provider.create_agent = _create_agent
    profile = MagicMock()
    profile.provider = "openai"
    profile.base_url = None
    profile.api_key_env = "OPENAI_API_KEY"
    profile.default_headers = {}

    with (
        patch.object(summary_oneshot, "_logger"),
        patch("squadron.providers.profiles.get_profile", return_value=profile),
        patch("squadron.providers.registry.get_provider", return_value=provider),
        patch("squadron.providers.loader.ensure_provider_loaded"),
    ):
        await summary_oneshot.capture_summary_via_profile(
            instructions="x", model_id=None, profile="openrouter"
        )

    config = captured["config"]
    assert config.allowed_tools == []  # pyright: ignore[reportAttributeAccessIssue]
    assert config.cwd is None  # pyright: ignore[reportAttributeAccessIssue]


@pytest.mark.asyncio
async def test_summary_result_metadata_carries_tools_given_and_calls_made() -> None:
    """Telemetry from the one-shot call reaches ActionResult.metadata (slice 265, task 24)."""
    from squadron.pipeline.actions.summary import _execute_summary

    ctx = _make_context(params={"allowed_tools": ["read_file"]}, sdk_session=None)
    ctx.resolver.resolve.return_value = ("minimax-01", "openrouter")
    ctx.resolver.resolve_full.return_value = ResolvedModel("minimax-01", "openrouter")
    with patch(
        "squadron.pipeline.actions.summary.capture_summary_via_profile_with_telemetry",
        new=AsyncMock(return_value=("SUMMARY", {"tools_given": ["read_file"], "tool_calls_made": 2})),
    ):
        with patch("squadron.pipeline.actions.summary.get_emit", return_value=_fake_emit_ok):
            result = await _execute_summary(
                context=ctx,
                instructions="summarize",
                summary_model_alias="minimax31-flash",
                emit_destinations=[EmitDestination(kind=EmitKind.STDOUT)],
                action_type="summary",
            )

    assert result.success is True
    assert result.metadata["tools_given"] == ["read_file"]
    assert result.metadata["tool_calls_made"] == 2


@pytest.mark.asyncio
async def test_summary_result_metadata_omits_tools_keys_when_no_tools_configured() -> None:
    from squadron.pipeline.actions.summary import _execute_summary

    ctx = _make_context(sdk_session=None)
    ctx.resolver.resolve.return_value = ("minimax-01", "openrouter")
    ctx.resolver.resolve_full.return_value = ResolvedModel("minimax-01", "openrouter")
    with patch(
        "squadron.pipeline.actions.summary.capture_summary_via_profile_with_telemetry",
        new=AsyncMock(return_value=("SUMMARY", {})),
    ):
        with patch("squadron.pipeline.actions.summary.get_emit", return_value=_fake_emit_ok):
            result = await _execute_summary(
                context=ctx,
                instructions="summarize",
                summary_model_alias="minimax31-flash",
                emit_destinations=[EmitDestination(kind=EmitKind.STDOUT)],
                action_type="summary",
            )

    assert "tools_given" not in result.metadata
    assert "tool_calls_made" not in result.metadata


@pytest.mark.asyncio
async def test_sdk_summary_path_has_no_tools_keys() -> None:
    """The SDK session path never populates these keys — telemetry is the non-SDK path's."""
    from squadron.pipeline.actions.summary import _execute_summary

    session = AsyncMock()
    session.current_model = "sonnet-id"
    session.capture_summary = AsyncMock(return_value=session_reply("SDK SUMMARY"))
    ctx = _make_context(sdk_session=session)

    with patch("squadron.pipeline.actions.summary.get_emit", return_value=_fake_emit_ok):
        result = await _execute_summary(
            context=ctx,
            instructions="summarize",
            summary_model_alias=None,
            emit_destinations=[EmitDestination(kind=EmitKind.STDOUT)],
            action_type="summary",
        )

    assert result.success is True
    assert "tools_given" not in result.metadata


def test_item_reset_template_renders_its_fixed_line() -> None:
    """The batch item-reset template (#148) loads and asks for its one line verbatim."""
    from squadron.pipeline.compaction_templates import (
        load_compaction_template,
        render_instructions,
    )

    template = load_compaction_template("item-reset")
    rendered = render_instructions(template, keep=None, summarize=False, pipeline_params={})
    assert "Nothing from it carries forward" in rendered
    assert "{" not in rendered


# ---------------------------------------------------------------------------
# Reconnect failure on a real session (slice 932, D13)
# ---------------------------------------------------------------------------


@pytest.mark.asyncio
async def test_emit_rotate_reconnect_failure_fails_action() -> None:
    from squadron.pipeline.actions.summary import _execute_summary
    from tests.pipeline.conftest import (
        ScriptedClient,
        failing_reconnect_patch,
        scripted_session,
        sdk_result,
        sdk_text,
    )

    session = scripted_session(ScriptedClient([sdk_text("SUM"), sdk_result("SUM")]))
    ctx = _make_context(sdk_session=session)
    with failing_reconnect_patch():
        result = await _execute_summary(
            context=ctx,
            instructions="x",
            summary_model_alias=None,
            emit_destinations=[EmitDestination(kind=EmitKind.ROTATE)],
            action_type="summary",
        )

    assert result.success is False
    assert "E2BIG" in (result.error or "")
    emit_results = result.outputs["emit_results"]
    assert emit_results[0]["ok"] is False  # type: ignore[index]


@pytest.mark.asyncio
async def test_restore_reconnect_failure_fails_action() -> None:
    from tests.pipeline.conftest import ScriptedClient, failing_reconnect_patch, scripted_session

    session = scripted_session(ScriptedClient())
    ctx = _make_context(
        params={"restore": True},
        sdk_session=session,
        prior_outputs={"summary-0": _make_prior_summary_result()},
    )
    with failing_reconnect_patch():
        result = await _make_action().execute(ctx)

    assert result.success is False
    assert "E2BIG" in (result.error or "")


# ---------------------------------------------------------------------------
# Usage records (slice 175 D4–D7, #151)
# ---------------------------------------------------------------------------


def _summary_record(result: object) -> UsageRecord:
    from squadron.pipeline.models import ActionResult

    assert isinstance(result, ActionResult)
    return UsageRecord.from_dict(result.metadata[USAGE_KEY])  # type: ignore[arg-type]


@pytest.mark.asyncio
async def test_one_shot_summary_records_usage_and_passes_budget() -> None:
    from squadron.pipeline.actions.summary import _execute_summary

    ctx = _make_context(sdk_session=None)
    ctx.resolver.resolve_full.return_value = ResolvedModel(
        "minimax-01", "openrouter", max_output_tokens=2048, effort=Effort.low, alias="minimax31-flash"
    )

    async def _oneshot(**kwargs: object) -> tuple[str, dict[str, object]]:
        usage_metadata = kwargs["usage_metadata"]
        assert isinstance(usage_metadata, dict)
        usage_metadata.update(
            {TURNS_KEY: 1, USAGE_KEY: TokenUsage(prompt=30, completion=5), EFFORT_SENT_KEY: Effort.low}
        )
        return "S", {}

    oneshot = AsyncMock(side_effect=_oneshot)
    with (
        patch(
            "squadron.pipeline.actions.summary.capture_summary_via_profile_with_telemetry", new=oneshot
        ),
        patch("squadron.pipeline.actions.summary.get_emit", return_value=_fake_emit_ok),
    ):
        result = await _execute_summary(
            context=ctx,
            instructions="summarize",
            summary_model_alias="minimax31-flash",
            emit_destinations=[EmitDestination(kind=EmitKind.STDOUT)],
            action_type="summary",
        )

    assert oneshot.call_args.kwargs["max_output_tokens"] == 2048
    record = _summary_record(result)
    assert (record.turns, record.effort, record.alias) == (1, "low", "minimax31-flash")
    assert record.duration_seconds is not None
    assert result.metadata[EFFORT_SENT_KEY] == "low"


@pytest.mark.asyncio
async def test_session_summary_records_the_session_effort() -> None:
    from squadron.core.usage import RunTelemetry
    from squadron.pipeline.actions.summary import _execute_summary
    from squadron.pipeline.sdk_turns import SessionReply

    session = MagicMock()
    session.current_model = "m"
    session.effort = Effort.medium
    session.capture_summary = AsyncMock(
        return_value=SessionReply("S", RunTelemetry(turns=2, usage=TokenUsage(prompt=9), cost_usd=0.01))
    )
    ctx = _make_context(sdk_session=session)
    ctx.resolver.resolve_full.return_value = ResolvedModel("m", "sdk", effort=Effort.high)
    with patch("squadron.pipeline.actions.summary.get_emit", return_value=_fake_emit_ok):
        result = await _execute_summary(
            context=ctx,
            instructions="summarize",
            summary_model_alias="opus",
            emit_destinations=[EmitDestination(kind=EmitKind.STDOUT)],
            action_type="summary",
        )

    record = _summary_record(result)
    assert record.effort == Effort.medium.value
    assert (record.turns, record.cost_usd) == (2, 0.01)
    assert result.metadata[EFFORT_SENT_KEY] == Effort.medium.value


@pytest.mark.asyncio
async def test_failed_summary_records_error_telemetry() -> None:
    from squadron.core.usage import RunTelemetry
    from squadron.pipeline.actions.summary import _execute_summary
    from squadron.providers.errors import ProviderAPIError

    raised = ProviderAPIError("boom")
    raised.telemetry = RunTelemetry(turns=1, usage=TokenUsage(prompt=4, completion=1))
    ctx = _make_context(sdk_session=None)
    ctx.resolver.resolve_full.return_value = ResolvedModel("minimax-01", "openrouter")
    with patch(
        "squadron.pipeline.actions.summary.capture_summary_via_profile_with_telemetry",
        new=AsyncMock(side_effect=raised),
    ):
        result = await _execute_summary(
            context=ctx,
            instructions="summarize",
            summary_model_alias="minimax31-flash",
            emit_destinations=[],
            action_type="summary",
        )

    assert result.success is False
    record = _summary_record(result)
    assert record.usage == TokenUsage(prompt=4, completion=1)
    assert record.duration_seconds is not None


@pytest.mark.asyncio
async def test_summary_without_capture_is_a_clear_error() -> None:
    from squadron.pipeline.actions.summary import _execute_summary
    from squadron.pipeline.usage_capture import UsageCaptureMissingError

    ctx = _make_context(sdk_session=None)
    ctx.usage_capture = None
    with pytest.raises(UsageCaptureMissingError, match="summary"):
        await _execute_summary(
            context=ctx,
            instructions="summarize",
            summary_model_alias="minimax31-flash",
            emit_destinations=[],
            action_type="summary",
        )


@pytest.mark.asyncio
async def test_one_shot_failure_without_telemetry_still_stamps_effort() -> None:
    from squadron.pipeline.actions.summary import _execute_summary
    from squadron.providers.errors import ProviderAPIError

    ctx = _make_context(sdk_session=None)
    ctx.resolver.resolve_full.return_value = ResolvedModel(
        "minimax-01", "openrouter", effort=Effort.low
    )

    async def _fail(**kwargs: object) -> tuple[str, dict[str, object]]:
        usage_metadata = kwargs["usage_metadata"]
        assert isinstance(usage_metadata, dict)
        usage_metadata[EFFORT_SENT_KEY] = Effort.low  # recorded before the call fails
        raise ProviderAPIError("boom")

    with patch(
        "squadron.pipeline.actions.summary.capture_summary_via_profile_with_telemetry",
        new=AsyncMock(side_effect=_fail),
    ):
        result = await _execute_summary(
            context=ctx,
            instructions="summarize",
            summary_model_alias="minimax31-flash",
            emit_destinations=[],
            action_type="summary",
        )

    assert result.success is False
    assert USAGE_KEY not in result.metadata
    assert result.metadata[EFFORT_SENT_KEY] == "low"


@pytest.mark.asyncio
async def test_session_failure_without_telemetry_stamps_the_session_effort() -> None:
    from squadron.pipeline.actions.summary import _execute_summary
    from squadron.providers.errors import ProviderAPIError

    session = MagicMock()
    session.current_model = "m"
    session.effort = Effort.medium
    session.capture_summary = AsyncMock(side_effect=ProviderAPIError("boom"))
    ctx = _make_context(sdk_session=session)
    ctx.resolver.resolve_full.return_value = ResolvedModel("m", "sdk", effort=Effort.high)

    result = await _execute_summary(
        context=ctx,
        instructions="summarize",
        summary_model_alias="opus",
        emit_destinations=[],
        action_type="summary",
    )

    assert result.success is False
    assert USAGE_KEY not in result.metadata
    assert result.metadata[EFFORT_SENT_KEY] == Effort.medium.value


# ---------------------------------------------------------------------------
# allowed_tools: [] guard (#306)
# ---------------------------------------------------------------------------


@pytest.mark.asyncio
async def test_empty_allowed_tools_on_an_sdk_summary_fails_before_the_session_call() -> None:
    """An SDK summary runs in the shared session, whose tools are fixed."""
    from squadron.pipeline.actions.summary import _execute_summary
    from squadron.pipeline.failure_kind import FAILURE_KIND_KEY, FailureKind

    session = MagicMock()
    session.capture_summary = AsyncMock()
    ctx = _make_context(params={"allowed_tools": []}, sdk_session=session)
    ctx.resolver.resolve_full.return_value = ResolvedModel("claude-sonnet-5-5", "sdk")

    result = await _execute_summary(
        context=ctx,
        instructions="summarize",
        summary_model_alias="sonnet",
        emit_destinations=[EmitDestination(kind=EmitKind.STDOUT)],
        action_type="summary",
    )

    assert result.success is False
    assert result.metadata[FAILURE_KIND_KEY] == FailureKind.TOOL_ISOLATION.value
    assert "persistent session" in (result.error or "")
    session.capture_summary.assert_not_called()


@pytest.mark.asyncio
async def test_empty_allowed_tools_on_a_provider_that_cannot_drop_tools_fails() -> None:
    from squadron.pipeline.actions.summary import _execute_summary
    from squadron.pipeline.failure_kind import FAILURE_KIND_KEY, FailureKind
    from squadron.providers.base import ProviderCapabilities

    ctx = _make_context(params={"allowed_tools": []})
    ctx.resolver.resolve_full.return_value = ResolvedModel("minimax-01", "openrouter")
    provider = MagicMock()
    provider.capabilities = ProviderCapabilities(can_read_files=True, honors_empty_tools=False)
    with (
        patch("squadron.pipeline.actions.tool_support.get_provider", return_value=provider),
        patch(
            "squadron.pipeline.actions.summary.capture_summary_via_profile_with_telemetry",
            new=AsyncMock(return_value=("SHOULD NOT REACH", {})),
        ) as mock_oneshot,
    ):
        result = await _execute_summary(
            context=ctx,
            instructions="summarize",
            summary_model_alias="minimax31-flash",
            emit_destinations=[EmitDestination(kind=EmitKind.STDOUT)],
            action_type="summary",
        )

    assert result.success is False
    assert result.metadata[FAILURE_KIND_KEY] == FailureKind.TOOL_ISOLATION.value
    mock_oneshot.assert_not_called()
