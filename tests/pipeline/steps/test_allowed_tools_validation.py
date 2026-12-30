"""Unit tests for validate_allowed_tools (slice 263, task 2)."""

from __future__ import annotations

from types import SimpleNamespace
from unittest.mock import patch

import pytest

from squadron import tools
from squadron.pipeline.loader import validate_pipeline
from squadron.pipeline.models import PipelineDefinition, StepConfig
from squadron.pipeline.steps import StepType
from squadron.pipeline.steps.dispatch import DispatchStepType
from squadron.pipeline.steps.loop import LoopStepType
from squadron.pipeline.steps.phase import PhaseStepType
from squadron.pipeline.steps.review import ReviewStepType
from squadron.pipeline.steps.summary import SummaryStepType
from squadron.pipeline.steps.utils import validate_allowed_tools
from squadron.providers.base import ProviderCapabilities


def _step(config: dict[str, object]) -> StepConfig:
    return StepConfig(step_type="dispatch", name="test-dispatch", config=config)


def test_absent_field_returns_no_errors() -> None:
    assert validate_allowed_tools(_step({"prompt": "hi"}), "dispatch") == []


def test_valid_tool_names_return_no_errors() -> None:
    step = _step({"allowed_tools": ["read_file", "write_file"]})
    assert validate_allowed_tools(step, "dispatch") == []


def test_non_list_value_returns_type_error() -> None:
    # `allowed_tools: read_file` without brackets is the common YAML mistake.
    errors = validate_allowed_tools(_step({"allowed_tools": "read_file"}), "dispatch")
    assert len(errors) == 1
    assert errors[0].field == "allowed_tools"
    assert "list" in errors[0].message


def test_list_with_non_string_returns_type_error() -> None:
    errors = validate_allowed_tools(_step({"allowed_tools": ["read_file", 42]}), "dispatch")
    assert len(errors) == 1
    assert errors[0].field == "allowed_tools"
    assert "42" in errors[0].message


def test_unknown_tool_name_returns_error() -> None:
    errors = validate_allowed_tools(_step({"allowed_tools": ["read_fil"]}), "dispatch")
    assert len(errors) == 1
    assert "read_fil" in errors[0].message
    # The message must also point at what is available.
    for registered in tools.list_tools():
        assert registered in errors[0].message


def test_two_unknown_names_return_two_errors() -> None:
    step = _step({"allowed_tools": ["read_fil", "writ_file"]})
    errors = validate_allowed_tools(step, "dispatch")
    assert len(errors) == 2
    assert "read_fil" in errors[0].message
    assert "writ_file" in errors[1].message


def test_error_carries_action_type() -> None:
    errors = validate_allowed_tools(_step({"allowed_tools": ["nope"]}), "design")
    assert errors[0].action_type == "design"


def test_non_string_and_unknown_names_accumulate() -> None:
    """Review finding 4: a bad element must not hide the errors after it."""
    step = _step({"allowed_tools": [42, "read_fil", "read_file"]})
    errors = validate_allowed_tools(step, "dispatch")
    assert len(errors) == 2
    assert "42" in errors[0].message
    assert "read_fil" in errors[1].message


# --- tool groups (slice 268 D1) ---


@pytest.mark.parametrize(
    ("step_type", "config"),
    [
        (DispatchStepType(), {"prompt": "hi"}),
        (PhaseStepType("design"), {"phase": 4}),
        (ReviewStepType(), {"template": "slice"}),
        (SummaryStepType(), {}),
    ],
    ids=["dispatch", "phase", "review", "summary"],
)
def test_groups_validate_on_every_step_type(step_type: StepType, config: dict[str, object]) -> None:
    errors = step_type.validate(_step({**config, "allowed_tools": ["read", "write"]}))
    assert [e for e in errors if e.field == "allowed_tools"] == []


def test_a_group_name_without_brackets_is_still_a_type_error() -> None:
    errors = validate_allowed_tools(_step({"allowed_tools": "read"}), "dispatch")
    assert len(errors) == 1
    assert "must be a list" in errors[0].message


def test_unknown_group_like_name_lists_tools_and_groups() -> None:
    errors = validate_allowed_tools(_step({"allowed_tools": ["reed"]}), "dispatch")
    assert len(errors) == 1
    assert "'reed'" in errors[0].message
    assert str(tools.list_tools()) in errors[0].message
    assert "['read', 'shell', 'write']" in errors[0].message


def test_empty_list_still_reaches_the_isolation_check() -> None:
    config: dict[str, object] = {"prompt": "x", "model": "sonnet", "allowed_tools": []}
    definition = PipelineDefinition(
        name="p",
        description="",
        params={},
        steps=[StepConfig(step_type="dispatch", name="answer", config=config)],
    )
    capabilities = ProviderCapabilities(can_read_files=True, honors_empty_tools=False)
    with patch(
        "squadron.pipeline.isolation_validation.get_provider",
        return_value=SimpleNamespace(capabilities=capabilities),
    ):
        errors = validate_pipeline(definition, strict=True, cwd=".")

    assert validate_allowed_tools(definition.steps[0], "dispatch") == []
    assert any("cannot run with none" in e.message for e in errors)


def _loop_with_resolve(allowed_tools: list[str]) -> StepConfig:
    return StepConfig(
        step_type="loop",
        name="revise",
        config={
            "max": 2,
            "until": "review.pass",
            "commit_each_iteration": True,
            "steps": [{"review": {"template": "slice"}}],
            "resolve": {"allowed_tools": allowed_tools},
        },
    )


def test_group_in_a_loop_resolve_block_validates() -> None:
    assert LoopStepType().validate(_loop_with_resolve(["read", "write"])) == []


def test_unknown_name_in_a_loop_resolve_block_is_reported() -> None:
    errors = LoopStepType().validate(_loop_with_resolve(["reed"]))
    assert any("'reed'" in e.message for e in errors)
