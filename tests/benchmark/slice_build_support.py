"""A built slice project for the tests that replay it: real git history, a real store.

``Setup`` builds the ``slice_project`` fixture history, then builds its slice cases with the
git-only build (slice 428 D1) and offers sandboxes on its start commits.
"""

from __future__ import annotations

import os
from pathlib import Path

from squadron.benchmark.python_adapter import PythonBenchmarkAdapter
from squadron.benchmark.sandbox import BenchmarkSandbox
from squadron.benchmark.slice_case_build import SliceBuildResult, build_slice_cases
from squadron.core.process_runner import SubprocessRunner
from squadron.metrology.benchmark_models import BenchmarkCase
from squadron.metrology.benchmark_store import BenchmarkRecordStore
from squadron.metrology.identity import derive_project_id
from squadron.metrology.store import MetrologyStore
from tests.benchmark.slice_repos import (
    slice_project_history,
)
from tests.conftest import run_test_git

REMOTE_URL = "https://github.com/manta/e2e-slice-project.git"
SET_NAME = "e2e-slices"


class Setup:
    def __init__(self, tmp_path: Path) -> None:
        self.history = slice_project_history(tmp_path / "history")
        run_test_git(self.history.repo, "remote", "add", "origin", REMOTE_URL)
        self.project = derive_project_id(str(self.history.repo))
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

        self.sandbox_factory = factory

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
