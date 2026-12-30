"""Contestants, pairing, pair states and forfeits for judging slice-case diffs (slice 428 D8, D14).

Pure: no I/O. A contestant is a replay's final result, the shipped code (the reference), or a
replay's before-review result. Pairs are the sample-matched cross-config comparisons of final
results, each final result against the shipped code, and each before-review result against its
own final result. Each pair has a state (``PairState``): a pair with a harness-absent side is
skipped, a config-absent side forfeits it, and neither is judged by a model.
"""

from __future__ import annotations

import itertools
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, replace
from datetime import datetime
from enum import StrEnum
from typing import NamedTuple

from squadron.benchmark.diff_normalize import normalize
from squadron.benchmark.grade_matrix import RowKey, row_key_of
from squadron.metrology.benchmark_models import BenchmarkCase
from squadron.metrology.benchmark_replay_enums import AbsenceClass, ProducerOutcome
from squadron.metrology.benchmark_replay_models import ImplementationReplay
from squadron.metrology.replay_models import JudgeRef, PairOutcome
from squadron.metrology.slice_case_models import DiffJudgment

REFERENCE_PREFIX = "reference:"
REFERENCE_LABEL = "reference"
#: Appended to a replay's record id to name its before-review result.
FIRST_REVIEW_SUFFIX = "@first-review"


class ContestantKind(StrEnum):
    REPLAY = "replay"
    REFERENCE = "reference"
    FIRST_REVIEW = "first_review"


class PairState(StrEnum):
    """What judging does with a pair; the first matching state wins (D8)."""

    JUDGE = "judge"  # two valid diffs that differ: both orders go to the judge
    FORFEIT = "forfeit"  # a writer-caused absence: recorded without a call
    SKIPPED = "skipped"  # a harness-caused absence: no record, in no score
    UNCHANGED = "unchanged"  # identical normalized diffs: no call, no record
    UNKNOWN = "unknown"  # a before/after pair with no before-review result: no record


class ReferenceAbsentError(Exception):
    """The reference diff is missing, so no pair of the case can be judged against it."""


class ReplayInput(NamedTuple):
    """One stored replay and its diff bytes (``None`` when it committed nothing)."""

    record_id: str
    replay: ImplementationReplay
    diff: bytes | None
    #: The before-review diff (``None`` when the replay stored none).
    first_review_diff: bytes | None = None


@dataclass(frozen=True)
class Contestant:
    ref: str  # a replay record id, or ``reference:<tip sha>``
    kind: ContestantKind
    label: str  # the config's alias, or ``reference``
    config: RowKey | None  # ``None`` for the reference
    sample: int | None  # ``None`` for the reference
    diff: bytes | None  # ``None`` when absent
    #: Why a replay is absent: its outcome (``no_commit``, ``cost_cap``, ``environment_failed``
    #: and so on). ``None`` when the replay produced a result.
    absence: ProducerOutcome | None = None
    #: Whose fault the absence is; ``None`` exactly when ``absence`` is.
    absence_class: AbsenceClass | None = None

    @property
    def present(self) -> bool:
        return self.absence is None


@dataclass(frozen=True)
class Pair:
    a: Contestant
    b: Contestant

    @property
    def versus_reference(self) -> bool:
        return self.b.kind is ContestantKind.REFERENCE

    @property
    def between_writers(self) -> bool:
        """Two writers' final results."""
        return self.a.kind is ContestantKind.REPLAY and self.b.kind is ContestantKind.REPLAY

    @property
    def before_after(self) -> bool:
        """A replay's before-review result against its own final result."""
        return self.a.kind is ContestantKind.FIRST_REVIEW


def contestants_for(
    case: BenchmarkCase, replays: Sequence[ReplayInput], reference_diff: bytes
) -> list[Contestant]:
    """Each replay's final result, the reference, then each replay's before-review result.

    A committed replay with no diff is a caller bug and raises ``ValueError``; an absent
    replay (either class) is a contestant carrying its absence.
    """
    found = [_replay_contestant(item) for item in replays]
    found.append(
        Contestant(
            ref=f"{REFERENCE_PREFIX}{case.reference_sha}",
            kind=ContestantKind.REFERENCE,
            label=REFERENCE_LABEL,
            config=None,
            sample=None,
            diff=reference_diff,
        )
    )
    found.extend(_first_review_contestant(item) for item in replays)
    return found


def _replay_contestant(item: ReplayInput) -> Contestant:
    replay = item.replay
    absence = None if replay.absence is None else replay.outcome
    if absence is None and item.diff is None:
        raise ValueError(f"replay {item.record_id} committed but has no diff")
    return Contestant(
        ref=item.record_id,
        kind=ContestantKind.REPLAY,
        label=replay.config.alias,
        config=row_key_of(replay),
        sample=replay.sample,
        diff=None if absence is not None else item.diff,
        absence=absence,
        absence_class=replay.absence,
    )


