"""Registers the slice-case runner on 424's case-kind seam with its real collaborators
(slice 426 D8). Called next to the fix runner's registration in ``production_deps``."""

from __future__ import annotations

from squadron.benchmark.bench_configs import bench_config
from squadron.benchmark.case_runners import register_case_runner
from squadron.benchmark.replay_review_loop import classify_shipped_reviewer
from squadron.benchmark.slice_runner import SliceCaseRunner
from squadron.core.process_runner import ProcessRunner
from squadron.metrology.benchmark_models import CaseKind
from squadron.pipeline.loader import load_pipeline
from squadron.replay.cf_registration import CfRegistration
from squadron.replay.runner import run_sq_subprocess


def register_slice_runner(*, sq_path: str, runner: ProcessRunner) -> SliceCaseRunner:
    """Build the slice-case runner and register it for ``CaseKind.SLICE``; returns it."""
    slice_runner = SliceCaseRunner(
        sq_path=sq_path,
        invoker=run_sq_subprocess,
        runner=runner,
        registration_for=lambda env: CfRegistration(runner, env),
        pipelines=load_pipeline,
        classify_reviewer=classify_shipped_reviewer,
        config_for=bench_config,
    )
    register_case_runner(CaseKind.SLICE, slice_runner)
    return slice_runner
