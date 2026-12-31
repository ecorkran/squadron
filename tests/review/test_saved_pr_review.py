"""Loading a saved PR review and dropping findings from it (387 D14).

Fixtures are written by ``save_review_result`` with a PR target, never by hand, so the
loader is tested against what the saver writes.
"""

from __future__ import annotations

import json
from dataclasses import replace
from pathlib import Path

import pytest

from squadron.cli.commands.review_pr import PrTarget
from squadron.codehost.models import PullRequestRecord
from squadron.review.coverage import COVERAGE_CATEGORY
from squadron.review.finding_sort import FindingSort, SortAnswer, SortDecision
from squadron.review.models import ReviewFinding, ReviewResult, Severity, Verdict
from squadron.review.persistence import save_review_result
from squadron.review.postable_review import PostableReview, postable_json_fields
from squadron.review.rules import RulesSource
from squadron.review.saved_pr_review import (
    SAVE_HINT,
    SavedReviewError,
    apply_sort,
    drop_findings,
    load,
)
from tests.cli.pr_post_support import stub_review_result

HEAD = "b" * 40


def _record() -> PullRequestRecord:
    return PullRequestRecord(
        host="github.com",
        owner="ecorkran",
        repository="squadron",
        number=83,
        base_ref="main",
        head_ref="feature",
        head_sha=HEAD,
        url="https://github.com/ecorkran/squadron/pull/83",
    )


def _finding(title: str, severity: Severity, category: str = "logic") -> ReviewFinding:
    return ReviewFinding(
        severity=severity,
        title=title,
        description=f"{title} in detail",
        category=category,
        location="src/a.py:1",
    )


def _result(*findings: ReviewFinding) -> ReviewResult:
    verdict = Verdict.FAIL if any(f.severity is Severity.FAIL for f in findings) else Verdict.CONCERNS
    return stub_review_result(verdict=verdict, findings=list(findings))


def _saved(tmp_path: Path, result: ReviewResult) -> Path:
    target = PrTarget(_record(), RulesSource.PROJECT, qualify=False)
    return save_review_result(
        result,
        "code",
        as_json=True,
        reviews_dir=tmp_path,
        target=target,
        json_fields=target.json_fields(),
    )


def test_a_saved_review_loads_to_the_same_findings_model_verdict_and_sha(tmp_path: Path) -> None:
    result = _result(_finding("one", Severity.CONCERN), _finding("two", Severity.NOTE))
    saved = load(_saved(tmp_path, result))

    assert (saved.host, saved.owner, saved.repository, saved.number) == (
        "github.com",
        "ecorkran",
        "squadron",
        83,
    )
    assert saved.url == _record().url
    review = saved.review
    assert review.reviewed_sha == HEAD
    assert review.model == result.model
    assert review.verdict is result.verdict
    assert review.findings == result.structured_findings
    assert review.total_findings == 2
    assert [f.description for f in review.findings] == ["one in detail", "two in detail"]


def test_a_file_saved_before_this_slice_names_both_missing_keys(tmp_path: Path) -> None:
    old = tmp_path / "old.json"
    old.write_text(json.dumps(_result(_finding("one", Severity.CONCERN)).to_dict()))

    with pytest.raises(SavedReviewError) as raised:
        load(old)

    message = str(raised.value)
    assert "pr, reviewed_sha" in message
    assert SAVE_HINT in message


def test_a_non_numeric_number_names_the_key(tmp_path: Path) -> None:
    path = _saved(tmp_path, _result(_finding("one", Severity.CONCERN)))
    data = json.loads(path.read_text())
    data["pr"]["number"] = "eighty-three"
    path.write_text(json.dumps(data))

    with pytest.raises(SavedReviewError, match=r"pr\.number"):
        load(path)


@pytest.mark.parametrize("content", ["not json {", "[1, 2]", ""], ids=["garbage", "list", "empty"])
def test_a_file_that_is_not_a_saved_review_is_an_error_not_a_crash(
    tmp_path: Path, content: str
) -> None:
    path = tmp_path / "bad.json"
    path.write_text(content)

    with pytest.raises(SavedReviewError):
        load(path)


def test_a_missing_file_is_an_error_naming_it(tmp_path: Path) -> None:
    with pytest.raises(SavedReviewError, match="nope.json"):
        load(tmp_path / "nope.json")


