"""``apply_judgement``, its record file and the failure texts (389 D5-D8)."""

from __future__ import annotations

import hashlib
import logging
from dataclasses import replace
from pathlib import Path

import pytest

from squadron.cli.commands import review_pr_judge
from squadron.cli.commands.review_pr_judge import (
    apply_judgement,
    judge_failure,
    new_review_retry,
    saved_review_retry,
)
from squadron.core.usage import CostBasis
from squadron.recipes.pr_judge import JudgeError, Judgement, JudgeRecord, judge_record_path
from squadron.review.coverage import COVERAGE_CATEGORY
from squadron.review.finding_sort import FindingSort, SortAnswer, SortDecision
from squadron.review.models import Verdict
from squadron.review.persistence import ARCHIVE_SUBDIR
from squadron.review.postable_review import PostableReview, coverage_as_structured
from squadron.review.run_cost import RunCost
from squadron.review.saved_pr_review import drop_findings
from tests.cli.pr_judge_support import JUDGE_MODEL, REVIEWED_SHA, judge_finding, postable

BLOCK = SortAnswer.BLOCK
FIX = SortAnswer.FIX
SKIP = SortAnswer.SKIP
DROP = SortAnswer.DROP
UNDECIDED = SortAnswer.UNDECIDED

FIVE = tuple(judge_finding(f"F00{index}") for index in range(1, 6))
FIVE_ANSWERS = {"F001": BLOCK, "F002": DROP, "F003": BLOCK, "F004": DROP, "F005": UNDECIDED}

PR_URL = "https://github.com/acme/widgets/pull/83"


def _judgement(answers: dict[str, SortAnswer], cost: float | None = 0.04) -> Judgement:
    basis = None if cost is None else CostBasis.PROVIDER
    return Judgement(
        alias=JUDGE_MODEL.alias,
        sort=FindingSort(
            JUDGE_MODEL.model,
            {
                finding_id: SortDecision(answer, f"reason for {finding_id}")
                for finding_id, answer in answers.items()
            },
        ),
        cost=RunCost(cost_usd=cost, cost_basis=basis),
        duplicate_decisions=0,
        unknown_ids=0,
    )


@pytest.fixture
def review_file(tmp_path: Path) -> Path:
    path = tmp_path / "pr-83-review.code.md"
    path.write_bytes(b"# the saved review\n")
    return path


def _apply(
    review: PostableReview,
    answers: dict[str, SortAnswer],
    review_file: Path | None,
    *,
    dry_run: bool = False,
    cost: float | None = 0.04,
) -> PostableReview:
    return apply_judgement(review, _judgement(answers, cost), review_file=review_file, dry_run=dry_run)


def _record(review_file: Path) -> JudgeRecord:
    return JudgeRecord.model_validate_json(judge_record_path(review_file).read_bytes())


def test_two_of_five_dropped(review_file: Path, capsys: pytest.CaptureFixture[str]) -> None:
    before = review_file.read_bytes()

    judged = _apply(postable(*FIVE), FIVE_ANSWERS, review_file)

    err = capsys.readouterr().err
    assert "Judge (judge-1): 5 sorted: 2 block, 0 fix, 0 skip, 2 drop, 1 undecided; cost $0.04" in err
    record_path = judge_record_path(review_file)
    assert f"Saved judge verdicts to {record_path}" in err

    record = _record(review_file)
    assert record.review_file == review_file.name
    assert record.review_sha256 == hashlib.sha256(before).hexdigest()
    assert record.reviewed_sha == REVIEWED_SHA
    assert (record.judge.alias, record.judge.model) == ("judge-1", "vendor/judge")
    assert record.cost["cost_usd"] == 0.04
    assert record.verdict is judged.verdict is Verdict.FAIL
    assert [(d.id, d.answer, d.reason) for d in record.decisions] == [
        (finding_id, answer, f"reason for {finding_id}") for finding_id, answer in FIVE_ANSWERS.items()
    ]

    assert review_file.read_bytes() == before
    assert [finding.id for finding in judged.findings] == ["F001", "F003", "F005"]
    assert judged.total_findings == 5


