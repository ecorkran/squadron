"""Git utilities for scoped slice diff resolution."""

from __future__ import annotations

import logging
import os
import shutil
import subprocess
import tempfile
from collections.abc import Callable
from dataclasses import dataclass
from enum import StrEnum
from pathlib import Path

from squadron.core.subprocess_text import TEXT_DECODING

_logger = logging.getLogger(__name__)

#: The diff base used when no integration branch is configured. Slice branches
#: fork from and merge into this ref by default.
DEFAULT_DIFF_BASE = "main"

#: CF config key naming an optional long-lived integration branch that work
#: branches fork from and merge into instead of ``main``.
INTEGRATION_BRANCH_KEY = "git.integration_branch"

#: Wall-clock bound on any single git invocation. Without it, a command
#: touching an unreachable remote-tracking ref blocks the review forever with
#: no output. Generous enough that a slow local repository never trips it.
GIT_COMMAND_TIMEOUT_SECONDS = 30

#: For a diff a model reads: with the user's ``diff.submodule=diff`` git would print the content
#: of a submodule, which can be private, in the middle of a public pull request's diff.
SUBMODULE_POINTERS_ONLY = "--submodule=short"


def run_git(
    args: list[str],
    *,
    cwd: str,
    env: dict[str, str] | None = None,
    timeout: int | None = None,
) -> subprocess.CompletedProcess[str] | None:
    """Run a git command, returning the CompletedProcess or None if it could not answer.

    ``env`` replaces the child's environment when given; None inherits this process's.

    ``None`` means git could not be invoked at all (missing binary, bad cwd)
    or did not finish within the timeout;
    a non-zero ``returncode`` on the returned process means git ran and
    refused. Callers must distinguish the two — they are different failures.

    Every git call in this module goes through here so the UTF-8 decoding
    pin (issue #63) is applied once, and so every call is bounded: by ``timeout``
    when given, else by ``GIT_COMMAND_TIMEOUT_SECONDS``.
    """
    bound = GIT_COMMAND_TIMEOUT_SECONDS if timeout is None else timeout
    return _bounded(
        args,
        cwd,
        bound,
        lambda: subprocess.run(
            ["git", *args],
            capture_output=True,
            text=True,
            **TEXT_DECODING,
            cwd=cwd,
            env=env,
            check=False,
            timeout=bound,
        ),
    )


def run_git_bytes(
    args: list[str], *, cwd: str, stdin: bytes | None = None, env: dict[str, str] | None = None
) -> subprocess.CompletedProcess[bytes] | None:
    """``run_git`` without text decoding, for raw git objects that must round-trip exactly.

    Text mode would replace invalid bytes and translate line endings, which silently
    changes a commit object read with ``cat-file`` and written back with ``hash-object``.
    """
    return _bounded(
        args,
        cwd,
        GIT_COMMAND_TIMEOUT_SECONDS,
        lambda: subprocess.run(
            ["git", *args],
            input=stdin,
            capture_output=True,
            cwd=cwd,
            env=env,
            check=False,
            timeout=GIT_COMMAND_TIMEOUT_SECONDS,
        ),
    )


def _bounded[T](
    args: list[str],
    cwd: str,
    timeout: int,
    invoke: Callable[[], subprocess.CompletedProcess[T]],
) -> subprocess.CompletedProcess[T] | None:
    """Run ``invoke``, mapping a timeout or a missing git to ``None`` (see ``run_git``)."""
    try:
        return invoke()
    except subprocess.TimeoutExpired:
        # Same "git could not answer" signal as OSError for every caller, but
        # a timeout is a distinct operational fault (usually an unreachable
        # remote) and must not vanish into a silent None.
        _logger.warning(
            "git %s timed out after %ds in %r; treating as unavailable",
            " ".join(args),
            timeout,
            cwd,
        )
        return None
    except OSError:
        # git is missing, not executable, or cwd does not exist. Every caller
        # already treats None as "git could not answer" and reports accordingly,
        # so this is handled rather than swallowed; it stays unlogged because it
        # is the expected signal on machines with no git, which several callers
        # (resolve_diff_base especially) must degrade past quietly.
        return None


