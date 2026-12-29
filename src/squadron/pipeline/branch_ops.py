"""Enter and merge a slice's branch (slice 196 D5, D6); ``branch_update`` brings it up to date.

The logic lives here, not in the action, so ``BranchAction`` and the hidden
``sq _branch`` command run the same code. Environment failures raise
``GitEnvironmentError``: they would hit every later item in a batch too, so they
end the run. The only item failure is a slice that has no design file.
"""

from __future__ import annotations

import logging
import subprocess
from collections.abc import Collection
from dataclasses import dataclass
from enum import StrEnum
from pathlib import Path

from squadron.integrations.context_forge import ContextForgeError, ContextForgeNotAvailable
from squadron.pipeline.closing_refs import closing_lines
from squadron.pipeline.git_ops import (
    GitEnvironmentError,
    GitStateUnknownError,
    SliceNotInPlanError,
    branch_behind_count,
    branch_work_count,
    current_branch,
    read_integration_target,
    run_git_write,
    slice_branch_name,
    verify_git_state,
)
from squadron.pr.branch import parse_slice_branch
from squadron.pr.tasks import parse_task_items
from squadron.review.git_utils import AncestryUnknownError, is_ancestor, run_git
from squadron.review.persistence import (
    TASKS_DIR,
    CfClientProtocol,
    SliceInfo,
    resolve_slice_info,
)

_logger = logging.getLogger(__name__)

# git's wording when a branch is held by another worktree (it changed across versions).
_CHECKED_OUT_ELSEWHERE = ("already checked out", "already used by worktree")


class MergeOutcome(StrEnum):
    """How ``branch merge`` ended."""

    MERGED = "merged"
    ALREADY = "already"  # the slice branch was already in the target


class BranchFailure(StrEnum):
    """Why a branch action failed an item, carried in its ``failure`` output (slice 197 D7)."""

    CONFLICT = "conflict"  # a merge or catch-up stopped on conflicted paths
    # A merge refused because the slice's work is unfinished or cannot be verified (D6, #212):
    # the run pauses for a person instead of failing.
    UNFINISHED_TASKS = "unfinished_tasks"
    GATE = "gate"  # ``merge_gate`` found problems a merge loop's next round can answer (204 D5)
    OTHER = "other"  # any other item failure (refused merge, missing design file, …)


# Branch action output keys: the ``BranchFailure`` of a failed action, and the slice
# branch a successful one entered or merged.
FAILURE_OUTPUT = "failure"
BRANCH_OUTPUT = "branch"
TARGET_OUTPUT = "target"
MERGED_OUTPUT = "merged"  # present only on a merge; its value is the MergeOutcome


class MergeFailedError(ValueError):
    """A merge could not complete, but the checkout is clean and the branch intact (an item failure)."""

    def __init__(self, message: str, failure: BranchFailure) -> None:
        super().__init__(message)
        self.failure = failure


@dataclass(frozen=True)
class MergeResult:
    """Where ``branch merge`` left the checkout."""

    branch: str
    target: str
    outcome: MergeOutcome


@dataclass(frozen=True)
class EnterResult:
    """Where ``branch enter`` left the checkout."""

    branch: str
    target: str
    created: bool


def enter_slice_branch(slice_index: int, cwd: str, cf_client: CfClientProtocol) -> EnterResult:
    """Put the checkout on slice ``slice_index``'s branch, forked from the target.

    Raises:
        GitEnvironmentError: cf cannot be read, the worktree is unregistered, the checkout
            is on a foreign branch, the tree is dirty, or the branch is held elsewhere.
        GitStateUnknownError: a git write failed and the state cannot be verified.
        NoDesignFileError: the slice has no design file (an item failure).
        SliceNotInPlanError: the slice is not in the current plan (an item failure).
    """
    target = read_integration_target(cf_client)
    _require_registered_worktree(cwd, cf_client)
    branch, _ = slice_facts(slice_index, cf_client)

    start = current_branch(cwd)
    if start not in (target, branch):
        if parse_slice_branch(start) is None:
            raise GitEnvironmentError(f"on {start}, expected {target} or {branch}")
        restore_target(target, cwd)
    require_clean_tree(cwd, slice_index)
    entered = _switch_to(branch, target, cwd)
    if not entered.created:
        catch_up(slice_index, branch, target, cwd)
    return entered


