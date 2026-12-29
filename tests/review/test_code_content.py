"""Comparing code trees in real temporary repositories (204 D1, D2)."""

from __future__ import annotations

import logging
from pathlib import Path

import pytest

from squadron.review import code_content
from squadron.review.code_content import (
    DEVLOG_FILE,
    difference_base_tree,
    differing_code_files,
    is_code_path,
    project_prefix,
    range_end_tree,
    same_code,
    tree_of,
    unreviewed_files,
    working_code_tree,
)
from squadron.review.git_utils import DiffRangeUnresolvedError, snapshot_working_tree
from tests.conftest import run_test_git

BRANCH = "105-slice.sample"
MISSING_TREE = "1" * 40


def _write(repo: Path, files: dict[str, str | None]) -> None:
    """Write each file; ``None`` deletes it."""
    for name, text in files.items():
        path = repo / name
        if text is None:
            path.unlink()
            continue
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text)


def _commit(repo: Path, files: dict[str, str | None], message: str = "change") -> str:
    """Commit ``files`` and return the commit's tree."""
    _write(repo, files)
    run_test_git(repo, "add", "-A")
    run_test_git(repo, "commit", "-q", "-m", message)
    return run_test_git(repo, "rev-parse", "HEAD^{tree}").strip()


@pytest.fixture
def repo(temp_git_repo: Path) -> Path:
    """``main`` with shared code, and the slice branch checked out with the slice's own code."""
    _commit(temp_git_repo, {"shared.py": "shared = 1\n", "other.py": "other = 1\n"})
    run_test_git(temp_git_repo, "checkout", "-q", "-b", BRANCH)
    _commit(temp_git_repo, {"slice.py": "slice = 1\n", "second.py": "second = 1\n"})
    return temp_git_repo


def _reviewed(repo: Path) -> str:
    tree = tree_of("HEAD", str(repo))
    assert tree is not None
    return tree


def _unreviewed(repo: Path, reviewed: str) -> list[str] | None:
    return unreviewed_files(reviewed, BRANCH, "main", str(repo))


def _commit_on_main(repo: Path, files: dict[str, str | None]) -> None:
    run_test_git(repo, "checkout", "-q", "main")
    _commit(repo, files, "target work")
    run_test_git(repo, "checkout", "-q", BRANCH)


# --- what counts as code ---------------------------------------------------------------


@pytest.mark.parametrize(
    ("path", "prefix", "expected"),
    [
        ("src/a.py", "", True),
        ("project-documents/user/reviews/r.md", "", False),
        ("project-documents", "", False),
        ("project-documents-extra/a.py", "", True),
        ("DEVLOG.md", "", False),
        ("docs/DEVLOG.md", "", True),
        ("app/project-documents/a.md", "app/", False),
        ("app/DEVLOG.md", "app/", False),
        ("DEVLOG.md", "app/", True),
        ("project-documents/a.md", "app/", True),
    ],
)
def test_is_code_path(path: str, prefix: str, expected: bool) -> None:
    assert is_code_path(path, prefix) is expected


def test_project_prefix(repo: Path, tmp_path: Path) -> None:
    (repo / "app").mkdir()
    assert project_prefix(str(repo)) == ""
    assert project_prefix(str(repo / "app")) == "app/"
    assert project_prefix(str(tmp_path)) is None


def test_only_documents_changed_after_the_review(repo: Path) -> None:
    reviewed = _reviewed(repo)
    _commit(repo, {"project-documents/user/reviews/105.md": "r\n", DEVLOG_FILE: "log\n"})
    assert _unreviewed(repo, reviewed) == []
    assert same_code(reviewed, BRANCH, str(repo))


def test_a_project_in_a_subdirectory_leaves_out_its_own_documents_only(repo: Path) -> None:
    _commit(repo, {"app/main.py": "main = 1\n"})
    reviewed = _reviewed(repo)
    app = str(repo / "app")
    _commit(repo, {"app/project-documents/user/reviews/105.md": "r\n", "app/DEVLOG.md": "log\n"})
    assert unreviewed_files(reviewed, BRANCH, "main", app) == []
    _commit(repo, {DEVLOG_FILE: "another project's log\n"})
    assert unreviewed_files(reviewed, BRANCH, "main", app) == [DEVLOG_FILE]


def test_the_comparison_covers_the_whole_repository_from_a_subdirectory(repo: Path) -> None:
    _commit(repo, {"app/main.py": "main = 1\n"})
    reviewed = _reviewed(repo)
    _commit(repo, {"slice.py": "slice = 2\n"})
    run_test_git(repo, "config", "diff.relative", "true")
    assert unreviewed_files(reviewed, BRANCH, "main", str(repo / "app")) == ["slice.py"]


