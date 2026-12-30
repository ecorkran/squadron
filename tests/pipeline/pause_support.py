"""Small pipelines with fake actions, and a run paused in each way (slice 481).

``paused_run`` gives a real saved run for every ``CheckpointKind``. Its pipeline is also
written as a file into the run's recorded directory, so code that reloads it by name
finds it there.
"""

from __future__ import annotations

import asyncio
import os
from dataclasses import replace
from pathlib import Path
from unittest.mock import AsyncMock, MagicMock, patch

import yaml

import squadron.pipeline.steps.loop  # noqa: F401 — trigger LoopStepType registration
from squadron.pipeline.convergence import ComparedReview, NotConvergingPause
from squadron.pipeline.executor import ExecutionStatus, StepResult, execute_pipeline
from squadron.pipeline.failure_kind import (
    AGENT_QUESTION_KEY,
    AGENT_REPLY_KEY,
    FAILURE_KIND_KEY,
    USAGE_LIMIT_RESETS_AT_KEY,
    FailureKind,
)
from squadron.pipeline.models import ActionResult, PipelineDefinition, StepConfig
from squadron.pipeline.parent_conflict import ParentConflictPause
from squadron.pipeline.pause_kind import CheckpointKind
from squadron.pipeline.state import StateManager
from squadron.pipeline.steps import register_step_type

PIPELINE = "outcome"
LOOP_STEP = "revise-code"
WORK_STEP = "implement"
#: What the paused runs hold from outside; no resume command may repeat any of it.
QUESTION = "Which option do you want?"
REPLY = f"Option A or option B.\n{QUESTION}"
CONFLICT_QUESTION = "Which wins?"
BLOCKED = "BLOCKED: needs a key"


def register(name: str, action_type: str) -> None:
    step_type = MagicMock()
    step_type.expand.return_value = [(action_type, {})]
    register_step_type(name, step_type)


def review(verdict: str) -> ActionResult:
    return ActionResult(
        success=True,
        action_type="review",
        outputs={"review_file": "project-documents/user/reviews/105-review.code.stub.md"},
        verdict=verdict,
        metadata={"template": "code"},
    )


def action(results: list[ActionResult]) -> MagicMock:
    fake = MagicMock()
    fake.execute = AsyncMock(side_effect=results)
    return fake


def loop_definition() -> PipelineDefinition:
    register("_ro_review", "review")
    loop = StepConfig(
        step_type="loop",
        name=LOOP_STEP,
        config={
            "max": "{max-revisions}",
            "until": "review.pass",
            "on_exhaust": "checkpoint",
            "steps": [{"_ro_review": {}}],
        },
    )
    return PipelineDefinition(
        name=PIPELINE, description="t", params={"max-revisions": "2"}, steps=[loop]
    )


def single(name: str, action_type: str) -> PipelineDefinition:
    register(f"_ro_{name}", action_type)
    step = StepConfig(step_type=f"_ro_{name}", name=name, config={})
    return PipelineDefinition(name=PIPELINE, description="t", params={}, steps=[step])


def project_directory(sm: StateManager) -> Path:
    """The directory the runs of these helpers record; beside the runs directory."""
    directory = sm.runs_dir.parent / "project"
    directory.mkdir(exist_ok=True)
    return directory


def write_definition(directory: Path, definition: PipelineDefinition) -> Path:
    """Save *definition* where a run started in *directory* finds it by name."""
    pipelines = directory / "project-documents" / "user" / "pipelines"
    pipelines.mkdir(parents=True, exist_ok=True)
    document = {
        "description": definition.description,
        "params": definition.params,
        "steps": [{s.step_type: {"name": s.name, **s.config}} for s in definition.steps],
    }
    path = pipelines / f"{definition.name}.yaml"
    path.write_text(yaml.safe_dump(document, sort_keys=False), encoding="utf-8")
    return path


def begin_run(sm: StateManager) -> str:
    return sm.init_run(PIPELINE, {}, working_directory=str(project_directory(sm)))


async def run_pipeline(
    tmp_path: Path, definition: PipelineDefinition, registry: dict[str, object]
) -> tuple[StateManager, str]:
    sm = StateManager(runs_dir=tmp_path / "runs")
    return sm, await execute_run(sm, definition, registry)


async def execute_run(
    sm: StateManager, definition: PipelineDefinition, registry: dict[str, object]
) -> str:
    run_id = begin_run(sm)
    result = await execute_pipeline(
        definition,
        {},
        resolver=MagicMock(),
        cf_client=MagicMock(),
        run_id=run_id,
        observer=sm.observer(run_id),
        _action_registry=registry,
    )
    sm.finalize(run_id, result)
    return run_id


def stalled_step(*, exhausted: bool, max_lines: int | None = 300) -> StepResult:
    """A not-converging pause on a document of 450 lines, over the default limit here."""
    counts = {"fail": 2, "concern": 8, "note": 15, "pass": 2}
    later = {"fail": 2, "concern": 10, "note": 11, "pass": 1}
    return StepResult(
        step_name=LOOP_STEP,
        step_type="loop",
        status=ExecutionStatus.PAUSED,
        action_results=[review("CONCERNS")] if exhausted else [],
        iteration=2,
        exhausted=exhausted,
        not_converging=NotConvergingPause(
            review_file="paused.md",
            resume_round=2,
            verdict="FAIL",
            compared_reviews=(ComparedReview("FAIL", counts), ComparedReview("FAIL", later)),
            document_path="docs/design.md",
            document_lines=450,
            max_lines=max_lines,
        ),
    )


