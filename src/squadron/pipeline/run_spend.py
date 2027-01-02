"""Per-invocation spend tally for the pipeline cost cap (slice 947 D3-D6).

``RunSpend`` sums the cost of every action's stamped usage record. The executor
adds after each action and compares the total with the cap from ``read_cost_cap``.
Pure bookkeeping: no I/O, no awaiting, so concurrent fan_out branches on one event
loop can share an instance.
"""

from __future__ import annotations

import logging
import math
from collections.abc import Mapping
from dataclasses import dataclass, field
from typing import cast

from squadron.config.keys import COST_CAP_KEY
from squadron.config.manager import get_config
from squadron.core.usage import UsageRecord
from squadron.providers.errors import BudgetExhaustedError

__all__ = ["CostCap", "RunSpend", "SpendTally", "read_cost_cap", "remaining_budget"]

_logger = logging.getLogger(__name__)


# Where a cap came from, named in its errors (#241: flag, then pipeline YAML, then config).
RUN_FLAG_SOURCE = "--max-cost"
PIPELINE_SOURCE = "pipeline max_cost_usd"


@dataclass(frozen=True)
class CostCap:
    """A dollar cap and the setting it came from."""

    usd: float
    source: str


def read_cost_cap(
    cwd: str, *, run_override: object = None, pipeline_cap: float | None = None
) -> CostCap | None:
    """The run's dollar cap, or ``None`` when nothing sets one (no cap).

    Precedence (#241): *run_override* (``sq run --max-cost``), then *pipeline_cap*
    (the YAML's ``max_cost_usd``), then the config key. Raises ``ValueError`` naming
    the source when the winning value is anything but a positive, finite number,
    so a mistyped cap fails the run at start.
    """
    if run_override is not None:
        return CostCap(positive_usd(run_override, RUN_FLAG_SOURCE), RUN_FLAG_SOURCE)
    if pipeline_cap is not None:
        return CostCap(positive_usd(pipeline_cap, PIPELINE_SOURCE), PIPELINE_SOURCE)
    value = get_config(COST_CAP_KEY, cwd=cwd)
    if value is None:
        return None
    return CostCap(positive_usd(value, COST_CAP_KEY), COST_CAP_KEY)


def positive_usd(value: object, source: str) -> float:
    # bool is an int subclass; True is not a dollar amount.
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{source} must be a positive number, got {value!r}")
    if not math.isfinite(value) or value <= 0:
        raise ValueError(f"{source} must be a positive number, got {value!r}")
    return float(value)


def remaining_budget(cap: CostCap | None, spent_usd: float) -> float | None:
    """The dollar budget left under *cap* for a session opening now, or ``None`` when uncapped.

    Raises ``BudgetExhaustedError`` naming the cap and the spend when nothing is left;
    no budget is ever substituted for a remainder that is not positive (slice 424 D9).
    """
    if cap is None:
        return None
    remainder = cap.usd - spent_usd
    if remainder <= 0:
        raise BudgetExhaustedError(
            f"run spent ${spent_usd:.2f} this invocation, at or over {cap.source} "
            f"${cap.usd:.2f}; raise the cap and resume to continue"
        )
    return remainder


@dataclass
class SpendTally:
    """What one ``sq run`` command has spent so far.

    A command that runs the pipeline once per item (``--flagged``) passes the same tally to
    each of those runs, so the cap is for the whole command (#488).
    """

    known_usd: float = 0.0
    cap_reached: bool = False  # nothing more may be spent: a further run would have no budget
    unreadable_steps: list[str] = field(default_factory=lambda: [])
    unpriced_aliases_warned: set[str | None] = field(default_factory=lambda: set())


class RunSpend:
    """Known LLM spend of one ``sq run`` invocation, kept in *tally*, against its cap."""

    def __init__(self, cap: CostCap | None, tally: SpendTally | None = None) -> None:
        self._cap = cap
        self._tally = tally if tally is not None else SpendTally()

    @property
    def known_usd(self) -> float:
        """Total of every action cost seen so far; actions with no cost are not in it."""
        return self._tally.known_usd

    def cap_error(self) -> str | None:
        """The failure text once known spend exceeds the cap; ``None`` while under it or uncapped."""
        if self._cap is None:
            return None
        if self._tally.unreadable_steps:
            # A capped run must not run on a tally it cannot trust: fail closed.
            return (
                f"cannot enforce {self._cap.source}: unreadable usage record from step(s) "
                f"{', '.join(self._tally.unreadable_steps)}"
            )
        if self.known_usd <= self._cap.usd:
            return None
        return (
            f"run spent ${self.known_usd:.2f} this invocation, over {self._cap.source} "
            f"${self._cap.usd:.2f}; raise the cap and resume to continue"
        )

    def mark_cap_reached(self) -> None:
        """Record that the cap stopped an action.

        The SDK stops a dispatch at its own count, so known spend can still be under the cap.
        """
        self._tally.cap_reached = True

    def add(self, raw_usage: object, *, step_name: str) -> None:
        """Fold one action's ``metadata[USAGE_KEY]`` into the total.

        ``None`` means the action spent nothing and adds nothing. An unreadable
        record is logged at ERROR and adds nothing: tallying must not crash the run.
        With a cap configured it also makes ``cap_error`` fail the run, since the
        tally can no longer be trusted.
        A record with no cost adds nothing and warns once per alias.
        """
        if raw_usage is None:
            return
        try:
            if not isinstance(raw_usage, Mapping):
                raise ValueError(f"usage is not a mapping: {raw_usage!r:.200}")
            record = UsageRecord.from_dict(cast("Mapping[str, object]", raw_usage))
        except ValueError:
            # Logged and not counted, the same posture as usage-stamp; a capped run
            # then fails in cap_error rather than running on an undercount.
            _logger.exception("step %s has an unreadable usage record; not counted in spend", step_name)
            self._tally.unreadable_steps.append(step_name)
            if self._cap is not None:
                self._tally.cap_reached = True
            return
        if record.cost_usd is None:
            self._warn_unpriced(step_name, record.alias)
            return
        self._tally.known_usd += record.cost_usd
        if self._cap is not None and self.known_usd >= self._cap.usd:
            self._tally.cap_reached = True

    def _warn_unpriced(self, step_name: str, alias: str | None) -> None:
        if alias in self._tally.unpriced_aliases_warned:
            return
        self._tally.unpriced_aliases_warned.add(alias)
        _logger.warning(
            "step %s (alias %s) reported no cost; the run's spend is a lower bound",
            step_name,
            alias,
        )
