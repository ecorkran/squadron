"""Where a revise dispatch starts, and what the reviser answered (955 D3, D4)."""

from __future__ import annotations

import logging
from collections.abc import Callable
from pathlib import Path

import pytest

from squadron.metrology.errors import MetrologyIdentityError, MetrologyStoreError
from squadron.metrology.review_outcome_models import FixBase, ReviewOutcomes
from squadron.pipeline.actions.review_outcomes import (
    OUTCOME_RECORD_KEY,
    open_outcomes,
    record_answers,
    start_answer,
)
from squadron.pipeline.guarded_commit import changed_paths
from squadron.pipeline.head_stamp import read_head
from squadron.pipeline.models import ActionResult
from squadron.review.addressed.screens import RoundDiff, compute_diff_since
from squadron.review.outcomes.vocabulary import AuthorOutcome, FixCheck, OutcomeSource
from squadron.review.task_gate import TASK_GATE_CATEGORY
from tests.metrology.outcome_store_fake import FakeOutcomeStore
from tests.pipeline.actions.review_outcome_support import (
    REVIEW_FILE,
    action_context,
    finding,
    git,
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
async def test_failing_git_status_is_not_clean_and_warns(
    repo: Path, caplog: pytest.LogCaptureFixture
) -> None:
    store = FakeOutcomeStore()
    review = await _opened(repo, store)
    (repo / ".git" / "index").write_text("corrupt", encoding="utf-8")
    await _start(repo, store, review)
    assert _only(store).fix_base == FixBase(sha=read_head(str(repo)), clean=False)
    (warning,) = _warnings(caplog)
    assert "git status failed" in warning and "index" in warning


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


# --- record_answers ---


def _reply(text: str) -> ActionResult:
    return ActionResult(success=True, action_type="dispatch", outputs={"response": text})


async def _record(repo: Path, store: FakeOutcomeStore, review: ActionResult, text: str) -> None:
    context = action_context(repo, store)
    context.prior_outputs = {"0-review-0": review}
    await record_answers(context, _reply(text))


async def _opened_of(repo: Path, store: FakeOutcomeStore, *findings: dict[str, object]) -> ActionResult:
    review = review_of(*findings, input_files=["app.py"])
    await open_outcomes(action_context(repo, store), review, None, "sonnet")
    return review


def _commit_change(repo: Path, text: str = "x = 2\n") -> None:
    (repo / "app.py").write_text(text, encoding="utf-8")
    git(repo, "commit", "-am", "revise")


@pytest.mark.asyncio
async def test_answers_are_recorded_with_reason_and_source(repo: Path) -> None:
    store = FakeOutcomeStore()
    review = await _opened_of(repo, store, finding(number=1), finding("fail", 2))
    await _start(repo, store, review)
    await _record(
        repo, store, review, "Done.\n\nFinding 1: wrong - cannot occur\nFinding 2: resolved - ok"
    )

    first, second = _only(store).findings
    assert (first.outcome, first.reason) == (AuthorOutcome.WRONG, "cannot occur")
    assert (first.source, first.fix_check) == (OutcomeSource.REVISER, None)
    assert second.outcome is AuthorOutcome.UNKNOWN
    assert second.answer_text == "Finding 2: resolved - ok"
    assert second.source is OutcomeSource.REVISER
    assert _only(store).fix_base is None


@pytest.mark.asyncio
async def test_reply_without_answer_lines_warns_with_the_count(
    repo: Path, caplog: pytest.LogCaptureFixture
) -> None:
    store = FakeOutcomeStore()
    review = await _opened_of(repo, store, finding(number=1), finding("fail", 2))
    await _start(repo, store, review)
    with caplog.at_level(logging.WARNING, logger=_LOGGER):
        await _record(repo, store, review, "1. Updated the parser")

    assert {f.outcome for f in _only(store).findings} == {AuthorOutcome.UNANSWERED}
    assert {f.source for f in _only(store).findings} == {None}
    (warning,) = _warnings(caplog)
    assert "2 finding(s)" in warning


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "found",
    [finding("note"), finding("fail", category=TASK_GATE_CATEGORY)],
    ids=["note-only", "task-gate"],
)
async def test_nothing_answerable_records_and_warns_nothing(
    repo: Path, caplog: pytest.LogCaptureFixture, found: dict[str, object]
) -> None:
    store = FakeOutcomeStore()
    review = await _opened_of(repo, store, found)
    with caplog.at_level(logging.WARNING, logger=_LOGGER):
        await _start(repo, store, review)
        await _record(repo, store, review, "Finding 1: wrong - x")
    assert not store.records
    assert not _warnings(caplog)


