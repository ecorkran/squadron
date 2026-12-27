"""The PR judge call and its record model (slice 389). The review call is scripted."""

from __future__ import annotations

import asyncio
from datetime import UTC, datetime, timedelta, timezone
from pathlib import Path

import pytest

from squadron.recipes.comb_call import StageModel
from squadron.recipes.pr_judge import (
    JudgeDecision,
    JudgeError,
    Judgement,
    JudgeModelRef,
    JudgeRecord,
    judge_record_path,
    judge_review,
)
from squadron.review.coverage import COVERAGE_CATEGORY
from squadron.review.finding_sort import SortAnswer
from squadron.review.models import StructuredFinding, Verdict
from squadron.review.postable_review import PostableReview
from squadron.review.run_cost import RunCost
from tests.recipes.support import (
    Scripted,
    ScriptedReviewCall,
    decisions_text,
    provider_error,
    provider_error_with_spend,
    review_result,
)

MODEL = StageModel(
    alias="judge-1",
    model="vendor/judge",
    profile="openrouter",
    effort=None,
    max_output_tokens=None,
    allows_tools=True,
)


def _finding(finding_id: str, severity: str = "concern", category: str = "logic") -> StructuredFinding:
    return StructuredFinding(
        id=finding_id,
        severity=severity,
        category=category,
        summary=f"summary of {finding_id}",
        location="src/a.py:1",
        description=f"description of {finding_id}",
    )


def _review(*findings: StructuredFinding) -> PostableReview:
    return PostableReview(
        reviewed_sha="a" * 40,
        model="vendor/reviewer",
        verdict=Verdict.CONCERNS,
        findings=list(findings),
        total_findings=len(findings),
        complete=True,
    )


CHANGE = "the diff of the change"

THREE = (_finding("F001"), _finding("F004", "fail"), _finding("F009"))


def _call(outcome: Scripted) -> ScriptedReviewCall:
    return ScriptedReviewCall({MODEL.alias: [outcome]})


def _answer(*pairs: tuple[str, str]) -> ScriptedReviewCall:
    return _call(review_result([], raw=decisions_text(*pairs), cost=0.04))


def _judge(review: PostableReview, call: ScriptedReviewCall, cwd: Path) -> Judgement:
    return asyncio.run(
        judge_review(
            review,
            worktree=cwd,
            change=CHANGE,
            model=MODEL,
            review_call=call,
        )
    )


def _answers(judgement: Judgement) -> list[str]:
    return [decision.answer.value for decision in judgement.sort.decisions.values()]


def test_notes_passes_and_the_coverage_finding_are_not_sent(tmp_path: Path) -> None:
    review = _review(
        _finding("F001"),
        _finding("F002", "note"),
        _finding("F003", "pass"),
        _finding("F004", "concern", COVERAGE_CATEGORY),
    )
    call = _answer(("F1", "BLOCK"))

    judgement = _judge(review, call, tmp_path)

    sent = call.calls[0].inputs["findings"]
    assert "summary of F001" in sent
    for other in ("F002", "F003", "F004"):
        assert f"summary of {other}" not in sent
    assert list(judgement.sort.decisions) == ["F001"]


def test_a_review_with_nothing_to_judge_makes_no_call(tmp_path: Path) -> None:
    review = _review(_finding("F001", "note"), _finding("F002", "concern", COVERAGE_CATEGORY))
    call = _answer(("F1", "DROP"))

    judgement = _judge(review, call, tmp_path)

    assert call.calls == []
    assert judgement.sort.decisions == {}
    assert judgement.cost == RunCost()


def test_one_call_with_the_sort_template_its_tools_and_the_worktree(tmp_path: Path) -> None:
    call = _answer(("F1", "BLOCK"))

    _judge(_review(*THREE), call, tmp_path)

    (record,) = call.calls
    assert record.template == "sort-findings"
    assert record.allowed_tools == ["read_file", "list_files", "grep"]
    assert record.cwd == str(tmp_path)
    assert record.inputs["change"] == CHANGE


