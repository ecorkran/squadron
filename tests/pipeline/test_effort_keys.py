"""``effort:`` on pipeline steps: what each type forwards and what the loader refuses (958 D2)."""

from __future__ import annotations

from pathlib import Path

import pytest

from squadron.pipeline.executor import resolve_placeholders
from squadron.pipeline.loader import validate_pipeline
from squadron.pipeline.models import PipelineDefinition, StepConfig
from squadron.pipeline.step_effort import STEP_EFFORT_KEY
from squadron.pipeline.steps import bootstrap_step_types, get_step_type
from squadron.recipes.recipe_search import PROJECT_RECIPES_DIR

bootstrap_step_types()

LEVELS = "valid: none, low, medium, high, xhigh"
REVIEW_BLOCK = {"template": "code", "effort": "high"}
# A valid config of each step type that takes the key, and the action its own level goes to.
TAKES_EFFORT: dict[str, tuple[dict[str, object], str]] = {
    "dispatch": ({"prompt": "p"}, "dispatch"),
    "summary": ({"template": "minimal-sdk"}, "summary"),
    "review": ({"template": "code"}, "review"),
    "design": ({"phase": 4}, "dispatch"),
    "tasks": ({"phase": 5}, "dispatch"),
    "implement": ({"phase": 6}, "dispatch"),
    "fix": ({"issue": "3", "commit-to": "current"}, "dispatch"),
}
HAS_REVIEW_BLOCK = ["design", "tasks", "implement", "fix"]
DISPATCH = {"dispatch": {"name": "inner", "prompt": "p"}}


def _levels(step_type: str, config: dict[str, object]) -> dict[str, object]:
    """Each action's ``step_effort``, for the actions that have the key."""
    step = StepConfig(step_type=step_type, name="s", config=config)
    actions = get_step_type(step_type).expand(step)
    return {action: cfg[STEP_EFFORT_KEY] for action, cfg in actions if STEP_EFFORT_KEY in cfg}


def _errors(
    *steps: tuple[str, dict[str, object]],
    params: dict[str, object] | None = None,
    strict: bool = False,
    cwd: str = ".",
) -> list[tuple[str, str]]:
    definition = PipelineDefinition(
        name="t",
        description="t",
        params=params or {},
        steps=[
            StepConfig(step_type=kind, name=f"s{i}", config=cfg) for i, (kind, cfg) in enumerate(steps)
        ],
    )
    return [(e.field, e.message) for e in validate_pipeline(definition, strict=strict, cwd=cwd)]


def _in_branch(kind: str, config: dict[str, object]) -> list[tuple[str, dict[str, object]]]:
    """The step, between the branch steps an ``implement`` needs."""
    if kind != "implement":
        return [(kind, config)]
    merge: dict[str, object] = {"op": "merge", "accept": "review.pass"}
    return [("branch", {"op": "enter"}), (kind, config), ("branch", merge)]


@pytest.mark.parametrize("step_type", TAKES_EFFORT)
def test_the_key_goes_to_the_steps_own_model_call(step_type: str) -> None:
    config, action = TAKES_EFFORT[step_type]

    assert _levels(step_type, {**config, "effort": "low"}) == {action: "low"}
    assert _levels(step_type, config) == {}


@pytest.mark.parametrize("step_type", HAS_REVIEW_BLOCK)
def test_a_review_block_has_its_own_level(step_type: str) -> None:
    config, _ = TAKES_EFFORT[step_type]

    assert _levels(step_type, {**config, "review": REVIEW_BLOCK}) == {"review": "high"}
    both = {**config, "effort": "low", "review": REVIEW_BLOCK}
    assert _levels(step_type, both) == {"dispatch": "low", "review": "high"}
    assert _levels(step_type, {**config, "effort": "low", "review": "code"}) == {"dispatch": "low"}


def test_an_effort_param_reaches_only_the_step_that_uses_it() -> None:
    """The executor merges the params under each action's config."""
    params: dict[str, object] = {"effort": "low"}
    merged: list[dict[str, object]] = []
    for config in ({"prompt": "p", "effort": "{effort}"}, {"prompt": "p"}):
        step = StepConfig(step_type="dispatch", name="s", config=dict(config))
        ((_, action),) = get_step_type("dispatch").expand(step)
        merged.append({**params, **resolve_placeholders(action, params)})

    assert [config.get(STEP_EFFORT_KEY) for config in merged] == ["low", None]


@pytest.mark.parametrize("step_type", TAKES_EFFORT)
def test_strict_validation_knows_the_key(step_type: str) -> None:
    config = {**TAKES_EFFORT[step_type][0], "effort": "low"}
    if step_type in HAS_REVIEW_BLOCK:
        config["review"] = REVIEW_BLOCK
    assert _errors(*_in_branch(step_type, config), strict=True) == []


