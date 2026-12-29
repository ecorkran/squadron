"""Dispatch action — send assembled context to a model via agent registry."""

from __future__ import annotations

import asyncio
import dataclasses
import functools
import logging
import time
from datetime import UTC, date, datetime
from enum import StrEnum
from pathlib import Path
from typing import TYPE_CHECKING

from squadron.config.manager import get_typed_config
from squadron.core.agent_registry import get_registry
from squadron.core.models import (
    RATE_LIMIT_EVENT_TYPE,
    SDK_RESULT_TYPE,
    AgentConfig,
    Effort,
    Message,
    MessageType,
    SystemPromptMode,
    describe_run_settings,
    describe_setting_sources,
)
from squadron.core.tool_calls import TOOL_CALLS_KEY, read_summary
from squadron.core.usage import UsageRecord
from squadron.integrations.context_forge import ContextForgeError
from squadron.metrology.preemption import read_fragment_body, read_fragment_header
from squadron.pipeline.actions import ActionType, register_action
from squadron.pipeline.actions.cf_op import CfOperation
from squadron.pipeline.actions.dispatch_io import (
    DispatchInputError,
    OutputWriteError,
    UnreadableFileError,
    apply_reply_contract,
    assemble_step_prompt,
    has_reply_contract,
    uses_io_prompt,
)
from squadron.pipeline.actions.dispatch_outcome import assess_tool_outcome
from squadron.pipeline.actions.dispatch_rules import (
    dispatch_requires_writes,
    project_rules_for_dispatch,
    rule_step_from_params,
    sdk_native_record,
)
from squadron.pipeline.actions.prompt_identity import (
    PROMPT_METADATA_KEY,
    PromptSource,
    ResolvedPrompt,
)
from squadron.pipeline.actions.review_outcomes import start_answer
from squadron.pipeline.actions.review_outputs import (
    finding_input_file,
    latest_review,
    review_context_files,
    review_input_files,
)
from squadron.pipeline.actions.revise_context import LEAD_IN, embedded_documents_block
from squadron.pipeline.actions.tool_support import (
    DispatchRoute,
    declares_no_tools,
    resolve_allowed_tools,
    tool_isolation_failure,
)
from squadron.pipeline.context_report import ContextReport, stamp_context
from squadron.pipeline.context_rotation import (
    CeilingDispatch,
    dispatch_within_ceiling,
    rotation_instructions,
)
from squadron.pipeline.control_params import OVERRIDE_INSTRUCTIONS, RESUMED_FROM_HANDOFF
from squadron.pipeline.dispatch_keys import FEEDBACK_KEY
from squadron.pipeline.failure_kind import (
    AGENT_QUESTION_KEY,
    AGENT_REPLY_KEY,
    FAILURE_KIND_KEY,
    FailureKind,
    context_ceiling_stamp,
    cost_cap_stamp,
    usage_limit_stamp,
)
from squadron.pipeline.git_ops import GitEnvironmentError
from squadron.pipeline.models import (
    DISPATCH_MODEL_KEY,
    ActionContext,
    ActionResult,
    ValidationError,
)
from squadron.pipeline.parent_conflict import (
    conflicting_files,
    parent_conflict_ruling,
    pausing_findings,
)
from squadron.pipeline.resolver import ModelPoolNotImplemented, ModelResolutionError, ResolvedModel
from squadron.pipeline.sdk_session import DispatchStalledError
from squadron.pipeline.step_notice import with_pipeline_step_notice
from squadron.pipeline.text_tail import tail_text
from squadron.pipeline.usage_capture import (
    copy_usage_metadata,
    note_effort_sent,
    read_effort_sent,
    require_capture,
    stamp,
    stamp_effort_sent,
)
from squadron.project_rules.errors import ProjectRulesError
from squadron.providers.base import (
    FAILED_TOOL_CALLS_KEY,
    FIRST_TOOL_ERROR_KEY,
    TOOL_CALLS_MADE_KEY,
    TOOLS_GIVEN_KEY,
    ProfileName,
    ProviderCapabilities,
    ProviderType,
)
from squadron.providers.errors import ProviderError
from squadron.providers.loader import ensure_provider_loaded
from squadron.providers.profiles import get_profile, is_sdk_profile, profile_credentials
from squadron.providers.registry import get_provider
from squadron.providers.sdk.settings import pipeline_setting_sources
from squadron.review.outcomes.answers import (
    answerable,
    finding_label,
    numbered,
    outcome_instruction,
)
from squadron.tools import resolve_effective_tools
from squadron.tools.builtin import DEFAULT_WRITE_STEP_TOOLS

if TYPE_CHECKING:
    from squadron.pipeline.implement_progress import TaskProgress
    from squadron.pipeline.sdk_session import SDKExecutionSession
    from squadron.pipeline.sdk_turns import SessionReply
    from squadron.pipeline.steps import StepTypeName

_logger = logging.getLogger(__name__)

# The Claude CLI surfaces API-level errors as assistant text with this prefix.
# e.g. "API Error: 500 {"type":"error","error":{...}}"
_CLI_ERROR_PREFIX = "API Error:"


def _utc_today() -> date:
    """The date a ruling is recorded under; a seam for tests."""
    return datetime.now(UTC).date()


def _optional_str(value: object) -> str | None:
    """``None`` stays ``None``; anything else is its string form."""
    return None if value is None else str(value)


def _stamped(result: ActionResult, effort_sent: Effort | None) -> ActionResult:
    """``result`` with the effort the call sent on its metadata (slice 420 D5)."""
    stamp_effort_sent(result.metadata, effort_sent)
    return result


def _provider_capabilities(provider_name: str) -> ProviderCapabilities:
    """The capabilities of *provider_name*, loading the provider first."""
    ensure_provider_loaded(provider_name)
    return get_provider(provider_name).capabilities


def _check_cli_error(response_text: str) -> ActionResult | None:
    """Return a failed ActionResult if response_text is a CLI-formatted error."""
    if response_text.startswith(_CLI_ERROR_PREFIX):
        return ActionResult(
            success=False,
            action_type=ActionType.DISPATCH,
            outputs={"response": response_text},
            error=response_text,
        )
    return None


async def one_shot_dispatch(
    *,
    prompt: str,
    model_id: str,
    profile_name: str,
    system_prompt: str = "",
    step_name: str = "dispatch",
    run_id: str = "cli",
    branch_idx: object = None,
    allowed_tools: list[str] | None = None,
    model_allows_tools: bool = True,
    cwd: str | None = None,
    effort: Effort | None = None,
) -> str:
    """Spawn a one-shot agent and return the concatenated response text.

    Callers that also need tool-use telemetry use ``one_shot_dispatch_with_telemetry``;
    this signature is unchanged for the callers that have nowhere to put the extra value.
    """
    text, _ = await one_shot_dispatch_with_telemetry(
        prompt=prompt,
        model_id=model_id,
        profile_name=profile_name,
        system_prompt=system_prompt,
        step_name=step_name,
        run_id=run_id,
        branch_idx=branch_idx,
        allowed_tools=allowed_tools,
        model_allows_tools=model_allows_tools,
        cwd=cwd,
        effort=effort,
    )
    return text


