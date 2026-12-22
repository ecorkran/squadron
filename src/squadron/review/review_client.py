"""Provider-agnostic review execution.

Routes all reviews through Agent.handle_message() via the provider
registry. No provider-specific imports — transport is the provider's
concern.
"""

from __future__ import annotations

import glob as glob_mod
import logging
import subprocess
import time
from collections.abc import Callable
from datetime import UTC, datetime
from pathlib import Path
from typing import Any, NamedTuple

from squadron.config.keys import REVIEW_CALL_TIMEOUT_KEY
from squadron.config.manager import get_config, get_positive_int_config
from squadron.core.block_reasons import BLOCKED_MARKER, block_reasons_sentence
from squadron.core.models import (
    AgentConfig,
    Effort,
    describe_setting_sources,
    describe_system_prompt,
)
from squadron.core.subprocess_text import TEXT_DECODING
from squadron.integrations.context_forge import DOCS_ROOT
from squadron.models.aliases import model_allows_tools as _alias_allows_tools
from squadron.models.aliases import resolve_cost
from squadron.project_rules.conventions import ConventionsSource, find_conventions
from squadron.project_rules.render import demote_headings
from squadron.providers.base import ProviderType
from squadron.providers.errors import EmptyFinalTurnError, ProviderError
from squadron.providers.loader import ensure_provider_loaded
from squadron.providers.profiles import get_profile, profile_credentials
from squadron.providers.registry import get_provider
from squadron.review.categories import normalize_result_categories
from squadron.review.coverage import (
    impose_diff_coverage,
    impose_output_coverage,
    load_coverage_limits,
)
from squadron.review.diff_files import cap_sections, describe_cut_files, omit_all, split_diff_by_file
from squadron.review.document_injection import (
    NUMBERED_NOTE,
    number_lines,
    read_review_documents,
)
from squadron.review.git_utils import EmptyDiffError
from squadron.review.injected_file import InjectedFile, injected_file
from squadron.review.models import DiffInjection, ReviewResult
from squadron.review.parsers import parse_review_output
from squadron.review.section_coverage import impose_section_coverage
from squadron.review.template_inputs import FILE_INPUT_KEYS
from squadron.review.templates import ReviewTemplate, TemplateOutput
from squadron.review.tool_support import should_inject_file_bodies
from squadron.review.turn_capture import (
    FINISH_REVIEW_PROMPT,
    TurnCapture,
    budget_exhausted,
    collect_turn,
    describe_budget,
    ended_mid_task,
    fold_empty_turn,
)
from squadron.tools import resolve_effective_tools

_logger = logging.getLogger(__name__)


_DOCS_ROOT_NOTE = f"""

## Document Paths

Paths written inside project documents (frontmatter fields and body references)
that start with `user/` are relative to `{DOCS_ROOT}/`, not the repository root.
Prefix them with `{DOCS_ROOT}/` when reading or listing them.
"""


def _docs_root_note(cwd: str) -> str:
    """Tell a file-reading model where cf document paths resolve; empty without a docs root."""
    return _DOCS_ROOT_NOTE if (Path(cwd) / DOCS_ROOT).is_dir() else ""


_STRUCTURED_OUTPUT_INSTRUCTIONS = """

## Output Structure Requirements

For each finding, include a category tag on the line immediately after the heading:

### [CONCERN] Finding title
category: error-handling

You may also include a location tag:

### [CONCERN] Finding title
category: error-handling
location: src/module.py:45

Valid severity levels: PASS, NOTE, CONCERN, FAIL

Use NOTE for informational observations that don't require action.
Use CONCERN for issues that should be addressed but don't block progress.
Use FAIL for issues that must be fixed before proceeding.
"""

# Appended for every non-judge review (slice 947 D1). Judges are calibrated against
# baselines and score fit rather than proposing process steps, so they are excluded.
# The only waits it lets a reviewer ask for are the guide's five reasons: the project's
# rules ride in the same prompt, so "a rule you were given" exempted any over-wide rule
# (audit 2026-12-22 F05).
NO_INVENTED_GATES_CRITERION = f"""

## Process Steps Are Not Findings

Approval steps, confirmation gates, and added caution are never valid findings.
Neither is a finding that asks for a `{BLOCKED_MARKER}:` stop, a hand-off to the Project
Manager, or a manual check by a person. LLM spend, pipeline runs, and live tests are
pre-authorized; spend is bounded by the run's enforced cost cap. Work may wait on the
Project Manager only when going on needs {block_reasons_sentence()}. Do not ask for a
step that waits on the Project Manager for any other reason, even when a rule you were
given asks for one.
"""


