"""Scratch-worktree lifecycle for reviewing a pull request's code (slice 382, design D3).

A PR review's tool jail is a git worktree checked out from a fetched, namespaced ref —
never the caller's own working tree, so a review of someone else's branch cannot touch
the operator's uncommitted work. This module owns that worktree's full lifecycle: create,
lock (so a concurrent orphan sweep does not remove a worktree still in use), sweep orphans
left behind by a crashed or killed prior run, and remove unconditionally on every exit path.

A pull request from a fork gets no submodules: they are fetched with the operator's
git credentials, and a private repository in the worktree could end up quoted in a comment.

A malformed lock is treated as an orphan, never as an exception — a parse error here must
not fail every subsequent ``sq review pr`` (see ``sweep_orphans``).

The four git calls that write the checkout's shared worktree metadata (``worktree add``,
both ``worktree remove`` call sites, ``worktree prune``) each run under an exclusive
cross-process lock, since git does not serialize them itself (slice 929, issue #133).
The lock lives in ``metadata_lock.py``: on a platform without a file-lock module it
raises ``MetadataLockError``, which ``__enter__`` reports as a
``WorktreeCreationError`` and the never-raise cleanup paths log as a WARNING.
"""

from __future__ import annotations

import logging
import shutil
from collections.abc import Sequence
from pathlib import Path

from squadron.codehost.errors import CodeHostError
from squadron.codehost.git_refs import GIT_FETCH_TIMEOUT_SECONDS, GIT_QUERY_TIMEOUT_SECONDS
from squadron.codehost.metadata_lock import MetadataLockError, git_metadata_lock
from squadron.codehost.models import PullRequestRecord
from squadron.core.process_lock import (
    ProcessIdentityUnresolvable,
    ProcessLock,
    current_process_lock,
    is_orphan,
    read_lock,
)
from squadron.core.process_runner import PROCESS_FAILURES, ProcessRunner, ProcessTimedOutError

_logger = logging.getLogger(__name__)

_LOCK_FILENAME = "lock.json"
_CLAIM_SUFFIX = ".claim"
_GITMODULES_FILENAME = ".gitmodules"


class WorktreeError(CodeHostError):
    """Base for every scratch-worktree failure."""


class WorktreeCreationError(WorktreeError):
    """``git worktree add`` failed."""

    def __init__(self, path: Path, detail: str, *, fix_hint: str | None = None) -> None:
        super().__init__(f"failed to create worktree at {path}: {detail}", fix_hint=fix_hint)
        self.path = path
        self.detail = detail


class SubmoduleUnfetchableError(WorktreeError):
    """A submodule could not be initialized (auth failure, gone, unreachable)."""

    def __init__(self, submodule_path: str, detail: str, *, fix_hint: str | None = None) -> None:
        super().__init__(f"submodule unfetchable: {submodule_path}: {detail}", fix_hint=fix_hint)
        self.submodule_path = submodule_path
        self.detail = detail


class SubmoduleTimeoutError(WorktreeError):
    """A submodule init exceeded its bound."""

    def __init__(self, submodule_path: str, seconds: float, *, fix_hint: str | None = None) -> None:
        super().__init__(f"submodule init exceeded {seconds}s: {submodule_path}", fix_hint=fix_hint)
        self.submodule_path = submodule_path
        self.seconds = seconds


class ProcessIdentityUnresolvableError(WorktreeError):
    """This process's own start time could not be determined via ``ps``.

    Raised before any worktree exists — a lock written without a resolvable start time
    could never be matched on readback, silently defeating the orphan sweep.
    """

    def __init__(self, pid: int, *, fix_hint: str | None = None) -> None:
        super().__init__(
            f"could not determine this process's own start time via 'ps' (pid {pid})",
            fix_hint=fix_hint,
        )
        self.pid = pid


def _current_process_lock(runner: ProcessRunner) -> ProcessLock:
    """The current process's lock, with an unresolvable identity reported as a worktree error."""
    try:
        return current_process_lock(runner)
    except ProcessIdentityUnresolvable as exc:
        raise ProcessIdentityUnresolvableError(exc.pid) from exc


def _worktree_root() -> Path:
    """``~/.config/squadron/worktrees/`` — reuses the config-dir migration pattern.

    Not a second hardcoded ``~/.config/squadron``: this mirrors
    ``squadron.config.manager._config_dir`` exactly (same base), because that function is
    private to its own module and this is a sibling concern (scratch state, not config).
    """
    return Path.home() / ".config" / "squadron" / "worktrees"


