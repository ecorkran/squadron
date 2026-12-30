"""A later ``round_scope: changes`` round through ``ReviewAction``, single-model path (954 D5-D7)."""

from __future__ import annotations

import dataclasses
import logging
from pathlib import Path
from typing import Any
from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from squadron.core.usage import CostBasis, TokenUsage, UsageRecord
from squadron.pipeline.actions import ActionType
from squadron.pipeline.actions.review import ReviewAction
from squadron.pipeline.actions.review_rounds import RANGE_END_KEY, resolve_round
from squadron.pipeline.models import ActionContext, ActionResult
from squadron.pipeline.resolver import ResolvedModel
from squadron.pipeline.usage_capture import UsageCapture
from squadron.providers.base import USAGE_KEY
from squadron.review.addressed.judge import JUDGE_TEMPLATE_NAME, JudgeLegResult
from squadron.review.models import ReviewFinding, ReviewResult, Severity, Verdict, VerdictSource
from squadron.review.persistence import REVIEWS_DIR
from squadron.review.rounds.sections import NO_REVIEWER_CALLED_LINE
from squadron.review.templates import ReviewTemplate, get_template, load_all_templates
from tests.pipeline.actions.round_check_support import (
    WHOLE_RANGE,
    earlier_finding,
    git,
    later_round_repo,
)

_P = "squadron.pipeline.actions.review"
_JUDGE = "squadron.pipeline.actions.review_open_check.judge_residue"
_ROUNDS = "squadron.pipeline.actions.review_rounds"
_REVIEWER_COST = 0.02
_JUDGE_COST = 0.01


@pytest.fixture
def repo(tmp_path: Path) -> Path:
    return later_round_repo(tmp_path / "repo")


def _earlier_review(repo: Path, findings: list[dict[str, object]], end: str = "HEAD~1") -> ActionResult:
    return ActionResult(
        success=True,
        action_type=ActionType.REVIEW,
        outputs={},
        findings=list(findings),
        metadata={"template": "code", RANGE_END_KEY: git(repo, "rev-parse", end)},
    )


def _context(
    repo: Path, earlier: ActionResult | None, iteration: int = 1, **params: object
) -> ActionContext:
    resolver = MagicMock()
    resolver.resolve_full.return_value = ResolvedModel("claude-sonnet-4-20250514", None)
    return ActionContext(
        pipeline_name="p",
        run_id="run-1",
        params={"template": "code", "diff": WHOLE_RANGE, "round_scope": "changes", **params},
        step_name="review",
        step_index=0,
        prior_outputs={} if earlier is None else {"review": earlier},
        resolver=resolver,
        cf_client=MagicMock(),
        cwd=str(repo),
        iteration=iteration,
        usage_capture=UsageCapture(set()),
    )


def _new_finding(title: str = "new defect") -> ReviewFinding:
    return ReviewFinding(
        severity=Severity.CONCERN,
        title=title,
        description=f"{title} detail",
        category="security-hygiene",
        location="src/app.py:2",
        location_verified=True,
    )


def _reviewed(findings: list[ReviewFinding]) -> ReviewResult:
    return ReviewResult(
        verdict=Verdict.CONCERNS if findings else Verdict.PASS,
        findings=findings,
        raw_output="raw",
        template_name="code",
        input_files={},
        model="claude-sonnet-4-20250514",
        verdict_source=VerdictSource.STATED,
        turns=2,
        cost_usd=_REVIEWER_COST,
        cost_basis=CostBasis.PROVIDER,
    )


def _judge_usage() -> UsageRecord:
    return UsageRecord(
        model="sonnet",
        alias=None,
        profile=None,
        effort=None,
        turns=1,
        duration_seconds=None,
        usage=TokenUsage(),
        cost_usd=_JUDGE_COST,
        cost_basis=CostBasis.PROVIDER,
    )


def _saved(result: ActionResult) -> str:
    return Path(str(result.outputs["review_file"])).read_text(encoding="utf-8")


