"""Pipeline classification pre-scan — planning-time step classifier.

Walks a ``PipelineDefinition`` and classifies each model-dispatching step
as ``SDK_REQUIRED``, ``NON_SDK``, or ``POOL_UNCERTAIN`` without invoking
any pool-selection side effects.

Side-effect-freeness contract (slice 243 §8):
- ``resolve_model_alias`` is a pure dict lookup; no mutation.
- ``ModelResolver.cascade_candidates`` is a pure read of resolver config
  plus the two per-call inputs; no alias resolution, no pool selection.
- ``ModelPool.models`` is static data on a frozen dataclass.
- ``pool_backend.get_pool()`` returns the static pool definition; it does
  NOT call ``select()``.

Any future change that introduces a side effect on these paths will be
caught by ``test_classification_is_idempotent_and_side_effect_free``.
"""

from __future__ import annotations

import dataclasses
import difflib
from collections.abc import Mapping
from dataclasses import dataclass
from enum import StrEnum
from pathlib import Path
from typing import TYPE_CHECKING, cast

from squadron.core.models import Effort
from squadron.models.aliases import (
    UnknownModelAliasError,
    UnknownReviewTemplateError,
    model_effort,
    require_known_model,
    resolve_model_alias,
)
from squadron.pipeline.actions import ActionType
from squadron.pipeline.actions.review_recipe import recipe_isolation_failure
from squadron.pipeline.actions.tool_support import ALLOWED_TOOLS_KEY, RULES_CONTENT_KEY
from squadron.pipeline.models import REQUIRED_PARAM
from squadron.pipeline.step_effort import EFFORT_KEY, STEP_EFFORT_KEY, readable_effort
from squadron.providers.base import ProfileName
from squadron.providers.profiles import is_sdk_profile
from squadron.recipes.model_ref import (
    AliasRef,
    MissingKeyError,
    ReviewModelError,
    resolve_review_model_ref,
    template_takes_diff,
)
from squadron.recipes.recipe_search import production_recipe_dirs
from squadron.review.default_reviewer import default_reviewer
from squadron.review.profile_resolution import resolve_review_profile, review_profile_source

if TYPE_CHECKING:
    from squadron.pipeline.intelligence.pools.backend import PoolBackend
    from squadron.pipeline.models import PipelineDefinition, StepConfig
    from squadron.pipeline.resolver import ModelResolver
    from squadron.review.templates import ReviewTemplate

# Pre-run errors about a name that resolves to nothing; collected so one message lists them all.
PreRunNameError = UnknownModelAliasError | UnknownReviewTemplateError | ReviewModelError

# The pipeline param that names a profile; its presence lets a literal model id through.
PROFILE_PARAM = "profile"


def has_profile_param(params: Mapping[str, object]) -> bool:
    """Whether a pipeline's params name a profile (the alias check's profile source)."""
    return PROFILE_PARAM in params


#: The config and param key that names a model.
_MODEL_KEY = "model"

# Action types that dispatch to a model and must be classified. Step types
# (e.g. ``design``/``tasks``/``implement``) expand into one or more of these
# action types via ``StepType.expand()`` — the classifier walks the expansion
# rather than matching step-type names directly so that phase steps and other
# composite step types are covered.
_MODEL_DISPATCHING_ACTION_TYPES = frozenset({"dispatch", "review", "summary", "compact"})

# Action types that may omit a model: with none set they reuse the live
# session's model (CompactAction rotates with ``current_model``), so there is
# no new model call to classify.
_SESSION_MODEL_ACTION_TYPES = frozenset({"compact"})


def calls_no_new_model(action_type: str, resolved_cfg: dict[str, object]) -> bool:
    """True when the action makes no model call of its own to classify.

    A summary in restore mode seeds the session from a prior summary's
    output (``SummaryAction._execute_restore``) and never calls a model.
    """
    return action_type == "summary" and resolved_cfg.get("restore") is True


# Action types whose classification contributes to ``needs_persistent_session``.
# Reviews route through the one-shot ClaudeSDKAgent, not the persistent session.
PERSISTENT_SESSION_STEP_TYPES = frozenset({"dispatch", "summary", "compact"})

# Action types whose classification contributes to ``needs_one_shot_claude``.
_ONE_SHOT_STEP_TYPES = frozenset({"review"})


