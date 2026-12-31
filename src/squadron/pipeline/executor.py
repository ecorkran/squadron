"""Pipeline executor — runs a PipelineDefinition step by step.

Handles:
- Parameter merging and placeholder resolution
- Sequential step/action execution
- Retry loops with configurable exit conditions
- Checkpoint pause and action failure propagation
- `each` collection step execution (via source registry)
"""

from __future__ import annotations

import asyncio
import logging
import os
import re
import sys
import uuid
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field, replace
from datetime import datetime
from enum import StrEnum
from pathlib import Path
from typing import TYPE_CHECKING, Any, cast

from squadron.core.models import Effort
from squadron.events import EventType
from squadron.events.contexts import PostActionContext
from squadron.events.dispatcher import OutcomeErrorKind, run_event
from squadron.integrations.context_forge import ContextForgeError, ContextForgeNotAvailable
from squadron.metrology.review_outcome_models import OutcomeStore
from squadron.metrology.review_outcome_store import metrology_outcome_store
from squadron.models.aliases import model_effort
from squadron.pipeline.actions import ActionType
from squadron.pipeline.actions.dispatch import DispatchFeedback
from squadron.pipeline.actions.protocol import RunPreflight
from squadron.pipeline.actions.review_outcomes import record_answers
from squadron.pipeline.actions.review_outputs import (
    latest_review,
    review_file,
    review_input_files,
)
from squadron.pipeline.batch_report import (
    BatchItemRecord,
    BatchReport,
    FlagKind,
    ItemOutcome,
    ItemRerun,
    item_record_index,
    report_json_path,
)
from squadron.pipeline.branch_ops import FAILURE_OUTPUT, BranchFailure
from squadron.pipeline.classification import (
    PERSISTENT_SESSION_STEP_TYPES,
    PoolClassificationPolicy,
    runs_one_shot,
)
from squadron.pipeline.commit_plan import SUBJECT_PARAM, UnmappedTemplateError
from squadron.pipeline.control_params import (
    ACCEPT_DECISION,
    OVERRIDE_INSTRUCTIONS,
    PARENT_CONFLICT_RULING,
    RESUMED_FROM_HANDOFF,
    RUN_FIRST_HEAD,
    RUN_MAX_COST,
    RUN_START_HEAD,
)
from squadron.pipeline.convergence import (
    NotConvergingPause,
    compare_reviews,
    document_line_count,
    read_document_max_lines,
)
from squadron.pipeline.dispatch_keys import FEEDBACK_KEY
from squadron.pipeline.failure_kind import (
    AGENT_QUESTION_KEY,
    AGENT_REPLY_KEY,
    AGENT_TEXT_KEY,
    FAILURE_KIND_KEY,
    FailureKind,
    pauses_run,
)
from squadron.pipeline.git_ops import ConfigReader, GitEnvironmentError
from squadron.pipeline.head_stamp import execute_stamped, read_head
from squadron.pipeline.loop_accept import record_decision_accept
from squadron.pipeline.loop_collapse import collapse_completed_loop
from squadron.pipeline.loop_commit import CommitScopeUnknownError, round_commit_params
from squadron.pipeline.loop_config import (
    ExhaustBehavior,
    LoopCondition,
    LoopConfig,
    evaluate_condition,
    last_with_verdict,
    parse_loop_config,
)
from squadron.pipeline.loop_ledger import LoopCommitLedger, claim_actions, start_ledger
from squadron.pipeline.loop_resolve import (
    ResolveError,
    configured_resolve_steps,
    final_review,
    has_notes,
    resolve_step,
)
from squadron.pipeline.loop_rules import (
    accept_completes_loop,
    exhaust_reason,
    failed_dispatch_error,
    first_failure,
    is_failed_checks,
    loop_is_on,
    round_ending_error,
)
from squadron.pipeline.models import (
    REQUIRED_PARAM,
    ActionContext,
    ActionResult,
    PipelineDefinition,
    StepConfig,
    local_output_key,
    prior_output_key,
)
from squadron.pipeline.parent_conflict import ParentConflictPause, check_parent_conflict
from squadron.pipeline.resolver import POOL_PREFIX
from squadron.pipeline.resume_command import resume_command
from squadron.pipeline.run_services import (
    RunServices,
    capture_of,
    outcome_store_of,
    sink_of,
)
from squadron.pipeline.run_spend import RunSpend, read_cost_cap, remaining_budget
from squadron.pipeline.sources import (
    FLAG_KIND_KEY,
    FLAG_REASON_KEY,
    SOURCE_REGISTRY,
    explain_no_items,
    parse_source,
)
from squadron.pipeline.step_effort import EFFORT_KEY, readable_effort
from squadron.pipeline.steps import StepTypeName
from squadron.pipeline.steps.collection import ItemFailurePolicy
from squadron.pipeline.steps.dispatch import step_artifact_kind
from squadron.pipeline.steps.utils import any_step_needs_context_forge, unpack_inner_steps
from squadron.pipeline.summary_render import gather_cf_params
from squadron.pipeline.usage_capture import UsageCapture
from squadron.providers.base import (
    FAILED_TOOL_CALLS_KEY,
    TOOL_CALLS_MADE_KEY,
    TOOLS_GIVEN_KEY,
    USAGE_KEY,
)
from squadron.providers.errors import BudgetExhaustedError
from squadron.recipes.recipe_record import RecipeRecordSink, metrology_recipe_sink

if TYPE_CHECKING:
    from squadron.integrations.context_forge import ContextForgeClient
    from squadron.pipeline.resolver import ModelResolver
    from squadron.pipeline.run_observer import RunObserver
    from squadron.pipeline.sdk_session import SDKExecutionSession
    from squadron.pipeline.state import ActiveItem

_logger = logging.getLogger(__name__)

__all__ = [
    "ExecutionStatus",
    "StepResult",
    "PipelineResult",
    "LoopCondition",
    "ExhaustBehavior",
    "LoopConfig",
    "CheckpointResolution",
    "CheckpointDecision",
    "LazySessionConnectError",
    "CHECKPOINT_KEY_ACCEPT",
    "CHECKPOINT_KEY_OVERRIDE",
    "CHECKPOINT_KEY_EXIT",
    "resolve_placeholders",
    "evaluate_condition",
    "execute_pipeline",
]

# ---------------------------------------------------------------------------
# Logging helpers
# ---------------------------------------------------------------------------


def _summarize_action_config(
    action_type: str,
    config: dict[str, object],
    resolver: ModelResolver,
    step_model: str | None,
) -> str:
    """One-line summary of action config for verbose logging.

    The model shown is the candidate the resolver picks, not the raw config key (#179).
    """
    from squadron.pipeline.classification import action_model_label

    match action_type:
        case "cf-op":
            op = config.get("operation", "?")
            if op == "set_phase":
                return f"set_phase({config.get('phase', '?')})"
            if op == "set_slice":
                return f"set_slice({config.get('slice', '?')})"
            if op == "set_arch":
                return f"set_arch({config.get('plan', '?')})"
            return str(op)
        case "dispatch" | "compact":
            return action_model_label(resolver, action_type, config, step_model)
        case "review":
            tmpl = config.get("template", "?")
            return f"template={tmpl}, {action_model_label(resolver, action_type, config, step_model)}"
        case "checkpoint":
            return f"trigger={config.get('trigger', '?')}"
        case "commit":
            return f"subject={config.get(SUBJECT_PARAM, '?')}"
        case _:
            return str(config) if config else ""


def _tools_segment(metadata: dict[str, object]) -> str | None:
    """``tools=N, calls=M[, failed=F]``, or None for a step never offered tools.

    A step that was offered tools always renders it, even at zero calls: "offered three,
    called none" must read differently from "never had tools" (SC8).
    """
    given = metadata.get(TOOLS_GIVEN_KEY)
    if not isinstance(given, list):
        return None
    segment = f"tools={len(given)}, calls={metadata.get(TOOL_CALLS_MADE_KEY, 0)}"  # pyright: ignore[reportUnknownArgumentType]
    if failed := metadata.get(FAILED_TOOL_CALLS_KEY):
        segment += f", failed={failed}"
    return segment


def _log_action_result(action_type: str, result: ActionResult) -> None:
    """Log action outcome at INFO (success/fail) and DEBUG (details)."""
    tools = _tools_segment(result.metadata)
    if result.success:
        extras: list[str] = []
        if result.verdict:
            extras.append(f"verdict={result.verdict}")
        if model := result.metadata.get("model"):
            extras.append(f"model={model}")
        if tools is not None:
            extras.append(tools)
        suffix = f" ({', '.join(extras)})" if extras else ""
        _logger.info("    -> ok%s", suffix)
    else:
        suffix = f" ({tools})" if tools is not None else ""
        _logger.info("    -> FAILED%s: %s", suffix, result.error or "no details")

    _logger.debug("    outputs=%s metadata=%s", result.outputs, result.metadata)


# ---------------------------------------------------------------------------
# Result types and exceptions
# ---------------------------------------------------------------------------


class LazySessionConnectError(Exception):
    """Raised when the mid-run lazy session hook fails to connect.

    Carries the step name that triggered the connection attempt so callers
    can surface a step-specific error message.
    """

    def __init__(self, step_name: str, cause: BaseException, run_id: str | None = None) -> None:
        super().__init__(f"lazy session connect failed before step '{step_name}': {cause}")
        self.step_name = step_name
        self.cause = cause
        # Set by the caller that created the run, which the executor does not know.
        self.run_id = run_id


class ExecutionStatus(StrEnum):
    """Possible outcomes for a step or pipeline execution."""

    COMPLETED = "completed"
    FAILED = "failed"
    PAUSED = "paused"
    SKIPPED = "skipped"


@dataclass
class StepResult:
    """Result of executing a single pipeline step."""

    step_name: str
    step_type: str
    status: ExecutionStatus
    action_results: list[ActionResult]
    iteration: int = 0
    error: str | None = None
    # A loop that exhausted its rounds but met accept_if (slice 195 D6).
    accepted: bool = False
    # A loop whose rounds ran out without ``until`` met, whatever it did next (slice 197 D7).
    exhausted: bool = False
    # Per-item outcomes of an `each` step (slice 195 D9); None for other steps.
    batch_report: BatchReport | None = None
    # A loop's action results from rounds before the one in ``action_results``, one
    # list per round, in order. Flattened to build prior_outputs, so a later summary
    # sees every round (#170), and persisted per round (slice 176 D3); conditions and
    # failure reporting keep reading the final round.
    prior_rounds: list[list[ActionResult]] = field(default_factory=lambda: [])
    # The commits a planning loop made, so a pause carries them across a resume and
    # completion can collapse them into one (slice 202); None for any other step.
    loop_commits: LoopCommitLedger | None = None
    # Set when a loop paused because its review contradicts a parent file (slice 438).
    parent_conflict: ParentConflictPause | None = None
    # Set when the loop paused as not converging (slice 952 D5).
    not_converging: NotConvergingPause | None = None


@dataclass
class PipelineResult:
    """Result of executing an entire pipeline."""

    pipeline_name: str
    status: ExecutionStatus
    step_results: list[StepResult]
    paused_at: str | None = None
    error: str | None = None
    run_id: str | None = None


# ---------------------------------------------------------------------------
# Parameter resolution
# ---------------------------------------------------------------------------

_PLACEHOLDER_RE = re.compile(r"\{([\w.\-]+)\}")


def _preflight(
    definition: PipelineDefinition,
    params: dict[str, object],
    cwd: str,
    cf_client: ConfigReader,
    get_step_type_fn: Any,
    get_action_fn: Any,
) -> None:
    """Let each top-level action that can refuse a fresh run do so before any step spends.

    Raises:
        ValueError: an action's preflight refused the run's starting state.
    """
    for step in definition.steps:
        resolved = StepConfig(step.step_type, step.name, resolve_placeholders(step.config, params))
        for action_type, action_params in get_step_type_fn(step.step_type).expand(resolved):
            action = get_action_fn(action_type)
            if isinstance(action, RunPreflight):
                action.preflight(action_params, cwd, cf_client)


def resolve_placeholders(
    config: dict[str, object],
    params: dict[str, object],
) -> dict[str, object]:
    """Recursively resolve ``{name}`` and ``{name.field}`` in *config*.

    - Simple ``{name}`` → ``str(params[name])``; left as-is if missing.
    - Dotted ``{name.field}`` → ``str(params[name][field])``; left as-is if
      params[name] is not a dict or the field is absent.
    - Non-string config values pass through unchanged.
    - Nested dicts and list string-elements are resolved recursively.
    """
    out: dict[str, object] = {}
    for key, value in config.items():
        out[key] = _resolve_value(value, params)
    return out


def _resolve_value(value: object, params: dict[str, object]) -> object:
    if isinstance(value, str):
        return _resolve_str(value, params)
    if isinstance(value, dict):
        return resolve_placeholders(value, params)  # type: ignore[arg-type]
    if isinstance(value, list):
        return [_resolve_value(item, params) for item in value]  # type: ignore[misc]
    return value


def _resolve_str(value: str, params: dict[str, object]) -> str:
    def _sub(match: re.Match[str]) -> str:
        ref = match.group(1)
        if "." in ref:
            parts = ref.split(".", 1)
            container = params.get(parts[0])
            if isinstance(container, dict):
                nested: dict[str, object] = container  # type: ignore[assignment]
                field_val = nested.get(parts[1])
                if field_val is not None:
                    return str(field_val)
            return match.group(0)
        val = params.get(ref)
        if val is None:
            return match.group(0)
        return str(val)

    return _PLACEHOLDER_RE.sub(_sub, value)


# ---------------------------------------------------------------------------
# Checkpoint resolution types
# ---------------------------------------------------------------------------


