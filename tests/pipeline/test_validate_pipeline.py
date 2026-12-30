"""Tests for squadron.pipeline.loader.validate_pipeline — semantic validation."""

from __future__ import annotations

from pathlib import Path

from squadron.pipeline.loader import load_pipeline, validate_pipeline
from squadron.pipeline.models import PipelineDefinition, StepConfig


def _make_definition(
    *,
    name: str = "test",
    steps: list[StepConfig] | None = None,
    params: dict[str, object] | None = None,
    model: str | None = None,
) -> PipelineDefinition:
    """Build a PipelineDefinition for testing."""
    return PipelineDefinition(
        name=name,
        description="",
        params=params or {},
        steps=steps or [],
        model=model,
    )


class TestValidateBuiltIns:
    """Built-in pipelines should validate cleanly."""

    def test_slice_lifecycle_valid(self) -> None:
        defn = load_pipeline(
            "P456",
            project_dir=Path("/nonexistent"),
            user_dir=Path("/nonexistent"),
        )
        errors = validate_pipeline(defn, cwd=".")
        assert errors == []

    def test_design_and_tasks_valid(self) -> None:
        defn = load_pipeline(
            "P45",
            project_dir=Path("/nonexistent"),
            user_dir=Path("/nonexistent"),
        )
        errors = validate_pipeline(defn, cwd=".")
        assert errors == []

    def test_review_only_valid(self) -> None:
        defn = load_pipeline(
            "review",
            project_dir=Path("/nonexistent"),
            user_dir=Path("/nonexistent"),
        )
        errors = validate_pipeline(defn, cwd=".")
        assert errors == []

    def test_implementation_only_valid(self) -> None:
        defn = load_pipeline(
            "implement",
            project_dir=Path("/nonexistent"),
            user_dir=Path("/nonexistent"),
        )
        errors = validate_pipeline(defn, cwd=".")
        assert errors == []


class TestUnknownStepType:
    """Unknown step types produce validation errors."""

    def test_unknown_step_type(self) -> None:
        defn = _make_definition(
            steps=[StepConfig(step_type="nonexistent", name="s0", config={})],
        )
        errors = validate_pipeline(defn, cwd=".")
        step_type_errors = [e for e in errors if e.field == "step_type"]
        assert len(step_type_errors) == 1
        assert "nonexistent" in step_type_errors[0].message


class TestModelAliasValidation:
    """Model alias resolution validation."""

    def test_invalid_model_alias(self) -> None:
        defn = _make_definition(model="not-a-real-alias-xyz")
        errors = validate_pipeline(defn, cwd=".")
        model_errors = [e for e in errors if e.field == "model"]
        assert len(model_errors) == 1
        assert "not-a-real-alias-xyz" in model_errors[0].message

    def test_valid_model_alias_no_error(self) -> None:
        defn = _make_definition(model="opus")
        errors = validate_pipeline(defn, cwd=".")
        model_errors = [e for e in errors if e.field == "model"]
        assert len(model_errors) == 0


class TestReviewTemplateValidation:
    """Review template reference validation."""

    def test_missing_review_template(self) -> None:
        """A step with a review template ref that doesn't exist produces error."""
        defn = _make_definition(
            steps=[
                StepConfig(
                    step_type="design",
                    name="d0",
                    config={"review": "nonexistent-template-xyz"},
                ),
            ],
        )
        errors = validate_pipeline(defn, cwd=".")
        template_errors = [e for e in errors if "template" in e.field]
        assert len(template_errors) >= 1
        assert "nonexistent-template-xyz" in template_errors[0].message


class TestParamPlaceholderValidation:
    """Param placeholder reference validation."""

    def test_undeclared_param_produces_error(self) -> None:
        defn = _make_definition(
            steps=[
                StepConfig(
                    step_type="design",
                    name="d0",
                    config={"template": "{undeclared}"},
                ),
            ],
        )
        errors = validate_pipeline(defn, cwd=".")
        param_errors = [e for e in errors if "undeclared" in e.message]
        assert len(param_errors) >= 1

    def test_declared_param_no_error(self) -> None:
        defn = _make_definition(
            params={"slice": "required"},
            steps=[
                StepConfig(
                    step_type="design",
                    name="d0",
                    config={"target": "{slice}"},
                ),
            ],
        )
        errors = validate_pipeline(defn, cwd=".")
        param_errors = [e for e in errors if "placeholder" in e.message]
        assert len(param_errors) == 0


def _each_around(*body: dict[str, object]) -> PipelineDefinition:
    """A pipeline whose only step is an ``each`` over *body*."""
    config: dict[str, object] = {
        "source": 'cf.undesigned_slices("{plan}")',
        "as": "slice",
        "steps": list(body),
    }
    each = StepConfig(step_type="each", name="slices", config=config)
    return _make_definition(steps=[each], params={"plan": "required"})


def _design(**config: object) -> dict[str, object]:
    base: dict[str, object] = {"phase": 4, "plan": "{plan}", "slice": "{slice.index}"}
    return {"design": {**base, **config}}


class TestNestedSteps:
    """Issue #414: names inside an ``each`` or ``loop`` body are checked like top-level ones."""

    def test_unknown_model_alias_in_an_each_body_is_reported(self) -> None:
        errors = validate_pipeline(_each_around(_design(model="no-such-alias-xyz")), cwd=".")

        assert [e.field for e in errors] == ["steps[design-0].model"]
        assert "no-such-alias-xyz" in errors[0].message

    def test_unknown_review_template_in_an_each_body_is_reported(self) -> None:
        body = _design(model="haiku", review={"template": "no-such-template-xyz"})

        errors = validate_pipeline(_each_around(body), cwd=".")

        assert [e.field for e in errors] == ["steps[design-0].review.template"]

    def test_unknown_review_model_in_a_loop_inside_an_each_body_is_reported(self) -> None:
        loop: dict[str, object] = {
            "loop": {
                "max": 2,
                "until": "review.pass",
                "steps": [{"review": {"template": "slice", "model": "no-such-alias-xyz"}}],
            }
        }

        errors = validate_pipeline(_each_around(_design(model="haiku"), loop), cwd=".")

        assert [e.field for e in errors] == ["steps[review-0].model"]

    def test_the_built_in_plan_pipelines_still_validate(self) -> None:
        for name in ("slices-plan", "tasks-plan", "implement-plan"):
            defn = load_pipeline(name, project_dir=Path("/nonexistent"), user_dir=Path("/nonexistent"))
            assert validate_pipeline(defn, cwd=".") == [], name
