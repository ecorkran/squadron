"""A pipeline's code review with the shipped ``claude-code-review`` recipe (slice 957)."""

from __future__ import annotations

import logging
from pathlib import Path
from unittest.mock import AsyncMock, MagicMock

import pytest

from squadron.metrology.project_id import ProjectId, ProjectIdSource
from squadron.pipeline.actions.review import ReviewAction
from squadron.pipeline.models import ActionContext, ActionResult
from squadron.pipeline.resolver import ModelResolver
from squadron.pipeline.usage_capture import UsageCapture
from squadron.recipes import recipe_review
from squadron.recipes.recipe_search import PROJECT_RECIPES_DIR
from tests.providers.sdk.scripted_client import ScriptedClient
from tests.recipes.support import FakeRecipeSink, review_result
from tests.review.command_review.support import (
    RAN_LINE,
    RANGE,
    RECIPE,
    REVIEWER,
    answered,
    commit_files,
    write_python_rule,
)


@pytest.fixture
def repo(changed_repo: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    project = ProjectId(value="github.com/x/fixture", source=ProjectIdSource.REMOTE)
    monkeypatch.setattr(recipe_review, "derive_project_id", lambda cwd: project)
    write_python_rule(changed_repo / ".claude" / "rules")
    return changed_repo


def _write_mixed_recipe(repo: Path) -> None:
    """The project recipe ``both``: a command reviewer and an ordinary one."""
    recipes = repo / PROJECT_RECIPES_DIR
    recipes.mkdir(parents=True)
    (recipes / "both.yaml").write_text(
        f"name: both\nreviewers: [{REVIEWER}, haiku]\n"
        f"reviewer_options:\n  {REVIEWER}: {{command: code-review}}\n"
    )


async def _review(repo: Path, model: str = RECIPE, sink: FakeRecipeSink | None = None) -> ActionResult:
    return await ReviewAction().execute(
        ActionContext(
            pipeline_name="p",
            run_id="run-1",
            params={"template": "code", "diff": RANGE, "model": model},
            step_name="review",
            step_index=0,
            prior_outputs={},
            resolver=ModelResolver(),
            cf_client=MagicMock(),
            cwd=str(repo),
            usage_capture=UsageCapture(set()),
            recipe_sink=sink if sink is not None else FakeRecipeSink(),
        )
    )


def _review_lines(result: ActionResult) -> list[str]:
    assert result.success, result.error
    return Path(str(result.outputs["review_file"])).read_text(encoding="utf-8").splitlines()


@pytest.mark.asyncio
async def test_the_review_file_says_what_ran_and_claims_no_rules(
    repo: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    ScriptedClient(answered(findings=[])).install(monkeypatch)

    lines = _review_lines(await _review(repo))

    assert any(line.startswith(RAN_LINE) for line in lines)
    assert "projectRules: []" in lines and "rulesSource: none" in lines


@pytest.mark.asyncio
async def test_a_recipe_that_also_has_an_ordinary_reviewer_names_its_rules(
    repo: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    _write_mixed_recipe(repo)
    ordinary = AsyncMock(return_value=review_result([]))
    monkeypatch.setattr(recipe_review, "run_review_with_profile", ordinary)
    ScriptedClient(answered(findings=[])).install(monkeypatch)

    lines = _review_lines(await _review(repo, "both"))

    assert "projectRules: [python.md]" in lines and "rulesSource: project" in lines


@pytest.mark.parametrize("changed", ["notes.md", "config.yaml"])
@pytest.mark.asyncio
async def test_a_diff_with_no_code_is_refused_with_no_call(
    repo: Path, monkeypatch: pytest.MonkeyPatch, changed: str
) -> None:
    commit_files(repo, ".claude/keep.md")  # the rules of the fixture, in a commit of their own
    commit_files(repo, changed)
    client = ScriptedClient().install(monkeypatch)

    result = await _review(repo)

    assert not result.success
    assert client.options == []


@pytest.mark.asyncio
async def test_a_config_only_diff_is_refused_before_any_reviewer_of_a_mixed_recipe(
    repo: Path, monkeypatch: pytest.MonkeyPatch, caplog: pytest.LogCaptureFixture
) -> None:
    _write_mixed_recipe(repo)
    commit_files(repo, ".claude/keep.md")
    commit_files(repo, "config.yaml")
    ordinary = AsyncMock(return_value=review_result([]))
    monkeypatch.setattr(recipe_review, "run_review_with_profile", ordinary)
    client = ScriptedClient().install(monkeypatch)
    sink = FakeRecipeSink()

    result = await _review(repo, "both", sink)

    assert not result.success and "exclusion patterns" in (result.error or "")
    ordinary.assert_not_called()
    assert client.options == []
    assert sink.writes == []
    assert not [r for r in caplog.records if r.levelno >= logging.ERROR]
