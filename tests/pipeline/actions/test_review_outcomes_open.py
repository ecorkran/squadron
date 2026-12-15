"""The review action opens one outcome record per review with gating findings (955 D1)."""

from __future__ import annotations

import logging
from pathlib import Path
from unittest.mock import patch

import pytest

from squadron.metrology.errors import MetrologyIdentityError, MetrologyStoreError
from squadron.metrology.review_outcome_models import ReviewOutcomes
from squadron.pipeline.actions.review_outcomes import OUTCOME_RECORD_KEY, open_outcomes
from squadron.pipeline.actions.review_outputs import FINDING_REVIEWERS
from squadron.pipeline.models import ActionResult
from squadron.recipes.model_ref import RecipeRef
from squadron.recipes.recipe import load_recipe
from squadron.recipes.recipe_record import recipe_hash
from squadron.review.outcomes.vocabulary import AuthorOutcome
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


@pytest.fixture
def repo(tmp_path: Path) -> Path:
    return project_repo(tmp_path)


async def _open(
    repo: Path,
    store: FakeOutcomeStore | None,
    review: ActionResult,
    *,
    iteration: int = 0,
    recipe: RecipeRef | None = None,
) -> None:
    context = action_context(repo, store, iteration=iteration)
    await open_outcomes(context, review, recipe, None if recipe else "sonnet")


def _only(store: FakeOutcomeStore) -> ReviewOutcomes:
    (record,) = store.records.values()
    return record


def _warnings(caplog: pytest.LogCaptureFixture) -> list[str]:
    return [r.getMessage() for r in caplog.records if r.levelno == logging.WARNING]


@pytest.mark.asyncio
async def test_gating_findings_give_one_unanswered_record(repo: Path) -> None:
    store = FakeOutcomeStore()
    review = review_of(
        finding("note", 1), finding("concern", 2), finding("note", 3), finding("fail", 4)
    )
    await _open(repo, store, review)

    record = _only(store)
    assert review.metadata[OUTCOME_RECORD_KEY] == record.record_id
    assert [f.number for f in record.findings] == [2, 4]
    assert {f.outcome for f in record.findings} == {AuthorOutcome.UNANSWERED}
    assert [f.reviewers for f in record.findings] == [["sonnet"], ["sonnet"]]
    assert (record.run_id, record.pipeline, record.step_name) == ("run-1", "p6", "review")
    assert (record.template, record.verdict) == ("code", "CONCERNS")
    assert record.recipe is None and record.fix_base is None


@pytest.mark.asyncio
async def test_absolute_review_file_is_stored_relative(repo: Path) -> None:
    store = FakeOutcomeStore()
    # The fixture's tmp_path is already absolute.
    await _open(repo, store, review_of(finding(), review_file=str(repo / REVIEW_FILE)))
    assert _only(store).review_files == [REVIEW_FILE]


@pytest.mark.asyncio
async def test_only_notes_opens_nothing_and_logs_nothing(
    repo: Path, caplog: pytest.LogCaptureFixture
) -> None:
    store = FakeOutcomeStore()
    review = review_of(finding("note"))
    await _open(repo, store, review)
    assert store.records == {} and OUTCOME_RECORD_KEY not in review.metadata
    assert _warnings(caplog) == []


@pytest.mark.asyncio
async def test_rerun_replaces_the_record_and_a_clean_rerun_deletes_it(repo: Path) -> None:
    store = FakeOutcomeStore()
    await _open(repo, store, review_of(finding(number=1)))
    await _open(repo, store, review_of(finding(number=1), finding(number=2)))
    assert [f.number for f in _only(store).findings] == [1, 2]

    await _open(repo, store, review_of(finding("note")))
    assert store.records == {}


@pytest.mark.asyncio
async def test_another_iteration_and_another_diff_review_keep_their_own_records(
    repo: Path,
) -> None:
    store = FakeOutcomeStore()
    await _open(repo, store, review_of(finding()), iteration=1)
    await _open(repo, store, review_of(finding()), iteration=2)
    # A batch's next item: same step and iteration, no input file, another review file.
    other = "project-documents/user/reviews/2-review.code.y.md"
    await _open(repo, store, review_of(finding(), review_file=other), iteration=1)
    assert len(store.records) == 3


