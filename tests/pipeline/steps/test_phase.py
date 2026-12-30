"""Tests for PhaseStepType."""

from __future__ import annotations

import pytest

from squadron.pipeline.commit_plan import CommitSubject
from squadron.pipeline.models import StepConfig
from squadron.pipeline.steps import StepTypeName
from squadron.pipeline.steps.phase import RULES_STEP_PARAM, ArtifactKind, PhaseStepType

_DESIGN_RULES: dict[str, object] = {RULES_STEP_PARAM: StepTypeName.DESIGN}


@pytest.fixture
def design_step() -> PhaseStepType:
    return PhaseStepType("design")


@pytest.fixture
def tasks_step() -> PhaseStepType:
    return PhaseStepType("tasks")


@pytest.fixture
def implement_step() -> PhaseStepType:
    return PhaseStepType("implement")


def _make_config(config: dict[str, object]) -> StepConfig:
    return StepConfig(step_type="design", name="test-step", config=config)


# --- step_type property ---


def test_step_type_design(design_step: PhaseStepType) -> None:
    assert design_step.step_type == "design"


def test_step_type_tasks(tasks_step: PhaseStepType) -> None:
    assert tasks_step.step_type == "tasks"


def test_step_type_implement(implement_step: PhaseStepType) -> None:
    assert implement_step.step_type == "implement"


# --- expected_artifact_kind property ---


@pytest.mark.parametrize(
    ("phase_name", "expected"),
    [
        ("design", ArtifactKind.DESIGN),
        ("tasks", ArtifactKind.TASKS),
        ("implement", None),
    ],
)
def test_expected_artifact_kind_mapping(phase_name: str, expected: ArtifactKind | None) -> None:
    assert PhaseStepType(phase_name).expected_artifact_kind == expected


def test_expected_artifact_kind_unmapped_phase_defaults_to_none() -> None:
    """A hypothetical future phase with no registered kind must not raise."""
    assert PhaseStepType("some-future-phase").expected_artifact_kind is None


# --- validate() ---


def test_validate_missing_phase(design_step: PhaseStepType) -> None:
    errors = design_step.validate(_make_config({}))
    assert len(errors) == 1
    assert errors[0].field == "phase"
    assert "required" in errors[0].message


def test_validate_phase_not_int(design_step: PhaseStepType) -> None:
    errors = design_step.validate(_make_config({"phase": "four"}))
    assert len(errors) == 1
    assert errors[0].field == "phase"
    assert "integer" in errors[0].message


def test_validate_valid_full_config(design_step: PhaseStepType) -> None:
    errors = design_step.validate(
        _make_config(
            {
                "phase": 4,
                "model": "opus",
                "review": "slice",
                "checkpoint": "on-concerns",
            }
        )
    )
    assert errors == []


def test_validate_invalid_review_type(design_step: PhaseStepType) -> None:
    errors = design_step.validate(_make_config({"phase": 4, "review": 42}))
    assert len(errors) == 1
    assert errors[0].field == "review"


def test_validate_review_dict_missing_template(design_step: PhaseStepType) -> None:
    errors = design_step.validate(_make_config({"phase": 4, "review": {"model": "opus"}}))
    assert len(errors) == 1
    assert errors[0].field == "review"
    assert "template" in errors[0].message


def test_validate_invalid_checkpoint(design_step: PhaseStepType) -> None:
    errors = design_step.validate(_make_config({"phase": 4, "checkpoint": "invalid-trigger"}))
    assert len(errors) == 1
    assert errors[0].field == "checkpoint"
    assert "not a valid" in errors[0].message


def test_validate_invalid_model(design_step: PhaseStepType) -> None:
    errors = design_step.validate(_make_config({"phase": 4, "model": 123}))
    assert len(errors) == 1
    assert errors[0].field == "model"


# --- expand() ---