class CheckpointResolution(StrEnum):
    """User's choice at an interactive checkpoint."""

    ACCEPT = "accept"
    OVERRIDE = "override"
    EXIT = "exit"


@dataclass
class CheckpointDecision:
    """Result of the interactive checkpoint prompt."""

    resolution: CheckpointResolution
    override_instructions: str | None  # None when resolution is EXIT


def _is_interactive() -> bool:
    """Return True if stdin is a TTY and SQUADRON_NO_INTERACTIVE is not set."""
    return sys.stdin.isatty() and not os.environ.get("SQUADRON_NO_INTERACTIVE")


_CHECKPOINT_RULE = "─" * 58
CHECKPOINT_KEY_ACCEPT = "a"
CHECKPOINT_KEY_OVERRIDE = "o"
CHECKPOINT_KEY_EXIT = "x"


def _format_findings_as_instructions(findings: list[dict[str, object]]) -> str:
    """Format finding dicts as override instruction lines."""
    lines: list[str] = []
    for finding in findings:
        severity = finding.get("severity", "")
        summary = finding.get("summary", "")
        location = finding.get("location", "")
        line = f"[{severity}] {summary}"
        if location:
            line += f" — {location}"
        lines.append(line)
    return "\n".join(lines)


def _prompt_checkpoint_interactive(
    verdict: str | None,
    findings: list[dict[str, object]],
    run_id: str,
    step_name: str,
) -> CheckpointDecision:
    """Display an interactive checkpoint menu and return the user's decision.

    Falls back to EXIT silently in non-interactive environments.
    """
    if not _is_interactive():
        # Any non-empty SQUADRON_NO_INTERACTIVE disables the menu, "0" included, so the
        # message names the cause rather than a value that would turn it off.
        _logger.warning(
            "checkpoint at step '%s': no interactive terminal (stdin is not a TTY or "
            "SQUADRON_NO_INTERACTIVE is set); exiting at the checkpoint",
            step_name,
        )
        return CheckpointDecision(CheckpointResolution.EXIT, None)

    _MAX_FINDINGS = 10
    verdict_label = verdict or "N/A"

    print(_CHECKPOINT_RULE)
    print(f"Checkpoint — step '{step_name}' │ Review: {verdict_label}")
    print(_CHECKPOINT_RULE)

    if findings:
        display = findings[:_MAX_FINDINGS]
        extra = len(findings) - _MAX_FINDINGS
        print("Findings:")
        for finding in display:
            severity = finding.get("severity", "")
            summary = finding.get("summary", "")
            location = finding.get("location", "")
            print(f"  [{severity}] {summary}")
            if location:
                print(f"             {location}")
        if extra > 0:
            print(f"  … and {extra} more (see review file)")
    else:
        print("No structured findings. Choose Override to provide explicit instructions.")

    print()
    print("Options:")
    print(
        f"  [{CHECKPOINT_KEY_ACCEPT}] Accept   — continue; findings above become override instructions"
    )
    print(f"  [{CHECKPOINT_KEY_OVERRIDE}] Override — enter custom instructions, then continue")
    print(f"  [{CHECKPOINT_KEY_EXIT}] Exit     — save state; resume: {resume_command(run_id)}")
    print(_CHECKPOINT_RULE)

    while True:
        choice = (
            input(f"Choice [{CHECKPOINT_KEY_ACCEPT}/{CHECKPOINT_KEY_OVERRIDE}/{CHECKPOINT_KEY_EXIT}]: ")
            .strip()
            .lower()
        )
        if choice == CHECKPOINT_KEY_ACCEPT:
            override_instructions = _format_findings_as_instructions(findings)
            return CheckpointDecision(CheckpointResolution.ACCEPT, override_instructions)
        if choice == CHECKPOINT_KEY_OVERRIDE:
            user_text = input("Instructions: ").strip()
            return CheckpointDecision(CheckpointResolution.OVERRIDE, user_text)
        if choice == CHECKPOINT_KEY_EXIT:
            return CheckpointDecision(CheckpointResolution.EXIT, None)
        # Invalid input: loop and re-prompt


# ---------------------------------------------------------------------------
# Core executor
# ---------------------------------------------------------------------------


async def execute_pipeline(
    definition: PipelineDefinition,
    params: dict[str, object],
    *,
    resolver: ModelResolver,
    cf_client: ContextForgeClient,
    cwd: str | None = None,
    run_id: str | None = None,
    start_from: str | None = None,
    start_from_iteration: int = 0,
    sdk_session: SDKExecutionSession | None = None,
    pool_policy: PoolClassificationPolicy = PoolClassificationPolicy.LAZY,
    observer: RunObserver | None = None,
    runs_dir: Path | None = None,
    item_rerun: ItemRerun | None = None,
    recipe_sink: RecipeRecordSink | None = None,
    outcome_store: OutcomeStore | None = None,
    _action_registry: dict[str, object] | None = None,
) -> PipelineResult:
    """Execute *definition* with the given *params*.

    Parameters
    ----------
    definition:
        The loaded PipelineDefinition to execute.
    params:
        Runtime parameters; merged with definition defaults.
    resolver:
        Model resolver for action contexts.
    cf_client:
        ContextForge client for CF operations and source queries.
    cwd:
        Working directory; defaults to ``os.getcwd()``.
    run_id:
        Unique run identifier; auto-generated if not provided.
    start_from:
        Step name to resume from; earlier steps are skipped.
    start_from_iteration:
        Loop round to resume at, applied only to the ``start_from`` step
        (slice 915 Part B / design D3). Clamped to ``>= 1`` when that step
        is a loop; ignored (logged at DEBUG) when it is not, since a
        non-loop step has no rounds to re-enter. ``0`` (default) means "no
        resume round" and behaves exactly as before this parameter existed.
    sdk_session:
        Pre-connected SDK session; ``None`` for non-SDK or lazy pipelines.
    pool_policy:
        Controls lazy vs. strict session construction.  Under ``LAZY``
        (default) the mid-run hook connects the session just before the
        first step that statically requires SDK.  Under ``STRICT`` the
        caller is expected to have passed a connected session for any
        pipeline whose classification returned ``needs_persistent_session``.
    observer:
        Receives step starts, ``each`` item starts and step completions (any
        status) for the run's own bookkeeping (slice 174 D12).
    runs_dir:
        Directory where run state files live; forwarded to any internal
        ``StateManager`` lookups (SDK-resume seeding, dispatch artifact
        post-condition). Defaults to ``StateManager``'s own default location
        when not provided — must match the ``runs_dir`` used to create
        *run_id*'s state file, or those lookups will not find it.
    item_rerun:
        Item resume (slice 197 D8): the ``each`` step runs only this item and updates
        the loaded report in place of building a new one.
    _action_registry:
        Internal override for testing; uses the global action registry by default.
    """
    # Import modules to trigger registration
    import squadron.pipeline.actions.branch as _a_branch  # noqa: F401
    import squadron.pipeline.actions.cf_op as _a_cf_op  # noqa: F401
    import squadron.pipeline.actions.checkpoint as _a_ckpt  # noqa: F401
    import squadron.pipeline.actions.checks as _a_checks  # noqa: F401
    import squadron.pipeline.actions.commit as _a_commit  # noqa: F401
    import squadron.pipeline.actions.compact as _a_compact  # noqa: F401
    import squadron.pipeline.actions.devlog as _a_devlog  # noqa: F401
    import squadron.pipeline.actions.dispatch as _a_dispatch  # noqa: F401
    import squadron.pipeline.actions.fix_context as _a_fix_context  # noqa: F401
    import squadron.pipeline.actions.review as _a_review  # noqa: F401
    import squadron.pipeline.actions.summary as _a_summary  # noqa: F401
    import squadron.pipeline.intelligence.fan_in.reducers as _fan_in_reducers  # noqa: F401

    _ = (
        _a_branch,
        _a_cf_op,
        _a_ckpt,
        _a_checks,
        _a_commit,
        _a_compact,
        _a_devlog,
        _a_dispatch,
        _a_fix_context,
        _a_review,
        _a_summary,
        _fan_in_reducers,
    )

    from squadron.events import bootstrap_event_actions
    from squadron.pipeline.actions import get_action
    from squadron.pipeline.steps import bootstrap_step_types, get_step_type

    bootstrap_step_types()
    bootstrap_event_actions()

    effective_cwd = cwd or os.getcwd()
    effective_run_id = run_id or uuid.uuid4().hex[:12]

    # Merge params: definition defaults → caller params (caller wins)
    merged_params: dict[str, object] = {}
    for key, default in definition.params.items():
        if default == REQUIRED_PARAM:
            if key not in params:
                raise ValueError(f"Missing required pipeline parameter: '{key}'")
            merged_params[key] = params[key]
        else:
            merged_params[key] = params.get(key, default)
    # Include any extra caller params not declared in definition
    for key, val in params.items():
        if key not in merged_params:
            merged_params[key] = val

    # Inject _project (project name from CF) so emit destinations can key
    # summary files by project. Only set if not already provided by the caller, and
    # only when a step uses Context Forge: this start-up read makes no cf call for a
    # cf-free pipeline (#288), and the readers of _project already treat an absent one as
    # "unknown". (The fix pipeline reads cf later, and only under ``commit-to: target``.)
    if "_project" not in merged_params and any_step_needs_context_forge(definition.steps):
        cf_params = gather_cf_params(effective_cwd)
        merged_params["_project"] = cf_params.get("project") or "unknown"

    # Validate start_from refers to an existing step
    if start_from is not None:
        step_names = [s.name for s in definition.steps]
        if start_from not in step_names:
            raise ValueError(
                f"start_from step '{start_from}' not found in pipeline "
                f"'{definition.name}'. Steps: {step_names}"
            )

    # A guarded commit step refuses to commit if HEAD moved during this invocation (#292).
    if (start_head := read_head(effective_cwd)) is not None:
        merged_params[RUN_START_HEAD] = start_head
        # Unlike the start head, the first head is kept: a resume's params carry the fresh
        # run's value (slice 429 D4).
        merged_params.setdefault(RUN_FIRST_HEAD, start_head)

    # A mistyped cap fails the run here, before any step spends (slice 947 D3).
    cost_cap = read_cost_cap(
        effective_cwd,
        run_override=merged_params.get(RUN_MAX_COST),
        pipeline_cap=definition.max_cost_usd,
    )
    get_action_fn = _action_registry.__getitem__ if _action_registry else get_action
    # Actions refuse a fresh run here, not mid-run (#256). A resume skips this: the
    # run's own uncommitted work may be what a check would refuse.
    if start_from is None and item_rerun is None:
        # A test registry may hold only the actions its run reaches; an action it
        # lacks has no preflight to run.
        find_action = _action_registry.get if _action_registry else get_action
        _preflight(definition, merged_params, effective_cwd, cf_client, get_step_type, find_action)

    step_results: list[StepResult] = []
    # prior_outputs accumulates across all steps
    prior_outputs: dict[str, ActionResult] = {}
    # step_outputs: step-name -> that step's verdict-bearing review result.
    # Additive alongside prior_outputs; does not change prior_outputs semantics.
    step_outputs: dict[str, ActionResult] = {}

    skipping = start_from is not None
    if start_from is not None:
        _seed_resume_outputs(
            definition=definition,
            start_from=start_from,
            start_from_iteration=start_from_iteration,
            runs_dir=runs_dir,
            run_id=effective_run_id,
            prior_outputs=prior_outputs,
            step_outputs=step_outputs,
        )

    # Resuming a step that paused for a person: it must run again, not be kept (D8).
    resumed_handoff = start_from is not None and _paused_unfinished(
        runs_dir, effective_run_id, start_from
    )
    # Resuming a parent-conflict pause marks the resumed round as answered, even with no
    # ruling given (slice 438 D5). The loop pops the param when its rounds end.
    if start_from is not None and _paused_on_parent_conflict(runs_dir, effective_run_id, start_from):
        merged_params.setdefault(PARENT_CONFLICT_RULING, "")
    # On resume, ``--decision accept`` reaches only the restarted step (#246), so a
    # later loop in the same run still has to pass on its own.
    resume_accept = start_from is not None and merged_params.pop(ACCEPT_DECISION, None) is True

    services = RunServices(
        # One per run: its pricing-warning set makes each WARNING once per alias (slice 175).
        usage_capture=UsageCapture(set()),
        # Shared by every step including fan_out branches (slice 947 D4, D6).
        spend=RunSpend(cost_cap),
        # Where recipe reviews write their records (434 D8); the store opens on first write.
        recipe_sink=recipe_sink if recipe_sink is not None else metrology_recipe_sink(effective_cwd),
        outcome_store=(
            outcome_store if outcome_store is not None else metrology_outcome_store(effective_cwd)
        ),
    )

    # Resume: seed the session with the most recent applicable compact summary.
    # A connected session is rotated now; a lazy one gets the seed at connect.
    resume_seed = (
        _load_resume_seed(definition, start_from, runs_dir, effective_run_id)
        if start_from is not None
        else None
    )
    if resume_seed is not None and sdk_session is not None:
        from squadron.pipeline.sdk_session import SeedSource

        await sdk_session.seed_context(resume_seed, SeedSource.RESUME)
        resume_seed = None

    for step_index, step in enumerate(definition.steps):
        # Handle start_from skip logic
        if skipping:
            if step.name == start_from:
                skipping = False
            else:
                continue

        resolved_config = resolve_placeholders(step.config, merged_params)

        # Mid-run lazy session hook: connect just before the first step that
        # statically requires an SDK session, when none has been connected yet.
        if sdk_session is None and pool_policy == PoolClassificationPolicy.LAZY:
            sdk_candidate = _step_sdk_candidate(step, resolver, merged_params)
            # A no-tools dispatch never uses the session, so it does not set the level that
            # a session step asks for (slice 958 D6).
            passed_over = runs_one_shot(step.step_type, resolved_config) and _session_level_asked(
                definition.steps, resolver, merged_params
            )
            if sdk_candidate is not None and not passed_over:
                in_session = (
                    not runs_one_shot(step.step_type, resolved_config)
                    and _claude_candidate(resolved_config, resolver, merged_params) is not None
                )
                asked = readable_effort(resolved_config, EFFORT_KEY) if in_session else None
                try:
                    budget = remaining_budget(cost_cap, services.spend.known_usd)
                except BudgetExhaustedError as exc:
                    return _budget_exhausted_result(
                        definition, step, step_results, observer, effective_run_id, exc
                    )
                try:
                    sdk_session = await _connect_lazy_session(
                        run_id=effective_run_id,
                        seed=resume_seed,
                        effort=model_effort(sdk_candidate) if asked is None else asked,
                        max_budget_usd=budget,
                    )
                    resume_seed = None  # a later connect must never re-seed
                except Exception as exc:
                    _logger.error(
                        "executor: lazy session connect failed before step '%s': %s",
                        step.name,
                        exc,
                    )
                    raise LazySessionConnectError(step.name, exc) from exc

        if observer is not None:
            observer.step_started(step.name)

        if resumed_handoff and step.name == start_from:
            merged_params[RESUMED_FROM_HANDOFF] = True
        if resume_accept and step.name == start_from:
            merged_params[ACCEPT_DECISION] = True

        step_result = await _execute_step(
            step=step,
            resolved_config=resolved_config,
            step_index=step_index,
            merged_params=merged_params,
            prior_outputs=prior_outputs,
            step_outputs=step_outputs,
            pipeline_name=definition.name,
            run_id=effective_run_id,
            cwd=effective_cwd,
            resolver=resolver,
            cf_client=cf_client,
            sdk_session=sdk_session,
            services=services,
            get_step_type_fn=get_step_type,
            get_action_fn=get_action_fn,
            runs_dir=runs_dir,
            start_iteration=_resume_start_iteration(
                step=step, start_from=start_from, start_from_iteration=start_from_iteration
            ),
            item_rerun=item_rerun,
            resume_report=await asyncio.to_thread(
                _resume_report, step, start_from, effective_run_id, runs_dir
            ),
            observer=observer,
        )

        step_results.append(step_result)
        merged_params.pop(RESUMED_FROM_HANDOFF, None)  # only the restarted step sees it
        if resume_accept:
            merged_params.pop(ACCEPT_DECISION, None)

        if observer is not None:
            observer.step_completed(step_result)

        if step_result.status == ExecutionStatus.PAUSED:
            return PipelineResult(
                pipeline_name=definition.name,
                status=ExecutionStatus.PAUSED,
                step_results=step_results,
                run_id=effective_run_id,
                paused_at=step.name,
            )

        if step_result.status == ExecutionStatus.FAILED:
            return PipelineResult(
                pipeline_name=definition.name,
                status=ExecutionStatus.FAILED,
                step_results=step_results,
                run_id=effective_run_id,
            )

        # Accumulate prior_outputs from this step's action results, earlier loop
        # rounds first. Keys carry the step name: a bare type-index key let a later
        # step overwrite an earlier one in place, out of execution order (#170).
        step_actions = [
            *(ar for round_results in step_result.prior_rounds for ar in round_results),
            *step_result.action_results,
        ]
        for idx, action_result in enumerate(step_actions):
            key = prior_output_key(step_result.step_name, action_result.action_type, idx)
            prior_outputs[key] = action_result

        # Accumulate step_outputs: step-name -> this step's most recent
        # verdict-bearing result, mirroring last_with_verdict's "most recent
        # verdict" intent but scoped to this one step (additive; does not
        # change prior_outputs or checkpoint behavior).
        step_verdict_result = last_with_verdict(step_result.action_results)
        if step_verdict_result is not None:
            step_outputs[step_result.step_name] = step_verdict_result

    return PipelineResult(
        pipeline_name=definition.name,
        status=ExecutionStatus.COMPLETED,
        step_results=step_results,
        run_id=effective_run_id,
    )


