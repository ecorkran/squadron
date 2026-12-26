"""The record of a background review and its store (slice 484 D4)."""

from __future__ import annotations

import json
import logging
import subprocess
import sys
import time
from collections.abc import Callable
from datetime import datetime
from pathlib import Path

import pytest

from squadron.core.file_lock import lock_exclusive_nowait
from squadron.pipeline import background_review
from squadron.pipeline.background_review import (
    CREATE_LOCK_NAME,
    BackgroundReview,
    BackgroundReviewStore,
    PostState,
    ReviewFailure,
    ReviewRunningError,
    ReviewType,
    new_review_id,
)
from squadron.pipeline.run_liveness import RunLiveness
from squadron.pipeline.run_log import STRAY_LOG_AGE_S
from squadron.pipeline.state import STATE_READ_ERRORS, SchemaVersionError, check_run_id
from tests.pipeline.review_record_support import (
    damage,
    make_completed,
    make_failed,
    make_live,
    make_old,
    make_orphaned,
    make_stale,
    review_record,
    saved,
)

ROUNDS = 20


@pytest.fixture
def store(tmp_path: Path) -> BackgroundReviewStore:
    return BackgroundReviewStore(tmp_path / "background-reviews")


class TestRecord:
    @pytest.mark.parametrize("review_type", ReviewType)
    def test_ids_are_valid_and_differ(self, review_type: ReviewType) -> None:
        first, second = new_review_id(review_type), new_review_id(review_type)
        check_run_id(first)
        assert first != second
        assert f"-{review_type}-" in first and first.startswith("review-")

    def test_the_template_of_each_type(self) -> None:
        assert {kind.value: kind.template.value for kind in ReviewType} == {
            "slice": "slice",
            "tasks": "tasks",
            "arch": "arch",
            "code": "code",
            "pr": "code",
        }

    def test_every_field_round_trips(self, store: BackgroundReviewStore) -> None:
        record = review_record(store, ReviewType.PR, "github.com/o/r#7", post=PostState.PENDING)
        record.reviews = [saved("/r/pr-7-review.code.md", "FAIL", fail=2)]
        record.failure = ReviewFailure(kind=None, message="[red]odd[/red]")
        store.create(record)
        assert store.load(record.run_id) == record
        written = json.loads((store.records_dir / f"{record.run_id}.json").read_text())
        assert set(written) == set(BackgroundReview.model_fields)
        assert all(value is not None for key, value in written.items() if key != "progress_at")


class TestReading:
    def test_reading_never_creates_the_directory(self, store: BackgroundReviewStore) -> None:
        assert store.scan().reviews == store.scan().unreadable == []
        assert not store.has_record("review-1")
        with pytest.raises(FileNotFoundError):
            store.load("review-1")
        assert not store.records_dir.exists()

    def test_the_default_directory(self) -> None:
        records = BackgroundReviewStore().records_dir
        assert records == Path.home() / ".config" / "squadron" / "background-reviews"

    def test_an_id_that_is_a_path_has_no_record(self, store: BackgroundReviewStore) -> None:
        make_live(store)
        (store.records_dir.parent / "outside.json").write_text("{}")
        assert not store.has_record("../outside")
        with pytest.raises(FileNotFoundError):
            store.load("../outside")

    @pytest.mark.parametrize("text", ["{not json", "[]", '{"schema_version": 1}'])
    def test_a_damaged_record(self, store: BackgroundReviewStore, text: str) -> None:
        good, bad = make_completed(store), make_completed(store)
        (store.records_dir / f"{bad}.json").write_text(text)
        with pytest.raises(STATE_READ_ERRORS):
            store.load(bad)
        scan = store.scan()
        assert [review.run_id for review in scan.reviews] == [good]
        assert [(entry.run_id, entry.unsupported_schema) for entry in scan.unreadable] == [(bad, False)]

    def test_a_newer_version(self, store: BackgroundReviewStore) -> None:
        run_id = make_completed(store)
        path = store.records_dir / f"{run_id}.json"
        path.write_text(json.dumps(json.loads(path.read_text()) | {"schema_version": 2}))
        with pytest.raises(SchemaVersionError):
            store.load(run_id)
        assert store.scan().unreadable[0].unsupported_schema


