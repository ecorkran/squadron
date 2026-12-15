"""Where a revise dispatch starts, and what the reviser answered (955 D3, D4)."""

from __future__ import annotations

import logging
from pathlib import Path

import pytest

from squadron.metrology.errors import MetrologyIdentityError, MetrologyStoreError
from squadron.metrology.review_outcome_models import FixBase, ReviewOutcomes
from squadron.pipeline.actions.review_outcomes import (
    OUTCOME_RECORD_KEY,
    open_outcomes,
    start_answer,
)
from squadron.pipeline.head_stamp import read_head
from squadron.pipeline.models import ActionResult
from tests.metrology.outcome_store_fake import FakeOutcomeStore
from tests.pipeline.actions.review_outcome_support import (
    REVIEW_FILE,
    action_context,
    finding,
    project_repo,
    review_of,
)

_LOGGER = "squadron.pipeline.actions.review_outcomes"

_ERRORS = [MetrologyStoreError("broken"), MetrologyIdentityError("none"), OSError("disk")]


@pytest.fixture
def repo(tmp_path: Path) -> Path:
    return project_repo(tmp_path)


async def _opened(repo: Path, store: FakeOutcomeStore) -> ActionResult:
    """A review with one gating finding, and its record in *store*."""
    review = review_of(finding(location="app.py:1"), input_files=["app.py"])
    await open_outcomes(action_context(repo, store), review, None, "sonnet")
    return review


def _only(store: FakeOutcomeStore) -> ReviewOutcomes:
    (record,) = store.records.values()
    return record


def _warnings(caplog: pytest.LogCaptureFixture) -> list[str]:
    return [r.getMessage() for r in caplog.records if r.levelno == logging.WARNING]


async def _start(repo: Path, store: FakeOutcomeStore, review: ActionResult) -> None:
    await start_answer(action_context(repo, store), review)


@pytest.mark.asyncio
async def test_clean_tree_records_head(repo: Path) -> None:
    store = FakeOutcomeStore()
    review = await _opened(repo, store)
    await _start(repo, store, review)
    assert _only(store).fix_base == FixBase(sha=read_head(str(repo)), clean=True)


@pytest.mark.asyncio
async def test_dirty_tree_is_not_clean(repo: Path) -> None:
    store = FakeOutcomeStore()
    review = await _opened(repo, store)
    (repo / "app.py").write_text("x = 2\n", encoding="utf-8")
    await _start(repo, store, review)
    base = _only(store).fix_base
    assert base is not None and not base.clean


@pytest.mark.asyncio
async def test_uncommitted_review_file_leaves_the_tree_clean(repo: Path) -> None:
    store = FakeOutcomeStore()
    review = await _opened(repo, store)
    saved = repo / REVIEW_FILE
    saved.parent.mkdir(parents=True)
    saved.write_text("review", encoding="utf-8")
    await _start(repo, store, review)
    base = _only(store).fix_base
    assert base is not None and base.clean


@pytest.mark.asyncio
async def test_unreadable_head_has_no_sha(repo: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    store = FakeOutcomeStore()
    review = await _opened(repo, store)
    monkeypatch.setattr("squadron.pipeline.actions.review_outcomes.read_head", lambda cwd: None)
    await _start(repo, store, review)
    base = _only(store).fix_base
    assert base is not None and base.sha is None


@pytest.mark.asyncio
async def test_set_fix_base_is_kept(repo: Path) -> None:
    store = FakeOutcomeStore()
    review = await _opened(repo, store)
    _only(store).fix_base = FixBase(sha="first", clean=True)
    await _start(repo, store, review)
    assert _only(store).fix_base == FixBase(sha="first", clean=True)


@pytest.mark.asyncio
async def test_review_without_a_record_id_warns_once(
    repo: Path, caplog: pytest.LogCaptureFixture
) -> None:
    store = FakeOutcomeStore()
    with caplog.at_level(logging.WARNING, logger=_LOGGER):
        await _start(repo, store, review_of(finding()))
    assert len(_warnings(caplog)) == 1
    assert not store.records


@pytest.mark.asyncio
async def test_missing_record_warns_once_and_writes_nothing(
    repo: Path, caplog: pytest.LogCaptureFixture
) -> None:
    store = FakeOutcomeStore()
    review = review_of(finding())
    review.metadata[OUTCOME_RECORD_KEY] = "rout-gone"
    with caplog.at_level(logging.WARNING, logger=_LOGGER):
        await _start(repo, store, review)
    assert len(_warnings(caplog)) == 1
    assert not store.records


@pytest.mark.asyncio
async def test_note_only_review_is_silent(repo: Path, caplog: pytest.LogCaptureFixture) -> None:
    store = FakeOutcomeStore()
    with caplog.at_level(logging.WARNING, logger=_LOGGER):
        await _start(repo, store, review_of(finding("note")))
    assert not _warnings(caplog)


@pytest.mark.asyncio
@pytest.mark.parametrize("error", _ERRORS, ids=lambda e: type(e).__name__)
async def test_store_failure_warns_once(
    repo: Path, caplog: pytest.LogCaptureFixture, error: Exception
) -> None:
    store = FakeOutcomeStore()
    review = await _opened(repo, store)
    store.fail_load = error
    with caplog.at_level(logging.WARNING, logger=_LOGGER):
        await _start(repo, store, review)
    assert len(_warnings(caplog)) == 1
    assert _only(store).fix_base is None
