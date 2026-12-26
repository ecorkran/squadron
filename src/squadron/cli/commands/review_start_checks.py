"""What a background review checks before its start, and the kinds of its failures (484 D3)."""

from __future__ import annotations

from squadron.pipeline.start_failure_kind import StartFailureKind
from squadron.review.git_utils import EmptyScopeCase, EmptyScopeError

_EMPTY_SCOPE_KINDS: dict[EmptyScopeCase, StartFailureKind] = {
    EmptyScopeCase.NO_CHANGES: StartFailureKind.NOTHING_TO_REVIEW,
    EmptyScopeCase.ALL_EXCLUDED: StartFailureKind.NOTHING_TO_REVIEW,
    EmptyScopeCase.INVALID_EXCLUDE_PATTERN: StartFailureKind.INVALID_PARAMETER,
    EmptyScopeCase.UNCOMPUTABLE: StartFailureKind.INVALID_PARAMETER,
}


def empty_scope_kind(error: EmptyScopeError) -> StartFailureKind:
    """An empty range is told from an unknown ref: git checks an explicit range only there."""
    return _EMPTY_SCOPE_KINDS[error.case]
