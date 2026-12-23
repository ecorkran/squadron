"""Builders shared by the PR judge's CLI tests (slice 389). No model is called."""

from __future__ import annotations

from squadron.recipes.comb_call import StageModel
from squadron.review.models import StructuredFinding, Verdict
from squadron.review.postable_review import PostableReview

JUDGE_MODEL = StageModel(
    alias="judge-1",
    model="vendor/judge",
    profile="openrouter",
    effort=None,
    max_output_tokens=None,
    allows_tools=True,
)

REVIEWED_SHA = "a" * 40


def judge_finding(
    finding_id: str, severity: str = "concern", category: str = "logic"
) -> StructuredFinding:
    return StructuredFinding(
        id=finding_id,
        severity=severity,
        category=category,
        summary=f"summary of {finding_id}",
        location="app.py:1",
        description=f"description of {finding_id}",
    )


def postable(
    *findings: StructuredFinding,
    complete: bool | None = True,
    verdict: Verdict = Verdict.CONCERNS,
    reviewed_sha: str = REVIEWED_SHA,
) -> PostableReview:
    return PostableReview(
        reviewed_sha=reviewed_sha,
        model="vendor/reviewer",
        verdict=verdict,
        findings=list(findings),
        total_findings=len(findings),
        complete=complete,
    )
