"""Whether two git trees hold the same code, and which files no review has read (204 D1, D2).

Everything outside the project documents and the development log is code here. A
comparison git cannot make is an unknown, which every caller treats as different: the
cost is a repeated review or check, never a wrong merge.
"""

from __future__ import annotations

import logging
import os
import tempfile
from collections.abc import Sequence
from pathlib import Path

from squadron.integrations.context_forge import DOCS_ROOT
from squadron.review.git_utils import (
    DiffRangeUnresolvedError,
    find_git_root,
    run_git,
    run_git_bytes,
    snapshot_working_tree,
)
from squadron.review.rounds.changed_lines import range_end

_logger = logging.getLogger(__name__)

#: The development log the devlog step appends to, in the project's directory.
DEVLOG_FILE = "DEVLOG.md"

#: What is not code: the documents tree and the development log, both below the project's prefix.
NOT_CODE = (DOCS_ROOT, DEVLOG_FILE)

# A name-only diff that lists every changed path whatever the user's git config says: no
# renames, paths from the repository root, moved submodule pointers included.
_NAME_ONLY_DIFF = (
    "diff",
    "--name-only",
    "--no-renames",
    "--no-relative",
    "--no-ext-diff",
    "--ignore-submodules=none",
    "-z",
)
# ``git update-index --index-info`` reads this mode as "remove the path".
_REMOVED_MODE = "0"


def project_prefix(cwd: str) -> str | None:
    """``cwd`` below the repository root (``""`` or ``"sub/dir/"``); ``None`` when git cannot say."""
    done = run_git(["rev-parse", "--show-prefix"], cwd=cwd)
    if done is None or done.returncode != 0:
        return None
    return done.stdout.rstrip("\n")


def is_code_path(repo_path: str, prefix: str) -> bool:
    """Whether ``repo_path`` (from the repository root) is a code file of the project at ``prefix``."""
    return not any(
        repo_path == f"{prefix}{excluded}" or repo_path.startswith(f"{prefix}{excluded}/")
        for excluded in NOT_CODE
    )


def differing_code_files(
    tree_a: str, tree_b: str, cwd: str, *, also_exclude: Sequence[str] = ()
) -> list[str] | None:
    """The code files that differ between two trees, as the repository root names them.

    A renamed file is listed under both names. ``also_exclude`` adds patterns, relative to
    ``cwd`` as a template's ``diff_exclude_patterns`` are. ``None`` means git could not
    answer (a pruned tree, a timeout), which one WARNING reports.
    """
    prefix = project_prefix(cwd)
    if prefix is None:
        _logger.warning(
            "cannot compare %s with %s: git gave no project prefix in %s; treating them as different",
            tree_a,
            tree_b,
            cwd,
        )
        return None
    pathspecs = [
        ":(top)",
        *(f":(top,exclude,literal){prefix}{excluded}" for excluded in NOT_CODE),
        *(f":(exclude){pattern}" for pattern in also_exclude),
    ]
    done = run_git([*_NAME_ONLY_DIFF, tree_a, tree_b, "--", *pathspecs], cwd=cwd)
    if done is None or done.returncode != 0:
        _logger.warning(
            "cannot compare %s with %s; treating them as different: %s",
            tree_a,
            tree_b,
            done.stderr.strip() if done is not None else "git timed out or could not run",
        )
        return None
    return [path for path in done.stdout.split("\0") if path]


def hidden_code_changed(earlier: str, end: str, cwd: str, hidden: Sequence[str]) -> bool:
    """Whether code a diff without the ``hidden`` patterns leaves out differs; unknown is yes.

    A diff with exclusions also leaves out what lies outside ``cwd``.
    """
    changed = differing_code_files(earlier, end, cwd)
    if not changed:
        return changed is None
    shown = differing_code_files(earlier, end, cwd, also_exclude=hidden)
    prefix = project_prefix(cwd)
    if shown is None or prefix is None:
        return True
    return any(path not in shown or not path.startswith(prefix) for path in changed)


def missing_files(tree: str, files: Sequence[str], cwd: str) -> list[str] | None:
    """Those of ``files`` that ``tree`` does not have; ``None`` when git cannot list it."""
    root = find_git_root(cwd)
    entries = _tree_entries(tree, frozenset(files), root) if root is not None else None
    if entries is None:
        return None
    present = {entry.partition("\t")[2] for entry in entries}
    return [path for path in files if path not in present]


