"""``branch: update`` in real repositories: what it commits, puts right and refuses (204 D5, D6)."""

from __future__ import annotations

import asyncio
import logging
import subprocess
from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest

from squadron.pipeline.actions import ActionType
from squadron.pipeline.actions.branch import BranchAction
from squadron.pipeline.branch_commits import commit_round_work, read_round_work
from squadron.pipeline.branch_ops import (
    BRANCH_OUTPUT,
    FAILURE_OUTPUT,
    MERGED_OUTPUT,
    TARGET_OUTPUT,
    BranchFailure,
    MergeOutcome,
)
from squadron.pipeline.git_ops import GitEnvironmentError, GitStateUnknownError
from squadron.pipeline.models import DISPATCH_MODEL_KEY, ActionContext, ActionResult
from squadron.review.models import Verdict
from tests.conftest import run_test_git
from tests.pipeline.merge_support import (
    BRANCH,
    REVIEW_PATH,
    SLICE,
    TASK_PATH,
    cf_client,
    commit,
    commit_on_main,
    current_branch,
    slice_repo,
    subjects,
    tree,
    write,
    write_checks,
    write_review,
)

CODE_SUBJECT = f"fix: update slice {SLICE} before its merge"
CATCH_UP = f"merge: main into slice {SLICE}"


@pytest.fixture
def repo(temp_git_repo: Path) -> Path:
    return slice_repo(temp_git_repo)


def _update(repo: Path, *earlier: ActionResult) -> ActionResult:
    context = ActionContext(
        pipeline_name="p",
        run_id="r",
        params={"op": "update", "slice": str(SLICE)},
        step_name="branch",
        step_index=0,
        prior_outputs={str(index): result for index, result in enumerate(earlier)},
        resolver=MagicMock(),
        cf_client=cf_client(),
        cwd=str(repo),
    )
    return asyncio.run(BranchAction().execute(context))


def _head(repo: Path, ref: str = "HEAD") -> str:
    return run_test_git(repo, "rev-parse", ref).strip()


def _clean(repo: Path) -> bool:
    return run_test_git(repo, "status", "--porcelain", "-uall") == ""


def _hook(repo: Path, name: str, script: str) -> None:
    path = repo / ".git" / "hooks" / name
    path.parent.mkdir(exist_ok=True)
    path.write_text(f"#!/bin/sh\n{script}\n")
    path.chmod(0o755)


def _merge(repo: Path, *args: str) -> None:
    """A merge that may stop, as a kill leaves it."""
    subprocess.run(["git", "merge", *args], cwd=repo, capture_output=True, check=False)


def _prove(repo: Path) -> None:
    """Review and check the branch, and commit the review as a round does."""
    write_review(repo, reviewed_tree=tree(repo))
    write_checks(repo)
    commit(repo, {}, "the review")


