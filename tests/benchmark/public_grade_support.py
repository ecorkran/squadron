"""Shared fixtures for the public grading tests (slice 429 Tasks 31-32).

``GradeEnv`` holds real stores in a temporary directory with public cases, their diffs and
replays; ``GroupHarness`` stands in for the ``uv``-run harness, writing the real report
captured from harness 5.0.2 (rekeyed to each instance) or a log, per instance.
"""

from __future__ import annotations

import json
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from squadron.benchmark import public_harness
from squadron.benchmark.public_grade import PublicGradeDeps
from squadron.benchmark.public_grade_plan import PublicGraderIdentity
from squadron.benchmark.public_import import build_public_case, row_bytes, row_digest
from squadron.core.process_runner import ProcessResult, ProcessRunner
from squadron.metrology.benchmark_models import BenchmarkCase, QualificationOutcome
from squadron.metrology.benchmark_replay_enums import ProducerOutcome, ReplayArm
from squadron.metrology.benchmark_replay_models import (
    BenchmarkRun,
    ImplementationReplay,
    LeakScanResult,
)
from squadron.metrology.benchmark_store import BenchmarkRecordStore
from squadron.metrology.public_case_models import PublicGrade, PublicQualification
from squadron.metrology.public_case_store import PublicCaseRecordStore
from squadron.metrology.replay_models import ProducerConfigRef
from squadron.metrology.store import MetrologyStore
from tests.benchmark.public_support import (
    HARNESS_PROGRAM,
    PUBLIC_HARNESS_FIXTURES,
    Call,
    DockerScript,
    Outcome,
    _resolve,  # pyright: ignore[reportPrivateUsage]
    docker_failed,
    docker_ok,
    public_row,
)
from tests.metrology.test_benchmark_replay_models import _replay, _run  # pyright: ignore

REVISION = "rev-grade"
NOW = datetime(2026, 12, 2, tzinfo=UTC)
SUITE_TIMEOUT_S = 100.0
INSTALL_TIMEOUT_S = 40.0

#: What the harness leaves for one instance.
RESOLVED, UNRESOLVED, NOT_APPLIED, TIMED_OUT, NO_TEST_RESULT, MISSING = (
    "resolved",
    "unresolved",
    "not_applied",
    "timed_out",
    "no_test_result",
    "missing",
)
_REPORT_FILES = {RESOLVED: "gold_report.json", UNRESOLVED: "unresolved_report.json"}
_LOG_FILES = {NOT_APPLIED: "notapplied_run_instance.log", TIMED_OUT: "timeout_run_instance.log"}


def fixture_text(name: str) -> str:
    return (PUBLIC_HARNESS_FIXTURES / name).read_text(encoding="utf-8")


def diff_for(*paths: str) -> str:
    """A unified diff touching each path."""
    return "".join(
        f"diff --git a/{path} b/{path}\n--- a/{path}\n+++ b/{path}\n@@ -1 +1 @@\n-a\n+b\n"
        for path in paths
    )


def set_test_file() -> str:
    """One of the files the trial row's test patch touches."""
    return public_harness.patched_test_files(public_row())[0]


