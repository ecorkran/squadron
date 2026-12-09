"""A built slice project for the tests that replay it: real git history, a real store.

``Setup`` builds the ``slice_project`` fixture history, then builds its slice cases with the
git-only build (slice 428 D1). ``deps`` still carries the qualification collaborators the
slice runner takes until it stops needing them (Tasks 14 and 16).
"""

from __future__ import annotations

import os
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path

from squadron.benchmark.adapter import SandboxContext, SuiteRun, SuiteSelection
from squadron.benchmark.python_adapter import PythonBenchmarkAdapter
from squadron.benchmark.python_fairness import PythonFixCaseAdapter
from squadron.benchmark.sandbox import BenchmarkSandbox
from squadron.benchmark.slice_case_build import SliceBuildResult, build_slice_cases
from squadron.benchmark.slice_qualify_types import SliceQualifyDeps
from squadron.config.keys import BENCHMARK_QUALIFICATION_REPEATS_KEY
from squadron.config.manager import get_positive_int_config
from squadron.core.process_runner import SubprocessRunner
from squadron.metrology.benchmark_models import BenchmarkCase
from squadron.metrology.benchmark_store import BenchmarkRecordStore
from squadron.metrology.identity import derive_project_id
from squadron.metrology.project_id import ProjectId
from squadron.metrology.slice_case_store import SliceCaseRecordStore
from squadron.metrology.slice_range_models import SliceRanges
from squadron.metrology.store import MetrologyStore
from tests.benchmark.slice_repos import (
    SliceProjectRepos,
    landing_of,
    slice_project_history,
)
from tests.conftest import run_test_git

REMOTE_URL = "https://github.com/manta/e2e-slice-project.git"
SET_NAME = "e2e-slices"


class CountingSuites:
    """Wraps the real suite runner and counts the suites that ran."""

    def __init__(self) -> None:
        self._inner = PythonBenchmarkAdapter()
        self.calls = 0

    def run_suite(self, ctx: SandboxContext, selection: SuiteSelection) -> SuiteRun:
        self.calls += 1
        return self._inner.run_suite(ctx, selection)


class RecordedRanges:
    """The ``slice_ranges`` record ``sq metrology slice-ranges`` would have stored."""

    def __init__(self, history: SliceProjectRepos, project: ProjectId) -> None:
        self._ranges = SliceRanges(
            record_id="sliceranges-e2e",
            project_id=project,
            slices={
                history.code.index: [landing_of(history.code)],
                history.docs.index: [landing_of(history.docs)],
            },
        )

    def get_slice_ranges(self, project_id: ProjectId) -> SliceRanges | None:
        return self._ranges


@dataclass(frozen=True)
class SetupDeps:
    """The qualification collaborators and ranges the slice runner still takes."""

    qualify: SliceQualifyDeps
    ranges: RecordedRanges


class Setup:
    def __init__(self, tmp_path: Path) -> None:
        self.history = slice_project_history(tmp_path / "history")
        run_test_git(self.history.repo, "remote", "add", "origin", REMOTE_URL)
        self.project = derive_project_id(str(self.history.repo))
        self.suites = CountingSuites()
        self.records = BenchmarkRecordStore(MetrologyStore(store_dir=tmp_path / "store"))
        runner = SubprocessRunner()
        counter = 0
        repo = self.history.repo

        def factory(start_sha: str) -> BenchmarkSandbox:
            nonlocal counter
            counter += 1
            return BenchmarkSandbox(
                start_sha=start_sha,
                sandbox_id=f"e2e-slice-{counter}",
                repo_root=repo,
                runner=runner,
                adapter=PythonBenchmarkAdapter(),
                harness_env=dict(os.environ),
                install_timeout_s=900,
                suite_timeout_s=300,
                root=tmp_path / "sandboxes",
            )

        qualify = SliceQualifyDeps(
            project_id=self.project,
            repo=repo,
            runner=runner,
            qualifications=SliceCaseRecordStore(self.records),
            cases=self.records,
            sandbox_factory=factory,
            adapter=PythonFixCaseAdapter(),
            suite_runner=self.suites,
            repeats=get_positive_int_config(BENCHMARK_QUALIFICATION_REPEATS_KEY, cwd=str(repo)),
            git_timeout_s=60,
            clock=lambda: datetime.now(UTC),
        )
        self.deps = SetupDeps(qualify=qualify, ranges=RecordedRanges(self.history, self.project))

    def build(self) -> SliceBuildResult:
        return build_slice_cases(
            [self.history.repo], SET_NAME, self.records, SubprocessRunner(), lambda line: None
        )

    def case_of(self, result: SliceBuildResult) -> BenchmarkCase:
        assert result.case_set is not None
        (case_id,) = result.case_set.case_ids
        case = self.records.get_case(case_id)
        assert case is not None
        return case
