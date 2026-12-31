"""Tests for pipeline classification pre-scan (slice 243).

Covers:
  - ModelResolver.cascade_candidates() (T3)
  - PipelineClassification property logic (T5)
  - classify_pipeline(cwd=".") non-pool path (T7)
  - classify_pipeline(cwd=".") pool path (T9)
  - Side-effect-freeness regression (T10)
"""

from __future__ import annotations

from pathlib import Path
from unittest.mock import patch

import pytest

from squadron.core.models import Effort
from squadron.pipeline.classification import (
    ClassificationError,
    PipelineClassification,
    PipelineShape,
    PoolClassificationPolicy,
    StepClass,
    StepClassification,
    _review_template,  # pyright: ignore[reportPrivateUsage]
    _review_template_model_fallback,  # pyright: ignore[reportPrivateUsage]
    action_model_label,
    classify_pipeline,
)
from squadron.pipeline.intelligence.pools.models import (
    ModelPool,
    PoolNotFoundError,
    SelectionContext,
)
from squadron.pipeline.loader import load_pipeline, validate_pipeline
from squadron.pipeline.models import PipelineDefinition, StepConfig
from squadron.pipeline.resolver import ModelResolver
from squadron.pipeline.steps.collection import EachStepType
from squadron.pipeline.usage_capture import UsageCapture
from squadron.recipes.recipe_search import PROJECT_RECIPES_DIR

# ---------------------------------------------------------------------------
# T1 — SpyPoolBackend and definition builders
# ---------------------------------------------------------------------------


class SpyPoolBackend:
    """PoolBackend that records select() calls and delegates get_pool/list/reset
    to an in-memory pool registry.

    ``select_call_count`` is the primary spy assertion target: the classifier
    must never increment it.
    """

    def __init__(self, pools: dict[str, ModelPool] | None = None) -> None:
        self._pools: dict[str, ModelPool] = pools or {}
        self.select_call_count: int = 0

    def select(self, pool_name: str, context: SelectionContext) -> str:  # noqa: ARG002
        self.select_call_count += 1
        if pool_name not in self._pools:
            raise PoolNotFoundError(f"No pool: {pool_name!r}")
        return self._pools[pool_name].models[0]

    def get_pool(self, pool_name: str) -> ModelPool:
        if pool_name not in self._pools:
            raise PoolNotFoundError(f"No pool: {pool_name!r}")
        return self._pools[pool_name]

    def list_pools(self) -> dict[str, ModelPool]:
        return dict(self._pools)

    def reset_pool_state(self, pool_name: str) -> None:  # noqa: ARG002
        pass


def make_step(
    step_type: str,
    name: str,
    config: dict[str, object] | None = None,
) -> StepConfig:
    """Build a StepConfig without loading YAML."""
    return StepConfig(step_type=step_type, name=name, config=config or {})


def make_pipeline(
    steps: list[StepConfig],
    name: str = "test-pipeline",
    model: str | None = None,
) -> PipelineDefinition:
    """Wrap a step list in a PipelineDefinition."""
    return PipelineDefinition(
        name=name,
        description="test pipeline",
        params={},
        steps=steps,
        model=model,
    )


def make_resolver(
    cli_override: str | None = None,
    pipeline_model: str | None = None,
    config_default: str | None = None,
    pool_backend: SpyPoolBackend | None = None,
) -> ModelResolver:
    """Build a ModelResolver for tests."""
    return ModelResolver(
        cli_override=cli_override,
        pipeline_model=pipeline_model,
        config_default=config_default,
        pool_backend=pool_backend,
    )


# ---------------------------------------------------------------------------
# T1 success verification
# ---------------------------------------------------------------------------


def test_spy_pool_backend_initial_count() -> None:
    spy = SpyPoolBackend()
    assert spy.select_call_count == 0


def test_spy_pool_backend_select_increments() -> None:
    pool = ModelPool(name="p", description="", models=["minimax31-flash"], strategy="random")
    spy = SpyPoolBackend({"p": pool})
    spy.select("p", SelectionContext(pool_name="p", action_type="dispatch"))
    assert spy.select_call_count == 1


def test_spy_pool_backend_get_pool_returns_pool() -> None:
    pool = ModelPool(name="p", description="d", models=["sonnet"], strategy="random")
    spy = SpyPoolBackend({"p": pool})
    result = spy.get_pool("p")
    assert result.name == "p"
    assert result.models == ["sonnet"]


# ---------------------------------------------------------------------------
# T3 — cascade_candidates tests
# ---------------------------------------------------------------------------


def test_cascade_candidates_returns_ordered_inputs() -> None:
    resolver = ModelResolver(
        cli_override="a",
        pipeline_model="d",
        config_default="e",
    )
    result = resolver.cascade_candidates(action_model="b", step_model="c")
    # #215: the CLI model sits below the action and step models.
    assert result == ("b", "c", "a", "d", "e")


def test_cascade_candidates_nones_for_unspecified() -> None:
    resolver = ModelResolver(pipeline_model="d")
    result = resolver.cascade_candidates()
    assert result == (None, None, None, "d", None)


def test_resolve_consumes_cascade_candidates() -> None:
    """Patch cascade_candidates; assert resolve() iterates the patched output."""
    resolver = make_resolver()
    fixed = (None, "sonnet", None, None, None)
    with patch.object(type(resolver), "cascade_candidates", return_value=fixed):
        model_id, _ = resolver.resolve()
    assert "sonnet" in model_id.lower()


# ---------------------------------------------------------------------------
# T5 — PipelineClassification property unit tests
# ---------------------------------------------------------------------------


def _make_step_cls(
    action_type: str,
    classification: StepClass,
    index: int = 0,
) -> StepClassification:
    return StepClassification(
        step_name=f"step-{index}",
        step_index=index,
        action_type=action_type,
        resolved_alias="sonnet",
        resolved_model_id="claude-sonnet-4-6",
        profile="sdk" if classification == StepClass.SDK_REQUIRED else None,
        classification=classification,
        rationale="test",
    )


def test_needs_persistent_session_true_for_sdk_dispatch() -> None:
    pc = PipelineClassification(
        pipeline_name="p",
        steps=(_make_step_cls("dispatch", StepClass.SDK_REQUIRED),),
    )
    assert pc.needs_persistent_session is True


def test_session_effort_is_the_first_session_step_alias_effort() -> None:
    steps = (
        _make_step_cls("review", StepClass.SDK_REQUIRED, 0),
        _make_step_cls("dispatch", StepClass.SDK_REQUIRED, 1),
    )
    pc = PipelineClassification(pipeline_name="p", steps=steps)
    with patch("squadron.pipeline.classification.model_effort", return_value=Effort.high) as reader:
        assert pc.session_effort is Effort.high
    reader.assert_called_once_with("sonnet")


def test_session_effort_none_without_a_session_step() -> None:
    pc = PipelineClassification(
        pipeline_name="p", steps=(_make_step_cls("review", StepClass.SDK_REQUIRED),)
    )
    assert pc.session_effort is None


def _haiku_without_tools() -> StepConfig:
    return StepConfig(
        step_type="dispatch", name="first", config={"model": "haiku", "allowed_tools": []}
    )


def _asking(effort: object, model: str = "opus-high", name: str = "asks") -> StepConfig:
    return StepConfig(step_type="dispatch", name=name, config={"model": model, "effort": effort})


def _session_effort(
    *steps: StepConfig, policy: PoolClassificationPolicy = PoolClassificationPolicy.LAZY
) -> Effort | None:
    definition = PipelineDefinition(name="p", description="", params={}, steps=list(steps))
    pools = SpyPoolBackend({"mixed": ModelPool("mixed", "", ["sonnet", "minimax4"], "random")})
    classified = classify_pipeline(definition, ModelResolver(), pools, policy=policy, cwd=".")
    return classified.session_effort


def test_session_opens_at_the_first_session_steps_asked_level() -> None:
    assert _session_effort(_asking("low")) is Effort.low
    assert _session_effort(_asking("none", "opus4")) is Effort.none
    assert _session_effort(_asking("")) is Effort.high


