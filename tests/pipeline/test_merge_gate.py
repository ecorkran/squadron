"""What the merge gate lets through and what it lists, in real repositories (slice 204 D5)."""

from __future__ import annotations

from pathlib import Path

import pytest

from squadron.config.keys import CHECKS_COMMANDS_KEY
from squadron.config.manager import PROJECT_CONFIG_FILE
from squadron.documents.frontmatter import update_frontmatter
from squadron.pipeline.checks import record_path
from squadron.pipeline.loop_config import LoopCondition
from squadron.pipeline.merge_gate import (
    GateProblem,
    GateProblemKind,
    evidence_lines,
    merge_problems,
)
from squadron.review.models import Verdict
from tests.conftest import run_test_git
from tests.pipeline.merge_support import (
    BRANCH,
    MISSING_TREE,
    REVIEW_PATH,
    SLICE,
    cf_client,
    commit,
    commit_on_main,
    configure_checks,
    slice_repo,
    tree,
    write,
    write_checks,
    write_review,
)

LINT, UNIT = "lint --all", "unit"
REVIEW_COMMAND = f"sq review code {SLICE}"


@pytest.fixture
def repo(temp_git_repo: Path) -> Path:
    """A slice branch that was reviewed and checked."""
    slice_repo(temp_git_repo)
    configure_checks(temp_git_repo, LINT, UNIT)
    commit(temp_git_repo, {}, "configure the checks")
    _prove(temp_git_repo)
    return temp_git_repo


def _prove(repo: Path) -> None:
    write_review(repo, reviewed_tree=tree(repo))
    write_checks(repo, LINT, UNIT)


def _problems(
    repo: Path, accept: LoopCondition | None = LoopCondition.REVIEW_CONCERNS_OR_BETTER
) -> list[GateProblem]:
    return merge_problems(SLICE, "main", accept, str(repo), cf_client())


def _only(problems: list[GateProblem], kind: GateProblemKind) -> str:
    assert [problem.kind for problem in problems] == [kind]
    return problems[0].message


def test_a_reviewed_and_checked_branch_has_no_problem(repo: Path) -> None:
    assert _problems(repo) == []


def test_a_later_commit_of_documents_changes_nothing(repo: Path) -> None:
    commit(repo, {"DEVLOG.md": "done\n", "project-documents/user/notes.md": "note\n"})

    assert _problems(repo) == []


def test_the_answer_does_not_depend_on_the_checked_out_branch(repo: Path) -> None:
    commit(repo, {}, "the review")
    run_test_git(repo, "branch", "elsewhere", "main")
    review = (repo / REVIEW_PATH).read_text()
    run_test_git(repo, "checkout", "-q", "elsewhere")
    write(repo, {REVIEW_PATH: review})
    configure_checks(repo, LINT, UNIT)

    assert _problems(repo) == []


class TestReview:
    def test_no_review_file(self, repo: Path) -> None:
        (repo / REVIEW_PATH).unlink()

        message = _only(_problems(repo), GateProblemKind.REVIEW)

        assert REVIEW_PATH in message
        assert REVIEW_COMMAND in message

    def test_a_file_that_is_not_a_review(self, repo: Path) -> None:
        write(repo, {REVIEW_PATH: "no frontmatter\n"})

        assert "not a saved Markdown review" in _only(_problems(repo), GateProblemKind.REVIEW)

    def test_a_failed_provider_call(self, repo: Path) -> None:
        update_frontmatter(repo / REVIEW_PATH, {"providerFailure": True}, today="20260102")

        assert "failed provider call" in _only(_problems(repo), GateProblemKind.REVIEW)

    def test_a_review_that_names_no_tree(self, repo: Path) -> None:
        write_review(repo, reviewed_tree=None)

        assert "names no reviewed tree" in _only(_problems(repo), GateProblemKind.REVIEW)

    def test_no_slice_branch(self, repo: Path) -> None:
        run_test_git(repo, "branch", "-m", BRANCH, "renamed")

        assert BRANCH in _only(_problems(repo), GateProblemKind.REVIEW)


class TestUnreviewed:
    def test_a_later_code_change_is_named(self, repo: Path) -> None:
        commit(repo, {"slice.py": "one = 11\n"})
        write_checks(repo, LINT, UNIT)

        message = _only(_problems(repo), GateProblemKind.UNREVIEWED)

        assert "slice.py" in message
        assert REVIEW_COMMAND in message

    def test_at_most_three_files_are_named(self, repo: Path) -> None:
        commit(repo, {f"new_{number}.py": "x = 1\n" for number in range(5)})
        write_checks(repo, LINT, UNIT)

        message = _only(_problems(repo), GateProblemKind.UNREVIEWED)

        assert "new_0.py, new_1.py, new_2.py and 2 more" in message
        assert "new_3.py" not in message

    def test_a_tree_git_no_longer_has(self, repo: Path) -> None:
        write_review(repo, reviewed_tree=MISSING_TREE)

        assert MISSING_TREE in _only(_problems(repo), GateProblemKind.UNREVIEWED)


