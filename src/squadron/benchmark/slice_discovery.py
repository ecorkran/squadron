"""The code-change check of the slice-case build (slice 426 D1, D4; 428 D1).

A slice is a case when git shows a code change in ``fork..tip``; the build reads the rest
(landing, design, task file) itself.
"""

from __future__ import annotations

import logging
from pathlib import Path

from squadron.benchmark.diff_normalize import is_dropped
from squadron.benchmark.slice_git import run_git
from squadron.core.process_runner import ProcessRunner

_logger = logging.getLogger(__name__)

_NAME_STATUS_ARGS = ("diff", "--name-status", "-z")
#: ``git diff --name-status`` statuses that name two paths (old, then new).
_TWO_PATH_STATUSES = ("R", "C")


def code_paths(
    fork_sha: str, tip_sha: str, repo: Path, runner: ProcessRunner, timeout_s: float
) -> list[str]:
    """The paths in ``fork..tip`` that diff normalization keeps (D4).

    Both sides of a rename are considered, so a rename from a dropped path to a code path
    counts as code. A failed ``git`` raises ``SliceHarnessError``.
    """
    out = run_git(runner, repo, (*_NAME_STATUS_ARGS, fork_sha, tip_sha), timeout_s)
    return sorted({path for path in _changed_paths(out) if not is_dropped(path)})


def has_code_change(
    fork_sha: str, tip_sha: str, repo: Path, runner: ProcessRunner, timeout_s: float
) -> bool:
    """True unless every path in ``fork..tip`` is one diff normalization drops."""
    return bool(code_paths(fork_sha, tip_sha, repo, runner, timeout_s))


def _changed_paths(name_status_z: str) -> list[str]:
    """Every path in ``git diff --name-status -z`` output: a status, then one or two paths."""
    fields = [field for field in name_status_z.split("\0") if field]
    paths: list[str] = []
    index = 0
    while index < len(fields):
        count = 2 if fields[index].startswith(_TWO_PATH_STATUSES) else 1
        paths.extend(fields[index + 1 : index + 1 + count])
        index += 1 + count
    return paths
