"""``sq review code`` applies the gating rule to a code review with a diff (954 D3)."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any
from unittest.mock import AsyncMock, patch

import pytest
from typer.testing import CliRunner

from squadron.cli.app import app
from squadron.cli.commands import review_recipe as cli_review_recipe
from squadron.metrology.project_id import ProjectId, ProjectIdSource
from squadron.models import aliases
from squadron.recipes import recipe_review
from squadron.recipes.recipe_search import PROJECT_RECIPES_DIR
from squadron.review.models import ReviewResult, Verdict, VerdictSource
from squadron.review.persistence import SliceInfo
from tests.pipeline.actions.round_scope_support import (
    add_untouched_file,
    inside_finding,
    outside_finding,
)
from tests.recipes.conftest import RECIPE_ALIASES
from tests.recipes.support import (
    RECIPE_NAME,
    RECIPE_TEXT,
    FakeRecipeSink,
    Scripted,
    ScriptedReviewCall,
    decisions_text,
    defect_repo,
    review_result,
)

SINGLE_MODEL = "haiku-xhigh"
PROJECT = ProjectId(value="github.com/x/fixture", source=ProjectIdSource.REMOTE)
SLICE = SliceInfo(
    index=100,
    name="fixture",
    slice_name="fixture",
    design_file="project-documents/user/slices/100-slice.fixture.md",
    task_files=[],
    arch_file="",
    project="fixture",
)


def _reviewed() -> ReviewResult:
    return ReviewResult(
        verdict=Verdict.FAIL,
        findings=[outside_finding(), inside_finding()],
        raw_output="raw",
        template_name="code",
        input_files={"cwd": "."},
        verdict_source=VerdictSource.STATED,
    )


@pytest.fixture
def repo(tmp_path: Path) -> Path:
    root = defect_repo(tmp_path / "repo")
    add_untouched_file(root)
    return root


def _invoke(repo: Path, *args: str) -> Any:
    argv = ["review", "code", *args, "--cwd", str(repo), "--model", SINGLE_MODEL, "--no-save"]
    with patch(
        "squadron.cli.commands.review.run_review_with_profile",
        new_callable=AsyncMock,
        return_value=_reviewed(),
    ):
        return CliRunner().invoke(app, argv)


def test_single_model_review_with_a_diff_moves_the_finding_and_prints_the_table(repo: Path) -> None:
    result = _invoke(repo, "--diff", "HEAD~1")

    assert "Outside the change" in result.output
    assert "pre-existing" in result.output
    assert "src/other.py:1" in result.output
    assert "CONCERNS" in result.output


def test_json_output_carries_outside_change_and_the_lowered_verdict(repo: Path) -> None:
    result = _invoke(repo, "--diff", "HEAD~1", "--json")

    payload = json.loads(result.output[result.output.index("{") :])
    assert payload["verdict"] == "CONCERNS"
    assert [f["title"] for f in payload["outside_change"]] == ["outside"]
    assert [f["title"] for f in payload["findings"]] == ["inside"]


def test_files_review_moves_nothing_and_prints_no_table(repo: Path) -> None:
    result = _invoke(repo, "--files", "src/*.py")

    assert "Outside the change" not in result.output
    assert "FAIL" in result.output


# --- the recipe path ---------------------------------------------------------------


def _comb(*pairs: tuple[str, str]) -> Scripted:
    return review_result([], Verdict.PASS, raw=decisions_text(*pairs))


def test_recipe_review_with_a_diff_moves_the_finding_before_the_save(
    repo: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, patch_config_paths: dict[str, Path]
) -> None:
    monkeypatch.setattr(aliases, "load_user_aliases", lambda: dict(RECIPE_ALIASES))
    (repo / PROJECT_RECIPES_DIR).mkdir(parents=True)
    (repo / PROJECT_RECIPES_DIR / f"{RECIPE_NAME}.yaml").write_text(RECIPE_TEXT, encoding="utf-8")
    sink = FakeRecipeSink()
    monkeypatch.setattr(cli_review_recipe, "metrology_recipe_sink", lambda cwd: sink)
    script: dict[str, list[Scripted]] = {
        "rev-a": [review_result([inside_finding()])],
        "rev-b": [review_result([outside_finding()], Verdict.FAIL)],
        "comb-1": [_comb(("F1", "KEEP"))],
        "comb-2": [_comb(("F1", "KEEP"))],
    }
    monkeypatch.setattr(recipe_review, "run_review_with_profile", ScriptedReviewCall(script))

    monkeypatch.setattr(recipe_review, "derive_project_id", lambda cwd: PROJECT)
    argv = ["review", "code", "100", "--diff", "HEAD~1", "--cwd", str(repo), "--model", RECIPE_NAME]
    with patch("squadron.cli.commands.review._resolve_slice_number", return_value=SLICE):
        result = CliRunner().invoke(app, argv)

    assert result.exit_code == 0, result.output
    (saved,) = sorted((repo.parent / "cli-reviews").glob("*.md"))
    text = saved.read_text(encoding="utf-8")
    assert "## Outside the change" in text
    assert "**Verdict:** CONCERNS" in text
