"""Prompt-only pipeline renderer — generates step instructions without execution.

Converts pipeline step configs into structured instruction objects that can be
serialized as JSON and consumed by external callers (e.g. the /sq:run slash
command). This is the core of the --prompt-only mode.
"""

from __future__ import annotations

import json
import logging
import os
import shlex
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import TYPE_CHECKING, cast

from squadron.core.models import Effort
from squadron.models.aliases import UnknownModelAliasError
from squadron.pipeline.actions import ActionType
from squadron.pipeline.commit_plan import (
    MESSAGE_PARAM,
    PATHS_PARAM,
    PLAN_PARAM,
    REVIEW_TEMPLATE_PARAM,
    SLICE_PARAM,
    SUBJECT_PARAM,
    CommitSubject,
)
from squadron.pipeline.compaction_templates import (
    load_compaction_template,
    render_instructions,
)
from squadron.pipeline.dispatch_keys import DISPATCH_IO_KEYS
from squadron.pipeline.emit import clipboard_enabled, resolve_optional_clipboard
from squadron.pipeline.executor import (
    resolve_placeholders,
)
from squadron.pipeline.fix_prompt_args import FixRenderError, fix_commit_args, fix_context_args
from squadron.pipeline.guarded_commit import GUARDED_PARAM
from squadron.pipeline.intelligence.pools.models import PoolNotFoundError
from squadron.pipeline.loop_commit import round_commit_params
from squadron.pipeline.loop_rules import is_merge_loop
from squadron.pipeline.merge_loop_render import CHECKS_INSTRUCTION, merge_loop_actions
from squadron.pipeline.resolver import ModelPoolNotImplemented, ModelResolutionError
from squadron.pipeline.resume_command import resume_command
from squadron.pipeline.step_effort import STEP_EFFORT_KEY, asked_effort, step_effort_argument
from squadron.pipeline.steps import StepTypeName, get_step_type
from squadron.pipeline.steps.branch import ACCEPT_PARAM, WHEN_PARAM
from squadron.pr.tasks import block_reasons_sentence
from squadron.providers.profiles import is_sdk_profile
from squadron.recipes.model_ref import RecipeRef, ReviewModelError, resolve_review_model_ref
from squadron.recipes.recipe_search import production_recipe_dirs

if TYPE_CHECKING:
    from collections.abc import Sequence

    from squadron.pipeline.models import StepConfig
    from squadron.pipeline.resolver import ModelResolver

_logger = logging.getLogger(__name__)

# Step types whose ``expand()`` is empty because the executor runs them directly. Prompt-only
# mode has no executor, so these steps produce no instructions (issue 145).
EXECUTOR_ONLY_STEP_TYPES = frozenset({StepTypeName.EACH, StepTypeName.LOOP, StepTypeName.FAN_OUT})

# Config key a loop-round commit instruction carries its round number under.
_ROUND_KEY = "round"

# ---------------------------------------------------------------------------
# Data models
# ---------------------------------------------------------------------------


class PromptOnlyUnsupportedError(ValueError):
    """A step uses a feature that only ``sq run`` can carry out (slice 949 D9)."""


@dataclass
class ActionInstruction:
    """A single action's instructions for prompt-only output."""

    action_type: str
    instruction: str
    command: str | None = None
    model: str | None = None
    model_switch: str | None = None
    template: str | None = None
    trigger: str | None = None
    resolved_instructions: str | None = None
    emit: list[str] | None = None


@dataclass
class StepInstructions:
    """Complete instructions for one pipeline step."""

    run_id: str
    step_name: str
    step_type: str
    step_index: int
    total_steps: int
    actions: list[ActionInstruction]

    def to_json(self) -> str:
        """Serialize to indented JSON string."""
        return json.dumps(asdict(self), indent=2)


@dataclass
class CompletionResult:
    """Returned when no more steps remain in the pipeline."""

    status: str
    message: str
    run_id: str

    def to_json(self) -> str:
        """Serialize to indented JSON string."""
        return json.dumps(asdict(self), indent=2)


# ---------------------------------------------------------------------------
# Action instruction builders
# ---------------------------------------------------------------------------