class TestCommits:
    def test_a_clean_tree_makes_no_commit(self, repo: Path) -> None:
        before = _head(repo)

        result = _update(repo)

        assert result.success, result.error
        assert result.outputs == {BRANCH_OUTPUT: BRANCH, TARGET_OUTPUT: "main"}
        assert _head(repo) == before

    def test_code_and_the_review_are_committed_with_trailers(self, repo: Path) -> None:
        write(repo, {"slice.py": "one = 11\n", ":(exclude)x.py": "x = 1\n", "shared.py": None})
        write_review(repo, reviewed_tree=tree(repo))
        dispatch = ActionResult(
            success=True,
            action_type=ActionType.DISPATCH,
            outputs={},
            metadata={DISPATCH_MODEL_KEY: "some-model"},
        )

        result = _update(repo, dispatch)

        assert result.success, result.error
        assert _clean(repo)
        message = run_test_git(repo, "log", "-1", "--format=%B").strip()
        assert message == f"{CODE_SUBJECT}\n\nCo-Authored-By: some-model"
        assert REVIEW_PATH in run_test_git(repo, "ls-files")

    def test_a_review_alone_is_named_with_its_verdict(self, repo: Path) -> None:
        write_review(repo, reviewed_tree=tree(repo))
        write_review(repo, Verdict.CONCERNS, reviewed_tree=tree(repo))  # archives the first

        result = _update(repo)

        assert result.success, result.error
        assert _clean(repo)
        assert subjects(repo, BRANCH)[0] == f"review: re-review slice {SLICE} code (CONCERNS)"

    def test_staged_deletions_and_renames_are_committed(self, repo: Path) -> None:
        run_test_git(repo, "rm", "-q", "shared.py")
        run_test_git(repo, "mv", "slice.py", "renamed.py")

        result = _update(repo)

        assert result.success, result.error
        assert _clean(repo)

    def test_a_project_in_a_subdirectory(self, repo: Path) -> None:
        write(repo, {"sub/new.py": "x = 1\n", "outside.py": "x = 1\n", f"sub/{REVIEW_PATH}": "r\n"})
        cwd = str(repo / "sub")

        work = read_round_work(SLICE, cwd, cf_client())
        commit_round_work(work, SLICE, BRANCH, cwd)

        assert work.code == ("outside.py", "sub/new.py")
        assert work.reviews == (f"sub/{REVIEW_PATH}",)
        assert _clean(repo)

    def test_a_stray_planning_document_stops_the_run(self, repo: Path) -> None:
        stray = "project-documents/user/notes.md"
        write(repo, {stray: "note\n", "slice.py": "one = 11\n"})
        before = _head(repo)

        with pytest.raises(GitEnvironmentError, match=stray):
            _update(repo)

        assert _head(repo) == before
        assert run_test_git(repo, "diff", "--cached", "--name-only") == ""

    def test_a_commit_a_hook_refuses(self, repo: Path, caplog: pytest.LogCaptureFixture) -> None:
        _hook(repo, "pre-commit", "echo 'bad frontmatter' >&2; exit 1")
        write_review(repo, reviewed_tree=tree(repo))
        target = _head(repo, "main")

        with (
            caplog.at_level(logging.ERROR),
            pytest.raises(GitEnvironmentError, match="bad frontmatter") as raised,
        ):
            _update(repo)

        assert not isinstance(raised.value, GitStateUnknownError)
        [record] = [r for r in caplog.records if r.name == "squadron.pipeline.branch_commits"]
        assert record.levelno == logging.ERROR
        assert "bad frontmatter" in record.getMessage()
        assert _head(repo, "main") == target

    def test_git_status_fails(self, repo: Path) -> None:
        with (
            patch("squadron.pipeline.branch_commits.changed_paths", return_value="bad index\n"),
            pytest.raises(GitEnvironmentError, match="bad index"),
        ):
            _update(repo)


class TestTasksAndTarget:
    def test_unchecked_tasks_wait_for_a_person_before_the_catch_up(self, repo: Path) -> None:
        commit(repo, {TASK_PATH: "- [ ] Task 1\n"})
        commit_on_main(repo, {"other.py": "x = 1\n"})

        result = _update(repo)

        assert not result.success
        assert result.awaits_human
        assert result.outputs[FAILURE_OUTPUT] == BranchFailure.UNFINISHED_TASKS
        assert CATCH_UP not in subjects(repo, BRANCH)

    def test_a_target_that_moved_is_merged_in(self, repo: Path) -> None:
        commit_on_main(repo, {"other.py": "x = 1\n"})

        result = _update(repo)

        assert result.success, result.error
        assert subjects(repo, BRANCH)[0] == CATCH_UP
        assert (repo / "other.py").exists()

    def test_a_conflict_is_aborted_on_the_slice_branch(self, repo: Path) -> None:
        commit(repo, {"shared.py": "shared = 2\n"})
        commit_on_main(repo, {"shared.py": "shared = 3\n"})
        before = _head(repo)

        result = _update(repo)

        assert not result.success
        assert result.outputs[FAILURE_OUTPUT] == BranchFailure.CONFLICT
        assert "shared.py" in (result.error or "")
        assert (current_branch(repo), _head(repo), _clean(repo)) == (BRANCH, before, True)

    def test_a_foreign_branch_is_refused(self, repo: Path) -> None:
        run_test_git(repo, "checkout", "-q", "-b", "elsewhere")

        with pytest.raises(GitEnvironmentError, match="on elsewhere, expected"):
            _update(repo)


