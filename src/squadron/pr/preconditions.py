"""The head-branch precondition: the host's copy must be the commit being described.

``sq pr create`` pushes the head branch itself when the host lacks it or is
behind it (the Project Manager reversed 386 D3 on 2026-12-22). It never
forces, and never pushes a protected branch: a host copy holding commits the
local branch lacks is a refusal. Everything here runs before any model call.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import dataclass

from squadron.codehost.errors import CodeHostError, HostCommandTimeoutError
from squadron.codehost.git_refs import GIT_FETCH_TIMEOUT_SECONDS
from squadron.codehost.models import RepositoryLocator
from squadron.codehost.protocol import CodeHost
from squadron.codehost.remotes import GIT_QUERY_TIMEOUT_SECONDS
from squadron.core.process_runner import ProcessNotFoundError, ProcessResult, ProcessTimedOutError

#: A push moves data over the network, as a fetch does; the query bound is too tight.
GIT_PUSH_TIMEOUT_SECONDS = GIT_FETCH_TIMEOUT_SECONDS

#: ``git merge-base --is-ancestor`` exits 0 when the first commit is an ancestor.
_IS_ANCESTOR_EXIT_CODE = 0


class HeadBranchDivergedError(CodeHostError):
    """The host's copy of the head branch has commits the local branch lacks."""


class HeadShaUnreadableError(CodeHostError):
    """The host has the head branch, but its commit could not be read."""


class HeadBranchProtectedError(CodeHostError):
    """The head branch needs a push, and it is one ``sq pr create`` never pushes."""


class HeadPushFailedError(CodeHostError):
    """``git push`` of the head branch exited non-zero."""


class GitUnavailableError(CodeHostError):
    """The local ``git`` binary could not be invoked at all."""


@dataclass(frozen=True)
class HeadPush:
    """The push that brings the host's head branch to the local commit."""

    remote_name: str
    head: str
    #: True when the branch is new to the host, so the push also sets upstream.
    set_upstream: bool

    @property
    def argv(self) -> list[str]:
        """The ``git push`` command. Never forced: git rejects a non-fast-forward."""
        upstream = ["-u"] if self.set_upstream else []
        return ["git", "push", *upstream, self.remote_name, self.head]


def plan_head_push(
    host: CodeHost,
    locator: RepositoryLocator,
    *,
    head: str,
    local_sha: str,
    cwd: str,
) -> HeadPush | None:
    """The push *head* needs before a pull request can describe ``local_sha``.

    ``None`` when the host is already at ``local_sha``. A branch the host
    lacks needs a push that sets upstream; a host copy that is an ancestor of
    ``local_sha`` needs a plain push. A host copy that is not an ancestor
    (or whose commit this clone does not have) holds commits the local branch
    lacks, so a push would be rejected or need force: that is a refusal.

    The git queries go through the adapter's own process-runner seam,
    bounded by ``GIT_QUERY_TIMEOUT_SECONDS`` (386 D2).
    """
    if not host.branch_exists(locator, head):
        return HeadPush(remote_name=locator.remote_name, head=head, set_upstream=True)

    remote_sha = _remote_head_sha(host, locator, head=head, cwd=cwd)
    if remote_sha is None:
        raise HeadShaUnreadableError(
            f"Branch {head!r} exists on the host, but `git ls-remote {locator.remote_name}` "
            "reported no commit for it.",
            fix_hint=f"Check that remote {locator.remote_name!r} is reachable, then run again.",
        )
    if remote_sha == local_sha:
        return None

    ancestry = _run_git(
        host,
        ["git", "merge-base", "--is-ancestor", remote_sha, local_sha],
        cwd=cwd,
        timeout=GIT_QUERY_TIMEOUT_SECONDS,
    )
    if ancestry.returncode != _IS_ANCESTOR_EXIT_CODE:
        raise HeadBranchDivergedError(
            f"Branch {head!r} on the host is at {remote_sha!r}, which local {local_sha!r} "
            "does not contain: the host has commits this branch lacks, so a push would be "
            "rejected or need force.",
            fix_hint=f"Integrate {locator.remote_name}/{head} into the local branch, then run again.",
        )
    return HeadPush(remote_name=locator.remote_name, head=head, set_upstream=False)


def refuse_protected_head(push: HeadPush, protected: Mapping[str, str]) -> None:
    """Refuse *push* when its branch is one ``sq pr create`` never pushes.

    *protected* maps each such branch to why it is protected. No fix hint
    carries a ``git push``: pushing these is the operator's own decision.
    """
    reason = protected.get(push.head)
    if reason is None:
        return
    raise HeadBranchProtectedError(
        f"Branch {push.head!r} on {push.remote_name} is not at the local commit, and "
        f"`sq pr create` never pushes {reason}."
    )


def push_head(host: CodeHost, push: HeadPush, *, cwd: str) -> None:
    """Run *push* once. A non-zero exit raises with git's own message; no retry."""
    result = _run_git(host, push.argv, cwd=cwd, timeout=GIT_PUSH_TIMEOUT_SECONDS)
    if result.returncode != 0:
        detail = result.stderr.strip() or result.stdout.strip()
        raise HeadPushFailedError(f"`{' '.join(push.argv)}` failed:\n{detail}")


def _run_git(host: CodeHost, argv: Sequence[str], *, cwd: str, timeout: float) -> ProcessResult:
    """Run a git command through the host's runner, naming the two ways it cannot answer."""
    try:
        return host.runner.run(argv, cwd=cwd, timeout=timeout)
    except ProcessNotFoundError as exc:
        raise GitUnavailableError(
            "git is not on PATH", fix_hint="Install git and ensure it is on PATH."
        ) from exc
    except ProcessTimedOutError as exc:
        raise HostCommandTimeoutError(exc.argv, exc.timeout) from exc


def _remote_head_sha(host: CodeHost, locator: RepositoryLocator, *, head: str, cwd: str) -> str | None:
    """The sha the host reports for ``head``, or ``None`` if it reports none."""
    result = _run_git(
        host,
        ["git", "ls-remote", locator.remote_name, f"refs/heads/{head}"],
        cwd=cwd,
        timeout=GIT_QUERY_TIMEOUT_SECONDS,
    )
    if result.returncode != 0 or not result.stdout.strip():
        return None
    line = result.stdout.splitlines()[0]
    sha, _, _ = line.partition("\t")
    return sha.strip() or None