class TestVerdict:
    @pytest.mark.parametrize(
        ("verdict", "accept", "refused"),
        [
            (Verdict.FAIL, LoopCondition.REVIEW_CONCERNS_OR_BETTER, True),
            (Verdict.UNKNOWN, LoopCondition.REVIEW_CONCERNS_OR_BETTER, True),
            (Verdict.CONCERNS, LoopCondition.REVIEW_PASS, True),
            (Verdict.CONCERNS, LoopCondition.REVIEW_CONCERNS_OR_BETTER, False),
            (Verdict.FAIL, None, False),
        ],
    )
    def test_it_is_compared_with_accept(
        self, repo: Path, verdict: Verdict, accept: LoopCondition | None, refused: bool
    ) -> None:
        write_review(repo, verdict, reviewed_tree=tree(repo))

        problems = _problems(repo, accept)

        if refused:
            assert f"verdict is {verdict}" in _only(problems, GateProblemKind.VERDICT)
        else:
            assert problems == []

    def test_an_accepted_fail_has_no_problem(self, repo: Path) -> None:
        write_review(repo, Verdict.FAIL, reviewed_tree=tree(repo), pm_accepted="20260103")

        assert _problems(repo) == []

    def test_an_acceptance_does_not_cover_failed_checks(self, repo: Path) -> None:
        write_review(repo, Verdict.FAIL, reviewed_tree=tree(repo), pm_accepted="20260103")
        write_checks(repo, LINT, UNIT, exit_code=1)

        _only(_problems(repo), GateProblemKind.CHECKS)


class TestChecks:
    def test_they_never_ran(self, repo: Path) -> None:
        record_path(str(repo)).unlink()

        message = _only(_problems(repo), GateProblemKind.CHECKS)

        assert "have not run" in message
        assert "sq _checks" in message

    def test_they_failed(self, repo: Path) -> None:
        write_checks(repo, LINT, UNIT, exit_code=2)

        assert f"failed: `{LINT}`, `{UNIT}`" in _only(_problems(repo), GateProblemKind.CHECKS)

    def test_they_passed_on_other_code(self, repo: Path) -> None:
        commit(repo, {"slice.py": "one = 11\n"})
        write_review(repo, reviewed_tree=tree(repo))

        assert "the code changed" in _only(_problems(repo), GateProblemKind.CHECKS)

    def test_other_commands_passed(self, repo: Path) -> None:
        write_checks(repo, LINT)

        assert "commands changed" in _only(_problems(repo), GateProblemKind.CHECKS)

    def test_the_configured_commands_are_invalid(self, repo: Path) -> None:
        write(repo, {PROJECT_CONFIG_FILE: f'"{CHECKS_COMMANDS_KEY}" = "unit"\n'})

        assert CHECKS_COMMANDS_KEY in _only(_problems(repo), GateProblemKind.CHECKS)


def test_a_target_that_moved_is_behind(repo: Path) -> None:
    commit(repo, {}, "the review")
    commit_on_main(repo, {"other.py": "x = 1\n"})

    message = _only(_problems(repo), GateProblemKind.BEHIND)

    assert "main has 1 commit(s)" in message
    assert f"sq _branch update --slice {SLICE}" in message


def test_every_problem_is_listed(repo: Path) -> None:
    write_review(repo, Verdict.FAIL, reviewed_tree=tree(repo))
    commit(repo, {"slice.py": "one = 11\n"})
    commit_on_main(repo, {"other.py": "x = 1\n"})

    assert [problem.kind for problem in _problems(repo)] == [
        GateProblemKind.UNREVIEWED,
        GateProblemKind.VERDICT,
        GateProblemKind.CHECKS,
        GateProblemKind.BEHIND,
    ]


class TestEvidence:
    def test_a_pass(self, repo: Path) -> None:
        short = tree(repo)[:7]

        assert evidence_lines(SLICE, str(repo), cf_client()) == [
            f"Reviewed: PASS, tree {short}",
            f"Checks: 2 passed, tree {short}",
        ]

    def test_an_accepted_fail(self, repo: Path) -> None:
        write_review(repo, Verdict.FAIL, reviewed_tree=tree(repo), pm_accepted="20260103")

        [reviewed, _] = evidence_lines(SLICE, str(repo), cf_client())

        assert reviewed == f"Reviewed: FAIL, accepted by the PM, tree {tree(repo)[:7]}"

    def test_no_commands(self, repo: Path) -> None:
        write_checks(repo)

        assert evidence_lines(SLICE, str(repo), cf_client())[1] == "Checks: none configured"
