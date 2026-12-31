"""``finish_later_round`` and ``no_reviewer_result``: compose a later round (954 D5-D7)."""

from __future__ import annotations

import asyncio
from pathlib import Path
from unittest.mock import AsyncMock, patch

import pytest

from squadron.pipeline.actions.review import ReviewAction
from squadron.pipeline.actions.review_outputs import FINDING_REVIEWERS
from squadron.pipeline.actions.review_round_finish import finish_later_round, no_reviewer_result
from squadron.review.addressed.judge import JudgeLegResult
from squadron.review.addressed.models import FindingOutcome, FindingStatus, SettlingScreen
from squadron.review.models import (
    RecipeReviewInfo,
    ReviewFinding,
    ReviewResult,
    Severity,
    Verdict,
    VerdictSource,
)
from squadron.review.parsers import parse_review_output
from squadron.review.persistence import format_review_markdown
from squadron.review.rounds.sections import NO_REVIEWER_CALLED_LINE
from tests.pipeline.actions.round_check_support import (
    earlier_finding,
    later_round_repo,
    round_context,
    round_plan,
)

_JUDGE = "squadron.pipeline.actions.review_open_check.judge_residue"
_OUTSIDE_WHOLE = "src/other.py:1"
_INSIDE_ROUND = "src/app.py:2"


def _addressed(*ids: str) -> JudgeLegResult:
    return JudgeLegResult(
        outcomes=[FindingOutcome(i, FindingStatus.ADDRESSED, SettlingScreen.JUDGE) for i in ids]
    )


def _new(
    title: str = "new defect", category: str = "security-hygiene", carried_from: int | None = None
) -> ReviewFinding:
    return ReviewFinding(
        severity=Severity.CONCERN,
        title=title,
        description=f"{title} detail",
        category=category,
        location=_INSIDE_ROUND,
        location_verified=True,
        carried_from=carried_from,
    )


def _reviewed(findings: list[ReviewFinding], recipe: RecipeReviewInfo | None = None) -> ReviewResult:
    return ReviewResult(
        verdict=Verdict.CONCERNS if findings else Verdict.PASS,
        findings=findings,
        raw_output="raw",
        template_name="code",
        input_files={"diff": "A..B"},
        verdict_source=VerdictSource.STATED,
        recipe=recipe,
    )


@pytest.fixture
def repo(tmp_path: Path) -> Path:
    return later_round_repo(tmp_path / "repo")


async def _finish(
    repo: Path,
    earlier: list[dict[str, object]],
    result: ReviewResult,
    judge: JudgeLegResult | None = None,
) -> ReviewResult:
    with patch(_JUDGE, AsyncMock(return_value=judge or JudgeLegResult())):
        await finish_later_round(
            round_context(repo), round_plan(repo, earlier), result, judge_model="judge-alias"
        )
    return result


@pytest.mark.asyncio
async def test_every_earlier_finding_closed_and_none_new_passes(repo: Path) -> None:
    earlier = [earlier_finding("F001", _INSIDE_ROUND), earlier_finding("F002", "src/app.py#add")]

    result = await _finish(repo, earlier, _reviewed([]), _addressed("F001", "F002"))

    assert result.findings == []
    assert result.verdict is Verdict.PASS
    assert result.verdict_source is VerdictSource.DERIVED
    assert result.earlier_findings is not None
    assert [entry.open for entry in result.earlier_findings] == [False, False]


@pytest.mark.asyncio
async def test_the_same_for_an_incomplete_recipe_is_unknown(repo: Path) -> None:
    recipe = RecipeReviewInfo(name="r", complete=False, stage_section="")
    earlier = [earlier_finding("F001", _INSIDE_ROUND)]

    result = await _finish(repo, earlier, _reviewed([], recipe), _addressed("F001"))

    assert result.verdict is Verdict.UNKNOWN


@pytest.mark.asyncio
async def test_a_finding_raised_again_is_carried_once_with_no_duplicate(repo: Path) -> None:
    earlier = [earlier_finding("F001", _INSIDE_ROUND)]
    again = _new(title="worded differently", category="correctness")

    result = await _finish(repo, earlier, _reviewed([again]))

    assert [f.title for f in result.findings] == ["summary of F001"]
    assert result.findings[0].carried_from == 0
    assert result.verdict is Verdict.CONCERNS


@pytest.mark.asyncio
async def test_a_carried_finding_is_never_classified_again(repo: Path) -> None:
    """Its first line is outside the round's lines and outside the whole range: it still gates."""
    earlier = [earlier_finding("F001", _OUTSIDE_WHOLE), earlier_finding("F002", "src/app.py:1")]

    result = await _finish(repo, earlier, _reviewed([]))

    assert [f.location for f in result.findings] == [_OUTSIDE_WHOLE, "src/app.py:1"]
    assert result.outside_change is None
    assert result.verdict is Verdict.CONCERNS


@pytest.mark.asyncio
async def test_a_carried_from_tag_the_reviewer_wrote_is_cleared(repo: Path) -> None:
    result = await _finish(repo, [], _reviewed([_new(carried_from=7)]))

    assert [f.carried_from for f in result.findings] == [None]


