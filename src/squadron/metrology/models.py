"""Pydantic records at the metrology file boundary.

These are the shapes persisted to and read from the metrology store. Value
objects that participate in identity (``ProjectId``, ``JudgeResultRef``,
``JudgeConfigId``) live here so both ``identity.py`` (which derives them) and
``store.py`` (which persists them) depend on one definition.

This module is grown across the slice's tasks: T2 lands ``ProjectId``; T4
adds the reference/config-id models; T6 adds ``SampleVerdict`` and the
``MetrologyRecord`` envelope.
"""

from __future__ import annotations

from datetime import datetime
from enum import StrEnum

from pydantic import BaseModel

from squadron.core.finding_categories import AuditCategory as AuditCategory  # re-exported
from squadron.metrology.benchmark_models import BenchmarkCase, CaseSet, FixQualification
from squadron.metrology.benchmark_replay_models import BenchmarkRun, ImplementationReplay
from squadron.metrology.document_review_models import DocumentReviewRecord
from squadron.metrology.floor_stat import FloorStat as FloorStat  # re-exported
from squadron.metrology.grade_records import (
    ImplementationGrade,
    ReferenceGrade,
    SampleSizeEstimate,
)
from squadron.metrology.levels import ArtifactLevel
from squadron.metrology.project_id import ProjectId as ProjectId  # re-exported
from squadron.metrology.project_id import ProjectIdSource as ProjectIdSource  # re-exported
from squadron.metrology.public_case_models import PublicGrade, PublicQualification
from squadron.metrology.recall_case_models import RealBugCase, RecallCaseSet
from squadron.metrology.recall_label_models import RecallLabels
from squadron.metrology.recall_run_models import RecallRun
from squadron.metrology.recipe_review_models import RecipeReview
from squadron.metrology.replay_models import PairwiseJudgment, ProducerReplay
from squadron.metrology.review_models import CodeReviewRecord
from squadron.metrology.slice_case_models import DiffJudgment, OverSizeCase, SliceQualification
from squadron.metrology.slice_range_models import SliceRanges
from squadron.metrology.snapshot_models import CodeSnapshot
from squadron.review.models import Verdict

#: Record types the store envelope may carry. ``sample`` is written by 320;
#: ``graduated_config`` is written by 322's graduation registry;
#: ``audit_finding`` and ``audit_noise_floor`` are written by 323's
#: tech-debt-audit oracle, which extends the store behind the same
#: discriminator without a migration.
RECORD_TYPE_SAMPLE = "sample"
RECORD_TYPE_GRADUATED_CONFIG = "graduated_config"
RECORD_TYPE_AUDIT_FINDING = "audit_finding"
RECORD_TYPE_AUDIT_NOISE_FLOOR = "audit_noise_floor"
#: Written by 177's producer replay and pairwise judge, behind the same discriminator.
RECORD_TYPE_PRODUCER_REPLAY = "producer_replay"
RECORD_TYPE_PAIRWISE_JUDGMENT = "pairwise_judgment"
#: Written by 400's code snapshot: one record per (project, commit).
RECORD_TYPE_CODE_SNAPSHOT = "code_snapshot"
#: Written by 402's review ingest: one record per code-review file.
RECORD_TYPE_CODE_REVIEW = "code_review"
#: Written by review ingest (#374): one record per slice, tasks or arch review file.
RECORD_TYPE_DOCUMENT_REVIEW = "document_review"
#: Written by 403's slice-range resolver: one record per project.
RECORD_TYPE_SLICE_RANGES = "slice_ranges"
#: Written by 421's benchmark case store: one record per case, one per case-set version.
RECORD_TYPE_BENCHMARK_CASE = "benchmark_case"
RECORD_TYPE_CASE_SET = "case_set"
#: Written by 422's fix-case qualification: one record per (project, commit, environment).
RECORD_TYPE_FIX_QUALIFICATION = "fix_qualification"
#: Written by 424's benchmark runner: one record per benchmark, one per producer replay.
RECORD_TYPE_BENCHMARK_RUN = "benchmark_run"
RECORD_TYPE_IMPLEMENTATION_REPLAY = "implementation_replay"
#: Written by 425's grader: a reference grade per (case, grader, environment), an
#: implementation grade per (replay, grader), one sample-size estimate per benchmark.
RECORD_TYPE_REFERENCE_GRADE = "reference_grade"
RECORD_TYPE_IMPLEMENTATION_GRADE = "implementation_grade"
RECORD_TYPE_SAMPLE_SIZE_ESTIMATE = "sample_size_estimate"
#: Written by 426's slice cases: a qualification per (project, slice, landing, environment),
#: a diff judgment per (benchmark, case, pair, judge), an over-size record per (benchmark,
#: case, judge).
RECORD_TYPE_SLICE_QUALIFICATION = "slice_qualification"
RECORD_TYPE_DIFF_JUDGMENT = "diff_judgment"
RECORD_TYPE_OVER_SIZE_CASE = "over_size_case"
#: Written by 429's public cases: a qualification per (candidate, environment), a grade per
#: (replay, grader).
RECORD_TYPE_PUBLIC_QUALIFICATION = "public_qualification"
RECORD_TYPE_PUBLIC_GRADE = "public_grade"
#: Written by 430's reviewer recall: one record per case, case-set version, (case, run)
#: and (case, labeler).
RECORD_TYPE_RECALL_CASE = "recall_case"
RECORD_TYPE_RECALL_CASE_SET = "recall_case_set"
RECORD_TYPE_RECALL_RUN = "recall_run"
RECORD_TYPE_RECALL_LABELS = "recall_labels"
#: Written by 434's recipe reviews: one record per recipe review executed.
RECORD_TYPE_RECIPE_REVIEW = "recipe_review"


