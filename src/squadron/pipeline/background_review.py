"""The record of a background review, and the directory that holds them (slice 484).

One JSON file and one log per review, in a directory of their own: every reader of the
runs directory takes each JSON file there for a run. Only the process that owns a review
writes its record after it was created, through the ``ReviewRecordWriter`` it got then.
"""

from __future__ import annotations

import json
import logging
import socket
import threading
import time
import uuid
from collections.abc import Callable
from dataclasses import dataclass
from datetime import UTC, datetime
from enum import StrEnum
from pathlib import Path
from typing import cast

from pydantic import BaseModel

from squadron.core.file_lock import lock_exclusive_within
from squadron.pipeline.owned_record import OwnedRecord, RecordKind
from squadron.pipeline.run_liveness import RunLiveness, assess_liveness
from squadron.pipeline.run_log import STRAY_LOG_AGE_S, remove_stray_logs
from squadron.pipeline.state import (
    STATE_READ_ERRORS,
    SchemaVersionError,
    UnreadableRun,
    check_run_id,
    state_file_name,
    unreadable_run,
)
from squadron.review.models import Verdict
from squadron.review.templates import BuiltinReviewTemplate

_logger = logging.getLogger(__name__)

SCHEMA_VERSION = 1

CREATE_LOCK_NAME = "create.flock"
#: The lock is held for one scan and one write, so a longer wait means that a holder hangs.
CREATE_WAIT_S = 2.0

_RECORDS_DIR_UNDER_HOME = Path(".config") / "squadron" / "background-reviews"
_TMP_SUFFIX = ".tmp"

#: A review in one of these keeps others of its target from starting (D4).
_IN_THE_WAY = (RunLiveness.LIVE, RunLiveness.STALE)


class ReviewType(StrEnum):
    """The review commands that can run in the background, by name."""

    SLICE = "slice"
    TASKS = "tasks"
    ARCH = "arch"
    CODE = "code"
    PR = "pr"

    @property
    def template(self) -> BuiltinReviewTemplate:
        """The template that a review of this type reports."""
        if self is ReviewType.PR:
            return BuiltinReviewTemplate.CODE
        return BuiltinReviewTemplate(self.value)


class PostState(StrEnum):
    """Whether a review that was to be posted has been."""

    PENDING = "pending"
    POSTED = "posted"
    NOT_POSTED = "not_posted"


class SavedReview(BaseModel):
    """One file that the review wrote."""

    path: str  # absolute
    verdict: Verdict
    counts: dict[str, int]  # as severity_counts() gives them


class ReviewFailure(BaseModel):
    """Why a review failed."""

    kind: str | None  # None for a failure that has no kind (D6)
    message: str


class BackgroundReview(OwnedRecord):
    """Everything that is recorded about one background review."""

    schema_version: int = SCHEMA_VERSION
    run_id: str
    started_at: datetime
    review_type: ReviewType
    target: str
    named: bool  # whether target is a name, so that two reviews of it write one file (D4)
    model: str | None  # an alias or a recipe; None when nothing named one, or none is called
    working_directory: str
    project_root: str | None  # None when git could not be run
    log_path: str
    reviews: list[SavedReview] = []
    post: PostState | None = None  # None when no post was asked for
    failure: ReviewFailure | None = None

    def same_target(self, other: BackgroundReview) -> bool:
        """Whether both would write the same file (D4)."""
        if not (self.named and other.named) or self.review_type is not other.review_type:
            return False
        if self.review_type is ReviewType.PR:
            # Two checkouts can share a reviews directory. A host ignores case in a name.
            return self.target.casefold() == other.target.casefold()
        return self.target == other.target and self._root == other._root

    @property
    def _root(self) -> str:
        return self.project_root or self.working_directory


def new_review_id(review_type: ReviewType) -> str:
    """An id nobody has used yet: the date, the type and a random part."""
    date = datetime.now(UTC).strftime("%Y%m%d")
    return f"review-{date}-{review_type.value}-{uuid.uuid4().hex[:8]}"


class ReviewRunningError(Exception):
    """A review of the same target is going on, or may be."""

    def __init__(self, review: BackgroundReview, liveness: RunLiveness) -> None:
        super().__init__(f"review {review.run_id} of the same target is {liveness.value}")
        self.review = review
        self.liveness = liveness


@dataclass(frozen=True)
class ReviewScan:
    reviews: list[BackgroundReview]
    unreadable: list[UnreadableRun]