def test_answers_come_back_under_the_reviews_own_ids(tmp_path: Path) -> None:
    call = _answer(("F1", "BLOCK"), ("F2", "DROP"), ("F3", "BLOCK"))

    judgement = _judge(_review(*THREE), call, tmp_path)

    sent = call.calls[0].inputs["findings"]
    assert "### F2 [FAIL] summary of F004" in sent
    assert list(judgement.sort.decisions) == ["F001", "F004", "F009"]
    assert _answers(judgement) == ["BLOCK", "DROP", "BLOCK"]
    assert (judgement.alias, judgement.sort.model) == ("judge-1", "vendor/judge")
    assert judgement.cost.cost_usd == 0.04


def test_a_finding_with_no_line_is_undecided(tmp_path: Path) -> None:
    judgement = _judge(_review(*THREE), _answer(("F1", "BLOCK"), ("F3", "DROP")), tmp_path)

    assert _answers(judgement) == ["BLOCK", "UNDECIDED", "DROP"]


def test_an_unknown_id_is_counted_beside_a_real_decision(tmp_path: Path) -> None:
    judgement = _judge(_review(*THREE), _answer(("F1", "BLOCK"), ("F9", "DROP")), tmp_path)

    assert judgement.unknown_ids == 1
    assert _answers(judgement) == ["BLOCK", "UNDECIDED", "UNDECIDED"]


def test_the_first_of_two_lines_for_one_finding_wins(tmp_path: Path) -> None:
    judgement = _judge(_review(*THREE), _answer(("F1", "BLOCK"), ("F1", "DROP")), tmp_path)

    assert judgement.duplicate_decisions == 1
    assert _answers(judgement) == ["BLOCK", "UNDECIDED", "UNDECIDED"]


@pytest.mark.parametrize("raw", ["F9: BLOCK — no such finding", "They all look right to me."])
def test_an_answer_that_decides_nothing_sent_is_an_error_with_the_cost(
    tmp_path: Path, raw: str
) -> None:
    call = _call(review_result([], raw=raw, cost=0.04))

    with pytest.raises(JudgeError, match=r"none of the 3 findings.*cost \$0\.04"):
        _judge(_review(*THREE), call, tmp_path)


@pytest.mark.parametrize(
    ("error", "cost"),
    [(provider_error_with_spend("timed out"), r"\$0\.03"), (provider_error(), "not reported")],
    ids=["with spend", "without"],
)
def test_a_provider_error_is_a_judge_error_with_its_cost(
    tmp_path: Path, error: BaseException, cost: str
) -> None:
    with pytest.raises(JudgeError, match=rf"{error}; cost {cost}"):
        _judge(_review(*THREE), _call(error), tmp_path)


def test_any_other_error_from_the_call_is_not_converted(tmp_path: Path) -> None:
    with pytest.raises(RuntimeError, match="boom"):
        _judge(_review(*THREE), _call(RuntimeError("boom")), tmp_path)


@pytest.mark.parametrize(
    ("review", "record"),
    [
        ("pr-42-review.code.md", "pr-42-judge.code.md.json"),
        ("pr-42-review.code.json", "pr-42-judge.code.json.json"),
        ("pr-42-review.code.acme-widgets.md", "pr-42-judge.code.acme-widgets.md.json"),
        ("saved.json", "saved.json.json"),
    ],
)
def test_a_record_is_named_after_its_review(tmp_path: Path, review: str, record: str) -> None:
    path = judge_record_path(tmp_path / review)

    assert path == tmp_path / record
    assert not path.match("*-review.*")


def test_a_record_read_back_from_its_bytes_is_equal() -> None:
    offset = timezone(timedelta(hours=2))
    record = JudgeRecord(
        review_file="pr-42-review.code.md",
        review_sha256="d" * 64,
        reviewed_sha="a" * 40,
        judged_at=datetime(2026, 12, 22, 23, 4, 11, 999, tzinfo=offset),
        judge=JudgeModelRef(alias="judge-1", model="vendor/judge"),
        cost=RunCost().json_fields(),
        duplicate_decisions=0,
        unknown_ids=0,
        verdict=Verdict.FAIL,
        decisions=[
            JudgeDecision(id=f"F00{index}", answer=answer, reason=None)
            for index, answer in enumerate(SortAnswer, 1)
        ],
    )

    data = record.model_dump_json().encode()

    assert b'"answer":"UNDECIDED"' in data
    assert b'"judged_at":"2026-12-22T21:04:11Z"' in data
    assert JudgeRecord.model_validate_json(data) == record
    assert record.judged_at.tzinfo is UTC
    assert record.cost["cost_usd"] is None
