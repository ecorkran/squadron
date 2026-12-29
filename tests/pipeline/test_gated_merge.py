"""``branch: merge`` with ``accept``: the gate decides, in real repositories (slice 204 D5, D6)."""

from __future__ import annotations

import asyncio
import logging
from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest

from squadron.pipeline.actions.branch import BranchAction
from squadron.pipeline.branch_ops import (
    BRANCH_OUTPUT,
    FAILURE_OUTPUT,
    MERGED_OUTPUT,
    TARGET_OUTPUT,
    BranchFailure,
    MergeOutcome,
)
from squadron.pipeline.git_ops import GitEnvironmentError
from squadron.pipeline.merge_gate import GATE_PROBLEMS_OUTPUT, GateProblemKind
from squadron.pipeline.models import ActionContext, ActionResult
from squadron.review.models import Verdict
from tests.conftest import run_test_git
from tests.pipeline.merge_support import (
    BRANCH,
    DESIGN_FILE,
    REVIEW_PATH,
    SLICE,
    TASK_PATH,
    cf_client,
    commit,
    commit_on_main,
    configure_checks,
    current_branch,
    slice_repo,
    subjects,
    tree,
    write,
    write_checks,
    write_review,
)

COMMANDS = ("format", "lint", "types", "unit")
SUBJECT = f"merge: slice {SLICE} — Batch Foo"


@pytest.fixture
def repo(temp_git_repo: Path) -> Path:
    """A slice branch that was reviewed and checked, with the review not committed yet."""
    slice_repo(temp_git_repo)
    configure_checks(temp_git_repo, *COMMANDS)
    commit(temp_git_repo, {}, "configure the checks")
    write_review(temp_git_repo, reviewed_tree=tree(temp_git_repo))
    write_checks(temp_git_repo, *COMMANDS)
    return temp_git_repo


def _merge(repo: Path, accept: str = "review.concerns_or_better") -> ActionResult:
    context = ActionContext(
        pipeline_name="p",
        run_id="r",
        params={"op": "merge", "slice": str(SLICE), "accept": accept},
        step_name="branch",
        step_index=0,
        prior_outputs={},
        resolver=MagicMock(),
        cf_client=cf_client(),
        cwd=str(repo),
    )
    return asyncio.run(BranchAction().execute(context))


def _head(repo: Path, ref: str = "HEAD") -> str:
    return run_test_git(repo, "rev-parse", ref).strip()


def _assert_refused(repo: Path, result: ActionResult, target: str, *kinds: GateProblemKind) -> None:
    assert not result.success
    assert not result.awaits_human
    assert result.outputs == {
        FAILURE_OUTPUT: BranchFailure.GATE,
        GATE_PROBLEMS_OUTPUT: [kind.value for kind in kinds],
    }
    assert (_head(repo, "main"), current_branch(repo)) == (target, BRANCH)


class TestMerged:
    def test_the_message_names_the_review_and_the_checks(self, repo: Path) -> None:
        short = tree(repo)[:7]

        result = _merge(repo)

        assert result.success, result.error
        assert result.outputs == {
            BRANCH_OUTPUT: BRANCH,
            TARGET_OUTPUT: "main",
            MERGED_OUTPUT: MergeOutcome.MERGED,
        }
        assert run_test_git(repo, "log", "-1", "--format=%B").strip() == (
            f"{SUBJECT}\n\nReviewed: PASS, tree {short}\nChecks: 4 passed, tree {short}"
        )

    def test_an_accepted_fail_is_named_and_comes_before_the_closing_lines(self, repo: Path) -> None:
        design = (repo / DESIGN_FILE).read_text()
        commit(repo, {DESIGN_FILE: f"{design}\nCloses #40.\n"})
        write_review(repo, Verdict.FAIL, reviewed_tree=tree(repo), pm_accepted="20260103")
        write_checks(repo, *COMMANDS)
        short = tree(repo)[:7]

        result = _merge(repo)

        assert result.success, result.error
        assert run_test_git(repo, "log", "-1", "--format=%B").strip() == (
            f"{SUBJECT}\n\nReviewed: FAIL, accepted by the PM, tree {short}\n"
            f"Checks: 4 passed, tree {short}\n\nCloses #40"
        )

    def test_no_commands_configured_is_named(self, repo: Path) -> None:
        configure_checks(repo)
        commit(repo, {}, "no checks")
        write_review(repo, reviewed_tree=tree(repo))
        write_checks(repo)

        result = _merge(repo)

        assert result.success, result.error
        message = run_test_git(repo, "log", "-1", "--format=%B").strip()
        assert message.endswith("\nChecks: none configured")

    def test_the_review_file_is_committed_first(self, repo: Path) -> None:
        result = _merge(repo)

        assert result.success, result.error
        assert subjects(repo, BRANCH)[0] == f"review: re-review slice {SLICE} code (PASS)"
        assert (repo / REVIEW_PATH).exists()
        assert run_test_git(repo, "status", "--porcelain", "-uall") == ""

    def test_already_merged_with_proof(self, repo: Path) -> None:
        assert _merge(repo).success
        merged = _head(repo)

        result = _merge(repo)

        assert result.success, result.error
        assert result.outputs[MERGED_OUTPUT] == MergeOutcome.ALREADY
        assert _head(repo) == merged

    @pytest.mark.parametrize("commands", [COMMANDS, ()])
    def test_already_merged_stands_after_checks_ran_on_other_code(
        self, repo: Path, commands: tuple[str, ...]
    ) -> None:
        configure_checks(repo, *commands)
        commit(repo, {}, "the checks")
        write_review(repo, reviewed_tree=tree(repo))
        write_checks(repo, *commands)
        assert _merge(repo).success
        commit(repo, {"other.py": "x = 1\n"})
        write_checks(repo, *commands)

        result = _merge(repo)

        assert result.success, result.error
        assert result.outputs[MERGED_OUTPUT] == MergeOutcome.ALREADY

    @pytest.mark.parametrize("body", ["merge by hand", "merge by hand\n\nChecks: failed"])
    def test_a_hand_made_merge_needs_a_check_record_of_its_code(self, repo: Path, body: str) -> None:
        commit(repo, {}, "the review")
        run_test_git(repo, "checkout", "-q", "main")
        run_test_git(repo, "merge", "-q", "--no-ff", "-m", body, BRANCH)
        commit(repo, {"other.py": "x = 1\n"})
        write_checks(repo, *COMMANDS)

        result = _merge(repo)

        assert not result.success
        assert "the code changed since the checks passed" in (result.error or "")

    def test_already_merged_judges_the_verdict(self, repo: Path) -> None:
        write_review(repo, Verdict.CONCERNS, reviewed_tree=tree(repo))
        assert _merge(repo).success

        result = _merge(repo, "review.pass")

        assert not result.success
        assert result.outputs == {FAILURE_OUTPUT: BranchFailure.OTHER}
        assert "without proof" in (result.error or "")
        assert "verdict is CONCERNS" in (result.error or "")


