"""Git facts the branch and commit actions share (slice 196 D5, D6, D8).

Reads here are strict: a write operation never degrades to a guess. Every git
call goes through ``review.git_utils.run_git``, which is bounded by a timeout and
returns ``None`` when git could not answer.
"""

from __future__ import annotations

import logging
import subprocess
from collections.abc import Sequence
from pathlib import Path
from typing import TYPE_CHECKING, Protocol

from squadron.config.manager import get_typed_config
from squadron.integrations.context_forge import ContextForgeError, ContextForgeNotAvailable
from squadron.review.git_utils import (
    DEFAULT_DIFF_BASE,
    INTEGRATION_BRANCH_KEY,
    AncestryUnknownError,
    is_ancestor,
    run_git,
)

if TYPE_CHECKING:
    from squadron.integrations.context_forge import SliceEntry

_logger = logging.getLogger(__name__)

# Output of ``git branch --show-current`` is empty when HEAD is detached.
DETACHED_HEAD = "(detached HEAD)"


class ConfigReader(Protocol):
    """The one cf capability the target reader needs (``ContextForgeClient`` satisfies it)."""

    def get_config(self, key: str) -> str: ...


#: Config key bounding git commands that write, which run the repository's hooks (#381).
GIT_WRITE_TIMEOUT_KEY = "pipeline.git_write_timeout_s"


def run_git_write(args: list[str], *, cwd: str) -> subprocess.CompletedProcess[str] | None:
    """``run_git`` for a commit or merge, whose hooks may run a whole test suite."""
    return run_git(args, cwd=cwd, timeout=get_typed_config(GIT_WRITE_TIMEOUT_KEY, int, cwd))


def index_lock_note(cwd: str) -> str:
    """Whether a git command that never answered left ``index.lock`` behind."""
    located = run_git(["rev-parse", "--git-path", "index.lock"], cwd=cwd)
    if located is None or located.returncode != 0:
        return "index.lock could not be checked"
    lock = Path(cwd) / located.stdout.strip()
    return f"index.lock exists at {lock}" if lock.exists() else "index.lock is not there"


class GitEnvironmentError(Exception):
    """The git environment cannot support the operation, for this item and every later one.

    Ends the run (it propagates out of ``execute_pipeline``) rather than flagging one item.
    """


class GitStateUnknownError(GitEnvironmentError):
    """Git may have left the repository mid-operation; nothing can safely build on it."""


class NoDesignFileError(ValueError):
    """A slice has no design file, so its branch cannot be named (an item failure)."""


class SliceNotInPlanError(ValueError):
    """cf's current slice plan has no slice with this index (an item failure)."""


def parse_slice_index(raw: object) -> int:
    """A slice index from a param, which arrives as an int or its string form.

    Raises ``ValueError`` when it is anything else (for example a whole ``each`` record).
    """
    try:
        return int(str(raw))
    except ValueError:
        raise ValueError(f"expected a slice index, got {raw!r}") from None


def read_integration_target(cf_client: ConfigReader) -> str:
    """The branch that slice branches fork from and merge into.

    Unset means ``DEFAULT_DIFF_BASE``. Unlike ``resolve_diff_base``, a cf failure
    raises: degrading to ``main`` is wrong for an operation that writes history.
    """
    try:
        value = str(cf_client.get_config(INTEGRATION_BRANCH_KEY)).strip()
    except (ContextForgeNotAvailable, ContextForgeError) as exc:
        _logger.exception("cannot read %s from cf", INTEGRATION_BRANCH_KEY)
        raise GitEnvironmentError(
            f"cannot read {INTEGRATION_BRANCH_KEY} from cf: {exc}. "
            "Refusing to guess the integration target."
        ) from exc
    return value or DEFAULT_DIFF_BASE


def slice_branch_name(index: int, design_file: str | None) -> str:
    """``{index}-slice.{name}``, where name is the design file's stem without its prefix."""
    if not design_file:
        raise NoDesignFileError(f"slice {index} has no design file; cannot name its branch")
    stem = Path(design_file).stem
    prefix = f"{index}-slice."
    return stem if stem.startswith(prefix) else f"{prefix}{stem}"


