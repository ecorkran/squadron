"""What a public grading invocation will do: which replays, in which groups (slice 429 D8).

``plan_public_grading`` decides which committed replays still need a grade under the current
grader, so the command can state the evaluation count before the harness starts. Under
``--retry-harness`` the benchmark's harness-absent grades count as still to do and are
deleted when the plan runs, not before.
"""

from __future__ import annotations

from collections.abc import Collection, Iterable, Mapping, Sequence
from dataclasses import asdict, dataclass
from typing import Any

from squadron.benchmark import public_harness
from squadron.benchmark.grade_matrix import RowKey, row_key_of
from squadron.benchmark.grade_plan import GradeRefusal
from squadron.metrology.benchmark_models import BenchmarkCase, QualificationOutcome
from squadron.metrology.benchmark_replay_enums import AbsenceClass, ProducerOutcome, ReplayArm
from squadron.metrology.benchmark_replay_models import BenchmarkRun, ImplementationReplay
from squadron.metrology.grade_models import sha256_of_canonical_json
from squadron.metrology.public_case_store import PublicCaseRecordStore, public_grade_id

RUN_ID_PREFIX = "sq-"
_RUN_ID_DIGITS = 16


@dataclass(frozen=True)
class PublicGraderIdentity:
    """The harness version and the dataset revision a grade was made under (D8)."""

    harness_version: str
    dataset_revision: str

    @property
    def digest(self) -> str:
        return sha256_of_canonical_json(
            {"harness_version": self.harness_version, "dataset_revision": self.dataset_revision}
        )


def public_grader_identity(
    store: PublicCaseRecordStore, cases: Iterable[BenchmarkCase]
) -> PublicGraderIdentity:
    """The grader of a set: the pinned harness and the one dataset revision its cases hold.

    Raises ``GradeRefusal`` when a case has no stored qualification or the cases were
    qualified at different revisions, since a grade then has no single identity.
    """
    revisions: set[str] = set()
    for case in cases:
        qualified = [
            item.dataset_revision
            for item in store.qualifications_for_case(case.case_id)
            if item.outcome is QualificationOutcome.QUALIFIED
        ]
        if not qualified:
            raise GradeRefusal(f"public case {case.case_id} has no stored qualification")
        revisions.update(qualified)
    if len(revisions) != 1:
        raise GradeRefusal(f"the set's cases span dataset revisions {sorted(revisions)}")
    return PublicGraderIdentity(public_harness.PUBLIC_HARNESS_VERSION, revisions.pop())


@dataclass(frozen=True)
class PublicGradeOptions:
    #: Grade only these cases; ``None`` grades them all.
    case_ids: Collection[str] | None = None
    #: Delete the benchmark's harness-absent grades first, so they are graded again.
    retry_harness: bool = False


@dataclass(frozen=True)
class Member:
    """One replay to grade with its case's stored row."""

    replay_id: str
    replay: ImplementationReplay
    case: BenchmarkCase
    row: Mapping[str, Any]

    @property
    def instance(self) -> str:
        return public_harness.instance_id(self.row)


GroupKey = tuple[RowKey, ReplayArm, int]


def group_run_id(benchmark_id: str, group: GroupKey) -> str:
    """The harness run id of a group: derived, so a rerun finds an earlier run's leftovers."""
    config, arm, sample = group
    digest = sha256_of_canonical_json(
        {"benchmark_id": benchmark_id, "config": asdict(config), "arm": arm.value, "sample": sample}
    )
    return f"{RUN_ID_PREFIX}{digest[:_RUN_ID_DIGITS]}"


def is_gradable(replay: ImplementationReplay) -> bool:
    """Committed, not a harness absence, not leak-flagged, with a stored diff."""
    return (
        replay.outcome is ProducerOutcome.COMMITTED
        and replay.absence is not AbsenceClass.HARNESS
        and not replay.leak_flagged
        and replay.diff is not None
    )


@dataclass(frozen=True)
class PublicGradePlan:
    benchmark: BenchmarkRun
    members: tuple[Member, ...]
    #: Harness-absent grades ``--retry-harness`` deletes before grading.
    stale_record_ids: tuple[str, ...]
    grader: PublicGraderIdentity

    @property
    def evaluations(self) -> int:
        return len(self.members)

    def groups(self) -> dict[GroupKey, list[Member]]:
        groups: dict[GroupKey, list[Member]] = {}
        for member in self.members:
            key = (row_key_of(member.replay), member.replay.arm, member.replay.sample)
            groups.setdefault(key, []).append(member)
        return groups


def plan_public_grading(
    benchmark: BenchmarkRun,
    cases: Mapping[str, BenchmarkCase],
    replays: Sequence[tuple[str, ImplementationReplay]],
    options: PublicGradeOptions,
    store: PublicCaseRecordStore,
    grader: PublicGraderIdentity,
) -> PublicGradePlan:
    """The committed replays without a grade under *grader*, limited by ``options.case_ids``."""
    stale = (
        {
            record_id
            for record_id, grade in store.grades_for(benchmark.benchmark_id)
            if grade.absence_class is AbsenceClass.HARNESS
            and (options.case_ids is None or grade.case_id in options.case_ids)
        }
        if options.retry_harness
        else set[str]()
    )
    members: list[Member] = []
    for replay_id, replay in replays:
        if not is_gradable(replay):
            continue
        if options.case_ids is not None and replay.case_id not in options.case_ids:
            continue
        record_id = public_grade_id(replay_id, grader.digest)
        if store.get_grade(record_id) is not None and record_id not in stale:
            continue
        case = cases[replay.case_id]
        members.append(Member(replay_id, replay, case, store.row(case.reference_sha)))
    return PublicGradePlan(benchmark, tuple(members), tuple(sorted(stale)), grader)