def _first_review_contestant(item: ReplayInput) -> Contestant:
    """The replay's before-review result; it carries the replay's absence and has no diff
    when the replay stored none."""
    final = _replay_contestant(item)
    return replace(
        final,
        ref=f"{item.record_id}{FIRST_REVIEW_SUFFIX}",
        kind=ContestantKind.FIRST_REVIEW,
        diff=None if final.absence is not None else item.first_review_diff,
    )


def pairs_for(contestants: Sequence[Contestant]) -> list[Pair]:
    """Writer pairs matched by sample number, then against the reference, then before/after.

    For each pair of configs and each sample number both have, A's sample is judged against
    B's. Nothing is paired within one config. The order is fixed: configs by identity,
    samples ascending; the reference pairs next; each replay's before-review result against
    its own final result last.
    """
    references = [c for c in contestants if c.kind is ContestantKind.REFERENCE]
    first_reviews = {
        c.ref.removesuffix(FIRST_REVIEW_SUFFIX): c
        for c in contestants
        if c.kind is ContestantKind.FIRST_REVIEW
    }
    by_config: dict[str, dict[int, Contestant]] = {}
    for contestant in contestants:
        if contestant.kind is not ContestantKind.REPLAY:
            continue
        if contestant.config is None or contestant.sample is None:
            raise ValueError(f"replay contestant {contestant.ref} has no config or sample")
        by_config.setdefault(contestant.config.identity_text, {})[contestant.sample] = contestant
    pairs: list[Pair] = []
    for first, second in itertools.combinations(sorted(by_config), 2):
        shared = sorted(by_config[first].keys() & by_config[second].keys())
        pairs.extend(Pair(by_config[first][s], by_config[second][s]) for s in shared)
    for reference in references:
        for config_text in sorted(by_config):
            pairs.extend(
                Pair(by_config[config_text][s], reference) for s in sorted(by_config[config_text])
            )
    for config_text in sorted(by_config):
        for sample in sorted(by_config[config_text]):
            final = by_config[config_text][sample]
            pairs.append(Pair(first_reviews[final.ref], final))
    return pairs


def pair_state(pair: Pair) -> PairState:
    """The state of *pair*, first match wins (D8, D14).

    A harness-absent side skips it whatever the other side is. A before/after pair whose
    replay is absent or stored no before-review diff is unknown. A config-absent side forfeits
    it. Identical normalized diffs leave it unchanged. Raises ``ReferenceAbsentError`` for an
    absent reference diff.
    """
    if AbsenceClass.HARNESS in (pair.a.absence_class, pair.b.absence_class):
        return PairState.SKIPPED
    if pair.before_after and (pair.b.absence is not None or pair.a.diff is None):
        return PairState.UNKNOWN
    if forfeit_for(pair) is not None:
        return PairState.FORFEIT
    assert pair.a.diff is not None and pair.b.diff is not None  # both present: forfeit_for
    if normalize(pair.a.diff).text == normalize(pair.b.diff).text:
        return PairState.UNCHANGED
    return PairState.JUDGE


def forfeit_for(pair: Pair) -> PairOutcome | None:
    """The outcome of a pair with an absent side, ``None`` when both sides have diffs.

    The present side wins; both sides absent is a ``TIE``. An absent reference raises.
    """
    if pair.b.kind is ContestantKind.REFERENCE and pair.b.diff is None:
        raise ReferenceAbsentError(f"reference {pair.b.ref} has no diff")
    a_present, b_present = pair.a.present, pair.b.present
    if a_present and b_present:
        return None
    if a_present:
        return PairOutcome.A
    if b_present:
        return PairOutcome.B
    return PairOutcome.TIE


def forfeit_judgment(
    *,
    benchmark_id: str,
    case_id: str,
    pair: Pair,
    outcome: PairOutcome,
    diff_hashes: Mapping[str, str],
    judge: JudgeRef,
    max_prompt_chars: int,
    created_at: datetime,
) -> DiffJudgment:
    """The record of a forfeit: no calls, no usage, and a sidecar hash only for a present side."""
    return DiffJudgment(
        benchmark_id=benchmark_id,
        case_id=case_id,
        judge=judge,
        a=pair.a.ref,
        b=pair.b.ref,
        a_diff=diff_hashes.get(pair.a.ref) if pair.a.present else None,
        b_diff=diff_hashes.get(pair.b.ref) if pair.b.present else None,
        forfeit=True,
        first_call=None,
        second_call=None,
        outcome=outcome,
        first_usage=None,
        second_usage=None,
        max_prompt_chars=max_prompt_chars,
        created_at=created_at,
    )