def _budget_exhausted_result(
    definition: PipelineDefinition,
    step: StepConfig,
    step_results: list[StepResult],
    observer: RunObserver | None,
    run_id: str,
    exc: BudgetExhaustedError,
) -> PipelineResult:
    """The failed run for a step whose session cannot open: no budget is left (slice 424 D9)."""
    _logger.error("executor: step %s not started: %s", step.name, exc)
    failed = ActionResult(
        success=False,
        action_type=step.step_type,
        outputs={},
        error=str(exc),
        metadata={FAILURE_KIND_KEY: FailureKind.COST_CAP.value},
    )
    step_result = StepResult(
        step_name=step.name,
        step_type=step.step_type,
        status=ExecutionStatus.FAILED,
        action_results=[failed],
        error=str(exc),
    )
    step_results.append(step_result)
    if observer is not None:
        observer.step_completed(step_result)
    return PipelineResult(
        pipeline_name=definition.name,
        status=ExecutionStatus.FAILED,
        step_results=step_results,
        run_id=run_id,
    )


def _step_sdk_candidate(
    step: Any,
    resolver: Any,
    params: dict[str, object],
) -> str | None:
    """The model name *step* statically resolves to when that is an SDK profile, else None.

    Used by the mid-run lazy session hook to decide whether to connect a
    persistent session before a given step, and with what effort.

    Returns None for:
    - Step types that do not use a persistent session (e.g. review, checkpoint).
    - Steps whose resolved candidate is a pool reference (cannot confirm statically).
    - Any cascade level that resolves to a non-SDK profile.

    A model that is still a ``{param}`` counts as Claude, whatever its value: a Claude step
    too deep for classification to see fails without the session this opens. Only a level
    needs the value, and its readers fill it first (slice 958 D6).

    Does not mutate resolver state and does not invoke pool selection.
    """
    if step.step_type not in PERSISTENT_SESSION_STEP_TYPES:
        return None
    return _claude_candidate(step.config, resolver, params)


def _session_level_asked(steps: Sequence[StepConfig], resolver: Any, params: dict[str, object]) -> bool:
    """Whether a step that runs in the Claude session asks for a level, at any depth."""
    from squadron.pipeline.loader import body_steps
    from squadron.pipeline.steps import get_step_type

    for step in steps:
        if step.step_type == StepTypeName.FAN_OUT:
            continue  # its branches run one-shot
        config = resolve_placeholders(step.config, params)
        if (
            step.step_type != StepTypeName.REVIEW
            and not runs_one_shot(step.step_type, config)
            and readable_effort(config, EFFORT_KEY) is not None
            and _claude_candidate(config, resolver, params) is not None
        ):
            return True
        inner = [*body_steps(get_step_type(step.step_type), step), *configured_resolve_steps(step)]
        if _session_level_asked(inner, resolver, params):
            return True
    return False


def _claude_candidate(
    config: Mapping[str, object], resolver: Any, params: dict[str, object]
) -> str | None:
    """The model name a step's *config* resolves to when that runs on Claude, else None."""
    from squadron.models.aliases import resolve_model_alias
    from squadron.providers.profiles import is_sdk_profile

    action_model = str(params["model"]) if "model" in params else None
    step_model = str(params.get("step_model", "")) or None
    step_action_model = config.get("model")
    step_step_model = config.get("step_model")

    candidates = resolver.cascade_candidates(
        action_model=str(step_action_model) if isinstance(step_action_model, str) else action_model,
        step_model=str(step_step_model) if isinstance(step_step_model, str) else step_model,
    )
    candidate = next((c for c in candidates if c is not None), None)
    if candidate is None or candidate.startswith("pool:"):
        return None

    _, profile = resolve_model_alias(candidate)
    return candidate if is_sdk_profile(profile) else None


def _load_resume_seed(
    definition: PipelineDefinition,
    start_from: str,
    runs_dir: Path | None,
    run_id: str,
) -> str | None:
    """Return the compact summary a resumed run should be seeded with, if any."""
    from squadron.pipeline.state import StateManager

    try:
        run_state = StateManager(runs_dir=runs_dir).load(run_id)
    except FileNotFoundError:
        _logger.debug("executor: no state file for resume seeding; skipping")
        return None
    start_idx = next((i for i, s in enumerate(definition.steps) if s.name == start_from), None)
    if start_idx is None:
        return None
    active = run_state.active_compact_summary_for_resume(start_idx)
    if active is None:
        return None
    _logger.info(
        "executor: resuming at step %d; seeding session from compact summary %s",
        start_idx,
        active.key,
    )
    return active.text


def _seed_resume_outputs(
    *,
    definition: PipelineDefinition,
    start_from: str,
    start_from_iteration: int,
    runs_dir: Path | None,
    run_id: str,
    prior_outputs: dict[str, ActionResult],
    step_outputs: dict[str, ActionResult],
) -> None:
    """Restore what the steps before *start_from* produced, so a resumed run sees it (#219).

    A step like ``revise`` with ``feedback: review`` reads the latest review in scope;
    steps skipped by the resume would otherwise leave it empty. A loop resumed above
    round 1 also restores its own earlier rounds. At round 1 it does not: those results
    belong to the attempt being redone, and a stale verdict could satisfy ``skip_if_met``.
    A parent-conflict or not-converging pause restores them at any round: the resumed
    round revises from the review that paused (438 D5, 952 D6).
    """
    from squadron.pipeline.state import StateManager, restored_action_results

    names = [step.name for step in definition.steps]
    start_idx = names.index(start_from)
    wanted = set(names[:start_idx])
    try:
        state = StateManager(runs_dir=runs_dir).load(run_id)
    except FileNotFoundError:
        _logger.warning("resume: no state file for run %s; earlier results are not restored", run_id)
        return
    resumed_above_round_1 = (
        start_from_iteration > 1 and definition.steps[start_idx].step_type == StepTypeName.LOOP
    )
    paused_for_review = state.paused_on_parent_conflict(start_from) or state.paused_not_converging(
        start_from
    )
    if resumed_above_round_1 or paused_for_review:
        wanted.add(start_from)
    for step_state in state.completed_steps:
        if step_state.step_name not in wanted:
            continue
        restored = restored_action_results(step_state)
        for idx, action_result in restored:
            key = prior_output_key(step_state.step_name, action_result.action_type, idx)
            # A step paused twice has two records with the same keys. Re-inserting keeps
            # the later record's results last, where "the latest review" is looked up.
            prior_outputs.pop(key, None)
            prior_outputs[key] = action_result
        verdict_result = last_with_verdict([action_result for _, action_result in restored])
        if verdict_result is not None:
            step_outputs[step_state.step_name] = verdict_result


def _paused_unfinished(runs_dir: Path | None, run_id: str, step_name: str) -> bool:
    """Whether the run's latest record of *step_name* is a pause raised before the step finished.

    A checkpoint pause is not one: that step finished its work and waits for a decision.
    A hand-off (``awaits_human``, e.g. a ``BLOCKED`` task) did not finish (slice 947 D8),
    and neither did a step stopped by a used-up usage limit (#248).
    """
    from squadron.pipeline.state import StateManager

    try:
        completed = StateManager(runs_dir=runs_dir).load(run_id).completed_steps
    except FileNotFoundError:
        # `_seed_resume_outputs` has already warned that there is no state file; with
        # nothing recorded, the step resumes as it always has.
        return False
    records = [step_state for step_state in completed if step_state.step_name == step_name]
    if not records:
        return False
    latest = records[-1]
    return latest.status == ExecutionStatus.PAUSED.value and any(
        action.get("awaits_human") is True or pauses_run(_action_metadata(action))
        for action in latest.action_results
    )


def _paused_on_parent_conflict(runs_dir: Path | None, run_id: str, step_name: str) -> bool:
    """Whether *step_name* waits for an answer to a parent-conflict pause (slice 438 D5).

    Separate from :func:`_paused_unfinished`: that one also marks the resume as a
    hand-off, which this is not.
    """
    from squadron.pipeline.state import StateManager

    try:
        state = StateManager(runs_dir=runs_dir).load(run_id)
    except FileNotFoundError:
        # As in `_paused_unfinished`: nothing recorded, so the step resumes as it always has.
        return False
    return state.paused_on_parent_conflict(step_name)


def _action_metadata(action: dict[str, object]) -> dict[str, object]:
    metadata = action.get("metadata")
    return metadata if isinstance(metadata, dict) else {}  # type: ignore[return-value]


async def _connect_lazy_session(
    *,
    run_id: str,
    seed: str | None = None,
    effort: Effort | None = None,
    max_budget_usd: float | None = None,
) -> SDKExecutionSession:
    """Construct and connect a new SDKExecutionSession for mid-run lazy auth.

    Called by execute_pipeline the first time a statically-confirmed SDK step
    is about to run and no session has been connected yet. ``seed`` is a
    resume summary that no connected session was there to receive. ``effort`` is
    the level that first step asks for, else its alias's, fixed for the session (#216).

    On connection failure, logs at ERROR and re-raises — the caller handles
    state persistence and user-facing error messaging.
    """
    from squadron.pipeline.sdk_session import open_pipeline_session

    try:
        return await open_pipeline_session(seed=seed, effort=effort, max_budget_usd=max_budget_usd)
    except Exception:
        _logger.exception(
            "executor: lazy session connect failed for run %s",
            run_id,
        )
        raise


