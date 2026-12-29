"""The tree a pipeline code review records, through ``ReviewAction`` (slice 204 D1)."""

from __future__ import annotations

import logging
from pathlib import Path
from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from squadron.pipeline.actions.review import ReviewAction
from squadron.pipeline.actions.review_rounds import REVIEWED_TREE_KEY
from squadron.pipeline.models import ActionContext, ActionResult
from squadron.pipeline.resolver import ResolvedModel
from squadron.pipeline.usage_capture import UsageCapture
from squadron.providers.errors import ProviderError
from squadron.review.code_content import unreviewed_files
from squadron.review.models import ReviewResult, Verdict
from squadron.review.saved_review import read_saved_review
from tests.pipeline.merge_support import (
    BRANCH,
    REVIEW_PATH,
    SLICE,
    cf_client,
    commit,
    slice_repo,
    tree,
    write,
)

_ROUNDS = "squadron.pipeline.actions.review_rounds"


@pytest.fixture
def repo(temp_git_repo: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    monkeypatch.setattr("squadron.review.git_utils.resolve_diff_base", lambda *_a, **_k: "main")
    return slice_repo(temp_git_repo)


def _reviewed() -> ReviewResult:
    return ReviewResult(
        verdict=Verdict.PASS, findings=[], raw_output="raw", template_name="code", input_files={}
    )


async def _review(
    repo: Path,
    earlier: ActionResult | None = None,
    *,
    reviewer: AsyncMock | None = None,
    **params: object,
) -> tuple[ActionResult, AsyncMock]:
    """Run the code review of the slice: a later round when ``earlier`` is given."""
    resolver = MagicMock()
    resolver.resolve_full.return_value = ResolvedModel("some-model", None)
    context = ActionContext(
        pipeline_name="p",
        run_id="run-1",
        params={"template": "code", "slice": str(SLICE), "round_scope": "changes", **params},
        step_name="review",
        step_index=0,
        prior_outputs={} if earlier is None else {"review": earlier},
        resolver=resolver,
        cf_client=cf_client(),
        cwd=str(repo),
        iteration=1 if earlier is None else 2,
        usage_capture=UsageCapture(set()),
    )
    reviewer = reviewer or AsyncMock(side_effect=lambda *_a, **_k: _reviewed())
    with patch("squadron.pipeline.actions.review.run_review_with_profile", reviewer):
        return await ReviewAction().execute(context), reviewer


def _recorded(repo: Path, result: ActionResult) -> str | None:
    """The tree in the result, checked to be the one in the saved file."""
    assert result.success, result.error
    saved = read_saved_review(repo / REVIEW_PATH)["reviewed_tree"]
    assert result.metadata.get(REVIEWED_TREE_KEY) == saved
    return saved


@pytest.mark.asyncio
@pytest.mark.parametrize("scope", ["whole", "changes"])
async def test_uncommitted_work_that_is_then_committed_is_reviewed(repo: Path, scope: str) -> None:
    write(repo, {"slice.py": "one = 10\n", "new.py": "new = 1\n"})
    result, _ = await _review(repo, round_scope=scope)
    recorded = _recorded(repo, result)
    commit(repo, {})  # the round's commit, the review file included

    assert recorded is not None
    assert unreviewed_files(recorded, BRANCH, "main", str(repo)) == []


@pytest.mark.asyncio
async def test_the_tree_is_the_one_the_reviewer_was_sent(repo: Path) -> None:
    before = tree(repo)

    async def edits_while_it_reviews(*_args: object, **_kwargs: object) -> ReviewResult:
        write(repo, {"slice.py": "one = 'edited meanwhile'\n"})
        return _reviewed()

    result, _ = await _review(repo, reviewer=AsyncMock(side_effect=edits_while_it_reviews))

    assert _recorded(repo, result) == before


@pytest.mark.asyncio
async def test_a_later_round_of_shown_files_records_its_own_tree(repo: Path) -> None:
    first, _ = await _review(repo)
    end = commit(repo, {"slice.py": "one = 10\ntwo = 2\nthree = 3\n"})

    later, reviewer = await _review(repo, first)

    reviewer.assert_awaited_once()
    assert _recorded(repo, later) == end


@pytest.mark.asyncio
@pytest.mark.parametrize("also_python", [True, False], ids=["with-python", "alone"])
async def test_a_later_round_does_not_vouch_for_a_file_it_hides(repo: Path, also_python: bool) -> None:
    first, _ = await _review(repo)
    first_tree = _recorded(repo, first)
    files: dict[str, str | None] = {"pyproject.toml": "[project]\nname = 'changed'\n"}
    commit(repo, {**files, "slice.py": "one = 10\n"} if also_python else files)

    later, reviewer = await _review(repo, first)

    # With nothing else changed the round has no reviewable file, and calls no reviewer.
    assert reviewer.await_count == (1 if also_python else 0)
    assert _recorded(repo, later) == first_tree
    assert first_tree is not None
    assert "pyproject.toml" in (unreviewed_files(first_tree, BRANCH, "main", str(repo)) or [])


@pytest.mark.asyncio
async def test_a_later_round_of_documents_only_records_its_own_tree(repo: Path) -> None:
    first, _ = await _review(repo)
    end = commit(repo, {"DEVLOG.md": "# Log\n"})

    later, reviewer = await _review(repo, first)

    reviewer.assert_not_awaited()
    assert _recorded(repo, later) == end


@pytest.mark.asyncio
async def test_a_later_round_does_not_vouch_for_a_file_outside_the_project(
    temp_git_repo: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A diff with exclusions, run in a subdirectory, shows nothing outside it."""
    monkeypatch.setattr("squadron.review.git_utils.resolve_diff_base", lambda *_a, **_k: "main")
    slice_repo(temp_git_repo)
    project = temp_git_repo / "app"
    commit(temp_git_repo, {"app/main.py": "main = 1\n"})
    first, _ = await _review(project)
    first_tree = _recorded(project, first)
    commit(temp_git_repo, {"app/main.py": "main = 2\n", "slice.py": "one = 10\n"})

    later, _ = await _review(project, first)

    assert _recorded(project, later) == first_tree


@pytest.mark.asyncio
@pytest.mark.parametrize("params", [{"diff": "HEAD~1"}, {"files": "*.py"}], ids=["diff", "files"])
async def test_a_step_with_its_own_subject_records_no_tree(repo: Path, params: dict[str, str]) -> None:
    result, _ = await _review(repo, **params)

    assert _recorded(repo, result) is None


@pytest.mark.asyncio
async def test_a_later_round_after_a_review_without_a_tree_has_none(repo: Path) -> None:
    first, _ = await _review(repo)
    del first.metadata[REVIEWED_TREE_KEY]
    commit(repo, {"slice.py": "one = 10\n"})

    later, _ = await _review(repo, first)

    assert _recorded(repo, later) is None


@pytest.mark.asyncio
async def test_a_tree_git_cannot_give_is_left_out_with_a_warning(
    repo: Path, monkeypatch: pytest.MonkeyPatch, caplog: pytest.LogCaptureFixture
) -> None:
    monkeypatch.setattr(f"{_ROUNDS}.range_end_tree", lambda *_args: None)

    with caplog.at_level(logging.WARNING, logger=_ROUNDS):
        result, _ = await _review(repo)

    assert _recorded(repo, result) is None
    assert [
        r.levelname for r in caplog.records if "the review is saved without its tree" in r.getMessage()
    ] == ["WARNING"]


@pytest.mark.asyncio
async def test_a_comparison_git_cannot_make_keeps_the_earlier_tree(
    repo: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    first, _ = await _review(repo)
    first_tree = _recorded(repo, first)
    commit(repo, {"slice.py": "one = 10\n"})
    monkeypatch.setattr(f"{_ROUNDS}.differing_code_files", lambda *_a, **_k: None)

    later, _ = await _review(repo, first)

    assert _recorded(repo, later) == first_tree


@pytest.mark.asyncio
async def test_a_provider_failure_file_has_no_tree(repo: Path) -> None:
    result, _ = await _review(repo, reviewer=AsyncMock(side_effect=ProviderError("the model stopped")))

    assert not result.success
    saved = read_saved_review(repo / REVIEW_PATH)
    assert (saved["provider_failure"], saved["reviewed_tree"]) == (True, None)
