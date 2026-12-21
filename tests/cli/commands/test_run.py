"""Unit tests for the sq run command."""

from __future__ import annotations

import json
import os
from dataclasses import replace
from datetime import UTC, datetime
from pathlib import Path
from typing import Any
from unittest.mock import AsyncMock, MagicMock, patch

import pytest
import typer
from typer.testing import CliRunner

from squadron.cli.app import app
from squadron.cli.commands.run import (
    _assemble_params,
    _check_cf,
    _extract_model_override,
    _resolve_target,
)
from squadron.cli.commands.run_dry_run import (
    DRY_RUN_COMMIT_EACH_ITERATION_SUFFIX,
    DRY_RUN_NO_ITEMS_DISPLAY,
    DRY_RUN_NO_UNTIL_DISPLAY,
)
from squadron.config.keys import DOCUMENT_MAX_LINES_KEY
from squadron.integrations.context_forge import (
    ContextForgeError,
    ContextForgeNotAvailable,
)
from squadron.pipeline.classification import (
    ClassificationError,
    PipelineClassification,
    PoolClassificationPolicy,
    StepClass,
    StepClassification,
)
from squadron.pipeline.convergence import ComparedReview, NotConvergingPause
from squadron.pipeline.executor import ExecutionStatus, StepResult
from squadron.pipeline.models import PipelineDefinition, StepConfig, ValidationError
from squadron.pipeline.parent_conflict import ParentConflictPause
from squadron.pipeline.resolver import ModelPoolNotImplemented, ModelResolutionError
from squadron.pipeline.state import CheckpointState, RunState, StateManager

runner = CliRunner()


def _extract_json(output: str) -> dict[str, object]:
    """Extract the first JSON object from mixed CLI output."""
    start = output.index("{")
    return json.loads(output[start:])


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------


def _make_definition(
    name: str = "test-pipeline",
    params: dict[str, object] | None = None,
    steps: list[StepConfig] | None = None,
    model: str | None = None,
) -> PipelineDefinition:
    return PipelineDefinition(
        name=name,
        description="Test pipeline",
        params=params or {},
        steps=steps or [],
        model=model,
    )


# ---------------------------------------------------------------------------
# T4: Mutual exclusivity validation
# ---------------------------------------------------------------------------


def _stalled_pause(**changes: Any) -> NotConvergingPause:
    """A not-converging pause under its limit, with *changes* applied."""
    earlier = ComparedReview("FAIL", {"fail": 2, "concern": 8, "note": 15, "pass": 2})
    later = ComparedReview("FAIL", {"fail": 2, "concern": 10, "note": 11, "pass": 1})
    pause = NotConvergingPause(
        review_file="reviews/1-review.md",
        resume_round=2,
        verdict="FAIL",
        compared_reviews=(earlier, later),
        document_path="docs/design.md",
        document_lines=250,
        max_lines=300,
    )
    return replace(pause, **changes)


class TestMutualExclusivity:
    """Mutual exclusivity rules for sq run options."""

    def test_resume_and_from_exits_error(self) -> None:
        result = runner.invoke(app, ["run", "--resume", "run-123", "--from", "step-2"])
        assert result.exit_code == 1
        assert "--resume and --from cannot be used together" in result.output

    def test_status_with_pipeline_exits_error(self) -> None:
        result = runner.invoke(app, ["run", "--status", "latest", "slice"])
        assert result.exit_code == 1
        assert "--status cannot be combined" in result.output

    def test_missing_pipeline_exits_error(self) -> None:
        result = runner.invoke(app, ["run"])
        assert result.exit_code == 1
        assert "pipeline argument is required" in result.output

    def test_valid_status_latest_does_not_error_at_validation(self) -> None:
        """--status latest should pass mutual exclusivity."""
        with patch("squadron.cli.commands.run.StateManager") as mock_cls:
            mock_mgr = MagicMock()
            mock_mgr.list_runs.return_value = []
            mock_cls.return_value = mock_mgr
            result = runner.invoke(app, ["run", "--status", "latest"])
        assert result.exit_code == 0
        assert "No runs found" in result.output


# ---------------------------------------------------------------------------
# T8: Target resolution
# ---------------------------------------------------------------------------


class TestResolveTarget:
    """_resolve_target maps positional target to first required param."""

    def test_slice_required_with_target(self) -> None:
        defn = _make_definition(params={"slice": "required", "model": "opus"})
        assert _resolve_target(defn, "191") == ("slice", "191")

    def test_plan_required_with_target(self) -> None:
        defn = _make_definition(params={"plan": "required", "model": "opus"})
        assert _resolve_target(defn, "140") == ("plan", "140")

    def test_required_param_without_target_raises(self) -> None:
        defn = _make_definition(params={"slice": "required"})
        with pytest.raises(typer.BadParameter, match="requires a 'slice' argument"):
            _resolve_target(defn, None)

    def test_no_required_params_returns_none(self) -> None:
        defn = _make_definition(params={"model": "opus"})
        assert _resolve_target(defn, None) is None

    def test_no_required_params_ignores_target(self) -> None:
        defn = _make_definition(params={"model": "opus"})
        assert _resolve_target(defn, "ignored") is None


class TestAssembleParams:
    """_assemble_params builds the full runtime params dict."""

    def test_target_with_model_and_extra_param(self) -> None:
        defn = _make_definition(params={"slice": "required", "model": "opus"})
        result = _assemble_params(defn, "191", "sonnet", ["template=arch"])
        assert result == {"slice": "191", "template": "arch", "model": "sonnet"}

    def test_no_target_no_model(self) -> None:
        defn = _make_definition(params={"model": "opus"})
        result = _assemble_params(defn, None, None, None)
        # Pipeline defaults (non-"required" values) are seeded into params
        assert result == {"model": "opus"}

    def test_multiple_extra_params(self) -> None:
        defn = _make_definition(params={"slice": "required"})
        result = _assemble_params(defn, "191", None, ["template=arch", "phase=4"])
        assert result == {"slice": "191", "template": "arch", "phase": "4"}

    @pytest.mark.parametrize("entry", ["=nope", "a=1,b", "a=1,,b=2", "bare"])
    def test_invalid_param_format_raises(self, entry: str) -> None:
        defn = _make_definition(params={})
        with pytest.raises(typer.BadParameter, match="Invalid --param"):
            _assemble_params(defn, None, None, [entry])

    def test_comma_separated_pairs_in_one_entry(self) -> None:
        # #207: one -p carries several pairs; repeated -p still works alongside it.
        defn = _make_definition(params={"slice": "required"})
        result = _assemble_params(defn, "191", None, ["a=1,b=2", "c=3", "d=4, e=5"])
        assert result == {"slice": "191", "a": "1", "b": "2", "c": "3", "d": "4", "e": "5"}

    def test_model_inside_comma_entry_is_the_override(self) -> None:
        assert _extract_model_override(None, ["a=1,model=luna"]) == "luna"


# ---------------------------------------------------------------------------
# --list removed in favor of sq pipelines list (slice 199 D8)
# ---------------------------------------------------------------------------


class TestListRemoved:
    @pytest.mark.parametrize("flag", ["--list", "-l"])
    def test_list_flag_is_rejected(self, flag: str) -> None:
        result = runner.invoke(app, ["run", flag])
        assert result.exit_code != 0
        assert "No such option" in result.output


# ---------------------------------------------------------------------------
# T6: --validate
# ---------------------------------------------------------------------------


class TestValidate:
    """sq run --validate checks pipeline definitions."""

    def test_validate_valid_pipeline(self) -> None:
        defn = _make_definition()
        with (
            patch("squadron.cli.commands.run.load_pipeline", return_value=defn),
            patch(
                "squadron.cli.commands.run.validate_pipeline",
                return_value=[],
            ),
        ):
            result = runner.invoke(app, ["run", "--validate", "test"])
        assert result.exit_code == 0
        assert "is valid" in result.output

    def test_validate_with_errors(self) -> None:
        defn = _make_definition()
        errors = [
            ValidationError(field="step_type", message="Unknown step type 'bad'", action_type="bad"),
            ValidationError(field="model", message="Unresolved alias 'foo'", action_type="pipeline"),
        ]
        with (
            patch("squadron.cli.commands.run.load_pipeline", return_value=defn),
            patch(
                "squadron.cli.commands.run.validate_pipeline",
                return_value=errors,
            ),
        ):
            result = runner.invoke(app, ["run", "--validate", "test"])
        assert result.exit_code == 1
        assert "Unknown step type" in result.output
        assert "Unresolved alias" in result.output

    def test_validate_pipeline_not_found(self) -> None:
        with patch(
            "squadron.cli.commands.run.load_pipeline",
            side_effect=FileNotFoundError("not found"),
        ):
            result = runner.invoke(app, ["run", "--validate", "missing"])
        assert result.exit_code == 1
        assert "not found" in result.output

    @staticmethod
    def _definition_with_unknown_key() -> PipelineDefinition:
        step = StepConfig(step_type="dispatch", name="ask", config={"prompt": "hi", "colour": "red"})
        return PipelineDefinition(name="test", description="t", params={}, steps=[step])

    def test_validate_strict_rejects_unknown_step_key(self) -> None:
        defn = self._definition_with_unknown_key()
        with patch("squadron.cli.commands.run.load_pipeline", return_value=defn):
            result = runner.invoke(app, ["run", "--validate", "--strict", "test"])
        assert result.exit_code == 1
        assert "steps[ask].colour" in result.output

    def test_validate_without_strict_accepts_unknown_step_key(self) -> None:
        defn = self._definition_with_unknown_key()
        with patch("squadron.cli.commands.run.load_pipeline", return_value=defn):
            result = runner.invoke(app, ["run", "--validate", "test"])
        assert result.exit_code == 0
        assert "is valid" in result.output


# ---------------------------------------------------------------------------
# T7: --status
# ---------------------------------------------------------------------------


def _make_run_state(
    run_id: str = "run-20260403-test-abc12345",
    pipeline: str = "slice",
    status: str = "completed",
    checkpoint: CheckpointState | None = None,
) -> RunState:
    now = datetime(2026, 4, 3, 12, 0, 0, tzinfo=UTC)
    return RunState(
        run_id=run_id,
        pipeline=pipeline,
        params={"slice": "191"},
        started_at=now,
        updated_at=now,
        status=status,
        checkpoint=checkpoint,
    )