def _slice_info(slice_index: int, cf_client: CfClientProtocol) -> SliceInfo:
    """The slice's entry from cf, as an item failure or environment error when unavailable."""
    try:
        return resolve_slice_info(cf_client, slice_index)
    except (ContextForgeError, ContextForgeNotAvailable) as exc:
        _logger.exception("cannot resolve slice %d through cf", slice_index)
        raise GitEnvironmentError(f"cannot resolve slice {slice_index} through cf: {exc}") from exc
    except ValueError as exc:
        raise SliceNotInPlanError(str(exc)) from exc


def slice_facts(slice_index: int, cf_client: CfClientProtocol) -> tuple[str, str]:
    """The slice's branch name and its display name, from cf."""
    info = _slice_info(slice_index, cf_client)
    return slice_branch_name(slice_index, info["design_file"]), info["name"]


def _merge_message(slice_index: int, name: str, design_file: str | None, cwd: str) -> str:
    """The merge commit message, with a ``Closes`` line for each issue the design names."""
    subject = f"merge: slice {slice_index} — {name}"
    if not design_file:
        return subject
    try:
        text = (Path(cwd) / design_file).read_text(encoding="utf-8")
    except OSError as exc:
        # The merge itself does not need the design; only the closing lines are lost.
        _logger.warning("cannot read %s for closing refs: %s", design_file, exc)
        return subject
    body = closing_lines(text)
    return f"{subject}\n\n{body}" if body else subject


def _require_registered_worktree(cwd: str, cf_client: CfClientProtocol) -> None:
    """A linked worktree must be registered with cf, or its target is the primary checkout's."""
    dirs = _git_stdout(["rev-parse", "--path-format=absolute", "--git-dir", "--git-common-dir"], cwd)
    lines = dirs.splitlines()
    if len(lines) != 2:
        raise GitEnvironmentError(f"unexpected git rev-parse output for the git dirs: {dirs!r}")
    git_dir, common_dir = lines
    if Path(git_dir).resolve() == Path(common_dir).resolve():
        return  # the primary checkout
    root = Path(_git_stdout(["rev-parse", "--show-toplevel"], cwd).strip()).resolve()
    try:
        registered = cf_client.list_worktrees()
    except (ContextForgeError, ContextForgeNotAvailable) as exc:
        _logger.exception("cannot list cf worktrees")
        raise GitEnvironmentError(f"cannot list cf worktrees: {exc}") from exc
    if not any(Path(w.worktree_path).resolve() == root for w in registered):
        raise GitEnvironmentError(
            f"unregistered worktree {root}: integration target belongs to the primary checkout"
        )


def restore_target(target: str, cwd: str) -> None:
    """Return to the target from a slice's unmerged branch, keeping its leftovers (196 D5.4).

    An earlier item ended there because its implement, review, devlog or merge failed or
    paused. Its tree was clean when that branch was entered, so whatever is dirty now is
    that slice's own work, which is committed on its branch before leaving. Shared by
    ``branch enter`` and item resume (197 D8).

    Raises:
        GitEnvironmentError: the checkout is not on a slice branch.
        GitStateUnknownError: the commit or checkout failed or timed out.
    """
    start = current_branch(cwd)
    other = parse_slice_branch(start)
    if other is None:
        raise GitEnvironmentError(f"on {start}, which is not a slice branch; expected {target}")
    try:
        if _git_stdout(["status", "--porcelain"], cwd).strip():
            _write_or_unknown(["add", "-A"], cwd, start, "git add")
            _write_or_unknown(
                ["commit", "-m", f"chore: preserve uncommitted work on flagged slice {other}"],
                cwd,
                start,
                "git commit",
            )
        checkout(["checkout", target], cwd, start)
    except GitStateUnknownError:
        raise
    except GitEnvironmentError as exc:
        message = f"cannot restore {target} from {start}: {exc}"
        _logger.error(message)
        raise GitStateUnknownError(message) from exc
    _logger.warning("left unmerged slice branch %s for %s", start, target)


