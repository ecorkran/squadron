"""Every built-in pipeline loads, validates, and classifies without --model.

``sq run`` classifies a pipeline before any step runs; a built-in that only
passes with a CLI model override fails for every user who omits it.
"""

from __future__ import annotations

from collections.abc import Iterator
from dataclasses import replace
from pathlib import Path
from typing import cast

import pytest

import squadron.cli.commands.run  # noqa: F401  # registers step and action types
from squadron.data import data_dir
from squadron.models.aliases import resolve_model_alias
from squadron.pipeline.classification import classify_pipeline
from squadron.pipeline.executor import resolve_placeholders
from squadron.pipeline.intelligence.pools.backend import DefaultPoolBackend
from squadron.pipeline.loader import load_pipeline, validate_pipeline
from squadron.pipeline.loop_config import (
    NOT_CONVERGING_KEY,
    PARENT_CONFLICT_KEY,
    LoopPauseBehavior,
)
from squadron.pipeline.models import PipelineDefinition, StepConfig, ValidationError
from squadron.pipeline.resolver import ModelResolver
from squadron.pipeline.steps import bootstrap_step_types, get_step_type, unpack_inner_steps
from squadron.providers.profiles import is_sdk_profile

_BUILTIN_PIPELINES = sorted(p.stem for p in (data_dir() / "pipelines").glob("*.yaml"))


def test_builtin_pipelines_found() -> None:
    assert _BUILTIN_PIPELINES, f"no pipelines under {Path(data_dir()) / 'pipelines'}"


@pytest.mark.parametrize("name", _BUILTIN_PIPELINES)
def test_builtin_pipeline_validates_and_classifies(name: str) -> None:
    definition = load_pipeline(name)
    assert validate_pipeline(definition, cwd=".") == []

    pool_backend = DefaultPoolBackend()
    resolver = ModelResolver(pipeline_model=definition.model, pool_backend=pool_backend)
    classify_pipeline(definition, resolver, pool_backend, cwd=".")


@pytest.mark.parametrize("name", _BUILTIN_PIPELINES)
def test_builtin_pipeline_passes_strict_validation(name: str) -> None:
    """Slice 949 Success Criterion 8: no built-in carries a key its step type ignores."""
    assert validate_pipeline(load_pipeline(name), strict=True, cwd=".") == []


def test_implement_plan_params_and_shape() -> None:
    """slice 197 D1."""
    definition = load_pipeline("implement-plan")
    assert definition.params == {
        "plan": "required",
        "model": "opus-high",
        "review-model": "sonnet-high-behavior",
        "max-revisions": "2",
        "merge-attempts": "3",
        "pass-threshold": "review.pass",
        "accept-threshold": "review.concerns_or_better",
        "merge": "true",
    }
    (each,) = definition.steps
    assert (each.step_type, each.name) == ("each", "slices")
    assert each.config["source"] == 'cf.slices_ready_to_implement("{plan}", "{accept-threshold}")'
    assert each.config["on_item_failure"] == "continue"
    body = [next(iter(s)) for s in each.config["steps"]]  # type: ignore[union-attr]
    assert body == ["summary", "branch", "implement", "dispatch", "loop", "devlog", "loop"]


@pytest.mark.parametrize("name", ["P6", "P56", "P456", "implement", "implement-plan"])
def test_code_writer_default_of_each_pipeline(name: str) -> None:
    assert load_pipeline(name).params["model"] == "opus-high"


# (pipeline, the param that names its code reviewer, the shipped default) per D10 of slice 437.
_CODE_REVIEWERS = [
    ("P6", "review-model", "sonnet-high-behavior"),
    ("implement", "review-model", "sonnet-high-behavior"),
    ("implement-plan", "review-model", "sonnet-high-behavior"),
    ("review", "model", "sonnet-high-behavior"),
    # P56 and P456 also review documents, so their code reviewer has its own param (#390).
    ("P56", "code-review-model", "sonnet-high-behavior"),
    ("P456", "code-review-model", "sonnet-high-behavior"),
]
_CODE_REVIEWER_PARAM = {name: param for name, param, _ in _CODE_REVIEWERS}
_DOCUMENT_REVIEWER_PARAM = "review-model"


