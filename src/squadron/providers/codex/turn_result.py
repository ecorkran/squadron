"""Collect a Codex turn's result, keeping the typed reason when the turn fails (#370).

The SDK's ``turn.run()`` raises a bare ``RuntimeError`` holding only the failure's message,
so a used-up account limit looks like any other failed turn. ``collect_turn`` reads the same
stream through the SDK's own collector and notes the completion event as it passes.
"""

from __future__ import annotations

from collections.abc import AsyncGenerator
from enum import StrEnum
from typing import TYPE_CHECKING, cast

from squadron.logging import get_logger
from squadron.providers.sdk.rate_limit import UsageLimitReached

if TYPE_CHECKING:
    from openai_codex import AsyncTurnHandle, TurnResult
    from openai_codex.models import Notification
    from openai_codex.types import TurnError

_log = get_logger("squadron.providers.codex.turn_result")


class CodexLimitCode(StrEnum):
    """``codexErrorInfo`` values of a turn that only waiting or adding credit can fix.

    A throttle (``rateLimitExceeded``) is not one: the SDK retries those itself.
    """

    USAGE_LIMIT = "usageLimitExceeded"
    API_KEY_SPEND_LIMIT = "apiKeySpendLimitExceeded"
    PROJECT_SPEND_LIMIT = "projectSpendLimitExceeded"
    ORGANIZATION_SPEND_LIMIT = "organizationSpendLimitExceeded"
    GATEWAY_SPEND_LIMIT = "gatewaySpendLimitExceeded"


def _limit_code(error: TurnError | None) -> CodexLimitCode | None:
    """The limit a failed turn's error names, or None for any other failure."""
    info = error.codex_error_info if error is not None else None
    # ``CodexErrorInfo`` is a root model: its root is an enum value or a detail object.
    value = getattr(getattr(info, "root", None), "value", None)
    if not isinstance(value, str) or value not in set(CodexLimitCode):
        return None
    return CodexLimitCode(value)


async def collect_turn(turn: AsyncTurnHandle) -> TurnResult:
    """Consume *turn*'s stream and return its result, as ``turn.run()`` does.

    Raises:
        UsageLimitReached: the turn failed on one of ``CodexLimitCode``. Codex reports no
            reset time, so ``resets_at`` is None.
        RuntimeError: any other failed turn, raised by the SDK with the runtime's message.
    """
    # Not public, and pinned in tests/providers/codex/test_sdk_surface.py. Reusing it keeps
    # the SDK's choice of final response; a copy of that rule here could drift unseen.
    from openai_codex._run import (
        _collect_async_turn_result,  # pyright: ignore[reportPrivateUsage]
    )
    from openai_codex.types import TurnCompletedNotification

    errors: list[TurnError | None] = []

    async def recording() -> AsyncGenerator[Notification]:
        events = cast("AsyncGenerator[Notification]", turn.stream())
        try:
            async for event in events:
                payload = event.payload
                if isinstance(payload, TurnCompletedNotification) and payload.turn.id == turn.id:
                    errors.append(payload.turn.error)
                yield event
        finally:
            # Closes the SDK's subscription for this turn.
            await events.aclose()

    stream = recording()
    try:
        return await _collect_async_turn_result(stream, turn_id=turn.id)
    except RuntimeError as exc:
        code = _limit_code(errors[-1] if errors else None)
        if code is None:
            raise
        _log.warning("Codex turn failed on a used-up limit (%s): %s", code.value, exc)
        raise UsageLimitReached(code.value, None, detail=str(exc)) from exc
    finally:
        await stream.aclose()