def dirty_paths(cwd: str) -> str:
    """The changed and untracked paths, comma separated; empty when the tree is clean."""
    return ", ".join(_dirty_path_list(cwd))


def _dirty_path_list(cwd: str) -> list[str]:
    status = _git_stdout(["status", "--porcelain", "-uall"], cwd)
    return [line[3:] for line in status.splitlines() if line.strip()]


def commit_item_leftovers(indices: Collection[str], target: str, cwd: str) -> bool:
    """Commit a batch's interrupted item documents left dirty on the target (#248).

    A batch item that commits to the target (a design, its review revisions) and was
    stopped mid-dispatch leaves its edit uncommitted. Every dirty path must be a
    document of one of the batch's items, named ``{index}-{type}.{name}.md``;
    otherwise nothing is touched and the caller still refuses the dirty tree.
    Returns whether it committed.

    Raises:
        GitEnvironmentError: the add or commit failed and the target is as it was.
        GitStateUnknownError: the add or commit failed and the state cannot be verified.
    """
    prefixes = tuple(f"{index}-" for index in indices)
    paths = _dirty_path_list(cwd)
    if not paths or not prefixes or not all(Path(p).name.startswith(prefixes) for p in paths):
        return False
    _write_or_unknown(["add", "--", *paths], cwd, target, "git add")
    message = "chore: preserve interrupted work on batch items"
    _write_or_unknown(["commit", "-m", message], cwd, target, "git commit")
    _logger.warning("committed interrupted batch item work on %s: %s", target, ", ".join(paths))
    return True


def require_clean_tree(cwd: str, slice_index: int) -> None:
    paths = dirty_paths(cwd)
    if paths:
        raise GitEnvironmentError(
            f"working tree not clean: {paths}. Commit or remove them, then rerun phase 6 for "
            f"slice {slice_index}; design and tasks commits from this run are kept."
        )


def _switch_to(branch: str, target: str, cwd: str) -> EnterResult:
    start = current_branch(cwd)
    exists = run_git(["rev-parse", "--verify", "--quiet", f"refs/heads/{branch}"], cwd=cwd)
    if exists is None:
        raise GitStateUnknownError(f"cannot tell whether {branch} exists: git timed out")
    created = exists.returncode != 0
    args = ["checkout", "-b", branch, target] if created else ["checkout", branch]
    checkout(args, cwd, start)
    return EnterResult(branch=branch, target=target, created=created)


def catch_up(slice_index: int, branch: str, target: str, cwd: str) -> None:
    """Bring an existing slice branch up to the target, never rewriting it (197 D5).

    A branch with no work of its own fast-forwards; otherwise the target is merged in.
    A failed merge is aborted back to the clean slice branch and fails the item.
    """
    if branch_behind_count(branch, target, cwd=cwd) == 0:
        return
    if branch_work_count(branch, target, cwd=cwd) == 0:
        args = ["merge", "--ff-only", target]
    else:
        args = ["merge", "--no-ff", "-m", f"merge: {target} into slice {slice_index}", target]
    merged = run_git_write(args, cwd=cwd)
    if merged is not None and merged.returncode == 0:
        _logger.info("caught %s up to %s (%s)", branch, target, " ".join(args[:2]))
        return
    raise _abort_merge(
        merged,
        expected_branch=branch,
        action=f"catch-up merge of {target} into {branch}",
        recovery="resolve on the branch and retry",
        cwd=cwd,
    )