@pytest.mark.parametrize(("name", "param", "expected"), _CODE_REVIEWERS)
def test_code_reviewer_default_of_each_pipeline(name: str, param: str, expected: str) -> None:
    assert load_pipeline(name).params[param] == expected


def _review_configs(value: object) -> list[dict[str, object]]:
    """Every ``review: {template: ..., model: ...}`` mapping anywhere under *value*."""
    found: list[dict[str, object]] = []
    if isinstance(value, dict):
        for key, child in value.items():  # type: ignore[union-attr]
            if key == "review" and isinstance(child, dict) and "template" in child:
                found.append(child)  # type: ignore[arg-type]
            found.extend(_review_configs(child))
    elif isinstance(value, list):
        for child in value:  # type: ignore[union-attr]
            found.extend(_review_configs(child))
    return found


_FIRST_REVIEWER_PARAM = "first-review-model"
_FIRST_REVIEW_PIPELINES = ("P4", "P5", "P45", "P456", "P56")
_UNCHANGED_PIPELINES = ("P2", "slices-plan", "tasks-plan", "P6", "implement", "implement-plan")
_PHASE_STEPS = ("design", "tasks")


def _phase_step_reviews(steps: list[dict[str, object]]) -> list[dict[str, object]]:
    return [
        step[key]["review"]  # type: ignore[index]
        for step in steps
        for key in _PHASE_STEPS
        if key in step
    ]


def _loop_document_reviews(steps: list[dict[str, object]]) -> list[dict[str, object]]:
    loops = [step["loop"] for step in steps if "loop" in step]
    return [r for r in _review_configs(loops) if r["template"] != "code"]


@pytest.mark.parametrize("name", _FIRST_REVIEW_PIPELINES)
def test_first_review_loop_and_code_reviews_use_separate_params(name: str) -> None:
    """Slice 435 D11 (replaces #390's rule that no document review uses a recipe): a design
    or tasks step's own review uses first-review-model, a revise loop's document review uses
    review-model, and the code reviews use code-review-model."""
    params = load_pipeline(name).params
    assert params[_FIRST_REVIEWER_PARAM] == "haiku-xhigh-x2"
    assert params[_DOCUMENT_REVIEWER_PARAM] == "haiku-xhigh"
    steps = _raw_steps(name)
    first = _phase_step_reviews(steps)
    assert first and {r["model"] for r in first} == {f"{{{_FIRST_REVIEWER_PARAM}}}"}
    looped = _loop_document_reviews(steps)
    assert looped and {r["model"] for r in looped} == {f"{{{_DOCUMENT_REVIEWER_PARAM}}}"}
    if name in _CODE_REVIEWER_PARAM:
        code = [r for r in _review_configs(steps) if r["template"] == "code"]
        assert code and {r["model"] for r in code} == {f"{{{_CODE_REVIEWER_PARAM[name]}}}"}


_DOCUMENT_PASS_PARAM = "document-pass-threshold"


def _is_code_loop(loop: dict[str, object]) -> bool:
    return any(r["template"] == "code" for r in _review_configs(loop))


def _merge_step(loop: object) -> dict[str, object] | None:
    """The ``branch: merge`` config in a raw loop's body, which makes it a merge loop (204 D6)."""
    body = cast("list[dict[str, dict[str, object]]]", cast("dict[str, object]", loop)["steps"])
    branches = [step["branch"] for step in body if "branch" in step]
    return next((branch for branch in branches if branch["op"] == "merge"), None)