async def _execute_step(
    *,
    step: Any,
    resolved_config: dict[str, object],
    step_index: int,
    merged_params: dict[str, object],
    prior_outputs: dict[str, ActionResult],
    step_outputs: dict[str, ActionResult] | None,
    pipeline_name: str,
    run_id: str,
    cwd: str,
    resolver: Any,
    cf_client: Any,
    sdk_session: SDKExecutionSession | None,
    services: RunServices | None = None,
    get_step_type_fn: Any,
    get_action_fn: Any,
    runs_dir: Path | None,
    start_iteration: int = 1,
    iteration: int = 0,
    prior_iteration_step_outputs: dict[str, ActionResult] | None = None,
    item_rerun: ItemRerun | None = None,
    resume_report: BatchReport | None = None,
    observer: RunObserver | None = None,
) -> StepResult:
    """Route *step* to the executor for its shape (D3, slice 195).

    The single entry point for every step: the top-level walk, ``each``
    bodies and ``loop:`` bodies all call it, so a step behaves the same
    wherever it is nested. Nesting limits are enforced by validation, not here.
    ``iteration`` / ``prior_iteration_step_outputs`` reach only the once path —
    the only shape a ``loop:`` body may contain that consumes them.
    """
    common: dict[str, Any] = {
        "step": step,
        "step_index": step_index,
        "merged_params": merged_params,
        "prior_outputs": prior_outputs,
        "step_outputs": step_outputs,
        "pipeline_name": pipeline_name,
        "run_id": run_id,
        "cwd": cwd,
        "resolver": resolver,
        "cf_client": cf_client,
        "sdk_session": sdk_session,
        "services": services,
        "get_step_type_fn": get_step_type_fn,
        "get_action_fn": get_action_fn,
        "runs_dir": runs_dir,
    }
    if step.step_type == StepTypeName.EACH:
        return await _execute_each_step(
            resolved_config=resolved_config,
            item_rerun=item_rerun,
            resume_report=resume_report,
            observer=observer,
            **common,
        )
    if step.step_type == StepTypeName.FAN_OUT:
        return await _execute_fan_out_step(resolved_config=resolved_config, **common)
    if step.step_type == StepTypeName.LOOP:
        return await _execute_loop_body(
            resolved_config=resolved_config,
            start_iteration=start_iteration,
            observer=observer,
            **common,
        )
    loop_raw = resolved_config.get("loop")
    if isinstance(loop_raw, dict):
        loop_config = parse_loop_config(cast(dict[str, object], loop_raw))
        # Remove loop key from config before passing to step type
        action_config = {k: v for k, v in resolved_config.items() if k != "loop"}
        return await _execute_loop_step(
            action_config=action_config,
            loop_config=loop_config,
            start_iteration=start_iteration,
            **common,
        )
    if start_iteration > 1:
        _logger.debug(
            "executor: start_from_iteration=%d ignored for non-loop step '%s'",
            start_iteration,
            step.name,
        )
    return await _execute_step_once(
        resolved_config=resolved_config,
        iteration=iteration,
        prior_iteration_step_outputs=prior_iteration_step_outputs,
        **common,
    )


async def _execute_step_once(
    *,
    step: Any,
    resolved_config: dict[str, object],
    step_index: int,
    merged_params: dict[str, object],
    prior_outputs: dict[str, ActionResult],
    step_outputs: dict[str, ActionResult] | None = None,
    pipeline_name: str,
    run_id: str,
    cwd: str,
    resolver: Any,
    cf_client: Any,
    sdk_session: SDKExecutionSession | None = None,
    services: RunServices | None = None,
    get_step_type_fn: Any,
    get_action_fn: Any,
    iteration: int = 0,
    prior_iteration_step_outputs: dict[str, ActionResult] | None = None,
    runs_dir: Path | None = None,
) -> StepResult:
    """Execute a single step's action sequence once. Returns a StepResult."""
    step_type_impl = get_step_type_fn(step.step_type)
    actions = step_type_impl.expand(step)

    _logger.info(
        "step %s [%s]: %d actions",
        step.name,
        step.step_type,
        len(actions),
    )

    # Loaded once per step (not per-action) — only needed when this step is a
    # step with a non-None expected artifact kind (step_artifact_kind), checked below.
    # A missing/corrupt state file is itself a "cannot confirm" condition
    # (fails closed below, at the dispatch post-condition check) rather than
    # an uncaught crash — e.g. execute_pipeline invoked directly without a
    # prior StateManager().init_run() (as some tests and tooling do).
    run_started_at: datetime | None = None
    run_state_error: str | None = None
    expected_kind = step_artifact_kind(step_type_impl, step)
    if expected_kind is not None:
        from squadron.pipeline.state import StateManager

        try:
            run_started_at = StateManager(runs_dir=runs_dir).load(run_id).started_at
        except (FileNotFoundError, ValueError) as exc:
            run_state_error = f"could not load run state for run_id={run_id!r}: {exc}"
            _logger.warning("dispatch post-condition: %s", run_state_error)

    action_results: list[ActionResult] = []
    step_prior = dict(prior_outputs)  # snapshot; updated within step

    for action_index, (action_type, action_config) in enumerate(actions):
        resolved_action_config = resolve_placeholders(action_config, merged_params)
        merged_action_params = {**merged_params, **resolved_action_config}

        from squadron.pipeline.classification import with_model_param

        # Same read the actions make, so the label matches what they resolve.
        step_model = (
            str(merged_action_params["step_model"]) if "step_model" in merged_action_params else None
        )
        _logger.info(
            "  action %d/%d: %s %s",
            action_index + 1,
            len(actions),
            action_type,
            _summarize_action_config(
                action_type,
                with_model_param(action_type, resolved_action_config, merged_params),
                resolver,
                step_model,
            ),
        )

        ctx = ActionContext(
            pipeline_name=pipeline_name,
            run_id=run_id,
            params=merged_action_params,
            step_name=step.name,
            step_index=step_index,
            prior_outputs=step_prior,
            resolver=resolver,
            cf_client=cf_client,
            cwd=cwd,
            sdk_session=sdk_session,
            usage_capture=capture_of(services),
            recipe_sink=sink_of(services),
            outcome_store=outcome_store_of(services),
            step_outputs=step_outputs if step_outputs is not None else {},
            iteration=iteration,
            prior_iteration_step_outputs=(
                prior_iteration_step_outputs if prior_iteration_step_outputs is not None else {}
            ),
        )

        action_impl = get_action_fn(action_type)
        result: ActionResult = await execute_stamped(action_impl, ctx, action_type)
        action_results.append(result)

        _log_action_result(action_type, result)

        # POST_ACTION event bindings (slice 173): squadron.dispatch-artifact
        # (909's post-condition) and squadron.revision-stamp (911's stamp)
        # run here by default; a project's events.yaml may add more.
        post_action_ctx = PostActionContext(
            event=EventType.POST_ACTION,
            cwd=cwd,
            params=ctx.params,
            action_type=action_type,
            result=result,
            run_id=run_id,
            run_started_at=run_started_at,
            run_state_error=run_state_error,
            step_name=step.name,
            step_type=step.step_type,
            expected_artifact_kind=expected_kind,
            iteration=ctx.iteration,
            cf_client=cf_client,
        )
        outcomes = await run_event(post_action_ctx)
        for outcome in outcomes:
            if outcome.result is not None and not outcome.result.success:
                result.success = False
                result.error = outcome.result.error
                # An event can hand the run to a person (slice 947 D7), as an action can.
                result.awaits_human = outcome.result.awaits_human
                for key in (FAILURE_KIND_KEY, AGENT_QUESTION_KEY, AGENT_REPLY_KEY, AGENT_TEXT_KEY):
                    if (value := outcome.result.metadata.get(key)) is not None:
                        result.metadata[key] = value
                break
            if outcome.error_kind is not OutcomeErrorKind.NONE:
                result.success = False
                result.error = f"{outcome.action_name}: {outcome.error_kind.value}"
                break

        # Cost cap (slice 947 D4/D5): count this action's spend, then fail the run at the
        # action that crossed the cap. An action already failing keeps its own error.
        if services is not None:
            services.spend.add(result.metadata.get(USAGE_KEY), step_name=step.name)
            if result.success and (cap_error := services.spend.cap_error()) is not None:
                result.success = False
                result.error = cap_error
                result.metadata[FAILURE_KIND_KEY] = FailureKind.COST_CAP.value

        # Slice 955 D3: a revise reply is recorded only once it has passed the checks
        # above, which can still pause or fail the step after the reply.
        if (
            action_type == ActionType.DISPATCH
            and ctx.params.get(FEEDBACK_KEY) == DispatchFeedback.REVIEW
            and result.success
        ):
            await record_answers(ctx, result)

        # Update step_prior for next action in same step
        step_prior[local_output_key(action_type, action_index)] = result

        # Checkpoint pause
        if result.outputs.get("checkpoint") == "paused":
            # Findings come from the review action, not the checkpoint action.
            # The checkpoint action sets outputs["checkpoint"] = "paused" AND
            # copies verdict from the prior review for downstream use — so
            # last_with_verdict walking action_results would return the
            # checkpoint result (which has verdict but empty findings) before
            # the review. Skip the just-appended checkpoint result and search
            # the prior actions only.
            prior_review = last_with_verdict(action_results[:-1])
            verdict = prior_review.verdict if prior_review else None
            findings: list[dict[str, object]] = (
                [f for f in (prior_review.findings or []) if isinstance(f, dict)]  # type: ignore[misc]
                if prior_review
                else []
            )
            decision = _prompt_checkpoint_interactive(verdict, findings, run_id, step.name)
            if decision.resolution == CheckpointResolution.EXIT:
                return StepResult(
                    step_name=step.name,
                    step_type=step.step_type,
                    status=ExecutionStatus.PAUSED,
                    action_results=action_results,
                    iteration=iteration,
                )
            # Accept or Override: inject instructions and continue to next action
            if decision.override_instructions:
                merged_params[OVERRIDE_INSTRUCTIONS] = decision.override_instructions

        # Action failure. One awaiting a person, a used-up usage limit (#248) or an agent's
        # question (#249) pauses the run at this step instead of failing it; the step reruns
        # on resume.
        if not result.success:
            waiting = pauses_run(result.metadata)
            return StepResult(
                step_name=step.name,
                step_type=step.step_type,
                status=ExecutionStatus.PAUSED
                if result.awaits_human or waiting
                else ExecutionStatus.FAILED,
                action_results=action_results,
                iteration=iteration,
                error=result.error if waiting else None,
            )

    return StepResult(
        step_name=step.name,
        step_type=step.step_type,
        status=ExecutionStatus.COMPLETED,
        action_results=action_results,
        iteration=iteration,
    )


async def _loop_accept_decision_result(
    *,
    step: Any,
    loop_config: LoopConfig,
    merged_params: dict[str, object],
    prior_outputs: dict[str, ActionResult],
    cwd: str,
    start: int,
) -> StepResult | None:
    """``--decision accept`` (slice 197 D9, #246): the loop counts as met and accepted,
    with no rounds run, at whatever round it would have started or resumed.

    None when there is no such decision, and for a loop that waits on ``action.success``:
    its review is accepted and its rounds still run (slice 204 D7)."""
    if merged_params.get(ACCEPT_DECISION) is not True:
        return None
    # The accept goes on the review file, where Context Forge gates on it (#404).
    await asyncio.to_thread(record_decision_accept, prior_outputs, cwd)
    if not accept_completes_loop(loop_config):
        _logger.info("loop step %s: review accepted by decision; running round %d", step.name, start)
        return None
    _logger.info("loop step %s: accepted by decision at round %d; 0 rounds run", step.name, start)
    return StepResult(
        step_name=step.name,
        step_type=step.step_type,
        status=ExecutionStatus.COMPLETED,
        action_results=[],
        iteration=0,
        accepted=True,
    )


def _loop_when_result(step: Any, resolved_config: dict[str, object]) -> StepResult | None:
    """The result of a loop its ``when`` keeps from running, else None (slice 204 D6)."""
    try:
        if loop_is_on(resolved_config):
            return None
    except ValueError as exc:
        _logger.error("loop step %s: %s", step.name, exc)
        status, error = ExecutionStatus.FAILED, f"loop {step.name}: {exc}"
    else:
        _logger.info("loop step %s: when is false; 0 rounds run", step.name)
        status, error = ExecutionStatus.COMPLETED, None
    return StepResult(
        step_name=step.name,
        step_type=step.step_type,
        status=status,
        action_results=[],
        iteration=0,
        error=error,
    )


def _loop_skip_result(
    *, step: Any, loop_config: LoopConfig, prior_outputs: dict[str, ActionResult], start: int
) -> StepResult | None:
    """``skip_if_met`` (D6): COMPLETED with no rounds when the verdict already
    in scope — the latest in *prior_outputs*' insertion order — meets
    ``until``. Only before round 1; a resumed loop never skips."""
    if not loop_config.skip_if_met or loop_config.until is None or start != 1:
        return None
    if not evaluate_condition(loop_config.until, list(prior_outputs.values())):
        return None
    _logger.info("loop step %s: %s already met; 0 rounds run", step.name, loop_config.until.value)
    return StepResult(
        step_name=step.name,
        step_type=step.step_type,
        status=ExecutionStatus.COMPLETED,
        action_results=[],
        iteration=0,
    )


def _loop_failure_status(loop_config: LoopConfig) -> ExecutionStatus:
    """The status a loop that cannot finish reports, per its ``on_exhaust`` mode."""
    match loop_config.on_exhaust:
        case ExhaustBehavior.FAIL:
            return ExecutionStatus.FAILED
        case ExhaustBehavior.CHECKPOINT:
            return ExecutionStatus.PAUSED
        case ExhaustBehavior.SKIP:
            return ExecutionStatus.SKIPPED


