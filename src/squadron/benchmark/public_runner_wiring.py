"""Registers the public case runner and builds the container sandboxes it replays in
(slice 429 D5). Called next to the fix and slice registrations in ``production_deps``."""

from __future__ import annotations

import os
import time
from collections.abc import Sequence
from dataclasses import dataclass
from datetime import UTC, datetime
from functools import partial

from squadron.benchmark import public_harness
from squadron.benchmark.bench_configs import bench_config
from squadron.benchmark.case_runners import register_case_runner
from squadron.benchmark.container_sandbox import ContainerSandbox
from squadron.benchmark.public_import import EvaluateFunction, ReadReportsFunction, evaluate_gold
from squadron.benchmark.public_runner import (
    PublicCaseRunner,
    classify_shipped_reviewer,
)
from squadron.benchmark.run_services import KeptSandbox
from squadron.benchmark.sandbox import generate_sandbox_id
from squadron.core.process_runner import ProcessRunner
from squadron.metrology.benchmark_models import BenchmarkCase, CaseKind
from squadron.metrology.public_case_store import PublicCaseRecordStore
from squadron.pipeline.loader import load_pipeline
from squadron.replay.runner import run_sq_subprocess


@dataclass(frozen=True)
class RunGoldDeps:
    """What re-evaluating a case's gold patch needs: the harness and its time bound."""

    runner: ProcessRunner
    evaluate: EvaluateFunction
    read_reports: ReadReportsFunction
    suite_timeout_s: float


class PublicSandboxes:
    """Builds one container sandbox per public replay and remembers them for ``kept``."""

    def __init__(
        self,
        *,
        runner: ProcessRunner,
        store: PublicCaseRecordStore,
        install_timeout_s: float,
        suite_timeout_s: float,
    ) -> None:
        self._runner = runner
        self._store = store
        self._install_timeout_s = install_timeout_s
        self._suite_timeout_s = suite_timeout_s
        self._created: list[ContainerSandbox] = []

    def for_case(self, case: BenchmarkCase) -> ContainerSandbox:
        """A sandbox on the case's image, built from its stored row and qualification."""
        qualifications = self._store.qualifications_for_case(case.case_id)
        if not qualifications:
            raise ValueError(f"public case {case.case_id} has no stored qualification")
        sandbox = ContainerSandbox(
            case_row=self._store.row(case.reference_sha),
            image_ref=qualifications[0].image_reference,
            sandbox_id=generate_sandbox_id(),
            runner=self._runner,
            harness_env=dict(os.environ),
            install_timeout_s=self._install_timeout_s,
            suite_timeout_s=self._suite_timeout_s,
        )
        self._created.append(sandbox)
        return sandbox

    def kept(self) -> Sequence[KeptSandbox]:
        return [
            KeptSandbox(tree=s.tree, home=s.home, output_dir=s.output_dir)
            for s in self._created
            if s.tree.exists()
        ]


def register_public_runner(
    *,
    sq_path: str,
    runner: ProcessRunner,
    store: PublicCaseRecordStore,
    suite_timeout_s: float,
) -> PublicCaseRunner:
    """Build the public case runner and register it for ``CaseKind.PUBLIC``; returns it."""
    gold_deps = RunGoldDeps(
        runner, public_harness.evaluate, public_harness.read_reports, suite_timeout_s
    )
    public_runner = PublicCaseRunner(
        sq_path=sq_path,
        invoker=run_sq_subprocess,
        store=store,
        gold=partial(evaluate_gold, deps=gold_deps),
        pipelines=load_pipeline,
        classify_reviewer=classify_shipped_reviewer,
        config_for=bench_config,
        clock=lambda: datetime.now(UTC),
        timer=time.monotonic,
    )
    register_case_runner(CaseKind.PUBLIC, public_runner)
    return public_runner
