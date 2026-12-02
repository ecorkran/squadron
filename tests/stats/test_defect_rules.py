"""Slice 427's pure rules: fix subjects (D2), counted paths (D3), writer labels (D1)."""

from __future__ import annotations

import pytest

from squadron.stats.defect_rules import NO_TRAILER, is_counted_path, is_fix_subject, writer_label


@pytest.mark.parametrize(
    "subject",
    [
        "fix: stage the slice design in tasks commits",
        "fix(cli): x",
        "fix!: x",
        "fix(cli)!: x",
        "Fix crash on empty input",
        "Hotfix: y",
        "bugfix: z",
        "fixed",
    ],
)
def test_fix_subjects(subject: str) -> None:
    assert is_fix_subject(subject)


@pytest.mark.parametrize(
    "subject", ["fixture: add data", "prefix: x", "fixup! feat: y", "feat: fix later", ""]
)
def test_non_fix_subjects(subject: str) -> None:
    assert not is_fix_subject(subject)


@pytest.mark.parametrize(
    ("path", "counted"),
    [
        ("src/squadron/stats/defect_git.py", True),
        ("web/app.TSX", True),
        ("tests/stats/test_x.py", False),
        ("src/__tests__/x.ts", False),
        ("src/thing_test.go", False),
        ("src/thing.test.ts", False),
        ("src/thing.spec.js", False),
        ("conftest.py", False),
        ("test_top.py", False),
        ("README.md", False),
        ("data/x.json", False),
        ("src/contest.py", True),
    ],
)
def test_counted_paths(path: str, counted: bool) -> None:
    assert is_counted_path(path) is counted


def test_writer_labels_normalize_across_sources() -> None:
    session = writer_label(["Claude Opus 4.6 (1M context) <noreply@anthropic.com>"])
    pipeline = writer_label(["claude-opus-4-6 (high)"])
    assert session == pipeline == "claude-opus-4-6"


def test_two_trailers_join_sorted() -> None:
    label = writer_label(["Claude Sonnet 5.5 <a@x>", "Claude Opus 5.5 <b@x>"])
    assert label == "claude-opus-5-5 + claude-sonnet-5-5"


@pytest.mark.parametrize("values", [[], [""], ["  "]])
def test_no_trailer(values: list[str]) -> None:
    assert writer_label(values) == NO_TRAILER
