"""`--decision accept` records the PM's acceptance on the review file (issue #404)."""

from __future__ import annotations

import logging
import shutil
from datetime import date
from pathlib import Path
from unittest.mock import AsyncMock, MagicMock

import pytest

import squadron.pipeline.steps.loop  # noqa: F401 — trigger LoopStepType registration
from squadron.documents.frontmatter import read_frontmatter
from squadron.pipeline.actions.review_outputs import ReviewOutputKey
from squadron.pipeline.control_params import ACCEPT_DECISION
from squadron.pipeline.executor import ExecutionStatus, PipelineResult, execute_pipeline
from squadron.pipeline.loop_accept import PM_ACCEPTED_KEY, stamp_pm_acceptance
from squadron.pipeline.models import ActionResult, PipelineDefinition, StepConfig
from squadron.pipeline.state import StateManager
from squadron.pipeline.steps import register_step_type

_REPO_ROOT = Path(__file__).resolve().parents[2]
# A review file as squadron writes it (verdict CONCERNS), copied so the test stamps
# the format production produces.
_REAL_REVIEW = next((_REPO_ROOT / "project-documents/user/reviews").glob("952-review.slice.*.md"))
_TODAY = date(2026, 12, 1)
_MAX_ROUNDS = 2


def _review_file(tmp_path: Path, name: str, verdict: str) -> Path:
    path = tmp_path / name
    shutil.copyfile(_REAL_REVIEW, path)
    text = path.read_text(encoding="utf-8")
    assert text.count("\nverdict: CONCERNS\n") == 1
    path.write_text(text.replace("\nverdict: CONCERNS\n", f"\nverdict: {verdict}\n"), "utf-8")
    return path


def _review(verdict: str, outputs: dict[str, object]) -> ActionResult:
    return ActionResult(success=True, action_type="review", outputs=outputs, verdict=verdict)


def test_stamps_a_short_review_and_keeps_its_verdict(tmp_path: Path) -> None:
    path = _review_file(tmp_path, "r.md", "FAIL")
    body_before = path.read_text(encoding="utf-8").split("\n---\n", 1)[1]
    review = _review("FAIL", {ReviewOutputKey.REVIEW_FILE: "r.md"})

    stamped = stamp_pm_acceptance(review, str(tmp_path), today=_TODAY)

    frontmatter = read_frontmatter(path)
    assert frontmatter is not None
    assert stamped == ["r.md"]
    assert frontmatter[PM_ACCEPTED_KEY] == 20261201
    assert frontmatter["verdict"] == "FAIL"
    assert path.read_text(encoding="utf-8").split("\n---\n", 1)[1] == body_before


def test_stamps_only_the_parts_that_fell_short(tmp_path: Path) -> None:
    passed = _review_file(tmp_path, "part-1.md", "PASS")
    short = _review_file(tmp_path, "part-2.md", "CONCERNS")
    review = _review("CONCERNS", {ReviewOutputKey.REVIEW_FILES: ["part-1.md", "part-2.md"]})

    assert stamp_pm_acceptance(review, str(tmp_path), today=_TODAY) == ["part-2.md"]
    assert PM_ACCEPTED_KEY not in (read_frontmatter(passed) or {})
    assert PM_ACCEPTED_KEY in (read_frontmatter(short) or {})


def test_a_missing_review_file_is_logged_not_raised(
    tmp_path: Path, caplog: pytest.LogCaptureFixture
) -> None:
    review = _review("FAIL", {ReviewOutputKey.REVIEW_FILE: "gone.md"})

    with caplog.at_level(logging.WARNING):
        assert stamp_pm_acceptance(review, str(tmp_path), today=_TODAY) == []

    assert any("gone.md" in record.getMessage() for record in caplog.records)


def _mock_action(results: list[ActionResult]) -> MagicMock:
    action = MagicMock()
    action.execute = AsyncMock(side_effect=results)
    return action


def _pipeline() -> PipelineDefinition:
    step_type = MagicMock()
    step_type.expand.return_value = [("review", {})]
    register_step_type("_la_review", step_type)
    loop = StepConfig(
        step_type="loop",
        name="revise",
        config={
            "max": _MAX_ROUNDS,
            "until": "review.pass",
            "on_exhaust": "checkpoint",
            "steps": [{"_la_review": {}}],
        },
    )
    return PipelineDefinition(name="accept", description="t", params={}, steps=[loop])


async def _execute(
    sm: StateManager, run_id: str, registry: dict[str, object], *, params: dict[str, object] | None
) -> PipelineResult:
    definition = _pipeline()
    resume = params is not None
    start_from = sm.first_unfinished_step(run_id, definition) if resume else None
    result = await execute_pipeline(
        definition,
        params or {},
        resolver=MagicMock(),
        cf_client=MagicMock(),
        run_id=run_id,
        start_from=start_from,
        start_from_iteration=sm.resume_iteration_for(run_id, start_from) if start_from else 0,
        observer=sm.observer(run_id),
        runs_dir=sm.runs_dir,
        _action_registry=registry,
    )
    sm.finalize(run_id, result)
    return result


@pytest.mark.asyncio
async def test_resume_with_accept_stamps_the_paused_loops_review(tmp_path: Path) -> None:
    """The reported case: the loop ends at FAIL, the PM accepts, the file says so."""
    path = _review_file(tmp_path, "review.md", "FAIL")
    failed = _review("FAIL", {ReviewOutputKey.REVIEW_FILE: str(path)})
    sm = StateManager(runs_dir=tmp_path / "runs")
    run_id = sm.init_run("accept", {})
    first = await _execute(sm, run_id, {"review": _mock_action([failed] * _MAX_ROUNDS)}, params=None)
    assert first.status == ExecutionStatus.PAUSED

    result = await _execute(sm, run_id, {"review": _mock_action([])}, params={ACCEPT_DECISION: True})

    frontmatter = read_frontmatter(path)
    assert result.status == ExecutionStatus.COMPLETED
    assert frontmatter is not None
    assert frontmatter["verdict"] == "FAIL"
    assert PM_ACCEPTED_KEY in frontmatter
