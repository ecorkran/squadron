"""The ``review_outcomes`` record and its store (slice 955, D1)."""

from __future__ import annotations

import subprocess
import sys
from collections.abc import Callable
from datetime import UTC, datetime, timedelta
from pathlib import Path

import pytest

from squadron.core.file_lock import lock_exclusive_nowait
from squadron.metrology import review_outcome_store
from squadron.metrology.errors import MetrologyStoreError
from squadron.metrology.project_id import ProjectId, ProjectIdSource
from squadron.metrology.review_outcome_models import (
    FixBase,
    OutcomeFinding,
    ReviewOutcomes,
    outcome_record_id,
)
from squadron.metrology.review_outcome_store import OUTCOME_LOCK_NAME, MetrologyOutcomeStore
from squadron.metrology.store import MetrologyStore
from squadron.review.models import Severity, Verdict
from squadron.review.outcomes.vocabulary import AuthorOutcome, FixCheck, OutcomeSource

NOW = datetime(2026, 12, 14, tzinfo=UTC)
PROJECT = ProjectId(value="example.com/a/b", source=ProjectIdSource.REMOTE)
OTHER = ProjectId(value="example.com/a/c", source=ProjectIdSource.REMOTE)
REVIEW_FILE = "project-documents/user/reviews/1-review.code.x.md"


@pytest.fixture
def store(tmp_path: Path) -> MetrologyOutcomeStore:
    return MetrologyOutcomeStore(lambda: MetrologyStore(tmp_path / "store"))


def _finding(number: int, outcome: AuthorOutcome, **extra: object) -> OutcomeFinding:
    return OutcomeFinding.model_validate(
        {
            "number": number,
            "finding_id": f"F00{number}",
            "severity": Severity.CONCERN,
            "title": "t",
            "reviewers": ["a"],
            "outcome": outcome,
            **extra,
        }
    )


def _record(
    record_id: str,
    *,
    created: datetime = NOW,
    project: ProjectId = PROJECT,
    findings: list[OutcomeFinding] | None = None,
) -> ReviewOutcomes:
    return ReviewOutcomes(
        record_id=record_id,
        project_id=project,
        created=created,
        updated=created,
        run_id="run-1",
        pipeline="p6",
        step_name="review",
        iteration=1,
        template="code",
        verdict=Verdict.CONCERNS,
        review_files=[REVIEW_FILE],
        findings=findings or [_finding(1, AuthorOutcome.UNANSWERED)],
    )


def test_round_trip(store: MetrologyOutcomeStore) -> None:
    sources = list(OutcomeSource)
    checks = list(FixCheck)
    findings = [
        _finding(
            i + 1,
            outcome,
            source=sources[i % len(sources)],
            fix_check=checks[i % len(checks)],
            reason="why",
            answer_text="Finding 1: eh",
            location="src/x.py:1",
            category="bug",
            input_file="a.md",
        )
        for i, outcome in enumerate(AuthorOutcome)
    ]
    record = _record("rout-a", findings=findings)
    record.fix_base = FixBase(sha="abc", clean=False)
    record.recipe, record.recipe_hash = "duo", "f" * 64
    store.save(record)
    assert store.load("rout-a") == record


def test_record_id_depends_on_every_field() -> None:
    base = outcome_record_id(PROJECT, "run", "step", 1, ["a.md"])
    assert base.startswith("rout-")
    assert outcome_record_id(PROJECT, "run", "step", 1, ["a.md"]) == base
    others = [
        outcome_record_id(OTHER, "run", "step", 1, ["a.md"]),
        outcome_record_id(PROJECT, "run2", "step", 1, ["a.md"]),
        outcome_record_id(PROJECT, "run", "step2", 1, ["a.md"]),
        outcome_record_id(PROJECT, "run", "step", 2, ["a.md"]),
        outcome_record_id(PROJECT, "run", "step", 1, ["b.md"]),
    ]
    assert len({base, *others}) == len(others) + 1


def test_save_replaces_and_delete_removes(store: MetrologyOutcomeStore) -> None:
    store.save(_record("rout-a"))
    second = _record("rout-a", findings=[_finding(2, AuthorOutcome.WRONG)])
    store.save(second)
    assert store.for_project(PROJECT) == [second]
    store.delete("rout-a")
    store.delete("rout-a")
    assert store.load("rout-a") is None


