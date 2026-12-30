"""What a background review checks before its start, and the kinds of its failures (484 D3)."""

from __future__ import annotations

import shutil
from pathlib import Path

from squadron.cli.background.start_failure import printed_failure
from squadron.codehost.errors import (
    AmbiguousBranchPullRequestsError,
    AmbiguousHostRemoteError,
    CodeHostError,
    ForeignRepositoryError,
    GitHubCliMissingError,
    HostRequestRejectedError,
    HostUnauthenticatedError,
    NoHostRemoteError,
    NoOpenPullRequestForBranchError,
    PullRequestNotFoundError,
    TargetSyntaxError,
    TargetUnresolvableError,
)
from squadron.core.process_runner import ProcessTimedOutError
from squadron.pipeline.start_failure_kind import StartFailureKind
from squadron.review.git_utils import EmptyScopeCase, EmptyScopeError

#: What all calls to the code host before the start may take together. The launcher waits
#: longer than this for the start (``READY_TIMEOUT_S``).
HOST_CALLS_LIMIT_S = 15.0

_EMPTY_SCOPE_KINDS: dict[EmptyScopeCase, StartFailureKind] = {
    EmptyScopeCase.NO_CHANGES: StartFailureKind.NOTHING_TO_REVIEW,
    EmptyScopeCase.ALL_EXCLUDED: StartFailureKind.NOTHING_TO_REVIEW,
    EmptyScopeCase.INVALID_EXCLUDE_PATTERN: StartFailureKind.INVALID_PARAMETER,
    EmptyScopeCase.UNCOMPUTABLE: StartFailureKind.INVALID_PARAMETER,
}


def empty_scope_kind(error: EmptyScopeError, *, fetched: bool = False) -> StartFailureKind:
    """An empty range is told from an unknown ref: git checks an explicit range only there.

    A *fetched* range is not the caller's, so it is git that failed when it cannot be read.
    """
    if fetched and error.case is EmptyScopeCase.UNCOMPUTABLE:
        return StartFailureKind.GIT_FAILED
    return _EMPTY_SCOPE_KINDS[error.case]


#: By exact type: a kind that is not here is not inherited from a base class.
_CODE_HOST_KINDS: dict[type[Exception], StartFailureKind] = {
    GitHubCliMissingError: StartFailureKind.GH_MISSING,
    HostUnauthenticatedError: StartFailureKind.MISSING_CREDENTIAL,
    TargetSyntaxError: StartFailureKind.INVALID_PARAMETER,
    PullRequestNotFoundError: StartFailureKind.TARGET_NOT_FOUND,
    NoOpenPullRequestForBranchError: StartFailureKind.TARGET_NOT_FOUND,
    AmbiguousBranchPullRequestsError: StartFailureKind.TARGET_NOT_FOUND,
    ForeignRepositoryError: StartFailureKind.TARGET_NOT_FOUND,
    NoHostRemoteError: StartFailureKind.TARGET_NOT_FOUND,
    AmbiguousHostRemoteError: StartFailureKind.TARGET_NOT_FOUND,
    TargetUnresolvableError: StartFailureKind.TARGET_NOT_FOUND,
}

#: What ``gh`` gives, as a GraphQL ``NOT_FOUND``, for a number that does not exist.
_NOT_FOUND_STATUS = 404


def code_host_kind(error: CodeHostError | ProcessTimedOutError) -> StartFailureKind:
    """The kind of a failure to resolve a pull request. A ``git`` call can time out by itself."""
    if isinstance(error, HostRequestRejectedError) and error.status == _NOT_FOUND_STATUS:
        return StartFailureKind.TARGET_NOT_FOUND
    return _CODE_HOST_KINDS.get(type(error), StartFailureKind.HOST_FAILED)


def code_host_message(error: CodeHostError | ProcessTimedOutError) -> str:
    """The text of *error* with its hint, for a reader who does not see the terminal."""
    hint = error.fix_hint if isinstance(error, CodeHostError) else None
    return f"{error}\n{hint}" if hint else str(error)


def check_git() -> None:
    """Refuse the start without ``git``, which else looks like a ref that does not exist."""
    if shutil.which("git") is None:
        raise printed_failure(
            StartFailureKind.GIT_MISSING,
            "git is not installed or not on PATH, and this review needs it.",
        )


def require_rules_file(path: str) -> None:
    """Exit when there is no rules file at *path*."""
    if not Path(path).is_file():
        raise printed_failure(StartFailureKind.INVALID_PARAMETER, f"Rules file not found: {path}")


def check_rules_file(path: str | None) -> None:
    """Refuse the start when the rules file at *path* is not there or is not readable text."""
    if not path:
        return
    require_rules_file(path)
    try:
        Path(path).read_text()
    except (OSError, UnicodeDecodeError) as exc:
        raise printed_failure(
            StartFailureKind.INVALID_PARAMETER, f"Rules file cannot be read: {path}: {exc}"
        ) from exc