def _loop_exhaust_result(
    *,
    step: Any,
    loop_config: LoopConfig,
    action_results: list[ActionResult],
    prior_rounds: list[list[ActionResult]],
) -> StepResult:
    """Build the exhaustion StepResult: ACCEPTED when the final round meets
    ``accept_if`` (D6), else the configured ``on_exhaust`` mode.

    Shared by ``_execute_loop_step`` (single-step body) and
    ``_execute_loop_body`` (multi-step body).
    """
    max_iter = loop_config.max
    if loop_config.accept_if is not None and evaluate_condition(loop_config.accept_if, action_results):
        return StepResult(
            step_name=step.name,
            step_type=step.step_type,
            status=ExecutionStatus.COMPLETED,
            action_results=action_results,
            prior_rounds=prior_rounds,
            iteration=max_iter,
            accepted=True,
            exhausted=True,
        )
    return StepResult(
        step_name=step.name,
        step_type=step.step_type,
        status=_loop_failure_status(loop_config),
        action_results=action_results,
        prior_rounds=prior_rounds,
        iteration=max_iter,
        error=exhaust_reason(loop_config, action_results),
        exhausted=True,
    )


def _parent_conflict_result(
    *,
    step: Any,
    pause: ParentConflictPause,
    iteration: int,
    action_results: list[ActionResult],
    prior_rounds: list[list[ActionResult]],
    exhausted: bool = False,
) -> StepResult:
    """The PAUSED result of a loop whose review contradicts a parent file (slice 438 D4)."""
    when = "exhausted at" if exhausted else "paused before"
    error = f"loop {step.name} {when} round {iteration}: parent conflict with " + ", ".join(pause.files)
    _logger.warning("%s", error)
    return StepResult(
        step_name=step.name,
        step_type=step.step_type,
        status=ExecutionStatus.PAUSED,
        action_results=action_results,
        prior_rounds=prior_rounds,
        iteration=iteration,
        error=error,
        exhausted=exhausted,
        parent_conflict=pause,
    )


async def _not_converging_result(
    *,
    step: Any,
    loop_config: LoopConfig,
    reviews: tuple[ActionResult | None, ActionResult | None],
    max_lines: int | None,
    cwd: str,
    iteration: int,
    action_results: list[ActionResult],
    prior_rounds: list[list[ActionResult]],
    exhausted: bool = False,
) -> StepResult | None:
    """The PAUSED result of a loop whose latest review is no better (slice 952 D2).

    *reviews* are the loop's two latest, earlier first. None when the loop does not
    set ``on_not_converging`` or ``compare_reviews`` finds no reason to pause.
    """
    if loop_config.on_not_converging is None:
        return None
    accept = loop_config.accept_if or loop_config.until
    if accept is None:
        raise ValueError(f"loop {step.name}: a convergence check needs 'until'")
    earlier, later = reviews
    compared = compare_reviews(earlier, later, accept)
    if compared is None or later is None:
        return None
    path = next(iter(review_input_files(later)), None)
    lines = None if path is None else await asyncio.to_thread(document_line_count, path, cwd)
    when = "exhausted at" if exhausted else "paused before"
    error = f"loop {step.name} is not converging ({when} round {iteration})"
    _logger.warning("%s", error)
    return StepResult(
        step_name=step.name,
        step_type=step.step_type,
        status=ExecutionStatus.PAUSED,
        action_results=action_results,
        prior_rounds=prior_rounds,
        iteration=iteration,
        error=error,
        exhausted=exhausted,
        not_converging=NotConvergingPause(
            review_file=review_file(later),
            resume_round=iteration,
            verdict=later.verdict,
            compared_reviews=compared,
            document_path=path,
            document_lines=lines,
            max_lines=max_lines,
        ),
    )


def _warn_loop_abandoned_on_pause(
    *, pipeline_name: str, step_name: str, iteration: int, loop_max: int
) -> None:
    """Log the observable signal for slice 915 Part A/#48: a checkpoint pause
    inside a loop body silently abandoned every remaining round. Shared by
    both loop shapes (_execute_loop_step, _execute_loop_body) so the message
    is single-sourced rather than duplicated at each short-circuit.
    """
    rounds_not_run = loop_max - iteration
    _logger.warning(
        "pipeline %s: loop step %s paused at round %d of %d; %d round(s) not run",
        pipeline_name,
        step_name,
        iteration,
        loop_max,
        rounds_not_run,
    )


def _resume_start_iteration(*, step: Any, start_from: str | None, start_from_iteration: int) -> int:
    """Resolve the loop round to resume *step* at (slice 915 Part B, D3).

    Applies only to the ``start_from`` step; every other loop step starts at
    round 1. Clamps to ``>= 1`` — ``start_from_iteration=0`` is the "no
    resume round" sentinel and must not become an invalid round 0. Emits the
    resume-time INFO (design D4 signal 2) when re-entering above round 1.
    """
    if step.name != start_from or start_from_iteration <= 0:
        return 1
    iteration = max(1, start_from_iteration)
    if iteration > 1:
        _logger.info(
            "pipeline resume: loop step %s re-entering at round %d",
            step.name,
            iteration,
        )
    return iteration


def _degenerate_start_iteration_result(
    *, step: Any, pipeline_name: str, start_iteration: int, loop_max: int
) -> StepResult:
    """Build the StepResult for a resume request above the loop's max: (slice
    915 Part B). Only reachable from malformed resume state — a recorded
    iteration greater than the loop's configured max. Returning COMPLETED
    for a loop that ran zero rounds would re-create the exact defect class
    this slice fixes (a loop reporting doneness it never reached), so this
    fails loudly instead of falling out of an empty range() silently.
    """
    _logger.warning(
        "pipeline %s: loop step %s resume requested at round %d, above max %d; no rounds run",
        pipeline_name,
        step.name,
        start_iteration,
        loop_max,
    )
    return StepResult(
        step_name=step.name,
        step_type=step.step_type,
        status=ExecutionStatus.FAILED,
        action_results=[],
        iteration=start_iteration,
        error=(f"resume requested at round {start_iteration}, above loop max {loop_max}"),
    )


async def _execute_loop_step(
    *,
    step: Any,
    action_config: dict[str, object],
    loop_config: LoopConfig,
    step_index: int,
    merged_params: dict[str, object],
    prior_outputs: dict[str, ActionResult],
    step_outputs: dict[str, ActionResult] | None = None,
    pipeline_name: str,
    run_id: str,
    cwd: str,
    resolver: Any,
    cf_client: Any,
    sdk_session: SDKExecutionSession | None = None,
    services: RunServices | None = None,
    get_step_type_fn: Any,
    get_action_fn: Any,
    runs_dir: Path | None = None,
    start_iteration: int = 1,
) -> StepResult:
    """Execute a step with loop configuration."""
    if loop_config.strategy is not None:
        _logger.warning(
            "Loop strategy '%s' not implemented, falling back to basic max-iteration loop",
            loop_config.strategy,
        )

    # Build a synthetic StepConfig with the loop key removed
    from squadron.pipeline.models import StepConfig

    stripped_step = StepConfig(
        step_type=step.step_type,
        name=step.name,
        config=action_config,
    )

    if start_iteration > loop_config.max:
        return _degenerate_start_iteration_result(
            step=step,
            pipeline_name=pipeline_name,
            start_iteration=start_iteration,
            loop_max=loop_config.max,
        )
    if accepted := await _loop_accept_decision_result(
        step=step,
        loop_config=loop_config,
        merged_params=merged_params,
        prior_outputs=prior_outputs,
        cwd=cwd,
        start=start_iteration,
    ):
        return accepted
    if skipped := _loop_skip_result(
        step=step, loop_config=loop_config, prior_outputs=prior_outputs, start=start_iteration
    ):
        return skipped

    last_result: StepResult | None = None
    earlier_rounds: list[list[ActionResult]] = []

    for iteration in range(start_iteration, loop_config.max + 1):
        if last_result is not None:
            earlier_rounds.append(list(last_result.action_results))
        result = await _execute_step_once(
            step=stripped_step,
            resolved_config=action_config,
            step_index=step_index,
            merged_params=merged_params,
            prior_outputs=prior_outputs,
            step_outputs=step_outputs,
            pipeline_name=pipeline_name,
            run_id=run_id,
            cwd=cwd,
            resolver=resolver,
            cf_client=cf_client,
            sdk_session=sdk_session,
            services=services,
            get_step_type_fn=get_step_type_fn,
            get_action_fn=get_action_fn,
            iteration=iteration,
            runs_dir=runs_dir,
        )
        last_result = result

        # A crossed cost cap ends the loop and the step fails: another round would keep
        # spending, and `until` / `on_exhaust: skip` must not turn it into a green step.
        if _crossed_cost_cap(result):
            return replace(result, status=ExecutionStatus.FAILED, prior_rounds=earlier_rounds)

        # Checkpoint pause always stops the loop
        if result.status == ExecutionStatus.PAUSED:
            _warn_loop_abandoned_on_pause(
                pipeline_name=pipeline_name,
                step_name=step.name,
                iteration=iteration,
                loop_max=loop_config.max,
            )
            return replace(result, prior_rounds=earlier_rounds)

        # Check until condition if set
        if loop_config.until is not None:
            if evaluate_condition(loop_config.until, result.action_results):
                return StepResult(
                    step_name=step.name,
                    step_type=step.step_type,
                    status=ExecutionStatus.COMPLETED,
                    action_results=result.action_results,
                    iteration=iteration,
                    prior_rounds=earlier_rounds,
                )
        elif result.status == ExecutionStatus.COMPLETED:
            # No until condition — succeed on first completed iteration
            return replace(result, prior_rounds=earlier_rounds)

        # Action failure is transient in loops — continue to next iteration

    # Max iterations exhausted
    final_results = last_result.action_results if last_result else []
    return _loop_exhaust_result(
        step=step,
        loop_config=loop_config,
        action_results=final_results,
        prior_rounds=earlier_rounds,
    )


def _unpack_body(resolved_config: dict[str, object]) -> list[Any]:
    """The ``steps:`` body of a ``loop:`` or ``each`` step as StepConfigs."""
    raw = resolved_config.get("steps", [])
    if not isinstance(raw, list):
        return []
    return unpack_inner_steps(
        [cast(dict[str, object], s) for s in cast(list[object], raw) if isinstance(s, dict)]
    )


def _report_round(
    observer: RunObserver | None,
    step_name: str,
    iteration: int,
    results: list[ActionResult],
) -> None:
    """Tell *observer* a loop round finished, with a snapshot of that round's results."""
    if observer is not None:
        observer.round_completed(step_name, iteration, list(results))


async def _execute_loop_body(
    *,
    step: Any,
    resolved_config: dict[str, object],
    step_index: int,
    merged_params: dict[str, object],
    prior_outputs: dict[str, ActionResult],
    step_outputs: dict[str, ActionResult] | None = None,
    pipeline_name: str,
    run_id: str,
    cwd: str,
    resolver: Any,
    cf_client: Any,
    sdk_session: SDKExecutionSession | None = None,
    services: RunServices | None = None,
    get_step_type_fn: Any,
    get_action_fn: Any,
    runs_dir: Path | None = None,
    start_iteration: int = 1,
    observer: RunObserver | None = None,
) -> StepResult:
    """Execute a ``loop:`` step type with a multi-step body.

    A planning loop that commits each round keeps a ledger of its commits (slice 202):
    opened or carried here, attached to every result so a pause persists it, and
    collapsed into one commit when the loop completes. The collapse never changes
    the loop's status.
    """
    if (not_run := _loop_when_result(step, resolved_config)) is not None:
        return not_run
    loop_config = parse_loop_config(resolved_config)
    commit_params = _loop_commit_params(loop_config, resolved_config, merged_params, start_iteration)
    ledger: LoopCommitLedger | None = None
    if commit_params is not None:
        ledger = await asyncio.to_thread(
            start_ledger,
            commit_params=commit_params,
            prior_outputs=prior_outputs,
            cwd=cwd,
            resumed=start_iteration > 1 or merged_params.get(ACCEPT_DECISION) is True,
            run_id=run_id,
            step_name=step.name,
            runs_dir=runs_dir,
        )
    result = await _run_loop_rounds(
        step=step,
        resolved_config=resolved_config,
        step_index=step_index,
        merged_params=merged_params,
        prior_outputs=prior_outputs,
        step_outputs=step_outputs,
        pipeline_name=pipeline_name,
        run_id=run_id,
        cwd=cwd,
        resolver=resolver,
        cf_client=cf_client,
        sdk_session=sdk_session,
        services=services,
        get_step_type_fn=get_step_type_fn,
        get_action_fn=get_action_fn,
        runs_dir=runs_dir,
        start_iteration=start_iteration,
        observer=observer,
        ledger=ledger,
    )
    # A ruling covers this loop's rounds only: not the resolve dispatch, not later steps.
    merged_params.pop(PARENT_CONFLICT_RULING, None)
    if commit_params is not None and result.accepted and result.iteration == 0:
        result = await _commit_decision_accept(
            result=result,
            ledger=ledger,
            failure_status=_loop_failure_status(loop_config),
            step=step,
            cwd=cwd,
            commit_params=commit_params,
            step_index=step_index,
            prior_outputs=prior_outputs,
            pipeline_name=pipeline_name,
            run_id=run_id,
            resolver=resolver,
            cf_client=cf_client,
            sdk_session=sdk_session,
            services=services,
            get_action_fn=get_action_fn,
        )
    if (
        loop_config.resolve is not None
        and commit_params is not None
        and result.status == ExecutionStatus.COMPLETED
    ):
        result = await _resolve_final_notes(
            result=result,
            resolve_config=loop_config.resolve,
            commit_params=commit_params,
            ledger=ledger,
            step=step,
            step_index=step_index,
            merged_params=merged_params,
            prior_outputs=prior_outputs,
            pipeline_name=pipeline_name,
            run_id=run_id,
            cwd=cwd,
            resolver=resolver,
            cf_client=cf_client,
            sdk_session=sdk_session,
            services=services,
            get_step_type_fn=get_step_type_fn,
            get_action_fn=get_action_fn,
            runs_dir=runs_dir,
            failure_status=_loop_failure_status(loop_config),
        )
    result.loop_commits = ledger
    if ledger is not None and commit_params is not None and result.status == ExecutionStatus.COMPLETED:
        # Refusals only log. GitStateUnknownError (a timed-out ref write) is left to
        # propagate: nobody knows where HEAD is, so the run must stop, not continue.
        await asyncio.to_thread(
            collapse_completed_loop, ledger, commit_params, step.name, cwd, cf_client
        )
    return result