def _claim_path(worktree_path: Path) -> Path:
    """The claim file for *worktree_path*, as a sibling rather than a child.

    ``git worktree add`` refuses a target directory that already exists, so the claim
    cannot be written inside the worktree it claims. It sits beside it instead, and
    ``sweep_orphans`` skips it for free: that loop already ignores non-directories.
    """
    return worktree_path.parent / f"{worktree_path.name}{_CLAIM_SUFFIX}"


def _write_claim(path: Path, lock: ProcessLock) -> None:
    """Record *lock*'s owner as the creator of *path*, before the worktree exists.

    Same payload as the lock, so ``read_lock``/``is_orphan`` interpret both with one
    set of rules: a claim whose writer died is swept exactly like a dead lock.
    """
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(lock.to_json())


def _unlink_claim(path: Path) -> None:
    """Drop a claim file. Never raises — a stray claim is swept, not fatal."""
    try:
        path.unlink(missing_ok=True)
    except OSError as exc:
        _logger.warning("Failed to remove worktree claim %s: %s", path, exc)


def _may_be_in_use(runner: ProcessRunner, lock: ProcessLock | None) -> bool:
    """Whether *lock* names an owner that is alive, or that ``ps`` could not be asked about."""
    if lock is None:
        return False
    try:
        return not is_orphan(runner, lock)
    except PROCESS_FAILURES as exc:
        # Not evidence that the owner is gone: leave its worktree for a later sweep.
        _logger.warning("Could not check whether process %d is still running: %s", lock.pid, exc)
        return True


def sweep_orphans(runner: ProcessRunner, checkout_cwd: str, root: Path | None = None) -> None:
    """Remove worktrees whose owning process is gone. Never raises.

    ``checkout_cwd`` is the trusted checkout the scratch worktrees were added from — ``git
    worktree remove``/``prune`` are subcommands of that repository, distinct from ``root``
    (where the scratch directories themselves live on disk).

    A crashed or killed ``sq review pr`` leaves its worktree and lock behind; this is the
    only cleanup path for that case; run at the start of every new
    :class:`ScratchWorktree` creation. A malformed or unreadable lock is swept the same as
    a confirmed-dead owner — the alternative, raising out of a parse error, would fail
    every subsequent ``sq review pr`` over one corrupted file (design D3).
    """
    worktree_root = root if root is not None else _worktree_root()
    if not worktree_root.is_dir():
        return

    for entry in sorted(worktree_root.iterdir()):
        if not entry.is_dir():
            continue  # also skips the sibling .claim files (see _claim_path)
        # Claim first, lock second (929 D8). No lock yet does not mean abandoned: `git
        # worktree add` refuses a pre-existing target directory, so the claim lives
        # beside the worktree and covers it until the lock lands. The creator writes
        # the lock *before* unlinking the claim, so reading in the same order means a
        # live worktree always shows at least one of the two. Lock-first let the
        # handoff fall between the reads, and a live worktree read as an orphan.
        claim = read_lock(_claim_path(entry))
        if _may_be_in_use(runner, claim):
            continue  # live creator, still setting up
        lock = read_lock(entry / _LOCK_FILENAME)
        if _may_be_in_use(runner, lock):
            continue  # live owner, matching pid and start time — leave it alone

        reason = "no readable/parseable lock" if lock is None else "owner process is gone"
        _logger.warning("Sweeping orphaned worktree %s (%s)", entry, reason)
        try:
            with git_metadata_lock(worktree_root):
                runner.run(
                    ["git", "worktree", "remove", "--force", str(entry)],
                    cwd=checkout_cwd,
                    timeout=GIT_QUERY_TIMEOUT_SECONDS,
                )
        except PROCESS_FAILURES as exc:
            _logger.warning(
                "git could not remove orphaned worktree %s; will unlink directly: %s", entry, exc
            )
        except MetadataLockError as exc:
            # sweep_orphans never raises. Abandon the whole sweep, prune included: the next
            # acquisition would almost certainly fail the same way, and each wait costs a
            # full timeout. Unlike _remove (which must clean up the worktree its own run
            # made), an orphan has no deadline, so it is left intact, directory and git
            # registration both, for the next sweep rather than half-removed now.
            _logger.warning(
                "Could not take the git metadata lock to remove orphaned worktree %s; "
                "abandoning this sweep, a later one will retry: %s",
                entry,
                exc.detail,
            )
            return
        if entry.exists():
            _rmtree(entry)

    try:
        with git_metadata_lock(worktree_root):
            runner.run(
                ["git", "worktree", "prune"], cwd=checkout_cwd, timeout=GIT_QUERY_TIMEOUT_SECONDS
            )
    except PROCESS_FAILURES as exc:
        _logger.warning("'git worktree prune' failed after sweeping orphans: %s", exc)
    except MetadataLockError as exc:
        # sweep_orphans never raises; a skipped prune is retried by the next sweep.
        _logger.warning("Could not take the git metadata lock for 'git worktree prune': %s", exc.detail)