def test_every_finding_sent_is_printed_with_its_answer_and_reason(
    review_file: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    """The findings come in the reverse of the order they are printed in (390 D9)."""
    findings = [
        replace(judge_finding("F001"), location=None, summary="a [bold]dropped[/bold] one"),
        *(judge_finding(f"F00{index}") for index in range(2, 6)),
        judge_finding("F006", "note"),
    ]
    answers = {"F001": DROP, "F002": SKIP, "F003": UNDECIDED, "F004": FIX, "F005": BLOCK}

    judged = _apply(postable(*findings), answers, review_file)

    assert capsys.readouterr().err.splitlines() == [
        "Judge (judge-1): 5 sorted: 1 block, 1 fix, 1 skip, 1 drop, 1 undecided; cost $0.04 (provider)",
        "  F005 BLOCK app.py:1 — summary of F005",
        "    reason for F005",
        "  F004 FIX app.py:1 — summary of F004",
        "    reason for F004",
        "  F003 UNDECIDED app.py:1 — summary of F003",
        "    reason for F003",
        "  F002 SKIP app.py:1 — summary of F002",
        "    reason for F002",
        "  F001 DROP — a [bold]dropped[/bold] one",
        "    reason for F001",
        "Verdict: FAIL",
        f"Saved judge verdicts to {judge_record_path(review_file)}",
    ]
    assert [finding.id for finding in judged.findings] == ["F002", "F003", "F004", "F005", "F006"]
    assert {d.id: d.answer for d in _record(review_file).decisions} == answers


@pytest.mark.parametrize("answer", [FIX, SKIP, DROP, UNDECIDED])
def test_the_record_has_the_sorted_verdict_and_not_the_reviewers(
    review_file: Path, answer: SortAnswer
) -> None:
    review = postable(judge_finding("F001", "fail"), verdict=Verdict.FAIL)

    judged = _apply(review, {"F001": answer}, review_file)

    assert judged.verdict is Verdict.PASS
    assert _record(review_file).verdict is Verdict.PASS


def test_a_cost_that_was_not_reported_stays_null(
    review_file: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    _apply(postable(*FIVE), FIVE_ANSWERS, review_file, cost=None)

    assert "cost not reported" in capsys.readouterr().err
    assert _record(review_file).cost["cost_usd"] is None


def test_an_incomplete_review_left_with_nothing_is_unknown(review_file: Path) -> None:
    review = postable(
        judge_finding("F001"), judge_finding("F002", "fail"), complete=False, verdict=Verdict.FAIL
    )

    judged = _apply(review, {"F001": DROP, "F002": DROP}, review_file)

    assert judged.findings == []
    assert judged.verdict is Verdict.UNKNOWN


def test_an_incomplete_review_keeping_a_concern_is_fail(review_file: Path) -> None:
    review = postable(judge_finding("F001"), judge_finding("F002"), complete=False)

    judged = _apply(review, {"F001": DROP, "F002": BLOCK}, review_file)

    assert judged.verdict is Verdict.FAIL


def test_an_incomplete_review_with_nothing_judged_is_never_pass(review_file: Path) -> None:
    """``--drop`` removed every concern before the judge saw the review."""
    dropped = drop_findings(postable(judge_finding("F001"), complete=False), ["F001"])
    assert dropped.verdict is Verdict.UNKNOWN

    judged = _apply(dropped, {}, review_file)

    assert judged.verdict is Verdict.UNKNOWN


def test_the_coverage_finding_keeps_its_say_in_the_verdict(review_file: Path) -> None:
    review = postable(
        judge_finding("F001"),
        judge_finding("F002"),
        judge_finding("F003", "concern", COVERAGE_CATEGORY),
    )

    judged = _apply(review, {"F001": DROP, "F002": DROP}, review_file)

    assert [finding.id for finding in judged.findings] == ["F003"]
    assert judged.verdict is Verdict.CONCERNS


def test_judged_twice_keeps_the_first_record_in_the_archive(review_file: Path) -> None:
    _apply(postable(*FIVE), FIVE_ANSWERS, review_file)
    record_path = judge_record_path(review_file)
    first = record_path.read_bytes()
    review_file.write_bytes(b"# a new review of the same PR\n")

    # The record left behind is not one about the file now there.
    assert _record(review_file).review_sha256 != hashlib.sha256(review_file.read_bytes()).hexdigest()

    _apply(postable(judge_finding("F001")), {"F001": BLOCK}, review_file)

    assert (record_path.parent / ARCHIVE_SUBDIR / record_path.name).read_bytes() == first
    assert [decision.id for decision in _record(review_file).decisions] == ["F001"]


def test_the_markdown_and_json_reviews_have_their_own_records(review_file: Path) -> None:
    json_file = review_file.with_suffix(".json")
    json_file.write_bytes(b"{}\n")

    _apply(postable(*FIVE), FIVE_ANSWERS, review_file)
    _apply(postable(*FIVE), FIVE_ANSWERS, json_file)

    assert _record(review_file).review_file == review_file.name
    assert _record(json_file).review_file == json_file.name


@pytest.mark.parametrize("fault", ["replace", "archive"])
def test_a_record_that_cannot_be_written_is_a_judge_error(
    review_file: Path, monkeypatch: pytest.MonkeyPatch, fault: str
) -> None:
    _apply(postable(*FIVE), FIVE_ANSWERS, review_file)
    record_path = judge_record_path(review_file)
    earlier = record_path.read_bytes()
    names = sorted(entry.name for entry in record_path.parent.iterdir())

    def _fail(*_args: object) -> None:
        raise OSError("disk full")

    if fault == "replace":
        monkeypatch.setattr("squadron.core.file_write.os.replace", _fail)
    else:
        monkeypatch.setattr(review_pr_judge, "archive_existing_review", lambda _path: False)

    with pytest.raises(JudgeError) as error:
        _apply(postable(*FIVE), FIVE_ANSWERS, review_file)

    assert str(record_path) in str(error.value)
    assert record_path.read_bytes() == earlier
    left = sorted(e.name for e in record_path.parent.iterdir() if e.name != ARCHIVE_SUBDIR)
    assert left == names


def test_a_review_file_that_cannot_be_read_is_a_judge_error(tmp_path: Path) -> None:
    gone = tmp_path / "pr-83-review.code.json"

    with pytest.raises(JudgeError) as error:
        _apply(postable(*FIVE), FIVE_ANSWERS, gone)

    assert str(judge_record_path(gone)) in str(error.value)


def test_a_dry_run_prints_and_saves_nothing(
    review_file: Path, capsys: pytest.CaptureFixture[str], caplog: pytest.LogCaptureFixture
) -> None:
    with caplog.at_level(logging.WARNING):
        judged = _apply(postable(*FIVE), FIVE_ANSWERS, review_file, dry_run=True)

    assert "5 sorted: 2 block" in capsys.readouterr().err
    assert not judge_record_path(review_file).exists()
    assert caplog.records == []
    assert len(judged.findings) == 3


def test_no_saved_review_is_a_warning(
    capsys: pytest.CaptureFixture[str], caplog: pytest.LogCaptureFixture
) -> None:
    with caplog.at_level(logging.WARNING):
        judged = _apply(postable(*FIVE), FIVE_ANSWERS, None)

    (record,) = caplog.records
    assert record.levelno == logging.WARNING
    assert "not saved" in record.getMessage()
    assert "not saved" in capsys.readouterr().err
    assert len(judged.findings) == 3


def test_nothing_to_judge_says_only_that(
    review_file: Path, capsys: pytest.CaptureFixture[str], caplog: pytest.LogCaptureFixture
) -> None:
    review = replace(postable(judge_finding("F001", "note")), verdict=Verdict.PASS)

    with caplog.at_level(logging.WARNING):
        judged = _apply(review, {}, review_file)

    assert capsys.readouterr().err.strip() == "Judge (judge-1): nothing to judge"
    assert not judge_record_path(review_file).exists()
    assert caplog.records == []
    assert judged == review


def test_judge_failure_says_nothing_was_posted_and_exits_one(
    capsys: pytest.CaptureFixture[str], caplog: pytest.LogCaptureFixture
) -> None:
    with caplog.at_level(logging.WARNING):
        exit_ = judge_failure(JudgeError("it broke"), retry="Try again.")

    assert exit_.exit_code == 1
    message = "Judge failed: it broke. Nothing was posted. Try again."
    assert [record.getMessage() for record in caplog.records] == [message]
    assert message in capsys.readouterr().err


@pytest.mark.parametrize("inline", [False, True])
def test_a_json_review_is_retried_from_the_file(tmp_path: Path, inline: bool) -> None:
    saved = tmp_path / "my reviews" / "pr-83-review.code.json"

    retry = new_review_retry(
        saved, url=PR_URL, judge_model=None, post=True, inline=inline, dry_run=False
    )

    command = f"sq review pr {PR_URL} --post --from '{saved}' --judge"
    assert retry.endswith(f"{command} --inline" if inline else command)


def test_a_dry_run_is_retried_as_a_dry_run(tmp_path: Path) -> None:
    saved = tmp_path / "pr-83-review.code.json"

    retry = new_review_retry(saved, url=PR_URL, judge_model=None, post=True, inline=False, dry_run=True)

    assert retry.endswith("--judge --dry-run")


def test_a_review_that_was_not_to_be_posted_is_retried_without_post(tmp_path: Path) -> None:
    saved = tmp_path / "pr-83-review.code.json"

    retry = new_review_retry(
        saved, url=PR_URL, judge_model=None, post=False, inline=False, dry_run=False
    )

    assert retry.endswith(f"sq review pr {PR_URL} --from {saved} --judge")


def test_the_retry_names_the_judge_that_was_given(tmp_path: Path) -> None:
    saved = tmp_path / "pr-83-review.code.json"

    retry = new_review_retry(
        saved, url=PR_URL, judge_model="judge-ok", post=True, inline=True, dry_run=False
    )

    assert retry.endswith(f"--post --from {saved} --judge --judge-model judge-ok --inline")


def test_the_other_retry_texts(tmp_path: Path) -> None:
    markdown = tmp_path / "pr-83-review.code.md"

    from_markdown = new_review_retry(
        markdown, url=PR_URL, judge_model=None, post=True, inline=False, dry_run=False
    )
    unsaved = new_review_retry(
        None, url=PR_URL, judge_model=None, post=True, inline=False, dry_run=False
    )

    assert str(markdown) in from_markdown and "a retry is a new review" in from_markdown
    assert "--from FILE" not in unsaved and "was not saved" in unsaved
    assert saved_review_retry(markdown) == f"{markdown} is unchanged: run the same command again."


def test_an_undercovered_review_says_why_it_is_not_a_pass(
    review_file: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    coverage = coverage_as_structured([("read too little", "why")], after=1)
    review = replace(postable(judge_finding("F001")), coverage=coverage)

    judged = _apply(review, {"F001": SKIP}, review_file)

    assert judged.verdict is Verdict.CONCERNS
    assert _record(review_file).verdict is Verdict.CONCERNS
    assert "Verdict: CONCERNS\n  read too little\n" in capsys.readouterr().err