def _render_cf_op(config: dict[str, object], params: dict[str, object]) -> ActionInstruction:
    """Build instruction for a cf-op action (set_phase or build_context)."""
    operation = str(config.get("operation", ""))
    if operation == "set_arch":
        plan = config.get("plan", "")
        return ActionInstruction(
            action_type=ActionType.CF_OP,
            instruction=(
                f"Switch to the architecture that owns plan {plan}: run the command, open "
                "the file its `slicePlan` field names, and run `cf set arch` with the stem "
                "of that file's `parent:` frontmatter. Never run `cf set plan`."
            ),
            command=f"cf list slices {plan} --json",
        )
    if operation == "set_phase":
        phase = config.get("phase", "")
        return ActionInstruction(
            action_type=ActionType.CF_OP,
            instruction=f"Set phase to {phase}",
            command=f"cf set phase {phase}",
        )
    if operation == "set_slice":
        slice_id = config.get("slice", "")
        return ActionInstruction(
            action_type=ActionType.CF_OP,
            instruction=f"Set slice to {slice_id}",
            command=f"cf set slice {slice_id}",
        )
    if operation == "build_context":
        return ActionInstruction(
            action_type=ActionType.CF_OP,
            instruction="Build context",
            command="cf build",
        )
    if operation == "summarize":
        return ActionInstruction(
            action_type=ActionType.CF_OP,
            instruction="Summarize context",
            command="cf summarize",
        )
    return ActionInstruction(
        action_type=ActionType.CF_OP,
        instruction=f"CF operation: {operation}",
        command=f"cf {operation}",
    )


_DISPATCH_INTERNAL_PARAM_KEYS = frozenset(
    {
        "_fan_out_branch_index",
        "prompt",
        "system_prompt",
        "model",
        "step_model",
        "profile",
    }
)


def user_session_effort_refusal(effort: Effort, model: str | None, profile: str | None) -> str | None:
    """Why ``effort`` cannot apply to a prompt-only dispatch or summary, or ``None``.

    One on a Claude model, or naming no model, runs in the user's own Claude Code session,
    whose level squadron cannot set (slice 958 D7).
    """
    if model is not None and not is_sdk_profile(profile):
        return None
    what = "a step that names no model" if model is None else f"'{model}'"
    return (
        f"effort {effort} cannot be set: in prompt-only mode {what} runs in your own Claude "
        "Code session, whose effort squadron cannot change; run the pipeline with `sq run`"
    )


def _require_effort_applies(
    config: dict[str, object], model: str | None = None, profile: str | None = None
) -> None:
    """Raise when the action asks for a level its place in the user's session cannot take."""
    effort = asked_effort(config, STEP_EFFORT_KEY)
    if effort is None:
        return
    if (refusal := user_session_effort_refusal(effort, model, profile)) is not None:
        raise PromptOnlyUnsupportedError(refusal)


def _render_dispatch(
    config: dict[str, object],
    params: dict[str, object],
    resolver: ModelResolver,
) -> ActionInstruction:
    """Build instruction for a dispatch action.

    SDK profiles: in-session path (model_switch, no command).
    Non-SDK profiles: emits a ``sq _dispatch-run`` command for the harness.

    The file and reply keys (slice 949) need ``sq run``: the harness cannot read the
    files, hand a reply between steps or write the output files, so rendering them
    would silently drop them.
    """
    if unsupported := [key for key in DISPATCH_IO_KEYS if key in config]:
        raise PromptOnlyUnsupportedError(
            f"dispatch step uses {', '.join(unsupported)}, which prompt-only mode cannot "
            "honor; run the pipeline with `sq run`"
        )
    action_model = str(config["model"]) if config.get("model") else None

    if action_model is None:
        _require_effort_applies(config)
        return ActionInstruction(
            action_type=ActionType.DISPATCH,
            instruction="Execute the work using the assembled context",
        )

    resolved = resolver.resolve_full(action_model, **step_effort_argument(config))
    model_id, profile = resolved.model_id, resolved.profile
    _require_effort_applies(config, action_model, profile)

    if is_sdk_profile(profile):
        return ActionInstruction(
            action_type=ActionType.DISPATCH,
            instruction="Execute the work using the assembled context",
            model=model_id,
            model_switch=f"/model {action_model}",
        )

    # Non-SDK: emit a command for the harness to run externally.
    extra_params = [
        f"--param {shlex.quote(f'{k}={v}')}"
        for k, v in params.items()
        if k not in _DISPATCH_INTERNAL_PARAM_KEYS
    ]
    param_str = (" " + " ".join(extra_params)) if extra_params else ""
    # The command carries the resolved id, not the alias, so the effort (the step's, else
    # the alias's) rides along explicitly or the CLI dispatch would drop it (slice 420 D4).
    effort_str = f" --effort {resolved.effort.value}" if resolved.effort is not None else ""
    command = (
        f"sq _dispatch-run"
        f" --prompt-file {{tmp_path}}"
        f" --model {shlex.quote(model_id)}"
        f" --profile {shlex.quote(profile or '')}"
        f"{effort_str}"
        f"{param_str}"
    )

    return ActionInstruction(
        action_type=ActionType.DISPATCH,
        instruction=("Run the 'command' field via Bash. Capture stdout as the dispatch response."),
        model=model_id,
        command=command,
    )