class TestRefused:
    def test_without_a_review(self, repo: Path) -> None:
        (repo / REVIEW_PATH).unlink()
        _assert_refused(repo, _merge(repo), _head(repo, "main"), GateProblemKind.REVIEW)

    def test_for_unreviewed_code(self, repo: Path) -> None:
        commit(repo, {"slice.py": "one = 11\n"})
        write_checks(repo, *COMMANDS)

        _assert_refused(repo, _merge(repo), _head(repo, "main"), GateProblemKind.UNREVIEWED)

    def test_for_the_verdict(self, repo: Path) -> None:
        write_review(repo, Verdict.FAIL, reviewed_tree=tree(repo))

        _assert_refused(repo, _merge(repo), _head(repo, "main"), GateProblemKind.VERDICT)

    def test_for_failed_checks(self, repo: Path) -> None:
        write_checks(repo, *COMMANDS, exit_code=1)

        _assert_refused(repo, _merge(repo), _head(repo, "main"), GateProblemKind.CHECKS)

    def test_for_a_target_that_moved(self, repo: Path) -> None:
        commit(repo, {}, "the review")
        commit_on_main(repo, {"other.py": "x = 1\n"})

        _assert_refused(repo, _merge(repo), _head(repo, "main"), GateProblemKind.BEHIND)

    def test_every_reason_is_in_the_error(self, repo: Path) -> None:
        write_review(repo, Verdict.FAIL, reviewed_tree=tree(repo))
        write_checks(repo, *COMMANDS, exit_code=1)

        result = _merge(repo)

        kinds = (GateProblemKind.VERDICT, GateProblemKind.CHECKS)
        _assert_refused(repo, result, _head(repo, "main"), *kinds)
        assert "verdict is FAIL" in (result.error or "")
        assert "checks failed" in (result.error or "")

    def test_for_uncommitted_code_which_stays_uncommitted(self, repo: Path) -> None:
        write(repo, {"slice.py": "one = 11\n"})
        run_test_git(repo, "add", "slice.py")

        result = _merge(repo)

        _assert_refused(repo, result, _head(repo, "main"), GateProblemKind.CHECKS)
        assert "uncommitted code" in (result.error or "")
        assert run_test_git(repo, "status", "--porcelain").strip() == "M  slice.py"

    def test_unchecked_tasks_come_before_the_gate(self, repo: Path) -> None:
        commit(repo, {TASK_PATH: "- [ ] Task 1\n", REVIEW_PATH: None})

        result = _merge(repo)

        assert result.awaits_human
        assert result.outputs == {FAILURE_OUTPUT: BranchFailure.UNFINISHED_TASKS}


class TestStopped:
    def test_an_uncommitted_planning_document(self, repo: Path) -> None:
        stray = "project-documents/user/notes.md"
        write(repo, {stray: "note\n"})

        with pytest.raises(GitEnvironmentError, match=stray):
            _merge(repo)

    def test_a_hook_that_refuses_the_review(self, repo: Path, caplog: pytest.LogCaptureFixture) -> None:
        hook = repo / ".git" / "hooks" / "pre-commit"
        hook.parent.mkdir(exist_ok=True)
        hook.write_text("#!/bin/sh\necho 'bad frontmatter' >&2\nexit 1\n")
        hook.chmod(0o755)
        target = _head(repo, "main")

        with (
            caplog.at_level(logging.ERROR),
            pytest.raises(GitEnvironmentError, match="bad frontmatter"),
        ):
            _merge(repo)

        assert _head(repo, "main") == target
        assert any("bad frontmatter" in r.getMessage() for r in caplog.records)

    @pytest.mark.parametrize("accept", ["{accept-threshold}", "action.success", "PASS"])
    def test_an_accept_that_is_no_threshold_fails_before_git(self, repo: Path, accept: str) -> None:
        with patch("squadron.pipeline.actions.branch.merge_slice_branch") as merge:
            result = _merge(repo, accept)

        merge.assert_not_called()
        assert not result.success
        assert accept in (result.error or "")
