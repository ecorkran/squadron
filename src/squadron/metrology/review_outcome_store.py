"""The ``OutcomeStore`` kept in the metrology store (slice 955, D1)."""

from __future__ import annotations

from collections.abc import Callable

from squadron.metrology.errors import MetrologyStoreError
from squadron.metrology.models import RECORD_TYPE_REVIEW_OUTCOMES, MetrologyRecord
from squadron.metrology.project_id import ProjectId
from squadron.metrology.review_outcome_models import ReviewOutcomes
from squadron.metrology.store import MetrologyStore, SchemaVersionError, resolve_store_dir

_SCHEMA_VERSION = 1


class MetrologyOutcomeStore:
    """Opens the store on each call, so a store that cannot be created fails that call."""

    def __init__(self, open_store: Callable[[], MetrologyStore]) -> None:
        self._open_store = open_store

    def save(self, record: ReviewOutcomes) -> None:
        envelope = MetrologyRecord(
            schema_version=_SCHEMA_VERSION,
            record_type=RECORD_TYPE_REVIEW_OUTCOMES,
            review_outcomes=record,
        )
        self._open_store().write_record(record.record_id, envelope)

    def load(self, record_id: str) -> ReviewOutcomes | None:
        try:
            envelope = self._open_store().load_record(record_id)
        except FileNotFoundError:
            return None
        except (ValueError, SchemaVersionError) as exc:
            raise MetrologyStoreError(f"Unreadable review outcome record {record_id}: {exc}") from exc
        if envelope.record_type != RECORD_TYPE_REVIEW_OUTCOMES or envelope.review_outcomes is None:
            raise MetrologyStoreError(f"Record {record_id} is not a review outcome record")
        return envelope.review_outcomes

    def for_review_file(self, project_id: ProjectId, path: str) -> list[ReviewOutcomes]:
        return [r for r in self.for_project(project_id) if path in r.review_files]

    def for_project(self, project_id: ProjectId) -> list[ReviewOutcomes]:
        found = [
            envelope.review_outcomes
            for _, envelope in self._open_store().iter_records()
            if envelope.record_type == RECORD_TYPE_REVIEW_OUTCOMES
            and envelope.review_outcomes is not None
            and envelope.review_outcomes.project_id.value == project_id.value
        ]
        return sorted(found, key=lambda record: record.created)

    def delete(self, record_id: str) -> None:
        self._open_store().delete_record(record_id)


def metrology_outcome_store(cwd: str) -> MetrologyOutcomeStore:
    """The production store: the metrology store configured for *cwd*."""
    return MetrologyOutcomeStore(lambda: MetrologyStore(resolve_store_dir(cwd)))
