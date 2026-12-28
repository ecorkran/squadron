"""Unit tests for squadron.pipeline.state.

Tests cover: Pydantic models, StateManager init, atomic writes, init_run,
observer().step_completed/_append_step, finalize, load, load_prior_outputs,
first_unfinished_step, list_runs, find_matching_run, prune.
"""

from __future__ import annotations

import json
import logging
import os
import socket
import time
from collections.abc import Callable
from datetime import UTC, datetime
from pathlib import Path

import pytest

from squadron.pipeline.control_params import RUN_FIRST_HEAD
from squadron.pipeline.convergence import ComparedReview, NotConvergingPause
from squadron.pipeline.executor import ExecutionStatus, PipelineResult, StepResult
from squadron.pipeline.models import ActionResult, PipelineDefinition, StepConfig
from squadron.pipeline.owned_record import RUNNING_STATUS, RunOwner
from squadron.pipeline.parent_conflict import ParentConflictPause
from squadron.pipeline.run_claim import RunLiveError
from squadron.pipeline.run_log import STRAY_LOG_AGE_S, run_log_path
from squadron.pipeline.state import (
    ActiveItem,
    CheckpointState,
    CompactSummary,
    ExecutionMode,
    RunState,
    SchemaVersionError,
    StateManager,
    StepState,
    check_run_id,
    first_unfinished_step_of,
    new_run_id,
)
from squadron.review.git_utils import checkout_root
from tests.conftest import run_test_git
from tests.pipeline.liveness_support import exited_pid

# ---------------------------------------------------------------------------
# T1: ExecutionMode enum tests
# ---------------------------------------------------------------------------


class TestExecutionMode:
    def test_sdk_value(self) -> None:
        assert ExecutionMode.SDK.value == "sdk"

    def test_prompt_only_value(self) -> None:
        assert ExecutionMode.PROMPT_ONLY.value == "prompt-only"

    def test_round_trip_from_string_sdk(self) -> None:
        assert ExecutionMode("sdk") == ExecutionMode.SDK

    def test_round_trip_from_string_prompt_only(self) -> None:
        assert ExecutionMode("prompt-only") == ExecutionMode.PROMPT_ONLY


# ---------------------------------------------------------------------------
# T3: Pydantic model tests
# ---------------------------------------------------------------------------


class TestPydanticModels:
    def test_run_state_round_trip(self) -> None:
        now = datetime.now(UTC)
        original = RunState(
            run_id="run-20260403-test-abc12345",
            pipeline="test-pipeline",
            params={"slice": "191"},
            execution_mode=ExecutionMode.SDK,
            started_at=now,
            updated_at=now,
            status="running",
        )
        dumped = original.model_dump(mode="json")
        restored = RunState.model_validate(dumped)
        assert restored.run_id == original.run_id
        assert restored.pipeline == original.pipeline
        assert restored.params == original.params
        assert restored.status == original.status

    def test_run_state_execution_mode_sdk_serialises(self) -> None:
        now = datetime.now(UTC)
        state = RunState(
            run_id="run-x",
            pipeline="pipe",
            params={},
            execution_mode=ExecutionMode.SDK,
            started_at=now,
            updated_at=now,
            status="running",
        )
        dumped = state.model_dump(mode="json")
        assert dumped["execution_mode"] == "sdk"

    def test_run_state_execution_mode_prompt_only_serialises(self) -> None:
        now = datetime.now(UTC)
        state = RunState(
            run_id="run-x",
            pipeline="pipe",
            params={},
            execution_mode=ExecutionMode.PROMPT_ONLY,
            started_at=now,
            updated_at=now,
            status="running",
        )
        dumped = state.model_dump(mode="json")
        assert dumped["execution_mode"] == "prompt-only"

    def test_run_state_missing_execution_mode_defaults_to_sdk(self) -> None:
        now = datetime.now(UTC)
        data: dict[str, object] = {
            "schema_version": 3,
            "run_id": "run-x",
            "pipeline": "pipe",
            "params": {},
            "started_at": now.isoformat(),
            "updated_at": now.isoformat(),
            "status": "running",
        }
        state = RunState.model_validate(data)
        assert state.execution_mode == ExecutionMode.SDK

    def test_step_state_defaults(self) -> None:
        now = datetime.now(UTC)
        step = StepState(
            step_name="design",
            step_type="phase",
            status="completed",
            completed_at=now,
        )
        assert step.verdict is None
        assert step.outputs == {}
        assert step.action_results == []

    def test_checkpoint_state_round_trip(self) -> None:
        now = datetime.now(UTC)
        cp = CheckpointState(
            reason="on_concerns",
            step="implement",
            verdict="CONCERNS",
            paused_at=now,
        )
        restored = CheckpointState.model_validate(cp.model_dump(mode="json"))
        assert restored.reason == cp.reason
        assert restored.step == cp.step
        assert restored.verdict == cp.verdict

    def test_schema_version_error_is_exception(self) -> None:
        err = SchemaVersionError(99)
        assert isinstance(err, Exception)
        with pytest.raises(SchemaVersionError):
            raise err


# ---------------------------------------------------------------------------
# T4a: Atomic write tests
# ---------------------------------------------------------------------------


class TestAtomicWrite:
    def test_creates_target_with_correct_content(self, tmp_path: Path) -> None:
        mgr = StateManager(runs_dir=tmp_path)
        target = tmp_path / "state.json"
        mgr._write_atomic(target, '{"hello": "world"}')
        assert target.exists()
        assert json.loads(target.read_text()) == {"hello": "world"}

    def test_overwrites_stale_tmp_file(self, tmp_path: Path) -> None:
        mgr = StateManager(runs_dir=tmp_path)
        target = tmp_path / "state.json"
        stale_tmp = tmp_path / "state.tmp"
        stale_tmp.write_text("stale garbage", encoding="utf-8")
        mgr._write_atomic(target, '{"fresh": true}')
        assert json.loads(target.read_text()) == {"fresh": True}
        assert not stale_tmp.exists()

    def test_second_write_replaces_first(self, tmp_path: Path) -> None:
        mgr = StateManager(runs_dir=tmp_path)
        target = tmp_path / "state.json"
        mgr._write_atomic(target, '{"v": 1}')
        mgr._write_atomic(target, '{"v": 2}')
        assert json.loads(target.read_text()) == {"v": 2}

    def test_no_tmp_files_left_after_write(self, tmp_path: Path) -> None:
        mgr = StateManager(runs_dir=tmp_path)
        target = tmp_path / "state.json"
        mgr._write_atomic(target, '{"clean": true}')
        tmp_files = list(tmp_path.glob("*.tmp"))
        assert tmp_files == []


# ---------------------------------------------------------------------------
# T6: init_run tests
# ---------------------------------------------------------------------------


class TestInitRun:
    def test_creates_json_file(self, state_manager: StateManager, tmp_path: Path) -> None:
        run_id = state_manager.init_run("my-pipeline", {"slice": "1"})
        assert (tmp_path / f"{run_id}.json").exists()

    def test_file_deserializes_to_valid_run_state(self, state_manager: StateManager) -> None:
        run_id = state_manager.init_run("my-pipeline", {"slice": "1"})
        state = state_manager.load(run_id)
        assert state.status == "running"
        assert state.pipeline == "my-pipeline"
        assert state.params == {"slice": "1"}
        assert state.completed_steps == []

    def test_caller_supplied_run_id_used_verbatim(self, state_manager: StateManager) -> None:
        custom_id = "run-custom-id"
        returned = state_manager.init_run("pipeline", {}, run_id=custom_id)
        assert returned == custom_id
        state = state_manager.load(custom_id)
        assert state.run_id == custom_id

    def test_generated_run_id_format(self, state_manager: StateManager) -> None:
        run_id = state_manager.init_run("slice", {"slice": "191"})
        assert run_id.startswith("run-")
        assert "slice" in run_id

    def test_init_run_stores_execution_mode_prompt_only(self, state_manager: StateManager) -> None:
        run_id = state_manager.init_run("pipe", {}, execution_mode=ExecutionMode.PROMPT_ONLY)
        state = state_manager.load(run_id)
        assert state.execution_mode == ExecutionMode.PROMPT_ONLY

    def test_init_run_normalises_pipeline_name_to_lowercase(self, state_manager: StateManager) -> None:
        run_id = state_manager.init_run("Test-Pipeline", {})
        state = state_manager.load(run_id)
        assert state.pipeline == "test-pipeline"


class TestNewRunId:
    def test_two_ids_differ_and_are_valid(self) -> None:
        first, second = new_run_id("My Pipeline"), new_run_id("My Pipeline")

        assert first != second
        assert "-my-pipeline-" in first
        check_run_id(first)

    def test_a_file_that_cannot_be_parsed_is_a_record(
        self, state_manager: StateManager, tmp_path: Path
    ) -> None:
        (tmp_path / "broken.json").write_text("{")

        assert state_manager.has_record("broken")
        assert not state_manager.has_record("absent")


