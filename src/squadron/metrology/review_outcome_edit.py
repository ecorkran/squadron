"""Find a review's outcome records, set a finding's outcome, and add the outcomes to a saved
review (slice 955 D5, 483 D6 and D7).

Shared by ``sq review outcome``, ``sq review show`` and the MCP server. The caller
opens the store and names the project's directory; nothing here prints, and nothing here
creates a record.
"""

from __future__ import annotations

from datetime import UTC, datetime
from pathlib import Path

from squadron.metrology.errors import MetrologyIdentityError, MetrologyStoreError
from squadron.metrology.identity import derive_project_id
from squadron.metrology.review_outcome_models import (
    OutcomeFinding,
    OutcomeStore,
    ReviewOutcomes,
    review_file_key,
)
from squadron.review.outcomes.vocabulary import (
    ANSWERABLE_OUTCOMES,
    AuthorOutcome,
    FixCheck,
    OutcomeSource,
)
from squadron.review.saved_review import SavedFinding, SavedReview


class OutcomeRefusedError(Exception):
    """The outcome cannot be set on this review; nothing was written."""


def no_record_message(review_file: str) -> str:
    return (
        f"no outcome record for {review_file}. Records are written for a pipeline "
        "review with a CONCERN or FAIL finding."
    )


def records_for(store: OutcomeStore, directory: Path, review_file: str) -> list[ReviewOutcomes]:
    """The file's records, oldest first. *review_file* is absolute or relative to *directory*.

    Raises:
        MetrologyIdentityError: the project in *directory* has no identity.
        MetrologyStoreError, OSError: the store cannot be read.
    """
    cwd = str(directory)
    return store.for_review_file(derive_project_id(cwd), review_file_key(review_file, cwd))


def set_finding_outcome(
    store: OutcomeStore,
    directory: Path,
    review_file: str,
    number: int,
    outcome: AuthorOutcome,
    reason: str,
) -> OutcomeFinding:
    """Set the outcome of finding *number* on the file's newest record, and return the finding.

    Raises:
        OutcomeRefusedError: no record, no such finding, or the reviser answered it.
        MetrologyIdentityError, MetrologyStoreError, OSError: as :func:`records_for`, and
            when the store cannot be written or stays locked.
    """
    records = records_for(store, directory, review_file)
    if not records:
        raise OutcomeRefusedError(no_record_message(review_file))

    def change(record: ReviewOutcomes) -> None:
        _set_after_run(_settable(record, review_file, number), outcome, reason)
        record.updated = datetime.now(UTC)

    # The newest record is the review the file on disk holds.
    updated = store.update(records[-1].record_id, change)
    if updated is None:
        raise OutcomeRefusedError(no_record_message(review_file))
    return next(finding for finding in updated.findings if finding.number == number)


def with_outcomes(review: SavedReview, store: OutcomeStore, directory: Path) -> SavedReview:
    """*review* with each finding's entry in the file's newest record (483 D7).

    A project without an identity and a store that cannot be read give the reason in
    ``outcomes_error``: the review can be read without them.
    """
    try:
        records = records_for(store, directory, review["review_file"])
    except (MetrologyIdentityError, MetrologyStoreError, OSError) as exc:
        return {**review, "outcomes_error": str(exc)}
    if not records:
        return review
    entries = _entries_of(records[-1], review["source_document"], directory)
    findings: list[SavedFinding] = [
        {**finding, "outcome": _entry_for(finding, entries)} for finding in review["findings"]
    ]
    return {**review, "findings": findings}


def _entries_of(
    record: ReviewOutcomes, source_document: str | None, directory: Path
) -> list[OutcomeFinding]:
    """The entries of one review file: the parts of a split review share a record."""
    if len(record.review_files) < 2:
        return record.findings
    cwd = str(directory)
    source = review_file_key(source_document or "", cwd)
    return [
        entry
        for entry in record.findings
        if entry.input_file is not None and review_file_key(entry.input_file, cwd) == source
    ]


def _entry_for(finding: SavedFinding, entries: list[OutcomeFinding]) -> dict[str, object] | None:
    """The entry with the finding's id and title. Ids start at ``F001`` in every review, so a
    file that a later review has overwritten can share one with an old record."""
    title = _one_spaced(finding["summary"])
    for entry in entries:
        if entry.finding_id == finding["id"] and _one_spaced(entry.title) == title:
            return entry.model_dump(mode="json")
    return None


def _one_spaced(text: str | None) -> str:
    return " ".join((text or "").split())


def _settable(record: ReviewOutcomes, review_file: str, number: int) -> OutcomeFinding:
    finding = next((f for f in record.findings if f.number == number), None)
    if finding is None:
        raise OutcomeRefusedError(f"the newest record for {review_file} has no finding {number}")
    if finding.source is OutcomeSource.REVISER and finding.outcome in ANSWERABLE_OUTCOMES:
        raise OutcomeRefusedError(
            f"finding {number} has the reviser's answer ({finding.outcome.value}: "
            f"{finding.reason}); it is not replaced"
        )
    return finding


def _set_after_run(finding: OutcomeFinding, outcome: AuthorOutcome, reason: str) -> None:
    finding.outcome = outcome
    finding.reason = reason
    finding.answer_text = None
    finding.source = OutcomeSource.AFTER_RUN
    # No round's diff to check a fix against.
    finding.fix_check = FixCheck.NOT_CHECKED if outcome is AuthorOutcome.FIXED else None