def test_also_exclude_leaves_out_more(repo: Path) -> None:
    reviewed = _reviewed(repo)
    _commit(repo, {"slice.py": "slice = 2\n", "conf/a.toml": "a = 1\n"})
    assert differing_code_files(reviewed, BRANCH, str(repo)) == ["conf/a.toml", "slice.py"]
    shown = differing_code_files(reviewed, BRANCH, str(repo), also_exclude=["*.toml"])
    assert shown == ["slice.py"]


# --- unreviewed files -------------------------------------------------------------------


def test_a_deleted_reviewed_file_differs(repo: Path) -> None:
    _commit_on_main(repo, {"slice.py": "target = 1\n"})
    reviewed = _reviewed(repo)
    _commit(repo, {"slice.py": None})
    assert _unreviewed(repo, reviewed) == ["slice.py"]


def test_deleting_a_file_the_target_also_lacks_brings_nothing(repo: Path) -> None:
    reviewed = _reviewed(repo)
    _commit(repo, {"slice.py": None})
    assert _unreviewed(repo, reviewed) == []


def test_a_renamed_file_is_unreviewed_under_both_names(repo: Path) -> None:
    reviewed = _reviewed(repo)
    _commit(repo, {"shared.py": None, "renamed.py": "shared = 1\n"})
    assert _unreviewed(repo, reviewed) == ["renamed.py", "shared.py"]


def test_a_file_put_back_to_the_targets_version_is_not_unreviewed(repo: Path) -> None:
    _commit(repo, {"shared.py": "shared = 2\n"})
    reviewed = _reviewed(repo)
    _commit(repo, {"shared.py": "shared = 1\n"})
    assert differing_code_files(reviewed, BRANCH, str(repo)) == ["shared.py"]
    assert _unreviewed(repo, reviewed) == []


def test_a_target_change_is_not_the_slices_before_or_after_the_catch_up(repo: Path) -> None:
    reviewed = _reviewed(repo)
    _commit_on_main(repo, {"other.py": "other = 2\n"})
    assert _unreviewed(repo, reviewed) == []
    run_test_git(repo, "merge", "-q", "--no-edit", "main")
    assert differing_code_files(reviewed, BRANCH, str(repo)) == ["other.py"]
    assert _unreviewed(repo, reviewed) == []


def test_a_file_both_sides_changed_is_unreviewed(repo: Path) -> None:
    _commit(repo, {"shared.py": "slice_line = 1\n\n\n\n\nshared = 1\n"})
    reviewed = _reviewed(repo)
    _commit_on_main(repo, {"shared.py": "shared = 1\n\n\n\n\ntarget_line = 1\n"})
    run_test_git(repo, "merge", "-q", "--no-edit", "-X", "ours", "main")
    _commit(repo, {"shared.py": "slice_line = 1\nshared = 1\ntarget_line = 1\n"})
    assert _unreviewed(repo, reviewed) == ["shared.py"]


def test_a_moved_submodule_pointer_is_a_difference(repo: Path) -> None:
    head = run_test_git(repo, "rev-parse", "HEAD").strip()
    parent = run_test_git(repo, "rev-parse", "HEAD^").strip()
    run_test_git(repo, "update-index", "--add", "--cacheinfo", f"160000,{parent},sub")
    run_test_git(repo, "commit", "-q", "-m", "pointer")
    reviewed = _reviewed(repo)
    run_test_git(repo, "update-index", "--cacheinfo", f"160000,{head},sub")
    run_test_git(repo, "commit", "-q", "-m", "move pointer")
    run_test_git(repo, "config", "diff.ignoreSubmodules", "all")
    assert _unreviewed(repo, reviewed) == ["sub"]


# --- unknown answers --------------------------------------------------------------------


def _warnings(caplog: pytest.LogCaptureFixture) -> list[str]:
    return [
        record.getMessage()
        for record in caplog.records
        if record.name == code_content.__name__ and record.levelno == logging.WARNING
    ]


def test_a_tree_git_does_not_have_is_unknown(repo: Path, caplog: pytest.LogCaptureFixture) -> None:
    assert _unreviewed(repo, MISSING_TREE) is None
    assert len(_warnings(caplog)) == 1
    assert MISSING_TREE in _warnings(caplog)[0]
    assert not same_code(MISSING_TREE, BRANCH, str(repo))
    assert tree_of(MISSING_TREE, str(repo)) is None


