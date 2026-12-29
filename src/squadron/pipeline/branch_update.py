"""Make a slice branch ready for its checks, review and merge (slice 204 D5, D6).

``branch: update`` opens each round of a merge loop. It also puts right what an earlier run
left behind: a merge cut off by a kill, a checkout on the target, a branch that is merged.
"""

from __future__ import annotations

import logging
from dataclasses import dataclass

from squadron.pipeline.branch_commits import commit_round_work, read_round_work
from squadron.pipeline.branch_ops import (
    catch_up,
    checkout,
    is_in_target,
    merged_without_proof,
    require_checked_tasks,
    require_clean_tree,
    slice_facts,
)
from squadron.pipeline.git_ops import (
    GitEnvironmentError,
    GitStateUnknownError,
    current_branch,
    read_integration_target,
)
from squadron.pipeline.merge_gate import merged_branch_problems
from squadron.review.git_utils import DiffRangeUnresolvedError, run_git, snapshot_working_tree
from squadron.review.persistence import CfClientProtocol

_logger = logging.getLogger(__name__)

_RERUN = "resume the run or repeat this command"


@dataclass(frozen=True)
class UpdateResult:
    """Where ``branch update`` left the checkout: the slice branch, or the target if merged."""

    branch: str
    target: str
    already_merged: bool


def update_slice_branch(
    slice_index: int, cwd: str, cf_client: CfClientProtocol, writers: tuple[str, ...]
) -> UpdateResult:
    """Commit the round's work on slice ``slice_index``'s branch and merge the target in.

    A branch that is merged already is only asked for its proof, and the checkout goes to the
    target. ``writers`` are the models whose uncommitted code this commits.

    Raises:
        GitEnvironmentError: the checkout is on another branch, another merge is in progress,
            something is uncommitted that a round does not leave, or a commit was refused.
        GitStateUnknownError: a git step failed and the state cannot be verified.
        MergeFailedError: tasks are unchecked, the target conflicts, or the branch was merged
            without proof (item failures; the checkout is clean).
        NoDesignFileError, SliceNotInPlanError: an item failure.
    """
    target = read_integration_target(cf_client)
    branch, _ = slice_facts(slice_index, cf_client)
    current = current_branch(cwd)
    if current not in (branch, target):
        raise GitEnvironmentError(f"on {current}, expected {branch} to update it from {target}")
    _abort_interrupted_merge(current, other=target if current == branch else branch, cwd=cwd)

    if is_in_target(branch, target, cwd):
        require_clean_tree(cwd, _RERUN)
        if problems := merged_branch_problems(slice_index, None, cwd, cf_client):
            raise merged_without_proof(slice_index, target, problems)
        if current != target:
            checkout(["checkout", target], cwd, current)
        return UpdateResult(branch, target, already_merged=True)

    if current == target:
        # A run was cut off between the checkout of the target and the merge.
        require_clean_tree(cwd, _RERUN)
        checkout(["checkout", branch], cwd, current)
    work = read_round_work(slice_index, cwd, cf_client)
    commit_round_work(work, slice_index, branch, cwd, writers)
    require_checked_tasks(slice_index, cwd, cf_client)
    catch_up(slice_index, branch, target, cwd)
    return UpdateResult(branch, target, already_merged=False)


def _abort_interrupted_merge(current: str, *, other: str, cwd: str) -> None:
    """Abort a merge of ``other`` into ``current`` that a kill cut off; refuse any other merge.

    A person who resolves a conflict leaves the same ``MERGE_HEAD``, so a merge is aborted only
    while the files are as git's own merge left them: then nothing of anyone's is lost.
    """
    merging = run_git(["rev-parse", "-q", "--verify", "MERGE_HEAD"], cwd=cwd)
    if merging is None or merging.returncode not in (0, 1):
        detail = merging.stderr.strip() if merging is not None else "git timed out"
        raise GitStateUnknownError(f"cannot tell whether a merge is in progress: {detail}")
    if merging.returncode == 1:
        return
    tip = run_git(["rev-parse", "-q", "--verify", f"refs/heads/{other}"], cwd=cwd)
    if tip is None or tip.returncode != 0 or tip.stdout.strip() != merging.stdout.strip():
        raise GitEnvironmentError(
            f"another merge is in progress on {current}: {merging.stdout.strip()}. "
            "Finish or abort it, then rerun."
        )
    if not _is_automatic_merge(other, cwd):
        raise GitEnvironmentError(
            f"an unfinished merge of {other} into {current} holds changes git did not make. "
            f"Finish it with `git commit` or drop it with `git merge --abort`, then {_RERUN}."
        )
    aborted = run_git(["merge", "--abort"], cwd=cwd)
    if aborted is None or aborted.returncode != 0:
        detail = aborted.stderr.strip() if aborted is not None else "git timed out"
        message = f"cannot abort the interrupted merge of {other} into {current}: {detail}"
        _logger.error(message)
        raise GitStateUnknownError(message)
    _logger.warning("aborted an interrupted merge of %s into %s", other, current)


def _is_automatic_merge(other: str, cwd: str) -> bool:
    """Whether the files are what git makes of merging ``other`` into ``HEAD``; unknown is no."""
    try:
        files = snapshot_working_tree(cwd)
    except (DiffRangeUnresolvedError, OSError) as exc:
        _logger.warning("cannot tell whether the unfinished merge was edited: %s", exc)
        return False
    return files == automatic_merge_tree(other, cwd)


def automatic_merge_tree(other: str, cwd: str) -> str | None:
    """The tree git's merge of ``other`` into ``HEAD`` gives, conflict markers included."""
    done = run_git(["merge-tree", "--write-tree", "HEAD", other], cwd=cwd)
    if done is None or done.returncode not in (0, 1):  # 1: there are conflicts
        detail = done.stderr.strip() if done is not None else "git timed out"
        _logger.warning("git cannot repeat the merge of %s: %s", other, detail)
        return None
    return done.stdout.partition("\n")[0].strip() or None
