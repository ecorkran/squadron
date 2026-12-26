"""How a background review ends, with real processes (slice 484 D4, D6)."""

from __future__ import annotations

import json
import os
import signal
from collections.abc import Generator, Mapping
from contextlib import contextmanager
from pathlib import Path
from typing import cast

import pytest

from squadron.config.keys import RUN_HEARTBEAT_INTERVAL_KEY
from squadron.config.manager import set_config
from squadron.pipeline.background_review import PostState
from squadron.pipeline.run_liveness import STALE_HEARTBEAT_INTERVALS
from squadron.pipeline.run_wait import WAIT_EXIT_CODES, WaitOutcome
from squadron.review.persistence import ARCHIVE_SUBDIR, REVIEWS_DIR
from tests.cli.background.code_host import NUMBER, Behavior, Call, CodeHost
from tests.cli.background.review_project import (
    FAILING,
    SLICE,
    failure_of,
    refused_review,
    saved_reviews,
    start_review,
)
from tests.cli.background.support import PATIENCE_S, Finished, Scratch, wait_for_end, wait_until

SLICE_REVIEW = f"{SLICE}-review.slice.example.md"
TARGET = ("slice", str(SLICE))


def _wait(scratch: Scratch, receipt: Mapping[str, object]) -> Finished:
    """``sq runs wait`` for the review of *receipt*."""
    review_id = str(receipt["run_id"])
    return scratch.run_sq("runs", "wait", review_id, "--json", "--timeout", str(int(PATIENCE_S)))


def _liveness(scratch: Scratch, receipt: Mapping[str, object]) -> object:
    listed = scratch.run_sq("runs", "list", "--kind", "review", "--json")
    entries = cast("list[dict[str, object]]", json.loads(listed.stdout))
    (entry,) = [entry for entry in entries if entry["run_id"] == receipt["run_id"]]
    return entry["liveness"]


def _kill(receipt: Mapping[str, object]) -> None:
    pid = cast("int", receipt["pid"])
    os.kill(pid, signal.SIGKILL)
    wait_for_end(pid)


@contextmanager
def _read_only(directory: Path) -> Generator[None]:
    directory.chmod(0o500)
    try:
        yield
    finally:
        directory.chmod(0o700)


def test_a_fail_verdict_is_a_review_that_completed(review_scratch: Scratch) -> None:
    review_scratch.model.reply = lambda _: FAILING
    waited = _wait(review_scratch, start_review(review_scratch, *TARGET))
    assert (waited.code, waited.document["outcome"]) == (0, "completed")
    (review,) = cast("list[dict[str, object]]", waited.document["reviews"])
    assert review["verdict"] == "FAIL"


def test_a_review_without_a_verdict_failed(review_scratch: Scratch) -> None:
    review_scratch.model.reply = lambda _: "I would rather not say."
    waited = _wait(review_scratch, start_review(review_scratch, *TARGET))
    assert (waited.code, waited.document["outcome"]) == (1, "failed")
    assert failure_of(waited.document)["kind"] == "no_verdict"


def test_a_fail_verdict_that_cannot_be_saved(review_scratch: Scratch) -> None:
    review_scratch.model.reply = lambda _: FAILING
    with _read_only(review_scratch.project / REVIEWS_DIR):
        waited = _wait(review_scratch, start_review(review_scratch, *TARGET))
    assert (waited.code, waited.document["outcome"]) == (1, "failed")
    assert failure_of(waited.document)["kind"] == "not_saved"
    assert waited.document["reviews"] == []


def test_a_worker_killed_while_the_model_answers(review_scratch: Scratch) -> None:
    review_scratch.model.hold()
    lost = start_review(review_scratch, *TARGET)
    review_scratch.model.wait_for_request()
    _kill(lost)
    waited = _wait(review_scratch, lost)
    assert waited.code == WAIT_EXIT_CODES[WaitOutcome.ORPHANED]
    review_scratch.model.release()
    assert _wait(review_scratch, start_review(review_scratch, *TARGET)).code == 0


def test_a_worker_killed_while_it_posts(review_scratch: Scratch, code_host: CodeHost) -> None:
    code_host.set(Call.POST, Behavior.HANG)
    lost = start_review(review_scratch, "pr", str(NUMBER), "--post")
    code_host.wait_for_call(Call.POST)
    _kill(lost)
    (post,) = code_host.writes()
    os.kill(post.pid, signal.SIGKILL)  # the gh that hangs
    assert _wait(review_scratch, lost).document["outcome"] == "orphaned"
    record = review_scratch.reviews.load(str(lost["run_id"]))
    assert record.post is PostState.PENDING
    assert [Path(saved.path).name for saved in record.reviews] == saved_reviews(review_scratch.project)
    assert len(record.reviews) == 1


def test_a_worker_that_stops_and_goes_on_after_its_record_is_pruned(review_scratch: Scratch) -> None:
    interval_s = 1
    set_config(RUN_HEARTBEAT_INTERVAL_KEY, str(interval_s))
    review_scratch.model.hold()
    stopped = start_review(review_scratch, *TARGET)
    stopped_id, pid = str(stopped["run_id"]), cast("int", stopped["pid"])
    review_scratch.model.wait_for_request()
    os.kill(pid, signal.SIGSTOP)
    wait_until(
        lambda: _liveness(review_scratch, stopped) == "stale",
        "the review to be stale",
        PATIENCE_S + interval_s * STALE_HEARTBEAT_INTERVALS,
    )

    failure = failure_of(refused_review(review_scratch, *TARGET))
    assert failure["kind"] == "review_running"
    assert failure["holder"] == {"pid": pid, "run_id": stopped_id}
    assert f"sq runs prune {stopped_id}" in str(failure["message"])

    assert review_scratch.run_sq("runs", "prune", stopped_id, "--yes").code == 0
    second = start_review(review_scratch, *TARGET)
    review_scratch.model.release()
    assert _wait(review_scratch, second).code == 0
    file = review_scratch.project / REVIEWS_DIR / SLICE_REVIEW
    earlier = file.read_bytes()
    os.kill(pid, signal.SIGCONT)
    wait_for_end(pid)
    assert saved_reviews(review_scratch.project) == [SLICE_REVIEW]
    assert (file.parent / ARCHIVE_SUBDIR / SLICE_REVIEW).read_bytes() == earlier
    assert not review_scratch.reviews.has_record(stopped_id)


def test_records_that_cannot_be_read_are_in_nobodys_way(review_scratch: Scratch) -> None:
    review_scratch.model.hold()
    first = start_review(review_scratch, *TARGET)
    review_scratch.model.wait_for_request()
    _kill(first)
    path = review_scratch.reviews.records_dir / f"{first['run_id']}.json"
    path.write_text("{not json")
    review_scratch.model.release()
    second = start_review(review_scratch, *TARGET)
    assert _wait(review_scratch, second).code == 0
    log = Path(str(second["log_path"])).read_text()
    assert f"skipping the unreadable review record {path}" in log


@pytest.fixture(autouse=True)
def _nothing_is_left(review_scratch: Scratch) -> Generator[None]:
    """A test here ends its workers itself; one that is left would be a hang."""
    yield
    assert review_scratch.workers() == []
