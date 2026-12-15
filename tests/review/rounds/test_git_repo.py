"""Smoke test for the changed-line git fixture."""

from __future__ import annotations

from pathlib import Path

from tests.review.rounds.git_repo import (
    BINARY_PATH,
    DELETION_PATH,
    MIDDLE_PATH,
    NEW_PATH,
    RENAMED_PATH,
    UNTOUCHED_PATH,
    YAML_PATH,
    build_git_fixture,
    git,
)


def test_fixture_repository_holds_every_hunk_shape(tmp_path: Path) -> None:
    fixture = build_git_fixture(tmp_path / "repo")

    listed = git(fixture.repo, "diff", "--name-only", fixture.diff_range).splitlines()
    for path in (MIDDLE_PATH, DELETION_PATH, NEW_PATH, RENAMED_PATH, BINARY_PATH, YAML_PATH):
        assert path in listed
    assert UNTOUCHED_PATH not in listed
    assert (fixture.repo / UNTOUCHED_PATH).exists()
    assert git(fixture.repo, "show", f"{fixture.base}:{UNTOUCHED_PATH}")
    assert git(fixture.repo, "diff", "-U0", fixture.diff_range)
