"""The one shape the PR post step takes (387 D14).

Built from a ``ReviewResult`` after a review and from a saved file with ``--from``;
everything after that is the same code. No ``codehost`` import, so the saved-review
loader can return it without loading the host's models.
"""

from __future__ import annotations

from dataclasses import dataclass

from squadron.review.finding_sort import FindingSort
from squadron.review.models import ReviewResult, StructuredFinding, Verdict


def review_complete(result: ReviewResult) -> bool:
    """Whether *result* is a whole review: a recipe says so itself, one model always is."""
    return True if result.recipe is None else result.recipe.complete


@dataclass(frozen=True)
class PostableReview:
    """What is posted: the reviewed sha, model, verdict and the findings to post.

    ``total_findings`` is the review's own count, so a post that left findings out
    (``--drop``) can say how many it kept of how many.

    ``complete`` is false for a recipe review with a failed stage, which a post never
    shows as PASS (389 D5, #424), and ``None`` for a saved file that does not say.

    ``sort`` is the judge's answers, set by ``apply_sort``; without it a review is posted
    as the reviewer left it.
    """

    reviewed_sha: str
    model: str | None
    verdict: Verdict
    findings: list[StructuredFinding]
    total_findings: int
    complete: bool | None
    sort: FindingSort | None = None

    @classmethod
    def from_result(cls, result: ReviewResult, reviewed_sha: str) -> PostableReview:
        findings = result.structured_findings
        return cls(
            reviewed_sha=reviewed_sha,
            model=result.model,
            verdict=result.verdict,
            findings=findings,
            total_findings=len(findings),
            complete=review_complete(result),
        )
