"""Pull request 7 of ``o/r`` on GitHub, without a network (slice 484).

``git`` reaches a bare repository through a stand-in for ``ssh``, so the checkout's remote
has a real GitHub address. A stand-in ``gh`` answers for the host.
"""

from __future__ import annotations

import json
import os
import shlex
import sys
from dataclasses import dataclass
from enum import StrEnum
from pathlib import Path

import pytest

from tests.cli.background import stand_in_gh
from tests.cli.background.support import wait_until
from tests.conftest import run_test_git

NUMBER = 7
REPOSITORY = "o/r"
REMOTE_URL = f"git@github.com:{REPOSITORY}.git"
#: The target that a review of the pull request records (D4).
TARGET = f"github.com/{REPOSITORY}#{NUMBER}"
_PR_HEAD = f"refs/pull/{NUMBER}/head"
_BRANCH = "feature"


class Call(StrEnum):
    """What squadron calls ``gh`` for."""

    RESOLVE = "resolve"
    BRANCH = "branch"
    DISCUSSIONS = "discussions"
    USER = "user"
    COMMENTS = "comments"
    POST = "post"
    UPDATE = "update"
    THREADS = "threads"


#: The calls that write to the host.
WRITES = (Call.POST, Call.UPDATE, Call.THREADS)


class Behavior(StrEnum):
    ANSWER = "answer"
    HANG = "hang"
    UNAUTHENTICATED = "unauthenticated"
    REFUSE = "refuse"
    NOT_FOUND = "not_found"
    UNREACHABLE = "unreachable"


class SshMode(StrEnum):
    SERVE = "serve"
    HANG = "hang"
    FAIL = "fail"
    HOLD = "hold"  # until the mode is another


@dataclass(frozen=True)
class GhCall:
    call: Call
    pid: int
    body: str | None  # the request's body


# The command is the last argument, for example: git-upload-pack 'o/r.git'
_SSH_SCRIPT = """#!/bin/sh
here=$(dirname "$0")
echo $$ >> "$here/ssh-calls"
while [ "$(cat "$here/ssh-mode")" = hold ]; do sleep 0.1; done
case "$(cat "$here/ssh-mode")" in
  hang) exec sleep 600 ;;
  fail) echo "ssh: connect to host github.com port 22: refused" >&2; exit 255 ;;
esac
for command; do :; done
cd "$here/repositories" && eval "git ${command#git-}"
"""


class CodeHost:
    """The two stand-ins, and the repository behind them. *directory* goes on ``PATH``."""

    def __init__(self, directory: Path) -> None:
        self.directory = directory
        self.bare = directory / "repositories" / f"{REPOSITORY}.git"
        directory.mkdir()
        _script(directory / "stand-in-ssh", _SSH_SCRIPT)
        gh = [sys.executable, "-I", stand_in_gh.__file__, str(directory)]
        _script(directory / "gh", f'#!/bin/sh\nexec {shlex.join(gh)} "$@"\n')
        self.set_ssh(SshMode.SERVE)
        self._behaviors: dict[str, str] = {}
        self.set(Call.RESOLVE, Behavior.ANSWER)

    def set(self, call: Call, behavior: Behavior) -> None:
        self._behaviors[call.value] = behavior.value
        (self.directory / "behavior.json").write_text(json.dumps(self._behaviors))

    def set_ssh(self, mode: SshMode) -> None:
        # Whole, for a stand-in that is reading it.
        path = self.directory / "ssh-mode"
        path.with_suffix(".new").write_text(mode.value)
        path.with_suffix(".new").rename(path)

    def describe(self, base_sha: str, head_sha: str) -> None:
        """Set what the host says about the pull request."""
        pull_request = {
            "number": NUMBER,
            "url": f"https://github.com/{REPOSITORY}/pull/{NUMBER}",
            "title": "Add a function",
            "body": "It returns two.",
            "state": "OPEN",
            "author": {"login": "someone"},
            "baseRefName": "main",
            "baseRefOid": base_sha,
            "headRefName": _BRANCH,
            "headRefOid": head_sha,
            "isCrossRepository": False,
            "headRepository": {"nameWithOwner": REPOSITORY},
            "closingIssuesReferences": {"nodes": []},
        }
        (self.directory / "pull_request.json").write_text(json.dumps(pull_request))

    def calls(self) -> list[GhCall]:
        path = self.directory / "calls"
        lines = path.read_text().splitlines() if path.exists() else []
        made = [json.loads(line) for line in lines]
        return [GhCall(Call(entry["call"]), entry["pid"], entry["body"]) for entry in made]

    def writes(self) -> list[GhCall]:
        return [made for made in self.calls() if made.call in WRITES]

    def wait_for_call(self, call: Call) -> None:
        wait_until(lambda: any(made.call is call for made in self.calls()), f"gh to {call}")

    def wait_for_fetch(self) -> None:
        wait_until((self.directory / "ssh-calls").exists, "git to fetch")


def add_code_host(project: Path, directory: Path, monkeypatch: pytest.MonkeyPatch) -> CodeHost:
    """Give *project* a remote on GitHub with one open pull request.

    The commit of the pull request is only on the host, so a review has to fetch it.
    """
    host = CodeHost(directory)
    base_sha = run_test_git(project, "rev-parse", "main").strip()
    host.bare.parent.mkdir(parents=True)
    run_test_git(project, "clone", "-q", "--bare", str(project), str(host.bare))
    author = directory / "author"
    run_test_git(project, "clone", "-q", "--branch", "main", str(host.bare), str(author))
    (author / "added.py").write_text("def added() -> int:\n    return 2\n")
    run_test_git(author, "add", "-A")
    run_test_git(author, "commit", "-q", "-m", "add a function")
    run_test_git(author, "push", "-q", str(host.bare), f"HEAD:{_PR_HEAD}")
    host.describe(base_sha, run_test_git(author, "rev-parse", "HEAD").strip())
    run_test_git(project, "remote", "add", "origin", REMOTE_URL)
    monkeypatch.setenv("GIT_SSH_COMMAND", shlex.quote(str(directory / "stand-in-ssh")))
    monkeypatch.setenv("GIT_SSH_VARIANT", "simple")
    monkeypatch.setenv("PATH", f"{directory}{os.pathsep}{os.environ['PATH']}")
    return host


def _script(path: Path, text: str) -> None:
    path.write_text(text)
    path.chmod(0o755)