def test_expand_full_config(design_step: PhaseStepType) -> None:
    """Full config produces 6-action sequence."""
    actions = design_step.expand(
        _make_config(
            {
                "phase": 4,
                "model": "opus",
                "review": "slice",
                "checkpoint": "on-concerns",
            }
        )
    )

    assert len(actions) == 7
    # cf switching rule: slice before phase (slice 195 D2).
    assert actions[0] == ("cf-op", {"operation": "set_slice", "slice": "{slice}"})
    assert actions[1] == ("cf-op", {"operation": "set_phase", "phase": 4})
    assert actions[2] == ("cf-op", {"operation": "build_context"})
    assert actions[3] == ("dispatch", {"model": "opus", "slice": "{slice}", **_DESIGN_RULES})
    assert actions[4] == (
        "review",
        {"template": "slice", "model": None, "slice": "{slice}"},
    )
    assert actions[5] == ("checkpoint", {"trigger": "on-concerns"})
    assert actions[6] == (
        "commit",
        {"commit_subject": CommitSubject.DESIGN, "slice": "{slice}", "review_template": "slice"},
    )


def test_expand_with_plan_sets_arch_first(design_step: PhaseStepType) -> None:
    """``plan:`` prepends set_arch: arch → slice → phase → build (D2)."""
    actions = design_step.expand(_make_config({"phase": 4, "plan": "{plan}", "slice": "{slice.index}"}))

    assert actions[:4] == [
        ("cf-op", {"operation": "set_arch", "plan": "{plan}"}),
        ("cf-op", {"operation": "set_slice", "slice": "{slice.index}"}),
        ("cf-op", {"operation": "set_phase", "phase": 4}),
        ("cf-op", {"operation": "build_context"}),
    ]


def test_expand_plan_without_slice_is_initiative_scoped(design_step: PhaseStepType) -> None:
    """Phase 2 has no slice: no set_slice, and every action targets the plan."""
    actions = design_step.expand(
        _make_config({"phase": 2, "plan": "{plan}", "review": {"template": "arch"}})
    )

    operations = [cfg.get("operation") for kind, cfg in actions if kind == "cf-op"]
    assert operations == ["set_arch", "set_phase", "build_context"]
    for kind, cfg in actions:
        assert "slice" not in cfg, kind
        if kind in ("dispatch", "review", "commit"):
            assert cfg["plan"] == "{plan}", kind


def test_expand_without_plan_has_no_set_arch(design_step: PhaseStepType) -> None:
    actions = design_step.expand(_make_config({"phase": 4}))

    operations = [cfg.get("operation") for kind, cfg in actions if kind == "cf-op"]
    assert operations == ["set_slice", "set_phase", "build_context"]


def test_validate_plan_must_be_scalar(design_step: PhaseStepType) -> None:
    assert design_step.validate(_make_config({"phase": 4, "plan": "{plan}"})) == []
    errors = design_step.validate(_make_config({"phase": 4, "plan": ["900"]}))
    assert [e.field for e in errors] == ["plan"]


def test_expand_review_as_dict(design_step: PhaseStepType) -> None:
    """Review as dict with template + model override."""
    actions = design_step.expand(
        _make_config(
            {
                "phase": 3,
                "review": {"template": "code", "model": "minimax2.7"},
            }
        )
    )

    review_action = actions[4]
    assert review_action == (
        "review",
        {"template": "code", "model": "minimax2.7", "slice": "{slice}"},
    )


def test_expand_no_review(design_step: PhaseStepType) -> None:
    """No review config omits review and checkpoint (5-action sequence)."""
    actions = design_step.expand(_make_config({"phase": 4}))

    assert len(actions) == 5
    action_types = [a[0] for a in actions]
    assert "review" not in action_types
    assert "checkpoint" not in action_types


def test_expand_review_no_checkpoint(design_step: PhaseStepType) -> None:
    """Review present but no checkpoint defaults trigger to 'never'."""
    actions = design_step.expand(_make_config({"phase": 4, "review": "slice"}))

    assert len(actions) == 7
    checkpoint = actions[5]
    assert checkpoint == ("checkpoint", {"trigger": "never"})


