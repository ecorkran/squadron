"""``sq review code`` with a recipe whose reviewer runs ``/code-review`` (slice 957)."""

from __future__ import annotations

from pathlib import Path
from typing import Any
from unittest.mock import AsyncMock

import pytest
from typer.testing import CliRunner

from squadron.cli.app import app
from squadron.cli.commands import review_recipe as cli_review_recipe
from squadron.config.manager import set_config
from squadron.metrology.project_id import ProjectId, ProjectIdSource
from squadron.recipes import recipe_review
from squadron.recipes.recipe_search import PROJECT_RECIPES_DIR
from tests.providers.sdk.scripted_client import ScriptedClient
from tests.recipes.support import FakeRecipeSink, review_result
from tests.review.command_review.support import RANGE, answered

RECIPE = "claude-code-review"
PROJECT = ProjectId(value="github.com/x/fixture", source=ProjectIdSource.REMOTE)


@pytest.fixture
def repo(changed_repo: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    monkeypatch.setattr(recipe_review, "derive_project_id", lambda cwd: PROJECT)
    recipes = changed_repo / PROJECT_RECIPES_DIR
    recipes.mkdir(parents=True)
    (recipes / f"{RECIPE}.yaml").write_text(
        f"name: {RECIPE}\nreviewers: [sonnet-high]\n"
        "reviewer_options:\n  sonnet-high: {command: code-review}\n"
    )
    return changed_repo


@pytest.fixture
def sink(monkeypatch: pytest.MonkeyPatch) -> FakeRecipeSink:
    fake = FakeRecipeSink()
    monkeypatch.setattr(cli_review_recipe, "metrology_recipe_sink", lambda cwd: fake)
    return fake


def _code(repo: Path, *args: str, model: str | None = RECIPE) -> Any:
    named = [] if model is None else ["--model", model]
    argv = ["review", "code", "--diff", RANGE, "--cwd", str(repo), *named, *args]
    return CliRunner().invoke(app, argv)


def _rules(directory: Path) -> Path:
    """A rules directory with one rule file for Python, in *directory*."""
    directory.mkdir(parents=True, exist_ok=True)
    (directory / "python.md").write_text("---\npaths: ['**/*.py']\n---\nUse tabs everywhere.\n")
    return directory


# --- The caller's own rules (D2) ----------------------------------------------------------


@pytest.mark.parametrize("source", ["--rules", "--rules-dir", "default_rules"])
def test_the_callers_rules_are_refused_with_no_call(
    repo: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, source: str
) -> None:
    client = ScriptedClient().install(monkeypatch)
    rules = _rules(tmp_path / "own-rules")
    args: list[str] = []
    if source == "default_rules":
        set_config(source, str(rules / "python.md"))
    else:
        args = [source, str(rules if source == "--rules-dir" else rules / "python.md")]

    refused = _code(repo, *args)

    assert refused.exit_code == 1
    assert f"recipe '{RECIPE}'" in refused.output and "would not get the rules" in refused.output
    assert client.options == []

    ScriptedClient(answered(findings=[])).install(monkeypatch)
    suppressed = _code(repo, *args, "--no-rules")
    assert suppressed.exit_code == 0, suppressed.output


@pytest.mark.parametrize("by_config", [False, True], ids=["project rules", "rules_dir key"])
def test_rules_squadron_finds_are_no_refusal(
    repo: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, sink: FakeRecipeSink, by_config: bool
) -> None:
    client = ScriptedClient(answered(findings=[])).install(monkeypatch)
    if by_config:
        set_config("rules_dir", str(_rules(tmp_path / "shared-rules")))
    else:
        _rules(repo / ".claude" / "rules")

    result = _code(repo)

    assert result.exit_code == 0, result.output
    assert len(client.queries) == 1 and "tabs" not in client.queries[0]


def test_rules_with_no_model_named_reach_squadrons_reviewer(
    repo: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, sink: FakeRecipeSink
) -> None:
    review = AsyncMock(return_value=review_result([]))
    monkeypatch.setattr(recipe_review, "run_review_with_profile", review)

    result = _code(repo, "--rules", str(_rules(tmp_path / "own") / "python.md"), model=None)

    assert result.exit_code == 0, result.output
    assert "Use tabs everywhere." in review.call_args.kwargs["rules_content"]
