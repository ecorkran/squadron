"""The pairs of each case and where each stands, from stored records only (slice 428 D11).

Pairs come from ``diff_pairs.pairs_for``; a pair's state is read off the records the judge
left: a judgment (or forfeit) means judged, an over-size record means over size. A harness
absence skips a pair and a missing before-review result makes it unknown, as the judge
decides them. A pair that has no record and two present sides is *unchanged* when the
normalized diffs are identical and *pending* otherwise. Normalized diffs are compared by the
sha256 the judge's sidecars use. The reference's is read off the case's other judgments, since
the report never reads the repository: a case none of whose pairs against the shipped code was
judged has no reference hash, so such a pair stays pending (visibly, never silently).
"""

from __future__ import annotations

import hashlib
import logging
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass

from squadron.benchmark.diff_normalize import normalize
from squadron.benchmark.diff_pairs import (
    FIRST_REVIEW_SUFFIX,
    REFERENCE_PREFIX,
    Contestant,
    ContestantKind,
    Pair,
    ReplayInput,
    contestants_for,
    pairs_for,
)
from squadron.benchmark.h2h_report_models import ReportPairState
from squadron.metrology.benchmark_models import BenchmarkCase
from squadron.metrology.benchmark_replay_enums import AbsenceClass
from squadron.metrology.benchmark_replay_models import DiffRef, ImplementationReplay
from squadron.metrology.replay_models import PairOutcome
from squadron.metrology.slice_case_models import DiffJudgment, OverSizePair

_logger = logging.getLogger(__name__)
DiffReader = Callable[[str], bytes | None]
#: The placeholder diff bytes ``contestants_for`` takes; pairing reads none of them.
_NO_BYTES = b""


@dataclass(frozen=True)
class PairView:
    """One pair of a case, its state, and the judge's record of it."""

    pair: Pair
    state: ReportPairState
    judgment: DiffJudgment | None = None

    @property
    def outcome(self) -> PairOutcome | None:
        return None if self.judgment is None else self.judgment.outcome

    @property
    def scored(self) -> bool:
        """In the ranking: judged or forfeited, between writers or against the shipped code."""
        return (
            self.state in (ReportPairState.JUDGED, ReportPairState.FORFEIT)
            and not self.pair.before_after
            and self.outcome is not PairOutcome.INVALID
        )


def _pair_key(a: str, b: str) -> frozenset[str]:
    return frozenset((a, b))


def normalized_hash(diff: bytes) -> str:
    """The sidecar key the judge stores a diff's normalized text under."""
    return hashlib.sha256(normalize(diff).text.encode("utf-8")).hexdigest()


def reference_hash(judgments: Sequence[DiffJudgment]) -> str | None:
    """The shipped diff's normalized hash, from any judgment that has the shipped code as a side."""
    for judgment in judgments:
        if judgment.b.startswith(REFERENCE_PREFIX) and judgment.b_diff is not None:
            return judgment.b_diff
        if judgment.a.startswith(REFERENCE_PREFIX) and judgment.a_diff is not None:
            return judgment.a_diff
    return None


def _inputs(replays: Sequence[tuple[str, ImplementationReplay]]) -> list[ReplayInput]:
    return [
        ReplayInput(
            record_id,
            replay,
            # A committed replay with no diff must reach the guard in ``contestants_for``
            # and raise, not pass as a present side that is later read as pending.
            _NO_BYTES if replay.absence is None and replay.diff is not None else None,
            _NO_BYTES if replay.first_review_diff is not None else None,
        )
        for record_id, replay in replays
    ]


class _Hashes:
    """Normalized hashes of each present contestant's diff, read on demand."""

    def __init__(
        self,
        replays: Sequence[tuple[str, ImplementationReplay]],
        reference: str | None,
        read: DiffReader,
    ) -> None:
        self._refs: dict[str, DiffRef | None] = {}
        for record_id, replay in replays:
            self._refs[record_id] = replay.diff
            self._refs[f"{record_id}{FIRST_REVIEW_SUFFIX}"] = replay.first_review_diff
        self._reference = reference
        self._read = read

    def of(self, contestant: Contestant) -> str | None:
        if contestant.kind is ContestantKind.REFERENCE:
            return self._reference
        ref = self._refs.get(contestant.ref)
        if ref is None:
            return None
        raw = self._read(ref.sha256)
        if raw is None:
            _logger.warning("diff %s of %s is not in the store", ref.sha256, contestant.ref)
            return None
        return normalized_hash(raw)


def _state(
    pair: Pair,
    recorded: Mapping[frozenset[str], DiffJudgment],
    over_size: set[frozenset[str]],
    hashes: _Hashes,
) -> tuple[ReportPairState, DiffJudgment | None]:
    if AbsenceClass.HARNESS in (pair.a.absence_class, pair.b.absence_class):
        return ReportPairState.SKIPPED, None
    if pair.before_after and (pair.b.absence is not None or pair.a.diff is None):
        return ReportPairState.UNKNOWN, None
    key = _pair_key(pair.a.ref, pair.b.ref)
    if key in recorded:
        judgment = recorded[key]
        return (ReportPairState.FORFEIT if judgment.forfeit else ReportPairState.JUDGED), judgment
    if key in over_size:
        return ReportPairState.OVER_SIZE, None
    if pair.a.present and pair.b.present:
        first, second = hashes.of(pair.a), hashes.of(pair.b)
        if first is not None and first == second:
            return ReportPairState.UNCHANGED, None
    return ReportPairState.PENDING, None


def case_pair_views(
    case: BenchmarkCase,
    replays: Sequence[tuple[str, ImplementationReplay]],
    judgments: Sequence[DiffJudgment],
    over_size: Sequence[OverSizePair],
    read_diff: DiffReader,
) -> list[PairView]:
    """Every pair of one case with its state; *replays* and the records are the case's own."""
    pairs = pairs_for(contestants_for(case, _inputs(replays), _NO_BYTES))
    recorded = {_pair_key(j.a, j.b): j for j in judgments}
    over = {_pair_key(o.a, o.b) for o in over_size}
    hashes = _Hashes(replays, reference_hash(judgments), read_diff)
    return [PairView(pair, *_state(pair, recorded, over, hashes)) for pair in pairs]


def expected_replays(configs: Sequence[str], samples: int) -> set[tuple[str, int]]:
    """The ``(alias, sample)`` pairs a case's replays must cover; samples count from 0."""
    return {(alias, sample) for alias in configs for sample in range(samples)}


def case_complete(
    expected: set[tuple[str, int]],
    replays: Sequence[tuple[str, ImplementationReplay]],
    views: Sequence[PairView],
) -> bool:
    """Every expected replay is recorded and no pair is pending."""
    recorded = {(replay.config.alias, replay.sample) for _, replay in replays}
    return expected <= recorded and all(view.state is not ReportPairState.PENDING for view in views)
