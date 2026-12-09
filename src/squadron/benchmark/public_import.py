"""Import: seeded ordering and qualification of borrowed public instances (slice 429 D3).

A candidate qualifies only if its image pulls, a container sandbox enters on it with exactly
one editable distribution, and the harness resolves the row's gold patch. Every collaborator
arrives in ``PublicImportDeps``, so tests fake docker and the harness at the process
boundary. The set-level import (``import_cases``) is in ``public_import_set``.

Row fields are read only through ``public_harness``'s accessors.
"""

from __future__ import annotations

import hashlib
import json
import logging
import tempfile
from collections.abc import Callable, Iterable, Mapping, Sequence
from contextlib import AbstractContextManager
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Any, Protocol

from squadron.benchmark import public_harness
from squadron.benchmark.bench_runner import OrphanSweep
from squadron.benchmark.container_sandbox import InstructionFileTracked
from squadron.benchmark.public_grade_docker import remove_run_containers
from squadron.benchmark.public_harness import (
    ExportedRows,
    HarnessRun,
    InstanceReport,
    InstanceVerdict,
)
from squadron.benchmark.testbed_relay import DOCKER_PROGRAM
from squadron.core.process_runner import ProcessNotFoundError, ProcessRunner, ProcessTimedOutError
from squadron.metrology.benchmark_environment import EnvironmentIdentity
from squadron.metrology.benchmark_models import (
    BenchmarkCase,
    CaseKind,
    CaseProvenance,
    QualificationOutcome,
)
from squadron.metrology.benchmark_store import BenchmarkRecordStore
from squadron.metrology.identity import normalize_remote_url
from squadron.metrology.project_id import ProjectId, ProjectIdSource
from squadron.metrology.public_case_models import (
    FINAL_REJECTIONS,
    PublicQualification,
    PublicRejection,
    public_candidate_key,
)
from squadron.metrology.public_case_store import PublicCaseRecordStore
from squadron.replay.history_free_sandbox import SandboxError

_logger = logging.getLogger(__name__)

#: What docker reports when its own disk is full (the kernel's ENOSPC text).
DISK_FULL_TEXT = "no space left on device"
DISK_FULL_MESSAGE = (
    "docker has no disk space left; the import stopped at {image}. Free space or raise "
    "Docker's disk limit, then run the import again. docker said: {detail}"
)


class DockerDiskFullError(RuntimeError):
    """Docker's disk is full: no later candidate can pull either, so the import stops."""


BUILT_BY = "sq benchmark public-cases import"
#: The repository's remote, from which the case's project identity is derived.
GITHUB_REMOTE = "https://github.com/{repository}"
#: The harness's run id for a gold evaluation; each one has a log directory of its own.
GOLD_RUN_ID = "gold"
SEED_SEPARATOR = ":"
DETAIL_CHARS = 500


class PublicSandbox(Protocol):
    """What qualification uses of an entered sandbox (``ContainerSandbox`` satisfies it)."""

    @property
    def identity(self) -> EnvironmentIdentity: ...

    def container_output(self, command_text: str, timeout_s: float) -> str: ...


#: Builds a sandbox for one row, with a fresh sandbox id; leaving it removes everything.
SandboxFactory = Callable[[Mapping[str, Any]], AbstractContextManager[PublicSandbox]]
EvaluateFunction = Callable[[ProcessRunner, Path, Path, str, Path, float, float], HarnessRun]
#: Exports the dataset's rows: the runner, the output path and the timeout in seconds.
ExportFunction = Callable[[ProcessRunner, Path, float], ExportedRows]
ReadReportsFunction = Callable[[Path, str, Sequence[str]], dict[str, InstanceReport | None]]


@dataclass(frozen=True)
class PublicImportDeps:
    """Everything import touches outside itself."""

    runner: ProcessRunner
    store: PublicCaseRecordStore
    records: BenchmarkRecordStore
    export: ExportFunction
    evaluate: EvaluateFunction
    read_reports: ReadReportsFunction
    sandbox_factory: SandboxFactory
    #: The container sweep, already bound to ``containers=True``.
    sweep: OrphanSweep
    root: Path
    pull_timeout_s: float
    suite_timeout_s: float
    clock: Callable[[], datetime]
    #: A monotonic seconds counter, for wall seconds.
    timer: Callable[[], float]
    #: Receives each line import prints.
    report: Callable[[str], None]


class GoldEvaluationDeps(Protocol):
    """What a gold evaluation uses; ``PublicImportDeps`` satisfies it, and so does the smaller
    set a run builds when it only re-evaluates a case's gold patch."""

    @property
    def runner(self) -> ProcessRunner: ...

    @property
    def evaluate(self) -> EvaluateFunction: ...

    @property
    def read_reports(self) -> ReadReportsFunction: ...

    @property
    def suite_timeout_s(self) -> float: ...


@dataclass(frozen=True)
class GoldEvaluation:
    """What the harness said of the gold patch: ``rejection`` is ``None`` when it resolved."""

    rejection: PublicRejection | None
    detail: str


