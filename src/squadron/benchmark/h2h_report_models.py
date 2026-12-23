"""The head-to-head report as data (slice 428 D11): what ``build_h2h_report`` returns.

Every number the text shows is a field here, and the JSON output is this model dumped as it is.
There is no composite score: the ranking, the comparison with the shipped code, the effect of
review, the side measures and the footer each stand alone.
"""

from __future__ import annotations

from enum import StrEnum

from pydantic import BaseModel, ConfigDict, computed_field

from squadron.metrology.grade_models import PairVerdict

#: The name of the shipped code among the contestants.
SHIPPED = "shipped"


class _Frozen(BaseModel):
    model_config = ConfigDict(frozen=True)


class NotComparableKind(StrEnum):
    REPLAY_SET = "replay_set"
    REPLAY_CONFIG = "replay_config"
    REPLAY_REVIEWER = "replay_reviewer"
    REPLAY_PROMPT = "replay_prompt"
    GRADE = "grade"
    JUDGE = "judge"


class NotComparable(_Frozen):
    """A record left out because its identity differs from the one the report uses."""

    kind: NotComparableKind
    record_id: str
    detail: str


class ReportPairState(StrEnum):
    """Where a pair stands in the report; the footer counts pairs by it."""

    JUDGED = "judged"
    FORFEIT = "forfeit"
    SKIPPED = "skipped"
    UNCHANGED = "unchanged"
    UNKNOWN = "unknown"
    OVER_SIZE = "over_size"
    PENDING = "pending"


class RankingRow(_Frozen):
    contestant: str
    #: Cases with at least one scored pair for this contestant; the mean is over these.
    cases: int
    mean: float | None
    low: float | None
    high: float | None
    strength: float | None
    wins: int
    ties: int
    losses: int
    forfeits: int
    #: How this row compares with the next row down; ``None`` on the last row.
    versus_next: PairVerdict | None = None
    versus_next_cases: int = 0


class ShippedRow(_Frozen):
    writer: str
    wins: int
    ties: int
    losses: int

    @computed_field
    @property
    def n(self) -> int:
        return self.wins + self.ties + self.losses

    @computed_field
    @property
    def win_rate(self) -> float | None:
        return self.wins / self.n if self.n else None


class ReviewEffectRow(_Frozen):
    writer: str
    after_better: int
    tie: int
    before_better: int
    unchanged: int
    unknown: int
    over_size: int
    invalid: int
    skipped: int
    revisions_run: int


class Mean(_Frozen):
    """A mean over the *n* values that were measured; ``mean`` is ``None`` when ``n`` is 0."""

    n: int
    mean: float | None


class MeasureRow(_Frozen):
    """The side measures of one contestant; each is ``None`` or empty where not measured."""

    contestant: str
    replays: int
    cost: Mean
    cost_total: float | None
    review_cost_share: float | None
    turns: Mean
    wall_seconds: Mean
    review_findings: dict[str, int]
    graded: int
    suite_failed: Mean
    suite_errors: Mean
    new_tests_passed: Mean
    new_tests_failed: Mean
    test_edits: Mean
    config_edits: Mean
    suppressions: Mean
    lint_total: Mean
    type_total: Mean
    snapshot: dict[str, Mean]
    leak_flags: int
    absences: dict[str, int]
    forfeits: int
    skips: int


class PairCounts(_Frozen):
    judged: int = 0
    forfeit: int = 0
    skipped: int = 0
    unchanged: int = 0
    unknown: int = 0
    over_size: int = 0
    over_size_limit: int | None = None
    invalid: int = 0
    pending: int = 0


class PmCheck(_Frozen):
    """The PM's checks of the judge's reasons, each with the n it is over."""

    pairs: int
    same_pick: int
    reasons: int
    reasons_true: int
    reasons_matter: int


class Footer(_Frozen):
    judge_alias: str | None
    #: What each writer and judge alias ran as, ``opus = claude-opus-5-5 (high)``; aliases move.
    models: tuple[str, ...]
    pairs: PairCounts
    noise_pairs: int
    noise_inconsistent: int
    cases_total: int
    cases_ranked: int
    cases_incomplete: int
    not_comparable: tuple[NotComparable, ...]
    quotes: int
    quotes_found: int
    reasons_dropped: int
    #: Picks (both orders agreed) whose first call gave no reasons.
    picks_without_reasons: int
    pm_check: PmCheck

    @computed_field
    @property
    def noise_share(self) -> float | None:
        return self.noise_inconsistent / self.noise_pairs if self.noise_pairs else None


class H2HReport(_Frozen):
    benchmark_id: str
    ranking: tuple[RankingRow, ...]
    against_shipped: tuple[ShippedRow, ...]
    review_effect: tuple[ReviewEffectRow, ...]
    measures: tuple[MeasureRow, ...]
    footer: Footer
