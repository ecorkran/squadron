"""Tests for git_utils — scoped slice diff resolution."""

from __future__ import annotations

import subprocess
from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest

from squadron.integrations.context_forge import (
    ContextForgeError,
    ContextForgeNotAvailable,
)
from squadron.review.git_utils import (
    DEFAULT_DIFF_BASE,
    GIT_COMMAND_TIMEOUT_SECONDS,
    INTEGRATION_BRANCH_KEY,
    AncestryUnknownError,
    DiffRangeUnresolvedError,
    EmptyScopeCase,
    EmptyScopeError,
    NotAGitRepositoryError,
    RefNotFoundError,
    RootCommitError,
    _find_merge_commit,
    _find_slice_branch,
    _resolve_fork_point,
    assert_reviewable_scope,
    changed_paths,
    checkout_root,
    commit_diff_spec,
    find_git_root,
    is_ancestor,
    normalize_diff_spec,
    parse_fork_point,
    parse_slice_branch,
    resolve_diff_base,
    resolve_slice_diff_range,
    run_git,
    slice_merge_grep_pattern,
)
from tests.conftest import run_test_git

_GIT_UTILS_SUBPROCESS = "squadron.review.git_utils.subprocess.run"


class TestFindSliceBranch:
    """Tests for _find_slice_branch()."""

    def test_find_branch_exists(self) -> None:
        mock_result = MagicMock()
        mock_result.returncode = 0
        mock_result.stdout = "  122-slice.review-context-enrichment\n"

        with patch(_GIT_UTILS_SUBPROCESS, return_value=mock_result):
            result = _find_slice_branch(122, ".")
        assert result == "122-slice.review-context-enrichment"

    def test_find_branch_not_found(self) -> None:
        mock_result = MagicMock()
        mock_result.returncode = 0
        mock_result.stdout = ""

        with patch(_GIT_UTILS_SUBPROCESS, return_value=mock_result):
            result = _find_slice_branch(999, ".")
        assert result is None

    def test_find_branch_subprocess_error(self) -> None:
        with patch(
            _GIT_UTILS_SUBPROCESS,
            side_effect=FileNotFoundError("git not found"),
        ):
            result = _find_slice_branch(122, ".")
        assert result is None


class TestFindMergeCommit:
    """Tests for _find_merge_commit()."""

    def test_find_merge_commit_found(self) -> None:
        mock_result = MagicMock()
        mock_result.returncode = 0
        mock_result.stdout = "abc1234 Merge branch '122-slice.foo'\n"

        with patch(_GIT_UTILS_SUBPROCESS, return_value=mock_result):
            result = _find_merge_commit(122, ".")
        assert result == "abc1234"

    def test_find_merge_commit_not_found(self) -> None:
        mock_result = MagicMock()
        mock_result.returncode = 0
        mock_result.stdout = ""

        with patch(_GIT_UTILS_SUBPROCESS, return_value=mock_result):
            result = _find_merge_commit(999, ".")
        assert result is None

    def test_find_merge_commit_subprocess_error(self) -> None:
        with patch(
            _GIT_UTILS_SUBPROCESS,
            side_effect=OSError("git error"),
        ):
            result = _find_merge_commit(122, ".")
        assert result is None

    @pytest.mark.parametrize(
        ("message", "slice_number", "should_match"),
        [
            # Real convention: "Merge slice 303: judge-gated cycle conventions"
            ("Merge slice 303: judge-gated cycle conventions", 303, True),
            # Branch-name convention: "303-slice.foo"
            ("Merge branch '303-slice.foo'", 303, True),
            # Boundary false-positive: slice 303 must not match slice 3033
            ("Merge slice 3033: unrelated work", 303, False),
            ("Merge branch '3033-slice.unrelated'", 303, False),
        ],
    )
    def test_grep_pattern_against_real_git(
        self, message: str, slice_number: int, should_match: bool
    ) -> None:
        """Exercise the real `git log --grep` pattern, not a mocked subprocess.

        A mock that only asserts on stdout-parsing can't catch a grep
        pattern that never matches real commit messages (issue #14
        follow-up regression: the merge-commit grep used the branch-name
        word order "{n}-slice" while actual merge commits on this project
        read "Merge slice {n}: ..." — the pattern silently never matched).
        """
        grep_pattern = (
            rf"slice[^0-9]{slice_number}([^0-9]|$)"
            rf"|(^|[^0-9]){slice_number}-slice"
        )
        # Use grep directly against the literal message to isolate pattern
        # correctness from repository state (no real commit needed).
        grep_result = subprocess.run(
            ["grep", "-E", grep_pattern],
            input=message,
            capture_output=True,
            text=True,
            check=False,
        )
        matched = grep_result.returncode == 0
        assert matched == should_match