def test_a_level_that_does_not_parse_leaves_the_alias_level() -> None:
    """The check before the run reports it (slice 958 D4)."""
    assert _session_effort(_asking("hgh")) is Effort.high


@pytest.mark.parametrize(
    "one_shot",
    [
        _haiku_without_tools(),
        StepConfig(
            step_type="fan_out",
            name="fan",
            config={"models": ["haiku", "sonnet"], "inner": {"dispatch": {"prompt": "x"}}},
        ),
    ],
    ids=["no-tools", "fan-out"],
)
def test_a_one_shot_step_does_not_open_a_session_a_later_step_asks_a_level_for(
    one_shot: StepConfig,
) -> None:
    assert _session_effort(one_shot, _asking("low")) is Effort.low
    # Without the key the pick is what it was: the first row, which sets no level.
    keyless = StepConfig(step_type="dispatch", name="plain", config={"model": "opus-high"})
    assert _session_effort(one_shot, keyless) is None


def test_a_one_shot_steps_own_level_is_not_the_sessions() -> None:
    first = _haiku_without_tools()
    first.config["effort"] = "low"
    assert _session_effort(first, _asking("")) is None


def test_a_step_in_a_loop_opens_the_session_at_its_asked_level() -> None:
    loop = StepConfig(
        step_type="loop",
        name="loop",
        config={"max": 2, "steps": [{"dispatch": {"model": "opus-high", "effort": "low"}}]},
    )
    assert _session_effort(_haiku_without_tools(), loop) is Effort.low


@pytest.mark.parametrize(
    ("resolve", "opens"),
    [
        ({"model": "opus-high", "effort": "{level}"}, True),
        ({"model": "opus-high"}, False),
        ({"model": "opus-high", "effort": "low", "allowed_tools": []}, False),
        ({"model": "minimax4", "effort": "low"}, False),
    ],
    ids=["asks", "no-key", "no-tools", "other-provider"],
)
def test_a_loops_resolve_opens_a_session_only_when_it_asks_a_level_there(
    resolve: dict[str, object], opens: bool
) -> None:
    body = [{"dispatch": {"model": "minimax4"}}]
    loop = StepConfig("loop", "loop", {"max": 2, "steps": body, "resolve": resolve})
    definition = PipelineDefinition(name="p", description="", params={"level": "low"}, steps=[loop])
    classified = classify_pipeline(definition, ModelResolver(), cwd=".")
    assert classified.needs_persistent_session is opens
    assert classified.session_effort is (Effort.low if opens else None)


@pytest.mark.parametrize("pipeline_model", [None, "minimax4"], ids=["no-other", "pipeline-model"])
def test_a_loops_resolve_without_a_model_is_classified_on_the_model_param(
    pipeline_model: str | None,
) -> None:
    """A run gives it the ``model`` param, ahead of the pipeline's own model."""
    body = [{"dispatch": {"model": "minimax4"}}]
    loop = StepConfig("loop", "loop", {"max": 2, "steps": body, "resolve": {"effort": "low"}})
    definition = PipelineDefinition(
        name="p", description="", params={"model": "opus-high"}, steps=[loop], model=pipeline_model
    )
    resolver = ModelResolver(pipeline_model=pipeline_model)

    classified = classify_pipeline(definition, resolver, cwd=".")

    assert classified.needs_persistent_session is True
    assert classified.session_effort is Effort.low


def test_a_loops_resolve_keeps_its_own_model_over_the_model_param() -> None:
    body = [{"dispatch": {"model": "minimax4"}}]
    resolve = {"model": "minimax4", "effort": "low"}
    loop = StepConfig("loop", "loop", {"max": 2, "steps": body, "resolve": resolve})
    definition = PipelineDefinition(
        name="p", description="", params={"model": "opus-high"}, steps=[loop]
    )
    assert classify_pipeline(definition, ModelResolver(), cwd=".").needs_persistent_session is False


@pytest.mark.parametrize("pipeline_model", [None, "minimax4"], ids=["no-other", "pipeline-model"])
@pytest.mark.parametrize("in_loop", [False, True], ids=["top-level", "in-loop"])
@pytest.mark.parametrize(
    ("step_type", "config"),
    [("dispatch", {"prompt": "x"}), ("summary", {"template": "minimal-sdk"})],
)
def test_a_step_without_a_model_is_classified_on_the_model_param(
    step_type: str, config: dict[str, object], in_loop: bool, pipeline_model: str | None
) -> None:
    """The model it runs on: a run merges the params under each action's config."""
    step = StepConfig(step_type, "s", config)
    if in_loop:
        step = StepConfig("loop", "loop", {"max": 2, "steps": [{step_type: config}]})
    definition = PipelineDefinition(
        name="p", description="", params={"model": "opus-high"}, steps=[step], model=pipeline_model
    )
    resolver = ModelResolver(pipeline_model=pipeline_model)

    (row,) = classify_pipeline(definition, resolver, cwd=".").steps

    assert row.resolved_alias == "opus-high"


def test_a_compact_without_a_model_does_not_open_a_session_for_the_model_param() -> None:
    definition = PipelineDefinition(
        name="p", description="", params={"model": "opus-high"}, steps=[StepConfig("compact", "c", {})]
    )
    assert classify_pipeline(definition, ModelResolver(), cwd=".").steps == ()


def test_a_strict_session_only_a_pool_needs_opens_at_the_pool_steps_level() -> None:
    asks = _asking("low", "pool:mixed")
    strict = PoolClassificationPolicy.STRICT
    assert _session_effort(asks, policy=strict) is Effort.low
    assert _session_effort(_asking("", "pool:mixed"), policy=strict) is None


def test_needs_persistent_session_false_for_sdk_review_only() -> None:
    pc = PipelineClassification(
        pipeline_name="p",
        steps=(_make_step_cls("review", StepClass.SDK_REQUIRED),),
    )
    assert pc.needs_persistent_session is False


def test_needs_one_shot_claude_true_for_sdk_review() -> None:
    pc = PipelineClassification(
        pipeline_name="p",
        steps=(_make_step_cls("review", StepClass.SDK_REQUIRED),),
    )
    assert pc.needs_one_shot_claude is True


def test_needs_one_shot_claude_false_for_sdk_dispatch_only() -> None:
    """F002 regression guard: dispatch SDK does not contribute to one-shot."""
    pc = PipelineClassification(
        pipeline_name="p",
        steps=(_make_step_cls("dispatch", StepClass.SDK_REQUIRED),),
    )
    assert pc.needs_one_shot_claude is False


def test_shape_persistent() -> None:
    pc = PipelineClassification(
        pipeline_name="p",
        steps=(
            _make_step_cls("dispatch", StepClass.SDK_REQUIRED, 0),
            _make_step_cls("review", StepClass.SDK_REQUIRED, 1),
        ),
    )
    assert pc.shape == PipelineShape.CLAUDE_REQUIRED_PERSISTENT


def test_shape_one_shot() -> None:
    pc = PipelineClassification(
        pipeline_name="p",
        steps=(_make_step_cls("review", StepClass.SDK_REQUIRED),),
    )
    assert pc.shape == PipelineShape.CLAUDE_REQUIRED_ONE_SHOT


def test_shape_free() -> None:
    pc = PipelineClassification(
        pipeline_name="p",
        steps=(_make_step_cls("dispatch", StepClass.NON_SDK),),
    )
    assert pc.shape == PipelineShape.CLAUDE_FREE


# ---------------------------------------------------------------------------
# T7 — classify_pipeline non-pool path
# ---------------------------------------------------------------------------


def test_classifies_all_claude_pipeline_as_persistent() -> None:
    steps = [
        make_step("dispatch", "step-a"),
        make_step("dispatch", "step-b"),
        make_step("dispatch", "step-c"),
    ]
    pipeline = make_pipeline(steps)
    resolver = make_resolver(config_default="sonnet")
    result = classify_pipeline(pipeline, resolver, cwd=".")

    assert all(s.classification == StepClass.SDK_REQUIRED for s in result.steps)
    assert result.needs_persistent_session is True
    assert result.shape == PipelineShape.CLAUDE_REQUIRED_PERSISTENT