@pytest.mark.asyncio
async def test_split_review_answers_land_by_number(repo: Path) -> None:
    store = FakeOutcomeStore()
    review = await _opened_of(
        repo,
        store,
        finding(number=1, input_file="a.md"),
        finding("note", 2, input_file="a.md"),
        finding(number=1, input_file="b.md"),
    )
    await _start(repo, store, review)
    await _record(repo, store, review, "Finding 1: wrong - a\nFinding 3: intended - b")

    first, second = _only(store).findings
    assert (first.input_file, first.outcome) == ("a.md", AuthorOutcome.WRONG)
    assert (second.input_file, second.outcome) == ("b.md", AuthorOutcome.INTENDED)


@pytest.mark.asyncio
async def test_fixed_with_the_cited_file_committed_is_touched(repo: Path) -> None:
    store = FakeOutcomeStore()
    review = await _opened(repo, store)
    await _start(repo, store, review)
    _commit_change(repo)
    await _record(repo, store, review, "Finding 1: fixed - changed x")
    assert _only(store).findings[0].fix_check is FixCheck.TOUCHED


@pytest.mark.asyncio
async def test_fixed_from_a_dirty_tree_is_not_checked(repo: Path) -> None:
    store = FakeOutcomeStore()
    review = await _opened(repo, store)
    (repo / "app.py").write_text("x = 3\n", encoding="utf-8")
    await _start(repo, store, review)
    await _record(repo, store, review, "Finding 1: fixed - changed x")
    assert _only(store).findings[0].fix_check is FixCheck.NOT_CHECKED


@pytest.mark.asyncio
@pytest.mark.parametrize("sha", [None, "0" * 40], ids=["no-head", "diff-fails"])
async def test_fixed_without_a_diff_is_not_checked_and_warns(
    repo: Path, caplog: pytest.LogCaptureFixture, sha: str | None
) -> None:
    store = FakeOutcomeStore()
    review = await _opened(repo, store)
    _only(store).fix_base = FixBase(sha=sha, clean=True)
    with caplog.at_level(logging.WARNING, logger=_LOGGER):
        await _record(repo, store, review, "Finding 1: fixed - changed x")
    assert _only(store).findings[0].fix_check is FixCheck.NOT_CHECKED
    assert len(_warnings(caplog)) == 1


@pytest.mark.asyncio
async def test_resumed_dispatch_measures_from_the_first_attempt(repo: Path) -> None:
    store = FakeOutcomeStore()
    review = await _opened(repo, store)
    await _start(repo, store, review)
    first_head = read_head(str(repo))
    _commit_change(repo)  # the attempt that paused: it recorded nothing
    assert _only(store).findings[0].outcome is AuthorOutcome.UNANSWERED

    await _start(repo, store, review)
    base = _only(store).fix_base
    assert base is not None and base.sha == first_head
    await _record(repo, store, review, "Finding 1: fixed - changed x")
    assert _only(store).findings[0].fix_check is FixCheck.TOUCHED


@pytest.mark.asyncio
async def test_second_round_replaces_reviser_answers_and_keeps_after_run(repo: Path) -> None:
    store = FakeOutcomeStore()
    review = await _opened_of(repo, store, finding(number=1), finding(number=2))
    after_run = _only(store).findings[1]
    after_run.outcome, after_run.source = AuthorOutcome.INTENDED, OutcomeSource.AFTER_RUN

    await _start(repo, store, review)
    _commit_change(repo)
    await _record(repo, store, review, "Finding 1: fixed - x\nFinding 2: wrong - y")
    assert _only(store).findings[0].fix_check is FixCheck.TOUCHED

    await _start(repo, store, review)
    await _record(repo, store, review, "Finding 1: fixed - again\nFinding 2: wrong - y")

    first, second = _only(store).findings
    assert (first.reason, first.fix_check) == ("again", FixCheck.UNTOUCHED)
    assert (second.outcome, second.source) == (AuthorOutcome.INTENDED, OutcomeSource.AFTER_RUN)


