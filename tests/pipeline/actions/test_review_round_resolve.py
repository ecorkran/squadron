"""``resolve_round``: first or later round, and a later round's range (954 D4, D5)."""

from __future__ import annotations

import logging
import subprocess
from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest

from squadron.pipeline.actions import ActionType
from squadron.pipeline.actions.review_rounds import RANGE_END_KEY, RoundPlan, resolve_round
from squadron.pipeline.models import ActionContext, ActionResult
from squadron.review.git_utils import EmptyScopeCase, EmptyScopeError
from squadron.review.persistence import REVIEWS_DIR
from squadron.review.templates import ReviewTemplate, get_template, load_all_templates
from tests.recipes.support import defect_repo

_ROUNDS = "squadron.pipeline.actions.review_rounds"


def _git(repo: Path, *args: str) -> str:
    done = subprocess.run(["git", *args], cwd=repo, capture_output=True, text=True, check=True)
    return done.stdout.strip()


def _template() -> ReviewTemplate:
    load_all_templates()
    template = get_template("code")
    assert template is not None
    return template


def _earlier(end: str | None, template: str = "code") -> ActionResult:
    metadata: dict[str, object] = {"template": template}
    if end is not None:
        metadata[RANGE_END_KEY] = end
    return ActionResult(success=True, action_type=ActionType.REVIEW, outputs={}, metadata=metadata)


def _context(repo: Path, iteration: int, earlier: ActionResult | None) -> ActionContext:
    return ActionContext(
        pipeline_name="p",
        run_id="run-1",
        params={"template": "code", "diff": "HEAD~2..HEAD"},
        step_name="review",
        step_index=0,
        prior_outputs={} if earlier is None else {"implement-review": earlier},
        resolver=MagicMock(),
        cf_client=MagicMock(),
        cwd=str(repo),
        iteration=iteration,
    )


@pytest.fixture
def repo(tmp_path: Path) -> Path:
    """Base, the defect commit (the earlier review's range end), then a revise commit."""
    root = defect_repo(tmp_path / "repo")
    (root / "src" / "app.py").write_text("def add(a, b):\n    return a + b + 0\n", encoding="utf-8")
    _git(root, "commit", "-qam", "revise")
    return root


def _plan(
    repo: Path, iteration: int, earlier: ActionResult | None, diff: str = "HEAD~2..HEAD"
) -> RoundPlan:
    return resolve_round(_context(repo, iteration, earlier), _template(), {"diff": diff})


def test_outside_a_loop_it_is_a_first_round_with_no_warning(
    repo: Path, caplog: pytest.LogCaptureFixture
) -> None:
    with caplog.at_level(logging.WARNING):
        plan = _plan(repo, 0, _earlier(_git(repo, "rev-parse", "HEAD~1")))
    assert not plan.is_later
    assert plan.whole_range == "HEAD~2..HEAD"
    assert not caplog.records


@pytest.mark.parametrize(
    ("earlier", "named"),
    [
        (None, "no earlier 'code' review"),
        (_earlier("a" * 40, template="plan"), "no earlier 'code' review"),
        (_earlier(None), RANGE_END_KEY),
        (_earlier("0" * 40), "no longer resolves"),
    ],
)
def test_a_loop_round_with_no_usable_earlier_review_is_a_first_round_and_warns(
    repo: Path, caplog: pytest.LogCaptureFixture, earlier: ActionResult | None, named: str
) -> None:
    with caplog.at_level(logging.WARNING):
        plan = _plan(repo, 1, earlier)
    assert not plan.is_later
    assert plan.round_range is None
    assert [named in r.getMessage() for r in caplog.records] == [True]


def test_a_later_round_runs_from_the_earlier_end_to_this_end(repo: Path) -> None:
    earlier_end = _git(repo, "rev-parse", "HEAD~1")
    plan = _plan(repo, 1, _earlier(earlier_end))

    assert plan.is_later
    assert plan.earlier_end == earlier_end
    assert plan.this_end == _git(repo, "rev-parse", "HEAD")
    assert plan.round_range == f"{earlier_end}..{plan.this_end}"
    assert plan.reviewable_files == ("src/app.py",)


def test_an_earlier_end_that_is_a_tree_sha_makes_a_working_range(repo: Path) -> None:
    """#395: a revise round is reviewed before it is committed, so range ends are trees."""
    earlier_tree = _git(repo, "rev-parse", "HEAD^{tree}")
    (repo / "src" / "app.py").write_text("def add(a, b):\n    return b + a\n", encoding="utf-8")
    _git(repo, "add", "src/app.py")
    this_tree = _git(repo, "write-tree")

    plan = _plan(repo, 1, _earlier(earlier_tree), diff=f"HEAD~2..{this_tree}")

    assert plan.round_range == f"{earlier_tree}..{this_tree}"
    assert plan.reviewable_files == ("src/app.py",)


def test_the_reviews_directory_and_excluded_files_are_not_reviewable(repo: Path) -> None:
    earlier_end = _git(repo, "rev-parse", "HEAD")
    (repo / REVIEWS_DIR).mkdir(parents=True)
    (repo / REVIEWS_DIR / "1-review.code.md").write_text("review\n", encoding="utf-8")
    (repo / "notes.md").write_text("excluded by the template\n", encoding="utf-8")
    _git(repo, "add", ".")
    _git(repo, "commit", "-qm", "only the review file and notes")

    plan = _plan(repo, 1, _earlier(earlier_end))

    assert plan.is_later
    assert plan.reviewable_files == ()


def test_git_failing_to_list_the_round_is_an_uncomputable_scope(
    repo: Path, caplog: pytest.LogCaptureFixture
) -> None:
    earlier = _earlier(_git(repo, "rev-parse", "HEAD~1"))
    with (
        patch(f"{_ROUNDS}.changed_paths", return_value=None),
        caplog.at_level(logging.WARNING),
        pytest.raises(EmptyScopeError) as raised,
    ):
        _plan(repo, 1, earlier)
    assert raised.value.case is EmptyScopeCase.UNCOMPUTABLE
    assert any("could not list" in r.getMessage() for r in caplog.records)
