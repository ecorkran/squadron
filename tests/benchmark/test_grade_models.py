"""``GradeResult``: measured counts and size caps (slice 425 Task 8, slice 428 D9)."""

from __future__ import annotations

from typing import Any

import pytest
from pydantic import ValidationError

from squadron.metrology.grade_models import (
    DETAIL_MAX_CHARS,
    GRADER_VERSION,
    MAX_LISTED_ITEMS,
    GradeResult,
    SnapshotRef,
    SuppressionCounts,
    check_detail,
)

HASH = "a" * 64


def make_result(**override: Any) -> GradeResult:
    fields: dict[str, Any] = {
        "suite_passed": 10,
        "suite_failed": 0,
        "suite_errors": 0,
        "producer_new_passed": 0,
        "producer_new_failed": 0,
        "config_edits": (),
        "config_edit_count": 0,
        "test_edits": (),
        "test_edit_count": 0,
        "suppressions": SuppressionCounts(),
        "reinstalled": False,
        "lockfile_sha256": None,
        "snapshot": SnapshotRef(sha256=HASH),
        "lint_total": None,
        "type_total": None,
        "reviews": (),
        **override,
    }
    return GradeResult(**fields)


class TestMeasuredCounts:
    def test_the_suite_counts_are_required(self) -> None:
        fields = {name: field for name, field in GradeResult.model_fields.items()}
        for name in ("suite_passed", "suite_failed", "suite_errors"):
            assert fields[name].is_required()

    def test_the_error_detail_is_optional(self) -> None:
        assert make_result().suite_error_detail is None
        assert make_result(suite_errors=1, suite_error_detail="t.py: SyntaxError").suite_errors == 1

    def test_an_error_detail_over_the_cap_fails_validation(self) -> None:
        with pytest.raises(ValidationError, match="detail"):
            make_result(suite_error_detail="x" * (DETAIL_MAX_CHARS + 1))

    def test_grading_decides_no_pass(self) -> None:
        assert "passed" not in GradeResult.model_fields
        assert not hasattr(make_result(), "passed")

    def test_the_grader_version_marks_the_counts_shape(self) -> None:
        assert GRADER_VERSION == 3


class TestCaps:
    @pytest.mark.parametrize(
        ("listing", "count"),
        [("config_edits", "config_edit_count"), ("test_edits", "test_edit_count")],
    )
    def test_a_list_over_the_cap_fails_validation(self, listing: str, count: str) -> None:
        too_many = tuple(f"item-{i}" for i in range(MAX_LISTED_ITEMS + 1))
        with pytest.raises(ValidationError, match=listing):
            make_result(**{listing: too_many, count: len(too_many)})

    def test_a_list_at_the_cap_keeps_its_true_count(self) -> None:
        ids = tuple(f"item-{i}" for i in range(MAX_LISTED_ITEMS))
        result = make_result(test_edits=ids, test_edit_count=51)
        assert len(result.test_edits) == MAX_LISTED_ITEMS
        assert result.test_edit_count == 51

    def test_a_count_below_its_listing_fails_validation(self) -> None:
        with pytest.raises(ValidationError, match="test_edits"):
            make_result(test_edits=("a", "b"), test_edit_count=1)


class TestDetail:
    def test_a_detail_at_the_cap_is_kept(self) -> None:
        detail = "x" * DETAIL_MAX_CHARS
        assert check_detail(detail) == detail

    def test_a_detail_over_the_cap_fails(self) -> None:
        with pytest.raises(ValueError, match="detail"):
            check_detail("x" * (DETAIL_MAX_CHARS + 1))

    def test_no_detail_is_fine(self) -> None:
        assert check_detail(None) is None
