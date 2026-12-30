"""``round_scope: changes`` on a single-model pipeline review (954 D2, D3)."""

from __future__ import annotations

import logging
import subprocess
from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest

from squadron.pipeline.actions.review import ReviewAction
from squadron.pipeline.actions.review_rounds import (
    RANGE_END_KEY,
    RoundScopeError,
    require_diff,
    stamp_range_end,
)
from squadron.pipeline.models import ActionContext, ActionResult
from squadron.pipeline.resolver import ResolvedModel
from squadron.pipeline.usage_capture import UsageCapture
from squadron.review.models import ReviewFinding, ReviewResult, Verdict, VerdictSource
from squadron.review.persistence import REVIEWS_DIR
from squadron.review.rounds.scope import RoundScope
from squadron.review.templates import BuiltinReviewTemplate, get_template, load_all_templates
from tests.pipeline.actions.round_scope_support import (
    add_untouched_file,
    inside_finding,
    outside_finding,
)
from tests.recipes.support import defect_repo

_P = "squadron.pipeline.actions.review"


def _context(cwd: Path, **params: object) -> ActionContext:
    resolver = MagicMock()
    resolver.resolve_full.return_value = ResolvedModel("claude-sonnet-4-20250514", None)
    return ActionContext(
        pipeline_name="p",
        run_id="run-1",
        params={"template": "code", "diff": "HEAD~1", **params},
        step_name="review",
        step_index=0,
        prior_outputs={},
        resolver=resolver,
        cf_client=MagicMock(),
        cwd=str(cwd),
        usage_capture=UsageCapture(set()),
    )


def _reviewed(findings: list[ReviewFinding], verdict: Verdict = Verdict.FAIL) -> ReviewResult:
    return ReviewResult(
        verdict=verdict,
        findings=findings,
        raw_output="raw",
        template_name="code",
        input_files={},
        model="claude-sonnet-4-20250514",
        verdict_source=VerdictSource.STATED,
    )


@pytest.fixture
def repo(tmp_path: Path) -> Path:
    root = defect_repo(tmp_path / "repo")
    add_untouched_file(root)
    return root


async def _run(repo: Path, findings: list[ReviewFinding], **params: object) -> ActionResult:
    with patch(f"{_P}.run_review_with_profile", return_value=_reviewed(findings)):
        return await ReviewAction().execute(_context(repo, **params))


def _saved(result: ActionResult, repo: Path) -> str:
    path = Path(str(result.outputs["review_file"]))
    return (path if path.is_absolute() else repo / path).read_text(encoding="utf-8")


@pytest.mark.asyncio
async def test_a_finding_outside_the_change_is_moved_and_the_verdict_lowered(repo: Path) -> None:
    result = await _run(repo, [outside_finding(), inside_finding()], round_scope="changes")

    assert result.success
    assert result.verdict == Verdict.CONCERNS.value
    assert [f["summary"] for f in result.findings] == ["inside"]  # type: ignore[index]
    text = _saved(result, repo)
    assert "## Outside the change" in text
    assert "**Verdict:** CONCERNS" in text
    assert "Verdict before these findings were moved: FAIL." in text
    assert (repo / REVIEWS_DIR).is_dir()


@pytest.mark.asyncio
async def test_without_the_key_nothing_moves_and_no_range_end_is_stamped(repo: Path) -> None:
    result = await _run(repo, [outside_finding(), inside_finding()])

    assert result.verdict == Verdict.FAIL.value
    assert len(result.findings) == 2
    assert "## Outside the change" not in _saved(result, repo)
    assert RANGE_END_KEY not in result.metadata


@pytest.mark.asyncio
async def test_round_scope_changes_without_a_diff_fails_before_any_reviewer_call(repo: Path) -> None:
    context = _context(repo, round_scope="changes", files="src/*.py")
    context.params.pop("diff")  # type: ignore[attr-defined]
    with patch(f"{_P}.run_review_with_profile") as reviewer:
        result = await ReviewAction().execute(context)

    assert not result.success
    assert result.error is not None
    assert "round_scope" in result.error
    assert reviewer.call_count == 0


@pytest.mark.parametrize(
    "document_template",
    [BuiltinReviewTemplate.SLICE, BuiltinReviewTemplate.TASKS, BuiltinReviewTemplate.ARCH],
)
def test_round_scope_changes_is_refused_on_a_template_that_takes_no_diff(
    document_template: BuiltinReviewTemplate,
) -> None:
    """A ``diff`` param the run carries does not make a document review measurable (D10)."""
    load_all_templates()
    template = get_template(document_template)
    assert template is not None
    with pytest.raises(RoundScopeError, match=f"template '{document_template}'"):
        require_diff(RoundScope.CHANGES, template, [{"diff": "HEAD~1..HEAD"}], "review")


def test_round_scope_changes_is_accepted_on_the_code_template_with_a_diff() -> None:
    load_all_templates()
    template = get_template(BuiltinReviewTemplate.CODE)
    assert template is not None
    require_diff(RoundScope.CHANGES, template, [{"diff": "HEAD~1..HEAD"}], "review")


# --- review_range_end (954 D5) ------------------------------------------------------


def _git(repo: Path, *args: str) -> str:
    done = subprocess.run(["git", *args], cwd=repo, capture_output=True, text=True, check=True)
    return done.stdout.strip()


@pytest.mark.asyncio
async def test_a_scoped_review_stamps_the_commit_its_range_ends_at(repo: Path) -> None:
    result = await _run(repo, [inside_finding()], round_scope="changes")
    assert result.metadata[RANGE_END_KEY] == _git(repo, "rev-parse", "HEAD")


def test_a_range_ending_at_a_working_tree_snapshot_stamps_a_tree_sha(repo: Path) -> None:
    """#395: a revise round is reviewed before it is committed, so the range ends at a tree."""
    (repo / "src" / "app.py").write_text("def add(a, b):\n    return a * b\n", encoding="utf-8")
    _git(repo, "add", "src/app.py")
    tree = _git(repo, "write-tree")
    metadata: dict[str, object] = {}

    stamp_range_end(metadata, f"HEAD~1..{tree}", str(repo))

    assert metadata[RANGE_END_KEY] == tree
    assert _git(repo, "cat-file", "-t", tree) == "tree"


def test_a_range_end_git_cannot_resolve_stamps_nothing_and_warns(
    repo: Path, caplog: pytest.LogCaptureFixture
) -> None:
    metadata: dict[str, object] = {}
    with caplog.at_level(logging.WARNING):
        stamp_range_end(metadata, "HEAD~1..nosuchref", str(repo))
    assert metadata == {}
    assert any("rev-parse nosuchref" in r.getMessage() for r in caplog.records)


@pytest.mark.asyncio
async def test_rev_parse_failure_does_not_fail_the_review(
    repo: Path, caplog: pytest.LogCaptureFixture
) -> None:
    refused = subprocess.CompletedProcess(args=["git"], returncode=128, stdout="", stderr="bad")
    with (
        patch("squadron.pipeline.actions.review_rounds.run_git", return_value=refused),
        caplog.at_level(logging.WARNING),
    ):
        result = await _run(repo, [inside_finding()], round_scope="changes")
    assert result.success
    assert RANGE_END_KEY not in result.metadata
    assert any("rev-parse" in r.getMessage() for r in caplog.records)