@pytest.mark.parametrize("name", _FIRST_REVIEW_PIPELINES)
def test_document_loops_stop_at_concerns_and_code_loops_at_pass(name: str) -> None:
    """A design or tasks loop stops once its review is CONCERNS or better, and its resolve
    step applies what is left; a code loop still revises until PASS."""
    params = load_pipeline(name).params
    assert params[_DOCUMENT_PASS_PARAM] == "review.concerns_or_better"
    loops = [s["loop"] for s in _raw_steps(name) if "loop" in s and _merge_step(s["loop"]) is None]
    for loop in loops:
        assert isinstance(loop, dict)
        expected = "{pass-threshold}" if _is_code_loop(loop) else f"{{{_DOCUMENT_PASS_PARAM}}}"  # type: ignore[arg-type]
        assert loop["until"] == expected
    if not any(_is_code_loop(loop) for loop in loops):  # type: ignore[arg-type]
        assert "pass-threshold" not in params
    else:
        assert params["pass-threshold"] == "review.pass"


@pytest.mark.parametrize("name", _UNCHANGED_PIPELINES)
def test_other_pipelines_declare_no_first_review_model(name: str) -> None:
    assert _FIRST_REVIEWER_PARAM not in load_pipeline(name).params


# ---------------------------------------------------------------------------
# Drift: single-slice code pipelines run the implement-plan body (slice 197 D10)
# ---------------------------------------------------------------------------

_SINGLE_SLICE_CODE_PIPELINES = ("P6", "implement", "P56", "P456")
# Keys that legitimately differ: the batch names its plan and item, a single-slice
# run uses the run's {slice}; the batch flags on exhaust where a single run pauses; and
# P6, P56 and P456 set round_scope on their code reviews where implement-plan does not (954 D3).
_NORMALIZED_KEYS = frozenset({"slice", "plan", "on_exhaust", "round_scope"})


def _raw_steps(name: str) -> list[dict[str, object]]:
    import yaml

    text = (data_dir() / "pipelines" / f"{name}.yaml").read_text()
    return yaml.safe_load(text)["steps"]


def _normalize(value: object) -> object:
    if value == {"devlog": "auto"}:  # scalar shorthand for {mode: auto}
        return {"devlog": {"mode": "auto"}}
    if isinstance(value, dict):
        return {
            k: _normalize(v)
            for k, v in value.items()  # type: ignore[union-attr]
            if k not in _NORMALIZED_KEYS
        }
    if isinstance(value, list):
        return [_normalize(v) for v in value]  # type: ignore[union-attr]
    return value


def _enter_through_merge(steps: list[dict[str, object]]) -> list[dict[str, object]]:
    def op(step: dict[str, object]) -> object:
        branch = step.get("branch")
        return branch.get("op") if isinstance(branch, dict) else None  # type: ignore[union-attr]

    start = next(i for i, s in enumerate(steps) if op(s) == "enter")
    end = next(i for i, s in enumerate(steps) if "loop" in s and _merge_step(s["loop"]) is not None)
    return steps[start : end + 1]


def _batch_body() -> list[dict[str, object]]:
    (each,) = _raw_steps("implement-plan")
    return each["each"]["steps"]  # type: ignore[index]


def _with_code_reviewer_named(value: object, param: str) -> object:
    """*value* with the placeholder of the pipeline's code-reviewer param made generic.

    The param's name legitimately differs (#390); which steps use it must not.
    """
    if value == f"{{{param}}}":
        return "{<code reviewer>}"
    if isinstance(value, dict):
        return {
            k: _with_code_reviewer_named(v, param)
            for k, v in value.items()  # type: ignore[union-attr]
        }
    if isinstance(value, list):
        return [_with_code_reviewer_named(v, param) for v in value]  # type: ignore[union-attr]
    return value


@pytest.mark.parametrize("name", _SINGLE_SLICE_CODE_PIPELINES)
def test_single_slice_code_pipelines_match_the_batch_body(name: str) -> None:
    own = _normalize(_enter_through_merge(_raw_steps(name)))
    batch = _normalize(_enter_through_merge(_batch_body()))
    assert _with_code_reviewer_named(own, _CODE_REVIEWER_PARAM[name]) == (
        _with_code_reviewer_named(batch, _CODE_REVIEWER_PARAM["implement-plan"])
    )


