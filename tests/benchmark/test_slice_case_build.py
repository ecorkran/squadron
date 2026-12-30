"""``build_slice_cases`` on throwaway git repos: git only, no sandbox, no model (slice 428 D1)."""

from __future__ import annotations

from collections.abc import Callable, Sequence
from pathlib import Path
from typing import Any

import pytest

from squadron.benchmark.build_errors import BuildHalted
from squadron.benchmark.slice_case_build import SliceBuildResult, build_slice_cases, parse_source_ref
from squadron.core.process_runner import ProcessResult, ProcessRunner, SubprocessRunner
from squadron.metrology.benchmark_models import BenchmarkCase, CaseKind
from squadron.metrology.benchmark_store import BenchmarkRecordStore
from squadron.metrology.identity import derive_project_id
from squadron.metrology.slice_case_models import SliceCandidateRejection
from squadron.metrology.slice_range_models import RangeUnresolvedReason
from squadron.metrology.store import MetrologyStore
from tests.benchmark.slice_repos import (
    SliceRepo,
    add_design_without_landing,
    branch_with_target_merge,
    design_written_on_branch,
    docs_only_slice,
    fast_forward_landing,
    no_task_file_at_fork,
    two_landings_of_one_slice,
    two_parent_landing,
    with_remote,
)
from tests.conftest import run_test_git

SET_NAME = "slices"
MAIN = "main"


def _main_target(repo: str) -> str:
    return MAIN


class _Run:
    """One build over *repos* with a real store; collects the printed lines."""

    def __init__(self, tmp_path: Path) -> None:
        self.store = BenchmarkRecordStore(MetrologyStore(store_dir=tmp_path / "store"))
        self.printed: list[str] = []

    def build(
        self,
        *built: SliceRepo,
        runner: ProcessRunner | None = None,
        target_of: Callable[[str], str] = _main_target,
    ) -> SliceBuildResult:
        return build_slice_cases(
            [item.repo for item in built],
            SET_NAME,
            self.store,
            runner or SubprocessRunner(),
            self.printed.append,
            target_of=target_of,
        )

    def case(self, result: SliceBuildResult, position: int = 0) -> BenchmarkCase:
        case = self.store.get_case(result.case_ids[position])
        assert case is not None
        return case


def _line_for(lines: Sequence[str], index: int) -> str:
    (line,) = [line for line in lines if f"slice {index} " in line]
    return line


def test_a_slice_landed_twice_uses_its_first_landing(tmp_path: Path) -> None:
    built = with_remote(two_landings_of_one_slice(tmp_path), "alpha")
    assert built.second is not None
    run = _Run(tmp_path)

    result = run.build(built)

    case = run.case(result)
    assert len(result.case_ids) == 1
    assert case.reference_sha == built.landing.tip
    assert case.reference_sha != built.second.tip
    assert parse_source_ref(case) == (built.index, built.landing.after)


def test_a_branch_that_merged_the_target_is_a_case_whose_diff_holds_the_branchs_paths(
    tmp_path: Path,
) -> None:
    built = with_remote(branch_with_target_merge(tmp_path), "alpha")
    run = _Run(tmp_path)

    case = run.case(run.build(built))

    paths = run_test_git(built.repo, "diff", "--name-only", case.start_sha, case.reference_sha).split()
    assert "other.txt" not in paths  # main's own commit, merged into the branch
    assert "src/app.py" in paths


def test_a_design_written_on_the_branch_is_no_design_at_fork(tmp_path: Path) -> None:
    built = with_remote(design_written_on_branch(tmp_path), "alpha")
    run = _Run(tmp_path)

    result = run.build(built)

    assert result.case_ids == ()
    assert SliceCandidateRejection.NO_DESIGN_AT_FORK.value in _line_for(run.printed, built.index)


def test_a_design_without_a_task_file_at_the_fork_is_no_tasks_at_fork(tmp_path: Path) -> None:
    built = with_remote(no_task_file_at_fork(tmp_path), "alpha")
    run = _Run(tmp_path)

    result = run.build(built)

    assert result.case_ids == ()
    assert SliceCandidateRejection.NO_TASKS_AT_FORK.value in _line_for(run.printed, built.index)


def test_a_docs_only_slice_has_no_code_change_and_a_slice_without_a_landing_says_why(
    tmp_path: Path,
) -> None:
    built = with_remote(docs_only_slice(tmp_path), "alpha")
    orphan = 700
    add_design_without_landing(built.repo, orphan)
    run = _Run(tmp_path)

    result = run.build(built)

    assert result.case_ids == ()
    assert SliceCandidateRejection.NO_CODE_CHANGE.value in _line_for(run.printed, built.index)
    reasons = {reason.value for reason in RangeUnresolvedReason}
    assert any(reason in _line_for(run.printed, orphan) for reason in reasons)