def conflict_step(*, exhausted: bool = False) -> StepResult:
    return StepResult(
        step_name=LOOP_STEP,
        step_type="loop",
        status=ExecutionStatus.PAUSED,
        action_results=[review("FAIL")] if exhausted else [],
        iteration=2,
        exhausted=exhausted,
        parent_conflict=ParentConflictPause(
            question=CONFLICT_QUESTION, review_file="paused.md", resume_round=2, verdict="FAIL"
        ),
    )


def asked_result(kind: FailureKind = FailureKind.AGENT_QUESTION) -> ActionResult:
    return ActionResult(
        success=False,
        action_type="work",
        outputs={},
        error="agent wrote no design artifact",
        metadata={
            FAILURE_KIND_KEY: kind.value,
            AGENT_QUESTION_KEY: QUESTION,
            AGENT_REPLY_KEY: REPLY,
        },
    )


def limited_result() -> ActionResult:
    return ActionResult(
        success=False,
        action_type="work",
        outputs={},
        error="usage limit reached (five_hour); resets at 2026-10-21T01:50+00:00",
        metadata={
            FAILURE_KIND_KEY: FailureKind.USAGE_LIMIT.value,
            USAGE_LIMIT_RESETS_AT_KEY: 1792547400,
        },
    )


def blocked_result() -> ActionResult:
    return ActionResult(success=False, action_type="work", outputs={}, error=BLOCKED, awaits_human=True)


def capped_result() -> ActionResult:
    return ActionResult(
        success=False,
        action_type="work",
        outputs={},
        error="cost cap crossed",
        metadata={FAILURE_KIND_KEY: FailureKind.COST_CAP.value},
    )


def held_checkpoint_result() -> ActionResult:
    return ActionResult(
        success=True, action_type="checkpoint", outputs={"checkpoint": "paused"}, verdict="CONCERNS"
    )


def record_pause(
    sm: StateManager, definition: PipelineDefinition, step: StepResult
) -> tuple[str, PipelineDefinition]:
    """A run paused by saving *step*, without running its pipeline."""
    write_definition(project_directory(sm), definition)
    run_id = begin_run(sm)
    sm.record_step_completed(run_id, step)
    return run_id, definition


def executed_run(
    sm: StateManager, definition: PipelineDefinition, registry: dict[str, object]
) -> tuple[str, PipelineDefinition]:
    """A run of *definition* against fake actions, at no prompt. Not for use in a coroutine."""
    write_definition(project_directory(sm), definition)
    with patch.dict(os.environ, {"SQUADRON_NO_INTERACTIVE": "1"}):
        return asyncio.run(execute_run(sm, definition, registry)), definition


def paused_run(sm: StateManager, kind: CheckpointKind) -> tuple[str, PipelineDefinition]:
    """A run paused as *kind*, and its pipeline."""
    work = {
        CheckpointKind.USAGE_LIMIT: limited_result,
        CheckpointKind.AGENT_QUESTION: asked_result,
        CheckpointKind.AWAITS_HUMAN: blocked_result,
    }
    if kind in work:
        return executed_run(sm, single(WORK_STEP, "work"), {"work": action([work[kind]()])})
    match kind:
        case CheckpointKind.LOOP_EXHAUSTED:
            return executed_run(sm, loop_definition(), {"review": action([review("FAIL")] * 2)})
        case CheckpointKind.INTERACTIVE_CHECKPOINT:
            registry: dict[str, object] = {"checkpoint": action([held_checkpoint_result()])}
            return executed_run(sm, single("design", "checkpoint"), registry)
        case CheckpointKind.PARENT_CONFLICT:
            return record_pause(sm, loop_definition(), conflict_step())
        case CheckpointKind.NOT_CONVERGING:
            step = stalled_step(exhausted=False, max_lines=None)
            return record_pause(sm, loop_definition(), step)
        case CheckpointKind.OTHER:
            return record_pause(sm, single(WORK_STEP, "work"), plain_pause(WORK_STEP))
        case _:
            raise AssertionError(f"no paused run for {kind}")


def plain_pause(step: str) -> StepResult:
    """A pause with none of the markers of a known kind."""
    return StepResult(
        step_name=step, step_type="phase", status=ExecutionStatus.PAUSED, action_results=[]
    )


def over_limit_run(sm: StateManager) -> tuple[str, PipelineDefinition]:
    """A not-converging pause whose document is over the size limit: a split is advised."""
    return record_pause(sm, loop_definition(), stalled_step(exhausted=False))


def with_later_step(definition: PipelineDefinition, name: str) -> PipelineDefinition:
    """*definition* followed by one more work step."""
    register(f"_ro_{name}", "work")
    later = StepConfig(step_type=f"_ro_{name}", name=name, config={})
    return replace(definition, steps=[*definition.steps, later])