async def _run(
    repo: Path, context: ActionContext, findings: list[ReviewFinding]
) -> tuple[ActionResult, MagicMock, AsyncMock]:
    judge = AsyncMock(return_value=JudgeLegResult(usage=_judge_usage()))
    with (
        patch(f"{_P}.run_review_with_profile", return_value=_reviewed(findings)) as reviewer,
        patch(_JUDGE, judge),
    ):
        result = await ReviewAction().execute(context)
    return result, reviewer, judge


@pytest.mark.asyncio
async def test_the_reviewer_gets_the_round_range_and_the_earlier_findings(repo: Path) -> None:
    earlier = _earlier_review(repo, [earlier_finding("F001", "src/app.py:2")])
    result, reviewer, _ = await _run(repo, _context(repo, earlier), [])

    assert result.success, result.error
    inputs: dict[str, Any] = reviewer.call_args.args[1]
    assert inputs["diff"] == f"{git(repo, 'rev-parse', 'HEAD~1')}..{git(repo, 'rev-parse', 'HEAD')}"
    assert "summary of F001" in inputs["earlier_findings"]
    # The earlier finding is still open, so the round carries it and fails to pass.
    assert [f["summary"] for f in result.findings] == ["summary of F001"]  # type: ignore[index]


@pytest.mark.asyncio
async def test_a_note_finding_is_not_offered_to_the_open_check(repo: Path) -> None:
    earlier = _earlier_review(repo, [earlier_finding("F001", "src/app.py:2")])
    note = _new_finding("only a note")
    note.severity = Severity.NOTE
    concern = _new_finding("a concern")
    _, _, judge = await _run(repo, _context(repo, earlier), [note, concern])

    offered = [record.summary for record in judge.call_args.kwargs["fresh_findings"]]
    assert offered == ["a concern"]


@pytest.mark.asyncio
async def test_reviewer_and_judge_spend_is_one_summed_record(repo: Path) -> None:
    earlier = _earlier_review(repo, [earlier_finding("F001", "src/app.py:2")])
    result, _, judge = await _run(repo, _context(repo, earlier), [_new_finding()])

    assert judge.call_count == 1
    record = UsageRecord.from_dict(result.metadata[USAGE_KEY])  # type: ignore[arg-type]
    assert record.cost_usd == pytest.approx(_REVIEWER_COST + _JUDGE_COST)
    assert record.turns == 3
    assert record.model == "claude-sonnet-4-20250514"


@pytest.mark.asyncio
async def test_the_judge_runs_on_its_templates_model_not_the_steps(repo: Path) -> None:
    load_all_templates()
    template = get_template(JUDGE_TEMPLATE_NAME)
    assert template is not None and template.model is not None
    earlier = _earlier_review(repo, [earlier_finding("F001", "src/app.py:2")])
    _, _, judge = await _run(repo, _context(repo, earlier, model="opus"), [])

    assert judge.call_args.kwargs["model"] == template.model


@pytest.mark.asyncio
@pytest.mark.parametrize("template_registered", [False, True])
async def test_a_judge_template_with_no_model_fails_the_round_before_any_call(
    repo: Path, template_registered: bool
) -> None:
    """No silent fallback to the step's model (954 D6): the round fails and names the template."""
    load_all_templates()
    real = get_template(JUDGE_TEMPLATE_NAME)
    assert real is not None
    judge_template = dataclasses.replace(real, model=None) if template_registered else None

    def lookup(name: str) -> ReviewTemplate | None:
        return judge_template if name == JUDGE_TEMPLATE_NAME else get_template(name)

    earlier = _earlier_review(repo, [earlier_finding("F001", "src/app.py:2")])
    with patch(f"{_P}.get_template", side_effect=lookup):
        result, reviewer, judge = await _run(repo, _context(repo, earlier, model="opus"), [])

    assert not result.success
    assert JUDGE_TEMPLATE_NAME in (result.error or "")
    assert reviewer.call_count == 0 and judge.call_count == 0


@pytest.mark.asyncio
async def test_the_later_round_file_has_the_earlier_findings_table_and_range_end(repo: Path) -> None:
    earlier = _earlier_review(repo, [earlier_finding("F001", "src/app.py:2")])
    result, _, _ = await _run(repo, _context(repo, earlier), [_new_finding()])

    text = _saved(result)
    assert "revision_number: 1" in text
    assert "## Earlier findings" in text
    assert "**Earlier findings:** carried 1, new 1, closed 0" in text
    # The next round starts where the whole range ends, not where this round's range does.
    assert result.metadata[RANGE_END_KEY] == git(repo, "rev-parse", "HEAD")


