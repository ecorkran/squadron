"""The executor carries a post-action failure's kind onto the dispatch result (slice 177 D4)."""

from __future__ import annotations

from pathlib import Path
from unittest.mock import AsyncMock, MagicMock

import pytest

from squadron.pipeline.executor import ExecutionStatus, execute_pipeline
from squadron.pipeline.failure_kind import AGENT_REPLY_KEY, FAILURE_KIND_KEY, FailureKind
from squadron.pipeline.models import ActionResult, PipelineDefinition, StepConfig
from squadron.pipeline.state import StateManager
from tests.pipeline.conftest import phase_artifact_cf_client


def _action(action_type: str, **outputs: object) -> MagicMock:
    impl = MagicMock()
    impl.execute = AsyncMock(
        return_value=ActionResult(success=True, action_type=action_type, outputs=dict(outputs))
    )
    return impl


@pytest.mark.asyncio
@pytest.mark.parametrize(
    ("response", "status", "kind"),
    [
        # Said something, wrote nothing: it is waiting for an answer, question mark or not (#406).
        ("I did nothing.", ExecutionStatus.PAUSED, FailureKind.AGENT_QUESTION),
        ("", ExecutionStatus.FAILED, FailureKind.ARTIFACT_MISSING),
    ],
)
async def test_a_dispatch_that_wrote_no_artifact_pauses_on_agent_text_and_fails_without_it(
    tmp_path: Path, response: str, status: ExecutionStatus, kind: FailureKind
) -> None:
    definition = PipelineDefinition(
        name="design-only",
        description="test",
        params={},
        steps=[
            StepConfig(
                step_type="design",
                name="design-0",
                config={"phase": 4, "slice": "204", "model": "opus"},
            )
        ],
    )
    run_id = StateManager(runs_dir=tmp_path).init_run("design-only", {})

    result = await execute_pipeline(
        definition,
        {"_project": "test"},
        resolver=MagicMock(),
        cf_client=phase_artifact_cf_client(204, "204-slice.stub.md", "204-tasks.stub.md"),
        cwd=str(tmp_path),  # no artifact file exists here
        run_id=run_id,
        runs_dir=tmp_path,
        _action_registry={
            "cf-op": _action("cf-op"),
            "dispatch": _action("dispatch", response=response),
            "commit": _action("commit"),
        },
    )

    step = result.step_results[0]
    assert step.status is status
    failed = next(a for a in step.action_results if not a.success)
    assert failed.action_type == "dispatch"
    assert failed.metadata[FAILURE_KIND_KEY] == kind.value
    # The whole reply reaches the step result beside the tail (amoeba#49).
    assert failed.metadata.get(AGENT_REPLY_KEY) == (response or None)