def test_an_unrankable_severity_is_refused_at_load(tmp_path: Path) -> None:
    path = _saved(tmp_path, _result(_finding("one", Severity.CONCERN)))
    data = json.loads(path.read_text())
    data["structured_findings"][0]["severity"] = "catastrophic"
    path.write_text(json.dumps(data))

    with pytest.raises(SavedReviewError, match="severity"):
        load(path)


def _loaded(tmp_path: Path) -> PostableReview:
    result = _result(
        _finding("a fail", Severity.FAIL),
        _finding("first concern", Severity.CONCERN),
        _finding("second concern", Severity.CONCERN),
        _finding("an aside", Severity.NOTE),
    )
    return load(_saved(tmp_path, result)).review


def test_dropping_two_findings_removes_them_and_keeps_the_others_ids(tmp_path: Path) -> None:
    review = _loaded(tmp_path)
    ids = [f.id for f in review.findings]

    dropped = drop_findings(review, [ids[1], ids[3]])

    assert [f.id for f in dropped.findings] == [ids[0], ids[2]]
    assert dropped.total_findings == 4
    assert dropped.verdict is Verdict.FAIL


def test_dropping_every_concern_and_fail_gives_pass(tmp_path: Path) -> None:
    review = _loaded(tmp_path)
    ids = [f.id for f in review.findings]

    dropped = drop_findings(review, ids[:3])

    assert dropped.verdict is Verdict.PASS
    assert [f.id for f in dropped.findings] == [ids[3]]


def test_dropping_everything_leaves_no_findings_and_the_total_unchanged(tmp_path: Path) -> None:
    review = _loaded(tmp_path)
    ids = [f.id for f in review.findings]

    dropped = drop_findings(review, ids)

    assert dropped.findings == []
    assert dropped.total_findings == 4
    assert dropped.verdict is Verdict.PASS


def test_dropping_nothing_keeps_the_saved_verdict(tmp_path: Path) -> None:
    review = _loaded(tmp_path)

    assert drop_findings(review, []) is review


def test_an_unknown_id_is_named(tmp_path: Path) -> None:
    with pytest.raises(SavedReviewError, match="F099"):
        drop_findings(_loaded(tmp_path), ["F099"])


def test_the_file_is_not_rewritten(tmp_path: Path) -> None:
    path = _saved(tmp_path, _result(_finding("one", Severity.CONCERN)))
    before = path.read_bytes()

    drop_findings(load(path).review, [load(path).review.findings[0].id])

    assert path.read_bytes() == before


@pytest.mark.parametrize(("stored", "expected"), [(True, True), (False, False), (None, None)])
def test_complete_is_read_from_the_file(
    tmp_path: Path, stored: bool | None, expected: bool | None
) -> None:
    path = _saved(tmp_path, _result(_finding("one", Severity.CONCERN)))
    data = json.loads(path.read_text())
    if stored is not None:
        data["complete"] = stored
    path.write_text(json.dumps(data))

    assert load(path).review.complete is expected


def test_an_incomplete_review_with_no_gating_finding_left_is_unknown(tmp_path: Path) -> None:
    """A review with a failed stage never becomes PASS by dropping its findings (#424)."""
    review = replace(_loaded(tmp_path), complete=False)

    dropped = drop_findings(review, [f.id for f in review.findings[:3]])

    assert dropped.complete is False
    assert dropped.verdict is Verdict.UNKNOWN


def test_an_incomplete_review_with_a_concern_left_is_fail(tmp_path: Path) -> None:
    review = replace(_loaded(tmp_path), complete=False)
    concern = next(f for f in review.findings if f.level is Severity.CONCERN)

    dropped = drop_findings(review, [f.id for f in review.findings if f.id != concern.id])

    assert dropped.verdict is Verdict.FAIL


def _sorted(review: PostableReview, *answers: SortAnswer) -> PostableReview:
    """*review* with *answers* given to its first findings, in order."""
    ids = [finding.id for finding in review.findings]
    decisions = {
        finding_id: SortDecision(answer, "why")
        for finding_id, answer in zip(ids, answers, strict=False)
    }
    return apply_sort(review, FindingSort("claude-sonnet-5-6", decisions))


def _review_of(*findings: ReviewFinding, complete: bool = True) -> PostableReview:
    return replace(PostableReview.from_result(_result(*findings), HEAD), complete=complete)


def _coverage() -> ReviewFinding:
    return _finding("the review read too little", Severity.CONCERN, COVERAGE_CATEGORY)


