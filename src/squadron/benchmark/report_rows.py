"""Number and label formatting shared by the benchmark reports (slice 425 D13)."""

from __future__ import annotations

import statistics
from collections.abc import Mapping, Sequence

NOT_MEASURED = "not measured"
NO_VALUE = "–"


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
