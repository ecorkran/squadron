"""The ``review_outcomes`` record and its store (slice 955, D1)."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta
from pathlib import Path

import pytest

from squadron.metrology.project_id import ProjectId, ProjectIdSource
from squadron.metrology.review_outcome_models import (
    FixBase,
    OutcomeFinding,
    ReviewOutcomes,
    outcome_record_id,
)
from squadron.metrology.review_outcome_store import MetrologyOutcomeStore
from squadron.metrology.store import MetrologyStore
from squadron.review.models import Severity, Verdict
from squadron.review.outcomes.vocabulary import AuthorOutcome, FixCheck, OutcomeSource

NOW = datetime(2026, 12, 14, tzinfo=UTC)
PROJECT = ProjectId(value="example.com/a/b", source=ProjectIdSource.REMOTE)
OTHER = ProjectId(value="example.com/a/c", source=ProjectIdSource.REMOTE)
REVIEW_FILE = "project-documents/user/reviews/1-review.code.x.md"


@pytest.fixture
def store(tmp_path: Path) -> MetrologyOutcomeStore:
    return MetrologyOutcomeStore(lambda: MetrologyStore(tmp_path / "store"))


def _finding(number: int, outcome: AuthorOutcome, **extra: object) -> OutcomeFinding:
    return OutcomeFinding.model_validate(
        {
            "number": number,
            "finding_id": f"F00{number}",
            "severity": Severity.CONCERN,
            "title": "t",
            "reviewers": ["a"],
            "outcome": outcome,
            **extra,
        }
    )


def _record(
    record_id: str,
    *,
    created: datetime = NOW,
    project: ProjectId = PROJECT,
    findings: list[OutcomeFinding] | None = None,
) -> ReviewOutcomes:
    return ReviewOutcomes(
        record_id=record_id,
        project_id=project,
        created=created,
        updated=created,
        run_id="run-1",
        pipeline="p6",
        step_name="review",
        iteration=1,
        template="code",
        verdict=Verdict.CONCERNS,
        review_files=[REVIEW_FILE],
        findings=findings or [_finding(1, AuthorOutcome.UNANSWERED)],
    )


def test_round_trip(store: MetrologyOutcomeStore) -> None:
    sources = list(OutcomeSource)
    checks = list(FixCheck)
    findings = [
        _finding(
            i + 1,
            outcome,
            source=sources[i % len(sources)],
            fix_check=checks[i % len(checks)],
            reason="why",
            answer_text="Finding 1: eh",
            location="src/x.py:1",
            category="bug",
            input_file="a.md",
        )
        for i, outcome in enumerate(AuthorOutcome)
    ]
    record = _record("rout-a", findings=findings)
    record.fix_base = FixBase(sha="abc", clean=False)
    record.recipe, record.recipe_hash = "duo", "f" * 64
    store.save(record)
    assert store.load("rout-a") == record


def test_record_id_depends_on_every_field() -> None:
    base = outcome_record_id(PROJECT, "run", "step", 1, ["a.md"])
    assert base.startswith("rout-")
    assert outcome_record_id(PROJECT, "run", "step", 1, ["a.md"]) == base
    others = [
        outcome_record_id(OTHER, "run", "step", 1, ["a.md"]),
        outcome_record_id(PROJECT, "run2", "step", 1, ["a.md"]),
        outcome_record_id(PROJECT, "run", "step2", 1, ["a.md"]),
        outcome_record_id(PROJECT, "run", "step", 2, ["a.md"]),
        outcome_record_id(PROJECT, "run", "step", 1, ["b.md"]),
    ]
    assert len({base, *others}) == len(others) + 1


def test_save_replaces_and_delete_removes(store: MetrologyOutcomeStore) -> None:
    store.save(_record("rout-a"))
    second = _record("rout-a", findings=[_finding(2, AuthorOutcome.WRONG)])
    store.save(second)
    assert store.for_project(PROJECT) == [second]
    store.delete("rout-a")
    store.delete("rout-a")
    assert store.load("rout-a") is None


def test_lookups_are_per_project_and_oldest_first(store: MetrologyOutcomeStore) -> None:
    newer = _record("rout-a", created=NOW + timedelta(minutes=1))
    older = _record("rout-b")
    foreign = _record("rout-c", project=OTHER)
    for record in (newer, older, foreign):
        store.save(record)
    assert store.for_review_file(PROJECT, REVIEW_FILE) == [older, newer]
    assert store.for_review_file(PROJECT, "other.md") == []
    assert store.for_project(PROJECT) == [older, newer]
