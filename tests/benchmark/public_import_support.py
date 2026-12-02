"""Shared fixtures for the public-case import tests (slice 429 Tasks 20-21).

``Env`` assembles ``PublicImportDeps`` over real stores in a temporary directory, a scripted
``docker`` (``pull``) and ``GoldHarness``, which answers the ``uv``-run harness by writing the
real report captured from harness 5.0.2, rekeyed to whichever instance the call evaluates.
The sandbox is a small fake: its own behaviour is ``test_container_sandbox``'s.
"""

from __future__ import annotations

import json
from collections.abc import Iterator, Mapping, Sequence
from contextlib import contextmanager
from dataclasses import dataclass, field
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from squadron.benchmark import public_harness
from squadron.benchmark.public_harness import ExportedRows
from squadron.benchmark.public_import import (
    GOLD_RUN_ID,
    PublicImportDeps,
    qualify_candidate,
    row_digest,
)
from squadron.core.process_runner import ProcessResult, ProcessRunner
from squadron.metrology.benchmark_store import BenchmarkRecordStore
from squadron.metrology.public_case_models import PublicQualification, public_candidate_key
from squadron.metrology.public_case_store import PublicCaseRecordStore
from squadron.metrology.store import MetrologyStore
from tests.benchmark.public_support import (
    HARNESS_PROGRAM,
    PUBLIC_HARNESS_FIXTURES,
    Call,
    DockerScript,
    Outcome,
    _resolve,
    docker_ok,
    public_row,
)
from tests.metrology.test_benchmark_models import environment

REVISION = "rev-1"
NOW = datetime(2026, 12, 2, tzinfo=UTC)
EDITABLE = json.dumps(
    [{"name": "sympy", "version": "1.7.dev", "editable_project_location": "/testbed"}]
)
TRIAL_INSTANCE = "sympy__sympy-20590"

#: What a gold evaluation of an instance ends as, by verdict name.
RESOLVED, UNRESOLVED, TIMED_OUT_LOG, NO_REPORT = "resolved", "unresolved", "timed_out", "none"
_REPORT_FILES = {RESOLVED: "gold_report.json", UNRESOLVED: "unresolved_report.json"}


def fixture_text(name: str) -> str:
    return (PUBLIC_HARNESS_FIXTURES / name).read_text(encoding="utf-8")


def rows(count: int, repo: str = "o/r") -> list[dict[str, Any]]:
    """Rows with distinct instance ids and every other field of the trial row."""
    stem = repo.replace("/", "__")
    return [
        public_row(instance_id=f"{stem}-{n}", repo=repo, image=f"img/{stem}-{n}") for n in range(count)
    ]


class GoldHarness:
    """The ``uv`` harness as a ``ProcessRunner``: other programs go to *inner*."""

    def __init__(
        self,
        inner: ProcessRunner,
        verdicts: Mapping[str, str],
        default: str = RESOLVED,
        outcome: Outcome | None = None,
    ) -> None:
        self._inner = inner
        self._verdicts = dict(verdicts)
        self._default = default
        self._outcome = outcome
        self.calls: list[Call] = []
        self.instances: list[str] = []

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
        (instance,) = (public_harness.instance_id(row) for row in dataset)
        self.instances.append(instance)
        self._write(Path(cwd), instance, self._verdicts.get(instance, self._default))
        if self._outcome is None:
            return docker_ok(argv)
        return _resolve(self._outcome, call)

    @staticmethod
    def _write(log_dir: Path, instance: str, verdict: str) -> None:
        folder = log_dir / public_harness.RUN_LOG_ROOT / GOLD_RUN_ID / "squadron" / instance
        if verdict in _REPORT_FILES:
            report = json.loads(fixture_text(_REPORT_FILES[verdict]))
            (original,) = report
            folder.mkdir(parents=True)
            (folder / public_harness.REPORT_FILE).write_text(json.dumps({instance: report[original]}))
        elif verdict == TIMED_OUT_LOG:
            folder.mkdir(parents=True)
            (folder / public_harness.INSTANCE_LOG_FILE).write_text(
                fixture_text("timeout_run_instance.log")
            )


class FakeSandbox:
    def __init__(self, listing: str) -> None:
        self.identity = environment()
        self._listing = listing

    def container_output(self, command_text: str, timeout_s: float) -> str:
        assert command_text == public_harness.editable_distributions_command()
        return self._listing


@dataclass
class Env:
    store: PublicCaseRecordStore
    records: BenchmarkRecordStore
    docker: DockerScript
    listing: str = EDITABLE
    enter_error: Exception | None = None
    #: Instance id to verdict; ``default_verdict`` for every other instance.
    verdicts: dict[str, str] = field(default_factory=dict)
    default_verdict: str = RESOLVED
    harness_outcome: Outcome | None = None
    #: What the export returns, or the error it raises.
    export_result: ExportedRows | Exception | None = None
    sweeps: list[Path] = field(default_factory=list)
    entered: list[str] = field(default_factory=list)
    reported: list[str] = field(default_factory=list)
    #: How many pulls had happened when each reported line was printed.
    pulls_at_report: list[int] = field(default_factory=list)
    harness: GoldHarness | None = None
    _ticks: Iterator[int] = field(default_factory=lambda: iter(range(0, 100000, 10)))
    #: Called with the instance id on each sandbox entry, to interrupt an import.
    on_enter: Any = None

    def deps(self) -> PublicImportDeps:
        @contextmanager
        def factory(row: Any) -> Iterator[FakeSandbox]:
            instance = public_harness.instance_id(row)
            self.entered.append(instance)
            if self.on_enter is not None:
                self.on_enter(instance)
            if self.enter_error is not None:
                raise self.enter_error
            yield FakeSandbox(self.listing)

        def export(runner: ProcessRunner, out_path: Path, timeout_s: float) -> ExportedRows:
            if isinstance(self.export_result, Exception):
                raise self.export_result
            assert self.export_result is not None, "this test never exports"
            return self.export_result

        self.harness = GoldHarness(
            self.docker, self.verdicts, self.default_verdict, self.harness_outcome
        )
        return PublicImportDeps(
            runner=self.harness,
            store=self.store,
            records=self.records,
            export=export,
            evaluate=public_harness.evaluate,
            read_reports=public_harness.read_reports,
            sandbox_factory=factory,
            sweep=lambda runner, root: self.sweeps.append(root),
            root=Path("benchmark-root"),
            pull_timeout_s=111.0,
            suite_timeout_s=222.0,
            clock=lambda: NOW,
            timer=lambda: float(next(self._ticks)),
            report=self._report,
        )

    def _report(self, line: str) -> None:
        self.reported.append(line)
        self.pulls_at_report.append(len(self.pulls()))

    def qualify(self, row: dict[str, Any] | None = None) -> PublicQualification:
        return qualify_candidate(row or public_row(), REVISION, self.deps())

    def stored(self, row: dict[str, Any] | None = None) -> list[PublicQualification]:
        row = row or public_row()
        key = public_candidate_key(
            public_harness.instance_id(row),
            row_digest(row),
            public_harness.image_reference(row),
            public_harness.PUBLIC_HARNESS_VERSION,
        )
        return self.store.qualifications_for_candidate(key)

    def pulls(self) -> list[str]:
        return [call.argv[-1] for call in self.docker.calls_to("pull")]


def make_env(tmp_path: Path) -> Env:
    records = BenchmarkRecordStore(MetrologyStore(store_dir=tmp_path / "store"))
    return Env(
        store=PublicCaseRecordStore(records),
        records=records,
        docker=DockerScript().script("pull", docker_ok()).script("ps", docker_ok()),
    )