async def one_shot_dispatch_with_telemetry(
    *,
    prompt: str,
    model_id: str,
    profile_name: str,
    system_prompt: str = "",
    step_name: str = "dispatch",
    run_id: str = "cli",
    branch_idx: object = None,
    allowed_tools: list[str] | None = None,
    model_allows_tools: bool = True,
    cwd: str | None = None,
    effort: Effort | None = None,
    rule_step: StepTypeName | None = None,
    requires_writes: bool = False,
    max_output_tokens: int | None = None,
    usage_metadata: dict[str, object] | None = None,
) -> tuple[str, dict[str, object]]:
    """Spawn a one-shot agent and return its text alongside tool-use telemetry.

    ``one_shot_dispatch`` joins the response stream into a bare string and discards every
    metadata key but ``sdk_type``, which threw away the tool-call counts slice 265 needs. Its
    signature is unchanged for its other callers; this sibling carries both.

    The tool keys are absent when the run had no tools, so callers can copy the dict into
    ``ActionResult.metadata`` unconditionally without inventing keys (design D5). The
    prompt and settings keys (slice 932 D12) are always present, derived from the config
    actually spawned.

    ``rule_step`` names the dispatching step kind, which selects the project rules
    appended to the instructions and recorded as ``project_rules`` (slice 935). ``None``
    means no rules and no record, for dispatches that write no project artifacts.

    ``max_output_tokens`` is sent only when the provider applies a budget (#151).
    ``usage_metadata``, when given, receives the turns, tokens, and cost the agent stamped
    (slice 175 D4); it is separate from the returned telemetry, which callers splat into
    ``ActionResult.metadata``.
    """
    profile = get_profile(profile_name)
    capabilities = _provider_capabilities(profile.provider)
    # Read before the gates below can empty the list: only an explicit [] asks for isolation.
    declared_no_tools = allowed_tools == []
    # A write step that declared no tools gets the default set on a provider that runs
    # squadron's tools, so a stock pipeline works with any producer. The SDK brings its
    # own tools and Codex refuses squadron tools; both are left alone.
    if allowed_tools is None and requires_writes and capabilities.runs_squadron_tools:
        allowed_tools = list(DEFAULT_WRITE_STEP_TOOLS)
    # The capability gate (slice 266), applied before the SDK guard below: a model whose
    # alias sets tool_use = false is not offering tools at all, so it must not trip an
    # error about a vocabulary mismatch for tools it will never receive.
    # A step that declared nothing keeps allowed_tools=None: that is dispatch's existing
    # "never offered" signal, and the gate has nothing to narrow.
    if allowed_tools is not None:
        allowed_tools, tools_suppressed_reason = resolve_effective_tools(
            allowed_tools, model_allows_tools=model_allows_tools, suppressed=False
        )
    else:
        tools_suppressed_reason = None
    if tools_suppressed_reason is not None:
        _logger.info(
            "Dispatch step '%s' tools suppressed (model=%s, reason=%s)",
            step_name,
            model_id,
            tools_suppressed_reason,
        )

    is_sdk = profile.provider == ProviderType.SDK
    # #40/#155: an SDK agent always gets the CLI's own prompt, matching metrology/audit.py —
    # an empty or replaced system prompt strips the tool-use discipline the CLI ships
    # with. A step system_prompt is appended to that preset, as reviews do (#85). On the
    # non-SDK side an empty prompt becomes no system message at all, so with tools the
    # guidance block (composed in the agent, slice 267 D1) is the whole system prompt.
    # A declared no-tools step (#299) gets neither: the preset carries tool-use text and
    # environment details, and project rules are a context source the step did not list.
    use_default_system_prompt = is_sdk and not declared_no_tools
    isolated = is_sdk and declared_no_tools
    # Pipeline settings policy (slice 932 D10/D11); not applicable off the SDK.
    config_cwd = cwd or "."
    # Slice 935: project rules follow the step system_prompt; the agent appends the
    # tool-use guidance (267) after both.
    rules_block, rules_record = (
        await project_rules_for_dispatch(rule_step, ProviderType(profile.provider), config_cwd)
        if rule_step is not None and not isolated
        else ("", None)
    )
    instructions = "\n\n".join(part for part in (system_prompt, rules_block) if part) or None
    # An isolated step loads no CLAUDE.md, rules, settings-file servers or auto-memory.
    setting_sources = (
        []
        if isolated
        else list(
            pipeline_setting_sources(
                include_user=get_typed_config("pipeline.user_settings", bool, cwd=config_cwd)
            )
        )
        if is_sdk
        else None
    )
    auto_memory = (
        is_sdk and not isolated and get_typed_config("pipeline.auto_memory", bool, cwd=config_cwd)
    )

    branch_suffix = f"-b{branch_idx}" if branch_idx is not None else ""
    note_effort_sent(usage_metadata, effort, capabilities.applies_effort)
    config = AgentConfig(
        name=f"dispatch-{step_name}{branch_suffix}-{run_id[:8]}",
        agent_type=profile.provider,
        provider=profile.provider,
        model=model_id,
        instructions=instructions,
        use_default_system_prompt=use_default_system_prompt,
        base_url=profile.base_url,
        cwd=None if is_sdk else cwd,
        setting_sources=setting_sources,
        claude_settings=(
            get_typed_config("pipeline.claude_settings", str, cwd=config_cwd) or None
            if is_sdk
            else None
        ),
        auto_memory=auto_memory,
        allowed_tools=allowed_tools,
        requires_writes=requires_writes,
        tools_suppressed_reason=tools_suppressed_reason,
        # Slice 175 (#154): the action's usage record says whether this effort was sent.
        effort=effort,
        max_output_tokens=max_output_tokens if capabilities.applies_output_budget else None,
        credentials=profile_credentials(profile),
    )

    registry = get_registry()
    agent = await registry.spawn(config)
    telemetry = describe_run_settings(config, is_sdk=is_sdk)
    if rules_record is not None:
        telemetry["project_rules"] = rules_record
    try:
        message = Message(
            sender="pipeline",
            recipients=[config.name],
            content=prompt,
            message_type=MessageType.chat,
        )
        response_parts: list[str] = []
        async for response in agent.handle_message(message):
            # Read before the sdk_type filter: the message carrying telemetry can be one
            # this loop skips for prose.
            if usage_metadata is not None:
                copy_usage_metadata(response.metadata, usage_metadata)
            given = response.metadata.get(TOOLS_GIVEN_KEY)
            if given is not None:
                telemetry[TOOLS_GIVEN_KEY] = given
                telemetry[TOOL_CALLS_MADE_KEY] = response.metadata.get(TOOL_CALLS_MADE_KEY, 0)
                telemetry[FAILED_TOOL_CALLS_KEY] = response.metadata.get(FAILED_TOOL_CALLS_KEY, 0)
                # #382: what the dispatch opened and searched, when the provider recorded it.
                if (records := response.metadata.get(TOOL_CALLS_KEY)) is not None:
                    telemetry.update(read_summary(records))
                # Absent, not None, when no call failed or the provider reports no text (D3).
                if (first_error := response.metadata.get(FIRST_TOOL_ERROR_KEY)) is not None:
                    telemetry[FIRST_TOOL_ERROR_KEY] = first_error
            sdk_type = response.metadata.get("sdk_type")
            # An informational RateLimitEvent is a usage-meter notice, not
            # response prose, and is excluded the same way (issue #23 class).
            if sdk_type in (SDK_RESULT_TYPE, RATE_LIMIT_EVENT_TYPE):
                continue
            response_parts.append(response.content)
    finally:
        await registry.shutdown_agent(config.name)

    return "".join(response_parts), telemetry


