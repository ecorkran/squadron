"""Fake reviews with chosen finding counts, and a loop that checks their convergence."""

from __future__ import annotations

from pathlib import Path
from unittest.mock import AsyncMock, MagicMock

from squadron.pipeline.actions import ActionType
from squadron.pipeline.models import ActionResult, PipelineDefinition, StepConfig
from squadron.pipeline.steps import register_step_type
from squadron.review.models import Severity, Verdict
from tests.conftest import run_test_git
from tests.pipeline.parent_conflict_support import (
    DESIGN,
    LOOP_STEP,
    PARENT,
    PRE_STEP,
    REVIEW_FILE,
    conflict_finding,
    fake_registry,
    review_result,
)


def counted_review(
    fail: int = 0,
    concern: int = 0,
    note: int = 0,
    passed: int = 0,
    *,
    verdict: Verdict = Verdict.FAIL,
    review_file: str = REVIEW_FILE,
    input_file: str = DESIGN,
) -> ActionResult:
    """A review action result with the given number of findings per severity."""
    wanted = (
        (Severity.FAIL, fail),
        (Severity.CONCERN, concern),
        (Severity.NOTE, note),
        (Severity.PASS, passed),
    )
    findings = [
        conflict_finding(title=f"{severity.value} {index}", severity=severity, conflicts_with=None)
        for severity, count in wanted
        for index in range(count)
    ]
    return review_result(*findings, verdict=verdict, review_file=review_file, input_file=input_file)


#: Body lines of the design document ``make_repo`` writes.
DESIGN_LINES = 5


def make_repo(repo: Path) -> Path:
    """Put the reviewed design and its parent file, committed, into *repo*."""
    (repo / "docs").mkdir()
    (repo / PARENT).write_text("# Arch\n", encoding="utf-8")
    body = "line\n" * DESIGN_LINES
    (repo / DESIGN).write_text(f"---\nstatus: draft\n---\n{body}", encoding="utf-8")
    run_test_git(repo, "add", "docs")
    run_test_git(repo, "commit", "-q", "-m", "docs")
    return repo


def _register(name: str, action_type: str, config: dict[str, object]) -> None:
    step_type = MagicMock()
    step_type.expand.return_value = [(action_type, config)]
    register_step_type(name, step_type)


def convergence_pipeline(max_rounds: int = 3, **loop_keys: object) -> PipelineDefinition:
    """A review, then a revise-and-review loop that checks convergence.

    *loop_keys* are added to the loop's config; a ``None`` value removes the key.
    """
    # The round commit reads its scope from the review's config.
    _register("_nc_review", ActionType.REVIEW, {"template": "slice", "slice": "191"})
    _register("_nc_revise", ActionType.DISPATCH, {})
    config: dict[str, object] = {
        "max": max_rounds,
        "until": "review.pass",
        "on_exhaust": "checkpoint",
        "on_parent_conflict": "checkpoint",
        "on_not_converging": "checkpoint",
        "commit_each_iteration": True,
        "steps": [{"_nc_revise": {}}, {"_nc_review": {}}],
        **loop_keys,
    }
    return PipelineDefinition(
        name="convergence",
        description="t",
        params={},
        steps=[
            StepConfig(step_type="_nc_review", name=PRE_STEP, config={}),
            StepConfig(
                step_type="loop",
                name=LOOP_STEP,
                config={key: value for key, value in config.items() if value is not None},
            ),
        ],
    )


def _committed(*_args: object) -> ActionResult:
    return ActionResult(success=True, action_type=ActionType.COMMIT, outputs={})


def convergence_registry(
    reviews: list[ActionResult], dispatches: list[ActionResult] | None = None
) -> dict[str, object]:
    """``fake_registry`` plus a commit action that always succeeds."""
    commit = MagicMock()
    commit.execute = AsyncMock(side_effect=_committed)
    return {**fake_registry(reviews, dispatches), ActionType.COMMIT: commit}
