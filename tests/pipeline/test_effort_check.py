"""The check of every asked effort before a run starts (slice 958 D4, D6, D7)."""

from __future__ import annotations

import pytest

from squadron.data import data_dir
from squadron.pipeline.classification import PoolClassificationPolicy, classify_pipeline
from squadron.pipeline.effort_check import effort_refusals
from squadron.pipeline.intelligence.pools.backend import PoolBackend
from squadron.pipeline.intelligence.pools.models import (
    ModelPool,
    PoolNotFoundError,
    SelectionContext,
)
from squadron.pipeline.loader import load_pipeline
from squadron.pipeline.models import REQUIRED_PARAM, PipelineDefinition, StepConfig
from squadron.pipeline.resolver import ModelResolver

SHIPPED = sorted(path.stem for path in (data_dir() / "pipelines").glob("*.yaml"))


class _Pools:
    """Fixed pools that must never be asked to pick."""

    pools = {
        # deepseek4-flash takes none, low and high; minimax4 takes low to xhigh.
        "remote": ModelPool("remote", "", ["minimax4", "deepseek4-flash"], "random"),
        # opus-high sets high; minimax4 is not in the Claude session.
        "mixed": ModelPool("mixed", "", ["opus-high", "minimax4"], "random"),
    }

    def select(self, pool_name: str, context: SelectionContext) -> str:
        raise AssertionError(f"selected from {pool_name} for {context.action_type}")

    def get_pool(self, pool_name: str) -> ModelPool:
        if pool_name not in self.pools:
            raise PoolNotFoundError(pool_name)
        return self.pools[pool_name]

    def list_pools(self) -> dict[str, ModelPool]:
        return self.pools

    def reset_pool_state(self, pool_name: str) -> None:
        raise AssertionError(pool_name)


def _step(kind: str, name: str, **config: object) -> StepConfig:
    return StepConfig(step_type=kind, name=name, config=config)


def _dispatch(name: str, model: str = "sonnet", **config: object) -> StepConfig:
    return _step("dispatch", name, prompt="p", model=model, **config)


def _in_body(name: str, model: str = "sonnet", **config: object) -> dict[str, object]:
    return {"dispatch": {"name": name, "prompt": "p", "model": model, **config}}


def _each_loop(*body: dict[str, object], **loop: object) -> StepConfig:
    """A loop in an ``each``: too deep for classification to have a row for the body."""
    inner = {"loop": {"name": "loop", "max": 2, "steps": list(body), **loop}}
    config: dict[str, object] = {"source": 'cf.unfinished_slices("1")', "as": "item", "steps": [inner]}
    return StepConfig(step_type="each", name="each", config=config)


def _refusals(
    *steps: StepConfig,
    params: dict[str, object] | None = None,
    declared: dict[str, object] | None = None,
    prompt_only: bool = False,
    model: str | None = None,
    policy: PoolClassificationPolicy = PoolClassificationPolicy.LAZY,
) -> list[str]:
    definition = PipelineDefinition(
        name="p", description="", params=declared or params or {}, steps=list(steps), model=model
    )
    pools: PoolBackend = _Pools()
    resolver = ModelResolver(pipeline_model=model, pool_backend=pools)
    run_params = params or {}
    classification = (
        None
        if prompt_only
        else classify_pipeline(definition, resolver, pools, policy, run_params, cwd=".")
    )
    return effort_refusals(
        definition,
        run_params,
        resolver=resolver,
        pool_backend=pools,
        cwd=".",
        classification=classification,
    )


# --- One session, one level (D6) ---


def test_two_levels_in_one_session_are_refused_naming_both_steps() -> None:
    first, second = _dispatch("first", effort="low"), _dispatch("second", effort="high")

    assert _refusals(first, second) == [
        "step 'second' asks for effort high, but it shares the Claude session that step 'first' "
        "opens at low; one run's session has one level"
    ]
    assert _refusals(first, _dispatch("second", effort="low")) == []


