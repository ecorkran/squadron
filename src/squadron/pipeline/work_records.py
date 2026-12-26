"""Runs and background reviews together: which store has an id, and a list of both (slice 484).

Both kinds are followed, listed and pruned with the same commands. This module finds and
gathers their records; ``run_outcome.py`` and ``run_listing.py`` build the documents.
"""

from __future__ import annotations

import logging
import socket
from datetime import UTC, datetime
from enum import StrEnum
from pathlib import Path

from squadron.pipeline.background_review import BackgroundReview, BackgroundReviewStore
from squadron.pipeline.executor import ExecutionStatus
from squadron.pipeline.owned_record import RecordKind
from squadron.pipeline.run_listing import RunListing, RunSummary, list_run_summaries
from squadron.pipeline.run_liveness import assess_liveness
from squadron.pipeline.state import StateManager

_logger = logging.getLogger(__name__)


class KindFilter(StrEnum):
    """``--kind`` of ``sq runs list`` and ``sq runs prune``."""

    RUN = RecordKind.RUN.value
    REVIEW = RecordKind.REVIEW.value
    ALL = "all"

    def includes(self, kind: RecordKind) -> bool:
        return self is KindFilter.ALL or self.value == kind.value


def find_store(
    run_id: str, runs: StateManager, reviews: BackgroundReviewStore
) -> StateManager | BackgroundReviewStore:
    """The store that has *run_id*; the run store when neither has, to report ``not_found``."""
    if not runs.has_record(run_id) and reviews.has_record(run_id):
        return reviews
    return runs


def list_work(
    runs: StateManager,
    reviews: BackgroundReviewStore,
    kind: KindFilter,
    *,
    pipeline: str | None,
    include_all: bool,
    project_root: Path | None,
    unrecorded_directory: Path | None,
) -> RunListing:
    """The records of *kind* that ``sq runs list`` shows, newest first (D8).

    The filters are those of ``list_run_summaries()``. No review has a *pipeline*.
    """
    listing = RunListing([], {})
    if kind.includes(RecordKind.RUN):
        listing = list_run_summaries(
            runs,
            pipeline=pipeline,
            include_all=include_all,
            project_root=project_root,
            unrecorded_directory=unrecorded_directory,
        )
    if pipeline is not None or not kind.includes(RecordKind.REVIEW):
        return listing
    scan = reviews.scan()
    for entry in scan.unreadable:
        _logger.warning("skipping the unreadable review record %s: %s", entry.path, entry.reason)
    listed, unplaced = _select_reviews(scan.reviews, include_all, project_root)
    rows = [*listing.rows, *_review_summaries(listed)]
    rows.sort(key=lambda row: row.started_at, reverse=True)
    return RunListing(rows, listing.unavailable, listing.unplaced_runs, unplaced)


def count_reviews(
    reviews: BackgroundReviewStore, *, include_all: bool, project_root: Path | None
) -> int:
    """How many reviews ``list_work()`` would list with the same filters."""
    listed, _ = _select_reviews(reviews.scan().reviews, include_all, project_root)
    return len(listed)


def _select_reviews(
    reviews: list[BackgroundReview], include_all: bool, project_root: Path | None
) -> tuple[list[BackgroundReview], int]:
    """The reviews to list, and how many cannot be told to be of any project."""
    unplaced = 0
    if project_root is not None:
        unplaced = sum(1 for review in reviews if review.project_root is None)
        reviews = [review for review in reviews if review.project_root == str(project_root)]
    completed = ExecutionStatus.COMPLETED.value
    return [review for review in reviews if include_all or review.status != completed], unplaced


def _review_summaries(reviews: list[BackgroundReview]) -> list[RunSummary]:
    now, hostname = datetime.now(UTC), socket.gethostname()
    return [
        RunSummary(
            run_id=review.run_id,
            pipeline=None,
            params=None,
            status=review.status,
            resume=None,
            problem=None,
            started_at=review.started_at,
            working_directory=review.working_directory,
            checkpoint=None,
            liveness=assess_liveness(review, now=now, hostname=hostname),
            project_root=review.project_root,
            log_path=review.log_path,
            review=review,
        )
        for review in reviews
    ]
