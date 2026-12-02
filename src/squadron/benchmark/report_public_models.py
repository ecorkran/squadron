"""The public report's models (slice 429 D9).

Every field is a measured signal. None combines resolution, cost and the other counts into one
score, and a test reads this module's fields to keep it so.
"""

from __future__ import annotations

from pydantic import BaseModel, ConfigDict

from squadron.benchmark.pair_row import PairRow
from squadron.metrology.benchmark_replay_enums import ReplayArm

#: Printed first in every public report: the cases are public, so a model may have seen them.
TRAINING_DATA_LINE = (
    "Public cases may be in a model's training data; read differences between rows "
    "as the result, not the resolved rates themselves."
)


class PublicRow(BaseModel):
    """One config under one arm, over the cases that every row could be compared on."""

    model_config = ConfigDict(frozen=True)

    label: str
    alias: str
    arm: ReplayArm
    #: Canonical text of the config identity and the arm, which a pair's seed is derived from.
    identity: str
    cases: int
    samples: int
    #: Mean over cases of each case's resolved fraction; ``None`` with no compared case.
    resolved_fraction: float | None
    #: Config absences by kind; each counts as unresolved.
    config_absences: dict[str, int]
    #: Set test files the row's diffs edit, summed over its graded replays.
    test_files_edited: int
    #: Replays whose diff edits at least one set test file.
    replays_editing_tests: int
    mean_cost_usd: float | None
    total_cost_usd: float | None
    resolved_replays: int
    #: ``None`` when no replay resolved.
    cost_per_resolved_usd: float | None
    #: Share of the total spent on review; set on a loop-on row only.
    review_share: float | None
    #: Compared replays with no priced cost; they are left out of every cost figure.
    unpriced_replays: int


class PublicPair(BaseModel):
    """Two rows under the paired statistic (425 D14), and their mean paired cost difference."""

    model_config = ConfigDict(frozen=True)

    comparison: PairRow
    #: ``a - b`` of the per-case mean cost, over the cases both rows priced.
    mean_cost_difference_usd: float | None
    #: Whether this is a config's own loop-on against loop-off pair.
    loop_pair: bool


class PublicCounts(BaseModel):
    """What was compared and what was left out."""

    model_config = ConfigDict(frozen=True)

    planned: int
    compared: int
    #: Cases with a harness absence in any replay or grade.
    dropped: int
    #: Cases missing a replay, or a grade for a committed replay.
    incomplete: int


class PublicReport(BaseModel):
    model_config = ConfigDict(frozen=True)

    benchmark_id: str
    harness_version: str
    dataset_revision: str
    training_data_notice: str
    counts: PublicCounts
    rows: tuple[PublicRow, ...]
    pairs: tuple[PublicPair, ...]
