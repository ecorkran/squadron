"""A code review done by Claude Code's own ``/code-review`` (slice 957 D3-D8).

``run_command_review`` stands where ``run_review_with_profile`` does for a recipe reviewer
that names a command: same arguments, same result. A run that did not review the diff
raises ``ReviewNotPerformedError`` and is never a PASS (D4).
"""

from __future__ import annotations

import asyncio
import json
import logging
import textwrap
from pathlib import Path

from pydantic import ValidationError

from squadron.core.models import AgentConfig, Effort
from squadron.core.usage import RunTelemetry, add_optional
from squadron.integrations.context_forge import DOCS_ROOT
from squadron.models.aliases import model_allows_tools as _alias_allows_tools
from squadron.providers.base import Agent
from squadron.providers.errors import ProviderError, ReviewNotPerformedError
from squadron.providers.loader import ensure_provider_loaded
from squadron.providers.profiles import get_profile
from squadron.providers.registry import get_provider
from squadron.review.agent_call import run_agent_call
from squadron.review.cited_paths import check_cited_paths
from squadron.review.command_review.answer import CommandAnswer, to_review_findings
from squadron.review.command_review.config import command_agent_config
from squadron.review.command_review.request import (
    CODE_REVIEW_COMMAND,
    command_exclusions,
    command_line,
)
from squadron.review.git_utils import EmptyDiffError, EmptyScopeCase, EmptyScopeError, changed_paths
from squadron.review.models import CommandRun, ReviewResult, VerdictSource
from squadron.review.parsers import verdict_from_findings
from squadron.review.rounds.earlier import EARLIER_FINDINGS_INPUT
from squadron.review.templates import ReviewTemplate
from squadron.review.turn_capture import TurnCapture, collect_turn

_logger = logging.getLogger(__name__)

#: The command is sent once more when a run ended normally without an answer (D4).
_MAX_ATTEMPTS = 2
#: How much of the CLI's own reply an error message quotes.
_REPLY_CHARS = 300


