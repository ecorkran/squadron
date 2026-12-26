"""Tests for how a background review ends and what is noted on the way (484 D6)."""

from __future__ import annotations

import ast
import logging
import threading
import time
from collections.abc import Callable
from pathlib import Path

import pytest

import squadron.pipeline.review_job as review_job
from squadron.pipeline.background_review import (
    BackgroundReview,
    BackgroundReviewStore,
    PostState,
    ReviewRecordWriter,
)
from squadron.pipeline.review_job import ReviewFailureKind, ReviewJob
from squadron.pipeline.start_failure_kind import StartFailureKind
from squadron.review.models import Verdict
from tests.pipeline.review_record_support import NO_FINDINGS, review_record

FILE = Path("/work/app/484-review.slice.example.md")
#: Longer than any test here takes, so no heartbeat comes in between.
NEVER = 3600.0
LOG_TAIL = "the end of the log"

type Act = Callable[[ReviewJob], None]


@pytest.fixture
def store(tmp_path: Path) -> BackgroundReviewStore:
    return BackgroundReviewStore(tmp_path / "records")


def _job(
    store: BackgroundReviewStore, *, post: PostState | None = None, interval: float = NEVER
) -> tuple[str, ReviewJob]:
    record = review_record(store, post=post)
    job = ReviewJob(store.create(record), interval)
    job.start()
    return record.run_id, job


def _save(job: ReviewJob, verdict: Verdict = Verdict.PASS, path: Path = FILE) -> None:
    job.saved(path, verdict, NO_FINDINGS)


def _end(
    store: BackgroundReviewStore, *acts: Act, post: PostState | None = None
) -> tuple[str, str | None, str | None]:
    """Status, kind and message of a review whose command did *acts*."""
    run_id, job = _job(store, post=post)
    for act in acts:
        act(job)
    job.end(LOG_TAIL)
    record = store.load(run_id)
    assert record.post is not PostState.PENDING
    if record.failure is None:
        return record.status, None, None
    return record.status, record.failure.kind, record.failure.message


SAVED: Act = _save
UNKNOWN: Act = lambda job: _save(job, Verdict.UNKNOWN)  # noqa: E731
REACHED: Act = ReviewJob.reached_end
NOT_SAVED: Act = lambda job: job.not_saved("disk full")  # noqa: E731


def failed(kind: ReviewFailureKind | StartFailureKind | None, message: str | None = "why") -> Act:
    return lambda job: job.failed(kind, message)


class TestEnd:
    @pytest.mark.parametrize("verdict", [Verdict.PASS, Verdict.CONCERNS, Verdict.FAIL])
    def test_a_review_with_a_verdict_is_completed(
        self, store: BackgroundReviewStore, verdict: Verdict
    ) -> None:
        def save(job: ReviewJob) -> None:
            _save(job, verdict)

        assert _end(store, save, REACHED) == ("completed", None, None)

    def test_no_verdict(self, store: BackgroundReviewStore) -> None:
        message = f"no verdict could be read from the answer: {FILE}"
        assert _end(store, SAVED, UNKNOWN, REACHED) == ("failed", "no_verdict", message)

    def test_a_recipe_says_itself_why_there_is_no_verdict(self, store: BackgroundReviewStore) -> None:
        stages = failed(ReviewFailureKind.NO_VERDICT, "failed stage reviewer haiku: timeout")
        ended = _end(store, UNKNOWN, stages)
        assert ended == ("failed", "no_verdict", "failed stage reviewer haiku: timeout")

    def test_not_saved_whatever_the_verdict(self, store: BackgroundReviewStore) -> None:
        assert _end(store, NOT_SAVED, REACHED) == ("failed", "not_saved", "disk full")

    def test_a_failure_without_a_text_has_the_one_of_the_end(
        self, store: BackgroundReviewStore
    ) -> None:
        post_failed = failed(ReviewFailureKind.POST_FAILED, None)
        assert _end(store, SAVED, post_failed) == ("failed", "post_failed", LOG_TAIL)

    @pytest.mark.parametrize(
        "kind",
        [
            ReviewFailureKind.PROVIDER_ERROR,
            ReviewFailureKind.JUDGE_FAILED,
            ReviewFailureKind.POST_FAILED,
            StartFailureKind.GIT_FAILED,
            StartFailureKind.NOTHING_TO_REVIEW,
        ],
    )
    def test_a_named_failure(
        self, store: BackgroundReviewStore, kind: ReviewFailureKind | StartFailureKind
    ) -> None:
        assert _end(store, failed(kind)) == ("failed", kind.value, "why")

    def test_anything_else_has_no_kind(self, store: BackgroundReviewStore) -> None:
        assert _end(store) == ("failed", None, LOG_TAIL)
        assert _end(store, failed(None)) == ("failed", None, "why")

    def test_the_end_not_reached_is_never_completed(self, store: BackgroundReviewStore) -> None:
        """Every file so far was saved, and there may have been more."""
        assert _end(store, SAVED, SAVED) == ("failed", None, LOG_TAIL)

    @pytest.mark.parametrize(
        ("acts", "kind"),
        [
            ([NOT_SAVED, failed(ReviewFailureKind.PROVIDER_ERROR)], "not_saved"),
            ([failed(ReviewFailureKind.PROVIDER_ERROR), NOT_SAVED], "not_saved"),
            ([UNKNOWN, NOT_SAVED], "not_saved"),
            ([NOT_SAVED, failed(ReviewFailureKind.POST_FAILED)], "not_saved"),
            ([UNKNOWN, failed(ReviewFailureKind.PROVIDER_ERROR)], "provider_error"),
            ([UNKNOWN, failed(ReviewFailureKind.JUDGE_FAILED)], "judge_failed"),
            ([UNKNOWN, failed(ReviewFailureKind.POST_FAILED)], "post_failed"),
            (
                [failed(ReviewFailureKind.JUDGE_FAILED), failed(ReviewFailureKind.PROVIDER_ERROR)],
                "judge_failed",
            ),
        ],
    )
    def test_two_failures(self, store: BackgroundReviewStore, acts: list[Act], kind: str) -> None:
        status, found, _ = _end(store, *acts, REACHED)
        assert (status, found) == ("failed", kind)


