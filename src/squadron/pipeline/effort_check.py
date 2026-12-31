"""The check of every asked effort before a run starts (slice 958 D4).

A level someone asked for is sent or refused here. The check walks the steps itself, at
every depth: classification looks one level into a container, so it has no row for a
dispatch inside a ``loop`` inside an ``each``. It takes the session's level from the
classification, so the two cannot disagree on it.
"""

from __future__ import annotations

import dataclasses
from collections.abc import Iterator, Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import TYPE_CHECKING, cast

from squadron.core.models import Effort
from squadron.models.aliases import (
    EffortRefusedError,
    effort_refusal,
    model_effort,
    resolve_model_alias,
)
from squadron.pipeline.actions import ActionType
from squadron.pipeline.classification import (
    PipelineClassification,
    action_model_candidate,
    calls_no_new_model,
    runs_one_shot,
)
from squadron.pipeline.effort_validation import has_placeholder
from squadron.pipeline.executor import resolve_placeholders
from squadron.pipeline.intelligence.pools.models import PoolNotFoundError
from squadron.pipeline.loader import body_steps
from squadron.pipeline.loop_resolve import RESOLVE_KEY, RESOLVE_STEP_NAME
from squadron.pipeline.models import REQUIRED_PARAM, StepConfig
from squadron.pipeline.prompt_renderer import user_session_effort_refusal
from squadron.pipeline.resolver import POOL_PREFIX, ModelResolver
from squadron.pipeline.step_effort import EFFORT_KEY, STEP_EFFORT_KEY, asked_effort
from squadron.pipeline.steps import (
    StepTypeName,
    bootstrap_step_types,
    get_step_type,
    list_step_types,
)
from squadron.providers.profiles import is_sdk_profile
from squadron.recipes.model_ref import AliasRef, ReviewModelError, resolve_review_model_ref
from squadron.recipes.recipe_search import production_recipe_dirs

if TYPE_CHECKING:
    from squadron.pipeline.intelligence.pools.backend import PoolBackend
    from squadron.pipeline.models import PipelineDefinition

# The actions that run in the Claude session at a level of their own. A compact always
# runs at the session's.
_SESSION_ACTIONS = frozenset({ActionType.DISPATCH, ActionType.SUMMARY})
_EFFORT_ACTIONS = _SESSION_ACTIONS | {ActionType.REVIEW}

_MODEL_KEY = "model"


@dataclass(frozen=True)
class _ModelCall:
    """One model call a step makes, with every model it may run on."""

    step: str
    action_type: str
    config: dict[str, object]
    # Aliases or ids; more than one for a pool. Empty when nothing names a model.
    models: tuple[str, ...]
    # The model a ``fan_out`` gives this branch. It reaches the action as a model id.
    branch_model: str | None = None

    @property
    def shares_a_session(self) -> bool:
        """Whether the call runs in a persistent session when its model is a Claude one."""
        return (
            self.action_type in _SESSION_ACTIONS
            and self.branch_model is None
            and not runs_one_shot(self.action_type, self.config)
        )

    @property
    def claude_models(self) -> tuple[str, ...]:
        """The models that run on Claude, with any that has no value yet: it may be one."""
        return tuple(
            name
            for name in self.models
            if has_placeholder(name) or is_sdk_profile(resolve_model_alias(name)[1])
        )

    @property
    def in_claude_session(self) -> bool:
        """Whether the call may run in the run's Claude session."""
        # A summary with no model of its own is written by the session's.
        uses_session_model = self.action_type == ActionType.SUMMARY and not self.models
        return self.shares_a_session and (bool(self.claude_models) or uses_session_model)


def effort_refusals(
    definition: PipelineDefinition,
    params: Mapping[str, object],
    *,
    resolver: ModelResolver,
    pool_backend: PoolBackend,
    cwd: str,
    classification: PipelineClassification | None,
) -> list[str]:
    """Why the run cannot start as asked: one text per refused effort, none when it can.

    *classification* is ``None`` for a prompt-only run, where a dispatch or summary on
    Claude runs in the user's own session.
    """
    bootstrap_step_types()
    refusals: list[str] = []
    if EFFORT_KEY in params and EFFORT_KEY not in definition.params:
        refusals.append(
            f"pipeline '{definition.name}' has no '{EFFORT_KEY}' param, so '{EFFORT_KEY}' would "
            f"do nothing; add {EFFORT_KEY}: to a step of a copy"
        )
    known = {name: value for name, value in params.items() if value != REQUIRED_PARAM}
    walk = _Walk(resolver, pool_backend, prompt_only=classification is None)
    calls: list[tuple[_ModelCall, Effort | None]] = []
    for call in walk.calls(definition.steps, known):
        level, refusal = _call_level(call)
        if refusal is not None:
            refusals.append(refusal)
            continue
        if level is not None:
            refusals.extend(_level_refusals(call, level, cwd, classification is None))
        calls.append((call, level))
    asked = any(level is not None for _, level in calls)
    if asked and classification is not None:
        if classification.needs_persistent_session:
            refusals.extend(_session_refusals(calls, classification))
        else:
            refusals.extend(_no_session_refusals(calls))
    # One step in a fan_out is one call per model, so the same text can come twice.
    return list(dict.fromkeys(refusals))