def _review_template(action_type: str, resolved_cfg: dict[str, object]) -> ReviewTemplate | None:
    """Return the review step's template, or None when there is none to read.

    Never raises: an unknown name, a non-review action, or a ``template`` that is
    not a string all return None. The labelling path reaches this, so it must not
    fail; the pre-run check that rejects unknown names is ``_require_review_template``.
    """
    if action_type != "review":
        return None
    template_name = resolved_cfg.get("template")
    if not isinstance(template_name, str):
        return None

    from squadron.review.templates import get_template, load_all_templates

    load_all_templates()
    return get_template(template_name)


def _require_review_template(
    action_type: str, resolved_cfg: dict[str, object]
) -> ReviewTemplate | None:
    """Return the review step's template, raising when its name is unknown.

    Used only by ``classify_pipeline``. A name still holding an unresolved
    ``{placeholder}`` is skipped: it is filled per ``each`` item at run time, and
    the review action's own ``KeyError`` path reports it then. Non-review actions
    and steps with no template name return None.
    """
    template = _review_template(action_type, resolved_cfg)
    name = resolved_cfg.get("template")
    if template is not None or action_type != "review" or not isinstance(name, str):
        return template
    if "{" in name:
        return None

    from squadron.review.templates import list_templates

    known = [candidate.name for candidate in list_templates()]
    raise UnknownReviewTemplateError(name, difflib.get_close_matches(name, known, n=3))


def _collect_unknown_template(
    action_type: str,
    resolved_cfg: dict[str, object],
    errors: list[PreRunNameError],
) -> None:
    """Record an unknown review template instead of raising, so all names are listed."""
    try:
        _require_review_template(action_type, resolved_cfg)
    except UnknownReviewTemplateError as exc:
        errors.append(exc)


def _review_template_model_fallback(action_type: str, resolved_cfg: dict[str, object]) -> str | None:
    """Return the review's default model, if any (``review/default_reviewer.py``).

    Mirrors the fallback ``ReviewAction._review`` applies at runtime
    (``pipeline/actions/review.py``): when the standard cascade is empty,
    it retries model resolution against that default. That retry is
    call-site-local and invisible to ``ModelResolver.cascade_candidates()``,
    so the classification pre-scan must check it separately here or it
    will raise a false ``ClassificationError`` for pipelines that rely
    solely on a template's default model (slice 303 F002).
    """
    template = _review_template(action_type, resolved_cfg)
    # Whether a recipe can run is not known before the step's inputs are; the recipe's own
    # model classifies the same.
    return default_reviewer(template, recipe_can_run=False) if template is not None else None


class StepClass(StrEnum):
    """Classification of a single model-dispatching step."""

    SDK_REQUIRED = "sdk_required"
    NON_SDK = "non_sdk"
    POOL_UNCERTAIN = "pool_uncertain"


class PipelineShape(StrEnum):
    """Aggregate shape of a pipeline's Claude-auth requirements."""

    CLAUDE_REQUIRED_PERSISTENT = "claude_required_persistent"
    CLAUDE_REQUIRED_ONE_SHOT = "claude_required_one_shot"
    CLAUDE_FREE = "claude_free"


class PoolClassificationPolicy(StrEnum):
    """Controls how POOL_UNCERTAIN steps factor into needs_persistent_session.

    LAZY (default): pool-uncertain steps do NOT force session construction at
    startup.  The mid-run hook in execute_pipeline will connect lazily if a
    step resolves to an SDK alias at runtime.

    STRICT: pool-uncertain steps are treated conservatively as SDK-required,
    matching the pre-245 behaviour.  A persistent session is always constructed
    before the pipeline starts.
    """

    LAZY = "lazy"
    STRICT = "strict"


class ClassificationError(Exception):
    """Raised when a step cannot be classified at planning time.

    Conditions:
    - All cascade levels are None (misconfigured step).
    - A pool candidate is encountered but no pool backend is configured.
    """


class MissingCredentialError(ClassificationError):
    """The only thing wrong is a recipe member without its key (slice 482 D6)."""


