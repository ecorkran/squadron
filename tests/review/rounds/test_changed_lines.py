"""Changed-line ranges from real ``git diff -U0`` output (954 D1)."""

from __future__ import annotations

import logging
from pathlib import Path

import pytest

from squadron.review.persistence import REVIEWS_DIR
from squadron.review.rounds.changed_lines import (
    CHANGED_LINES_MARGIN,
    ChangedLines,
    compute_changed_lines,
    parse_hunk_headers,
    range_end,
    round_exclusions,
)
from tests.review.rounds.git_repo import (
    BINARY_PATH,
    DELETION_PATH,
    MIDDLE_PATH,
    NEW_PATH,
    OLD_NAME,
    RENAMED_PATH,
    UNTOUCHED_PATH,
    YAML_PATH,
    GitFixture,
    build_git_fixture,
    git,
)


@pytest.fixture
def fixture(tmp_path: Path) -> GitFixture:
    return build_git_fixture(tmp_path / "repo")


def _changed(fixture: GitFixture, exclude: tuple[str, ...] = ()) -> ChangedLines:
    changed = compute_changed_lines(fixture.diff_range, str(fixture.repo), exclude)
    assert changed is not None
    return changed


def test_margin_is_the_context_git_shows() -> None:
    assert CHANGED_LINES_MARGIN == 3


def test_middle_hunk(fixture: GitFixture) -> None:
    assert _changed(fixture).ranges[MIDDLE_PATH] == [(40, 44)]


def test_pure_deletion_gives_the_position_and_the_next_line(fixture: GitFixture) -> None:
    assert _changed(fixture).ranges[DELETION_PATH] == [(50, 51)]


def test_new_file_covers_every_line(fixture: GitFixture) -> None:
    assert _changed(fixture).ranges[NEW_PATH] == [(1, 12)]


def test_rename_lists_the_new_path(fixture: GitFixture) -> None:
    changed = _changed(fixture)
    assert RENAMED_PATH in changed.paths
    assert OLD_NAME not in changed.paths
    assert changed.ranges[RENAMED_PATH] == [(15, 15)]


def test_binary_file_is_listed_with_no_hunk(fixture: GitFixture) -> None:
    changed = _changed(fixture)
    assert BINARY_PATH in changed.paths
    assert BINARY_PATH not in changed.ranges


def test_yaml_file_is_present_though_a_template_would_exclude_it(fixture: GitFixture) -> None:
    changed = _changed(fixture)
    assert YAML_PATH in changed.paths
    assert changed.ranges[YAML_PATH] == [(2, 2)]
    assert UNTOUCHED_PATH not in changed.paths


def test_user_diff_settings_do_not_change_what_is_parsed(fixture: GitFixture) -> None:
    expected = _changed(fixture)
    git(fixture.repo, "config", "diff.noprefix", "true")
    git(fixture.repo, "config", "color.ui", "always")
    assert _changed(fixture) == expected


def test_a_textconv_filter_does_not_move_the_ranges(fixture: GitFixture) -> None:
    expected = _changed(fixture).ranges
    (fixture.repo / ".git" / "info" / "attributes").write_text("* diff=doubled\n")
    git(fixture.repo, "config", "diff.doubled.textconv", "sed p")
    assert _changed(fixture).ranges == expected


def test_an_excluded_path_is_absent(fixture: GitFixture) -> None:
    changed = _changed(fixture, exclude=(YAML_PATH,))
    assert YAML_PATH not in changed.paths
    assert YAML_PATH not in changed.ranges
    assert MIDDLE_PATH in changed.paths


def test_header_without_counts_or_trailing_text() -> None:
    text = (
        "diff --git a/x.py b/x.py\n--- a/x.py\n+++ b/x.py\n@@ -7 +9 @@\n-a\n+b\n"
        "\\ No newline at end of file\n"
    )
    assert parse_hunk_headers(text) == {"x.py": [(9, 9)]}


def test_added_line_starting_with_two_pluses_is_not_a_file_header() -> None:
    # An added line "++ b/other.py" and a deleted line "-- a" print as "+++ b/other.py" and "--- a".
    text = (
        "--- a/x.py\n+++ b/x.py\n@@ -3,2 +3,2 @@\n--- a\n-b\n+++ b/other.py\n+c\n@@ -9 +9 @@\n-d\n+e\n"
    )
    assert parse_hunk_headers(text) == {"x.py": [(3, 4), (9, 9)]}


def test_an_untracked_file_is_in_the_working_tree_snapshot_range(fixture: GitFixture) -> None:
    # A slice review with uncommitted work ends its range at a snapshot of the working tree
    # (#395), which includes untracked files; they count as changed, not pre-existing.
    from squadron.review.git_utils import _snapshot_working_tree  # pyright: ignore[reportPrivateUsage]

    (fixture.repo / "uncommitted_new.py").write_text("a = 1\nb = 2\n", encoding="utf-8")
    snapshot = _snapshot_working_tree(str(fixture.repo))
    changed = compute_changed_lines(f"HEAD..{snapshot}", str(fixture.repo))
    assert changed is not None
    assert changed.ranges["uncommitted_new.py"] == [(1, 2)]


def test_deleted_file_has_no_new_side_ranges() -> None:
    text = "--- a/gone.py\n+++ /dev/null\n@@ -1,3 +0,0 @@\n-a\n"
    assert parse_hunk_headers(text) == {}


_DELETE_THEN_ADD = "--- a/m.py\n+++ b/m.py\n@@ -10,2 +9,0 @@\n-x\n-y\n@@ -30,0 +29,2 @@\n+p\n+q\n"


def test_added_only_leaves_a_deletion_only_hunk_out() -> None:
    text = "--- a/d.py\n+++ b/d.py\n@@ -50,2 +49,0 @@\n-x\n-y\n"
    assert parse_hunk_headers(text, added_only=True) == {}
    assert parse_hunk_headers(text) == {"d.py": [(49, 50)]}


def test_added_only_keeps_the_added_hunk_of_a_mixed_file() -> None:
    assert parse_hunk_headers(_DELETE_THEN_ADD, added_only=True) == {"m.py": [(29, 30)]}
    assert parse_hunk_headers(_DELETE_THEN_ADD)["m.py"] == [(9, 10), (29, 30)]


def test_added_only_keeps_a_deletion_only_file_listed_without_ranges(
    fixture: GitFixture,
) -> None:
    changed = compute_changed_lines(fixture.diff_range, str(fixture.repo), added_only=True)
    assert changed is not None
    assert DELETION_PATH in changed.paths
    assert DELETION_PATH not in changed.ranges
    assert changed.ranges[MIDDLE_PATH] == [(40, 44)]


def test_git_failure_returns_none(fixture: GitFixture) -> None:
    assert compute_changed_lines("nosuchref..alsonone", str(fixture.repo)) is None


def test_round_exclusions_name_the_reviews_directory() -> None:
    assert round_exclusions() == (str(REVIEWS_DIR),)


@pytest.mark.parametrize(
    ("diff_range", "end"),
    [("a..b", "b"), ("a...b", "b"), ("abc123", None), ("a..", None)],
)
def test_range_end(diff_range: str, end: str | None) -> None:
    assert range_end(diff_range) == end


def test_git_failure_is_logged_at_debug_only_by_the_caller(
    fixture: GitFixture, caplog: pytest.LogCaptureFixture
) -> None:
    # The WARNING for a failure belongs to apply_gating_scope (Task 4), not to this reader.
    with caplog.at_level(logging.WARNING):
        assert compute_changed_lines("nosuchref..alsonone", str(fixture.repo)) is None
    assert not caplog.records