class GroupHarness:
    """The ``uv`` harness as a ``ProcessRunner``: other programs go to *inner*."""

    def __init__(
        self, inner: ProcessRunner, verdicts: Mapping[str, str], outcome: Outcome | None = None
    ) -> None:
        self._inner = inner
        self.verdicts = dict(verdicts)
        self._outcome = outcome
        self.calls: list[Call] = []
        #: Per call: the instance ids in the dataset and the patches predicted.
        self.datasets: list[list[str]] = []
        self.predictions: list[dict[str, str]] = []
        self.run_ids: list[str] = []
        #: Per call: the names in the log directory when the harness started.
        self.log_dir_contents: list[list[str]] = []

    def run(
        self,
        argv: Sequence[str],
        *,
        cwd: str | None,
        timeout: float,
        env: Mapping[str, str] | None = None,
        stdin: str | None = None,
        replace_env: bool = False,
    ) -> ProcessResult:
        if not argv or argv[0] != HARNESS_PROGRAM:
            return self._inner.run(
                argv, cwd=cwd, timeout=timeout, env=env, stdin=stdin, replace_env=replace_env
            )
        call = Call(tuple(argv), cwd, timeout)
        self.calls.append(call)
        assert cwd is not None, "the harness is run with its log directory as cwd"
        dataset = json.loads(Path(argv[argv.index("--dataset_name") + 1]).read_text())
        instances = [public_harness.instance_id(row) for row in dataset]
        lines = Path(argv[argv.index("--predictions_path") + 1]).read_text().splitlines()
        self.datasets.append(instances)
        self.log_dir_contents.append(sorted(path.name for path in Path(cwd).iterdir()))
        self.predictions.append(
            {
                json.loads(line)[public_harness.PREDICTION_INSTANCE_ID]: json.loads(line)[
                    public_harness.PREDICTION_PATCH
                ]
                for line in lines
            }
        )
        run_id = argv[argv.index("--run_id") + 1]
        self.run_ids.append(run_id)
        for instance in instances:
            self._write(Path(cwd), run_id, instance, self.verdicts.get(instance, RESOLVED))
        if self._outcome is None:
            return docker_ok(argv)
        return _resolve(self._outcome, call)

    @staticmethod
    def _write(log_dir: Path, run_id: str, instance: str, verdict: str) -> None:
        folder = log_dir / public_harness.RUN_LOG_ROOT / run_id / "squadron" / instance
        if verdict == MISSING:
            return
        folder.mkdir(parents=True, exist_ok=True)
        if verdict in _REPORT_FILES:
            report = json.loads(fixture_text(_REPORT_FILES[verdict]))
            (original,) = report
            (folder / public_harness.REPORT_FILE).write_text(json.dumps({instance: report[original]}))
        elif verdict == NO_TEST_RESULT:
            report = {instance: {"resolved": False, "infra_failure_reason": "image vanished"}}
            (folder / public_harness.REPORT_FILE).write_text(json.dumps(report))
        else:
            (folder / public_harness.INSTANCE_LOG_FILE).write_text(fixture_text(_LOG_FILES[verdict]))


