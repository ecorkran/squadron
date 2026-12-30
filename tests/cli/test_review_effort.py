"""``--effort`` on the review commands (slice 958 Task 5)."""

from __future__ import annotations

from pathlib import Path
from typing import Any
from unittest.mock import AsyncMock, patch

import pytest
from typer.testing import CliRunner

from squadron.cli.app import app
from squadron.cli.commands import review_recipe as cli_review_recipe
from squadron.core.models import Effort
from squadron.metrology.project_id import ProjectId, ProjectIdSource
from squadron.recipes import recipe_review
from squadron.review.command_review.run import CODE_REVIEW_COMMAND
from squadron.review.default_reviewer import CODE_REVIEW_MODEL, CODE_REVIEW_RECIPE
from squadron.review.models import ReviewResult, Verdict
from tests.cli.pr_inline_support import read_script, review_write, summary_update, summary_write
from tests.cli.pr_judge_support import (
    JUDGE_ALIAS,
    JUDGE_ALIASES,
    JUDGE_OPTIONS,
    FakeReview,
    JudgeHarness,
    judged_diff,
)
from tests.cli.pr_post_support import arm
from tests.providers.sdk.scripted_client import ScriptedClient
from tests.recipes.support import FakeRecipeSink, ScriptedReviewCall, review_result
from tests.review.command_review.support import RANGE, answered

PROJECT = ProjectId(value="github.com/x/fixture", source=ProjectIdSource.REMOTE)
REVIEW_CALL = "squadron.cli.commands.review.run_review_with_profile"


@pytest.fixture
def documents(tmp_path: Path) -> dict[str, list[str]]:
    """The arguments that name what each document command reviews."""
    design, tasks, arch = (tmp_path / name for name in ("design.md", "tasks.md", "arch.md"))
    for path in (design, tasks, arch):
        path.write_text("# doc\n")
    return {
        "slice": [str(design), "--against", str(arch)],
        "tasks": [str(tasks), "--against", str(design)],
        "arch": [str(arch)],
    }


@pytest.fixture
def scripted_recipe(changed_repo: Path, monkeypatch: pytest.MonkeyPatch) -> ScriptedReviewCall:
    scripted = ScriptedReviewCall({CODE_REVIEW_MODEL: [review_result([], Verdict.PASS)]})
    monkeypatch.setattr(recipe_review, "run_review_with_profile", scripted)
    monkeypatch.setattr(recipe_review, "derive_project_id", lambda cwd: PROJECT)
    monkeypatch.setattr(cli_review_recipe, "metrology_recipe_sink", lambda cwd: FakeRecipeSink())
    return scripted


def _invoke(*args: str) -> tuple[Any, AsyncMock]:
    result = ReviewResult(Verdict.PASS, [], "## Summary\nPASS\n", "slice", {})
    with patch(REVIEW_CALL, new_callable=AsyncMock, return_value=result) as call:
        return CliRunner().invoke(app, ["review", *args, "--no-save"]), call


@pytest.mark.parametrize("command", ["slice", "tasks", "arch"])
@pytest.mark.parametrize(("flags", "sent"), [(["--effort", "low"], Effort.low), ([], Effort.xhigh)])
def test_the_level_replaces_the_alias_level_of_a_document_review(
    documents: dict[str, list[str]], command: str, flags: list[str], sent: Effort
) -> None:
    result, call = _invoke(command, *documents[command], "--model", "haiku-xhigh", *flags)

    assert result.exit_code == 0, result.output
    assert call.call_args.kwargs["effort"] is sent


def test_the_level_of_a_code_review_with_one_model(changed_repo: Path) -> None:
    args = ["code", "--diff", RANGE, "--cwd", str(changed_repo), "--model", "haiku-xhigh"]
    result, call = _invoke(*args, "--effort", "low")

    assert result.exit_code == 0, result.output
    assert call.call_args.kwargs["effort"] is Effort.low


def test_the_default_code_reviewer_gets_the_level(
    changed_repo: Path, scripted_recipe: ScriptedReviewCall, tmp_path: Path
) -> None:
    args = ["code", "--diff", RANGE, "--cwd", str(changed_repo), "--json"]
    result, _ = _invoke(*args, "--effort", "medium")

    assert result.exit_code == 0, result.output
    assert [(c.alias, c.effort) for c in scripted_recipe.calls] == [(CODE_REVIEW_MODEL, Effort.medium)]
    assert '"effort": "medium"' in result.output
    assert CODE_REVIEW_RECIPE in result.output


def test_a_command_reviewer_runs_at_the_level(
    changed_repo: Path, scripted_recipe: ScriptedReviewCall, monkeypatch: pytest.MonkeyPatch
) -> None:
    client = ScriptedClient(answered(findings=[])).install(monkeypatch)
    args = ["code", "--diff", RANGE, "--cwd", str(changed_repo), "--model", "claude-code-review"]

    refused, _ = _invoke(*args, "--effort", "none")
    assert refused.exit_code == 1
    assert client.queries == []

    result, _ = _invoke(*args, "--effort", "low")
    assert result.exit_code == 0, result.output
    assert client.queries[0].startswith(f"/{CODE_REVIEW_COMMAND} low ")


@pytest.mark.parametrize("command", ["slice", "arch", "tasks", "code", "pr"])
def test_an_unknown_level_is_a_usage_error_that_lists_the_levels(command: str) -> None:
    result = CliRunner().invoke(app, ["review", command, "1", "--effort", "hgh"])

    assert result.exit_code == 2
    for level in Effort:
        assert f"'{level.value}'" in result.output


@pytest.mark.parametrize(
    ("model", "effort", "reason"),
    [
        ("glm-flash", "medium", "does not take effort 'medium'; it takes low, high"),
        ("gemma4", "low", "does not know which effort levels gemma4"),
        ("sonnet", "none", "does not take effort 'none'"),
    ],
)
def test_a_refused_level_makes_no_call(
    documents: dict[str, list[str]], model: str, effort: str, reason: str
) -> None:
    result, call = _invoke("arch", *documents["arch"], "--model", model, "--effort", effort)

    assert result.exit_code == 1
    assert reason in " ".join(result.output.split())
    call.assert_not_called()


def test_the_level_of_a_pr_review_is_not_the_judges(
    cli_runner: CliRunner,
    patched_host: dict[str, object],
    judge_harness: JudgeHarness,
    pr_review_repo: Path,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    asked: list[object] = []

    class Review(FakeReview):
        def __call__(self, *args: Any, **kwargs: Any) -> ReviewResult:
            asked.append(kwargs["effort_flag"])
            return super().__call__(*args, **kwargs)

    monkeypatch.setattr("squadron.cli.commands.review_pr._run_review_command", Review())
    judge_harness.answers("BLOCK", "DROP")
    arm(
        patched_host,
        *judged_diff(),
        *read_script(),
        *summary_write(),
        *review_write(),
        *summary_update(),
    )
    args = ["review", "pr", "83", "--no-tools", "--reviews-dir", str(tmp_path / "saved"), "--post"]

    result = cli_runner.invoke(app, [*args, *JUDGE_OPTIONS, "--effort", "low"])

    assert asked == [Effort.low], result.output
    assert judge_harness.call.calls[0].effort is JUDGE_ALIASES[JUDGE_ALIAS].get("effort")
