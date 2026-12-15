"""The ``sq stats outcomes`` rows and rendering (955 D7)."""

from __future__ import annotations

from squadron.metrology.project_id import ProjectId, ProjectIdSource
from squadron.metrology.review_outcome_models import OutcomeFinding, ReviewOutcomes
from squadron.review.outcomes.vocabulary import AuthorOutcome, FixCheck, OutcomeSource
from squadron.stats.outcome_report import (
    NO_RECORDS,
    OutcomeColumn,
    OutcomeRow,
    outcome_rows,
    render_outcomes,
)
from tests.stats.outcome_support import outcome_finding, outcome_record

_PROJECT = ProjectId(value="p", source=ProjectIdSource.RECORDED)
_BOTH = ("haiku", "haiku-xhigh")


def _by_reviewer(records: list[ReviewOutcomes]) -> list[OutcomeRow]:
    return outcome_rows(records, lambda _, finding: " + ".join(finding.reviewers))


def _record(record_id: str, *findings: OutcomeFinding, **fields: str | int) -> ReviewOutcomes:
    return outcome_record(record_id, *findings, project_id=_PROJECT, **fields)


def _every_outcome() -> list[OutcomeFinding]:
    answers: list[tuple[AuthorOutcome, FixCheck | None]] = [
        (AuthorOutcome.FIXED, FixCheck.TOUCHED),
        (AuthorOutcome.FIXED, FixCheck.NOT_CHECKED),
        (AuthorOutcome.FIXED, FixCheck.UNTOUCHED),
        (AuthorOutcome.WRONG, None),
        (AuthorOutcome.INTENDED, None),
        (AuthorOutcome.NOT_WORTH_FIXING, None),
        (AuthorOutcome.UNKNOWN, None),
        (AuthorOutcome.UNANSWERED, None),
    ]
    return [
        outcome_finding(number, outcome=outcome, fix_check=check)
        for number, (outcome, check) in enumerate(answers, start=1)
    ]


def test_outcome_columns_sum_to_findings() -> None:
    (row,) = _by_reviewer([_record("a", *_every_outcome())])

    assert row.findings == 8
    assert row.counts[OutcomeColumn.FIXED] == 2
    assert row.counts[OutcomeColumn.FIXED_UNTOUCHED] == 1
    assert sum(row.counts[column] for column in OutcomeColumn) == row.findings
    assert row.reviews == 1
    assert row.answered == 6


def test_a_finding_two_reviewers_raised_is_one_joined_row() -> None:
    records = [_record("a", outcome_finding(1, reviewers=_BOTH), recipe="haiku-line-pass")]

    (row,) = _by_reviewer(records)

    assert (row.key, row.findings) == ("haiku + haiku-xhigh", 1)
    report = render_outcomes(records)
    assert "| code | haiku-line-pass [01234567] | 1 | 1 |" in report
    assert "| code | haiku + haiku-xhigh | 1 | 1 |" in report
    assert "| code | bug | 1 | 1 |" in report


def test_templates_never_share_a_row() -> None:
    records = [
        _record("a", outcome_finding(), template="slice"),
        _record("b", outcome_finding(), template="code"),
    ]

    assert [(row.template, row.key) for row in _by_reviewer(records)] == [
        ("code", "sonnet"),
        ("slice", "sonnet"),
    ]


def test_heading_states_the_counts_and_the_limits() -> None:
    wrong = outcome_finding(1, outcome=AuthorOutcome.WRONG, source=OutcomeSource.AFTER_RUN)
    intended = outcome_finding(2, outcome=AuthorOutcome.INTENDED)

    report = render_outcomes([_record("a", wrong, intended, outcome_finding(3))])

    heading = report.split("\n\n")[0]
    assert "1 records (one per review), 3 findings, 1 answered after the run" in heading
    assert "nothing checked 'wrong', 'intended' or 'not worth fixing'" in heading
    assert "also covers a fix made in another file" in heading
    assert "did not gate are not counted" in heading
    # Wrong of answered shows both counts.
    assert "| 1/2 |" in report


def test_no_records_is_one_line() -> None:
    assert render_outcomes([]) == NO_RECORDS


# --- 954 D8: carried findings --------------------------------------------------------


def test_a_record_without_the_field_reads_as_not_carried() -> None:
    raw = outcome_finding().model_dump(mode="json")
    del raw["carried"]

    assert OutcomeFinding.model_validate(raw).carried is False


def test_a_carried_finding_is_counted_only_in_the_carried_table() -> None:
    raised = outcome_finding(1, outcome=AuthorOutcome.WRONG)
    carried = outcome_finding(1, outcome=AuthorOutcome.FIXED, carried=True)
    records = [_record("round-0", raised, day=1), _record("round-1", carried, day=2)]

    report = render_outcomes(records)

    heading = report.split("\n\n")[0]
    assert "2 records (one per review), 1 findings, 0 answered after the run" in heading
    by_reviewer = _by_reviewer(records)
    assert [(row.findings, row.counts[OutcomeColumn.WRONG]) for row in by_reviewer] == [(1, 1)]
    assert by_reviewer[0].counts[OutcomeColumn.FIXED] == 0
    existing, carried_table = report.split("Carried findings")
    assert "| code | sonnet | 1 | 1 | 1 | 0 |" in carried_table
    # The three existing tables hold the round-0 answer alone.
    assert existing.count("| 1 | 1 | 0 | 0 | 1 |") == 3


def test_no_carried_findings_leaves_the_report_without_the_table() -> None:
    assert "Carried findings" not in render_outcomes([_record("a", outcome_finding())])
