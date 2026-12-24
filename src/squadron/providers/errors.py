"""Shared exception hierarchy for all provider implementations."""

from __future__ import annotations

from squadron.core.usage import CostBasis, RunTelemetry
from squadron.providers.redaction import redact_account_ids


class ProviderError(Exception):
    """Base exception for all provider errors.

    ``tool_calls_made`` rides the error so a failure that produces no response
    can still be told apart from one that never had tools: "given tools, said
    nothing" and "ran without tools" look identical in an artifact otherwise
    (slice 265 D5). ``None`` means the raiser had no count to offer.

    ``telemetry`` and ``duration_seconds`` carry what the run cost before it failed
    (slice 931 D12): the agent attaches the first, ``review_client`` the second, so a
    failure artifact records turns, tokens, and wall-clock like a success does.
    ``cost_usd`` and ``cost_basis`` are the run's resolved cost (slice 175 D3), set by
    ``review_client`` beside ``duration_seconds``; ``None`` when no cost is known.

    Account ids are removed from the message here, so no provider has to remember to.
    """

    def __init__(
        self,
        *args: object,
        tool_calls_made: int | None = None,
        telemetry: RunTelemetry | None = None,
        duration_seconds: float | None = None,
    ) -> None:
        super().__init__(*(redact_account_ids(a) if isinstance(a, str) else a for a in args))
        self.tool_calls_made = tool_calls_made
        self.telemetry = telemetry
        self.duration_seconds = duration_seconds
        self.cost_usd: float | None = None
        self.cost_basis: CostBasis | None = None


class EmptyFinalTurnError(ProviderError):
    """The model ended its turn with no text and no tool calls.

    The turn's telemetry rides the error because ``collect_turn`` cannot fold it after a
    raise (slice 924 D7). ``reasoning_chars`` is the empty turn's own, which diagnoses it;
    the run's total rides the inherited ``telemetry`` (slice 931 D8).
    """

    def __init__(
        self,
        message: str,
        *,
        finish_reason: str | None,
        reasoning_chars: int,
        tool_calls_made: int,
        failed_tool_calls: int,
    ) -> None:
        super().__init__(message, tool_calls_made=tool_calls_made)
        self.finish_reason = finish_reason
        self.reasoning_chars = reasoning_chars
        self.failed_tool_calls = failed_tool_calls


class ProviderAuthError(ProviderError):
    """Authentication or credential errors."""


class ProviderAPIError(ProviderError):
    """Errors from the underlying LLM API (rate limits, server errors, etc.)."""

    def __init__(self, message: str, status_code: int | None = None) -> None:
        super().__init__(message)
        self.status_code = status_code


class BudgetExhaustedError(ProviderAPIError):
    """The provider stopped a call at the dollar budget the run gave it (slice 424 D9).

    Distinct from a generic API error so the dispatch can stamp ``failure_kind:
    cost_cap`` and the run ends failed at the cap, not as a provider fault.
    """


class ContextCeilingError(ProviderError):
    """A step's session could not be rotated to stay under the context ceiling (slice 951 D8).

    Distinct from a generic provider error so the dispatch can stamp ``failure_kind:
    context_ceiling``. It lives here, not beside the gauge, so ``failure_kind`` does not
    import the gauge module.
    """


class ProviderRateLimitError(ProviderError):
    """The provider rate-limited the request and retries were exhausted.

    Distinct from a generic ``ProviderError`` so callers can tell "slow
    down and try later" from "this run was malformed". A long unattended
    campaign should pause on this rather than burning its remaining work
    on requests that will fail identically.
    """


class ProviderTimeoutError(ProviderError):
    """Request timeout errors."""


class ReviewNotPerformedError(ProviderError):
    """A command review ended without having reviewed the diff (slice 957 D4).

    The call itself did not fail, so nothing else says so: without this, a run that read
    nothing or was answered by a stand-in would look like a review with no findings.
    """