def test_a_key_never_changes_a_later_step_without_one() -> None:
    later = _dispatch("later", "opus-high")

    assert _refusals(_dispatch("first", effort="low"), later) == [
        "step 'first' opens the Claude session at effort low, which would change step 'later'; "
        "give it the same effort"
    ]
    # The level the first step's alias sets anyway: the later step runs as it would today.
    assert _refusals(_dispatch("first", "opus-high", effort="high"), _dispatch("later")) == []


def test_a_level_after_a_no_tools_step_does_not_change_a_later_step_either() -> None:
    """Today the no-tools step's alias sets the level; the key makes the session skip it."""
    no_tools = _dispatch("plan", "haiku", allowed_tools=[])
    asks = _dispatch("asks", "opus-high", effort="high")

    assert _refusals(no_tools, asks) == []
    [text] = _refusals(no_tools, asks, _dispatch("later", "sonnet"))
    assert "step 'asks' opens the Claude session at effort high" in text
    assert "would change step 'later'" in text


def test_a_step_that_asks_when_the_session_opens_without_a_level_is_refused() -> None:
    [text] = _refusals(_dispatch("first"), _dispatch("second", effort="low"))
    assert "step 'first' opens without an effort" in text


def test_compact_follows_the_sessions_level() -> None:
    compact = _step("compact", "compact", model="haiku")
    assert _refusals(_dispatch("first", effort="low"), compact) == []


def test_a_summary_shares_the_session() -> None:
    summary = _step("summary", "sum", template="minimal-sdk", model="sonnet", effort="high")
    [text] = _refusals(_dispatch("first", effort="low"), summary)
    assert "step 'sum' asks for effort high" in text


def test_a_summary_without_a_model_is_the_sessions_whatever_the_pipelines_model() -> None:
    """The summary action does not read the pipeline's model, so its levels do not count."""
    asks = _step("summary", "sum", template="minimal-sdk", effort="low")
    [text] = _refusals(asks, model="minimax4")
    assert text == "step 'sum' asks for effort low, but it names no model"

    silent = _step("summary", "sum", template="minimal-sdk")
    [text] = _refusals(_dispatch("first", effort="low"), silent, model="minimax4")
    assert "would change step 'sum'" in text
    assert _refusals(_dispatch("first", effort="low"), asks, model="sonnet") == []


@pytest.mark.parametrize("model", ["minimax4", "pool:remote"])
def test_a_pool_does_not_hide_a_summary_the_session_writes(model: str) -> None:
    """Issue 477: with the pool it was allowed, and the summary ran at low."""
    silent = _step("summary", "sum", template="minimal-sdk")
    [text] = _refusals(_dispatch("first", effort="low"), silent, model=model)
    assert "would change step 'sum'" in text


@pytest.mark.parametrize("level", ["low", "high"])
def test_a_compact_first_does_not_stand_in_the_way_of_a_level(level: str) -> None:
    """Issue 477: a compact takes no effort, so the refusal left nothing to change."""
    compact = _step("compact", "compact", model="sonnet")
    assert _refusals(compact, _dispatch("asks", effort=level)) == []


def test_a_compact_first_does_not_hide_a_step_the_level_would_change() -> None:
    compact = _step("compact", "compact", model="sonnet")
    [text] = _refusals(compact, _dispatch("first"), _dispatch("asks", effort="low"))
    assert "step 'first' opens without an effort" in text


def test_a_deep_claude_step_that_asks_is_refused_when_no_step_opens_a_session() -> None:
    first = _dispatch("first", "{model}", effort="low")
    deep = _each_loop(_in_body("deep", effort="high"))
    [text] = _refusals(first, deep, params={"model": "minimax4"})
    assert "step 'each/loop/deep' asks for effort high, but it is nested too deep" in text