def test_classifies_all_minimax_pipeline_as_claude_free() -> None:
    steps = [
        make_step("dispatch", "step-a", {"model": "minimax31-flash"}),
        make_step("dispatch", "step-b", {"model": "minimax31-flash"}),
        make_step("dispatch", "step-c", {"model": "minimax31-flash"}),
    ]
    pipeline = make_pipeline(steps)
    resolver = make_resolver()
    result = classify_pipeline(pipeline, resolver, cwd=".")

    assert all(s.classification == StepClass.NON_SDK for s in result.steps)
    assert result.needs_persistent_session is False
    assert result.needs_one_shot_claude is False
    assert result.shape == PipelineShape.CLAUDE_FREE


def test_classifies_review_only_sdk_as_one_shot() -> None:
    steps = [make_step("review", "review-step", {"template": "slice", "model": "sonnet"})]
    pipeline = make_pipeline(steps)
    resolver = make_resolver()
    result = classify_pipeline(pipeline, resolver, cwd=".")

    assert result.steps[0].classification == StepClass.SDK_REQUIRED
    assert result.needs_persistent_session is False
    assert result.needs_one_shot_claude is True
    assert result.shape == PipelineShape.CLAUDE_REQUIRED_ONE_SHOT


def test_classifies_mixed_pipeline_per_step() -> None:
    steps = [
        make_step("dispatch", "claude-dispatch", {"model": "sonnet"}),
        make_step("dispatch", "minimax-dispatch", {"model": "minimax31-flash"}),
        make_step("review", "sonnet-review", {"template": "slice", "model": "sonnet"}),
    ]
    pipeline = make_pipeline(steps)
    resolver = make_resolver()
    result = classify_pipeline(pipeline, resolver, cwd=".")

    assert result.steps[0].classification == StepClass.SDK_REQUIRED
    assert result.steps[1].classification == StepClass.NON_SDK
    assert result.steps[2].classification == StepClass.SDK_REQUIRED
    assert result.needs_persistent_session is True
    assert result.needs_one_shot_claude is True
    assert result.shape == PipelineShape.CLAUDE_REQUIRED_PERSISTENT


def test_cli_override_honored() -> None:
    steps = [
        make_step("dispatch", "step-a"),
        make_step("dispatch", "step-b"),
    ]
    pipeline = make_pipeline(steps, model="sonnet")
    resolver = make_resolver(cli_override="minimax31-flash")
    result = classify_pipeline(pipeline, resolver, cwd=".")

    assert all(s.classification == StepClass.NON_SDK for s in result.steps)
    assert result.shape == PipelineShape.CLAUDE_FREE


def test_non_model_steps_skipped() -> None:
    steps = [
        make_step("dispatch", "dispatch-step"),
        make_step("cf-op", "cf-step"),
        make_step("checkpoint", "check-step"),
    ]
    pipeline = make_pipeline(steps)
    resolver = make_resolver(config_default="sonnet")
    result = classify_pipeline(pipeline, resolver, cwd=".")

    assert len(result.steps) == 1
    assert result.steps[0].step_name == "dispatch-step"


def test_misconfigured_step_raises() -> None:
    steps = [make_step("dispatch", "bad-step")]
    pipeline = make_pipeline(steps)
    resolver = make_resolver()  # no model at any level
    with pytest.raises(ClassificationError, match="bad-step"):
        classify_pipeline(pipeline, resolver, cwd=".")


def test_step_index_matches_definition_order() -> None:
    """SC1: step_index carries original pipeline position; skipped steps leave gaps."""
    steps = [
        make_step("dispatch", "first", {"model": "sonnet"}),
        make_step("cf-op", "middle"),
        make_step("dispatch", "third", {"model": "sonnet"}),
    ]
    pipeline = make_pipeline(steps)
    resolver = make_resolver()
    result = classify_pipeline(pipeline, resolver, cwd=".")

    assert len(result.steps) == 2
    assert result.steps[0].step_index == 0
    assert result.steps[1].step_index == 2


def test_one_shot_excludes_non_sdk_review() -> None:
    """SC4 third sub-case: non-SDK review does not contribute to one-shot."""
    steps = [
        make_step("dispatch", "claude-dispatch", {"model": "sonnet"}),
        make_step("review", "minimax-review", {"template": "slice", "model": "minimax31-flash"}),
    ]
    pipeline = make_pipeline(steps)
    resolver = make_resolver()
    result = classify_pipeline(pipeline, resolver, cwd=".")

    assert result.needs_one_shot_claude is False
    assert result.needs_persistent_session is True


# ---------------------------------------------------------------------------
# T9 — pool path tests
# ---------------------------------------------------------------------------

_SDK_POOL = ModelPool(
    name="sdk-pool",
    description="all SDK",
    models=["sonnet", "opus"],
    strategy="round-robin",
)

_NON_SDK_POOL = ModelPool(
    name="non-sdk-pool",
    description="all non-SDK",
    models=["minimax31-flash", "glm-flash"],
    strategy="round-robin",
)

_MIXED_POOL = ModelPool(
    name="mixed-pool",
    description="mixed SDK/non-SDK",
    models=["sonnet", "minimax31-flash"],
    strategy="round-robin",
)


def test_pool_all_sdk_collapses_to_sdk_required() -> None:
    spy = SpyPoolBackend({"sdk-pool": _SDK_POOL})
    steps = [make_step("dispatch", "pool-step", {"model": "pool:sdk-pool"})]
    pipeline = make_pipeline(steps)
    resolver = make_resolver(pool_backend=spy)
    result = classify_pipeline(pipeline, resolver, pool_backend=spy, cwd=".")

    assert result.steps[0].classification == StepClass.SDK_REQUIRED
    assert spy.select_call_count == 0


def test_pool_all_non_sdk_collapses_to_non_sdk() -> None:
    spy = SpyPoolBackend({"non-sdk-pool": _NON_SDK_POOL})
    steps = [make_step("dispatch", "pool-step", {"model": "pool:non-sdk-pool"})]
    pipeline = make_pipeline(steps)
    resolver = make_resolver(pool_backend=spy)
    result = classify_pipeline(pipeline, resolver, pool_backend=spy, cwd=".")

    assert result.steps[0].classification == StepClass.NON_SDK
    assert spy.select_call_count == 0


def test_pool_mixed_classifies_as_pool_uncertain() -> None:
    spy = SpyPoolBackend({"mixed-pool": _MIXED_POOL})
    steps = [make_step("dispatch", "pool-step", {"model": "pool:mixed-pool"})]
    pipeline = make_pipeline(steps)
    resolver = make_resolver(pool_backend=spy)
    result = classify_pipeline(pipeline, resolver, pool_backend=spy, cwd=".")

    assert result.steps[0].classification == StepClass.POOL_UNCERTAIN
    assert result.steps[0].pool_name == "mixed-pool"
    assert spy.select_call_count == 0


def test_pool_uncertain_strict_treats_as_persistent() -> None:
    """Under STRICT policy, POOL_UNCERTAIN conservatively forces session construction."""
    spy = SpyPoolBackend({"mixed-pool": _MIXED_POOL})
    steps = [make_step("dispatch", "pool-step", {"model": "pool:mixed-pool"})]
    pipeline = make_pipeline(steps)
    resolver = make_resolver(pool_backend=spy)
    result = classify_pipeline(
        pipeline, resolver, pool_backend=spy, policy=PoolClassificationPolicy.STRICT, cwd="."
    )

    assert result.needs_persistent_session is True


def test_pool_uncertain_lazy_does_not_need_persistent() -> None:
    """Under LAZY policy (default), POOL_UNCERTAIN does not force session construction."""
    spy = SpyPoolBackend({"mixed-pool": _MIXED_POOL})
    steps = [make_step("dispatch", "pool-step", {"model": "pool:mixed-pool"})]
    pipeline = make_pipeline(steps)
    resolver = make_resolver(pool_backend=spy)
    result = classify_pipeline(pipeline, resolver, pool_backend=spy, cwd=".")

    assert result.needs_persistent_session is False


