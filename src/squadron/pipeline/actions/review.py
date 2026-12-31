"""Review action — runs a structured review within a pipeline step."""

from __future__ import annotations

import asyncio
import logging
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field
from pathlib import Path
from typing import cast

from squadron.core.models import Effort
from squadron.core.tool_calls import read_summary
from squadron.core.usage import UsageRecord
from squadron.models.aliases import EffortRefusedError, UnknownModelAliasError
from squadron.pipeline.actions import ActionType, register_action
from squadron.pipeline.actions.judge import Provenance, judge_verdict
from squadron.pipeline.actions.review_fold import fold_review_parts
from squadron.pipeline.actions.review_outcomes import open_outcomes
from squadron.pipeline.actions.review_outputs import (
    FINDING_REVIEWERS,
    ReviewOutputKey,
    build_context_files,
    review_file,
)
from squadron.pipeline.actions.review_recipe import (
    RecipePart,
    RecipePartAborted,
    assert_command_scope,
    recipe_isolation_failure,
    run_recipe_part,
)
from squadron.pipeline.actions.review_round_finish import (
    add_judge_usage,
    finish_later_round,
    no_reviewer_result,
)
from squadron.pipeline.actions.review_rounds import (
    REVIEWED_TREE_KEY,
    RoundPlan,
    RoundScopeError,
    apply_scope_to_result,
    later_round_inputs,
    require_diff,
    resolve_round,
    reviewed_tree,
    round_scope_of,
    stamp_range_end_off_thread,
)
from squadron.pipeline.actions.review_unreviewed import (
    NOTHING_UNREVIEWED,
    plan_unreviewed,
    showing_every_file,
    skipped_review,
    whole_slice_template,
)
from squadron.pipeline.actions.tool_support import (
    RULES_CONTENT_KEY,
    DispatchRoute,
    resolve_allowed_tools,
    tool_isolation_failure,
)
from squadron.pipeline.control_params import RUN_FIRST_HEAD
from squadron.pipeline.failure_kind import usage_limit_stamp
from squadron.pipeline.loop_rules import ALREADY_MERGED, branch_already_merged
from squadron.pipeline.models import ActionContext, ActionResult, ValidationError
from squadron.pipeline.parent_conflict import parent_conflict_ruling
from squadron.pipeline.resolver import (
    POOL_PREFIX,
    ModelPoolNotImplemented,
    ModelResolutionError,
    ResolvedModel,
)
from squadron.pipeline.step_effort import step_effort_argument
from squadron.pipeline.usage_capture import (
    effort_sent_by_profile,
    require_capture,
    stamp,
    stamp_effort_sent,
)
from squadron.providers.base import TOOL_CALLS_MADE_KEY, TOOLS_GIVEN_KEY
from squadron.providers.errors import ProviderError
from squadron.recipes.model_ref import (
    RecipeRef,
    ReviewModelError,
    resolve_review_model_ref,
)
from squadron.recipes.recipe_outcome import RecipeStageResult
from squadron.recipes.recipe_search import production_recipe_dirs
from squadron.review.addressed.judge import JUDGE_TEMPLATE_NAME
from squadron.review.default_reviewer import default_reviewer
from squadron.review.git_utils import (
    DiffRangeUnresolvedError,
    DiffSpecError,
    EmptyScopeError,
    assert_reviewable_scope,
    normalize_diff_spec,
)
from squadron.review.models import ReviewResult
from squadron.review.parts import review_parts
from squadron.review.persistence import (
    REVIEWS_DIR,
    CfClientProtocol,
    SaveTargetProtocol,
    SliceInfo,
    resolve_arch_file,
    resolve_reviewed_sha,
    resolve_slice_info,
    save_provider_failure,
    save_review_result,
)
from squadron.review.profile_resolution import resolve_review_profile, review_profile_source
from squadron.review.review_client import run_review_with_profile
from squadron.review.rounds.scope import RoundScope
from squadron.review.rules import (
    ReviewRules,
    RulesSource,
    extract_diff_paths,
    guide_rules_dir,
    load_review_rules,
    resolve_rules_dir,
)
from squadron.review.save_target import ArchTarget, StepTarget
from squadron.review.stale_parts import archive_stale_parts
from squadron.review.task_gate_files import TaskFileReadError, gate_task_files
from squadron.review.template_inputs import (
    missing_input_files,
    resolve_template_input_parts,
)
from squadron.review.templates import (
    BuiltinReviewTemplate,
    ReviewTemplate,
    get_template,
    load_all_templates,
)

_logger = logging.getLogger(__name__)

# The params that say what a review is about. With none of them, a run's first head is
# the default diff base (slice 429 D4).
_SUBJECT_PARAM_KEYS = ("slice", "plan", "diff", "files", "input")

_INPUT_PASSTHROUGH_KEYS = (
    "diff",
    "diff_exclude_patterns",
    "files",
    "against",
    "input",
)


def _save_failure_artifact(
    exc: ProviderError,
    template_name: str,
    slice_info: SliceInfo | None,
    *,
    model: str | None,
    source_document: str | None,
    tools_given: list[str] | None,
    cwd: str,
    step_name: str,
    step_index: int,
    run_id: str,
    profile: str,
    name_suffix: str | None = None,
) -> Path | None:
    """Resolve the sha and write the failure artifact — all blocking work.

    Kept as one synchronous callable so the caller hands the whole unit to
    ``asyncio.to_thread`` rather than straddling the boundary: resolving the
    sha on the loop and only the write off it would leave the 30-second git
    subprocess exactly where it must not be.
    """
    return save_provider_failure(
        exc,
        template_name,
        slice_info,
        model=model,
        source_document=source_document,
        tools_given=tools_given,
        reviewed_sha=resolve_reviewed_sha(cwd),
        cwd=cwd,
        slice_name=step_name,
        slice_index=step_index,
        run_id=run_id,
        profile=profile,
        name_suffix=name_suffix,
    )


