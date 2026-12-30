"""Paired per-case statistics for the benchmark report (slice 425 D14, D15).

Pure functions: no I/O, no store, no model. A case is the unit of difficulty, so configs are
compared on paired per-case differences, never on samples pooled across cases. 427 imports
``bootstrap_mean_interval`` for its recall intervals, so it takes plain floats.
"""

from __future__ import annotations

import hashlib
import math
import random
from collections.abc import Mapping, Sequence
from dataclasses import dataclass

from squadron.metrology.grade_models import PairVerdict

BOOTSTRAP_RESAMPLES = 10_000
MIN_PAIRED_CASES = 5
#: The percentile interval is the central 95%: 2.5% cut from each tail.
INTERVAL_TAIL = 0.025
_SEED_BYTES = 8
_SEED_SEPARATOR = "\0"


@dataclass(frozen=True)
class PairComparison:
    """One config pair over *n* cases: the mean difference and, with enough cases, its interval."""

    n: int
    mean: float
    low: float | None
    high: float | None
    verdict: PairVerdict


def paired_differences(a: Mapping[str, float], b: Mapping[str, float]) -> list[float]:
    """``a - b`` per case, in case-id order. Both must cover the same cases."""
    if a.keys() != b.keys():
        only = sorted(set(a) ^ set(b))
        raise ValueError(f"the two configs cover different cases: {only}")
    return [a[case_id] - b[case_id] for case_id in sorted(a)]


def pair_seed(benchmark_id: str, key_a: str, key_b: str) -> int:
    """A seed that depends only on the benchmark and the pair, not on the order given.

    The first 8 bytes of the sha256 of the benchmark id and the two config identity strings in
    sorted order. Never ``hash()``, which is salted per process.
    """
    text = _SEED_SEPARATOR.join([benchmark_id, *sorted([key_a, key_b])])
    return int.from_bytes(hashlib.sha256(text.encode("utf-8")).digest()[:_SEED_BYTES], "big")


def bootstrap_mean_interval(values: Sequence[float], seed: int) -> tuple[float, float]:
    """The percentile 95% interval of the mean of *values* over resampled cases.

    ``BOOTSTRAP_RESAMPLES`` resamples with replacement, drawn from a ``random.Random`` seeded
    with *seed* alone, so the same values and seed always give the same interval.
    """
    if not values:
        raise ValueError("an interval needs at least one value")
    rng = random.Random(seed)
    n = len(values)
    means = sorted(math.fsum(rng.choices(values, k=n)) / n for _ in range(BOOTSTRAP_RESAMPLES))
    low = means[int(INTERVAL_TAIL * BOOTSTRAP_RESAMPLES)]
    high = means[math.ceil((1 - INTERVAL_TAIL) * BOOTSTRAP_RESAMPLES) - 1]
    return low, high


def compare_pair(differences: Sequence[float], seed: int) -> PairComparison:
    """Judge one pair from its per-case differences (D14).

    Fewer than ``MIN_PAIRED_CASES`` cases is ``too_few_cases`` with no interval. An interval
    that contains zero is ``not_distinguishable``; otherwise the sign of the mean says who leads.
    """
    n = len(differences)
    mean = math.fsum(differences) / n if n else 0.0
    if n < MIN_PAIRED_CASES:
        return PairComparison(n, mean, None, None, PairVerdict.TOO_FEW_CASES)
    low, high = bootstrap_mean_interval(differences, seed)
    if low <= 0 <= high:
        return PairComparison(n, mean, low, high, PairVerdict.NOT_DISTINGUISHABLE)
    verdict = PairVerdict.A_AHEAD if mean > 0 else PairVerdict.B_AHEAD
    return PairComparison(n, mean, low, high, verdict)
