"""``check_judge_options``: every refusal of D6's first table (slice 389)."""

from __future__ import annotations

import logging
from pathlib import Path

import pytest
import typer

from squadron.cli.commands.review_pr_judge import check_judge_options
from squadron.config.keys import REVIEW_PR_JUDGE_MODEL_KEY
from squadron.config.manager import set_config
from squadron.core.models import Effort
from squadron.models import aliases
from squadron.models.aliases import ModelAlias

KEY_VARIABLE = "OPENROUTER_API_KEY"
JUDGE_ALIASES: dict[str, ModelAlias] = {
    "judge-ok": {
        "profile": "openrouter",
        "model": "vendor/judge",
        "effort": Effort.high,
        "max_output_tokens": 9000,
    },
    "judge-blind": {"profile": "openrouter", "model": "vendor/blind", "tool_use": False},
    "judge-lost": {"profile": "no-such-profile", "model": "vendor/lost"},
}


@pytest.fixture(autouse=True)
def judge_environment(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Test aliases, a key, and no user config of this machine's."""
    monkeypatch.setattr(aliases, "load_user_aliases", lambda: dict(JUDGE_ALIASES))
    monkeypatch.setenv(KEY_VARIABLE, "dummy")
    user_file = tmp_path / "user-config.toml"
    monkeypatch.setattr("squadron.config.manager.user_config_path", lambda: user_file)


@pytest.fixture
def checkout(tmp_path: Path) -> Path:
    directory = tmp_path / "checkout"
    directory.mkdir()
    return directory


def _configure(checkout: Path, alias: str) -> None:
    set_config(REVIEW_PR_JUDGE_MODEL_KEY, alias, project=True, cwd=str(checkout))


def _refused(
    caplog: pytest.LogCaptureFixture, capsys: pytest.CaptureFixture[str], checkout: Path, *, post: bool
) -> str:
    with caplog.at_level(logging.WARNING), pytest.raises(typer.Exit) as exit_info:
        check_judge_options(judge=True, post=post, checkout_cwd=str(checkout))

    assert exit_info.value.exit_code == 1
    (record,) = [r for r in caplog.records if r.levelno == logging.WARNING]
    assert record.getMessage() in " ".join(capsys.readouterr().err.split("\n"))
    return record.getMessage()


def test_judge_without_post_is_refused(
    caplog: pytest.LogCaptureFixture, capsys: pytest.CaptureFixture[str], checkout: Path
) -> None:
    _configure(checkout, "judge-ok")

    assert "--judge requires --post" in _refused(caplog, capsys, checkout, post=False)


@pytest.mark.parametrize("alias", [None, "   "], ids=["unset", "blank"])
def test_an_unset_model_names_the_key_and_how_to_set_it(
    caplog: pytest.LogCaptureFixture,
    capsys: pytest.CaptureFixture[str],
    checkout: Path,
    alias: str | None,
) -> None:
    if alias is not None:
        _configure(checkout, alias)

    message = _refused(caplog, capsys, checkout, post=True)

    assert REVIEW_PR_JUDGE_MODEL_KEY in message
    assert "sq config set" in message


@pytest.mark.parametrize(
    ("alias", "named"),
    [
        ("no-such-alias", "judge 'no-such-alias' has no provider profile"),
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
    _configure(checkout, alias)

    assert named in _refused(caplog, capsys, checkout, post=True)


def test_an_empty_key_variable_is_named(
    caplog: pytest.LogCaptureFixture,
    capsys: pytest.CaptureFixture[str],
    checkout: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    _configure(checkout, "judge-ok")
    monkeypatch.setenv(KEY_VARIABLE, "")

    assert KEY_VARIABLE in _refused(caplog, capsys, checkout, post=True)


def test_without_judge_nothing_is_checked(checkout: Path) -> None:
    assert check_judge_options(judge=False, post=False, checkout_cwd=str(checkout)) is None


def test_a_usable_alias_gives_its_stage_model(checkout: Path) -> None:
    _configure(checkout, "judge-ok")

    model = check_judge_options(judge=True, post=True, checkout_cwd=str(checkout))

    assert model is not None
    assert (model.alias, model.model, model.profile) == ("judge-ok", "vendor/judge", "openrouter")
    assert (model.effort, model.max_output_tokens, model.allows_tools) == (Effort.high, 9000, True)


def test_the_checkouts_config_decides_not_the_process_directorys(
    checkout: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    elsewhere = tmp_path / "elsewhere"
    elsewhere.mkdir()
    _configure(elsewhere, "judge-blind")
    _configure(checkout, "judge-ok")
    monkeypatch.chdir(elsewhere)

    model = check_judge_options(judge=True, post=True, checkout_cwd=str(checkout))

    assert model is not None and model.alias == "judge-ok"