@pytest.mark.parametrize("effort", [{"effort": "high"}, {}], ids=["conflict", "no-key"])
def test_a_dispatch_in_a_loop_in_an_each_is_checked(effort: dict[str, object]) -> None:
    deep = _each_loop(_in_body("deep", "opus-high", **effort))
    [text] = _refusals(_dispatch("first", effort="low"), deep)
    assert "step 'each/loop/deep'" in text


def test_a_loops_resolve_dispatch_is_checked() -> None:
    loop = _step(
        "loop",
        "loop",
        max=2,
        steps=[_in_body("body", effort="low")],
        resolve={"model": "sonnet", "effort": "high"},
    )
    [text] = _refusals(loop)
    assert "step 'loop/resolve' asks for effort high" in text


def _loop_resolving(body_model: str, **resolve: object) -> StepConfig:
    return _step("loop", "loop", max=2, steps=[_in_body("body", body_model)], resolve=resolve)


@pytest.mark.parametrize("body_model", ["opus-high", "minimax4"])
def test_a_no_tools_step_does_not_stand_in_the_way_of_a_resolve_level(body_model: str) -> None:
    """The session opens at the level even when only the resolve dispatch asks for one."""
    no_tools = _dispatch("plan", "haiku", allowed_tools=[])
    loop = _loop_resolving(body_model, model="opus-high", effort="high")
    assert _refusals(no_tools, loop) == []


def test_a_resolve_level_never_changes_a_later_step_without_one() -> None:
    """Without the key the later step opens the session, at no level."""
    loop = _loop_resolving("minimax4", model="opus-high", effort="high")
    [text] = _refusals(loop, _dispatch("later"))
    assert "would change step 'later'" in text


@pytest.mark.parametrize(
    "free",
    [
        _step("review", "free", template="slice", model="sonnet", effort="high"),
        _dispatch("free", "minimax4", effort="high"),
        _dispatch("free", "sonnet", allowed_tools=[], effort="high"),
        _step(
            "fan_out",
            "free",
            models=["sonnet", "minimax4"],
            inner={"dispatch": {"prompt": "p", "effort": "high"}},
        ),
    ],
    ids=["review", "openrouter", "no-tools", "fan-out"],
)
def test_steps_outside_the_session_take_any_level(free: StepConfig) -> None:
    asks = _dispatch("asks", effort="low")
    assert _refusals(free, asks) == []
    assert _refusals(asks, free) == []


def test_only_a_pools_claude_members_share_the_session() -> None:
    [text] = _refusals(_dispatch("first", effort="low"), _dispatch("pool", "pool:mixed"))
    assert "would change step 'pool'" in text
    assert _refusals(_dispatch("first", effort="low"), _dispatch("pool", "pool:remote")) == []


# --- The model and the level ---


def test_every_pool_member_must_take_the_level() -> None:
    [text] = _refusals(_dispatch("s", "pool:remote", effort="medium"))
    assert text.startswith("step 's': deepseek4-flash (")
    assert "does not take effort 'medium'" in text
    assert _refusals(_dispatch("s", "pool:remote", effort="low")) == []


@pytest.mark.parametrize("models", [["minimax4", "deepseek4-flash"], "pool:remote"])
def test_every_fan_out_model_must_take_the_level(models: object) -> None:
    inner = {"dispatch": {"name": "branch", "prompt": "p", "effort": "medium"}}
    [text] = _refusals(_step("fan_out", "fan", models=models, inner=inner))
    assert text.startswith("step 'fan/branch': deepseek4-flash (")


def test_a_recipes_reviewers_must_take_the_level() -> None:
    review = _step("review", "r", template="code", model="ember-deepseek", effort="medium")
    [text] = _refusals(review, prompt_only=True)
    assert "deepseek4-flash" in text


def test_the_default_reviewer_is_checked() -> None:
    [text] = _refusals(_step("review", "r", template="code", effort="none"))
    assert "does not take effort 'none'" in text
    assert _refusals(_step("review", "r", template="code", effort="low")) == []