class TestResolveForkPoint:
    """Real-git tests: the reflog parsing is the part mocks cannot cover."""

    @staticmethod
    def _git(cwd: Path, *args: str) -> None:
        subprocess.run(["git", *args], cwd=cwd, check=True, capture_output=True)

    def _repo_with_ff_merged_slice(self, tmp_path: Path) -> Path:
        self._git(tmp_path, "init", "-q", "-b", "main")
        self._git(tmp_path, "config", "user.email", "t@t.co")
        self._git(tmp_path, "config", "user.name", "T")
        (tmp_path / "a.txt").write_text("base\n")
        self._git(tmp_path, "add", "-A")
        self._git(tmp_path, "commit", "-qm", "base")
        self._git(tmp_path, "checkout", "-q", "-b", "211-slice.foo")
        (tmp_path / "b.txt").write_text("one\n")
        self._git(tmp_path, "add", "-A")
        self._git(tmp_path, "commit", "-qm", "feat: slice work")
        self._git(tmp_path, "checkout", "-q", "main")
        self._git(tmp_path, "merge", "--ff-only", "-q", "211-slice.foo")
        return tmp_path

    def test_fork_point_from_branch_reflog(self, tmp_path: Path) -> None:
        repo = self._repo_with_ff_merged_slice(tmp_path)
        base_sha = subprocess.run(
            ["git", "rev-parse", "main~1"],
            cwd=repo,
            capture_output=True,
            text=True,
            check=True,
        ).stdout.strip()
        assert _resolve_fork_point("211-slice.foo", str(repo)) == base_sha

    def test_fork_point_returns_none_for_unknown_branch(self, tmp_path: Path) -> None:
        repo = self._repo_with_ff_merged_slice(tmp_path)
        assert _resolve_fork_point("no-such-branch", str(repo)) is None

    def test_end_to_end_ff_merged_slice_yields_slice_files_only(self, tmp_path: Path) -> None:
        """The real #54 repro: range must cover the slice's file, not the base."""
        repo = self._repo_with_ff_merged_slice(tmp_path)
        diff_range = resolve_slice_diff_range(211, str(repo), base="main")
        changed = subprocess.run(
            ["git", "diff", "--name-only", diff_range],
            cwd=repo,
            capture_output=True,
            text=True,
            check=True,
        ).stdout.split()
        assert changed == ["b.txt"]

    def test_empty_slice_branch_error_says_no_commits(self, tmp_path: Path) -> None:
        """A branch with no commits of its own is not reported as a missing branch."""
        self._git(tmp_path, "init", "-q", "-b", "main")
        self._git(tmp_path, "config", "user.email", "t@t.co")
        self._git(tmp_path, "config", "user.name", "T")
        (tmp_path / "a.txt").write_text("base\n")
        self._git(tmp_path, "add", "-A")
        self._git(tmp_path, "commit", "-qm", "base")
        self._git(tmp_path, "checkout", "-q", "-b", "127-slice.empty")
        with pytest.raises(DiffRangeUnresolvedError) as exc_info:
            resolve_slice_diff_range(127, str(tmp_path), base="main")
        message = str(exc_info.value)
        assert "127-slice.empty" in message
        assert "no commits" in message
        assert "no local branch" not in message


class TestSliceDiffCoversWorkingTree:
    """Real-git tests for #395: a checked-out slice is reviewed as it stands on disk."""

    @staticmethod
    def _git(cwd: Path, *args: str) -> str:
        done = subprocess.run(["git", *args], cwd=cwd, check=True, capture_output=True, text=True)
        return done.stdout

    def _repo_on_slice_branch(self, repo: Path) -> Path:
        self._git(repo, "init", "-q", "-b", "main")
        self._git(repo, "config", "user.email", "t@t.co")
        self._git(repo, "config", "user.name", "T")
        (repo / ".gitignore").write_text("ignored.log\n")
        (repo / "a.txt").write_text("base\n")
        self._git(repo, "add", "-A")
        self._git(repo, "commit", "-qm", "base")
        self._git(repo, "checkout", "-q", "-b", "395-slice.foo")
        (repo / "b.txt").write_text("defect\n")
        self._git(repo, "add", "-A")
        self._git(repo, "commit", "-qm", "feat: slice work")
        return repo

    def test_uncommitted_fix_and_new_file_are_in_the_diff(self, tmp_path: Path) -> None:
        """A revise round's edit is uncommitted when its review runs; the review must see it."""
        repo = self._repo_on_slice_branch(tmp_path)
        (repo / "b.txt").write_text("fixed\n")
        (repo / "c.txt").write_text("new file\n")
        (repo / "ignored.log").write_text("noise\n")
        status_before = self._git(repo, "status", "--porcelain")

        diff_range = resolve_slice_diff_range(395, str(repo), base="main")

        diff = self._git(repo, "diff", diff_range)
        assert "+fixed" in diff
        assert "+defect" not in diff
        assert self._git(repo, "diff", "--name-only", diff_range).split() == ["b.txt", "c.txt"]
        # The snapshot is taken through a scratch index: nothing is staged or changed.
        assert self._git(repo, "status", "--porcelain") == status_before

    def test_clean_checkout_keeps_the_committed_range(self, tmp_path: Path) -> None:
        repo = self._repo_on_slice_branch(tmp_path)
        merge_base = self._git(repo, "rev-parse", "main").strip()
        assert resolve_slice_diff_range(395, str(repo), base="main") == (
            f"{merge_base}...395-slice.foo"
        )

    def test_snapshot_refusal_raises_instead_of_reviewing_committed_code(self, tmp_path: Path) -> None:
        """If git cannot write the tree, the review must not fall back to the stale range."""
        repo = self._repo_on_slice_branch(tmp_path)
        (repo / "b.txt").write_text("fixed\n")

        def refuse_write_tree(
            args: list[str], *, cwd: str, env: dict[str, str] | None = None
        ) -> subprocess.CompletedProcess[str] | None:
            if args == ["write-tree"]:
                return subprocess.CompletedProcess(args, 128, stdout="", stderr="unmerged entry")
            return run_git(args, cwd=cwd, env=env)

        with patch("squadron.review.git_utils.run_git", side_effect=refuse_write_tree):
            with pytest.raises(DiffRangeUnresolvedError, match="unmerged entry"):
                resolve_slice_diff_range(395, str(repo), base="main")

    def test_dirty_tree_on_another_branch_is_not_the_slice(self, tmp_path: Path) -> None:
        """Edits on some other checked-out branch are not this slice's work."""
        repo = self._repo_on_slice_branch(tmp_path)
        merge_base = self._git(repo, "rev-parse", "main").strip()
        self._git(repo, "checkout", "-q", "main")
        (repo / "a.txt").write_text("edited on main\n")
        assert resolve_slice_diff_range(395, str(repo), base="main") == (
            f"{merge_base}...395-slice.foo"
        )


