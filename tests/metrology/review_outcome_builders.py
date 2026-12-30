"""Builders of outcome records on a saved review file (slices 955 and 483)."""

from __future__ import annotations

from collections.abc import Sequence
from datetime import UTC, datetime
from pathlib import Path

from squadron.metrology.identity import derive_project_id
from squadron.metrology.review_outcome_models import OutcomeFinding, OutcomeStore, ReviewOutcomes
from squadron.review.models import Severity, Verdict
from tests.pipeline.actions.review_outcome_support import REVIEW_FILE


def outcome_finding(number: int, **fields: object) -> OutcomeFinding:
    return OutcomeFinding.model_validate(
        {
            "number": number,
            "finding_id": f"F{number:03d}",
            "severity": Severity.CONCERN,
            "title": f"title {number}",
            "location": "app.py:1",
            "reviewers": ["sonnet"],
            **fields,
        }
    )


def save_record(
    repo: Path,
    store: OutcomeStore,
    record_id: str,
    day: int,
    *findings: OutcomeFinding,
    review_files: Sequence[str] = (REVIEW_FILE,),
) -> None:
    """Save a record of *repo*'s project, made on *day* of January 2026."""
    when = datetime(2026, 1, day, tzinfo=UTC)
    store.save(
        ReviewOutcomes(
            record_id=record_id,
            project_id=derive_project_id(str(repo)),
            created=when,
            updated=when,
            run_id=record_id,
            pipeline="p6",
            step_name="review",
            iteration=day,
            template="code",
            verdict=Verdict.CONCERNS,
            review_files=list(review_files),
            findings=list(findings),
        )
    )
