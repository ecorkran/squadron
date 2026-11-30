"""A project with a parent file, and fake reviews that do or do not contradict it."""

from __future__ import annotations

from pathlib import Path
from unittest.mock import AsyncMock, MagicMock

import squadron.pipeline.steps.loop  # noqa: F401 — trigger LoopStepType registration
from squadron.cli.commands.run import _resume_params  # pyright: ignore[reportPrivateUsage]
from squadron.pipeline.actions import ActionType
from squadron.pipeline.batch_report import ItemDecision
from squadron.pipeline.executor import PipelineResult, execute_pipeline
from squadron.pipeline.models import ActionContext, ActionResult, PipelineDefinition, StepConfig
from squadron.pipeline.state import StateManager
from squadron.pipeline.steps import register_step_type
from squadron.review.models import ReviewFinding, ReviewResult, Severity, Verdict

PARENT = "docs/arch.md"
DESIGN = "docs/design.md"
REVIEW_FILE = "reviews/1-review.md"
PRE_STEP = "pre-review"
LOOP_STEP = "revise-design"


def make_project(tmp_path: Path) -> Path:
    """A project root holding the parent file, with one file beside it outside the root."""
    project = tmp_path / "project"
    (project / "docs").mkdir(parents=True)
    (project / PARENT).write_text("# Arch\n", encoding="utf-8")
    (tmp_path / "x.md").write_text("outside\n", encoding="utf-8")
    return project


def conflict_finding(
    title: str = "Cost cap checked between steps",
    severity: Severity = Severity.FAIL,
    conflicts_with: str | None = PARENT,
) -> ReviewFinding:
    return ReviewFinding(
        severity=severity,
        title=title,
        description="d",
        location=f"{DESIGN}:212",
        conflicts_with=conflicts_with,
    )


def review_result(
    *findings: ReviewFinding,
    verdict: Verdict = Verdict.FAIL,
    review_file: str = REVIEW_FILE,
    input_file: str = DESIGN,
) -> ActionResult:
    """A review action result carrying the finding dicts the review action writes."""
    result = ReviewResult(
        verdict=verdict,
        findings=list(findings),
        raw_output="",
        template_name="slice",
        input_files={},
    )
    return ActionResult(
        success=True,
        action_type=ActionType.REVIEW,
        outputs={"input_file": input_file, "review_file": review_file},
        verdict=result.verdict.value,
        findings=[sf.__dict__ for sf in result.structured_findings],
    )


def _register(name: str, action_type: str) -> None:
    step_type = MagicMock()
    step_type.expand.return_value = [(action_type, {})]
    register_step_type(name, step_type)


def conflict_pipeline(max_rounds: int = 3, **loop_keys: object) -> PipelineDefinition:
    """A review, then a revise-and-review loop that asks about parent conflicts.

    *loop_keys* are added to the loop's config; ``on_parent_conflict=None`` removes
    the key.
    """
    _register("_pc_review", ActionType.REVIEW)
    _register("_pc_revise", ActionType.DISPATCH)
    config: dict[str, object] = {
        "max": max_rounds,
        "until": "review.pass",
        "on_exhaust": "checkpoint",
        "on_parent_conflict": "checkpoint",
        "steps": [{"_pc_revise": {}}, {"_pc_review": {}}],
        **loop_keys,
    }
    if config["on_parent_conflict"] is None:
        del config["on_parent_conflict"]
    return PipelineDefinition(
        name="parent-conflict",
        description="t",
        params={},
        steps=[
            StepConfig(step_type="_pc_review", name=PRE_STEP, config={}),
            StepConfig(step_type="loop", name=LOOP_STEP, config=config),
        ],
    )


def dispatched() -> ActionResult:
    return ActionResult(success=True, action_type=ActionType.DISPATCH, outputs={})


def fake_action(results: list[ActionResult]) -> MagicMock:
    action = MagicMock()
    action.execute = AsyncMock(side_effect=results)
    return action


def fake_registry(
    reviews: list[ActionResult], dispatches: list[ActionResult] | None = None
) -> dict[str, object]:
    """Fake review and dispatch actions; one dispatch result per review after the first."""
    if dispatches is None:
        dispatches = [dispatched() for _ in reviews[1:]]
    return {
        ActionType.REVIEW: fake_action(reviews),
        ActionType.DISPATCH: fake_action(dispatches),
    }


def contexts(registry: dict[str, object], action_type: ActionType) -> list[ActionContext]:
    """The context each call of a fake action received, in order."""
    action = registry[action_type]
    assert isinstance(action, MagicMock)
    return [call.args[0] for call in action.execute.await_args_list]


async def run_recorded(
    sm: StateManager,
    definition: PipelineDefinition,
    registry: dict[str, object],
    root: Path,
    *,
    params: dict[str, object] | None = None,
    cf_client: MagicMock | None = None,
) -> tuple[str, PipelineResult]:
    """Run *definition* in *root*, recording it as ``sq run`` does."""
    run_params = dict(params or {})
    run_id = sm.init_run(definition.name, run_params)
    result = await execute_pipeline(
        definition,
        run_params,
        resolver=MagicMock(),
        cf_client=cf_client or MagicMock(),
        cwd=str(root),
        run_id=run_id,
        runs_dir=sm.runs_dir,
        observer=sm.observer(run_id),
        _action_registry=registry,
    )
    sm.finalize(run_id, result)
    return run_id, result


async def resume_recorded(
    runs_dir: Path,
    run_id: str,
    definition: PipelineDefinition,
    registry: dict[str, object],
    root: Path,
    *,
    instructions: str | None = None,
    decision: ItemDecision | None = None,
    implicit: bool = False,
    cf_client: MagicMock | None = None,
) -> PipelineResult:
    """Resume *run_id* as ``sq run --resume`` does, or as the implicit paused-run resume.

    The implicit resume reuses the run's params and never calls ``_resume_params``.
    """
    sm = StateManager(runs_dir=runs_dir)
    state = sm.load(run_id)
    start_from = sm.first_unfinished_step(run_id, definition)
    assert start_from is not None
    if implicit:
        params = dict(state.params)
    else:
        params = _resume_params(state, definition, start_from, decision, instructions)
    result = await execute_pipeline(
        definition,
        params,
        resolver=MagicMock(),
        cf_client=cf_client or MagicMock(),
        cwd=str(root),
        run_id=run_id,
        runs_dir=runs_dir,
        start_from=start_from,
        start_from_iteration=sm.resume_iteration_for(run_id, start_from),
        observer=sm.observer(run_id),
        _action_registry=registry,
    )
    sm.finalize(run_id, result)
    return result