class TestResolveSliceDiffRange:
    """Tests for resolve_slice_diff_range()."""

    def test_resolve_branch_exists_unmerged(self) -> None:
        """Branch exists and tip differs from merge-base → three-dot."""
        mb_result = MagicMock()
        mb_result.returncode = 0
        mb_result.stdout = "deadbeef\n"

        with (
            patch(
                "squadron.review.git_utils._find_slice_branch",
                return_value="122-slice.foo",
            ),
            patch(
                _GIT_UTILS_SUBPROCESS,
                return_value=mb_result,
            ),
            patch(
                "squadron.review.git_utils._resolve_rev",
                return_value="cafebabe",
            ),
        ):
            result = resolve_slice_diff_range(122, ".")
        assert result == "deadbeef...122-slice.foo"

    def test_resolve_branch_exists_already_merged(self) -> None:
        """Branch exists but tip == merge-base → fall through to merge commit."""
        mb_result = MagicMock()
        mb_result.returncode = 0
        mb_result.stdout = "deadbeef\n"

        with (
            patch(
                "squadron.review.git_utils._find_slice_branch",
                return_value="122-slice.foo",
            ),
            patch(
                _GIT_UTILS_SUBPROCESS,
                return_value=mb_result,
            ),
            patch(
                "squadron.review.git_utils._resolve_rev",
                return_value="deadbeef",
            ),
            patch(
                "squadron.review.git_utils._find_merge_commit",
                return_value="merge123",
            ),
        ):
            result = resolve_slice_diff_range(122, ".")
        assert result == "merge123^1..merge123^2"

    def test_resolve_fast_forward_merged_uses_fork_point(self) -> None:
        """Fast-forward merge: no merge commit exists, so use the branch reflog.

        Issue #54. Fast-forward is git's default when the target has not
        diverged, so this is the common case for a merged slice — both prior
        paths miss it: tip == merge-base collapses the three-dot diff, and a
        fast-forward leaves no merge commit to find.
        """
        mb_result = MagicMock()
        mb_result.returncode = 0
        mb_result.stdout = "deadbeef\n"

        with (
            patch(
                "squadron.review.git_utils._find_slice_branch",
                return_value="211-slice.foo",
            ),
            patch(_GIT_UTILS_SUBPROCESS, return_value=mb_result),
            patch("squadron.review.git_utils._resolve_rev", return_value="deadbeef"),
            patch(
                "squadron.review.git_utils._resolve_fork_point",
                return_value="f0rkp01nt",
            ),
            patch("squadron.review.git_utils._find_merge_commit", return_value=None),
        ):
            result = resolve_slice_diff_range(211, ".")
        assert result == "f0rkp01nt..deadbeef"

    def test_resolve_raises_when_fork_point_unavailable(self) -> None:
        """Reflog expired or fresh clone → fail loudly, never guess a range.

        The removed commit-message grep (issue #14) is exactly the guess this
        must not make.
        """
        mb_result = MagicMock()
        mb_result.returncode = 0
        mb_result.stdout = "deadbeef\n"

        with (
            patch(
                "squadron.review.git_utils._find_slice_branch",
                return_value="211-slice.foo",
            ),
            patch(_GIT_UTILS_SUBPROCESS, return_value=mb_result),
            patch("squadron.review.git_utils._resolve_rev", return_value="deadbeef"),
            patch("squadron.review.git_utils._resolve_fork_point", return_value=None),
            patch("squadron.review.git_utils._find_merge_commit", return_value=None),
        ):
            with pytest.raises(DiffRangeUnresolvedError, match="211"):
                resolve_slice_diff_range(211, ".")

    def test_resolve_merged(self) -> None:
        with (
            patch("squadron.review.git_utils._find_slice_branch", return_value=None),
            patch(
                "squadron.review.git_utils._find_merge_commit",
                return_value="abc1234",
            ),
        ):
            result = resolve_slice_diff_range(122, ".")
        assert result == "abc1234^1..abc1234^2"

    def test_resolve_raises_when_branch_and_merge_commit_both_missing(self) -> None:
        """No branch, no merge commit → DiffRangeUnresolvedError, not a guess.

        A commit-message-grep fallback previously existed here but matched
        unrelated commits mentioning the slice number in prose, silently
        pulling a prior slice's merged code into the reviewed diff
        (issue #14). Failing loudly is the fix.
        """
        with (
            patch("squadron.review.git_utils._find_slice_branch", return_value=None),
            patch("squadron.review.git_utils._find_merge_commit", return_value=None),
        ):
            with pytest.raises(DiffRangeUnresolvedError, match="999"):
                resolve_slice_diff_range(999, ".")

    def test_resolve_merge_base_fails(self) -> None:
        """Branch found but merge-base fails → falls back to merge commit or main."""
        mb_result = MagicMock()
        mb_result.returncode = 1
        mb_result.stdout = ""

        with (
            patch(
                "squadron.review.git_utils._find_slice_branch",
                return_value="122-slice.foo",
            ),
            patch(
                "squadron.review.git_utils.subprocess.run",
                return_value=mb_result,
            ),
            patch(
                "squadron.review.git_utils._find_merge_commit",
                return_value="def5678",
            ),
        ):
            result = resolve_slice_diff_range(122, ".")
        assert result == "def5678^1..def5678^2"