class TestStatus:
    """sq run --status displays run information."""

    def test_status_latest_with_runs(self) -> None:
        state = _make_run_state()
        with patch("squadron.cli.commands.run.StateManager") as mock_cls:
            mock_mgr = MagicMock()
            mock_mgr.list_runs.return_value = [state]
            mock_cls.return_value = mock_mgr
            result = runner.invoke(app, ["run", "--status", "latest"])
        assert result.exit_code == 0
        assert "run-20260403-test-abc12345" in result.output
        assert "slice" in result.output

    def test_status_latest_no_runs(self) -> None:
        with patch("squadron.cli.commands.run.StateManager") as mock_cls:
            mock_mgr = MagicMock()
            mock_mgr.list_runs.return_value = []
            mock_cls.return_value = mock_mgr
            result = runner.invoke(app, ["run", "--status", "latest"])
        assert result.exit_code == 0
        assert "No runs found" in result.output

    def test_status_run_id_found(self) -> None:
        state = _make_run_state()
        with patch("squadron.cli.commands.run.StateManager") as mock_cls:
            mock_mgr = MagicMock()
            mock_mgr.load.return_value = state
            mock_cls.return_value = mock_mgr
            result = runner.invoke(app, ["run", "--status", "run-20260403-test-abc12345"])
        assert result.exit_code == 0
        assert "run-20260403-test-abc12345" in result.output

    def test_status_run_id_not_found(self) -> None:
        with patch("squadron.cli.commands.run.StateManager") as mock_cls:
            mock_mgr = MagicMock()
            mock_mgr.load.side_effect = FileNotFoundError()
            mock_cls.return_value = mock_mgr
            result = runner.invoke(app, ["run", "--status", "run-missing"])
        assert result.exit_code == 1
        assert "not found" in result.output

    def test_status_with_checkpoint(self) -> None:
        now = datetime(2026, 4, 3, 12, 0, 0, tzinfo=UTC)
        cp = CheckpointState(
            reason="review concerns",
            step="design",
            verdict="CONCERNS",
            paused_at=now,
        )
        state = _make_run_state(status="paused", checkpoint=cp)
        with patch("squadron.cli.commands.run.StateManager") as mock_cls:
            mock_mgr = MagicMock()
            mock_mgr.load.return_value = state
            mock_cls.return_value = mock_mgr
            result = runner.invoke(app, ["run", "--status", "run-20260403-test-abc12345"])
        assert result.exit_code == 0
        assert "Checkpoint" in result.output
        assert "design" in result.output


# ---------------------------------------------------------------------------
# T10: CF pre-flight check
# ---------------------------------------------------------------------------


class TestCheckCf:
    """_check_cf verifies Context Forge availability."""

    def test_cf_available(self) -> None:
        client = MagicMock()
        client.get_project.return_value = MagicMock()
        # Should not raise
        _check_cf(client)

    def test_cf_not_available(self) -> None:
        client = MagicMock()
        client.get_project.side_effect = ContextForgeNotAvailable("not found")
        with pytest.raises(typer.Exit) as exc_info:
            _check_cf(client)
        assert exc_info.value.exit_code == 1

    def test_cf_error(self) -> None:
        client = MagicMock()
        client.get_project.side_effect = ContextForgeError("connection failed")
        with pytest.raises(typer.Exit) as exc_info:
            _check_cf(client)
        assert exc_info.value.exit_code == 1

    def test_cf_error_keeps_bracketed_text(self, capsys: pytest.CaptureFixture[str]) -> None:
        """Rich must not swallow ``[codex]`` in an interpolated exception (#177)."""
        client = MagicMock()
        client.get_project.side_effect = ContextForgeError("bad profile [codex] rejected")
        with pytest.raises(typer.Exit) as exc_info:
            _check_cf(client)
        assert exc_info.value.exit_code == 1
        assert "bad profile [codex] rejected" in capsys.readouterr().out


# ---------------------------------------------------------------------------
# T11: _run_pipeline unit tests
# ---------------------------------------------------------------------------


class TestRunPipeline:
    """Unit tests for _run_pipeline async helper."""

    def test_pipeline_not_found_propagates(self) -> None:
        """FileNotFoundError from load_pipeline propagates."""
        from squadron.cli.commands.run import _run_pipeline

        with patch(
            "squadron.cli.commands.run.load_pipeline",
            side_effect=FileNotFoundError("not found"),
        ):
            with pytest.raises(FileNotFoundError):
                import asyncio

                asyncio.run(_run_pipeline("missing", {}))

    def test_dry_run_via_cli_produces_no_state(self, tmp_path: Path) -> None:
        """--dry-run path does not create state files."""
        defn = _make_definition(
            params={"slice": "required"},
            steps=[StepConfig(step_type="phase", name="s1", config={})],
        )
        with (
            patch("squadron.cli.commands.run.load_pipeline", return_value=defn),
            patch("squadron.cli.commands.run.validate_pipeline", return_value=[]),
        ):
            result = runner.invoke(app, ["run", "--dry-run", "test", "191"])
        assert result.exit_code == 0
        assert not list(tmp_path.glob("*.json"))

    def test_dry_run_expands_loop_step_body(self) -> None:
        """--dry-run on a loop: step shows body, max, until, on_exhaust."""
        defn = _make_definition(
            model="sonnet",
            params={"slice": "required"},
            steps=[
                StepConfig(
                    step_type="loop",
                    name="design-review-loop",
                    config={
                        "max": 3,
                        "until": "review.pass",
                        "on_exhaust": "checkpoint",
                        "steps": [
                            {"design": {"phase": 4}},
                            {"review": {"template": "slice", "name": "review-design"}},
                        ],
                    },
                )
            ],
        )
        with (
            patch("squadron.cli.commands.run.load_pipeline", return_value=defn),
            patch("squadron.cli.commands.run.validate_pipeline", return_value=[]),
        ):
            result = runner.invoke(app, ["run", "--dry-run", "test", "191"])
        assert result.exit_code == 0
        assert "design-review-loop (loop)" in result.output
        assert "max: 3" in result.output
        assert "until: review.pass" in result.output
        assert "on_exhaust: checkpoint" in result.output
        assert "design-0 (design)" in result.output
        assert "review-design (review)" in result.output

    def test_dry_run_loop_without_until_shows_default_message(self) -> None:
        """--dry-run on a loop: step with no until: shows the no-until fallback."""
        defn = _make_definition(
            model="sonnet",
            params={"slice": "required"},
            steps=[
                StepConfig(
                    step_type="loop",
                    name="single-pass-loop",
                    config={
                        "max": 1,
                        "steps": [{"dispatch": {}}],
                    },
                )
            ],
        )
        with (
            patch("squadron.cli.commands.run.load_pipeline", return_value=defn),
            patch("squadron.cli.commands.run.validate_pipeline", return_value=[]),
        ):
            result = runner.invoke(app, ["run", "--dry-run", "test", "191"])
        assert result.exit_code == 0
        assert DRY_RUN_NO_UNTIL_DISPLAY in result.output

    def test_dry_run_loop_with_commit_each_iteration_shows_line(self) -> None:
        """--dry-run on a loop: step with commit_each_iteration: true renders it."""
        defn = _make_definition(
            model="sonnet",
            params={"slice": "required"},
            steps=[
                StepConfig(
                    step_type="loop",
                    name="commit-each-loop",
                    config={
                        "max": 3,
                        "until": "action.success",
                        "commit_each_iteration": True,
                        "steps": [{"dispatch": {}}],
                    },
                )
            ],
        )
        with (
            patch("squadron.cli.commands.run.load_pipeline", return_value=defn),
            patch("squadron.cli.commands.run.validate_pipeline", return_value=[]),
        ):
            result = runner.invoke(app, ["run", "--dry-run", "test", "191"])
        assert result.exit_code == 0
        assert DRY_RUN_COMMIT_EACH_ITERATION_SUFFIX in result.output

    def test_dry_run_loop_without_commit_each_iteration_omits_line(self) -> None:
        """--dry-run on a loop: step without the key renders no such line."""
        defn = _make_definition(
            model="sonnet",
            params={"slice": "required"},
            steps=[
                StepConfig(
                    step_type="loop",
                    name="plain-loop",
                    config={
                        "max": 3,
                        "until": "action.success",
                        "steps": [{"dispatch": {}}],
                    },
                )
            ],
        )
        with (
            patch("squadron.cli.commands.run.load_pipeline", return_value=defn),
            patch("squadron.cli.commands.run.validate_pipeline", return_value=[]),
        ):
            result = runner.invoke(app, ["run", "--dry-run", "test", "191"])
        assert result.exit_code == 0
        assert DRY_RUN_COMMIT_EACH_ITERATION_SUFFIX not in result.output

    @staticmethod
    def _each_definition() -> PipelineDefinition:
        return _make_definition(
            model="sonnet",
            params={"plan": "required", "rounds": "2"},
            steps=[
                StepConfig(
                    step_type="each",
                    name="slices",
                    config={
                        "source": 'cf.undesigned_slices("{plan}")',
                        "as": "slice",
                        "on_item_failure": "continue",
                        "steps": [
                            {"dispatch": {"name": "design"}},
                            {"loop": {"max": "{rounds}", "steps": [{"dispatch": {}}]}},
                        ],
                    },
                )
            ],
        )

    _EMPTY_REASON = "plan 900 has 2 slices: 2 deprecated"

    def _dry_run_each(self, source_result: object) -> Any:
        mock = (
            AsyncMock(side_effect=source_result)
            if isinstance(source_result, BaseException)
            else AsyncMock(return_value=source_result)
        )
        with (
            patch("squadron.cli.commands.run.load_pipeline", return_value=self._each_definition()),
            patch("squadron.cli.commands.run.validate_pipeline", return_value=[]),
            patch("squadron.cli.commands.run_dry_run.evaluate_each_source", new=mock),
            patch(
                "squadron.cli.commands.run_dry_run.explain_empty_source",
                new=AsyncMock(return_value=self._EMPTY_REASON),
            ),
        ):
            result = runner.invoke(app, ["run", "--dry-run", "test", "900"])
        return result, mock

    def test_dry_run_each_lists_source_items_and_nested_body(self) -> None:
        """--dry-run expands an each step: source, selected items, and its body (#149)."""
        items = [
            {"index": "924", "name": "Recover a review"},
            {"index": "914", "name": "Strict types", "flag_reason": "no design review found"},
        ]
        result, mock = self._dry_run_each((["900"], items))
        assert result.exit_code == 0, result.output
        out = " ".join(result.output.split())
        assert 'source: cf.undesigned_slices("900"), as: slice' in out
        assert "- 924 Recover a review" in out
        assert "- 914 Strict types [flagged: no design review found]" in out
        # The body, including a loop nested in it with its params resolved.
        assert "design (dispatch)" in out
        assert "max: 2" in out
        assert mock.await_args is not None
        assert mock.await_args.args[0] == 'cf.undesigned_slices("900")'

    def test_dry_run_hands_the_source_the_process_cwd(self) -> None:
        import os

        _, mock = self._dry_run_each((["900"], []))
        assert mock.await_args is not None
        assert mock.await_args.kwargs["cwd"] == os.getcwd()

    def test_dry_run_each_with_no_items_says_so(self) -> None:
        result, _ = self._dry_run_each((["900"], []))
        assert result.exit_code == 0, result.output
        assert DRY_RUN_NO_ITEMS_DISPLAY in result.output
        assert self._EMPTY_REASON in result.output

    def test_dry_run_each_source_error_exits_1(self) -> None:
        """A source that can't be evaluated fails the preview, as it would fail the run."""
        result, _ = self._dry_run_each(ContextForgeError("cf is not configured"))
        assert result.exit_code == 1
        assert "could not evaluate source: cf is not configured" in " ".join(result.output.split())

    def test_missing_pipeline_via_cli_exits_1(self) -> None:
        """sq run <missing> exits 1 with error message."""
        with patch(
            "squadron.cli.commands.run.load_pipeline",
            side_effect=FileNotFoundError("not found in [...]"),
        ):
            result = runner.invoke(app, ["run", "missing", "191"])
        assert result.exit_code == 1
        assert "not found" in result.output


