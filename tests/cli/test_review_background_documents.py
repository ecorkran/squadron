"""``sq review tasks`` and ``sq review arch`` with ``--background`` (slice 484)."""

from __future__ import annotations

from pathlib import Path

from squadron.pipeline.background_review import BackgroundReview
from squadron.review.persistence import REVIEWS_DIR
from tests.cli.background.review_project import (
    GATED_SLICE,
    PASSING,
    SLICE,
    SPLIT_SLICE,
    design_file,
    failure_of,
    refused_review,
    saved_reviews,
    start_review,
    task_files,
    unnamed_file,
    without_times,
)
from tests.cli.background.support import ALIAS, CfMode, HttpError, Scratch


def _saved(record: BackgroundReview) -> list[tuple[str, str]]:
    """The names of the files of *record*, with their verdicts."""
    return [(Path(saved.path).name, saved.verdict) for saved in record.reviews]


# --- a task file -------------------------------------------------------------


def test_a_task_file_by_slice_number(review_scratch: Scratch) -> None:
    file = review_scratch.project / REVIEWS_DIR / f"{SLICE}-review.tasks.example.md"
    assert review_scratch.run_sq("review", "tasks", str(SLICE), "--model", ALIAS).code == 0
    in_the_foreground = without_times(file)
    file.unlink()
    receipt = start_review(review_scratch, "tasks", str(SLICE))
    assert receipt["review"] == {"type": "tasks", "target": str(SLICE)}
    record = review_scratch.wait_for_review(receipt)
    assert (record.status, record.named, record.model) == ("completed", True, ALIAS)
    assert [saved.path for saved in record.reviews] == [str(file)]
    assert without_times(file) == in_the_foreground


def test_a_task_file_that_merges_needs_no_model(review_scratch: Scratch) -> None:
    receipt = start_review(review_scratch, "tasks", str(GATED_SLICE))
    record = review_scratch.wait_for_review(receipt)
    assert (record.status, record.failure, record.model) == ("completed", None, None)
    assert _saved(record) == [(f"{GATED_SLICE}-review.tasks.example.md", "FAIL")]
    assert review_scratch.model.requests == 0


def test_a_task_file_by_its_path_without_context_forge(review_scratch: Scratch) -> None:
    review_scratch.cf.set(CfMode.FAIL)
    (path,) = task_files(SLICE)
    receipt = start_review(review_scratch, "tasks", path, "--against", design_file(SLICE))
    assert receipt["review"] == {"type": "tasks", "target": path}
    record = review_scratch.wait_for_review(receipt)
    assert (record.status, record.named) == ("completed", False)
    assert [saved.path for saved in record.reviews] == [str(unnamed_file(receipt))]
    assert saved_reviews(review_scratch.project) == []


def test_a_task_file_by_the_path_of_a_slice(review_scratch: Scratch) -> None:
    refused = refused_review(review_scratch, "tasks", task_files(SLICE)[0])
    assert failure_of(refused)["kind"] == "missing_parameter"
    assert refused["review"] == {"type": "tasks", "target": str(SLICE)}


def test_split_task_files_are_one_review(review_scratch: Scratch) -> None:
    record = review_scratch.wait_for_review(start_review(review_scratch, "tasks", str(SPLIT_SLICE)))
    assert (record.status, review_scratch.model.requests) == ("completed", 2)
    names = [f"{SPLIT_SLICE}-review.tasks.example.part-{part}.md" for part in (1, 2)]
    assert [name for name, _ in _saved(record)] == names
    assert len(review_scratch.reviews.scan().reviews) == 1


def test_the_model_fails_on_the_second_task_file(review_scratch: Scratch) -> None:
    review_scratch.model.reply = lambda asked: PASSING if asked.number == 1 else HttpError()
    record = review_scratch.wait_for_review(start_review(review_scratch, "tasks", str(SPLIT_SLICE)))
    assert record.status == "failed" and record.failure is not None
    assert record.failure.kind == "provider_error"
    assert [name for name, _ in _saved(record)] == [f"{SPLIT_SLICE}-review.tasks.example.part-1.md"]
