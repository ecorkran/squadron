"""What the merge loop's branch steps commit on a slice branch (slice 204 D6).

A round leaves two things uncommitted: code, and the slice's code review with its archived
copies. Anything else that is dirty is somebody's unfinished work, so it is never staged.
"""

from __future__ import annotations

import logging
import os
from dataclasses import dataclass
from pathlib import Path

from squadron.pipeline.commit_plan import (
    CommitSubject,
    CommitTarget,
    SubjectPaths,
    staged_verdict,
    subject_paths,
)
from squadron.pipeline.git_ops import GitEnvironmentError, run_git_write, verify_git_state
from squadron.pipeline.guarded_commit import changed_paths
from squadron.pipeline.writer_trailer import with_writer_trailers
from squadron.review.code_content import is_code_path, project_prefix
from squadron.review.persistence import CfClientProtocol
from squadron.review.templates import BuiltinReviewTemplate

_logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class RoundWork:
    """The uncommitted paths of a round, as the repository root names them."""

    root: Path
    code: tuple[str, ...]
    reviews: tuple[str, ...]  # the code review and its archived copies
    verdict: str | None  # the review's, when it is among them


def read_round_work(slice_index: int, cwd: str, cf_client: CfClientProtocol) -> RoundWork:
    """Sort what is uncommitted in the checkout into code and the slice's code review.

    Raises:
        GitEnvironmentError: something else is uncommitted, or git cannot say what is.
        SliceNotInPlanError: the slice is not in the current plan (an item failure).
    """
    changed = changed_paths(cwd)
    if isinstance(changed, str):
        raise GitEnvironmentError(f"cannot read what is uncommitted: {changed.strip()}")
    prefix = project_prefix(cwd)
    if prefix is None:
        raise GitEnvironmentError(f"git cannot say where {cwd} is in its repository")
    review_files = _review_files(slice_index, cwd, cf_client)
    code = tuple(path for path in changed if is_code_path(path, prefix))
    reviews = tuple(path for path in changed if review_files.contains(path))
    if stray := sorted(set(changed) - set(code) - set(reviews)):
        raise GitEnvironmentError(
            f"working tree not clean: {', '.join(stray)}. Neither code nor the slice's code "
            f"review; commit or remove them, then rerun the merge of slice {slice_index}."
        )
    current = [path for path in reviews if not review_files.is_archived_review(path)]
    verdict = staged_verdict([review_files.root / path for path in current])
    return RoundWork(review_files.root, code, reviews, verdict)


def _review_files(slice_index: int, cwd: str, cf_client: CfClientProtocol) -> SubjectPaths:
    target = CommitTarget(CommitSubject.CODE, slice_index, None, BuiltinReviewTemplate.CODE, 0)
    return subject_paths(target, Path(cwd), cf_client)


def commit_round_work(
    work: RoundWork, slice_index: int, branch: str, cwd: str, writers: tuple[str, ...] = ()
) -> bool:
    """Commit ``work`` on ``branch``; ``False`` when there is nothing to commit.

    ``writers`` are the models named in the trailers of a commit that holds code.

    Raises:
        GitEnvironmentError: git or a hook refused the commit; the text is their output.
        GitStateUnknownError: git did not answer and the state cannot be verified.
    """
    if not work.code and not work.reviews:
        return False
    if work.code:
        message = with_writer_trailers(f"fix: update slice {slice_index} before its merge", writers)
    else:
        verdict = f" ({work.verdict})" if work.verdict is not None else ""
        message = f"review: re-review slice {slice_index} code{verdict}"
    # Relative to cwd, where the project's git timeout is configured.
    here = Path(cwd).resolve()
    paths = [os.path.relpath(work.root / path, here) for path in (*work.code, *work.reviews)]
    present = [path for path in paths if os.path.lexists(here / path)]
    if present:
        _write(["add", "--", *present], branch, cwd)
    # Naming the paths commits deletions too, staged or not.
    _write(["commit", "-m", message, "--", *paths], branch, cwd)
    _logger.info("committed on %s: %s", branch, message.partition("\n")[0])
    return True


def _write(args: list[str], branch: str, cwd: str) -> None:
    """A git write that takes paths as file names. A refusal is reported as git words it."""
    done = run_git_write(["--literal-pathspecs", *args], cwd=cwd)
    if done is not None and done.returncode == 0:
        return
    if done is None:
        verify_git_state(branch, cwd=cwd)
        output = "git timed out"
    else:
        output = "\n".join(text for text in (done.stderr.strip(), done.stdout.strip()) if text)
    message = f"git {args[0]} on {branch} failed: {output}"
    _logger.error(message)
    raise GitEnvironmentError(message)
