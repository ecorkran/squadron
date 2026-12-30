"""Shared test support for the benchmark suite."""

from __future__ import annotations

import os
import shutil
import subprocess
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path

from squadron.core.process_runner import ProcessResult
from squadron.metrology.benchmark_replay_enums import ReplayArm
from squadron.metrology.benchmark_store import BenchmarkRecordStore
from squadron.metrology.public_case_store import PublicCaseRecordStore
from squadron.metrology.store import MetrologyStore


def public_store_in(directory: Path) -> PublicCaseRecordStore:
    """A public store over a fresh record store rooted at *directory*."""
    return PublicCaseRecordStore(BenchmarkRecordStore(MetrologyStore(store_dir=directory)))


def producer_only_arms(case_id: str) -> tuple[ReplayArm, ...]:
    """``build_plan``'s ``arms_for`` for kinds that replay once, producer-only."""
    return (ReplayArm.PRODUCER_ONLY,)


@dataclass(frozen=True)
class RunnerCall:
    argv: tuple[str, ...]
    cwd: str | None
    timeout: float
    env: Mapping[str, str] | None
    replace_env: bool


Handler = Callable[[RunnerCall], ProcessResult]


class ScriptedRunner:
    """A ``ProcessRunner`` whose results come from a handler; records every call.

    The handler may return a ``ProcessResult`` or raise a process error.
    """

    def __init__(self, handler: Handler) -> None:
        self._handler = handler
        self.calls: list[RunnerCall] = []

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
        call = RunnerCall(tuple(argv), cwd, timeout, env, replace_env)
        self.calls.append(call)
        return self._handler(call)


def ok(argv: Sequence[str], stdout: str = "", stderr: str = "") -> ProcessResult:
    return ProcessResult(tuple(argv), 0, stdout, stderr)


def failed(argv: Sequence[str], code: int = 1, stderr: str = "") -> ProcessResult:
    return ProcessResult(tuple(argv), code, "", stderr)


FIXTURES_DIR = Path(__file__).parent / "fixtures"


def git_tree(fixture: str, tmp_path: Path) -> Path:
    """Copy a fixture project into a one-commit git repository and return its path."""
    tree = tmp_path / fixture
    shutil.copytree(FIXTURES_DIR / fixture, tree)
    git = ["git", "-C", str(tree)]
    # Module-scoped fixtures call this before the per-test hermetic fixture has
    # replaced the host's git config, so ignore the host's config explicitly.
    env = {**os.environ, "GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_NOSYSTEM": "1"}
    subprocess.run([*git, "init", "-q", "-b", "main"], check=True, env=env)
    subprocess.run([*git, "add", "-A"], check=True, env=env)
    subprocess.run(
        [*git, "-c", "user.name=t", "-c", "user.email=t@t.invalid", "commit", "-q", "-m", "init"],
        check=True,
        env=env,
    )
    return tree


def hermetic_git(path: Path, *args: str) -> str:
    env = {**os.environ, "GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_NOSYSTEM": "1"}
    result = subprocess.run(
        ["git", "-C", str(path), "-c", "user.name=t", "-c", "user.email=t@t.invalid", *args],
        check=True,
        capture_output=True,
        text=True,
        env=env,
    )
    return result.stdout.strip()