@pytest.mark.asyncio
async def test_a_finding_carried_twice_keeps_the_round_that_first_raised_it(repo: Path) -> None:
    carried_once = {**earlier_finding("F001", _OUTSIDE_WHOLE), "carried_from": 0}

    result = await _finish(repo, [carried_once], _reviewed([]))

    assert [f.carried_from for f in result.findings] == [0]


@pytest.mark.asyncio
async def test_a_recipe_round_keeps_reviewers_in_step_with_findings(repo: Path) -> None:
    recipe = RecipeReviewInfo(name="r", complete=True, stage_section="", finding_reviewers=(("opus",),))
    earlier = [{**earlier_finding("F001", _OUTSIDE_WHOLE), FINDING_REVIEWERS: ["haiku", "sonnet"]}]

    result = await _finish(repo, earlier, _reviewed([_new()], recipe))

    assert [f.title for f in result.findings] == ["summary of F001", "new defect"]
    assert result.recipe is not None
    assert result.recipe.finding_reviewers == (("haiku", "sonnet"), ("opus",))


@pytest.mark.asyncio
async def test_the_saved_file_lists_earlier_findings_then_findings_with_counts(repo: Path) -> None:
    earlier = [earlier_finding("F001", _OUTSIDE_WHOLE), earlier_finding("F002", "src/app.py#add")]
    inputs = {"diff": "A..B"}
    result = _reviewed([_new()])
    result.input_files = inputs

    await _finish(repo, earlier, result, _addressed("F002"))
    text = format_review_markdown(result, "code")

    assert text.index("**Earlier findings:** carried 1, new 1, closed 1") < text.index(
        "## Earlier findings"
    )
    assert text.index("## Earlier findings") < text.index("## Findings")
    assert "Round diff: A..B." in text
    assert "| F001 | CONCERN | src/other.py:1 | summary of F001 | open |" in text
    assert "| F002 | CONCERN | src/app.py\\#add | summary of F002 | closed | judge |" in text
    assert "carried-from: 0" in text
    parsed = parse_review_output(text, "code", {})
    assert [f.title for f in parsed.findings] == ["summary of F001", "new defect"]
    assert [f.carried_from for f in parsed.findings] == [0, None]


@pytest.mark.asyncio
async def test_a_hostile_carried_title_is_one_table_row_and_parses_as_nothing_else(
    repo: Path,
) -> None:
    hostile = "pipe | and ### [FAIL] fake and [red]markup[/red]"
    earlier = [{**earlier_finding("F001", _OUTSIDE_WHOLE), "summary": hostile}]
    result = _reviewed([])
    await _finish(repo, earlier, result)

    text = format_review_markdown(result, "code")
    section = text[text.index("## Earlier findings") : text.index("## Findings")]

    rows = [line for line in section.splitlines() if line.startswith("| F001")]
    assert len(rows) == 1
    assert "\n### [FAIL]" not in section
    parsed = parse_review_output(text, "code", {})
    assert [f.title for f in parsed.findings] == [hostile]


def test_a_round_with_no_reviewer_for_a_recipe_gives_reviewers_to_every_carried_finding(
    repo: Path,
) -> None:
    result = no_reviewer_result("code", {"diff": "A..B"}, "haiku-line-pass")
    assert result.raw_output == NO_REVIEWER_CALLED_LINE
    assert result.recipe is not None
    assert result.recipe.complete is True
    earlier = [
        {**earlier_finding("F001", _OUTSIDE_WHOLE), FINDING_REVIEWERS: ["haiku"]},
        {**earlier_finding("F002", "src/app.py:1"), FINDING_REVIEWERS: ["sonnet", "opus"]},
    ]

    with patch(_JUDGE, AsyncMock(return_value=JudgeLegResult())):
        asyncio.run(
            finish_later_round(round_context(repo), round_plan(repo, earlier), result, judge_model=None)
        )

    dicts = ReviewAction._finding_dicts(result)  # pyright: ignore[reportPrivateUsage]
    assert [d[FINDING_REVIEWERS] for d in dicts] == [("haiku",), ("sonnet", "opus")]  # pyright: ignore[reportIndexIssue,reportArgumentType]


def test_a_round_with_no_reviewer_names_the_missing_call_in_its_file(repo: Path) -> None:
    result = no_reviewer_result("code", {"diff": "A..B"}, None)
    assert result.recipe is None
    result.earlier_findings = []
    text = format_review_markdown(result, "code")
    assert NO_REVIEWER_CALLED_LINE in text
    assert "**Earlier findings:** carried 0, new 0, closed 0" in text


@pytest.mark.asyncio
async def test_an_undercovered_round_that_repeats_a_closed_finding_is_no_pass(repo: Path) -> None:
    """Nothing is left open, but the reviewer read too little (#478)."""
    reviewed = _reviewed([])
    reviewed.verdict = Verdict.CONCERNS
    reviewed.coverage_findings = [_new(title="read too little", category="review-coverage")]

    result = await _finish(repo, [earlier_finding("F001", _INSIDE_ROUND)], reviewed, _addressed("F001"))

    assert result.verdict is Verdict.CONCERNS
    assert [f.title for f in result.findings] == ["read too little"]
