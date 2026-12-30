"""A failed Codex turn keeps its typed reason (#370), checked against the real SDK.

The events here are the real SDK's models and they go through its own collector, so a
change in either shows up as a failure in this file.
"""

from __future__ import annotations

from collections.abc import AsyncIterator
from typing import TYPE_CHECKING, cast

import pytest
from openai_codex.models import Notification
from openai_codex.types import TurnCompletedNotification, TurnStatus

from squadron.providers.codex.turn_result import CodexLimitCode, collect_turn
from squadron.providers.sdk.rate_limit import UsageLimitReached

if TYPE_CHECKING:
    from openai_codex import AsyncTurnHandle

_TURN_ID = "turn-1"
# The message of the failure in issue #370.
_OUT_OF_CREDITS = "Your workspace is out of credits. Add credits to continue."


class _Handle:
    """The part of ``AsyncTurnHandle`` a turn's result is read through."""

    id = _TURN_ID

    def __init__(self, turn: dict[str, object]) -> None:
        payload = TurnCompletedNotification.model_validate(
            {"threadId": "thread-1", "turn": {"id": _TURN_ID, "items": [], **turn}}
        )
        self._events = [Notification(method="turn/completed", payload=payload)]
        self.closed = False

    async def stream(self) -> AsyncIterator[Notification]:
        try:
            for event in self._events:
                yield event
        finally:
            self.closed = True


def _failed(error_info: object | None, message: str = _OUT_OF_CREDITS) -> _Handle:
    error: dict[str, object] = {"message": message}
    if error_info is not None:
        error["codexErrorInfo"] = error_info
    return _Handle({"status": "failed", "error": error})


async def _collect(handle: _Handle) -> object:
    return await collect_turn(cast("AsyncTurnHandle", handle))


@pytest.mark.asyncio
@pytest.mark.parametrize("code", list(CodexLimitCode))
async def test_a_used_up_limit_is_a_usage_limit(code: CodexLimitCode) -> None:
    handle = _failed(code.value)

    with pytest.raises(UsageLimitReached) as exc_info:
        await _collect(handle)

    assert exc_info.value.limit_type == code.value
    assert exc_info.value.resets_at is None  # Codex reports no reset time
    assert _OUT_OF_CREDITS in str(exc_info.value)
    assert handle.closed


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "error_info",
    [None, "serverOverloaded", "rateLimitExceeded", {"httpConnectionFailed": {"httpStatusCode": 500}}],
    ids=["no-info", "overloaded", "throttle", "detail-object"],
)
async def test_any_other_failed_turn_raises_as_the_sdk_does(error_info: object | None) -> None:
    handle = _failed(error_info, message="unexpected status 500")

    with pytest.raises(RuntimeError, match="unexpected status 500"):
        await _collect(handle)

    assert handle.closed


@pytest.mark.asyncio
async def test_a_completed_turn_returns_the_sdk_result() -> None:
    handle = _Handle({"status": "completed"})

    result = await collect_turn(cast("AsyncTurnHandle", handle))

    assert result.status is TurnStatus.completed
    assert result.id == _TURN_ID
    assert handle.closed


def test_every_limit_code_is_a_value_the_sdk_defines() -> None:
    from openai_codex.generated.v2_all import CodexErrorInfoValue

    defined = {member.value for member in CodexErrorInfoValue}
    assert {code.value for code in CodexLimitCode} <= defined