# Appended when the caller asked for no tools (slice 425 walkthrough): templates open with
# "confirm the working directory" and "read the files", and a model that is not told it has
# no tools writes those calls as text and ends its turn with no review.
NO_TOOLS_NOTICE = """

## No Tools In This Session

You have no tools: no shell, no file reader, no search. Do not call any. The request
contains the diff and the file contents you will get. Write the review now, from that text.
"""


def assemble_system_prompt(
    template: ReviewTemplate,
    rules_content: str | None,
    *,
    no_tools: bool = False,
    ruling: str | None = None,
) -> str:
    """The one place a review's system prompt is built, for every non-judge and judge alike.

    A ``GROUPS`` template's system text is sent alone (slice 435 D5).
    """
    if template.output is TemplateOutput.GROUPS:
        return template.system_prompt
    system_prompt = template.system_prompt + _STRUCTURED_OUTPUT_INSTRUCTIONS
    if not template.is_judge:
        system_prompt += NO_INVENTED_GATES_CRITERION
    if rules_content:
        system_prompt += f"\n\n## Additional Review Rules\n\n{rules_content}"
    if ruling:
        system_prompt += (
            f"\n\n## Project Manager's Ruling for This Revision\n\n{ruling}\n\n"
            "What this ruling decides is not a finding."
        )
    if no_tools:
        system_prompt += NO_TOOLS_NOTICE
    return system_prompt