def test_a_git_timeout_is_unknown(
    repo: Path, caplog: pytest.LogCaptureFixture, monkeypatch: pytest.MonkeyPatch
) -> None:
    real = code_content.run_git

    def times_out(args: list[str], *, cwd: str) -> object:
        return None if args[0] == "diff" else real(args, cwd=cwd)

    monkeypatch.setattr(code_content, "run_git", times_out)
    reviewed = "HEAD"
    assert differing_code_files(reviewed, BRANCH, str(repo)) is None
    assert ["timed out" in text for text in _warnings(caplog)] == [True]
    assert not same_code(reviewed, BRANCH, str(repo))
    assert _unreviewed(repo, reviewed) is None


# --- the base of a difference review ----------------------------------------------------


def test_the_base_tree_shows_exactly_the_given_files(repo: Path) -> None:
    _commit(repo, {"with space.py": "space = 1\n", "gone.py": "gone = 1\n"})
    reviewed = _reviewed(repo)
    _commit(
        repo,
        {
            "slice.py": "slice = 2\n",
            "with space.py": "space = 2\n",
            "added.py": "added = 1\n",
            "gone.py": None,
            "second.py": "second = 2\n",
        },
    )
    (repo / "slice.py").write_text("uncommitted = 1\n")
    (repo / "staged.py").write_text("staged = 1\n")
    run_test_git(repo, "add", "staged.py")
    before = run_test_git(repo, "status", "--porcelain")
    files = ["added.py", "gone.py", "slice.py", "with space.py"]
    base = difference_base_tree(BRANCH, reviewed, files, str(repo))
    assert base is not None
    assert differing_code_files(base, BRANCH, str(repo)) == files
    assert run_test_git(repo, "status", "--porcelain") == before
    assert run_test_git(repo, "show", f"{base}:slice.py") == "slice = 1\n"


def test_the_base_tree_with_a_file_where_a_directory_was(repo: Path) -> None:
    _commit(repo, {"thing/part.py": "part = 1\n"})
    reviewed = _reviewed(repo)
    _write(repo, {"thing/part.py": None})
    (repo / "thing").rmdir()
    _commit(repo, {"thing": "now a file\n"})
    files = ["thing", "thing/part.py"]
    base = difference_base_tree(BRANCH, reviewed, files, str(repo))
    assert base is not None
    assert differing_code_files(base, BRANCH, str(repo)) == files


def test_the_base_tree_from_a_subdirectory(repo: Path) -> None:
    _commit(repo, {"app/main.py": "main = 1\n"})
    reviewed = _reviewed(repo)
    _commit(repo, {"app/main.py": "main = 2\n", "slice.py": "slice = 2\n"})
    app = str(repo / "app")
    base = difference_base_tree(BRANCH, reviewed, ["app/main.py", "slice.py"], app)
    assert base is not None
    assert differing_code_files(base, BRANCH, app) == ["app/main.py", "slice.py"]


def test_no_base_tree_from_a_tree_git_lacks(repo: Path, caplog: pytest.LogCaptureFixture) -> None:
    assert difference_base_tree(BRANCH, MISSING_TREE, ["slice.py"], str(repo)) is None
    assert any("cannot build the difference review's base" in text for text in _warnings(caplog))


def test_no_base_tree_that_would_miss_a_file(repo: Path, caplog: pytest.LogCaptureFixture) -> None:
    reviewed = _reviewed(repo)
    _commit(repo, {"slice.py": "slice = 2\n"})
    files = ["slice.py", "not-in-either.py"]
    assert difference_base_tree(BRANCH, reviewed, files, str(repo)) is None
    assert any("does not show exactly" in text for text in _warnings(caplog))


# --- the tree a review or check records -------------------------------------------------


def test_range_end_tree_of_a_commit_a_branch_and_a_snapshot(repo: Path) -> None:
    cwd = str(repo)
    head = run_test_git(repo, "rev-parse", "HEAD").strip()
    committed = _reviewed(repo)
    assert range_end_tree(f"main..{head}", cwd) == committed
    assert range_end_tree(f"main...{BRANCH}", cwd) == committed
    (repo / "slice.py").write_text("slice = 2\n")
    snapshot = snapshot_working_tree(cwd)
    assert range_end_tree(f"main..{snapshot}", cwd) == snapshot
    assert range_end_tree("main", cwd) is None
    assert range_end_tree("main..no-such-ref", cwd) is None


def test_working_code_tree(repo: Path, tmp_path: Path) -> None:
    assert working_code_tree(str(repo)) == _reviewed(repo)
    (repo / "new.py").write_text("new = 1\n")
    dirty = working_code_tree(str(repo))
    assert dirty == _commit(repo, {})
    with pytest.raises(DiffRangeUnresolvedError):
        working_code_tree(str(tmp_path))