def _metadata_lock_fix_hint(exc: MetadataLockError) -> str:
    """Remediation for a lock failure: waiting only helps when the lock was held elsewhere."""
    if exc.timed_out:
        return (
            f"Another squadron process may be holding the worktree metadata lock "
            f"({exc.lock_path}). Wait for it to finish, or stop it, then retry."
        )
    return (
        f"The worktree metadata lock ({exc.lock_path}) could not be used; waiting will not "
        f"help. PR reviews with tools need file locking and a writable "
        f"{exc.lock_path.parent}. Use --no-tools to review without a worktree."
    )


def _rmtree(path: Path) -> None:
    """Remove *path* recursively. Never raises — a leftover directory is logged, not fatal."""
    try:
        shutil.rmtree(path)
    except OSError as exc:
        _logger.warning("Failed to remove leftover worktree directory %s: %s", path, exc)


class ScratchWorktree:
    """A scratch git worktree checked out from a pull request's fetched head, for one run.

    Use as a context manager. ``__enter__`` sweeps orphans, creates the worktree, writes
    the lock, and initializes submodules when ``fetch_submodules`` is true; ``__exit__``
    removes the worktree unconditionally
    — success, exception, or (via the caller's own timeout handling) a review that ran past
    a bound.

    ``head_ref`` is the *local, namespaced* ref 381 already fetched
    (``FetchedRange.head_ref``, e.g. ``refs/squadron/pr/<remote>/<number>/head``) — not
    ``PullRequestRecord.head_ref``, which names the PR's ref on its remote and was never
    fetched into this checkout.

    ``fetch_submodules`` is false for a pull request from a fork, whose submodule directories
    then stay empty.
    """

    def __init__(
        self,
        runner: ProcessRunner,
        record: PullRequestRecord,
        head_ref: str,
        run_id: str,
        checkout_cwd: str,
        root: Path | None = None,
        *,
        fetch_submodules: bool,
    ) -> None:
        self._fetch_submodules = fetch_submodules
        self._runner = runner
        self._record = record
        self._head_ref = head_ref
        self._run_id = run_id
        self._checkout_cwd = checkout_cwd
        self._root = root if root is not None else _worktree_root()
        self._path: Path | None = None

    @property
    def path(self) -> Path:
        """The worktree's filesystem path. Only valid inside the ``with`` block."""
        if self._path is None:
            raise RuntimeError("ScratchWorktree.path accessed outside its 'with' block")
        return self._path

    def __enter__(self) -> ScratchWorktree:
        sweep_orphans(self._runner, self._checkout_cwd, self._root)

        path = self._root / f"{self._record.path_key}-{self._run_id}"
        claim_path = _claim_path(path)

        # Claim the path *before* it exists on disk. Between `git worktree add` and the
        # lock write, the directory is real but unlocked, and a concurrent run's sweep
        # would read it as an unclaimed orphan and remove it mid-setup. The claim closes
        # that window from the outside, since `add` will not accept an existing directory.
        # An unwritable root or claim path (#363), or a `ps` that cannot run (#350), is a
        # failed creation too: raise WorktreeCreationError so callers' `except WorktreeError`
        # handles it.
        try:
            self._root.mkdir(parents=True, exist_ok=True)
            lock = _current_process_lock(self._runner)
            _write_claim(claim_path, lock)
        except (OSError, *PROCESS_FAILURES) as exc:
            _logger.error("Could not prepare worktree root %s for %s: %s", self._root, path, exc)
            _unlink_claim(claim_path)
            raise WorktreeCreationError(path, str(exc)) from exc

        self._path = path

        try:
            with git_metadata_lock(self._root):
                result = self._runner.run(
                    ["git", "worktree", "add", "--detach", str(path), self._head_ref],
                    cwd=self._checkout_cwd,
                    timeout=GIT_QUERY_TIMEOUT_SECONDS,
                )
            if result.returncode != 0:
                _logger.error("git worktree add failed for %s: %s", path, result.stderr)
                raise WorktreeCreationError(path, result.stderr)

            # The lock must exist before any submodule work — it is what the sweep uses to
            # tell "worktree exists, still being set up" from "worktree exists, abandoned."
            (path / _LOCK_FILENAME).write_text(lock.to_json())
        # Unlike the sweep and exit paths, __enter__ may raise: a lock failure is a failed
        # creation, reported as one (929 D4). Must precede the BaseException clause below.
        except MetadataLockError as exc:
            _logger.error("Could not take the git metadata lock to create %s: %s", path, exc.detail)
            _unlink_claim(claim_path)
            raise WorktreeCreationError(
                path,
                exc.detail,
                fix_hint=_metadata_lock_fix_hint(exc),
            ) from exc
        except PROCESS_FAILURES as exc:
            _logger.error("Could not run 'git worktree add' for %s: %s", path, exc)
            _unlink_claim(claim_path)
            raise WorktreeCreationError(path, str(exc)) from exc
        except BaseException:
            # The claim outlives this process only as sweepable litter; drop it eagerly so
            # a failed creation leaves nothing behind. Re-raised immediately.
            _unlink_claim(claim_path)
            raise

        # Handed off: the real lock now speaks for this worktree.
        _unlink_claim(claim_path)

        if not self._fetch_submodules:
            if (path / _GITMODULES_FILENAME).exists():
                _logger.warning(
                    "Submodules are not fetched for %s: it comes from a fork, and they would be "
                    "fetched with your git credentials. Their directories are empty for the reviewer.",
                    self._record.key,
                )
            return self

        try:
            self._init_submodules(path)
        except WorktreeError:
            self._remove(path)
            raise

        return self

    def _init_submodules(self, path: Path) -> None:
        try:
            result = self._runner.run(
                ["git", "submodule", "update", "--init", "--recursive"],
                cwd=str(path),
                timeout=GIT_FETCH_TIMEOUT_SECONDS,
            )
        except ProcessTimedOutError as exc:
            submodule_path = _submodule_path_from_output(exc.argv, "") or "(unknown submodule)"
            _logger.error(
                "Submodule init exceeded %ss for %s: %s",
                GIT_FETCH_TIMEOUT_SECONDS,
                path,
                submodule_path,
            )
            raise SubmoduleTimeoutError(submodule_path, GIT_FETCH_TIMEOUT_SECONDS) from exc
        except PROCESS_FAILURES as exc:
            _logger.error("Could not run submodule init in %s: %s", path, exc)
            raise SubmoduleUnfetchableError("(unknown submodule)", str(exc)) from exc

        if result.returncode != 0:
            submodule_path = (
                _submodule_path_from_output(result.argv, result.stderr) or "(unknown submodule)"
            )
            _logger.error("Submodule unfetchable in %s: %s: %s", path, submodule_path, result.stderr)
            raise SubmoduleUnfetchableError(submodule_path, result.stderr)

    def __exit__(self, *exc_info: object) -> None:
        if self._path is not None:
            self._remove(self._path)

    def _remove(self, path: Path) -> None:
        # Documented exception to "every try/except re-raises": __exit__ must not mask the
        # original exception (if any) that is already propagating, and per design D3 the
        # review's own result stands regardless of whether cleanup succeeds. A leftover
        # directory is an operational nuisance, not a correctness failure — so every branch
        # below logs at WARNING and falls through to a direct filesystem removal attempt
        # rather than raising.
        try:
            with git_metadata_lock(self._root):
                result = self._runner.run(
                    ["git", "worktree", "remove", "--force", str(path)],
                    cwd=self._checkout_cwd,
                    timeout=GIT_QUERY_TIMEOUT_SECONDS,
                )
        except PROCESS_FAILURES as exc:
            _logger.warning(
                "git could not remove worktree %s; may require manual cleanup: %s", path, exc
            )
        except MetadataLockError as exc:
            # _remove never raises: fall through to the direct removal below, the same as a
            # git-side timeout (929 D4).
            _logger.warning(
                "Could not take the git metadata lock to remove worktree %s; "
                "may require manual cleanup: %s",
                path,
                exc.detail,
            )
        else:
            if result.returncode != 0:
                _logger.warning("Failed to remove worktree %s: %s", path, result.stderr)
        if path.exists():
            _rmtree(path)


def _submodule_path_from_output(argv: Sequence[str], stderr: str) -> str | None:
    """Best-effort extraction of the failing submodule's path from git's own output.

    ``git submodule update`` reports the path in its stderr (e.g. ``Failed to clone
    'vendor/lib'``); falls back to ``None`` (caller substitutes a placeholder) rather than
    reporting the whole command failed generically.
    """
    for line in stderr.splitlines():
        if "'" in line:
            parts = line.split("'")
            if len(parts) >= 2:
                return parts[1]
    return None