class JudgeResultRef(BaseModel):
    """A content-addressed pointer to one persisted 300 judge result.

    300 results carry no id and are overwritten on re-run, so the reference
    is ``(project_id, relative_review_path, content_hash)`` where
    ``content_hash`` is a SHA-256 over a canonical projection of the judge
    fields — stable for a given result, distinct after a re-run overwrites
    the file. This is what makes a sample attach unambiguously to one result.
    """

    project_id: str
    relative_review_path: str
    content_hash: str


class JudgeConfigId(BaseModel):
    """The judge-configuration identity a sample was graded under.

    ``(template_name, model, template_content_hash)``. The template-content
    hash is computed at capture time from the resolved template; 322 decides
    whether it or a coordinated 300 write-path field becomes the
    comparability key. This slice records it.
    """

    template_name: str
    model: str
    template_content_hash: str | None = None


class SampleVerdict(BaseModel):
    """One human calibration verdict graded blind against a judge result."""

    sample_id: str
    project_id: ProjectId
    result_ref: JudgeResultRef
    judge_config: JudgeConfigId
    human_verdict: Verdict
    human_note: str | None = None
    #: Artifact grain (e.g. "slice" vs "tasks") — recorded when resolvable so
    #: 321 can report agreement per artifact level without a schema change.
    artifact_level: str | None = None
    captured_at: datetime
    #: Always True for this surface. Recorded so that if a non-blind capture
    #: path is ever added, anchored verdicts can never masquerade as blind
    #: agreement data and 321 can exclude them.
    blind: bool = True


class EvidenceSnapshot(BaseModel):
    """The evidence a calibration direction was classified from.

    Lives here (not ``calibration_models.py``) because ``GraduatedConfig``
    — an envelope payload — embeds it; keeping both payload types in one
    module avoids a circular import between the envelope and 322's output
    shapes.
    """

    n: int
    match_rate: float
    floor_applied: int
    below_floor: bool


class GraduatedConfig(BaseModel):
    """A persisted record of an operator's graduation decision (322).

    Carries the **full** ``JudgeConfigId`` (template_name + model +
    template_content_hash), not just the looser ``(template_name, model)``
    pair — this is what makes a graduation version-scoped: it survives a
    threshold-only edit (which does not change the hash) but lapses on a
    prompt/model edit (which does).
    """

    judge_config: JudgeConfigId
    artifact_level: ArtifactLevel
    evidence: EvidenceSnapshot
    graduated_at: datetime


class AuditSeverity(StrEnum):
    """The audit's own severity scale.

    Deliberately disjoint from ``review.models.Severity`` — the two grade
    different things on different artifacts. Do not add a mapping between
    them; a test asserts the value sets stay disjoint.
    """

    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"


class AuditEffort(StrEnum):
    """Remediation effort as the audit estimates it."""

    S = "S"
    M = "M"
    L = "L"


class AuditFinding(BaseModel):
    """One normalized finding from one audit run.

    ``raw_category`` is populated **only** when the model emitted a category
    outside ``AuditCategory``; it preserves what was actually said so an
    out-of-vocabulary finding is retained and inspectable rather than
    silently coerced or dropped.

    ``location`` is recorded as the audit emitted it and is **not** verified
    against the filesystem — a deliberate divergence from the review
    parser's path checking. The count and class of findings is the
    measurement; a fabricated location does not corrupt it, and re-verifying
    every location across N runs x M projects is I/O the measurement does
    not need.
    """

    finding_id: str
    category: AuditCategory
    raw_category: str | None = None
    severity: AuditSeverity
    effort: AuditEffort | None = None
    location: str
    summary: str


