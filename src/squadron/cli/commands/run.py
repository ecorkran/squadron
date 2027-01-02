"""run command — execute, inspect, and manage pipeline runs."""

from __future__ import annotations

import asyncio
import logging
import math
import os
import socket
import sys
from collections.abc import Coroutine
from contextlib import AbstractAsyncContextManager, ExitStack, nullcontext
from datetime import UTC, datetime
from functools import partial
from pathlib import Path
from typing import TYPE_CHECKING, Any, NoReturn, TextIO

import typer
import yaml
from pydantic import ValidationError
from rich import print as rprint
from rich.markup import escape
from rich.table import Table

from squadron.cli.current_context import command_context

if TYPE_CHECKING:
    from squadron.pipeline.intelligence.pools.backend import PoolBackend

from squadron.cli.background.start_failure import StartFailure, printed_failure
from squadron.cli.background.start_hook import (
    StartHook,
    current_start_hook,
    report_start_failure,
    reports_start_failure,
)
from squadron.cli.commands.param_parsing import param_pairs
from squadron.cli.commands.run_background import run_in_background
from squadron.cli.commands.run_background_checks import (
    NEW_FLAG,
    check_credentials,
    check_from_step,
    check_no_paused_run,
    check_terminal_not_needed,
)
from squadron.cli.commands.run_directory import enter_run_directory
from squadron.cli.commands.run_dry_run import render_steps
from squadron.cli.commands.run_item import (
    USAGE_EXIT,
    check_item_flags,
    handle_flagged_resume,
    handle_item_resume,
)
from squadron.cli.commands.run_producer_only import (
    apply_producer_only,
    check_code_branch,
    check_producer_only_flags,
    dry_run_line,
    print_stop_line,
    producer_only_record,
)
from squadron.cli.commands.run_until import apply_until, check_until_flags
from squadron.cli.run_recovery import print_recovery
from squadron.cli.run_views import render_run_status, status_color
from squadron.events import EventType, bootstrap_event_actions
from squadron.events.contexts import PostActionContext
from squadron.events.discovery import PluginLoadError
from squadron.events.dispatcher import OutcomeErrorKind, run_event
from squadron.events.manifest import ManifestError
from squadron.integrations.context_forge import (
    ContextForgeClient,
    ContextForgeError,
    ContextForgeNotAvailable,
)
from squadron.models.aliases import EffortRefusedError
from squadron.pipeline.actions import ActionType
from squadron.pipeline.batch_report import BatchReport, ItemDecision, ItemRerun
from squadron.pipeline.branch_ops import BRANCH_OUTPUT, MERGED_OUTPUT, TARGET_OUTPUT
from squadron.pipeline.classification import (
    ClassificationError,
    MissingCredentialError,
    PipelineClassification,
    PipelineShape,
    PoolClassificationPolicy,
    StepClass,
    has_profile_param,
)
from squadron.pipeline.control_params import (
    ACCEPT_DECISION,
    OVERRIDE_INSTRUCTIONS,
    PARENT_CONFLICT_RULING,
    RUN_IO_DIR,
    RUN_MAX_COST,
    model_param,
    reserved_param_error,
)
from squadron.pipeline.convergence import read_document_max_lines
from squadron.pipeline.effort_check import effort_refusals
from squadron.pipeline.executor import (
    ExecutionStatus,
    LazySessionConnectError,
    PipelineResult,
    execute_pipeline,
    resolve_placeholders,
)
from squadron.pipeline.git_ops import GitEnvironmentError
from squadron.pipeline.head_stamp import record_first_head
from squadron.pipeline.intelligence.pools.backend import DefaultPoolBackend
from squadron.pipeline.intelligence.pools.models import PoolNotFoundError
from squadron.pipeline.loader import (
    PipelineInvalidError,
    load_pipeline,
    pipeline_file_path,
    pipeline_identity,
    validate_pipeline,
)
from squadron.pipeline.loop_config import NOT_CONVERGING_KEY
from squadron.pipeline.models import REQUIRED_PARAM, ActionResult, PipelineDefinition, StepConfig
from squadron.pipeline.owned_record import RunOwner
from squadron.pipeline.pause_hook import command_takes_pause, start_pause_command
from squadron.pipeline.producer_only import ProducerOnlyError, narrow_for_params
from squadron.pipeline.prompt_renderer import (
    CompletionResult,
    PromptOnlyUnsupportedError,
    StepInstructions,
    render_step_instructions,
)
from squadron.pipeline.resolver import ModelPoolNotImplemented, ModelResolutionError, ModelResolver
from squadron.pipeline.resume_command import resume_command
from squadron.pipeline.run_claim import RunLiveError, live_run_text
from squadron.pipeline.run_heartbeat import RunHeartbeat, heartbeat_interval_s
from squadron.pipeline.run_holder import lock_holder, run_holder
from squadron.pipeline.run_liveness import is_live
from squadron.pipeline.run_lock import (
    GitMissingError,
    RunLockError,
    RunLockHeldError,
    pipeline_mutates,
    project_run_lock,
)
from squadron.pipeline.run_project import project_root_to_record
from squadron.pipeline.run_resume import narrow_for_run
from squadron.pipeline.run_session import classify_for_run, pipeline_session, run_resolver
from squadron.pipeline.run_spend import SpendTally, read_cost_cap, remaining_budget
from squadron.pipeline.start_failure_kind import StartFailureKind
from squadron.pipeline.state import (
    STATE_READ_ERRORS,
    ExecutionMode,
    ProducerOnlyRecord,
    RunState,
    SchemaVersionError,
    StateManager,
    check_run_id,
)
from squadron.pipeline.step_effort import EFFORT_KEY
from squadron.pipeline.steps import StepTypeName
from squadron.pipeline.steps.dispatch import step_artifact_kind
from squadron.pipeline.steps.utils import any_step_needs_context_forge
from squadron.pipeline.until import UNTIL_FLAG, UntilError, narrow_until_for_params
from squadron.review.git_utils import checkout_root

_logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Internal helpers
# ---------------------------------------------------------------------------


# How a pipeline file that is there can fail to load.
_LOAD_ERRORS = (ValidationError, yaml.YAMLError, OSError, UnicodeDecodeError)


class MissingTargetError(typer.BadParameter):
    """The pipeline has a required param and no target was given."""


def _resolve_target(
    definition: PipelineDefinition,
    target: str | None,
) -> tuple[str, str] | None:
    """Map the positional *target* to the pipeline's first required param.

    Returns ``(param_name, target)`` if a required param exists, or ``None``
    if the pipeline has no required params.  Raises ``MissingTargetError``
    when the pipeline requires a target but none was supplied.
    """
    for name, default in definition.params.items():
        if default == REQUIRED_PARAM:
            if target is None:
                raise MissingTargetError(f"Pipeline '{definition.name}' requires a '{name}' argument.")
            return (name, target)
    return None


def _check_max_cost(value: float | None) -> float | None:
    """Reject a non-positive or non-finite ``--max-cost`` before anything runs (#241)."""
    if value is not None and (not math.isfinite(value) or value <= 0):
        raise typer.BadParameter(f"must be a positive number of dollars, got {value}")
    return value


def _check_io_dir(value: Path | None) -> Path | None:
    """``--io-dir`` must name an existing directory by absolute path (#292)."""
    if value is None:
        return None
    if not value.is_absolute():
        raise typer.BadParameter(f"must be an absolute path, got {value}")
    if not value.is_dir():
        raise typer.BadParameter(f"is not an existing directory: {value}")
    return value


def _set_run_options(params: dict[str, object], max_cost: float | None, io_dir: Path | None) -> None:
    """Record ``--max-cost`` and ``--io-dir`` in the run's params.

    The executor and its actions read them there, and a resume keeps them; a resume's
    own flag replaces the stored value.
    """
    if max_cost is not None:
        params[RUN_MAX_COST] = max_cost
    if io_dir is not None:
        params[RUN_IO_DIR] = str(io_dir)


def _apply_param_overrides(params: dict[str, object], param_list: list[str] | None) -> None:
    """Apply ``--param key=value`` entries to *params* in place (they override defaults)."""
    for key, value in param_pairs(param_list):
        if (reserved := reserved_param_error(key)) is not None:
            raise typer.BadParameter(reserved)
        params[key] = value


def _assemble_params(
    definition: PipelineDefinition,
    target: str | None,
    model: str | None,
    param_list: list[str] | None,
) -> dict[str, object]:
    """Build the runtime params dict from CLI inputs.

    - Starts with default parameters from the pipeline definition.
    - Binds the positional *target* to the first required pipeline param.
    - Parses ``--param key=value`` entries from *param_list* (overrides defaults).
    - Records *model* for state-file resume fidelity (not for model resolution).
    """
    # Start with pipeline defaults, excluding "required" markers
    params: dict[str, object] = {
        key: value for key, value in definition.params.items() if value != REQUIRED_PARAM
    }

    binding = _resolve_target(definition, target)
    if binding is not None:
        params[binding[0]] = binding[1]

    _apply_param_overrides(params, param_list)

    if model is not None:
        params["model"] = model

    return params