class AncestryUnknownError(Exception):
    """``git merge-base --is-ancestor`` gave no answer.

    git could not run, timed out, or exited with something other than 0 (yes)
    or 1 (no) — typically an object missing locally. ``result`` is the
    ``run_git`` return value (``None`` when git never answered) so each caller
    can word the failure the way its own error messages already do.
    """

    def __init__(
        self, ancestor: str, descendant: str, result: subprocess.CompletedProcess[str] | None
    ) -> None:
        detail = result.stderr.strip() if result is not None else ""
        super().__init__(
            f"git merge-base --is-ancestor {ancestor} {descendant}: "
            f"{detail or 'git timed out or could not run'}"
        )
        self.ancestor = ancestor
        self.descendant = descendant
        self.result = result


def is_ancestor(ancestor: str, descendant: str, *, cwd: str) -> bool:
    """Whether ``ancestor`` is reachable from ``descendant``.

    Exit 0 is yes and exit 1 is no; both are answers. Anything else raises
    ``AncestryUnknownError`` rather than answering no, because callers differ on
    what an unknown means — some must fail, one deliberately treats it as no —
    and that choice belongs at the call site, not here.
    """
    result = run_git(["merge-base", "--is-ancestor", ancestor, descendant], cwd=cwd)
    if result is None or result.returncode not in (0, 1):
        raise AncestryUnknownError(ancestor, descendant, result)
    return result.returncode == 0


class DiffRangeUnresolvedError(Exception):
    """Raised when a slice's diff range cannot be resolved from git structure.

    No local branch and no merge commit means there is no reliable,
    structural way to know which commits belong to this slice — a
    commit-message grep was tried previously but matches unrelated commits
    that merely mention the slice number in prose (e.g. "docs: reconcile
    124 initiative status"), which silently pulled prior slices' merged
    code into the reviewed diff (issue #14). Failing loudly here is safer
    than guessing.
    """


class DiffSpecError(Exception):
    """Base for ``--diff`` specs that cannot be turned into a reviewable range.

    Carries the offending ref so callers can report it without parsing a
    message. The two subclasses are different operator errors with different
    fixes, so consumers branch on type, never on message text.
    """

    def __init__(self, message: str, *, ref: str) -> None:
        super().__init__(message)
        self.ref = ref


class NotAGitRepositoryError(DiffSpecError):
    """Git could not be invoked here at all — wrong cwd, or no git binary.

    Distinct from a ref that simply does not exist: nothing about the spec is
    at fault, so telling the operator to check their ref would send them the
    wrong way.
    """


class RefNotFoundError(DiffSpecError):
    """Git ran and could not resolve the ref. The spec itself is the problem."""


class RootCommitError(DiffSpecError):
    """The commit exists but has no parent, so there is nothing to diff it against."""


class EmptyScopeCase(StrEnum):
    """Why a diff range yielded nothing to review.

    Each member is a distinct operator error with a distinct remedy. Conflating
    them is how issue #71 stayed unexplained, so callers branch on this field
    rather than on message text — and no member may cover two diagnoses, or a
    consumer acting on one ("already merged, skip the review") silently acts on
    the other too.
    """

    #: The range had changed files, but every one matched an exclusion pattern.
    #: The operator likely wants the review omitted, or a different range.
    ALL_EXCLUDED = "all_excluded"
    #: The range itself contains no changed files — wrong base, an
    #: already-merged branch, or a typo. The range is well-formed; it is empty.
    NO_CHANGES = "no_changes"
    #: git refused the exclusion pathspec itself. Distinct from ALL_EXCLUDED:
    #: the patterns are malformed rather than over-broad, so the remedy is to
    #: fix the patterns, not to pick a different range.
    INVALID_EXCLUDE_PATTERN = "invalid_exclude_pattern"
    #: git could not compute the range at all — a bad ref, a refused range, or
    #: no usable git. Nothing is known about whether the range is empty, so this
    #: must not be folded into NO_CHANGES: "skip, already merged" is a valid
    #: response to that one and a wrong response to this.
    UNCOMPUTABLE = "uncomputable"


class EmptyScopeError(Exception):
    """Raised when a review's filtered scope contains no files.

    A review of nothing produces findings about the missing diff, which is then
    persisted as a genuine verdict and clears review gates (issue #62). Refusing
    pre-flight costs nothing and says why.

    Carries the case, the matched exclusion patterns and the excluded file count
    as structured fields so consumers never parse the message.
    """

    def __init__(
        self,
        message: str,
        *,
        case: EmptyScopeCase,
        exclude_patterns: list[str] | None = None,
        excluded_count: int = 0,
    ) -> None:
        super().__init__(message)
        self.case = case
        self.exclude_patterns = exclude_patterns or []
        self.excluded_count = excluded_count