# (pipeline, how its steps name the slice, what running out of rounds does) per 204 D6.
_MERGE_LOOPS = [
    *((name, "{slice}", "checkpoint") for name in _SINGLE_SLICE_CODE_PIPELINES),
    ("implement-plan", "{slice.index}", "fail"),
]


@pytest.mark.parametrize(("name", "slice_ref", "on_exhaust"), _MERGE_LOOPS)
def test_the_merge_loop_of_each_code_pipeline(name: str, slice_ref: str, on_exhaust: str) -> None:
    """The drift test above drops the keys that differ; this pins them, and the whole loop."""
    steps = _batch_body() if name == "implement-plan" else _raw_steps(name)
    named: dict[str, object] = {"slice": slice_ref} if name == "implement-plan" else {}
    [loop] = [s["loop"] for s in steps if "loop" in s and _merge_step(s["loop"]) is not None]

    assert load_pipeline(name).params["merge-attempts"] == "3"
    assert loop == {
        "name": "merge",
        "when": "{merge}",
        "max": "{merge-attempts}",
        "until": "action.success",
        "on_exhaust": on_exhaust,
        "steps": [
            {"dispatch": {"name": "fix", "model": "{model}", "feedback": "merge"}},
            {"branch": {"op": "update", **named}},
            {"checks": None},
            {
                "review": {
                    "template": "code",
                    "model": f"{{{_CODE_REVIEWER_PARAM[name]}}}",
                    "slice": slice_ref,
                    "round_scope": "unreviewed",
                }
            },
            {"branch": {"op": "merge", "accept": "{accept-threshold}", **named}},
        ],
    }


# ---------------------------------------------------------------------------
# Removed squash step
# ---------------------------------------------------------------------------


def test_no_builtin_pipeline_has_a_squash_step() -> None:
    for path in sorted((data_dir() / "pipelines").glob("*.yaml")):
        assert "squash:" not in path.read_text(), path.name


def test_a_pipeline_with_a_squash_step_is_told_to_delete_it() -> None:
    definition = PipelineDefinition(
        name="old",
        description="",
        params={},
        steps=[StepConfig(step_type="squash", name="squash-0", config={})],
    )
    messages = [e.message for e in validate_pipeline(definition, cwd=".")]
    assert any("removed in 0.24.12" in m and "delete it" in m for m in messages)


# ---------------------------------------------------------------------------
# Parent-conflict and not-converging pauses: design loops only (slice 438 D3, D4; 952 D3)
# ---------------------------------------------------------------------------


def _loops_pausing_on(name: str, key: str) -> list[tuple[object, object]]:
    """(loop name, revised artifact) of each loop in *name* that sets *key*."""
    found: list[tuple[object, object]] = []

    def walk(value: object) -> None:
        if isinstance(value, dict):
            node = cast(dict[str, object], value)
            if key in node:
                assert node[key] == LoopPauseBehavior.CHECKPOINT
                body = cast(list[dict[str, dict[str, object]]], node["steps"])
                (revise,) = [step["dispatch"] for step in body if "dispatch" in step]
                found.append((node.get("name"), revise.get("artifact")))
            for child in node.values():
                walk(child)
        elif isinstance(value, list):
            for child in cast(list[object], value):
                walk(child)

    walk(_raw_steps(name))
    return found


@pytest.mark.parametrize("key", [PARENT_CONFLICT_KEY, NOT_CONVERGING_KEY])
def test_only_the_design_loops_of_p4_p45_and_p456_pause_for_a_person(key: str) -> None:
    names = sorted(path.stem for path in (data_dir() / "pipelines").glob("*.yaml"))

    asking = {name: found for name in names if (found := _loops_pausing_on(name, key))}

    assert asking == {
        "P4": [(None, "design")],
        "P45": [("revise-design", "design")],
        "P456": [("revise-design", "design")],
    }


_PLAN_PIPELINES = ["slices-plan", "tasks-plan"]
_NON_SDK_PRODUCER = "kimi3"