async def _resolve_final_notes(
    *,
    result: StepResult,
    resolve_config: dict[str, object],
    commit_params: dict[str, object],
    ledger: LoopCommitLedger | None,
    step: Any,
    step_index: int,
    merged_params: dict[str, object],
    prior_outputs: dict[str, ActionResult],
    pipeline_name: str,
    run_id: str,
    cwd: str,
    resolver: Any,
    cf_client: Any,
    sdk_session: SDKExecutionSession | None,
    services: RunServices | None,
    get_step_type_fn: Any,
    get_action_fn: Any,
    runs_dir: Path | None,
    failure_status: ExecutionStatus,
) -> StepResult:
    """Run the loop's resolve dispatch and commit it, when its final review left notes (#287).

    The commit is claimed by the ledger, so the collapse folds the resolution into the
    loop's one commit. A loop accepted by ``--decision accept`` skips it: the operator
    accepted the work as it stands. A failed resolve fails the loop, which then does not
    collapse, so half-resolved work is never folded in.
    """
    if result.accepted and result.iteration == 0:
        _logger.info("loop step %s: accepted by decision; review notes left unresolved", step.name)
        return result
    review = final_review(result.action_results, prior_outputs, rounds_run=result.iteration > 0)
    if review is None or not has_notes(review):
        return result

    def failed(error: str, actions: list[ActionResult]) -> StepResult:
        _logger.error("loop %s: %s", step.name, error)
        return replace(
            result,
            status=failure_status,
            action_results=[*result.action_results, *actions],
            error=f"loop {step.name}: {error}",
        )

    try:
        resolve = resolve_step(resolve_config, review)
    except ResolveError as exc:
        return failed(str(exc), [])
    resolve_prior = {**prior_outputs, "resolve-review": review}
    resolved = resolve_placeholders(resolve.config, merged_params)
    dispatch_result = await _execute_step(
        step=resolve,
        resolved_config=resolved,
        step_index=step_index,
        merged_params=merged_params,
        prior_outputs=resolve_prior,
        step_outputs=None,
        pipeline_name=pipeline_name,
        run_id=run_id,
        cwd=cwd,
        resolver=resolver,
        cf_client=cf_client,
        sdk_session=sdk_session,
        services=services,
        get_step_type_fn=get_step_type_fn,
        get_action_fn=get_action_fn,
        runs_dir=runs_dir,
    )
    actions = list(dispatch_result.action_results)
    if (dispatch_error := failed_dispatch_error(dispatch_result.action_results)) is not None:
        return failed(f"resolve dispatch failed: {dispatch_error}", actions)
    commit_result = await _loop_closing_commit(
        commit_params=commit_params,
        step=step,
        step_index=step_index,
        prior_outputs=resolve_prior,
        pipeline_name=pipeline_name,
        run_id=run_id,
        cwd=cwd,
        resolver=resolver,
        cf_client=cf_client,
        sdk_session=sdk_session,
        services=services,
        get_action_fn=get_action_fn,
    )
    actions.append(commit_result)
    if ledger is not None:
        await asyncio.to_thread(claim_actions, ledger, actions, cwd)
    if not commit_result.success:
        return failed(f"resolve commit failed: {commit_result.error}", actions)
    return replace(result, action_results=[*result.action_results, *actions])


async def _loop_closing_commit(
    *,
    commit_params: dict[str, object],
    step: Any,
    step_index: int,
    prior_outputs: dict[str, ActionResult],
    pipeline_name: str,
    run_id: str,
    cwd: str,
    resolver: Any,
    cf_client: Any,
    sdk_session: SDKExecutionSession | None,
    services: RunServices | None,
    get_action_fn: Any,
) -> ActionResult:
    """Run the loop's commit action once more, for work done after its last round."""
    commit_ctx = ActionContext(
        pipeline_name=pipeline_name,
        run_id=run_id,
        params=commit_params,
        step_name=step.name,
        step_index=step_index,
        prior_outputs=prior_outputs,
        resolver=resolver,
        cf_client=cf_client,
        cwd=cwd,
        sdk_session=sdk_session,
        usage_capture=capture_of(services),
        recipe_sink=sink_of(services),
        outcome_store=outcome_store_of(services),
    )
    return await execute_stamped(get_action_fn("commit"), commit_ctx, ActionType.COMMIT)


async def _commit_decision_accept(
    *,
    result: StepResult,
    ledger: LoopCommitLedger | None,
    failure_status: ExecutionStatus,
    step: Any,
    cwd: str,
    **commit_kwargs: Any,
) -> StepResult:
    """Commit the acceptance stamped on the review file (#404), claimed for the collapse.

    A failed commit fails the loop: an accept that is stamped but not committed would
    be lost to the next checkout and still block the next phase.
    """
    commit_result = await _loop_closing_commit(step=step, cwd=cwd, **commit_kwargs)
    if ledger is not None:
        await asyncio.to_thread(claim_actions, ledger, [commit_result], cwd)
    if commit_result.success:
        return replace(result, action_results=[*result.action_results, commit_result])
    error = f"loop {step.name}: accept commit failed: {commit_result.error}"
    _logger.error(error)
    return replace(
        result,
        status=failure_status,
        action_results=[*result.action_results, commit_result],
        error=error,
    )


def _loop_commit_params(
    loop_config: LoopConfig,
    resolved_config: dict[str, object],
    merged_params: dict[str, object],
    start_iteration: int,
) -> dict[str, object] | None:
    """The loop's round commit params, or ``None`` when it commits no rounds or cannot.

    Computed once per invocation, for the ledger and for the collapse.
    """
    if not loop_config.commit_each_iteration:
        return None
    try:
        return round_commit_params(_unpack_body(resolved_config), merged_params, start_iteration)
    except (CommitScopeUnknownError, UnmappedTemplateError):
        # The first round's commit fails the loop with this same error (see
        # _run_loop_rounds), so there is nothing to collapse and nothing to hide.
        return None


async def _run_loop_rounds(
    *,
    step: Any,
    resolved_config: dict[str, object],
    step_index: int,
    merged_params: dict[str, object],
    prior_outputs: dict[str, ActionResult],
    step_outputs: dict[str, ActionResult] | None = None,
    pipeline_name: str,
    run_id: str,
    cwd: str,
    resolver: Any,
    cf_client: Any,
    sdk_session: SDKExecutionSession | None = None,
    services: RunServices | None = None,
    get_step_type_fn: Any,
    get_action_fn: Any,
    runs_dir: Path | None = None,
    start_iteration: int = 1,
    observer: RunObserver | None = None,
    ledger: LoopCommitLedger | None = None,
) -> StepResult:
    """Run the rounds of a ``loop:`` step type with a multi-step body.

    Mirrors ``_execute_loop_step`` semantics but iterates over a ``steps:``
    body rather than a single action.  ``parse_loop_config`` ignores the
    ``steps`` key, so ``resolved_config`` is passed through unchanged. Each round
    commit is recorded in ``ledger`` (slice 202); ``_execute_loop_body`` attaches it
    to the result and collapses it.
    """
    loop_config = parse_loop_config(resolved_config)

    if loop_config.strategy is not None:
        _logger.warning(
            "Loop strategy '%s' not implemented, falling back to basic max-iteration loop",
            loop_config.strategy,
        )

    # Read before any round, so a mistyped limit spends nothing (952 D7). It propagates:
    # a FAILED step result would replace the pause record a resume needs.
    max_lines: int | None = None
    if loop_config.on_not_converging is not None:
        max_lines = await asyncio.to_thread(read_document_max_lines, cwd)

    inner_steps = _unpack_body(resolved_config)

    # Bound across the loop so the exhaustion path can return the latest
    # iteration's results.  Reassigned at the start of each iteration.
    iteration_action_results: list[ActionResult] = []
    # Every finished round before the current one, for StepResult.prior_rounds (#170).
    earlier_rounds: list[list[ActionResult]] = []

    # Accumulates each iteration's results so the next iteration's actions
    # (e.g. DispatchAction's findings-feedback) see what the loop has
    # actually produced so far, not just prior_outputs as it stood at loop
    # entry. Mirrors the step_prior snapshot pattern in _execute_step_once.
    running_prior = dict(prior_outputs)

    # The previous iteration's inner-step outputs, handed down to this
    # iteration's actions. Scoped to the loop body's own steps — snapshotting
    # step_outputs wholesale would leak pre-loop steps into what a policy reads
    # as "the prior round". Empty on iteration 1 (no prior round).
    prior_iteration_step_outputs: dict[str, ActionResult] = {}

    # Steps that ran before the loop, snapshotted once. Each iteration gets a
    # fresh copy to write its own body outputs into, so an inner step's result
    # never outlives its iteration.
    pre_loop_step_outputs = dict(step_outputs) if step_outputs is not None else {}

    if start_iteration > loop_config.max:
        return _degenerate_start_iteration_result(
            step=step,
            pipeline_name=pipeline_name,
            start_iteration=start_iteration,
            loop_max=loop_config.max,
        )
    if accepted := await _loop_accept_decision_result(
        step=step,
        loop_config=loop_config,
        merged_params=merged_params,
        prior_outputs=prior_outputs,
        cwd=cwd,
        start=start_iteration,
    ):
        return accepted
    if skipped := _loop_skip_result(
        step=step, loop_config=loop_config, prior_outputs=prior_outputs, start=start_iteration
    ):
        return skipped

    # The loop's two latest reviews, which the convergence check compares (952 D2).
    earlier_review: ActionResult | None = None
    later_review = latest_review(list(prior_outputs.values()))

    for iteration in range(start_iteration, loop_config.max + 1):
        if iteration > start_iteration:
            earlier_rounds.append(iteration_action_results)
        # A resume from a parent-conflict pause runs its round on the review that paused.
        ruled = iteration == start_iteration and PARENT_CONFLICT_RULING in merged_params
        if loop_config.on_parent_conflict is not None and not ruled:
            reviews = list(running_prior.values())
            if pause := check_parent_conflict(reviews, Path(cwd), iteration, earlier=earlier_review):
                return _parent_conflict_result(
                    step=step,
                    pause=pause,
                    iteration=iteration,
                    action_results=[],
                    prior_rounds=list(earlier_rounds),
                )
        # The first round this process runs is never checked: on a resume it is the
        # round the Project Manager chose to run.
        if iteration > start_iteration and (
            stalled := await _not_converging_result(
                step=step,
                loop_config=loop_config,
                reviews=(earlier_review, later_review),
                max_lines=max_lines,
                cwd=cwd,
                iteration=iteration,
                action_results=[],
                prior_rounds=list(earlier_rounds),
            )
        ):
            return stalled
        iteration_action_results = []
        iteration_step_outputs: dict[str, ActionResult] = {}
        # What the body's actions resolve step names against this round:
        # pre-loop steps plus this iteration's own body steps, and nothing from
        # a previous iteration. Writing body results into the run-wide
        # step_outputs instead would leave round N-1's review standing when
        # round N's review fails, and a gate would read it as this round's
        # evidence with no way to tell.
        visible_step_outputs: dict[str, ActionResult] = dict(pre_loop_step_outputs)

        for inner_step_index, inner_step in enumerate(inner_steps):
            inner_resolved = resolve_placeholders(inner_step.config, merged_params)
            inner_result = await _execute_step(
                step=inner_step,
                resolved_config=inner_resolved,
                step_index=step_index,
                merged_params=merged_params,
                prior_outputs=running_prior,
                step_outputs=visible_step_outputs,
                pipeline_name=pipeline_name,
                run_id=run_id,
                cwd=cwd,
                resolver=resolver,
                cf_client=cf_client,
                sdk_session=sdk_session,
                services=services,
                get_step_type_fn=get_step_type_fn,
                get_action_fn=get_action_fn,
                iteration=iteration,
                prior_iteration_step_outputs=prior_iteration_step_outputs,
                runs_dir=runs_dir,
            )
            iteration_action_results.extend(inner_result.action_results)
            # Fold in the inner step's own position so two different inner
            # steps producing the same action_type (e.g. two dispatch:
            # steps) never collide within one iteration — only same-key
            # writes across iterations are meant to overwrite.
            for action_index, result in enumerate(inner_result.action_results):
                key = f"{inner_step_index}-{result.action_type}-{action_index}"
                # Re-inserted, not overwritten in place: the dict must stay in execution
                # order, so a reader can tell what ran since the last commit.
                running_prior.pop(key, None)
                running_prior[key] = result

            # Publish the inner step's verdict-bearing result under its step
            # name, using the same rule the top-level walk uses. The top-level
            # walk never sees inner steps, so without this a `gate` inside a
            # loop body cannot resolve review_from/judge_from — step_outputs is
            # its only resolution mechanism — and emits UNKNOWN every round.
            # Published into this iteration's view only: the run-wide dict is
            # left untouched, so inner names neither collide with a top-level
            # step nor remain resolvable after the loop exits.
            inner_verdict_result = last_with_verdict(inner_result.action_results)
            if inner_verdict_result is not None:
                iteration_step_outputs[inner_result.step_name] = inner_verdict_result
                visible_step_outputs[inner_result.step_name] = inner_verdict_result

            # Checkpoint pause short-circuits the loop immediately
            if inner_result.status == ExecutionStatus.PAUSED:
                _warn_loop_abandoned_on_pause(
                    pipeline_name=pipeline_name,
                    step_name=step.name,
                    iteration=iteration,
                    loop_max=loop_config.max,
                )
                if ledger is not None:
                    # This round is redone on resume, but its agent may have committed
                    # before the pause: claim it now so the chain stays unbroken.
                    await asyncio.to_thread(claim_actions, ledger, iteration_action_results, cwd)
                return StepResult(
                    step_name=step.name,
                    step_type=step.step_type,
                    status=ExecutionStatus.PAUSED,
                    action_results=iteration_action_results,
                    prior_rounds=list(earlier_rounds),
                    iteration=iteration,
                )
            # A crossed cost cap ends the loop as FAILED whatever `on_exhaust` says.
            if _crossed_cost_cap(inner_result):
                return StepResult(
                    step_name=step.name,
                    step_type=step.step_type,
                    status=ExecutionStatus.FAILED,
                    action_results=iteration_action_results,
                    prior_rounds=list(earlier_rounds),
                    iteration=iteration,
                    error=_item_failure_reason(inner_result),
                )
            if (ended := round_ending_error(inner_result.action_results)) is not None:
                why = f"loop {step.name} round {iteration}: {inner_result.step_name} {ended}"
                _logger.error("%s; ending the loop", why)
                return StepResult(
                    step_name=step.name,
                    step_type=step.step_type,
                    status=_loop_failure_status(loop_config),
                    action_results=iteration_action_results,
                    prior_rounds=list(earlier_rounds),
                    iteration=iteration,
                    error=why,
                )

        # This iteration's body outputs become the next iteration's "prior
        # round". Assigned after the body completes so no step within an
        # iteration can read its own round through this field.
        prior_iteration_step_outputs = iteration_step_outputs

        # commit_each_iteration (Part A2, #44): append one commit action
        # after the body's inner steps for this iteration, before the
        # until: check, so a dispatch-bodied loop also leaves per-round
        # history. Validation (LoopStepType) already rejects this option
        # when the body itself commits, so no double-commit is possible here.
        if loop_config.commit_each_iteration:
            try:
                round_commit = round_commit_params(inner_steps, merged_params, iteration)
            except (CommitScopeUnknownError, UnmappedTemplateError) as exc:
                # A round whose scope is unknown commits nothing: guessing would stage
                # the wrong files. The failure ends the loop below.
                commit_result = ActionResult(
                    success=False, action_type="commit", outputs={}, error=str(exc)
                )
            else:
                commit_ctx = ActionContext(
                    pipeline_name=pipeline_name,
                    run_id=run_id,
                    params=round_commit,
                    step_name=step.name,
                    step_index=step_index,
                    prior_outputs=running_prior,
                    resolver=resolver,
                    cf_client=cf_client,
                    cwd=cwd,
                    sdk_session=sdk_session,
                    usage_capture=capture_of(services),
                    recipe_sink=sink_of(services),
                    outcome_store=outcome_store_of(services),
                    step_outputs=visible_step_outputs,
                    iteration=iteration,
                )
                commit_result = await execute_stamped(
                    get_action_fn("commit"), commit_ctx, ActionType.COMMIT
                )
            iteration_action_results.append(commit_result)
            if ledger is not None:
                # The round's dispatch agent may have committed too: claim all of it.
                await asyncio.to_thread(claim_actions, ledger, iteration_action_results, cwd)
            # Same key scheme as the inner-step loop above; len(inner_steps)
            # is one past the last real inner_step_index, so it can't collide.
            commit_key = f"{len(inner_steps)}-{commit_result.action_type}-0"
            running_prior.pop(commit_key, None)
            running_prior[commit_key] = commit_result
            _report_round(observer, step.name, iteration, iteration_action_results)
            # A failed round commit ends the loop: continuing would let the next
            # round revise on top of, and later commit, this round's uncommitted edit.
            if not commit_result.success:
                _logger.error(
                    "loop %s round %d commit failed: %s; ending the loop",
                    step.name,
                    iteration,
                    commit_result.error,
                )
                return StepResult(
                    step_name=step.name,
                    step_type=step.step_type,
                    status=_loop_failure_status(loop_config),
                    action_results=iteration_action_results,
                    prior_rounds=list(earlier_rounds),
                    iteration=iteration,
                    error=f"loop {step.name} round {iteration} commit failed: {commit_result.error}",
                )
        else:
            _report_round(observer, step.name, iteration, iteration_action_results)

        earlier_review, later_review = later_review, latest_review(iteration_action_results)

        # Evaluate until condition after all inner steps complete
        if loop_config.until is not None:
            if evaluate_condition(loop_config.until, iteration_action_results):
                return StepResult(
                    step_name=step.name,
                    step_type=step.step_type,
                    status=ExecutionStatus.COMPLETED,
                    action_results=iteration_action_results,
                    prior_rounds=list(earlier_rounds),
                    iteration=iteration,
                )
        else:
            # No until condition — complete after first full iteration
            return StepResult(
                step_name=step.name,
                step_type=step.step_type,
                status=ExecutionStatus.COMPLETED,
                action_results=iteration_action_results,
                prior_rounds=list(earlier_rounds),
                iteration=iteration,
            )

    # Max iterations exhausted. A parent conflict is asked about before ``accept_if``.
    if loop_config.on_parent_conflict is not None:
        reviews = list(running_prior.values())
        if pause := check_parent_conflict(reviews, Path(cwd), loop_config.max, earlier=earlier_review):
            return _parent_conflict_result(
                step=step,
                pause=pause,
                iteration=loop_config.max,
                action_results=iteration_action_results,
                prior_rounds=earlier_rounds,
                exhausted=True,
            )
    if stalled := await _not_converging_result(
        step=step,
        loop_config=loop_config,
        reviews=(earlier_review, later_review),
        max_lines=max_lines,
        cwd=cwd,
        iteration=loop_config.max,
        action_results=iteration_action_results,
        prior_rounds=earlier_rounds,
        exhausted=True,
    ):
        return stalled
    return _loop_exhaust_result(
        step=step,
        loop_config=loop_config,
        action_results=iteration_action_results,
        prior_rounds=earlier_rounds,
    )