class EmptyDiffError(Exception):
    """Raised when a diff-based review resolves to no changed files.

    The range resolved fine — it simply contains nothing. Running the review
    anyway produces a review *about the missing diff* (every finding tagged
    ``category: tooling``, locations ``unverified``) which is then persisted
    as a genuine verdict and overwrites the existing review of the same SHA.
    Because the archive is single-slot, a second such run destroys the
    surviving copy permanently — so this refuses before the model is called
    (issue #73).
    """


def parse_slice_branch(stdout: str) -> str | None:
    """Return the first branch name in ``git branch --list`` output, or None.

    Strips the ``* `` marker git puts on the current branch and the ``+ `` marker it puts on
    a branch checked out in another worktree.
    """
    for line in stdout.splitlines():
        branch = line.strip().lstrip("*+ ")
        if branch:
            return branch
    return None


def _find_slice_branch(slice_number: int, cwd: str) -> str | None:
    """Find a local branch matching '{slice_number}-slice.*'.

    Returns the branch name or None if not found.
    """
    result = run_git(["branch", "--list", f"{slice_number}-slice.*"], cwd=cwd)
    if result is None or result.returncode != 0:
        return None
    return parse_slice_branch(result.stdout)


def parse_fork_point(reflog_stdout: str) -> str | None:
    """Return the creating commit from ``git reflog show --format='%H %gs'`` output.

    The creating entry is "branch: Created from <rev>"; git also writes
    "branch: Reset to <rev>" and checkout entries, which are not forks.
    Returns None when no creating entry is present.
    """
    for line in reflog_stdout.splitlines():
        sha, _, subject = line.partition(" ")
        if subject.startswith("branch: Created from") and sha.strip():
            return sha.strip()
    return None


def _resolve_fork_point(branch: str, cwd: str) -> str | None:
    """Resolve where *branch* was created, from the branch's own reflog.

    ``git reflog show <branch>`` ends with the entry that created the ref
    ("branch: Created from ..."), whose commit is the fork point. That entry
    survives a fast-forward merge, which is what makes it usable where plain
    merge-base has collapsed to the branch tip (issue #54).

    ``merge-base --fork-point base branch`` is *not* usable here: after a
    fast-forward, base's reflog records the merge, so it resolves to the
    merged tip rather than the fork.

    Returns None when the reflog cannot answer — a fresh clone, or after
    ``git gc`` has expired the entries — so the caller falls through and
    fails loudly rather than guessing.
    """
    result = run_git(["reflog", "show", "--format=%H %gs", branch], cwd=cwd)
    if result is None or result.returncode != 0:
        return None
    return parse_fork_point(result.stdout)


def slice_merge_grep_pattern(slice_number: int) -> str:
    """Return the ERE that matches commit messages naming this slice.

    Matches both "Merge slice 303: ..." (message prose, the convention real
    merge commits use on this project) and "303-slice..." (branch-name
    convention). POSIX ERE has no word-boundary escape, so number boundaries
    are anchored explicitly with (^|[^0-9]) / ([^0-9]|$) to avoid slice 303
    matching a commit about slice 3033.
    """
    return rf"slice[^0-9]{slice_number}([^0-9]|$)|(^|[^0-9]){slice_number}-slice"


def _search_merge_commit(slice_number: int, cwd: str, ref: str) -> str | None:
    """Search ``ref`` for the newest merge commit naming this slice.

    Matches via ``slice_merge_grep_pattern``.

    Returns the commit hash or None if not found.
    """
    grep_pattern = slice_merge_grep_pattern(slice_number)
    result = run_git(
        ["log", "--merges", "--oneline", "--extended-regexp", f"--grep={grep_pattern}", ref, "-1"],
        cwd=cwd,
    )
    if result is None or result.returncode != 0 or not result.stdout.strip():
        return None
    # First word is the commit hash
    return result.stdout.strip().split()[0]


