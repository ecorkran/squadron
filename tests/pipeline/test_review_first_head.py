"""A slice-less review: its own slice only, and the run's first head as its default diff base.

Slice 429 D4. The review step writes ``slice`` into its action config (``None`` when it has
none) so a pipeline ``slice`` param cannot reach it, and a review that names nothing to
review reads every commit since the run's first head.
"""

from __future__ import annotations

from datetime import datetime
from pathlib import Path
from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from squadron.cli.commands.run import _run_pipeline
from squadron.pipeline.actions.review import ReviewAction
from squadron.pipeline.control_params import RUN_FIRST_HEAD, RUN_START_HEAD
from squadron.pipeline.executor import ExecutionStatus, PipelineResult, execute_pipeline
from squadron.pipeline.head_stamp import record_first_head
from squadron.pipeline.models import ActionContext, ActionResult, PipelineDefinition, StepConfig
from squadron.pipeline.resolver import ResolvedModel
from squadron.pipeline.state import StateManager
from squadron.pipeline.steps import StepTypeName
from squadron.pipeline.usage_capture import UsageCapture
from squadron.review.models import ReviewResult, Verdict
from tests.conftest import run_test_git

# These tests mock the single-model review call.
pytestmark = pytest.mark.usefixtures("single_reviewer_code_default")

_P = "squadron.pipeline.actions.review"


def _commit(repo: Path, name: str) -> str:
    (repo / name).write_text(f"{name}\n")
    run_test_git(repo, "add", name)
    run_test_git(repo, "commit", "-q", "-m", f"add {name}")
    return run_test_git(repo, "rev-parse", "HEAD").strip()


def _context(repo: Path, **params: object) -> ActionContext:
    resolver = MagicMock()
    resolver.resolve_full.return_value = ResolvedModel("claude-sonnet-4-20250514", None)
    return ActionContext(
        pipeline_name="review-only",
        run_id="run-1",
        params={"template": "code", **params},
        step_name="review",
        step_index=0,
        prior_outputs={},
        resolver=resolver,
        cf_client=MagicMock(),
        cwd=str(repo),
        usage_capture=UsageCapture(set()),
    )


async def _review_inputs(repo: Path, **params: object) -> dict[str, str]:
    """The inputs the review action hands the model call for ``params``."""
    result = ReviewResult(
        verdict=Verdict.PASS,
        findings=[],
        raw_output="## Review\nPASS\n",
        template_name="code",
        input_files={},
        timestamp=datetime(2026, 1, 1),
        model="m",
    )
    with (
        patch(f"{_P}.run_review_with_profile", return_value=result) as run_review,
        patch(f"{_P}.save_review_result", return_value=repo / "review.md"),
    ):
        await ReviewAction().execute(_context(repo, **params))
    return run_review.call_args[0][1]


@pytest.mark.asyncio
async def test_a_slice_less_code_review_diffs_from_the_first_head(temp_git_repo: Path) -> None:
    first = run_test_git(temp_git_repo, "rev-parse", "HEAD").strip()
    _commit(temp_git_repo, "fix.py")
    _commit(temp_git_repo, "revision.py")

    inputs = await _review_inputs(temp_git_repo, **{RUN_FIRST_HEAD: first})

    assert inputs["diff"] == f"{first}...HEAD"


@pytest.mark.asyncio
async def test_files_given_leaves_the_inputs_unchanged(temp_git_repo: Path) -> None:
    first = run_test_git(temp_git_repo, "rev-parse", "HEAD").strip()
    _commit(temp_git_repo, "fix.py")

    inputs = await _review_inputs(temp_git_repo, files="*.py", **{RUN_FIRST_HEAD: first})

    assert "diff" not in inputs
    assert inputs["files"] == "*.py"


@pytest.mark.asyncio
async def test_a_diff_given_wins_over_the_first_head(temp_git_repo: Path) -> None:
    first = run_test_git(temp_git_repo, "rev-parse", "HEAD").strip()
    _commit(temp_git_repo, "fix.py")

    inputs = await _review_inputs(temp_git_repo, diff="HEAD~1...HEAD", **{RUN_FIRST_HEAD: first})

    assert inputs["diff"] == "HEAD~1...HEAD"


@pytest.mark.asyncio
async def test_no_first_head_leaves_the_review_as_it_is_today(temp_git_repo: Path) -> None:
    _commit(temp_git_repo, "fix.py")

    inputs = await _review_inputs(temp_git_repo)

    assert "diff" not in inputs


# --- through the executor ---


def _review_pipeline(*, slice_param: bool, step_slice: str | None = None) -> PipelineDefinition:
    config: dict[str, object] = {"template": "code"}
    if step_slice is not None:
        config["slice"] = step_slice
    return PipelineDefinition(
        name="review-only",
        description="test",
        params={"slice": "required"} if slice_param else {},
        steps=[StepConfig(step_type=StepTypeName.REVIEW, name="review", config=config)],
    )


