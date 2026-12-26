"""One case for each reason a background review can fail to start (slice 484 D3)."""

from __future__ import annotations

import pytest

from squadron.pipeline.start_failure_kind import StartFailureKind as Kind
from tests.cli.background.failure_cases import Case, run_case
from tests.cli.background.review_failure_cases import REVIEW_CASES
from tests.cli.background.review_project import SLICE, failure_of, start_review
from tests.cli.background.support import ALIAS, Scratch, finish


def _files(scratch: Scratch) -> dict[str, bytes]:
    """The records and logs of the reviews."""
    return {path.name: path.read_bytes() for path in scratch.reviews.records_dir.glob("review-*")}


@pytest.mark.parametrize("case", REVIEW_CASES.values(), ids=REVIEW_CASES)
def test_a_review_that_fails(
    case: Case, review_scratch: Scratch, monkeypatch: pytest.MonkeyPatch
) -> None:
    arguments = ["review", *case.arguments, "--background"]
    if "--model" not in case.arguments:
        arguments += ["--model", ALIAS]
    with monkeypatch.context() as during:  # PATH must be back for the ``ps`` below
        case.arrange(review_scratch, during)
        before = _files(review_scratch)
        result = run_case(case, arguments, review_scratch, during)

    assert (result.code, result.stderr) == (1, "")
    document, failure = result.document, failure_of(result.document)
    assert failure["kind"] == case.kind, failure
    assert case.message in str(failure["message"])
    assert (failure["holder"] is None) is (case.kind is not Kind.REVIEW_RUNNING)
    assert failure["paused_run"] is None
    review = document["review"]
    assert isinstance(review, dict) and review["type"] == case.arguments[0]
    fixed = [document[key] for key in ("kind", "started", "pipeline", "resumed", "pid")]
    assert fixed == ["review", False, None, False, None]
    assert review_scratch.workers() == []
    assert review_scratch.model.requests == 0
    if case.kind is not Kind.START_UNCONFIRMED:
        assert (document["run_id"], document["log_path"]) == (None, None)
        assert _files(review_scratch) == before
        return
    run_id = document["run_id"]
    assert document["log_path"] == str(review_scratch.reviews.records_dir / f"{run_id}.log")
    assert set(_files(review_scratch)) == {f"{run_id}.json", f"{run_id}.log"}


def test_two_starts_for_one_slice_at_the_same_moment(review_scratch: Scratch) -> None:
    review_scratch.model.hold()
    command = ["review", "slice", str(SLICE), "--background", "--model", ALIAS]
    starts = [review_scratch.start_sq(*command) for _ in range(2)]
    results = sorted((finish(start) for start in starts), key=lambda result: result.code)
    assert [result.code for result in results] == [0, 1]
    receipt, refused = (result.document for result in results)
    failure = failure_of(refused)
    assert failure["kind"] == "review_running"
    assert failure["holder"] == {"pid": receipt["pid"], "run_id": receipt["run_id"]}
    assert set(_files(review_scratch)) == {
        f"{receipt['run_id']}{ending}" for ending in (".json", ".log")
    }
    review_scratch.model.release()
    assert review_scratch.wait_for_review(receipt).status == "completed"
    again = start_review(review_scratch, "slice", str(SLICE))
    assert review_scratch.wait_for_review(again).status == "completed"