class TestDiffBase:
    """Tests for the diff base used by merge-base (issue #32)."""

    def test_merge_base_uses_integration_branch_not_main(self) -> None:
        """The merge-base is computed against the configured base, not main.

        This is the #32 defect: a hardcoded "main" returns the whole
        accumulated band on a repo using an integration branch, so the
        reviewer fans out over already-merged files and lands on PASS.
        """
        mb_result = MagicMock()
        mb_result.returncode = 0
        mb_result.stdout = "deadbeef\n"

        with (
            patch(
                "squadron.review.git_utils._find_slice_branch",
                return_value="145-slice.foo",
            ),
            patch(_GIT_UTILS_SUBPROCESS, return_value=mb_result) as run_mock,
            patch("squadron.review.git_utils._resolve_rev", return_value="cafebabe"),
        ):
            result = resolve_slice_diff_range(145, ".", base="dev/erik")

        assert result == "deadbeef...145-slice.foo"
        argv = run_mock.call_args_list[0][0][0]
        assert argv[:2] == ["git", "merge-base"]
        assert argv[2] == "dev/erik", f"merge-base ran against {argv[2]!r}, not the base"

    def test_explicit_base_skips_config_read(self) -> None:
        """Passing base= must not consult CF config at all."""
        mb_result = MagicMock()
        mb_result.returncode = 0
        mb_result.stdout = "deadbeef\n"

        with (
            patch(
                "squadron.review.git_utils.resolve_diff_base",
                side_effect=AssertionError("config must not be read when base is given"),
            ),
            patch(
                "squadron.review.git_utils._find_slice_branch",
                return_value="145-slice.foo",
            ),
            patch(_GIT_UTILS_SUBPROCESS, return_value=mb_result),
            patch("squadron.review.git_utils._resolve_rev", return_value="cafebabe"),
        ):
            result = resolve_slice_diff_range(145, ".", base="dev/erik")

        assert result == "deadbeef...145-slice.foo"

    def test_unresolved_error_names_both_refs_searched(self) -> None:
        """The error must name what was actually searched, not just 'main'."""
        with (
            patch("squadron.review.git_utils._find_slice_branch", return_value=None),
            patch("squadron.review.git_utils._find_merge_commit", return_value=None),
        ):
            with pytest.raises(DiffRangeUnresolvedError) as exc_info:
                resolve_slice_diff_range(145, ".", base="dev/erik")

        message = str(exc_info.value)
        assert "dev/erik" in message
        assert DEFAULT_DIFF_BASE in message


class TestResolveDiffBase:
    """Tests for resolve_diff_base() — CF config read with safe degradation."""

    def test_returns_configured_integration_branch(self) -> None:
        client = MagicMock()
        client.get_config.return_value = "dev/erik"

        assert resolve_diff_base(".", cf_client=client) == "dev/erik"
        client.get_config.assert_called_once_with(INTEGRATION_BRANCH_KEY)

    def test_empty_value_yields_default(self) -> None:
        """An unset key is the common case, not an error."""
        client = MagicMock()
        client.get_config.return_value = ""

        assert resolve_diff_base(".", cf_client=client) == DEFAULT_DIFF_BASE

    def test_whitespace_only_value_yields_default(self) -> None:
        client = MagicMock()
        client.get_config.return_value = "   \n"

        assert resolve_diff_base(".", cf_client=client) == DEFAULT_DIFF_BASE

    @pytest.mark.parametrize(
        "exc",
        [
            ContextForgeNotAvailable("cf not on PATH"),
            ContextForgeError("unknown key"),
        ],
    )
    def test_cf_failure_degrades_to_default(self, exc: Exception) -> None:
        """`sq review --diff` must work on a machine with no cf installed."""
        client = MagicMock()
        client.get_config.side_effect = exc

        assert resolve_diff_base(".", cf_client=client) == DEFAULT_DIFF_BASE

    def test_client_without_get_config_degrades_to_default(self) -> None:
        """An older/duck-typed client lacking get_config must not crash."""
        client = object()

        assert resolve_diff_base(".", cf_client=client) == DEFAULT_DIFF_BASE


