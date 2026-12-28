"""A real throwaway checkout with a scripted ``gh``, for the PR review tests.

Real git (worktrees, fetch, diff) runs through ``SubprocessRunner``; only the GitHub
calls are answered from a script. Shared by the worktree tests (382) and the judge
tests (389).
"""

from __future__ import annotations

import json
import subprocess
from collections.abc import Mapping, Sequence
from pathlib import Path

import pytest

from squadron.codehost.git_refs import FETCH_COMMAND
from squadron.core.process_runner import ProcessResult, SubprocessRunner

GITHUB = "github.com"

GhScript = Sequence[tuple[list[str], ProcessResult]]


def run_git(args: list[str], cwd: Path) -> None:
    subprocess.run(["git", *args], cwd=cwd, check=True, capture_output=True, text=True)


class HybridRunner:
    """Dispatches gh calls to a scripted fake, git calls to the real SubprocessRunner.

    ``GitHubCli`` takes one runner for both gh and git calls; this test wants real git
    (to genuinely exercise worktree creation) without a live GitHub API, so gh calls are
    intercepted and answered from a script while everything else reaches a real
    subprocess.
    """

    def __init__(self, gh_script: list[tuple[list[str], ProcessResult]]) -> None:
        self._gh_script = list(gh_script)
        self._real = SubprocessRunner()
        self.calls: list[tuple[str, ...]] = []
        # "origin" carries a github.com URL so remote selection resolves it, but that
        # URL does not exist — real 'git fetch origin ...' is redirected to this same
        # local repository (its refs already have the base/head commits) instead of
        # hitting the network.
        self._real_origin: str | None = None

    def use_local_origin(self, path: str) -> None:
        self._real_origin = path

    def run(
        self,
        argv: Sequence[str],
        *,
        cwd: str | None,
        timeout: float,
        env: Mapping[str, str] | None = None,
        stdin: str | None = None,
        replace_env: bool = False,
    ) -> ProcessResult:
        argv_tuple = tuple(argv)
        self.calls.append(argv_tuple)
        if (
            self._real_origin is not None
            and argv_tuple[: len(FETCH_COMMAND)] == FETCH_COMMAND
            and len(argv_tuple) > len(FETCH_COMMAND)
            and argv_tuple[len(FETCH_COMMAND)] == "origin"
        ):
            # Same refspecs, redirected at a real local remote instead of "origin".
            redirected = [*FETCH_COMMAND, self._real_origin, *argv_tuple[len(FETCH_COMMAND) + 1 :]]
            return self._real.run(redirected, cwd=cwd, timeout=timeout, env=env, stdin=stdin)
        if argv_tuple[0] == "gh":
            for index, (prefix, outcome) in enumerate(self._gh_script):
                if argv_tuple[: len(prefix)] == tuple(prefix):
                    del self._gh_script[index]
                    return outcome
            raise AssertionError(f"unscripted gh call: {' '.join(argv_tuple)}")
        return self._real.run(argv, cwd=cwd, timeout=timeout, env=env, stdin=stdin)


def ok(stdout: str = "") -> ProcessResult:
    return ProcessResult(argv=(), returncode=0, stdout=stdout, stderr="")


def pr_resolve_payload(number: int, base_sha: str, head_sha: str, *, from_fork: bool = False) -> str:
    return json.dumps(
        {
            "data": {
                "repository": {
                    "pullRequest": {
                        "number": number,
                        "title": "A test PR",
                        "body": "PR body",
                        "state": "OPEN",
                        "author": {"login": "someone"},
                        "url": f"https://{GITHUB}/acme/widgets/pull/{number}",
                        "baseRefName": "main",
                        "headRefName": "feature/x",
                        "baseRefOid": base_sha,
                        "headRefOid": head_sha,
                        "isCrossRepository": from_fork,
                        "headRepository": {"nameWithOwner": "acme/widgets"},
                        "closingIssuesReferences": {"nodes": []},
                    }
                }
            }
        }
    )


def discussions_payload() -> str:
    return json.dumps(
        {
            "data": {
                "repository": {
                    "pullRequest": {
                        "reviewThreads": {
                            "pageInfo": {"hasNextPage": False, "endCursor": None},
                            "nodes": [],
                        }
                    }
                }
            }
        }
    )


def rev_parse(checkout: Path, ref: str) -> str:
    return subprocess.run(
        ["git", "rev-parse", ref], cwd=checkout, check=True, capture_output=True, text=True
    ).stdout.strip()


def patch_host_with_hybrid_runner(
    monkeypatch: pytest.MonkeyPatch,
    checkout: Path,
    extra_gh: GhScript = (),
    *,
    from_fork: bool = False,
) -> HybridRunner:
    from squadron.codehost.github_cli import GitHubCli
    from squadron.codehost.github_config import read_gh_hosts

    base_sha = rev_parse(checkout, "main")
    head_sha = rev_parse(checkout, "feature/x")
    gh_script: list[tuple[list[str], ProcessResult]] = [
        (["gh", "api", "graphql"], ok(pr_resolve_payload(83, base_sha, head_sha, from_fork=from_fork))),
        (["gh", "api", "graphql"], ok(discussions_payload())),
        *extra_gh,
    ]
    hybrid = HybridRunner(gh_script)
    hybrid.use_local_origin(str(checkout))

    def _build(_runner: object) -> GitHubCli:
        return GitHubCli(hybrid, frozenset({GITHUB, *read_gh_hosts()}))

    monkeypatch.setattr("squadron.cli.commands.pr.build_github_host", _build)
    return hybrid