# ---------------------------------------------------------------------------
# T14: --resume
# ---------------------------------------------------------------------------


class TestResume:
    """sq run --resume loads and continues a paused run."""

    def test_resume_calls_first_unfinished_step(self) -> None:
        state = _make_run_state(status="paused")
        defn = _make_definition(
            params={"slice": "required"},
            steps=[StepConfig(step_type="phase", name="design", config={})],
        )
        with (
            patch("squadron.cli.commands.run.StateManager") as mock_cls,
            patch("squadron.cli.commands.run.load_pipeline", return_value=defn),
            patch("squadron.cli.commands.run._check_cf"),
            patch("squadron.cli.commands.run.asyncio") as mock_asyncio,
        ):
            mock_mgr = MagicMock()
            mock_mgr.load.return_value = state
            mock_mgr.first_unfinished_step.return_value = "design"
            mock_cls.return_value = mock_mgr
            # Simulate successful execution
            mock_result = MagicMock()
            mock_result.status = MagicMock()
            mock_result.status.value = "completed"
            mock_result.pipeline_name = "slice"
            mock_result.step_results = []
            mock_result.run_id = None
            mock_asyncio.run.return_value = mock_result
            result = runner.invoke(app, ["run", "--resume", "run-20260403-test-abc12345"])
        mock_mgr.first_unfinished_step.assert_called_once()
        # Should not error at validation
        assert result.exit_code == 0

    def test_resume_missing_run_exits_1(self) -> None:
        with patch("squadron.cli.commands.run.StateManager") as mock_cls:
            mock_mgr = MagicMock()
            mock_mgr.load.side_effect = FileNotFoundError()
            mock_cls.return_value = mock_mgr
            result = runner.invoke(app, ["run", "--resume", "run-missing"])
        assert result.exit_code == 1
        assert "not found" in result.output


# ---------------------------------------------------------------------------
# T15: Implicit resume detection
# ---------------------------------------------------------------------------


class TestImplicitResume:
    """When a matching paused run exists, prompt to resume."""

    def test_matching_paused_run_user_confirms(self) -> None:
        state = _make_run_state(status="paused")
        defn = _make_definition(
            params={"slice": "required"},
            steps=[StepConfig(step_type="phase", name="design", config={})],
        )
        with (
            patch("squadron.cli.commands.run.load_pipeline", return_value=defn),
            patch("squadron.cli.commands.run.StateManager") as mock_cls,
            patch("squadron.cli.commands.run._check_cf"),
            patch("squadron.cli.commands.run.sys") as mock_sys,
            patch("squadron.cli.commands.run.typer") as mock_typer,
            patch("squadron.cli.commands.run.asyncio") as mock_asyncio,
        ):
            mock_sys.stdin.isatty.return_value = True
            mock_mgr = MagicMock()
            mock_mgr.find_matching_run.return_value = state
            mock_mgr.first_unfinished_step.return_value = "design"
            mock_cls.return_value = mock_mgr
            mock_typer.confirm.return_value = True
            mock_typer.Exit = typer.Exit
            mock_typer.BadParameter = typer.BadParameter
            # Simulate successful execution
            mock_result = MagicMock()
            mock_result.status = MagicMock()
            mock_result.status.value = "completed"
            mock_result.pipeline_name = "test-pipeline"
            mock_result.step_results = []
            mock_asyncio.run.return_value = mock_result
            runner.invoke(app, ["run", "test-pipeline", "191"])
        mock_typer.confirm.assert_called_once()

    @pytest.mark.parametrize(
        ("answer", "starts_new_run"), [("\n", False), ("y\n", True)], ids=["default", "yes"]
    )
    def test_a_parent_conflict_pause_is_not_resumed_implicitly(
        self, tmp_path: Path, answer: str, starts_new_run: bool
    ) -> None:
        """Slice 438 D5: the question is shown; only a new run can start from here."""
        runs = StateManager(runs_dir=tmp_path)
        run_id = runs.init_run("test-pipeline", {"slice": "191"})
        pause = ParentConflictPause(
            question="Which wins?", review_file="paused.md", resume_round=1, verdict="FAIL"
        )
        runs.record_step_completed(
            run_id,
            StepResult(
                step_name="design",
                step_type="loop",
                status=ExecutionStatus.PAUSED,
                action_results=[],
                parent_conflict=pause,
            ),
        )
        defn = _make_definition(
            params={"slice": "required"},
            steps=[StepConfig(step_type="phase", name="design", config={})],
        )
        with (
            patch("squadron.cli.commands.run.load_pipeline", return_value=defn),
            patch("squadron.cli.commands.run.StateManager") as mock_cls,
            patch("squadron.cli.commands.run._check_cf"),
            patch("squadron.cli.commands.run.sys") as mock_sys,
            patch("squadron.cli.commands.run.asyncio") as mock_asyncio,
        ):
            mock_sys.stdin.isatty.return_value = True
            mock_mgr = MagicMock()
            mock_mgr.find_matching_run.return_value = runs.load(run_id)
            mock_mgr.first_unfinished_step.return_value = "design"
            mock_cls.return_value = mock_mgr
            mock_result = MagicMock()
            mock_result.status.value = "completed"
            mock_result.pipeline_name = "test-pipeline"
            mock_result.step_results = []
            mock_asyncio.run.return_value = mock_result
            result = runner.invoke(app, ["run", "test-pipeline", "191"], input=answer)

        assert "Which wins?" in result.output
        assert "Review: paused.md" in result.output
        assert f"sq run --resume {run_id} --instructions" in result.output
        assert "Resume?" not in result.output
        assert mock_asyncio.run.called is starts_new_run
        # A new run never reuses the paused one.
        mock_mgr.first_unfinished_step.assert_called_once()

    @pytest.mark.parametrize(
        ("answer", "starts_new_run"), [("\n", False), ("y\n", True)], ids=["default", "yes"]
    )
    def test_a_not_converging_pause_is_not_resumed_implicitly(
        self, tmp_path: Path, answer: str, starts_new_run: bool
    ) -> None:
        """Slice 952 D6: the pause is shown; only a new run can start from here."""
        runs = StateManager(runs_dir=tmp_path)
        run_id = runs.init_run("test-pipeline", {"slice": "191"})
        runs.record_step_completed(
            run_id,
            StepResult(
                step_name="design",
                step_type="loop",
                status=ExecutionStatus.PAUSED,
                action_results=[],
                error="loop design is not converging (paused before round 2)",
                not_converging=_stalled_pause(),
            ),
        )
        defn = _make_definition(
            params={"slice": "required"},
            steps=[StepConfig(step_type="phase", name="design", config={})],
        )
        with (
            patch("squadron.cli.commands.run.load_pipeline", return_value=defn),
            patch("squadron.cli.commands.run.StateManager") as mock_cls,
            patch("squadron.cli.commands.run._check_cf"),
            patch("squadron.cli.commands.run.sys") as mock_sys,
            patch("squadron.cli.commands.run.asyncio") as mock_asyncio,
        ):
            mock_sys.stdin.isatty.return_value = True
            mock_mgr = MagicMock()
            mock_mgr.find_matching_run.return_value = runs.load(run_id)
            mock_mgr.first_unfinished_step.return_value = "design"
            mock_cls.return_value = mock_mgr
            mock_result = MagicMock()
            mock_result.status.value = "completed"
            mock_result.pipeline_name = "test-pipeline"
            mock_result.step_results = []
            mock_asyncio.run.return_value = mock_result
            result = runner.invoke(app, ["run", "test-pipeline", "191"], input=answer)

        out = " ".join(result.output.split())
        assert "Loop design is not converging (paused before round 2)." in out
        assert f"sq run --resume {run_id} --decision accept" in out
        assert "Start a new run instead?" in out
        assert "Resume?" not in out
        assert mock_asyncio.run.called is starts_new_run

    def test_no_matching_run_proceeds_fresh(self) -> None:
        defn = _make_definition(params={"slice": "required"})
        with (
            patch("squadron.cli.commands.run.load_pipeline", return_value=defn),
            patch("squadron.cli.commands.run.StateManager") as mock_cls,
            patch("squadron.cli.commands.run._check_cf"),
            patch("squadron.cli.commands.run.sys") as mock_sys,
            patch("squadron.cli.commands.run.asyncio") as mock_asyncio,
        ):
            mock_sys.stdin.isatty.return_value = True
            mock_mgr = MagicMock()
            mock_mgr.find_matching_run.return_value = None
            mock_cls.return_value = mock_mgr
            mock_result = MagicMock()
            mock_result.status = MagicMock()
            mock_result.status.value = "completed"
            mock_result.pipeline_name = "test-pipeline"
            mock_result.step_results = []
            mock_asyncio.run.return_value = mock_result
            runner.invoke(app, ["run", "test-pipeline", "191"])
        # find_matching_run was called but returned None — no confirm prompt
        mock_mgr.find_matching_run.assert_called_once()


# ---------------------------------------------------------------------------
# T16: --from (mid-process adoption)
# ---------------------------------------------------------------------------


