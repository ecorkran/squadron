"""The ``checks`` step type (slice 204 D4)."""

from __future__ import annotations

from pathlib import Path

import squadron.cli.commands.run  # noqa: F401  # registers step and action types
from squadron.pipeline.loader import load_pipeline, validate_pipeline
from squadron.pipeline.models import StepConfig
from squadron.pipeline.steps import StepTypeName, bootstrap_step_types, get_step_type
from squadron.pipeline.steps.utils import unpack_inner_steps

_PIPELINE = """\
name: with-checks
description: checks alone and in a loop body
steps:
  - checks:
  - loop:
      name: merge
      max: 2
      until: action.success
      steps:
        - dispatch: { prompt: "hello" }
        - checks:
"""


def test_a_bare_checks_step_validates_and_expands(tmp_path: Path) -> None:
    bootstrap_step_types()
    path = tmp_path / "with-checks.yaml"
    path.write_text(_PIPELINE, encoding="utf-8")

    definition = load_pipeline(str(path))

    assert validate_pipeline(definition, strict=True, cwd=str(tmp_path)) == []
    bare, loop = definition.steps
    raw = loop.config["steps"]
    assert isinstance(raw, list)
    inner = unpack_inner_steps(raw)[-1]
    for step in (bare, inner):
        assert (step.step_type, step.config) == (StepTypeName.CHECKS, {})
        assert get_step_type(step.step_type).expand(step) == [("checks", {})]


def test_an_unknown_key_is_refused() -> None:
    bootstrap_step_types()
    step = StepConfig(step_type=StepTypeName.CHECKS, name="checks", config={"commands": ["pytest"]})

    [error] = get_step_type(StepTypeName.CHECKS).validate(step)

    assert (error.field, error.action_type) == ("commands", "checks")