class _PartProviderFailure(Exception):
    """A review part's ProviderError, carrying what the call spent (slice 175 D5)."""

    def __init__(
        self, error: ProviderError, record: UsageRecord | None, effort_sent: Effort | None
    ) -> None:
        super().__init__(str(error))
        self.error = error
        self.record = record
        self.effort_sent = effort_sent


@dataclass(frozen=True)
class _AliasModel:
    """A single-model review's resolved model and the profile it runs through."""

    resolved: ResolvedModel
    profile_name: str


@dataclass(frozen=True)
class _PartSettings:
    """What every part of one review shares: template, model, rules, target."""

    template: ReviewTemplate
    template_name: str
    #: A single model, or a recipe run as one review (slice 434, D2).
    model: _AliasModel | RecipeRef
    rules: ReviewRules
    rules_source: RulesSource
    allowed_tools: list[str] | None
    slice_info: SliceInfo | None
    # Initiative index of an architecture review (``plan`` param, no slice).
    arch_index: int | None
    # The files the diff scope check returned; a recipe's combs are told them (434 D4).
    changed_files: list[str]
    # A recipe's stages from every part run so far, so an abort stamps them all (434 D9).
    recipe_spent: list[RecipeStageResult] = field(default_factory=list[RecipeStageResult])
    # The ruling on a parent conflict, for a review made during that revision (438 D7).
    ruling: str | None = None
    # Anything but ``whole`` turns on the round rules of slice 954 for this review.
    round_scope: RoundScope = RoundScope.WHOLE
    # Set unless ``whole``: first or later round, and the range a later one reviews (954 D4).
    round_plan: RoundPlan | None = None
    # The model the open check's judge runs on: the judge template's, not the step's (954 D6).
    judge_model: str | None = None
    # The tree this review vouches for: a code review of a whole slice (204 D1).
    reviewed_tree: str | None = None