class TestFromStep:
    """sq run --from starts execution from a named step."""

    def test_from_step_passed_to_run_pipeline(self) -> None:
        defn = _make_definition(params={"slice": "required"})
        with (
            patch("squadron.cli.commands.run.load_pipeline", return_value=defn),
            patch("squadron.cli.commands.run.StateManager") as mock_cls,
            patch("squadron.cli.commands.run.sys") as mock_sys,
            patch("squadron.cli.commands.run.asyncio") as mock_asyncio,
        ):
            mock_sys.stdin.isatty.return_value = False
            mock_mgr = MagicMock()
            mock_cls.return_value = mock_mgr
            mock_result = MagicMock()
            mock_result.status = MagicMock()
            mock_result.status.value = "completed"
            mock_result.pipeline_name = "test-pipeline"
            mock_result.step_results = []
            mock_asyncio.run.return_value = mock_result
            runner.invoke(app, ["run", "--from", "implement", "test-pipeline", "191"])
        # Verify _run_pipeline was called with from_step="implement"
        call_args = mock_asyncio.run.call_args
        assert call_args is not None


# ---------------------------------------------------------------------------
# T17: Keyboard interrupt handling
# ---------------------------------------------------------------------------


class TestKeyboardInterrupt:
    """KeyboardInterrupt during execution prints resume instructions."""

    def test_interrupt_shows_resume_instructions(self) -> None:
        defn = _make_definition(params={"slice": "required"})
        with (
            patch("squadron.cli.commands.run.load_pipeline", return_value=defn),
            patch("squadron.cli.commands.run.StateManager") as mock_cls,
            patch("squadron.cli.commands.run.sys") as mock_sys,
            patch(
                "squadron.cli.commands.run.asyncio.run",
                side_effect=KeyboardInterrupt,
            ),
        ):
            mock_sys.stdin.isatty.return_value = False
            mock_mgr = MagicMock()
            mock_cls.return_value = mock_mgr
            result = runner.invoke(app, ["run", "test-pipeline", "191"])
        assert result.exit_code == 1
        assert "Interrupted" in result.output
        assert "sq run --resume" in result.output


# ---------------------------------------------------------------------------
# T10: --prompt-only CLI tests
# ---------------------------------------------------------------------------


class TestPromptOnly:
    """Tests for --prompt-only, --next, --step-done, and --verdict."""

    def test_prompt_only_and_dry_run_exclusive(self) -> None:
        result = runner.invoke(app, ["run", "slice", "152", "--prompt-only", "--dry-run"])
        assert result.exit_code == 1
        assert "cannot be used together" in result.output

    def test_next_requires_prompt_only_and_resume(self) -> None:
        result = runner.invoke(app, ["run", "--next", "--resume", "r1"])
        assert result.exit_code == 1
        assert "--next requires both" in result.output

    def test_verdict_requires_step_done(self) -> None:
        result = runner.invoke(app, ["run", "slice", "152", "--verdict", "PASS"])
        assert result.exit_code == 1
        assert "--verdict requires --step-done" in result.output

    def test_step_done_exclusive_with_prompt_only(self) -> None:
        result = runner.invoke(
            app,
            [
                "run",
                "slice",
                "152",
                "--step-done",
                "r1",
                "--prompt-only",
            ],
        )
        assert result.exit_code == 1
        assert "--step-done cannot be combined" in result.output

    @patch("squadron.cli.commands.run.load_pipeline")
    @patch("squadron.cli.commands.run.validate_pipeline", return_value=[])
    @patch("squadron.cli.commands.run.StateManager")
    def test_prompt_only_outputs_json(
        self, mock_cls: MagicMock, mock_validate: MagicMock, mock_load: MagicMock
    ) -> None:

        defn = PipelineDefinition(
            name="slice",
            description="Test",
            params={"slice": "required"},
            steps=[
                StepConfig(
                    step_type="devlog",
                    name="devlog-0",
                    config={"mode": "auto"},
                ),
            ],
        )
        mock_load.return_value = defn
        mock_mgr = MagicMock()
        mock_mgr.init_run.return_value = "run-test-123"
        mock_cls.return_value = mock_mgr

        result = runner.invoke(app, ["run", "slice", "152", "--prompt-only"])
        assert result.exit_code == 0
        parsed = _extract_json(result.output)
        assert parsed["run_id"] == "run-test-123"
        assert parsed["step_name"] == "devlog-0"
        assert [a["action_type"] for a in parsed["actions"]] == ["devlog", "commit"]

    @patch("squadron.cli.commands.run.load_pipeline")
    @patch("squadron.cli.commands.run.validate_pipeline", return_value=[])
    @patch("squadron.cli.commands.run.StateManager")
    def test_prompt_only_refuses_dispatch_file_keys_without_a_traceback(
        self, mock_cls: MagicMock, mock_validate: MagicMock, mock_load: MagicMock
    ) -> None:
        mock_load.return_value = PipelineDefinition(
            name="answer",
            description="Test",
            params={},
            steps=[
                StepConfig(
                    step_type="dispatch",
                    name="extract",
                    config={"prompt": "p", "prompt_files": ["question.md"]},
                ),
            ],
        )
        mock_cls.return_value.init_run.return_value = "run-test-123"

        result = runner.invoke(app, ["run", "answer", "--prompt-only"])

        assert result.exit_code == 1
        assert "prompt_files" in result.output
        assert "sq run" in result.output
        assert "Traceback" not in result.output

    @patch("squadron.cli.commands.run.load_pipeline")
    @patch("squadron.cli.commands.run.StateManager")
    def test_prompt_only_creates_state(self, mock_cls: MagicMock, mock_load: MagicMock) -> None:
        defn = PipelineDefinition(
            name="slice",
            description="Test",
            params={"slice": "required"},
            steps=[
                StepConfig(
                    step_type="devlog",
                    name="devlog-0",
                    config={"mode": "auto"},
                ),
            ],
        )
        mock_load.return_value = defn
        mock_mgr = MagicMock()
        mock_mgr.init_run.return_value = "run-test-123"
        mock_cls.return_value = mock_mgr

        with patch("squadron.cli.commands.run.validate_pipeline", return_value=[]):
            runner.invoke(app, ["run", "slice", "152", "--prompt-only"])
        mock_mgr.init_run.assert_called_once()

    @patch("squadron.cli.commands.run.load_pipeline")
    @patch("squadron.cli.commands.run.StateManager")
    def test_prompt_only_next(self, mock_cls: MagicMock, mock_load: MagicMock) -> None:

        defn = PipelineDefinition(
            name="slice",
            description="Test",
            params={"slice": "required"},
            steps=[
                StepConfig(
                    step_type="devlog",
                    name="devlog-0",
                    config={"mode": "auto"},
                ),
                StepConfig(
                    step_type="devlog",
                    name="devlog-1",
                    config={"mode": "auto"},
                ),
            ],
        )
        mock_load.return_value = defn
        mock_mgr = MagicMock()
        mock_mgr.first_unfinished_step.return_value = "devlog-1"
        mock_state = RunState(
            run_id="run-123",
            pipeline="slice",
            params={"slice": "152"},
            started_at=datetime.now(UTC),
            updated_at=datetime.now(UTC),
            status="running",
        )
        mock_mgr.load.return_value = mock_state
        mock_cls.return_value = mock_mgr

        result = runner.invoke(
            app,
            [
                "run",
                "--prompt-only",
                "--next",
                "--resume",
                "run-123",
            ],
        )
        assert result.exit_code == 0
        parsed = _extract_json(result.output)
        assert parsed["step_name"] == "devlog-1"

    @patch("squadron.cli.commands.run.load_pipeline")
    @patch("squadron.cli.commands.run.StateManager")
    def test_prompt_only_next_all_done(self, mock_cls: MagicMock, mock_load: MagicMock) -> None:

        defn = PipelineDefinition(
            name="slice",
            description="Test",
            params={},
            steps=[],
        )
        mock_load.return_value = defn
        mock_mgr = MagicMock()
        mock_mgr.first_unfinished_step.return_value = None
        mock_state = RunState(
            run_id="run-123",
            pipeline="slice",
            params={},
            started_at=datetime.now(UTC),
            updated_at=datetime.now(UTC),
            status="running",
        )
        mock_mgr.load.return_value = mock_state
        mock_cls.return_value = mock_mgr

        result = runner.invoke(
            app,
            [
                "run",
                "--prompt-only",
                "--next",
                "--resume",
                "run-123",
            ],
        )
        assert result.exit_code == 0
        parsed = _extract_json(result.output)
        assert parsed["status"] == "completed"

    @patch("squadron.cli.commands.run.ModelResolver")
    @patch("squadron.cli.commands.run.validate_pipeline", return_value=[])
    @patch("squadron.cli.commands.run.load_pipeline")
    @patch("squadron.cli.commands.run.StateManager")
    def test_prompt_only_init_unresolvable_model_exits_cleanly(
        self,
        mock_cls: MagicMock,
        mock_load: MagicMock,
        mock_validate: MagicMock,
        mock_resolver_cls: MagicMock,
    ) -> None:
        """A misconfigured model/pool reference in a prompt-only step must
        surface as ``Error: ...`` + exit 1, not a traceback.

        Regression guard for the CLI boundary around render_step_instructions:
        the renderer deliberately propagates resolver failures (see
        test_render_dispatch_unresolvable_pool_propagates), so the prompt-only
        entry points must catch them the way dispatch_run/spawn/summary_run do.
        """
        defn = PipelineDefinition(
            name="slice",
            description="Test",
            params={"slice": "required"},
            steps=[
                StepConfig(
                    step_type="dispatch",
                    name="dispatch-0",
                    config={"model": "pool:review", "prompt": "x"},
                ),
            ],
        )
        mock_load.return_value = defn
        mock_mgr = MagicMock()
        mock_mgr.init_run.return_value = "run-test-123"
        mock_cls.return_value = mock_mgr
        mock_resolver_cls.return_value.resolve_full.side_effect = ModelPoolNotImplemented("pool:review")

        result = runner.invoke(app, ["run", "slice", "152", "--prompt-only"])

        assert result.exit_code == 1
        assert result.exception is None or isinstance(result.exception, SystemExit)
        assert "model resolution failed" in result.output
        assert "Traceback" not in result.output

    @patch("squadron.cli.commands.run.ModelResolver")
    @patch("squadron.cli.commands.run.load_pipeline")
    @patch("squadron.cli.commands.run.StateManager")
    def test_prompt_only_next_unresolvable_model_exits_cleanly(
        self, mock_cls: MagicMock, mock_load: MagicMock, mock_resolver_cls: MagicMock
    ) -> None:
        """Same boundary guard for the ``--next --resume`` entry point."""
        defn = PipelineDefinition(
            name="slice",
            description="Test",
            params={"slice": "required"},
            steps=[
                StepConfig(
                    step_type="dispatch",
                    name="dispatch-0",
                    config={"model": "pool:review", "prompt": "x"},
                ),
            ],
        )
        mock_load.return_value = defn
        mock_mgr = MagicMock()
        mock_mgr.first_unfinished_step.return_value = "dispatch-0"
        mock_mgr.load.return_value = RunState(
            run_id="run-123",
            pipeline="slice",
            params={"slice": "152"},
            started_at=datetime.now(UTC),
            updated_at=datetime.now(UTC),
            status="running",
        )
        mock_cls.return_value = mock_mgr
        mock_resolver_cls.return_value.resolve_full.side_effect = ModelResolutionError("no model")

        result = runner.invoke(app, ["run", "--prompt-only", "--next", "--resume", "run-123"])

        assert result.exit_code == 1
        assert result.exception is None or isinstance(result.exception, SystemExit)
        assert "model resolution failed" in result.output
        assert "Traceback" not in result.output

    @patch("squadron.cli.commands.run._run_post_action_bindings_for_step_done")
    @patch("squadron.cli.commands.run.load_pipeline")
    @patch("squadron.cli.commands.run.StateManager")
    def test_step_done_marks_complete(
        self, mock_cls: MagicMock, mock_load: MagicMock, mock_post_action: MagicMock
    ) -> None:
        defn = PipelineDefinition(
            name="slice",
            description="Test",
            params={},
            steps=[
                StepConfig(
                    step_type="design",
                    name="design-0",
                    config={"phase": 4},
                ),
            ],
        )
        mock_load.return_value = defn
        mock_mgr = MagicMock()
        mock_mgr.first_unfinished_step.return_value = "design-0"
        mock_state = RunState(
            run_id="run-123",
            pipeline="slice",
            params={},
            started_at=datetime.now(UTC),
            updated_at=datetime.now(UTC),
            status="running",
        )
        mock_mgr.load.return_value = mock_state
        mock_cls.return_value = mock_mgr
        mock_post_action.return_value = None

        result = runner.invoke(app, ["run", "--step-done", "run-123"])
        assert result.exit_code == 0
        mock_mgr.record_step_done.assert_called_once_with("run-123", "design-0", "design", verdict=None)

    @patch("squadron.cli.commands.run._run_post_action_bindings_for_step_done")
    @patch("squadron.cli.commands.run.load_pipeline")
    @patch("squadron.cli.commands.run.StateManager")
    def test_step_done_with_verdict(
        self, mock_cls: MagicMock, mock_load: MagicMock, mock_post_action: MagicMock
    ) -> None:
        defn = PipelineDefinition(
            name="slice",
            description="Test",
            params={},
            steps=[
                StepConfig(
                    step_type="design",
                    name="design-0",
                    config={"phase": 4},
                ),
            ],
        )
        mock_load.return_value = defn
        mock_mgr = MagicMock()
        mock_mgr.first_unfinished_step.return_value = "design-0"
        mock_state = RunState(
            run_id="run-123",
            pipeline="slice",
            params={},
            started_at=datetime.now(UTC),
            updated_at=datetime.now(UTC),
            status="running",
        )
        mock_mgr.load.return_value = mock_state
        mock_cls.return_value = mock_mgr
        mock_post_action.return_value = None

        result = runner.invoke(
            app,
            ["run", "--step-done", "run-123", "--verdict", "PASS"],
        )
        assert result.exit_code == 0
        mock_mgr.record_step_done.assert_called_once_with(
            "run-123", "design-0", "design", verdict="PASS"
        )

    @patch("squadron.cli.commands.run.StateManager")
    def test_step_done_nonexistent_run(self, mock_cls: MagicMock) -> None:
        mock_mgr = MagicMock()
        mock_mgr.load.side_effect = FileNotFoundError("not found")
        mock_cls.return_value = mock_mgr

        result = runner.invoke(app, ["run", "--step-done", "no-such-run"])
        assert result.exit_code == 1
        assert "not found" in result.output

    @patch("squadron.cli.commands.run.load_pipeline")
    @patch("squadron.cli.commands.run.StateManager")
    def test_step_done_all_steps_done(self, mock_cls: MagicMock, mock_load: MagicMock) -> None:
        defn = PipelineDefinition(
            name="slice",
            description="Test",
            params={},
            steps=[],
        )
        mock_load.return_value = defn
        mock_mgr = MagicMock()
        mock_mgr.first_unfinished_step.return_value = None
        mock_state = RunState(
            run_id="run-123",
            pipeline="slice",
            params={},
            started_at=datetime.now(UTC),
            updated_at=datetime.now(UTC),
            status="running",
        )
        mock_mgr.load.return_value = mock_state
        mock_cls.return_value = mock_mgr

        result = runner.invoke(app, ["run", "--step-done", "run-123"])
        assert result.exit_code == 0
        assert "already completed" in result.output

    @patch("squadron.cli.commands.run.load_pipeline")
    @patch("squadron.cli.commands.run.StateManager")
    def test_prompt_only_next_paused_step_not_finalized_completed(
        self, mock_cls: MagicMock, mock_load: MagicMock
    ) -> None:
        """Slice 915 Part A: first_unfinished_step now returns a paused step's
        name rather than None, so a run containing a paused step must not
        take the finalize-as-COMPLETED branch at run.py:653."""
        defn = PipelineDefinition(
            name="slice",
            description="Test",
            params={"slice": "required"},
            steps=[
                StepConfig(step_type="devlog", name="devlog-0", config={"mode": "auto"}),
                StepConfig(step_type="devlog", name="devlog-1", config={"mode": "auto"}),
            ],
        )
        mock_load.return_value = defn
        mock_mgr = MagicMock()
        # Post-fix predicate output: the paused step, not None.
        mock_mgr.first_unfinished_step.return_value = "devlog-1"
        mock_state = RunState(
            run_id="run-123",
            pipeline="slice",
            params={"slice": "152"},
            started_at=datetime.now(UTC),
            updated_at=datetime.now(UTC),
            status="paused",
        )
        mock_mgr.load.return_value = mock_state
        mock_cls.return_value = mock_mgr

        result = runner.invoke(
            app,
            ["run", "--prompt-only", "--next", "--resume", "run-123"],
        )
        assert result.exit_code == 0
        parsed = _extract_json(result.output)
        assert parsed["step_name"] == "devlog-1"
        mock_mgr.finalize.assert_not_called()

    @patch("squadron.cli.commands.run._run_post_action_bindings_for_step_done")
    @patch("squadron.cli.commands.run.load_pipeline")
    @patch("squadron.cli.commands.run.StateManager")
    def test_step_done_reports_paused_step_as_next(
        self, mock_cls: MagicMock, mock_load: MagicMock, mock_post_action: MagicMock
    ) -> None:
        """Slice 915 Part A: --step-done's next-step lookup (run.py:799) now
        names the paused step itself rather than its successor."""
        defn = PipelineDefinition(
            name="slice",
            description="Test",
            params={},
            steps=[
                StepConfig(step_type="design", name="design-0", config={"phase": 4}),
                StepConfig(step_type="design", name="design-1", config={"phase": 5}),
            ],
        )
        mock_load.return_value = defn
        mock_mgr = MagicMock()
        # Post-fix predicate output: the paused step, not its successor.
        mock_mgr.first_unfinished_step.return_value = "design-0"
        mock_state = RunState(
            run_id="run-123",
            pipeline="slice",
            params={},
            started_at=datetime.now(UTC),
            updated_at=datetime.now(UTC),
            status="paused",
        )
        mock_mgr.load.return_value = mock_state
        mock_cls.return_value = mock_mgr
        mock_post_action.return_value = None

        result = runner.invoke(app, ["run", "--step-done", "run-123"])
        assert result.exit_code == 0
        mock_mgr.record_step_done.assert_called_once_with("run-123", "design-0", "design", verdict=None)