@pytest.mark.asyncio
@pytest.mark.parametrize("record_id", [None, "rout-gone"], ids=["no-id", "no-record"])
async def test_answering_without_a_record_warns_once(
    repo: Path, caplog: pytest.LogCaptureFixture, record_id: str | None
) -> None:
    store = FakeOutcomeStore()
    review = review_of(finding())
    if record_id is not None:
        review.metadata[OUTCOME_RECORD_KEY] = record_id
    with caplog.at_level(logging.WARNING, logger=_LOGGER):
        await _record(repo, store, review, "Finding 1: wrong - x")
    assert len(_warnings(caplog)) == 1
    assert not store.records


@pytest.mark.asyncio
@pytest.mark.parametrize("error", _ERRORS, ids=lambda e: type(e).__name__)
async def test_failed_update_warns_once(
    repo: Path, caplog: pytest.LogCaptureFixture, error: Exception
) -> None:
    store = FakeOutcomeStore()
    review = await _opened(repo, store)
    await _start(repo, store, review)
    store.fail_save = error
    result = _reply("Finding 1: wrong - x")
    context = action_context(repo, store)
    context.prior_outputs = {"0-review-0": review}
    with caplog.at_level(logging.WARNING, logger=_LOGGER):
        await record_answers(context, result)
    assert len(_warnings(caplog)) == 1
    assert result.success and result.outputs == {"response": "Finding 1: wrong - x"}


# --- another writer in between (483 D6) ---

_MODULE = "squadron.pipeline.actions.review_outcomes"


def _during_the_diff(monkeypatch: pytest.MonkeyPatch, act: Callable[[], object]) -> None:
    """Run *act* while ``record_answers`` works out the round's diff."""

    def diff(sha: str, *, cwd: str) -> RoundDiff:
        act()
        return compute_diff_since(sha, cwd=cwd)

    monkeypatch.setattr(f"{_MODULE}.compute_diff_since", diff)


@pytest.mark.asyncio
async def test_an_outcome_recorded_during_the_diff_is_kept(
    repo: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    store = FakeOutcomeStore()
    review = await _opened_of(repo, store, finding(number=1), finding(number=2))
    await _start(repo, store, review)
    _commit_change(repo)

    def by_hand(record: ReviewOutcomes) -> None:
        second = record.findings[1]
        second.outcome, second.source = AuthorOutcome.INTENDED, OutcomeSource.AFTER_RUN

    record_id = _only(store).record_id
    _during_the_diff(monkeypatch, lambda: store.update(record_id, by_hand))
    await _record(repo, store, review, "Finding 1: fixed - x\nFinding 2: wrong - y")

    first, second = _only(store).findings
    assert (first.outcome, first.fix_check) == (AuthorOutcome.FIXED, FixCheck.TOUCHED)
    assert (second.outcome, second.source) == (AuthorOutcome.INTENDED, OutcomeSource.AFTER_RUN)


@pytest.mark.asyncio
async def test_no_git_call_runs_under_the_lock(repo: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    store = FakeOutcomeStore()
    review = await _opened(repo, store)
    calls: list[str] = []

    def unlocked(name: str) -> None:
        assert not store.updating, f"{name} ran under the lock"
        calls.append(name)

    def status(cwd: str) -> object:
        unlocked("status")
        return changed_paths(cwd)

    def head(cwd: str) -> str | None:
        unlocked("head")
        return read_head(cwd)

    monkeypatch.setattr(f"{_MODULE}.changed_paths", status)
    monkeypatch.setattr(f"{_MODULE}.read_head", head)
    _during_the_diff(monkeypatch, lambda: unlocked("diff"))

    await _start(repo, store, review)
    _commit_change(repo)
    await _record(repo, store, review, "Finding 1: fixed - x")
    assert calls == ["status", "head", "diff"]


@pytest.mark.asyncio
async def test_a_record_gone_at_the_update_warns_once(
    repo: Path, monkeypatch: pytest.MonkeyPatch, caplog: pytest.LogCaptureFixture
) -> None:
    store = FakeOutcomeStore()
    review = await _opened(repo, store)
    await _start(repo, store, review)
    _commit_change(repo)
    _during_the_diff(monkeypatch, store.records.clear)
    with caplog.at_level(logging.WARNING, logger=_LOGGER):
        await _record(repo, store, review, "Finding 1: fixed - x")
    (warning,) = _warnings(caplog)
    assert "no outcome record" in warning
    assert not store.records
