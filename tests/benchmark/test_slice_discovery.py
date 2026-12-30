"""The no-code check on the fixture repositories (slice 426 Task 13; slice 428 Task 10)."""

from __future__ import annotations

import logging
from collections.abc import Sequence
from pathlib import Path

import pytest

from squadron.benchmark.slice_discovery import has_code_change
from squadron.benchmark.slice_git import SliceHarnessError
from squadron.core.process_runner import ProcessResult, ProcessTimedOutError, SubprocessRunner
from tests.benchmark.slice_repos import (
    SLICE_NAME,
    all_tests_rewritten,
    docs_only_slice,
    two_parent_landing,
)
from tests.conftest import run_test_git

TIMEOUT_S = 30.0


class _FailingGit:
    """A runner whose git never answers: it times out, or exits non-zero."""

    def __init__(self, *, timeout: bool) -> None:
        self._timeout = timeout

    def run(self, argv: Sequence[str], **kwargs: object) -> ProcessResult:
        if self._timeout:
            raise ProcessTimedOutError(argv, 1.0)
        return ProcessResult(argv=tuple(argv), returncode=128, stdout="", stderr="fatal: bad object")


def test_has_code_change_is_false_for_a_docs_only_slice(tmp_path: Path) -> None:
    built = docs_only_slice(tmp_path)

    assert not has_code_change(
        built.landing.fork, built.landing.tip, built.repo, SubprocessRunner(), TIMEOUT_S
    )


def test_has_code_change_is_true_with_one_code_file_among_dropped_files(tmp_path: Path) -> None:
    built = two_parent_landing(tmp_path)

    assert has_code_change(
        built.landing.fork, built.landing.tip, built.repo, SubprocessRunner(), TIMEOUT_S
    )


def test_has_code_change_is_true_for_a_rename_from_a_dropped_path_to_a_code_path(
    tmp_path: Path,
) -> None:
    built = all_tests_rewritten(tmp_path)
    repo = built.repo
    run_test_git(repo, "checkout", "-q", "-b", "rename-work", built.landing.fork)
    dropped = f"project-documents/user/tasks/{built.index}-tasks.{SLICE_NAME}.md"
    run_test_git(repo, "mv", dropped, "src/notes.md")
    run_test_git(repo, "commit", "-q", "-m", "move a task file into src")
    tip = run_test_git(repo, "rev-parse", "HEAD").strip()

    assert has_code_change(built.landing.fork, tip, repo, SubprocessRunner(), TIMEOUT_S)


def test_has_code_change_raises_and_logs_when_git_fails(
    tmp_path: Path, caplog: pytest.LogCaptureFixture
) -> None:
    with caplog.at_level(logging.ERROR), pytest.raises(SliceHarnessError, match="diff --name-status"):
        has_code_change("a" * 40, "b" * 40, tmp_path, _FailingGit(timeout=False), TIMEOUT_S)

    assert any(r.levelno == logging.ERROR for r in caplog.records)