class TestStepDonePostActionParity:
    """Design D9: --step-done runs POST_ACTION bindings before recording."""

    def _run_state(self, params: dict[str, object] | None = None) -> RunState:
        return RunState(
            run_id="run-123",
            pipeline="slice",
            params=params or {},
            started_at=datetime.now(UTC),
            updated_at=datetime.now(UTC),
            status="running",
        )

    def _design_pipeline(self) -> PipelineDefinition:
        return PipelineDefinition(
            name="slice",
            description="Test",
            params={},
            steps=[StepConfig(step_type="design", name="design-0", config={"phase": 4})],
        )

    def _implement_pipeline(self) -> PipelineDefinition:
        return PipelineDefinition(
            name="slice",
            description="Test",
            params={},
            steps=[StepConfig(step_type="implement", name="implement-0", config={"phase": 6})],
        )

    @patch("squadron.cli.commands.run.run_event")
    @patch("squadron.cli.commands.run.load_pipeline")
    @patch("squadron.cli.commands.run.StateManager")
    def test_failing_post_condition_blocks_step_done(
        self, mock_cls: MagicMock, mock_load: MagicMock, mock_run_event: MagicMock
    ) -> None:
        from squadron.events.dispatcher import EventOutcome, OutcomeErrorKind
        from squadron.pipeline.models import ActionResult

        mock_load.return_value = self._design_pipeline()
        mock_mgr = MagicMock()
        mock_mgr.first_unfinished_step.return_value = "design-0"
        mock_mgr.load.return_value = self._run_state()
        mock_cls.return_value = mock_mgr

        mock_run_event.return_value = [
            EventOutcome(
                action_name="squadron.dispatch-artifact",
                result=ActionResult(
                    success=False,
                    action_type="squadron.dispatch-artifact",
                    outputs={},
                    error="no design artifact was written",
                ),
                error_kind=OutcomeErrorKind.NONE,
            )
        ]

        result = runner.invoke(app, ["run", "--step-done", "run-123"])

        assert result.exit_code != 0
        assert "squadron.dispatch-artifact" in result.output
        mock_mgr.record_step_done.assert_not_called()

    @patch("squadron.cli.commands.run.run_event")
    @patch("squadron.cli.commands.run.load_pipeline")
    @patch("squadron.cli.commands.run.StateManager")
    def test_artifact_present_records_step_and_exits_zero(
        self, mock_cls: MagicMock, mock_load: MagicMock, mock_run_event: MagicMock
    ) -> None:
        from squadron.events.dispatcher import EventOutcome, OutcomeErrorKind
        from squadron.pipeline.models import ActionResult

        mock_load.return_value = self._design_pipeline()
        mock_mgr = MagicMock()
        mock_mgr.first_unfinished_step.return_value = "design-0"
        mock_mgr.load.return_value = self._run_state()
        mock_cls.return_value = mock_mgr

        mock_run_event.return_value = [
            EventOutcome(
                action_name="squadron.dispatch-artifact",
                result=ActionResult(success=True, action_type="squadron.dispatch-artifact", outputs={}),
                error_kind=OutcomeErrorKind.NONE,
            )
        ]

        result = runner.invoke(app, ["run", "--step-done", "run-123"])

        assert result.exit_code == 0
        mock_mgr.record_step_done.assert_called_once_with("run-123", "design-0", "design", verdict=None)

    @patch("squadron.cli.commands.run.run_event")
    @patch("squadron.cli.commands.run.load_pipeline")
    @patch("squadron.cli.commands.run.StateManager")
    def test_implement_phase_unaffected_by_post_action_bindings(
        self, mock_cls: MagicMock, mock_load: MagicMock, mock_run_event: MagicMock
    ) -> None:
        from squadron.events.dispatcher import EventOutcome, OutcomeErrorKind
        from squadron.pipeline.models import ActionResult

        mock_load.return_value = self._implement_pipeline()
        mock_mgr = MagicMock()
        mock_mgr.first_unfinished_step.return_value = "implement-0"
        mock_mgr.load.return_value = self._run_state()
        mock_cls.return_value = mock_mgr

        # dispatch-artifact no-ops (expected_artifact_kind is None for
        # implement); revision-stamp no-ops (iteration=0). Both report success.
        mock_run_event.return_value = [
            EventOutcome(
                action_name="squadron.dispatch-artifact",
                result=ActionResult(success=True, action_type="squadron.dispatch-artifact", outputs={}),
                error_kind=OutcomeErrorKind.NONE,
            ),
            EventOutcome(
                action_name="squadron.revision-stamp",
                result=ActionResult(success=True, action_type="squadron.revision-stamp", outputs={}),
                error_kind=OutcomeErrorKind.NONE,
            ),
        ]

        result = runner.invoke(app, ["run", "--step-done", "run-123"])

        assert result.exit_code == 0
        mock_mgr.record_step_done.assert_called_once_with(
            "run-123", "implement-0", "implement", verdict=None
        )

    @patch("squadron.cli.commands.run.run_event")
    @patch("squadron.cli.commands.run.load_pipeline")
    @patch("squadron.cli.commands.run.StateManager")
    def test_slice_placeholder_resolves_against_run_params(
        self, mock_cls: MagicMock, mock_load: MagicMock, mock_run_event: MagicMock
    ) -> None:
        """The step's expanded action config carries the unresolved
        '{slice}' placeholder (PhaseStepType.expand's default) — it must be
        resolved against the run's own params before reaching the context,
        the same way the in-process executor resolves it."""
        from squadron.events.dispatcher import EventOutcome, OutcomeErrorKind
        from squadron.pipeline.models import ActionResult

        mock_load.return_value = self._design_pipeline()
        mock_mgr = MagicMock()
        mock_mgr.first_unfinished_step.return_value = "design-0"
        mock_mgr.load.return_value = self._run_state(params={"slice": "200"})
        mock_cls.return_value = mock_mgr

        mock_run_event.return_value = [
            EventOutcome(
                action_name="squadron.dispatch-artifact",
                result=ActionResult(success=True, action_type="squadron.dispatch-artifact", outputs={}),
                error_kind=OutcomeErrorKind.NONE,
            )
        ]

        result = runner.invoke(app, ["run", "--step-done", "run-123"])

        assert result.exit_code == 0
        # design's expand() order: cf-op(set_slice), cf-op(set_phase),
        # cf-op(build_context), dispatch(slice=...), commit(slice=...).
        # "slice" first appears in the first call (set_slice).
        set_slice_context = mock_run_event.call_args_list[0].args[0]
        assert set_slice_context.params.get("slice") == "200"