class TestPost:
    @pytest.mark.parametrize(
        ("before", "acts", "after"),
        [
            (None, [SAVED, REACHED], None),
            (PostState.PENDING, [SAVED, ReviewJob.posted, REACHED], PostState.POSTED),
            (PostState.PENDING, [SAVED], PostState.NOT_POSTED),
        ],
    )
    def test_what_becomes_of_it(
        self,
        store: BackgroundReviewStore,
        before: PostState | None,
        acts: list[Act],
        after: PostState | None,
    ) -> None:
        run_id, job = _job(store, post=before)
        for act in acts:
            act(job)
        job.end(LOG_TAIL)
        assert store.load(run_id).post is after

    def test_a_post_is_in_the_record_at_once(self, store: BackgroundReviewStore) -> None:
        run_id, job = _job(store, post=PostState.PENDING)
        assert store.load(run_id).post is PostState.PENDING
        job.posted()
        assert store.load(run_id).post is PostState.POSTED
        job.end("")


def test_a_file_is_in_the_record_at_once(store: BackgroundReviewStore) -> None:
    run_id, job = _job(store)
    job.saved(FILE, Verdict.FAIL, NO_FINDINGS | {"fail": 2})
    (entry,) = store.load(run_id).reviews
    assert (entry.path, entry.verdict, entry.counts["fail"]) == (str(FILE), Verdict.FAIL, 2)
    job.end("")


def test_the_end_is_written_once(store: BackgroundReviewStore) -> None:
    run_id, job = _job(store)
    job.end("first")
    job.failed(ReviewFailureKind.POST_FAILED, "later")
    job.end("second")
    failure = store.load(run_id).failure
    assert failure is not None
    assert (failure.kind, failure.message) == (None, "first")


class TestHeartbeat:
    def test_it_writes_while_files_are_added(self, store: BackgroundReviewStore) -> None:
        run_id, job = _job(store, interval=0.001)
        first = store.load(run_id).heartbeat_at
        for number in range(200):
            _save(job, path=Path(f"/work/{number}.md"))
        job.reached_end()
        job.end("")

        record = store.load(run_id)
        assert [entry.path for entry in record.reviews] == [f"/work/{n}.md" for n in range(200)]
        assert record.status == "completed"
        assert first is not None and record.heartbeat_at is not None
        assert record.heartbeat_at > first

        path = store.records_dir / f"{run_id}.json"
        written = path.stat().st_mtime_ns
        time.sleep(0.05)
        assert path.stat().st_mtime_ns == written
        assert "review-heartbeat" not in {thread.name for thread in threading.enumerate()}

    def test_an_unexpected_error_is_logged_and_the_review_goes_on(
        self, store: BackgroundReviewStore, caplog: pytest.LogCaptureFixture
    ) -> None:
        beaten = threading.Event()

        class Broken(ReviewRecordWriter):
            def heartbeat(self) -> None:
                beaten.set()
                raise RuntimeError("a bug")

        record: BackgroundReview = review_record(store)
        store.create(record)
        job = ReviewJob(Broken(store.records_dir / f"{record.run_id}.json", record), 0.001)
        with caplog.at_level(logging.ERROR):
            job.start()
            assert beaten.wait(5)
            _save(job)
            job.reached_end()
            job.end("")

        assert store.load(record.run_id).status == "completed"
        (entry,) = [r for r in caplog.records if r.name == review_job.__name__]
        assert entry.exc_info is not None


def test_it_knows_nothing_of_the_command_line() -> None:
    tree = ast.parse(Path(review_job.__file__).read_text())
    modules = [node.module or "" for node in ast.walk(tree) if isinstance(node, ast.ImportFrom)]
    modules += [
        name.name for node in ast.walk(tree) if isinstance(node, ast.Import) for name in node.names
    ]
    assert not [m for m in modules if m.startswith(("squadron.cli", "typer", "click", "rich"))]