class TestInterruptedRuns:
    def _assert_aborted(self, repo: Path, caplog: pytest.LogCaptureFixture) -> None:
        [record] = [r for r in caplog.records if r.name == "squadron.pipeline.branch_update"]
        assert record.levelno == logging.WARNING
        assert "aborted an interrupted merge" in record.getMessage()
        assert not (repo / ".git" / "MERGE_HEAD").exists()
        assert current_branch(repo) == BRANCH

    def test_killed_during_the_merge_on_the_target(
        self, repo: Path, caplog: pytest.LogCaptureFixture
    ) -> None:
        run_test_git(repo, "checkout", "-q", "main")
        target = _head(repo)
        _merge(repo, "--no-ff", "--no-commit", BRANCH)

        result = _update(repo)

        assert result.success, result.error
        self._assert_aborted(repo, caplog)
        assert _head(repo, "main") == target

    def test_killed_during_the_catch_up(self, repo: Path, caplog: pytest.LogCaptureFixture) -> None:
        commit_on_main(repo, {"other.py": "x = 1\n"})
        _merge(repo, "--no-ff", "--no-commit", "main")

        result = _update(repo)

        assert result.success, result.error
        self._assert_aborted(repo, caplog)
        assert subjects(repo, BRANCH).count(CATCH_UP) == 1

    def test_a_conflict_nobody_touched_is_aborted(
        self, repo: Path, caplog: pytest.LogCaptureFixture
    ) -> None:
        commit(repo, {"shared.py": "shared = 2\n"})
        commit_on_main(repo, {"shared.py": "shared = 3\n"})
        _merge(repo, "main")

        result = _update(repo)  # the catch-up then meets the same conflict

        assert result.outputs[FAILURE_OUTPUT] == BranchFailure.CONFLICT
        self._assert_aborted(repo, caplog)

    @pytest.mark.parametrize("staged", [False, True])
    def test_a_resolution_in_progress_is_refused_and_kept(self, repo: Path, staged: bool) -> None:
        commit(repo, {"shared.py": "shared = 2\n"})
        commit_on_main(repo, {"shared.py": "shared = 3\n"})
        _merge(repo, "main")
        write(repo, {"shared.py": "shared = 23\n"})
        if staged:
            run_test_git(repo, "add", "shared.py")

        with pytest.raises(GitEnvironmentError, match="git commit.*git merge --abort"):
            _update(repo)

        assert (repo / "shared.py").read_text() == "shared = 23\n"
        assert (repo / ".git" / "MERGE_HEAD").exists()

    def test_a_merge_git_cannot_repeat_is_refused_and_kept(
        self, repo: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        commit_on_main(repo, {"other.py": "x = 1\n"})
        _merge(repo, "--no-ff", "--no-commit", "main")
        monkeypatch.setattr("squadron.pipeline.branch_update.automatic_merge_tree", lambda *_args: None)

        with pytest.raises(GitEnvironmentError, match="git merge --abort"):
            _update(repo)

        assert (repo / ".git" / "MERGE_HEAD").exists()

    def test_another_merge_is_refused_and_kept(self, repo: Path) -> None:
        run_test_git(repo, "checkout", "-q", "-b", "elsewhere", "main")
        commit(repo, {"else.py": "x = 1\n"})
        run_test_git(repo, "checkout", "-q", BRANCH)
        _merge(repo, "--no-ff", "--no-commit", "elsewhere")

        with pytest.raises(GitEnvironmentError, match="another merge is in progress"):
            _update(repo)

        assert (repo / ".git" / "MERGE_HEAD").exists()

    def test_a_failed_abort_ends_the_run(self, repo: Path, caplog: pytest.LogCaptureFixture) -> None:
        commit(repo, {"shared.py": "shared = 2\n"})
        commit_on_main(repo, {"shared.py": "shared = 3\n"})
        _merge(repo, "main")
        (repo / ".git" / "index.lock").touch()

        with pytest.raises(GitStateUnknownError, match="cannot abort the interrupted merge"):
            _update(repo)

        [record] = [r for r in caplog.records if r.name == "squadron.pipeline.branch_update"]
        assert record.levelno == logging.ERROR
        assert "index.lock" in record.getMessage()

    def test_killed_between_the_checkout_of_the_target_and_the_merge(self, repo: Path) -> None:
        run_test_git(repo, "checkout", "-q", "main")

        result = _update(repo)

        assert result.success, result.error
        assert MERGED_OUTPUT not in result.outputs
        assert current_branch(repo) == BRANCH

    def test_a_dirty_target_is_refused(self, repo: Path) -> None:
        run_test_git(repo, "checkout", "-q", "main")
        write(repo, {"shared.py": "shared = 2\n"})

        with pytest.raises(GitEnvironmentError, match="shared.py") as raised:
            _update(repo)

        assert "phase 6" not in str(raised.value)


class TestAlreadyMerged:
    @pytest.mark.parametrize("start", ["main", BRANCH])
    @pytest.mark.parametrize("target_moved_on", [False, True])
    def test_with_proof_it_ends_on_the_target(
        self, repo: Path, start: str, target_moved_on: bool
    ) -> None:
        _prove(repo)
        run_test_git(repo, "checkout", "-q", "main")
        run_test_git(repo, "merge", "-q", "--no-ff", "-m", "merge: the slice", BRANCH)
        if target_moved_on:
            commit(repo, {"other.py": "x = 1\n"})
        merged = _head(repo)
        run_test_git(repo, "checkout", "-q", start)

        result = _update(repo)

        assert result.success, result.error
        assert result.outputs[MERGED_OUTPUT] == MergeOutcome.ALREADY
        assert (current_branch(repo), _head(repo)) == ("main", merged)

    def test_with_uncommitted_changes_it_stops_the_run(self, repo: Path) -> None:
        _prove(repo)
        run_test_git(repo, "checkout", "-q", "main")
        run_test_git(repo, "merge", "-q", "--no-ff", "-m", "merge: the slice", BRANCH)
        write(repo, {"slice.py": "one = 11\n"})

        with pytest.raises(GitEnvironmentError, match="slice.py"):
            _update(repo)

    def test_without_a_review_it_fails(self, repo: Path) -> None:
        run_test_git(repo, "checkout", "-q", "main")
        run_test_git(repo, "merge", "-q", "--no-ff", "-m", "merge: the slice", BRANCH)
        merged = _head(repo)

        result = _update(repo)

        assert not result.success
        assert result.outputs[FAILURE_OUTPUT] == BranchFailure.OTHER
        assert "without proof that it was reviewed and checked" in (result.error or "")
        assert "no usable code review" in (result.error or "")
        assert _head(repo, "main") == merged

    def test_a_fast_forward_of_a_branch_with_a_catch_up_merge_fails(self, repo: Path) -> None:
        commit_on_main(repo, {"other.py": "x = 1\n"})
        run_test_git(repo, "merge", "-q", "--no-ff", "-m", CATCH_UP, "main")
        write_review(repo, reviewed_tree=tree(repo))
        write_checks(repo)
        commit(repo, {}, "the review")
        run_test_git(repo, "checkout", "-q", "main")
        run_test_git(repo, "merge", "-q", "--ff-only", BRANCH)

        result = _update(repo)

        assert not result.success
        assert f"no merge commit for {BRANCH}" in (result.error or "")