class TestLogPath:
    """RunState.log_path names a background run's log (slice 482 D9)."""

    def test_it_is_saved_in_the_first_write(
        self, state_manager: StateManager, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        saved: list[RunState] = []
        save = state_manager._save

        def record(state: RunState) -> None:
            saved.append(state.model_copy())
            save(state)

        monkeypatch.setattr(state_manager, "_save", record)
        run_id = state_manager.init_run("pipe", {}, owner=RunOwner.current(30), log_path="/runs/x.log")

        assert saved[0].log_path == "/runs/x.log" and saved[0].owner is not None
        assert state_manager.load(run_id).log_path == "/runs/x.log"

    def test_a_file_without_it_reads_as_none(self, state_manager: StateManager, tmp_path: Path) -> None:
        path = tmp_path / f"{state_manager.init_run('pipe', {}, log_path='/runs/x.log')}.json"
        raw = json.loads(path.read_text())
        del raw["log_path"]
        path.write_text(json.dumps(raw))

        assert state_manager.load(path.stem).log_path is None


class TestWorkingDirectory:
    """RunState.working_directory records where a run started (#303)."""

    def test_kept_across_a_resume(self, state_manager: StateManager, tmp_path: Path) -> None:
        run_id = state_manager.init_run("pipe", {}, working_directory=str(tmp_path))
        state_manager.finalize(
            run_id,
            PipelineResult(pipeline_name="pipe", status=ExecutionStatus.PAUSED, step_results=[]),
        )

        state_manager.claim(run_id, RunOwner.current(30))

        assert state_manager.load(run_id).working_directory == str(tmp_path)

    def test_a_file_without_it_reads_as_none(self, state_manager: StateManager, tmp_path: Path) -> None:
        run_id = state_manager.init_run("pipe", {}, working_directory=str(tmp_path))
        path = tmp_path / f"{run_id}.json"
        raw = json.loads(path.read_text())
        del raw["working_directory"]
        path.write_text(json.dumps(raw))

        assert state_manager.load(run_id).working_directory is None


class TestPipelinePath:
    """RunState.pipeline_path records a path run's source file (slice 940 D4)."""

    def test_round_trips_through_write_and_read(self, state_manager: StateManager) -> None:
        run_id = state_manager.init_run("foo", {}, pipeline_path="/work/x/Foo.yaml")
        assert state_manager.load(run_id).pipeline_path == "/work/x/Foo.yaml"

    def test_path_is_not_lowercased(self, state_manager: StateManager) -> None:
        run_id = state_manager.init_run("Foo", {}, pipeline_path="/work/X/Foo.yaml")
        state = state_manager.load(run_id)
        assert state.pipeline == "foo"
        assert state.pipeline_path == "/work/X/Foo.yaml"

    def test_state_without_field_loads_as_none(
        self, state_manager: StateManager, tmp_path: Path
    ) -> None:
        now = datetime.now(UTC).isoformat()
        legacy: dict[str, object] = {
            "schema_version": 5,
            "run_id": "run-legacy",
            "pipeline": "slices-plan",
            "params": {},
            "started_at": now,
            "updated_at": now,
            "status": "paused",
        }
        (tmp_path / "run-legacy.json").write_text(json.dumps(legacy), encoding="utf-8")
        state = state_manager.load("run-legacy")
        assert state.pipeline_path is None
        assert state.pipeline == "slices-plan"

    def test_unknown_extra_field_still_loads(self, state_manager: StateManager, tmp_path: Path) -> None:
        now = datetime.now(UTC).isoformat()
        data: dict[str, object] = {
            "schema_version": 5,
            "run_id": "run-extra",
            "pipeline": "p",
            "params": {},
            "started_at": now,
            "updated_at": now,
            "status": "running",
            "field_from_a_newer_squadron": 1,
        }
        (tmp_path / "run-extra.json").write_text(json.dumps(data), encoding="utf-8")
        assert state_manager.load("run-extra").run_id == "run-extra"


# ---------------------------------------------------------------------------
# T8: observer().step_completed / _append_step tests
# ---------------------------------------------------------------------------


def _make_step_result(
    step_name: str = "design",
    step_type: str = "phase",
    status: ExecutionStatus = ExecutionStatus.COMPLETED,
    verdicts: list[str | None] | None = None,
    error: str | None = None,
) -> StepResult:
    if verdicts is None:
        verdicts = [None, "PASS"]
    action_results = [
        ActionResult(
            success=True,
            action_type="cf-op",
            outputs={"file": f"{step_name}.md"},
            verdict=v,
        )
        for v in verdicts
    ]
    return StepResult(
        step_name=step_name,
        step_type=step_type,
        status=status,
        action_results=action_results,
        error=error,
    )


class TestStepCallback:
    def test_verdict_from_last_non_none(self, state_manager: StateManager) -> None:
        run_id = state_manager.init_run("pipe", {})
        cb = state_manager.observer(run_id).step_completed
        cb(_make_step_result(verdicts=[None, "PASS"]))
        state = state_manager.load(run_id)
        assert state.completed_steps[0].verdict == "PASS"

    def test_outputs_from_last_action(self, state_manager: StateManager) -> None:
        run_id = state_manager.init_run("pipe", {})
        cb = state_manager.observer(run_id).step_completed
        ar = ActionResult(
            success=True,
            action_type="cf-op",
            outputs={"key": "value"},
            verdict=None,
        )
        step = StepResult(
            step_name="design",
            step_type="phase",
            status=ExecutionStatus.COMPLETED,
            action_results=[ar],
        )
        cb(step)
        state = state_manager.load(run_id)
        assert state.completed_steps[0].outputs == {"key": "value"}

    def test_two_callbacks_produce_two_entries(self, state_manager: StateManager) -> None:
        run_id = state_manager.init_run("pipe", {})
        cb = state_manager.observer(run_id).step_completed
        cb(_make_step_result(step_name="design"))
        cb(_make_step_result(step_name="tasks"))
        state = state_manager.load(run_id)
        assert len(state.completed_steps) == 2

    def test_paused_step_sets_status_and_checkpoint(self, state_manager: StateManager) -> None:
        run_id = state_manager.init_run("pipe", {})
        cb = state_manager.observer(run_id).step_completed
        paused_step = _make_step_result(
            step_name="implement",
            status=ExecutionStatus.PAUSED,
            error="on_concerns",
        )
        cb(paused_step)
        state = state_manager.load(run_id)
        assert state.status == "paused"
        assert state.checkpoint is not None
        assert state.checkpoint.step == "implement"
        assert state.checkpoint.reason == "on_concerns"

    @pytest.mark.parametrize(
        ("check", "saved"), [(lambda _: True, True), (lambda _: False, False), (None, False)]
    )
    def test_a_pause_saves_whether_it_is_left_to_a_command(
        self, state_manager: StateManager, check: Callable[[RunState], bool] | None, saved: bool
    ) -> None:
        run_id = state_manager.init_run("pipe", {})

        state_manager.observer(run_id, check).step_completed(
            _make_step_result(status=ExecutionStatus.PAUSED)
        )

        checkpoint = state_manager.load(run_id).checkpoint
        assert checkpoint is not None and checkpoint.has_pause_command is saved

    @pytest.mark.parametrize("status", [ExecutionStatus.COMPLETED, ExecutionStatus.FAILED])
    def test_a_step_that_does_not_pause_is_not_checked(
        self, state_manager: StateManager, status: ExecutionStatus
    ) -> None:
        def check(_state: RunState) -> bool:
            raise AssertionError("called for a step that did not pause")

        run_id = state_manager.init_run("pipe", {})

        state_manager.record_step_completed(run_id, _make_step_result(status=status), check)

        assert state_manager.load(run_id).checkpoint is None

    def test_a_pause_saved_without_the_flag_reads_as_not_known(
        self, state_manager: StateManager, tmp_path: Path
    ) -> None:
        run_id = state_manager.init_run("pipe", {})
        state_manager.record_step_completed(
            run_id, _make_step_result(status=ExecutionStatus.PAUSED), lambda _: True
        )
        path = tmp_path / f"{run_id}.json"
        raw = json.loads(path.read_text())
        del raw["checkpoint"]["has_pause_command"]
        path.write_text(json.dumps(raw))

        checkpoint = state_manager.load(run_id).checkpoint
        assert checkpoint is not None and checkpoint.has_pause_command is None

    def test_action_results_stored_as_dicts(self, state_manager: StateManager) -> None:
        run_id = state_manager.init_run("pipe", {})
        cb = state_manager.observer(run_id).step_completed
        cb(_make_step_result())
        state = state_manager.load(run_id)
        ar_list = state.completed_steps[0].action_results
        assert isinstance(ar_list, list)
        assert all(isinstance(ar, dict) for ar in ar_list)


def _make_step_with_scores(scores: list[float | None]) -> StepResult:
    """A completed step whose actions carry the given scores."""
    return StepResult(
        step_name="review",
        step_type="review",
        status=ExecutionStatus.COMPLETED,
        action_results=[
            ActionResult(success=True, action_type="review", outputs={}, score=s) for s in scores
        ],
    )


class TestStepCallbackScore:
    """Numeric scoring foundation (slice 300): StepState.score hoist."""

    def test_score_hoisted_from_action(self, state_manager: StateManager) -> None:
        run_id = state_manager.init_run("pipe", {})
        cb = state_manager.observer(run_id).step_completed
        cb(_make_step_with_scores([87.5]))
        state = state_manager.load(run_id)
        assert state.completed_steps[0].score == 87.5

    def test_no_action_score_is_none(self, state_manager: StateManager) -> None:
        run_id = state_manager.init_run("pipe", {})
        cb = state_manager.observer(run_id).step_completed
        cb(_make_step_with_scores([None]))
        state = state_manager.load(run_id)
        assert state.completed_steps[0].score is None

    def test_last_non_none_score_wins(self, state_manager: StateManager) -> None:
        run_id = state_manager.init_run("pipe", {})
        cb = state_manager.observer(run_id).step_completed
        cb(_make_step_with_scores([10.0, 20.0, None]))
        state = state_manager.load(run_id)
        # Mirrors the verdict hoist: last non-None, scanning from the end.
        assert state.completed_steps[0].score == 20.0

    def test_old_run_state_without_score_loads(self) -> None:
        """A StepState JSON written before slice 300 deserializes with score None."""
        legacy: dict[str, object] = {
            "step_name": "review",
            "step_type": "review",
            "status": "completed",
            "verdict": "PASS",
            "completed_at": datetime.now(UTC).isoformat(),
        }
        step = StepState.model_validate(legacy)
        assert step.score is None


# ---------------------------------------------------------------------------
# T10: finalize tests
# ---------------------------------------------------------------------------


class TestFinalize:
    def test_completed_sets_status_and_clears_step(
        self, state_manager: StateManager, completed_pipeline_result: PipelineResult
    ) -> None:
        run_id = state_manager.init_run("pipe", {})
        state_manager.finalize(run_id, completed_pipeline_result)
        state = state_manager.load(run_id)
        assert state.status == "completed"
        assert state.current_step is None

    def test_failed_sets_status(self, state_manager: StateManager) -> None:
        run_id = state_manager.init_run("pipe", {})
        failed_result = PipelineResult(
            pipeline_name="pipe",
            status=ExecutionStatus.FAILED,
            step_results=[],
        )
        state_manager.finalize(run_id, failed_result)
        state = state_manager.load(run_id)
        assert state.status == "failed"


# ---------------------------------------------------------------------------
# T12: load + SchemaVersionError tests
# ---------------------------------------------------------------------------


class TestLoad:
    def test_load_after_init_run_has_correct_fields(self, state_manager: StateManager) -> None:
        run_id = state_manager.init_run("my-pipe", {"k": "v"})
        state = state_manager.load(run_id)
        assert state.pipeline == "my-pipe"
        assert state.params == {"k": "v"}

    def test_load_nonexistent_raises_file_not_found(self, state_manager: StateManager) -> None:
        with pytest.raises(FileNotFoundError):
            state_manager.load("run-does-not-exist")

    def test_load_schema_version_99_raises(self, state_manager: StateManager, tmp_path: Path) -> None:
        bad = tmp_path / "run-bad.json"
        bad.write_text(json.dumps({"schema_version": 99, "run_id": "run-bad"}), encoding="utf-8")
        with pytest.raises(SchemaVersionError):
            state_manager.load("run-bad")

    def test_load_schema_version_1_raises_with_message(
        self, state_manager: StateManager, tmp_path: Path
    ) -> None:
        bad = tmp_path / "run-v1.json"
        bad.write_text(json.dumps({"schema_version": 1, "run_id": "run-v1"}), encoding="utf-8")
        with pytest.raises(SchemaVersionError, match="Unsupported state file schema_version"):
            state_manager.load("run-v1")

    def test_load_schema_version_0_raises(self, state_manager: StateManager, tmp_path: Path) -> None:
        bad = tmp_path / "run-zero.json"
        bad.write_text(json.dumps({"schema_version": 0, "run_id": "run-zero"}), encoding="utf-8")
        with pytest.raises(SchemaVersionError):
            state_manager.load("run-zero")


# ---------------------------------------------------------------------------
# T14: load_prior_outputs tests
# ---------------------------------------------------------------------------


def _write_run_with_action_results(
    state_manager: StateManager,
    pipeline: str = "pipe",
    num_action_results: int = 2,
) -> str:
    """Helper: create a run with completed steps that have stored action_results."""
    run_id = state_manager.init_run(pipeline, {})
    cb = state_manager.observer(run_id).step_completed
    verdicts = ["PASS"] * num_action_results
    step = StepResult(
        step_name="design",
        step_type="phase",
        status=ExecutionStatus.COMPLETED,
        action_results=[
            ActionResult(
                success=True,
                action_type="cf-op",
                outputs={"file": f"f{i}.md"},
                verdict=v,
            )
            for i, v in enumerate(verdicts)
        ],
    )
    cb(step)
    return run_id


class TestLoadPriorOutputs:
    def test_returns_populated_dict(self, state_manager: StateManager) -> None:
        run_id = _write_run_with_action_results(state_manager, num_action_results=2)
        prior = state_manager.load_prior_outputs(run_id)
        assert len(prior) == 2
        assert all(isinstance(v, ActionResult) for v in prior.values())

    def test_returns_empty_for_run_with_no_action_results(self, state_manager: StateManager) -> None:
        run_id = state_manager.init_run("pipe", {})
        # Manually write a completed step with no action_results
        state = state_manager.load(run_id)
        now = datetime.now(UTC)
        state.completed_steps.append(
            StepState(
                step_name="design",
                step_type="phase",
                status="completed",
                completed_at=now,
                action_results=[],
            )
        )
        state_manager._write_atomic(
            state_manager._state_path(run_id),
            json.dumps(state.model_dump(mode="json"), indent=2),
        )
        prior = state_manager.load_prior_outputs(run_id)
        assert prior == {}

    def test_unknown_fields_in_stored_dict_dont_crash(self, state_manager: StateManager) -> None:
        run_id = state_manager.init_run("pipe", {})
        state = state_manager.load(run_id)
        now = datetime.now(UTC)
        # Include an unknown field "bogus_field"
        state.completed_steps.append(
            StepState(
                step_name="design",
                step_type="phase",
                status="completed",
                completed_at=now,
                action_results=[
                    {
                        "action_type": "cf-op",
                        "success": True,
                        "outputs": {},
                        "bogus_field": "should be ignored",
                    }
                ],
            )
        )
        state_manager._write_atomic(
            state_manager._state_path(run_id),
            json.dumps(state.model_dump(mode="json"), indent=2),
        )
        prior = state_manager.load_prior_outputs(run_id)
        assert "design:cf-op-0" in prior

    def test_missing_required_field_skipped_not_raised(self, state_manager: StateManager) -> None:
        """A stored dict missing a required ActionResult field (e.g. from an
        older or hand-edited state file) raises TypeError on reconstruction —
        the malformed record must be skipped, not crash the whole load."""
        run_id = state_manager.init_run("pipe", {})
        state = state_manager.load(run_id)
        now = datetime.now(UTC)
        state.completed_steps.append(
            StepState(
                step_name="design",
                step_type="phase",
                status="completed",
                completed_at=now,
                action_results=[
                    {"action_type": "cf-op"},  # missing required `success`, `outputs`
                    {
                        "action_type": "review",
                        "success": True,
                        "outputs": {},
                    },
                ],
            )
        )
        state_manager._write_atomic(
            state_manager._state_path(run_id),
            json.dumps(state.model_dump(mode="json"), indent=2),
        )
        prior = state_manager.load_prior_outputs(run_id)
        assert "design:cf-op-0" not in prior
        assert "design:review-1" in prior


# ---------------------------------------------------------------------------
# T16: first_unfinished_step tests
# ---------------------------------------------------------------------------


def _make_definition(step_names: list[str]) -> PipelineDefinition:
    return PipelineDefinition(
        name="test-pipe",
        description="",
        params={},
        steps=[StepConfig(step_type="phase", name=name, config={}) for name in step_names],
    )


class TestFirstUnfinishedStep:
    def test_no_completed_steps_returns_first(self, state_manager: StateManager) -> None:
        run_id = state_manager.init_run("pipe", {})
        defn = _make_definition(["design", "tasks", "implement"])
        result = state_manager.first_unfinished_step(run_id, defn)
        assert result == "design"

    def test_first_two_completed_returns_third(self, state_manager: StateManager) -> None:
        run_id = state_manager.init_run("pipe", {})
        cb = state_manager.observer(run_id).step_completed
        cb(_make_step_result(step_name="design"))
        cb(_make_step_result(step_name="tasks"))
        defn = _make_definition(["design", "tasks", "implement"])
        result = state_manager.first_unfinished_step(run_id, defn)
        assert result == "implement"

    def test_paused_loop_step_is_recorded_but_resume_returns_to_it(
        self, state_manager: StateManager
    ) -> None:
        """A loop step that pauses mid-iteration is appended to
        completed_steps like any other, but its recorded status is
        "paused" — so resume returns to that step, not past it.

        Fixes issue #48 (slice 915 Part A): resume was previously
        skipping loops that paused on an inner checkpoint, silently
        abandoning every remaining round. Whether a checkpoint-paused
        loop *should* be re-enterable was the open question issue #48
        raised; slice 915 answers it (D1: yes, resume re-enters).
        """
        run_id = state_manager.init_run("pipe", {})
        cb = state_manager.observer(run_id).step_completed
        cb(_make_step_result(step_name="design"))
        cb(
            _make_step_result(
                step_name="fix-loop",
                step_type="loop",
                status=ExecutionStatus.PAUSED,
            )
        )

        state = state_manager.load(run_id)
        assert [s.step_name for s in state.completed_steps] == ["design", "fix-loop"]
        assert state.status == ExecutionStatus.PAUSED.value

        defn = _make_definition(["design", "fix-loop", "implement"])
        assert state_manager.first_unfinished_step(run_id, defn) == "fix-loop"

    def test_failed_step_resume_returns_to_it(self, state_manager: StateManager) -> None:
        """A FAILED step is treated the same as PAUSED (design D2): the
        top-level walk records it complete via the same unconditional
        append, so resume must return to it rather than past it.
        """
        run_id = state_manager.init_run("pipe", {})
        cb = state_manager.observer(run_id).step_completed
        cb(_make_step_result(step_name="design"))
        cb(_make_step_result(step_name="implement", status=ExecutionStatus.FAILED))

        defn = _make_definition(["design", "implement", "review"])
        assert state_manager.first_unfinished_step(run_id, defn) == "implement"

    def test_all_completed_returns_none(self, state_manager: StateManager) -> None:
        run_id = state_manager.init_run("pipe", {})
        cb = state_manager.observer(run_id).step_completed
        for name in ["design", "tasks", "implement"]:
            cb(_make_step_result(step_name=name))
        defn = _make_definition(["design", "tasks", "implement"])
        result = state_manager.first_unfinished_step(run_id, defn)
        assert result is None

    def test_paused_step_followed_by_completed_returns_paused_not_last_gap(
        self, state_manager: StateManager
    ) -> None:
        """A paused step followed by later completed steps must still return
        the paused step — proving the predicate isn't merely finding the
        last gap in the sequence.
        """
        run_id = state_manager.init_run("pipe", {})
        cb = state_manager.observer(run_id).step_completed
        cb(_make_step_result(step_name="design"))
        cb(_make_step_result(step_name="review-loop", status=ExecutionStatus.PAUSED))
        cb(_make_step_result(step_name="implement"))

        defn = _make_definition(["design", "review-loop", "implement", "deploy"])
        assert state_manager.first_unfinished_step(run_id, defn) == "review-loop"


class TestFirstUnfinishedStepOf:
    """The pure function the method delegates to (slice 199 D4)."""

    def test_paused_run_returns_paused_step(self, state_manager: StateManager) -> None:
        run_id = state_manager.init_run("pipe", {})
        cb = state_manager.observer(run_id).step_completed
        cb(_make_step_result(step_name="design"))
        cb(_make_step_result(step_name="review", status=ExecutionStatus.PAUSED))
        defn = _make_definition(["design", "review", "implement"])
        assert first_unfinished_step_of(state_manager.load(run_id), defn) == "review"

    def test_failed_run_returns_failed_step(self, state_manager: StateManager) -> None:
        run_id = state_manager.init_run("pipe", {})
        cb = state_manager.observer(run_id).step_completed
        cb(_make_step_result(step_name="design"))
        cb(_make_step_result(step_name="implement", status=ExecutionStatus.FAILED))
        defn = _make_definition(["design", "implement", "review"])
        assert first_unfinished_step_of(state_manager.load(run_id), defn) == "implement"

    def test_all_complete_returns_none(self, state_manager: StateManager) -> None:
        run_id = state_manager.init_run("pipe", {})
        cb = state_manager.observer(run_id).step_completed
        for name in ["design", "tasks"]:
            cb(_make_step_result(step_name=name))
        defn = _make_definition(["design", "tasks"])
        assert first_unfinished_step_of(state_manager.load(run_id), defn) is None


class TestRunningStatus:
    def test_init_run_writes_running_status(self, state_manager: StateManager, tmp_path: Path) -> None:
        run_id = state_manager.init_run("pipe", {})
        assert state_manager.load(run_id).status == RUNNING_STATUS
        raw = json.loads((tmp_path / f"{run_id}.json").read_text())
        assert raw["status"] == "running"


# ---------------------------------------------------------------------------
# T17: resume_iteration_for tests
# ---------------------------------------------------------------------------


class TestResumeIterationFor:
    def test_paused_loop_step_returns_recorded_iteration(self, state_manager: StateManager) -> None:
        run_id = state_manager.init_run("pipe", {})
        cb = state_manager.observer(run_id).step_completed
        cb(
            StepResult(
                step_name="review-loop",
                step_type="loop",
                status=ExecutionStatus.PAUSED,
                action_results=[],
                iteration=2,
            )
        )
        assert state_manager.resume_iteration_for(run_id, "review-loop") == 2

    def test_unknown_step_name_returns_zero(self, state_manager: StateManager) -> None:
        run_id = state_manager.init_run("pipe", {})
        cb = state_manager.observer(run_id).step_completed
        cb(_make_step_result(step_name="design"))
        assert state_manager.resume_iteration_for(run_id, "does-not-exist") == 0

    def test_non_loop_step_with_no_iteration_returns_zero(self, state_manager: StateManager) -> None:
        run_id = state_manager.init_run("pipe", {})
        cb = state_manager.observer(run_id).step_completed
        cb(_make_step_result(step_name="design"))
        assert state_manager.resume_iteration_for(run_id, "design") == 0

    def test_repeated_step_name_returns_last_occurrence(self, state_manager: StateManager) -> None:
        run_id = state_manager.init_run("pipe", {})
        cb = state_manager.observer(run_id).step_completed
        cb(
            StepResult(
                step_name="review-loop",
                step_type="loop",
                status=ExecutionStatus.PAUSED,
                action_results=[],
                iteration=1,
            )
        )
        cb(
            StepResult(
                step_name="review-loop",
                step_type="loop",
                status=ExecutionStatus.PAUSED,
                action_results=[],
                iteration=3,
            )
        )
        assert state_manager.resume_iteration_for(run_id, "review-loop") == 3


# ---------------------------------------------------------------------------
# T18: list_runs tests
# ---------------------------------------------------------------------------


class TestListRuns:
    def _create_run(
        self,
        mgr: StateManager,
        pipeline: str,
        status: str = "completed",
    ) -> str:
        run_id = mgr.init_run(pipeline, {})
        if status != "running":
            state = mgr.load(run_id)
            state.status = status
            mgr._write_atomic(
                mgr._state_path(run_id),
                json.dumps(state.model_dump(mode="json"), indent=2),
            )
        return run_id

    def test_returns_all_runs(self, state_manager: StateManager) -> None:
        self._create_run(state_manager, "pipeline-a")
        self._create_run(state_manager, "pipeline-a")
        self._create_run(state_manager, "pipeline-b")
        runs = state_manager.list_runs()
        assert len(runs) == 3

    def test_batch_reports_beside_the_runs_are_not_runs(
        self, state_manager: StateManager, caplog: pytest.LogCaptureFixture
    ) -> None:
        """slice 197: report.json shares the runs dir and must not read as a broken run."""
        from squadron.pipeline.batch_report import BatchReport

        run_id = self._create_run(state_manager, "implement-plan")
        BatchReport("implement-plan", run_id, "slices", plan="100").write(state_manager.runs_dir)

        with caplog.at_level("WARNING"):
            runs = state_manager.list_runs()

        assert [r.run_id for r in runs] == [run_id]
        assert "Skipping unreadable state file" not in caplog.text

    def test_filter_by_pipeline(self, state_manager: StateManager) -> None:
        self._create_run(state_manager, "pipeline-a")
        self._create_run(state_manager, "pipeline-a")
        self._create_run(state_manager, "pipeline-b")
        runs = state_manager.list_runs(pipeline="pipeline-a")
        assert len(runs) == 2
        assert all(r.pipeline == "pipeline-a" for r in runs)

    def test_filter_by_status(self, state_manager: StateManager) -> None:
        self._create_run(state_manager, "pipeline-a", status="completed")
        self._create_run(state_manager, "pipeline-a", status="running")
        runs = state_manager.list_runs(status="running")
        assert len(runs) == 1
        assert runs[0].status == "running"

    def test_sort_most_recent_first(self, state_manager: StateManager) -> None:
        rid1 = self._create_run(state_manager, "pipe")
        time.sleep(0.01)
        rid2 = self._create_run(state_manager, "pipe")
        runs = state_manager.list_runs()
        assert runs[0].run_id == rid2
        assert runs[1].run_id == rid1

    def test_corrupt_json_file_skipped(self, state_manager: StateManager, tmp_path: Path) -> None:
        (tmp_path / "corrupt.json").write_text("NOT JSON{{{{", encoding="utf-8")
        self._create_run(state_manager, "pipe")
        runs = state_manager.list_runs()
        assert len(runs) == 1


# ---------------------------------------------------------------------------
# T20: find_matching_run tests
# ---------------------------------------------------------------------------


class TestFindMatchingRun:
    def _create_paused_run(
        self,
        mgr: StateManager,
        pipeline: str,
        params: dict[str, object],
    ) -> str:
        run_id = mgr.init_run(pipeline, params)
        state = mgr.load(run_id)
        state.status = "paused"
        mgr._write_atomic(
            mgr._state_path(run_id),
            json.dumps(state.model_dump(mode="json"), indent=2),
        )
        return run_id

    def test_finds_paused_run_by_params(self, state_manager: StateManager) -> None:
        self._create_paused_run(state_manager, "slice", {"slice": "191"})
        match = state_manager.find_matching_run("slice", {"slice": "191"}, status="paused")
        assert match is not None
        assert match.params["slice"] == "191"

    def test_ignores_the_first_head_the_run_recorded(self, state_manager: StateManager) -> None:
        """The run records RUN_FIRST_HEAD itself (slice 429 D4); the caller never types it."""
        self._create_paused_run(state_manager, "slice", {"slice": "191", RUN_FIRST_HEAD: "abc123"})
        match = state_manager.find_matching_run("slice", {"slice": "191"}, status="paused")
        assert match is not None
        assert match.params[RUN_FIRST_HEAD] == "abc123"

    def test_returns_none_when_params_differ(self, state_manager: StateManager) -> None:
        self._create_paused_run(state_manager, "slice", {"slice": "191"})
        match = state_manager.find_matching_run("slice", {"slice": "192"}, status="paused")
        assert match is None

    def test_returns_none_when_status_doesnt_match(self, state_manager: StateManager) -> None:
        state_manager.init_run("slice", {"slice": "191"})
        match = state_manager.find_matching_run("slice", {"slice": "191"}, status="paused")
        assert match is None

    def test_returns_most_recent_when_multiple_matches(self, state_manager: StateManager) -> None:
        self._create_paused_run(state_manager, "pipe", {"s": "1"})
        time.sleep(0.01)
        rid2 = self._create_paused_run(state_manager, "pipe", {"s": "1"})
        match = state_manager.find_matching_run("pipe", {"s": "1"}, status="paused")
        assert match is not None
        assert match.run_id == rid2


class TestFindMatchingRunOfAProject:
    """``project_root`` limits the search to one checkout (slice 482 D5)."""

    def _paused(self, mgr: StateManager, **recorded: str) -> str:
        run_id = mgr.init_run("pipe", {}, **recorded)  # type: ignore[arg-type]
        mgr.finalize(run_id, PipelineResult("pipe", ExecutionStatus.PAUSED, []))
        time.sleep(0.01)
        return run_id

    def test_a_newer_match_of_another_project_is_passed_over(
        self, state_manager: StateManager, tmp_path: Path
    ) -> None:
        mine = self._paused(state_manager, project_root=str(tmp_path / "mine"))
        self._paused(state_manager, project_root=str(tmp_path / "other"))

        match = state_manager.find_matching_run("pipe", {}, project_root=tmp_path / "mine")

        assert match is not None and match.run_id == mine

    def test_a_separate_worktree_is_another_project(
        self, state_manager: StateManager, temp_git_repo: Path, tmp_path: Path
    ) -> None:
        linked = tmp_path / "linked"
        run_test_git(temp_git_repo, "worktree", "add", "-q", "-b", "other", str(linked))
        self._paused(state_manager, working_directory=str(linked))
        root = checkout_root(temp_git_repo)
        assert root is not None

        assert state_manager.find_matching_run("pipe", {}, project_root=root) is None

    def test_a_run_that_cannot_be_placed_counts(
        self, state_manager: StateManager, tmp_path: Path
    ) -> None:
        run_id = self._paused(state_manager, working_directory=str(tmp_path / "gone"))

        match = state_manager.find_matching_run("pipe", {}, project_root=tmp_path)

        assert match is not None and match.run_id == run_id


# ---------------------------------------------------------------------------
# T22: prune tests
# ---------------------------------------------------------------------------


class TestPrune:
    def _create_completed_run(self, mgr: StateManager, pipeline: str) -> str:
        run_id = mgr.init_run(pipeline, {})
        result = PipelineResult(
            pipeline_name=pipeline,
            status=ExecutionStatus.COMPLETED,
            step_results=[],
        )
        mgr.finalize(run_id, result)
        return run_id

    def _create_paused_run(self, mgr: StateManager, pipeline: str) -> str:
        run_id = mgr.init_run(pipeline, {})
        state = mgr.load(run_id)
        state.status = "paused"
        mgr._write_atomic(
            mgr._state_path(run_id),
            json.dumps(state.model_dump(mode="json"), indent=2),
        )
        return run_id

    def test_deletes_oldest_beyond_keep(self, state_manager: StateManager, tmp_path: Path) -> None:
        # Create 12 completed runs without triggering auto-prune on init_run.
        # Use a custom pipeline name per run to avoid auto-prune interference.
        mgr = StateManager(runs_dir=tmp_path)
        for _ in range(12):
            # Override prune so auto-prune in init_run is a no-op
            original_prune = mgr.prune
            mgr.prune = lambda *a, **kw: 0  # type: ignore[method-assign]
            run_id = mgr.init_run("pipeline-x", {})
            mgr.prune = original_prune  # type: ignore[method-assign]
            result = PipelineResult(
                pipeline_name="pipeline-x",
                status=ExecutionStatus.COMPLETED,
                step_results=[],
            )
            mgr.finalize(run_id, result)
        deleted = mgr.prune("pipeline-x", keep=10)
        assert deleted == 2
        remaining = list(tmp_path.glob("*.json"))
        assert len(remaining) == 10

    def test_oldest_are_deleted(self, state_manager: StateManager) -> None:
        run_ids = []
        for _ in range(5):
            run_ids.append(self._create_completed_run(state_manager, "pipe"))
            time.sleep(0.01)
        state_manager.prune("pipe", keep=3)
        # oldest 2 should be gone
        with pytest.raises(FileNotFoundError):
            state_manager.load(run_ids[0])
        with pytest.raises(FileNotFoundError):
            state_manager.load(run_ids[1])
        # newest 3 should remain
        for rid in run_ids[2:]:
            assert state_manager.load(rid) is not None

    def test_the_oldest_runs_log_goes_with_its_record(
        self, state_manager: StateManager, tmp_path: Path
    ) -> None:
        run_ids: list[str] = []
        for _ in range(11):
            run_ids.append(self._create_completed_run(state_manager, "pipe"))
            run_log_path(tmp_path, run_ids[-1]).write_text("output")
            time.sleep(0.01)

        state_manager.init_run("pipe", {})

        assert not state_manager.has_record(run_ids[0])
        assert [run_log_path(tmp_path, r).exists() for r in run_ids] == [False] + [True] * 10

    def test_a_log_path_in_the_record_is_never_deleted(
        self, state_manager: StateManager, tmp_path: Path
    ) -> None:
        elsewhere = tmp_path / "elsewhere"
        elsewhere.write_text("mine")
        run_id = state_manager.init_run("pipe", {}, log_path=str(elsewhere))
        state_manager.finalize(run_id, PipelineResult("pipe", ExecutionStatus.COMPLETED, []))

        assert state_manager.prune("pipe", keep=0) == 1
        assert elsewhere.exists()

    def test_a_log_that_cannot_be_deleted_is_a_warning(
        self, state_manager: StateManager, tmp_path: Path, caplog: pytest.LogCaptureFixture
    ) -> None:
        stuck, free = (self._create_completed_run(state_manager, "pipe") for _ in range(2))
        run_log_path(tmp_path, stuck).mkdir()  # unlink() of a directory is an OSError
        run_log_path(tmp_path, free).write_text("output")

        assert state_manager.prune("pipe", keep=0) == 2

        assert not run_log_path(tmp_path, free).exists()
        [warning] = [r for r in caplog.records if r.levelno == logging.WARNING]
        assert stuck in warning.getMessage()

    def test_a_new_run_removes_an_old_log_without_a_record(
        self, state_manager: StateManager, tmp_path: Path
    ) -> None:
        stray = run_log_path(tmp_path, "run-killed-launcher")
        stray.write_text("output")
        old = time.time() - 2 * STRAY_LOG_AGE_S
        os.utime(stray, (old, old))

        state_manager.init_run("pipe", {})

        assert not stray.exists()

    def test_paused_run_never_pruned(self, state_manager: StateManager) -> None:
        paused_id = self._create_paused_run(state_manager, "pipe")
        for _ in range(12):
            self._create_completed_run(state_manager, "pipe")
        state_manager.prune("pipe", keep=10)
        # paused run must still exist
        assert state_manager.load(paused_id) is not None

    def test_returns_correct_count(self, state_manager: StateManager) -> None:
        for _ in range(5):
            self._create_completed_run(state_manager, "pipe")
        deleted = state_manager.prune("pipe", keep=3)
        assert deleted == 2

    def test_noop_when_within_keep(self, state_manager: StateManager) -> None:
        for _ in range(5):
            self._create_completed_run(state_manager, "pipe")
        deleted = state_manager.prune("pipe", keep=10)
        assert deleted == 0


# ---------------------------------------------------------------------------
# record_step_done tests (T8)
# ---------------------------------------------------------------------------


class TestRecordStepDone:
    def test_basic_step_completion(self, tmp_path: Path) -> None:
        mgr = StateManager(runs_dir=tmp_path)
        run_id = mgr.init_run("test-pipe", {"slice": "152"})
        mgr.record_step_done(run_id, "design-0", "design")

        state = mgr.load(run_id)
        assert len(state.completed_steps) == 1
        assert state.completed_steps[0].step_name == "design-0"
        assert state.completed_steps[0].step_type == "design"
        assert state.completed_steps[0].status == "completed"

    def test_with_verdict(self, tmp_path: Path) -> None:
        mgr = StateManager(runs_dir=tmp_path)
        run_id = mgr.init_run("test-pipe", {})
        mgr.record_step_done(run_id, "design-0", "design", verdict="PASS")

        state = mgr.load(run_id)
        assert state.completed_steps[0].verdict == "PASS"

    def test_sequential_steps(self, tmp_path: Path) -> None:
        mgr = StateManager(runs_dir=tmp_path)
        run_id = mgr.init_run("test-pipe", {})
        mgr.record_step_done(run_id, "design-0", "design")
        mgr.record_step_done(run_id, "tasks-1", "tasks")

        state = mgr.load(run_id)
        assert len(state.completed_steps) == 2
        assert state.completed_steps[0].step_name == "design-0"
        assert state.completed_steps[1].step_name == "tasks-1"

    def test_invalid_run_id(self, tmp_path: Path) -> None:
        mgr = StateManager(runs_dir=tmp_path)
        with pytest.raises(FileNotFoundError):
            mgr.record_step_done("nonexistent-run", "s", "t")


# ---------------------------------------------------------------------------
# T2/T3: CompactSummary and schema v3
# ---------------------------------------------------------------------------


def _make_summary(
    key: str = "3:compact",
    text: str = "summary text",
    summary_model: str | None = "haiku-id",
    source_step_index: int = 3,
    source_step_name: str = "compact",
) -> CompactSummary:
    return CompactSummary(
        key=key,
        text=text,
        summary_model=summary_model,
        source_step_index=source_step_index,
        source_step_name=source_step_name,
        created_at=datetime.now(UTC),
    )


class TestCompactSummary:
    def test_round_trip(self) -> None:
        s = _make_summary()
        restored = CompactSummary.model_validate(s.model_dump(mode="json"))
        assert restored == s

    def test_run_state_empty_compact_summaries_default(self) -> None:
        now = datetime.now(UTC)
        state = RunState(
            run_id="r",
            pipeline="p",
            params={},
            started_at=now,
            updated_at=now,
            status="running",
        )
        assert state.compact_summaries == {}

    def test_run_state_with_compact_summaries_round_trip(self) -> None:
        now = datetime.now(UTC)
        s = _make_summary()
        state = RunState(
            run_id="r",
            pipeline="p",
            params={},
            started_at=now,
            updated_at=now,
            status="running",
            compact_summaries={s.key: s},
        )
        restored = RunState.model_validate(state.model_dump(mode="json"))
        assert restored.compact_summaries == {s.key: s}

    def test_load_v2_file_raises_schema_version_error(self, tmp_path: Path) -> None:
        mgr = StateManager(runs_dir=tmp_path)
        bad = tmp_path / "run-v2.json"
        bad.write_text(json.dumps({"schema_version": 2, "run_id": "run-v2"}), encoding="utf-8")
        with pytest.raises(SchemaVersionError):
            mgr.load("run-v2")

    def test_load_v3_file_without_compact_summaries_defaults_empty(self, tmp_path: Path) -> None:
        mgr = StateManager(runs_dir=tmp_path)
        now = datetime.now(UTC)
        path = tmp_path / "run-v3.json"
        path.write_text(
            json.dumps(
                {
                    "schema_version": 3,
                    "run_id": "run-v3",
                    "pipeline": "p",
                    "params": {},
                    "started_at": now.isoformat(),
                    "updated_at": now.isoformat(),
                    "status": "running",
                }
            ),
            encoding="utf-8",
        )
        state = mgr.load("run-v3")
        assert state.compact_summaries == {}


class TestRecordCompactSummary:
    def test_adds_summary(self, tmp_path: Path) -> None:
        mgr = StateManager(runs_dir=tmp_path)
        run_id = mgr.init_run("pipe", {})
        s = _make_summary()
        mgr.record_compact_summary(run_id, s)
        reloaded = mgr.load(run_id)
        assert reloaded.compact_summaries == {s.key: s}

    def test_overwrites_same_key(self, tmp_path: Path) -> None:
        mgr = StateManager(runs_dir=tmp_path)
        run_id = mgr.init_run("pipe", {})
        first = _make_summary(text="first")
        second = _make_summary(text="second")
        mgr.record_compact_summary(run_id, first)
        mgr.record_compact_summary(run_id, second)
        reloaded = mgr.load(run_id)
        assert reloaded.compact_summaries[first.key].text == "second"


class TestActiveCompactSummaryForResume:
    def _state_with(self, summaries: list[CompactSummary]) -> RunState:
        now = datetime.now(UTC)
        return RunState(
            run_id="r",
            pipeline="p",
            params={},
            started_at=now,
            updated_at=now,
            status="running",
            compact_summaries={s.key: s for s in summaries},
        )

    def test_empty_returns_none(self) -> None:
        state = self._state_with([])
        assert state.active_compact_summary_for_resume(5) is None

    def test_single_summary_below_resume_returns_it(self) -> None:
        s = _make_summary(source_step_index=3)
        state = self._state_with([s])
        assert state.active_compact_summary_for_resume(5) == s

    def test_strict_less_than(self) -> None:
        s = _make_summary(source_step_index=3)
        state = self._state_with([s])
        assert state.active_compact_summary_for_resume(3) is None

    def test_picks_highest_applicable(self) -> None:
        s2 = _make_summary(key="2:a", source_step_index=2, source_step_name="a")
        s5 = _make_summary(key="5:b", source_step_index=5, source_step_name="b")
        state = self._state_with([s2, s5])
        assert state.active_compact_summary_for_resume(7) == s5

    def test_skips_summaries_at_or_beyond_resume(self) -> None:
        s2 = _make_summary(key="2:a", source_step_index=2, source_step_name="a")
        s5 = _make_summary(key="5:b", source_step_index=5, source_step_name="b")
        state = self._state_with([s2, s5])
        assert state.active_compact_summary_for_resume(4) == s2


# ---------------------------------------------------------------------------
# T-pools: Pool selection logging and schema migration (slice 181)
# ---------------------------------------------------------------------------


def _make_pool_selection() -> object:
    """Return a PoolSelection with predictable field values."""
    from datetime import UTC, datetime

    from squadron.pipeline.intelligence.pools.models import PoolSelection

    return PoolSelection(
        pool_name="review",
        selected_alias="minimax31-flash",
        strategy="round-robin",
        step_name="design-0",
        action_type="dispatch",
        timestamp=datetime(2026, 4, 14, 12, 0, 0, tzinfo=UTC),
    )


class TestPoolSelectionLogging:
    """Tests for StateManager.log_pool_selection and RunState.pool_selections."""

    def test_log_pool_selection_appends_entry(self, tmp_path: Path) -> None:
        mgr = StateManager(runs_dir=tmp_path)
        run_id = mgr.init_run("test-pipe", {})
        sel = _make_pool_selection()
        mgr.log_pool_selection(run_id, sel)

        state = mgr.load(run_id)
        assert len(state.pool_selections) == 1
        entry = state.pool_selections[0]
        assert entry["pool_name"] == "review"
        assert entry["selected_alias"] == "minimax31-flash"
        assert entry["strategy"] == "round-robin"
        assert entry["step_name"] == "design-0"
        assert entry["action_type"] == "dispatch"
        assert entry["timestamp"] == "2026-04-14T12:00:00+00:00"

    def test_log_pool_selection_appends_multiple(self, tmp_path: Path) -> None:
        mgr = StateManager(runs_dir=tmp_path)
        run_id = mgr.init_run("test-pipe", {})
        sel = _make_pool_selection()
        mgr.log_pool_selection(run_id, sel)
        mgr.log_pool_selection(run_id, sel)

        state = mgr.load(run_id)
        assert len(state.pool_selections) == 2

    def test_schema_v3_file_loads_with_empty_pool_selections(self, tmp_path: Path) -> None:
        """A schema_version=3 state file must load with pool_selections=[]."""
        state_data = {
            "schema_version": 3,
            "run_id": "run-20260101-old-abc12345",
            "pipeline": "old-pipe",
            "params": {},
            "execution_mode": "sdk",
            "started_at": "2026-01-01T00:00:00+00:00",
            "updated_at": "2026-01-01T00:00:00+00:00",
            "status": "completed",
            "current_step": None,
            "completed_steps": [],
            "checkpoint": None,
            "compact_summaries": {},
        }
        path = tmp_path / "run-20260101-old-abc12345.json"
        path.write_text(json.dumps(state_data), encoding="utf-8")

        mgr = StateManager(runs_dir=tmp_path)
        state = mgr.load("run-20260101-old-abc12345")
        assert state.pool_selections == []

    def test_schema_v5_round_trips(self, tmp_path: Path) -> None:
        """State file written at v5 loads correctly."""
        mgr = StateManager(runs_dir=tmp_path)
        run_id = mgr.init_run("test-pipe", {})
        mgr.log_pool_selection(run_id, _make_pool_selection())

        state = mgr.load(run_id)
        assert state.schema_version == 5
        assert len(state.pool_selections) == 1

    def test_unsupported_schema_raises(self, tmp_path: Path) -> None:
        """Schema version 2 and 6 must raise SchemaVersionError."""
        mgr = StateManager(runs_dir=tmp_path)
        for bad_version in (2, 6):
            state_data = {
                "schema_version": bad_version,
                "run_id": f"run-bad-{bad_version}",
                "pipeline": "p",
                "params": {},
                "execution_mode": "sdk",
                "started_at": "2026-01-01T00:00:00+00:00",
                "updated_at": "2026-01-01T00:00:00+00:00",
                "status": "completed",
            }
            path = tmp_path / f"run-bad-{bad_version}.json"
            path.write_text(json.dumps(state_data), encoding="utf-8")
            with pytest.raises(SchemaVersionError):
                mgr.load(f"run-bad-{bad_version}")


# ---------------------------------------------------------------------------
# Schema v5: owner and progress fields (slice 174 D2)
# ---------------------------------------------------------------------------


def _v4_running_state(run_id: str) -> dict[str, object]:
    return {
        "schema_version": 4,
        "run_id": run_id,
        "pipeline": "p",
        "params": {},
        "execution_mode": "sdk",
        "started_at": "2026-01-01T00:00:00+00:00",
        "updated_at": "2026-01-01T00:00:00+00:00",
        "status": "running",
        "pool_selections": [],
    }


class TestSchemaV5Fields:
    @pytest.mark.parametrize("version", [3, 4])
    def test_older_file_loads_with_new_fields_none(self, tmp_path: Path, version: int) -> None:
        data = _v4_running_state("run-old") | {"schema_version": version}
        (tmp_path / "run-old.json").write_text(json.dumps(data), encoding="utf-8")

        state = StateManager(runs_dir=tmp_path).load("run-old")

        assert state.owner is None
        assert state.heartbeat_at is None
        assert state.active_step is None
        assert state.progress_at is None
        assert state.active_item is None

    def test_v5_owner_and_progress_round_trip(self, tmp_path: Path) -> None:
        owner = RunOwner.current(30)
        data = _v4_running_state("run-v5") | {
            "schema_version": 5,
            "owner": owner.model_dump(mode="json"),
            "heartbeat_at": "2026-01-01T00:00:05+00:00",
            "active_step": "slices",
            "progress_at": "2026-01-01T00:00:04+00:00",
            "active_item": {"position": 2, "total": 12, "index": "182"},
        }
        (tmp_path / "run-v5.json").write_text(json.dumps(data), encoding="utf-8")

        state = StateManager(runs_dir=tmp_path).load("run-v5")

        assert state.owner == owner
        assert state.active_step == "slices"
        assert state.active_item == ActiveItem(position=2, total=12, index="182")

    def test_current_owner_is_this_process(self) -> None:
        owner = RunOwner.current(30)

        assert owner.pid == os.getpid()
        assert owner.hostname == socket.gethostname()
        assert owner.heartbeat_interval_s == 30


# ---------------------------------------------------------------------------
# Owner, claim, heartbeat and progress writes (slice 174 D6, D13)
# ---------------------------------------------------------------------------


def _raw(tmp_path: Path, run_id: str) -> dict[str, object]:
    return json.loads((tmp_path / f"{run_id}.json").read_text(encoding="utf-8"))


class TestOwnershipWrites:
    def test_init_run_writes_owner_in_the_creating_write(self, tmp_path: Path) -> None:
        mgr = StateManager(runs_dir=tmp_path)
        owner = RunOwner.current(30)

        run_id = mgr.init_run("p", {}, owner=owner)

        raw = _raw(tmp_path, run_id)
        assert raw["status"] == RUNNING_STATUS
        assert raw["owner"] == owner.model_dump(mode="json")
        assert raw["heartbeat_at"] is not None
        assert raw["progress_at"] is not None

    def test_init_run_without_owner_stays_unowned(self, tmp_path: Path) -> None:
        mgr = StateManager(runs_dir=tmp_path)
        state = mgr.load(mgr.init_run("p", {}))
        assert state.owner is None
        assert state.heartbeat_at is None

    @pytest.mark.parametrize("status", [ExecutionStatus.PAUSED, ExecutionStatus.FAILED])
    def test_claim_marks_a_resumed_run_running(self, tmp_path: Path, status: ExecutionStatus) -> None:
        mgr = StateManager(runs_dir=tmp_path)
        run_id = mgr.init_run("p", {})
        mgr.finalize(run_id, PipelineResult(pipeline_name="p", status=status, step_results=[]))
        owner = RunOwner.current(30)

        mgr.claim(run_id, owner)

        state = mgr.load(run_id)
        assert state.status == RUNNING_STATUS
        assert state.owner == owner
        assert state.heartbeat_at is not None

    def test_claim_refuses_a_live_owned_run(self, tmp_path: Path) -> None:
        mgr = StateManager(runs_dir=tmp_path)
        run_id = mgr.init_run("p", {}, owner=RunOwner.current(30))

        with pytest.raises(RunLiveError, match="still running under pid") as refused:
            mgr.claim(run_id, RunOwner.current(30))
        assert refused.value.owner == mgr.load(run_id).owner

    def test_claim_takes_over_an_orphaned_run(self, tmp_path: Path) -> None:
        mgr = StateManager(runs_dir=tmp_path)
        dead = RunOwner.current(30).model_copy(update={"pid": exited_pid()})
        run_id = mgr.init_run("p", {}, owner=dead)
        owner = RunOwner.current(30)

        mgr.claim(run_id, owner)

        assert mgr.load(run_id).owner == owner

    def test_heartbeat_changes_only_heartbeat_at(self, tmp_path: Path) -> None:
        mgr = StateManager(runs_dir=tmp_path)
        run_id = mgr.init_run("p", {}, owner=RunOwner.current(30))
        before = _raw(tmp_path, run_id)

        mgr.heartbeat(run_id)

        after = _raw(tmp_path, run_id)
        assert after["heartbeat_at"] != before["heartbeat_at"]
        assert {k: v for k, v in after.items() if k != "heartbeat_at"} == {
            k: v for k, v in before.items() if k != "heartbeat_at"
        }


class TestProgressWrites:
    def test_recorder_sets_and_clears_active_fields(self, tmp_path: Path) -> None:
        mgr = StateManager(runs_dir=tmp_path)
        run_id = mgr.init_run("p", {}, owner=RunOwner.current(30))
        observer = mgr.observer(run_id)
        item = ActiveItem(position=1, total=3, index="181")

        observer.step_started("slices")
        started = mgr.load(run_id)
        observer.item_started("slices", item)
        item_running = mgr.load(run_id)
        observer.step_completed(_make_step_result("slices"))
        completed = mgr.load(run_id)

        assert started.active_step == "slices"
        assert started.active_item is None
        assert item_running.active_item == item
        assert completed.active_item is None
        assert started.progress_at is not None and item_running.progress_at is not None
        assert completed.progress_at is not None
        assert started.progress_at <= item_running.progress_at <= completed.progress_at

    def test_finalize_clears_active_fields_and_keeps_owner(self, tmp_path: Path) -> None:
        mgr = StateManager(runs_dir=tmp_path)
        owner = RunOwner.current(30)
        run_id = mgr.init_run("p", {}, owner=owner)
        mgr.record_step_started(run_id, "slices")
        mgr.record_item_started(run_id, ActiveItem(position=0, total=1, index=None))

        mgr.finalize(
            run_id,
            PipelineResult(pipeline_name="p", status=ExecutionStatus.COMPLETED, step_results=[]),
        )

        state = mgr.load(run_id)
        assert state.active_step is None
        assert state.active_item is None
        assert state.owner == owner


class TestProgressWriteFailures:
    @pytest.fixture
    def failing_write(self, monkeypatch: pytest.MonkeyPatch) -> Callable[[Exception], None]:
        def install(exc: Exception) -> None:
            def fail(self: StateManager, path: Path, data: str) -> None:
                raise exc

            monkeypatch.setattr(StateManager, "_write_atomic", fail)

        return install

    @pytest.mark.parametrize("write", ["heartbeat", "step_started"])
    def test_io_error_logs_warning_and_continues(
        self,
        tmp_path: Path,
        caplog: pytest.LogCaptureFixture,
        failing_write: Callable[[Exception], None],
        write: str,
    ) -> None:
        mgr = StateManager(runs_dir=tmp_path)
        run_id = mgr.init_run("p", {}, owner=RunOwner.current(30))
        failing_write(OSError("disk full"))

        with caplog.at_level(logging.WARNING, logger="squadron.pipeline.state"):
            if write == "heartbeat":
                mgr.heartbeat(run_id)
            else:
                mgr.observer(run_id).step_started("slices")

        assert any(
            r.levelno == logging.WARNING and run_id in r.getMessage() and "disk full" in r.getMessage()
            for r in caplog.records
        )

    def test_unreadable_state_logs_warning_and_continues(
        self, tmp_path: Path, caplog: pytest.LogCaptureFixture
    ) -> None:
        mgr = StateManager(runs_dir=tmp_path)
        run_id = mgr.init_run("p", {}, owner=RunOwner.current(30))
        (tmp_path / f"{run_id}.json").write_text("{not json", encoding="utf-8")

        with caplog.at_level(logging.WARNING, logger="squadron.pipeline.state"):
            mgr.observer(run_id).item_started("slices", ActiveItem(position=0, total=1, index=None))

        assert any(r.levelno == logging.WARNING and run_id in r.getMessage() for r in caplog.records)

    def test_non_io_error_propagates(
        self, tmp_path: Path, failing_write: Callable[[Exception], None]
    ) -> None:
        mgr = StateManager(runs_dir=tmp_path)
        run_id = mgr.init_run("p", {}, owner=RunOwner.current(30))
        failing_write(TypeError("not serializable"))

        with pytest.raises(TypeError):
            mgr.observer(run_id).step_started("slices")


class TestScanRuns:
    def test_returns_readable_states_and_unreadable_files(self, tmp_path: Path) -> None:
        mgr = StateManager(runs_dir=tmp_path)
        good = mgr.init_run("p", {})
        (tmp_path / "run-junk.json").write_text("{not json", encoding="utf-8")
        (tmp_path / "run-old.json").write_text(
            json.dumps({"schema_version": 1, "run_id": "run-old"}), encoding="utf-8"
        )
        (tmp_path / f"{good}.slices.report.json").write_text("{}", encoding="utf-8")

        scan = mgr.scan_runs()

        assert [s.run_id for s in scan.states] == [good]
        by_id = {u.run_id: u for u in scan.unreadable}
        assert set(by_id) == {"run-junk", "run-old"}
        assert "JSONDecodeError" in by_id["run-junk"].reason
        assert "SchemaVersionError" in by_id["run-old"].reason
        assert all(u.mtime is not None for u in scan.unreadable)


# ---------------------------------------------------------------------------
# Slice 438: the parent-conflict pause record
# ---------------------------------------------------------------------------


def _conflict_pause(step_name: str = "revise-design") -> StepResult:
    return StepResult(
        step_name=step_name,
        step_type="loop",
        status=ExecutionStatus.PAUSED,
        action_results=[],
        iteration=2,
        parent_conflict=ParentConflictPause(
            question="Which wins?", review_file="r.md", resume_round=2, verdict="FAIL"
        ),
    )


def test_a_state_file_without_the_conflict_keys_loads(tmp_path: Path) -> None:
    stored = {
        "schema_version": 5,
        "run_id": "run-old",
        "pipeline": "p",
        "params": {},
        "started_at": "2026-11-01T00:00:00Z",
        "updated_at": "2026-11-01T00:00:00Z",
        "status": "paused",
        "checkpoint": {
            "reason": "checkpoint",
            "step": "design",
            "verdict": "FAIL",
            "paused_at": "2026-11-01T00:00:00Z",
        },
    }
    (tmp_path / "run-old.json").write_text(json.dumps(stored))

    checkpoint = StateManager(runs_dir=tmp_path).load("run-old").checkpoint

    assert checkpoint is not None
    assert (checkpoint.question, checkpoint.review_file, checkpoint.resume_round) == (
        None,
        None,
        None,
    )
    assert not checkpoint.parent_conflict


def test_a_pause_before_a_round_records_the_paused_reviews_verdict(tmp_path: Path) -> None:
    mgr = StateManager(runs_dir=tmp_path)
    run_id = mgr.init_run("p", {})

    mgr.record_step_completed(run_id, _conflict_pause())

    checkpoint = mgr.load(run_id).checkpoint
    assert checkpoint is not None and checkpoint.parent_conflict
    assert checkpoint.verdict == "FAIL"
    assert (checkpoint.question, checkpoint.review_file, checkpoint.resume_round) == (
        "Which wins?",
        "r.md",
        2,
    )


def test_paused_on_parent_conflict_names_only_the_paused_step(tmp_path: Path) -> None:
    mgr = StateManager(runs_dir=tmp_path)
    run_id = mgr.init_run("p", {})
    mgr.record_step_completed(run_id, _conflict_pause())

    state = mgr.load(run_id)

    assert state.paused_on_parent_conflict("revise-design")
    assert not state.paused_on_parent_conflict("revise-tasks")


@pytest.mark.parametrize("status", [ExecutionStatus.COMPLETED, ExecutionStatus.FAILED])
def test_a_newer_record_ends_the_parent_conflict_pause(tmp_path: Path, status: ExecutionStatus) -> None:
    mgr = StateManager(runs_dir=tmp_path)
    run_id = mgr.init_run("p", {})
    mgr.record_step_completed(run_id, _conflict_pause())
    mgr.record_step_completed(
        run_id,
        StepResult(step_name="revise-design", step_type="loop", status=status, action_results=[]),
    )

    assert not mgr.load(run_id).paused_on_parent_conflict("revise-design")


def test_a_later_pause_of_another_kind_ends_the_parent_conflict_pause(tmp_path: Path) -> None:
    mgr = StateManager(runs_dir=tmp_path)
    run_id = mgr.init_run("p", {})
    mgr.record_step_completed(run_id, _conflict_pause())
    mgr.record_step_completed(
        run_id,
        StepResult(
            step_name="revise-design",
            step_type="loop",
            status=ExecutionStatus.PAUSED,
            action_results=[],
        ),
    )

    state = mgr.load(run_id)

    assert not state.paused_on_parent_conflict("revise-design")
    assert state.checkpoint is not None and state.checkpoint.question is None


# ---------------------------------------------------------------------------
# Slice 952: the not-converging pause record
# ---------------------------------------------------------------------------


def _not_converging() -> NotConvergingPause:
    counts = {"fail": 2, "concern": 8, "note": 15, "pass": 2}
    return NotConvergingPause(
        review_file="reviews/1-review.md",
        resume_round=2,
        verdict="FAIL",
        compared_reviews=(ComparedReview("FAIL", counts), ComparedReview("FAIL", counts)),
        document_path="docs/design.md",
        document_lines=450,
        max_lines=300,
    )


def _not_converging_step(step_name: str = "revise-design") -> StepResult:
    return StepResult(
        step_name=step_name,
        step_type="loop",
        status=ExecutionStatus.PAUSED,
        action_results=[],
        error="loop revise-design is not converging (paused before round 2)",
        not_converging=_not_converging(),
    )


def test_a_not_converging_record_round_trips(tmp_path: Path) -> None:
    mgr = StateManager(runs_dir=tmp_path)
    run_id = mgr.init_run("p4", {})
    mgr._append_step(run_id, _not_converging_step())  # pyright: ignore[reportPrivateUsage]

    checkpoint = mgr.load(run_id).checkpoint

    assert checkpoint is not None and checkpoint.not_converging
    assert not checkpoint.parent_conflict and checkpoint.question is None
    assert checkpoint.not_converging_pause() == _not_converging()


def test_a_state_file_without_the_convergence_keys_loads(tmp_path: Path) -> None:
    mgr = StateManager(runs_dir=tmp_path)
    run_id = mgr.init_run("p4", {})
    mgr._append_step(run_id, _conflict_pause())  # pyright: ignore[reportPrivateUsage]
    path = tmp_path / f"{run_id}.json"
    data = json.loads(path.read_text(encoding="utf-8"))
    for key in ("compared_reviews", "document_path", "document_lines", "max_lines"):
        del data["checkpoint"][key]
    path.write_text(json.dumps(data), encoding="utf-8")

    checkpoint = mgr.load(run_id).checkpoint

    assert checkpoint is not None and not checkpoint.not_converging
    assert checkpoint.not_converging_pause() is None


def test_paused_not_converging_names_only_the_paused_step(tmp_path: Path) -> None:
    mgr = StateManager(runs_dir=tmp_path)
    run_id = mgr.init_run("p4", {})
    mgr._append_step(run_id, _not_converging_step())  # pyright: ignore[reportPrivateUsage]

    state = mgr.load(run_id)

    assert state.paused_not_converging("revise-design")
    assert not state.paused_not_converging("revise-tasks")
    assert not state.paused_on_parent_conflict("revise-design")


@pytest.mark.parametrize("status", [ExecutionStatus.COMPLETED, ExecutionStatus.FAILED])
def test_a_newer_record_ends_the_not_converging_pause(tmp_path: Path, status: ExecutionStatus) -> None:
    mgr = StateManager(runs_dir=tmp_path)
    run_id = mgr.init_run("p4", {})
    mgr._append_step(run_id, _not_converging_step())  # pyright: ignore[reportPrivateUsage]
    newer = StepResult(step_name="revise-design", step_type="loop", status=status, action_results=[])
    mgr._append_step(run_id, newer)  # pyright: ignore[reportPrivateUsage]

    assert not mgr.load(run_id).paused_not_converging("revise-design")


def test_a_later_pause_of_another_kind_ends_the_not_converging_pause(tmp_path: Path) -> None:
    mgr = StateManager(runs_dir=tmp_path)
    run_id = mgr.init_run("p4", {})
    mgr._append_step(run_id, _not_converging_step())  # pyright: ignore[reportPrivateUsage]
    mgr._append_step(run_id, _conflict_pause())  # pyright: ignore[reportPrivateUsage]

    assert not mgr.load(run_id).paused_not_converging("revise-design")