@pytest.mark.asyncio
async def test_a_round_range_git_cannot_list_fails_the_step_with_no_reviewer_call(
    repo: Path, caplog: pytest.LogCaptureFixture
) -> None:
    earlier = _earlier_review(repo, [earlier_finding("F001", "src/app.py:2")])
    with caplog.at_level(logging.WARNING), patch(f"{_ROUNDS}.changed_paths", return_value=None):
        result, reviewer, judge = await _run(repo, _context(repo, earlier), [])

    assert not result.success
    assert reviewer.call_count == 0 and judge.call_count == 0
    assert "could not list" in caplog.text or "could not compute" in (result.error or "")


@pytest.mark.asyncio
async def test_a_first_review_of_an_empty_range_is_refused_as_before(repo: Path) -> None:
    result, reviewer, _ = await _run(repo, _context(repo, None, iteration=0, diff="HEAD..HEAD"), [])

    assert not result.success
    assert reviewer.call_count == 0


# --- a round with no reviewable file (954 D5 step 6) ---------------------------------


def _commit(repo: Path, name: str, text: str = "changed\n") -> None:
    path = repo / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    git(repo, "add", name)
    git(repo, "commit", "-qm", f"change {name}")


def _earlier_open(repo: Path) -> ActionResult:
    """An earlier review that ended at HEAD, with one finding in ``src/app.py``."""
    return _earlier_review(repo, [earlier_finding("F001", "src/app.py:2")], end="HEAD")


@pytest.mark.asyncio
async def test_no_changed_file_calls_neither_reviewer_nor_judge_and_carries_every_finding(
    repo: Path,
) -> None:
    result, reviewer, judge = await _run(repo, _context(repo, _earlier_open(repo)), [])

    assert result.success, result.error
    assert reviewer.call_count == 0 and judge.call_count == 0
    assert [f["summary"] for f in result.findings] == ["summary of F001"]  # type: ignore[index]
    assert result.verdict == Verdict.CONCERNS.value
    assert USAGE_KEY not in result.metadata
    text = _saved(result)
    assert NO_REVIEWER_CALLED_LINE in text
    assert "**Earlier findings:** carried 1, new 0, closed 0" in text
    assert result.metadata[RANGE_END_KEY] == git(repo, "rev-parse", "HEAD")


@pytest.mark.asyncio
async def test_only_excluded_files_changed_asks_the_judge_but_not_the_reviewer(repo: Path) -> None:
    earlier = _earlier_open(repo)
    _commit(repo, "README.md")
    result, reviewer, judge = await _run(repo, _context(repo, earlier), [])

    assert result.success, result.error
    assert reviewer.call_count == 0
    assert judge.call_count == 1
    # Only the judge spent anything: its record is the step's.
    record = UsageRecord.from_dict(result.metadata[USAGE_KEY])  # type: ignore[arg-type]
    assert record.cost_usd == pytest.approx(_JUDGE_COST)
    assert result.metadata[RANGE_END_KEY] == git(repo, "rev-parse", "HEAD")


@pytest.mark.asyncio
async def test_only_the_earlier_reviews_file_changed_makes_no_calls_and_the_next_round_is_later(
    repo: Path,
) -> None:
    earlier = _earlier_open(repo)
    _commit(repo, f"{REVIEWS_DIR}/earlier-review.md")
    result, reviewer, judge = await _run(repo, _context(repo, earlier), [])

    assert result.success, result.error
    assert reviewer.call_count == 0 and judge.call_count == 0
    assert NO_REVIEWER_CALLED_LINE in _saved(result)
    assert result.metadata[RANGE_END_KEY] == git(repo, "rev-parse", "HEAD")

    load_all_templates()
    template = get_template("code")
    assert template is not None
    following = resolve_round(_context(repo, result, iteration=2), template, {"diff": WHOLE_RANGE})
    assert following.is_later
    assert following.earlier_end == git(repo, "rev-parse", "HEAD")