@dataclass
class GradeEnv:
    store: PublicCaseRecordStore
    records: BenchmarkRecordStore
    root: Path
    inner: ProcessRunner
    harness: GroupHarness | None = None
    docker_script: DockerScript | None = None
    benchmark: BenchmarkRun = field(default_factory=_run)
    cases: dict[str, BenchmarkCase] = field(default_factory=dict[str, BenchmarkCase])
    replays: list[tuple[str, ImplementationReplay]] = field(
        default_factory=list[tuple[str, ImplementationReplay]]
    )
    verdicts: dict[str, str] = field(default_factory=dict[str, str])
    #: Image reference to the id ``docker image inspect`` answers; absent ones fail.
    local_images: dict[str, str] = field(default_factory=dict[str, str])
    #: What ``docker ps`` lists for a run's name filter.
    leftover_containers: str = ""
    docker_ps: Outcome | None = None
    reported: list[PublicGrade] = field(default_factory=list[PublicGrade])
    harness_outcome: Outcome | None = None
    grader: PublicGraderIdentity = field(
        default_factory=lambda: PublicGraderIdentity(public_harness.PUBLIC_HARNESS_VERSION, REVISION)
    )

    def case(self, instance: str) -> BenchmarkCase:
        """Store the case (and its row) of *instance*; the same case every time."""
        row = public_row(
            **{
                public_harness.ROW_INSTANCE_ID: instance,
                public_harness.ROW_IMAGE: f"swebench/{instance}:latest",
            }
        )
        digest = row_digest(row)
        self.store.rows.put(row_bytes(row))
        case = build_public_case(row, digest, REVISION, NOW)
        self.records.write_case(case)
        self.store.write_qualification(
            PublicQualification(
                instance_id=instance,
                row_digest=digest,
                image_reference=public_harness.image_reference(row),
                image_id=None,
                environment_digest=None,
                harness_version=public_harness.PUBLIC_HARNESS_VERSION,
                dataset_revision=REVISION,
                distribution_name="sympy",
                wall_seconds=1.0,
                outcome=QualificationOutcome.QUALIFIED,
                case_id=case.case_id,
                created_at=NOW,
            )
        )
        self.cases[case.case_id] = case
        return case

    def seed(self) -> str:
        """Write the benchmark, its case set and its replays to the store; returns its id."""
        case_set = self.records.write_case_set("public", list(self.cases))
        self.records.write_run(
            self.benchmark.model_copy(
                update={"case_set": case_set.name, "case_set_version": case_set.version}
            )
        )
        for replay_id, replay in self.replays:
            self.records.write_replay(replay_id, replay)
        return self.benchmark.benchmark_id

    def replay(
        self,
        instance: str,
        *,
        diff: str | None = None,
        arm: ReplayArm = ReplayArm.PRODUCER_ONLY,
        sample: int = 0,
        outcome: ProducerOutcome = ProducerOutcome.COMMITTED,
        config: ProducerConfigRef | None = None,
        image_id: str | None = None,
        local_image_id: str | None = None,
        leak: LeakScanResult | None = None,
    ) -> str:
        """Add a replay of *instance*; returns its record id."""
        case = self.case(instance)
        text = diff_for("sympy/core/basic.py") if diff is None else diff
        diff_ref = self.records.diffs.put(text.encode("utf-8"))
        base = _replay()
        recorded = image_id or f"id-{instance}"
        reference = f"swebench/{instance}:latest"
        self.local_images.setdefault(reference, local_image_id or recorded)
        assert base.environment is not None
        replay = base.model_copy(
            update={
                "case_id": case.case_id,
                "arm": arm,
                "sample": sample,
                "outcome": outcome,
                "config": config or base.config,
                "environment": base.environment.model_copy(update={"lockfile_sha256": recorded}),
                "diff": diff_ref,
                **({} if leak is None else {"leak": leak}),
            }
        )
        replay_id = f"implreplay-{case.case_id.removeprefix('case-')}-{arm.value}-s{sample}"
        self.replays.append((replay_id, replay))
        return replay_id

    def docker(self) -> DockerScript:
        def inspect(call: Call) -> ProcessResult:
            reference = call.argv[-1]
            if reference not in self.local_images:
                return docker_failed(call.argv, stderr="No such image")
            return docker_ok(call.argv, stdout=f"sha256:{self.local_images[reference]}\n")

        return (
            DockerScript(self.inner)
            .script("image inspect", inspect)
            .script("ps", self.docker_ps or docker_ok(stdout=self.leftover_containers))
            .script("rm", docker_ok())
        )

    def deps(self, evaluate: Any = None) -> PublicGradeDeps:
        self.docker_script = self.docker()
        self.harness = GroupHarness(self.docker_script, self.verdicts, self.harness_outcome)
        return PublicGradeDeps(
            runner=self.harness,
            store=self.store,
            records=self.records,
            evaluate=evaluate or public_harness.evaluate,
            read_reports=public_harness.read_reports,
            grader=self.grader,
            log_root=self.root / "logs",
            suite_timeout_s=SUITE_TIMEOUT_S,
            install_timeout_s=INSTALL_TIMEOUT_S,
            clock=lambda: NOW,
            report=self.reported.append,
        )


def make_grade_env(tmp_path: Path) -> GradeEnv:
    from squadron.core.process_runner import SubprocessRunner

    records = BenchmarkRecordStore(MetrologyStore(store_dir=tmp_path / "store"))
    (tmp_path / "logs").mkdir()
    return GradeEnv(
        store=PublicCaseRecordStore(records),
        records=records,
        root=tmp_path,
        inner=SubprocessRunner(),
    )