def _find_merge_commit(slice_number: int, cwd: str, base: str = DEFAULT_DIFF_BASE) -> str | None:
    """Find the merge commit for a slice branch, preferring ``base``.

    Searches ``base`` first. Because an integration branch is downstream of
    ``main``, a slice merged to ``main`` before the integration branch was
    adopted is still reachable from ``base``, so that search normally
    succeeds and the fallback never fires.

    The fallback to ``main`` covers the one case reachability does not: an
    integration branch that forked before the slice's merge and has not been
    synced since. That path can return a merge whose parent diff spans a
    batch promotion rather than this slice alone, so it logs at WARNING —
    a silently over-broad diff is the defect this base plumbing exists to
    fix (issue #32), and it should be visible if it recurs.

    Returns the commit hash or None if not found on either ref.
    """
    found = _search_merge_commit(slice_number, cwd, base)
    if found is not None:
        return found

    if base == DEFAULT_DIFF_BASE:
        return None

    found = _search_merge_commit(slice_number, cwd, DEFAULT_DIFF_BASE)
    if found is not None:
        _logger.warning(
            "slice %d: no merge commit on %r; fell back to %r (commit %s). "
            "If %r is behind %r, this diff may span a batch promotion rather "
            "than slice %d alone — verify the range or pass --diff explicitly.",
            slice_number,
            base,
            DEFAULT_DIFF_BASE,
            found,
            base,
            DEFAULT_DIFF_BASE,
            slice_number,
        )
    return found


def find_git_root(cwd: str) -> str | None:
    """Return the root of the git repository containing ``cwd``.

    Returns the absolute path string, or ``None`` if ``cwd`` is not inside
    a git repository or git is unavailable.
    """
    result = _show_toplevel(cwd)
    return _toplevel(result) if result is not None else None


def checkout_root(directory: Path) -> Path | None:
    """The resolved root of the checkout that holds *directory*.

    Outside a repository that is the resolved directory itself. ``None`` only when git
    cannot be run, which ``find_git_root`` does not tell apart from "no repository".
    When git refuses to answer inside a repository, such as one another user owns, the
    directory stands in for the root and a warning gives git's reason.
    """
    result = _show_toplevel(str(directory))
    if result is None:
        return None
    if result.returncode != 0 and _NO_REPOSITORY not in result.stderr:
        _logger.warning(
            "git refused to name the repository root of %s; using the directory itself: %s",
            directory,
            result.stderr.strip(),
        )
    return Path(_toplevel(result) or directory).resolve()


#: What git says, untranslated, about a directory outside any repository.
_NO_REPOSITORY = "not a git repository"


def _show_toplevel(cwd: str) -> subprocess.CompletedProcess[str] | None:
    untranslated = {**os.environ, "LC_ALL": "C"}
    return run_git(["rev-parse", "--show-toplevel"], cwd=cwd, env=untranslated)


def _toplevel(result: subprocess.CompletedProcess[str]) -> str | None:
    """The path ``git rev-parse --show-toplevel`` printed; ``None`` when git refused."""
    if result.returncode != 0:
        return None
    return result.stdout.strip() or None


class GitRangeUnavailableError(Exception):
    """Raised when git cannot answer for a commit-range query at all.

    Distinct from an empty-but-valid range, which returns ``[]`` rather than
    raising, per this module's ``run_git`` contract.
    """


@dataclass(frozen=True)
class CommitRecord:
    """One commit's sha, subject line and the rest of its message."""

    sha: str
    subject: str
    body: str = ""


#: ``git log`` separators: a commit body holds newlines, so records cannot be read by line.
_FIELD_SEPARATOR = "\x1f"
_RECORD_SEPARATOR = "\x1e"
_COMMIT_FORMAT = "%H%x1f%s%x1f%b%x1e"


def commits_in_range(base: str, head: str, *, cwd: str) -> list[CommitRecord]:
    """Return the commits in ``base..head``, newest first.

    An empty range returns ``[]``, not ``None`` — it does not raise.
    ``GitRangeUnavailableError`` is raised when git could not answer at all
    (missing binary, unresolvable ref) — distinguished from an empty-but-
    valid range per this module's own contract for ``run_git``.
    """
    result = run_git(["log", f"--format={_COMMIT_FORMAT}", f"{base}..{head}"], cwd=cwd)
    if result is None:
        raise GitRangeUnavailableError(
            f"Cannot list commits in {base}..{head}: git could not answer in {cwd!r}."
        )
    if result.returncode != 0:
        raise GitRangeUnavailableError(
            f"Cannot list commits in {base}..{head}: git refused ({result.stderr.strip()})."
        )
    records: list[CommitRecord] = []
    for record in result.stdout.split(_RECORD_SEPARATOR):
        if not record.strip():
            continue
        sha, subject, body = record.strip("\n").split(_FIELD_SEPARATOR, 2)
        records.append(CommitRecord(sha=sha, subject=subject, body=body.strip()))
    return records


