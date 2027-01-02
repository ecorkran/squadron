"""`sq run --resume <id> --flagged` spends one cost cap over all its items (#488)."""

from __future__ import annotations

import asyncio
import logging
from collections.abc import Callable
from contextlib import asynccontextmanager
from itertools import count
from pathlib import Path
from unittest.mock import AsyncMock, MagicMock, patch

import pytest
from typer.testing import CliRunner

from squadron.cli.app import app
from squadron.cli.commands.run import _run_pipeline
from squadron.config.keys import COST_CAP_KEY
from squadron.config.manager import set_config
from squadron.pipeline.batch_report import (
    BatchItemRecord,
    BatchReport,
    FlagKind,
    ItemOutcome,
    ItemRerun,
)
from squadron.pipeline.executor import ExecutionStatus, PipelineResult, execute_pipeline
from squadron.pipeline.failure_kind import FAILURE_KIND_KEY, FailureKind
from squadron.pipeline.item_resume import ResumeExit, ResumeOutcome, ResumeRequest
from squadron.pipeline.models import ActionResult, PipelineDefinition, StepConfig
from squadron.pipeline.run_spend import SpendTally
from squadron.pipeline.steps import register_step_type
from squadron.providers.base import USAGE_KEY
from tests.pipeline.conftest import usage_dict

runner = CliRunner()
_names = count()
_ITEMS = ["128", "130", "131", "132"]

BudgetedRun = tuple[object, MagicMock, list[float | None]]


def _definition(cap: float | None) -> PipelineDefinition:
    kind = f"_flagged_cap_{next(_names)}"
    step = MagicMock()
    step.expand.return_value = [("dispatch", {})]
    register_step_type(kind, step)
    return PipelineDefinition(
        name="cap",
        description="test",
        params={},
        steps=[StepConfig(step_type=kind, name="work", config={})],
        max_cost_usd=cap,
    )


def _action(cost_usd: float, *, stopped_by_sdk: bool = False) -> MagicMock:
    async def execute(ctx: object) -> ActionResult:
        metadata: dict[str, object] = {USAGE_KEY: usage_dict(cost_usd)}
        if stopped_by_sdk:
            metadata[FAILURE_KIND_KEY] = FailureKind.COST_CAP.value
        return ActionResult(
            success=not stopped_by_sdk, action_type="dispatch", outputs={}, metadata=metadata
        )

    action = MagicMock()
    action.execute = AsyncMock(side_effect=execute)
    return action


def _run_flagged(
    action: MagicMock,
    tmp_path: Path,
    *,
    args: list[str] | None = None,
    pipeline_cap: float | None = None,
) -> BudgetedRun:
    """Run the command with the real CLI runner and executor; only the item's git work is faked."""
    definition = _definition(pipeline_cap)
    budgets: list[float | None] = []

    async def resume(request: ResumeRequest, *, run_body: Callable[..., object], **_: object):
        report = BatchReport("cap", "r1", "work")
        rerun = ItemRerun({"index": request.index}, report, request.decision, "now")
        result = await run_body("cap", dict(request.param_overrides), rerun)  # type: ignore[misc]
        passed = result.step_results[-1].action_results[-1].success
        record = BatchItemRecord(
            request.index,
            f"S{request.index}",
            ItemOutcome.PASSED if passed else ItemOutcome.FLAGGED,
            flag_kind=None if passed else FlagKind.STEP_FAILED,
        )
        code = ResumeExit.RESOLVED if passed else ResumeExit.FLAGGED
        return ResumeOutcome(code, f"{request.index} done", record, None)

    async def run_pipeline(
        _name: str, params: dict[str, object], *, spend_tally: object = None, **_: object
    ):
        return await execute_pipeline(
            definition,
            params,
            resolver=MagicMock(),
            cf_client=MagicMock(),
            cwd=str(tmp_path),
            spend_tally=spend_tally,  # type: ignore[arg-type]
            _action_registry={"dispatch": action},
        )

    @asynccontextmanager
    async def session(_classification: object, *, max_budget_usd: float | None = None):
        budgets.append(max_budget_usd)
        yield None

    run = "squadron.cli.commands.run"
    with (
        patch("squadron.cli.commands.run_item.retryable_indices", return_value=_ITEMS),
        patch("squadron.cli.commands.run_item.resume_item", resume),
        patch(f"{run}.load_pipeline", return_value=definition),
        patch(f"{run}.validate_pipeline", return_value=[]),
        patch(f"{run}.classify_for_run", return_value=MagicMock(steps=[])),
        patch(f"{run}.pipeline_session", session),
        patch(f"{run}._run_pipeline", run_pipeline),
    ):
        result = runner.invoke(app, ["run", "--resume", "r1", "--flagged", *(args or [])])
    return result, action, budgets