async def evaluate_each_source(
    source: str, params: dict[str, object], cf_client: Any, *, cwd: str
) -> tuple[list[str], list[dict[str, object]]]:
    """Resolve an ``each`` source's placeholders, parse it, and run it.

    Returns the parsed source arguments and the items. Shared by execution and
    ``sq run --dry-run``, so a preview selects exactly what a run would.
    """
    namespace, function, args = parse_source(_resolve_str(source, params))
    items = await SOURCE_REGISTRY[(namespace, function)](args, cf_client, params, cwd=cwd)
    return args, items


async def explain_empty_source(source: str, params: dict[str, object], cf_client: Any) -> str | None:
    """What an ``each`` source that selected nothing was looking at, when it can say.

    Shared by execution and ``sq run --dry-run``, like ``evaluate_each_source``.
    """
    namespace, _, args = parse_source(_resolve_str(source, params))
    # Off-thread: a plan source asks cf, which is a subprocess.
    return await asyncio.to_thread(explain_no_items, namespace, args, cf_client)


async def _write_each_report(report: BatchReport, runs_dir: Path | None, *, final: bool = True) -> None:
    """Write the batch report after every item and on every exit (D9; slice 197 D7)."""
    from squadron.pipeline.state import StateManager

    # Off-thread: mkdir, YAML dump and file write are blocking I/O.
    report_path = await asyncio.to_thread(
        lambda: report.write(StateManager(runs_dir=runs_dir).runs_dir)
    )
    if final:
        _logger.info("%s; report: %s", report.summary_line(), report_path)


async def _finish_each_report(
    report: BatchReport,
    runs_dir: Path | None,
    step_name: str,
    in_flight: tuple[int, dict[str, object]] | None,
    halt: GitEnvironmentError | None,
    items: list[dict[str, object]],
    item_rerun: ItemRerun | None,
) -> None:
    """Record a halted item, then write the report.

    ``in_flight`` is set only while an exception is ending the run. On that path a
    failed write is logged rather than raised, so the halting fault is the one that
    propagates. A git ``halt`` also records every unreached item as ``not_run``, so
    the report names every item still owed (slice 197 D7).
    """
    if in_flight is None:
        await _write_each_report(report, runs_dir)
        return
    position, item = in_flight
    reason = str(halt) if halt is not None else "run halted before this item finished"
    _warn_item_flagged(step_name, item, reason)
    _add_record(
        report,
        BatchItemRecord.from_item(item, position, [], reason, flag_kind=FlagKind.STEP_FAILED),
        item_rerun,
    )
    if halt is not None:
        unreached = enumerate(items[position + 1 :], start=position + 1)
        report.records.extend(BatchItemRecord.not_run(i, pos, reason) for pos, i in unreached)
    try:
        await _write_each_report(report, runs_dir)
    except OSError:
        # Raising here would replace the exception already ending the run.
        _logger.exception("cannot write the batch report for halted step %s", step_name)


def _resume_report(
    step: Any, start_from: str | None, run_id: str, runs_dir: Path | None
) -> BatchReport | None:
    """The report *step* left before its run stopped, when the run resumes into it (#195).

    Only the step a resume starts at reads one, so an ``each`` step run fresh never
    inherits records. An unreadable report raises: rerunning items that already
    finished (and merged) is worse than stopping.
    """
    if step.name != start_from or step.step_type != StepTypeName.EACH:
        return None
    from squadron.pipeline.state import StateManager  # state imports this module

    path = report_json_path(StateManager(runs_dir=runs_dir).runs_dir, run_id, step.name)
    if not path.exists():
        return None
    return BatchReport.load(path)


def _finished_records(report: BatchReport | None) -> dict[str, BatchItemRecord]:
    """*report*'s passed and accepted records by index; flagged and not-run items rerun."""
    if report is None:
        return {}
    done = (ItemOutcome.PASSED, ItemOutcome.ACCEPTED)
    return {r.index: r for r in report.records if r.outcome in done}


def _add_record(report: BatchReport, record: BatchItemRecord, item_rerun: ItemRerun | None) -> None:
    """Append *record*, or on an item resume put it in place of the item's old one."""
    if item_rerun is None:
        report.records.append(record)
    else:
        item_rerun.replace(record)


async def _execute_each_step(
    *,
    step: Any,
    resolved_config: dict[str, object],
    step_index: int,
    merged_params: dict[str, object],
    prior_outputs: dict[str, ActionResult],
    step_outputs: dict[str, ActionResult] | None = None,
    pipeline_name: str,
    run_id: str,
    cwd: str,
    resolver: Any,
    cf_client: Any,
    sdk_session: SDKExecutionSession | None = None,
    services: RunServices | None = None,
    get_step_type_fn: Any,
    get_action_fn: Any,
    runs_dir: Path | None = None,
    item_rerun: ItemRerun | None = None,
    resume_report: BatchReport | None = None,
    observer: RunObserver | None = None,
) -> StepResult:
    """Execute an `each` collection step; on an item resume, only that item (197 D8).

    With *resume_report* (a run resuming into this step), items it records as passed
    or accepted keep their records and do not run again (#195).
    """
    as_name = str(resolved_config.get("as", ""))
    if item_rerun is not None:
        items, report = [item_rerun.item], item_rerun.report
    else:
        source = str(resolved_config.get("source", ""))
        args, items = await evaluate_each_source(source, merged_params, cf_client, cwd=cwd)
        report = BatchReport(pipeline_name, run_id, step.name, plan=args[0] if args else None)
        if not items:
            report.empty_because = await explain_empty_source(source, merged_params, cf_client)
            _logger.warning(
                "%s %s: %s selected no items (%s)",
                pipeline_name,
                step.name,
                source,
                report.empty_because or "the source gave no reason",
            )

    inner_steps = _unpack_body(resolved_config)
    policy = ItemFailurePolicy(resolved_config.get("on_item_failure", ItemFailurePolicy.STOP))
    all_action_results: list[ActionResult] = []
    status = ExecutionStatus.COMPLETED

    # The item running when an exception ends the whole run (a halting git fault, a lost
    # session). The report is written in the ``finally``, so such a run still leaves one.
    in_flight: tuple[int, dict[str, object]] | None = None
    # Indices of every item flagged so far this run, whatever flagged it (D10): a later
    # item that depends on one of them is flagged without running, so a failure
    # propagates down the plan in run order.
    flagged: set[int] = set()
    halt: GitEnvironmentError | None = None
    # An item rerun names its one item; its report already holds the rest.
    finished = _finished_records(resume_report) if item_rerun is None else {}
    try:
        for position, item in enumerate(items):
            done = finished.get(item_record_index(item, position))
            if done is not None:
                report.records.append(done)
                continue
            in_flight = (position, item)
            if observer is not None:
                observer.item_started(step.name, _active_item(item, position, len(items)))
            item_results: list[StepResult] = []
            failed_step: str | None = None
            # A pre-flagged item is a failed precondition, not an execution
            # failure: flagged under both policies, body never run (D5).
            reason, kind = _pre_flag(item, flagged)
            if reason is None:
                item_results = await _run_each_item(
                    inner_steps=inner_steps,
                    item_params={**merged_params, as_name: item},
                    step_index=step_index,
                    prior_outputs=prior_outputs,
                    step_outputs=step_outputs,
                    pipeline_name=pipeline_name,
                    run_id=run_id,
                    cwd=cwd,
                    resolver=resolver,
                    cf_client=cf_client,
                    sdk_session=sdk_session,
                    services=services,
                    get_step_type_fn=get_step_type_fn,
                    get_action_fn=get_action_fn,
                    runs_dir=runs_dir,
                )
                for inner_result in item_results:
                    all_action_results.extend(inner_result.action_results)
                reason, status = _item_outcome(item_results, policy)
                if reason is not None:
                    kind, failed_step = _flag_kind(item_results[-1]), item_results[-1].step_name
            if reason is not None:
                _warn_item_flagged(step.name, item, reason)
                if str(item.get("index", "")).isdigit():
                    flagged.add(int(str(item["index"])))
            _add_record(
                report,
                BatchItemRecord.from_item(
                    item, position, item_results, reason, flag_kind=kind, failed_step=failed_step
                ),
                item_rerun,
            )
            in_flight = None
            if status is not ExecutionStatus.COMPLETED:
                break
            # A batch killed outright still leaves a report of every finished item.
            await _write_each_report(report, runs_dir, final=False)
    except GitEnvironmentError as exc:
        halt = exc
        raise
    finally:
        await _finish_each_report(report, runs_dir, step.name, in_flight, halt, items, item_rerun)
    if status is ExecutionStatus.COMPLETED and item_rerun is None and items:
        _reset_cf_slice(cf_client, items[0], step.name)
    return StepResult(
        step_name=step.name,
        step_type=step.step_type,
        status=status,
        action_results=all_action_results,
        batch_report=report,
    )


