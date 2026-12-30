"""What a judge invocation will do, and the bound it states first (slice 426 D13-D16).

``plan_judge`` reads a benchmark's slice cases and replays, builds each case's pairs, and
refuses, naming what is missing, before anything is dispatched or written. Each pair has a
state (D8): judged pairs and forfeits are planned; skipped, unchanged and unknown pairs are
counted and never written. A pair whose prompt is over the limit and that has no judgment is
not judged and is counted; the case's other pairs are judged.
``render_bound`` prints the cost bound that must appear before the first call.
"""

from __future__ import annotations

from collections import Counter
from collections.abc import Callable, Collection, Iterable, Mapping, Sequence
from dataclasses import dataclass
from enum import StrEnum

from squadron.benchmark.case_repos import CaseRepos
from squadron.benchmark.diff_judge import OverSize, check_size, normalized_diffs
from squadron.benchmark.diff_pairs import (
    Pair,
    PairState,
    ReplayInput,
    contestants_for,
    forfeit_for,
    pair_state,
    pairs_for,
)
from squadron.config.keys import BENCHMARK_JUDGE_MODEL_KEY
from squadron.metrology.benchmark_models import BenchmarkCase, CaseKind
from squadron.metrology.benchmark_replay_models import BenchmarkRun, DiffRef, ImplementationReplay
from squadron.metrology.replay_models import JudgeRef
from squadron.metrology.slice_case_models import DiffJudgment, diff_judgment_id

RUN_CAP_FLAG = "--max-cost"
JUDGE_MODEL_FLAG = "--judge-model"
JUDGE_COST_FLAG = "--judge-cost"
#: The pair states that become records: a judgment, or a forfeit.
_WRITTEN_STATES = frozenset({PairState.JUDGE, PairState.FORFEIT})


class JudgeRefusal(ValueError):
    """Judging will not start; the message says what is missing and how to supply it."""


class JudgeHalted(Exception):
    """A step the harness could not finish stopped the run (a record that cannot be stored, a
    git call that did not answer); the records before it stay."""


class FigureSource(StrEnum):
    """Where the per-call figure came from, as the bound labels it."""

    MAX_OBSERVED = "max observed"
    FLAG = JUDGE_COST_FLAG


@dataclass(frozen=True)
class ResolvedJudge:
    """The judge as resolved from its alias: what is recorded and where it is called."""

    ref: JudgeRef
    profile: str


@dataclass(frozen=True)
class CasePlan:
    """A case to judge: the pairs with no record yet (forfeits included)."""

    case: BenchmarkCase
    pairs: tuple[Pair, ...]

    @property
    def forfeits(self) -> int:
        return sum(forfeit_for(pair) is not None for pair in self.pairs)


@dataclass(frozen=True)
class JudgePlan:
    benchmark_id: str
    judge: ResolvedJudge
    run_cap_usd: float
    per_call_usd: float
    figure_source: FigureSource
    limit: int
    cases: tuple[CasePlan, ...]
    #: Each over-size pair with no judgment (D8), with its case.
    over_size: tuple[tuple[BenchmarkCase, OverSize], ...]
    #: Pairs with no record to write, by state (D8): a harness-absent side, a before/after
    #: pair with no before-review result, identical normalized diffs.
    skipped: int
    unknown: int
    unchanged: int

    @property
    def pairs(self) -> int:
        return sum(len(plan.pairs) for plan in self.cases)

    @property
    def forfeits(self) -> int:
        return sum(plan.forfeits for plan in self.cases)

    @property
    def calls(self) -> int:
        return 2 * (self.pairs - self.forfeits)

    @property
    def case_count(self) -> int:
        return len(self.cases)


def largest_call_cost(judgments: Iterable[DiffJudgment]) -> float | None:
    """The largest priced single-call cost among *judgments*, ``None`` when none is priced."""
    costs = [
        usage.cost_usd
        for judgment in judgments
        for usage in (judgment.first_usage, judgment.second_usage)
        if usage is not None and usage.cost_usd is not None
    ]
    return max(costs) if costs else None


def _per_call_figure(observed: float | None, judge_cost: float | None) -> tuple[float, FigureSource]:
    if observed is not None:
        return observed, FigureSource.MAX_OBSERVED
    if judge_cost is None:
        raise JudgeRefusal(
            "no per-call cost figure: no stored judgment by this judge has one; "
            f"pass {JUDGE_COST_FLAG} USD"
        )
    if judge_cost <= 0:
        raise JudgeRefusal(f"the per-call cost must be positive, got {judge_cost}")
    return judge_cost, FigureSource.FLAG


def _check_inputs(max_cost: float | None, judge: ResolvedJudge | None) -> tuple[float, ResolvedJudge]:
    if max_cost is None:
        raise JudgeRefusal(f"no run cap: pass {RUN_CAP_FLAG} USD")
    if max_cost <= 0:
        raise JudgeRefusal(f"the run cap must be positive, got {max_cost}")
    if judge is None:
        raise JudgeRefusal(
            f"no judge: pass {JUDGE_MODEL_FLAG} ALIAS or set the config key {BENCHMARK_JUDGE_MODEL_KEY}"
        )
    return max_cost, judge