def test_expand_dispatch_model_from_config(design_step: PhaseStepType) -> None:
    actions = design_step.expand(_make_config({"phase": 4, "model": "opus"}))
    dispatch = actions[3]
    assert dispatch == ("dispatch", {"model": "opus", "slice": "{slice}", **_DESIGN_RULES})


def test_expand_dispatch_model_none(design_step: PhaseStepType) -> None:
    actions = design_step.expand(_make_config({"phase": 4}))
    dispatch = actions[3]
    assert dispatch == ("dispatch", {"model": None, "slice": "{slice}", **_DESIGN_RULES})


def test_expand_commit_names_its_subject_not_the_step(design_step: PhaseStepType) -> None:
    actions = design_step.expand(_make_config({"phase": 7}))
    commit = actions[-1]
    assert commit == ("commit", {"commit_subject": CommitSubject.DESIGN, "slice": "{slice}"})


@pytest.mark.parametrize(
    ("phase_name", "subject"),
    [
        ("design", CommitSubject.DESIGN),
        ("tasks", CommitSubject.TASKS),
        ("implement", CommitSubject.CODE),
    ],
)
def test_commit_subject_follows_the_phase(phase_name: str, subject: CommitSubject) -> None:
    actions = PhaseStepType(phase_name).expand(_make_config({"phase": 4}))
    assert actions[-1][1]["commit_subject"] == subject


def test_implement_checks_pending_decisions_right_after_set_slice() -> None:
    actions = PhaseStepType("implement").expand(_make_config({"phase": 6}))
    assert [(a[0], a[1].get("operation")) for a in actions[:4]] == [
        ("cf-op", "set_slice"),
        ("cf-op", "check_decisions"),
        ("cf-op", "set_phase"),
        ("cf-op", "build_context"),
    ]
    assert actions[1][1] == {"operation": "check_decisions", "slice": "{slice}"}


@pytest.mark.parametrize("phase_name", ["design", "tasks"])
def test_only_implement_checks_pending_decisions(phase_name: str) -> None:
    actions = PhaseStepType(phase_name).expand(_make_config({"phase": 4}))
    assert all(a[1].get("operation") != "check_decisions" for a in actions)


def test_initiative_scoped_implement_has_no_decision_check() -> None:
    actions = PhaseStepType("implement").expand(_make_config({"phase": 6, "plan": "{plan}"}))
    assert all(a[1].get("operation") != "check_decisions" for a in actions)


def test_initiative_scoped_step_commits_the_architecture() -> None:
    actions = PhaseStepType("design").expand(_make_config({"phase": 2, "plan": "{plan}"}))
    assert actions[-1] == (
        "commit",
        {"commit_subject": CommitSubject.ARCHITECTURE, "plan": "{plan}"},
    )


def test_commit_carries_the_review_template_from_a_dict_review(design_step: PhaseStepType) -> None:
    actions = design_step.expand(
        _make_config({"phase": 4, "review": {"template": "tasks", "model": "opus"}})
    )
    assert actions[-1][1]["review_template"] == "tasks"


def test_expand_uses_step_config_slice_when_present(design_step: PhaseStepType) -> None:
    """A step-level 'slice' override (e.g. '{slice.index}' in an each-loop)
    propagates into every action tuple that carries a slice reference,
    instead of the bare '{slice}' default."""
    actions = design_step.expand(_make_config({"phase": 4, "slice": "{slice.index}"}))
    dispatch = next(a for a in actions if a[0] == "dispatch")
    set_slice = next(a for a in actions if a[0] == "cf-op" and a[1].get("operation") == "set_slice")
    commit = actions[-1]
    assert dispatch[1]["slice"] == "{slice.index}"
    assert set_slice[1]["slice"] == "{slice.index}"
    assert commit[1]["slice"] == "{slice.index}"


def test_expand_review_includes_slice_placeholder(design_step: PhaseStepType) -> None:
    """Review action tuple includes 'slice' placeholder when review is configured."""
    actions = design_step.expand(_make_config({"phase": 4, "review": "code"}))
    review_action = next(a for a in actions if a[0] == "review")
    assert "slice" in review_action[1]
    assert review_action[1]["slice"] == "{slice}"


