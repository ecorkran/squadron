"""Why an action failed, as a value rather than error text (slice 177 D4).

Stamped in ``ActionResult.metadata`` where the failure is decided, so a reader of run
state (the replay outcome reader) classifies failures without matching error messages.
An action that fails for any other reason carries no kind.
"""

from __future__ import annotations

from collections.abc import Mapping
from enum import StrEnum

from squadron.providers.errors import BudgetExhaustedError, ContextCeilingError
from squadron.providers.sdk.rate_limit import UsageLimitReached

#: ``ActionResult.metadata`` key holding a ``FailureKind`` value.
FAILURE_KIND_KEY = "failure_kind"
#: ``ActionResult.metadata`` key holding a used-up usage limit's reset time (Unix s, #248).
USAGE_LIMIT_RESETS_AT_KEY = "usage_limit_resets_at"
#: ``ActionResult.metadata`` key holding the final text of an agent that stopped to wait (#249).
AGENT_QUESTION_KEY = "agent_question"
#: ``ActionResult.metadata`` key holding that agent's whole reply; the question is only its tail.
AGENT_REPLY_KEY = "agent_reply"
#: ``ActionResult.metadata`` key holding the agent's final text when a dispatch wrote no artifact.
AGENT_TEXT_KEY = "agent_text"


class FailureKind(StrEnum):
    PROVIDER_ERROR = "provider_error"  # a dispatch's provider raised
    STALL = "stall"  # a dispatch produced no output within the stall bound (slice 174)
    ARTIFACT_MISSING = "artifact_missing"  # a phase dispatch wrote no artifact (slice 909/945)
    ARTIFACT_INVALID = "artifact_invalid"  # the artifact's frontmatter no longer parses (#385)
    COST_CAP = "cost_cap"  # the run's known spend crossed pipeline.max_cost_usd (slice 947)
    USAGE_LIMIT = "usage_limit"  # the account's usage limit is used up; the run pauses (#248)
    AGENT_QUESTION = "agent_question"  # no artifact, but the agent said something; pauses (#249)
    TOOL_ISOLATION = "tool_isolation"  # allowed_tools: [] on a provider that runs its own tools (949)
    UNFINISHED_TASKS = "unfinished_tasks"  # an implement dispatch stopped with unchecked items (#293)
    FIX_REPORT = "fix_report"  # the fix report is missing, defective, or blocked (slice 423)
    CONTEXT_CEILING = "context_ceiling"  # a dispatch could not be rotated under the ceiling (951)
    GIT_ENVIRONMENT = "git_environment"  # a git fault ended the run (#381)


#: Kinds that wait on something outside the run (a reset, an answer); the rest fail it.
_PAUSING_KINDS = frozenset(
    {
        FailureKind.USAGE_LIMIT.value,
        FailureKind.AGENT_QUESTION.value,
        FailureKind.UNFINISHED_TASKS.value,
    }
)
#: Pausing kinds whose step holds an agent's final text for a person to answer (#406).
AWAITS_ANSWER_KINDS = frozenset({FailureKind.AGENT_QUESTION.value, FailureKind.UNFINISHED_TASKS.value})


def pauses_run(metadata: Mapping[str, object]) -> bool:
    """Whether a failed action's kind pauses the run at its step rather than failing it.

    Waiting is the only fix for a used-up usage limit, and an agent that stopped short
    (no artifact, or task items left unchecked) needs an answer, so the step reruns on resume.
    """
    return metadata.get(FAILURE_KIND_KEY) in _PAUSING_KINDS


def usage_limit_stamp(exc: BaseException) -> dict[str, object]:
    """The metadata a used-up usage limit stamps on its action; empty for any other error."""
    if not isinstance(exc, UsageLimitReached):
        return {}
    return {
        FAILURE_KIND_KEY: FailureKind.USAGE_LIMIT.value,
        USAGE_LIMIT_RESETS_AT_KEY: exc.resets_at,
    }


def cost_cap_stamp(exc: BaseException) -> dict[str, object]:
    """The metadata a provider call stopped at the run's budget stamps; empty for any other error."""
    if not isinstance(exc, BudgetExhaustedError):
        return {}
    return {FAILURE_KIND_KEY: FailureKind.COST_CAP.value}


def context_ceiling_stamp(exc: BaseException) -> dict[str, object]:
    """The metadata a step that could not be rotated under the ceiling stamps; empty otherwise."""
    if not isinstance(exc, ContextCeilingError):
        return {}
    return {FAILURE_KIND_KEY: FailureKind.CONTEXT_CEILING.value}