@dataclass(frozen=True)
class StepClassification:
    """Classification result for a single model-dispatching step."""

    step_name: str
    step_index: int
    action_type: str
    resolved_alias: str | None  # None for pool steps
    resolved_model_id: str | None  # None for POOL_UNCERTAIN
    profile: str | None  # None for POOL_UNCERTAIN or unset profile
    classification: StepClass
    rationale: str
    pool_name: str | None = None  # set iff classification == POOL_UNCERTAIN
    container_path: str | None = None  # inner step label; None for top-level rows
    # Every profile the step will run with; empty when a pool picks one at run time (482 D6).
    run_profiles: tuple[str, ...] = ()
    # The level the step asks for; None also for a value that is no level (slice 958 D6).
    asked_effort: Effort | None = None
    # A dispatch that never uses the persistent session, whatever its model: a no-tools
    # dispatch or a fan_out's branches.
    one_shot: bool = False
    # A loop's resolve dispatch, which has a row only when it asks for a level.
    only_when_asked: bool = False


@dataclass(frozen=True)
class PipelineClassification:
    """Classification result for an entire pipeline."""

    pipeline_name: str
    steps: tuple[StepClassification, ...]
    policy: PoolClassificationPolicy = PoolClassificationPolicy.LAZY

    @property
    def needs_persistent_session(self) -> bool:
        """True iff at least one dispatch/summary/compact step requires a persistent session.

        Under LAZY (default): only SDK_REQUIRED steps count.  POOL_UNCERTAIN steps
        do not force session construction — the mid-run hook in execute_pipeline
        handles lazy connection when a step resolves to an SDK alias at runtime.

        Under STRICT: POOL_UNCERTAIN steps are treated as SDK-required, matching the
        pre-245 conservative behaviour.

        Reviews are intentionally excluded — they route through the provider registry's
        one-shot ClaudeSDKAgent, not the persistent session.  Arch §Envisioned State
        point 2.
        """
        if self.policy == PoolClassificationPolicy.STRICT:
            counted = (StepClass.SDK_REQUIRED, StepClass.POOL_UNCERTAIN)
        else:
            counted = (StepClass.SDK_REQUIRED,)
        return any(
            s.classification in counted
            for s in self.steps
            if s.action_type in PERSISTENT_SESSION_STEP_TYPES
        )

    @property
    def session_opener(self) -> StepClassification | None:
        """The row whose level the persistent session opens at: its first SDK step (#216).

        When a step that runs in the session asks for a level, one-shot rows and compacts
        are passed over, so they cannot stand in its way: a compact takes no level of its own
        and runs at the session's (#477). Without one the pick is what it always was (slice
        958 D6).
        """
        rows = [
            step
            for step in self.steps
            if step.action_type in PERSISTENT_SESSION_STEP_TYPES
            and step.classification != StepClass.NON_SDK
        ]
        asking = [row for row in rows if row.asked_effort is not None and not row.one_shot]
        if asking:
            rows = [row for row in rows if not row.one_shot and row.action_type != ActionType.COMPACT]
        first = next((row for row in rows if row.classification == StepClass.SDK_REQUIRED), None)
        # Only pools that may pick Claude are left: under STRICT they open a session too.
        return first or next(iter(asking), None)

    @property
    def session_effort(self) -> Effort | None:
        """Effort the persistent session opens with: its opener's asked level, else its alias's.

        The live client cannot change effort, so the first step that needs the
        session sets it for the whole run. A one-shot row's own level is not the session's.
        """
        opener = self.session_opener
        if opener is None:
            return None
        if opener.asked_effort is not None and not opener.one_shot:
            return opener.asked_effort
        return model_effort(opener.resolved_alias)

    @property
    def needs_one_shot_claude(self) -> bool:
        """True iff at least one review step routes through the one-shot
        ClaudeSDKAgent path with an SDK (or POOL_UNCERTAIN) profile.

        Per arch §Envisioned State point 2, the one-shot path is used by
        review steps.  Dispatch/summary/compact steps that resolve to SDK
        drive ``needs_persistent_session``, not this property.

        Dispatch-via-agent with SDK profile is empty post-slice-242 but
        included in the filter for arch-correctness.
        """
        return any(
            s.classification in (StepClass.SDK_REQUIRED, StepClass.POOL_UNCERTAIN)
            for s in self.steps
            if s.action_type in _ONE_SHOT_STEP_TYPES
        )

    @property
    def shape(self) -> PipelineShape:
        """Derive the aggregate pipeline shape from the two boolean properties."""
        if self.needs_persistent_session:
            return PipelineShape.CLAUDE_REQUIRED_PERSISTENT
        if self.needs_one_shot_claude:
            return PipelineShape.CLAUDE_REQUIRED_ONE_SHOT
        return PipelineShape.CLAUDE_FREE


