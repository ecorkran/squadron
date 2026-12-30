"""Integration tests for loop: nested-loop validation via validate_pipeline.

Tasks 15-16: verify the nested-loop ban surfaces through the full
validate_pipeline(cwd=".") path, not just through LoopStepType.validate() directly.
"""

from __future__ import annotations

import pytest

import squadron.pipeline.steps.loop  # noqa: F401 — trigger registration
from squadron.pipeline.loader import validate_pipeline
from squadron.pipeline.loop_config import (
    NOT_CONVERGING_KEY,
    PARENT_CONFLICT_KEY,
    LoopPauseBehavior,
    parse_loop_config,
)
from squadron.pipeline.models import PipelineDefinition, StepConfig


def _pipeline_with_loop(loop_cfg: dict[str, object]) -> PipelineDefinition:
    return PipelineDefinition(
        name="test",
        description="test",
        params={},
        steps=[StepConfig(step_type="loop", name="outer-loop", config=loop_cfg)],
    )


# ---------------------------------------------------------------------------
# Task 15 — nested-loop ban: sub-field form
# ---------------------------------------------------------------------------


def test_inner_step_with_loop_subfield_fails_validation() -> None:
    """loop: body containing an inner step with loop: sub-field → ValidationError.

    The inner step (review:) carries a loop: sub-field. validate_pipeline(cwd=".")
    must return an error naming the inner step and the violation.
    """
    pipeline = _pipeline_with_loop(
        {
            "max": 3,
            "until": "review.pass",
            "steps": [
                {"review": {"loop": {"max": 2, "until": "review.pass"}}},
            ],
        }
    )

    errors = validate_pipeline(pipeline, cwd=".")

    assert errors, "expected at least one validation error"
    messages = [e.message for e in errors]
    assert any("sub-field" in m and "nested" in m for m in messages), (
        f"expected nested-loop sub-field error, got: {messages}"
    )


# ---------------------------------------------------------------------------
# Task 16 — nested-loop ban: step-type form
# ---------------------------------------------------------------------------


def test_inner_loop_step_type_fails_validation() -> None:
    """loop: body containing an inner loop: step type → ValidationError.

    The inner step is itself a loop: type. validate_pipeline(cwd=".") must return
    an error naming the inner step and identifying the type violation.
    """
    pipeline = _pipeline_with_loop(
        {
            "max": 3,
            "until": "review.pass",
            "steps": [
                {
                    "loop": {
                        "max": 2,
                        "until": "review.pass",
                        "steps": [{"review": {}}],
                    }
                },
            ],
        }
    )

    errors = validate_pipeline(pipeline, cwd=".")

    assert errors, "expected at least one validation error"
    messages = [e.message for e in errors]
    assert any("type 'loop'" in m and "nested" in m for m in messages), (
        f"expected nested-loop type error, got: {messages}"
    )


# ---------------------------------------------------------------------------
# Multi-verdict validation — ambiguous until: gating (#43)
# ---------------------------------------------------------------------------


def _target_shape(**loop_overrides: object) -> dict[str, object]:
    """The slice-305 target loop body: dispatch → review → findings-addressed gate."""
    cfg: dict[str, object] = {
        "max": 3,
        "until": "review.pass",
        "commit_each_iteration": True,
        "steps": [
            {"dispatch": {"name": "revise", "prompt": "fix the findings"}},
            {"review": {"name": "fresh-review", "template": "design"}},
            {
                "gate": {
                    "name": "settled",
                    "review_from": "fresh-review",
                    "policy": "findings-addressed",
                }
            },
        ],
    }
    cfg.update(loop_overrides)
    return cfg


def test_target_shape_validates_clean() -> None:
    """dispatch + review + findings-addressed gate: the review is consumed by
    the gate, so only the gate's verdict counts toward until:."""
    errors = validate_pipeline(_pipeline_with_loop(_target_shape()), cwd=".")
    assert errors == [], f"expected the target shape to validate clean, got: {errors}"


