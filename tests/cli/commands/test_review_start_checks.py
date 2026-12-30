"""Tests for the kinds of failure a background review can start with (484 D3)."""

from __future__ import annotations

import inspect
from pathlib import Path

import pytest

import tests.codehost
from squadron.cli.commands.review_start_checks import code_host_kind, code_host_message
from squadron.codehost import errors
from squadron.codehost.errors import CodeHostError, HostRequestRejectedError
from squadron.codehost.github_cli import GitHubCli
from squadron.codehost.models import RepositoryLocator
from squadron.codehost.targets import parse_target
from squadron.core.process_runner import ProcessResult, ProcessTimedOutError
from squadron.pipeline.start_failure_kind import StartFailureKind
from tests.codehost.fake_runner import FakeProcessRunner

GH_FIXTURES = Path(tests.codehost.__file__).parent / "fixtures" / "gh"

#: Every error that is not `host_failed`. A new class has to be looked at, so the rest is a list too.
KINDS = {
    "GitHubCliMissingError": StartFailureKind.GH_MISSING,
    "HostUnauthenticatedError": StartFailureKind.MISSING_CREDENTIAL,
    "TargetSyntaxError": StartFailureKind.INVALID_PARAMETER,
    "PullRequestNotFoundError": StartFailureKind.TARGET_NOT_FOUND,
    "NoOpenPullRequestForBranchError": StartFailureKind.TARGET_NOT_FOUND,
    "AmbiguousBranchPullRequestsError": StartFailureKind.TARGET_NOT_FOUND,
    "ForeignRepositoryError": StartFailureKind.TARGET_NOT_FOUND,
    "NoHostRemoteError": StartFailureKind.TARGET_NOT_FOUND,
    "AmbiguousHostRemoteError": StartFailureKind.TARGET_NOT_FOUND,
    "TargetUnresolvableError": StartFailureKind.TARGET_NOT_FOUND,
}
HOST_FAILED = {
    "CodeHostError",
    "HostCommandTimeoutError",
    "HostRequestRejectedError",
    "HostResponseMalformedError",
    "HostUnreachableError",
    "IssueNotFoundError",
    "IssueTooLargeError",
    "NoMergeBaseError",
    "OperatorUnidentifiedError",
    "PullRequestCreationRejectedError",
    "PullRequestHeadUnavailableError",
    "RefMovedSinceResolutionError",
    "RefNotFetchableError",
    "ReferenceIsPullRequestError",
    "ReviewPostRejectedError",
    "ReviewThreadsTruncatedError",
}

ERROR_CLASSES = {
    name: member
    for name, member in inspect.getmembers(errors, inspect.isclass)
    if issubclass(member, CodeHostError)
}


def _bare(error_class: type[CodeHostError]) -> CodeHostError:
    """An error of the class without its constructor: only the type counts here."""
    error = error_class.__new__(error_class)
    if isinstance(error, HostRequestRejectedError):
        error.status = 500
    return error


def test_the_table_has_every_error() -> None:
    assert KINDS.keys() | HOST_FAILED == ERROR_CLASSES.keys()


@pytest.mark.parametrize("name", sorted(ERROR_CLASSES))
def test_each_error_has_its_kind(name: str) -> None:
    expected = KINDS.get(name, StartFailureKind.HOST_FAILED)
    assert code_host_kind(_bare(ERROR_CLASSES[name])) is expected


def test_a_number_that_does_not_exist_is_not_found() -> None:
    body = (GH_FIXTURES / "graphql-notfound.json").read_text(encoding="utf-8")
    answer = ProcessResult(argv=(), returncode=1, stdout=body, stderr="")
    host = GitHubCli(FakeProcessRunner([(["gh", "api", "graphql"], answer)]), frozenset({"github.com"}))
    locator = RepositoryLocator(host="github.com", owner="o", repository="r", remote_name="origin")
    with pytest.raises(HostRequestRejectedError) as raised:
        host.resolve_pull_request(locator, parse_target("99999"), cwd="/repo")
    assert code_host_kind(raised.value) is StartFailureKind.TARGET_NOT_FOUND


def test_a_git_call_that_ran_out_of_time_is_a_failed_host() -> None:
    error = ProcessTimedOutError(["git", "remote"], 3)
    assert code_host_kind(error) is StartFailureKind.HOST_FAILED
    assert code_host_message(error) == "git remote exceeded 3s"


def test_the_message_keeps_the_hint() -> None:
    assert code_host_message(CodeHostError("No access.", fix_hint="Run gh auth login.")) == (
        "No access.\nRun gh auth login."
    )
    assert code_host_message(CodeHostError("No access.")) == "No access."
