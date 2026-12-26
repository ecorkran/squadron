"""The ``review_outcomes`` record: what the author did with each finding (slice 955, D1).

One record per pipeline review with a CONCERN or FAIL finding. It stands alone, copying
what a report needs from each finding, because a single-model review has no
``recipe_review`` record. The ``MetrologyStore`` implementation of ``OutcomeStore`` is in
``review_outcome_store.py``: the store's envelope imports these models.
"""

from __future__ import annotations

import hashlib
import json
from collections.abc import Callable, Sequence
from datetime import datetime
from pathlib import Path
from typing import Protocol

from pydantic import BaseModel

from squadron.metrology.project_id import ProjectId
from squadron.review.models import Severity, Verdict
from squadron.review.outcomes.vocabulary import AuthorOutcome, FixCheck, OutcomeSource

#: Every review outcome record id starts with this.
REVIEW_OUTCOMES_ID_PREFIX = "rout-"
#: Hex characters of the sha256 kept in a record id.
_ID_HASH_CHARS = 24


class FixBase(BaseModel):
    """Where the dispatch answering a review started (D4)."""

    #: ``None`` when HEAD could not be read.
    sha: str | None
    #: No uncommitted work outside the reviews directory.
    clean: bool


class OutcomeFinding(BaseModel):
    """One CONCERN or FAIL finding and what happened to it."""

    #: The finding's label number in the revise prompt.
    number: int
    finding_id: str
    #: The part file of a split review's finding.
    input_file: str | None = None
    severity: Severity
    category: str | None = None
    location: str | None = None
    title: str
    reviewers: list[str]
    outcome: AuthorOutcome = AuthorOutcome.UNANSWERED
    reason: str | None = None
    #: The answer line, kept when the outcome is ``unknown``.
    answer_text: str | None = None
    source: OutcomeSource | None = None
    #: Set for a ``fixed`` answer only.
    fix_check: FixCheck | None = None
    #: The finding was carried from an earlier round of the same run (954 D8); its record
    #: is a copy of the round that raised it, so reports count it apart.
    carried: bool = False


class ReviewOutcomes(BaseModel):
    """The outcomes of one review's findings, updated in place."""

    record_id: str
    project_id: ProjectId
    created: datetime
    updated: datetime
    run_id: str
    pipeline: str
    step_name: str
    iteration: int
    template: str
    verdict: Verdict
    #: Set for a recipe review.
    recipe: str | None = None
    recipe_hash: str | None = None
    #: The saved review file or files, repository-relative; empty when not saved.
    review_files: list[str] = []
    #: ``None`` until a reviser starts answering.
    fix_base: FixBase | None = None
    findings: list[OutcomeFinding]


def outcome_record_id(
    project_id: ProjectId,
    run_id: str,
    step_name: str,
    iteration: int,
    input_files: Sequence[str],
) -> str:
    """One id per review, so a review step that runs again replaces its record."""
    fields = [project_id.value, run_id, step_name, iteration, list(input_files)]
    digest = hashlib.sha256(json.dumps(fields).encode("utf-8")).hexdigest()
    return f"{REVIEW_OUTCOMES_ID_PREFIX}{digest[:_ID_HASH_CHARS]}"


def review_file_key(path: str, cwd: str) -> str:
    """A review file path as records store it: relative to *cwd* when it lies inside."""
    root = Path(cwd).resolve()
    resolved = (root / path).resolve()
    return str(resolved.relative_to(root)) if resolved.is_relative_to(root) else str(resolved)


class OutcomeStore(Protocol):
    """Where review outcome records are kept. Synchronous: async callers use a thread."""

    def save(self, record: ReviewOutcomes) -> None:
        """Write *record*, replacing any record with its id."""
        ...

    def update(self, record_id: str, change: Callable[[ReviewOutcomes], None]) -> ReviewOutcomes | None:
        """Change the record as it is now, with no other write in between, and return it.

        Without a record, returns ``None`` and does not call *change*. When *change*
        raises, nothing is written and the exception propagates.
        """
        ...

    def load(self, record_id: str) -> ReviewOutcomes | None:
        """The record with *record_id*, or ``None``."""
        ...

    def for_review_file(self, project_id: ProjectId, path: str) -> list[ReviewOutcomes]:
        """Every record of the project naming review file *path*, oldest first."""
        ...

    def for_project(self, project_id: ProjectId) -> list[ReviewOutcomes]:
        """Every record of the project, oldest first."""
        ...

    def delete(self, record_id: str) -> None:
        """Remove the record; no error when there is none."""
        ...
