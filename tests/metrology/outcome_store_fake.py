"""An in-memory ``OutcomeStore`` (slice 955). Copies records, as a real store does."""

from __future__ import annotations

import threading
from collections.abc import Callable

from squadron.metrology.project_id import ProjectId
from squadron.metrology.review_outcome_models import ReviewOutcomes


class FakeOutcomeStore:
    """Raises ``fail_save`` or ``fail_load``, when set, instead of saving or loading."""

    def __init__(
        self, *, fail_save: Exception | None = None, fail_load: Exception | None = None
    ) -> None:
        self.records: dict[str, ReviewOutcomes] = {}
        self.fail_save = fail_save
        self.fail_load = fail_load
        self.write_lock = threading.RLock()
        #: An ``update()`` holds the lock.
        self.updating = False

    def save(self, record: ReviewOutcomes) -> None:
        if self.fail_save is not None:
            raise self.fail_save
        with self.write_lock:
            self.records[record.record_id] = record.model_copy(deep=True)

    def update(self, record_id: str, change: Callable[[ReviewOutcomes], None]) -> ReviewOutcomes | None:
        with self.write_lock:
            record = self.load(record_id)
            if record is None:
                return None
            self.updating = True
            try:
                change(record)
                self.save(record)
            finally:
                self.updating = False
            return record

    def load(self, record_id: str) -> ReviewOutcomes | None:
        if self.fail_load is not None:
            raise self.fail_load
        record = self.records.get(record_id)
        return record.model_copy(deep=True) if record is not None else None

    def for_review_file(self, project_id: ProjectId, path: str) -> list[ReviewOutcomes]:
        return [r for r in self.for_project(project_id) if path in r.review_files]

    def for_project(self, project_id: ProjectId) -> list[ReviewOutcomes]:
        found = [r for r in self.records.values() if r.project_id.value == project_id.value]
        return [r.model_copy(deep=True) for r in sorted(found, key=lambda r: r.created)]

    def delete(self, record_id: str) -> None:
        self.records.pop(record_id, None)