def current_branch(cwd: str) -> str:
    """The checked-out branch, or ``(detached HEAD)``; raises when git cannot say."""
    result = run_git(["branch", "--show-current"], cwd=cwd)
    if result is None or result.returncode != 0:
        raise GitEnvironmentError(f"cannot read the current branch: {_failure_text(result)}")
    return result.stdout.strip() or DETACHED_HEAD


def verify_git_state(expected_branch: str, *, cwd: str) -> None:
    """Raise ``GitStateUnknownError`` unless the repository is demonstrably settled.

    Passes only when all three reads succeed: no ``MERGE_HEAD``, the current branch
    is ``expected_branch``, and no tracked changes. A failed or timed-out read counts
    as a failure, because an unreadable state is an unknown state.
    """
    problems: list[str] = []

    merge_head = run_git(["rev-parse", "-q", "--verify", "MERGE_HEAD"], cwd=cwd)
    if merge_head is None:
        problems.append("MERGE_HEAD read failed: git timed out or could not run")
    elif merge_head.returncode == 0:
        problems.append("MERGE_HEAD present")
    elif merge_head.returncode != 1:  # -q --verify exits 1 when the ref is simply absent
        problems.append(f"MERGE_HEAD read failed: {merge_head.stderr.strip()}")

    branch = run_git(["branch", "--show-current"], cwd=cwd)
    if branch is None or branch.returncode != 0:
        problems.append(f"current branch read failed: {_failure_text(branch)}")
    else:
        current = branch.stdout.strip() or DETACHED_HEAD
        if current != expected_branch:
            problems.append(f"on {current}, expected {expected_branch}")

    status = run_git(["status", "--porcelain", "--untracked-files=no"], cwd=cwd)
    if status is None or status.returncode != 0:
        problems.append(f"status read failed: {_failure_text(status)}")
    elif status.stdout.strip():
        problems.append(f"tracked changes: {_changed_paths(status.stdout)}")

    if problems:
        message = f"git state unverified (expected {expected_branch}): " + "; ".join(problems)
        _logger.error(message)
        raise GitStateUnknownError(message)


def branch_work_count(branch: str, target: str, *, cwd: str) -> int:
    """Commits of the branch's own that the target lacks, merge commits excluded (197 D4, D5).

    A catch-up merge alone is not work. A failed or timed-out count raises
    ``GitStateUnknownError``: a guessed 0 would reimplement over existing work.
    """
    return _rev_count(
        ["rev-list", "--count", "--no-merges", f"{target}..{branch}"],
        cwd,
        f"cannot count work on {branch}",
    )


def branch_behind_count(branch: str, target: str, *, cwd: str) -> int:
    """Commits on the target that the branch lacks, merges included (197 D5)."""
    return _rev_count(
        ["rev-list", "--count", f"{branch}..{target}"],
        cwd,
        f"cannot compare {branch} with {target}",
    )


def merge_commit_of(tip: str, target: str, *, cwd: str) -> str | None:
    """The target's merge commit that brought ``tip`` in: the one whose second parent it is.

    ``None`` when there is none, for example after a fast-forward. Found by its parents and
    not its message, which the catch-up merge ``merge: main into slice N`` resembles (204 D5).

    Raises:
        GitStateUnknownError: git cannot read the history.
    """
    failure = f"cannot look up the merge of {tip} into {target}"
    tip_commit = _checked_git(["rev-parse", "--verify", f"{tip}^{{commit}}"], cwd, failure)
    merges = _checked_git(
        ["rev-list", "--merges", "--parents", "--ancestry-path", f"{tip}..{target}"], cwd, failure
    )
    sha = tip_commit.stdout.strip()
    for line in merges.stdout.splitlines():
        commit, _, *merged_in = line.split()
        if sha in merged_in[:1]:
            return commit
    return None


def commit_message(commit: str, *, cwd: str) -> str:
    """The whole message of ``commit``.

    Raises:
        GitStateUnknownError: git cannot read it.
    """
    shown = _checked_git(
        ["log", "-1", "--format=%B", commit], cwd, f"cannot read the message of {commit}"
    )
    return shown.stdout


