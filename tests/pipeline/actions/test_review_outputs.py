"""Tests for the review action's output keys and typed readers."""

from __future__ import annotations

import pytest

from squadron.pipeline.actions import ActionType
from squadron.pipeline.actions.review_outputs import (
    FINDING_INPUT_FILE,
    FINDING_REVIEWERS,
    ReviewOutputKey,
    finding_input_file,
    finding_reviewers,
    latest_review,
    review_file,
    review_input_files,
    unsaved_parts,
)
from squadron.pipeline.models import SKIPPED_KEY, ActionResult


def _result(**outputs: object) -> ActionResult:
    return ActionResult(success=True, action_type=ActionType.REVIEW, outputs=dict(outputs))


def test_single_part_keys_keep_legacy_values() -> None:
    assert ReviewOutputKey.RESPONSE == "response"
    assert ReviewOutputKey.INPUT_FILE == "input_file"
    assert ReviewOutputKey.REVIEW_FILE == "review_file"
    assert FINDING_INPUT_FILE == "input_file"


class TestReviewInputFiles:
    def test_absent(self) -> None:
        assert review_input_files(_result()) == []

    def test_single(self) -> None:
        assert review_input_files(_result(input_file="a.md")) == ["a.md"]

    def test_multi(self) -> None:
        assert review_input_files(_result(input_files=["a.md", "b.md"])) == ["a.md", "b.md"]

    def test_prefers_input_files_over_input_file(self) -> None:
        result = _result(input_file="b.md", input_files=["a.md", "b.md"])
        assert review_input_files(result) == ["a.md", "b.md"]

    @pytest.mark.parametrize(
        "outputs",
        [{"input_files": "a.md"}, {"input_files": ["a.md", 3]}, {"input_file": 3}],
    )
    def test_wrong_shape_raises(self, outputs: dict[str, object]) -> None:
        with pytest.raises(TypeError):
            review_input_files(_result(**outputs))


class TestReviewFile:
    def test_absent(self) -> None:
        assert review_file(_result()) is None

    def test_present(self) -> None:
        assert review_file(_result(review_file="r.md")) == "r.md"

    def test_wrong_shape_raises(self) -> None:
        with pytest.raises(TypeError):
            review_file(_result(review_file=["r.md"]))


class TestUnsavedParts:
    def test_absent(self) -> None:
        assert unsaved_parts(_result()) == []

    def test_present(self) -> None:
        assert unsaved_parts(_result(unsaved_parts=["b.md"])) == ["b.md"]

    @pytest.mark.parametrize("value", ["b.md", [None]])
    def test_wrong_shape_raises(self, value: object) -> None:
        with pytest.raises(TypeError):
            unsaved_parts(_result(unsaved_parts=value))


class TestFindingInputFile:
    def test_absent(self) -> None:
        assert finding_input_file({"summary": "x"}) is None

    def test_present(self) -> None:
        assert finding_input_file({FINDING_INPUT_FILE: "a.md"}) == "a.md"

    def test_wrong_shape_raises(self) -> None:
        with pytest.raises(TypeError):
            finding_input_file({FINDING_INPUT_FILE: 7})


class TestFindingReviewers:
    def test_absent(self) -> None:
        assert finding_reviewers({"summary": "x"}) is None

    @pytest.mark.parametrize("value", [("a", "b"), ["a", "b"]])
    def test_reads_the_written_tuple_and_the_stored_list(self, value: object) -> None:
        assert finding_reviewers({FINDING_REVIEWERS: value}) == ("a", "b")

    @pytest.mark.parametrize("value", ["a", [1], 7])
    def test_wrong_shape_raises(self, value: object) -> None:
        with pytest.raises(TypeError):
            finding_reviewers({FINDING_REVIEWERS: value})


class TestLatestReview:
    def test_the_last_of_several_reviews(self) -> None:
        first, last = _result(review_file="1.md"), _result(review_file="2.md")
        assert latest_review([first, last]) is last

    def test_none_without_a_review(self) -> None:
        dispatch = ActionResult(success=True, action_type=ActionType.DISPATCH, outputs={})
        assert latest_review([]) is None
        assert latest_review([dispatch]) is None

    def test_a_dispatch_after_a_review_does_not_hide_it(self) -> None:
        review = _result(review_file="1.md")
        dispatch = ActionResult(success=True, action_type=ActionType.DISPATCH, outputs={})
        assert latest_review([review, dispatch]) is review


class TestLatestReviewPassesOverSkippedOnes:
    def test_the_review_before_a_skipped_one(self) -> None:
        review = _result(review_file="a.md")
        assert latest_review([review, _result(**{SKIPPED_KEY: True})]) is review

    def test_only_skipped_ones(self) -> None:
        assert latest_review([_result(**{SKIPPED_KEY: "nothing to review"})]) is None