def test_pool_without_backend_raises() -> None:
    steps = [make_step("dispatch", "pool-step", {"model": "pool:some-pool"})]
    pipeline = make_pipeline(steps)
    resolver = make_resolver()
    with pytest.raises(ClassificationError, match="pool backend"):
        classify_pipeline(pipeline, resolver, pool_backend=None, cwd=".")


# ---------------------------------------------------------------------------
# T10 — side-effect-freeness regression
# ---------------------------------------------------------------------------


def test_classification_is_idempotent_and_side_effect_free() -> None:
    """Classifying twice with the same instances must yield equal results
    and zero pool select() calls."""
    sdk_and_pool = ModelPool(
        name="sdk-pool",
        description="all SDK",
        models=["sonnet"],
        strategy="round-robin",
    )
    spy = SpyPoolBackend({"sdk-pool": sdk_and_pool})
    steps = [
        make_step("dispatch", "direct-claude", {"model": "sonnet"}),
        make_step("dispatch", "pooled", {"model": "pool:sdk-pool"}),
        make_step("review", "review-sonnet", {"template": "slice", "model": "sonnet"}),
    ]
    pipeline = make_pipeline(steps)
    resolver = make_resolver(pool_backend=spy)

    result_a = classify_pipeline(pipeline, resolver, pool_backend=spy, cwd=".")
    result_b = classify_pipeline(pipeline, resolver, pool_backend=spy, cwd=".")

    # Structural equality (frozen dataclass comparison)
    assert result_a == result_b
    # Zero pool selections across both runs
    assert spy.select_call_count == 0


# ---------------------------------------------------------------------------
# T2 — PoolClassificationPolicy enum
# ---------------------------------------------------------------------------


class TestPoolClassificationPolicy:
    def test_lazy_value(self) -> None:
        assert PoolClassificationPolicy.LAZY == "lazy"

    def test_strict_value(self) -> None:
        assert PoolClassificationPolicy.STRICT == "strict"


# ---------------------------------------------------------------------------
# T4 — needs_persistent_session under both policies
# ---------------------------------------------------------------------------


def _make_step_cls_uncertain(index: int = 0) -> StepClassification:
    return StepClassification(
        step_name=f"pool-step-{index}",
        step_index=index,
        action_type="dispatch",
        resolved_alias=None,
        resolved_model_id=None,
        profile=None,
        classification=StepClass.POOL_UNCERTAIN,
        rationale="pool mixes SDK and non-SDK",
        pool_name="mixed-pool",
    )


def test_lazy_pool_uncertain_not_needs_persistent() -> None:
    pc = PipelineClassification(
        pipeline_name="p",
        steps=(_make_step_cls_uncertain(),),
        policy=PoolClassificationPolicy.LAZY,
    )
    assert pc.needs_persistent_session is False


def test_strict_pool_uncertain_needs_persistent() -> None:
    pc = PipelineClassification(
        pipeline_name="p",
        steps=(_make_step_cls_uncertain(),),
        policy=PoolClassificationPolicy.STRICT,
    )
    assert pc.needs_persistent_session is True


def test_lazy_sdk_required_still_needs_persistent() -> None:
    pc = PipelineClassification(
        pipeline_name="p",
        steps=(_make_step_cls("dispatch", StepClass.SDK_REQUIRED),),
        policy=PoolClassificationPolicy.LAZY,
    )
    assert pc.needs_persistent_session is True


def test_lazy_mixed_sdk_and_pool_uncertain() -> None:
    pc = PipelineClassification(
        pipeline_name="p",
        steps=(
            _make_step_cls("dispatch", StepClass.SDK_REQUIRED, 0),
            _make_step_cls_uncertain(1),
        ),
        policy=PoolClassificationPolicy.LAZY,
    )
    assert pc.needs_persistent_session is True


# ---------------------------------------------------------------------------
# T6 — classify_pipeline policy parameter
# ---------------------------------------------------------------------------


def test_classify_default_policy_is_lazy() -> None:
    steps = [make_step("dispatch", "step-a", {"model": "sonnet"})]
    pipeline = make_pipeline(steps)
    resolver = make_resolver()
    result = classify_pipeline(pipeline, resolver, cwd=".")
    assert result.policy == PoolClassificationPolicy.LAZY


def test_classify_explicit_strict_policy() -> None:
    steps = [make_step("dispatch", "step-a", {"model": "sonnet"})]
    pipeline = make_pipeline(steps)
    resolver = make_resolver()
    result = classify_pipeline(pipeline, resolver, policy=PoolClassificationPolicy.STRICT, cwd=".")
    assert result.policy == PoolClassificationPolicy.STRICT


# ---------------------------------------------------------------------------
# Container classification (T8)
# ---------------------------------------------------------------------------


def _make_each_step(inner_model: str, name: str = "each-0") -> StepConfig:
    return make_step(
        "each",
        name,
        {
            "source": "items.list()",
            "as": "item",
            "steps": [{"dispatch": {"model": inner_model}}],
        },
    )


def _make_loop_step(inner_model: str, name: str = "loop-0") -> StepConfig:
    return make_step(
        "loop",
        name,
        {
            "max": 3,
            "steps": [{"dispatch": {"model": inner_model}}],
        },
    )


def _make_fan_out_step(models: object, name: str = "fan-0") -> StepConfig:
    return make_step("fan_out", name, {"models": models, "inner": {"dispatch": {}}})


def test_each_sdk_inner_classifies_as_persistent() -> None:
    pipeline = make_pipeline([_make_each_step("sonnet", "each-0")])
    resolver = make_resolver()
    result = classify_pipeline(pipeline, resolver, cwd=".")

    assert len(result.steps) == 1
    row = result.steps[0]
    assert row.classification == StepClass.SDK_REQUIRED
    assert row.step_name == "each-0"
    assert row.container_path == "dispatch-0"
    assert result.needs_persistent_session is True


def test_each_non_sdk_inner_classifies_as_claude_free() -> None:
    pipeline = make_pipeline([_make_each_step("minimax31-flash", "each-0")])
    resolver = make_resolver()
    result = classify_pipeline(pipeline, resolver, cwd=".")

    assert len(result.steps) == 1
    assert result.steps[0].classification == StepClass.NON_SDK
    assert result.shape == PipelineShape.CLAUDE_FREE


def test_loop_sdk_inner_classifies_as_persistent() -> None:
    pipeline = make_pipeline([_make_loop_step("sonnet", "loop-0")])
    resolver = make_resolver()
    result = classify_pipeline(pipeline, resolver, cwd=".")

    assert len(result.steps) == 1
    assert result.steps[0].classification == StepClass.SDK_REQUIRED
    assert result.needs_persistent_session is True


def test_fan_out_all_sdk_literal_list() -> None:
    pipeline = make_pipeline([_make_fan_out_step(["sonnet", "sonnet"])])
    resolver = make_resolver()
    result = classify_pipeline(pipeline, resolver, cwd=".")

    assert len(result.steps) == 1
    assert result.steps[0].classification == StepClass.SDK_REQUIRED
    assert result.steps[0].action_type == "dispatch"


def test_fan_out_all_non_sdk_literal_list() -> None:
    pipeline = make_pipeline([_make_fan_out_step(["minimax31-flash", "minimax31-flash"])])
    resolver = make_resolver()
    result = classify_pipeline(pipeline, resolver, cwd=".")

    assert len(result.steps) == 1
    assert result.steps[0].classification == StepClass.NON_SDK


def test_fan_out_mixed_literal_list_is_pool_uncertain() -> None:
    pipeline = make_pipeline([_make_fan_out_step(["sonnet", "minimax31-flash"])])
    resolver = make_resolver()
    result = classify_pipeline(pipeline, resolver, cwd=".")

    assert len(result.steps) == 1
    assert result.steps[0].classification == StepClass.POOL_UNCERTAIN