def _reset_cf_slice(cf_client: Any, first_item: dict[str, object], step_name: str) -> None:
    """Point cf back at the first slice the source yielded (#206).

    Only after a completed step: a paused or failed item may resume past its own
    set-slice step, so moving cf then would point the resume at the wrong slice.
    """
    slice_id = str(first_item.get("index", ""))
    if not slice_id:
        return
    try:
        cf_client.set_slice(slice_id)
    except (ContextForgeError, ContextForgeNotAvailable) as exc:
        # The batch's work is done and recorded; a failed convenience reset must not
        # fail the run. WARNING so the stale cf slice is visible.
        _logger.warning("each %s: could not reset cf slice to %s: %s", step_name, slice_id, exc)


def _active_item(item: dict[str, object], position: int, total: int) -> ActiveItem:
    """The observer's view of *item*: its place in the list and its own index (174 D2)."""
    # Deferred: state imports this module at load time.
    from squadron.pipeline.state import ActiveItem

    index = item.get("index")
    return ActiveItem(position=position, total=total, index=None if index is None else str(index))


def _pre_flag(item: dict[str, object], flagged: set[int]) -> tuple[str | None, FlagKind | None]:
    """Why *item* must not run, and its flag kind: the source's flag, else a flagged
    dependency (slice 197 D7). The kind is set here, never parsed from the reason."""
    if item.get(FLAG_REASON_KEY):
        kind = FlagKind(str(item.get(FLAG_KIND_KEY, FlagKind.NOT_READY)))
        return str(item[FLAG_REASON_KEY]), kind
    reason = _dependency_flag_reason(item, flagged)
    return reason, FlagKind.DEPENDENCY if reason is not None else None


def _flag_kind(final: StepResult) -> FlagKind:
    """The flag kind of an item whose body ended on *final*, FAILED or PAUSED (197 D7)."""
    failed = first_failure(final.action_results)
    branch_failure = (
        failed.outputs.get(FAILURE_OUTPUT)
        if failed is not None and failed.action_type == ActionType.BRANCH
        else None
    )
    # Checked before PAUSED: an unfinished-tasks merge refusal pauses the run, but the
    # item still failed its step, as it did before it paused (D6).
    if branch_failure == BranchFailure.UNFINISHED_TASKS:
        return FlagKind.STEP_FAILED
    if final.status is ExecutionStatus.PAUSED:
        return FlagKind.PAUSED
    # Checked before exhausted: no accept covers failed checks (slice 204 D7).
    if is_failed_checks(failed):
        return FlagKind.STEP_FAILED
    if final.exhausted:
        return FlagKind.REVIEW_UNRESOLVED
    if branch_failure == BranchFailure.CONFLICT:
        return FlagKind.BRANCH_CONFLICT
    return FlagKind.STEP_FAILED


def _dependency_flag_reason(item: dict[str, object], flagged: set[int]) -> str | None:
    """Why an item must not run because items it depends on were flagged (D10).

    Only dependencies flagged earlier in this run count. A dependency outside the run, a
    completed one, or one that comes later in the run flags nothing.
    """
    raw = item.get("dependencies")
    if not isinstance(raw, list):
        return None
    flagged_dependencies = [d for d in cast(list[object], raw) if isinstance(d, int) and d in flagged]
    if not flagged_dependencies:
        return None
    return "; ".join(f"dependency {d} flagged" for d in flagged_dependencies)


def _item_outcome(
    item_results: list[StepResult], policy: ItemFailurePolicy
) -> tuple[str | None, ExecutionStatus]:
    """An item's flag reason (None when it succeeded) and the ``each`` step's
    status after it. PAUSED stops the run under both policies — resume
    depends on it; FAILED stops it only under STOP (D5)."""
    final = item_results[-1] if item_results else None
    if final is None or final.status not in (ExecutionStatus.FAILED, ExecutionStatus.PAUSED):
        return None, ExecutionStatus.COMPLETED
    if final.status is ExecutionStatus.PAUSED:
        # A step waiting on an answer or a reset says why in its error (#406).
        why = f": {final.error}" if final.error else ""
        return f"paused at step {final.step_name}{why}", ExecutionStatus.PAUSED
    # A crossed cost cap ends the run under either policy: continuing would keep spending.
    stop = policy is ItemFailurePolicy.STOP or _crossed_cost_cap(final)
    return _item_failure_reason(final), ExecutionStatus.FAILED if stop else ExecutionStatus.COMPLETED


def _crossed_cost_cap(failed: StepResult) -> bool:
    """Whether any failed action in the step was stopped by the cost cap (slice 947 D5)."""
    return any(
        not r.success and r.metadata.get(FAILURE_KIND_KEY) == FailureKind.COST_CAP.value
        for r in failed.action_results
    )


def _item_failure_reason(failed: StepResult) -> str:
    """Why an item's body failed: the step's error, else the first failed
    action's, else a generic line naming the step (D5)."""
    if failed.error:
        return failed.error
    action_error = next((r.error for r in failed.action_results if not r.success and r.error), None)
    return action_error or f"step {failed.step_name} failed"


def _warn_item_flagged(step_name: str, item: dict[str, object], reason: str) -> None:
    label = item.get("index", item.get("name", "?"))
    _logger.warning("each step %s: item %s FLAGGED: %s", step_name, label, reason)


async def _run_each_item(
    *,
    inner_steps: list[Any],
    item_params: dict[str, object],
    prior_outputs: dict[str, ActionResult],
    step_outputs: dict[str, ActionResult] | None,
    **route: Any,
) -> list[StepResult]:
    """Run one ``each`` item's body in its own scope (D4); stop at the first
    FAILED or PAUSED inner step.

    The item sees the run's outputs so far plus its own inner results, keyed
    as ``_execute_loop_body`` keys them. Nothing it produces reaches the
    run-wide dicts, so item N+1 never reads item N's review.
    """
    item_prior = dict(prior_outputs)
    item_step_outputs = dict(step_outputs) if step_outputs is not None else {}
    results: list[StepResult] = []
    for inner_step_index, inner_step in enumerate(inner_steps):
        inner_result = await _execute_step(
            step=inner_step,
            resolved_config=resolve_placeholders(inner_step.config, item_params),
            merged_params=item_params,
            prior_outputs=item_prior,
            step_outputs=item_step_outputs,
            **route,
        )
        results.append(inner_result)
        for action_index, result in enumerate(inner_result.action_results):
            item_prior[f"{inner_step_index}-{result.action_type}-{action_index}"] = result
        verdict_result = last_with_verdict(inner_result.action_results)
        if verdict_result is not None:
            item_step_outputs[inner_result.step_name] = verdict_result
        if inner_result.status in (ExecutionStatus.FAILED, ExecutionStatus.PAUSED):
            break
    return results


# ---------------------------------------------------------------------------
# Fan-out step executor
# ---------------------------------------------------------------------------


async def _execute_fan_out_step(
    *,
    step: Any,
    resolved_config: dict[str, object],
    step_index: int,
    merged_params: dict[str, object],
    prior_outputs: dict[str, ActionResult],
    step_outputs: dict[str, ActionResult] | None = None,
    pipeline_name: str,
    run_id: str,
    cwd: str,
    resolver: Any,
    cf_client: Any,
    sdk_session: SDKExecutionSession | None = None,
    services: RunServices | None = None,
    get_step_type_fn: Any,
    get_action_fn: Any,
    runs_dir: Path | None = None,
) -> StepResult:
    """Execute a ``fan_out`` step: dispatch N branches concurrently, then reduce.

    Guard: raises an explicit FAILED result when sdk_session is active, because
    concurrent branches would interleave messages on the stateful CLI process.
    """
    import asyncio

    from squadron.pipeline.intelligence.fan_in.reducers import get_reducer

    models_raw = resolved_config["models"]
    fan_in_name = str(resolved_config.get("fan_in", "collect"))
    inner_raw = resolved_config["inner"]

    # 1. Build model list — call resolver.resolve() once per branch, keep profile.
    try:
        if isinstance(models_raw, str) and models_raw.startswith(POOL_PREFIX):
            n = int(resolved_config.get("n", 1))  # type: ignore[arg-type]
            pool_ref = models_raw  # e.g. "pool:review"
            branch_models: list[tuple[str, str | None]] = [resolver.resolve(pool_ref) for _ in range(n)]
        else:
            branch_models = [resolver.resolve(str(m)) for m in models_raw]  # type: ignore[union-attr]
    except Exception as exc:
        # Broad by design: an invalid branch-model spec (bad alias, unknown
        # pool) must become a reported FAILED step rather than crash the
        # run, and the raisable set from resolver.resolve() is open-ended
        # across ModelResolutionError / ModelPoolNotImplemented /
        # PoolNotFoundError. logger.exception preserves the traceback so a
        # genuine programming error inside this block is still diagnosable.
        _logger.exception("fan_out step '%s': branch model resolution failed", step.name)
        return StepResult(
            step_name=step.name,
            step_type=step.step_type,
            status=ExecutionStatus.FAILED,
            action_results=[],
            error=str(exc),
        )

    # 2. Parse inner step (single-key dict format).
    from typing import cast

    inner_list: list[dict[str, object]] = [cast(dict[str, object], inner_raw)]
    inner_steps = unpack_inner_steps(inner_list)
    if not inner_steps:
        raise ValueError(f"fan_out step '{step.name}': invalid inner step")
    inner_step = inner_steps[0]

    # 3. Build branch coroutines.
    async def _run_branch(idx: int, model_id: str, profile: str | None) -> StepResult:
        branch_params: dict[str, object] = {
            **merged_params,
            "_fan_out_branch_index": idx,
            "_fan_out_model": model_id,
            "model": model_id,
        }
        if profile is not None:
            branch_params["profile"] = profile
        inner_resolved = resolve_placeholders(inner_step.config, branch_params)
        return await _execute_step_once(
            step=inner_step,
            resolved_config=inner_resolved,
            step_index=step_index,
            merged_params=branch_params,
            prior_outputs=prior_outputs,
            step_outputs=step_outputs,
            pipeline_name=pipeline_name,
            run_id=run_id,
            cwd=cwd,
            resolver=resolver,
            cf_client=cf_client,
            sdk_session=None,  # never propagate session into branches
            services=services,
            get_step_type_fn=get_step_type_fn,
            get_action_fn=get_action_fn,
            runs_dir=runs_dir,
        )

    # 4. Gather branches — return_exceptions=False for fast-fail on exception.
    try:
        branch_results: list[StepResult] = list(
            await asyncio.gather(*(_run_branch(i, m, p) for i, (m, p) in enumerate(branch_models)))
        )
    except Exception as exc:  # noqa: BLE001
        # Broad by design: each branch runs a full step execution (dispatch,
        # actions, etc.), so the raisable set here is whatever any branch's
        # step execution can raise — open-ended. A branch failure must
        # become a reported FAILED step, not crash the whole run. Logged so
        # a genuine programming error surfaced this way is still diagnosable.
        _logger.exception("fan_out step '%s': a branch raised during gather", step.name)
        return StepResult(
            step_name=step.name,
            step_type=step.step_type,
            status=ExecutionStatus.FAILED,
            action_results=[],
            error=str(exc),
        )

    # 5. Fail fast if any branch returned FAILED.
    failed = [r for r in branch_results if r.status == ExecutionStatus.FAILED]
    if failed:
        error_msgs = "; ".join(_item_failure_reason(r) for r in failed)
        return StepResult(
            step_name=step.name,
            step_type=step.step_type,
            status=ExecutionStatus.FAILED,
            action_results=[],
            error=error_msgs,
        )

    # 6. Reduce.
    reducer = get_reducer(fan_in_name)
    action_result = reducer.reduce(branch_results, resolved_config)

    return StepResult(
        step_name=step.name,
        step_type=step.step_type,
        status=ExecutionStatus.COMPLETED,
        action_results=[action_result],
    )