def row_bytes(row: Mapping[str, Any]) -> bytes:
    """The row as canonical JSON, the bytes the ``public_rows`` sidecar stores."""
    return json.dumps(row, sort_keys=True, separators=(",", ":")).encode("utf-8")


def row_digest(row: Mapping[str, Any]) -> str:
    """The sha256 of the stored row, which is the sidecar key and the case's reference."""
    return hashlib.sha256(row_bytes(row)).hexdigest()


def order_candidates(
    rows: Iterable[Mapping[str, Any]], seed: int, repos: Sequence[str]
) -> list[Mapping[str, Any]]:
    """Rows ordered by sha256 of the seed and the instance id, limited to *repos* when given."""
    wanted = [row for row in rows if not repos or public_harness.repository(row) in repos]
    return sorted(wanted, key=lambda row: order_key(seed, public_harness.instance_id(row)))


def order_key(seed: int, instance: str) -> str:
    """The sort key of *instance* under *seed*: ``sha256(f"{seed}:{instance}")``."""
    return hashlib.sha256(f"{seed}{SEED_SEPARATOR}{instance}".encode()).hexdigest()


def evaluate_gold(row: Mapping[str, Any], deps: GoldEvaluationDeps) -> GoldEvaluation:
    """Run the harness on the row's gold patch alone, in a temporary log directory."""
    instance = public_harness.instance_id(row)
    with tempfile.TemporaryDirectory(prefix="sq-gold-") as scratch:
        log_dir = Path(scratch)
        dataset, predictions = log_dir / "dataset.json", log_dir / "predictions.jsonl"
        # A gold run killed earlier leaves its containers, whose names the next run would hit.
        remove_run_containers(deps.runner, f"{instance}.{GOLD_RUN_ID}")
        public_harness.write_dataset_file(dataset, [row])
        public_harness.write_predictions_file(predictions, {instance: public_harness.gold_patch(row)})
        run = deps.evaluate(
            deps.runner,
            dataset,
            predictions,
            GOLD_RUN_ID,
            log_dir,
            deps.suite_timeout_s,
            deps.suite_timeout_s,
        )
        report = deps.read_reports(log_dir, GOLD_RUN_ID, [instance])[instance]
    return _judge_gold(run, report)


def _judge_gold(run: HarnessRun, report: InstanceReport | None) -> GoldEvaluation:
    if run.timed_out:
        return GoldEvaluation(PublicRejection.GOLD_TIMEOUT, "the gold evaluation timed out")
    if report is None:
        tail = run.stderr_tail[-DETAIL_CHARS:]
        return GoldEvaluation(
            PublicRejection.HARNESS_FAILED,
            f"the harness left no report (exit {run.returncode}): {tail}",
        )
    match report.verdict:
        case InstanceVerdict.RESOLVED:
            return GoldEvaluation(None, "")
        case InstanceVerdict.TIMED_OUT:
            return GoldEvaluation(PublicRejection.GOLD_TIMEOUT, report.detail)
        case InstanceVerdict.NO_TEST_RESULT:
            return GoldEvaluation(PublicRejection.HARNESS_FAILED, report.detail)
        case InstanceVerdict.UNRESOLVED | InstanceVerdict.NOT_APPLIED:
            return GoldEvaluation(
                PublicRejection.GOLD_NOT_RESOLVED,
                f"the gold patch did not resolve the instance ({report.verdict.value})",
            )


def qualify_candidate(
    row: Mapping[str, Any], dataset_revision: str, deps: PublicImportDeps
) -> PublicQualification:
    """Qualify one candidate, or return the stored record that already settled it.

    Only a qualified record or a final rejection is stored; any other rejection is logged at
    WARNING and returned, so the next import tries the candidate again.
    """
    digest = row_digest(row)
    key = public_candidate_key(
        public_harness.instance_id(row),
        digest,
        public_harness.image_reference(row),
        public_harness.PUBLIC_HARNESS_VERSION,
    )
    stored = deps.store.qualifications_for_candidate(key)
    if stored:
        return sorted(stored, key=_qualified_first)[0]
    started = deps.timer()
    attempt = _Attempt(row, digest, dataset_revision, deps, started)
    record = attempt.run()
    if record.outcome is QualificationOutcome.REJECTED:
        _logger.warning(
            "candidate %s rejected (%s): %s", key.instance_id, _reason(record), record.detail
        )
        if record.rejection not in FINAL_REJECTIONS:
            return record
    deps.store.write_qualification(record)
    return record


def _qualified_first(record: PublicQualification) -> tuple[bool, str]:
    return (record.outcome is not QualificationOutcome.QUALIFIED, record.record_id)


def _reason(record: PublicQualification) -> str:
    return record.rejection.value if record.rejection else record.outcome.value