class TestFindMergeCommitFallback:
    """Tests for _find_merge_commit's base-then-main search (issue #32)."""

    def test_searches_base_first_and_stops_on_hit(self) -> None:
        with patch(
            "squadron.review.git_utils._search_merge_commit",
            return_value="abc1234",
        ) as search:
            result = _find_merge_commit(145, ".", base="dev/erik")

        assert result == "abc1234"
        search.assert_called_once_with(145, ".", "dev/erik")

    def test_falls_back_to_main_when_base_has_no_merge(self) -> None:
        """Covers an integration branch that forked before the slice merged."""
        with patch(
            "squadron.review.git_utils._search_merge_commit",
            side_effect=[None, "abc1234"],
        ) as search:
            result = _find_merge_commit(145, ".", base="dev/erik")

        assert result == "abc1234"
        assert [c[0][2] for c in search.call_args_list] == ["dev/erik", DEFAULT_DIFF_BASE]

    def test_fallback_logs_warning(self) -> None:
        """The fallback can return a batch-promotion diff — it must be visible."""
        with (
            patch(
                "squadron.review.git_utils._search_merge_commit",
                side_effect=[None, "abc1234"],
            ),
            patch("squadron.review.git_utils._logger") as logger,
        ):
            _find_merge_commit(145, ".", base="dev/erik")

        assert logger.warning.called

    def test_no_duplicate_search_when_base_is_main(self) -> None:
        """base == main must not search the same ref twice."""
        with patch(
            "squadron.review.git_utils._search_merge_commit",
            return_value=None,
        ) as search:
            result = _find_merge_commit(145, ".", base=DEFAULT_DIFF_BASE)

        assert result is None
        search.assert_called_once_with(145, ".", DEFAULT_DIFF_BASE)


class TestRunGitTimeout:
    """``run_git`` is bounded and reports a timeout rather than swallowing it.

    Without a timeout, a command touching an unreachable remote-tracking ref
    blocks the review indefinitely with no output.
    """

    def test_timeout_returns_none_and_warns(self, caplog: pytest.LogCaptureFixture) -> None:
        with patch(
            _GIT_UTILS_SUBPROCESS,
            side_effect=subprocess.TimeoutExpired(cmd=["git", "fetch"], timeout=1),
        ):
            with caplog.at_level("WARNING", logger="squadron.review.git_utils"):
                assert run_git(["fetch", "origin"], cwd=".") is None

        warnings = [r for r in caplog.records if r.levelname == "WARNING"]
        assert len(warnings) == 1

    def test_timeout_is_passed_to_subprocess(self) -> None:
        """The bound comes from the module constant, not an inline literal."""
        with patch(_GIT_UTILS_SUBPROCESS) as mock_run:
            mock_run.return_value = MagicMock(returncode=0, stdout="")
            run_git(["status"], cwd=".")

        assert mock_run.call_args.kwargs["timeout"] == GIT_COMMAND_TIMEOUT_SECONDS

    def test_oserror_path_unchanged(self, caplog: pytest.LogCaptureFixture) -> None:
        """An OSError still returns None, and stays distinct from the timeout path."""
        with patch(_GIT_UTILS_SUBPROCESS, side_effect=OSError("no git binary")):
            with caplog.at_level("WARNING", logger="squadron.review.git_utils"):
                assert run_git(["status"], cwd=".") is None

        assert [r for r in caplog.records if r.levelname == "WARNING"] == []


class TestIsAncestor:
    """``is_ancestor`` answers yes/no from exits 0/1 and raises when git cannot answer."""

    @staticmethod
    def _repo_with_two_commits(repo: Path) -> tuple[str, str]:
        first = run_test_git(repo, "rev-parse", "HEAD").strip()
        (repo / "second.txt").write_text("second\n")
        run_test_git(repo, "add", "second.txt")
        run_test_git(repo, "commit", "-q", "-m", "second")
        return first, run_test_git(repo, "rev-parse", "HEAD").strip()

    def test_older_commit_is_an_ancestor(self, temp_git_repo: Path) -> None:
        first, second = self._repo_with_two_commits(temp_git_repo)
        assert is_ancestor(first, second, cwd=str(temp_git_repo)) is True

    def test_newer_commit_is_not_an_ancestor(self, temp_git_repo: Path) -> None:
        first, second = self._repo_with_two_commits(temp_git_repo)
        assert is_ancestor(second, first, cwd=str(temp_git_repo)) is False

    def test_missing_object_raises_with_stderr(self, temp_git_repo: Path) -> None:
        missing = "0" * 40
        with pytest.raises(AncestryUnknownError) as raised:
            is_ancestor(missing, "HEAD", cwd=str(temp_git_repo))

        assert raised.value.result is not None
        assert raised.value.result.returncode not in (0, 1)
        assert raised.value.result.stderr.strip() in str(raised.value)
        assert (raised.value.ancestor, raised.value.descendant) == (missing, "HEAD")

    def test_git_that_cannot_answer_raises_without_a_result(self) -> None:
        with (
            patch("squadron.review.git_utils.run_git", return_value=None),
            pytest.raises(AncestryUnknownError, match="timed out or could not run") as raised,
        ):
            is_ancestor("a", "b", cwd=".")

        assert raised.value.result is None