def test_expand_no_review_has_no_review_action(design_step: PhaseStepType) -> None:
    """No review sub-field means no review action in the output."""
    actions = design_step.expand(_make_config({"phase": 4}))
    action_types = [a[0] for a in actions]
    assert "review" not in action_types


def test_expand_forwards_pre_emption_fragment(design_step: PhaseStepType) -> None:
    """324: present in step config -> present in the expanded dispatch config."""
    actions = design_step.expand(_make_config({"phase": 4, "pre_emption_fragment": "/tmp/frag.md"}))
    assert actions[3] == (
        "dispatch",
        {
            "model": None,
            "slice": "{slice}",
            **_DESIGN_RULES,
            "pre_emption_fragment": "/tmp/frag.md",
        },
    )


def test_validate_pre_emption_fragment_non_string(design_step: PhaseStepType) -> None:
    errors = design_step.validate(_make_config({"phase": 4, "pre_emption_fragment": 42}))
    assert len(errors) == 1
    assert errors[0].field == "pre_emption_fragment"


# --- allowed_tools validation (slice 263) ---


def test_validate_accepts_known_tools(design_step: PhaseStepType) -> None:
    config = _make_config({"phase": 4, "allowed_tools": ["read_file", "write_file"]})
    assert design_step.validate(config) == []


def test_validate_rejects_unknown_tool(design_step: PhaseStepType) -> None:
    errors = design_step.validate(_make_config({"phase": 4, "allowed_tools": ["read_fil"]}))
    assert len(errors) == 1
    assert errors[0].field == "allowed_tools"
    assert "read_fil" in errors[0].message
    assert errors[0].action_type == "design"


def test_expand_forwards_allowed_tools(design_step: PhaseStepType) -> None:
    """263: declared tools land on the dispatch action and nowhere else."""
    actions = design_step.expand(
        _make_config({"phase": 4, "review": "some-template", "allowed_tools": ["write_file"]})
    )
    assert actions[3] == (
        "dispatch",
        {"model": None, "slice": "{slice}", **_DESIGN_RULES, "allowed_tools": ["write_file"]},
    )
    for action_type, action_config in actions:
        if action_type != "dispatch":
            assert "allowed_tools" not in action_config


def test_expand_omits_allowed_tools_when_absent(design_step: PhaseStepType) -> None:
    actions = design_step.expand(_make_config({"phase": 4}))
    assert "allowed_tools" not in actions[3][1]


@pytest.mark.parametrize(
    "phase_name", [StepTypeName.DESIGN, StepTypeName.TASKS, StepTypeName.IMPLEMENT]
)
def test_dispatch_carries_its_rules_step(phase_name: StepTypeName) -> None:
    """Slice 935: the phase's kind travels to dispatch to select project rules."""
    actions = PhaseStepType(phase_name).expand(_make_config({"phase": 6}))
    dispatch = next(cfg for action_type, cfg in actions if action_type == "dispatch")
    assert dispatch[RULES_STEP_PARAM] is phase_name


def test_expand_review_dict_forwards_round_scope(design_step: PhaseStepType) -> None:
    """954 D4: the embedded review's round_scope reaches the review action's params."""
    actions = design_step.expand(
        _make_config({"phase": 3, "review": {"template": "code", "round_scope": "changes"}})
    )
    assert actions[4][1]["round_scope"] == "changes"


def test_expand_review_dict_without_round_scope_is_unchanged(design_step: PhaseStepType) -> None:
    actions = design_step.expand(_make_config({"phase": 3, "review": {"template": "code"}}))
    assert "round_scope" not in actions[4][1]


def test_validate_refuses_an_unknown_round_scope_in_the_embedded_review(
    design_step: PhaseStepType,
) -> None:
    errors = design_step.validate(
        _make_config({"phase": 4, "review": {"template": "code", "round_scope": "nope"}})
    )
    assert len(errors) == 1
    assert errors[0].field == "review"
    assert "round_scope" in errors[0].message
