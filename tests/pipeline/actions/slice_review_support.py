"""Run ``ReviewAction`` for the slice of ``merge_support`` in its real repository (slice 204)."""

from __future__ import annotations

from collections.abc import Sequence
from pathlib import Path
from unittest.mock import AsyncMock, MagicMock, patch

from squadron.pipeline.actions.review import ReviewAction
from squadron.pipeline.models import ActionContext, ActionResult
from squadron.pipeline.resolver import ResolvedModel
from squadron.pipeline.usage_capture import UsageCapture
from squadron.review.models import ReviewFinding, ReviewResult, Verdict
from tests.pipeline.merge_support import SLICE, cf_client


def reviewed(findings: Sequence[ReviewFinding] = ()) -> ReviewResult:
    """What the scripted reviewer returns."""
    return ReviewResult(
        verdict=Verdict.FAIL if findings else Verdict.PASS,
        findings=list(findings),
        raw_output="raw",
        template_name="code",
        input_files={},
    )


def slice_review_context(
    repo: Path, earlier: ActionResult | None = None, **params: object
) -> ActionContext:
    """The code review of the slice: a later round when ``earlier`` is given."""
    resolver = MagicMock()
    resolver.resolve_full.return_value = ResolvedModel("some-model", None)
    return ActionContext(
        pipeline_name="p",
        run_id="run-1",
        params={"template": "code", "slice": str(SLICE), "round_scope": "changes", **params},
        step_name="review",
        step_index=0,
        prior_outputs={} if earlier is None else {"review": earlier},
        resolver=resolver,
        cf_client=cf_client(),
        cwd=str(repo),
        iteration=1 if earlier is None else 2,
        usage_capture=UsageCapture(set()),
    )


async def run_slice_review(
    context: ActionContext, reviewer: AsyncMock | None = None
) -> tuple[ActionResult, AsyncMock]:
    reviewer = reviewer or AsyncMock(side_effect=lambda *_a, **_k: reviewed())
    with patch("squadron.pipeline.actions.review.run_review_with_profile", reviewer):
        return await ReviewAction().execute(context), reviewer