class TestNormalizeDiffSpec:
    """``--diff`` specs become explicit ranges; bare refs gain merge-base semantics."""

    @pytest.mark.parametrize(
        ("spec", "expected"),
        [
            # Explicit ranges pass through — this is what protects a deliberate
            # two-dot comparison from the bare-ref rewrite.
            ("a..b", "a..b"),
            ("a...b", "a...b"),
            ("origin/main..HEAD", "origin/main..HEAD"),
            # A three-dot spec contains a two-dot substring; checking two-dot
            # first would misclassify it. This case pins the check order.
            ("origin/main...HEAD", "origin/main...HEAD"),
        ],
    )
    def test_explicit_ranges_pass_through(self, spec: str, expected: str) -> None:
        with patch(_GIT_UTILS_SUBPROCESS) as mock_run:
            assert normalize_diff_spec(spec, cwd=".") == expected
        # A pass-through consults git at all only if the rewrite branch ran.
        mock_run.assert_not_called()

    def test_bare_ref_rewrites_to_merge_base_range(self) -> None:
        with patch(_GIT_UTILS_SUBPROCESS) as mock_run:
            mock_run.return_value = MagicMock(returncode=0, stdout="abc123\n")
            assert normalize_diff_spec("origin/main", cwd=".") == "origin/main...HEAD"

    def test_not_a_git_repository_is_distinguishable(self) -> None:
        """git could not run at all — the spec is not at fault."""
        with patch(_GIT_UTILS_SUBPROCESS, side_effect=OSError("no git")):
            with pytest.raises(NotAGitRepositoryError) as exc_info:
                normalize_diff_spec("origin/main", cwd=".")
        assert exc_info.value.ref == "origin/main"
        assert not isinstance(exc_info.value, RefNotFoundError)

    def test_ref_not_found_is_distinguishable(self) -> None:
        """git ran and refused — the ref itself is the problem."""
        with patch(_GIT_UTILS_SUBPROCESS) as mock_run:
            mock_run.return_value = MagicMock(returncode=128, stdout="")
            with pytest.raises(RefNotFoundError) as exc_info:
                normalize_diff_spec("no-such-ref", cwd=".")
        assert exc_info.value.ref == "no-such-ref"
        assert not isinstance(exc_info.value, NotAGitRepositoryError)


class TestCommitDiffSpec:
    """``--commit`` reviews exactly what one commit introduced, from a short SHA."""

    @staticmethod
    def _git(repo: Path, *args: str) -> str:
        return subprocess.run(
            ["git", "-c", "user.email=t@t", "-c", "user.name=t", *args],
            cwd=repo,
            check=True,
            capture_output=True,
            text=True,
        ).stdout.strip()

    @pytest.fixture
    def repo(self, tmp_path: Path) -> Path:
        repo = tmp_path / "repo"
        repo.mkdir()
        self._git(repo, "init", "--initial-branch=main")
        for name in ("first.py", "second.py", "third.py"):
            (repo / name).write_text("x = 1\n")
            self._git(repo, "add", "-A")
            self._git(repo, "commit", "-m", f"add {name}")
        return repo

    def test_short_sha_scopes_to_that_commit_only(self, repo: Path) -> None:
        middle = self._git(repo, "rev-parse", "HEAD~1")
        spec = commit_diff_spec(middle[:7], str(repo))
        assert spec == f"{self._git(repo, 'rev-parse', 'HEAD~2')}..{middle}"
        # Neither the earlier nor the later commit leaks into the review.
        assert assert_reviewable_scope(spec, str(repo), None) == ["second.py"]

    def test_unknown_commit_is_ref_not_found(self, repo: Path) -> None:
        with pytest.raises(RefNotFoundError) as exc_info:
            commit_diff_spec("deadbee", str(repo))
        assert exc_info.value.ref == "deadbee"

    def test_root_commit_is_refused(self, repo: Path) -> None:
        root = self._git(repo, "rev-list", "--max-parents=0", "HEAD")
        with pytest.raises(RootCommitError) as exc_info:
            commit_diff_spec(root[:7], str(repo))
        assert exc_info.value.ref == root[:7]

    def test_not_a_git_repository(self, tmp_path: Path) -> None:
        with patch(_GIT_UTILS_SUBPROCESS, side_effect=OSError("no git")):
            with pytest.raises(NotAGitRepositoryError):
                commit_diff_spec("1234abc", str(tmp_path))