class _Tripwire:
    """A runner that records every process it was asked for."""

    def __init__(self) -> None:
        self.inner = SubprocessRunner()
        self.argvs: list[tuple[str, ...]] = []

    def run(self, argv: Sequence[str], **kwargs: Any) -> ProcessResult:
        self.argvs.append(tuple(argv))
        return self.inner.run(argv, **kwargs)


def test_two_repos_make_one_set_with_both_projects_and_run_nothing_but_git(
    tmp_path: Path,
) -> None:
    first = with_remote(two_parent_landing(tmp_path), "alpha")
    second = with_remote(fast_forward_landing(tmp_path), "beta")
    run = _Run(tmp_path)
    tripwire = _Tripwire()

    result = run.build(first, second, runner=tripwire)

    assert result.case_set is not None and result.case_set.version == 1
    cases = [run.case(result, position) for position in range(len(result.case_ids))]
    assert {case.project_id.value for case in cases} == {
        "github.com/manta/alpha",
        "github.com/manta/beta",
    }
    assert {case.kind for case in cases} == {CaseKind.SLICE}
    assert {argv[0] for argv in tripwire.argvs} == {"git"}  # no sandbox, suite or model call


def test_each_repo_reads_its_slices_at_its_own_target(tmp_path: Path) -> None:
    first = with_remote(two_parent_landing(tmp_path), "alpha")
    second = with_remote(fast_forward_landing(tmp_path), "beta")
    run_test_git(second.repo, "branch", "dev")  # dev holds slice 502's landing
    add_design_without_landing(second.repo, 799)  # a design only main has
    targets = {str(first.repo): MAIN, str(second.repo): "dev"}

    on_dev = _Run(tmp_path / "dev-store")
    on_dev.build(first, second, target_of=lambda repo: targets[repo])
    on_main = _Run(tmp_path / "main-store")
    on_main.build(first, second)

    assert not any("slice 799 " in line for line in on_dev.printed)
    assert any("slice 799 " in line for line in on_main.printed)
    assert any(f"slice {first.index} " in line for line in on_dev.printed)


def test_a_rebuild_of_an_unchanged_repo_keeps_the_case_ids_and_the_set_version(
    tmp_path: Path,
) -> None:
    built = with_remote(two_parent_landing(tmp_path), "alpha")
    run = _Run(tmp_path)

    first = run.build(built)
    second = run.build(built)

    assert second.case_ids == first.case_ids
    assert first.case_set is not None and second.case_set is not None
    assert (first.case_set.version, second.case_set.version) == (1, 1)


class _FailingIn:
    """A runner whose ``git ls-tree`` fails in one directory and works elsewhere."""

    def __init__(self, directory: Path) -> None:
        self._directory = str(directory)
        self._inner = SubprocessRunner()

    def run(self, argv: Sequence[str], **kwargs: Any) -> ProcessResult:
        if "ls-tree" in argv and kwargs.get("cwd") == self._directory:
            return ProcessResult(
                argv=tuple(argv), returncode=128, stdout="", stderr="fatal: bad object"
            )
        return self._inner.run(argv, **kwargs)


def test_a_git_failure_in_the_second_repo_halts_and_writes_no_set(tmp_path: Path) -> None:
    first = with_remote(two_parent_landing(tmp_path), "alpha")
    second = with_remote(fast_forward_landing(tmp_path), "beta")
    run = _Run(tmp_path)

    with pytest.raises(BuildHalted, match="beta.*ls-tree"):
        run.build(first, second, runner=_FailingIn(second.repo))

    assert run.store.get_case_set(SET_NAME) is None
    assert run.store.list_cases(derive_project_id(str(first.repo))) != []  # the first repo's case stays


def test_the_output_is_a_line_per_slice_then_the_counts_and_the_set(tmp_path: Path) -> None:
    code = with_remote(two_parent_landing(tmp_path), "alpha")
    docs = with_remote(docs_only_slice(tmp_path), "beta")
    run = _Run(tmp_path)

    result = run.build(code, docs)

    case = run.case(result)
    fork = code.landing.fork[:12]
    assert run.printed[0].startswith(f"alpha  slice {code.index}  case {case.case_id}  (fork {fork}")
    assert run.printed[1].startswith(
        f"beta   slice {docs.index}  {SliceCandidateRejection.NO_CODE_CHANGE.value}"
    )
    assert run.printed[-2] == f"cases 1 · {SliceCandidateRejection.NO_CODE_CHANGE.value} 1"
    assert run.printed[-1] == f"case set {SET_NAME} v1"
    assert tuple(run.printed) == result.lines