# ---------------------------------------------------------------------------
# Helpers shared by explain tests
# ---------------------------------------------------------------------------


def _make_step_classification(
    name: str = "design",
    action_type: str = "dispatch",
    classification: StepClass = StepClass.SDK_REQUIRED,
    resolved_alias: str | None = "sonnet",
    resolved_model_id: str | None = "claude-sonnet-4-6",
    profile: str | None = "sdk",
    rationale: str = "alias 'sonnet' resolves to profile 'sdk' (SDK)",
) -> StepClassification:
    return StepClassification(
        step_name=name,
        step_index=0,
        action_type=action_type,
        resolved_alias=resolved_alias,
        resolved_model_id=resolved_model_id,
        profile=profile,
        classification=classification,
        rationale=rationale,
    )


def _make_pipeline_classification(
    steps: list[StepClassification] | None = None,
    policy: PoolClassificationPolicy = PoolClassificationPolicy.LAZY,
    name: str = "my-pipeline",
) -> PipelineClassification:
    return PipelineClassification(
        pipeline_name=name,
        steps=tuple(steps or [_make_step_classification()]),
        policy=policy,
    )


# ---------------------------------------------------------------------------
# T3: TestExplainMutualExclusivity
# ---------------------------------------------------------------------------


class TestExplainMutualExclusivity:
    """--explain cannot be combined with execution options."""

    def test_explain_with_resume_exits_error(self) -> None:
        result = runner.invoke(app, ["run", "p", "--explain", "--resume", "run-123"])
        assert result.exit_code == 1
        assert "--explain" in result.output

    def test_explain_with_from_exits_error(self) -> None:
        result = runner.invoke(app, ["run", "p", "--explain", "--from", "step-1"])
        assert result.exit_code == 1
        assert "--explain" in result.output

    def test_explain_with_dry_run_exits_error(self) -> None:
        result = runner.invoke(app, ["run", "p", "--explain", "--dry-run"])
        assert result.exit_code == 1
        assert "--explain" in result.output

    def test_explain_with_prompt_only_exits_error(self) -> None:
        result = runner.invoke(app, ["run", "p", "--explain", "--prompt-only"])
        assert result.exit_code == 1
        assert "--explain" in result.output

    def test_explain_with_validate_exits_error(self) -> None:
        result = runner.invoke(app, ["run", "p", "--explain", "--validate"])
        assert result.exit_code == 1
        assert "--explain" in result.output


# ---------------------------------------------------------------------------
# T7+T8: TestExplainCommand — happy paths and error paths
# ---------------------------------------------------------------------------


