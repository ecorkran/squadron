"""``effort:`` from the step in a pipeline file to the call that is made (slice 958 D2, D6)."""

from __future__ import annotations

from collections.abc import Iterator
from pathlib import Path
from unittest.mock import AsyncMock, patch

import pytest

from squadron.core.models import AgentConfig, Effort
from squadron.pipeline.actions.dispatch import DispatchAction
from squadron.pipeline.actions.review import ReviewAction
from squadron.pipeline.actions.summary import SummaryAction
from squadron.pipeline.classification import ClassificationError
from squadron.pipeline.executor import ExecutionStatus, PipelineResult, execute_pipeline
from squadron.pipeline.models import ActionContext, ActionResult, PipelineDefinition, StepConfig
from squadron.pipeline.resolver import ModelResolver
from squadron.pipeline.run_session import classify_for_run, pipeline_session
from squadron.review.models import ReviewResult, Verdict
from tests.conftest import run_test_git
from tests.pipeline.actions.dispatch_helpers import (
    DISPATCH_MODULE,
    make_agent_mock,
    make_registry,
)
from tests.pipeline.conftest import phase_artifact_cf_client, write_checked_task_file

REVIEW_MODULE = "squadron.pipeline.actions.review"
# Both set a level of their own and need no Claude session: medium and xhigh.
WORKER, REVIEWER = "neon-medium", "haiku-xhigh"
REVIEW_BLOCK = {"template": "arch", "model": REVIEWER, "effort": "high"}
# Each step type of D2's table, with the keys it needs.
PHASES: dict[str, dict[str, object]] = {
    "design": {"phase": 4},
    "tasks": {"phase": 5},
    "implement": {"phase": 6},
    "fix": {"issue": "3", "commit-to": "current"},
}


class _Done:
    """An action that calls no model and succeeds."""

    def __init__(self, name: str) -> None:
        self.action_type = name

    def validate(self, config: dict[str, object]) -> list[object]:
        return []

    async def execute(self, context: ActionContext) -> ActionResult:
        return ActionResult(success=True, action_type=self.action_type, outputs={})


class _Calls:
    """The levels each kind of model call was made with."""

    def __init__(self) -> None:
        self.registry = make_registry(make_agent_mock("done"))
        reply = ReviewResult(Verdict.PASS, [], "PASS", "arch", {})
        self.review = AsyncMock(return_value=reply)
        self.summary = AsyncMock(return_value=("text", {}))

    @property
    def dispatched(self) -> list[Effort | None]:
        configs: list[AgentConfig] = [call.args[0] for call in self.registry.spawn.call_args_list]
        return [config.effort for config in configs]

    @property
    def reviewed(self) -> list[Effort | None]:
        return [call.kwargs["effort"] for call in self.review.await_args_list]

    @property
    def summarized(self) -> list[Effort | None]:
        return [call.kwargs["effort"] for call in self.summary.await_args_list]


@pytest.fixture
def calls() -> Iterator[_Calls]:
    made = _Calls()
    with (
        patch(f"{DISPATCH_MODULE}.get_registry", return_value=made.registry),
        patch(f"{REVIEW_MODULE}.run_review_with_profile", made.review),
        patch(f"{REVIEW_MODULE}.save_review_result", return_value=Path("/tmp/review.md")),
        patch(
            "squadron.pipeline.actions.summary.capture_summary_via_profile_with_telemetry",
            made.summary,
        ),
        # What a phase leaves on disk is not the subject here.
        patch("squadron.pipeline.executor.step_artifact_kind", return_value=None),
    ):
        yield made


def _errors(result: PipelineResult) -> list[str | None]:
    return [action.error for step in result.step_results for action in step.action_results]


def _definition(*steps: StepConfig, params: dict[str, object] | None = None) -> PipelineDefinition:
    return PipelineDefinition(name="p", description="", params=params or {}, steps=list(steps))


async def _run(
    cwd: Path, *steps: StepConfig, params: dict[str, object] | None = None
) -> PipelineResult:
    done = ["cf-op", "commit", "checkpoint", "branch", "checks", "devlog", "fix-context"]
    actions = {name: _Done(name) for name in done}
    model_calls = {"dispatch": DispatchAction(), "review": ReviewAction(), "summary": SummaryAction()}
    return await execute_pipeline(
        _definition(*steps, params=params),
        params or {},
        resolver=ModelResolver(),
        cf_client=phase_artifact_cf_client(1, "1-slice.stub.md", "1-tasks.stub.md"),
        cwd=str(cwd),
        runs_dir=cwd / "runs",
        _action_registry={**actions, **model_calls},
    )


