"""``round_scope: changes`` on a single-model pipeline review (954 D2, D3)."""

from __future__ import annotations

from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest

from squadron.pipeline.actions.review import ReviewAction
from squadron.pipeline.models import ActionContext, ActionResult
from squadron.pipeline.resolver import ResolvedModel
from squadron.pipeline.usage_capture import UsageCapture
from squadron.review.models import ReviewFinding, ReviewResult, Verdict, VerdictSource
from squadron.review.persistence import REVIEWS_DIR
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
    assert "review_range_end" not in result.metadata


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
