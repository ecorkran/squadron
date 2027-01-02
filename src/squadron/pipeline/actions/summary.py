"""Summary action — generates a conversation summary and emits it to destinations."""

from __future__ import annotations

import logging
import time
from typing import cast

from squadron.core.models import Effort
from squadron.models.aliases import EffortRefusedError
from squadron.pipeline.actions import ActionType, register_action
from squadron.pipeline.actions.tool_support import (
    DispatchRoute,
    resolve_allowed_tools,
    tool_isolation_failure,
)
from squadron.pipeline.emit import (
    EmitDestination,
    EmitKind,
    clipboard_enabled,
    get_emit,
    parse_emit_list,
    resolve_optional_clipboard,
)
from squadron.pipeline.failure_kind import cost_cap_stamp, usage_limit_stamp
from squadron.pipeline.models import SKIPPED_KEY, ActionContext, ActionResult, ValidationError
from squadron.pipeline.resolver import ResolvedModel
from squadron.pipeline.step_effort import require_session_effort, step_effort_argument
from squadron.pipeline.summary_artifacts import (
    SummarySources,
    summary_sources,
    with_artifact_section,
)
from squadron.pipeline.summary_oneshot import capture_summary_via_profile_with_telemetry
from squadron.pipeline.usage_capture import (
    read_effort_sent,
    require_capture,
    stamp,
    stamp_effort_sent,
)
from squadron.providers.errors import ProviderError
from squadron.providers.profiles import is_sdk_profile

_logger = logging.getLogger(__name__)

__all__ = ["SummaryAction", "_execute_summary"]


class SummaryAction:
    """Pipeline action that captures a session summary and emits it."""

    @property
    def action_type(self) -> str:
        return ActionType.SUMMARY

    def validate(self, config: dict[str, object]) -> list[ValidationError]:
        errors: list[ValidationError] = []

        restore = config.get("restore")
        if restore is not None and not isinstance(restore, bool):
            errors.append(
                ValidationError(
                    field="restore",
                    message="'restore' must be a boolean",
                    action_type=self.action_type,
                )
            )

        template = config.get("template")
        if template is not None and not isinstance(template, str):
            errors.append(
                ValidationError(
                    field="template",
                    message="'template' must be a string",
                    action_type=self.action_type,
                )
            )

        model = config.get("model")
        if model is not None and not isinstance(model, str):
            errors.append(
                ValidationError(
                    field="model",
                    message="'model' must be a string",
                    action_type=self.action_type,
                )
            )

        emit_raw = config.get("emit")
        if emit_raw is not None:
            try:
                parse_emit_list(emit_raw)
            except ValueError as exc:
                errors.append(
                    ValidationError(
                        field="emit",
                        message=str(exc),
                        action_type=self.action_type,
                    )
                )

        return errors

    async def execute(self, context: ActionContext) -> ActionResult:
        if context.params.get("restore") is True:
            return await self._execute_restore(context)

        from squadron.pipeline.compaction_templates import (
            load_compaction_template,
            render_instructions,
        )

        template_name = str(context.params.get("template", "default"))
        try:
            template = load_compaction_template(template_name)
        except FileNotFoundError as exc:
            return ActionResult(
                success=False,
                action_type=self.action_type,
                outputs={},
                error=str(exc),
            )

        instructions = render_instructions(
            template,
            keep=None,
            summarize=False,
            pipeline_params=context.params,
        )

        emit_raw = context.params.get("emit")
        if isinstance(emit_raw, list):
            entries = cast(list[object], emit_raw)
            emit_raw = resolve_optional_clipboard(entries, clipboard_enabled(context.cwd))
        try:
            # Only `clipboard-optional` with the key off leaves nothing: emit nowhere.
            emit_destinations = parse_emit_list(emit_raw) if emit_raw != [] else []
        except ValueError as exc:
            return ActionResult(
                success=False,
                action_type=self.action_type,
                outputs={},
                error=str(exc),
            )

        model_raw = context.params.get("model")
        summary_model_alias = model_raw if isinstance(model_raw, str) else None

        return await _execute_summary(
            context=context,
            instructions=instructions,
            summary_model_alias=summary_model_alias,
            emit_destinations=emit_destinations,
            action_type=self.action_type,
        )

    async def _execute_restore(self, context: ActionContext) -> ActionResult:
        """Replace the session with a fresh one seeded with a prior summary.

        Searches prior_outputs (reverse order) for the most recent summary
        action result containing a ``summary`` key and hands it to
        sdk_session.seed_context(), which rotates the session (slice 932 D3).
        Without a session (prompt-only), the summary is only returned.
        """
        summary: str | None = None
        for result in reversed(list(context.prior_outputs.values())):
            if result.action_type == ActionType.SUMMARY and isinstance(
                result.outputs.get("summary"), str
            ):
                summary = str(result.outputs["summary"])
                break

        if summary is None:
            return ActionResult(
                success=False,
                action_type=self.action_type,
                outputs={},
                error=(
                    "summarize restore: no prior summary found in prior_outputs; "
                    "add an explicit summarize step before this one"
                ),
            )

        if context.sdk_session is not None:
            from squadron.pipeline.sdk_session import SeedSource

            try:
                # Raw text: seed_context frames it (framing here doubled it).
                await context.sdk_session.seed_context(summary, SeedSource.RESTORE)
            except Exception as exc:
                _logger.exception(
                    "SummaryAction restore: seed_context failed in step %s",
                    context.step_name,
                )
                return ActionResult(
                    success=False,
                    action_type=self.action_type,
                    outputs={},
                    error=str(exc),
                    metadata=cost_cap_stamp(exc),
                )
        else:
            # Prompt-only: no SDK session available; log the summary so it
            # appears in the conversation context for the next dispatch.
            _logger.info(
                "SummaryAction restore (prompt-only): no sdk_session; "
                "summary available in outputs for downstream steps"
            )

        return ActionResult(
            success=True,
            action_type=self.action_type,
            outputs={"summary": summary, "restored": True},
        )