def test_fan_out_pool_ref_delegates_to_pool_classify() -> None:
    spy = SpyPoolBackend({"review": _MIXED_POOL})
    pipeline = make_pipeline([_make_fan_out_step("pool:review")])
    resolver = make_resolver(pool_backend=spy)
    result = classify_pipeline(pipeline, resolver, pool_backend=spy, cwd=".")

    assert len(result.steps) == 1
    assert result.steps[0].classification == StepClass.POOL_UNCERTAIN
    assert result.steps[0].pool_name == "review"
    assert spy.select_call_count == 0


def test_container_with_unregistered_inner_step_type_returns_no_rows() -> None:
    """Unregistered inner step type is skipped gracefully (mirrors top-level behaviour)."""
    from squadron.pipeline.models import StepConfig as SC

    sentinel = SC(step_type="unknown_type", name="unknown-0", config={})

    with patch.object(EachStepType, "inner_steps", return_value=[sentinel]):
        pipeline = make_pipeline([_make_each_step("sonnet")])
        resolver = make_resolver()
        result = classify_pipeline(pipeline, resolver, cwd=".")

    assert len(result.steps) == 0


def test_top_level_steps_still_classified_alongside_containers() -> None:
    steps = [
        _make_each_step("sonnet", "each-0"),
        make_step("dispatch", "summary-0", {"model": "minimax31-flash"}),
    ]
    pipeline = make_pipeline(steps)
    resolver = make_resolver()
    result = classify_pipeline(pipeline, resolver, cwd=".")

    assert len(result.steps) == 2
    container_row = next(r for r in result.steps if r.step_name == "each-0")
    top_row = next(r for r in result.steps if r.step_name == "summary-0")
    assert container_row.classification == StepClass.SDK_REQUIRED
    assert top_row.classification == StepClass.NON_SDK


# ---------------------------------------------------------------------------
# Slice 303 F002 — template.model fallback must be visible to classification
# ---------------------------------------------------------------------------


def _make_template(model: str | None, profile: str | None = None) -> object:
    from squadron.review.templates import ReviewTemplate

    return ReviewTemplate(
        name="judge.slice-vs-arch",
        description="Test judge template",
        system_prompt="Review.",
        allowed_tools=["Read"],
        permission_mode="bypassPermissions",
        setting_sources=None,
        required_inputs=[],
        optional_inputs=[],
        model=model,
        profile=profile,
        prompt_template="Review all.",
    )


def test_review_step_with_no_cascade_model_falls_back_to_template_model() -> None:
    """A review step with no CLI/action/step/pipeline/config model must not
    raise ClassificationError when the template declares its own default
    model — mirrors the runtime fallback in ReviewAction._review."""
    steps = [make_step("review", "review-0", {"template": "judge.slice-vs-arch"})]
    pipeline = make_pipeline(steps)
    resolver = make_resolver()

    with patch(
        "squadron.review.templates.get_template",
        return_value=_make_template(model="minimax31-flash"),
    ):
        result = classify_pipeline(pipeline, resolver, cwd=".")

    assert len(result.steps) == 1
    assert result.steps[0].classification == StepClass.NON_SDK


def test_review_step_with_no_cascade_and_no_template_model_still_raises() -> None:
    """When the template itself has no default model either, classification
    must still raise — the fallback only extends the cascade, it doesn't
    make an unconfigured pipeline classifiable."""
    steps = [make_step("review", "review-0", {"template": "judge.slice-vs-arch"})]
    pipeline = make_pipeline(steps)
    resolver = make_resolver()

    with (
        patch(
            "squadron.review.templates.get_template",
            return_value=_make_template(model=None),
        ),
        pytest.raises(ClassificationError, match="no model at any cascade level"),
    ):
        classify_pipeline(pipeline, resolver, cwd=".")


def test_loop_container_review_inner_falls_back_to_template_model() -> None:
    """The judge-gated loop shape (loop > review, no step-level model):
    the container-inner classification path must also see template.model."""
    loop_step = make_step(
        "loop",
        "loop-0",
        {
            "max": 3,
            "steps": [{"review": {"template": "judge.slice-vs-arch"}}],
        },
    )
    pipeline = make_pipeline([loop_step])
    resolver = make_resolver()

    with patch(
        "squadron.review.templates.get_template",
        return_value=_make_template(model="minimax31-flash"),
    ):
        result = classify_pipeline(pipeline, resolver, cwd=".")

    assert len(result.steps) == 1
    assert result.steps[0].classification == StepClass.NON_SDK


# ---------------------------------------------------------------------------
# #175 — unknown model aliases are rejected before any step runs
# ---------------------------------------------------------------------------


def test_unknown_alias_via_cli_override_is_rejected() -> None:
    pipeline = make_pipeline([make_step("dispatch", "step-a")])
    resolver = make_resolver(cli_override="glm-flash-low.")
    with pytest.raises(ClassificationError, match="unknown model alias 'glm-flash-low.'"):
        classify_pipeline(pipeline, resolver, cwd=".")


def test_unknown_alias_via_param_override_is_rejected() -> None:
    """A mistyped ``--param review-model=…`` slipped past the defaults-only classifier."""
    steps = [make_step("dispatch", "step-a", {"model": "{review-model}"})]
    pipeline = make_pipeline(steps)
    pipeline.params["review-model"] = "sonnet"
    resolver = make_resolver()

    # The YAML default is a good alias, so classifying with defaults passes.
    classify_pipeline(pipeline, resolver, cwd=".")
    with pytest.raises(ClassificationError, match="unknown model alias 'sonet'"):
        classify_pipeline(pipeline, resolver, params={"review-model": "sonet"}, cwd=".")


def test_two_bad_aliases_appear_in_one_error() -> None:
    steps = [
        make_step("dispatch", "step-a", {"model": "bad-one"}),
        make_step("dispatch", "step-b", {"model": "bad-two"}),
    ]
    pipeline = make_pipeline(steps)
    with pytest.raises(ClassificationError) as excinfo:
        classify_pipeline(pipeline, make_resolver(), cwd=".")
    assert "'bad-one'" in str(excinfo.value)
    assert "'bad-two'" in str(excinfo.value)


def test_same_bad_alias_is_listed_once() -> None:
    steps = [make_step("dispatch", "step-a"), make_step("dispatch", "step-b")]
    with pytest.raises(ClassificationError) as excinfo:
        classify_pipeline(make_pipeline(steps), make_resolver(cli_override="bad-one"), cwd=".")
    assert str(excinfo.value).count("unknown model alias 'bad-one'") == 1


def test_profile_param_justifies_a_literal_model_id() -> None:
    steps = [make_step("dispatch", "step-a", {"model": "my-literal-model"})]
    result = classify_pipeline(
        make_pipeline(steps), make_resolver(), params={"profile": "openrouter"}, cwd="."
    )
    assert result.steps[0].resolved_alias == "my-literal-model"


def test_pool_candidates_are_not_alias_checked() -> None:
    spy = SpyPoolBackend({"sdk-pool": _SDK_POOL})
    steps = [make_step("dispatch", "pool-step", {"model": "pool:sdk-pool"})]
    result = classify_pipeline(
        make_pipeline(steps), make_resolver(pool_backend=spy), pool_backend=spy, cwd="."
    )
    assert result.steps[0].pool_name == "sdk-pool"


# ---------------------------------------------------------------------------
# #179 — the -v action label names the candidate the resolver picks
# ---------------------------------------------------------------------------


def test_label_shows_the_cli_alias_when_the_action_names_none() -> None:
    """``--model haiku`` labels an action with no model of its own ``model=haiku``."""
    from squadron.pipeline.executor import (
        _summarize_action_config,  # pyright: ignore[reportPrivateUsage]
    )

    resolver = make_resolver(cli_override="haiku", pipeline_model="sonnet")
    assert _summarize_action_config("dispatch", {}, resolver, None) == "model=haiku"


def test_label_keeps_the_action_model_over_the_cli_alias() -> None:
    """#215: an action that names its own model (``review-model``) is not overridden."""
    from squadron.pipeline.executor import (
        _summarize_action_config,  # pyright: ignore[reportPrivateUsage]
    )

    resolver = make_resolver(cli_override="haiku", pipeline_model="sonnet")
    label = _summarize_action_config("dispatch", {"model": "sonnet"}, resolver, None)
    assert label == "model=sonnet"


