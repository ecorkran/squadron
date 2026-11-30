"""Which review findings pause a loop on a parent conflict (slice 438 D4)."""

from __future__ import annotations

import logging
from pathlib import Path

import pytest

from squadron.pipeline.actions import ActionType
from squadron.pipeline.models import ActionResult
from squadron.pipeline.parent_conflict import (
    check_parent_conflict,
    parent_conflict_question,
    pausing_findings,
)
from squadron.review.models import Severity
from tests.pipeline.parent_conflict_support import (
    DESIGN,
    PARENT,
    REVIEW_FILE,
    conflict_finding,
    make_project,
    review_result,
)


@pytest.fixture
def root(tmp_path: Path) -> Path:
    return make_project(tmp_path)


def test_a_tagged_fail_naming_an_existing_file_pauses(root: Path) -> None:
    pause = check_parent_conflict([review_result(conflict_finding())], root, resume_round=2)

    assert pause is not None
    assert (pause.resume_round, pause.review_file, pause.verdict) == (2, REVIEW_FILE, "FAIL")
    assert pause.files == (PARENT,)


@pytest.mark.parametrize("named", ["docs", "../x.md", "docs/missing.md"])
def test_a_name_that_is_not_a_project_file_warns_and_does_not_pause(
    root: Path, named: str, caplog: pytest.LogCaptureFixture
) -> None:
    review = review_result(conflict_finding(conflicts_with=named))

    with caplog.at_level(logging.WARNING):
        assert check_parent_conflict([review], root, resume_round=1) is None

    assert repr(named) in caplog.text
    assert "F001" in caplog.text
    assert "names no file under" in caplog.text


def test_a_tagged_concern_does_not_pause(root: Path, caplog: pytest.LogCaptureFixture) -> None:
    review = review_result(conflict_finding(severity=Severity.CONCERN))

    with caplog.at_level(logging.WARNING):
        assert check_parent_conflict([review], root, resume_round=1) is None

    assert "names no file" not in caplog.text
    assert "only a FAIL finding pauses" in caplog.text


def test_untagged_findings_are_silent(root: Path, caplog: pytest.LogCaptureFixture) -> None:
    review = review_result(conflict_finding(conflicts_with=None))

    with caplog.at_level(logging.WARNING):
        assert pausing_findings(review, root) == []

    assert caplog.text == ""


def test_lowercase_severity_matches(root: Path) -> None:
    review = review_result(conflict_finding())
    [finding] = review.findings
    assert isinstance(finding, dict)
    assert finding["severity"] == "fail"

    assert pausing_findings(review, root) == [finding]


def test_the_question_names_the_document_each_conflict_the_review_and_both_answers(
    root: Path,
) -> None:
    (root / "docs/plan.md").write_text("# Plan\n", encoding="utf-8")
    review = review_result(
        conflict_finding("Cost cap"),
        conflict_finding("Not a conflict", conflicts_with=None),
        conflict_finding("Flaw counting", conflicts_with="docs/plan.md"),
    )

    question = parent_conflict_question(review, pausing_findings(review, root))

    for expected in (
        DESIGN,
        "Cost cap",
        PARENT,
        "Flaw counting",
        "docs/plan.md",
        f"{DESIGN}:212",
        REVIEW_FILE,
        "the document changes to agree with the parent",
        "the departure stands",
    ):
        assert expected in question
    assert "Not a conflict" not in question


def test_no_review_in_the_results_is_no_pause(root: Path) -> None:
    dispatch = ActionResult(success=True, action_type=ActionType.DISPATCH, outputs={})

    assert check_parent_conflict([], root, resume_round=1) is None
    assert check_parent_conflict([dispatch], root, resume_round=1) is None


def test_only_the_latest_review_is_checked(root: Path) -> None:
    results = [review_result(conflict_finding()), review_result(conflict_finding(conflicts_with=None))]

    assert check_parent_conflict(results, root, resume_round=2) is None