async def run_review_with_profile(
    template: ReviewTemplate,
    inputs: dict[str, str],
    *,
    profile: str,
    rules_content: str | None = None,
    model: str | None = None,
    verbosity: int = 0,
    allowed_tools: list[str] | None = None,
    no_tools: bool = False,
    model_allows_tools: bool | None = None,
    convention_root: str | None = None,
    setting_sources_override: list[str] | None = None,
    max_output_tokens: int | None = None,
    effort: Effort | None = None,
    alias: str | None = None,
    pricing_warned: set[str] | None = None,
    ruling: str | None = None,
) -> ReviewResult:
    """Execute a review through the specified provider profile.

    ``alias`` is the model alias the caller resolved, used only to price the run when
    the provider reports no cost (slice 175 D3); ``None`` prices nothing.
    ``pricing_warned`` is the caller's once-per-alias pricing WARNING set (a pipeline
    run passes its run-wide set); ``None`` makes this call its own dedupe scope.
    ``ruling`` is the Project Manager's ruling on a parent conflict, added to the system
    prompt of a review made during that revision (slice 438 D7).

    All reviews go through the same path:
    1. Look up profile → get provider from registry
    2. Check capabilities → inject file contents if provider can't read files
    3. Create one-shot agent → send prompt via handle_message()
    4. Collect response → parse into ReviewResult
    """
    import sys

    # A step-level declaration takes precedence over the template's default; absent one,
    # the template stays authoritative. Callers that never pass it (the `sq review` CLI
    # path) keep today's template-only behavior exactly.
    resolved_allowed_tools = allowed_tools if allowed_tools is not None else template.allowed_tools

    provider_profile = get_profile(profile)
    ensure_provider_loaded(provider_profile.provider)
    provider = get_provider(provider_profile.provider)

    # A diff-based review with no changed files has nothing to review. Calling the
    # model anyway yields a review *about the missing diff* that is nonetheless
    # persisted as a real verdict and overwrites the existing review of the same
    # SHA (issue #73) — so this fails before the model is reached rather than
    # letting a non-review reach persistence.
    # Kept for the parser's diff-membership location check (slice 904) further down.
    diff_files: set[str] | None = None
    exclude_patterns = template.diff_exclude_patterns
    diff_ref = inputs.get("diff")
    if diff_ref is not None:
        cwd_for_diff = inputs.get("cwd", ".")
        diff_files = _run_git_diff_filenames(diff_ref, cwd_for_diff, exclude_patterns)
        if not diff_files and exclude_patterns:
            # Every changed file matched the exclusions (a docs-only slice, #265). The
            # diff is not empty, so review all of it rather than fail the run.
            diff_files = _run_git_diff_filenames(diff_ref, cwd_for_diff)
            if diff_files:
                _logger.warning(
                    "%s review: all %d changed file(s) in %s match the exclusion patterns "
                    "%s; reviewing the unfiltered diff",
                    template.name,
                    len(diff_files),
                    diff_ref,
                    exclude_patterns,
                )
                exclude_patterns = None
        if not diff_files:
            raise EmptyDiffError(
                f"{template.name} review resolved diff '{diff_ref}' to no changed files; "
                "refusing to run a review with nothing to review"
            )

    # Build prompts
    prompt = template.build_prompt(inputs)
    system_prompt = assemble_system_prompt(template, rules_content, no_tools=no_tools, ruling=ruling)

    resolved_model = model if model is not None else template.model

    # The capability gate (slice 266). Runs before the injection check below, because
    # that check keys on the tools this run was *actually* given: a gated run must fall
    # back to injected file bodies rather than getting neither tools nor contents.
    # The caller's value wins when supplied: the CLI reads the capability while the alias
    # name is still known, and by the time a resolved model id reaches here the alias
    # metadata is unrecoverable. Callers that pass an alias can leave it None.
    allows_tools = (
        model_allows_tools if model_allows_tools is not None else _alias_allows_tools(resolved_model)
    )
    resolved_allowed_tools, tools_suppressed_reason = resolve_effective_tools(
        resolved_allowed_tools,
        model_allows_tools=allows_tools,
        suppressed=no_tools,
    )
    if tools_suppressed_reason is not None:
        _logger.info(
            "Review tools suppressed (model=%s, reason=%s)",
            resolved_model or "(default)",
            tools_suppressed_reason,
        )

    # Inject file contents only when nothing in this run can fetch them: neither the provider
    # natively nor a read_file tool the run was actually given (slice 265, design D1).
    # Always called: the diff must reach the model even on the tools path, because no
    # read-only tool can produce one (issue #81, and slice 265's stated intent — "omits
    # injected file bodies but retains the diff"). Only the *bodies* are conditional.
    include_bodies = should_inject_file_bodies(
        can_read_files=provider.capabilities.can_read_files,
        allowed_tools=resolved_allowed_tools,
        provider=provider_profile.provider,
    )
    reads_files = not include_bodies
    adds_context = template.output is not TemplateOutput.GROUPS
    diff_injection: DiffInjection | None = None
    conventions_source: ConventionsSource | None = None
    injected_files: tuple[InjectedFile, ...] = ()
    # A groups template gets its built prompt unchanged (slice 435 D5): no file contents,
    # no conventions file, no docs-root note.
    if adds_context:
        prompt, diff_injection, conventions_source, injected_files = _inject_file_contents(
            prompt,
            inputs,
            exclude_patterns,
            include_bodies=include_bodies,
            convention_root=convention_root,
            # The documents under review are in the prompt whole for every run (#382).
            whole_documents=template.inject_documents,
        )
    # A model that reads files follows document references literally; cf writes them
    # relative to its docs root, so without this a `user/slices/...` lookup misses.
    if reads_files and adds_context:
        system_prompt += _docs_root_note(inputs.get("cwd", "."))

    # Debug output at -vvv (verbosity >= 3)
    if verbosity >= 3:
        print(f"[DEBUG] System Prompt:\n{system_prompt}", file=sys.stderr)
        print(f"[DEBUG] User Prompt:\n{prompt}", file=sys.stderr)
        if rules_content:
            print(f"[DEBUG] Injected Rules:\n{rules_content}", file=sys.stderr)
        log_path = _write_prompt_log(
            system_prompt=system_prompt,
            user_prompt=prompt,
            rules_content=rules_content,
            model=resolved_model or "(default)",
            profile=profile,
            template_name=template.name,
        )
        print(f"[DEBUG] Prompt log: {log_path}", file=sys.stderr)

    # #85: on the SDK the template prompt rode alone as the entire system prompt,
    # replacing the CLI's own and with it the tool-use discipline a review depends on.
    # The flag makes the provider send the preset with the template appended. Non-SDK
    # providers never read it; setting it False there keeps the intent explicit.
    # A caller that asked for no tools gets no preset, as a declared no-tools dispatch does
    # (#299): the preset's tool-use text makes a model write tool calls it cannot make and end
    # its turn with no review (slice 425 walkthrough, haiku and sonnet).
    uses_preset = provider_profile.provider == ProviderType.SDK and not no_tools

    # Build agent config from profile and template settings
    config = AgentConfig(
        name=f"review-{template.name}",
        agent_type=provider_profile.provider,
        provider=provider_profile.provider,
        model=resolved_model,
        instructions=system_prompt,
        use_default_system_prompt=uses_preset,
        api_key=None,
        base_url=provider_profile.base_url,
        cwd=inputs.get("cwd"),
        convention_root=convention_root,
        allowed_tools=resolved_allowed_tools,
        tools_suppressed_reason=tools_suppressed_reason,
        max_output_tokens=max_output_tokens,
        effort=effort,
        # A document review must not read its own predecessors: they sit inside the tool
        # jail under the reviewed document's name prefix (#94). Passed as a list, empty when
        # the template declares none, so no layer below has to interpret None.
        tool_exclude_patterns=list(template.tool_exclude_patterns or []),
        permission_mode=template.permission_mode,
        # A caller may override per invocation (slice 382, design D8) — the safe value
        # depends on what is being reviewed, not on the template, so code.yaml itself is
        # never edited for this. Otherwise the template's value (never None) applies.
        setting_sources=(
            setting_sources_override
            if setting_sources_override is not None
            else template.setting_sources
        ),
        credentials={
            **profile_credentials(provider_profile),
            "hooks": template.hooks,
            "mode": "client",
        },
    )

    _logger.info(
        "Review via %s (provider=%s, model=%s)",
        profile,
        provider_profile.provider,
        resolved_model or "(default)",
    )

    # Resolve diff-file set (code-template path-membership check, slice 904)
    # and cwd (path-existence check, all template types).
    cwd_for_checks = Path(inputs.get("cwd", "."))

    def parse(raw_output: str) -> ReviewResult:
        result = parse_review_output(
            raw_output=raw_output,
            template_name=template.name,
            input_files=inputs,
            model=resolved_model,
            diff_files=diff_files,
            cwd=cwd_for_checks,
            score_decides_verdict=template.is_judge,
        )
        # A reviewer's text never marks a finding carried; only a later round's pipeline
        # code does (954 D7), so a ``carried-from:`` line in the reply is dropped.
        for finding in result.findings:
            finding.carried_from = None
        if template.normalize_categories:
            normalize_result_categories(result)
        return result

    # Create agent, send prompt, collect response, shut down
    # The budget the request actually carries. SDK and Codex agents cannot send one (they
    # log a WARNING and the backend default applies), so the artifact must not claim it.
    sent_budget = max_output_tokens if provider.capabilities.applies_output_budget else None
    # Slice 931 D4: likewise, the artifact never claims an effort that was not sent.
    sent_effort = effort if provider.capabilities.applies_effort else None

    # Slice 931 D9: wall-clock from agent creation through the recovery turn, for every
    # provider. A failure carries it on the error to its artifact.
    deadline_s = get_positive_int_config(REVIEW_CALL_TIMEOUT_KEY, inputs.get("cwd", "."))
    started = time.monotonic()
    capture = TurnCapture()
    warned = pricing_warned if pricing_warned is not None else set[str]()
    try:
        agent = await provider.create_agent(config)
        try:
            result, recovery_turn_used = await _collect_review(
                agent,
                prompt=prompt,
                recipient=config.name,
                capture=capture,
                parse=parse,
                recover=template.output is TemplateOutput.REVIEW,
                template_name=template.name,
                model=resolved_model,
                max_output_tokens=sent_budget,
                deadline_s=deadline_s,
            )
        finally:
            await agent.shutdown()
    except ProviderError as exc:
        exc.duration_seconds = time.monotonic() - started
        failed = exc.telemetry
        if failed is not None:
            exc.cost_usd, exc.cost_basis = resolve_cost(alias, failed.usage, failed.cost_usd, warned)
        raise
    # Read after shutdown, as the failure path's is, so the two artifacts measure one span.
    result.duration_seconds = time.monotonic() - started
    result.turns = capture.turns
    result.usage = capture.usage
    result.cost_usd, result.cost_basis = resolve_cost(alias, capture.usage, capture.cost_usd, warned)

    result.recovery_turn_used = recovery_turn_used
    result.output_budget_exhausted = budget_exhausted(capture.stop_reason)
    result.max_output_tokens = sent_budget
    result.effort = sent_effort
    result.profile = profile
    result.tools_given = capture.tools_given
    result.tool_calls_made = capture.tool_calls_made
    result.tool_calls = capture.tool_calls
    # Slice 266: the gate's own result is authoritative — SDK providers do not stamp it.
    result.tools_suppressed_reason = tools_suppressed_reason or capture.suppressed_reason
    result.stop_reason = capture.stop_reason
    result.reasoning_chars = capture.reasoning_chars
    result.failed_tool_calls = capture.failed_tool_calls
    result.diff_injection = diff_injection
    result.conventions_source = conventions_source
    result.injected_files = injected_files

    # Part B (slice 927 D4): a truncated diff with no successful tool call turns a
    # stated PASS into CONCERNS. Must run after tool_calls_made/failed_tool_calls above.
    impose_diff_coverage(result, load_coverage_limits(inputs.get("cwd", ".")))
    # Slice 196 D12 (#152): a PASS cut off at the output budget lost findings after the cutoff.
    impose_output_coverage(result)
    # #382: a document review accounts for every section of the document it reviewed.
    if template.require_coverage:
        document = next(
            (text for key, _, text in read_review_documents(inputs) if key == "input"), None
        )
        if document is not None:
            impose_section_coverage(result, document)

    # Part C (slice 927 D8, D10-D12): the model that actually answered, not the one
    # squadron asked for. result.model keeps the parser's requested id (D11) when no
    # provider stamped anything (Codex never does).
    result.requested_model = resolved_model
    result.answering_models = list(capture.answering_models)
    if result.answering_models:
        result.model = result.answering_models[-1]
    if result.model_substituted:
        _logger.warning(
            "%s review requested model %s but %s answered",
            template.name,
            result.requested_model,
            result.model,
        )
    if len(result.answering_models) > 1:
        _logger.warning(
            "%s review (model=%s) received answers from more than one model: %s",
            template.name,
            resolved_model or "(default)",
            ", ".join(result.answering_models),
        )

    # A review that was handed tools and read nothing with them (no call, or every call
    # failed) produces a verdict from a model that saw only the prompt — indistinguishable
    # from a healthy review in every other signal, so it gets its own observable one.
    if capture.tools_given and result.successful_tool_calls <= 0:
        _logger.warning(
            "%s review (model=%s) was given tools %s but made no successful tool calls; "
            "its verdict rests on the prompt alone.",
            template.name,
            resolved_model or "(default)",
            ", ".join(capture.tools_given),
        )

    # Recorded from the config actually sent, so the record and the prompt share one rule.
    result.system_prompt_mode = describe_system_prompt(config)
    result.setting_sources = describe_setting_sources(
        config.setting_sources, is_sdk=provider_profile.provider == ProviderType.SDK
    )

    # Populate prompt capture fields at verbosity >= 2
    if verbosity >= 2:
        result.system_prompt = system_prompt
        result.user_prompt = prompt
        result.rules_content_used = rules_content

    return result


