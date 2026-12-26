"""Finding and setting an outcome in any directory (slice 483 D6)."""

from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pytest

from squadron.metrology.review_outcome_edit import (
    OutcomeRefusedError,
    records_for,
    set_finding_outcome,
)
from squadron.metrology.review_outcome_store import MetrologyOutcomeStore
from squadron.metrology.store import MetrologyStore
from squadron.review.outcomes.vocabulary import AuthorOutcome, OutcomeSource
from tests.metrology.review_outcome_builders import outcome_finding, save_record
from tests.pipeline.actions.review_outcome_support import REVIEW_FILE, project_repo


@pytest.fixture
def repo(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """The project; the current directory is another one."""
    root = tmp_path / "project"
    root.mkdir()
    elsewhere = tmp_path / "elsewhere"
    elsewhere.mkdir()
    monkeypatch.chdir(elsewhere)
    return project_repo(root)


@pytest.fixture
def store(tmp_path: Path) -> MetrologyOutcomeStore:
    return MetrologyOutcomeStore(lambda: MetrologyStore(store_dir=tmp_path / "store"))


def _set(
    store: MetrologyOutcomeStore, repo: Path, number: int, review_file: str = REVIEW_FILE
) -> object:
    return set_finding_outcome(store, repo, review_file, number, AuthorOutcome.WRONG, "because")


def test_no_record_is_an_empty_list_and_a_refusal(store: MetrologyOutcomeStore, repo: Path) -> None:
    assert records_for(store, repo, REVIEW_FILE) == []
    with pytest.raises(OutcomeRefusedError, match="no outcome record for"):
        _set(store, repo, 1)


@pytest.mark.parametrize(
    ("number", "message"), [(7, "has no finding 7"), (2, "reviser's answer \\(intended: by design\\)")]
)
def test_a_refusal_leaves_the_record_unchanged(
    store: MetrologyOutcomeStore, repo: Path, number: int, message: str
) -> None:
    answered = outcome_finding(
        2, outcome=AuthorOutcome.INTENDED, source=OutcomeSource.REVISER, reason="by design"
    )
    save_record(repo, store, "rout-a", 1, outcome_finding(1), answered)
    before = store.load("rout-a")

    with pytest.raises(OutcomeRefusedError, match=message):
        _set(store, repo, number)
    assert store.load("rout-a") == before


@pytest.mark.parametrize("absolute", [False, True])
def test_the_file_is_found_from_another_directory(
    store: MetrologyOutcomeStore, repo: Path, absolute: bool
) -> None:
    save_record(repo, store, "rout-a", 1, outcome_finding(1))
    save_record(repo, store, "rout-b", 2, outcome_finding(1))
    review_file = str(repo / REVIEW_FILE) if absolute else REVIEW_FILE

    finding = _set(store, repo, 1, review_file)

    oldest, newest = records_for(store, repo, review_file)
    assert (oldest.record_id, newest.record_id) == ("rout-a", "rout-b")
    assert newest.findings == [finding]
    assert newest.findings[0].outcome is AuthorOutcome.WRONG
    assert oldest.findings[0].outcome is AuthorOutcome.UNANSWERED


def test_threads_that_set_different_findings_lose_none(
    store: MetrologyOutcomeStore, repo: Path
) -> None:
    numbers = range(1, 6)
    save_record(repo, store, "rout-a", 1, *(outcome_finding(n) for n in numbers))
    with ThreadPoolExecutor(max_workers=5) as pool:
        list(pool.map(lambda n: _set(store, repo, n), numbers))
    (record,) = records_for(store, repo, REVIEW_FILE)
    assert [f.outcome for f in record.findings] == [AuthorOutcome.WRONG] * 5
