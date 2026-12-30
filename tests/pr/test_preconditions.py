"""Tests for the head-branch precondition: what to push, what to refuse, and the push."""

from __future__ import annotations

from unittest.mock import MagicMock

import pytest

from squadron.codehost.errors import HostCommandTimeoutError
from squadron.codehost.git_refs import GIT_FETCH_TIMEOUT_SECONDS
from squadron.codehost.models import RepositoryLocator
from squadron.codehost.remotes import GIT_QUERY_TIMEOUT_SECONDS
from squadron.core.process_runner import ProcessResult, ProcessTimedOutError
from squadron.pr.preconditions import (
    HeadBranchDivergedError,
    HeadBranchProtectedError,
    HeadPush,
    HeadPushFailedError,
    HeadShaUnreadableError,
    plan_head_push,
    push_head,
    refuse_protected_head,
)
from tests.codehost.fake_runner import FakeProcessRunner

LOCATOR = RepositoryLocator(
    host="github.com", owner="ecorkran", repository="squadron", remote_name="origin"
)
HEAD = "385-slice.create-a-pr-with-a-good-message"
LOCAL_SHA = "a" * 40
REMOTE_SHA = "b" * 40
IS_ANCESTOR = ["git", "merge-base", "--is-ancestor", REMOTE_SHA, LOCAL_SHA]


def _host(runner: FakeProcessRunner, *, branch_exists: bool) -> MagicMock:
    host = MagicMock()
    host.runner = runner
    host.branch_exists.return_value = branch_exists
    return host


def _result(returncode: int = 0, stdout: str = "", stderr: str = "") -> ProcessResult:
    return ProcessResult(argv=(), returncode=returncode, stdout=stdout, stderr=stderr)


def _ls_remote_ok(sha: str) -> ProcessResult:
    return _result(stdout=f"{sha}\trefs/heads/{HEAD}\n")


def _plan(host: MagicMock) -> HeadPush | None:
    return plan_head_push(host, LOCATOR, head=HEAD, local_sha=LOCAL_SHA, cwd=".")


def test_branch_absent_plans_a_push_that_sets_upstream() -> None:
    runner = FakeProcessRunner([])

    push = _plan(_host(runner, branch_exists=False))

    assert push is not None
    assert push.argv == ["git", "push", "-u", "origin", HEAD]
    assert runner.calls == []


def test_host_at_the_local_commit_plans_no_push() -> None:
    runner = FakeProcessRunner([(["git", "ls-remote"], _ls_remote_ok(LOCAL_SHA))])

    assert _plan(_host(runner, branch_exists=True)) is None


def test_host_behind_local_plans_a_plain_push() -> None:
    runner = FakeProcessRunner(
        [(["git", "ls-remote"], _ls_remote_ok(REMOTE_SHA)), (IS_ANCESTOR, _result(0))]
    )

    push = _plan(_host(runner, branch_exists=True))

    assert push is not None
    assert push.argv == ["git", "push", "origin", HEAD]


@pytest.mark.parametrize("returncode", [1, 128], ids=["not-an-ancestor", "commit-unknown-locally"])
def test_host_commits_the_local_branch_lacks_are_refused_naming_both_shas(returncode: int) -> None:
    runner = FakeProcessRunner(
        [(["git", "ls-remote"], _ls_remote_ok(REMOTE_SHA)), (IS_ANCESTOR, _result(returncode))]
    )

    with pytest.raises(HeadBranchDivergedError) as exc_info:
        _plan(_host(runner, branch_exists=True))

    message = str(exc_info.value)
    assert REMOTE_SHA in message
    assert LOCAL_SHA in message
    assert not any(call.argv[:2] == ("git", "push") for call in runner.calls)


def test_ls_remote_returning_no_ref_is_refused_not_pushed() -> None:
    runner = FakeProcessRunner([(["git", "ls-remote"], _result())])

    with pytest.raises(HeadShaUnreadableError):
        _plan(_host(runner, branch_exists=True))


def test_ls_remote_timeout_refuses_rather_than_silently_passing() -> None:
    runner = FakeProcessRunner(
        [
            (
                ["git", "ls-remote"],
                ProcessTimedOutError(["git", "ls-remote"], GIT_QUERY_TIMEOUT_SECONDS),
            )
        ]
    )

    with pytest.raises(HostCommandTimeoutError):
        _plan(_host(runner, branch_exists=True))


def test_git_queries_carry_the_git_query_timeout() -> None:
    runner = FakeProcessRunner(
        [(["git", "ls-remote"], _ls_remote_ok(REMOTE_SHA)), (IS_ANCESTOR, _result(0))]
    )

    _plan(_host(runner, branch_exists=True))

    assert [call.timeout for call in runner.calls] == [GIT_QUERY_TIMEOUT_SECONDS] * 2


def test_protected_head_is_refused_with_its_reason() -> None:
    push = HeadPush(remote_name="origin", head="main", set_upstream=False)

    with pytest.raises(HeadBranchProtectedError) as exc_info:
        refuse_protected_head(push, {"main": "the host's default branch"})

    assert "the host's default branch" in str(exc_info.value)
    assert exc_info.value.fix_hint is None


def test_unprotected_head_is_not_refused() -> None:
    push = HeadPush(remote_name="origin", head=HEAD, set_upstream=True)

    refuse_protected_head(push, {"main": "the host's default branch"})


def test_push_runs_the_planned_argv_without_force_under_the_network_timeout() -> None:
    push = HeadPush(remote_name="origin", head=HEAD, set_upstream=True)
    runner = FakeProcessRunner([(push.argv, _result())])

    push_head(_host(runner, branch_exists=False), push, cwd="/repo")

    (call,) = runner.calls
    assert call.argv == ("git", "push", "-u", "origin", HEAD)
    assert call.cwd == "/repo"
    assert call.timeout == GIT_FETCH_TIMEOUT_SECONDS
    assert not any("force" in arg or arg.startswith("+") for arg in call.argv)


def test_failed_push_raises_with_gits_own_message() -> None:
    push = HeadPush(remote_name="origin", head=HEAD, set_upstream=False)
    rejection = "! [rejected] (non-fast-forward)\nerror: failed to push some refs"
    runner = FakeProcessRunner([(push.argv, _result(1, stderr=rejection))])

    with pytest.raises(HeadPushFailedError) as exc_info:
        push_head(_host(runner, branch_exists=True), push, cwd=".")

    assert rejection in str(exc_info.value)
    assert len(runner.calls) == 1, "a failed push is not retried"


def test_push_timeout_is_a_host_timeout() -> None:
    push = HeadPush(remote_name="origin", head=HEAD, set_upstream=False)
    runner = FakeProcessRunner(
        [(push.argv, ProcessTimedOutError(push.argv, GIT_FETCH_TIMEOUT_SECONDS))]
    )

    with pytest.raises(HostCommandTimeoutError):
        push_head(_host(runner, branch_exists=True), push, cwd=".")