def checkout(args: list[str], cwd: str, expected_branch: str) -> None:
    """Run a checkout; failure is classified, never forced.

    A branch held by another worktree is an environment fault. Any other failure, or a
    timeout, goes to the state check with the branch we started on, since nobody knows
    whether the checkout took effect.
    """
    result = run_git(args, cwd=cwd)
    if result is not None and result.returncode == 0:
        return
    stderr = result.stderr.strip() if result is not None else "git timed out"
    if result is not None and any(text in stderr for text in _CHECKED_OUT_ELSEWHERE):
        raise GitEnvironmentError(stderr)
    verify_git_state(expected_branch, cwd=cwd)
    raise GitEnvironmentError(f"git {' '.join(args)} failed: {stderr}")


def _write_or_unknown(args: list[str], cwd: str, expected_branch: str, label: str) -> None:
    result = run_git_write(args, cwd=cwd)
    if result is not None and result.returncode == 0:
        return
    stderr = result.stderr.strip() if result is not None else "git timed out"
    verify_git_state(expected_branch, cwd=cwd)
    raise GitEnvironmentError(f"{label} failed: {stderr}")


def merge_slice_branch(slice_index: int, cwd: str, cf_client: CfClientProtocol) -> MergeResult:
    """Merge slice ``slice_index``'s branch into the target with a merge commit (D6).

    The branch's own commits are kept as they are. A merge that fails is aborted, so the
    target is never left mid-merge and the slice branch stays unmerged for the PM.
    Nothing is deleted or pushed.

    Raises:
        GitEnvironmentError: the checkout is on the wrong branch, the tree is dirty, or
            the target is held by another worktree.
        GitStateUnknownError: a git step failed and the state cannot be verified.
        MergeFailedError: the merge failed but the target is clean (an item failure).
        NoDesignFileError: the slice has no design file (an item failure).
        SliceNotInPlanError: the slice is not in the current plan (an item failure).
    """
    target = read_integration_target(cf_client)  # re-read; never taken from the enter step
    info = _slice_info(slice_index, cf_client)
    branch = slice_branch_name(slice_index, info["design_file"])
    current = current_branch(cwd)

    if current == target and is_in_target(branch, target, cwd):
        return MergeResult(branch, target, MergeOutcome.ALREADY)
    if current != branch:
        raise GitEnvironmentError(f"on {current}, expected {branch} to merge it into {target}")
    paths = dirty_paths(cwd)
    if paths:
        raise GitEnvironmentError(
            f"working tree not clean before merging {branch}: {paths}. Commit or remove "
            f"them, then rerun the merge for slice {slice_index}."
        )

    require_checked_tasks(slice_index, cwd, cf_client)

    # Read on the slice branch, where the design is sure to exist in its final form.
    message = _merge_message(slice_index, info["name"], info["design_file"], cwd)
    checkout(["checkout", target], cwd, branch)
    merged = run_git_write(["merge", "--no-ff", "-m", message, branch], cwd=cwd)
    if merged is None or merged.returncode != 0:
        raise _abort_merge(
            merged,
            expected_branch=target,
            action="merge",
            recovery=f"slice branch {branch} left unmerged",
            cwd=cwd,
        )
    return MergeResult(branch, target, MergeOutcome.MERGED)


_UNCHECKED_PREVIEW = 3  # item texts named in the refusal


def slice_task_paths(cf_client: CfClientProtocol, slice_index: int, cwd: str) -> list[Path]:
    """The slice's task files, as paths under ``cwd``, in the order cf lists them.

    A cf error propagates; an empty list means cf lists no task files for the slice.
    """
    info = resolve_slice_info(cf_client, slice_index)
    return [Path(cwd) / TASKS_DIR / task_file for task_file in info["task_files"]]