@dataclass(frozen=True)
class _Walk:
    """Finds the model calls of steps at every depth."""

    resolver: ModelResolver
    pool_backend: PoolBackend
    prompt_only: bool

    def calls(
        self,
        steps: Sequence[StepConfig],
        params: dict[str, object],
        *,
        parent: str = "",
        branch_model: str | None = None,
    ) -> Iterator[_ModelCall]:
        """Every dispatch, summary and review of *steps*, their placeholders filled."""
        registered = list_step_types()
        for step in steps:
            if step.step_type not in registered:
                continue  # an error elsewhere
            name = f"{parent}{step.name}"
            step_type = get_step_type(step.step_type)
            for action_type, action_config in step_type.expand(step):
                config = resolve_placeholders(action_config, params)
                if action_type not in _EFFORT_ACTIONS or calls_no_new_model(action_type, config):
                    continue
                models = self._models(step, action_type, config, params)
                yield _ModelCall(name, action_type, config, models, branch_model)

            body = body_steps(step_type, step)
            inner = f"{name}/"
            if step.step_type == StepTypeName.FAN_OUT:
                for model in self._branch_models(step, params):
                    branch_params = {**params, _MODEL_KEY: model}
                    yield from self.calls(body, branch_params, parent=inner, branch_model=model)
                continue
            if step.step_type == StepTypeName.EACH:
                # The item is bound under this name at run time, over a param of that name.
                item = step.config.get("as")
                params_inside = {key: value for key, value in params.items() if key != item}
                yield from self.calls(body, params_inside, parent=inner)
                continue
            resolve = step.config.get(RESOLVE_KEY)
            if step.step_type == StepTypeName.LOOP and isinstance(resolve, dict):
                # Not part of the body: the loop runs this dispatch once, after its last round.
                config = dict(cast(dict[str, object], resolve))
                body = [*body, StepConfig(StepTypeName.DISPATCH, RESOLVE_STEP_NAME, config)]
            yield from self.calls(body, params, parent=inner)

    def _models(
        self,
        step: StepConfig,
        action_type: str,
        config: dict[str, object],
        params: dict[str, object],
    ) -> tuple[str, ...]:
        """The models the action may run on, as the action itself finds them."""
        if self.prompt_only:
            # The rendered instruction names the step's own model or none.
            candidate = action_model_candidate(ModelResolver(), action_type, config, None)
        else:
            # The executor merges the params under the action's config.
            if _MODEL_KEY not in config and _MODEL_KEY in params:
                config = {**config, _MODEL_KEY: params[_MODEL_KEY]}
            step_model = resolve_placeholders({_MODEL_KEY: step.config.get("step_model")}, params)
            raw = step_model[_MODEL_KEY]
            candidate = action_model_candidate(
                self.resolver, action_type, config, raw if isinstance(raw, str) else None
            )
            if action_type == ActionType.SUMMARY and not config.get(_MODEL_KEY):
                # The action reads no other place for a model: without one the session writes
                # the summary, so another provider's model named elsewhere is not used.
                on_claude = candidate and is_sdk_profile(resolve_model_alias(candidate)[1])
                candidate = candidate if on_claude else None
        return () if not candidate else self._members(candidate)

    def _branch_models(self, step: StepConfig, params: dict[str, object]) -> list[str]:
        models = resolve_placeholders({"models": step.config.get("models")}, params)["models"]
        if isinstance(models, str):
            return list(self._members(models))
        return [str(model) for model in cast(list[object], models)] if isinstance(models, list) else []

    def _members(self, candidate: str) -> tuple[str, ...]:
        if not candidate.startswith(POOL_PREFIX) or has_placeholder(candidate):
            return (candidate,)
        try:
            return tuple(self.pool_backend.get_pool(candidate.removeprefix(POOL_PREFIX)).models)
        except PoolNotFoundError:
            # Left as a name no level is known for: a step that asks is refused, and one that
            # does not fails where it always did.
            return (candidate,)