def test_two_reviews_with_gate_naming_one_still_rejects() -> None:
    """The unnamed review is unconsumed; with the gate's own verdict that is two."""
    pipeline = _pipeline_with_loop(
        _target_shape(
            steps=[
                {"review": {"name": "fresh-review", "template": "design"}},
                {"review": {"name": "other-review", "template": "tasks"}},
                {
                    "gate": {
                        "name": "settled",
                        "review_from": "fresh-review",
                        "policy": "findings-addressed",
                    }
                },
            ]
        )
    )

    errors = validate_pipeline(pipeline, cwd=".")
    assert any("verdict-bearing" in e.message for e in errors), (
        f"expected ambiguous-verdict error, got: {[e.message for e in errors]}"
    )


def test_gate_naming_a_step_outside_the_body_rejects() -> None:
    """An unresolvable reference consumes nothing, so review + gate is two
    verdicts — and the reference itself is reported."""
    pipeline = _pipeline_with_loop(
        _target_shape(
            steps=[
                {"review": {"name": "fresh-review", "template": "design"}},
                {
                    "gate": {
                        "name": "settled",
                        "review_from": "review-from-another-pipeline",
                        "policy": "findings-addressed",
                    }
                },
            ]
        )
    )

    errors = validate_pipeline(pipeline, cwd=".")
    messages = [e.message for e in errors]
    assert any("verdict-bearing" in m for m in messages), messages
    assert any("not a step in this loop body" in m for m in messages), messages


def test_gate_naming_a_later_step_rejects() -> None:
    """The named step exists but runs after the gate — nothing to decide on."""
    pipeline = _pipeline_with_loop(
        _target_shape(
            steps=[
                {
                    "gate": {
                        "name": "settled",
                        "review_from": "fresh-review",
                        "policy": "findings-addressed",
                    }
                },
                {"review": {"name": "fresh-review", "template": "design"}},
            ]
        )
    )

    errors = validate_pipeline(pipeline, cwd=".")
    assert any("does not run before it in this loop body" in e.message for e in errors), (
        f"expected an ordering error, got: {[e.message for e in errors]}"
    )


def test_most_severe_gate_before_its_review_rejects() -> None:
    """The ordering rule is policy-agnostic.

    The consumed-name exclusion in the verdict count assumes the gate is the
    last verdict-bearing action. With the gate placed first, `until:` would
    gate on the review directly and the gate would be bypassed — that must not
    validate for any policy, not only findings-addressed.
    """
    pipeline = _pipeline_with_loop(
        _target_shape(
            steps=[
                {
                    "gate": {
                        "name": "settled",
                        "policy": "most-severe",
                        "judge_from": "assess",
                        "review_from": "fresh-review",
                    }
                },
                {"review": {"name": "fresh-review", "template": "design"}},
            ]
        )
    )

    errors = validate_pipeline(pipeline, cwd=".")
    assert any("does not run before it in this loop body" in e.message for e in errors), (
        f"expected an ordering error, got: {[e.message for e in errors]}"
    )


def test_findings_addressed_without_commit_source_rejects() -> None:
    """No per-round commit source → the prior round's evidence is absent by
    configuration, so the loop is rejected at load time with the fix named."""
    cfg = _target_shape()
    del cfg["commit_each_iteration"]

    errors = validate_pipeline(_pipeline_with_loop(cfg), cwd=".")
    commit_errors = [e for e in errors if e.field == "commit_each_iteration"]
    assert len(commit_errors) == 1, f"got: {[e.message for e in errors]}"
    assert "findings-addressed" in commit_errors[0].message
    assert "commit_each_iteration: true" in commit_errors[0].message


def test_phase_bodied_loop_satisfies_the_commit_source_requirement() -> None:
    """A phase step commits every iteration on its own, so no
    commit_each_iteration is needed (and adding it would double-commit)."""
    pipeline = _pipeline_with_loop(
        {
            "max": 3,
            "until": "review.pass",
            "steps": [
                {"implement": {"name": "build", "phase": 6}},
                {"review": {"name": "fresh-review", "template": "design"}},
                {
                    "gate": {
                        "name": "settled",
                        "review_from": "fresh-review",
                        "policy": "findings-addressed",
                    }
                },
            ],
        }
    )

    errors = validate_pipeline(pipeline, cwd=".")
    assert [e for e in errors if e.field == "commit_each_iteration"] == [], (
        f"expected no commit-source error, got: {[e.message for e in errors]}"
    )


