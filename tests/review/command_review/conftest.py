"""Fixtures of the command review tests."""

from __future__ import annotations

from pathlib import Path

import pytest

from tests.review.command_review.support import CITED_FILE, commit_files


@pytest.fixture
def changed_repo(temp_git_repo: Path, patch_config_paths: dict[str, Path]) -> Path:
    """A repository whose last commit adds the file the good stream cites."""
    commit_files(temp_git_repo, CITED_FILE)
    return temp_git_repo
