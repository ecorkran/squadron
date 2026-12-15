"""Tests for ReviewStepType."""

from __future__ import annotations

from squadron.pipeline.models import StepConfig
from squadron.pipeline.steps.review import ReviewStepType


def _make_config(config: dict[str, object]) -> StepConfig:
    return StepConfig(step_type="review", name="test-step", config=config)


def test_step_type() -> None:
    assert ReviewStepType().step_type == "review"


# --- validate() ---


def test_validate_missing_template() -> None:
    errors = ReviewStepType().validate(_make_config({}))
    assert len(errors) == 1
    assert errors[0].field == "template"
    assert "required" in errors[0].message


def test_validate_valid_full_config() -> None:
    errors = ReviewStepType().validate(
        _make_config({"template": "code", "model": "opus", "checkpoint": "on-fail"})
    )
    assert errors == []


def test_validate_invalid_checkpoint() -> None:
    errors = ReviewStepType().validate(_make_config({"template": "code", "checkpoint": "invalid"}))
    assert len(errors) == 1
    assert errors[0].field == "checkpoint"


def test_validate_invalid_model() -> None:
    errors = ReviewStepType().validate(_make_config({"template": "code", "model": 123}))
    assert len(errors) == 1
    assert errors[0].field == "model"


# --- expand() ---


def test_expand_with_checkpoint() -> None:
    """Template + model + checkpoint produces 2-action sequence."""
    actions = ReviewStepType().expand(
        _make_config({"template": "code", "model": "minimax2.7", "checkpoint": "on-fail"})
    )

    assert len(actions) == 2
    assert actions[0] == ("review", {"template": "code", "model": "minimax2.7", "slice": None})
    assert actions[1] == ("checkpoint", {"trigger": "on-fail"})


def test_expand_no_checkpoint() -> None:
    """Template only (no checkpoint) produces 1-action sequence."""
    actions = ReviewStepType().expand(_make_config({"template": "code"}))

    assert len(actions) == 1
    assert actions[0] == ("review", {"template": "code", "model": None, "slice": None})


def test_expand_model_none_when_not_in_config() -> None:
    actions = ReviewStepType().expand(_make_config({"template": "slice"}))
    review = actions[0]
    assert review[1]["model"] is None


def test_expand_slice_forwarded_when_present() -> None:
    """'slice' key in config is forwarded to the review action dict."""
    actions = ReviewStepType().expand(_make_config({"template": "code", "slice": 194}))
    review = actions[0]
    assert review[1]["slice"] == 194


def test_expand_slice_is_none_when_not_in_config() -> None:
    """'slice' is always emitted, None when the step has none (slice 429 D4).

    The action's params are the pipeline's under its config, so an absent key would let a
    pipeline 'slice' param reach a review that is not about a slice.
    """
    actions = ReviewStepType().expand(_make_config({"template": "code"}))
    review = actions[0]
    assert review[1]["slice"] is None


def test_expand_judge_forwarded_when_present() -> None:
    """'judge' override dict in config is forwarded verbatim to the review action dict."""
    actions = ReviewStepType().expand(
        _make_config({"template": "judge.slice-vs-arch", "judge": {"pass_floor": 80}})
    )
    review = actions[0]
    assert review[1]["judge"] == {"pass_floor": 80}


def test_expand_judge_absent_when_not_in_config() -> None:
    """'judge' key is not emitted when absent from config (not set to None)."""
    actions = ReviewStepType().expand(_make_config({"template": "code"}))
    review = actions[0]
    assert "judge" not in review[1]


# --- round_scope (954 D4) ---


def test_expand_round_scope_forwarded_when_present() -> None:
    actions = ReviewStepType().expand(_make_config({"template": "code", "round_scope": "changes"}))
    assert actions[0][1]["round_scope"] == "changes"


def test_expand_without_round_scope_is_unchanged() -> None:
    actions = ReviewStepType().expand(_make_config({"template": "code"}))
    assert "round_scope" not in actions[0][1]


def test_validate_round_scope_values() -> None:
    step = ReviewStepType()
    assert step.validate(_make_config({"template": "code", "round_scope": "whole"})) == []
    assert step.validate(_make_config({"template": "code", "round_scope": "changes"})) == []


def test_validate_refuses_an_unknown_round_scope_naming_step_and_key() -> None:
    errors = ReviewStepType().validate(_make_config({"template": "code", "round_scope": "diffs"}))
    assert len(errors) == 1
    assert errors[0].field == "round_scope"
    assert "test-step" in errors[0].message
    assert "round_scope" in errors[0].message