def _nested_keys(value: object) -> Iterator[str]:
    """Every mapping key at every depth: each/loop bodies, resolve and review blocks."""
    if isinstance(value, dict):
        for key, child in cast("dict[str, object]", value).items():
            yield key
            yield from _nested_keys(child)
    elif isinstance(value, list):
        for child in cast("list[object]", value):
            yield from _nested_keys(child)


@pytest.mark.parametrize("name", _PLAN_PIPELINES)
def test_plan_pipeline_declares_no_allowed_tools(name: str) -> None:
    """slice 268 D5: write steps get the default tools, reviews the template's."""
    keys = {key for step in load_pipeline(name).steps for key in _nested_keys(step.config)}
    # Proves the walk reached the nested blocks, so the absence below means something.
    assert {"steps", "review", "resolve", "feedback"} <= keys
    assert "allowed_tools" not in keys


def _steps_at_every_depth(step: StepConfig) -> Iterator[StepConfig]:
    """*step* and, for a container, every step nested in its body."""
    yield step
    inner_steps = getattr(get_step_type(step.step_type), "inner_steps", None)
    for inner in inner_steps(step) if inner_steps is not None else []:
        yield from _steps_at_every_depth(inner)


def _errors_with_producer(name: str, model: str) -> list[ValidationError]:
    """Strict validation of every step, nested ones included, with ``{model}`` resolved.

    ``validate_pipeline`` neither reads an ``each`` body nor a ``{model}``
    placeholder, so the steps are flattened and resolved here.
    """
    definition = load_pipeline(name)
    bootstrap_step_types()
    params: dict[str, object] = {"model": model}
    steps = [
        replace(step, config=resolve_placeholders(step.config, params))
        for top in definition.steps
        for step in _steps_at_every_depth(top)
    ]
    return validate_pipeline(replace(definition, steps=steps), strict=True, cwd=".")


@pytest.mark.parametrize("name", _PLAN_PIPELINES)
def test_plan_pipeline_validates_with_a_non_sdk_producer(name: str) -> None:
    """slice 268 D5."""
    _model_id, profile = resolve_model_alias(_NON_SDK_PRODUCER)
    assert profile is not None and not is_sdk_profile(profile)
    assert _errors_with_producer(name, _NON_SDK_PRODUCER) == []


@pytest.mark.parametrize("name", _PLAN_PIPELINES)
def test_plan_pipeline_producer_check_reaches_nested_steps(name: str) -> None:
    """Control for the test above: a bad alias is reported by each producer step."""
    fields = {error.field for error in _errors_with_producer(name, "no-such-alias")}
    assert "steps[revise].model" in fields
    assert len(fields) == 3  # the item reset, the phase step and the revise dispatch


def _expanded_code_review_params(name: str) -> list[dict[str, object]]:
    """The review action params of every code review in a pipeline, as ``expand()`` makes them."""
    bootstrap_step_types()
    found: list[dict[str, object]] = []

    def reviews_of(step: StepConfig) -> None:
        if step.step_type == "loop":
            body = cast(list[dict[str, object]], step.config["steps"])
            for inner in unpack_inner_steps(body):
                reviews_of(inner)
            return
        for action_type, params in get_step_type(step.step_type).expand(step):
            if action_type == "review" and params["template"] == "code":
                found.append(params)

    for top in load_pipeline(name).steps:
        reviews_of(top)
    return found


@pytest.mark.parametrize("name", ["P6", "P56", "P456"])
def test_the_code_reviews_carry_round_scope_changes(name: str) -> None:
    """954 D3, D4: the implement step's review and the code loop's review. The merge loop's
    review reads what no review has seen (204 D2)."""
    reviews = _expanded_code_review_params(name)
    assert [r["round_scope"] for r in reviews] == ["changes", "changes", "unreviewed"]


@pytest.mark.parametrize("name", ["P56", "P456"])
def test_the_document_reviews_stay_without_round_scope(name: str) -> None:
    bootstrap_step_types()
    for step in load_pipeline(name).steps:
        for _action, params in get_step_type(step.step_type).expand(step):
            if params.get("template") in ("slice", "tasks"):
                assert "round_scope" not in params