def _is_recipe_name(name: str, cwd: str, effort: Effort | None = None) -> bool:
    """Whether *name* classifies as a recipe. Unknown names are left to the resolver
    (``profile_source=True`` stops classification judging them); a broken recipe or a
    name that is both is logged and also left to it, since ``sq review`` refuses it.
    With an asked ``effort``, what cannot run at it raises ``PromptOnlyUnsupportedError``."""
    try:
        ref = resolve_review_model_ref(
            name,
            profile_source=True,
            search_dirs=production_recipe_dirs(Path(cwd)),
            template=None,
            has_diff=False,
            explicit_profile=None,
            no_tools=False,
            effort=effort,
        )
    except ReviewModelError as exc:
        if effort is not None:
            raise PromptOnlyUnsupportedError(str(exc)) from exc
        _logger.warning("review action: %s", exc)
        return False
    return isinstance(ref, RecipeRef)


def _render_review(
    config: dict[str, object],
    params: dict[str, object],
    resolver: ModelResolver,
    *,
    verbosity: int = 0,
    cwd: str = ".",
) -> ActionInstruction:
    """Build instruction for a review action; ``cwd`` is where the rendered command runs."""
    template_name = str(config.get("template", ""))
    review_model_alias = config.get("model")
    review_model_id: str | None = None
    effort = asked_effort(config, STEP_EFFORT_KEY)

    # Keep the raw alias for the CLI command; resolve for the model field
    alias_str: str | None = None
    if review_model_alias is not None:
        alias_str = str(review_model_alias)
    if alias_str is not None and _is_recipe_name(alias_str, cwd, effort):
        # A recipe has no single model; its name is the display model (slice 434, D2).
        review_model_id = alias_str
    elif alias_str is not None:
        try:
            if effort is None:
                review_model_id, _ = resolver.resolve(alias_str)
            else:
                review_model_id = resolver.resolve_full(alias_str, effort=effort).model_id
        except (
            ModelResolutionError,
            ModelPoolNotImplemented,
            PoolNotFoundError,
            UnknownModelAliasError,
        ):
            # Unlike dispatch, the actual reviewer command below uses alias_str
            # directly via --model — sq review resolves it independently. This
            # field is display-only, so falling back to the raw alias doesn't
            # change what model actually runs; it just makes the reported
            # instruction.model less resolved. Logged so the failure is visible.
            _logger.exception(
                "review action: model resolution failed for %r; using raw alias for display",
                alias_str,
            )
            review_model_id = alias_str

    # Build the CLI command — template is the subcommand, not a flag
    target = str(params.get("slice", ""))
    cmd_parts = ["sq", "review", template_name]
    if target:
        cmd_parts.append(target)
    if alias_str:
        cmd_parts.extend(["--model", alias_str])
    if effort is not None:
        cmd_parts.extend(["--effort", effort.value])
    # Emit verbosity flag only when requested
    if verbosity == 1:
        cmd_parts.append("-v")
    elif verbosity >= 2:
        cmd_parts.append("-vv")

    return ActionInstruction(
        action_type=ActionType.REVIEW,
        instruction=f"Review using template '{template_name}'",
        command=" ".join(cmd_parts),
        model=review_model_id,
        template=template_name,
    )