@pytest.mark.asyncio
async def test_unsaved_diff_reviews_are_not_recorded_and_warn(
    repo: Path, caplog: pytest.LogCaptureFixture
) -> None:
    # Two batch items with no input file and no saved file share every part of the id.
    store = FakeOutcomeStore()
    first = review_of(finding(), review_file=None)
    await _open(repo, store, first)
    await _open(repo, store, review_of(finding(), review_file=None))
    assert store.records == {} and OUTCOME_RECORD_KEY not in first.metadata
    assert len(_warnings(caplog)) == 2


@pytest.mark.asyncio
async def test_split_review_numbers_are_distinct(repo: Path) -> None:
    store = FakeOutcomeStore()
    review = review_of(
        finding(number=1, input_file="a.md"),
        finding(number=1, input_file="b.md"),
        input_files=["a.md", "b.md"],
    )
    await _open(repo, store, review)
    found = _only(store).findings
    assert [(f.number, f.finding_id, f.input_file) for f in found] == [
        (1, "F001", "a.md"),
        (2, "F001", "b.md"),
    ]


def _recipe(repo: Path) -> RecipeRef:
    path = repo / "duo.yaml"
    path.write_text("name: duo\nreviewers: [a, b]\ncombs: [c]\n", encoding="utf-8")
    return RecipeRef(recipe=load_recipe(path), path=path)


@pytest.mark.asyncio
async def test_recipe_review_records_the_recipe_and_reviewers(repo: Path) -> None:
    store = FakeOutcomeStore()
    ref = _recipe(repo)
    review = review_of(finding(**{FINDING_REVIEWERS: ("a", "b")}))
    await _open(repo, store, review, recipe=ref)
    record = _only(store)
    assert (record.recipe, record.recipe_hash) == ("duo", recipe_hash(ref.recipe))
    assert record.findings[0].reviewers == ["a", "b"]


@pytest.mark.asyncio
async def test_recipe_finding_without_reviewers_is_a_bug(repo: Path) -> None:
    with pytest.raises(TypeError):
        await _open(repo, FakeOutcomeStore(), review_of(finding()), recipe=_recipe(repo))


@pytest.mark.parametrize(
    "error", [MetrologyStoreError("broken"), MetrologyIdentityError("none"), OSError("disk")]
)
@pytest.mark.asyncio
async def test_a_recording_failure_is_one_warning(
    repo: Path, caplog: pytest.LogCaptureFixture, error: Exception
) -> None:
    review = review_of(finding())
    with caplog.at_level(logging.WARNING, logger=_LOGGER):
        await _open(repo, FakeOutcomeStore(fail_save=error), review)
    (warning,) = _warnings(caplog)
    assert "review" in warning and type(error).__name__ in warning
    assert review.success and OUTCOME_RECORD_KEY not in review.metadata


@pytest.mark.asyncio
async def test_missing_identity_is_one_warning(repo: Path, caplog: pytest.LogCaptureFixture) -> None:
    store = FakeOutcomeStore()
    with patch(f"{_LOGGER}.derive_project_id", side_effect=MetrologyIdentityError("none")):
        await _open(repo, store, review_of(finding()))
    assert store.records == {} and len(_warnings(caplog)) == 1


@pytest.mark.asyncio
async def test_other_errors_propagate(repo: Path) -> None:
    with pytest.raises(ValueError):
        await _open(repo, FakeOutcomeStore(fail_save=ValueError("bug")), review_of(finding()))


@pytest.mark.asyncio
async def test_no_store_records_nothing(repo: Path, caplog: pytest.LogCaptureFixture) -> None:
    review = review_of(finding())
    await _open(repo, None, review)
    assert OUTCOME_RECORD_KEY not in review.metadata and _warnings(caplog) == []


@pytest.mark.asyncio
async def test_nothing_to_record_without_a_project_identity_logs_nothing(
    repo: Path, caplog: pytest.LogCaptureFixture
) -> None:
    git(repo, "remote", "remove", "origin")
    store = FakeOutcomeStore()
    await _open(repo, store, review_of(finding("note")))
    assert store.records == {}
    assert _warnings(caplog) == []


@pytest.mark.asyncio
async def test_a_carried_finding_opens_marked_carried(repo: Path) -> None:
    store = FakeOutcomeStore()
    review = review_of(finding("concern", 1, carried_from=0), finding("concern", 2, carried_from=None))
    await _open(repo, store, review, iteration=1)

    assert [f.carried for f in _only(store).findings] == [True, False]
