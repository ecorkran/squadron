"""A revise loop whose reviewer is Claude Code's ``/code-review`` (slice 957).

The loop ``P6`` builds, the review action, the recipe, the command review and git are real.
The SDK client replays recorded streams; the judge and the revise step are faked.
"""

from __future__ import annotations

from pathlib import Path
from unittest.mock import AsyncMock, MagicMock

import pytest

import squadron.pipeline.steps.loop  # noqa: F401 — register the loop step type
from squadron.pipeline.actions.commit import CommitAction
from squadron.pipeline.actions.review import ReviewAction
from squadron.pipeline.actions.review_rounds import RANGE_END_KEY
from squadron.pipeline.executor import ExecutionStatus, PipelineResult, execute_pipeline
from squadron.pipeline.models import ActionContext, ActionResult
from squadron.pipeline.resolver import ModelResolver
from squadron.pipeline.review_revise import build_review_revise_definition
from squadron.review.addressed.judge import JudgeLegResult
from squadron.review.addressed.models import FindingOutcome, FindingStatus, SettlingScreen
from squadron.review.models import Verdict
from squadron.review.templates import BuiltinReviewTemplate
from tests.conftest import run_test_git
from tests.metrology.outcome_store_fake import FakeOutcomeStore
from tests.pipeline.conftest import phase_artifact_cf_client
from tests.providers.sdk.scripted_client import ScriptedClient
from tests.recipes.support import FakeRecipeSink
from tests.review.command_review.support import (
    CITED_FILE,
    RAN_LINE,
    RECIPE,
    REVIEWER,
    answered,
    commit_one_line_change,
    finding,
)

_SLICE = 105
_BRANCH = f"{_SLICE}-slice.stub"
_TITLE = "It crashes on an empty list."


@pytest.fixture
def slice_repo(temp_git_repo: Path, patch_config_paths: dict[str, Path]) -> Path:
    """``main`` with the cited file, and the slice's branch with a change to its line 5."""
    run_test_git(temp_git_repo, "remote", "add", "origin", "https://example.com/a/b.git")
    run_test_git(temp_git_repo, "checkout", "-q", "-b", _BRANCH)
    commit_one_line_change(temp_git_repo)
    run_test_git(temp_git_repo, "branch", "-f", "main", "HEAD~1")
    return temp_git_repo


def _reviser(repo: Path) -> MagicMock:
    """A revise step that commits another change to line 5."""

    async def revise(_context: ActionContext) -> ActionResult:
        path = repo / CITED_FILE
        path.write_text(path.read_text().replace("line_5 = 50", "line_5 = 55"))
        run_test_git(repo, "commit", "-qam", "revise")
        return ActionResult(success=True, action_type="dispatch", outputs={})

    return MagicMock(execute=AsyncMock(side_effect=revise))


async def _run(repo: Path, tmp_path: Path, store: FakeOutcomeStore) -> PipelineResult:
    """One review, one revise and a second review, named as ``-p review-model=`` does."""
    definition = build_review_revise_definition(BuiltinReviewTemplate.CODE)
    params: dict[str, object] = {
        key: value for key, value in definition.params.items() if value != "required"
    } | {"slice": str(_SLICE), "review-model": RECIPE, "max-revisions": "1"}
    cf_client = phase_artifact_cf_client(_SLICE, f"{_BRANCH}.md", f"{_SLICE}-tasks.stub.md")
    cf_client.get_config.return_value = ""
    return await execute_pipeline(
        definition,
        params,
        resolver=ModelResolver(pipeline_model="sonnet"),
        cf_client=cf_client,
        cwd=str(repo),
        run_id="run-1",
        runs_dir=tmp_path / "runs",
        recipe_sink=FakeRecipeSink(),
        outcome_store=store,
        _action_registry={
            "review": ReviewAction(),
            "dispatch": _reviser(repo),
            "commit": CommitAction(),
        },
    )


def _review_file(result: ActionResult) -> str:
    return Path(str(result.outputs["review_file"])).read_text(encoding="utf-8")


@pytest.mark.asyncio
async def test_a_later_round_reviews_the_revision_and_carries_the_open_finding(
    slice_repo: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    client = ScriptedClient(answered(findings=[finding()]), answered(findings=[]))
    client.install(monkeypatch)
    still_open = FindingOutcome("F001", FindingStatus.UNADDRESSED, SettlingScreen.JUDGE)
    judge = AsyncMock(return_value=JudgeLegResult(outcomes=[still_open]))
    monkeypatch.setattr("squadron.pipeline.actions.review_open_check.judge_residue", judge)
    store = FakeOutcomeStore()

    result = await _run(slice_repo, tmp_path, store)

    assert result.status is ExecutionStatus.COMPLETED, result
    first = result.step_results[0].action_results[0]
    [later] = [r for r in result.step_results[1].action_results if r.action_type == "review"]

    first_line, later_line = client.queries
    assert _TITLE not in first_line
    assert f" {first.metadata[RANGE_END_KEY]}.." in later_line
    assert _TITLE in later_line

    assert later.verdict == Verdict.CONCERNS.value
    assert [f["summary"] for f in later.findings] == [_TITLE]  # type: ignore[index]
    text = _review_file(later)
    assert "## Earlier findings" in text and RAN_LINE in text

    records = sorted(store.records.values(), key=lambda record: record.iteration)
    assert [record.recipe for record in records] == [RECIPE, RECIPE]
    assert [f.reviewers for record in records for f in record.findings] == [[REVIEWER], [REVIEWER]]
    assert [f.carried for record in records for f in record.findings] == [False, True]