def _resolve_execution_mode(prompt_only: bool) -> ExecutionMode:
    """Determine pipeline execution mode from flags and environment.

    SDK mode also runs inside a Claude Code session: the agent SDK starts its
    own CLI subprocess, so there is no session nesting to refuse (issue #144).

    Returns:
        ``ExecutionMode.PROMPT_ONLY`` when ``--prompt-only`` is set, otherwise
        ``ExecutionMode.SDK``.
    """
    if prompt_only:
        return ExecutionMode.PROMPT_ONLY
    return ExecutionMode.SDK


def _normalize_pipeline_arg(pipeline_arg: str) -> str:
    """A pipeline name is case-insensitive; a file path is not, so it is left as typed."""
    return pipeline_arg if pipeline_file_path(pipeline_arg) is not None else pipeline_arg.lower()


def _run_record_identity(pipeline_arg: str) -> tuple[str, str | None]:
    """The (name, absolute source path) a new run is recorded under (slice 940 D4).

    A file-path argument records the file's identity as the name and its
    absolute path; a pipeline name records itself and no path.
    """
    source_file = pipeline_file_path(pipeline_arg)
    if source_file is None:
        return pipeline_arg, None
    return pipeline_identity(source_file), str(source_file.resolve())


def _load_run_definition(state: RunState, *, file: TextIO) -> PipelineDefinition:
    """Reload the pipeline a recorded run belongs to, or exit 1 naming what failed.

    A path run reloads its recorded file; a missing file is an error, never a
    fallback to a same-named pipeline (slice 940 D4).
    """
    target = state.load_target
    try:
        # A producer-only or --until run keeps its cut on every resume path (424 D3, 428 D5).
        return narrow_for_run(load_pipeline(target), state.params)
    except (ProducerOnlyError, UntilError) as exc:
        kind = StartFailureKind.INVALID_PIPELINE
        message = f"the pipeline changed shape since the run started: {exc}"
    except FileNotFoundError:
        kind = StartFailureKind.UNKNOWN_PIPELINE
        message = f"Pipeline '{target}' not found."
    except _LOAD_ERRORS as exc:
        # An existing but unreadable or non-UTF-8 recorded path (940 D8).
        kind = StartFailureKind.INVALID_PIPELINE
        message = f"Pipeline '{target}' failed to load: {exc}"
    raise printed_failure(kind, message, file=file)


def _check_cf(cf_client: ContextForgeClient) -> None:
    """Verify that Context Forge is available before execution.

    Raises ``StartFailure`` (exit 1) after printing a clear message.
    """
    try:
        cf_client.get_project()
    except ContextForgeNotAvailable:
        rprint(
            "[red]Error: Context Forge (cf) is not installed or not on PATH.[/red]\n"
            "Install it with: [bold]npm install -g @context-forge/cli[/bold]\n"
            "Then run: [bold]sq install-commands[/bold]"
        )
        raise StartFailure(
            StartFailureKind.CF_MISSING,
            "Context Forge (cf) is not installed or not on PATH. "
            "Install it with: npm install -g @context-forge/cli",
        ) from None
    except ContextForgeError as exc:
        raise printed_failure(
            StartFailureKind.CF_FAILED, f"Context Forge pre-flight check failed — {exc}"
        ) from None


def _refuse_live_run(state: RunState) -> None:
    """Exit 1 when *state* is running under a live process; an orphaned run resumes (#195).

    ``claim`` applies the same rule, but only once the run has started; this check
    reports it before any work, without a traceback.
    """
    if state.owner is None or not is_live(state, now=datetime.now(UTC), hostname=socket.gethostname()):
        return
    raise _live_run_exit(state.run_id, state.owner)


def _live_run_exit(run_id: str, owner: RunOwner | None) -> StartFailure:
    """Print why *run_id* cannot be resumed now, and return the exit to raise."""
    holder = run_holder(run_id, owner)
    return printed_failure(
        StartFailureKind.RUN_LIVE,
        live_run_text(run_id, owner),
        holder=None if holder is None else holder.document(),
    )


def _refuse_effort_on_resume(param_list: list[str] | None) -> None:
    """A plain ``--resume`` reads no ``-p``; an effort dropped without a word is refused (958 D2)."""
    if any(key == EFFORT_KEY for key, _ in param_pairs(param_list)):
        raise printed_failure(
            StartFailureKind.INVALID_PARAMETER,
            f"-p {EFFORT_KEY} cannot be used with --resume: the run keeps the level it was "
            "started with.",
            file=sys.stderr,
        )


def _resume_params(
    state: RunState,
    definition: PipelineDefinition,
    resume_from: str,
    decision: ItemDecision | None,
    instructions: str | None,
    model: str | None = None,
) -> dict[str, object]:
    """The run's params plus a plain ``--resume``'s options (#246, ``--model``: #429).

    ``retry`` is the default resume. ``accept`` needs the run paused at a loop step, the
    only step it can accept; anything else is a usage error rather than a silent rerun.
    """
    params = state.resume_params(model)
    if instructions is not None:
        # An answer to a parent conflict rules that loop only, never every later dispatch.
        conflict = state.paused_on_parent_conflict(resume_from)
        params[PARENT_CONFLICT_RULING if conflict else OVERRIDE_INSTRUCTIONS] = instructions
    if decision is ItemDecision.ACCEPT:
        step = next(s for s in definition.steps if s.name == resume_from)
        if step.step_type != StepTypeName.LOOP:
            raise printed_failure(
                StartFailureKind.INVALID_PARAMETER,
                "--decision accept needs a run paused at a loop step; "
                f"'{resume_from}' is a {step.step_type} step.",
                USAGE_EXIT,
                file=sys.stderr,
            )
        params[ACCEPT_DECISION] = True
    return params


def _resume_question(state: RunState, model: str | None) -> str:
    """Offer to resume *state*, naming the model when an earlier resume chose it (#429)."""
    kept = state.resume_model if model is None else None
    on_model = f" on {kept}, the model of its last resume" if kept else ""
    return f"Found a paused run ({state.run_id}). Resume{on_model}?"


def _resolve_resume_iteration(state_mgr: StateManager, run_id: str, step_name: str) -> int:
    """Look up the round to resume *step_name* at (slice 915 Part B).

    Single source for both resume entry points (--resume and implicit
    paused-run detection) so neither carries its own copy of the lookup.
    """
    return state_mgr.resume_iteration_for(run_id, step_name)