class ReviewAction:
    """Pipeline action that delegates to the review subsystem.

    Resolves template, model, and profile from ``context.params``,
    executes the review, persists the output file, and maps the
    ``ReviewResult`` to an ``ActionResult`` with verdict and findings.
    """

    @property
    def action_type(self) -> str:
        return ActionType.REVIEW

    def validate(self, config: dict[str, object]) -> list[ValidationError]:
        errors: list[ValidationError] = []
        if "template" not in config:
            errors.append(
                ValidationError(
                    field="template",
                    message="'template' is required for review action",
                    action_type=ActionType.REVIEW,
                )
            )
        # cwd comes from ActionContext.cwd, not from config
        return errors

    async def execute(self, context: ActionContext) -> ActionResult:
        try:
            return await self._review(context)
        except (
            ModelResolutionError,
            ModelPoolNotImplemented,
            UnknownModelAliasError,
            EffortRefusedError,
            KeyError,
            DiffRangeUnresolvedError,
            DiffSpecError,
            EmptyScopeError,
            TaskFileReadError,
            ReviewModelError,
            RoundScopeError,
        ) as exc:
            _logger.warning(
                "review: step %s failed before/during template resolution: %s",
                context.step_name,
                exc,
            )
            return self._exception_result(context, exc)
        except _PartProviderFailure as failure:
            # A named failure: one ERROR line, no traceback (as dispatch and summary do).
            _logger.error("review: step %s failed: %s", context.step_name, failure.error)
            return self._exception_result(context, failure.error, failure=failure)
        except RecipePartAborted as aborted:
            # Logged with its traceback where it happened (run_recipe_review).
            _logger.error("review: step %s failed: %s", context.step_name, aborted.error)
            result = self._exception_result(context, aborted.error)
            stamp(result.metadata, aborted.record)
            return result
        except Exception as exc:
            _logger.exception("review: unexpected error in step %s", context.step_name)
            return self._exception_result(context, exc)

    def _exception_result(
        self,
        context: ActionContext,
        exc: Exception,
        failure: _PartProviderFailure | None = None,
    ) -> ActionResult:
        """Build the ActionResult for an exception from _review().

        Best-effort template re-lookup detects whether this was a judge
        template so the failure surfaces as verdict=UNKNOWN/provenance=judge
        (never silently passing a checkpoint). If the template can't be
        found (e.g. the KeyError was the template lookup itself failing),
        falls back to the pre-301 verdict=None/provenance=None shape.
        """
        template_name = context.params.get("template")
        template: ReviewTemplate | None = (
            get_template(str(template_name)) if template_name is not None else None
        )
        is_judge = template is not None and template.is_judge
        # A used-up usage limit pauses the run at this step; a revise loop redoes the
        # round on resume instead of counting it (#370).
        metadata: dict[str, object] = usage_limit_stamp(exc)
        if failure is not None:
            stamp(metadata, failure.record)
            stamp_effort_sent(metadata, failure.effort_sent)
        return ActionResult(
            success=False,
            action_type=self.action_type,
            outputs={},
            error=str(exc),
            verdict="UNKNOWN" if is_judge else None,
            provenance=Provenance.JUDGE if is_judge else None,
            metadata=metadata,
        )

    async def _review(self, context: ActionContext) -> ActionResult:
        round_scope = round_scope_of(context.params)
        if round_scope is RoundScope.UNREVIEWED and branch_already_merged(context.prior_outputs):
            return skipped_review(context, ALREADY_MERGED)
        template_name = str(context.params["template"])
        template = self._load_template(template_name)

        inputs = self._base_inputs(context, template)

        # Auto-resolve template inputs from slice number when not explicit.
        # Mirrors CLI behavior: `sq review slice 154` resolves input/against
        # automatically — pipelines should do the same.
        # A split task breakdown resolves to one inputs dict per part file.
        slice_param = context.params.get("slice")
        slice_info: SliceInfo | None = None
        part_inputs = [inputs]
        # An initiative-scoped review (``plan``, no slice) reviews that
        # initiative's architecture document, as `sq review arch <n>` does.
        plan_param = context.params.get("plan")
        arch_index: int | None = None
        if slice_param is not None and "input" not in inputs:
            slice_info, part_inputs = self._resolve_slice_inputs(
                template_name, int(str(slice_param)), context.cf_client, inputs
            )
        elif plan_param is not None and "input" not in inputs:
            arch_index = int(str(plan_param))
            inputs["input"] = resolve_arch_file(arch_index, context.cwd)

        # Every part is validated before the first model call, so a missing
        # part-3 file fails the step without paying for parts 1 and 2.
        count = len(part_inputs)
        for number, part in enumerate(part_inputs, 1):
            self._validate_inputs(template, template_name, part, _part_label(number, count, part))
        require_diff(round_scope, template, part_inputs, context.step_name)
        round_plan: RoundPlan | None = None
        whole_range = part_inputs[0].get("diff")
        if round_scope is RoundScope.CHANGES:
            # Off the loop: git calls. Every part shares one diff, so the first decides.
            round_plan = await asyncio.to_thread(resolve_round, context, template, part_inputs[0])
        elif round_scope is RoundScope.UNREVIEWED and whole_range:
            round_plan = await asyncio.to_thread(
                plan_unreviewed, context, template, slice_info, whole_range
            )
            if round_plan is None:
                return skipped_review(context, NOTHING_UNREVIEWED)
            if round_plan.is_later:
                template = showing_every_file(template)
        if whole_range and slice_info is not None and not (round_plan and round_plan.is_later):
            template = await asyncio.to_thread(
                whole_slice_template, context, template, slice_info, whole_range
            )
        if round_plan is not None and round_plan.is_later:
            part_inputs = [later_round_inputs(part, round_plan) for part in part_inputs]
        # Before any reviewer runs, so it names what the reviewer is sent.
        tree = (
            await asyncio.to_thread(reviewed_tree, context, template, whole_range, round_plan)
            if slice_info is not None and whole_range
            else None
        )
        # Rules depend on the diff, file glob and rules params, never on the
        # part's input file, so every part shares one resolution.
        # A step-level allowed_tools overrides the template's default; None leaves the
        # template authoritative (slice 265).
        allowed_tools = resolve_allowed_tools(context, self.action_type)
        # Resolved once the diff and tool setting are certain, so a recipe is refused here
        # (D2). Classification reads recipe and alias files, so it runs off the loop.
        # Alias resolution stays on the loop: for a pool it fires the pool-selection
        # callback, which rewrites the run state file the heartbeat also writes.
        recipe = await asyncio.to_thread(
            self._classify_recipe,
            context,
            template,
            bool(part_inputs[0].get("diff")),
            allowed_tools == [],
        )
        model = recipe if recipe is not None else self._alias_model(context, template)
        # One part keeps its unsuffixed name; two or more are always keyed by
        # "input" (the fan-out key), and review_parts names them part-1..N.
        suffixes = (
            [None]
            if count == 1
            else [part.name_suffix for part in review_parts([p["input"] for p in part_inputs])]
        )
        if round_plan is not None and round_plan.is_later and not round_plan.reviewable_files:
            # Nothing reviewable changed: no reviewer runs, so no tool-isolation refusal or rules
            # apply either (954 D5 step 6).
            return await self._unreviewed_round(
                context,
                template,
                template_name,
                model,
                round_plan,
                part_inputs,
                suffixes,
                (slice_info, arch_index),
                tree,
            )
        rules, rules_source, changed_files = self._resolve_rules(
            context, template_name, part_inputs[0], round_plan
        )
        # `allowed_tools: []` asks for a tool-less review; refuse it before any model call
        # when the provider would still bring tools of its own (#306).
        if (
            allowed_tools == []
            and isinstance(model, _AliasModel)
            and (
                refusal := tool_isolation_failure(
                    action_type=self.action_type,
                    step_name=context.step_name,
                    model=model.resolved.model_id,
                    profile_name=model.profile_name,
                    route=DispatchRoute.AGENT,
                )
            )
        ):
            return refusal
        # Off the loop: it resolves each member alias (alias file reads).
        if recipe is not None and (
            refusal := await asyncio.to_thread(
                recipe_isolation_failure,
                recipe.recipe,
                action_type=self.action_type,
                step_name=context.step_name,
            )
        ):
            return refusal
        if recipe is not None and (diff := part_inputs[0].get("diff")):
            # Off the loop: git calls. Every part shares one diff.
            await asyncio.to_thread(assert_command_scope, recipe.recipe, template, diff, context.cwd)
        settings = _PartSettings(
            template=template,
            template_name=template_name,
            model=model,
            rules=rules,
            rules_source=rules_source,
            allowed_tools=allowed_tools,
            slice_info=slice_info,
            arch_index=arch_index,
            changed_files=changed_files,
            ruling=parent_conflict_ruling(context.params),
            round_scope=round_scope,
            round_plan=round_plan,
            judge_model=self._judge_model() if round_plan is not None and round_plan.is_later else None,
            reviewed_tree=tree,
        )
        # Any merge step in any part stops the whole review before a model call
        # (slice 933): offending parts save the gate's FAIL, clean parts nothing.
        if template_name == BuiltinReviewTemplate.TASKS and (
            gated := await self._gated_parts(settings, context, part_inputs, suffixes)
        ):
            return await self._folded(context, gated, model)
        results: list[ActionResult] = []
        for number, (part, suffix) in enumerate(zip(part_inputs, suffixes, strict=True), 1):
            if count > 1:
                _logger.info(
                    "review: step %s part %d/%d: %s",
                    context.step_name,
                    number,
                    count,
                    part["input"],
                )
            results.append(await self._run_part(settings, context, part, suffix, (number, count)))
        if slice_info is not None:
            saved = [path for result in results if (path := review_file(result)) is not None]
            if len(saved) == count:
                await asyncio.to_thread(archive_stale_parts, [Path(path) for path in saved])
        return await self._folded(context, results, model)

    @staticmethod
    async def _folded(
        context: ActionContext, parts: list[ActionResult], model: _AliasModel | RecipeRef
    ) -> ActionResult:
        """The step's one result, with its findings' outcome record opened (955 D1)."""
        result = fold_review_parts(parts)
        if isinstance(model, RecipeRef):
            await open_outcomes(context, result, model, None)
        else:
            alias = model.resolved.alias or model.resolved.model_id
            await open_outcomes(context, result, None, alias)
        return result

    def _load_template(self, template_name: str) -> ReviewTemplate:
        load_all_templates()
        template = get_template(template_name)
        if template is None:
            raise KeyError(f"Review template '{template_name}' not found")
        return template

    def _alias_model(self, context: ActionContext, template: ReviewTemplate) -> _AliasModel:
        """The winning cascade candidate resolved as a model, with its review profile."""
        resolved = self._resolve_alias(context, template)
        # Same cascade `sq review` uses: explicit param → alias → template →
        # default_review_profile config → SDK (#184).
        profile_name = resolve_review_profile(
            self._explicit_profile(context), resolved.profile, template
        ).name
        _logger.info(
            "review: step %s profile=%s model=%s", context.step_name, profile_name, resolved.model_id
        )
        return _AliasModel(resolved=resolved, profile_name=profile_name)

    def _classify_recipe(
        self, context: ActionContext, template: ReviewTemplate, has_diff: bool, no_tools: bool
    ) -> RecipeRef | None:
        """A ``RecipeRef`` when the winning candidate names a recipe this review can run
        (slice 434, D2); a recipe it cannot run raises ``ReviewModelError``."""
        action_model = str(context.params["model"]) if "model" in context.params else None
        step_model = str(context.params["step_model"]) if "step_model" in context.params else None
        candidates = context.resolver.cascade_candidates(
            action_model=action_model, step_model=step_model
        )
        candidate = next((c for c in candidates if c is not None), None)
        if candidate is None:
            recipe_can_run = has_diff and not no_tools and self._explicit_profile(context) is None
            candidate = default_reviewer(template, recipe_can_run=recipe_can_run)
        if candidate is None or candidate.startswith(POOL_PREFIX):
            return None
        profile_source = review_profile_source(self._explicit_profile(context) is not None, template)
        ref = resolve_review_model_ref(
            candidate,
            profile_source=profile_source,
            search_dirs=production_recipe_dirs(Path(context.cwd)),
            template=template,
            has_diff=has_diff,
            explicit_profile=self._explicit_profile(context),
            no_tools=no_tools,
            caller_rules=RULES_CONTENT_KEY in context.params,
            **step_effort_argument(context.params),
        )
        if not isinstance(ref, RecipeRef):
            return None
        _logger.info("review: step %s recipe=%s", context.step_name, ref.recipe.name)
        return ref

    def _resolve_alias(self, context: ActionContext, template: ReviewTemplate) -> ResolvedModel:
        # Model resolution — same pattern as dispatch, with one addition: when
        # the standard cascade (CLI/action/step/pipeline/config) is entirely
        # empty, fall back to the review's own default (review/default_reviewer.py),
        # as `sq review` does. Without this, a judge
        # template's declared default model is silently unreachable from any
        # pipeline `review:` step.
        action_model = str(context.params["model"]) if "model" in context.params else None
        step_model = str(context.params["step_model"]) if "step_model" in context.params else None
        # resolve_full, not resolve: the alias's tool_use gate and output budget can
        # only be read while its name is known (slice 924 D6).
        # The profile source is this step's own (param, template, config), not the
        # run-level one, so the alias check agrees with `sq review` (#175, #184).
        profile_source = review_profile_source(self._explicit_profile(context) is not None, template)
        effort = step_effort_argument(context.params)
        try:
            return context.resolver.resolve_full(
                action_model, step_model, profile_source=profile_source, **effort
            )
        except ModelResolutionError:
            # A recipe that can run was already chosen by ``_classify_recipe``.
            default = default_reviewer(template, recipe_can_run=False)
            if default is None:
                raise
            return context.resolver.resolve_full(
                default, step_model, profile_source=profile_source, **effort
            )

    @staticmethod
    def _explicit_profile(context: ActionContext) -> str | None:
        return str(context.params["profile"]) if "profile" in context.params else None

    def _base_inputs(self, context: ActionContext, template: ReviewTemplate) -> dict[str, str]:
        cwd = context.cwd
        inputs: dict[str, str] = {"cwd": cwd}
        for key in _INPUT_PASSTHROUGH_KEYS:
            if key in context.params:
                inputs[key] = str(context.params[key])
        _default_diff_to_first_head(inputs, context.params, template)

        # A step-supplied bare ref needs merge-base semantics exactly as the
        # CLI's --diff does (issue #89). Interface parity is the point: `sq run`
        # is the less-watched entry point, so a range bug here is the harder one
        # to notice. Slice-derived ranges are resolved below and arrive explicit,
        # so only the step-supplied value passes through here.
        if inputs.get("diff"):
            inputs["diff"] = normalize_diff_spec(inputs["diff"], cwd)
        return inputs

    def _validate_inputs(
        self,
        template: ReviewTemplate,
        template_name: str,
        inputs: dict[str, str],
        part_label: str,
    ) -> None:
        """Raise KeyError naming what is missing; ``part_label`` names a split part."""
        where = f" ({part_label})" if part_label else ""
        # Check required inputs are satisfied after auto-resolution
        missing = [inp.name for inp in template.required_inputs if inp.name not in inputs]
        if missing:
            names = ", ".join(missing)
            raise KeyError(
                f"Review template '{template_name}' missing required "
                f"input(s){where}: {names}. The prior step may not have "
                f"created the expected file."
            )

        # input/against must name real files — a stale path would otherwise
        # reach the model with its content silently absent, and the model
        # reviews a document it never saw (issue #18).
        not_found = missing_input_files(inputs)
        if not_found:
            details = ", ".join(f"{key}={value}" for key, value in not_found)
            raise KeyError(
                f"Review template '{template_name}' input file(s) not "
                f"found{where}: {details}. The prior step may not have created "
                f"the expected file."
            )

    @staticmethod
    def _judge_model() -> str:
        """The open check's judge model: the judge template's own (954 D6), never the step's.

        Raises ``RoundScopeError`` when the template is missing or names no model. A ``None``
        here would send the judge down the resolver cascade to the review step's own model.
        """
        template = get_template(JUDGE_TEMPLATE_NAME)
        if template is None or not template.model:
            raise RoundScopeError(
                f"the '{JUDGE_TEMPLATE_NAME}' template is missing or names no model; a later "
                f"round needs its model to check which earlier findings are still open"
            )
        return template.model

    def _resolve_rules(
        self,
        context: ActionContext,
        template_name: str,
        inputs: dict[str, str],
        round_plan: RoundPlan | None = None,
    ) -> tuple[ReviewRules, RulesSource, list[str]]:
        # Rules content — mirror CLI: template rules + language auto-detection,
        # layered on any explicit rules_content passed in via params.
        cwd = context.cwd
        manual_rules = (
            str(context.params[RULES_CONTENT_KEY]) if RULES_CONTENT_KEY in context.params else None
        )
        diff_ref = inputs.get("diff")
        exclude_raw = inputs.get("diff_exclude_patterns")
        exclude_patterns = (
            [p.strip() for p in exclude_raw.split(",") if p.strip()] if exclude_raw else None
        )

        # Pre-flight: refuse a range with nothing reviewable in it before the
        # model is called. `sq run` is the path that clears review gates, so a
        # review of nothing passing here is the harm this guard exists to stop
        # (issue #62). Outside the rules-dir branch by design — a review with no
        # rules directory needs the guard just as much.
        # A later round's files are the round range's, already listed and checked (954 D5).
        changed_files: list[str] = []
        later = round_plan is not None and round_plan.is_later
        if later and round_plan is not None:
            changed_files = list(round_plan.reviewable_files)
        elif diff_ref:
            changed_files = assert_reviewable_scope(diff_ref, cwd, exclude_patterns)

        rules_dir, rules_source = resolve_rules_dir(cwd, None, None)
        file_paths: list[str] = []
        if rules_dir is not None:
            if later:
                file_paths = list(changed_files)
            elif diff_ref:
                file_paths = extract_diff_paths(diff_ref, cwd, exclude_patterns)
            if not file_paths and inputs.get("files"):
                import glob as _glob

                file_paths = _glob.glob(inputs["files"], root_dir=cwd)
        rules = load_review_rules(
            template_name,
            rules_dir,
            file_paths=file_paths,
            manual_rules_content=manual_rules,
            cwd=cwd,
            guide_rules_dir=guide_rules_dir(cwd),
        )
        return rules, rules_source, changed_files

    async def _run_part(
        self,
        settings: _PartSettings,
        context: ActionContext,
        inputs: dict[str, str],
        name_suffix: str | None = None,
        position: tuple[int, int] = (1, 1),
    ) -> ActionResult:
        """Review one part: model call, judge enforcement, save, result.

        ``position`` is (part number, part count), used only to name the part
        in log lines when the review is split.
        """
        capture = require_capture(context.usage_capture, self.action_type)
        model = settings.model
        if isinstance(model, RecipeRef):
            return await self._run_recipe_part(settings, context, inputs, model, name_suffix, position)
        try:
            result = await run_review_with_profile(
                settings.template,
                inputs,
                profile=model.profile_name,
                model=model.resolved.model_id,
                rules_content=settings.rules.content,
                allowed_tools=settings.allowed_tools,
                model_allows_tools=model.resolved.allows_tools,
                max_output_tokens=model.resolved.max_output_tokens,
                effort=model.resolved.effort,
                alias=model.resolved.alias,
                pricing_warned=capture.warned,
                ruling=settings.ruling,
            )
        except ProviderError as exc:
            # For a pipeline run the artifact is the whole durable record, so a
            # provider failure that leaves nothing on disk erases the only
            # evidence of why the step failed (#84). The step still fails, with
            # what the call spent before it failed (slice 175 D5).
            # Off-thread: the save runs a git subprocess bounded at 30s plus
            # file I/O, and no blocking call belongs on the event loop inside
            # an async def (project async rule; the frontmatter gate states the
            # same convention).
            saved = await asyncio.to_thread(
                _save_failure_artifact,
                exc,
                settings.template_name,
                settings.slice_info,
                model=model.resolved.model_id,
                source_document=inputs.get("input"),
                tools_given=list(settings.allowed_tools) if settings.allowed_tools else None,
                cwd=context.cwd,
                step_name=context.step_name,
                step_index=context.step_index,
                run_id=context.run_id,
                profile=model.profile_name,
                name_suffix=name_suffix,
            )
            artifact = saved if saved is not None else "not written"
            if position[1] > 1:
                _logger.warning(
                    "review: provider failed in step %s part %d/%d; failure artifact: %s",
                    context.step_name,
                    *position,
                    artifact,
                )
            else:
                _logger.warning(
                    "review: provider failed in step %s; failure artifact: %s",
                    context.step_name,
                    artifact,
                )
            # The call already resolved this profile, so the lookup cannot mask exc.
            effort_sent = effort_sent_by_profile(model.profile_name, model.resolved.effort)
            record = capture.record_from_error(
                model.resolved, exc, model=model.resolved.model_id, effort_sent=effort_sent
            )
            # Raised, not returned: a failed part must stop the step before later
            # parts run or the fold sees a part with no verdict.
            raise _PartProviderFailure(exc, record, effort_sent) from exc

        # Traceability (slice 195 D12, #139): the run that wrote this review.
        result.run_id = context.run_id
        # Slice 940 D6: the profile this step resolved, recorded as aiProfile.
        result.profile = model.profile_name
        # Slice 935 D7: the language rules this review was given, recorded as projectRules.
        result.project_rules = list(settings.rules.language_rules)
        judge_usage = await self._finish_scoped(settings, context, result)
        verdict, provenance, verdict_override = self._enforce_verdict(settings, context, result)
        review_file_path = await self._save_part(
            settings, context, result, inputs, verdict_override, name_suffix, position
        )
        part = self._part_result(settings, result, inputs, review_file_path, verdict, provenance)
        stamp(part.metadata, capture.record_from_review(result, model.resolved, result.effort))
        add_judge_usage(part.metadata, judge_usage)
        stamp_effort_sent(part.metadata, result.effort)
        await self._stamp_range_end(settings, context, part.metadata)
        return part

    async def _run_recipe_part(
        self,
        settings: _PartSettings,
        context: ActionContext,
        inputs: dict[str, str],
        ref: RecipeRef,
        name_suffix: str | None,
        position: tuple[int, int],
    ) -> ActionResult:
        """Run the recipe for one part (slice 434): same rules, inputs, save and mapping."""
        capture = require_capture(context.usage_capture, self.action_type)

        judge_usages: list[UsageRecord | None] = []

        async def save(result: ReviewResult) -> str | None:
            rules = settings.rules.language_rules if ref.recipe.sends_rules else []
            result.project_rules = list(rules)
            judge_usages.append(await self._finish_scoped(settings, context, result))
            return await self._save_part(settings, context, result, inputs, None, name_suffix, position)

        def to_action_result(result: ReviewResult, review_file: str | None) -> ActionResult:
            return self._part_result(
                settings, result, inputs, review_file, result.verdict.value, Provenance.REVIEW
            )

        part = RecipePart(
            ref=ref,
            template=settings.template,
            inputs=inputs,
            rules_content=settings.rules.content,
            allowed_tools=settings.allowed_tools,
            changed_files=settings.changed_files,
            spent=settings.recipe_spent,
            ruling=settings.ruling,
        )
        action_result = await run_recipe_part(
            part,
            context,
            save=save,
            to_action_result=to_action_result,
            pricing_warned=capture.warned,
        )
        for judge_usage in judge_usages:
            add_judge_usage(action_result.metadata, judge_usage)
        await self._stamp_range_end(settings, context, action_result.metadata)
        return action_result

    async def _unreviewed_round(
        self,
        context: ActionContext,
        template: ReviewTemplate,
        template_name: str,
        model: _AliasModel | RecipeRef,
        plan: RoundPlan,
        part_inputs: list[dict[str, str]],
        suffixes: Sequence[str | None],
        subject: tuple[SliceInfo | None, int | None],
        tree: str | None,
    ) -> ActionResult:
        """A later round that changed no reviewable file (954 D5 step 6).

        No reviewer or recipe runs. The earlier findings are checked against what did change
        and the open ones carry forward; the file is saved, and the range end stamped, so the
        next round starts after this one. Only the judge's spend, if it was asked, is recorded.
        """
        settings = _PartSettings(
            template=template,
            template_name=template_name,
            model=model,
            rules=ReviewRules(content=None),
            rules_source=RulesSource.NONE,
            allowed_tools=None,
            slice_info=subject[0],
            arch_index=subject[1],
            changed_files=[],
            round_scope=RoundScope.CHANGES,
            round_plan=plan,
            judge_model=self._judge_model(),
            reviewed_tree=tree,
        )
        recipe_name = model.recipe.name if isinstance(model, RecipeRef) else None
        count = len(part_inputs)
        results: list[ActionResult] = []
        for number, (part, suffix) in enumerate(zip(part_inputs, suffixes, strict=True), 1):
            result = no_reviewer_result(template_name, part, recipe_name)
            result.run_id = context.run_id
            judge_usage = await finish_later_round(
                context, plan, result, judge_model=settings.judge_model
            )
            path = await self._save_part(settings, context, result, part, None, suffix, (number, count))
            part_result = self._part_result(
                settings, result, part, path, result.verdict.value, Provenance.REVIEW
            )
            stamp(part_result.metadata, judge_usage)
            await self._stamp_range_end(settings, context, part_result.metadata)
            results.append(part_result)
        return await self._folded(context, results, model)

    @staticmethod
    async def _finish_scoped(
        settings: _PartSettings, context: ActionContext, result: ReviewResult
    ) -> UsageRecord | None:
        """The round rules on a reviewer's result: a later round's composition (954 D5), else
        the move of findings outside the change (D2). The judge's usage record, if it ran."""
        plan = settings.round_plan
        if plan is None:
            return None
        if plan.is_later:
            return await finish_later_round(context, plan, result, judge_model=settings.judge_model)
        await apply_scope_to_result(result, plan.whole_range, context.cwd)
        return None

    @staticmethod
    async def _stamp_range_end(
        settings: _PartSettings, context: ActionContext, metadata: dict[str, object]
    ) -> None:
        """Record where the review's whole range ends, for the next round to start from (D5)."""
        if settings.round_plan is not None:
            await stamp_range_end_off_thread(metadata, settings.round_plan.whole_range, context.cwd)

    async def _gated_parts(
        self,
        settings: _PartSettings,
        context: ActionContext,
        part_inputs: list[dict[str, str]],
        suffixes: Sequence[str | None],
    ) -> list[ActionResult]:
        """Save and map the task gate's FAIL results; empty when every part is clean."""
        # Off-thread: file reads and per-line regex scans have no <1ms bound
        # (project async rule), the same reason _save_part runs off-thread.
        gated = await asyncio.to_thread(gate_task_files, part_inputs)
        count = len(part_inputs)
        results: list[ActionResult] = []
        for number, (part, suffix) in enumerate(zip(part_inputs, suffixes, strict=True), 1):
            result = gated.get(part["input"])
            if result is None:
                continue
            result.run_id = context.run_id
            path = await self._save_part(settings, context, result, part, None, suffix, (number, count))
            verdict = result.verdict.value
            results.append(self._part_result(settings, result, part, path, verdict, Provenance.REVIEW))
        return results

    def _enforce_verdict(
        self, settings: _PartSettings, context: ActionContext, result: ReviewResult
    ) -> tuple[str, str, str | None]:
        """Return (verdict, provenance, verdict_override for persistence).

        Judge enforcement runs before persistence: judge templates instruct
        the model to omit a verdict line (score is the source of truth), so
        result.verdict is always UNKNOWN for them. The persisted file must
        show the threshold-derived verdict instead, not the always-empty
        raw parse.

        Threshold resolution/enforcement must not discard an already-
        successful model call: a malformed threshold override (e.g. a
        non-numeric pass_floor) degrades to UNKNOWN with a WARNING rather
        than raising here, so persistence still runs and the review
        artifact is saved (slice 303 F003).
        """
        template_name = settings.template_name
        if not settings.template.is_judge:
            return result.verdict.value, Provenance.REVIEW, None
        judge_override = context.params.get("judge")
        step_override = (
            cast(dict[str, object], judge_override) if isinstance(judge_override, dict) else None
        )
        verdict, provenance = judge_verdict(
            result, template_name, settings.template.judge, step_override, _logger
        )
        return verdict, provenance, verdict

    async def _save_part(
        self,
        settings: _PartSettings,
        context: ActionContext,
        result: ReviewResult,
        inputs: dict[str, str],
        verdict_override: str | None,
        name_suffix: str | None,
        position: tuple[int, int],
    ) -> str | None:
        """Persist one part's review artifact; ``None`` when the save failed.

        When slice_info is available, use save_review_result for correct
        naming (e.g. 154-review.slice.prompt-only-loops.md). Otherwise
        fall back to the step name/index target.
        """
        cwd = context.cwd
        # revision_number (slice 911 Part B): the loop iteration this review
        # ran in, supplied only when it actually ran inside a loop.
        revision_number = context.iteration if context.iteration >= 1 else None
        try:
            # Off-thread for the same reason the provider-failure branch is:
            # the save runs a git subprocess bounded at 30s through the
            # target's reviewed_sha(), plus archive_existing_review's read and
            # write, and no blocking call belongs on the event loop inside an
            # async def (project async rule).
            if settings.slice_info is not None:
                return str(
                    await asyncio.to_thread(
                        save_review_result,
                        result,
                        settings.template_name,
                        settings.slice_info,
                        reviews_dir=Path(cwd) / REVIEWS_DIR,
                        input_file=inputs.get("input"),
                        name_suffix=name_suffix,
                        verdict_override=verdict_override,
                        revision_number=revision_number,
                        reviewed_tree=settings.reviewed_tree,
                    )
                )
            # Through the contract rather than format + save_review_file
            # directly (slice 383, D2). This is the one save path that
            # never ran archive_existing_review's guard, so it could
            # overwrite a review whose prior content could not be
            # preserved; routing it here closes that gap. The refusal
            # arrives as OSError where the old call returned None, and the
            # boundary below keeps it non-fatal to the action exactly as
            # a write failure was.
            return str(
                await asyncio.to_thread(
                    save_review_result,
                    result,
                    settings.template_name,
                    reviews_dir=Path(cwd) / REVIEWS_DIR,
                    input_file=inputs.get("input"),
                    name_suffix=name_suffix,
                    verdict_override=verdict_override,
                    revision_number=revision_number,
                    target=self._save_target(settings, context, inputs),
                )
            )
        except Exception:  # noqa: BLE001
            # Boundary by design: this block only persists the review markdown
            # artifact (file write + templating + a git-sha subprocess call);
            # the review itself already succeeded and its result is returned
            # regardless. A failure to save the secondary artifact must
            # not fail the action's primary output, the review response.
            if position[1] > 1:
                _logger.exception(
                    "review: failed to persist review file for step %s part %d/%d: %s",
                    context.step_name,
                    *position,
                    inputs["input"],
                )
            else:
                _logger.exception(
                    "review: failed to persist review file for step %s",
                    context.step_name,
                )
            return None

    @staticmethod
    def _save_target(
        settings: _PartSettings, context: ActionContext, inputs: dict[str, str]
    ) -> SaveTargetProtocol:
        """Where a review with no slice_info saves: its arch doc, else its step."""
        if settings.arch_index is not None:
            return ArchTarget(
                settings.arch_index,
                inputs["input"],
                cwd=context.cwd,
                rules_source=settings.rules_source,
            )
        return StepTarget(
            context.step_name,
            context.step_index,
            cwd=context.cwd,
            rules_source=settings.rules_source,
        )

    def _part_result(
        self,
        settings: _PartSettings,
        result: ReviewResult,
        inputs: dict[str, str],
        review_file_path: str | None,
        verdict: str,
        provenance: str,
    ) -> ActionResult:
        """Map one part's ReviewResult → ActionResult."""
        outputs: dict[str, object] = {ReviewOutputKey.RESPONSE: result.raw_output}
        if review_file_path is not None:
            outputs[ReviewOutputKey.REVIEW_FILE] = review_file_path
        # What was reviewed, so a `feedback: review` dispatch can name the file
        # to revise in place (slice 195 D8).
        if "input" in inputs:
            outputs[ReviewOutputKey.INPUT_FILE] = inputs["input"]
            # Its parent documents, for a revise that cannot read files (slice 268 D6).
            if settings.slice_info is not None:
                outputs[ReviewOutputKey.CONTEXT_FILES] = build_context_files(
                    inputs.get("against"), settings.slice_info
                )

        return ActionResult(
            success=True,
            action_type=self.action_type,
            outputs=outputs,
            verdict=verdict,
            findings=self._finding_dicts(result),
            # Numeric scoring foundation (slice 300): pass through score/criteria.
            score=result.score,
            criteria=result.criteria,
            provenance=provenance,
            metadata={
                # Slice 927 D10: the model that answered, not the one requested — the
                # same distinction the artifact's aiModel/requestedModel pair makes.
                "model": result.model,
                **self._model_metadata(settings.model),
                "template": settings.template_name,
                **(
                    {REVIEWED_TREE_KEY: settings.reviewed_tree}
                    if settings.reviewed_tree is not None
                    else {}
                ),
                # Absent when the review ran without tools, so a zero count always means
                # "offered and declined" rather than "never offered" (design D5).
                **(
                    {
                        TOOLS_GIVEN_KEY: result.tools_given,
                        TOOL_CALLS_MADE_KEY: result.tool_calls_made or 0,
                    }
                    if result.tools_given
                    else {}
                ),
                # #382: what the review opened and searched, when the provider recorded it.
                **(read_summary(result.tool_calls) if result.tool_calls is not None else {}),
            },
        )

    @staticmethod
    def _finding_dicts(result: ReviewResult) -> list[object]:
        """The findings as dicts; a recipe review's also name their reviewers (955 D6)."""
        dicts: list[object] = [sf.__dict__ for sf in result.structured_findings]
        if result.recipe is None:
            return dicts
        return [
            {**sf.__dict__, FINDING_REVIEWERS: reviewers}
            for sf, reviewers in zip(
                result.structured_findings, result.recipe.finding_reviewers, strict=True
            )
        ]

    @staticmethod
    def _model_metadata(model: _AliasModel | RecipeRef) -> dict[str, object]:
        """What a part's metadata says was asked for; a recipe has no model or profile."""
        if isinstance(model, RecipeRef):
            return {"requested_model": model.recipe.name, "profile": None}
        return {"requested_model": model.resolved.model_id, "profile": model.profile_name}

    def _resolve_slice_inputs(
        self,
        template_name: str,
        slice_index: int,
        cf_client: CfClientProtocol,
        inputs: dict[str, str],
    ) -> tuple[SliceInfo | None, list[dict[str, str]]]:
        """Auto-resolve review inputs from slice number via CF, one dict per part.

        Delegates to ``resolve_template_input_parts`` using the declarative
        registry. Returns the resolved SliceInfo for use in file persistence
        naming, or ``(None, [inputs])`` when the slice cannot be resolved.
        """
        try:
            info = resolve_slice_info(cf_client, slice_index)
        except (ValueError, TypeError) as exc:
            _logger.warning("review: could not resolve slice %d: %s", slice_index, exc)
            return None, [inputs]

        return info, resolve_template_input_parts(template_name, info, inputs.get("cwd", ""), inputs)


def _default_diff_to_first_head(
    inputs: dict[str, str], params: Mapping[str, object], template: ReviewTemplate
) -> None:
    """Review every commit of the run when the review names nothing to review (slice 429 D4).

    Applies only to a review with no ``slice``, ``plan``, ``diff``, ``files`` or ``input``
    whose template takes a ``diff`` and whose run recorded its first head. The bare sha
    then goes through ``normalize_diff_spec`` like any step-supplied ref.
    """
    names_a_subject = any(params.get(key) is not None for key in _SUBJECT_PARAM_KEYS)
    takes_diff = any(
        spec.name == "diff" for spec in (*template.required_inputs, *template.optional_inputs)
    )
    first_head = params.get(RUN_FIRST_HEAD)
    if not names_a_subject and takes_diff and first_head:
        inputs["diff"] = str(first_head)


def _part_label(number: int, count: int, inputs: dict[str, str]) -> str:
    """Name a split part for error messages; empty for a single-part review."""
    if count == 1:
        return ""
    return f"part {number}/{count}: {inputs['input']}"


register_action(ActionType.REVIEW, ReviewAction())