class DispatchFeedback(StrEnum):
    """What a dispatch revises against (slice 195 D8)."""

    REVIEW = "review"


# Outputs a dispatch that kept its existing artifact carries. The artifact post-condition
# and the revision stamp read them: the artifact exists by construction, so neither applies.
SKIPPED_KEY = "skipped"
SKIPPED_ARTIFACT_EXISTS = "artifact exists"
SKIPPED_BRANCH_HAS_WORK = "branch has work"


def _kept_artifact_paths(context: ActionContext) -> list[str]:
    """The step's existing design or tasks files on disk; empty when there are none."""
    from squadron.events.builtin.artifact_paths import expected_artifact_paths
    from squadron.pipeline.commit_plan import SLICE_PARAM
    from squadron.pipeline.git_ops import parse_slice_index
    from squadron.pipeline.steps.phase import ARTIFACT_KIND_PARAM, ArtifactKind

    kind = ArtifactKind(str(context.params[ARTIFACT_KIND_PARAM]))
    slice_index = parse_slice_index(context.params.get(SLICE_PARAM))
    expected = expected_artifact_paths(kind, slice_index, context.cf_client)
    return [path for path in expected if (Path(context.cwd) / path).is_file()]


def _kept_branch_work(context: ActionContext) -> dict[str, object] | None:
    """Skip outputs when an implement step keeps a slice branch that has work (197 D4).

    Work is the branch's own commits ahead of the target, merge commits excluded. A
    failed count raises ``GitStateUnknownError``; it is never read as no work.

    A branch whose task files still have unchecked items is partial work (#293), so the
    step dispatches again to continue it. A cf or file error reading them propagates.

    A step resumed from a hand-off pause (a ``BLOCKED`` task, slice 947 D8) did not
    finish: the commits on the branch are partial work, not a finished step, so it
    dispatches again.
    """
    from squadron.pipeline.branch_ops import slice_facts
    from squadron.pipeline.commit_plan import SLICE_PARAM
    from squadron.pipeline.git_ops import (
        branch_work_count,
        parse_slice_index,
        read_integration_target,
    )
    from squadron.pipeline.implement_progress import read_task_progress

    if context.params.get(RESUMED_FROM_HANDOFF) is True:
        _logger.info(
            "implement: step %s is resuming a hand-off pause; dispatching again", context.step_name
        )
        return None
    target = read_integration_target(context.cf_client)
    branch, _ = slice_facts(parse_slice_index(context.params.get(SLICE_PARAM)), context.cf_client)
    ahead = branch_work_count(branch, target, cwd=context.cwd)
    if ahead == 0:
        return None
    slice_index = parse_slice_index(context.params.get(SLICE_PARAM))
    unchecked = read_task_progress(context.cf_client, slice_index, context.cwd).unchecked
    if unchecked:
        _logger.info(
            "implement: step %s found %d unchecked task item(s) on %s (%d commits ahead of %s); "
            "the branch is partial work, dispatching to continue it",
            context.step_name,
            len(unchecked),
            branch,
            ahead,
            target,
        )
        return None
    _logger.info(
        "implement: step %s keeps existing work on %s (%d commits ahead of %s)",
        context.step_name,
        branch,
        ahead,
        target,
    )
    return {SKIPPED_KEY: SKIPPED_BRANCH_HAS_WORK, "ahead": ahead}


def _kept_outputs(context: ActionContext) -> dict[str, object] | None:
    """The skip outputs when the step keeps what it already has; ``None`` to dispatch."""
    from squadron.pipeline.steps.phase import (
        EXISTING_PARAM,
        KEEP_CHECK_PARAM,
        ExistingArtifactPolicy,
        KeepCheck,
    )

    if context.params.get(EXISTING_PARAM) != ExistingArtifactPolicy.KEEP:
        return None
    if context.params.get(KEEP_CHECK_PARAM) == KeepCheck.BRANCH_WORK:
        return _kept_branch_work(context)
    kept = _kept_artifact_paths(context)
    if not kept:
        return None
    _logger.info("dispatch: step %s keeps existing artifact %s", context.step_name, kept)
    return {SKIPPED_KEY: SKIPPED_ARTIFACT_EXISTS, "paths": kept}


class DispatchFeedbackError(ValueError):
    """A ``feedback:`` dispatch has nothing in scope to revise against."""


# Marks a finding a later review round carried forward from an earlier one (slice 954 D7).
CARRIED_FINDING_LABEL = "(carried: still open after the last round)"

# Appended to every findings list so revise rounds can cut, not only add (slice 943).
REVISE_GUIDANCE = (
    "Resolve each finding in one of three ways, with the smallest change that "
    "satisfies it.\n"
    "- Decide: the finding shows a design choice the artifact gets wrong or leaves "
    "open. Change the design. Removing or simplifying is as valid as adding.\n"
    "- Test: the finding is an edge case of behavior the artifact already decides "
    "(an input form, a missing or damaged file, a step that fails partway). In a "
    "design, add one line to its Test Cases section: the case and the expected "
    "result, which the task breakdown turns into a test. In a task file, add the case "
    "to the test task that covers it. Do not write the case into the design's prose.\n"
    "- Cut: the finding is about scope the artifact's plan does not require. Remove "
    "it, or defer it and record the deferral as a GitHub issue named in the artifact. "
    "If you cannot create the issue, write `issue not filed` where its number would "
    "go and say so in your reply; never write an issue number GitHub did not return "
    "to you.\n"
    "Resolve CONCERN and FAIL findings. A NOTE or PASS finding needs no change: act "
    "on a NOTE only to correct a wrong fact or remove text, and never add material "
    "for one.\n"
    "Do not add material no finding asks for."
)