def _classify_alias_set(
    aliases: list[str],
    step: StepConfig,
    step_index: int,
    action_type: str,
    rationale_label: str,
) -> StepClassification:
    """Classify a set of aliases as NON_SDK, SDK_REQUIRED, or POOL_UNCERTAIN.

    Used by both pool-based and fan_out literal-list classification paths.
    """
    member_profiles = [resolve_model_alias(alias)[1] for alias in aliases]
    all_non_sdk = all(not is_sdk_profile(p) for p in member_profiles)
    all_sdk = all(is_sdk_profile(p) for p in member_profiles)
    if all_non_sdk:
        classification, rationale = StepClass.NON_SDK, f"{rationale_label}: all non-SDK"
    elif all_sdk:
        classification, rationale = StepClass.SDK_REQUIRED, f"{rationale_label}: all SDK"
    else:
        classification, rationale = (
            StepClass.POOL_UNCERTAIN,
            f"{rationale_label}: mixed SDK and non-SDK",
        )
    return StepClassification(
        step_name=step.name,
        step_index=step_index,
        action_type=action_type,
        resolved_alias=None,
        resolved_model_id=None,
        profile=None,
        classification=classification,
        rationale=rationale,
        run_profiles=tuple(dict.fromkeys(profile or ProfileName.SDK for profile in member_profiles)),
    )


def _classify_alias(
    alias: str,
    step: StepConfig,
    step_index: int,
    action_type: str,
    resolved_cfg: dict[str, object],
    classify_params: dict[str, object],
) -> StepClassification:
    """Classify an action that runs with one model alias."""
    model_id, profile = resolve_model_alias(alias)
    sdk = is_sdk_profile(profile)
    label = "SDK" if sdk else "non-SDK"
    return StepClassification(
        step_name=step.name,
        step_index=step_index,
        action_type=action_type,
        resolved_alias=alias,
        resolved_model_id=model_id,
        profile=profile,
        classification=StepClass.SDK_REQUIRED if sdk else StepClass.NON_SDK,
        rationale=f"alias {alias!r} resolves to profile {profile!r} ({label})",
        run_profiles=(_run_profile(action_type, profile, resolved_cfg, classify_params),),
    )


def _with_effort(
    row: StepClassification, action_type: str, resolved_cfg: dict[str, object]
) -> StepClassification:
    """*row* with what decides the session's level: the asked level, and whether it is one-shot."""
    return dataclasses.replace(
        row,
        asked_effort=readable_effort(resolved_cfg, STEP_EFFORT_KEY),
        one_shot=runs_one_shot(action_type, resolved_cfg),
    )


def runs_one_shot(action_type: str, resolved_cfg: Mapping[str, object]) -> bool:
    """Whether the action is a no-tools dispatch, which never uses the session (#299)."""
    return action_type == ActionType.DISPATCH and resolved_cfg.get(ALLOWED_TOOLS_KEY) == []


def _run_profile(
    action_type: str,
    alias_profile: str | None,
    resolved_cfg: dict[str, object],
    classify_params: dict[str, object],
) -> str:
    """The profile the action will run with, by the rule of each action.

    A review goes through the review cascade. A dispatch takes an explicit profile only
    where it runs a one-shot agent, not in the Claude session.
    """
    explicit = _explicit_step_profile(resolved_cfg, classify_params)
    if action_type == ActionType.REVIEW:
        template = _review_template(action_type, resolved_cfg)
        return resolve_review_profile(explicit, alias_profile, template).name
    if action_type == ActionType.DISPATCH and explicit is not None:
        if runs_one_shot(action_type, resolved_cfg) or not is_sdk_profile(alias_profile):
            return explicit
    return alias_profile or ProfileName.SDK


def _classify_pool_step(
    step: StepConfig,
    step_index: int,
    action_type: str,
    pool_name: str,
    pool_backend: PoolBackend,
) -> StepClassification:
    """Classify an action whose resolved candidate is a pool reference.

    Walks ``pool.models`` statically — never calls ``pool_backend.select()``.
    """
    pool = pool_backend.get_pool(pool_name)
    result = _classify_alias_set(pool.models, step, step_index, action_type, "pool members")
    return dataclasses.replace(result, pool_name=pool_name, run_profiles=())


