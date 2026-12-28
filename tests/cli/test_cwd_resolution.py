"""Tests for the shared CLI cwd resolution.

``sq review code`` and ``sq pr show`` both anchor at the git root; these pin
that behavior and the no-work-tree fallback (issue #86).

Config is faked by patching ``squadron.cli.commands.review.get_config`` —
the same seam the existing review tests use, which is why ``resolve_cwd``
reaches the config through that module.
"""

from __future__ import annotations

import subprocess
from collections.abc import Callable
from pathlib import Path

import pytest

from squadron.cli.background.start_failure import StartFailure
from squadron.cli.commands import cwd_resolution, review
from squadron.cli.commands.cwd_resolution import resolve_cwd, resolve_repo_cwd
from squadron.pipeline.start_failure_kind import StartFailureKind


def _config_returning(value: str | None) -> Callable[[str], object]:
    """A ``get_config`` stub answering every key with ``value``."""

    def _stub(_key: str) -> object:
        return value

    return _stub


def _git_root_returning(value: str | None) -> Callable[[str], str | None]:
    """A ``find_git_root`` stub answering every cwd with ``value``."""

    def _stub(_cwd: str) -> str | None:
        return value

    return _stub


def test_flag_overrides_config(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(review, "get_config", _config_returning("/from/config"))
    assert resolve_cwd("/from/flag") == "/from/flag"


def test_config_used_when_flag_absent(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(review, "get_config", _config_returning("/from/config"))
    assert resolve_cwd(None) == "/from/config"


def test_defaults_to_process_dir_when_config_unset(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(review, "get_config", _config_returning(None))
    assert resolve_cwd(None) == "."


def test_anchors_at_git_root(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    """A cwd inside the repo resolves to the repo root, not the subdirectory."""
    subdir = tmp_path / "project-documents" / "user"
    subdir.mkdir(parents=True)
    monkeypatch.setattr(review, "get_config", _config_returning(None))
    monkeypatch.setattr(cwd_resolution, "find_git_root", _git_root_returning(str(tmp_path)))
    assert resolve_repo_cwd(str(subdir)) == str(tmp_path)


def test_falls_back_to_resolved_cwd_outside_work_tree(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    monkeypatch.setattr(review, "get_config", _config_returning(None))
    monkeypatch.setattr(cwd_resolution, "find_git_root", _git_root_returning(None))
    assert resolve_repo_cwd(str(tmp_path)) == str(tmp_path)


PLANNED_CWD = "./project-documents/user"


@pytest.mark.parametrize("started_in", [".", "src"])
def test_configured_folder_missing_from_this_repository_is_not_needed(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path, started_in: str
) -> None:
    """Issue #449: the user's config names a folder that this repository does not have."""
    (tmp_path / "src").mkdir()
    subprocess.run(["git", "init", "-q"], cwd=tmp_path, check=True)
    monkeypatch.chdir(tmp_path / started_in)
    monkeypatch.setattr(review, "get_config", _config_returning(PLANNED_CWD))

    assert Path(resolve_repo_cwd(None)).resolve() == tmp_path.resolve()


def test_configured_folder_missing_from_a_bare_clone(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    subprocess.run(["git", "init", "-q", "--bare"], cwd=tmp_path, check=True)
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(review, "get_config", _config_returning(PLANNED_CWD))

    assert Path(resolve_repo_cwd(None)).resolve() == tmp_path.resolve()


@pytest.mark.parametrize(
    "configured", ["/no/such/repo", "../no-such-repo", "~/no-such-repo", "~nosuchuser/repo"]
)
def test_missing_configured_folder_elsewhere_is_an_error(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
    configured: str,
) -> None:
    """It may name another repository, so the current one must not stand in for it."""
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(review, "get_config", _config_returning(configured))

    with pytest.raises(StartFailure) as failure:
        resolve_repo_cwd(None)

    assert failure.value.kind is StartFailureKind.DIRECTORY_MISSING
    message = " ".join(capsys.readouterr().err.split())
    assert configured in message
    assert "config key 'cwd'" in message


def test_missing_flag_folder_is_an_error(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    """A folder the user typed is never replaced, even one inside this repository."""
    monkeypatch.chdir(tmp_path)

    with pytest.raises(StartFailure) as failure:
        resolve_repo_cwd("./typo")

    assert failure.value.kind is StartFailureKind.DIRECTORY_MISSING
    assert "--cwd" in capsys.readouterr().err


def test_home_folder_is_expanded(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    (tmp_path / "repo").mkdir()
    monkeypatch.setenv("HOME", str(tmp_path))

    assert resolve_repo_cwd("~/repo") == str(tmp_path / "repo")