def require_checked_tasks(slice_index: int, cwd: str, cf_client: CfClientProtocol) -> None:
    """Refuse the merge while any of the slice's task files has an unchecked box (issue 189).

    A task file cf lists but that cannot be read also refuses: the gate cannot say the
    work is finished, so it must not say nothing. So does a slice cf lists no task files
    for, which would otherwise pass an empty loop (slice 945 D6).

    Raises:
        MergeFailedError: unchecked items remain or cf lists no task files
            (``UNFINISHED_TASKS``), or a task file is unreadable (``OTHER``). Nothing
            has changed yet, so this is an item failure.
    """
    paths = slice_task_paths(cf_client, slice_index, cwd)
    if not paths:
        raise MergeFailedError(
            f"slice {slice_index} not merged: cf lists no task files for this slice, "
            "so its work cannot be verified.",
            BranchFailure.UNFINISHED_TASKS,
        )
    unchecked: list[str] = []
    for path in paths:
        try:
            unchecked.extend(parse_task_items(path.read_text(encoding="utf-8")).unchecked)
        except OSError as exc:
            raise MergeFailedError(
                f"slice {slice_index} not merged: cannot read task file {path}: {exc}",
                BranchFailure.OTHER,
            ) from exc
    if unchecked:
        preview = "; ".join(unchecked[:_UNCHECKED_PREVIEW])
        raise MergeFailedError(
            f"slice {slice_index} not merged: {len(unchecked)} unchecked task item(s), "
            f"first: {preview}. Finish or check them off, then rerun the merge.",
            BranchFailure.UNFINISHED_TASKS,
        )


def is_in_target(branch: str, target: str, cwd: str) -> bool:
    """Whether the target already has everything on ``branch``."""
    try:
        return is_ancestor(branch, target, cwd=cwd)
    except AncestryUnknownError:
        # Unknown counts as "not merged yet", as it always has here: the caller then
        # requires the slice branch to be checked out, so it raises rather than
        # reporting an unconfirmed merge as already done.
        return False


def _abort_merge(
    merged: subprocess.CompletedProcess[str] | None,
    *,
    expected_branch: str,
    action: str,
    recovery: str,
    cwd: str,
) -> MergeFailedError:
    """Abort a failed merge back to a clean ``expected_branch``; return the item failure.

    Raises ``GitStateUnknownError`` instead when the abort fails or the state check
    does not pass, because nothing may build on a branch in an unknown state.
    """
    reason = _merge_reason(merged)
    conflicted = run_git(["diff", "--name-only", "--diff-filter=U"], cwd=cwd)
    conflicted_paths = (
        ", ".join(conflicted.stdout.split())
        if conflicted is not None and conflicted.returncode == 0
        else ""
    )
    merge_head = run_git(["rev-parse", "-q", "--verify", "MERGE_HEAD"], cwd=cwd)
    if merge_head is not None and merge_head.returncode == 0:
        aborted = run_git(["merge", "--abort"], cwd=cwd)
        if aborted is None or aborted.returncode != 0:
            detail = aborted.stderr.strip() if aborted is not None else "git timed out"
            message = (
                f"{expected_branch} state unknown after {action}: MERGE_HEAD present, "
                f"abort failed: {detail}"
            )
            _logger.error(message)
            raise GitStateUnknownError(message)
    verify_git_state(expected_branch, cwd=cwd)
    suffix = f" (conflicted: {conflicted_paths})" if conflicted_paths else ""
    return MergeFailedError(
        f"{action} failed: {reason or 'git refused the merge'}{suffix}; {recovery}",
        BranchFailure.CONFLICT if conflicted_paths else BranchFailure.OTHER,
    )


def _merge_reason(merged: subprocess.CompletedProcess[str] | None) -> str:
    """Why git refused the merge: its stderr, else the ``CONFLICT`` lines it prints on stdout."""
    if merged is None:
        return "git timed out"
    if merged.stderr.strip():
        return merged.stderr.strip()
    conflict_lines = [line for line in merged.stdout.splitlines() if "CONFLICT" in line]
    return "; ".join(conflict_lines) or merged.stdout.strip()


def _git_stdout(args: list[str], cwd: str) -> str:
    """stdout of a read-only git command, raising when git cannot answer."""
    result: subprocess.CompletedProcess[str] | None = run_git(args, cwd=cwd)
    if result is None or result.returncode != 0:
        detail = result.stderr.strip() if result is not None else "git timed out or could not run"
        raise GitEnvironmentError(f"git {' '.join(args)} failed: {detail}")
    return result.stdout