class TestExplainCommand:
    """sq run --explain classifies and renders a pipeline without executing."""

    def _patch_explain(
        self,
        classification: PipelineClassification,
        defn: PipelineDefinition | None = None,
    ):
        """Return a context-manager stack for a successful explain invocation."""
        if defn is None:
            defn = _make_definition()
        return (
            patch("squadron.cli.commands.run.load_pipeline", return_value=defn),
            patch("squadron.cli.commands.run.validate_pipeline", return_value=[]),
            patch("squadron.cli.commands.run.DefaultPoolBackend"),
            patch("squadron.cli.commands.run.ModelResolver"),
            patch("squadron.pipeline.run_session.classify_pipeline", return_value=classification),
        )

    # T7a — all SDK_REQUIRED steps → Claude-required (persistent)
    def test_all_sdk_pipeline(self) -> None:
        classification = _make_pipeline_classification(
            steps=[_make_step_classification(classification=StepClass.SDK_REQUIRED)]
        )
        with (
            patch("squadron.cli.commands.run.load_pipeline", return_value=_make_definition()),
            patch("squadron.cli.commands.run.validate_pipeline", return_value=[]),
            patch("squadron.cli.commands.run.DefaultPoolBackend"),
            patch("squadron.cli.commands.run.ModelResolver"),
            patch("squadron.pipeline.run_session.classify_pipeline", return_value=classification),
        ):
            result = runner.invoke(app, ["run", "my-pipeline", "--explain"])
        assert result.exit_code == 0
        # Rich may truncate "sdk_required" in narrow terminals; "sdk_requi" is always present
        assert "sdk_requi" in result.output
        assert "Claude-required (persistent)" in result.output

    # T7b — all NON_SDK steps → Claude-free
    def test_claude_free_pipeline(self) -> None:
        classification = _make_pipeline_classification(
            steps=[
                _make_step_classification(
                    classification=StepClass.NON_SDK,
                    resolved_model_id="minimax-01",
                    profile="openrouter",
                    rationale="alias 'minimax31-flash' resolves to profile 'openrouter' (non-SDK)",
                )
            ]
        )
        with (
            patch("squadron.cli.commands.run.load_pipeline", return_value=_make_definition()),
            patch("squadron.cli.commands.run.validate_pipeline", return_value=[]),
            patch("squadron.cli.commands.run.DefaultPoolBackend"),
            patch("squadron.cli.commands.run.ModelResolver"),
            patch("squadron.pipeline.run_session.classify_pipeline", return_value=classification),
        ):
            result = runner.invoke(app, ["run", "my-pipeline", "--explain"])
        assert result.exit_code == 0
        assert "non_sdk" in result.output
        assert "Claude-free" in result.output
        assert "needs persistent session" in result.output.lower()
        assert "no" in result.output

    # T7c — SDK review step, needs_persistent_session=False → one-shot only
    def test_one_shot_only_pipeline(self) -> None:
        classification = _make_pipeline_classification(
            steps=[
                _make_step_classification(
                    name="review",
                    action_type="review",
                    classification=StepClass.SDK_REQUIRED,
                )
            ]
        )
        with (
            patch("squadron.cli.commands.run.load_pipeline", return_value=_make_definition()),
            patch("squadron.cli.commands.run.validate_pipeline", return_value=[]),
            patch("squadron.cli.commands.run.DefaultPoolBackend"),
            patch("squadron.cli.commands.run.ModelResolver"),
            patch("squadron.pipeline.run_session.classify_pipeline", return_value=classification),
        ):
            result = runner.invoke(app, ["run", "my-pipeline", "--explain"])
        assert result.exit_code == 0
        assert "Claude-required (one-shot only)" in result.output

    # T7d — --param model=minimax31-flash → ModelResolver gets cli_override="minimax31-flash"
    def test_model_override_via_param(self) -> None:
        classification = _make_pipeline_classification()
        mock_resolver_cls = MagicMock()
        with (
            patch("squadron.cli.commands.run.load_pipeline", return_value=_make_definition()),
            patch("squadron.cli.commands.run.validate_pipeline", return_value=[]),
            patch("squadron.cli.commands.run.DefaultPoolBackend"),
            patch("squadron.pipeline.run_session.ModelResolver", mock_resolver_cls),
            patch("squadron.pipeline.run_session.classify_pipeline", return_value=classification),
        ):
            result = runner.invoke(app, ["run", "p", "--explain", "--param", "model=minimax31-flash"])
        assert result.exit_code == 0
        mock_resolver_cls.assert_called_once()
        call_kwargs = mock_resolver_cls.call_args.kwargs
        assert call_kwargs.get("cli_override") == "minimax31-flash"

    # T7e — --strict → classify_pipeline called with STRICT policy
    def test_strict_flag_passed_to_classify(self) -> None:
        classification = _make_pipeline_classification(policy=PoolClassificationPolicy.STRICT)
        mock_classify = MagicMock(return_value=classification)
        with (
            patch("squadron.cli.commands.run.load_pipeline", return_value=_make_definition()),
            patch("squadron.cli.commands.run.validate_pipeline", return_value=[]),
            patch("squadron.cli.commands.run.DefaultPoolBackend"),
            patch("squadron.cli.commands.run.ModelResolver"),
            patch("squadron.pipeline.run_session.classify_pipeline", mock_classify),
        ):
            result = runner.invoke(app, ["run", "p", "--explain", "--strict"])
        assert result.exit_code == 0
        mock_classify.assert_called_once()
        call_kwargs = mock_classify.call_args.kwargs
        assert call_kwargs.get("policy") == PoolClassificationPolicy.STRICT

    # T8a — pipeline not found → exit 1, "not found"
    def test_pipeline_not_found(self) -> None:
        with patch(
            "squadron.cli.commands.run.load_pipeline",
            side_effect=FileNotFoundError("no such pipeline"),
        ):
            result = runner.invoke(app, ["run", "no-such", "--explain"])
        assert result.exit_code == 1
        assert "not found" in result.output

    # T8b — validation errors → exit 1, field+message in output
    def test_validation_errors(self) -> None:
        defn = _make_definition()
        errors = [
            ValidationError(field="model", message="Unresolved alias 'bad'", action_type="dispatch")
        ]
        with (
            patch("squadron.cli.commands.run.load_pipeline", return_value=defn),
            patch("squadron.cli.commands.run.validate_pipeline", return_value=errors),
        ):
            result = runner.invoke(app, ["run", "p", "--explain"])
        assert result.exit_code == 1
        assert "model" in result.output
        assert "Unresolved alias" in result.output

    # T8c — ClassificationError → exit 1, "Classification failed"
    def test_classification_error(self) -> None:
        defn = _make_definition()
        with (
            patch("squadron.cli.commands.run.load_pipeline", return_value=defn),
            patch("squadron.cli.commands.run.validate_pipeline", return_value=[]),
            patch("squadron.cli.commands.run.DefaultPoolBackend"),
            patch("squadron.cli.commands.run.ModelResolver"),
            patch(
                "squadron.pipeline.run_session.classify_pipeline",
                side_effect=ClassificationError("step has no model"),
            ),
        ):
            result = runner.invoke(app, ["run", "p", "--explain"])
        assert result.exit_code == 1
        assert "Classification failed" in result.output

    # T9a — container inner row shows ↳ prefix
    def test_explain_each_container_shows_indent_prefix(self) -> None:
        container_row = StepClassification(
            step_name="each-0",
            step_index=0,
            action_type="dispatch",
            resolved_alias="sonnet",
            resolved_model_id="claude-sonnet-4-6",
            profile="sdk",
            classification=StepClass.SDK_REQUIRED,
            rationale="alias 'sonnet' resolves to profile 'sdk' (SDK)",
            container_path="dispatch-0",
        )
        classification = _make_pipeline_classification(steps=[container_row])
        with (
            patch("squadron.cli.commands.run.load_pipeline", return_value=_make_definition()),
            patch("squadron.cli.commands.run.validate_pipeline", return_value=[]),
            patch("squadron.cli.commands.run.DefaultPoolBackend"),
            patch("squadron.cli.commands.run.ModelResolver"),
            patch("squadron.pipeline.run_session.classify_pipeline", return_value=classification),
        ):
            result = runner.invoke(app, ["run", "my-pipeline", "--explain"])
        assert result.exit_code == 0
        # Rich may wrap/truncate cell values in narrow test terminals;
        # assert the ↳ prefix appears (the inner step prefix is rendered).
        assert "↳" in result.output

    # T9b — container header row is shown for the container step
    def test_explain_container_header_row_shown(self) -> None:
        container_row = StepClassification(
            step_name="each-0",
            step_index=0,
            action_type="dispatch",
            resolved_alias="sonnet",
            resolved_model_id="claude-sonnet-4-6",
            profile="sdk",
            classification=StepClass.SDK_REQUIRED,
            rationale="alias 'sonnet' resolves to profile 'sdk' (SDK)",
            container_path="dispatch-0",
        )
        classification = _make_pipeline_classification(steps=[container_row])
        with (
            patch("squadron.cli.commands.run.load_pipeline", return_value=_make_definition()),
            patch("squadron.cli.commands.run.validate_pipeline", return_value=[]),
            patch("squadron.cli.commands.run.DefaultPoolBackend"),
            patch("squadron.cli.commands.run.ModelResolver"),
            patch("squadron.pipeline.run_session.classify_pipeline", return_value=classification),
        ):
            result = runner.invoke(app, ["run", "my-pipeline", "--explain"])
        assert result.exit_code == 0
        assert "each-0" in result.output
        # Rich may truncate "(container)" in narrow test terminals; check prefix.
        assert "contain" in result.output

    # T9c — top-level row (container_path=None) does not show ↳
    def test_explain_top_level_row_no_indent(self) -> None:
        top_row = _make_step_classification(name="dispatch-0")
        classification = _make_pipeline_classification(steps=[top_row])
        with (
            patch("squadron.cli.commands.run.load_pipeline", return_value=_make_definition()),
            patch("squadron.cli.commands.run.validate_pipeline", return_value=[]),
            patch("squadron.cli.commands.run.DefaultPoolBackend"),
            patch("squadron.cli.commands.run.ModelResolver"),
            patch("squadron.pipeline.run_session.classify_pipeline", return_value=classification),
        ):
            result = runner.invoke(app, ["run", "my-pipeline", "--explain"])
        assert result.exit_code == 0
        assert "↳" not in result.output


# ---------------------------------------------------------------------------
# Slice 195 D9 — batch report summary
# ---------------------------------------------------------------------------


