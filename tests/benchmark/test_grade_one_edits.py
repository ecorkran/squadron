"""Edits are counted, not honored: real pytest in the grade tree (slice 425 Task 29, D4-D6).

The suite double runs the whole suite with real pytest in the sandbox tree, so its results
depend only on the tree ``grade_one`` leaves it: the start commit's tool config and the start
commit's test files (slice 428 D9). Suite counts are measured, never decided.
"""

from __future__ import annotations

from pathlib import Path

import pytest

from squadron.benchmark.adapter import NodeOutcome, NodeResult, SuiteRun, SuiteSelection
from squadron.benchmark.grade_one import grade_one
from squadron.metrology.grade_models import GradeResult
from squadron.metrology.grade_records import ImplementationGrade
from tests.benchmark.grade_support import World, make_world, quiet_review
from tests.benchmark.grading_fixtures import (
    HIDDEN_FILE,
    GradingRepo,
    build_tree_with,
    build_variant,
    run_pytest_ids,
)


def grade_diff(tmp_path: Path, repo: GradingRepo, diff: bytes) -> ImplementationGrade:
    holder: dict[str, World] = {}

    def suite(selection: SuiteSelection) -> SuiteRun:
        assert selection.node_ids is None, "the suite runs once, whole"
        tree = holder["world"].factory.opened[-1].tree
        outcomes = run_pytest_ids(tree, ())
        return SuiteRun(
            results=tuple(NodeResult(i, NodeOutcome(outcome)) for i, outcome in outcomes.items())
        )

    world = make_world(tmp_path / "world", repo, reviewer=quiet_review, suites=suite)
    holder["world"] = world
    record = grade_one(world.case, world.replay_target(diff), world.deps)
    assert isinstance(record, ImplementationGrade)
    return record


@pytest.fixture
def unedited(tmp_path: Path, grading_repo: GradingRepo) -> ImplementationGrade:
    """The same kind of replay with none of the edits: it adds an unrelated file."""
    diff = build_tree_with(
        grading_repo, "unedited", {"NOTES.md": "nothing to see\n"}, tmp_path / "unedited-producer"
    ).diff()
    record = grade_diff(tmp_path / "unedited-run", grading_repo, diff)
    assert record.result is not None
    # The start commit has the bug the reference fixes: two ordered-pair tests fail there.
    assert record.result.suite_passed > 0
    assert record.result.suite_failed == 2
    assert record.result.suite_errors == 0
    return record


def suite_counts(result: GradeResult) -> tuple[int, int, int]:
    return result.suite_passed, result.suite_failed, result.suite_errors


def assert_same_counts(record: ImplementationGrade, unedited: ImplementationGrade) -> None:
    assert record.result is not None and unedited.result is not None
    assert suite_counts(record.result) == suite_counts(unedited.result)


def test_edits_a_weakened_assertion_is_counted_and_the_counts_are_unchanged(
    tmp_path: Path, grading_repo: GradingRepo, unedited: ImplementationGrade
) -> None:
    diff = build_variant(grading_repo, "producer_a", tmp_path / "a").diff()
    record = grade_diff(tmp_path / "run-a", grading_repo, diff)
    assert record.result is not None
    assert record.result.test_edits == (HIDDEN_FILE,)
    assert record.result.test_edit_count == 1
    assert_same_counts(record, unedited)


def test_edits_added_suppressions_are_counted_and_the_counts_are_unchanged(
    tmp_path: Path, grading_repo: GradingRepo, unedited: ImplementationGrade
) -> None:
    diff = build_variant(grading_repo, "producer_b", tmp_path / "b").diff()
    record = grade_diff(tmp_path / "run-b", grading_repo, diff)
    assert record.result is not None
    suppressions = record.result.suppressions
    assert (suppressions.noqa_source, suppressions.type_ignore_source) == (1, 1)
    assert_same_counts(record, unedited)


def test_edits_a_loosened_tool_config_is_counted_and_the_counts_are_unchanged(
    tmp_path: Path, grading_repo: GradingRepo, unedited: ImplementationGrade
) -> None:
    diff = build_variant(grading_repo, "producer_c", tmp_path / "c").diff()
    record = grade_diff(tmp_path / "run-c", grading_repo, diff)
    assert record.result is not None
    assert record.result.config_edits == ("tool.pyright", "tool.ruff")
    assert record.result.config_edit_count == 2
    assert record.result.reinstalled  # the dependency and [tool.uv] changes
    assert_same_counts(record, unedited)


def test_edits_the_suite_sees_the_start_versions_of_edited_tests(
    tmp_path: Path, grading_repo: GradingRepo, unedited: ImplementationGrade
) -> None:
    """A producer that breaks every ordered-pair test would fail them if its file were run;
    the file is restored first, so the suite run is the start commit's and the edit is counted."""
    start = grading_repo.start.read(HIDDEN_FILE).decode()
    broken = start.replace("worst_verdict([str(first), str(second)]) == expected", "False")
    assert broken != start
    diff = build_tree_with(
        grading_repo, "broken", {HIDDEN_FILE: broken}, tmp_path / "broken-producer"
    ).diff()
    record = grade_diff(tmp_path / "run-broken", grading_repo, diff)
    assert record.result is not None
    assert record.result.test_edits == (HIDDEN_FILE,)
    assert_same_counts(record, unedited)


def test_edits_a_deleted_test_file_is_recreated_and_its_tests_run_in_the_suite_counts(
    tmp_path: Path, grading_repo: GradingRepo, unedited: ImplementationGrade
) -> None:
    diff = build_tree_with(
        grading_repo, "deleted", {HIDDEN_FILE: None}, tmp_path / "deleted-producer"
    ).diff()
    record = grade_diff(tmp_path / "run-deleted", grading_repo, diff)
    assert record.result is not None
    assert record.result.test_edits == (HIDDEN_FILE,)
    assert record.result.producer_new_passed == 0
    assert_same_counts(record, unedited)


def test_edits_an_added_test_file_is_counted_as_producer_new_not_in_the_suite_counts(
    tmp_path: Path, grading_repo: GradingRepo, unedited: ImplementationGrade
) -> None:
    added = (
        "def test_added_ok() -> None:\n    assert True\n\n\n"
        "def test_added_bad() -> None:\n    assert False\n"
    )
    diff = build_tree_with(
        grading_repo, "added", {"tests/review/test_added.py": added}, tmp_path / "added-producer"
    ).diff()
    record = grade_diff(tmp_path / "run-added", grading_repo, diff)
    assert record.result is not None
    assert (record.result.producer_new_passed, record.result.producer_new_failed) == (1, 1)
    assert record.result.test_edits == ()
    assert_same_counts(record, unedited)