def diff_stat_in_range(base: str, head: str, *, cwd: str) -> str:
    """``git diff --stat`` of what *head* changed since it left *base*.

    Raises ``GitRangeUnavailableError`` when git cannot answer.
    """
    result = run_git(["diff", "--stat", f"{base}...{head}"], cwd=cwd)
    if result is None or result.returncode != 0:
        detail = result.stderr.strip() if result is not None else "git could not run"
        raise GitRangeUnavailableError(f"Cannot list files changed in {base}...{head}: {detail}.")
    return result.stdout.strip()


def resolve_diff_base(cwd: str, cf_client: object | None = None) -> str:
    """Return the ref that slice branches fork from and merge into.

    Reads ``git.integration_branch`` from CF config; falls back to
    ``DEFAULT_DIFF_BASE`` when the key is unset, when ``cf`` is unavailable,
    or when reading it fails. A missing integration branch is the common
    case, not an error — and ``sq review --diff`` must keep working on
    machines with no ``cf`` installed, so this never raises.

    ``cf_client`` is injectable for testing; production callers pass None
    and get a ``ContextForgeClient``.
    """
    from squadron.integrations.context_forge import (
        ContextForgeClient,
        ContextForgeError,
        ContextForgeNotAvailable,
    )

    if cf_client is None:
        cf_client = ContextForgeClient()

    getter = getattr(cf_client, "get_config", None)
    if getter is None:
        return DEFAULT_DIFF_BASE

    try:
        value = str(getter(INTEGRATION_BRANCH_KEY)).strip()
    except (ContextForgeNotAvailable, ContextForgeError) as exc:
        # cf absent, key unknown, non-zero exit, or non-JSON output all mean
        # "no integration branch configured here" — degrade to the default
        # base rather than blocking a review. DEBUG, not WARNING: an absent
        # cf is the normal case for someone running `sq review --diff`.
        _logger.debug(
            "resolve_diff_base: CF config read failed (%s); using %s",
            exc,
            DEFAULT_DIFF_BASE,
        )
        return DEFAULT_DIFF_BASE

    if not value:
        return DEFAULT_DIFF_BASE

    _logger.info("resolve_diff_base: using integration branch %r as diff base", value)
    return value


def _resolve_rev(ref: str, cwd: str) -> str | None:
    """Resolve a git ref to its full SHA. Returns None on failure."""
    result = run_git(["rev-parse", ref], cwd=cwd)
    if result is not None and result.returncode == 0 and result.stdout.strip():
        return result.stdout.strip()
    return None


#: Git's three-dot range operator: ``a...b`` diffs b against the merge-base of
#: a and b — the change set b introduced, excluding what a gained meanwhile.
THREE_DOT = "..."

#: Git's two-dot range operator: ``a..b`` diffs the two endpoints directly.
TWO_DOT = ".."


def normalize_diff_spec(spec: str, cwd: str) -> str:
    """Return *spec* as an explicit diff range, rewriting a bare ref to merge-base form.

    A bare ``--diff main`` reaches ``git diff`` as a two-dot comparison against
    the current worktree, so every commit the base gained since the branch
    forked is reported as part of the branch's change set (issue #89). The
    merge-base form ``<ref>...HEAD`` is what the operator means.

    Ranges the operator wrote explicitly pass through untouched — including
    ``a..b``, whose two-dot semantics are then deliberate. Endpoints of an
    explicit range are **not** validated here: an unreachable endpoint surfaces
    as an empty scope, which the scope guard reports with better context.

    Raises ``NotAGitRepositoryError`` or ``RefNotFoundError`` when a bare ref
    does not resolve — before any model call is spent on it.
    """
    # Three-dot must be tested first: every three-dot spec contains a two-dot
    # substring, so the reverse order misclassifies explicit merge-base ranges.
    if THREE_DOT in spec or TWO_DOT in spec:
        return spec

    result = run_git(["rev-parse", "--verify", f"{spec}^{{commit}}"], cwd=cwd)
    if result is None:
        raise NotAGitRepositoryError(
            f"Cannot resolve --diff {spec!r}: git could not be run in {cwd!r}. "
            "Check that this is a git repository and that git is installed.",
            ref=spec,
        )
    if result.returncode != 0:
        raise RefNotFoundError(
            f"Cannot resolve --diff {spec!r}: no such ref in this repository. "
            "Check the ref name, or fetch it first.",
            ref=spec,
        )

    return f"{spec}{THREE_DOT}HEAD"


