"""Builders for the outcome report tests (slice 955)."""

from __future__ import annotations

from datetime import UTC, datetime

from squadron.metrology.project_id import ProjectId
from squadron.metrology.review_outcome_models import OutcomeFinding, ReviewOutcomes
from squadron.review.models import Verdict


def outcome_finding(
    number: int = 1, *, reviewers: tuple[str, ...] = ("sonnet",), **fields: object
) -> OutcomeFinding:
    return OutcomeFinding.model_validate(
        {
            "number": number,
            "finding_id": f"F{number:03d}",
            "severity": "CONCERN",
            "category": "bug",
            "title": f"title {number}",
            "reviewers": list(reviewers),
            **fields,
        }
    )


def outcome_record(
    record_id: str,
    *findings: OutcomeFinding,
    project_id: ProjectId,
    template: str = "code",
    recipe: str | None = None,
    day: int = 1,
) -> ReviewOutcomes:
    when = datetime(2026, 1, day, tzinfo=UTC)
    return ReviewOutcomes(
        record_id=record_id,
        project_id=project_id,
        created=when,
        updated=when,
        run_id=record_id,
        pipeline="p6",
        step_name="review",
        iteration=0,
        template=template,
        verdict=Verdict.CONCERNS,
        recipe=recipe,
        recipe_hash="0123456789abcdef" if recipe else None,
        findings=list(findings),
    )