def test_a_sort_drops_only_the_dropped_and_is_attached(tmp_path: Path) -> None:
    review = _loaded(tmp_path)
    ids = [f.id for f in review.findings]

    result = _sorted(review, SortAnswer.SKIP, SortAnswer.DROP, SortAnswer.SKIP)

    assert [f.id for f in result.findings] == [ids[0], ids[2], ids[3]]
    assert result.verdict is Verdict.PASS
    assert result.total_findings == 4
    assert result.sort is not None
    assert list(result.sort.decisions) == ids[:3]


def test_a_sort_with_no_decisions_returns_the_review_itself(tmp_path: Path) -> None:
    review = _loaded(tmp_path)

    assert apply_sort(review, FindingSort("m", {})) is review


@pytest.mark.parametrize(
    ("severity", "answer", "expected"),
    [
        (Severity.CONCERN, SortAnswer.BLOCK, Verdict.FAIL),
        (Severity.FAIL, SortAnswer.FIX, Verdict.PASS),
        (Severity.FAIL, SortAnswer.UNDECIDED, Verdict.PASS),
        (Severity.FAIL, SortAnswer.SKIP, Verdict.PASS),
    ],
)
def test_only_a_block_makes_a_sorted_finding_count(
    severity: Severity, answer: SortAnswer, expected: Verdict
) -> None:
    result = _sorted(_review_of(_finding("one", severity)), answer)

    assert result.verdict is expected
    assert len(result.findings) == 1


@pytest.mark.parametrize(
    ("findings", "answers", "complete", "expected"),
    [
        ([], [SortAnswer.FIX], False, Verdict.UNKNOWN),
        ([_coverage()], [SortAnswer.FIX], False, Verdict.FAIL),
        ([_coverage()], [SortAnswer.FIX], True, Verdict.CONCERNS),
    ],
    ids=["incomplete", "incomplete with coverage", "coverage"],
)
def test_what_was_not_sent_still_counts(
    findings: list[ReviewFinding], answers: list[SortAnswer], complete: bool, expected: Verdict
) -> None:
    review = _review_of(_finding("one", Severity.CONCERN), *findings, complete=complete)

    assert _sorted(review, *answers).verdict is expected


def _undercovered(*findings: ReviewFinding) -> ReviewResult:
    result = _result(*findings)
    result.coverage_findings = [_coverage()]
    return result


def _round_trip(result: ReviewResult, tmp_path: Path) -> PostableReview:
    """*result* as ``--json`` saves it and ``--from`` loads it."""
    target = PrTarget(_record(), RulesSource.PROJECT, qualify=False)
    path = save_review_result(
        result,
        "code",
        as_json=True,
        reviews_dir=tmp_path,
        target=target,
        json_fields={**target.json_fields(), **postable_json_fields(result)},
    )
    return load(path).review


@pytest.mark.parametrize("saved", [False, True], ids=["new", "saved"])
def test_a_sort_never_makes_an_undercovered_review_pass(tmp_path: Path, saved: bool) -> None:
    """The reviewer said CONCERNS, so nothing else says it read too little (#478)."""
    result = _undercovered(_finding("one", Severity.CONCERN), _finding("two", Severity.CONCERN))
    review = _round_trip(result, tmp_path) if saved else PostableReview.from_result(result, HEAD)

    judged = _sorted(review, SortAnswer.SKIP, SortAnswer.DROP)

    assert judged.verdict is Verdict.CONCERNS
    assert [(f.id, f.category) for f in judged.findings] == [
        ("F003", COVERAGE_CATEGORY),
        ("F001", "logic"),
    ]
    assert judged.total_findings == 3


def test_a_blocked_undercovered_review_is_only_failed() -> None:
    review = PostableReview.from_result(_undercovered(_finding("one", Severity.CONCERN)), HEAD)

    judged = _sorted(review, SortAnswer.BLOCK)

    assert judged.verdict is Verdict.FAIL
    assert [f.id for f in judged.findings] == ["F001"]


def test_dropping_every_finding_of_an_undercovered_review_is_not_a_pass() -> None:
    review = PostableReview.from_result(_undercovered(_finding("one", Severity.CONCERN)), HEAD)

    dropped = drop_findings(review, ["F001"])

    assert dropped.verdict is Verdict.CONCERNS
    assert [f.category for f in dropped.findings] == [COVERAGE_CATEGORY]
