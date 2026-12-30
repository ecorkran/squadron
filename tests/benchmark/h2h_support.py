"""A benchmark world for the head-to-head report tests (slice 428 Tasks 31-32).

``World`` holds the records a report is built from: cases, replays with real diff bytes,
judgments and grades. ``judge_all`` writes the judge's record for every pair the way the judge
would (a judgment for a judged pair, a forfeit for a config absence, none for skipped, unknown
or unchanged pairs), so a test changes only what it is about.
"""

from __future__ import annotations

import hashlib
from collections.abc import Mapping

from squadron.benchmark.diff_pairs import (
    Contestant,
    ContestantKind,
    Pair,
    ReplayInput,
    contestants_for,
    forfeit_for,
    pairs_for,
)
from squadron.benchmark.h2h_pairs import normalized_hash
from squadron.benchmark.h2h_ranking import contestant_name
from squadron.benchmark.h2h_report import H2HInputs
from squadron.metrology.benchmark_models import BenchmarkCase
from squadron.metrology.benchmark_replay_enums import AbsenceClass, ProducerOutcome
from squadron.metrology.benchmark_replay_models import (
    BenchmarkRun,
    DiffRef,
    ImplementationReplay,
    ReviewLoopOutcome,
)
from squadron.metrology.grade_records import ImplementationGrade
from squadron.metrology.replay_models import PairOutcome, ProducerConfigRef
from squadron.metrology.slice_case_models import DiffJudgment, JudgeCheck, OverSizePair
from squadron.review.models import Verdict
from tests.benchmark.slice_case_support import (
    BENCHMARK_ID,
    forfeit_judgment,
    judgment,
)
from tests.benchmark.test_grade_records import make_implementation
from tests.metrology.test_benchmark_replay_models import (  # pyright: ignore[reportPrivateUsage]
    _replay,
    _run,
)
from tests.metrology.test_benchmark_store import make_case

REFERENCE_DIFF = b"diff --git a/ref.py b/ref.py\n--- a/ref.py\n+++ b/ref.py\n@@ -0,0 +1 @@\n+shipped\n"


def diff_bytes(tag: str) -> bytes:
    header = f"diff --git a/{tag}.py b/{tag}.py\n--- a/{tag}.py\n+++ b/{tag}.py\n"
    return f"{header}@@ -0,0 +1 @@\n+{tag}\n".encode()


def config_of(writer: str) -> ProducerConfigRef:
    return ProducerConfigRef(
        alias=writer, model=f"model-{writer}", profile="sdk", effort_sent=None, tool_use=True
    )


def loop(revisions: int = 1, reviewer_model: str = "reviewer-model") -> ReviewLoopOutcome:
    return ReviewLoopOutcome(
        reviewer_alias="reviewer",
        reviewer_model=reviewer_model,
        effort_sent=None,
        max_revisions=2,
        reviews_run=1 + revisions,
        revisions_run=revisions,
        final_verdict=Verdict.PASS,
        review_cost_usd=0.01,
    )