def test_most_severe_gate_in_a_loop_needs_no_commit_source() -> None:
    """The commit-source requirement belongs to findings-addressed alone."""
    pipeline = _pipeline_with_loop(
        {
            "max": 3,
            "until": "review.pass",
            "steps": [
                {"review": {"name": "judge-slice", "template": "judge.slice-vs-arch"}},
                {"review": {"name": "fresh-review", "template": "design"}},
                {
                    "gate": {
                        "name": "settled",
                        "judge_from": "judge-slice",
                        "review_from": "fresh-review",
                    }
                },
            ],
        }
    )

    errors = validate_pipeline(pipeline, cwd=".")
    assert errors == [], f"expected a most-severe loop to validate clean, got: {errors}"


def test_loop_with_two_reviews_and_until_fails_full_pipeline_validation() -> None:
    """A loop: body with two reviews and until: fails validate_pipeline(cwd=".").

    Exercises the full validate_pipeline(cwd=".") path (not just
    LoopStepType.validate() directly), naming both offending steps.
    """
    pipeline = _pipeline_with_loop(
        {
            "max": 3,
            "until": "review.pass",
            "steps": [
                {"review": {"template": "design"}},
                {"review": {"template": "tasks"}},
            ],
        }
    )

    errors = validate_pipeline(pipeline, cwd=".")

    assert errors, "expected at least one validation error"
    messages = [e.message for e in errors]
    assert any("verdict-bearing" in m for m in messages), (
        f"expected ambiguous-verdict error, got: {messages}"
    )


# ---------------------------------------------------------------------------
# Slice 195 D6 — accept_if, skip_if_met, param-sourced values
# ---------------------------------------------------------------------------


def _loop_errors(**loop_cfg: object) -> list[str]:
    cfg: dict[str, object] = {"max": 2, "steps": [{"review": {"template": "slice"}}], **loop_cfg}
    definition = _pipeline_with_loop(cfg)
    definition.params.update({"max-revisions": 3, "pass": "review.pass", "accept": "x"})
    return [e.field for e in validate_pipeline(definition, cwd=".")]


def test_accept_if_and_skip_if_met_with_until_validate_clean() -> None:
    assert (
        _loop_errors(until="review.pass", accept_if="review.concerns_or_better", skip_if_met=True) == []
    )


def test_accept_if_without_until_rejects() -> None:
    assert "accept_if" in _loop_errors(accept_if="review.concerns_or_better")


def test_skip_if_met_without_until_rejects() -> None:
    assert "skip_if_met" in _loop_errors(skip_if_met=True)


def test_bad_accept_if_value_rejects() -> None:
    assert "accept_if" in _loop_errors(until="review.pass", accept_if="PASS")


def test_placeholder_values_pass_load_time_validation() -> None:
    assert (
        _loop_errors(max="{max-revisions}", until="{pass}", accept_if="{accept}", skip_if_met=True)
        == []
    )


# ---------------------------------------------------------------------------
# #287 — resolve: the final review's notes are resolved inside the loop
# ---------------------------------------------------------------------------


def _resolve_messages(resolve: object, **loop_cfg: object) -> list[str]:
    cfg: dict[str, object] = {
        "max": 2,
        "until": "review.pass",
        "commit_each_iteration": True,
        "steps": [{"review": {"template": "slice"}}],
        "resolve": resolve,
        **loop_cfg,
    }
    return [
        e.message for e in validate_pipeline(_pipeline_with_loop(cfg), cwd=".") if e.field == "resolve"
    ]


def test_resolve_with_a_dispatch_config_validates_clean() -> None:
    assert _resolve_messages({"model": "{model}"}) == []


def test_resolve_without_commit_each_iteration_rejects() -> None:
    [message] = _resolve_messages({"model": "sonnet"}, commit_each_iteration=False)
    assert "commit_each_iteration" in message


def test_resolve_that_is_not_a_mapping_rejects() -> None:
    [message] = _resolve_messages("sonnet")
    assert "mapping" in message


def test_resolve_may_not_set_the_keys_the_loop_owns() -> None:
    messages = _resolve_messages({"prompt": "x", "feedback": "review"})
    assert any("'prompt'" in m for m in messages)
    assert any("'feedback'" in m for m in messages)