def test_a_model_from_the_params_is_the_one_checked() -> None:
    step = _step("dispatch", "s", prompt="p", effort="medium")
    params: dict[str, object] = {"model": "deepseek4-flash"}
    [text] = _refusals(step, params=params, model="minimax4")
    assert "deepseek4-flash" in text


def test_a_level_from_a_param_is_checked() -> None:
    step = _dispatch("s", effort="{effort}")

    assert _refusals(step, params={"effort": "hgh"}) == [
        "step 's': unknown effort 'hgh'; valid: none, low, medium, high, xhigh"
    ]
    assert _refusals(step, params={"effort": "low"}) == []
    assert _refusals(step, params={"effort": ""}) == []


def test_a_level_with_no_value_yet_is_refused() -> None:
    deep = _each_loop(_in_body("deep", effort="{item.effort}"))
    assert _refusals(deep) == [
        "step 'each/loop/deep': effort '{item.effort}' has no value before the run starts"
    ]


def test_a_level_on_a_model_with_no_value_yet_is_refused() -> None:
    deep = _each_loop(_in_body("deep", "{item.model}", effort="low"))
    assert _refusals(deep) == [
        "step 'each/loop/deep' asks for effort low, but its model '{item.model}' is not known "
        "before the run starts"
    ]


def test_an_each_item_hides_a_param_of_its_name() -> None:
    """The item, not the param, is what the step sees at run time."""
    deep = _each_loop(_in_body("deep", effort="{item}"))
    [text] = _refusals(deep, params={"item": "low"})
    assert "has no value before the run starts" in text


def test_every_refusal_is_listed() -> None:
    texts = _refusals(
        _dispatch("one", effort="low"),
        _dispatch("two", effort="high"),
        _dispatch("three", "gemma4", effort="low"),
    )
    assert len(texts) == 2
    assert any("'two'" in text for text in texts)
    assert any("does not know which effort levels gemma4" in text for text in texts)


def test_an_effort_param_the_pipeline_does_not_declare_is_refused() -> None:
    texts = _refusals(_dispatch("s"), params={"effort": "low"}, declared={"slice": "1"})
    assert texts == [
        "pipeline 'p' has no 'effort' param, so 'effort' would do nothing; "
        "add effort: to a step of a copy"
    ]


# --- Prompt-only (D7) ---


@pytest.mark.parametrize("model", ["sonnet", None])
def test_prompt_only_refuses_a_level_in_the_users_own_session(model: str | None) -> None:
    config: dict[str, object] = {"prompt": "p", "effort": "low"}
    if model is not None:
        config["model"] = model
    step = StepConfig(step_type="dispatch", name="s", config=config)

    [text] = _refusals(step, prompt_only=True, model="minimax4")
    assert text.startswith("step 's': effort low cannot be set: in prompt-only mode")


def test_prompt_only_takes_a_level_the_printed_command_carries() -> None:
    steps = [
        _dispatch("remote", "minimax4", effort="low"),
        _step("review", "review", template="slice", model="sonnet", effort="high"),
    ]
    assert _refusals(*steps, prompt_only=True) == []


# --- Nothing asked, nothing refused (criterion 8) ---


@pytest.mark.parametrize("name", SHIPPED)
def test_no_shipped_pipeline_is_refused_without_an_effort(name: str) -> None:
    definition = load_pipeline(name)
    params = {k: "1" if v == REQUIRED_PARAM else v for k, v in definition.params.items()}
    params.setdefault("model", "sonnet")
    pools = _Pools()
    resolver = ModelResolver(cli_override="sonnet", pool_backend=pools)
    classification = classify_pipeline(definition, resolver, pools, params=params, cwd=".")

    for classified in (classification, None):
        assert (
            effort_refusals(
                definition,
                params,
                resolver=resolver,
                pool_backend=pools,
                cwd=".",
                classification=classified,
            )
            == []
        )
