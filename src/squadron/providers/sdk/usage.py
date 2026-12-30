"""Reading usage, turns, and cost off Claude SDK messages (slice 175 D1, D2; slice 951 D3).

The only code that knows the SDK's usage key names. The ``usage`` dict is passed through
from the CLI untyped, so every value is read defensively: a malformed one becomes ``None``
with a WARNING and its siblings are kept. Spend is read from the ``ResultMessage``'s
top-level ``usage`` alone (D2), except for a command run, whose ``usage`` is all zeros:
that one is read from ``model_usage`` (slice 957 D3). Per-message usage is read for
context size only (slice 951 D3 supersedes slice 175 D2 for that purpose).
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, cast

from claude_agent_sdk import AssistantMessage, ResultMessage

from squadron.core.usage import TokenUsage, add_optional
from squadron.logging import get_logger

_log = get_logger("squadron.providers.sdk.usage")

_INPUT = "input_tokens"
_CACHE_READ = "cache_read_input_tokens"
_CACHE_WRITE = "cache_creation_input_tokens"
_OUTPUT = "output_tokens"
# Keys of one model's entry in ``model_usage``.
_MODEL_INPUT = "inputTokens"
_MODEL_CACHE_READ = "cacheReadInputTokens"
_MODEL_CACHE_WRITE = "cacheCreationInputTokens"
_MODEL_OUTPUT = "outputTokens"
_WINDOW = "rawMaxTokens"  # key in the get_context_usage() response


def read_result_usage(msg: ResultMessage) -> tuple[TokenUsage | None, int | None, float | None]:
    """Return ``(tokens, turns, total_cost_usd)`` from one result; each ``None`` when unreported.

    The cost is the session's running total, not this result's spend: pass it through
    the connection's ``SessionCostMeter``.

    D1 mapping: ``prompt`` counts every input token, so it is ``input_tokens`` plus both
    cache classes; ``prompt`` is ``None`` only when ``input_tokens`` is missing. The SDK
    reports no reasoning split, so ``reasoning`` stays ``None``.
    """
    turns = _strict_int(msg.num_turns)
    raw_cost: object = msg.total_cost_usd
    cost = (
        float(raw_cost)
        if isinstance(raw_cost, int | float) and not isinstance(raw_cost, bool)
        else None
    )
    if msg.usage is None:
        return None, turns, cost
    usage: dict[str, Any] = msg.usage
    uncached = _usage_int(usage, _INPUT)
    cached = _usage_int(usage, _CACHE_READ)
    cache_write = _usage_int(usage, _CACHE_WRITE)
    tokens = TokenUsage(
        prompt=_prompt_total(uncached, cached, cache_write),
        cached=cached,
        cache_write=cache_write,
        completion=_usage_int(usage, _OUTPUT),
    )
    return tokens, turns, cost


def read_command_usage(msg: ResultMessage) -> TokenUsage | None:
    """The tokens of every model in ``model_usage``; ``None`` when it reports none.

    A running total for the connection, like the cost: pass it through the connection's
    ``SessionTokenMeter``.
    """
    by_model: dict[str, Any] = msg.model_usage or {}
    total = TokenUsage()
    for model, entry in by_model.items():
        if not isinstance(entry, dict):
            _log.warning("SDK result model_usage for %s is not a mapping: %.200r", model, entry)
            continue
        counts = cast("dict[str, Any]", entry)
        uncached = _usage_int(counts, _MODEL_INPUT)
        cached = _usage_int(counts, _MODEL_CACHE_READ)
        cache_write = _usage_int(counts, _MODEL_CACHE_WRITE)
        total = total.plus(
            TokenUsage(
                prompt=_prompt_total(uncached, cached, cache_write),
                cached=cached,
                cache_write=cache_write,
                completion=_usage_int(counts, _MODEL_OUTPUT),
            )
        )
    return total if total.reported else None


def read_context_tokens(msg: AssistantMessage) -> tuple[int | None, bool]:
    """Return ``(tokens, malformed)``: the context one request sent, from its message usage.

    Same sum as the result's ``prompt`` (``input_tokens`` plus both cache classes), read
    with ``_strict_int`` and no logging: the caller logs ``malformed`` once per dispatch.
    ``tokens`` is ``None`` when the usage is missing or ``input_tokens`` is not an int. A
    malformed cache field adds nothing and sets ``malformed``.
    """
    usage: dict[str, Any] | None = msg.usage
    if usage is None:
        return None, False
    malformed = False
    counts: list[int | None] = []
    for key in (_INPUT, _CACHE_READ, _CACHE_WRITE):
        if key not in usage:
            counts.append(None)
            continue
        count = _strict_int(usage[key])
        malformed = malformed or count is None
        counts.append(count)
    uncached, cached, cache_write = counts
    return _prompt_total(uncached, cached, cache_write), malformed


def read_context_window(response: dict[str, Any]) -> int | None:
    """The model's window from a ``get_context_usage()`` response: ``rawMaxTokens`` or ``None``."""
    window = _strict_int(response.get(_WINDOW))
    if window is None or window <= 0:
        return None
    return window


def _prompt_total(uncached: int | None, cached: int | None, cache_write: int | None) -> int | None:
    """Every input token: uncached plus both cache classes; ``None`` without ``uncached``."""
    if uncached is None:
        return None
    return add_optional(add_optional(uncached, cached), cache_write)


@dataclass
class SessionCostMeter:
    """Turns ``total_cost_usd``, a running total for the CLI session, into per-result cost.

    One meter per SDK connection; replace it whenever the connection is replaced. A
    total below the last one means the CLI zeroed its totals (conversation reset), so
    the new total is charged in full.
    """

    last_total: float = 0.0

    def charge(self, total: float | None) -> float | None:
        """Cost spent since the previous result on this connection; ``None`` when unreported."""
        if total is None:
            return None
        if total < self.last_total:
            self.last_total = 0.0
        spent = total - self.last_total
        self.last_total = total
        return spent


@dataclass
class SessionTokenMeter:
    """``SessionCostMeter`` for the tokens of ``read_command_usage``, with the same rules."""

    last_total: TokenUsage = field(default_factory=TokenUsage)

    def charge(self, total: TokenUsage | None) -> TokenUsage | None:
        """Tokens spent since the previous result on this connection; ``None`` when unreported."""
        if total is None:
            return None
        last = self.last_total
        if (total.prompt or 0) < (last.prompt or 0) or (total.completion or 0) < (last.completion or 0):
            last = TokenUsage()
        self.last_total = total
        return TokenUsage(
            prompt=_since(last.prompt, total.prompt),
            cached=_since(last.cached, total.cached),
            cache_write=_since(last.cache_write, total.cache_write),
            completion=_since(last.completion, total.completion),
        )


def _since(last: int | None, total: int | None) -> int | None:
    return None if total is None else total - (last or 0)


def _usage_int(usage: dict[str, Any], key: str) -> int | None:
    """One count from the usage dict; a missing key is ``None``, a malformed one warns."""
    if key not in usage:
        return None
    value = usage[key]
    count = _strict_int(value)
    if count is None:
        _log.warning("SDK result usage field %s is not an int: %.200r", key, value)
    return count


def _strict_int(value: object) -> int | None:
    """``value`` when it is an int (bool is not), else ``None``."""
    if isinstance(value, bool) or not isinstance(value, int):
        return None
    return value