class TestOneReviewPerTarget:
    @pytest.mark.parametrize(
        "make, liveness",
        [
            (lambda store: make_live(store)[0], RunLiveness.LIVE),
            (make_stale, RunLiveness.STALE),
        ],
        ids=["live", "stale"],
    )
    def test_refused(
        self,
        store: BackgroundReviewStore,
        make: Callable[[BackgroundReviewStore], str],
        liveness: RunLiveness,
    ) -> None:
        running = make(store)
        record = review_record(store)
        with pytest.raises(ReviewRunningError) as refused:
            store.create(record)
        assert (refused.value.review.run_id, refused.value.liveness) == (running, liveness)
        assert not store.has_record(record.run_id)

    @pytest.mark.parametrize("make", [make_orphaned, make_completed, make_failed])
    def test_a_review_that_is_over_is_not_in_the_way(
        self, store: BackgroundReviewStore, make: Callable[[BackgroundReviewStore], str]
    ) -> None:
        make(store)
        store.create(review_record(store))

    @pytest.mark.parametrize(
        "other",
        [
            {"project_root": "/work/other"},
            {"project_root": "/work/app-worktree", "working_directory": "/work/app"},
            {"review_type": ReviewType.TASKS},
            {"target": "485"},
            {"named": False},
        ],
        ids=["project", "worktree", "type", "target", "unnamed"],
    )
    def test_another_target(self, store: BackgroundReviewStore, other: dict[str, object]) -> None:
        make_live(store)
        store.create(review_record(store, **other))  # type: ignore[arg-type]

    def test_an_unnamed_review_is_in_nobodys_way(self, store: BackgroundReviewStore) -> None:
        for _ in range(2):
            make_live(store, review_record(store, ReviewType.CODE, "main", named=False))

    def test_without_a_root_the_directory_counts(self, store: BackgroundReviewStore) -> None:
        make_live(store, review_record(store, project_root=None))
        store.create(review_record(store, project_root=None, working_directory="/work/other"))
        with pytest.raises(ReviewRunningError):
            store.create(review_record(store, project_root=None))

    def test_one_pull_request_from_two_checkouts(self, store: BackgroundReviewStore) -> None:
        make_live(store, review_record(store, ReviewType.PR, "github.com/Owner/Repo#7"))
        elsewhere = {"project_root": "/work/clone", "working_directory": "/work/clone"}
        for target in ("github.com/Owner/Repo#7", "github.com/owner/repo#7"):
            with pytest.raises(ReviewRunningError):
                store.create(review_record(store, ReviewType.PR, target, **elsewhere))
        store.create(review_record(store, ReviewType.PR, "github.com/owner/repo#70", **elsewhere))

    def test_an_unreadable_record_is_skipped_with_a_warning(
        self, store: BackgroundReviewStore, caplog: pytest.LogCaptureFixture
    ) -> None:
        run_id, _ = make_live(store)
        damage(store, run_id)
        with caplog.at_level(logging.WARNING, background_review.__name__):
            store.create(review_record(store))
        assert run_id in caplog.text


#: Creates a review of each target named on stdin, and stays alive as its owner.
CREATOR = """
import sys
from pathlib import Path
from squadron.pipeline.background_review import BackgroundReviewStore, ReviewRunningError
from tests.pipeline.review_record_support import review_record

store = BackgroundReviewStore(Path(sys.argv[1]))
print("up", flush=True)
for line in sys.stdin:
    try:
        store.create(review_record(store, target=line.strip()))
        print("created", flush=True)
    except ReviewRunningError:
        print("refused", flush=True)
"""


