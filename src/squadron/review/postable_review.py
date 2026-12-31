"""The one shape the PR post step takes (387 D14).

Built from a ``ReviewResult`` after a review and from a saved file with ``--from``;
everything after that is the same code. No ``codehost`` import, so the saved-review
loader can return it without loading the host's models.
"""

from __future__ import annotations

from collections.abc import Iterable
from dataclasses import dataclass

from squadron.review.coverage import COVERAGE_CATEGORY
from squadron.review.finding_sort import FindingSort
from squadron.review.models import ReviewResult, Severity, StructuredFinding, Verdict

#: The saved review's key for ``PostableReview.coverage``.
COVERAGE_KEY = "coverage_findings"


def review_complete(result: ReviewResult) -> bool:
    """Whether *result* is a whole review: a recipe says so itself, one model always is."""
    return True if result.recipe is None else result.recipe.complete


def postable_json_fields(result: ReviewResult) -> dict[str, object]:
    """What ``--from`` reads of *result* that the review's own JSON does not hold."""
    return {
        "complete": review_complete(result),
        COVERAGE_KEY: [
            {"summary": finding.title, "description": finding.description}
            for finding in result.coverage_findings
        ],
    }


def coverage_as_structured(
    texts: Iterable[tuple[str, str]], *, after: int
) -> tuple[StructuredFinding, ...]:
    """Coverage findings from ``(summary, description)`` pairs, their ids following *after* others."""
    return tuple(
        StructuredFinding(
            id=f"F{number:03d}",
            severity=Severity.CONCERN.value.lower(),
            category=COVERAGE_CATEGORY,
            summary=summary,
            description=description,
        )
        for number, (summary, description) in enumerate(texts, after + 1)
    )


@dataclass(frozen=True)
class PostableReview:
    """What is posted: the reviewed sha, model, verdict and the findings to post.

    ``total_findings`` is the review's own count, so a post that left findings out
    (``--drop``) can say how many it kept of how many.

    ``complete`` is false for a recipe review with a failed stage, which a post never
    shows as PASS (389 D5, #424), and ``None`` for a saved file that does not say.

    ``coverage`` says that the reviewer read too little, for a review its own findings keep
    from PASS. It is posted, and holds the verdict, only when those are set aside (#478).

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
    coverage: tuple[StructuredFinding, ...] = ()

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
            coverage=coverage_as_structured(
                ((f.title, f.description) for f in result.coverage_findings), after=len(findings)
            ),
        )