def _recording_registry() -> tuple[dict[str, object], AsyncMock]:
    execute = AsyncMock(
        return_value=ActionResult(success=True, action_type="review", outputs={}, verdict="PASS")
    )
    action = MagicMock()
    action.execute = execute
    return {"review": action}, execute


@pytest.mark.asyncio
async def test_a_pipeline_slice_param_does_not_reach_a_slice_less_review(temp_git_repo: Path) -> None:
    registry, execute = _recording_registry()
    cf_client = MagicMock()

    result = await execute_pipeline(
        _review_pipeline(slice_param=True),
        {"slice": "5"},
        resolver=MagicMock(),
        cf_client=cf_client,
        cwd=str(temp_git_repo),
        _action_registry=registry,
    )

    assert result.status is ExecutionStatus.COMPLETED, result.error
    assert execute.call_args[0][0].params["slice"] is None
    assert cf_client.mock_calls == []


@pytest.mark.asyncio
async def test_a_step_slice_still_reaches_its_review(temp_git_repo: Path) -> None:
    registry, execute = _recording_registry()

    result = await execute_pipeline(
        _review_pipeline(slice_param=True, step_slice="{slice}"),
        {"slice": "5"},
        resolver=MagicMock(),
        cf_client=MagicMock(),
        cwd=str(temp_git_repo),
        _action_registry=registry,
    )

    assert result.status is ExecutionStatus.COMPLETED, result.error
    assert execute.call_args[0][0].params["slice"] == "5"


@pytest.mark.asyncio
async def test_a_fresh_run_records_its_start_head_as_the_first_head(temp_git_repo: Path) -> None:
    registry, execute = _recording_registry()
    head = run_test_git(temp_git_repo, "rev-parse", "HEAD").strip()

    await execute_pipeline(
        _review_pipeline(slice_param=False),
        {},
        resolver=MagicMock(),
        cf_client=MagicMock(),
        cwd=str(temp_git_repo),
        _action_registry=registry,
    )

    params = execute.call_args[0][0].params
    assert params[RUN_FIRST_HEAD] == head
    assert params[RUN_START_HEAD] == head


@pytest.mark.asyncio
async def test_a_resume_keeps_the_fresh_runs_first_head(temp_git_repo: Path) -> None:
    registry, execute = _recording_registry()
    first = run_test_git(temp_git_repo, "rev-parse", "HEAD").strip()
    moved = _commit(temp_git_repo, "fix.py")

    # A resume's params are the run's stored params, which carry the first head.
    await execute_pipeline(
        _review_pipeline(slice_param=False),
        {RUN_FIRST_HEAD: first},
        resolver=MagicMock(),
        cf_client=MagicMock(),
        cwd=str(temp_git_repo),
        _action_registry=registry,
    )

    params = execute.call_args[0][0].params
    assert params[RUN_FIRST_HEAD] == first
    assert params[RUN_START_HEAD] == moved


def test_record_first_head_puts_head_in_the_params_once(temp_git_repo: Path) -> None:
    first = run_test_git(temp_git_repo, "rev-parse", "HEAD").strip()
    params: dict[str, object] = {}

    record_first_head(params, str(temp_git_repo))
    _commit(temp_git_repo, "later.py")
    record_first_head(params, str(temp_git_repo))

    assert params == {RUN_FIRST_HEAD: first}


def test_record_first_head_leaves_params_alone_outside_a_repository(tmp_path: Path) -> None:
    params: dict[str, object] = {}

    record_first_head(params, str(tmp_path))

    assert params == {}


@pytest.mark.asyncio
async def test_a_fresh_sq_run_stores_the_first_head_in_the_run_state(
    temp_git_repo: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    first = run_test_git(temp_git_repo, "rev-parse", "HEAD").strip()
    pipeline_file = tmp_path / "quiet.yaml"
    pipeline_file.write_text('name: quiet\ndescription: d\nsteps:\n  - dispatch:\n      prompt: "hi"\n')
    runs_dir = tmp_path / "runs"
    completed = PipelineResult(
        pipeline_name="quiet", status=ExecutionStatus.COMPLETED, step_results=[], error=None
    )
    monkeypatch.chdir(temp_git_repo)

    with patch("squadron.cli.commands.run.execute_pipeline", new=AsyncMock(return_value=completed)):
        await _run_pipeline(str(pipeline_file), {}, runs_dir=runs_dir)

    [run] = StateManager(runs_dir=runs_dir).list_runs()
    assert run.params[RUN_FIRST_HEAD] == first