def test_of_two_processes_that_create_at_once_one_succeeds(store: BackgroundReviewStore) -> None:
    creators = [
        subprocess.Popen(
            [sys.executable, "-c", CREATOR, str(store.records_dir)],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            text=True,
            cwd=Path(__file__).parents[2],
        )
        for _ in range(2)
    ]
    try:
        for creator in creators:
            assert creator.stdout is not None and creator.stdout.readline() == "up\n"
        for number in range(ROUNDS):
            for creator in creators:
                assert creator.stdin is not None
                creator.stdin.write(f"{number}\n")
                creator.stdin.flush()
            answers = [c.stdout.readline().strip() for c in creators if c.stdout is not None]
            assert sorted(answers) == ["created", "refused"]
    finally:
        for creator in creators:
            creator.kill()
            creator.communicate()
    assert len(store.scan().reviews) == ROUNDS


def test_a_held_lock_ends_the_start(
    store: BackgroundReviewStore, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(background_review, "CREATE_WAIT_S", 0.2)
    store.records_dir.mkdir()
    with (store.records_dir / CREATE_LOCK_NAME).open("a") as holder:
        lock_exclusive_nowait(holder)
        started = time.monotonic()
        with pytest.raises(BlockingIOError):
            store.create(review_record(store))
    assert time.monotonic() - started >= 0.2
    assert store.scan().reviews == []


class TestWriter:
    def test_a_heartbeat_is_no_change(self, store: BackgroundReviewStore) -> None:
        run_id, writer = make_live(store)
        before = store.load(run_id)
        writer.heartbeat()
        after = store.load(run_id)
        assert before.heartbeat_at is not None and after.heartbeat_at is not None
        assert after.heartbeat_at > before.heartbeat_at
        assert after.updated_at == before.updated_at

    def test_a_missed_change_comes_with_the_next_write(
        self,
        store: BackgroundReviewStore,
        monkeypatch: pytest.MonkeyPatch,
        caplog: pytest.LogCaptureFixture,
    ) -> None:
        run_id, writer = make_live(store)
        file = saved("/r/one.md")

        def refuse(*_: object, **__: object) -> None:
            raise OSError("disk full")

        with monkeypatch.context() as full, caplog.at_level(logging.WARNING):
            full.setattr(background_review, "_write_whole", refuse)
            writer.change(lambda review: review.reviews.append(file))
        assert "disk full" in caplog.text
        assert store.load(run_id).reviews == []
        writer.heartbeat()
        assert store.load(run_id).reviews == [file]

    def test_a_pruned_record_does_not_come_back(self, store: BackgroundReviewStore) -> None:
        run_id, writer = make_live(store)
        (store.records_dir / f"{run_id}.json").unlink()
        writer.heartbeat()
        writer.change(lambda review: setattr(review, "model", "x"))
        assert not store.has_record(run_id)
        assert list(store.records_dir.glob("*.tmp")) == []

    def test_a_change_moves_updated_at(self, store: BackgroundReviewStore) -> None:
        run_id, writer = make_live(store)
        before: datetime = store.load(run_id).updated_at
        writer.change(lambda _: None)
        assert store.load(run_id).updated_at > before


def test_what_killed_processes_left_is_removed(store: BackgroundReviewStore) -> None:
    finished = make_completed(store)
    names = [f"{age}{suffix}" for age in ("old", "recent") for suffix in (".log", ".tmp")]
    for name in names:
        (store.records_dir / name).write_text("x")
    for name in ("old.log", "old.tmp", f"{finished}.log"):
        make_old(store.records_dir / name, STRAY_LOG_AGE_S + 60)

    store.create(review_record(store))

    left = {path.name for path in store.records_dir.iterdir()}
    assert not {"old.log", "old.tmp"} & left
    assert {"recent.log", "recent.tmp", f"{finished}.log"} <= left
