"""Finding the record of an id among runs and background reviews (slice 484)."""

from __future__ import annotations

from pathlib import Path

import pytest

from squadron.pipeline.background_review import BackgroundReviewStore
from squadron.pipeline.owned_record import RecordKind
from squadron.pipeline.state import StateManager
from squadron.pipeline.work_records import KindFilter, count_reviews, find_store, list_work
from tests.pipeline.review_record_support import damage, make_completed, make_live, review_record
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


class TestListWork:
    def test_the_filter_covers_every_kind(self) -> None:
        assert [k for k in KindFilter if k.includes(RecordKind.RUN)] == [KindFilter.RUN, KindFilter.ALL]
        assert [k for k in KindFilter if k.includes(RecordKind.REVIEW)] == [
            KindFilter.REVIEW,
            KindFilter.ALL,
        ]
        assert {kind.value for kind in RecordKind} < {kind.value for kind in KindFilter}

    def test_a_list_of_reviews_reads_no_run(
        self, runs: StateManager, reviews: BackgroundReviewStore, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        begin(runs, "steps")
        run_id, _ = make_live(reviews)

        def explode(*_: object, **__: object) -> None:
            raise AssertionError("a run was read")

        monkeypatch.setattr(runs, "list_runs", explode)

        listing = list_work(
            runs,
            reviews,
            KindFilter.REVIEW,
            pipeline=None,
            include_all=True,
            project_root=None,
            unrecorded_directory=None,
        )

        assert [row.run_id for row in listing.rows] == [run_id]

    def test_the_count_is_that_of_the_list(
        self, runs: StateManager, reviews: BackgroundReviewStore
    ) -> None:
        make_completed(reviews)
        make_live(reviews, review_record(reviews, project_root="/work/other"))
        make_live(reviews, review_record(reviews, target="485", project_root=None))

        for include_all in (True, False):
            for root in (None, Path("/work/other")):
                listing = list_work(
                    runs,
                    reviews,
                    KindFilter.ALL,
                    pipeline=None,
                    include_all=include_all,
                    project_root=root,
                    unrecorded_directory=None,
                )
                counted = count_reviews(reviews, include_all=include_all, project_root=root)
                assert counted == len(listing.rows) > 0