def with_model_param(
    action_type: str, action_config: dict[str, object], params: Mapping[str, object]
) -> dict[str, object]:
    """*action_config* with the ``model`` param when the action names no model.

    The executor merges the params under every action's config, so that is the model the
    action runs on, ahead of the pipeline's own. An action that may reuse the live session
    is left alone: without a model of its own it is no reason to open one.
    """
    if action_config.get(_MODEL_KEY) is not None or params.get(_MODEL_KEY) is None:
        return action_config
    if action_type in _SESSION_MODEL_ACTION_TYPES:
        return action_config
    return {**action_config, _MODEL_KEY: params[_MODEL_KEY]}


def action_model_candidate(
    resolver: ModelResolver,
    action_type: str,
    action_config: dict[str, object],
    step_model: str | None,
) -> str | None:
    """The first model candidate an action would resolve, or ``None`` when it has none.

    ``action_config`` has its placeholders already resolved. This is the one place
    the classifier and the ``-v`` action label read the cascade (#179), so they
    cannot disagree: the resolver's cascade, then a review template's own default.
    """
    action_model_raw = action_config.get(_MODEL_KEY)
    action_model = action_model_raw if isinstance(action_model_raw, str) else None
    candidates = resolver.cascade_candidates(action_model=action_model, step_model=step_model)
    candidate = next((c for c in candidates if c is not None), None)
    if candidate is None:
        candidate = _review_template_model_fallback(action_type, action_config)
    return candidate


def action_model_label(
    resolver: ModelResolver,
    action_type: str,
    action_config: dict[str, object],
    step_model: str | None,
) -> str:
    """The ``model=…`` label for verbose logs: the candidate the resolver picks (#179).

    An alias (``haiku``) or a pool reference (``pool:review``). An action that may
    reuse the live session shows ``session``; any other action with no candidate
    shows ``unresolved`` (classification rejects that pipeline before it runs).
    """
    candidate = action_model_candidate(resolver, action_type, action_config, step_model)
    if candidate is not None:
        return f"model={candidate}"
    if action_type in _SESSION_MODEL_ACTION_TYPES:
        return "model=session"
    return "model=unresolved"


def _action_profile_source(
    action_type: str,
    resolved_cfg: dict[str, object],
    classify_params: dict[str, object],
) -> bool:
    """Whether this action has a profile that justifies a literal model id (#175, #184).

    A review step asks the same question ``sq review`` does: an explicit profile
    (the run's ``--param profile=…`` or the step's own), its template's
    ``profile:``, or ``default_review_profile``. Any other action keeps the
    run-level param test. An unknown template reads as no template profile here;
    ``_collect_unknown_template`` reports that name separately.
    """
    explicit = has_profile_param(classify_params)
    if action_type != "review":
        return explicit
    template = _review_template(action_type, resolved_cfg)
    return review_profile_source(explicit or PROFILE_PARAM in resolved_cfg, template)


def _collect_unknown_alias(
    candidate: str,
    profile_source: bool,
    alias_errors: list[PreRunNameError],
) -> None:
    """Record ``candidate`` when it is an unknown alias with no profile source (#175).

    Collected rather than raised so one pre-run error can list every bad alias.
    """
    try:
        require_known_model(candidate, profile_source=profile_source)
    except UnknownModelAliasError as exc:
        alias_errors.append(exc)


def _explicit_step_profile(
    resolved_cfg: dict[str, object], classify_params: dict[str, object]
) -> str | None:
    """The profile a review step names itself or the run passes as a param, if any."""
    for source in (resolved_cfg, classify_params):
        value = source.get(PROFILE_PARAM)
        if isinstance(value, str):
            return value
    return None