def _render_checkpoint(
    config: dict[str, object],
    params: dict[str, object],
) -> ActionInstruction:
    """Build instruction for a checkpoint action."""
    trigger = str(config.get("trigger", "on-concerns"))
    run_id = str(params.get("run_id", "{run_id}"))

    # In prompt-only mode the session agent is the executor, so a verdict checkpoint is
    # its decision, not a question for a person (audit 2026-12-22 F06). An `always`
    # checkpoint is the pipeline author asking for a person, so it still stops.
    act = (
        "Accept: the review's findings become the instructions for the next dispatch. "
        "Then continue. Exit only when going on needs "
        f"{block_reasons_sentence()}; say which. After an Exit the run resumes with: "
        f"{resume_command(run_id)}"
    )
    opening = f"Checkpoint ({trigger}). You are the executor; do not stop to ask."

    if trigger == "never":
        instruction = "Skip checkpoint (never pause)"
    elif trigger == "always":
        instruction = (
            f"Checkpoint ({trigger}). The pipeline's author asked for a person's decision "
            "here: stop, present the review findings if there are any, and wait. "
            f"The run resumes with: {resume_command(run_id)}"
        )
    elif trigger == "on-fail":
        instruction = f"{opening} If the review verdict is FAIL, take {act}"
    else:
        # on-concerns (default) and any unknown trigger
        instruction = f"{opening} If the review verdict is CONCERNS or FAIL, take {act}"

    return ActionInstruction(
        action_type=ActionType.CHECKPOINT,
        instruction=instruction,
        trigger=trigger,
    )


def _render_commit(
    config: dict[str, object],
    params: dict[str, object],
) -> ActionInstruction:
    """Build instruction for a commit action: ``sq _commit …``, the same logic the SDK runs.

    The target comes from the action config, with the pipeline's own ``slice`` or
    ``plan`` param as the fallback, exactly as ``CommitAction`` reads its merged
    params. ``round`` is set only for a loop-round commit. A commit with no subject
    renders its explicit paths and message; ``sq _commit`` accepts or refuses it
    exactly as the action does. A guarded ``commit`` step (#292) needs ``sq run``: its
    HEAD check needs the commit the run started on, which the harness does not record.
    """
    if config.get(GUARDED_PARAM):
        raise PromptOnlyUnsupportedError(
            "a commit step's guards need the commit the run started on, which prompt-only "
            "mode does not record; run the pipeline with `sq run`"
        )
    args = ["sq", "_commit"]
    subject = config.get(SUBJECT_PARAM)
    if subject is not None:
        args += ["--subject", str(subject)]
    raw_paths = config.get(PATHS_PARAM)
    if isinstance(raw_paths, list):
        for path in cast(list[object], raw_paths):
            args += ["--path", str(path)]
    message = config.get(MESSAGE_PARAM)
    if message:
        args += ["--message", str(message)]
    for flag, key in (("--slice", SLICE_PARAM), ("--plan", PLAN_PARAM)):
        value = config.get(key) or params.get(key)
        if isinstance(value, str | int) and value != "":
            args += [flag, str(value)]
    template = config.get(REVIEW_TEMPLATE_PARAM)
    if template:
        args += ["--template", str(template)]
    round_number = config.get(_ROUND_KEY)
    if round_number:
        args += ["--round", str(round_number)]

    return ActionInstruction(
        action_type=ActionType.COMMIT,
        instruction="Commit the files this step produced",
        command=shlex.join(args),
    )


def _render_branch(
    config: dict[str, object],
    params: dict[str, object],
) -> ActionInstruction:
    """Build instruction for a branch action: ``sq _branch enter|update|merge --slice N``."""
    op = config.get("op")
    if op is None:
        raise ValueError("branch action has no 'op'; cannot render it")
    slice_ref = config.get(SLICE_PARAM) or params.get(SLICE_PARAM)
    if not isinstance(slice_ref, str | int) or slice_ref == "":
        raise ValueError(f"branch {op} needs a slice index, got {slice_ref!r}")
    args = ["sq", "_branch", str(op), "--slice", str(slice_ref)]
    when = config.get(WHEN_PARAM)
    if when is not None:
        args += ["--when", str(when).lower()]
    accept = config.get(ACCEPT_PARAM)
    if accept is not None:
        args += ["--accept", str(accept)]
    return ActionInstruction(
        action_type=ActionType.BRANCH,
        instruction=f"{str(op).capitalize()} the slice branch",
        command=shlex.join(args),
    )


def _render_checks(config: dict[str, object], params: dict[str, object]) -> ActionInstruction:
    """Build instruction for a checks action: ``sq _checks``, which takes no options."""
    return ActionInstruction(
        action_type=ActionType.CHECKS, instruction=CHECKS_INSTRUCTION, command="sq _checks"
    )


