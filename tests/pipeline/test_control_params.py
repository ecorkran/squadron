"""Reserved control param keys (slice 197 D8, D9; criterion 16, 17)."""

from __future__ import annotations

import pytest
from typer.testing import CliRunner

from squadron.cli.app import app
from squadron.pipeline.loader import validate_pipeline
from squadron.pipeline.models import PipelineDefinition, StepConfig
from tests.plain_output import unstyle

runner = CliRunner()


@pytest.mark.parametrize(
    ("key", "message"),
    [
        ("accept_decision", "'accept_decision' is reserved; use --decision accept"),
        ("override_instructions", "'override_instructions' is reserved; use --instructions"),
        (
            "parent_conflict_ruling",
            "'parent_conflict_ruling' is reserved; use --instructions (on a parent-conflict pause)",
        ),
        ("run_until", "'run_until' is reserved; use --until"),
        ("step_effort", "'step_effort' is reserved; use an 'effort:' key on the step"),
        ("step_model", "'step_model' is reserved; use --model, or a step's 'model:' key"),
    ],
)
def test_a_reserved_p_key_is_rejected_before_anything_runs(key: str, message: str) -> None:
    result = runner.invoke(app, ["run", "P6", "105", "-p", f"{key}=x", "--model", "haiku"])

    assert result.exit_code == 2
    # Typer forces colour when GITHUB_ACTIONS is set, so strip styling before matching;
    # a long message also wraps inside the error panel, so drop its side borders.
    assert message in " ".join(unstyle(result.output).replace("│", " ").split())


@pytest.mark.parametrize(
    ("key", "flag"),
    [
        ("accept_decision", "--decision accept"),
        ("override_instructions", "--instructions"),
        ("parent_conflict_ruling", "--instructions (on a parent-conflict pause)"),
        ("run_until", "--until"),
        ("step_effort", "an 'effort:' key on the step"),
        ("step_model", "--model, or a step's 'model:' key"),
    ],
)
def test_a_reserved_key_in_a_pipeline_params_block_is_rejected(key: str, flag: str) -> None:
    definition = PipelineDefinition(
        name="p",
        description="",
        params={"slice": "required", key: "x"},
        steps=[StepConfig(step_type="devlog", name="devlog-0", config={"mode": "auto"})],
    )

    errors = validate_pipeline(definition, cwd=".")

    assert [(e.field, e.message) for e in errors if e.field.startswith("params.")] == [
        (f"params.{key}", f"'{key}' is reserved; use {flag}")
    ]