async def _run_pipeline(
    pipeline_name: str,
    params: dict[str, object],
    model_override: str | None = None,
    runs_dir: Path | None = None,
    from_step: str | None = None,
    from_iteration: int = 0,
    sdk_session: object | None = None,
    run_id: str | None = None,
    execution_mode: ExecutionMode = ExecutionMode.SDK,
    _action_registry: dict[str, object] | None = None,
    pool_backend: PoolBackend | None = None,
    pool_policy: PoolClassificationPolicy = PoolClassificationPolicy.LAZY,
    item_rerun: ItemRerun | None = None,
    spend_tally: SpendTally | None = None,
    new_run_id: str | None = None,
    replay: bool = False,
    pause_hook: bool = False,
    start_hook: StartHook | None = None,
) -> PipelineResult:
    """Load, validate, and execute a pipeline end-to-end.

    This is the async core called from the sync ``run()`` Typer command via
    ``asyncio.run()``.  All dependency construction happens here so that
    integration tests can call this directly.

    When *run_id* is provided the existing state file is reused (resume path);
    ``init_run`` is skipped so no new state file is created.

    When *new_run_id* is provided a fresh run is created under that id (the replay
    runner picks its ids); an existing file for it raises ``FileExistsError``. It
    cannot be combined with *run_id*.

    *pause_hook* says that the caller starts the on-pause command when the run pauses;
    the pause is saved with the answer (slice 481 D6).

    *start_hook* reports the start of a background run. It lets the run be recorded or
    claimed, and a new run gets its id and its log from it (slice 482 D3).

    Raises ``FileNotFoundError`` when the pipeline cannot be found — the
    caller is responsible for printing the message and exiting.
    """
    if new_run_id is not None and run_id is not None:
        raise ValueError("new_run_id and run_id cannot both be given")
    definition = load_pipeline(pipeline_name)

    errors = validate_pipeline(definition, cwd=os.getcwd())
    if errors:
        raise PipelineInvalidError(pipeline_name, errors)
    selection = narrow_for_params(definition, params)
    if selection is not None:
        definition = selection.definition
    definition = narrow_until_for_params(definition, params)
    if any(step.config.get(NOT_CONVERGING_KEY) is not None for step in definition.steps):
        # Before the run is created or claimed: a bad limit leaves a paused run paused.
        read_document_max_lines(os.getcwd())

    cf_client = ContextForgeClient()
    # #288: a pipeline whose steps never call cf (e.g. prompt-only dispatches) runs from any
    # directory, not only inside a registered Context Forge project.
    if any_step_needs_context_forge(definition.steps):
        _check_cf(cf_client)

    state_mgr = StateManager(runs_dir=runs_dir)
    # SDK runs are owned and heartbeated (slice 174 D13); prompt-only runs stay unowned.
    sdk_run = execution_mode == ExecutionMode.SDK
    interval = heartbeat_interval_s() if sdk_run else None
    resuming = run_id is not None
    log_path = None if start_hook is None else start_hook.log_path
    if run_id is None:
        owner = RunOwner.current(interval) if interval is not None else None
        run_name, run_path = _run_record_identity(pipeline_name)
        record_first_head(params, os.getcwd())
        project_root = project_root_to_record(Path.cwd())
        if start_hook is not None:
            new_run_id = start_hook.run_id
            # Past this only local files are left: the launcher gives them a few seconds.
            await start_hook.ready()
        run_id = state_mgr.init_run(
            run_name,
            params,
            new_run_id,
            execution_mode=execution_mode,
            owner=owner,
            pipeline_path=run_path,
            replay=replay,
            working_directory=os.getcwd(),
            project_root=project_root,
            producer_only=None if selection is None else producer_only_record(selection),
            log_path=log_path,
        )
        _announce_run_id(run_id)

    _run_id = run_id  # capture for closure below
    if pool_backend is None:
        pool_backend = DefaultPoolBackend()
    resolver = ModelResolver(
        cli_override=model_override,
        pipeline_model=definition.model,
        pool_backend=pool_backend,
        on_pool_selection=lambda sel: state_mgr.log_pool_selection(_run_id, sel),
        profile_source=has_profile_param(params),
    )

    has_pause_command = partial(command_takes_pause, os.getcwd()) if pause_hook else None

    # A failed claim propagates before the try: the run was never ours to finalize.
    heartbeat: AbstractAsyncContextManager[object] = (
        RunHeartbeat(
            state_mgr,
            run_id,
            interval,
            claim=resuming,
            log_path=log_path,
            # The model of an item's rerun is for that item only.
            model=model_override if item_rerun is None else None,
        )
        if interval is not None
        else nullcontext()
    )
    if resuming and start_hook is not None:
        await start_hook.ready()
    async with heartbeat:
        if start_hook is not None:
            start_hook.started()
        try:
            result = await execute_pipeline(
                definition,
                params,
                resolver=resolver,
                cf_client=cf_client,
                run_id=run_id,
                start_from=from_step,
                start_from_iteration=from_iteration,
                sdk_session=sdk_session,  # type: ignore[arg-type]
                pool_policy=pool_policy,
                observer=state_mgr.observer(run_id, has_pause_command),
                runs_dir=runs_dir,
                item_rerun=item_rerun,
                spend_tally=spend_tally,
                _action_registry=_action_registry,
            )
        except BaseException as exc:
            # Finalize with a synthetic failed result on any unhandled exception
            failed = PipelineResult(
                pipeline_name=pipeline_name,
                status=ExecutionStatus.FAILED,
                step_results=[],
                error="Interrupted or unhandled exception",
            )
            halt_message = str(exc) if isinstance(exc, GitEnvironmentError) else None
            state_mgr.finalize(run_id, failed, halt_message=halt_message)
            if isinstance(exc, LazySessionConnectError):
                exc.run_id = run_id
            raise

    state_mgr.finalize(run_id, result)
    return result


async def _run_pipeline_sdk(
    pipeline_name: str,
    params: dict[str, object],
    model_override: str | None = None,
    runs_dir: Path | None = None,
    from_step: str | None = None,
    from_iteration: int = 0,
    run_id: str | None = None,
    strict: bool = False,
    item_rerun: ItemRerun | None = None,
    spend_tally: SpendTally | None = None,
    new_run_id: str | None = None,
    replay: bool = False,
    pause_hook: bool = False,
    start_hook: StartHook | None = None,
) -> PipelineResult:
    """Create an SDK session if needed, run the pipeline, and disconnect on exit.

    Classifies the pipeline before session construction; only pipelines whose
    steps require a persistent Claude session will construct and connect an
    ``SDKExecutionSession``.  Non-SDK pipelines pass ``sdk_session=None`` to
    ``execute_pipeline``.

    When *run_id* is provided the existing run state is reused (resume path).

    When *strict* is True (or the pipeline YAML has ``auth_policy: strict``),
    POOL_UNCERTAIN steps are treated as SDK-required and a session is connected
    at startup.  The default LAZY behaviour skips upfront connection for
    uncertain steps and relies on the mid-run hook instead.

    Raises typer.Exit(1) when pipeline classification fails.  The session is
    disconnected in a ``finally`` block so cleanup happens on success, failure,
    checkpoint pause, and keyboard interrupt.
    """
    _resolve_execution_mode(prompt_only=False)

    # Validate before classification — fail fast on bad YAML
    definition = load_pipeline(pipeline_name)
    errors = validate_pipeline(definition, cwd=os.getcwd())
    if errors:
        raise PipelineInvalidError(pipeline_name, errors)
    definition = narrow_for_run(definition, params)

    try:
        classification = classify_for_run(
            definition, model_override=model_override, params=params, strict=strict, cwd=os.getcwd()
        )
    except ClassificationError as exc:
        no_key = isinstance(exc, MissingCredentialError)
        raise printed_failure(
            StartFailureKind.MISSING_CREDENTIAL if no_key else StartFailureKind.CLASSIFICATION_FAILED,
            f"Pipeline classification failed — {exc}",
        ) from None
    if start_hook is not None:
        check_from_step(definition, from_step)
        check_credentials(classification, definition, from_step)

    # The authoritative resolver built inside _run_pipeline shares this backend
    # with the executor; classification used its own (it never calls select()).
    pool_backend = DefaultPoolBackend()

    _logger.info(
        "pipeline '%s' shape: %s (%d classified steps)",
        pipeline_name,
        classification.shape,
        len(classification.steps),
    )
    for step in classification.steps:
        _logger.debug(
            "  step '%s' [%s]: %s (alias '%s' → profile '%s')",
            step.step_name,
            step.action_type,
            step.classification,
            step.resolved_alias,
            step.profile,
        )

    # The SDK stops a dispatch that crosses the run's cap (slice 424 D9). Only earlier runs
    # of the same command (--flagged) can have spent any of it here. A mistyped cap fails here.
    cap = read_cost_cap(
        os.getcwd(), run_override=params.get(RUN_MAX_COST), pipeline_cap=definition.max_cost_usd
    )
    budget = remaining_budget(cap, 0.0 if spend_tally is None else spend_tally.known_usd)
    async with pipeline_session(classification, max_budget_usd=budget) as session:
        try:
            result = await _run_pipeline(
                pipeline_name,
                params,
                model_override=model_override,
                runs_dir=runs_dir,
                from_step=from_step,
                from_iteration=from_iteration,
                sdk_session=session,
                run_id=run_id,
                execution_mode=ExecutionMode.SDK,
                pool_backend=pool_backend,
                pool_policy=classification.policy,
                item_rerun=item_rerun,
                spend_tally=spend_tally,
                new_run_id=new_run_id,
                replay=replay,
                pause_hook=pause_hook,
                start_hook=start_hook,
            )
        except RunLiveError as exc:
            # Another resume claimed the run since it was checked; it was never ours (482 D8).
            raise _live_run_exit(exc.run_id, exc.owner) from None
        except LazySessionConnectError as exc:
            # State is already saved by _run_pipeline's BaseException handler.
            # Surface a user-friendly error pointing to --strict.
            rprint(
                f"[red]Error: Claude auth required — connection failed mid-run"
                f" at step '{escape(str(exc.step_name))}'.[/red]"
            )
            if exc.run_id is not None:
                resume = escape(resume_command(exc.run_id))
                rprint(f"Run state saved. Resume with: {resume}")
            raise typer.Exit(1) from exc
        except GitEnvironmentError as exc:
            if item_rerun is not None:
                raise  # item resume reports it as HALTED (slice 197 D8)
            # A git fault that every later item would hit too (wrong branch, dirty tree,
            # unknown state) ends the run. State is saved; the operator fixes the checkout.
            _logger.error("pipeline '%s' halted by a git environment fault: %s", pipeline_name, exc)
            rprint(f"[red]Error: {escape(str(exc))}[/red]")
            raise typer.Exit(1) from exc

    return result