class DispatchAction:
    """Pipeline action that dispatches a prompt to a language model.

    Routes to one of two dispatch paths based on ActionContext:
    - Session path: uses a persistent SDKExecutionSession (SDK executor mode).
    - Agent path: spawns a one-shot agent via the registry (existing path).
    """

    @property
    def action_type(self) -> str:
        return ActionType.DISPATCH

    def validate(self, config: dict[str, object]) -> list[ValidationError]:
        # prompt is resolved at runtime: explicit param or prior build_context
        # output.  No static validation needed here.
        return []

    async def execute(self, context: ActionContext) -> ActionResult:
        """Execute dispatch, returning ActionResult(success=False) on error.

        Pipeline executor relies on ActionResult.success for flow control,
        so dispatch catches all errors. Unexpected exceptions are logged
        at ERROR level so they surface in diagnostics.
        """
        try:
            return await self._dispatch(context)
        except (DispatchFeedbackError, DispatchInputError) as exc:
            _logger.warning("dispatch: step %s: %s", context.step_name, exc)
            return ActionResult(success=False, action_type=self.action_type, outputs={}, error=str(exc))
        except GitEnvironmentError:
            # An unknown git state ends the run; it is never one item's dispatch failure.
            raise
        except ProviderError as exc:
            # Not stamped with effort_sent: the effort is a local of the dispatch path
            # that raised, out of reach here (slice 420 D5).
            return self._provider_failure(context, exc, None, None)
        except (ModelResolutionError, ModelPoolNotImplemented, KeyError) as exc:
            return ActionResult(
                success=False,
                action_type=self.action_type,
                outputs={},
                error=str(exc),
            )
        except ProjectRulesError as exc:
            # Slice 935: a rules problem the message names (budget, unreadable file, bad
            # `steps` value, git failure). One ERROR line, no traceback; the step fails.
            _logger.error("dispatch: step %s: project rules: %s", context.step_name, exc)
            return ActionResult(
                success=False,
                action_type=self.action_type,
                outputs={},
                error=str(exc),
            )
        except ContextForgeError as exc:
            # A cf failure (e.g. no slice plan) from resolving a kept artifact (D5, #202):
            # the message names the fix, so one ERROR line and no traceback.
            _logger.error("dispatch: step %s: %s", context.step_name, exc)
            return ActionResult(
                success=False,
                action_type=self.action_type,
                outputs={},
                error=str(exc),
            )
        except Exception as exc:
            # Not stamped with effort_sent, for the same reason as ProviderError above.
            _logger.exception("dispatch: unexpected error in step %s", context.step_name)
            return ActionResult(
                success=False,
                action_type=self.action_type,
                outputs={},
                error=str(exc),
            )

    def _provider_failure(
        self,
        context: ActionContext,
        exc: ProviderError,
        usage: UsageRecord | None,
        prompt: ResolvedPrompt | None,
    ) -> ActionResult:
        """The failed result for a provider error, carrying what the call spent (D5).

        ``prompt`` is None when the error came before any prompt was resolved; no
        prompt was delivered, so no identity is recorded.
        """
        metadata: dict[str, object] = {}
        if prompt is not None:
            metadata[PROMPT_METADATA_KEY] = prompt.identity()
        stamp(metadata, usage)
        metadata[FAILURE_KIND_KEY] = (
            FailureKind.STALL if isinstance(exc, DispatchStalledError) else FailureKind.PROVIDER_ERROR
        ).value
        metadata.update(usage_limit_stamp(exc))
        metadata.update(cost_cap_stamp(exc))
        metadata.update(context_ceiling_stamp(exc))
        if isinstance(exc, DispatchStalledError):
            # An expected, named failure (slice 174 D7): the session already logged
            # the interrupt, so no traceback; the step fails through its result.
            _logger.warning("dispatch: step %s stalled: %s", context.step_name, exc)
            metadata.update({"stalled": True, "session_usable": exc.session_usable})
            error = f"dispatch stalled: {exc}"
        else:
            # A named provider failure (issue 200): the message says what happened, so
            # one ERROR line and no traceback. The step fails through its result.
            _logger.error("dispatch: step %s failed: %s", context.step_name, exc)
            error = str(exc)
        return ActionResult(
            success=False,
            action_type=self.action_type,
            outputs={},
            error=error,
            metadata=metadata,
        )

    async def _dispatch(self, context: ActionContext) -> ActionResult:
        """Route to session or agent dispatch path based on resolved profile.

        When no session is available (lazy default or non-SDK pipeline):
        - Explicit 'sdk' profile → guard: FAILED with --strict hint.
        - Any other profile (including None) → agent path.

        When a session is available:
        - Non-SDK profile → agent path.
        - SDK profile (explicit 'sdk' or None) → session path.

        The guard fires when a pool selected an SDK alias at runtime but no
        persistent session was constructed under the lazy default.  The None
        alias_profile case (no profile specified in the alias) routes safely
        through the one-shot agent; only an explicit 'sdk' profile requires a
        persistent session and is therefore blocked without one.

        A step with ``existing: keep`` whose artifact is already on disk skips the model
        call entirely (slice 196 D11), as does an implement step whose slice branch
        already has work (slice 197 D4).
        """
        # cf and git run as subprocesses; keep them off the event loop.
        if (kept := await asyncio.to_thread(_kept_outputs, context)) is not None:
            return ActionResult(success=True, action_type=self.action_type, outputs=kept)
        if context.params.get(FEEDBACK_KEY) is not None:
            review = latest_review(list(context.prior_outputs.values()))
            if review is not None:
                await start_answer(context, review)
        model_id, alias_profile = self._resolve_model(context)
        session = context.sdk_session
        # A no-tools step never uses the persistent session (#299): the session carries the
        # earlier steps' conversation, its tools and bypassPermissions. It runs one-shot.
        no_tools = declares_no_tools(context)
        # Guard: pool selected an explicitly SDK-profiled alias at runtime,
        # but no persistent session is available.
        if session is None and alias_profile == ProfileName.SDK and not no_tools:
            step_name = context.step_name
            return ActionResult(
                success=False,
                action_type=self.action_type,
                outputs={},
                error=(
                    f"Step '{step_name}' resolved to an SDK profile at runtime but no persistent "
                    "session is available. Re-run with --strict to connect at startup, or ensure "
                    "this pool's runtime selection does not yield an SDK alias."
                ),
            )
        use_session = session is not None and is_sdk_profile(alias_profile) and not no_tools
        route = DispatchRoute.SESSION if use_session else DispatchRoute.AGENT
        if no_tools:
            isolation_failure = self._tool_isolation_failure(context, route, model_id, alias_profile)
            if isolation_failure is not None:
                return isolation_failure
        if session is not None and use_session:
            return await self._dispatch_via_session(context, session)
        return await self._dispatch_via_agent(context)

    def _tool_isolation_failure(
        self,
        context: ActionContext,
        route: DispatchRoute,
        model_id: str,
        alias_profile: str | None,
    ) -> ActionResult | None:
        """The failed result for a no-tools step on a route that runs tools, else ``None`` (D6)."""
        profile_name = (
            ProfileName.SDK
            if route is DispatchRoute.SESSION
            else self._agent_profile_name(context, alias_profile)
        )
        return tool_isolation_failure(
            action_type=self.action_type,
            step_name=context.step_name,
            model=model_id,
            profile_name=profile_name,
            route=route,
        )

    @staticmethod
    def _agent_profile_name(context: ActionContext, alias_profile: str | None) -> str:
        """The profile the one-shot agent runs under: an explicit ``profile`` param, else the alias's.

        Shared by the isolation guard and ``_dispatch_via_agent`` so they cannot disagree
        about the provider.
        """
        if "profile" in context.params:
            return str(context.params["profile"])
        return alias_profile or ProfileName.SDK

    async def _dispatch_via_session(
        self,
        context: ActionContext,
        session: SDKExecutionSession,
    ) -> ActionResult:
        """Dispatch via a persistent SDKExecutionSession.

        Resolves the model via the cascade chain, switches the session model
        if needed, sends the prompt, and captures the response.

        When no explicit ``prompt`` param is provided, the dispatch action
        looks for a prior ``build_context`` cf-op output and uses its
        ``stdout`` as the prompt.  This is the normal flow for phase steps:
        cf-op(build_context) produces the context text, dispatch sends it.
        """
        # A persistent SDK session fixes its tool set when it connects, so a per-step
        # allowed_tools cannot take effect on this path (design D6). Failing here is
        # deliberate: running the step tool-less would return success with the model
        # describing a file it never wrote — the exact silent no-op this guard exists to
        # prevent. Load-time validation cannot catch it, because the routing decision is
        # made at runtime.
        if resolve_allowed_tools(context, self.action_type):
            return ActionResult(
                success=False,
                action_type=self.action_type,
                outputs={},
                error=(
                    f"Step '{context.step_name}' declares 'allowed_tools' but resolved to the "
                    "SDK session path, where a persistent session's tool set is fixed at "
                    "connect time and cannot be changed per step. Use a non-SDK model for "
                    "this step, or remove 'allowed_tools'."
                ),
            )
        # Same for the system prompt (#155): it is fixed when the session connects, so a
        # per-step value would otherwise be silently ignored.
        if context.params.get("system_prompt"):
            return ActionResult(
                success=False,
                action_type=self.action_type,
                outputs={},
                error=(
                    f"Step '{context.step_name}' declares 'system_prompt' but resolved to the "
                    "SDK session path, where a persistent session's system prompt is fixed at "
                    "connect time and cannot be changed per step. Use a non-SDK model for "
                    "this step, or remove 'system_prompt'."
                ),
            )

        capture = require_capture(context.usage_capture, self.action_type)
        action_model = str(context.params["model"]) if "model" in context.params else None
        step_model = str(context.params["step_model"]) if "step_model" in context.params else None
        resolved = context.resolver.resolve_full(action_model, step_model)
        model_id = resolved.model_id

        # Resolved before the model switch: a prompt file that cannot be read fails the
        # step first (slice 949 D2). Off the event loop, because it reads files.
        resolved_prompt = await asyncio.to_thread(self._resolve_prompt, context)
        # Known before the switch so a failed switch is still attributed (slice 420 D5).
        effort_sent = capture.effort_for_session(resolved, session.effort)
        try:
            await session.set_model(model_id)
        except ProviderError as exc:
            alias = action_model or step_model or model_id
            named = ProviderError(f"model {alias}: {exc}")
            return _stamped(self._provider_failure(context, named, None, None), effort_sent)

        started = time.monotonic()
        report = ContextReport()
        try:
            # Rendered here, off the loop, so a missing summary template fails the step
            # through _provider_failure with its context block (slice 951 D5).
            instructions = await asyncio.to_thread(rotation_instructions, context.params, context.cwd)
            send = functools.partial(
                dispatch_within_ceiling,
                session,
                step_prompt=resolved_prompt.text,
                instructions=instructions,
                model_id=model_id,
                report=report,
            )
            dispatch_began = datetime.now(tz=UTC)
            reply = await send(resolved_prompt.text)
            reply, unfinished = await self._finish_implementation(context, send, reply)
            reply = await self._finish_artifact(context, send, reply, dispatch_began)
        except ProviderError as exc:
            stalled_unusable = isinstance(exc, DispatchStalledError) and not exc.session_usable
            record = None
            if exc.telemetry is not None:
                record = capture.record_from_telemetry(
                    resolved,
                    exc.telemetry,
                    started=started,
                    model=model_id,
                    effort_sent=effort_sent,
                    partial=stalled_unusable,
                    run_id=context.run_id,
                    step_name=context.step_name,
                )
            failure = self._provider_failure(context, exc, record, resolved_prompt)
            stamp_context(failure.metadata, report)
            return _stamped(failure, effort_sent)
        record = capture.record_from_telemetry(
            resolved, reply.telemetry, started=started, model=model_id, effort_sent=effort_sent
        )
        response_text = reply.text

        if error_result := _check_cli_error(response_text):
            stamp(error_result.metadata, record)
            stamp_context(error_result.metadata, report)
            stamp_effort_sent(error_result.metadata, effort_sent)
            error_result.metadata[PROMPT_METADATA_KEY] = resolved_prompt.identity()
            return error_result

        if unfinished is not None and unfinished.needs_continuation:
            failed = self._unfinished_failure(
                context, unfinished, response_text, record, resolved_prompt, effort_sent, continued=True
            )
            stamp_context(failed.metadata, report)
            return failed

        metadata: dict[str, object] = {
            PROMPT_METADATA_KEY: resolved_prompt.identity(),
            DISPATCH_MODEL_KEY: model_id,
            "profile": "sdk-session",
            "background_tasks_waited": session.background_tasks_waited,
            "background_tasks_stopped": session.background_tasks_stopped,
            "background_shells_running": session.background_shells_running,
            # The session always runs the preset; a rotation seed rides as its append.
            "system_prompt_mode": (
                SystemPromptMode.PRESET_APPEND if session.seeded else SystemPromptMode.PRESET
            ).value,
            "setting_sources": describe_setting_sources(session.setting_sources, is_sdk=True),
            "auto_memory": session.auto_memory,
            "project_rules": sdk_native_record(),
        }
        stamp(metadata, record)
        stamp_effort_sent(metadata, effort_sent)
        stamp_context(metadata, report)
        result = ActionResult(
            success=True,
            action_type=self.action_type,
            outputs={"response": response_text},
            metadata=metadata,
        )
        return await self._with_reply_contract(context, result, resolved_prompt.text)

    async def _finish_implementation(
        self,
        context: ActionContext,
        dispatch: CeilingDispatch,
        reply: SessionReply,
    ) -> tuple[SessionReply, TaskProgress | None]:
        """Hold an implement step's session to its task file; other steps pass through (#293).

        ``dispatch`` sends a prompt through the step's rotation loop (slice 951).
        """
        from squadron.pipeline.implement_progress import (
            CONTINUATION_RULES,
            continue_until_finished,
            implement_slice_index,
            read_task_progress,
        )

        slice_index = implement_slice_index(context.params)
        if slice_index is None:
            return reply, None
        read_progress = functools.partial(
            read_task_progress, context.cf_client, slice_index, context.cwd
        )
        # A continuation rotated mid-dispatch is followed by its rules alone: the count
        # and next item in its text were read before the rotation.
        resume = functools.partial(dispatch, after_rotation=CONTINUATION_RULES)
        return await continue_until_finished(resume, reply, read_progress)

    async def _finish_artifact(
        self,
        context: ActionContext,
        dispatch: CeilingDispatch,
        reply: SessionReply,
        dispatch_began: datetime,
    ) -> SessionReply:
        """Send a phase step back to write a missing artifact or to correct frontmatter
        that does not parse (#442), once for each; other steps pass through.

        Without this, any text from a step that wrote nothing pauses the run for the
        Project Manager (audit 2026-12-22 F12). A step still without its artifact after
        the follow-up is left to the post-condition, which pauses on its final text.
        """
        from squadron.events.builtin.dispatch_artifact import (
            MAX_ARTIFACT_REPROMPTS,
            ArtifactDefect,
            artifact_reprompt,
        )
        from squadron.pipeline.commit_plan import PLAN_PARAM, SLICE_PARAM
        from squadron.pipeline.implement_progress import send_follow_up
        from squadron.pipeline.steps.phase import ARTIFACT_KIND_PARAM, ArtifactKind

        kind_param = context.params.get(ARTIFACT_KIND_PARAM)
        if kind_param is None:
            return reply
        kind = ArtifactKind(str(kind_param))
        sent: list[ArtifactDefect] = []
        while reply.text.strip():
            follow_up = await asyncio.to_thread(
                artifact_reprompt,
                kind=kind,
                slice_param=context.params.get(SLICE_PARAM),
                plan_param=context.params.get(PLAN_PARAM),
                cf_client=context.cf_client,
                cwd=context.cwd,
                dispatch_began=dispatch_began,
                in_loop=context.iteration > 0,
            )
            if follow_up is None or sent.count(follow_up.defect) >= MAX_ARTIFACT_REPROMPTS:
                break
            sent.append(follow_up.defect)
            _logger.warning(
                "dispatch: step %s, %s artifact: the agent %s; sending it back",
                context.step_name,
                kind.value,
                follow_up.defect.value,
            )
            resume = functools.partial(dispatch, after_rotation=follow_up.prompt)
            reply = await send_follow_up(resume, reply, follow_up.prompt)
        return reply

    def _unfinished_failure(
        self,
        context: ActionContext,
        progress: TaskProgress,
        response_text: str,
        record: UsageRecord | None,
        prompt: ResolvedPrompt,
        effort_sent: Effort | None,
        *,
        continued: bool,
    ) -> ActionResult:
        """The result for an implement dispatch that stopped with items unchecked.

        It pauses the run with the agent's final text as the question (#406): unchecked
        items, not punctuation, are what say the agent stopped short.
        """
        from squadron.pipeline.implement_progress import unfinished_message

        final_text = tail_text(response_text)
        error = (
            f'{unfinished_message(progress, continued=continued)} Agent\'s final text: "{final_text}"'
        )
        _logger.warning("dispatch: step %s: %s", context.step_name, error)
        metadata: dict[str, object] = {
            PROMPT_METADATA_KEY: prompt.identity(),
            FAILURE_KIND_KEY: FailureKind.UNFINISHED_TASKS.value,
            AGENT_QUESTION_KEY: final_text,
            AGENT_REPLY_KEY: response_text,
        }
        stamp(metadata, record)
        stamp_effort_sent(metadata, effort_sent)
        return ActionResult(
            success=False, action_type=self.action_type, outputs={}, error=error, metadata=metadata
        )

    def _resolve_prompt(self, context: ActionContext, *, embed_files: bool = False) -> ResolvedPrompt:
        """Return the delivered prompt for this dispatch, with its source (D8).

        Checks ``context.params["prompt"]`` first.  If absent, scans
        ``prior_outputs`` for the most recent result carrying
        ``operation: build_context`` and a ``stdout``, and uses that
        ``stdout``.  This is the normal phase-step flow where
        cf-op(build_context) precedes dispatch; ``fix-context`` supplies
        the same outputs for the fix step (slice 423).

        If neither is present, falls back to the most recent ``review``
        action's findings (the judge-gated fix/review loop flow —
        slice 303 F001): the fix step needs to see what the prior judge
        review actually flagged, not a generic instruction repeated every
        iteration.

        If ``context.params[OVERRIDE_INSTRUCTIONS]`` is set (injected by
        the interactive checkpoint handler), prepends a delimited block to
        the resolved prompt so the model treats it as a directive. A ruling on
        a parent conflict (``PARENT_CONFLICT_RULING``) goes ahead of that.

        ``embed_files`` puts a revise round's documents in the prompt, for a model that
        cannot read them (slice 268 D4).
        """
        explicit = context.params.get("prompt")
        source = PromptSource.EXPLICIT
        cf_version: str | None = None
        guide_version: str | None = None
        if context.params.get(FEEDBACK_KEY) is not None:
            prompt = self._resolve_feedback_prompt(context, explicit, embed_files=embed_files)
            source = PromptSource.FEEDBACK
        elif uses_io_prompt(context.params):
            # Files and an earlier reply, not the fallbacks below (slice 949 D2).
            prompt = assemble_step_prompt(context.params, context.prior_outputs, context.cwd)
        elif explicit is not None:
            prompt = str(explicit)
        else:
            # Search prior outputs for a build_context result from any action
            # (reverse order so the most recent one wins).
            prompt = None
            for key in reversed(list(context.prior_outputs)):
                result = context.prior_outputs[key]
                if (
                    result.outputs.get("operation") == CfOperation.BUILD_CONTEXT
                    and result.outputs.get("stdout") is not None
                ):
                    _logger.debug("dispatch: using build_context output as prompt")
                    prompt = str(result.outputs["stdout"])
                    source = PromptSource.BUILD_CONTEXT
                    cf_version = _optional_str(result.outputs.get("cf_version"))
                    guide_version = _optional_str(result.outputs.get("guide_version"))
                    break

            if prompt is None:
                prompt = self._resolve_prompt_from_prior_review(context)
                source = PromptSource.REVIEW_FINDINGS

            if prompt is None:
                msg = (
                    "No 'prompt' param and no prior build_context or review "
                    "output found. Dispatch requires a prompt — either pass "
                    "one explicitly, include a cf-op(build_context) action, "
                    "or precede this step with a review action."
                )
                raise KeyError(msg)

        directed = self._apply_ruling(context, self._apply_override(context, prompt))
        delivered = self._apply_pre_emption_fragment(context, directed)
        noticed = self._apply_step_notice(context, self._apply_blocked_rules(context, delivered))
        return ResolvedPrompt(noticed, source, cf_version, guide_version)

    @staticmethod
    def _apply_step_notice(context: ActionContext, prompt: str) -> str:
        """Open the prompt with the pipeline step notice.

        Not for a step built from files or an earlier reply, or one whose reply is its
        product: the prompt is the step's own text and nothing else (slice 949 D2), and
        a reply that must be JSON cannot be a question.
        """
        if uses_io_prompt(context.params) or has_reply_contract(context.params):
            return prompt
        return with_pipeline_step_notice(prompt)

    @staticmethod
    def _apply_blocked_rules(context: ActionContext, prompt: str) -> str:
        """End an implement prompt with when a ``BLOCKED:`` line may pause the run (#410)."""
        from squadron.pipeline.implement_progress import BLOCKED_RULES, implement_slice_index

        if implement_slice_index(context.params) is None:
            return prompt
        return f"{prompt}\n\n{BLOCKED_RULES}"

    @staticmethod
    def _findings_block(review: ActionResult, *, labelled: bool = False) -> str:
        """A fix prompt listing *review*'s findings.

        A review with no findings (e.g. a clean PASS with nothing to act on)
        yields an initial-improvement instruction rather than an empty list.

        With ``labelled``, each finding opens with its number and the block ends
        asking for one outcome line per finding (slice 955 D3).
        """
        findings = numbered(review.findings)
        if not findings:
            return (
                "The prior review found no actionable findings. Perform "
                "an initial improvement pass on the artifact."
            )
        lines = [
            f"Address the following findings from the prior review (verdict: {review.verdict}):",
            "",
        ]
        for number, finding in findings:
            label = f"{finding_label(number)} " if labelled else ""
            severity = finding.get("severity", "NOTE")
            summary = finding.get("summary", "")
            if finding.get("carried_from") is not None:
                summary = f"{CARRIED_FINDING_LABEL} {summary}"
            location = finding.get("location")
            loc_suffix = f" ({location})" if location else ""
            # A split review tags each finding with the part file it came from.
            part_file = finding_input_file(finding)
            file_suffix = f" — {part_file}" if part_file else ""
            conflict = finding.get("conflicts_with")
            conflict_suffix = f" — conflicts with {conflict}" if conflict else ""
            lines.append(f"- {label}[{severity}] {summary}{loc_suffix}{file_suffix}{conflict_suffix}")
        lines.extend(["", REVISE_GUIDANCE])
        if labelled:
            lines.extend(["", outcome_instruction()])
        return "\n".join(lines)

    @classmethod
    def _resolve_prompt_from_prior_review(cls, context: ActionContext) -> str | None:
        """Build a fix prompt from the most recent prior ``review`` action,
        or None if there is none."""
        review = latest_review(list(context.prior_outputs.values()))
        return cls._findings_block(review) if review is not None else None

    @classmethod
    def _resolve_feedback_prompt(
        cls, context: ActionContext, explicit: object, *, embed_files: bool = False
    ) -> str:
        """``feedback: review`` (slice 195 D8): the step's prompt, then the
        latest in-scope review's findings and the file it reviewed.

        Takes precedence over a ``build_context`` output, which inside a batch
        item is the original "create a design" prompt — a revise round must
        not redesign from scratch.

        With ``embed_files``, the files under revision and their parent documents follow.

        Raises:
            DispatchFeedbackError: when no review result is in scope, or a document to
                embed cannot be read.
        """
        DispatchFeedback(str(context.params[FEEDBACK_KEY]))
        review = latest_review(list(context.prior_outputs.values()))
        if review is None:
            raise DispatchFeedbackError("feedback: review but no prior review in scope")
        parts = [str(explicit)] if explicit is not None else []
        answered = bool(answerable(numbered(review.findings)))
        parts.append(cls._findings_block(review, labelled=answered))
        input_files = review_input_files(review)
        if len(input_files) == 1:
            parts.append(f"Revise `{input_files[0]}` in place; do not create a new file.")
        elif input_files:
            listed = "\n".join(f"- `{path}`" for path in input_files)
            parts.append(f"Revise each of these files in place; do not create new files:\n{listed}")
        if embed_files and input_files:
            parts.extend([LEAD_IN, cls._embedded_documents(context, review, input_files)])
        return "\n\n".join(parts)

    @staticmethod
    def _embedded_documents(
        context: ActionContext, review: ActionResult, input_files: list[str]
    ) -> str:
        """The block of documents a revise prompt carries (slice 268 D4)."""
        context_files = review_context_files(review)
        if context_files is None:
            _logger.warning(
                "dispatch: step %s: the review recorded no parent documents; embedding only "
                "the file under revision",
                context.step_name,
            )
        try:
            return embedded_documents_block(input_files, context_files or [], Path(context.cwd))
        except UnreadableFileError as exc:
            raise DispatchFeedbackError(str(exc)) from exc

    @staticmethod
    def _apply_override(context: ActionContext, prompt: str) -> str:
        """Prepend checkpoint-injected override instructions, if present."""
        override = str(context.params.get(OVERRIDE_INSTRUCTIONS, "")).strip()
        if override:
            prefix = (
                f"--- Instructions from checkpoint resolution ---\n"
                f"{override}\n"
                f"--- End instructions ---\n\n"
            )
            return prefix + prompt
        return prompt

    @staticmethod
    def _apply_ruling(context: ActionContext, prompt: str) -> str:
        """Prepend the Project Manager's ruling on a parent conflict, if one is set.

        The writer records it in the document: that is the only durable record of a
        ruling (slice 438 D7).
        """
        ruling = parent_conflict_ruling(context.params)
        if ruling is None:
            return prompt
        review = latest_review(list(context.prior_outputs.values()))
        pausing = pausing_findings(review, Path(context.cwd)) if review is not None else []
        files = conflicting_files(pausing)
        lines = ["--- Project Manager's ruling on a parent conflict ---", ruling, ""]
        if files:
            lines.append(f"Conflicting file(s): {', '.join(files)}")
        lines.extend(
            [
                f"Date: {_utc_today():%Y%m%d}",
                "",
                "Record this ruling in the document as a decision that names the conflicting "
                "file(s) and the date, unless the document already records it.",
                "--- End ruling ---",
            ]
        )
        return "\n".join(lines) + f"\n\n{prompt}"

    @staticmethod
    def _apply_pre_emption_fragment(context: ActionContext, prompt: str) -> str:
        """Prepend a project's pre-emption fragment, if one is configured.

        Applied *after* ``_apply_override`` so a checkpoint override stays
        the innermost, most urgent instruction: the fragment is standing
        background guidance and must not push a just-injected human
        correction further from the task.

        A fragment problem is never a dispatch failure. All three failure
        modes (missing path, unreadable file, malformed/empty content)
        degrade to a skipped prepend plus a WARNING. This is deliberately
        asymmetric with the audit harness's own failure handling, which
        must persist nothing on failure: a missing fragment has no
        measurement to poison, so proceeding without it costs only the
        guidance, not the integrity of a stored number.
        """
        raw_path = str(context.params.get("pre_emption_fragment", "")).strip()
        if not raw_path:
            return prompt

        path = Path(raw_path).expanduser()
        if not path.is_file():
            _logger.warning(
                "dispatch: pre-emption fragment not found at %s — dispatching without it (step %s)",
                path,
                context.step_name,
            )
            return prompt

        # read_fragment_body returns None for an unreadable file and for one
        # whose header is malformed or whose body is empty; distinguish the
        # two so the warning names a fixable condition.
        if read_fragment_header(path) is None:
            _logger.warning(
                "dispatch: pre-emption fragment at %s is unreadable or has a "
                "malformed header — dispatching without it (step %s)",
                path,
                context.step_name,
            )
            return prompt

        body = read_fragment_body(path)
        if body is None:
            _logger.warning(
                "dispatch: pre-emption fragment at %s has an empty body — "
                "dispatching without it (step %s)",
                path,
                context.step_name,
            )
            return prompt

        prefix = (
            f"--- Pre-emption: known issue classes for this project ---\n"
            f"{body}\n"
            f"--- End pre-emption ---\n\n"
        )
        return prefix + prompt

    def _resolve_model(self, context: ActionContext) -> tuple[str, str | None]:
        """Return (model_id, alias_profile) from the context param cascade."""
        action_model = str(context.params["model"]) if "model" in context.params else None
        step_model = str(context.params["step_model"]) if "step_model" in context.params else None
        return context.resolver.resolve(action_model, step_model)

    async def _dispatch_via_agent(self, context: ActionContext) -> ActionResult:
        """Dispatch via a one-shot agent from the registry (existing path)."""
        action_model = str(context.params["model"]) if "model" in context.params else None
        step_model = str(context.params["step_model"]) if "step_model" in context.params else None
        resolved = context.resolver.resolve_full(action_model, step_model)
        model_id = resolved.model_id
        profile_name = self._agent_profile_name(context, resolved.profile)

        allowed_tools = resolve_allowed_tools(context, self.action_type)
        requires_writes = dispatch_requires_writes(context.params)
        capture = require_capture(context.usage_capture, self.action_type)
        usage_metadata: dict[str, object] = {}
        # A one-shot agent holds no conversation: if it cannot read files either, a revise
        # prompt has to carry them (slice 268 D4).
        capabilities = _provider_capabilities(get_profile(profile_name).provider)
        resolved_prompt = await asyncio.to_thread(
            functools.partial(
                self._resolve_prompt, context, embed_files=not capabilities.can_read_files
            )
        )

        started = time.monotonic()
        try:
            response_text, tool_telemetry = await self._one_shot(
                context,
                resolved,
                profile_name,
                resolved_prompt.text,
                allowed_tools,
                requires_writes,
                usage_metadata,
            )
        except ProviderError as exc:
            effort_sent = read_effort_sent(usage_metadata)
            record = None
            if exc.telemetry is not None:
                record = capture.record_from_telemetry(
                    resolved,
                    exc.telemetry,
                    started=started,
                    model=model_id,
                    effort_sent=effort_sent,
                )
            failure = self._provider_failure(context, exc, record, resolved_prompt)
            return _stamped(failure, effort_sent)
        effort_sent = read_effort_sent(usage_metadata)
        record = capture.record_from_message(
            resolved,
            usage_metadata,
            started=started,
            model=model_id,
            effort_sent=effort_sent,
        )

        if error_result := _check_cli_error(response_text):
            stamp(error_result.metadata, record)
            stamp_effort_sent(error_result.metadata, effort_sent)
            error_result.metadata[PROMPT_METADATA_KEY] = resolved_prompt.identity()
            return error_result

        if (breach := self._isolation_breach(context, allowed_tools, tool_telemetry)) is not None:
            stamp(breach.metadata, record)
            stamp_effort_sent(breach.metadata, effort_sent)
            breach.metadata[PROMPT_METADATA_KEY] = resolved_prompt.identity()
            return breach

        # A one-shot implementer has no session to send back to its task file, so unchecked
        # items pause the run here rather than surfacing at the merge (#406).
        unfinished = await self._one_shot_progress(context)
        if unfinished is not None and unfinished.needs_continuation:
            return self._unfinished_failure(
                context,
                unfinished,
                response_text,
                record,
                resolved_prompt,
                effort_sent,
                continued=False,
            )

        outcome = assess_tool_outcome(requires_writes, tool_telemetry)
        for warning in outcome.warnings:
            _logger.warning("Dispatch step '%s': %s", context.step_name, warning)

        # tool_telemetry is empty when the run had no tools, so the keys stay absent rather
        # than reporting a misleading zero (design D5).
        metadata: dict[str, object] = {
            PROMPT_METADATA_KEY: resolved_prompt.identity(),
            DISPATCH_MODEL_KEY: model_id,
            "profile": profile_name,
            **tool_telemetry,
        }
        stamp(metadata, record)
        stamp_effort_sent(metadata, effort_sent)
        if outcome.fail_reason is not None:
            _logger.warning("Dispatch step '%s' failed: %s", context.step_name, outcome.fail_reason)
            return ActionResult(
                success=False,
                action_type=self.action_type,
                outputs={"response": response_text},
                error=outcome.fail_reason,
                metadata=metadata,
            )
        result = ActionResult(
            success=True,
            action_type=self.action_type,
            outputs={"response": response_text},
            metadata=metadata,
        )
        return await self._with_reply_contract(context, result, resolved_prompt.text)

    async def _one_shot_progress(self, context: ActionContext) -> TaskProgress | None:
        """An implement step's task-file state after a one-shot dispatch; ``None`` for other steps."""
        from squadron.pipeline.implement_progress import implement_slice_index, read_task_progress

        slice_index = implement_slice_index(context.params)
        if slice_index is None:
            return None
        return await asyncio.to_thread(read_task_progress, context.cf_client, slice_index, context.cwd)

    def _isolation_breach(
        self,
        context: ActionContext,
        allowed_tools: list[str] | None,
        tool_telemetry: dict[str, object],
    ) -> ActionResult | None:
        """The failed result when a no-tools step's reply shows tool use anyway (#299), else ``None``.

        The options already withhold every tool; this is the check that does not trust them.
        The reply is discarded: it came from a run that was not isolated.
        """
        if allowed_tools != []:
            return None
        made = tool_telemetry.get(TOOL_CALLS_MADE_KEY, 0)
        if not isinstance(made, int) or made <= 0:
            return None
        error = (
            f"Step '{context.step_name}' declares 'allowed_tools: []' but the model made "
            f"{made} tool call(s). The step was not isolated, so its reply is discarded."
        )
        _logger.error("dispatch: step %s: %s", context.step_name, error)
        return ActionResult(
            success=False,
            action_type=self.action_type,
            outputs={},
            error=error,
            metadata={FAILURE_KIND_KEY: FailureKind.TOOL_ISOLATION.value, **tool_telemetry},
        )

    async def _with_reply_contract(
        self, context: ActionContext, result: ActionResult, delivered_prompt: str
    ) -> ActionResult:
        """Apply the step's reply format and output files to a successful dispatch (D4, D5).

        Extraction and the file writes run off the event loop. A step without those keys
        is returned untouched.
        """
        if not has_reply_contract(context.params):
            return result
        try:
            applied = await asyncio.to_thread(
                apply_reply_contract, result, context.params, context.cwd, delivered_prompt
            )
        except OutputWriteError as exc:
            _logger.warning("dispatch: step %s: %s", context.step_name, exc)
            return dataclasses.replace(result, success=False, error=str(exc))
        if not applied.success:
            _logger.warning("dispatch: step %s: %s", context.step_name, applied.error)
        return applied

    async def _one_shot(
        self,
        context: ActionContext,
        resolved: ResolvedModel,
        profile_name: str,
        prompt: str,
        allowed_tools: list[str] | None,
        requires_writes: bool,
        usage_metadata: dict[str, object],
    ) -> tuple[str, dict[str, object]]:
        """Run the one-shot agent for this step, collecting its usage into ``usage_metadata``."""
        return await one_shot_dispatch_with_telemetry(
            prompt=prompt,
            model_id=resolved.model_id,
            model_allows_tools=resolved.allows_tools,
            effort=resolved.effort,
            max_output_tokens=resolved.max_output_tokens,
            usage_metadata=usage_metadata,
            profile_name=profile_name,
            system_prompt=str(context.params.get("system_prompt", "")),
            step_name=context.step_name,
            run_id=context.run_id,
            branch_idx=context.params.get("_fan_out_branch_index"),
            allowed_tools=allowed_tools,
            # Threaded unconditionally for the non-SDK agent (design D2), where
            # AgentConfig.cwd is inert without tools and passing it always removes
            # the latent ProviderError path where tools arrive without a cwd. Not
            # sent to the SDK provider, which forwards a non-None cwd into
            # ClaudeAgentOptions and previously never received the key — threading
            # it there would change one-shot SDK behavior beyond this slice.
            cwd=context.cwd,
            rule_step=rule_step_from_params(context.params),
            requires_writes=requires_writes,
        )


register_action(ActionType.DISPATCH, DispatchAction())
