"""The gating rule and its entry point (954 D1, D2)."""

from __future__ import annotations

import logging
from pathlib import Path

import pytest

from squadron.review.models import (
    RecipeReviewInfo,
    ReviewFinding,
    ReviewResult,
    Severity,
    Verdict,
    VerdictSource,
)
from squadron.review.rounds.changed_lines import ChangedLines
from squadron.review.rounds.gating_scope import (
    OutsideReason,
    apply_gating_scope,
    outside_reason,
)
from tests.review.rounds.git_repo import (
    DELETION_PATH,
    MIDDLE_PATH,
    NEW_PATH,
    UNTOUCHED_PATH,
    YAML_PATH,
    GitFixture,
    build_git_fixture,
    git,
)

WHOLE = ChangedLines(
    paths=frozenset({"src/a.py", "src/b.py", "src/new.py", "config/settings.yaml"}),
    ranges={
        "src/a.py": [(40, 44)],
        "src/b.py": [(50, 51)],
        "src/new.py": [(1, 12)],
        "config/settings.yaml": [(2, 2)],
    },
)
ROUND = ChangedLines(paths=frozenset({"src/a.py"}), ranges={"src/a.py": [(40, 44)]})


def _finding(
    location: str | None,
    *,
    severity: Severity = Severity.CONCERN,
    verified: bool | None = True,
    title: str = "t",
) -> ReviewFinding:
    return ReviewFinding(
        severity=severity,
        title=title,
        description="d",
        category="correctness",
        location=location,
        location_verified=verified,
    )


def _reason(
    finding: ReviewFinding,
    *,
    exists: bool = True,
    round_changes: ChangedLines | None = None,
) -> OutsideReason | None:
    return outside_reason(finding, WHOLE, round_changes, exists=lambda _path: exists)


@pytest.mark.parametrize(
    ("location", "expected"),
    [
        ("src/a.py:42", None),
        ("src/a.py:47", None),
        ("src/a.py:48", OutsideReason.PRE_EXISTING),
        ("src/a.py:36", OutsideReason.PRE_EXISTING),
        ("src/a.py:37", None),
        ("src/a.py:38-41", None),
        ("src/untouched.py:10", OutsideReason.PRE_EXISTING),
        ("src/untouched.py#func", OutsideReason.PRE_EXISTING),
        ("src/untouched.py", OutsideReason.PRE_EXISTING),
        ("src/a.py#func", None),
        ("src/a.py", None),
        ("a.py:42", None),
        ("a.py:90", OutsideReason.PRE_EXISTING),
        ("config/settings.yaml:2", None),
        ("src/b.py:50", None),
        ("src/b.py:51", None),
        ("src/new.py:9", None),
        ("unverified", None),
        ("<placeholder>", None),
    ],
)
def test_the_design_test_cases(location: str, expected: OutsideReason | None) -> None:
    assert _reason(_finding(location)) == expected


def test_a_line_past_the_end_of_an_untouched_file_gates() -> None:
    assert _reason(_finding("src/untouched.py:900", verified=False)) is None


def test_a_line_citation_never_checked_gates() -> None:
    assert _reason(_finding("src/untouched.py:10", verified=None)) is None


def test_a_missing_file_gates() -> None:
    assert _reason(_finding("src/missing.py:10"), exists=False) is None


def test_no_location_gates() -> None:
    assert _reason(_finding(None)) is None


@pytest.mark.parametrize("severity", [Severity.NOTE, Severity.PASS])
def test_note_and_pass_are_not_classified(severity: Severity) -> None:
    assert _reason(_finding("src/untouched.py:10", severity=severity)) is None


def test_inside_the_whole_range_but_outside_the_round_is_earlier_code() -> None:
    finding = _finding("src/b.py:50")
    assert _reason(finding, round_changes=ROUND) == OutsideReason.EARLIER_CODE
    assert _reason(_finding("src/a.py:42"), round_changes=ROUND) is None


def test_outside_the_whole_range_is_pre_existing_even_with_a_round() -> None:
    assert _reason(_finding("src/untouched.py:10"), round_changes=ROUND) == OutsideReason.PRE_EXISTING


# --- apply_gating_scope, on the real git fixture ---------------------------------------


@pytest.fixture
def fixture(tmp_path: Path) -> GitFixture:
    return build_git_fixture(tmp_path / "repo")


def _result(
    findings: list[ReviewFinding],
    verdict: Verdict = Verdict.FAIL,
    source: VerdictSource | None = VerdictSource.STATED,
) -> ReviewResult:
    return ReviewResult(
        verdict=verdict,
        findings=findings,
        raw_output="raw",
        template_name="code",
        input_files={},
        verdict_source=source,
    )


def _inside() -> ReviewFinding:
    return _finding(f"{MIDDLE_PATH}:42", severity=Severity.CONCERN, title="inside")


def _outside_finding(severity: Severity = Severity.FAIL) -> ReviewFinding:
    return _finding(f"{UNTOUCHED_PATH}:10", severity=severity, title="outside")


