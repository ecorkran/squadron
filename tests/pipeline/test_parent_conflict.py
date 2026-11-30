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
from squadron.review.models import ReviewFinding, ReviewResult, Severity, Verdict

_PARENT = "docs/arch.md"
_DESIGN = "docs/design.md"
_REVIEW_FILE = "reviews/1-review.md"


@pytest.fixture
def root(tmp_path: Path) -> Path:
    project = tmp_path / "project"
    (project / "docs").mkdir(parents=True)
    (project / _PARENT).write_text("# Arch\n", encoding="utf-8")
    (tmp_path / "x.md").write_text("outside\n", encoding="utf-8")
    return project


def _finding(
    title: str = "Cost cap checked between steps",
    severity: Severity = Severity.FAIL,
    conflicts_with: str | None = _PARENT,
) -> ReviewFinding:
    return ReviewFinding(
        severity=severity,
        title=title,
        description="d",
        location=f"{_DESIGN}:212",
        conflicts_with=conflicts_with,
    )


def _review(*findings: ReviewFinding) -> ActionResult:
    """A review action result carrying the finding dicts the review action writes."""
    result = ReviewResult(
        verdict=Verdict.FAIL,
        findings=list(findings),
        raw_output="",
        template_name="slice",
        input_files={},
    )
    return ActionResult(
        success=True,
        action_type=ActionType.REVIEW,
        outputs={"input_file": _DESIGN, "review_file": _REVIEW_FILE},
        verdict=result.verdict.value,
        findings=[sf.__dict__ for sf in result.structured_findings],
    )


def test_a_tagged_fail_naming_an_existing_file_pauses(root: Path) -> None:
    pause = check_parent_conflict([_review(_finding())], root, resume_round=2)

    assert pause is not None
    assert (pause.resume_round, pause.review_file, pause.verdict) == (2, _REVIEW_FILE, "FAIL")
    assert pause.files == (_PARENT,)


@pytest.mark.parametrize("named", ["docs", "../x.md", "docs/missing.md"])
def test_a_name_that_is_not_a_project_file_warns_and_does_not_pause(
    root: Path, named: str, caplog: pytest.LogCaptureFixture
) -> None:
    review = _review(_finding(conflicts_with=named))

    with caplog.at_level(logging.WARNING):
        assert check_parent_conflict([review], root, resume_round=1) is None

    assert repr(named) in caplog.text
    assert "F001" in caplog.text
    assert "names no file under" in caplog.text


def test_a_tagged_concern_does_not_pause(root: Path, caplog: pytest.LogCaptureFixture) -> None:
    review = _review(_finding(severity=Severity.CONCERN))

    with caplog.at_level(logging.WARNING):
        assert check_parent_conflict([review], root, resume_round=1) is None

    assert "names no file" not in caplog.text
    assert "only a FAIL finding pauses" in caplog.text


def test_untagged_findings_are_silent(root: Path, caplog: pytest.LogCaptureFixture) -> None:
    review = _review(_finding(conflicts_with=None))

    with caplog.at_level(logging.WARNING):
        assert pausing_findings(review, root) == []

    assert caplog.text == ""


def test_lowercase_severity_matches(root: Path) -> None:
    review = _review(_finding())
    [finding] = review.findings
    assert isinstance(finding, dict)
    assert finding["severity"] == "fail"

    assert pausing_findings(review, root) == [finding]


def test_the_question_names_the_document_each_conflict_the_review_and_both_answers(
    root: Path,
) -> None:
    (root / "docs/plan.md").write_text("# Plan\n", encoding="utf-8")
    review = _review(
        _finding("Cost cap"),
        _finding("Not a conflict", conflicts_with=None),
        _finding("Flaw counting", conflicts_with="docs/plan.md"),
    )

    question = parent_conflict_question(review, pausing_findings(review, root))

    for expected in (
        _DESIGN,
        "Cost cap",
        _PARENT,
        "Flaw counting",
        "docs/plan.md",
        f"{_DESIGN}:212",
        _REVIEW_FILE,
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
    results = [_review(_finding()), _review(_finding(conflicts_with=None))]

    assert check_parent_conflict(results, root, resume_round=2) is None
