"""Whether a slice branch may merge: the one place that decides (slice 204 D5).

A branch merges when its code is what the last code review read, the review is acceptable,
and the configured checks passed on that code with the target merged in. The gate reads what
is saved (the review file, the check record) and compares it with the branch by content, so
a run, a resumed run and ``sq _branch`` get the same answer.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from enum import StrEnum

from squadron.config.manager import read_check_commands
from squadron.pipeline.checks import ChecksRecord, ChecksStatus, read_record, reusable
from squadron.pipeline.git_ops import (
    branch_behind_count,
    commit_message,
    merge_commit_of,
    read_integration_target,
    slice_branch_name,
)
from squadron.pipeline.loop_config import LoopCondition
from squadron.review.code_content import tree_of, unreviewed_files
from squadron.review.persistence import CfClientProtocol, resolve_slice_info
from squadron.review.saved_review import (
    SavedReview,
    SavedReviewError,
    code_review_path,
    read_saved_review,
)

#: The output of a refused ``branch: merge`` that lists its problems' kinds, as strings.
GATE_PROBLEMS_OUTPUT = "gate_problems"

_NAMED_FILES = 3  # unreviewed files a message names
_SHORT_TREE = 7
_CHECKS_PREFIX = "Checks: "
_NO_CHECKS = "none configured"
#: The line ``evidence_lines`` writes about the checks, and nothing else.
_CHECKS_LINE = re.compile(
    rf"{_CHECKS_PREFIX}(?:{_NO_CHECKS}|\d+ passed, tree [0-9a-f]{{{_SHORT_TREE}}})"
)


class GateProblemKind(StrEnum):
    """What a branch lacks. The fix dispatch reads it, so nothing parses a message."""

    REVIEW = "review"  # there is no usable code review
    UNREVIEWED = "unreviewed"  # code differs from what the review read
    VERDICT = "verdict"  # the review's verdict is not acceptable
    CHECKS = "checks"  # nothing proves that the checks pass on this code
    BEHIND = "behind"  # the target has commits the branch lacks


@dataclass(frozen=True)
class GateProblem:
    """One reason a branch may not merge."""

    kind: GateProblemKind
    message: str


def merge_problems(
    slice_index: int,
    target: str,
    accept: LoopCondition | None,
    cwd: str,
    cf_client: CfClientProtocol,
) -> list[GateProblem]:
    """Every reason slice ``slice_index``'s branch may not merge; empty when it may.

    ``target`` is the ref on the target's side. ``accept`` is the lowest acceptable review
    verdict; ``None`` leaves the verdict out. What cannot be read or compared is a problem.

    Raises:
        ValueError: the slice is not in the plan, or has no design file.
        ContextForgeError: cf cannot be read.
        GitEnvironmentError: git cannot count the target's commits.
    """
    info = resolve_slice_info(cf_client, slice_index)
    branch = slice_branch_name(slice_index, info["design_file"])
    tip = tree_of(branch, cwd)
    if tip is None:
        return [GateProblem(GateProblemKind.REVIEW, f"git has no branch {branch}")]
    try:
        review = read_saved_review(code_review_path(info, cwd))
    except SavedReviewError as exc:
        problems = [_review_problem(slice_index, str(exc))]
    else:
        problems = _review_problems(slice_index, review, tip, target, accept, cwd)
    problems += _checks_problems(tip, cwd)
    if behind := branch_behind_count(branch, target, cwd=cwd):
        message = (
            f"{target} has {behind} commit(s) that {branch} lacks, so the merged code was not "
            f"checked; run `sq _branch update --slice {slice_index}`"
        )
        problems.append(GateProblem(GateProblemKind.BEHIND, message))
    return problems


def merged_branch_problems(
    slice_index: int, accept: LoopCondition | None, cwd: str, cf_client: CfClientProtocol
) -> list[GateProblem]:
    """What was missing when slice ``slice_index``'s branch, which is merged, was merged.

    ``merge_problems`` against the target as it was just before the merge commit. Without
    such a commit nobody can tell what was merged, which is a problem of its own. A merge
    commit that states its checks as this gate writes them proves them, and
    the check record may describe other code by now, as each run overwrites it.

    Raises:
        ValueError, ContextForgeError, GitEnvironmentError: as ``merge_problems``.
    """
    target = read_integration_target(cf_client)
    branch = slice_branch_name(slice_index, resolve_slice_info(cf_client, slice_index)["design_file"])
    merge = merge_commit_of(branch, target, cwd=cwd)
    if merge is None:
        message = f"{target} has no merge commit for {branch}, so what was merged is unknown"
        return [GateProblem(GateProblemKind.REVIEW, message)]
    problems = merge_problems(slice_index, f"{merge}^1", accept, cwd, cf_client)
    if any(_CHECKS_LINE.fullmatch(line) for line in commit_message(merge, cwd=cwd).splitlines()):
        return [problem for problem in problems if problem.kind is not GateProblemKind.CHECKS]
    return problems


def _review_problem(slice_index: int, why: str) -> GateProblem:
    message = f"no usable code review: {why}; run `sq review code {slice_index}`"
    return GateProblem(GateProblemKind.REVIEW, message)


def _review_problems(
    slice_index: int,
    review: SavedReview,
    tip: str,
    target: str,
    accept: LoopCondition | None,
    cwd: str,
) -> list[GateProblem]:
    path, reviewed = review["review_file"], review["reviewed_tree"]
    if review["provider_failure"]:
        return [_review_problem(slice_index, f"{path} records a failed provider call")]
    if reviewed is None:
        return [_review_problem(slice_index, f"{path} names no reviewed tree")]
    problems: list[GateProblem] = []
    unread = unreviewed_files(reviewed, tip, target, cwd)
    if unread is None:
        message = f"git cannot compare the branch with the reviewed tree {reviewed}"
        problems.append(GateProblem(GateProblemKind.UNREVIEWED, message))
    elif unread:
        named = ", ".join(unread[:_NAMED_FILES])
        more = f" and {len(unread) - _NAMED_FILES} more" if len(unread) > _NAMED_FILES else ""
        message = f"no review has read {named}{more}; run `sq review code {slice_index}`"
        problems.append(GateProblem(GateProblemKind.UNREVIEWED, message))
    verdict = review["verdict"] or "missing"
    if accept is not None and review["pm_accepted"] is None and not accept.met_by_verdict(verdict):
        message = f"the code review's verdict is {verdict}, and {accept.value} is required"
        problems.append(GateProblem(GateProblemKind.VERDICT, message))
    return problems


def _checks_problems(tip: str, cwd: str) -> list[GateProblem]:
    try:
        commands = read_check_commands(cwd)
    except ValueError as exc:
        return [GateProblem(GateProblemKind.CHECKS, str(exc))]
    record = read_record(cwd)
    if record is not None and reusable(record, commands, tip, cwd):
        return []
    return [GateProblem(GateProblemKind.CHECKS, f"{_unproven(record, commands)}; run `sq _checks`")]


def _unproven(record: ChecksRecord | None, commands: list[str]) -> str:
    """Why ``record`` does not prove that the checks pass on the branch."""
    if record is None:
        return "the checks have not run here"
    if record.status is not ChecksStatus.PASSED:
        failed = ", ".join(f"`{result.command}`" for result in record.commands if not result.passed)
        return f"the checks failed{f': {failed}' if failed else ''}"
    if [result.command for result in record.commands] != commands:
        return "the check commands changed since they passed"
    return "the code changed since the checks passed"


def evidence_lines(slice_index: int, cwd: str, cf_client: CfClientProtocol) -> list[str]:
    """The two lines a merge commit carries about its review and checks.

    Only for a branch ``merge_problems`` let through, so both facts are there to read.

    Raises:
        SavedReviewError: the review file is gone or unreadable.
        ValueError: the check record is gone or unreadable.
    """
    review = read_saved_review(code_review_path(resolve_slice_info(cf_client, slice_index), cwd))
    record = read_record(cwd)
    if record is None or review["reviewed_tree"] is None:
        raise ValueError(f"slice {slice_index}'s review or check record is gone")
    accepted = ", accepted by the PM" if review["pm_accepted"] is not None else ""
    checks = (
        f"{len(record.commands)} passed, tree {record.tree[:_SHORT_TREE]}"
        if record.commands
        else _NO_CHECKS
    )
    return [
        f"Reviewed: {review['verdict']}{accepted}, tree {review['reviewed_tree'][:_SHORT_TREE]}",
        f"{_CHECKS_PREFIX}{checks}",
    ]