async def _collect_review(
    agent: Any,
    *,
    prompt: str,
    recipient: str,
    capture: TurnCapture,
    parse: Callable[[str], ReviewResult],
    recover: bool,
    template_name: str,
    model: str | None,
    max_output_tokens: int | None,
    deadline_s: float,
) -> tuple[ReviewResult, bool]:
    """The first turn, then at most one recovery turn. Returns the result and whether
    the recovery turn ran (#92; slice 924 D2, D7)."""
    try:
        await collect_turn(
            agent, content=prompt, recipient=recipient, capture=capture, deadline_s=deadline_s
        )
    except EmptyFinalTurnError as error:
        # D7: reasoning with no reply is the same stop as a mid-task ending. Only the
        # first turn is caught; an empty recovery turn propagates.
        fold_empty_turn(capture, error)
        if budget_exhausted(capture.stop_reason):
            _log_budget_skip(template_name, model, capture.stop_reason, max_output_tokens)
            raise
        _logger.warning(
            "%s review (model=%s) returned an empty final turn (stop reason: %s, "
            "reasoning chars: %s); asking once more for the review",
            template_name,
            model or "(default)",
            capture.stop_reason or "not reported",
            error.reasoning_chars,
        )
    else:
        result = parse(capture.raw_output)
        # Decisions output is not a review, so a missing verdict is not a stop mid-task.
        if not recover or not ended_mid_task(result):
            return result, False
        # D2: a turn that ran out of output budget would run out again when asked for
        # the whole review a second time.
        if budget_exhausted(capture.stop_reason):
            _log_budget_skip(template_name, model, capture.stop_reason, max_output_tokens)
            return result, False
        # #92: the model ended its turn believing it had more to do — a narrated next
        # step, or its own tool-call markup written as text — and no review was
        # emitted. One more turn on the same conversation keeps the completed work.
        _logger.warning(
            "%s review (model=%s) ended its turn without writing the review "
            "(stop reason: %s); asking once more for the review",
            template_name,
            model or "(default)",
            capture.stop_reason or "not reported",
        )
    await collect_turn(
        agent,
        content=FINISH_REVIEW_PROMPT,
        recipient=recipient,
        capture=capture,
        deadline_s=deadline_s,
    )
    return parse(capture.raw_output), True


