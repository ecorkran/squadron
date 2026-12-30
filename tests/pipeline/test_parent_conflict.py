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
    OTHER_PARENT,
    PARENT,
    REVIEW_FILE,
    conflict_finding,
    make_project,
    review_result,
)


@pytest.fixture
def root(tmp_path: Path) -> Path:
    return make_project(tmp_path)


_FIRST_SEEN = "seen for the first time: the writer gets one round"


def _earlier(conflicts_with: str | None = PARENT, severity: Severity = Severity.FAIL) -> ActionResult:
    """The review before the latest one, naming *conflicts_with* in a tagged finding."""
    finding = conflict_finding(severity=severity, conflicts_with=conflicts_with)
    return review_result(finding, review_file="reviews/0-review.md")


def test_a_tagged_fail_naming_the_file_the_earlier_review_named_pauses(root: Path) -> None:
    latest = review_result(conflict_finding())

    pause = check_parent_conflict([latest], root, resume_round=2, earlier=_earlier())

    assert pause is not None
    assert (pause.resume_round, pause.review_file, pause.verdict) == (2, REVIEW_FILE, "FAIL")
    assert pause.files == (PARENT,)


def test_a_conflict_the_earlier_review_named_at_any_severity_pauses(root: Path) -> None:
    latest = review_result(conflict_finding())
    earlier = _earlier(severity=Severity.CONCERN)

    pause = check_parent_conflict([latest], root, resume_round=2, earlier=earlier)

    assert pause is not None and pause.files == (PARENT,)


def test_a_conflict_seen_for_the_first_time_does_not_pause_and_is_logged(
    root: Path, caplog: pytest.LogCaptureFixture
) -> None:
    latest = review_result(conflict_finding())

    with caplog.at_level(logging.INFO):
        pause = check_parent_conflict([latest], root, resume_round=2, earlier=_earlier(None))

    assert pause is None
    [record] = caplog.records
    assert record.levelno == logging.INFO
    assert record.getMessage() == f"parent conflict with {PARENT} {_FIRST_SEEN}"


def test_with_no_earlier_review_nothing_pauses(root: Path, caplog: pytest.LogCaptureFixture) -> None:
    latest = review_result(conflict_finding())

    with caplog.at_level(logging.INFO):
        assert check_parent_conflict([latest], root, resume_round=1, earlier=None) is None

    assert f"parent conflict with {PARENT} {_FIRST_SEEN}" in caplog.text


def test_a_conflict_with_a_different_file_than_the_earlier_review_named_does_not_pause(
    root: Path, caplog: pytest.LogCaptureFixture
) -> None:
    (root / OTHER_PARENT).write_text("# Plan\n", encoding="utf-8")
    latest = review_result(conflict_finding(conflicts_with=OTHER_PARENT))

    with caplog.at_level(logging.INFO):
        assert check_parent_conflict([latest], root, resume_round=2, earlier=_earlier()) is None

    assert f"parent conflict with {OTHER_PARENT} {_FIRST_SEEN}" in caplog.text


def test_only_the_repeated_file_is_asked_about(root: Path, caplog: pytest.LogCaptureFixture) -> None:
    (root / OTHER_PARENT).write_text("# Plan\n", encoding="utf-8")
    latest = review_result(
        conflict_finding("Cost cap"),
        conflict_finding("Flaw counting", conflicts_with=OTHER_PARENT),
    )

    with caplog.at_level(logging.INFO):
        pause = check_parent_conflict([latest], root, resume_round=2, earlier=_earlier())

    assert pause is not None and pause.files == (PARENT,)
    assert "Cost cap" in pause.question
    assert "Flaw counting" not in pause.question and OTHER_PARENT not in pause.question
    assert f"parent conflict with {OTHER_PARENT} {_FIRST_SEEN}" in caplog.text


@pytest.mark.parametrize("named", ["docs", "../x.md", "docs/missing.md"])
def test_a_repeated_name_that_is_not_a_project_file_warns_and_does_not_pause(
    root: Path, named: str, caplog: pytest.LogCaptureFixture
) -> None:
    review = review_result(conflict_finding(conflicts_with=named))

    with caplog.at_level(logging.WARNING):
        assert check_parent_conflict([review], root, resume_round=1, earlier=_earlier(named)) is None

    assert repr(named) in caplog.text
    assert "F001" in caplog.text
    assert "names no file under" in caplog.text


def test_a_repeated_tagged_concern_does_not_pause(root: Path, caplog: pytest.LogCaptureFixture) -> None:
    review = review_result(conflict_finding(severity=Severity.CONCERN))

    with caplog.at_level(logging.WARNING):
        assert check_parent_conflict([review], root, resume_round=1, earlier=_earlier()) is None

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
    (root / OTHER_PARENT).write_text("# Plan\n", encoding="utf-8")
    review = review_result(
        conflict_finding("Cost cap"),
        conflict_finding("Not a conflict", conflicts_with=None),
        conflict_finding("Flaw counting", conflicts_with=OTHER_PARENT),
    )

    question = parent_conflict_question(review, pausing_findings(review, root))

    for expected in (
        DESIGN,
        "Cost cap",
        PARENT,
        "Flaw counting",
        OTHER_PARENT,
        f"{DESIGN}:212",
        REVIEW_FILE,
        "the document changes to agree with the parent",
        "the departure stands",
    ):
        assert expected in question
    assert "Not a conflict" not in question


def test_no_review_in_the_results_is_no_pause(root: Path) -> None:
    dispatch = ActionResult(success=True, action_type=ActionType.DISPATCH, outputs={})

    assert check_parent_conflict([], root, resume_round=1, earlier=_earlier()) is None
    assert check_parent_conflict([dispatch], root, resume_round=1, earlier=_earlier()) is None


def test_only_the_latest_review_is_checked(root: Path) -> None:
    """A conflict two reviews running does not pause once the latest review drops it."""
    results = [review_result(conflict_finding()), review_result(conflict_finding(conflicts_with=None))]

    assert check_parent_conflict(results, root, resume_round=2, earlier=results[0]) is None