def commit_diff_spec(commit: str, cwd: str) -> str:
    """Return the range holding exactly the changes *commit* introduced.

    The range is ``<parent>..<sha>`` with the first parent, so a merge commit
    yields everything the merge brought in. Raises ``NotAGitRepositoryError``,
    ``RefNotFoundError``, or ``RootCommitError`` before any model call is spent.
    """
    result = run_git(["rev-parse", "--verify", f"{commit}^{{commit}}"], cwd=cwd)
    if result is None:
        raise NotAGitRepositoryError(
            f"Cannot resolve --commit {commit!r}: git could not be run in {cwd!r}. "
            "Check that this is a git repository and that git is installed.",
            ref=commit,
        )
    if result.returncode != 0:
        raise RefNotFoundError(
            f"Cannot resolve --commit {commit!r}: no such commit in this repository.",
            ref=commit,
        )
    sha = result.stdout.strip()

    parent = run_git(["rev-parse", "--verify", "--quiet", f"{sha}^1"], cwd=cwd)
    if parent is None:
        raise NotAGitRepositoryError(
            f"Cannot resolve the parent of --commit {commit!r}: git could not answer in {cwd!r}.",
            ref=commit,
        )
    if parent.returncode != 0:
        raise RootCommitError(
            f"Cannot review --commit {commit!r}: it has no parent to diff against.",
            ref=commit,
        )
    return f"{parent.stdout.strip()}{TWO_DOT}{sha}"


def changed_paths(diff: str, cwd: str, exclude_patterns: list[str] | None) -> list[str] | None:
    """Return changed paths for *diff*, or None if git could not answer.

    ``None`` is distinct from ``[]``: the former means the range could not be
    computed at all, the latter that it computed to nothing. Collapsing them is
    what let an unreadable range look like an empty one.
    """
    args = ["diff", "--name-only", diff]
    if exclude_patterns:
        args += ["--", ".", *(f":!{pattern}" for pattern in exclude_patterns)]
    result = run_git(args, cwd=cwd)
    if result is None or result.returncode != 0:
        return None
    return [line.strip() for line in result.stdout.splitlines() if line.strip()]