def _call_level(call: _ModelCall) -> tuple[Effort | None, str | None]:
    """The level a call asks for, or why what it asks for is none."""
    raw = call.config.get(STEP_EFFORT_KEY)
    if has_placeholder(raw):
        return None, f"step '{call.step}': effort '{raw}' has no value before the run starts"
    try:
        return asked_effort(call.config, STEP_EFFORT_KEY), None
    except EffortRefusedError as exc:
        # Returned, not raised: the caller lists every refusal at once.
        return None, f"step '{call.step}': {exc}"


def _level_refusals(call: _ModelCall, level: Effort, cwd: str, prompt_only: bool) -> list[str]:
    """Why each model of *call* cannot run at *level*."""
    if prompt_only and call.action_type in _SESSION_ACTIONS and call.branch_model is None:
        model = next(iter(call.claude_models or call.models), None)
        if model is None or not has_placeholder(model):
            profile = None if model is None else resolve_model_alias(model)[1]
            if (refusal := user_session_effort_refusal(level, model, profile)) is not None:
                return [f"step '{call.step}': {refusal}"]
    if not call.models:
        return [f"step '{call.step}' asks for effort {level}, but it names no model"]
    reasons = [_model_refusal(call, model, level, cwd) for model in call.models]
    return [reason for reason in reasons if reason is not None]


def _model_refusal(call: _ModelCall, model: str, level: Effort, cwd: str) -> str | None:
    if has_placeholder(model):
        return (
            f"step '{call.step}' asks for effort {level}, but its model '{model}' is not known "
            "before the run starts"
        )
    if call.action_type == ActionType.REVIEW:
        try:
            ref = resolve_review_model_ref(
                model,
                # Classification judges an unknown name; here it is a model with no levels.
                profile_source=True,
                search_dirs=production_recipe_dirs(Path(cwd)),
                template=None,
                has_diff=False,
                explicit_profile=None,
                no_tools=False,
                effort=level,
            )
        except ReviewModelError as exc:
            # Returned, not raised: the caller lists every refusal at once.
            return f"step '{call.step}': {exc}"
        if not isinstance(ref, AliasRef):
            return None
    refusal = effort_refusal(model, level)
    if refusal is None and model == call.branch_model:
        # The branch passes the id on, whose levels are those of the first alias that has it.
        refusal = effort_refusal(resolve_model_alias(model)[0], level)
    return None if refusal is None else f"step '{call.step}': {refusal}"


def _no_session_refusals(calls: Sequence[tuple[_ModelCall, Effort | None]]) -> list[str]:
    """The Claude steps that ask for a level in a run that opens no session.

    Classification has a row for every other Claude step, so these are too deep for it to
    see. A step whose model may not be a Claude one is left to the run.
    """
    return [
        f"step '{call.step}' asks for effort {level}, but it is nested too deep to open the Claude "
        "session it runs in; a Claude step before it must open one at that effort"
        for call, level in calls
        if level is not None
        and call.shares_a_session
        and call.models
        and call.claude_models == call.models
        and not any(has_placeholder(model) for model in call.models)
    ]


def _session_refusals(
    calls: Sequence[tuple[_ModelCall, Effort | None]], classification: PipelineClassification
) -> list[str]:
    """The steps the one level of the run's Claude session does not fit (slice 958 D6)."""
    opener = classification.session_opener
    session_level = classification.session_effort
    opened_by = "this run" if opener is None else f"step '{opener.step_name}'"
    at = "without an effort" if session_level is None else f"at {session_level}"
    at_effort = at if session_level is None else f"at effort {session_level}"
    # What the session would run at with no key: only a changed level can change a step.
    keyless = tuple(dataclasses.replace(row, asked_effort=None) for row in classification.steps)
    changed = dataclasses.replace(classification, steps=keyless).session_effort != session_level

    refusals: list[str] = []
    for call, level in calls:
        if not call.in_claude_session:
            continue
        if level is not None:
            if level != session_level:
                refusals.append(
                    f"step '{call.step}' asks for effort {level}, but it shares the Claude session "
                    f"that {opened_by} opens {at}; one run's session has one level"
                )
        elif changed and (
            not call.claude_models
            or any(
                has_placeholder(model) or model_effort(model) != session_level
                for model in call.claude_models
            )
        ):
            refusals.append(
                f"{opened_by} opens the "
                f"Claude session {at_effort}, which would change step '{call.step}'; "
                "give it the same effort"
            )
    return refusals