async def run_command_review(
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
    """Review ``inputs["diff"]`` with the command and return its findings.

    The arguments are ``run_review_with_profile``'s. ``rules_content`` and
    ``convention_root`` are not sent: the command reads the checkout's CLAUDE.md files by
    itself (D6). Setting sources are always empty and the tools are always D7's.
    """
    del rules_content, convention_root, setting_sources_override
    if no_tools:
        raise ValueError(f"{CODE_REVIEW_COMMAND} reads the diff with tools; it cannot run without")
    if allowed_tools is not None:
        _logger.warning(
            "%s review: the step's allowed_tools do not apply to Claude Code's /%s, "
            "whose tools squadron fixes",
            template.name,
            CODE_REVIEW_COMMAND,
        )
    diff_range = inputs["diff"]
    cwd = inputs.get("cwd", ".")
    exclusions = await asyncio.to_thread(_exclusions, template, diff_range, cwd)
    line = command_line(
        effort=effort,
        diff_range=diff_range,
        exclusions=exclusions,
        earlier_findings=inputs.get(EARLIER_FINDINGS_INPUT),
        ruling=ruling,
    )
    _logger.debug("%s review sends: %s", template.name, line)

    provider_profile = get_profile(profile)
    ensure_provider_loaded(provider_profile.provider)
    provider = get_provider(provider_profile.provider)
    resolved_model = model if model is not None else template.model
    config = command_agent_config(
        cwd=cwd,
        profile=provider_profile,
        model=resolved_model,
        model_allows_tools=(
            model_allows_tools
            if model_allows_tools is not None
            else _alias_allows_tools(resolved_model)
        ),
        effort=effort,
        max_output_tokens=max_output_tokens,
    )

    async def turns(agent: Agent, capture: TurnCapture, deadline_s: float) -> ReviewResult:
        try:
            answer = await _attempt(agent, line, config, capture, deadline_s)
        except ProviderError as exc:
            _add_spent(exc, capture)
            raise
        # Off the loop: it looks up and reads the cited files.
        return await asyncio.to_thread(
            _review_result, answer, capture, template=template, inputs=inputs, config=config
        )

    result = await run_agent_call(
        provider,
        config,
        turns,
        review_name=template.name,
        alias=alias,
        pricing_warned=pricing_warned,
    )
    result.profile = profile
    _logger.info(
        "%s review: %d of the command's %d tool call(s) failed or were refused",
        template.name,
        result.failed_tool_calls or 0,
        result.tool_calls_made or 0,
    )
    if verbosity >= 2:
        result.user_prompt = line
    return result


def _exclusions(template: ReviewTemplate, diff_range: str, cwd: str) -> list[str]:
    """What the command leaves out of *diff_range* (D5); raises when nothing is left.

    The docs root is excluded unless every reviewable file is under it.
    """
    patterns = template.diff_exclude_patterns
    without_docs = command_exclusions(patterns, exclude_docs=True)
    choices = [without_docs] if (Path(cwd) / DOCS_ROOT).is_dir() else []
    for exclusions in (*choices, command_exclusions(patterns, exclude_docs=False)):
        files = changed_paths(diff_range, cwd, exclusions)
        if files is None:
            _logger.warning("%s review: git could not list the files of %s", template.name, diff_range)
            raise EmptyScopeError(
                f"Cannot review {diff_range!r}: git could not compute that range.",
                case=EmptyScopeCase.UNCOMPUTABLE,
            )
        if files:
            return exclusions
    raise EmptyDiffError(
        f"{template.name} review resolved diff '{diff_range}' to no changed files; "
        "refusing to run a review with nothing to review"
    )


async def _attempt(
    agent: Agent, line: str, config: AgentConfig, capture: TurnCapture, deadline_s: float
) -> CommandAnswer:
    """Send the command until a subagent answers, twice at most, and check the answer (D4)."""
    for attempt in range(1, _MAX_ATTEMPTS + 1):
        capture.command_answer = capture.result_text = None
        succeeded_before = _successful_calls(capture)
        await collect_turn(
            agent, content=line, recipient=config.name, capture=capture, deadline_s=deadline_s
        )
        if capture.result_text is None:
            raise _not_performed("the reply ended before its result message", capture)
        if capture.command_answer is not None:
            # The capture sums over attempts; only the answering one can have read the diff.
            return _checked(capture, _successful_calls(capture) - succeeded_before)
        if attempt < _MAX_ATTEMPTS:
            _logger.warning(
                "/%s (model=%s) ended without a structured answer; sending it once more",
                CODE_REVIEW_COMMAND,
                config.model or "(default)",
            )
    raise _not_performed("no reviewer gave a structured answer", capture)


def _successful_calls(capture: TurnCapture) -> int:
    return (capture.tool_calls_made or 0) - (capture.failed_tool_calls or 0)


def _checked(capture: TurnCapture, successful_calls: int) -> CommandAnswer:
    """The capture's answer, when it is one and comes from a run that read the diff."""
    try:
        answer = CommandAnswer.model_validate(capture.command_answer)
    except ValidationError as exc:
        first = exc.errors()[0]
        where = ".".join(str(part) for part in first["loc"])
        reason = f"the answer does not match the schema ({where}: {first['msg']})"
        raise _not_performed(reason, capture) from exc
    if not answer.diff_read:
        raise _not_performed("the reviewer says it did not read the diff", capture)
    if successful_calls <= 0:
        raise _not_performed("no tool call succeeded, so the diff was not read", capture)
    return answer


def _not_performed(reason: str, capture: TurnCapture) -> ReviewNotPerformedError:
    message = f"/{CODE_REVIEW_COMMAND} did not review the diff: {reason}"
    if capture.result_text:
        reply = textwrap.shorten(capture.result_text, _REPLY_CHARS, placeholder=" ...")
        message = f"{message}. Claude Code's reply: {reply}"
    return ReviewNotPerformedError(message)


def _add_spent(error: ProviderError, capture: TurnCapture) -> None:
    """Add what the finished attempts spent to *error*, which knows at most its own (D4)."""
    error.tool_calls_made = add_optional(error.tool_calls_made, capture.tool_calls_made)
    if capture.turns is None and capture.cost_usd is None and not capture.usage.reported:
        return
    spent = RunTelemetry(
        turns=capture.turns or 0,
        reasoning_chars=capture.reasoning_chars or 0,
        usage=capture.usage,
        cost_usd=capture.cost_usd,
    )
    error.telemetry = spent if error.telemetry is None else spent.plus(error.telemetry)


def _review_result(
    answer: CommandAnswer,
    capture: TurnCapture,
    *,
    template: ReviewTemplate,
    inputs: dict[str, str],
    config: AgentConfig,
) -> ReviewResult:
    """The answer as a review; ``run_agent_call`` stamps what the call was and cost."""
    root = Path(inputs.get("cwd", "."))
    findings = to_review_findings(answer.findings, root)
    check_cited_paths(findings, root, template_name=template.name)
    assert config.effort is not None  # command_line refused a missing effort
    return ReviewResult(
        verdict=verdict_from_findings(findings),
        verdict_source=VerdictSource.DERIVED,
        findings=findings,
        raw_output=json.dumps(capture.command_answer, indent=2, ensure_ascii=False),
        template_name=template.name,
        input_files=inputs,
        model=config.model,
        categories_normalized=True,
        injected_files=(),
        command=CommandRun(CODE_REVIEW_COMMAND, config.effort, capture.cli_version),
    )