def test_stated_fail_with_the_fail_moved_becomes_concerns(fixture: GitFixture) -> None:
    result = _result([_outside_finding(), _inside()])
    apply_gating_scope(result, fixture.diff_range, str(fixture.repo))

    assert [f.title for f in result.findings] == ["inside"]
    assert result.verdict is Verdict.CONCERNS
    assert result.verdict_source is VerdictSource.DERIVED
    assert result.stated_verdict is None
    assert result.outside_change is not None
    assert result.outside_change.verdict_before is Verdict.FAIL
    assert [o.reason for o in result.outside_change.findings] == [OutsideReason.PRE_EXISTING]


def test_stated_verdict_set_by_408_is_unchanged(fixture: GitFixture) -> None:
    result = _result([_outside_finding(), _inside()])
    result.stated_verdict = Verdict.PASS
    apply_gating_scope(result, fixture.diff_range, str(fixture.repo))
    assert result.stated_verdict is Verdict.PASS


def test_imposed_fail_stays_fail_with_every_finding_moved(fixture: GitFixture) -> None:
    result = _result([_outside_finding()], source=VerdictSource.IMPOSED)
    apply_gating_scope(result, fixture.diff_range, str(fixture.repo))
    assert result.findings == []
    assert result.verdict is Verdict.FAIL
    assert result.outside_change is not None
    assert result.outside_change.verdict_before is None


def test_nothing_outside_leaves_the_result_alone(fixture: GitFixture) -> None:
    result = _result([_inside()], verdict=Verdict.CONCERNS)
    apply_gating_scope(result, fixture.diff_range, str(fixture.repo))
    assert result.outside_change is None
    assert result.verdict is Verdict.CONCERNS
    assert result.verdict_source is VerdictSource.STATED


def test_recipe_result_drops_the_moved_findings_reviewers(fixture: GitFixture) -> None:
    result = _result([_inside(), _outside_finding(), _finding(f"{NEW_PATH}:3", title="new")])
    result.recipe = RecipeReviewInfo(
        name="duo",
        complete=True,
        stage_section="## Recipe",
        not_gating=2,
        finding_reviewers=(("a",), ("b",), ("a", "b")),
    )
    apply_gating_scope(result, fixture.diff_range, str(fixture.repo))
    assert result.recipe is not None
    assert result.recipe.finding_reviewers == (("a",), ("a", "b"))
    assert result.recipe.not_gating == 2
    assert result.recipe.stage_section == "## Recipe"


def test_an_incomplete_recipe_whose_only_finding_moves_is_never_a_pass(fixture: GitFixture) -> None:
    result = _result([_outside_finding()], verdict=Verdict.FAIL, source=VerdictSource.DERIVED)
    result.recipe = RecipeReviewInfo(
        name="duo", complete=False, stage_section="", finding_reviewers=(("a",),)
    )
    apply_gating_scope(result, fixture.diff_range, str(fixture.repo))
    assert result.verdict is Verdict.UNKNOWN


def test_git_failure_moves_nothing_and_warns(
    fixture: GitFixture, caplog: pytest.LogCaptureFixture
) -> None:
    result = _result([_outside_finding()])
    with caplog.at_level(logging.WARNING):
        apply_gating_scope(result, "nosuchref..alsonone", str(fixture.repo))
    assert len(result.findings) == 1
    assert result.outside_change is None
    assert any("git diff -U0 nosuchref..alsonone" in r.getMessage() for r in caplog.records)


def test_round_range_marks_earlier_code(fixture: GitFixture) -> None:
    # A third commit touches only a.py; b.py's change belongs to the earlier round.
    a_path = fixture.repo / MIDDLE_PATH
    a_path.write_text(a_path.read_text() + "appended\n")
    git(fixture.repo, "commit", "-q", "-am", "round")
    third = git(fixture.repo, "rev-parse", "HEAD")
    result = _result(
        [_finding(f"{DELETION_PATH}:50", title="earlier"), _finding(f"{MIDDLE_PATH}:106", title="new")],
        verdict=Verdict.CONCERNS,
    )
    apply_gating_scope(
        result,
        f"{fixture.base}..{third}",
        str(fixture.repo),
        round_range=f"{fixture.head}..{third}",
    )
    assert [f.title for f in result.findings] == ["new"]
    assert result.outside_change is not None
    assert [o.reason for o in result.outside_change.findings] == [OutsideReason.EARLIER_CODE]


def test_yaml_file_changed_in_the_range_gates(fixture: GitFixture) -> None:
    result = _result([_finding(f"{YAML_PATH}:2")], verdict=Verdict.CONCERNS)
    apply_gating_scope(result, fixture.diff_range, str(fixture.repo))
    assert len(result.findings) == 1


@pytest.mark.parametrize("is_recipe", [False, True], ids=["one model", "recipe"])
def test_an_undercovered_review_is_no_pass_when_every_finding_moves(
    fixture: GitFixture, is_recipe: bool
) -> None:
    """It read too little, and its only finding is outside the change (#478)."""
    coverage = _finding(None, title="read too little")
    result = _result([_outside_finding()])
    result.coverage_findings = [coverage]
    if is_recipe:
        result.recipe = RecipeReviewInfo(
            name="duo", complete=True, stage_section="", finding_reviewers=(("a",),)
        )

    apply_gating_scope(result, fixture.diff_range, str(fixture.repo))

    assert result.verdict is Verdict.CONCERNS
    assert result.findings == [coverage]
    assert result.coverage_findings == []
    if is_recipe:
        assert result.recipe is not None
        assert result.recipe.finding_reviewers == ((),)
