"""The "Outside the change" section in the file, the JSON and the terminal (954 D2)."""

from __future__ import annotations

from typing import cast

import pytest

from squadron.cli.commands.review import _display_terminal  # pyright: ignore[reportPrivateUsage]
from squadron.review.models import (
    RecipeReviewInfo,
    ReviewFinding,
    ReviewResult,
    Severity,
    Verdict,
    VerdictSource,
)
from squadron.review.parsers import parse_review_output
from squadron.review.persistence import (
    NO_GATING_FINDINGS_LINE,
    SliceInfo,
    format_review_markdown,
    not_gating_count,
)
from squadron.review.rounds.gating_scope import OutsideChange, OutsideFinding, OutsideReason

HOSTILE_TITLE = "pipe | and ### [FAIL] fake and [red]markup[/red]"


def _finding(title: str = "inside", severity: Severity = Severity.CONCERN) -> ReviewFinding:
    return ReviewFinding(
        severity=severity,
        title=title,
        description="body",
        category="correctness",
        location="src/a.py:42",
    )


def _result(
    findings: list[ReviewFinding],
    outside: list[OutsideFinding],
    verdict_before: Verdict | None = None,
    verdict: Verdict = Verdict.CONCERNS,
) -> ReviewResult:
    result = ReviewResult(
        verdict=verdict,
        findings=findings,
        raw_output="raw",
        template_name="code",
        input_files={},
        model="opus",
        verdict_source=VerdictSource.DERIVED,
    )
    result.outside_change = OutsideChange(outside, verdict_before=verdict_before)
    return result


def _moved(title: str = HOSTILE_TITLE) -> OutsideFinding:
    finding = ReviewFinding(
        severity=Severity.FAIL,
        title=title,
        description="d",
        category="correctness",
        location="src/old.py:210",
    )
    return OutsideFinding(finding, OutsideReason.PRE_EXISTING)


def _markdown(result: ReviewResult) -> str:
    info = SliceInfo(
        index=1,
        name="n",
        slice_name="n",
        design_file="d.md",
        task_files=[],
        arch_file="a.md",
        project="squadron",
    )
    return format_review_markdown(result, "code", info)


def test_section_sits_before_findings_with_the_verdict_line() -> None:
    text = _markdown(_result([_finding()], [_moved()], verdict_before=Verdict.FAIL))
    outside, findings = text.index("## Outside the change"), text.index("## Findings")
    assert outside < findings
    section = text[outside:findings]
    assert "Verdict before these findings were moved: FAIL." in section
    assert "| Reason | Severity | Category | Location | Title |" in section
    assert "pre-existing" in section


def test_a_hostile_title_stays_one_row_and_parses_as_no_extra_finding() -> None:
    text = _markdown(_result([_finding()], [_moved()]))
    rows = [line for line in text.splitlines() if line.startswith("| pre-existing")]
    assert len(rows) == 1
    parsed = parse_review_output(text, "code", {})
    assert [f.title for f in parsed.findings] == ["inside"]


def test_every_finding_moved_gives_the_no_gating_line_with_the_count() -> None:
    text = _markdown(_result([], [_moved("one"), _moved("two")]))
    findings = text.split("## Findings", 1)[1]
    assert NO_GATING_FINDINGS_LINE.format(count=2) in findings
    assert "No specific findings." not in text
    assert "(listed above)." in findings


def test_the_count_adds_a_recipe_s_not_gating_findings() -> None:
    result = _result([], [_moved()])
    result.recipe = RecipeReviewInfo(name="duo", complete=True, stage_section="## Recipe", not_gating=3)
    assert not_gating_count(result) == 4


def test_a_result_with_findings_has_no_not_gating_count() -> None:
    assert not_gating_count(_result([_finding()], [_moved()])) == 0


def test_to_dict_lists_the_moved_findings_with_a_reason() -> None:
    payload = _result([_finding()], [_moved()]).to_dict()
    moved = payload["outside_change"]
    assert isinstance(moved, list)
    assert moved[0]["reason"] == "pre-existing"
    assert moved[0]["location"] == "src/old.py:210"
    findings = cast(list[dict[str, object]], _result([_finding()], []).to_dict()["findings"])
    finding_keys = set(findings[0])
    assert set(moved[0]) == {*finding_keys, "reason"}


def test_to_dict_has_an_empty_list_when_nothing_moved() -> None:
    result = ReviewResult(
        verdict=Verdict.PASS, findings=[], raw_output="r", template_name="code", input_files={}
    )
    assert result.to_dict()["outside_change"] == []


def test_terminal_prints_the_table_and_the_no_gating_line(
    capsys: pytest.CaptureFixture[str],
) -> None:
    _display_terminal(_result([], [_moved("one")], verdict_before=Verdict.FAIL, verdict=Verdict.PASS))
    out = capsys.readouterr().out
    assert "Outside the change" in out
    assert "pre-existing" in out
    assert "src/old.py:210" in out
    assert NO_GATING_FINDINGS_LINE.format(count=1) in out
    assert "No specific findings" not in out


def test_terminal_shows_markup_in_a_title_literally(capsys: pytest.CaptureFixture[str]) -> None:
    _display_terminal(_result([_finding()], [_moved()]))
    assert "[red]markup[/red]" in capsys.readouterr().out


# --- the carried-from tag (954 D7) -----------------------------------------------------


def _carried(title: str = "carried", round_number: int | None = 0) -> ReviewFinding:
    finding = _finding(title)
    finding.carried_from = round_number
    return finding


def test_a_carried_finding_is_written_with_its_tag_and_parses_back() -> None:
    result = _result([_carried(), _finding("fresh")], [])
    result.outside_change = None
    text = _markdown(result)

    parsed = parse_review_output(text, "code", {})

    by_title = {f.title: f for f in parsed.findings}
    assert by_title["carried"].carried_from == 0
    assert by_title["fresh"].carried_from is None
    assert "carried-from" not in by_title["carried"].description
    assert "carried-from: 0" in text.split("### [CONCERN] carried", 1)[1].splitlines()[1]


def test_a_malformed_carried_from_is_ignored_with_a_warning(
    caplog: pytest.LogCaptureFixture,
) -> None:
    text = "## Findings\n\n### [CONCERN] odd\ncarried-from: later\n\nbody\n"
    with caplog.at_level("WARNING"):
        parsed = parse_review_output(text, "code", {})
    assert parsed.findings[0].carried_from is None
    assert any("carried-from" in r.getMessage() for r in caplog.records)


def test_structured_findings_carry_the_description_and_round() -> None:
    structured = _result([_carried("c", 2)], []).structured_findings[0]
    assert structured.description == "body"
    assert structured.carried_from == 2
