"""The step's context report, written to step metadata as the ``context`` block (slice 951).

One report per step absorbs the counters of every dispatch and summary capture the step
makes on its session, across rotations.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from squadron.pipeline.context_ceiling import ContextGauge, ContextLimits


@dataclass
class ContextReport:
    """The step's accumulator, written to step metadata as the ``context`` block.

    One per step, a local of the dispatch action. ``absorb`` takes each dispatch's
    counters off the gauge; the rotation loop counts ``rotations`` itself.
    """

    requests: int = 0
    peak_tokens: int = 0
    tokens_sum: int = 0
    rotations: int = 0
    ceiling_rotations: int = 0
    window: int | None = None
    limits: ContextLimits | None = None
    last_tokens: int | None = None
    # Step totals of the session's per-dispatch background counters; not in the block.
    background_tasks_waited: int = 0
    background_tasks_stopped: int = 0
    background_shells_running: int = 0

    def absorb(self, gauge: ContextGauge) -> None:
        """Take the gauge's counters and zero them, so absorbing twice adds nothing."""
        self.requests += gauge.requests
        self.tokens_sum += gauge.tokens_sum
        self.peak_tokens = max(self.peak_tokens, gauge.peak_tokens)
        if gauge.window is not None:
            self.window = gauge.window
        if gauge.limits is not None:
            self.limits = gauge.limits
        if gauge.last_tokens is not None:
            self.last_tokens = gauge.last_tokens
        gauge.requests = 0
        gauge.tokens_sum = 0
        gauge.peak_tokens = 0

    def add_background(self, waited: int, stopped: int, shells: int) -> None:
        """Add one call's background counters to the step totals."""
        self.background_tasks_waited += waited
        self.background_tasks_stopped += stopped
        self.background_shells_running += shells

    def to_dict(self) -> dict[str, int | None]:
        """The metadata block (design § Step metadata). Never raises."""
        limits, window = self.limits, self.window
        warn_tokens = (
            int(limits.warn_share * window) if limits is not None and window is not None else None
        )
        return {
            "window_tokens": window,
            "rotate_tokens": limits.rotate_tokens if limits is not None else None,
            "ceiling_tokens": limits.ceiling_tokens if limits is not None else None,
            "warn_tokens": warn_tokens,
            "requests": self.requests,
            "peak_tokens": self.peak_tokens,
            "mean_tokens": self.tokens_sum // self.requests if self.requests else None,
            "last_tokens": self.last_tokens,
            "rotations": self.rotations,
            "ceiling_rotations": self.ceiling_rotations,
        }


def stamp_context(metadata: dict[str, Any], report: ContextReport) -> None:
    """Write the step's ``context`` block into *metadata*."""
    metadata["context"] = report.to_dict()