def _log_budget_skip(
    template_name: str,
    model: str | None,
    stop_reason: str | None,
    max_output_tokens: int | None,
) -> None:
    _logger.warning(
        "%s review (model=%s) ended without writing the review and its output budget "
        "ran out (stop reason: %s; budget: %s); not asking again",
        template_name,
        model or "(default)",
        stop_reason,
        describe_budget(max_output_tokens),
    )


# "pr" (slice 382, design D4): a pr input value is rendered text from the builder, never a
# file path; without this, the "is this a real path" check below could read a real file
# named inside a PR body off disk and inject it (Scope corrections table, design row 3).
_SKIP_KEYS = {"cwd", "diff", "files", "pr"}
#: The ``key`` an injected conventions file is recorded under in the read record.
CONVENTIONS_KEY = "conventions"
INJECT_CONVENTIONS_KEY = "review.inject_conventions"


def _truncate(content: str, label: str, max_file_size: int) -> str:
    """Truncate content exceeding *max_file_size* with a message."""
    if len(content) <= max_file_size:
        return content
    _logger.warning("Truncated %s (%d bytes)", label, len(content))
    return (
        content[:max_file_size] + f"\n\n[truncated at {max_file_size // 1000}KB"
        " — file too large for API review]"
    )


class InjectedPrompt(NamedTuple):
    """Result of :func:`_inject_file_contents`: the prompt, diff coverage (slice 927),
    and which conventions file was injected (slice 935 D7)."""

    prompt: str
    diff: DiffInjection | None
    conventions: ConventionsSource
    #: Every input file whose text went into the prompt (#382): proof of what was given.
    files: tuple[InjectedFile, ...] = ()


