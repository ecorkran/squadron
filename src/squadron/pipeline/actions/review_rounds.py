"""What ``ReviewAction`` does for a review with ``round_scope: changes`` (954).

Filled out across the slice: the gating rule (D2, D3) here first; the later-round path
(D4 to D7) joins it in Part C.
"""

from __future__ import annotations

import asyncio
import logging
from collections.abc import Mapping, Sequence

from squadron.review.git_utils import run_git
from squadron.review.models import ReviewResult
from squadron.review.rounds.changed_lines import range_end
from squadron.review.rounds.gating_scope import apply_gating_scope
from squadron.review.rounds.scope import ROUND_SCOPE_KEY, RoundScope

_logger = logging.getLogger(__name__)

#: Review result metadata: the sha the review's diff range ends at (954 D5). The next
#: review's round range starts here; run state stores it, so a resumed run finds it.
RANGE_END_KEY = "review_range_end"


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


def stamp_range_end(metadata: dict[str, object], diff_range: str, cwd: str) -> None:
    """Record where ``diff_range`` ends, as a sha, in ``metadata`` (D5).

    A range that ends at a working-tree snapshot (#395) gives a tree sha, any other a
    commit sha. With no end, or when ``git rev-parse`` fails, nothing is stamped and one
    WARNING says so: the next review then runs as a first review (D4).
    """
    end = range_end(diff_range)
    if end is None:
        _logger.warning(
            "review: diff range %r has no end to record; the next round is a whole review", diff_range
        )
        return
    done = run_git(["rev-parse", "--verify", end], cwd=cwd)
    sha = done.stdout.strip() if done is not None and done.returncode == 0 else ""
    if not sha:
        _logger.warning(
            "review: git rev-parse %s failed; %s not recorded, so the next round is a whole review",
            end,
            RANGE_END_KEY,
        )
        return
    metadata[RANGE_END_KEY] = sha


async def stamp_range_end_off_thread(
    metadata: dict[str, object], inputs: Mapping[str, str], cwd: str
) -> None:
    """``stamp_range_end`` for a part's ``diff`` input, off the event loop."""
    await asyncio.to_thread(stamp_range_end, metadata, inputs["diff"], cwd)