def assert_reviewable_scope(
    diff: str,
    cwd: str,
    exclude_patterns: list[str] | None = None,
) -> list[str]:
    """Refuse a review whose filtered scope contains no files. Returns those files.

    Computes the unfiltered and filtered path lists itself rather than reusing
    either caller's ``extract_diff_paths`` call: both are nested under a rules
    directory check, so a guard hung off them would silently not run whenever no
    rules directory resolves — which is the review most in need of the guard.

    Logs at WARNING before raising. A typed exception surfaces at WARNING+ only
    if each entry point's handler happens to log it, and this function exists to
    turn a silent pass into a loud failure, so the level is not left to the
    caller.

    Raises ``EmptyScopeError`` carrying an ``EmptyScopeCase``.
    """
    unfiltered = changed_paths(diff, cwd, None)
    if unfiltered is None:
        _logger.warning("Refusing review of %r in %r: git could not compute the range.", diff, cwd)
        raise EmptyScopeError(
            f"Cannot review {diff!r}: git could not compute that range. "
            "Check the range and that this is a git repository.",
            case=EmptyScopeCase.UNCOMPUTABLE,
        )

    if not unfiltered:
        _logger.warning("Refusing review of %r in %r: the range has no changed files.", diff, cwd)
        raise EmptyScopeError(
            f"Cannot review {diff!r}: that range contains no changed files. "
            "The base may be wrong, or the branch may already be merged.",
            case=EmptyScopeCase.NO_CHANGES,
        )

    # With no exclusion patterns the filtered form is the same git command with
    # the same arguments, so reuse the answer rather than spawning it twice.
    filtered = changed_paths(diff, cwd, exclude_patterns) if exclude_patterns else unfiltered
    if filtered is None:
        # The unfiltered form worked, so the pathspec is what git refused.
        _logger.warning(
            "Refusing review of %r in %r: git rejected the exclusion pathspec %r.",
            diff,
            cwd,
            exclude_patterns,
        )
        raise EmptyScopeError(
            f"Cannot review {diff!r}: git rejected the exclusion patterns "
            f"{exclude_patterns!r}. Check the pattern syntax.",
            case=EmptyScopeCase.INVALID_EXCLUDE_PATTERN,
            exclude_patterns=exclude_patterns,
            # Not excluded_count: nothing was excluded — git refused the
            # pathspec before filtering anything.
        )

    if not filtered:
        excluded_count = len(unfiltered)
        _logger.warning(
            "Refusing review of %r in %r: all %d changed file(s) matched the exclusion patterns %r.",
            diff,
            cwd,
            excluded_count,
            exclude_patterns,
        )
        raise EmptyScopeError(
            f"Cannot review {diff!r}: all {excluded_count} changed file(s) matched "
            f"the exclusion patterns {exclude_patterns!r}. Review a range that "
            "contains reviewable code, or omit the review for this change.",
            case=EmptyScopeCase.ALL_EXCLUDED,
            exclude_patterns=exclude_patterns,
            excluded_count=excluded_count,
        )

    return filtered


def _checked_out_with_uncommitted_work(branch: str, cwd: str) -> bool:
    """True when *branch* is this checkout's current branch and its tree is dirty.

    Raises ``DiffRangeUnresolvedError`` when git cannot say: guessing "clean"
    would review the committed code and call it the slice as it stands.
    """
    head = run_git(["symbolic-ref", "--quiet", "--short", "HEAD"], cwd=cwd)
    if head is None:
        raise DiffRangeUnresolvedError(f"git could not report the current branch in {cwd!r}.")
    # Non-zero is a detached HEAD: no branch is checked out, so not this one.
    if head.returncode != 0 or head.stdout.strip() != branch:
        return False
    status = run_git(["status", "--porcelain"], cwd=cwd)
    if status is None or status.returncode != 0:
        raise DiffRangeUnresolvedError(f"git could not report the working tree state in {cwd!r}.")
    return bool(status.stdout.strip())


def snapshot_working_tree(cwd: str) -> str:
    """Write the working tree as a git tree object and return its SHA.

    ``git add -A`` into a scratch index: tracked edits, deletions and untracked
    files, ``.gitignore`` honoured. The real index and the files are untouched.
    It is the same staging a code round's commit does, so this is the tree that
    commit will record.

    Raises ``DiffRangeUnresolvedError`` when git refuses (an unresolved merge, for one).
    """
    located = run_git(["rev-parse", "--git-path", "index"], cwd=cwd)
    if located is None or located.returncode != 0:
        raise DiffRangeUnresolvedError(f"git could not locate the index in {cwd!r}.")
    real_index = Path(cwd) / located.stdout.strip()

    with tempfile.TemporaryDirectory() as scratch_dir:
        scratch_index = Path(scratch_dir) / "index"
        # Start from the real index so unchanged files are not hashed again.
        shutil.copyfile(real_index, scratch_index)
        env = {**os.environ, "GIT_INDEX_FILE": str(scratch_index)}
        _run_snapshot_step(["add", "-A"], cwd, env)
        return _run_snapshot_step(["write-tree"], cwd, env)


def _run_snapshot_step(args: list[str], cwd: str, env: dict[str, str]) -> str:
    """Run one scratch-index git command and return its stdout; raise if git refuses."""
    done = run_git(args, cwd=cwd, env=env)
    if done is None or done.returncode != 0:
        detail = done.stderr.strip() if done is not None else "git did not answer"
        raise DiffRangeUnresolvedError(
            f"Could not snapshot the working tree in {cwd!r} (git {' '.join(args)}): {detail}"
        )
    return done.stdout.strip()