class TestAssertReviewableScope:
    """A review of nothing must be refused, and must say which kind of nothing."""

    @pytest.fixture
    def repo(self, tmp_path: Path) -> Path:
        repo = tmp_path / "repo"
        repo.mkdir()
        subprocess.run(
            ["git", "init", "--initial-branch=main"], cwd=repo, check=True, capture_output=True
        )
        (repo / "app.py").write_text("x = 1\n")
        self._commit(repo, "init")
        return repo

    @staticmethod
    def _commit(repo: Path, message: str) -> None:
        subprocess.run(["git", "add", "-A"], cwd=repo, check=True, capture_output=True)
        subprocess.run(
            ["git", "-c", "user.email=t@t", "-c", "user.name=t", "commit", "-m", message],
            cwd=repo,
            check=True,
            capture_output=True,
        )

    def _branch_with(self, repo: Path, filename: str, content: str) -> None:
        subprocess.run(["git", "checkout", "-qb", "feature"], cwd=repo, check=True, capture_output=True)
        (repo / filename).write_text(content)
        self._commit(repo, "feature work")

    def test_healthy_scope_passes_through(self, repo: Path) -> None:
        self._branch_with(repo, "app.py", "x = 2\n")
        assert assert_reviewable_scope("main...HEAD", str(repo), ["*.md"]) == ["app.py"]

    def test_all_excluded_carries_patterns_and_count(
        self, repo: Path, caplog: pytest.LogCaptureFixture
    ) -> None:
        """The range had changes, but every one matched an exclusion."""
        self._branch_with(repo, "notes.md", "# notes\n")

        with caplog.at_level("WARNING", logger="squadron.review.git_utils"):
            with pytest.raises(EmptyScopeError) as exc_info:
                assert_reviewable_scope("main...HEAD", str(repo), ["*.md"])

        error = exc_info.value
        assert error.case == EmptyScopeCase.ALL_EXCLUDED
        assert error.exclude_patterns == ["*.md"]
        assert error.excluded_count == 1
        assert [r for r in caplog.records if r.levelname == "WARNING"]

    def test_no_changes_at_all_is_a_distinct_case(
        self, repo: Path, caplog: pytest.LogCaptureFixture
    ) -> None:
        """The range itself is the problem — wrong base, or already merged."""
        with caplog.at_level("WARNING", logger="squadron.review.git_utils"):
            with pytest.raises(EmptyScopeError) as exc_info:
                assert_reviewable_scope("main...HEAD", str(repo), ["*.md"])

        error = exc_info.value
        assert error.case == EmptyScopeCase.NO_CHANGES
        # Distinguishable by structured field, not by message text.
        assert error.case != EmptyScopeCase.ALL_EXCLUDED
        assert [r for r in caplog.records if r.levelname == "WARNING"]

    def test_rejected_pathspec_is_its_own_case(
        self, repo: Path, caplog: pytest.LogCaptureFixture
    ) -> None:
        """git refusing the patterns is not the same as the patterns excluding everything.

        The remedy differs — fix the patterns vs. pick a different range — so
        overloading ALL_EXCLUDED would defeat the point of the enum.
        """
        self._branch_with(repo, "app.py", "x = 2\n")

        real = changed_paths

        def fail_only_filtered(diff, cwd, patterns):
            return None if patterns else real(diff, cwd, patterns)

        with patch("squadron.review.git_utils.changed_paths", side_effect=fail_only_filtered):
            with caplog.at_level("WARNING", logger="squadron.review.git_utils"):
                with pytest.raises(EmptyScopeError) as exc_info:
                    assert_reviewable_scope("main...HEAD", str(repo), ["[bad"])

        assert exc_info.value.case == EmptyScopeCase.INVALID_EXCLUDE_PATTERN
        assert exc_info.value.case != EmptyScopeCase.ALL_EXCLUDED
        assert [r for r in caplog.records if r.levelname == "WARNING"]

    def test_unusable_range_is_distinct_from_an_empty_one(
        self, repo: Path, caplog: pytest.LogCaptureFixture
    ) -> None:
        """git could not compute the range at all — nothing is known about emptiness.

        This must not report NO_CHANGES: a consumer acting on that case
        ("already merged, skip the review") would then silently skip on a
        broken git invocation.
        """
        with caplog.at_level("WARNING", logger="squadron.review.git_utils"):
            with pytest.raises(EmptyScopeError) as exc_info:
                assert_reviewable_scope("no-such-ref...HEAD", str(repo), None)

        assert exc_info.value.case == EmptyScopeCase.UNCOMPUTABLE
        assert exc_info.value.case != EmptyScopeCase.NO_CHANGES
        assert [r for r in caplog.records if r.levelname == "WARNING"]

    def test_no_patterns_does_not_run_the_same_diff_twice(self, repo: Path) -> None:
        """With no exclusions the filtered command is identical — reuse, don't respawn."""
        self._branch_with(repo, "app.py", "x = 2\n")

        with patch("squadron.review.git_utils.changed_paths", return_value=["app.py"]) as mock_changed:
            assert assert_reviewable_scope("main...HEAD", str(repo), None) == ["app.py"]

        assert mock_changed.call_count == 1

    def test_every_case_is_reachable_and_distinct(self, repo: Path) -> None:
        """No two diagnoses may share a member — the whole point of the taxonomy."""
        self._branch_with(repo, "notes.md", "# notes\n")
        seen: list[EmptyScopeCase] = []

        with pytest.raises(EmptyScopeError) as excluded:
            assert_reviewable_scope("main...HEAD", str(repo), ["*.md"])
        seen.append(excluded.value.case)

        with pytest.raises(EmptyScopeError) as uncomputable:
            assert_reviewable_scope("no-such-ref...HEAD", str(repo), None)
        seen.append(uncomputable.value.case)

        assert len(set(seen)) == len(seen)