def test_lookups_are_per_project_and_oldest_first(store: MetrologyOutcomeStore) -> None:
    newer = _record("rout-a", created=NOW + timedelta(minutes=1))
    older = _record("rout-b")
    foreign = _record("rout-c", project=OTHER)
    for record in (newer, older, foreign):
        store.save(record)
    assert store.for_review_file(PROJECT, REVIEW_FILE) == [older, newer]
    assert store.for_review_file(PROJECT, "other.md") == []
    assert store.for_project(PROJECT) == [older, newer]


# --- writes under the lock (slice 483 D6) ---


def _answer_wrong(record: ReviewOutcomes) -> None:
    record.findings[0].outcome = AuthorOutcome.WRONG


def test_update_changes_the_record_and_returns_it(store: MetrologyOutcomeStore) -> None:
    store.save(_record("rout-a"))

    updated = store.update("rout-a", _answer_wrong)

    assert updated is not None and updated.findings[0].outcome is AuthorOutcome.WRONG
    assert store.load("rout-a") == updated


def test_update_without_a_record_changes_nothing(store: MetrologyOutcomeStore) -> None:
    called: list[ReviewOutcomes] = []

    assert store.update("rout-gone", called.append) is None
    assert (called, store.load("rout-gone")) == ([], None)


def test_a_change_that_raises_leaves_the_file_as_it_was(
    store: MetrologyOutcomeStore, tmp_path: Path
) -> None:
    store.save(_record("rout-a"))
    path = tmp_path / "store" / "rout-a.json"
    before = path.read_bytes()

    def refuse(record: ReviewOutcomes) -> None:
        _answer_wrong(record)
        raise LookupError("refused")

    with pytest.raises(LookupError, match="refused"):
        store.update("rout-a", refuse)

    assert path.read_bytes() == before
    assert store.update("rout-a", _answer_wrong) is not None  # the lock is free again


_APPEND_TWENTY = """
import sys
from pathlib import Path
from squadron.metrology.review_outcome_store import MetrologyOutcomeStore
from squadron.metrology.store import MetrologyStore

store = MetrologyOutcomeStore(lambda: MetrologyStore(Path(sys.argv[1])))
for n in range(20):
    def add(record):
        record.review_files.append(f"{sys.argv[2]}-{n}")
    assert store.update("rout-a", add) is not None
"""


def test_two_processes_that_update_one_record_lose_nothing(
    store: MetrologyOutcomeStore, tmp_path: Path
) -> None:
    store.save(_record("rout-a"))
    processes = [
        subprocess.Popen([sys.executable, "-c", _APPEND_TWENTY, str(tmp_path / "store"), name])
        for name in ("a", "b")
    ]
    assert [process.wait(timeout=60) for process in processes] == [0, 0]

    record = store.load("rout-a")
    assert record is not None
    expected = {f"{name}-{n}" for name in ("a", "b") for n in range(20)}
    assert set(record.review_files) == {REVIEW_FILE, *expected}
    assert len(record.review_files) == 41


@pytest.mark.parametrize(
    "write",
    [
        lambda store: store.update("rout-a", _answer_wrong),
        lambda store: store.save(_record("rout-a")),
        lambda store: store.delete("rout-a"),
    ],
    ids=["update", "save", "delete"],
)
def test_a_lock_that_stays_held_fails_the_write(
    store: MetrologyOutcomeStore,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    write: Callable[[MetrologyOutcomeStore], object],
) -> None:
    store.save(_record("rout-a"))
    path = tmp_path / "store" / "rout-a.json"
    before = path.read_bytes()
    monkeypatch.setattr(review_outcome_store, "OUTCOME_LOCK_WAIT_S", 0.1)
    lock_path = tmp_path / "store" / OUTCOME_LOCK_NAME

    with lock_path.open("a") as holder:
        lock_exclusive_nowait(holder)
        with pytest.raises(MetrologyStoreError, match=OUTCOME_LOCK_NAME):
            write(store)
        assert store.load("rout-a") is not None  # reading needs no lock

    assert path.read_bytes() == before


def test_the_lock_file_is_not_taken_for_a_record(
    store: MetrologyOutcomeStore, tmp_path: Path, caplog: pytest.LogCaptureFixture
) -> None:
    store.save(_record("rout-a"))

    assert (tmp_path / "store" / OUTCOME_LOCK_NAME).exists()
    assert [record.record_id for record in store.for_project(PROJECT)] == ["rout-a"]
    assert caplog.records == []