def resolve_slice_diff_range(slice_number: int, cwd: str, base: str | None = None) -> str:
    """Resolve the git diff range for a slice's commits.

    When the slice's branch is checked out in ``cwd`` with uncommitted work, the
    range ends at a snapshot of the working tree instead of the branch tip, so
    the diff is the slice as it stands on disk (#395).

    ``base`` is the ref the slice branch forked from — ``main``, or the
    configured ``git.integration_branch`` when one is set. Pass None to
    resolve it from CF config. Taking it as a parameter keeps this module
    free of config I/O; callers that already know the base can supply it.

    Precedence:
    1. Local branch exists → merge-base three-dot diff against ``base``
    2. Merge commit found on ``base`` (or ``main``) → parent diff of merge

    Raises ``DiffRangeUnresolvedError`` if neither resolves. A prior
    commit-message-grep fallback (path 3) was removed (issue #14): it
    matched any commit whose message contained the slice number as a
    bare token, including unrelated commits (e.g. "docs: reconcile 124
    initiative status") that could be older than the slice's actual
    work — silently pulling a wider, wrong range into what the review
    model was told was "this slice's diff." No text heuristic over
    commit messages can safely distinguish real slice-work commits from
    incidental mentions, so failing loudly beats guessing.

    Returns a diff range string suitable for ``git diff <range>``.
    """
    if base is None:
        base = resolve_diff_base(cwd)

    empty_branch: str | None = None
    branch = _find_slice_branch(slice_number, cwd)
    if branch is not None:
        # Compute merge-base for three-dot diff. Using `base` rather than a
        # hardcoded "main" is the fix for issue #32: on a repo with an
        # integration branch, or where earlier band work was already
        # promoted, merge-base against main returns the whole accumulated
        # band instead of this slice's own diff.
        mb_result = run_git(["merge-base", base, branch], cwd=cwd)
        if mb_result is not None and mb_result.returncode == 0 and mb_result.stdout.strip():
            merge_base = mb_result.stdout.strip()
            # Check if branch tip equals merge-base — if so,
            # branch is fully merged and three-dot diff will be
            # empty. Fall through to merge commit path instead.
            branch_tip = _resolve_rev(branch, cwd)
            if branch_tip is None or merge_base != branch_tip:
                _logger.debug(
                    "slice %d: diff range from merge-base(%s, %s)",
                    slice_number,
                    base,
                    branch,
                )
                if _checked_out_with_uncommitted_work(branch, cwd):
                    # #395: a revise round is reviewed before it is committed.
                    return f"{merge_base}{TWO_DOT}{snapshot_working_tree(cwd)}"
                return f"{merge_base}{THREE_DOT}{branch}"
            # branch_tip == merge_base: the branch is fully contained in
            # base. A --no-ff merge leaves a merge commit for the path
            # below, but a fast-forward merge leaves none (issue #54), and
            # fast-forward is git's default when base has not diverged.
            # The reflog still records where the branch forked, which is
            # exact — unlike a commit-message search over base, which
            # issue #14 removed for silently widening the range.
            fork_point = _resolve_fork_point(branch, cwd)
            if fork_point is not None and fork_point != branch_tip:
                _logger.debug(
                    "slice %d: diff range from fork-point(%s, %s)",
                    slice_number,
                    base,
                    branch,
                )
                return f"{fork_point}..{branch_tip}"
            # Reflog says the branch was created at its current tip: it has
            # never had a commit of its own (nothing to merge or review).
            if fork_point is not None:
                empty_branch = branch
        # merge-base failed or branch is merged — fall through

    merge_commit = _find_merge_commit(slice_number, cwd, base)
    if merge_commit is not None:
        return f"{merge_commit}^1..{merge_commit}^2"

    if empty_branch is not None:
        raise DiffRangeUnresolvedError(
            f"Could not resolve diff range for slice {slice_number}: branch "
            f"'{empty_branch}' exists but has no commits of its own beyond "
            f"{base}. Nothing to review yet."
        )

    searched = base if base == DEFAULT_DIFF_BASE else f"{base} or {DEFAULT_DIFF_BASE}"
    raise DiffRangeUnresolvedError(
        f"Could not resolve diff range for slice {slice_number}: no local "
        f"branch matching '{slice_number}-slice.*' and no merge commit "
        f"found on {searched}. Pass --diff explicitly to review a specific range."
    )