def test_label_shows_pool_reference() -> None:
    from squadron.pipeline.executor import (
        _summarize_action_config,  # pyright: ignore[reportPrivateUsage]
    )

    resolver = make_resolver(pipeline_model="pool:review")
    assert _summarize_action_config("dispatch", {}, resolver, None) == "model=pool:review"


def test_compact_label_shows_its_model_not_a_template() -> None:
    """#256: compact has no template param; its label printed ``template=?``."""
    from squadron.pipeline.executor import (
        _summarize_action_config,  # pyright: ignore[reportPrivateUsage]
    )

    assert _summarize_action_config("compact", {}, make_resolver(), None) == "model=session"


def test_review_label_keeps_template_and_shows_model() -> None:
    from squadron.pipeline.executor import (
        _summarize_action_config,  # pyright: ignore[reportPrivateUsage]
    )

    resolver = make_resolver(config_default="opus")
    label = _summarize_action_config("review", {"template": "slice", "model": "haiku"}, resolver, None)
    assert label == "template=slice, model=haiku"


def test_label_shows_step_model_when_nothing_above_it_is_set() -> None:
    from squadron.pipeline.executor import (
        _summarize_action_config,  # pyright: ignore[reportPrivateUsage]
    )

    resolver = make_resolver(pipeline_model="sonnet")
    assert _summarize_action_config("dispatch", {}, resolver, "opus") == "model=opus"


def test_no_candidate_labels_session_for_session_reusing_actions() -> None:
    from squadron.pipeline.classification import action_model_label

    assert action_model_label(make_resolver(), "compact", {}, None) == "model=session"


def test_no_candidate_never_labels_default_or_none() -> None:
    from squadron.pipeline.classification import action_model_label

    label = action_model_label(make_resolver(), "dispatch", {}, None)
    assert label == "model=unresolved"


@pytest.mark.parametrize(
    ("cli_override", "pipeline_model", "action_model"),
    [("haiku", "sonnet", None), (None, "sonnet", "opus"), (None, "pool:review", None)],
)
def test_label_and_classifier_agree(
    cli_override: str | None, pipeline_model: str | None, action_model: str | None
) -> None:
    from squadron.pipeline.classification import action_model_label

    spy = SpyPoolBackend(
        {"review": ModelPool(name="review", description="", models=["sonnet"], strategy="round-robin")}
    )
    resolver = make_resolver(cli_override=cli_override, pipeline_model=pipeline_model, pool_backend=spy)
    config: dict[str, object] = {"model": action_model} if action_model else {}
    result = classify_pipeline(
        make_pipeline([make_step("dispatch", "d", config)], model=pipeline_model),
        resolver,
        pool_backend=spy,
        cwd=".",
    )
    row = result.steps[0]
    expected = row.resolved_alias or f"pool:{row.pool_name}"
    assert action_model_label(resolver, "dispatch", config, None) == f"model={expected}"


def test_review_template_returns_a_known_template() -> None:
    template = _make_template(model="minimax31-flash")
    with patch("squadron.review.templates.get_template", return_value=template):
        assert _review_template("review", {"template": "code"}) is template


def test_review_template_returns_none_for_an_unknown_name_without_raising() -> None:
    assert _review_template("review", {"template": "no-such-template-name"}) is None


@pytest.mark.parametrize(
    ("action_type", "config"),
    [("dispatch", {"template": "code"}), ("review", {}), ("review", {"template": 3})],
)
def test_review_template_returns_none_when_there_is_no_template_to_read(
    action_type: str, config: dict[str, object]
) -> None:
    assert _review_template(action_type, config) is None


def test_model_fallback_is_unchanged_for_known_and_unknown_templates() -> None:
    with patch(
        "squadron.review.templates.get_template",
        return_value=_make_template(model="minimax31-flash"),
    ):
        assert _review_template_model_fallback("review", {"template": "code"}) == "minimax31-flash"
    assert _review_template_model_fallback("review", {"template": "no-such-template-name"}) is None


# ---------------------------------------------------------------------------
# Unknown review templates fail before the run (slice 934 D4)
# ---------------------------------------------------------------------------


def _review_pipeline(template: str, *, model: str | None = "sonnet") -> PipelineDefinition:
    step = make_step("review", "review-0", {"template": template, "model": model})
    return make_pipeline([step])


def test_unknown_review_template_fails_classification_with_a_suggestion() -> None:
    with pytest.raises(ClassificationError, match="unknown review template 'cod'; did you mean"):
        classify_pipeline(_review_pipeline("cod"), make_resolver(), cwd=".")


def test_unknown_template_and_unknown_alias_are_reported_together() -> None:
    pipeline = _review_pipeline("cod", model="glm-flash-low.")
    with pytest.raises(ClassificationError) as raised:
        classify_pipeline(pipeline, make_resolver(), cwd=".")
    message = str(raised.value)
    assert "unknown review template 'cod'" in message
    assert "unknown model alias 'glm-flash-low.'" in message


def test_template_name_holding_a_placeholder_is_skipped() -> None:
    result = classify_pipeline(_review_pipeline("{template}"), make_resolver(), cwd=".")
    assert len(result.steps) == 1


def test_unknown_template_name_does_not_raise_from_the_labelling_path() -> None:
    label = action_model_label(make_resolver(), "review", {"template": "no-such-template"}, None)
    assert label == "model=unresolved"


@pytest.mark.asyncio
async def test_run_time_unknown_template_fails_through_the_review_action() -> None:
    from unittest.mock import MagicMock

    from squadron.pipeline.actions.review import ReviewAction
    from squadron.pipeline.models import ActionContext

    context = ActionContext(
        pipeline_name="p",
        run_id="run-12345678",
        params={"template": "no-such-template"},
        step_name="review-0",
        step_index=0,
        prior_outputs={},
        resolver=make_resolver(pipeline_model="sonnet"),
        cf_client=MagicMock(),
        cwd="/tmp/test",
        usage_capture=UsageCapture(set()),
    )
    label = action_model_label(context.resolver, "review", dict(context.params), None)
    assert label == "model=sonnet"
    result = await ReviewAction().execute(context)
    assert result.success is False
    assert "no-such-template" in (result.error or "")


def test_every_builtin_pipeline_names_only_known_review_templates() -> None:
    from pathlib import Path

    import squadron
    from squadron.pipeline.loader import load_pipeline

    pipelines_dir = Path(squadron.__file__).parent / "data" / "pipelines"
    for path in sorted(pipelines_dir.glob("*.yaml")):
        definition = load_pipeline(str(path))
        try:
            classify_pipeline(definition, make_resolver(pipeline_model="sonnet"), cwd=".")
        except ClassificationError as exc:
            # Other classification errors (e.g. required params with no value here) are not
            # this test's concern; only an unknown template name fails it.
            assert "unknown review template" not in str(exc), f"{path.name}: {exc}"


# ---------------------------------------------------------------------------
# The alias check uses the review step's own profile source (slice 934 D4, #175/#184)
# ---------------------------------------------------------------------------

_LITERAL_ID = "my-literal-model-id"


def _config_stub(monkeypatch: pytest.MonkeyPatch, profile: str | None) -> None:
    def fake_get_config(key: str) -> str | None:
        return profile if key == "default_review_profile" else None

    monkeypatch.setattr("squadron.review.profile_resolution.get_config", fake_get_config)


def _classify_review_with_template(template: object, model: str) -> object:
    with patch("squadron.review.templates.get_template", return_value=template):
        return classify_pipeline(_review_pipeline("code", model=model), make_resolver(), cwd=".")


