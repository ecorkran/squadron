"""``DefectGit`` against real repositories built in ``tmp_path`` (slice 427 Data Flow)."""

from __future__ import annotations

import subprocess
from pathlib import Path

import pytest

from squadron.stats.defect_git import DefectCommit, DefectGit
from squadron.stats.git_history import GitHistoryError
from tests.stats.repo_support import StatsRepo

SONNET = "Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>"
OPUS = "Co-Authored-By: Claude Opus 5.5 (1M context) <noreply@anthropic.com>"
TEN = "".join(f"a{n}\n" for n in range(1, 11))


def _msg(subject: str, trailer: str | None = None) -> str:
    return subject if trailer is None else f"{subject}\n\n{trailer}"


def _by_sha(reader: DefectGit) -> dict[str, DefectCommit]:
    return {commit.sha: commit for commit in reader.commits()}


def test_commit_pass_reads_writer_fix_flag_and_counted_lines(tmp_path: Path) -> None:
    repo = StatsRepo(tmp_path / "r")
    first = repo.commit(
        _msg("feat: add", SONNET),
        {"app.py": TEN, "tests/test_app.py": "x\n", "README.md": "doc\n"},
        "2026-01-01T12:00:00",
    )
    fix = repo.commit("fix: one line", {"app.py": TEN.replace("a2", "b2")}, "2026-01-02T12:00:00")
    commits = _by_sha(DefectGit(repo.root))
    assert commits[first].writer == "claude-sonnet-5-5"
    assert commits[first].lines_added == 10
    assert commits[first].parent is None
    assert not commits[first].is_fix
    assert commits[fix].writer == "(no trailer)"
    assert commits[fix].is_fix
    assert commits[fix].parent == first


def test_fixed_lines_blame_each_changed_line_to_its_writer(tmp_path: Path) -> None:
    repo = StatsRepo(tmp_path / "r")
    sonnet = repo.commit(_msg("feat: add", SONNET), {"app.py": TEN}, "2026-01-01T12:00:00")
    opus = repo.commit(_msg("feat: more", OPUS), {"app.py": TEN + "b1\nb2\n"}, "2026-01-02T12:00:00")
    fixed = TEN.replace("a2\n", "a2 fixed\n").replace("a3\n", "a3 fixed\n") + "b1 fixed\nb2\n"
    fix = repo.commit("fix: three lines", {"app.py": fixed}, "2026-01-03T12:00:00")
    reader = DefectGit(repo.root)
    shas = reader.fixed_lines(_by_sha(reader)[fix])
    assert sorted(shas) == sorted([sonnet, sonnet, opus])


def test_deleted_file_is_charged_whole(tmp_path: Path) -> None:
    repo = StatsRepo(tmp_path / "r")
    writer = repo.commit(_msg("feat: add", SONNET), {"gone.py": "x\ny\n"}, "2026-01-01T12:00:00")
    fix = repo.commit("fix: remove", {"gone.py": None}, "2026-01-02T12:00:00")
    reader = DefectGit(repo.root)
    assert reader.fixed_lines(_by_sha(reader)[fix]) == [writer, writer]


def test_renamed_then_fixed_file_charges_the_original_writer(tmp_path: Path) -> None:
    repo = StatsRepo(tmp_path / "r")
    writer = repo.commit(_msg("feat: add", SONNET), {"old name.py": TEN}, "2026-01-01T12:00:00")
    moved = repo.move("refactor: rename", "old name.py", "new.py", "2026-01-02T12:00:00")
    fix = repo.commit("fix: one", {"new.py": TEN.replace("a5", "b5")}, "2026-01-03T12:00:00")
    reader = DefectGit(repo.root)
    commits = _by_sha(reader)
    assert commits[moved].lines_added == 0
    assert reader.fixed_lines(commits[fix]) == [writer]


def test_root_fix_and_add_only_fix_have_nothing_to_blame(tmp_path: Path) -> None:
    repo = StatsRepo(tmp_path / "r")
    root = repo.commit("fix: start", {"a.py": "x\n"}, "2026-01-01T12:00:00")
    add_only = repo.commit("fix: add file", {"b.py": "y\n", "a.py": "x\nz\n"}, "2026-01-02T12:00:00")
    reader = DefectGit(repo.root)
    commits = _by_sha(reader)
    assert reader.fixed_lines(commits[root]) == []
    assert reader.fixed_lines(commits[add_only]) == []


def test_check_returns_head_date(tmp_path: Path) -> None:
    repo = StatsRepo(tmp_path / "r")
    repo.commit("feat: a", {"a.py": "x\n"}, "2026-01-01T12:00:00+00:00")
    assert DefectGit(repo.root).check().isoformat() == "2026-01-01T12:00:00+00:00"


def test_check_refuses_empty_repository(tmp_path: Path) -> None:
    repo = StatsRepo(tmp_path / "r")
    with pytest.raises(GitHistoryError):
        DefectGit(repo.root).check()


def test_check_refuses_shallow_clone(tmp_path: Path) -> None:
    repo = StatsRepo(tmp_path / "r")
    repo.commit("feat: a", {"a.py": "x\n"}, "2026-01-01T12:00:00")
    repo.commit("feat: b", {"a.py": "y\n"}, "2026-01-02T12:00:00")
    shallow = tmp_path / "shallow"
    subprocess.run(
        ["git", "clone", "-q", "--depth", "1", f"file://{repo.root}", str(shallow)], check=True
    )
    with pytest.raises(GitHistoryError, match="shallow"):
        DefectGit(shallow).check()