class TestExtractDiffPathsIsBounded:
    """``extract_diff_paths`` runs through ``run_git``, so it inherits the timeout.

    It previously called ``subprocess.run`` directly, leaving the unreachable-remote
    hang reachable through the one path that always runs — the language-detection
    extraction on both the CLI and pipeline review routes.
    """

    def test_timeout_yields_empty_list_not_a_hang(self, caplog: pytest.LogCaptureFixture) -> None:
        from squadron.review.rules import extract_diff_paths

        with patch(
            _GIT_UTILS_SUBPROCESS,
            side_effect=subprocess.TimeoutExpired(cmd=["git", "diff"], timeout=1),
        ):
            with caplog.at_level("WARNING", logger="squadron.review.git_utils"):
                assert extract_diff_paths("main...HEAD", ".", None) == []

        assert [r for r in caplog.records if r.levelname == "WARNING"]

    def test_passes_the_timeout_through(self) -> None:
        from squadron.review.rules import extract_diff_paths

        with patch(_GIT_UTILS_SUBPROCESS) as mock_run:
            mock_run.return_value = MagicMock(returncode=0, stdout="app.py\n")
            assert extract_diff_paths("main...HEAD", ".", None) == ["app.py"]

        assert mock_run.call_args.kwargs["timeout"] == GIT_COMMAND_TIMEOUT_SECONDS


class TestSliceMergeGrepPattern:
    """The shared ERE both the review resolver and slice-ranges use."""

    @pytest.mark.parametrize(
        ("message", "expected"),
        [
            ("Merge slice 303: x", True),
            ("Merge branch '303-slice.foo' into main", True),
            ("303-slice.foo", True),
            ("Merge slice 3033: x", False),
            ("Merge slice 1303: x", False),
            ("Merge branch '3033-slice.foo'", False),
        ],
    )
    def test_matches_only_the_exact_slice_number(self, message: str, expected: bool) -> None:
        result = subprocess.run(
            ["grep", "-E", slice_merge_grep_pattern(303)],
            input=message,
            capture_output=True,
            text=True,
            check=False,
        )
        assert (result.returncode == 0) is expected


class TestParseSliceBranch:
    def test_plain_branch_line(self) -> None:
        assert parse_slice_branch("  303-slice.foo\n") == "303-slice.foo"

    def test_strips_current_branch_marker(self) -> None:
        assert parse_slice_branch("* 303-slice.foo\n") == "303-slice.foo"

    def test_strips_other_worktree_marker(self) -> None:
        # git marks a branch checked out in another worktree with "+ ".
        assert parse_slice_branch("+ 303-slice.foo\n") == "303-slice.foo"

    def test_first_branch_wins(self) -> None:
        assert parse_slice_branch("  303-slice.a\n  303-slice.b\n") == "303-slice.a"

    @pytest.mark.parametrize("stdout", ["", "\n", "   \n"])
    def test_empty_output_is_none(self, stdout: str) -> None:
        assert parse_slice_branch(stdout) is None


class TestParseForkPoint:
    def test_returns_created_from_sha(self) -> None:
        reflog = "bbb222 commit: more work\naaa111 branch: Created from main\n"
        assert parse_fork_point(reflog) == "aaa111"

    def test_ignores_reset_and_checkout_entries(self) -> None:
        reflog = (
            "ccc333 branch: Reset to HEAD~1\n"
            "ddd444 checkout: moving from main to 303-slice.x\n"
            "aaa111 branch: Created from main\n"
        )
        assert parse_fork_point(reflog) == "aaa111"

    def test_no_creating_entry_is_none(self) -> None:
        assert parse_fork_point("ccc333 branch: Reset to HEAD~1\n") is None

    def test_empty_output_is_none(self) -> None:
        assert parse_fork_point("") is None


class TestCheckoutRoot:
    def test_a_checkout_a_subdirectory_and_a_symlink_to_it_have_one_root(
        self, temp_git_repo: Path, tmp_path: Path
    ) -> None:
        subdirectory = temp_git_repo / "sub"
        subdirectory.mkdir()
        link = tmp_path / "link"
        link.symlink_to(subdirectory)

        roots = {checkout_root(path) for path in (temp_git_repo, subdirectory, link)}

        assert roots == {temp_git_repo.resolve()}

    def test_a_worktree_has_its_own_root(self, temp_git_repo: Path) -> None:
        worktree = temp_git_repo / "trees" / "other"
        run_test_git(temp_git_repo, "worktree", "add", "-q", "-b", "other", str(worktree))

        assert checkout_root(worktree) == worktree.resolve()

    def test_outside_a_repository_it_is_the_directory_itself(self, tmp_path: Path) -> None:
        directory = tmp_path / "plain"
        directory.mkdir()
        link = tmp_path / "link"
        link.symlink_to(directory)

        assert checkout_root(link) == directory.resolve()
        assert find_git_root(str(directory)) is None

    def test_outside_a_repository_nothing_is_warned_about(
        self, tmp_path: Path, caplog: pytest.LogCaptureFixture
    ) -> None:
        checkout_root(tmp_path)

        assert not caplog.records

    def test_a_refusal_inside_a_repository_is_warned_about(
        self, temp_git_repo: Path, monkeypatch: pytest.MonkeyPatch, caplog: pytest.LogCaptureFixture
    ) -> None:
        # Git's own switch for its tests: every repository counts as another user's.
        monkeypatch.setenv("GIT_TEST_ASSUME_DIFFERENT_OWNER", "1")
        subdirectory = temp_git_repo / "sub"
        subdirectory.mkdir()

        assert checkout_root(subdirectory) == subdirectory.resolve()

        assert "dubious ownership" in caplog.text
        assert str(subdirectory) in caplog.text

    def test_without_git_there_is_no_answer(
        self, temp_git_repo: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        monkeypatch.setenv("PATH", "")

        assert checkout_root(temp_git_repo) is None
        assert find_git_root(str(temp_git_repo)) is None