class AuditRun(BaseModel):
    """One complete audit of one project — an ``audit_finding`` payload.

    A run persists as a whole or not at all. There is no partial-run
    record: a hung, truncated, or unparseable run persists nothing, so it
    can never enter a noise floor as a spuriously low finding count.

    ``commit_sha`` and ``audit_prompt_hash`` are what make runs comparable —
    a variance series must agree on both, and the reduction refuses a series
    that does not rather than averaging across a code or instrument change.

    ``unnormalized_count`` records findings the parser could not normalize
    (e.g. an unrecognized severity). They are counted, never guessed at and
    never silently dropped.
    """

    run_id: str
    project_id: ProjectId
    commit_sha: str
    audit_prompt_hash: str
    #: The model that produced this run, or ``None`` when it was not pinned
    #: and the CLI chose its own. ``None`` is deliberate: it is honest about
    #: an unknown instrument, where substituting the provider name ("sdk")
    #: would make two runs under *different* CLI defaults look identical —
    #: masking exactly the drift ``audit_prompt_hash`` exists to catch.
    model: str | None
    measured_at: datetime
    findings: list[AuditFinding]
    unnormalized_count: int = 0


class AuditNoiseFloor(BaseModel):
    """The measured run-to-run spread of the audit on unchanged code.

    Per-project at a pinned commit under one instrument — never one global
    number. A project without a floor is reported as "no floor measured"
    and never borrows another project's.

    ``n_runs`` is the number of runs **actually** reduced, which may be
    fewer than requested when runs failed.
    """

    project_id: ProjectId
    commit_sha: str
    audit_prompt_hash: str
    n_runs: int
    total: FloorStat
    per_category: dict[AuditCategory, FloorStat]
    measured_at: datetime


class MetrologyRecord(BaseModel):
    """The on-disk envelope: one JSON file per record in the store.

    ``record_type`` discriminates the payload. 320 writes ``"sample"``
    records; 322 writes ``"graduated_config"``; 323 writes
    ``"audit_finding"`` (an ``AuditRun``, findings inline) and
    ``"audit_noise_floor"``; 421 writes ``"benchmark_case"`` and ``"case_set"``;
    422 writes ``"fix_qualification"``; 424 writes ``"benchmark_run"`` and
    ``"implementation_replay"``; 425 writes ``"reference_grade"``,
    ``"implementation_grade"`` and ``"sample_size_estimate"``; 426 writes
    ``"slice_qualification"``, ``"diff_judgment"`` and ``"over_size_case"``; 429 writes
    ``"public_qualification"`` and ``"public_grade"``; 430 writes
    ``"recall_case"``, ``"recall_case_set"``, ``"recall_run"`` and ``"recall_labels"``; 434 writes
    ``"recipe_review"``; review ingest (#374) writes ``"document_review"``. Each addition
    is an optional sibling field, so the envelope shape stays backward compatible and
    ``schema_version`` does not move — no store migration is needed.
    """

    schema_version: int
    record_type: str = RECORD_TYPE_SAMPLE
    sample: SampleVerdict | None = None
    graduated_config: GraduatedConfig | None = None
    audit_run: AuditRun | None = None
    audit_noise_floor: AuditNoiseFloor | None = None
    producer_replay: ProducerReplay | None = None
    pairwise_judgment: PairwiseJudgment | None = None
    code_snapshot: CodeSnapshot | None = None
    code_review: CodeReviewRecord | None = None
    document_review: DocumentReviewRecord | None = None
    slice_ranges: SliceRanges | None = None
    benchmark_case: BenchmarkCase | None = None
    case_set: CaseSet | None = None
    fix_qualification: FixQualification | None = None
    benchmark_run: BenchmarkRun | None = None
    implementation_replay: ImplementationReplay | None = None
    reference_grade: ReferenceGrade | None = None
    implementation_grade: ImplementationGrade | None = None
    sample_size_estimate: SampleSizeEstimate | None = None
    slice_qualification: SliceQualification | None = None
    diff_judgment: DiffJudgment | None = None
    over_size_case: OverSizeCase | None = None
    public_qualification: PublicQualification | None = None
    public_grade: PublicGrade | None = None
    recall_case: RealBugCase | None = None
    recall_case_set: RecallCaseSet | None = None
    recall_run: RecallRun | None = None
    recall_labels: RecallLabels | None = None
    recipe_review: RecipeReview | None = None
