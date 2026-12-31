"""A step that names no model runs on the next model of the cascade (#473).

Run through ``execute_pipeline``: the step types write ``model: None`` for "names none", so a
test that calls an action directly does not see what the action gets.
"""

from __future__ import annotations

from pathlib import Path
from unittest.mock import AsyncMock, patch

import pytest

from squadron.pipeline.actions.dispatch import DispatchAction
from squadron.pipeline.actions.review import ReviewAction
from squadron.pipeline.classification import action_model_candidate, with_model_param
from squadron.pipeline.executor import ExecutionStatus, PipelineResult, execute_pipeline
from squadron.pipeline.models import ActionContext, ActionResult, PipelineDefinition, StepConfig
from squadron.pipeline.resolver import ModelResolver
from squadron.review.models import ReviewResult, Verdict
from squadron.review.templates import get_template, load_all_templates
from tests.pipeline.actions.dispatch_helpers import DISPATCH_MODULE, make_agent_mock, make_registry
from tests.pipeline.conftest import phase_artifact_cf_client

REVIEW_MODULE = "squadron.pipeline.actions.review"
# None of them needs a Claude session, which a dispatch would look for.
HEADER, FLAG, PARAM = "minimax4", "glm53", "neon-medium"
REVIEW_STEP = StepConfig("review", "r", {"template": "arch"})
#: Resolver arguments, the run's params and the alias that must be used.
CASCADE = [
    pytest.param({"pipeline_model": HEADER}, {}, HEADER, id="pipeline"),
    pytest.param({"cli_override": FLAG, "pipeline_model": HEADER}, {}, FLAG, id="-m"),
    pytest.param({"cli_override": FLAG}, {"model": PARAM}, PARAM, id="param"),
    pytest.param({"pipeline_model": HEADER}, {"model": None}, HEADER, id="empty-param"),
]


class _Done:
    def __init__(self, name: str) -> None:
        self.action_type = name

    def validate(self, config: dict[str, object]) -> list[object]:
        return []

    async def execute(self, context: ActionContext) -> ActionResult:
        return ActionResult(success=True, action_type=self.action_type, outputs={})


async def _run(
    cwd: Path, step: StepConfig, resolver: ModelResolver, params: dict[str, object]
) -> PipelineResult:
    (cwd / "a.md").write_text("x")
    actions = {name: _Done(name) for name in ("cf-op", "commit", "checkpoint")}
    with patch("squadron.pipeline.executor.step_artifact_kind", return_value=None):
        return await execute_pipeline(
            PipelineDefinition(name="p", description="", params={}, steps=[step]),
            {"input": "a.md", "prompt": "p", "slice": "1", **params},
            resolver=resolver,
            cf_client=phase_artifact_cf_client(1, "1-slice.stub.md", "1-tasks.stub.md"),
            cwd=str(cwd),
            runs_dir=cwd / "runs",
            _action_registry={**actions, "dispatch": DispatchAction(), "review": ReviewAction()},
        )


async def _reviewed(
    cwd: Path,
    resolver: ModelResolver,
    params: dict[str, object],
    step: StepConfig = REVIEW_STEP,
) -> object:
    """The model the review of *step* was sent to."""
    call = AsyncMock(return_value=ReviewResult(Verdict.PASS, [], "PASS", "arch", {}))
    with (
        patch(f"{REVIEW_MODULE}.run_review_with_profile", call),
        patch(f"{REVIEW_MODULE}.save_review_result", return_value=cwd / "review.md"),
    ):
        result = await _run(cwd, step, resolver, params)
    errors = [action.error for step in result.step_results for action in step.action_results]
    assert result.status is ExecutionStatus.COMPLETED, errors
    assert call.await_args is not None
    return call.await_args.kwargs["model"]


def _id_of(alias: str) -> str:
    return ModelResolver().resolve(alias, None)[0]


@pytest.mark.asyncio
@pytest.mark.parametrize(("resolver", "params", "alias"), CASCADE)
async def test_a_review_without_a_model(
    tmp_path: Path, resolver: dict[str, str], params: dict[str, object], alias: str
) -> None:
    assert await _reviewed(tmp_path, ModelResolver(**resolver), params) == _id_of(alias)


@pytest.mark.asyncio
async def test_a_review_with_no_model_anywhere_runs_on_the_default_reviewer(tmp_path: Path) -> None:
    load_all_templates()
    template = get_template("arch")
    assert template is not None and template.model is not None
    assert await _reviewed(tmp_path, ModelResolver(), {}) == _id_of(template.model)


@pytest.mark.asyncio
@pytest.mark.parametrize(("resolver", "params", "alias"), CASCADE)
async def test_a_phase_without_a_model(
    tmp_path: Path, resolver: dict[str, str], params: dict[str, object], alias: str
) -> None:
    registry = make_registry(make_agent_mock("done"))
    with patch(f"{DISPATCH_MODULE}.get_registry", return_value=registry):
        result = await _run(
            tmp_path, StepConfig("design", "d", {"phase": 4}), ModelResolver(**resolver), params
        )
    errors = [action.error for step in result.step_results for action in step.action_results]
    assert registry.spawn.call_args is not None, errors
    assert registry.spawn.call_args.args[0].model == _id_of(alias)


@pytest.mark.asyncio
async def test_a_phases_review_without_a_model(tmp_path: Path) -> None:
    step = StepConfig("design", "d", {"phase": 4, "model": FLAG, "review": "arch"})
    registry = make_registry(make_agent_mock("done"))
    with patch(f"{DISPATCH_MODULE}.get_registry", return_value=registry):
        model = await _reviewed(tmp_path, ModelResolver(pipeline_model=HEADER), {}, step)
    assert model == _id_of(HEADER)


@pytest.mark.parametrize(("resolver", "params", "alias"), CASCADE)
def test_the_check_before_the_run_finds_the_same_model(
    resolver: dict[str, str], params: dict[str, object], alias: str
) -> None:
    config = with_model_param("review", {"template": "arch", "model": None}, params)
    assert action_model_candidate(ModelResolver(**resolver), "review", config, None) == alias
