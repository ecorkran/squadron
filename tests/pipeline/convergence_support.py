"""Fake reviews with chosen finding counts, for the convergence tests."""

from __future__ import annotations

from squadron.pipeline.models import ActionResult
from squadron.review.models import Severity, Verdict
from tests.pipeline.parent_conflict_support import (
    DESIGN,
    REVIEW_FILE,
    conflict_finding,
    review_result,
)


def counted_review(
    fail: int = 0,
    concern: int = 0,
    note: int = 0,
    passed: int = 0,
    *,
    verdict: Verdict = Verdict.FAIL,
    review_file: str = REVIEW_FILE,
    input_file: str = DESIGN,
) -> ActionResult:
    """A review action result with the given number of findings per severity."""
    wanted = (
        (Severity.FAIL, fail),
        (Severity.CONCERN, concern),
        (Severity.NOTE, note),
        (Severity.PASS, passed),
    )
    findings = [
        conflict_finding(title=f"{severity.value} {index}", severity=severity, conflicts_with=None)
        for severity, count in wanted
        for index in range(count)
    ]
    return review_result(*findings, verdict=verdict, review_file=review_file, input_file=input_file)
