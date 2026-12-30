"""Records of background reviews in each state they can be in (slice 484)."""

from __future__ import annotations

import os
import socket
from datetime import UTC, datetime, timedelta
from pathlib import Path

from squadron.pipeline.background_review import (
    BackgroundReview,
    BackgroundReviewStore,
    PostState,
    ReviewFailure,
    ReviewRecordWriter,
    ReviewType,
    SavedReview,
    new_review_id,
)
from squadron.pipeline.executor import ExecutionStatus
from squadron.pipeline.owned_record import RUNNING_STATUS, RunOwner
from squadron.pipeline.run_liveness import STALE_HEARTBEAT_INTERVALS
from squadron.pipeline.run_log import run_log_path
from tests.pipeline.liveness_support import exited_pid

INTERVAL_S = 30
NO_FINDINGS = {"fail": 0, "concern": 0, "note": 0, "pass": 0}


def saved(path: str, verdict: str = "PASS", **counts: int) -> SavedReview:
    return SavedReview(path=path, verdict=verdict, counts=NO_FINDINGS | counts)


def review_record(
    store: BackgroundReviewStore,
    review_type: ReviewType = ReviewType.SLICE,
    target: str = "484",
    *,
    named: bool = True,
    project_root: str | None = "/work/app",
    working_directory: str = "/work/app",
    model: str | None = "opus",
    post: PostState | None = None,
    run_id: str | None = None,
) -> BackgroundReview:
    """A record that this process owns, not written yet."""
    now = datetime.now(UTC)
    run_id = run_id or new_review_id(review_type)
    return BackgroundReview(
        run_id=run_id,
        status=RUNNING_STATUS,
        started_at=now,
        updated_at=now,
        heartbeat_at=now,
        owner=RunOwner.current(INTERVAL_S),
        review_type=review_type,
        target=target,
        named=named,
        model=model,
        working_directory=working_directory,
        project_root=project_root,
        log_path=str(run_log_path(store.records_dir, run_id)),
        post=post,
    )


def make_live(
    store: BackgroundReviewStore, record: BackgroundReview | None = None
) -> tuple[str, ReviewRecordWriter]:
    """Write *record* with its log, owned by this process. Returns its id and its writer."""
    record = record or review_record(store)
    writer = store.create(record)
    Path(record.log_path).write_text("reviewing\n")
    return record.run_id, writer


def make_stale(store: BackgroundReviewStore, record: BackgroundReview | None = None) -> str:
    run_id, writer = make_live(store, record)
    overdue = timedelta(seconds=INTERVAL_S * STALE_HEARTBEAT_INTERVALS + 60)

    def age(review: BackgroundReview) -> None:
        review.heartbeat_at = datetime.now(UTC) - overdue

    writer.change(age)
    return run_id


def make_orphaned(
    store: BackgroundReviewStore, record: BackgroundReview | None = None, *reviews: SavedReview
) -> str:
    run_id, writer = make_live(store, record)
    owner = RunOwner(
        pid=exited_pid(),
        hostname=socket.gethostname(),
        claimed_at=datetime.now(UTC),
        heartbeat_interval_s=INTERVAL_S,
    )

    def lose(review: BackgroundReview) -> None:
        review.owner = owner
        review.reviews = list(reviews)

    writer.change(lose)
    return run_id


def make_completed(
    store: BackgroundReviewStore, record: BackgroundReview | None = None, *reviews: SavedReview
) -> str:
    run_id, writer = make_live(store, record)
    files = list(reviews) or [saved("/work/app/484-review.slice.example.md", "FAIL", fail=1)]

    def complete(review: BackgroundReview) -> None:
        review.status = ExecutionStatus.COMPLETED.value
        review.reviews = files

    writer.change(complete)
    return run_id


def make_failed(
    store: BackgroundReviewStore,
    record: BackgroundReview | None = None,
    *,
    kind: str | None = "no_verdict",
    message: str = "no verdict",
) -> str:
    run_id, writer = make_live(store, record)

    def fail(review: BackgroundReview) -> None:
        review.status = ExecutionStatus.FAILED.value
        review.failure = ReviewFailure(kind=kind, message=message)

    writer.change(fail)
    return run_id


def age_record(store: BackgroundReviewStore, run_id: str, by: timedelta) -> None:
    """Move the last change of a finished review back in time."""
    record = store.load(run_id)
    record.updated_at -= by
    (store.records_dir / f"{run_id}.json").write_text(record.model_dump_json())


def damage(store: BackgroundReviewStore, run_id: str) -> None:
    (store.records_dir / f"{run_id}.json").write_text("{not json")


def make_old(path: Path, seconds: float) -> None:
    then = path.stat().st_mtime - seconds
    os.utime(path, (then, then))
