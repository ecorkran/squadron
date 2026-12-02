"""The git reads for defect attribution (slice 427 Data Flow, D4, D6).

``DefectGit`` is the only slice-427 code that runs git. Every call goes through
``checked_git``, so a failure is a ``GitHistoryError`` naming the command, and output a
parser cannot read raises the same error. Nothing is skipped silently.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

from squadron.review.git_utils import run_git
from squadron.stats.defect_rules import is_counted_path, is_fix_subject, writer_label
from squadron.stats.git_history import GitHistoryError, GitRunner, checked_git

# A repository's own settings must not change what the parsers see (D6).
_PINNED_CONFIG = [
    "-c", "diff.algorithm=myers",
    "-c", "color.ui=never",
    "-c", "log.showSignature=false",
    "-c", "core.quotePath=false",
]  # fmt: skip
_HEADER_START = "\x01"
_FIELD_SEP = "\x1f"
_TRAILER_SEP = "\x1e"
_LOG_FORMAT = (
    f"--format={_HEADER_START}%H{_FIELD_SEP}%P{_FIELD_SEP}%aI{_FIELD_SEP}%s{_FIELD_SEP}"
    "%(trailers:key=Co-Authored-By,valueonly,separator=%x1e)"
)
_HUNK = re.compile(r"^@@ -(\d+)(?:,(\d+))? \+\d+(?:,\d+)? @@")
_BLAME_HEADER = re.compile(r"^([0-9a-f]{40}) \d+ \d+(?: \d+)?$")
# Raw diff statuses whose old side is a file the fix changed in place.
_EDITED = frozenset("MRT")
_DELETED = "D"
_RENAMED = frozenset("RC")


@dataclass(frozen=True)
class DefectCommit:
    """One non-merge commit as the commit pass reads it."""

    sha: str
    parent: str | None  # first parent; None for a root commit
    authored_at: datetime
    writer: str
    is_fix: bool
    lines_added: int  # in counted files only (D3)


@dataclass(frozen=True)
class _Changed:
    old_path: str
    old_blob: str
    new_blob: str
    status: str


class DefectGit:
    """Reads one repository for ``sq stats defects``."""

    def __init__(self, repo_root: Path, run: GitRunner = run_git) -> None:
        self._root = repo_root
        self._run = run

    def check(self) -> datetime:
        """Refuse a shallow clone or an empty repository; return ``HEAD``'s author date."""
        if self._git(["rev-parse", "--is-shallow-repository"]).strip() == "true":
            raise self._error("is a shallow clone; blame needs the full history", "rev-parse")
        return datetime.fromisoformat(self._git(["log", "-1", "--format=%aI", "HEAD"]).strip())

    def commits(self) -> list[DefectCommit]:
        """Every non-merge commit reachable from ``HEAD``, newest first."""
        out = self._git(
            ["log", "HEAD", "--no-merges", "--numstat", "-M", "-z", "--no-color", _LOG_FORMAT]
        )
        return [self._parse_commit(chunk) for chunk in out.split(_HEADER_START) if chunk.strip()]

    def fixed_lines(self, fix: DefectCommit) -> list[str]:
        """The sha that wrote each counted line ``fix`` changed, one entry per line."""
        if fix.parent is None:
            return []
        shas: list[str] = []
        for changed in self._changed_files(fix.parent, fix.sha):
            if changed.status == _DELETED:
                shas += self._blame(fix.parent, changed.old_path, [])
                continue
            ranges = self._old_ranges(changed)
            if ranges:
                shas += self._blame(fix.parent, changed.old_path, ranges)
        return shas

    def _parse_commit(self, chunk: str) -> DefectCommit:
        header, _, stats = chunk.partition("\0")
        fields = header.split(_FIELD_SEP)
        if len(fields) != 5:
            raise self._error(f"log header has {len(fields)} fields, expected 5: {header!r}", "log")
        sha, parents, authored, subject, trailers = fields
        return DefectCommit(
            sha=sha,
            parent=parents.split()[0] if parents.strip() else None,
            authored_at=datetime.fromisoformat(authored),
            writer=writer_label(trailers.split(_TRAILER_SEP)),
            is_fix=is_fix_subject(subject),
            lines_added=self._added_lines(stats.lstrip("\n")),
        )

    def _added_lines(self, numstat: str) -> int:
        """Sum the added lines of counted paths in ``-z`` numstat output."""
        tokens = numstat.split("\0")
        total, index = 0, 0
        while index < len(tokens):
            entry = tokens[index].strip("\n")
            index += 1
            if not entry:
                continue
            parts = entry.split("\t")
            if len(parts) != 3:
                raise self._error(f"numstat entry not readable: {entry!r}", "log")
            added, _, path = parts
            if not path:  # a rename: old and new paths follow as their own tokens
                path = tokens[index + 1]
                index += 2
            if added != "-" and is_counted_path(path):
                total += int(added)
        return total

    def _changed_files(self, parent: str, fix: str) -> list[_Changed]:
        out = self._git(["diff", "--raw", "-z", "--no-abbrev", "-M", "--no-color", parent, fix])
        tokens = out.split("\0")
        changed: list[_Changed] = []
        index = 0
        while index < len(tokens):
            meta = tokens[index]
            index += 1
            if not meta.strip():
                continue
            parts = meta.lstrip(":").split()
            if not meta.startswith(":") or len(parts) != 5:
                raise self._error(f"raw diff entry not readable: {meta!r}", "diff")
            _, _, old_blob, new_blob, status = parts
            old_path = tokens[index]
            index += 2 if status[0] in _RENAMED else 1
            if (status[0] in _EDITED or status[0] == _DELETED) and is_counted_path(old_path):
                changed.append(_Changed(old_path, old_blob, new_blob, status[0]))
        return changed

    def _old_ranges(self, changed: _Changed) -> list[tuple[int, int]]:
        """(start, count) of the old-side lines a modified file's hunks changed."""
        out = self._git(
            [
                "diff",
                "-U0",
                "--no-color",
                "--no-ext-diff",
                "--no-textconv",
                changed.old_blob,
                changed.new_blob,
            ]
        )
        ranges: list[tuple[int, int]] = []
        for line in out.splitlines():
            if not line.startswith("@@"):
                continue
            match = _HUNK.match(line)
            if match is None:
                raise self._error(f"hunk header not readable: {line!r}", "diff")
            count = 1 if match.group(2) is None else int(match.group(2))
            if count:
                ranges.append((int(match.group(1)), count))
        return ranges

    def _blame(self, parent: str, path: str, ranges: list[tuple[int, int]]) -> list[str]:
        """The sha of each blamed line; the whole file when ``ranges`` is empty."""
        line_args = [arg for start, count in ranges for arg in ("-L", f"{start},+{count}")]
        out = self._git(["blame", "--porcelain", "--ignore-revs-file=", *line_args, parent, "--", path])
        return [m.group(1) for line in out.splitlines() if (m := _BLAME_HEADER.match(line))]

    def _git(self, args: list[str]) -> str:
        return checked_git(self._run, self._root, [*_PINNED_CONFIG, *args])

    def _error(self, message: str, command: str) -> GitHistoryError:
        return GitHistoryError(f"{self._root} {message}", command=f"git {command}", cwd=self._root)