# ---------------------------------------------------------------------------
# Explain helpers
# ---------------------------------------------------------------------------

_SHAPE_LABELS: dict[PipelineShape, str] = {
    PipelineShape.CLAUDE_REQUIRED_PERSISTENT: "Claude-required (persistent)",
    PipelineShape.CLAUDE_REQUIRED_ONE_SHOT: "Claude-required (one-shot only)",
    PipelineShape.CLAUDE_FREE: "Claude-free",
}

_STEP_CLASS_COLORS: dict[StepClass, str] = {
    StepClass.SDK_REQUIRED: "yellow",
    StepClass.NON_SDK: "green",
    StepClass.POOL_UNCERTAIN: "magenta",
}


def _render_explain(classification: PipelineClassification) -> None:
    """Render a Rich table of per-step classification and a summary panel."""
    table = Table(title=f"Pipeline: {classification.pipeline_name}")
    table.add_column("Step", style="bold")
    table.add_column("Action")
    table.add_column("Alias")
    table.add_column("Model ID")
    table.add_column("Profile")
    table.add_column("Classification")
    table.add_column("Rationale")

    # Track which container step names have already had a header row emitted.
    emitted_container_headers: set[str] = set()

    for step in classification.steps:
        if step.container_path is not None and step.step_name not in emitted_container_headers:
            # Emit a dim header row for the container step itself.
            table.add_row(
                f"[dim]{step.step_name}[/dim]",
                "—",
                "—",
                "—",
                "—",
                "[dim](container)[/dim]",
                "—",
            )
            emitted_container_headers.add(step.step_name)

        color = _STEP_CLASS_COLORS[step.classification]
        cls_val = f"[{color}]{step.classification.value}[/{color}]"
        step_label = f"  ↳ {step.container_path}" if step.container_path is not None else step.step_name
        table.add_row(
            step_label,
            step.action_type,
            step.resolved_alias or "—",
            step.resolved_model_id or "—",
            step.profile or "—",
            cls_val,
            step.rationale,
        )

    rprint(table)

    policy_label = (
        "strict" if classification.policy == PoolClassificationPolicy.STRICT else "lazy (default)"
    )
    rprint(f"[bold]Pipeline shape:[/bold]           {_SHAPE_LABELS[classification.shape]}")
    rprint(f"[bold]Pool policy:[/bold]              {policy_label}")
    needs_session = "yes" if classification.needs_persistent_session else "no"
    needs_one_shot = "yes" if classification.needs_one_shot_claude else "no"
    rprint(f"[bold]Needs persistent session:[/bold] {needs_session}")
    rprint(f"[bold]Needs one-shot Claude:[/bold]    {needs_one_shot}")


def _extract_model_override(model: str | None, param: list[str] | None) -> str | None:
    """Extract the effective model override from --model and --param flags.

    --model takes precedence; otherwise scans --param for a 'model=<value>' entry.
    """
    if model is not None:
        return model
    for key, value in param_pairs(param):
        if key == "model" and value:
            return value
    return None


def _handle_explain(
    pipeline_name: str,
    model_override: str | None,
    param: list[str] | None,
    strict: bool,
) -> None:
    """Load, classify, and render explain output for *pipeline_name*."""
    try:
        definition = load_pipeline(pipeline_name)
    except FileNotFoundError:
        rprint(f"[red]Error: Pipeline '{escape(str(pipeline_name))}' not found.[/red]")
        raise typer.Exit(1) from None

    errors = validate_pipeline(definition, cwd=os.getcwd())
    if errors:
        for err in errors:
            rprint(f"[red]{escape(str(err.field))}: {escape(str(err.message))}[/red]")
        raise typer.Exit(1)

    cli_override = _extract_model_override(model_override, param)

    # Explain has no target, so the merged params are defaults plus overrides.
    explain_params: dict[str, object] = {
        key: value for key, value in definition.params.items() if value != REQUIRED_PARAM
    }
    _apply_param_overrides(explain_params, param)
    # As in _assemble_params: -m is the `model` param, so "{model}" steps show it (#215).
    if model_override is not None:
        explain_params["model"] = model_override

    try:
        classification = classify_for_run(
            definition,
            model_override=cli_override,
            params=explain_params,
            strict=strict,
            cwd=os.getcwd(),
        )
    except ClassificationError as exc:
        rprint(f"[red]Error: Classification failed — {escape(str(exc))}[/red]")
        raise typer.Exit(1) from None

    _render_explain(classification)


# ---------------------------------------------------------------------------
# Display helpers
# ---------------------------------------------------------------------------


def _announce_run_id(run_id: str) -> None:
    """Print ``run_id=<id>`` to stderr when a fresh run is created.

    A stable line for external launchers (#243); it appears before any step runs.
    """
    print(f"run_id={run_id}", file=sys.stderr, flush=True)


def _exit_code(result: PipelineResult) -> int:
    """Process exit code for a finished run: 1 when the pipeline failed.

    A paused run (checkpoint) is not a failure; it exits 0 with resume
    instructions already printed.
    """
    return 1 if result.status == ExecutionStatus.FAILED else 0


def _display_result(result: PipelineResult) -> None:
    """Print a brief final summary of a completed pipeline run."""
    color = status_color(result.status.value)
    name = result.pipeline_name
    rprint(f"\n[{color}]Pipeline '{escape(str(name))}' — {result.status.value}[/{color}]")
    rprint(f"  Steps: {len(result.step_results)}")

    for sr in result.step_results:
        verdict_parts: list[str] = []
        error_msg: str | None = None
        for ar in sr.action_results:
            if ar.verdict:
                verdict_parts.append(ar.verdict)
            if ar.error and not error_msg:
                error_msg = ar.error
        verdict_str = f" ({', '.join(verdict_parts)})" if verdict_parts else ""
        rprint(f"    {escape(str(sr.step_name))}: {sr.status.value}{verdict_str}")
        if error_msg:
            rprint(f"      [red]Error: {escape(str(error_msg))}[/red]")

    if result.status == ExecutionStatus.FAILED:
        _display_failure_context(result)

    for sr in result.step_results:
        if sr.batch_report is not None:
            _display_batch_report(sr.batch_report)


def _finish_run(
    result: PipelineResult,
    pause_hook: bool,
    producer_only: ProducerOnlyRecord | None = None,
) -> NoReturn:
    """Show the result and how to continue, start a paused run's on-pause command, and exit.

    Called after ``_locked`` returned, so the run lock is already released (#302).
    A producer-only run also prints its stop line (slice 424 D3).
    """
    _display_result(result)
    state_mgr = StateManager()
    state = _saved_state(state_mgr, result)
    if state is not None:
        print_recovery(state, state_mgr.runs_dir, Path.cwd())
    print_stop_line(result, producer_only)
    paused = result.status == ExecutionStatus.PAUSED
    if pause_hook and paused and state is not None and _saved_as_paused(state):
        start_pause_command(state.run_id, os.getcwd())
    raise typer.Exit(_exit_code(result))


def _saved_state(state_mgr: StateManager, result: PipelineResult) -> RunState | None:
    """The run as it was saved; ``None`` without a run id or when it cannot be read back."""
    if result.run_id is None:
        return None
    try:
        return state_mgr.load(result.run_id)
    except STATE_READ_ERRORS as exc:
        # The run has ended and its exit code stands; what cannot be told is how to continue.
        typer.echo(f"Error: cannot read run {result.run_id} to continue it: {exc}", err=True)
        return None


def _saved_as_paused(state: RunState) -> bool:
    """Whether the run was saved as a pause, which the on-pause command can then read."""
    return state.status == ExecutionStatus.PAUSED.value and state.checkpoint is not None


def _held_pause(run: RunState, step_name: str) -> bool:
    """Whether a plain resume must not pick up the paused *run* (438 D5, 952 D6)."""
    return run.paused_on_parent_conflict(step_name) or run.paused_not_converging(step_name)


def _display_failure_context(result: PipelineResult) -> None:
    """Say what a failed run still got done: any merge, and which steps failed (issue 200).

    `failed` alone reads as "nothing landed"; a run whose only failure came after its
    merge would otherwise hide that the slice is already on the target.
    """
    for sr in result.step_results:
        for ar in sr.action_results:
            if ar.action_type == ActionType.BRANCH and MERGED_OUTPUT in ar.outputs:
                branch, target = ar.outputs.get(BRANCH_OUTPUT), ar.outputs.get(TARGET_OUTPUT)
                rprint(f"  {escape(str(branch))} was merged into {escape(str(target))}.")
    failed = [sr.step_name for sr in result.step_results if sr.status == ExecutionStatus.FAILED]
    if failed:
        rprint(f"  failed: {escape(', '.join(failed))}")