class BackgroundReviewStore:
    """The directory of review records. Only ``create()`` makes it."""

    kind = RecordKind.REVIEW

    def __init__(self, records_dir: Path | None = None) -> None:
        self._records_dir = records_dir or Path.home() / _RECORDS_DIR_UNDER_HOME

    @property
    def records_dir(self) -> Path:
        return self._records_dir

    def has_record(self, run_id: str) -> bool:
        """Whether *run_id* has a record, readable or not."""
        try:
            check_run_id(run_id)
        except ValueError:
            return False  # no record can have it, and no path may be built from it
        return self._path(run_id).exists()

    def load(self, run_id: str) -> BackgroundReview:
        """The record of *run_id*.

        Raises:
            FileNotFoundError: there is none.
            One of ``STATE_READ_ERRORS``: it cannot be read.
        """
        if not self.has_record(run_id):
            raise FileNotFoundError(f"no background review has the id {run_id!r}")
        return _read(self._path(run_id))

    def scan(self) -> ReviewScan:
        """Every record: those that can be read, and the files that cannot."""
        reviews: list[BackgroundReview] = []
        unreadable: list[UnreadableRun] = []
        for path in self._records_dir.glob("*.json"):
            try:
                reviews.append(_read(path))
            except FileNotFoundError:
                continue  # pruned since the directory was read
            except STATE_READ_ERRORS as exc:
                unreadable.append(unreadable_run(path, exc))
        return ReviewScan(reviews, unreadable)

    def create(self, record: BackgroundReview) -> ReviewRecordWriter:
        """Write a new *record* unless a review of its target is going on (D4).

        The check and the write happen under one lock, so of two starts at the same moment
        one is refused. It can wait for that lock.

        Raises:
            ReviewRunningError: there is a live or stale review of the same target.
            BlockingIOError: the lock was held for the whole of ``CREATE_WAIT_S``.
            OSError: the record cannot be written.
        """
        self._records_dir.mkdir(parents=True, exist_ok=True)
        with (self._records_dir / CREATE_LOCK_NAME).open("a", encoding="utf-8") as lock_file:
            lock_exclusive_within(lock_file, CREATE_WAIT_S)
            self._refuse_running(record)
            path = self._path(record.run_id)
            _write_whole(path, record)
            remove_stray_logs(self._records_dir, self.has_record)
            self._remove_stray_temporaries()
        return ReviewRecordWriter(path, record)

    def _path(self, run_id: str) -> Path:
        return self._records_dir / state_file_name(run_id)

    def _refuse_running(self, record: BackgroundReview) -> None:
        scan = self.scan()
        for entry in scan.unreadable:
            # Refusing would stop every background review over one bad file (D4).
            _logger.warning("skipping the unreadable review record %s: %s", entry.path, entry.reason)
        now, hostname = datetime.now(UTC), socket.gethostname()
        for other in scan.reviews:
            if not record.same_target(other):
                continue
            assessment = assess_liveness(other, now=now, hostname=hostname)
            if assessment is not None and assessment.liveness in _IN_THE_WAY:
                raise ReviewRunningError(other, assessment.liveness)

    def _remove_stray_temporaries(self) -> None:
        """Delete each old temporary file: a process was killed while it wrote its record."""
        for path in self._records_dir.glob(f"*{_TMP_SUFFIX}"):
            try:
                if time.time() - path.stat().st_mtime > STRAY_LOG_AGE_S:
                    path.unlink()
            except FileNotFoundError:
                continue  # gone already
            except OSError as exc:
                # Housekeeping of another review's leftovers must not stop the new one.
                _logger.warning("cannot remove the stray file %s: %s", path, exc)


class ReviewRecordWriter:
    """Makes every change to one record after it was created.

    It keeps the record in memory and replaces the file whole, so a write that fails is
    made up for by the next one. One lock covers both, for the threads of its process: the
    review's own and the heartbeat's.
    """

    def __init__(self, path: Path, record: BackgroundReview) -> None:
        self._path = path
        self._record = record
        self._lock = threading.Lock()

    def change(self, function: Callable[[BackgroundReview], None]) -> None:
        """Let *function* change the record, and write it."""
        with self._lock:
            function(self._record)
            self._record.updated_at = datetime.now(UTC)
            self._write()

    def heartbeat(self) -> None:
        """Say that the process is still there. This is no change to the review."""
        with self._lock:
            self._record.heartbeat_at = datetime.now(UTC)
            self._write()

    def _write(self) -> None:
        try:
            _write_whole(self._path, self._record, only_over_existing=True)
        except OSError as exc:
            # A review is not ended because its bookkeeping failed, as with a run.
            _logger.warning("review %s: cannot write its record: %s", self._record.run_id, exc)


def _read(path: Path) -> BackgroundReview:
    raw: object = json.loads(path.read_text(encoding="utf-8"))
    if isinstance(raw, dict):
        version = cast("dict[str, object]", raw).get("schema_version")
        if version != SCHEMA_VERSION:
            raise SchemaVersionError(version)
    return BackgroundReview.model_validate(raw)


def _write_whole(path: Path, record: BackgroundReview, *, only_over_existing: bool = False) -> None:
    """Replace *path* with *record*; with *only_over_existing*, unless it was pruned."""
    temporary = path.with_suffix(_TMP_SUFFIX)
    temporary.write_text(record.model_dump_json(indent=2), encoding="utf-8")
    if only_over_existing and not path.exists():
        temporary.unlink()
        return
    temporary.replace(path)
