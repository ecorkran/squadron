"""Doubles and builders shared by the case-runner tests (moved from test_fix_case_runner)."""

from __future__ import annotations

from collections.abc import Sequence
from pathlib import Path
from typing import Any

from squadron.benchmark.bench_configs import bench_config
from squadron.benchmark.bench_plan import BenchConfig, Caps
from squadron.benchmark.replay_review_loop import classify_shipped_reviewer
from squadron.core.process_runner import ProcessResult
from squadron.metrology.benchmark_models import BenchmarkCase, CaseProvenance
from squadron.pipeline.loader import load_pipeline
from squadron.providers.base import ProfileName
from tests.metrology.test_benchmark_models import NOW, environment
from tests.metrology.test_benchmark_store import make_case

SQ_PATH = "/abs/path/to/sq"
CAPS = Caps(run_cap_usd=40.0, per_replay_cap_usd=1.5, per_replay_source="--max-cost-per-replay")
CONFIG = BenchConfig("opus", "claude-opus-5-5", "sdk", "high")
#: The reviewer collaborators a ``SliceCaseRunner`` takes, as production wires them.
REVIEWER_WIRING: dict[str, Any] = {
    "pipelines": load_pipeline,
    "classify_reviewer": classify_shipped_reviewer,
    "config_for": bench_config,
}
PRODUCER_ENV = {"HOME": "/sandbox/home", "ANTHROPIC_API_KEY": "granted"}


def slice_case(
    source_ref: str = "#7", task: str = "Fix the parser.\nSteps: ünïcode ✓"
) -> BenchmarkCase:
    case = make_case(task=task)
    provenance = CaseProvenance(source_ref=source_ref, created_at=NOW, built_by="test")
    return case.model_copy(update={"provenance": provenance})


class FakeSandbox:
    """The three things a runner uses of a sandbox."""

    def __init__(self, tmp_path: Path) -> None:
        self.start_sha = "a" * 40
        self.tree = tmp_path / "tree"
        self.output_dir = tmp_path / "tree.out"
        self.tree.mkdir()
        self.output_dir.mkdir()
        self.home = tmp_path / "home"
        self.identity = environment()
        self.profiles: list[ProfileName] = []
        self.branches: list[str] = []

    def keep(self) -> None:
        raise AssertionError("a runner never keeps the sandbox")

    def checkout_branch(self, name: str) -> None:
        self.branches.append(name)

    def producer_env(self, profile: ProfileName, tools: Sequence[str] = ()) -> dict[str, str]:
        self.profiles.append(profile)
        return dict(PRODUCER_ENV)


class RecordingInvoker:
    def __init__(self, sandbox: FakeSandbox | None = None) -> None:
        self.calls: list[dict[str, Any]] = []
        self._sandbox = sandbox

    def __call__(self, argv: Any, cwd: Path, env: Any = None) -> ProcessResult:
        # What the sandbox had done by the time sq started.
        self.branches_at_start = list(self._sandbox.branches) if self._sandbox else []
        self.calls.append({"argv": list(argv), "cwd": cwd, "env": env})
        return ProcessResult(tuple(argv), 0, "", "")