def _effort_sent(
    profile: str | None, session_effort: Effort | None, usage_metadata: dict[str, object]
) -> Effort | None:
    """The effort the capture call sent: the session's on the SDK path, else the one-shot's."""
    return session_effort if is_sdk_profile(profile) else read_effort_sent(usage_metadata)


def _log_sources(
    context: ActionContext, *, is_sdk: bool, declared: list[str] | None, allows_tools: bool
) -> SummarySources:
    """Resolve the files this summary reads and log them, so the inputs are visible (#282)."""
    sources = summary_sources(
        context, is_sdk=is_sdk, declared_tools=declared, model_allows_tools=allows_tools
    )
    _logger.info(
        "summary step '%s' is pointed at %d file(s): %s",
        context.step_name,
        len(sources.paths),
        ", ".join(sources.paths) or "none",
    )
    return sources


async def _execute_summary(
    *,
    context: ActionContext,
    instructions: str,
    summary_model_alias: str | None,
    emit_destinations: list[EmitDestination],
    action_type: str,
) -> ActionResult:
    """Shared helper: capture summary once, dispatch to all emit destinations.

    Non-rotate emit failures log a warning but do not fail the action.
    A rotate emit failure halts the action with success=False.

    Branches on profile:
    - SDK profile (or None): uses sdk_session.capture_summary()
    - Non-SDK profile: uses capture_summary_via_profile() via the provider registry

    A rotate-only step with no SDK session is skipped: there is no session context to
    reset, so there is nothing to summarize for (#148). This lets a batch body end in
    ``summary: {emit: [rotate]}`` and still run on a non-SDK model.
    """
    rotate_only = bool(emit_destinations) and all(d.kind is EmitKind.ROTATE for d in emit_destinations)
    if context.sdk_session is None and rotate_only:
        _logger.info(
            "summary step '%s': rotate-only and no SDK session; nothing to reset, skipped",
            context.step_name,
        )
        return ActionResult(
            success=True,
            action_type=action_type,
            outputs={SKIPPED_KEY: "no SDK session to rotate"},
        )

    capture = require_capture(context.usage_capture, action_type)
    # Resolve model alias and profile.
    resolved: ResolvedModel | None = None
    model_id: str | None = None
    profile: str | None = None
    # No alias means no alias metadata to read, so the capability defaults to allow —
    # the same default-allow absence means everywhere else (slice 266).
    model_allows_tools = True
    effort: Effort | None = None
    try:
        if summary_model_alias:
            resolved = context.resolver.resolve_full(
                action_model=summary_model_alias,
                **step_effort_argument(context.params),
            )
            model_id, profile = resolved.model_id, resolved.profile
            model_allows_tools = resolved.allows_tools
            effort = resolved.effort
        if is_sdk_profile(profile) and context.sdk_session is not None:
            require_session_effort(context.params, context.step_name, context.sdk_session.effort)
    except EffortRefusedError as exc:
        # The message says what to change (slice 958 D1), so the step fails with it alone.
        _logger.warning("%s: step %s: %s", action_type, context.step_name, exc)
        return ActionResult(success=False, action_type=action_type, outputs={}, error=str(exc))

    # Validate: rotate emit is incompatible with non-SDK profiles.
    has_rotate = any(d.kind is EmitKind.ROTATE for d in emit_destinations)
    if has_rotate and not is_sdk_profile(profile):
        return ActionResult(
            success=False,
            action_type=action_type,
            outputs={},
            error=(f"rotate emit is incompatible with non-SDK summary profile {profile!r}"),
        )

    # Guard: SDK profile requires an active SDK session.
    if is_sdk_profile(profile) and context.sdk_session is None:
        return ActionResult(
            success=False,
            action_type=action_type,
            outputs={},
            error="summary action requires SDK execution mode for SDK-profile models",
        )

    # Guard: rotate emit also requires an SDK session (belt-and-suspenders —
    # already blocked above for non-SDK, but also catches SDK + missing session).
    if has_rotate and context.sdk_session is None:
        return ActionResult(
            success=False,
            action_type=action_type,
            outputs={},
            error="rotate emit requires an SDK session",
        )

    # `allowed_tools: []` asks for a tool-less summary. An SDK summary runs in the shared
    # session, whose tools are fixed; a provider that brings its own tools cannot drop
    # them. Refuse both before any model call (#306).
    if (
        resolve_allowed_tools(context, action_type) == []
        and profile is not None
        and model_id is not None
        and (
            refusal := tool_isolation_failure(
                action_type=action_type,
                step_name=context.step_name,
                model=model_id,
                profile_name=profile,
                route=DispatchRoute.SESSION if is_sdk_profile(profile) else DispatchRoute.AGENT,
            )
        )
    ):
        return refusal

    # Empty unless a non-SDK run was given tools; splatted into metadata below.
    tool_telemetry: dict[str, object] = {}
    # Slice 175: what the capture call spent, stamped on every result below.
    usage_metadata: dict[str, object] = {}
    usage_metadata_out: dict[str, object] = {}
    started = time.monotonic()
    session_effort: Effort | None = None  # set on the SDK path, before the call can fail
    try:
        if is_sdk_profile(profile):
            assert context.sdk_session is not None  # narrowed above
            restore_model = context.sdk_session.current_model
            session_effort = capture.effort_for_session(resolved, context.sdk_session.effort)
            sources = _log_sources(context, is_sdk=True, declared=None, allows_tools=True)
            reply = await context.sdk_session.capture_summary(
                instructions=with_artifact_section(instructions, sources.paths),
                summary_model=model_id,
                restore_model=restore_model,
            )
            summary = reply.text
            stamp(
                usage_metadata_out,
                capture.record_from_telemetry(
                    resolved,
                    reply.telemetry,
                    started=started,
                    model=model_id,
                    effort_sent=session_effort,
                ),
            )
        else:
            assert profile is not None  # narrowed by is_sdk_profile False
            from squadron.pipeline.summary_context import assemble_dispatch_context

            sources = _log_sources(
                context,
                is_sdk=False,
                declared=resolve_allowed_tools(context, action_type),
                allows_tools=model_allows_tools,
            )
            read_instructions = with_artifact_section(instructions, sources.paths)
            context_block = assemble_dispatch_context(context.prior_outputs)
            augmented_instructions = (
                f"{context_block}\n\n{read_instructions}" if context_block else read_instructions
            )
            summary, tool_telemetry = await capture_summary_via_profile_with_telemetry(
                instructions=augmented_instructions,
                model_id=model_id,
                profile=profile,
                allowed_tools=sources.tools,
                model_allows_tools=model_allows_tools,
                cwd=context.cwd,
                effort=effort,
                max_output_tokens=None if resolved is None else resolved.max_output_tokens,
                usage_metadata=usage_metadata,
            )
            stamp(
                usage_metadata_out,
                capture.record_from_message(
                    resolved,
                    usage_metadata,
                    started=started,
                    model=model_id,
                    effort_sent=read_effort_sent(usage_metadata),
                ),
            )
    except ProviderError as exc:
        # A named provider failure (issue 200): one ERROR line, no traceback.
        _logger.error("summary action: failed to capture summary: %s", exc)
        usage_metadata_out.update(usage_limit_stamp(exc))
        usage_metadata_out.update(cost_cap_stamp(exc))
        effort_sent = _effort_sent(profile, session_effort, usage_metadata)
        stamp_effort_sent(usage_metadata_out, effort_sent)
        if exc.telemetry is not None:
            stamp(
                usage_metadata_out,
                capture.record_from_telemetry(
                    resolved,
                    exc.telemetry,
                    started=started,
                    model=model_id,
                    effort_sent=effort_sent,
                ),
            )
        return ActionResult(
            success=False,
            action_type=action_type,
            outputs={},
            error=str(exc),
            metadata=usage_metadata_out,
        )
    except Exception as exc:  # noqa: BLE001
        # Boundary by design: this wraps SDK session dispatch (capture_summary)
        # or a separate provider dispatch (capture_summary_via_profile) —
        # both have open-ended raisable sets (transport, subprocess, provider
        # API errors). A capture failure must become a reported FAILED
        # ActionResult, not crash the pipeline. Logged for diagnosability.
        _logger.exception("summary action: failed to capture summary")
        return ActionResult(
            success=False,
            action_type=action_type,
            outputs={},
            error=str(exc),
        )

    stamp_effort_sent(usage_metadata_out, _effort_sent(profile, session_effort, usage_metadata))

    from squadron.pipeline.emit import EmitResult

    emit_results: list[EmitResult] = []
    for dest in emit_destinations:
        emit_fn = get_emit(dest.kind)
        result = await emit_fn(summary, dest, context)
        emit_results.append(result)
        if not result.ok and dest.kind is not EmitKind.ROTATE:
            _logger.warning("emit to %s failed (non-fatal): %s", dest.display(), result.detail)

    # Check for rotate failures — these fail the action.
    for dest, res in zip(emit_destinations, emit_results, strict=True):
        if dest.kind is EmitKind.ROTATE and not res.ok:
            return ActionResult(
                success=False,
                action_type=action_type,
                outputs={
                    "emit_results": [
                        {"destination": r.destination, "ok": r.ok, "detail": r.detail}
                        for r in emit_results
                    ]
                },
                error=res.detail,
                metadata=usage_metadata_out,
            )

    return ActionResult(
        success=True,
        action_type=action_type,
        outputs={
            "summary": summary,
            "instructions": instructions,
            "emit_results": [
                {"destination": r.destination, "ok": r.ok, "detail": r.detail} for r in emit_results
            ],
            "source_step_index": context.step_index,
            "source_step_name": context.step_name,
            "summary_model": model_id,
        },
        metadata={"summary_model": model_id or "", **tool_telemetry, **usage_metadata_out},
    )


register_action(ActionType.SUMMARY, SummaryAction())