@pytest.mark.parametrize("source", ["flag", "pipeline", "config"])
def test_the_items_share_one_cap_wherever_it_is_set(
    source: str,
    patch_config_paths: dict[str, Path],
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.chdir(tmp_path)
    if source == "config":
        set_config(COST_CAP_KEY, "1.0", project=True, cwd=str(tmp_path))

    result, action, budgets = _run_flagged(
        _action(0.6),
        tmp_path,
        args=["--max-cost", "1"] if source == "flag" else None,
        pipeline_cap=1.0 if source == "pipeline" else None,
    )

    assert action.execute.await_count == 2  # $0.60, then $1.20: over the cap
    assert budgets == [pytest.approx(1.0), pytest.approx(0.4)]
    assert result.exit_code == int(ResumeExit.FLAGGED)  # type: ignore[attr-defined]
    output = " ".join(result.output.split())  # type: ignore[attr-defined]
    assert "Stopped at the cost cap, with $1.20 of known spend; not retried: 131, 132." in output


def test_a_cap_spent_exactly_by_a_passing_item_stops_and_is_not_a_success(
    patch_config_paths: dict[str, Path], tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.chdir(tmp_path)

    result, action, _ = _run_flagged(_action(1.0), tmp_path, args=["--max-cost", "1"])

    assert action.execute.await_count == 1
    assert result.exit_code == int(ResumeExit.FLAGGED)  # type: ignore[attr-defined]


def test_a_dispatch_the_sdk_stopped_ends_the_command_though_known_spend_is_under_the_cap(
    patch_config_paths: dict[str, Path], tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.chdir(tmp_path)

    _, action, _ = _run_flagged(_action(0.1, stopped_by_sdk=True), tmp_path, args=["--max-cost", "1"])

    assert action.execute.await_count == 1


def test_an_unreadable_cost_stops_the_command_and_is_named_as_the_cause(
    patch_config_paths: dict[str, Path],
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    caplog: pytest.LogCaptureFixture,
) -> None:
    monkeypatch.chdir(tmp_path)
    action = _action(0.1)
    action.execute.side_effect = None
    action.execute.return_value = ActionResult(
        success=True, action_type="dispatch", outputs={}, metadata={USAGE_KEY: "not a record"}
    )

    with caplog.at_level(logging.WARNING, logger="squadron.cli.commands.run_item"):
        result, _, _ = _run_flagged(action, tmp_path, args=["--max-cost", "1"])

    assert action.execute.await_count == 1
    output = " ".join(result.output.split())  # type: ignore[attr-defined]
    assert "Stopped: the cost of step(s) work could not be read" in output
    assert "not retried: 130, 131, 132" in caplog.text


def test_with_no_cap_every_item_runs(
    patch_config_paths: dict[str, Path], tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.chdir(tmp_path)

    result, action, budgets = _run_flagged(_action(50.0), tmp_path)

    assert action.execute.await_count == len(_ITEMS)
    assert budgets == [None] * len(_ITEMS)
    assert result.exit_code == int(ResumeExit.RESOLVED)  # type: ignore[attr-defined]


def test_the_pipeline_runner_hands_the_shared_spend_to_the_executor(tmp_path: Path) -> None:
    tally = SpendTally(known_usd=0.5)
    done = PipelineResult(pipeline_name="cap", status=ExecutionStatus.COMPLETED, step_results=[])
    run = "squadron.cli.commands.run"
    with (
        patch(f"{run}.load_pipeline", return_value=_definition(None)),
        patch(f"{run}.validate_pipeline", return_value=[]),
        patch(f"{run}._check_cf"),
        patch(f"{run}.execute_pipeline", AsyncMock(return_value=done)) as execute,
    ):
        asyncio.run(_run_pipeline("cap", {}, runs_dir=tmp_path, spend_tally=tally))

    assert execute.await_args is not None
    assert execute.await_args.kwargs["spend_tally"] is tally
