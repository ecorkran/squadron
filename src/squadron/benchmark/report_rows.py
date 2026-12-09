"""Number and label formatting shared by the benchmark reports (slice 425 D13)."""

from __future__ import annotations

import json
import statistics
from collections.abc import Mapping, Sequence

NOT_MEASURED = "not measured"
NO_VALUE = "–"
EFFORT_NOT_SENT = "effort not sent"


def _profile_and_effort(profile: str | None, effort_sent: str | None) -> str:
    """``profile, effort high``: the part of a config's name that is not its label."""
    effort = EFFORT_NOT_SENT if effort_sent is None else f"effort {effort_sent}"
    return f"{profile or 'no profile'}, {effort}"


def mean_or_none(values: Sequence[float]) -> float | None:
    return statistics.fmean(values) if values else None


def fmt_fraction(value: float | None) -> str:
    return NO_VALUE if value is None else f"{value:.2f}"


def fmt_signed(value: float | None, missing: str = NOT_MEASURED) -> str:
    return missing if value is None else f"{value:+.2f}"


def fmt_usd(value: float | None) -> str:
    return NO_VALUE if value is None else f"${value:.2f}"


def fmt_counts(counts: Mapping[str, int]) -> str:
    return ", ".join(f"{kind} {n}" for kind, n in sorted(counts.items())) or NO_VALUE


def identity_label(identity_text: str) -> str:
    """A short name for a config from its canonical identity text (``RowKey.identity_text``)."""
    model, profile, effort, *_ = json.loads(identity_text)
    return f"{model} ({_profile_and_effort(profile, effort)})"
