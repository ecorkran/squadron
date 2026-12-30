"""The ``OutcomeStore`` kept in the metrology store (slice 955, D1)."""

from __future__ import annotations

from collections.abc import Callable, Generator
from contextlib import contextmanager

from squadron.core.file_lock import lock_exclusive_within
from squadron.metrology.errors import MetrologyStoreError
from squadron.metrology.models import RECORD_TYPE_REVIEW_OUTCOMES, MetrologyRecord
from squadron.metrology.project_id import ProjectId
from squadron.metrology.review_outcome_models import ReviewOutcomes
from squadron.metrology.store import MetrologyStore, SchemaVersionError, resolve_store_dir

_SCHEMA_VERSION = 1

#: Not ``*.json``, so no scan of the store takes it for a record.
OUTCOME_LOCK_NAME = "outcomes.flock"
#: The lock is held for one read and one write, so a longer wait means that a holder hangs.
OUTCOME_LOCK_WAIT_S = 5.0


class MetrologyOutcomeStore:
    """Opens the store on each call, so a store that cannot be created fails that call.

    Every write holds the lock on one file in the store's directory (slice 483 D6), so a
    change that another process makes in between is never lost.
    """

    def __init__(self, open_store: Callable[[], MetrologyStore]) -> None:
        self._open_store = open_store

    def save(self, record: ReviewOutcomes) -> None:
        store = self._open_store()
        with _write_lock(store):
            _write(store, record)

    def update(self, record_id: str, change: Callable[[ReviewOutcomes], None]) -> ReviewOutcomes | None:
        store = self._open_store()
        with _write_lock(store):
            record = _read(store, record_id)
            if record is None:
                return None
            change(record)
            _write(store, record)
            return record

    def load(self, record_id: str) -> ReviewOutcomes | None:
        return _read(self._open_store(), record_id)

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
        store = self._open_store()
        with _write_lock(store):
            store.delete_record(record_id)


@contextmanager
def _write_lock(store: MetrologyStore) -> Generator[None]:
    """Hold the lock that every write of an outcome record takes. Not reentrant."""
    path = store.store_dir / OUTCOME_LOCK_NAME
    try:
        lock_file = path.open("a", encoding="utf-8")
    except OSError as exc:
        raise MetrologyStoreError(f"Cannot open the lock file {path}: {exc}") from exc
    with lock_file:
        try:
            lock_exclusive_within(lock_file, OUTCOME_LOCK_WAIT_S)
        except BlockingIOError:
            raise MetrologyStoreError(
                f"Another process kept {path} locked for {OUTCOME_LOCK_WAIT_S:g} seconds"
            ) from None
        except OSError as exc:
            raise MetrologyStoreError(f"Cannot lock {path}: {exc}") from exc
        yield  # closing the file drops the lock


def _write(store: MetrologyStore, record: ReviewOutcomes) -> None:
    envelope = MetrologyRecord(
        schema_version=_SCHEMA_VERSION,
        record_type=RECORD_TYPE_REVIEW_OUTCOMES,
        review_outcomes=record,
    )
    store.write_record(record.record_id, envelope)


def _read(store: MetrologyStore, record_id: str) -> ReviewOutcomes | None:
    try:
        envelope = store.load_record(record_id)
    except FileNotFoundError:
        return None
    except (ValueError, SchemaVersionError) as exc:
        raise MetrologyStoreError(f"Unreadable review outcome record {record_id}: {exc}") from exc
    if envelope.record_type != RECORD_TYPE_REVIEW_OUTCOMES or envelope.review_outcomes is None:
        raise MetrologyStoreError(f"Record {record_id} is not a review outcome record")
    return envelope.review_outcomes


def metrology_outcome_store(cwd: str) -> MetrologyOutcomeStore:
    """The production store: the metrology store configured for *cwd*."""
    return MetrologyOutcomeStore(lambda: MetrologyStore(resolve_store_dir(cwd)))