def test_resolve_reports_bad_dispatch_keys() -> None:
    [message] = _resolve_messages({"artifact": "poem"})
    assert "resolve.artifact" in message


def test_resolve_rejects_an_unknown_key() -> None:
    [message] = _resolve_messages({"modle": "sonnet"})
    assert "'modle'" in message


# ---------------------------------------------------------------------------
# Slice 438 — on_parent_conflict
# ---------------------------------------------------------------------------

_REVIEW_BODY: list[object] = [{"review": {"template": "slice"}}]


def test_on_parent_conflict_on_a_top_level_loop_validates_and_parses() -> None:
    assert _loop_errors(until="review.pass", on_parent_conflict="checkpoint") == []

    config = parse_loop_config({"max": 2, "on_parent_conflict": "checkpoint"})

    assert config.on_parent_conflict is LoopPauseBehavior.CHECKPOINT


def test_a_loop_without_on_parent_conflict_parses_as_none() -> None:
    assert parse_loop_config({"max": 2}).on_parent_conflict is None


@pytest.mark.parametrize("value", ["fail", "skip", "{behavior}", True])
def test_any_other_on_parent_conflict_value_rejects(value: object) -> None:
    assert "on_parent_conflict" in _loop_errors(on_parent_conflict=value)
    with pytest.raises(ValueError, match="Invalid on_parent_conflict value.*checkpoint"):
        parse_loop_config({"max": 2, "on_parent_conflict": value})


def _definition(step_type: str, name: str, config: dict[str, object]) -> PipelineDefinition:
    return PipelineDefinition(
        name="test",
        description="test",
        params={},
        steps=[StepConfig(step_type=step_type, name=name, config=config)],
    )


def test_on_parent_conflict_on_a_sub_field_loop_rejects_naming_the_step() -> None:
    definition = _definition(
        "review",
        "design-review",
        {"template": "slice", "loop": {"max": 2, "on_parent_conflict": "checkpoint"}},
    )

    errors = validate_pipeline(definition, cwd=".")

    [error] = [e for e in errors if e.field.endswith("on_parent_conflict")]
    assert error.field == "steps[design-review].loop.on_parent_conflict"
    assert "needs a top-level 'loop:' step" in error.message


def _nested_loop(key: str) -> dict[str, object]:
    """A loop body entry that sets *key* and is otherwise valid."""
    return {
        "loop": {
            "name": "inner-loop",
            "max": 2,
            "until": "review.pass",
            "commit_each_iteration": True,
            key: "checkpoint",
            "steps": _REVIEW_BODY,
        }
    }


@pytest.mark.parametrize("key", [PARENT_CONFLICT_KEY, NOT_CONVERGING_KEY])
@pytest.mark.parametrize("step_type", ["each", "fan_out"])
def test_a_pause_key_on_a_loop_inside_a_container_rejects(step_type: str, key: str) -> None:
    configs: dict[str, dict[str, object]] = {
        "each": {
            "source": 'cf.unfinished_slices("1")',
            "as": "slice",
            "steps": [_nested_loop(key)],
        },
        "fan_out": {"models": ["opus", "sonnet"], "inner": _nested_loop(key)},
    }

    errors = validate_pipeline(_definition(step_type, "outer", configs[step_type]), cwd=".")

    [error] = [e for e in errors if e.field.endswith(key)]
    assert error.field == f"steps[inner-loop].{key}"
    assert "needs a top-level 'loop:' step" in error.message
    assert key in error.message


# ---------------------------------------------------------------------------
# Slice 952 — on_not_converging
# ---------------------------------------------------------------------------


def _checked_loop(**changes: object) -> dict[str, object]:
    """A loop that sets the key validly, with *changes*; a ``None`` change removes."""
    cfg: dict[str, object] = {
        "max": 2,
        "until": "review.pass",
        "commit_each_iteration": True,
        NOT_CONVERGING_KEY: "checkpoint",
        "steps": _REVIEW_BODY,
        **changes,
    }
    return {name: value for name, value in cfg.items() if value is not None}


def test_on_not_converging_on_a_top_level_loop_validates_and_parses() -> None:
    assert validate_pipeline(_definition("loop", "revise", _checked_loop()), cwd=".") == []

    config = parse_loop_config(_checked_loop())

    assert config.on_not_converging is LoopPauseBehavior.CHECKPOINT