def _display_batch_report(report: BatchReport) -> None:
    """One line of counts, the flagged items, and where the report is (D9)."""
    rprint(f"\n[bold]{escape(report.summary_line())}[/bold]")
    for record in report.flagged():
        rprint(f"  [yellow]FLAGGED[/yellow] {escape(record.render_line()[2:])}")
    if report.written_to is not None:
        json_path = report.json_path(report.written_to.parent)
        rprint(f"  Report: {escape(str(report.written_to))}  JSON: {escape(str(json_path))}")


# ---------------------------------------------------------------------------
# Prompt-only handlers
# ---------------------------------------------------------------------------


def _render_prompt_only_step(
    step: StepConfig,
    *,
    step_index: int,
    total_steps: int,
    params: dict[str, object],
    resolver: ModelResolver,
    run_id: str,
    verbosity: int,
) -> StepInstructions:
    """Render one prompt-only step, converting resolver failures to a clean CLI exit.

    CLI process boundary for both ``--prompt-only`` entry points. A misconfigured
    model alias or ``pool:`` reference in the step config raises out of
    ``render_step_instructions`` (the renderer deliberately does not swallow it);
    here it is logged and rendered as ``Error: ...`` + exit 1 rather than a
    traceback, matching ``dispatch_run`` / ``spawn`` / ``summary_run``.
    """
    try:
        return render_step_instructions(
            step,
            step_index=step_index,
            total_steps=total_steps,
            params=params,
            resolver=resolver,
            run_id=run_id,
            verbosity=verbosity,
            cwd=os.getcwd(),
        )
    except (ModelResolutionError, ModelPoolNotImplemented, PoolNotFoundError) as exc:
        _logger.exception("prompt-only: model resolution failed for step %r", step.name)
        rprint(f"[red]Error: model resolution failed — {escape(str(exc))}[/red]", file=sys.stderr)
        raise typer.Exit(1) from None
    except (PromptOnlyUnsupportedError, EffortRefusedError) as exc:
        # An expected, named refusal: the message says what to do, so no traceback.
        _logger.warning("prompt-only: step %r: %s", step.name, exc)
        rprint(f"[red]Error: step '{escape(step.name)}': {escape(str(exc))}[/red]", file=sys.stderr)
        raise typer.Exit(1) from None
    except GitEnvironmentError as exc:
        # A fix step reads HEAD and the branch while rendering; git that cannot say ends it.
        _logger.exception("prompt-only: git state unreadable for step %r", step.name)
        rprint(f"[red]Error: step '{escape(step.name)}': {escape(str(exc))}[/red]", file=sys.stderr)
        raise typer.Exit(1) from None


def _check_prompt_only_efforts(
    definition: PipelineDefinition, params: dict[str, object], model_override: str | None
) -> None:
    """Exit 1 with every effort the prompt-only run cannot honor, before it is created (958 D4)."""
    pool_backend = DefaultPoolBackend()
    refusals = effort_refusals(
        definition,
        params,
        resolver=run_resolver(
            definition, model_override=model_override, params=params, pool_backend=pool_backend
        ),
        pool_backend=pool_backend,
        cwd=os.getcwd(),
        classification=None,
    )
    if not refusals:
        return
    for refusal in refusals:
        rprint(f"[red]Error: {escape(refusal)}[/red]", file=sys.stderr)
    raise typer.Exit(1)


def _handle_prompt_only_init(
    pipeline_name: str,
    target: str | None,
    model_override: str | None,
    param_list: list[str] | None,
    verbosity: int = 0,
    producer_only: bool = False,
    until: str | None = None,
) -> None:
    """Initialize a prompt-only run and emit the first step's JSON.

    With *producer_only* the run holds only the pipeline's producer step (slice 424 D3);
    with *until* it holds the steps up to and including that one (slice 428 D5).
    """
    try:
        definition = load_pipeline(pipeline_name)
    except FileNotFoundError:
        rprint(
            f"[red]Error: Pipeline '{escape(pipeline_name)}' not found.[/red]",
            file=sys.stderr,
        )
        raise typer.Exit(1) from None

    errors = validate_pipeline(definition, cwd=os.getcwd())
    if errors:
        rprint(
            f"[red]Validation errors for '{escape(str(definition.name))}':[/red]",
            file=sys.stderr,
        )
        for err in errors:
            rprint(f"  {escape(str(err.field))}: {escape(str(err.message))}", file=sys.stderr)
        raise typer.Exit(1)

    params = _assemble_params(definition, target, model_override, param_list)
    record = None
    if producer_only:
        selection = apply_producer_only(definition, params)
        check_code_branch(selection, params, os.getcwd())
        definition = selection.definition
        record = producer_only_record(selection)
    definition = apply_until(definition, params, until)
    _check_prompt_only_efforts(definition, params, model_override)
    state_mgr = StateManager()
    run_name, run_path = _run_record_identity(pipeline_name)
    run_id = state_mgr.init_run(
        run_name,
        params,
        execution_mode=ExecutionMode.PROMPT_ONLY,
        pipeline_path=run_path,
        working_directory=os.getcwd(),
        project_root=project_root_to_record(Path.cwd()),
        producer_only=record,
    )
    _announce_run_id(run_id)

    pool_backend = DefaultPoolBackend()
    resolver = ModelResolver(
        cli_override=model_override,
        pipeline_model=definition.model,
        pool_backend=pool_backend,
        on_pool_selection=lambda sel: state_mgr.log_pool_selection(run_id, sel),
        profile_source=has_profile_param(params),
    )

    # Render first step
    first_step = definition.steps[0]
    instructions = _render_prompt_only_step(
        first_step,
        step_index=0,
        total_steps=len(definition.steps),
        params=params,
        resolver=resolver,
        run_id=run_id,
        verbosity=verbosity,
    )
    print(instructions.to_json())


def _handle_prompt_only_next(
    run_id: str,
    model_override: str | None,
    verbosity: int = 0,
) -> None:
    """Emit the next unfinished step's JSON for an existing run."""
    state_mgr = StateManager()
    try:
        state = state_mgr.load(run_id)
    except FileNotFoundError:
        rprint(
            f"[red]Error: Run '{escape(run_id)}' not found.[/red]",
            file=sys.stderr,
        )
        raise typer.Exit(1) from None
    except SchemaVersionError as exc:
        rprint(f"[red]Error: {escape(str(exc))}[/red]", file=sys.stderr)
        raise typer.Exit(1) from None

    definition = _load_run_definition(state, file=sys.stderr)

    next_name = state_mgr.first_unfinished_step(run_id, definition)
    if next_name is None:
        # All done — finalize and return completion
        from squadron.pipeline.executor import PipelineResult

        completed = PipelineResult(
            pipeline_name=state.pipeline,
            status=ExecutionStatus.COMPLETED,
            step_results=[],
        )
        state_mgr.finalize(run_id, completed)
        print_stop_line(completed, state.producer_only, file=sys.stderr)
        result = CompletionResult(
            status="completed",
            message="All steps complete",
            run_id=run_id,
        )
        print(result.to_json())
        return

    # Find the step config and its index
    step_index = 0
    step_config = None
    for i, step in enumerate(definition.steps):
        if step.name == next_name:
            step_index = i
            step_config = step
            break

    if step_config is None:
        rprint(
            f"[red]Error: Step '{next_name}' not found in pipeline.[/red]",
            file=sys.stderr,
        )
        raise typer.Exit(1)

    params = state.resume_params(model_override)
    pool_backend = DefaultPoolBackend()
    resolver = ModelResolver(
        cli_override=model_param(params),
        pipeline_model=definition.model,
        pool_backend=pool_backend,
        on_pool_selection=lambda sel: state_mgr.log_pool_selection(run_id, sel),
        profile_source=has_profile_param(params),
    )

    instructions = _render_prompt_only_step(
        step_config,
        step_index=step_index,
        total_steps=len(definition.steps),
        params=params,
        resolver=resolver,
        run_id=run_id,
        verbosity=verbosity,
    )
    if model_override is not None:
        # Saved only now, so that a model that cannot be resolved does not stay with the run.
        state_mgr.record_resume_model(run_id, model_override)
    print(instructions.to_json())