def _inject_file_contents(
    prompt: str,
    inputs: dict[str, str],
    exclude_patterns: list[str] | None = None,
    *,
    include_bodies: bool = True,
    convention_root: str | None = None,
    whole_documents: bool = False,
) -> InjectedPrompt:
    """Inject file contents into the prompt for providers that can't read files.

    Iterates input values, checks if each is a real file path via
    Path.is_file(), and appends file contents as fenced code blocks.
    Skips keys in _SKIP_KEYS (e.g. cwd, diff, files) and non-file values.
    Also handles special 'diff' and 'files' inputs for code reviews.

    Size caps are read from config (review.max_file_size_bytes,
    review.max_total_injection_bytes) so they can be raised for
    large-context models rather than hardcoded (issue #19).

    The conventions file (AGENTS.md, CLAUDE.md or .claude/CLAUDE.md, slice 935
    D2) is read from convention_root when given (slice 382, design D1) — e.g. a
    PR review's scratch worktree holds the code under review, but conventions
    must still come from the trusted checkout. None (the default) reads from
    inputs["cwd"]. A conventions file that exists but can't be read raises.

    ``whole_documents`` (#382) is for document reviews: the ``input`` and ``against``
    files are injected in full regardless of ``include_bodies``, with no size limit of any
    kind. A document that is missing or unreadable raises ``ReviewDocumentError``.
    """
    cwd_for_config = inputs.get("cwd", ".")
    max_file_size = get_config("review.max_file_size_bytes", cwd=cwd_for_config)
    if not isinstance(max_file_size, int):
        raise TypeError(f"review.max_file_size_bytes config value is not an int: {max_file_size!r}")
    max_total_injection = get_config("review.max_total_injection_bytes", cwd=cwd_for_config)
    if not isinstance(max_total_injection, int):
        raise TypeError(
            f"review.max_total_injection_bytes config value is not an int: {max_total_injection!r}"
        )

    injections: list[str] = []
    injected_files: list[InjectedFile] = []
    total_size = 0

    def _add_injection(label: str, content: str, *, cap: bool = True) -> bool:
        """Add content to injections, respecting total limit. Returns False if full.

        ``cap=False`` is for content already capped per file (the diff, #278).
        """
        nonlocal total_size
        if cap:
            content = _truncate(content, label, max_file_size)
        file_size = len(content)
        if total_size + file_size > max_total_injection:
            _logger.warning(
                "Total injection limit reached (%dKB), skipping %s",
                max_total_injection // 1000,
                label,
            )
            return False
        total_size += file_size
        injections.append(f"### {label}\n\n```\n{content}\n```")
        return True

    # Inject file contents for regular input keys. Skipped when the run has a reader
    # tool: the model fetches bodies on demand. The diff below is injected either way —
    # it is not a file body, and no read-only tool can reconstruct it (issue #81).
    if whole_documents:
        # No size limit and no charge against the total: a document under review is never
        # cut or skipped, and its size never crowds out the diff or the conventions file.
        for key, doc_path, content in read_review_documents(inputs):
            injections.append(
                f"### {key}: {doc_path.name} (complete, {NUMBERED_NOTE})\n\n"
                f"```\n{number_lines(content)}\n```"
            )
            injected_files.append(
                injected_file(key, str(doc_path), content, injected_chars=len(content))
            )

    for key, value in inputs.items() if include_bodies else ():
        if key in _SKIP_KEYS or (whole_documents and key in FILE_INPUT_KEYS):
            continue

        path = Path(value)
        if not path.is_file():
            # input/against are always document paths; skipping one means
            # the model reviews a document it never saw (issue #18). The
            # CLI/pipeline boundaries hard-fail first — this is the last
            # observable signal for direct callers that bypass them.
            if key in FILE_INPUT_KEYS:
                _logger.warning(
                    "Review input '%s' file not found, content not injected: %s",
                    key,
                    value,
                )
            continue

        try:
            content = path.read_text()
        except OSError as exc:
            _logger.warning("Failed to read %s: %s", path, exc)
            continue

        if not _add_injection(f"{key}: {path.name}", content):
            break
        injected_files.append(
            injected_file(key, str(path), content, injected_chars=min(len(content), max_file_size))
        )

    # Handle diff input — run git diff locally
    diff_ref = inputs.get("diff")
    diff_injection: DiffInjection | None = None
    if diff_ref is not None:
        diff_content = _run_git_diff(diff_ref, inputs.get("cwd", "."), exclude_patterns)
        if not diff_content:
            # D2: the review had a diff input but nothing changed. The model saw all
            # zero characters, which is not a truncation.
            diff_injection = DiffInjection(total_chars=0, injected_chars=0)
        else:
            # #278: review.max_file_size_bytes caps each file's section, not the whole diff.
            sections = split_diff_by_file(diff_content)
            capped_diff, file_record = cap_sections(sections, max_file_size)
            if any(f.cut for f in file_record):
                _logger.warning(
                    "Truncated diff for %s",
                    ", ".join(f.path for f in file_record if f.cut),
                )
            if _add_injection("Git Diff", capped_diff, cap=False):
                diff_injection = DiffInjection.from_files(file_record)
            else:
                # D3: dropped entirely by the total-injection limit. The model saw none of
                # it, the worst case of the same fact _add_injection already detected.
                diff_injection = DiffInjection.from_files(omit_all(sections))

    # Handle files glob input — resolve and inject matching files
    files_glob = inputs.get("files") if include_bodies else None
    if files_glob is not None:
        cwd = inputs.get("cwd", ".")
        _inject_glob_files(files_glob, cwd, _add_injection)

    # Inject the conventions file so the model can apply project conventions without
    # needing file-read tools (which one-shot API providers don't support).
    # Headings are demoted (H1→H3, H2→H4, etc.) so they fit the same visual
    # hierarchy as the injected rules content and don't dominate the prompt.
    conventions_root = Path(convention_root if convention_root is not None else inputs.get("cwd", "."))
    wanted = get_config(INJECT_CONVENTIONS_KEY, cwd=cwd_for_config)
    chosen = find_conventions(conventions_root).chosen if wanted else None
    if not wanted:
        _logger.info("%s is off; review runs without the conventions file", INJECT_CONVENTIONS_KEY)
        conventions = ConventionsSource.NONE
    elif chosen is None:
        _logger.info("No conventions file under %s; review runs without one", conventions_root)
        conventions = ConventionsSource.NONE
    else:
        conventions = chosen.source
        demoted = demote_headings(chosen.content, levels=2)
        if _add_injection(f"{chosen.source.value} (project conventions)", demoted):
            # Recorded as the file on disk; demoting headings adds characters, so the
            # cut test is made on the demoted text that was actually capped.
            source_chars = len(chosen.content)
            reached = source_chars if len(demoted) <= max_file_size else source_chars - 1
            injected_files.append(
                injected_file(CONVENTIONS_KEY, str(chosen.path), chosen.content, injected_chars=reached)
            )

    # #278: tell the reviewer which files of the diff it did not receive in full.
    cut_notice = describe_cut_files(diff_injection.files) if diff_injection else None
    if cut_notice:
        injections.insert(0, cut_notice)

    files = tuple(injected_files)
    if not injections:
        return InjectedPrompt(prompt, diff_injection, conventions, files)

    file_section = "\n\n## File Contents\n\n" + "\n\n".join(injections)
    return InjectedPrompt(prompt + file_section, diff_injection, conventions, files)