def render_loop_round_commit(
    inner_steps: Sequence[StepConfig], params: dict[str, object], round_number: int
) -> ActionInstruction:
    """The commit instruction for loop round ``round_number``.

    Built from the same ``round_commit_params`` the executor uses, so a round commits
    the same thing in either mode. Raises ``CommitScopeUnknownError`` (with the
    executor's message) when the round has no review. ``--prompt-only`` does not
    render loops yet (#145); the loop renderer calls this per round.
    """
    commit_params = round_commit_params(inner_steps, params, round_number)
    return _render_commit({**commit_params, _ROUND_KEY: round_number}, params)


def _render_summary(
    config: dict[str, object],
    params: dict[str, object],
    resolver: ModelResolver,
) -> ActionInstruction:
    """Build instruction for a summary action.

    SDK profiles (or no model alias) emit a ``model_switch`` directive.
    Non-SDK profiles emit a ``command`` with a runnable ``sq _summary-run …``
    invocation.  No path emits both.
    """
    template_name = str(config.get("template", "default"))
    model_raw = config.get("model")
    emit_raw = config.get("emit")

    model_id: str | None = None
    profile: str | None = None
    model_switch: str | None = None
    command: str | None = None

    if model_raw is None:
        _require_effort_applies(config)
    else:
        alias = str(model_raw)
        resolved_model = resolver.resolve_full(alias, **step_effort_argument(config))
        model_id, profile = resolved_model.model_id, resolved_model.profile
        _require_effort_applies(config, alias, profile)

        if is_sdk_profile(profile):
            model_switch = f"/model {alias}"
        else:
            # Non-SDK: build a runnable sq _summary-run command.
            cmd_parts = [
                "sq",
                "_summary-run",
                "--template",
                template_name,
                "--profile",
                profile or "",
                "--model",
                model_id or alias,
            ]
            # The command carries the resolved id, not the alias, so the effort (the step's,
            # else the alias's) rides along or the CLI summary would drop it (931 D11).
            if resolved_model.effort is not None:
                cmd_parts.extend(["--effort", resolved_model.effort.value])
            for key, value in params.items():
                cmd_parts.extend(["--param", f"{key}={shlex.quote(str(value))}"])
            command = " ".join(cmd_parts)

    try:
        template = load_compaction_template(template_name)
        resolved = render_instructions(template, pipeline_params=params)
    except FileNotFoundError:
        resolved = f"(template '{template_name}' not found)"

    emit_destinations: list[str] | None = None
    if isinstance(emit_raw, list):
        emit_list = resolve_optional_clipboard(
            cast(list[object], emit_raw), clipboard_enabled(os.getcwd())
        )
        emit_destinations = [str(e) for e in emit_list] or None

    return ActionInstruction(
        action_type=ActionType.SUMMARY,
        instruction="Generate a session summary following the resolved instructions",
        command=command,
        model=model_id,
        model_switch=model_switch,
        template=template_name,
        resolved_instructions=resolved,
        emit=emit_destinations,
    )


def _render_devlog(
    config: dict[str, object],
    params: dict[str, object],
) -> ActionInstruction:
    """Build instruction for a devlog action."""
    mode = str(config.get("mode", "auto"))
    return ActionInstruction(
        action_type=ActionType.DEVLOG,
        instruction=f"Write DEVLOG entry (mode: {mode})",
    )


def _render_compact(
    config: dict[str, object],
    params: dict[str, object],
) -> ActionInstruction:
    """Build instruction for a compact action in prompt-only mode."""
    instructions = config.get("instructions")
    trigger = f"/compact {instructions}" if instructions else "/compact"
    return ActionInstruction(
        action_type=ActionType.COMPACT,
        instruction="Compact the current session context",
        trigger=trigger,
    )


def _render_fix_context(
    config: dict[str, object],
    params: dict[str, object],
) -> ActionInstruction:
    """Build instruction for a fix-context action: ``sq _fix-prompt …`` (slice 423 D9)."""
    try:
        args = fix_context_args(config)
    except FixRenderError as exc:
        raise PromptOnlyUnsupportedError(str(exc)) from exc
    return ActionInstruction(
        action_type=ActionType.FIX_CONTEXT,
        instruction="Check the fix may start; its stdout is the assembled context for the dispatch",
        command=shlex.join(args),
    )


