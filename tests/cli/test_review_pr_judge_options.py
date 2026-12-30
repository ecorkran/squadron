"""``check_judge_options``: the judge's model and its refusals (389 D6, 390 D3)."""

from __future__ import annotations

import logging
from pathlib import Path

import pytest
import typer

from squadron.cli.commands.review_pr_judge import check_judge_options
from squadron.core.models import Effort
from squadron.models import aliases
from squadron.models.aliases import ModelAlias
from squadron.recipes.recipe_search import PROJECT_RECIPES_DIR
from squadron.review.default_reviewer import PR_JUDGE_MODEL
from tests.cli.pr_judge_support import KEY_VARIABLE, use_judge_aliases


@pytest.fixture(autouse=True)
def judge_environment(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    use_judge_aliases(monkeypatch, tmp_path)


@pytest.fixture
def checkout(tmp_path: Path) -> Path:
    directory = tmp_path / "checkout"
    directory.mkdir()
    return directory


def _refused(
    caplog: pytest.LogCaptureFixture,
    capsys: pytest.CaptureFixture[str],
    checkout: Path,
    judge_model: str | None,
) -> str:
    with caplog.at_level(logging.WARNING), pytest.raises(typer.Exit) as exit_info:
        check_judge_options(judge=True, judge_model=judge_model, checkout_cwd=str(checkout))

    assert exit_info.value.exit_code == 1
    (record,) = [r for r in caplog.records if r.levelno == logging.WARNING]
    assert record.getMessage() in " ".join(capsys.readouterr().err.split("\n"))
    return record.getMessage()


@pytest.mark.parametrize(
    ("alias", "named"),
    [
        ("no-such-alias", "the judge needs a model alias, not 'no-such-alias'"),
        ("   ", "the judge needs a model alias, not '   '"),
        ("judge-lost", "judge 'judge-lost': Profile 'no-such-profile' not found"),
        ("judge-blind", "judge 'judge-blind' has tool_use = false"),
    ],
)
def test_an_alias_that_cannot_judge_is_named(
    caplog: pytest.LogCaptureFixture,
    capsys: pytest.CaptureFixture[str],
    checkout: Path,
    alias: str,
    named: str,
) -> None:
    assert named in _refused(caplog, capsys, checkout, alias)


def test_an_empty_key_variable_is_named(
    caplog: pytest.LogCaptureFixture,
    capsys: pytest.CaptureFixture[str],
    checkout: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv(KEY_VARIABLE, "")

    assert KEY_VARIABLE in _refused(caplog, capsys, checkout, "judge-ok")


def test_the_default_judge_is_checked_too(
    caplog: pytest.LogCaptureFixture,
    capsys: pytest.CaptureFixture[str],
    checkout: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    blind: ModelAlias = {"profile": "sdk", "model": "vendor/blind", "tool_use": False}
    monkeypatch.setattr(aliases, "load_user_aliases", lambda: {PR_JUDGE_MODEL: blind})

    named = f"judge '{PR_JUDGE_MODEL}' has tool_use = false"
    assert named in _refused(caplog, capsys, checkout, None)


def test_a_recipe_of_the_checkout_is_recognized_as_a_recipe(
    caplog: pytest.LogCaptureFixture,
    capsys: pytest.CaptureFixture[str],
    checkout: Path,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    recipes = checkout / PROJECT_RECIPES_DIR
    recipes.mkdir(parents=True)
    (recipes / "ours.yaml").write_text("name: ours\nreviewers: [judge-ok]\n")
    monkeypatch.chdir(tmp_path)

    message = _refused(caplog, capsys, checkout, "ours")

    assert "the judge needs a model alias, not 'ours', which is a recipe" in message


def test_without_judge_nothing_is_checked(checkout: Path) -> None:
    assert check_judge_options(judge=False, judge_model=None, checkout_cwd=str(checkout)) is None


def test_without_a_model_the_default_judges(checkout: Path) -> None:
    model = check_judge_options(judge=True, judge_model=None, checkout_cwd=str(checkout))

    assert model is not None and model.alias == PR_JUDGE_MODEL


def test_a_usable_alias_gives_its_stage_model(checkout: Path) -> None:
    model = check_judge_options(judge=True, judge_model="judge-ok", checkout_cwd=str(checkout))

    assert model is not None
    assert (model.alias, model.model, model.profile) == ("judge-ok", "vendor/judge", "openrouter")
    assert (model.effort, model.max_output_tokens, model.allows_tools) == (Effort.high, 9000, True)
