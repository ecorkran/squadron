"""Finding the record of an id among runs and background reviews (slice 484)."""

from __future__ import annotations

from pathlib import Path

import pytest

from squadron.pipeline.background_review import BackgroundReviewStore
from squadron.pipeline.state import StateManager
from squadron.pipeline.work_records import find_store
from tests.pipeline.review_record_support import damage, make_completed
from tests.pipeline.run_listing_support import begin


@pytest.fixture
def runs(tmp_path: Path) -> StateManager:
    return StateManager(tmp_path / "runs")


@pytest.fixture
def reviews(tmp_path: Path) -> BackgroundReviewStore:
    return BackgroundReviewStore(tmp_path / "reviews")


class TestFindStore:
    def test_each_id_is_found_in_its_own_store(
        self, runs: StateManager, reviews: BackgroundReviewStore
    ) -> None:
        assert find_store(begin(runs, "steps"), runs, reviews) is runs
        assert find_store(make_completed(reviews), runs, reviews) is reviews

    def test_a_damaged_record_is_still_found(
        self, runs: StateManager, reviews: BackgroundReviewStore
    ) -> None:
        review_id = make_completed(reviews)
        damage(reviews, review_id)
        run_id = begin(runs, "steps")
        (runs.runs_dir / f"{run_id}.json").write_text("{not json")

        assert find_store(review_id, runs, reviews) is reviews
        assert find_store(run_id, runs, reviews) is runs

    @pytest.mark.parametrize("unknown", ["no-such-id", "../reviews/x", ""])
    def test_an_unknown_id_is_left_to_the_run_store(
        self, runs: StateManager, reviews: BackgroundReviewStore, unknown: str
    ) -> None:
        assert find_store(unknown, runs, reviews) is runs
        with pytest.raises(FileNotFoundError):
            runs.load(unknown)