@pytest.mark.parametrize(
    ("step_type", "config"),
    [
        ("compact", {}),
        ("devlog", {"mode": "auto"}),
        ("loop", {"max": 2, "steps": [DISPATCH]}),
        ("each", {"source": "cf.slices()", "as": "s", "steps": [DISPATCH]}),
        ("fan_out", {"models": ["sonnet"], "inner": DISPATCH}),
    ],
)
@pytest.mark.parametrize("level", ["low", ""])
def test_the_key_where_nothing_reads_it_is_an_error(
    step_type: str, config: dict[str, object], level: str
) -> None:
    assert _errors((step_type, {**config, "effort": level})) == [
        ("steps[s0].effort", f"'effort' has no effect on a {step_type} step")
    ]


def test_the_key_on_a_gate_is_an_error() -> None:
    dispatch: dict[str, object] = {"prompt": "p"}
    gate: dict[str, object] = {"policy": "most-severe", "judge_from": "s0", "review_from": "s1"}
    errors = _errors(
        ("dispatch", dispatch), ("dispatch", dispatch), ("gate", {**gate, "effort": "low"})
    )

    assert errors == [("steps[s2].effort", "'effort' has no effect on a gate step")]


def test_the_key_on_a_restoring_summary_is_an_error() -> None:
    assert _errors(("summary", {"restore": True, "effort": "low"})) == [
        ("steps[s0].effort", "'effort' has no effect on a summary step with 'restore: true'")
    ]


@pytest.mark.parametrize("level", ["hgh", 3, "LOW"])
def test_a_value_that_is_no_level_is_an_error(level: object) -> None:
    assert _errors(("dispatch", {"prompt": "p", "effort": level})) == [
        ("steps[s0].effort", f"unknown effort '{level}'; {LEVELS}")
    ]


def test_a_bad_param_default_is_an_error() -> None:
    errors = _errors(("dispatch", {"prompt": "p", "effort": "{effort}"}), params={"effort": "hgh"})
    assert errors == [("steps[s0].effort", f"unknown effort 'hgh'; {LEVELS}")]


@pytest.mark.parametrize("step_type", HAS_REVIEW_BLOCK)
def test_a_bad_level_in_a_review_block_is_an_error(step_type: str) -> None:
    config = {**TAKES_EFFORT[step_type][0], "review": {"template": "code", "effort": "hgh"}}
    ((field, message),) = _errors(*_in_branch(step_type, config))

    assert field.endswith(".review.effort")
    assert message == f"unknown effort 'hgh'; {LEVELS}"


@pytest.mark.parametrize("container", ["loop", "each", "fan_out", "loop in each", "resolve"])
def test_a_bad_level_inside_a_container_is_an_error(container: str) -> None:
    bad: dict[str, object] = {"dispatch": {"name": "inner", "prompt": "p", "effort": "hgh"}}
    loop: dict[str, object] = {"max": 2, "steps": [bad]}
    each: dict[str, object] = {"source": "cf.slices()", "as": "s"}
    step: tuple[str, dict[str, object]]
    match container:
        case "fan_out":
            step = ("fan_out", {"models": ["sonnet"], "inner": bad})
        case "loop":
            step = ("loop", loop)
        case "each":
            step = ("each", {**each, "steps": [bad]})
        case "loop in each":
            step = ("each", {**each, "steps": [{"loop": {"name": "rounds", **loop}}]})
        case _:
            resolving: dict[str, object] = {"commit_each_iteration": True, "resolve": {"effort": "hgh"}}
            step = ("loop", {"max": 2, "steps": [DISPATCH], **resolving})

    field = "steps[s0].resolve.effort" if container == "resolve" else "steps[inner].effort"
    assert (field, f"unknown effort 'hgh'; {LEVELS}") in _errors(step)


@pytest.mark.parametrize(
    ("level", "params"),
    [
        ("", {}),
        (None, {}),
        ("none", {}),
        ("{effort}", {"effort": ""}),
        ("{effort}", {"effort": "low"}),
        ("{effort}", {"effort": "required"}),
    ],
)
def test_accepted_values(level: object, params: dict[str, object]) -> None:
    assert _errors(("dispatch", {"prompt": "p", "effort": level}), params=params) == []


@pytest.fixture
def plain_command_recipe(tmp_path: Path) -> str:
    """A project with the recipe ``mine``: ``/code-review`` on an alias that sets no level."""
    recipes = tmp_path / PROJECT_RECIPES_DIR
    recipes.mkdir(parents=True)
    options = "reviewer_options: {sonnet: {command: code-review}}\n"
    (recipes / "mine.yaml").write_text(f"name: mine\nreviewers: [sonnet]\n{options}")
    return str(tmp_path)


@pytest.mark.parametrize(
    ("level", "accepted"), [("low", True), ("{effort}", True), ("none", False), (None, False)]
)
@pytest.mark.parametrize("place", ["step", "block"])
def test_a_command_reviewer_can_take_its_level_from_the_step(
    plain_command_recipe: str, level: str | None, accepted: bool, place: str
) -> None:
    review: dict[str, object] = {"template": "code", "model": "mine", "effort": level}
    fix = {**TAKES_EFFORT["fix"][0], "review": review}
    step: tuple[str, dict[str, object]] = ("review", review) if place == "step" else ("fix", fix)

    errors = _errors(step, params={"effort": ""}, cwd=plain_command_recipe)

    assert (errors == []) is accepted, errors
    if not accepted:
        assert "effort level" in errors[0][1]