def merged_slice_branches(
    entries: Sequence[SliceEntry],
    target: str,
    *,
    cwd: str,
    fast_forward_counts: bool = False,
) -> set[int]:
    """Indexes of slices whose branch was merged into ``target`` with a merge commit (#188).

    Git, not cf, is the record of a merged slice. The merge step always uses
    ``--no-ff`` (asserted at ``tests/pipeline/test_branch_merge.py:88``), so a merged
    branch's tip is an ancestor of the target yet absent from the target's
    first-parent chain. That second test excludes a branch with no work of its own,
    whose tip is the target's own commit, and a fast-forwarded one.

    ``fast_forward_counts`` drops that second test, so any branch whose tip the
    target contains counts. Pass it only where cf already says the slice is
    complete, so a hand-merged or fast-forwarded branch is recognised without the
    same shape reading as "merged" for a slice cf still shows open.

    A slice with no design file or no branch reads as not merged. When no slice has
    a branch, the target's history is not read at all. Any git read that times out
    or exits unexpectedly raises ``GitStateUnknownError``: an empty answer would
    reopen a merged slice and reimplement it.
    """
    tips = _branch_tips(cwd)
    candidates: list[tuple[int, str]] = []
    for entry in entries:
        try:
            branch = slice_branch_name(entry.index, entry.design_file)
        except NoDesignFileError:
            continue  # no design file means no branch was ever entered for it
        tip = tips.get(branch)
        if tip is not None:
            candidates.append((entry.index, tip))
    if not candidates:
        return set()
    first_parent: set[str] = set() if fast_forward_counts else _first_parent_chain(target, cwd)
    return {
        index for index, tip in candidates if tip not in first_parent and _is_ancestor(tip, target, cwd)
    }


def _branch_tips(cwd: str) -> dict[str, str]:
    """Local branch name to tip sha, from one ``for-each-ref`` call."""
    result = _checked_git(
        ["for-each-ref", "--format=%(refname:short) %(objectname)", "refs/heads"],
        cwd,
        "cannot list local branches (git for-each-ref)",
    )
    tips: dict[str, str] = {}
    for line in result.stdout.splitlines():
        name, _, sha = line.rpartition(" ")
        if name:
            tips[name] = sha
    return tips


def _first_parent_chain(target: str, cwd: str) -> set[str]:
    """Every commit on the target's first-parent chain."""
    result = _checked_git(
        ["rev-list", "--first-parent", target],
        cwd,
        f"cannot read the history of {target} (git rev-list)",
    )
    return set(result.stdout.split())


def _is_ancestor(tip: str, target: str, cwd: str) -> bool:
    """``review.git_utils.is_ancestor``, raising ``GitStateUnknownError`` when git cannot answer.

    Raises on a failure, unlike ``codehost.git_refs.is_ancestor``, which answers "no".
    A wrong "no" here would reopen a merged slice and reimplement it.
    """
    try:
        return is_ancestor(tip, target, cwd=cwd)
    except AncestryUnknownError as exc:
        message = f"cannot compare {tip} with {target} (git merge-base): {_failure_text(exc.result)}"
        _logger.error(message)
        raise GitStateUnknownError(message) from exc


def _checked_git(args: list[str], cwd: str, failure: str) -> subprocess.CompletedProcess[str]:
    """Run git; log at ERROR and raise ``GitStateUnknownError`` unless it exits 0."""
    result = run_git(args, cwd=cwd)
    if result is None or result.returncode != 0:
        message = f"{failure}: {_failure_text(result)}"
        _logger.error(message)
        raise GitStateUnknownError(message)
    return result


def _rev_count(args: list[str], cwd: str, failure: str) -> int:
    result = _checked_git(args, cwd, failure)
    return int(result.stdout.strip())


def _failure_text(result: subprocess.CompletedProcess[str] | None) -> str:
    """git's stderr for a refused command, or the timeout text when git never answered."""
    if result is not None and result.stderr.strip():
        return result.stderr.strip()
    return "git timed out or could not run"


def _changed_paths(porcelain: str) -> str:
    """The paths from ``git status --porcelain`` output, comma separated."""
    return ", ".join(line[3:] for line in porcelain.splitlines() if line.strip())