class World:
    """Cases, replays and judge records of one benchmark; ``inputs()`` is what the report reads."""

    def __init__(self, writers: tuple[str, ...] = ("sonnet", "opus"), cases: int = 2) -> None:
        self.writers = writers
        self.cases: dict[str, BenchmarkCase] = {}
        for index in range(cases):
            case = make_case(task=f"task {index}")
            self.cases[case.case_id] = case
        self.run: BenchmarkRun = _run().model_copy(
            update={
                "benchmark_id": BENCHMARK_ID,
                "configs": tuple(config_of(writer) for writer in writers),
                "samples": 1,
            }
        )
        self.replays: list[tuple[str, ImplementationReplay]] = []
        self.judgments: list[DiffJudgment] = []
        self.over_size: list[OverSizePair] = []
        self.checks: list[JudgeCheck] = []
        self.grades: list[ImplementationGrade] = []
        self.diffs: dict[str, bytes] = {}

    @property
    def case_ids(self) -> list[str]:
        return sorted(self.cases)

    def store_diff(self, raw_bytes: bytes) -> DiffRef:
        digest = hashlib.sha256(raw_bytes).hexdigest()
        self.diffs[digest] = raw_bytes
        return DiffRef(sha256=digest, bytes=len(raw_bytes), files_changed=1)

    def replay(
        self,
        case_id: str,
        writer: str,
        *,
        sample: int = 0,
        final: bytes | None = None,
        first: bytes | None | str = "same-as-final",
        absence: AbsenceClass | None = None,
        outcome: ProducerOutcome | None = None,
        **update: object,
    ) -> str:
        """Add one replay; by default it committed a diff of its own, which the review left alone."""
        record_id = f"implreplay-{writer}-{case_id[5:17]}-s{sample}"
        fields: dict[str, object] = {
            "case_id": case_id,
            "sample": sample,
            "config": config_of(writer),
            "run_id": record_id,
            "benchmark_id": BENCHMARK_ID,
            "review_loop": loop(),
        }
        if absence is not None:
            fields |= {
                "absence": absence,
                "outcome": outcome or ProducerOutcome.NO_COMMIT,
                "diff": None,
                "commit_sha": None,
                "first_review_diff": None,
                "review_loop": None,
            }
        else:
            body = final if final is not None else diff_bytes(f"{writer}-{case_id[5:11]}")
            fields["diff"] = self.store_diff(body)
            if first == "same-as-final":
                first = body
            fields["first_review_diff"] = (
                None if first is None or isinstance(first, str) else self.store_diff(first)
            )
        fields.update(update)
        self.replays.append((record_id, _replay().model_copy(update=fields)))
        return record_id

    def replay_everyone(self, **update: object) -> None:
        for case_id in self.case_ids:
            for writer in self.writers:
                self.replay(case_id, writer, **update)

    def judge_all(
        self,
        outcomes: Mapping[tuple[str, str], PairOutcome] | None = None,
        default: PairOutcome = PairOutcome.A,
        only_cases: tuple[str, ...] | None = None,
    ) -> None:
        """The judge's record for every pair; *outcomes* is keyed by ``(a name, b name)``."""
        for case_id in only_cases or self.case_ids:
            case = self.cases[case_id]
            mine = [(rid, r) for rid, r in self.replays if r.case_id == case_id]
            inputs = [
                ReplayInput(
                    rid, r, b"" if r.absence is None else None, b"" if r.first_review_diff else None
                )
                for rid, r in mine
            ]
            for pair in pairs_for(contestants_for(case, inputs, REFERENCE_DIFF)):
                record = self._record(case_id, pair, outcomes or {}, default)
                if record is not None:
                    self.judgments.append(record)

    def _record(
        self,
        case_id: str,
        pair: Pair,
        outcomes: Mapping[tuple[str, str], PairOutcome],
        default: PairOutcome,
    ) -> DiffJudgment | None:
        if AbsenceClass.HARNESS in (pair.a.absence_class, pair.b.absence_class):
            return None
        if pair.before_after and (pair.b.absence is not None or pair.a.diff is None):
            return None
        names = (contestant_name(pair.a), contestant_name(pair.b))
        a_hash = self._hash_of(case_id, pair, pair.a)
        b_hash = self._hash_of(case_id, pair, pair.b)
        if not (pair.a.present and pair.b.present):
            forfeit = forfeit_for(pair)
            assert forfeit is not None
            return forfeit_judgment(a=pair.a.ref, b=pair.b.ref).model_copy(
                update={"case_id": case_id, "outcome": forfeit, "a_diff": a_hash, "b_diff": b_hash}
            )
        if a_hash is not None and a_hash == b_hash:
            return None  # identical normalized diffs: the judge makes no record
        outcome = outcomes.get(names, default)
        return judgment(a=pair.a.ref, b=pair.b.ref, outcome=outcome, case_id=case_id).model_copy(
            update={"a_diff": a_hash, "b_diff": b_hash}
        )

    def _hash_of(self, case_id: str, pair: Pair, contestant: Contestant) -> str | None:
        if contestant.kind is ContestantKind.REFERENCE:
            return normalized_hash(REFERENCE_DIFF)
        replay = dict(self.replays)[contestant.ref.removesuffix("@first-review")]
        ref = (
            replay.first_review_diff if contestant.kind is ContestantKind.FIRST_REVIEW else replay.diff
        )
        return None if ref is None else normalized_hash(self.diffs[ref.sha256])

    def grade(self, replay_id: str, **override: object) -> ImplementationGrade:
        replay = dict(self.replays)[replay_id]
        grade = make_implementation(
            replay_id=replay_id, benchmark_id=BENCHMARK_ID, case_id=replay.case_id, **override
        )
        self.grades.append(grade)
        return grade

    def inputs(self, judge_alias: str | None = "gpt-judge") -> H2HInputs:
        return H2HInputs(
            run=self.run,
            cases=self.cases,
            replays=self.replays,
            judgments=self.judgments,
            over_size=self.over_size,
            checks=self.checks,
            grades=self.grades,
            reference_grades=[],
            read_diff=self.diffs.get,
            read_snapshot=lambda _sha: None,
            judge_alias=judge_alias,
        )