@pytest.mark.asyncio
@pytest.mark.parametrize(("effort", "sent"), [("low", Effort.low), ("", Effort.medium)])
async def test_a_dispatch_and_a_summary_send_the_steps_level(
    tmp_path: Path, calls: _Calls, effort: str, sent: Effort
) -> None:
    dispatch = StepConfig("dispatch", "d", {"prompt": "p", "model": WORKER, "effort": "{effort}"})
    summary = StepConfig(
        "summary", "s", {"template": "minimal-sdk", "model": WORKER, "effort": "{effort}"}
    )
    result = await _run(tmp_path, dispatch, summary, params={"effort": effort})

    assert result.status is ExecutionStatus.COMPLETED, _errors(result)
    assert (calls.dispatched, calls.summarized) == ([sent], [sent])


@pytest.mark.asyncio
async def test_a_param_named_effort_stays_with_the_step_that_uses_it(
    tmp_path: Path, calls: _Calls
) -> None:
    asks = StepConfig("dispatch", "asks", {"prompt": "p", "model": WORKER, "effort": "{effort}"})
    plain = StepConfig("dispatch", "plain", {"prompt": "p", "model": WORKER})
    await _run(tmp_path, asks, plain, params={"effort": "low"})

    assert calls.dispatched == [Effort.low, Effort.medium]


@pytest.mark.asyncio
@pytest.mark.parametrize("kind", PHASES)
async def test_a_phase_and_its_review_each_send_their_own_level(
    tmp_path: Path, calls: _Calls, kind: str
) -> None:
    run_test_git(tmp_path, "init")
    write_checked_task_file(tmp_path, "1-tasks.stub.md")
    (tmp_path / "a.md").write_text("x")
    config = {**PHASES[kind], "model": WORKER, "effort": "low", "review": REVIEW_BLOCK}
    # The prompt stands in for the context the stubbed cf-op would have built.
    params: dict[str, object] = {"input": "a.md", "prompt": "p", "slice": "1"}
    result = await _run(tmp_path, StepConfig(kind, "s", config), params=params)

    assert calls.dispatched == [Effort.low], _errors(result)
    assert calls.reviewed == [Effort.high], _errors(result)


@pytest.mark.asyncio
async def test_a_review_step_sends_its_level(tmp_path: Path, calls: _Calls) -> None:
    (tmp_path / "a.md").write_text("x")
    config: dict[str, object] = {"template": "arch", "model": REVIEWER, "effort": "low"}
    result = await _run(tmp_path, StepConfig("review", "r", config), params={"input": "a.md"})

    assert calls.reviewed == [Effort.low], _errors(result)


@pytest.mark.asyncio
@pytest.mark.parametrize("kind", ["dispatch", "summary", *PHASES])
async def test_the_session_opens_at_the_level_of_its_first_step(kind: str) -> None:
    needs = {"dispatch": {"prompt": "p"}, "summary": {"template": "minimal-sdk"}, **PHASES}[kind]
    step = StepConfig(kind, "s", {**needs, "model": "opus-high", "effort": "low"})
    classification = classify_for_run(
        _definition(step), model_override=None, params={}, strict=False, cwd="."
    )
    session = AsyncMock()
    with patch("squadron.pipeline.run_session.open_pipeline_session", return_value=session) as opened:
        async with pipeline_session(classification):
            pass
    assert opened.call_args.kwargs["effort"] is Effort.low


def test_every_run_path_refuses_what_the_check_refuses() -> None:
    steps = [
        StepConfig("dispatch", f"s{level}", {"prompt": "p", "model": "sonnet", "effort": level})
        for level in ("low", "high", "none")
    ]
    with pytest.raises(ClassificationError) as refused:
        classify_for_run(_definition(*steps), model_override=None, params={}, strict=False, cwd=".")
    assert "step 'shigh' asks for effort high" in str(refused.value)
    assert "does not take effort 'none'" in str(refused.value)