def same_code(tree_a: str, tree_b: str, cwd: str) -> bool:
    """Whether both trees hold the same code; an unknown counts as different."""
    return differing_code_files(tree_a, tree_b, cwd) == []


def unreviewed_files(reviewed: str, branch: str, target: str, cwd: str) -> list[str] | None:
    """The code files a merge of ``branch`` would bring that no review has read (D2).

    They differ from the reviewed tree and also from the target: a file identical on the
    target was reviewed with its own slice. ``None`` when either comparison is unknown.
    """
    since_review = differing_code_files(reviewed, branch, cwd)
    if since_review is None or not since_review:
        return since_review
    from_target = differing_code_files(target, branch, cwd)
    if from_target is None:
        return None
    brought = frozenset(from_target)
    return [path for path in since_review if path in brought]


def tree_of(ref: str, cwd: str) -> str | None:
    """The tree of a commit, branch or tree; ``None`` when git does not have it."""
    done = run_git(["rev-parse", "--verify", "--quiet", f"{ref}^{{tree}}"], cwd=cwd)
    if done is None or done.returncode != 0:
        return None
    return done.stdout.strip() or None


def range_end_tree(diff_range: str, cwd: str) -> str | None:
    """The tree a diff range ends at; ``None`` when it has no end or git cannot say."""
    end = range_end(diff_range)
    return tree_of(end, cwd) if end is not None else None


def working_code_tree(cwd: str) -> str:
    """The tree of the working directory as it stands: ``HEAD``'s when nothing is uncommitted.

    Raises:
        DiffRangeUnresolvedError: git cannot report or snapshot the working tree.
        OSError: the index could not be copied for the snapshot.
    """
    status = run_git(["status", "--porcelain"], cwd=cwd)
    if status is None or status.returncode != 0:
        raise DiffRangeUnresolvedError(f"git could not report the working tree state in {cwd!r}.")
    if status.stdout.strip():
        return snapshot_working_tree(cwd)
    tree = tree_of("HEAD", cwd)
    if tree is None:
        raise DiffRangeUnresolvedError(f"git could not read the tree of HEAD in {cwd!r}.")
    return tree


def difference_base_tree(branch: str, reviewed: str, files: Sequence[str], cwd: str) -> str | None:
    """``branch``'s tree with each of ``files`` put back as it was in ``reviewed`` (D2).

    A diff from it to ``branch`` shows exactly ``files``, which is checked before it is
    returned. Built in a scratch index: the real index and the files are untouched.
    ``None``, with a WARNING, when git cannot build it.
    """
    root = find_git_root(cwd)
    entries = _tree_entries(reviewed, frozenset(files), root) if root is not None else None
    if root is None or entries is None:
        _logger.warning("cannot build the difference review's base: git cannot list %s", reviewed)
        return None
    # Removed before any is added: a file may stand where the reviewed tree had a directory.
    removed = [f"{_REMOVED_MODE} {'0' * 40}\t{path}" for path in files]
    index_info = "\0".join([*removed, *entries]) + "\0"
    with tempfile.TemporaryDirectory() as scratch_dir:
        env = {**os.environ, "GIT_INDEX_FILE": str(Path(scratch_dir) / "index")}
        for args, stdin in (
            (["read-tree", branch], None),
            (["update-index", "-z", "--index-info"], index_info.encode("utf-8")),
            (["write-tree"], None),
        ):
            done = run_git_bytes(args, cwd=root, stdin=stdin, env=env)
            if done is None or done.returncode != 0:
                _logger.warning(
                    "cannot build the difference review's base (git %s): %s",
                    args[0],
                    done.stderr.decode("utf-8", "replace").strip() if done else "git did not answer",
                )
                return None
    tree = done.stdout.decode("ascii").strip()
    shown = differing_code_files(tree, branch, cwd)
    if shown is None or set(shown) != set(files):
        # For example a name that is not UTF-8: a review of this base would miss a file.
        _logger.warning("the difference review's base does not show exactly the unreviewed files")
        return None
    return tree


def _tree_entries(tree: str, files: frozenset[str], root: str) -> list[str] | None:
    """``ls-tree`` lines of ``files`` in ``tree``; a file the tree lacks has none."""
    done = run_git(["ls-tree", "-r", "-z", "--full-tree", tree], cwd=root)
    if done is None or done.returncode != 0:
        return None
    lines = (line for line in done.stdout.split("\0") if line)
    return [line for line in lines if line.partition("\t")[2] in files]