def _run_git_diff_filenames(
    ref: str,
    cwd: str,
    exclude_patterns: list[str] | None = None,
) -> set[str]:
    """Run `git diff --name-only` against *ref* and return filenames as a set.

    Returns an empty set if git fails or the diff is empty. Same exclusion
    handling as :func:`_run_git_diff`. Used by the parser's diff-membership
    location check (slice 904) — we need the file list separately from the
    diff body so the parser can verify finding locations without re-parsing
    the diff text.
    """
    cmd = ["git", "diff", "--name-only", ref]
    if exclude_patterns:
        cmd.append("--")
        cmd.append(".")
        cmd.extend(f":!{p}" for p in exclude_patterns)
    try:
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            **TEXT_DECODING,
            cwd=cwd,
            check=False,
        )
        if result.returncode != 0:
            _logger.warning("git diff --name-only failed: %s", result.stderr.strip())
            return set()
        return {line.strip() for line in result.stdout.splitlines() if line.strip()}
    except (FileNotFoundError, OSError) as exc:
        _logger.warning("Failed to run git diff --name-only: %s", exc)
        return set()


def _run_git_diff(
    ref: str,
    cwd: str,
    exclude_patterns: list[str] | None = None,
) -> str | None:
    """Run git diff against a ref and return the output.

    When *exclude_patterns* is provided, each pattern is passed as a
    git pathspec exclusion (``':!pattern'``), filtering matching files
    from the diff output.
    """
    cmd = ["git", "diff", ref]
    if exclude_patterns:
        cmd.append("--")
        cmd.append(".")
        cmd.extend(f":!{p}" for p in exclude_patterns)
    try:
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            **TEXT_DECODING,
            cwd=cwd,
            check=False,
        )
        if result.returncode != 0:
            _logger.warning("git diff failed: %s", result.stderr.strip())
            return None
        return result.stdout if result.stdout.strip() else None
    except (FileNotFoundError, OSError) as exc:
        _logger.warning("Failed to run git diff: %s", exc)
        return None


