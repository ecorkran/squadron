"""Tests for the one lookup of files squadron ships from outside ``src/`` (slice 480 D7)."""

from __future__ import annotations

from pathlib import Path

import pytest
import typer

from squadron import bundled
from squadron.bundled import bundled_path
from squadron.cli.commands.install import get_commands_source
from squadron.skills.models import PackEntry, SkillSourceError
from squadron.skills.resolver import resolve_source


@pytest.fixture
def repo_root(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """An empty checkout whose package root is ``<repo>/src/squadron``."""
    root = tmp_path / "repo"
    package = root / "src" / "squadron"
    package.mkdir(parents=True)
    monkeypatch.setattr(bundled, "_package_root", lambda: package)
    return root


def _write(root: Path, relative: str) -> Path:
    path = root / relative
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("content")
    return path


@pytest.mark.parametrize("relative", ["docs/page.md", "docs"], ids=["file", "directory"])
class TestLookup:
    def test_found_in_the_package(self, repo_root: Path, relative: str) -> None:
        package = repo_root / "src" / "squadron"
        _write(package, "docs/page.md")
        assert bundled_path(relative) == package / relative

    def test_found_only_at_the_repository_root(self, repo_root: Path, relative: str) -> None:
        _write(repo_root, "docs/page.md")
        assert bundled_path(relative) == repo_root / relative

    def test_the_package_wins(self, repo_root: Path, relative: str) -> None:
        package = repo_root / "src" / "squadron"
        _write(package, "docs/page.md")
        _write(repo_root, "docs/page.md")
        assert bundled_path(relative) == package / relative

    def test_found_in_neither(self, repo_root: Path, relative: str) -> None:
        assert bundled_path(relative) is None


def test_an_empty_package_directory_falls_through(repo_root: Path) -> None:
    (repo_root / "src" / "squadron" / "docs").mkdir()
    _write(repo_root, "docs/page.md")
    assert bundled_path("docs") == repo_root / "docs"


def test_an_empty_directory_in_both_places_is_missing(repo_root: Path) -> None:
    (repo_root / "src" / "squadron" / "docs").mkdir()
    (repo_root / "docs").mkdir()
    assert bundled_path("docs") is None


@pytest.mark.parametrize("a_file_instead", [False, True])
def test_commands_source_exits_one_when_nothing_is_bundled(
    repo_root: Path, capsys: pytest.CaptureFixture[str], a_file_instead: bool
) -> None:
    if a_file_instead:
        _write(repo_root, "commands")
    with pytest.raises(typer.Exit) as exc_info:
        get_commands_source()
    assert exc_info.value.exit_code == 1
    assert "Could not locate bundled command files" in capsys.readouterr().out


@pytest.mark.parametrize("a_file_instead", [False, True])
def test_bundled_pack_error_names_the_pack(repo_root: Path, a_file_instead: bool) -> None:
    if a_file_instead:
        _write(repo_root, "commands/mypack")
    with pytest.raises(SkillSourceError, match="Bundled pack 'mypack' not found"):
        resolve_source(PackEntry(source="bundled", prefix="mypack"), "mypack")
