"""Compact action — reduces context via the best available mechanism.

True CLI (sdk_session present): delegates to SDKExecutionSession.compact(),
which captures a summary, rotates to a fresh session, and seeds the summary back.

Prompt-only (sdk_session absent): dispatches /compact via claude_agent_sdk.query()
and awaits SystemMessage(subtype="compact_boundary") before returning.
"""

from __future__ import annotations

import asyncio
import datetime
import logging
import time
from typing import TYPE_CHECKING

import claude_agent_sdk
from claude_agent_sdk import SystemMessage

from squadron.pipeline.actions import ActionType, register_action
from squadron.pipeline.failure_kind import cost_cap_stamp
from squadron.pipeline.models import ActionContext, ActionResult, ValidationError
from squadron.pipeline.resolver import ResolvedModel
from squadron.pipeline.usage_capture import require_capture, stamp, stamp_effort_sent
from squadron.providers.errors import ProviderError
from squadron.providers.profiles import is_sdk_profile

if TYPE_CHECKING:
    from squadron.pipeline.sdk_session import SDKExecutionSession

_logger = logging.getLogger(__name__)

_DEFAULT_COMPACT_TIMEOUT_S = 120

__all__ = ["CompactAction"]


class CompactAction:
    """Pipeline action that reduces the current session's context."""

    @property
    def action_type(self) -> str:
        return ActionType.COMPACT

    def validate(self, config: dict[str, object]) -> list[ValidationError]:
        errors: list[ValidationError] = []
        instructions = config.get("instructions")
        if instructions is not None and not isinstance(instructions, str):
            errors.append(
                ValidationError(
                    field="instructions",
                    message="'instructions' must be a string",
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
        return errors

    async def execute(self, context: ActionContext) -> ActionResult:
        instructions_raw = context.params.get("instructions")
        instructions = str(instructions_raw) if instructions_raw is not None else ""

        if context.sdk_session is not None:
            return await self._execute_sdk_rotate(context, context.sdk_session, instructions)
        return await self._execute_prompt_only(context, instructions)

    async def _execute_sdk_rotate(
        self, context: ActionContext, session: SDKExecutionSession, instructions: str
    ) -> ActionResult:
        """True CLI: rotate the session via SDKExecutionSession.compact()."""
        resolved = self._resolve_summary_model(context)
        summary_model = resolved.model_id if resolved is not None else None
        restore_model = session.current_model
        capture = require_capture(context.usage_capture, self.action_type)
        # The summary turn runs on the session's own effort, whatever the compact alias
        # says, so that is the effort sent (slice 420 D2). An alias that configures a
        # different effort is warned about once; one that sets none says nothing to drop.
        effort_sent = session.effort
        if resolved is not None and resolved.effort is not None:
            capture.note_session_mismatch(resolved.alias, resolved.effort, effort_sent)

        started = time.monotonic()
        try:
            reply = await session.compact(
                instructions=instructions,
                summary_model=summary_model,
                restore_model=restore_model,
            )
        except Exception as exc:
            _logger.exception("CompactAction: sdk rotate failed in step %s", context.step_name)
            failed_metadata: dict[str, object] = {}
            stamp_effort_sent(failed_metadata, effort_sent)
            # A rotation refused at the run's budget ends the run at the cap (slice 951 D10).
            failed_metadata.update(cost_cap_stamp(exc))
            # Whatever failed after the capture, the capture was real spend and is recorded.
            if isinstance(exc, ProviderError) and exc.telemetry is not None:
                stamp(
                    failed_metadata,
                    capture.record_from_telemetry(
                        resolved,
                        exc.telemetry,
                        started=started,
                        model=summary_model,
                        effort_sent=effort_sent,
                    ),
                )
            return ActionResult(
                success=False,
                action_type=self.action_type,
                outputs={},
                error=str(exc),
                metadata=failed_metadata,
            )

        metadata: dict[str, object] = {}
        stamp(
            metadata,
            capture.record_from_telemetry(
                resolved,
                reply.telemetry,
                started=started,
                model=summary_model,
                effort_sent=effort_sent,
            ),
        )
        stamp_effort_sent(metadata, effort_sent)
        return ActionResult(
            success=True,
            action_type=self.action_type,
            outputs={},
            metadata=metadata,
        )

    @staticmethod
    def _resolve_summary_model(context: ActionContext) -> ResolvedModel | None:
        """The Claude model that writes the summary, or None for the session's own.

        A step without a ``model`` gets the run's ``model`` parameter, which may name
        another provider's model. The summary is a turn of the live Claude session, so
        such a model cannot write it; the session's model does, and that is logged.
        """
        name = context.params.get("model")
        if name is None:
            return None
        resolved = context.resolver.resolve_full(action_model=str(name))
        if is_sdk_profile(resolved.profile):
            return resolved
        _logger.warning(
            "compact step %s: model %s runs on profile %s, not on the Claude session; "
            "the session's own model writes the summary",
            context.step_name,
            name,
            resolved.profile,
        )
        return None

    async def _execute_prompt_only(self, context: ActionContext, instructions: str) -> ActionResult:
        """Prompt-only: dispatch /compact via query() and await compact_boundary."""
        prompt = "/compact"
        if instructions:
            prompt = f"/compact {instructions}"

        timeout_s = _DEFAULT_COMPACT_TIMEOUT_S
        timeout_raw = context.params.get("_compact_timeout_s")
        if isinstance(timeout_raw, (int, float)):
            timeout_s = float(timeout_raw)

        pre_tokens: int | None = None
        trigger: str | None = None

        try:

            async def _await_boundary() -> None:
                nonlocal pre_tokens, trigger
                async for message in claude_agent_sdk.query(
                    prompt=prompt,
                    options=claude_agent_sdk.ClaudeAgentOptions(max_turns=1),
                ):
                    if isinstance(message, SystemMessage) and message.subtype == "compact_boundary":
                        meta = message.data.get("compact_metadata", {})
                        pre_tokens = meta.get("pre_tokens")
                        trigger = meta.get("trigger")
                        _logger.debug(
                            "CompactAction: compact_boundary received pre_tokens=%s trigger=%s",
                            pre_tokens,
                            trigger,
                        )
                        return

            await asyncio.wait_for(_await_boundary(), timeout=timeout_s)
        except TimeoutError as exc:
            raise TimeoutError(
                f"CompactAction: compact_boundary not received within {timeout_s}s"
            ) from exc
        except Exception as exc:
            _logger.exception(
                "CompactAction: prompt-only compact failed in step %s",
                context.step_name,
            )
            return ActionResult(
                success=False,
                action_type=self.action_type,
                outputs={},
                error=str(exc),
            )

        compacted_at = datetime.datetime.now(tz=datetime.UTC).isoformat()
        return ActionResult(
            success=True,
            action_type=self.action_type,
            outputs={
                "pre_tokens": pre_tokens,
                "trigger": trigger,
                "compacted_at": compacted_at,
            },
        )


register_action(ActionType.COMPACT, CompactAction())