def _review_recipe_row(
    candidate: str,
    resolved_cfg: dict[str, object],
    classify_params: dict[str, object],
    step: StepConfig,
    step_index: int,
    alias_errors: list[PreRunNameError],
    cwd: str,
) -> StepClassification | AliasRef | None:
    """Classify a review step's model name (slice 434, D2).

    ``AliasRef``: the caller continues on the alias path. A recipe gives a row classified
    from its member aliases. ``None``: a bad name, collected in *alias_errors*.
    """
    profile_source = _action_profile_source(ActionType.REVIEW, resolved_cfg, classify_params)
    template = _review_template(ActionType.REVIEW, resolved_cfg)
    try:
        ref = resolve_review_model_ref(
            candidate,
            profile_source=profile_source,
            search_dirs=production_recipe_dirs(Path(cwd)),
            template=template,
            has_diff=template is not None and template_takes_diff(template),
            explicit_profile=_explicit_step_profile(resolved_cfg, classify_params),
            no_tools=resolved_cfg.get(ALLOWED_TOOLS_KEY) == [],
            caller_rules=any(RULES_CONTENT_KEY in p for p in (resolved_cfg, classify_params)),
            effort=readable_effort(resolved_cfg, STEP_EFFORT_KEY),
        )
    except ReviewModelError as exc:
        alias_errors.append(exc)
        return None
    if isinstance(ref, AliasRef):
        return ref
    recipe = ref.recipe
    # The no-tools members (tools: false reviewers, the dedupe alias) are checked here too,
    # so an unisolated provider is refused before the run starts (slice 435).
    refusal = recipe_isolation_failure(recipe, action_type=ActionType.REVIEW, step_name=step.name)
    if refusal is not None:
        assert refusal.error is not None  # an isolation refusal always carries its error text
        alias_errors.append(ReviewModelError(refusal.error))
        return None
    members = list(recipe.member_aliases)
    return _classify_alias_set(members, step, step_index, ActionType.REVIEW, f"recipe {recipe.name}")


def _classify_container_inner(
    inner: StepConfig,
    parent_step: StepConfig,
    step_index: int,
    resolver: ModelResolver,
    pool_backend: PoolBackend | None,
    classify_params: dict[str, object],
    alias_errors: list[PreRunNameError],
    cwd: str,
) -> list[StepClassification]:
    """Classify a single inner step returned by a container step's inner_steps().

    Handles the ``_fan_out_aggregate`` sentinel specially; for all other inner
    step types, expands actions and classifies each dispatching action.
    """
    from squadron.pipeline.executor import resolve_placeholders
    from squadron.pipeline.steps import get_step_type

    if inner.step_type == "_fan_out_aggregate":
        models_val = inner.config.get("models")
        if isinstance(models_val, str) and models_val.startswith("pool:"):
            pool_name = models_val.removeprefix("pool:")
            if pool_backend is None:
                raise ClassificationError(
                    f"fan_out step {parent_step.name!r} (index {step_index}) "
                    f"references pool {pool_name!r} but no pool backend is configured."
                )
            result = _classify_pool_step(parent_step, step_index, "dispatch", pool_name, pool_backend)
            return [dataclasses.replace(result, container_path="dispatch", one_shot=True)]
        if isinstance(models_val, list):
            aliases = [str(a) for a in cast(list[object], models_val)]
            result = _classify_alias_set(
                aliases, parent_step, step_index, "dispatch", "fan_out literal list"
            )
            return [dataclasses.replace(result, container_path="dispatch", one_shot=True)]
        return []

    assert inner.step_type != "_fan_out_aggregate"

    try:
        inner_impl = get_step_type(inner.step_type)
    except KeyError:
        return []

    actions = inner_impl.expand(inner)
    row_results: list[StepClassification] = []
    for action_type, action_cfg in actions:
        if action_type not in _MODEL_DISPATCHING_ACTION_TYPES:
            continue
        resolved_cfg = resolve_placeholders(action_cfg, classify_params)
        resolved_cfg = with_model_param(action_type, resolved_cfg, classify_params)
        if calls_no_new_model(action_type, resolved_cfg):
            continue
        _collect_unknown_template(action_type, resolved_cfg, alias_errors)

        candidate = action_model_candidate(resolver, action_type, resolved_cfg, None)
        if candidate is None and action_type in _SESSION_MODEL_ACTION_TYPES:
            continue

        if candidate is None:
            raise ClassificationError(
                f"Container step {parent_step.name!r} inner step {inner.name!r} "
                f"action {action_type!r} has no model at any cascade level."
            )

        if candidate.startswith("pool:"):
            pool_name = candidate.removeprefix("pool:")
            if pool_backend is None:
                raise ClassificationError(
                    f"Container step {parent_step.name!r} inner step {inner.name!r} "
                    f"resolves to pool {pool_name!r} but no pool backend is configured."
                )
            base = _classify_pool_step(parent_step, step_index, action_type, pool_name, pool_backend)
            base = _with_effort(base, action_type, resolved_cfg)
            row_results.append(dataclasses.replace(base, container_path=inner.name))
            continue

        if action_type == ActionType.REVIEW:
            recipe_row = _review_recipe_row(
                candidate, resolved_cfg, classify_params, parent_step, step_index, alias_errors, cwd
            )
            if isinstance(recipe_row, StepClassification):
                row_results.append(dataclasses.replace(recipe_row, container_path=inner.name))
            if not isinstance(recipe_row, AliasRef):
                continue
        _collect_unknown_alias(
            candidate,
            _action_profile_source(action_type, resolved_cfg, classify_params),
            alias_errors,
        )
        row = _classify_alias(
            candidate, parent_step, step_index, action_type, resolved_cfg, classify_params
        )
        row = _with_effort(row, action_type, resolved_cfg)
        row_results.append(dataclasses.replace(row, container_path=inner.name))

    return row_results