async def _run_post_action_bindings_for_step_done(
    *,
    run_id: str,
    state: RunState,
    step: StepConfig,
) -> str | None:
    """Run POST_ACTION bindings for every action a prompt-only step expands to.

    Design D9: this is the prompt-only parity for the in-process executor's
    per-action POST_ACTION dispatch (issue #15/909). ``outputs`` is always
    ``{}`` (an honest reading of what --step-done asserts — no in-process
    result to inspect). Stops at the first failing action and returns its
    attributed message; ``None`` means every binding passed.
    """
    from squadron.pipeline.steps import bootstrap_step_types, get_step_type

    bootstrap_step_types()
    bootstrap_event_actions()

    cf_client = ContextForgeClient()
    cwd = os.getcwd()

    step_type_impl = get_step_type(step.step_type)
    expected_kind = step_artifact_kind(step_type_impl, step)
    actions = step_type_impl.expand(step)

    for action_type, action_config in actions:
        resolved_action_config = resolve_placeholders(action_config, state.resume_params())
        result = ActionResult(success=True, action_type=action_type, outputs={})
        context = PostActionContext(
            event=EventType.POST_ACTION,
            cwd=cwd,
            params=resolved_action_config,
            action_type=action_type,
            result=result,
            run_id=run_id,
            run_started_at=state.started_at,
            run_state_error=None,
            step_name=step.name,
            step_type=step.step_type,
            expected_artifact_kind=expected_kind,
            iteration=0,
            cf_client=cf_client,
        )
        outcomes = await run_event(context)
        for outcome in outcomes:
            if outcome.result is not None and not outcome.result.success:
                return f"{outcome.action_name}: {outcome.result.error}"
            if outcome.error_kind is not OutcomeErrorKind.NONE:
                return f"{outcome.action_name}: {outcome.error_kind.value}"

    return None


def _handle_step_done(
    run_id: str,
    verdict: str | None,
) -> None:
    """Mark the current step complete in a prompt-only run."""
    state_mgr = StateManager()
    try:
        state = state_mgr.load(run_id)
    except FileNotFoundError:
        rprint(
            f"[red]Error: Run '{escape(run_id)}' not found.[/red]",
            file=sys.stderr,
        )
        raise typer.Exit(1) from None
    except SchemaVersionError as exc:
        rprint(f"[red]Error: {escape(str(exc))}[/red]", file=sys.stderr)
        raise typer.Exit(1) from None

    definition = _load_run_definition(state, file=sys.stderr)

    next_name = state_mgr.first_unfinished_step(run_id, definition)
    if next_name is None:
        rprint("[yellow]All steps already completed.[/yellow]")
        return

    # Find step config from definition
    step_config: StepConfig | None = None
    for step in definition.steps:
        if step.name == next_name:
            step_config = step
            break

    step_type = step_config.step_type if step_config is not None else "unknown"

    if step_config is not None:
        try:
            failure = asyncio.run(
                _run_post_action_bindings_for_step_done(run_id=run_id, state=state, step=step_config)
            )
        except (PluginLoadError, ManifestError) as exc:
            rprint(f"[red]Error: {escape(str(exc))}[/red]", file=sys.stderr)
            raise typer.Exit(1) from exc

        if failure is not None:
            rprint(f"[red]Error: {escape(str(failure))}[/red]", file=sys.stderr)
            raise typer.Exit(1)

    state_mgr.record_step_done(run_id, next_name, step_type, verdict=verdict)
    rprint(f"Step '{escape(str(next_name))}' marked complete.", file=sys.stderr)


# ---------------------------------------------------------------------------
# Typer command
# ---------------------------------------------------------------------------


LOCK_EXIT = 2  # the run lock was not taken; nothing ran


def _take_run_lock(stack: ExitStack, definition: PipelineDefinition) -> None:
    """Hold the project run lock for the run when the pipeline mutates (slice 197 D11).

    Any failure to take it exits 2: nothing ran. The cause is already logged at ERROR.
    """
    if not pipeline_mutates(definition):
        return
    try:
        stack.enter_context(project_run_lock(os.getcwd()))
    except (GitEnvironmentError, RunLockError) as exc:
        raise _lock_exit(exc) from None


def _lock_exit(exc: GitEnvironmentError | RunLockError) -> typer.Exit:
    """Print why the run lock was not taken, and return the exit to raise."""
    failed = partial(printed_failure, message=str(exc), code=LOCK_EXIT)
    match exc:
        case RunLockHeldError():
            # Reading the runs warns of unreadable records, which a plain command never did here.
            hooked = current_start_hook() is not None
            holder = lock_holder(exc.holder_pid, StateManager()) if hooked else None
            document = None if holder is None else holder.document()
            return failed(StartFailureKind.CHECKOUT_LOCKED, holder=document)
        case GitMissingError():
            return failed(StartFailureKind.GIT_MISSING)
        case GitEnvironmentError():
            return failed(StartFailureKind.GIT_FAILED)
        case RunLockError():
            rprint(f"[red]Error: {escape(str(exc))}[/red]")
            return typer.Exit(LOCK_EXIT)


def _locked(
    definition: PipelineDefinition, run_coroutine: Coroutine[Any, Any, PipelineResult]
) -> PipelineResult:
    """Run *run_coroutine* holding the project run lock when the pipeline mutates."""
    with ExitStack() as lock:
        try:
            _take_run_lock(lock, definition)
        except typer.Exit:
            run_coroutine.close()  # never started; close it so it is not left unawaited
            raise
        return asyncio.run(run_coroutine)