def test_literal_id_passes_for_a_review_step_when_default_review_profile_is_set(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    _config_stub(monkeypatch, "openrouter")
    result = _classify_review_with_template(_make_template(model=None), _LITERAL_ID)
    assert isinstance(result, PipelineClassification)
    assert len(result.steps) == 1


def test_literal_id_without_a_profile_source_fails_with_the_sq_review_message(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    from squadron.models.aliases import UnknownModelAliasError, require_known_model

    _config_stub(monkeypatch, None)
    with pytest.raises(UnknownModelAliasError) as expected:
        require_known_model(_LITERAL_ID, profile_source=False)
    with pytest.raises(ClassificationError) as raised:
        _classify_review_with_template(_make_template(model=None), _LITERAL_ID)
    assert str(expected.value) in str(raised.value)


def test_template_declared_profile_makes_a_literal_id_acceptable(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    _config_stub(monkeypatch, None)
    result = _classify_review_with_template(
        _make_template(model=None, profile="openrouter"), _LITERAL_ID
    )
    assert isinstance(result, PipelineClassification)


def test_non_review_actions_keep_the_run_level_profile_param(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    _config_stub(monkeypatch, "openrouter")  # must not rescue a dispatch step
    pipeline = make_pipeline([make_step("dispatch", "dispatch-0", {"model": _LITERAL_ID})])
    with pytest.raises(ClassificationError, match="unknown model alias"):
        classify_pipeline(pipeline, make_resolver(), cwd=".")
    result = classify_pipeline(pipeline, make_resolver(), params={"profile": "openrouter"}, cwd=".")
    assert len(result.steps) == 1


# ---------------------------------------------------------------------------
# Slice 434 D2 — recipe names at the pre-run check
# ---------------------------------------------------------------------------


def _project_recipe(tmp_path: Path, name: str, body: str) -> None:
    recipes = tmp_path / PROJECT_RECIPES_DIR
    recipes.mkdir(parents=True, exist_ok=True)
    (recipes / f"{name}.yaml").write_text(f"name: {name}\n{body}", encoding="utf-8")


def test_review_model_recipe_passes_the_pre_run_check() -> None:
    steps = [make_step("review", "review-step", {"template": "code", "model": "{review-model}"})]
    pipeline = make_pipeline(steps)
    pipeline.params["review-model"] = "haiku-xhigh"
    result = classify_pipeline(
        pipeline, make_resolver(), params={"review-model": "haiku-sol-luna"}, cwd="."
    )
    assert len(result.steps) == 1
    assert result.steps[0].rationale.startswith("recipe haiku-sol-luna")


@pytest.mark.parametrize(
    ("name", "param"),
    [
        ("P6", "review-model"),
        ("implement", "review-model"),
        ("implement-plan", "review-model"),
        ("review", "model"),
    ],
)
def test_default_code_pipelines_pass_the_pre_run_check_with_the_line_pass_recipe(
    name: str, param: str
) -> None:
    definition = load_pipeline(name)
    params = {**definition.params, param: "haiku-line-pass"}
    resolver = make_resolver(pipeline_model="sonnet")
    result = classify_pipeline(definition, resolver, params=params, cwd=".")
    recipe_steps = [s for s in result.steps if s.rationale.startswith("recipe haiku-line-pass")]
    assert recipe_steps


@pytest.mark.parametrize(
    ("name", "param"),
    [
        ("P6", "review-model"),
        ("P56", "code-review-model"),
        ("P456", "code-review-model"),
        ("review", "model"),
    ],
)
def test_a_run_can_name_claude_codes_review_as_its_code_reviewer(name: str, param: str) -> None:
    """Slice 957 D10: chosen by name, for one run; with nothing named the default stays."""
    definition = load_pipeline(name)

    def recipe_steps(params: dict[str, object], recipe: str) -> list[str]:
        resolver = make_resolver(pipeline_model="sonnet")
        steps = classify_pipeline(definition, resolver, params=params, cwd=".").steps
        return [s.step_name for s in steps if s.rationale.startswith(f"recipe {recipe}")]

    named = recipe_steps({**definition.params, param: "claude-code-review"}, "claude-code-review")
    by_default = recipe_steps(dict(definition.params), "sonnet-high-behavior")

    assert named and named == by_default


def test_a_users_own_pipeline_file_can_name_claude_codes_review(tmp_path: Path) -> None:
    (tmp_path / "mine.yaml").write_text(
        "name: mine\ndescription: d\nparams: {slice: required}\nsteps:\n"
        "  - review: {template: code, model: claude-code-review, slice: '{slice}'}\n"
    )
    definition = load_pipeline("mine", project_dir=tmp_path)

    assert validate_pipeline(definition, cwd=".") == []
    (step,) = classify_pipeline(definition, make_resolver(), params={"slice": "957"}, cwd=".").steps
    assert step.rationale.startswith("recipe claude-code-review")


def test_code_step_with_files_and_a_filter_recipe_passes_the_pre_run_check(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The check knows only the template; the refusal comes when the step runs (437 D7)."""
    _project_recipe(tmp_path, "filtered", "reviewers: [haiku-xhigh]\nkeep_categories: [correctness]\n")
    monkeypatch.chdir(tmp_path)
    steps = [
        make_step(
            "review",
            "review-step",
            {"template": "code", "model": "filtered", "files": "src/**/*.py"},
        )
    ]
    result = classify_pipeline(make_pipeline(steps), make_resolver(), cwd=".")
    assert result.steps[0].rationale.startswith("recipe filtered")


def test_unknown_review_model_lists_the_recipe_names() -> None:
    steps = [make_step("review", "review-step", {"template": "code", "model": "no-such-name"})]
    with pytest.raises(ClassificationError) as excinfo:
        classify_pipeline(make_pipeline(steps), make_resolver(), cwd=".")
    message = str(excinfo.value)
    assert "unknown model alias 'no-such-name'" in message
    assert "Known recipes:" in message and "haiku-sol-luna" in message


@pytest.mark.parametrize("removed", ["haiku-sol-opus", "haiku-sol-luna-opus", "haiku-solr-luna-opus"])
def test_recipe_no_longer_shipped_is_refused_at_the_pre_run_check(tmp_path: Path, removed: str) -> None:
    """Outside this repo the three ``-opus`` recipes are unknown names: no alias, no shim (#389)."""
    steps = [make_step("review", "review-step", {"template": "code", "model": removed})]
    with pytest.raises(ClassificationError) as excinfo:
        classify_pipeline(make_pipeline(steps), make_resolver(), cwd=str(tmp_path))
    message = str(excinfo.value)
    assert f"unknown model alias '{removed}'" in message
    # Not the whole list: every new recipe would break a test about three removed ones.
    listed = message.split("Known recipes: ")[1].rstrip(".").split(", ")
    assert "haiku-line-pass" in listed
    assert removed not in listed


def test_recipe_with_unknown_member_fails_naming_it(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    _project_recipe(tmp_path, "ghosted", "reviewers: [haiku-xhigh, no-such-member]\n")
    monkeypatch.chdir(tmp_path)
    steps = [make_step("review", "review-step", {"template": "code", "model": "ghosted"})]
    with pytest.raises(ClassificationError, match="recipe 'ghosted': reviewer 'no-such-member'"):
        classify_pipeline(make_pipeline(steps), make_resolver(), cwd=".")


@pytest.mark.parametrize(
    ("template", "params", "reason"),
    [
        ("code", {"profile": "openrouter"}, "profile 'openrouter' is refused"),
        ("judge.slice-vs-arch", {}, "judge template"),
    ],
)
def test_recipe_with_explicit_profile_or_judge_template_is_refused(
    template: str, params: dict[str, object], reason: str
) -> None:
    steps = [make_step("review", "review-step", {"template": template, "model": "haiku-sol-luna"})]
    with pytest.raises(ClassificationError, match=f"recipe 'haiku-sol-luna'.*{reason}"):
        classify_pipeline(make_pipeline(steps), make_resolver(), params=params, cwd=".")


def test_recipe_is_found_in_the_run_cwd_not_the_process_cwd(tmp_path: Path) -> None:
    """``sq review --max --cwd <repo>`` classifies where the loop will run (434 D1)."""
    _project_recipe(tmp_path, "local-only", "reviewers: [haiku-xhigh]\n")
    steps = [make_step("review", "review-step", {"template": "code", "model": "local-only"})]
    with pytest.raises(ClassificationError, match="unknown model alias 'local-only'"):
        classify_pipeline(make_pipeline(steps), make_resolver(), cwd=".")
    result = classify_pipeline(make_pipeline(steps), make_resolver(), cwd=str(tmp_path))
    assert result.steps[0].rationale.startswith("recipe local-only")


def test_tool_less_recipe_step_is_refused_at_the_pre_run_check() -> None:
    config = {"template": "code", "model": "haiku-sol-luna", "allowed_tools": []}
    steps = [make_step("review", "review-step", config)]
    with pytest.raises(ClassificationError, match="recipe 'haiku-sol-luna'.*tool-less review"):
        classify_pipeline(make_pipeline(steps), make_resolver(), cwd=".")


@pytest.mark.parametrize("source", ["run", "pipeline"])
def test_a_command_recipe_is_refused_the_callers_rules_param(tmp_path: Path, source: str) -> None:
    """Slice 957 D2: the command would not get them. A review step has no key for rules, so
    they come from the run's params or the pipeline's own."""
    _project_recipe(
        tmp_path,
        "cmd",
        "reviewers: [sonnet-high]\nreviewer_options:\n  sonnet-high: {command: code-review}\n",
    )
    rules: dict[str, object] = {"rules_content": "Use tabs."}
    pipeline = make_pipeline([make_step("review", "review-step", {"template": "code", "model": "cmd"})])
    assert classify_pipeline(pipeline, make_resolver(), cwd=str(tmp_path)).steps

    if source == "pipeline":
        pipeline.params.update(rules)
    with pytest.raises(ClassificationError, match="recipe 'cmd'.*would not get the rules"):
        classify_pipeline(
            pipeline, make_resolver(), params=rules if source == "run" else None, cwd=str(tmp_path)
        )


# --- Slice 435: the dedupe alias at the pre-run check -------------------------------------

_DEDUPE_RECIPE = "reviewers: [haiku-xhigh]\nreviewer_options:\n  haiku-xhigh: {repeat: 2}\n"


def _dedupe_step() -> list[StepConfig]:
    return [make_step("review", "review-step", {"template": "code", "model": "dd"})]


def test_recipe_with_unknown_dedupe_alias_fails_naming_it(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    _project_recipe(tmp_path, "dd", f"{_DEDUPE_RECIPE}dedupe: no-such-dedupe\n")
    monkeypatch.chdir(tmp_path)
    with pytest.raises(ClassificationError, match="recipe 'dd': dedupe 'no-such-dedupe'"):
        classify_pipeline(make_pipeline(_dedupe_step()), make_resolver(), cwd=".")


def test_dedupe_alias_on_a_provider_that_keeps_its_tools_fails_the_pre_run_check(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    from unittest.mock import MagicMock

    from squadron.providers.base import ProviderCapabilities

    _project_recipe(tmp_path, "dd", f"{_DEDUPE_RECIPE}dedupe: haiku\n")
    monkeypatch.chdir(tmp_path)
    provider = MagicMock()
    provider.capabilities = ProviderCapabilities(can_read_files=True, honors_empty_tools=False)
    with (
        patch("squadron.pipeline.actions.tool_support.get_provider", return_value=provider),
        pytest.raises(ClassificationError, match="dedupe: haiku"),
    ):
        classify_pipeline(make_pipeline(_dedupe_step()), make_resolver(), cwd=".")


def test_dedupe_recipe_on_an_isolated_provider_passes_the_pre_run_check(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    _project_recipe(tmp_path, "dd", f"{_DEDUPE_RECIPE}dedupe: haiku\n")
    monkeypatch.chdir(tmp_path)
    result = classify_pipeline(make_pipeline(_dedupe_step()), make_resolver(), cwd=".")
    assert result.steps[0].rationale.startswith("recipe dd")


# --- Slice 953: a verifier's key at the pre-run check -------------------------------------

_VERIFIED_RECIPE = "reviewers: [haiku-xhigh]\nverifiers: [sol-r]\n"


def test_recipe_whose_verifier_has_no_key_fails_the_pre_run_check(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    _project_recipe(tmp_path, "vv", _VERIFIED_RECIPE)
    monkeypatch.chdir(tmp_path)
    monkeypatch.delenv("OPENROUTER_API_KEY", raising=False)
    steps = [make_step("review", "review-step", {"template": "code", "model": "vv"})]

    with pytest.raises(ClassificationError, match="verifier 'sol-r' needs OPENROUTER_API_KEY"):
        classify_pipeline(make_pipeline(steps), make_resolver(), cwd=".")

    monkeypatch.setenv("OPENROUTER_API_KEY", "key")
    result = classify_pipeline(make_pipeline(steps), make_resolver(), cwd=".")
    assert result.steps[0].rationale.startswith("recipe vv")


# --- Slice 482 D6: the profiles a step runs with ------------------------------------------


def _profiles(
    steps: list[StepConfig],
    params: dict[str, object] | None = None,
    pool_backend: SpyPoolBackend | None = None,
) -> list[tuple[str, ...]]:
    resolver = make_resolver(pool_backend=pool_backend)
    pipeline = make_pipeline(steps)
    result = classify_pipeline(pipeline, resolver, pool_backend, params=params, cwd=".")
    return [row.run_profiles for row in result.steps]


@pytest.mark.parametrize("action", ["dispatch", "summary", "compact"])
@pytest.mark.parametrize(
    ("alias", "profile"), [("sonnet", "sdk"), ("minimax31-flash", "openrouter"), ("gemini", "gemini")]
)
def test_an_alias_runs_with_its_own_profile(action: str, alias: str, profile: str) -> None:
    assert _profiles([make_step(action, "s", {"model": alias})]) == [(profile,)]


def test_a_step_inside_a_container_has_its_profile_too() -> None:
    assert _profiles([_make_loop_step("minimax31-flash")]) == [("openrouter",)]


def test_a_recipe_runs_with_the_profile_of_every_member(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    _project_recipe(tmp_path, "vv", _VERIFIED_RECIPE)
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("OPENROUTER_API_KEY", "key")
    step = make_step("review", "review-step", {"template": "code", "model": "vv"})
    assert _profiles([step]) == [("sdk", "openrouter")]


def test_a_fan_out_list_runs_with_the_profile_of_every_alias() -> None:
    step = _make_fan_out_step(["sonnet", "minimax31-flash", "gemini", "sonnet"])
    assert _profiles([step]) == [("sdk", "openrouter", "gemini")]


def test_a_pool_has_no_known_profile() -> None:
    spy = SpyPoolBackend({"review": _MIXED_POOL})
    steps = [_make_fan_out_step("pool:review"), make_step("dispatch", "d", {"model": "pool:review"})]
    assert _profiles(steps, pool_backend=spy) == [(), ()]


@pytest.mark.parametrize(
    ("config", "params", "template_profile", "expected"),
    [
        ({"model": "sonnet"}, {"profile": "gemini"}, "openrouter", "gemini"),
        ({"model": "minimax31-flash"}, {}, "gemini", "openrouter"),
        ({"model": _LITERAL_ID}, {}, "gemini", "gemini"),
    ],
    ids=["the run's", "the alias's", "the template's"],
)
def test_a_review_runs_with_the_profile_of_the_review_cascade(
    config: dict[str, object], params: dict[str, object], template_profile: str, expected: str
) -> None:
    step = make_step("review", "review-step", {"template": "code", **config})
    template = _make_template(model=None, profile=template_profile)
    with patch("squadron.review.templates.get_template", return_value=template):
        assert _profiles([step], params) == [(expected,)]


@pytest.mark.parametrize(
    ("config", "expected"),
    [
        ({"model": "minimax31-flash"}, "gemini"),
        ({"model": "sonnet"}, "sdk"),  # runs in the Claude session, which has one profile
        ({"model": "sonnet", "allowed_tools": []}, "gemini"),  # never in the session
    ],
)
def test_a_dispatch_takes_the_runs_profile_where_no_session_runs_it(
    config: dict[str, object], expected: str
) -> None:
    assert _profiles([make_step("dispatch", "d", config)], {"profile": "gemini"}) == [(expected,)]