def _asking_resolve_steps(step: StepConfig, classify_params: dict[str, object]) -> list[StepConfig]:
    """A loop's resolve dispatch, when it asks for the session's level (slice 958 D6).

    One without a level gets no row, so it does not change which runs open a session.
    """
    from squadron.pipeline.executor import resolve_placeholders
    from squadron.pipeline.loop_resolve import configured_resolve_steps

    asking: list[StepConfig] = []
    for resolve in configured_resolve_steps(step):
        config = resolve_placeholders(resolve.config, classify_params)
        asks = readable_effort(config, EFFORT_KEY) is not None
        if asks and not runs_one_shot(ActionType.DISPATCH, config):
            asking.append(resolve)
    return asking


def classify_pipeline(
    definition: PipelineDefinition,
    resolver: ModelResolver,
    pool_backend: PoolBackend | None = None,
    policy: PoolClassificationPolicy = PoolClassificationPolicy.LAZY,
    params: dict[str, object] | None = None,
    *,
    cwd: str,
) -> PipelineClassification:
    """Classify each model-dispatching action in *definition*.

    For each step, the function calls ``StepType.expand()`` and classifies
    every resulting ``dispatch``/``review``/``summary``/``compact`` action.
    Composite step types (``design``/``tasks``/``implement``) expand into
    multiple actions — each is classified independently. Non-model actions
    (``cf-op``, ``commit``, ``checkpoint``, ``devlog``) are skipped, and
    container step types whose ``expand()`` returns ``[]`` (``each``,
    ``loop``, ``fan_out``) contribute no rows.

    The returned ``StepClassification`` rows carry ``action_type`` (the
    expanded action, e.g. ``dispatch``) and ``step_name`` (the parent step,
    e.g. ``design-0``). Action-config templates like ``{model}`` are
    resolved against ``definition.params`` (excluding ``required`` markers)
    before cascade resolution.

    Side-effect-freeness: this function never calls ``pool_backend.select()``.
    Pool steps are classified by inspecting ``pool.models`` statically.

    Args:
        definition: The pipeline to classify.
        resolver: The same ``ModelResolver`` instance the executor will use.
                  Its ``cascade_candidates()`` method is the single source
                  of cascade ordering.
        pool_backend: Required only when any step resolves to a ``pool:``
                      candidate.  If ``None`` and a pool candidate is
                      encountered, raises ``ClassificationError``.
        policy: Controls how POOL_UNCERTAIN steps affect
                ``needs_persistent_session``.  Defaults to ``LAZY`` (no
                upfront session for uncertain steps).  Pass ``STRICT`` to
                use the pre-245 conservative behaviour.
        cwd: The directory the run executes in; review recipe names are searched
             there (slice 434 D1), as the review action searches its step's cwd.
        params: The merged runtime params (pipeline defaults plus ``--param``
                overrides), the mapping the executor uses.  ``None`` means the
                pipeline's own defaults only.

    Raises:
        ClassificationError: If a step's entire cascade is None, if a pool
            candidate is encountered but ``pool_backend`` is None, or if any
            non-pool candidate is an unknown model alias or a review step names an
            unknown template (#175; all are listed).
        PoolNotFoundError: Propagated from ``pool_backend.get_pool()``.
    """
    # Local imports to avoid circular imports at module load: the steps
    # registry and executor both import from pipeline.models which is also
    # imported here.
    from squadron.pipeline.executor import resolve_placeholders
    from squadron.pipeline.steps import bootstrap_step_types, get_step_type

    bootstrap_step_types()

    # Merged params (e.g. ``model: sonnet`` plus ``--param`` overrides) used to
    # resolve template placeholders like ``{model}`` in expanded action configs.
    # ``required`` markers are excluded since they have no concrete value.
    source_params = definition.params if params is None else params
    classify_params: dict[str, object] = {k: v for k, v in source_params.items() if v != REQUIRED_PARAM}

    results: list[StepClassification] = []
    alias_errors: list[PreRunNameError] = []

    for step_index, step in enumerate(definition.steps):
        try:
            step_impl = get_step_type(step.step_type)
        except KeyError:
            # Unregistered step type — let the validator catch it; skip here.
            continue

        # expand() returns a list of (action_type, action_config). Composite
        # step types (design/tasks/implement) expand into multiple actions;
        # leaf step types (dispatch/review/summary/compact) expand into one
        # matching action; container step types (each/loop/fan_out) return
        # an empty list and are handled by the executor directly. Expansion
        # errors (e.g. missing required keys) propagate — call validate_pipeline
        # before classify_pipeline if you need a clean error path.
        actions = step_impl.expand(step)

        if not actions:
            _inner_steps_fn = getattr(step_impl, "inner_steps", None)
            container_inners: list[StepConfig] = (
                _inner_steps_fn(step) if _inner_steps_fn is not None else []
            )
            inners = [(inner, False) for inner in container_inners]
            inners += [(inner, True) for inner in _asking_resolve_steps(step, classify_params)]
            for inner, only_when_asked in inners:
                rows = _classify_container_inner(
                    inner,
                    step,
                    step_index,
                    resolver,
                    pool_backend,
                    classify_params,
                    alias_errors,
                    cwd,
                )
                results.extend(
                    dataclasses.replace(row, only_when_asked=only_when_asked) for row in rows
                )
            continue

        step_model_raw = step.config.get("step_model")
        step_model = step_model_raw if isinstance(step_model_raw, str) else None
        if step_model is not None:
            step_model = resolve_placeholders({"v": step_model}, classify_params)["v"]
            step_model = step_model if isinstance(step_model, str) else None

        for action_type, action_cfg in actions:
            if action_type not in _MODEL_DISPATCHING_ACTION_TYPES:
                continue

            # Resolve {model}-style placeholders in the action config against
            # pipeline-default params so the cascade sees the actual alias
            # (e.g. ``sonnet``) rather than the literal template string.
            resolved_cfg = resolve_placeholders(action_cfg, classify_params)
            resolved_cfg = with_model_param(action_type, resolved_cfg, classify_params)
            if calls_no_new_model(action_type, resolved_cfg):
                continue
            _collect_unknown_template(action_type, resolved_cfg, alias_errors)
            candidate = action_model_candidate(resolver, action_type, resolved_cfg, step_model)
            if candidate is None and action_type in _SESSION_MODEL_ACTION_TYPES:
                continue

            if candidate is None:
                raise ClassificationError(
                    f"Step {step.name!r} (index {step_index}) action "
                    f"{action_type!r} has no model at any cascade level. "
                    "Set a pipeline model, step model, or config default."
                )

            if candidate.startswith("pool:"):
                pool_name = candidate.removeprefix("pool:")
                if pool_backend is None:
                    raise ClassificationError(
                        f"Step {step.name!r} (index {step_index}) action "
                        f"{action_type!r} resolves to pool {pool_name!r} "
                        "but no pool backend is configured."
                    )
                pool_row = _classify_pool_step(step, step_index, action_type, pool_name, pool_backend)
                results.append(_with_effort(pool_row, action_type, resolved_cfg))
                continue

            if action_type == ActionType.REVIEW:
                recipe_row = _review_recipe_row(
                    candidate, resolved_cfg, classify_params, step, step_index, alias_errors, cwd
                )
                if isinstance(recipe_row, StepClassification):
                    results.append(recipe_row)
                if not isinstance(recipe_row, AliasRef):
                    continue
            _collect_unknown_alias(
                candidate,
                _action_profile_source(action_type, resolved_cfg, classify_params),
                alias_errors,
            )
            alias_row = _classify_alias(
                candidate, step, step_index, action_type, resolved_cfg, classify_params
            )
            results.append(_with_effort(alias_row, action_type, resolved_cfg))

    if alias_errors:
        # dict.fromkeys drops repeats when one bad alias feeds several steps.
        messages = dict.fromkeys(str(exc) for exc in alias_errors)
        only_keys = all(isinstance(exc, MissingKeyError) for exc in alias_errors)
        error = MissingCredentialError if only_keys else ClassificationError
        raise error("; ".join(messages))

    return PipelineClassification(
        pipeline_name=definition.name,
        steps=tuple(results),
        policy=policy,
    )