@reports_start_failure(
    {
        typer.BadParameter: StartFailureKind.INVALID_PARAMETER,
        MissingTargetError: StartFailureKind.MISSING_PARAMETER,
        PipelineInvalidError: StartFailureKind.INVALID_PIPELINE,
    }
)
def run(
    pipeline: str | None = typer.Argument(None, help="Pipeline name or path to YAML definition."),
    target: str | None = typer.Argument(
        None,
        help="Target for the pipeline's primary required param (e.g. slice index).",
    ),
    model: str | None = typer.Option(None, "--model", "-m", help="Model override."),
    param: list[str] | None = typer.Option(
        None,
        "--param",
        "-p",
        help="Param as key=value; several may be comma-separated (a=1,b=2 or a=1, b=2).",
    ),
    from_step: str | None = typer.Option(None, "--from", help="Start execution from this step."),
    resume: str | None = typer.Option(
        None, "--resume", "-r", help="Resume a paused or failed run by run-id."
    ),
    dry_run: bool = typer.Option(False, "--dry-run", help="Show plan without executing."),
    validate_only: bool = typer.Option(False, "--validate", help="Validate pipeline and exit."),
    status: str | None = typer.Option(
        None, "--status", help="Show run status. Use 'latest' for most recent."
    ),
    prompt_only: bool = typer.Option(
        False,
        "--prompt-only",
        help="Output step instructions as JSON without executing.",
    ),
    next_step: bool = typer.Option(
        False,
        "--next",
        help="Emit next unfinished step (requires --prompt-only --resume).",
    ),
    step_done: str | None = typer.Option(
        None,
        "--step-done",
        help="Mark current step complete for a run-id.",
    ),
    verdict: str | None = typer.Option(
        None,
        "--verdict",
        help="Review verdict for --step-done (PASS, CONCERNS, FAIL).",
    ),
    verbose: int = typer.Option(
        0,
        "--verbose",
        "-v",
        count=True,
        help="Verbosity (-v for action summaries, -vv for full details).",
    ),
    strict: bool = typer.Option(
        False,
        "--strict",
        help=(
            "Force eager session construction for pool-uncertain steps. "
            "With --validate, also reject step config keys the step type does not read."
        ),
    ),
    explain: bool = typer.Option(
        False,
        "--explain",
        help="Print pipeline classification and exit without executing.",
    ),
    item: str | None = typer.Option(
        None, "--item", help="With --resume: rerun one item of a batch run, by its index."
    ),
    flagged: bool = typer.Option(
        False,
        "--flagged",
        help="With --resume: retry every flagged and not-run item of a batch run, in order.",
    ),
    decision: ItemDecision | None = typer.Option(
        None,
        "--decision",
        help="With --resume: retry, or accept the paused loop's review and continue. "
        "With --item: the same for one batch item.",
    ),
    instructions: str | None = typer.Option(
        None,
        "--instructions",
        help="With --resume: instructions prepended to the dispatches that run. "
        "On a parent-conflict pause: the ruling, for that loop only.",
    ),
    new_run_id: str | None = typer.Option(
        None,
        "--run-id",
        help="Create the run under this id (letters, digits, '.', '_', '-'; max 128). "
        "Fails if it exists. Not with --resume.",
    ),
    replay: bool = typer.Option(
        False,
        "--replay",
        hidden=True,
        help="Mark the run as a `sq replay` experiment so observed-run stats leave it out.",
    ),
    pause_hook: bool = typer.Option(
        True,
        "--pause-hook/--no-pause-hook",
        help="Start pipeline.on_pause_command when the run ends paused (default on).",
    ),
    max_cost: float | None = typer.Option(
        None,
        "--max-cost",
        callback=_check_max_cost,
        help="Dollar cap for this run; overrides the pipeline's max_cost_usd and "
        "pipeline.max_cost_usd. On --resume it replaces the run's cap.",
    ),
    io_dir: Path | None = typer.Option(
        None,
        "--io-dir",
        callback=_check_io_dir,
        help="Absolute directory that dispatch steps' prompt_files, reply_file and "
        "delivered_prompt_file resolve against, instead of the working directory.",
    ),
    producer_only: bool = typer.Option(
        False,
        "--producer-only",
        help="Run only the pipeline's producer step, without its review, then stop.",
    ),
    until: str | None = typer.Option(
        None,
        UNTIL_FLAG,
        metavar="STEP",
        help="Run the pipeline's top-level steps up to and including STEP, then stop.",
    ),
    background: bool = typer.Option(
        False,
        "--background",
        help="Start the run in a process of its own, print a JSON object about the start, "
        "and return. macOS and Linux.",
    ),
    start_new: bool = typer.Option(
        False,
        NEW_FLAG,
        help="With --background: start a run although one with the same pipeline and "
        "parameters is paused.",
    ),
) -> None:
    """Execute, inspect, and manage pipeline runs."""
    if start_new and not background:
        raise typer.BadParameter("works only with --background.", param_hint=NEW_FLAG)
    # The worker has the option on its command line too; its hook tells it apart.
    if background and current_start_hook() is None:
        recorded_name = (
            None if pipeline is None else _run_record_identity(_normalize_pipeline_arg(pipeline))[0]
        )
        run_in_background(command_context().params, recorded_name)

    # Both are enforced by the SDK executor; a prompt-only run cannot honor them.
    if max_cost is not None and prompt_only:
        rprint("[red]Error: --max-cost cannot be combined with --prompt-only.[/red]")
        raise typer.Exit(1)
    if io_dir is not None and prompt_only:
        rprint("[red]Error: --io-dir cannot be combined with --prompt-only.[/red]")
        raise typer.Exit(1)
    if model is not None and not model.strip():
        raise printed_failure(
            StartFailureKind.INVALID_PARAMETER, "--model needs a model alias.", USAGE_EXIT
        )
    # ---- mutual exclusivity validation ----
    check_producer_only_flags(producer_only, from_step=from_step, item=item, flagged=flagged)
    check_until_flags(until, producer_only=producer_only)
    check_item_flags(resume, item, decision, instructions, flagged)
    if resume is not None and new_run_id is not None:
        raise printed_failure(
            StartFailureKind.INVALID_PARAMETER, "--resume and --run-id cannot be used together."
        )
    if new_run_id is not None:
        try:
            check_run_id(new_run_id)
        except ValueError as exc:
            raise printed_failure(StartFailureKind.INVALID_RUN_ID, str(exc), file=sys.stderr) from None
    if resume is not None and from_step is not None:
        raise printed_failure(
            StartFailureKind.INVALID_PARAMETER, "--resume and --from cannot be used together."
        )

    if prompt_only and dry_run:
        rprint("[red]Error: --prompt-only and --dry-run cannot be used together.[/red]")
        raise typer.Exit(1)

    if next_step and not (prompt_only and resume):
        rprint("[red]Error: --next requires both --prompt-only and --resume.[/red]")
        raise typer.Exit(1)

    if resume is not None and not flagged and item is None:
        _refuse_effort_on_resume(param)

    if step_done is not None and any([prompt_only, dry_run]):
        rprint("[red]Error: --step-done cannot be combined with --prompt-only or --dry-run.[/red]")
        raise typer.Exit(1)

    if verdict is not None and step_done is None:
        raise printed_failure(StartFailureKind.INVALID_PARAMETER, "--verdict requires --step-done.")

    if explain and resume is not None:
        rprint("[red]Error: --explain cannot be combined with --resume.[/red]")
        raise typer.Exit(1)

    if explain and from_step is not None:
        rprint("[red]Error: --explain cannot be combined with --from.[/red]")
        raise typer.Exit(1)

    if explain and dry_run:
        rprint("[red]Error: --explain cannot be combined with --dry-run.[/red]")
        raise typer.Exit(1)

    if explain and prompt_only:
        rprint("[red]Error: --explain cannot be combined with --prompt-only.[/red]")
        raise typer.Exit(1)

    if explain and validate_only:
        rprint("[red]Error: --explain cannot be combined with --validate.[/red]")
        raise typer.Exit(1)

    if status is not None and any([pipeline, model, from_step, resume, dry_run, validate_only]):
        rprint("[red]Error: --status cannot be combined with execution options.[/red]")
        raise typer.Exit(1)

    # ---- configure logging verbosity ----
    if verbose > 0:
        pipeline_logger = logging.getLogger("squadron.pipeline")
        level = logging.DEBUG if verbose >= 2 else logging.INFO
        pipeline_logger.setLevel(level)
        if not pipeline_logger.handlers:
            handler = logging.StreamHandler(sys.stderr)
            handler.setFormatter(logging.Formatter("%(message)s"))
            pipeline_logger.addHandler(handler)

    if status is None and resume is None and step_done is None and pipeline is None:
        rprint(
            "[red]Error: pipeline argument is required"
            " unless using --status, --resume, or --step-done.[/red]"
        )
        raise typer.Exit(1)

    # A resume runs where the run started, not where the shell is (#398).
    resumed_run = step_done if step_done is not None else resume
    if resumed_run is not None:
        enter_run_directory(resumed_run)

    # ---- --step-done ----
    if step_done is not None:
        _handle_step_done(step_done, verdict)
        raise typer.Exit(0)

    # ---- --prompt-only --next --resume ----
    if prompt_only and next_step and resume is not None:
        _handle_prompt_only_next(resume, model, verbosity=verbose)
        raise typer.Exit(0)

    # ---- --prompt-only (init) ----
    if prompt_only:
        if pipeline is None:
            rprint("[red]Error: pipeline argument is required for --prompt-only.[/red]")
            raise typer.Exit(1)
        _handle_prompt_only_init(
            _normalize_pipeline_arg(pipeline),
            target,
            model,
            param,
            verbosity=verbose,
            producer_only=producer_only,
            until=until,
        )
        raise typer.Exit(0)

    # ---- --status ----
    if status is not None:
        state_mgr = StateManager()
        if status == "latest":
            runs = state_mgr.list_runs()
            if not runs:
                rprint("No runs found.")
                raise typer.Exit(0)
            render_run_status(runs[0])
        else:
            try:
                state = state_mgr.load(status)
            except FileNotFoundError:
                rprint(f"[red]Error: Run '{escape(str(status))}' not found.[/red]")
                raise typer.Exit(1) from None
            except SchemaVersionError as exc:
                rprint(f"[red]Error: {escape(str(exc))}[/red]")
                raise typer.Exit(1) from None
            render_run_status(state)
        raise typer.Exit(0)

    # ---- --validate ----
    if validate_only:
        assert pipeline is not None  # guarded above
        pipeline = _normalize_pipeline_arg(pipeline)
        try:
            definition = load_pipeline(pipeline)
        except FileNotFoundError:
            rprint(f"[red]Error: Pipeline '{escape(str(pipeline))}' not found.[/red]")
            raise typer.Exit(1) from None
        errors = validate_pipeline(definition, strict=strict, cwd=os.getcwd())
        if not errors:
            rprint(f"[bright_green]Pipeline '{escape(str(definition.name))}' is valid.[/bright_green]")
            raise typer.Exit(0)
        rprint(f"[red]Validation errors for '{escape(str(definition.name))}':[/red]")
        for err in errors:
            rprint(f"  {escape(str(err.field))}: {escape(str(err.message))}")
        raise typer.Exit(1)

    # ---- --explain ----
    if explain:
        if pipeline is None:
            rprint("[red]Error: pipeline argument is required for --explain.[/red]")
            raise typer.Exit(1)
        _handle_explain(_normalize_pipeline_arg(pipeline), model, param, strict)
        raise typer.Exit(0)

    # ---- --dry-run ----
    if dry_run:
        assert pipeline is not None  # guarded above
        pipeline = _normalize_pipeline_arg(pipeline)
        try:
            definition = load_pipeline(pipeline)
        except FileNotFoundError:
            rprint(f"[red]Error: Pipeline '{escape(str(pipeline))}' not found.[/red]")
            raise typer.Exit(1) from None

        errors = validate_pipeline(definition, cwd=os.getcwd())
        if errors:
            rprint(f"[red]Validation errors for '{escape(str(definition.name))}':[/red]")
            for err in errors:
                rprint(f"  {escape(str(err.field))}: {escape(str(err.message))}")
            raise typer.Exit(1)

        params = _assemble_params(definition, target, model, param)
        dry_selection = None
        if producer_only:
            dry_selection = apply_producer_only(definition, params)
            check_code_branch(dry_selection, params, os.getcwd())
            definition = dry_selection.definition
        definition = apply_until(definition, params, until)
        # The same pre-run check a real run applies, so a typo'd alias or template
        # fails here instead of rendering a plan that cannot run (#175).
        try:
            classify_for_run(
                definition,
                model_override=_extract_model_override(model, param),
                params=params,
                strict=strict,
                cwd=os.getcwd(),
            )
        except ClassificationError as exc:
            rprint(f"[red]Error: Pipeline classification failed — {escape(str(exc))}[/red]")
            raise typer.Exit(1) from None
        rprint(f"\n[bold]Pipeline:[/bold] {escape(str(definition.name))}")
        rprint(f"[bold]Description:[/bold] {escape(str(definition.description))}")
        rprint(f"[bold]Params:[/bold] {escape(str(params))}")
        rprint("\n[bold]Steps:[/bold]")
        render_steps(definition.steps, params, ContextForgeClient(), cwd=os.getcwd())
        if dry_selection is not None:
            rprint(f"\n{escape(dry_run_line(dry_selection))}")
        raise typer.Exit(0)

    # ---- --resume --flagged (#248) ----
    if resume is not None and flagged:
        flagged_overrides: dict[str, object] = {}
        _apply_param_overrides(flagged_overrides, param)  # rejects reserved keys
        _set_run_options(flagged_overrides, max_cost, io_dir)
        handle_flagged_resume(resume, instructions, model, flagged_overrides, strict, _run_pipeline_sdk)

    # ---- --resume --item (slice 197 D8) ----
    if resume is not None and item is not None:
        assert decision is not None  # check_item_flags
        overrides: dict[str, object] = {}
        _apply_param_overrides(overrides, param)  # rejects reserved keys
        _set_run_options(overrides, max_cost, io_dir)
        handle_item_resume(
            resume, item, decision, instructions, model, overrides, strict, _run_pipeline_sdk
        )

    # ---- --resume ----
    if resume is not None:
        state_mgr = StateManager()
        try:
            state = state_mgr.load(resume)
        except FileNotFoundError:
            raise printed_failure(
                StartFailureKind.RUN_NOT_FOUND, f"Run '{resume}' not found."
            ) from None
        except SchemaVersionError as exc:
            raise printed_failure(StartFailureKind.RUN_UNREADABLE, str(exc)) from None

        _refuse_live_run(state)
        definition = _load_run_definition(state, file=sys.stderr)

        resume_from = state_mgr.first_unfinished_step(resume, definition)
        if resume_from is None:
            nothing_left = "All steps already completed. Nothing to resume."
            rprint(f"[yellow]{nothing_left}[/yellow]")
            raise StartFailure(StartFailureKind.NOTHING_TO_RESUME, nothing_left, 0)
        if (hook := current_start_hook()) is not None:
            check_terminal_not_needed(state, resume_from)
        resume_iteration = _resolve_resume_iteration(state_mgr, resume, resume_from)
        resume_params = _resume_params(state, definition, resume_from, decision, instructions, model)
        _set_run_options(resume_params, max_cost, io_dir)

        resume_model = model_param(resume_params)

        run_id = resume
        try:
            match state.execution_mode:
                case ExecutionMode.SDK:
                    result = _locked(
                        definition,
                        _run_pipeline_sdk(
                            state.load_target,
                            resume_params,
                            model_override=resume_model,
                            run_id=run_id,
                            from_step=resume_from,
                            from_iteration=resume_iteration,
                            pause_hook=pause_hook,
                            strict=strict,
                            start_hook=hook,
                        ),
                    )
                case ExecutionMode.PROMPT_ONLY:
                    result = _locked(
                        definition,
                        _run_pipeline(
                            state.load_target,
                            resume_params,
                            model_override=resume_model,
                            run_id=run_id,
                            from_step=resume_from,
                            from_iteration=resume_iteration,
                            pause_hook=pause_hook,
                        ),
                    )
        except KeyboardInterrupt:
            rprint("\n[yellow]Interrupted. Run state saved.[/yellow]")
            rprint(f"Resume with: [bold]{escape(resume_command(run_id))}[/bold]")
            raise typer.Exit(1) from None

        _finish_run(result, pause_hook, state.producer_only)

    # ---- standard execution ----
    assert pipeline is not None  # guarded above
    pipeline = _normalize_pipeline_arg(pipeline)

    try:
        definition = load_pipeline(pipeline)
    except FileNotFoundError:
        raise printed_failure(
            StartFailureKind.UNKNOWN_PIPELINE, f"Pipeline '{pipeline}' not found."
        ) from None
    except _LOAD_ERRORS as exc:
        report_start_failure(StartFailureKind.INVALID_PIPELINE, exc)
        raise

    params = _assemble_params(definition, target, model, param)
    _set_run_options(params, max_cost, io_dir)
    stop_record = None
    if producer_only:
        selection = apply_producer_only(definition, params)
        check_code_branch(selection, params, os.getcwd())
        definition = selection.definition
        stop_record = producer_only_record(selection)
    definition = apply_until(definition, params, until)

    # Implicit resume detection
    state_mgr = StateManager()
    recorded_name = _run_record_identity(pipeline)[0]
    if current_start_hook() is not None and not start_new:
        check_no_paused_run(state_mgr, recorded_name, params)
    if sys.stdin.isatty():
        # Only a run of this checkout: its other steps would work on these files (#474).
        match = state_mgr.find_matching_run(
            recorded_name, params, status="paused", project_root=checkout_root(Path.cwd())
        )
        if match is not None:
            implicit_from = state_mgr.first_unfinished_step(match.run_id, definition)
            if implicit_from is not None and _held_pause(match, implicit_from):
                print_recovery(match, state_mgr.runs_dir, Path.cwd())
                if not typer.confirm("Start a new run instead?", default=False):
                    raise typer.Exit(0)
            elif typer.confirm(_resume_question(match, model), default=True):
                implicit_params = match.resume_params(model)
                _set_run_options(implicit_params, max_cost, io_dir)
                if implicit_from is not None:
                    # As --resume does: move first, then find the pipeline and its step there.
                    enter_run_directory(match.run_id, state_mgr)
                    definition = _load_run_definition(match, file=sys.stderr)
                    implicit_from = state_mgr.first_unfinished_step(match.run_id, definition)
                    if implicit_from is None:
                        rprint("[yellow]All steps already completed. Nothing to resume.[/yellow]")
                        raise typer.Exit(0)
                    implicit_iteration = _resolve_resume_iteration(
                        state_mgr, match.run_id, implicit_from
                    )
                    try:
                        match match.execution_mode:
                            case ExecutionMode.SDK:
                                result = _locked(
                                    definition,
                                    _run_pipeline_sdk(
                                        match.load_target,
                                        implicit_params,
                                        model_override=model_param(implicit_params),
                                        run_id=match.run_id,
                                        from_step=implicit_from,
                                        from_iteration=implicit_iteration,
                                        pause_hook=pause_hook,
                                        strict=strict,
                                    ),
                                )
                            case ExecutionMode.PROMPT_ONLY:
                                result = _locked(
                                    definition,
                                    _run_pipeline(
                                        match.load_target,
                                        implicit_params,
                                        model_override=model_param(implicit_params),
                                        run_id=match.run_id,
                                        from_step=implicit_from,
                                        from_iteration=implicit_iteration,
                                        pause_hook=pause_hook,
                                    ),
                                )
                    except KeyboardInterrupt:
                        rprint("\n[yellow]Interrupted. Run state saved.[/yellow]")
                        rprint(f"Resume with: [bold]{escape(resume_command(match.run_id))}[/bold]")
                        raise typer.Exit(1) from None

                    _finish_run(result, pause_hook, match.producer_only)

    # Fresh run
    try:
        result = _locked(
            definition,
            _run_pipeline_sdk(
                pipeline,
                params,
                model_override=model,
                from_step=from_step,
                strict=strict,
                new_run_id=new_run_id,
                replay=replay,
                pause_hook=pause_hook,
                start_hook=current_start_hook(),
            ),
        )
    except FileNotFoundError:
        # Already printed by _run_pipeline
        raise typer.Exit(1) from None
    except FileExistsError as exc:
        raise printed_failure(StartFailureKind.RUN_EXISTS, str(exc), file=sys.stderr) from None
    except PipelineInvalidError as exc:
        raise printed_failure(StartFailureKind.INVALID_PIPELINE, str(exc), file=sys.stderr) from None
    except ValueError as exc:
        rprint(f"[red]Error: {escape(str(exc))}[/red]", file=sys.stderr)
        raise typer.Exit(1) from None
    except KeyboardInterrupt:
        rprint("\n[yellow]Interrupted. Run state saved as failed.[/yellow]")
        rprint("Resume with: [bold]sq run --resume <run-id>[/bold]")
        raise typer.Exit(1) from None

    _finish_run(result, pause_hook, stop_record)
