"""A real git repository holding every hunk shape the changed-line tests need (954 Task 2)."""

from __future__ import annotations

import subprocess
from dataclasses import dataclass
from pathlib import Path

#: The new-side lines the second commit adds in the middle of ``MIDDLE_PATH``.
MIDDLE_HUNK = (40, 44)
#: The new-side position a pure deletion leaves in ``DELETION_PATH``.
DELETION_POSITION = 50
MIDDLE_PATH = "src/a.py"
DELETION_PATH = "src/b.py"
NEW_PATH = "src/new.py"
OLD_NAME = "src/old_name.py"
RENAMED_PATH = "src/new_name.py"
BINARY_PATH = "assets/logo.bin"
YAML_PATH = "config/settings.yaml"
UNTOUCHED_PATH = "src/untouched.py"
#: Length of the files the hunks sit in.
_FILE_LINES = 100


@dataclass(frozen=True)
class GitFixture:
    """The repository and the two commits of its range."""

    repo: Path
    base: str
    head: str

    @property
    def diff_range(self) -> str:
        return f"{self.base}..{self.head}"


def git(repo: Path, *args: str) -> str:
    """Run git in ``repo`` and return stdout; a failure raises."""
    done = subprocess.run(["git", *args], cwd=repo, capture_output=True, text=True, check=True)
    return done.stdout.strip()


def _lines(prefix: str, count: int = _FILE_LINES) -> str:
    return "".join(f"{prefix} line {n}\n" for n in range(1, count + 1))


def _write(repo: Path, relative: str, text: str | bytes) -> None:
    path = repo / relative
    path.parent.mkdir(parents=True, exist_ok=True)
    if isinstance(text, bytes):
        path.write_bytes(text)
    else:
        path.write_text(text)


def build_git_fixture(repo: Path) -> GitFixture:
    """Create ``repo`` with two commits; the second holds every hunk shape.

    Second commit: five lines added at 40-44 of ``src/a.py``; three lines removed from
    ``src/b.py`` leaving new-side position 50; a new file; a rename with an edit; a
    changed binary file; an edited ``.yaml`` file. ``src/untouched.py`` is in both commits.
    """
    repo.mkdir(parents=True, exist_ok=True)
    git(repo, "init", "-q", "-b", "main")
    git(repo, "config", "user.email", "fixture@example.invalid")
    git(repo, "config", "user.name", "Fixture")
    git(repo, "config", "commit.gpgsign", "false")
    a_lines = _lines("a")
    b_lines = _lines("b")
    renamed = _lines("renamed", 30)
    _write(repo, MIDDLE_PATH, a_lines)
    _write(repo, DELETION_PATH, b_lines)
    _write(repo, UNTOUCHED_PATH, _lines("untouched"))
    _write(repo, OLD_NAME, renamed)
    _write(repo, BINARY_PATH, b"\x00\x01\x02binary-one\x00")
    _write(repo, YAML_PATH, "key: one\nother: two\n")
    git(repo, "add", "-A")
    git(repo, "commit", "-q", "-m", "base")
    base = git(repo, "rev-parse", "HEAD")

    a_split = a_lines.splitlines(keepends=True)
    start, end = MIDDLE_HUNK
    added = [f"added line {n}\n" for n in range(start, end + 1)]
    _write(repo, MIDDLE_PATH, "".join(a_split[: start - 1] + added + a_split[start - 1 :]))
    b_split = b_lines.splitlines(keepends=True)
    # Old lines 51-53 go; the new side keeps line 50 as the last line before the gap.
    _write(repo, DELETION_PATH, "".join(b_split[:DELETION_POSITION] + b_split[DELETION_POSITION + 3 :]))
    _write(repo, NEW_PATH, _lines("new", 12))
    git(repo, "mv", OLD_NAME, RENAMED_PATH)
    _write(repo, RENAMED_PATH, renamed.replace("renamed line 15\n", "renamed line 15 edited\n"))
    _write(repo, BINARY_PATH, b"\x00\x01\x02binary-two\x00\xff")
    _write(repo, YAML_PATH, "key: one\nother: changed\n")
    git(repo, "add", "-A")
    git(repo, "commit", "-q", "-m", "change")
    return GitFixture(repo=repo, base=base, head=git(repo, "rev-parse", "HEAD"))
