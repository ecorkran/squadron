"""What ``ReviewAction`` does for a review with ``round_scope: changes`` (954).

Filled out across the slice: the gating rule (D2, D3) here first; the later-round path
(D4 to D7) joins it in Part C.
"""

from __future__ import annotations

import asyncio
from collections.abc import Mapping, Sequence

from squadron.review.models import ReviewResult
from squadron.review.rounds.gating_scope import apply_gating_scope
from squadron.review.rounds.scope import ROUND_SCOPE_KEY, RoundScope


class RoundScopeError(Exception):
    """A review's ``round_scope`` cannot be honored; the step fails before any model call."""


def round_scope_of(params: Mapping[str, object]) -> RoundScope:
    """The review's ``round_scope`` param; ``whole`` when the step sets none."""
    raw = params.get(ROUND_SCOPE_KEY)
    if raw is None:
        return RoundScope.WHOLE
    try:
        return RoundScope(str(raw))
    except ValueError as exc:
        raise RoundScopeError(
            f"'{ROUND_SCOPE_KEY}' must be one of {[s.value for s in RoundScope]}, got {raw!r}"
        ) from exc


def require_diff(scope: RoundScope, parts: Sequence[Mapping[str, str]], step_name: str) -> None:
    """Refuse ``round_scope: changes`` on a review with no ``diff`` input (D4, D10)."""
    if scope is RoundScope.CHANGES and not all(part.get("diff") for part in parts):
        raise RoundScopeError(
            f"step '{step_name}': '{ROUND_SCOPE_KEY}: {RoundScope.CHANGES}' needs a diff to "
            f"measure changed lines against; this review has none (a document review takes none)"
        )


async def apply_scope_to_result(result: ReviewResult, inputs: Mapping[str, str], cwd: str) -> None:
    """Move the findings outside the change out of ``result`` (D2), off the event loop."""
    await asyncio.to_thread(apply_gating_scope, result, inputs["diff"], cwd)