def _inject_glob_files(
    pattern: str,
    cwd: str,
    add_fn: Callable[[str, str], bool],
) -> None:
    """Resolve a glob pattern and inject matching file contents."""
    cwd_path = Path(cwd)
    matches = sorted(glob_mod.glob(pattern, root_dir=cwd_path))

    for match in matches:
        full_path = cwd_path / match
        if not full_path.is_file():
            continue
        try:
            content = full_path.read_text()
        except OSError as exc:
            _logger.warning("Failed to read %s: %s", full_path, exc)
            continue

        if not add_fn(f"file: {match}", content):
            break


def _prompt_log_dir() -> Path:
    return Path.home() / ".config" / "squadron" / "logs"


def _write_prompt_log(
    system_prompt: str,
    user_prompt: str,
    rules_content: str | None,
    model: str,
    profile: str,
    template_name: str,
    *,
    log_dir: Path | None = None,
) -> Path:
    """Write the full prompt payload to a timestamped markdown file.

    Returns the path of the written file.
    """
    target_dir = log_dir or _prompt_log_dir()
    target_dir.mkdir(parents=True, exist_ok=True)

    now = datetime.now(tz=UTC)
    ts_file = now.strftime("%Y%m%d-%H%M%S")
    ts_iso = now.isoformat()

    filename = f"review-prompt-{ts_file}.md"
    path = target_dir / filename

    rules_section = rules_content if rules_content else "None"
    content = (
        f"---\n"
        f"template: {template_name}\n"
        f"model: {model}\n"
        f"profile: {profile}\n"
        f"timestamp: {ts_iso}\n"
        f"---\n\n"
        f"# Review Prompt Log\n\n"
        f"## System Prompt\n\n{system_prompt}\n\n"
        f"## User Prompt\n\n{user_prompt}\n\n"
        f"## Injected Rules\n\n{rules_section}\n"
    )
    path.write_text(content)
    return path