def _render_fix_commit(context_config: dict[str, object], cwd: str | None) -> ActionInstruction:
    """Build instruction for the fix commit: ``sq _commit --subject fix …`` (slice 423 D9)."""
    try:
        args = fix_commit_args(context_config, cwd)
    except FixRenderError as exc:
        raise PromptOnlyUnsupportedError(str(exc)) from exc
    return ActionInstruction(
        action_type=ActionType.COMMIT,
        instruction="Commit the fix from the final JSON report",
        command=shlex.join(args),
    )


# Map action type -> builder function signature
_BUILDERS: dict[str, object] = {
    ActionType.FIX_CONTEXT: _render_fix_context,
    ActionType.CF_OP: _render_cf_op,
    ActionType.DISPATCH: _render_dispatch,
    ActionType.REVIEW: _render_review,
    ActionType.CHECKPOINT: _render_checkpoint,
    ActionType.COMMIT: _render_commit,
    ActionType.BRANCH: _render_branch,
    ActionType.CHECKS: _render_checks,
    ActionType.COMPACT: _render_compact,
    ActionType.SUMMARY: _render_summary,
    ActionType.DEVLOG: _render_devlog,
}


def _build_action_instruction(
    action_type: str,
    config: dict[str, object],
    params: dict[str, object],
    resolver: ModelResolver,
    *,
    verbosity: int = 0,
    cwd: str = ".",
) -> ActionInstruction:
    """Dispatch to the appropriate builder for an action type."""
    builder = _BUILDERS.get(action_type)
    if builder is None:
        return ActionInstruction(
            action_type=action_type,
            instruction=f"Execute {action_type} action",
        )

    # Builders that need the resolver
    if action_type == ActionType.REVIEW:
        return builder(config, params, resolver, verbosity=verbosity, cwd=cwd)  # type: ignore[operator]

    if action_type in (ActionType.DISPATCH, ActionType.SUMMARY):
        return builder(config, params, resolver)  # type: ignore[operator]

    return builder(config, params)  # type: ignore[operator]


# ---------------------------------------------------------------------------
# Main entry point
# ---------------------------------------------------------------------------


def render_step_instructions(
    step: StepConfig,
    *,
    step_index: int,
    total_steps: int,
    params: dict[str, object],
    resolver: ModelResolver,
    run_id: str,
    verbosity: int = 0,
    cwd: str,
) -> StepInstructions:
    """Expand a step into executable instruction objects.

    Uses existing step type ``expand()`` to get the action sequence,
    then generates an ``ActionInstruction`` for each action. ``cwd`` is the working
    directory; a fix step's commit reads HEAD and the branch there.
    """
    from squadron.pipeline.steps import bootstrap_step_types

    bootstrap_step_types()

    step_type_impl = get_step_type(step.step_type)
    if is_merge_loop(step):
        try:
            actions = merge_loop_actions(step, resolve_placeholders(step.config, params))
        except ValueError as exc:
            raise PromptOnlyUnsupportedError(str(exc)) from exc
    else:
        actions = step_type_impl.expand(step)
    if not actions and not is_merge_loop(step) and step.step_type in EXECUTOR_ONLY_STEP_TYPES:
        _logger.warning(
            "step '%s' (%s) is not rendered in prompt-only mode: it produces no instructions, "
            "so the work inside it will not happen",
            step.name,
            step.step_type,
        )

    # Inject run_id into params so renderers (e.g. checkpoint) can reference it.
    render_params = {**params, "run_id": run_id}

    resolved: list[tuple[str, dict[str, object]]] = [
        (action_type, resolve_placeholders(action_config, render_params))
        for action_type, action_config in actions
    ]
    fix_context_config: dict[str, object] = {}
    for action_type, config in resolved:
        if action_type == ActionType.FIX_CONTEXT:
            fix_context_config = config
    instructions: list[ActionInstruction] = []
    for action_type, resolved_config in resolved:
        if action_type == ActionType.COMMIT and resolved_config.get(SUBJECT_PARAM) == CommitSubject.FIX:
            # The fix commit's issue and destination are the fix-context action's.
            instructions.append(_render_fix_commit(fix_context_config, cwd))
            continue
        instructions.append(
            _build_action_instruction(
                action_type,
                resolved_config,
                render_params,
                resolver,
                verbosity=verbosity,
                cwd=cwd,
            )
        )

    return StepInstructions(
        run_id=run_id,
        step_name=step.name,
        step_type=step.step_type,
        step_index=step_index,
        total_steps=total_steps,
        actions=instructions,
    )