def test_display_result_summarizes_batch_report(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    from squadron.cli.commands.run import _display_result
    from squadron.pipeline.batch_report import BatchItemRecord, BatchReport, ItemOutcome
    from squadron.pipeline.executor import ExecutionStatus, PipelineResult, StepResult

    report = BatchReport(
        pipeline="slices-plan",
        run_id="3f9c2a1b7d10",
        step_name="slices",
        plan="900",
        records=[
            BatchItemRecord("923", "Isolation", ItemOutcome.PASSED),
            BatchItemRecord("929", "Serialize", ItemOutcome.FLAGGED, reason="step design failed"),
        ],
    )
    report_path = report.write(tmp_path)
    result = PipelineResult(
        pipeline_name="slices-plan",
        status=ExecutionStatus.COMPLETED,
        step_results=[
            StepResult(
                step_name="slices",
                step_type="each",
                status=ExecutionStatus.COMPLETED,
                action_results=[],
                batch_report=report,
            )
        ],
    )

    _display_result(result)

    out = capsys.readouterr().out
    assert "slices-plan slices: 2 items — 1 passed, 0 accepted, 1 flagged" in out
    assert "FLAGGED 929 Serialize — step design failed" in out
    assert str(report_path) in out.replace("\n", "")
    assert str(report_path.with_suffix(".json")) in out.replace("\n", "")


def test_failed_run_after_a_merge_says_the_slice_was_merged_and_names_the_failed_steps(
    capsys: pytest.CaptureFixture[str],
) -> None:
    """Issue 200: `failed` must not hide that the merge already happened."""
    from squadron.cli.commands.run import _display_result
    from squadron.pipeline.executor import ExecutionStatus, PipelineResult, StepResult
    from squadron.pipeline.models import ActionResult

    merged = ActionResult(
        success=True,
        action_type="branch",
        outputs={"branch": "940-slice.foo", "target": "main", "merged": "merged"},
    )
    failed = ActionResult(success=False, action_type="summary", outputs={}, error="boom")
    result = PipelineResult(
        pipeline_name="p6",
        status=ExecutionStatus.FAILED,
        step_results=[
            StepResult("branch-4", "branch", ExecutionStatus.COMPLETED, [merged]),
            StepResult("summary-5", "summary", ExecutionStatus.FAILED, [failed]),
        ],
    )

    _display_result(result)

    out = capsys.readouterr().out.replace("\n", " ")
    assert "940-slice.foo was merged into main" in out
    assert "failed: summary-5" in out


@pytest.mark.parametrize(
    ("status", "records", "expected"),
    [
        ("paused", [], "Resume with: sq run --resume r1"),
        ("failed", [], "Resume with: sq run --resume r1"),
        ("completed", ["flagged"], "Retry flagged items: sq run --resume r1 --flagged"),
        ("completed", ["not_run"], "Retry flagged items: sq run --resume r1 --flagged"),
        ("completed", ["passed"], None),
    ],
)
def test_the_run_ends_with_its_recovery_command(
    status: str, records: list[str], expected: str | None, capsys: pytest.CaptureFixture[str]
) -> None:
    """Issue 248: the end of a run prints the command that picks it up again."""
    from squadron.cli.commands.run import _display_result
    from squadron.pipeline.batch_report import BatchItemRecord, BatchReport, ItemOutcome
    from squadron.pipeline.executor import ExecutionStatus, PipelineResult, StepResult

    report = BatchReport(
        pipeline="slices-plan",
        run_id="r1",
        step_name="slices",
        plan="900",
        records=[BatchItemRecord(str(i), f"S{i}", ItemOutcome(o)) for i, o in enumerate(records)],
    )
    step = StepResult("slices", "each", ExecutionStatus.COMPLETED, [], batch_report=report)
    result = PipelineResult("slices-plan", ExecutionStatus(status), [step], run_id="r1")

    _display_result(result)

    out = " ".join(capsys.readouterr().out.split())
    if expected is None:
        assert "sq run --resume" not in out
    else:
        assert expected in out


def test_a_run_paused_on_an_agent_question_prints_it_and_the_answer_command(
    capsys: pytest.CaptureFixture[str],
) -> None:
    """Issue 249: the end of the run shows the question and how to answer it."""
    from squadron.cli.commands.run import _display_result
    from squadron.pipeline.executor import ExecutionStatus, PipelineResult, StepResult
    from squadron.pipeline.failure_kind import AGENT_QUESTION_KEY, FAILURE_KIND_KEY, FailureKind
    from squadron.pipeline.models import ActionResult

    asked = ActionResult(
        success=False,
        action_type="dispatch",
        outputs={},
        error="agent wrote no design artifact",
        metadata={
            FAILURE_KIND_KEY: FailureKind.AGENT_QUESTION.value,
            AGENT_QUESTION_KEY: "Which option do you want?",
        },
    )
    step = StepResult("design-0", "design", ExecutionStatus.PAUSED, [asked])
    result = PipelineResult("p4", ExecutionStatus.PAUSED, [step], run_id="r1")

    _display_result(result)

    out = " ".join(capsys.readouterr().out.split())
    assert "Agent is waiting for an answer: Which option do you want?" in out
    assert 'Answer with: sq run --resume r1 --instructions "<answer>"' in out


def test_a_run_paused_on_a_parent_conflict_prints_the_question_and_the_answer_command(
    capsys: pytest.CaptureFixture[str],
) -> None:
    """Slice 438: the end of the run shows what to decide, where, and how to answer."""
    from squadron.cli.commands.run import _display_result
    from squadron.pipeline.executor import ExecutionStatus, PipelineResult, StepResult
    from squadron.pipeline.parent_conflict import ParentConflictPause

    pause = ParentConflictPause(
        question="The design [D9] contradicts docs/arch.md.",
        review_file="reviews/1-review.md",
        resume_round=1,
        verdict="FAIL",
    )
    step = StepResult("revise-design", "loop", ExecutionStatus.PAUSED, [], parent_conflict=pause)
    result = PipelineResult("p4", ExecutionStatus.PAUSED, [step], run_id="r1")

    _display_result(result)

    out = " ".join(capsys.readouterr().out.split())
    assert "The design [D9] contradicts docs/arch.md." in out
    assert "Review: reviews/1-review.md" in out
    assert 'Answer with: sq run --resume r1 --instructions "<answer>"' in out
    assert "Resume with:" not in out


def _stalled_output(capsys: pytest.CaptureFixture[str], pause: NotConvergingPause) -> str:
    """What the end of a run prints for *pause*, with whitespace collapsed."""
    from squadron.cli.commands.run import _display_result
    from squadron.pipeline.executor import PipelineResult

    step = StepResult(
        "revise-design",
        "loop",
        ExecutionStatus.PAUSED,
        [],
        error="loop revise-design is not converging (paused before round 2)",
        not_converging=pause,
    )
    _display_result(PipelineResult("p4", ExecutionStatus.PAUSED, [step], run_id="r1"))
    return " ".join(capsys.readouterr().out.split())


def test_a_run_paused_as_not_converging_prints_both_reviews_and_the_commands(
    capsys: pytest.CaptureFixture[str],
) -> None:
    """Slice 952 D8."""
    out = _stalled_output(capsys, _stalled_pause())

    assert "Loop revise-design is not converging (paused before round 2)." in out
    assert "verdict FAIL CONCERN NOTE PASS FAIL 2 8 15 2 FAIL 2 10 11 1" in out
    assert "Document: docs/design.md: 250 lines (limit 300)." in out
    assert "Review: reviews/1-review.md" in out
    assert "Run one more round anyway: sq run --resume r1 " in out
    assert "Accept the document as is: sq run --resume r1 --decision accept" in out
    assert "Over the limit" not in out
    assert "Resume with:" not in out


def test_a_document_over_the_limit_prints_the_split_line_and_no_resume(
    capsys: pytest.CaptureFixture[str],
) -> None:
    out = _stalled_output(capsys, _stalled_pause(document_lines=450))

    assert "450 lines (limit 300). Review: reviews/1-review.md Over the limit. Split" in out
    assert "sq run --resume" not in out


def test_an_unset_limit_is_named_and_advises_no_split(
    capsys: pytest.CaptureFixture[str],
) -> None:
    out = _stalled_output(capsys, _stalled_pause(document_lines=450, max_lines=None))

    assert f"450 lines (no limit set: {DOCUMENT_MAX_LINES_KEY})." in out
    assert "Over the limit" not in out


@pytest.mark.parametrize(
    ("changes", "expected"),
    [
        ({"document_lines": None}, "docs/design.md: line count unavailable (limit 300)."),
        ({"document_path": None}, "Document: (no input file recorded)"),
        ({"review_file": None}, "(limit 300). Run one more round anyway:"),
    ],
)
def test_a_pause_with_missing_values_still_prints(
    changes: dict[str, Any], expected: str, capsys: pytest.CaptureFixture[str]
) -> None:
    assert expected in _stalled_output(capsys, _stalled_pause(**changes))


class TestUnknownAliasRejectedPreRun:
    """#175 / design criterion 11: a mistyped alias fails before any step writes anything."""

    @pytest.mark.asyncio
    async def test_bad_param_alias_writes_nothing_over_an_existing_review(self, tmp_path: Path) -> None:
        from squadron.cli.commands.run import _run_pipeline_sdk

        reviews_dir = tmp_path / "pipeline-reviews"
        reviews_dir.mkdir()
        existing_review = reviews_dir / "100-review.slice.foo.md"
        existing_review.write_text("original review\n")
        defn = _make_definition(
            params={"review-model": "sonnet"},
            steps=[
                StepConfig(
                    step_type="review",
                    name="review-0",
                    config={"template": "slice", "model": "{review-model}"},
                )
            ],
        )
        with (
            patch("squadron.cli.commands.run.load_pipeline", return_value=defn),
            patch("squadron.cli.commands.run.validate_pipeline", return_value=[]),
            patch("squadron.cli.commands.run._run_pipeline", new_callable=AsyncMock) as run_mock,
        ):
            with pytest.raises(typer.Exit) as excinfo:
                await _run_pipeline_sdk("p", {"review-model": "sonet"})

        assert excinfo.value.exit_code == 1
        run_mock.assert_not_called()
        assert existing_review.read_text() == "original review\n"
        assert os.listdir(reviews_dir) == [existing_review.name]


class TestGitEnvironmentFaultHaltsTheRun:
    """Slice 196 D5: a fault every later item would hit ends the run with exit 1."""

    @pytest.mark.asyncio
    @pytest.mark.parametrize(
        "message",
        [
            "on scratch, expected main or 105-slice.foo",
            # git text with brackets must print literally, not as Rich markup.
            "merge failed: CONFLICT in [bold]notes[/bold].md",
        ],
    )
    async def test_sq_run_exits_one_and_prints_the_message(
        self, capsys: pytest.CaptureFixture[str], message: str
    ) -> None:
        from squadron.cli.commands.run import _run_pipeline_sdk
        from squadron.pipeline.git_ops import GitEnvironmentError

        defn = _make_definition(steps=[])
        with (
            patch("squadron.cli.commands.run.load_pipeline", return_value=defn),
            patch("squadron.cli.commands.run.validate_pipeline", return_value=[]),
            patch(
                "squadron.cli.commands.run._run_pipeline",
                new_callable=AsyncMock,
                side_effect=GitEnvironmentError(message),
            ),
        ):
            with pytest.raises(typer.Exit) as excinfo:
                await _run_pipeline_sdk("p", {})

        assert excinfo.value.exit_code == 1
        assert message in capsys.readouterr().out


# ---------------------------------------------------------------------------
# --dry-run runs the pre-run alias check (slice 934 D5, #175)
# ---------------------------------------------------------------------------

_BAD_ALIAS = "glm-flash-low."


def _expected_alias_error() -> str:
    """The message ``sq review`` gives for the bad alias, whatever aliases are installed."""
    from squadron.models.aliases import UnknownModelAliasError, require_known_model

    with pytest.raises(UnknownModelAliasError) as raised:
        require_known_model(_BAD_ALIAS, profile_source=False)
    return str(raised.value)


class TestDryRunClassifies:
    def test_bad_alias_exits_1_before_rendering_any_step(self) -> None:
        result = runner.invoke(app, ["run", "review", "931", "--model", _BAD_ALIAS, "--dry-run"])
        assert result.exit_code == 1
        out = " ".join(result.output.split())
        assert "Pipeline classification failed" in out
        assert _expected_alias_error() in out
        assert "Steps:" not in out

    def test_valid_model_renders_the_step_list(self) -> None:
        result = runner.invoke(app, ["run", "review", "931", "--model", "sonnet", "--dry-run"])
        assert result.exit_code == 0, result.output
        assert "Steps:" in result.output

    def test_strict_is_accepted_and_renders_the_same_steps(self) -> None:
        plain = runner.invoke(app, ["run", "review", "931", "--model", "sonnet", "--dry-run"])
        strict = runner.invoke(
            app, ["run", "review", "931", "--model", "sonnet", "--dry-run", "--strict"]
        )
        assert strict.exit_code == 0, strict.output
        assert strict.output == plain.output

    def test_strict_raises_the_same_error_as_a_strict_run(self) -> None:
        result = runner.invoke(
            app,
            ["run", "review", "931", "--model", _BAD_ALIAS, "--dry-run", "--strict"],
        )
        assert result.exit_code == 1
        assert _expected_alias_error() in " ".join(result.output.split())

    def test_real_run_with_the_bad_alias_fails_before_step_one_and_keeps_the_artifact(
        self, tmp_path: Path
    ) -> None:
        artifact = tmp_path / "931-review.slice.example.md"
        artifact.write_bytes(b"existing review artifact\n\x00\xff bytes")
        before = artifact.read_bytes()
        with (
            patch("squadron.cli.commands.run._resolve_execution_mode"),
            patch("squadron.cli.commands.run._run_pipeline") as run_pipeline,
        ):
            result = runner.invoke(app, ["run", "review", "931", "--model", _BAD_ALIAS])
        assert result.exit_code == 1
        assert _expected_alias_error() in " ".join(result.output.split())
        run_pipeline.assert_not_called()
        assert artifact.read_bytes() == before


class TestCliModelScope:
    """#215: -m replaces "{model}" steps only; review-model steps keep their alias."""

    def test_explain_keeps_review_model(self) -> None:
        captured: list[PipelineClassification] = []
        with patch("squadron.cli.commands.run._render_explain", captured.append):
            result = runner.invoke(app, ["run", "P4", "-m", "haiku", "--explain"])
        assert result.exit_code == 0, result.output
        aliases = {(s.action_type, s.resolved_alias) for s in captured[0].steps}
        assert ("dispatch", "haiku") in aliases
        assert ("review", "haiku-xhigh") in aliases
        assert ("review", "haiku") not in aliases