def refuse_writer_as_judge(run: BenchmarkRun, judge: ResolvedJudge) -> None:
    """Refuse a judge whose model is a writer's: it would grade its own work (D8)."""
    for writer in run.configs:
        if writer.model == judge.ref.model:
            raise JudgeRefusal(
                f"judge '{judge.ref.alias}' resolves to model {judge.ref.model}, the model of "
                f"writer '{writer.alias}' in benchmark {run.benchmark_id}; "
                f"pass {JUDGE_MODEL_FLAG} with a model that is not a writer"
            )


def plan_judge(
    *,
    run: BenchmarkRun,
    cases: Mapping[str, BenchmarkCase],
    replays: Sequence[tuple[str, ImplementationReplay]],
    judge: ResolvedJudge | None,
    limit: int,
    max_cost: float | None,
    judge_cost: float | None,
    observed_cost: float | None,
    recorded_ids: Collection[str],
    repos: CaseRepos,
    reference_diff_for: Callable[[BenchmarkCase], bytes],
    diff_of: Callable[[DiffRef], bytes],
) -> JudgePlan:
    """The pairs that still need a record, or a ``JudgeRefusal`` naming what is missing.

    ``reference_diff_for`` reads a case's reference diff from the user's checkout and raises
    ``JudgeRefusal`` for a ``tip_sha`` that checkout lacks. A recorded pair (its id in
    ``recorded_ids``) is excluded. Nothing is dispatched or written here.
    """
    cap, chosen = _check_inputs(max_cost, judge)
    refuse_writer_as_judge(run, chosen)
    slice_cases = [case for case in cases.values() if case.kind is CaseKind.SLICE]
    repos.refuse_unmatched(slice_cases)
    figure, source = _per_call_figure(observed_cost, judge_cost)
    planned: list[CasePlan] = []
    over_size: list[tuple[BenchmarkCase, OverSize]] = []
    tally: Counter[PairState] = Counter()
    for case in slice_cases:
        inputs = [
            ReplayInput(
                rid,
                replay,
                None if replay.diff is None else diff_of(replay.diff),
                None if replay.first_review_diff is None else diff_of(replay.first_review_diff),
            )
            for rid, replay in replays
            if replay.case_id == case.case_id
        ]
        states = [
            (pair, pair_state(pair))
            for pair in pairs_for(contestants_for(case, inputs, reference_diff_for(case)))
        ]
        tally.update(state for _, state in states)
        # A pair with a judgment is done: resume skips it before the size check.
        pending = [
            pair
            for pair, state in states
            if state in _WRITTEN_STATES
            and diff_judgment_id(run.benchmark_id, case.case_id, (pair.a.ref, pair.b.ref), chosen.ref)
            not in recorded_ids
        ]
        too_long = check_size(case, pending, limit, normalized_diffs(pending))
        over_refs = {item.refs for item in too_long}
        over_size.extend((case, item) for item in too_long)
        kept = tuple(pair for pair in pending if (pair.a.ref, pair.b.ref) not in over_refs)
        planned.append(CasePlan(case, kept))
    return JudgePlan(
        benchmark_id=run.benchmark_id,
        judge=chosen,
        run_cap_usd=cap,
        per_call_usd=figure,
        figure_source=source,
        limit=limit,
        cases=tuple(planned),
        over_size=tuple(over_size),
        skipped=tally[PairState.SKIPPED],
        unknown=tally[PairState.UNKNOWN],
        unchanged=tally[PairState.UNCHANGED],
    )


def render_bound(plan: JudgePlan) -> str:
    """The block printed before the first call (D16)."""
    judge = plan.judge
    header = (
        f"judge {plan.benchmark_id}  judge {judge.ref.alias} ({judge.profile})  "
        f"limit {plan.limit} chars"
    )
    counts = f"slice cases {plan.case_count} · {len(plan.over_size)} pairs over size"
    pairs = f"pairs {plan.pairs} ({plan.forfeits} forfeits) → {plan.calls} calls"
    not_judged = (
        f"not judged: {plan.skipped} skipped (harness) · {plan.unchanged} unchanged · "
        f"{plan.unknown} unknown"
    )
    if plan.calls == 0:
        return f"{header}\n{counts}\n{pairs}\n{not_judged}\nnothing to judge"
    figure = plan.per_call_usd
    total = plan.calls * figure
    # The figure is shown as it is multiplied: rounding it to cents would print a total
    # that is not calls × the printed figure.
    source = f"{figure:g} ({plan.figure_source.value})"
    if total > plan.run_cap_usd:
        most = plan.run_cap_usd + figure
        lines = [
            f"{pairs} × ${source} = ${total:.2f}, capped at run cap ${plan.run_cap_usd:.2f}",
            f"       + one call of overshoot ${figure:g} → at most ${most:.2f}",
        ]
    else:
        lines = [f"{pairs} × ${source} = ${total:.2f}, under run cap ${plan.run_cap_usd:.2f}"]
    lines.append("       no per-call cap: a call can cost more than its figure")
    return "\n".join([header, counts, not_judged, *lines])