class _Attempt:
    """One qualification attempt: the steps in order, each ending the attempt on failure."""

    def __init__(
        self,
        row: Mapping[str, Any],
        digest: str,
        dataset_revision: str,
        deps: PublicImportDeps,
        started: float,
    ) -> None:
        self._row = row
        self._digest = digest
        self._revision = dataset_revision
        self._deps = deps
        self._started = started
        self._image_id: str | None = None
        self._environment_digest: str | None = None
        self._distribution: str | None = None

    def run(self) -> PublicQualification:
        pulled = self._pull()
        if pulled is not None:
            return pulled
        try:
            with self._deps.sandbox_factory(self._row) as sandbox:
                self._image_id = sandbox.identity.lockfile_sha256
                self._environment_digest = sandbox.identity.identity_digest
                rejected = self._check_distribution(sandbox)
        except InstructionFileTracked as exc:
            return self._rejected(PublicRejection.INSTRUCTION_FILE_TRACKED, str(exc))
        except SandboxError as exc:
            return self._rejected(PublicRejection.SANDBOX_FAILED, str(exc))
        if rejected is not None:
            return rejected
        gold = evaluate_gold(self._row, self._deps)
        if gold.rejection is not None:
            return self._rejected(gold.rejection, gold.detail)
        return self._qualified()

    def _pull(self) -> PublicQualification | None:
        image = public_harness.image_reference(self._row)
        try:
            result = self._deps.runner.run(
                (DOCKER_PROGRAM, "pull", "--platform", public_harness.PUBLIC_IMAGE_PLATFORM, image),
                cwd=None,
                timeout=self._deps.pull_timeout_s,
            )
        except ProcessTimedOutError:
            return self._rejected(
                PublicRejection.PULL_TIMEOUT,
                f"pulling {image} took longer than {self._deps.pull_timeout_s}s",
            )
        except ProcessNotFoundError as exc:
            return self._rejected(PublicRejection.PULL_FAILED, f"docker is not usable: {exc}")
        if result.returncode != 0:
            tail = result.stderr.strip()[-DETAIL_CHARS:]
            if DISK_FULL_TEXT in result.stderr.lower():
                raise DockerDiskFullError(DISK_FULL_MESSAGE.format(image=image, detail=tail))
            return self._rejected(
                PublicRejection.PULL_FAILED, f"docker pull exited {result.returncode}: {tail}"
            )
        return None

    def _check_distribution(self, sandbox: PublicSandbox) -> PublicQualification | None:
        try:
            names = public_harness.parse_editable_distributions(
                sandbox.container_output(
                    public_harness.editable_distributions_command(), self._deps.suite_timeout_s
                ),
                public_harness.CONTAINER_WORKDIR,
            )
        except public_harness.PublicHarnessError as exc:
            return self._rejected(PublicRejection.SANDBOX_FAILED, str(exc))
        if not names:
            return self._rejected(
                PublicRejection.NO_EDITABLE_DISTRIBUTION,
                f"no distribution is installed editable from {public_harness.CONTAINER_WORKDIR}",
            )
        if len(names) > 1:
            return self._rejected(
                PublicRejection.SEVERAL_EDITABLE_DISTRIBUTIONS,
                "several editable distributions: " + ", ".join(names),
            )
        self._distribution = names[0]
        return None

    def _qualified(self) -> PublicQualification:
        # The sidecar first, then the case, then the qualification that names it.
        self._deps.store.rows.put(row_bytes(self._row))
        case = build_public_case(self._row, self._digest, self._revision, self._deps.clock())
        self._deps.records.write_case(case)
        return self._record(QualificationOutcome.QUALIFIED, case_id=case.case_id)

    def _rejected(self, rejection: PublicRejection, detail: str) -> PublicQualification:
        return self._record(QualificationOutcome.REJECTED, rejection=rejection, detail=detail)

    def _record(
        self,
        outcome: QualificationOutcome,
        *,
        case_id: str | None = None,
        rejection: PublicRejection | None = None,
        detail: str = "",
    ) -> PublicQualification:
        return PublicQualification(
            instance_id=public_harness.instance_id(self._row),
            row_digest=self._digest,
            image_reference=public_harness.image_reference(self._row),
            image_id=self._image_id,
            environment_digest=self._environment_digest,
            harness_version=public_harness.PUBLIC_HARNESS_VERSION,
            dataset_revision=self._revision,
            distribution_name=self._distribution,
            wall_seconds=self._deps.timer() - self._started,
            outcome=outcome,
            case_id=case_id,
            rejection=rejection,
            detail=detail,
            created_at=self._deps.clock(),
        )


def build_public_case(
    row: Mapping[str, Any], digest: str, dataset_revision: str, created_at: datetime
) -> BenchmarkCase:
    """The ``public`` case for *row*: the row's hash is its reference, and no test sets are held."""
    instance = public_harness.instance_id(row)
    remote = GITHUB_REMOTE.format(repository=public_harness.repository(row))
    return BenchmarkCase.build(
        project_id=ProjectId(value=normalize_remote_url(remote), source=ProjectIdSource.REMOTE),
        kind=CaseKind.PUBLIC,
        start_sha=public_harness.base_commit(row),
        reference_sha=digest,
        task_text=public_harness.issue_text(row),
        hidden_tests=(),
        hidden_fixtures=(),
        superseded_tests=(),
        excluded_tests=(),
        grader_commands=(),
        provenance=CaseProvenance(
            source_ref=f"{public_harness.PUBLIC_DATASET_NAME}@{dataset_revision} {instance}",
            created_at=created_at,
            built_by=BUILT_BY,
        ),
    )
