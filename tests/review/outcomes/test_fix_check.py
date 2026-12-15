"""The mechanical check of a ``fixed`` answer (slice 955, D4)."""

from __future__ import annotations

from squadron.review.addressed.screens import RoundDiff
from squadron.review.outcomes.fix_check import check_fixed
from squadron.review.outcomes.vocabulary import FixCheck


def _diff(*paths: str, failed: str | None = None) -> RoundDiff:
    return RoundDiff(
        changed_paths=frozenset(paths),
        is_empty=not paths,
        prior_sha="abc",
        failed_command=failed,
    )


def test_cited_file_changed() -> None:
    assert check_fixed("src/x.py:40", None, [], _diff("src/x.py"), True) is FixCheck.TOUCHED


def test_cited_file_deleted_by_the_round() -> None:
    # git lists a deletion among the changed paths like any other change.
    diff = _diff("src/x.py", "src/y.py")
    assert check_fixed("src/x.py", None, [], diff, True) is FixCheck.TOUCHED


def test_another_file_changed() -> None:
    assert check_fixed("src/x.py:40", None, [], _diff("src/y.py"), True) is FixCheck.UNTOUCHED


def test_nothing_changed() -> None:
    assert check_fixed("src/x.py:40", None, [], _diff(), True) is FixCheck.UNTOUCHED


def test_unverified_location_falls_back_to_the_only_input_file() -> None:
    check = check_fixed("unverified", None, ["docs/design.md"], _diff("docs/design.md"), True)
    assert check is FixCheck.TOUCHED


def test_unverified_location_falls_back_to_the_part_file() -> None:
    check = check_fixed("unverified", "b.md", ["a.md", "b.md"], _diff("b.md"), True)
    assert check is FixCheck.TOUCHED


def test_no_file_cited() -> None:
    check = check_fixed("unverified", None, ["a.md", "b.md"], _diff("a.md"), True)
    assert check is FixCheck.NOT_CHECKED


def test_dirty_base_and_missing_diff() -> None:
    changed = _diff("src/x.py")
    assert check_fixed("src/x.py", None, [], changed, False) is FixCheck.NOT_CHECKED
    assert check_fixed("src/x.py", None, [], None, True) is FixCheck.NOT_CHECKED
    failed = _diff(failed="git diff abc")
    assert check_fixed("src/x.py", None, [], failed, True) is FixCheck.NOT_CHECKED
