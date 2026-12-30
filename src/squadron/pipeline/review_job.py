"""What the process of a background review notes in its record, and how the review ended (484 D6).

The review commands say what they saved, posted and failed at. This decides what that makes
of the review. It knows nothing of the terminal.
"""

from __future__ import annotations

import logging
import threading
from collections.abc import Mapping
from dataclasses import dataclass
from enum import StrEnum
from pathlib import Path

from squadron.pipeline.background_review import (
    BackgroundReview,
    PostState,
    ReviewFailure,
    ReviewRecordWriter,
    SavedReview,
)
from squadron.pipeline.executor import ExecutionStatus
from squadron.pipeline.start_failure_kind import StartFailureKind
from squadron.review.models import Verdict

_logger = logging.getLogger(__name__)


class ReviewFailureKind(StrEnum):
    """Why a review failed that had started; it can also be a ``StartFailureKind`` (D3)."""

    NO_VERDICT = "no_verdict"
    NOT_SAVED = "not_saved"
    PROVIDER_ERROR = "provider_error"
    JUDGE_FAILED = "judge_failed"
    POST_FAILED = "post_failed"


type FailureKind = ReviewFailureKind | StartFailureKind


@dataclass(frozen=True)
class _Failure:
    kind: FailureKind | None
    message: str | None  # None leaves the message to end()


class ReviewJob:
    """One background review in the process that runs it, from its start to its end.

    A review has no event loop that lasts as long as it does, so its heartbeat is a thread.
    Like a run's, it shows that the process is there and not that the model answers.
    """

    def __init__(self, writer: ReviewRecordWriter, interval: float) -> None:
        self._writer = writer
        self._interval = interval
        self._stop = threading.Event()
        self._thread = threading.Thread(target=self._beat, name="review-heartbeat", daemon=True)
        self._not_saved: _Failure | None = None
        self._failure: _Failure | None = None
        self._no_verdict: _Failure | None = None
        self._reached_end = False
        self._ended = False

    def start(self) -> None:
        """Begin the heartbeat. The first one follows an interval from now."""
        self._thread.start()

    def saved(self, path: Path, verdict: Verdict, counts: Mapping[str, int]) -> None:
        """A file was written. *path* is absolute."""
        entry = SavedReview(path=str(path), verdict=verdict, counts=dict(counts))
        if verdict is Verdict.UNKNOWN and self._no_verdict is None:
            self._no_verdict = _Failure(
                ReviewFailureKind.NO_VERDICT, f"no verdict could be read from the answer: {path}"
            )

        def add(review: BackgroundReview) -> None:
            review.reviews.append(entry)

        self._writer.change(add)

    def not_saved(self, message: str) -> None:
        """A file could not be written. This counts before any other failure; the first call counts."""
        if self._not_saved is None:
            self._not_saved = _Failure(ReviewFailureKind.NOT_SAVED, message)

    def posted(self) -> None:
        """The post that was asked for was made."""

        def note(review: BackgroundReview) -> None:
            review.post = PostState.POSTED

        self._writer.change(note)

    def failed(self, kind: FailureKind | None, message: str | None) -> None:
        """Something ended the review. Only the first call counts: the rest follow from it.

        Without a *message* the failure gets the one of ``end()``.
        """
        if self._failure is None:
            self._failure = _Failure(kind, message)

    def reached_end(self) -> None:
        """The command came to its last step. Without this, a review is never completed."""
        self._reached_end = True

    def end(self, message: str) -> None:
        """Stop the heartbeat and write how the review ended, once.

        *message* is for a failure that nothing else describes.
        """
        if self._ended:
            return
        self._ended = True
        self._stop.set()
        if self._thread.is_alive():
            self._thread.join()
        failure = self._decide()

        def finish(review: BackgroundReview) -> None:
            if review.post is PostState.PENDING:
                review.post = PostState.NOT_POSTED
            if failure is None:
                review.status = ExecutionStatus.COMPLETED.value
                return
            review.status = ExecutionStatus.FAILED.value
            review.failure = ReviewFailure(
                kind=failure.kind, message=message if failure.message is None else failure.message
            )

        self._writer.change(finish)

    def _decide(self) -> _Failure | None:
        failure = self._not_saved or self._failure or self._no_verdict
        if failure is None and not self._reached_end:
            return _Failure(None, None)
        return failure

    def _beat(self) -> None:
        try:
            while not self._stop.wait(self._interval):
                # A write that fails is logged there and does not raise.
                self._writer.heartbeat()
        except Exception:
            # The review itself goes on: it only turns stale, as a run does.
            _logger.exception("the heartbeat of the review stopped by an unexpected error")