def test_a_loop_without_on_not_converging_parses_as_none() -> None:
    assert parse_loop_config({"max": 2}).on_not_converging is None


_GATE_BODY: list[object] = [
    *_REVIEW_BODY,
    {"gate": {"policy": "findings-addressed", "review_from": "review-0"}},
]


@pytest.mark.parametrize(
    "changes",
    [
        pytest.param({"until": None}, id="no until"),
        pytest.param({"until": "action.success"}, id="until action.success"),
        pytest.param({"accept_if": "action.success"}, id="accept_if action.success"),
        pytest.param({"commit_each_iteration": None}, id="no round commit"),
        pytest.param({"steps": _GATE_BODY}, id="gate in the body"),
        pytest.param({NOT_CONVERGING_KEY: "fail"}, id="another value"),
    ],
)
def test_a_loop_that_cannot_be_checked_rejects(changes: dict[str, object]) -> None:
    definition = _definition("loop", "revise", _checked_loop(**changes))

    errors = validate_pipeline(definition, cwd=".")

    named = [e for e in errors if e.field == NOT_CONVERGING_KEY]
    assert named, errors
    assert all(NOT_CONVERGING_KEY in e.message and "'revise'" in e.message for e in named)


def test_on_not_converging_on_a_sub_field_loop_rejects_naming_the_step() -> None:
    definition = _definition(
        "review",
        "design-review",
        {"template": "slice", "loop": {"max": 2, NOT_CONVERGING_KEY: "checkpoint"}},
    )

    errors = validate_pipeline(definition, cwd=".")

    [error] = [e for e in errors if e.field.endswith(NOT_CONVERGING_KEY)]
    assert error.field == f"steps[design-review].loop.{NOT_CONVERGING_KEY}"
    assert "design-review" in error.message


def test_parsing_a_loop_with_action_success_as_accept_if_names_the_key() -> None:
    with pytest.raises(ValueError, match=NOT_CONVERGING_KEY):
        parse_loop_config(_checked_loop(accept_if="action.success"))


def _round_scope_errors(steps: list[dict[str, object]]) -> list[str]:
    cfg = _target_shape(steps=steps)
    errors = validate_pipeline(_pipeline_with_loop(cfg), cwd=".")
    return [e.message for e in errors if e.field == "round_scope"]


_GATE_STEP: dict[str, object] = {
    "gate": {"name": "settled", "review_from": "fresh-review", "policy": "findings-addressed"}
}
_REVISE_STEP: dict[str, object] = {"dispatch": {"name": "revise", "prompt": "fix the findings"}}


@pytest.mark.parametrize("scope", ["changes", "unreviewed"])
def test_round_scope_beside_a_findings_addressed_gate_rejects(scope: str) -> None:
    """954 D4: a review step with round rules and the gate cannot share a loop."""
    review: dict[str, object] = {
        "review": {"name": "fresh-review", "template": "code", "round_scope": scope}
    }
    messages = _round_scope_errors([_REVISE_STEP, review, _GATE_STEP])
    assert len(messages) == 1
    assert f"round_scope: {scope}" in messages[0]
    assert "fresh-review" in messages[0]
    assert "findings-addressed" in messages[0]


def test_round_scope_changes_in_a_phase_steps_review_beside_the_gate_rejects() -> None:
    phase: dict[str, object] = {
        "implement": {
            "name": "build",
            "phase": 6,
            "review": {"template": "code", "round_scope": "changes"},
        }
    }
    review: dict[str, object] = {"review": {"name": "fresh-review", "template": "code"}}
    messages = _round_scope_errors([phase, review, _GATE_STEP])
    assert len(messages) == 1
    assert "build" in messages[0]


def test_round_scope_changes_without_a_gate_validates() -> None:
    review: dict[str, object] = {
        "review": {"name": "fresh-review", "template": "code", "round_scope": "changes"}
    }
    cfg: dict[str, object] = {"max": 3, "until": "review.pass", "steps": [_REVISE_STEP, review]}
    errors = validate_pipeline(_pipeline_with_loop(cfg), cwd=".")
    assert [e for e in errors if e.field == "round_scope"] == []
