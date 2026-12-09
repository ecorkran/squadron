"""Build slice cases from git alone: no sandbox, no suite, no model call (slice 428 D1).

Per repository the build reads the slice indices from the design files at the repo's target,
resolves each slice's landings (403's ``record_slice_ranges``), takes the first landing, and
checks three facts read from git at fixed shas: a design file and a task file at the fork, and
a changed path in ``fork..tip`` that diff normalization keeps. A slice that fails one is
printed with the reason and is not a case. The case set is written once, after every repo
has finished, so a git failure leaves no set version behind.
"""

from __future__ import annotations

import logging
import re
from collections.abc import Callable, Sequence
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path

from squadron.benchmark.build_errors import BuildHalted, halt
from squadron.benchmark.slice_discovery import code_paths
from squadron.benchmark.slice_git import SliceHarnessError, run_git
from squadron.benchmark.slice_task import TaskText, TaskTextRejection, task_text_at
from squadron.codehost.git_refs import GIT_QUERY_TIMEOUT_SECONDS
from squadron.core.process_runner import ProcessRunner
from squadron.metrology.benchmark_models import (
    BenchmarkCase,
    CaseKind,
    CaseProvenance,
    CaseSet,
)
from squadron.metrology.benchmark_store import BenchmarkRecordStore
from squadron.metrology.errors import MetrologyStoreError
from squadron.metrology.identity import derive_project_id
from squadron.metrology.project_id import ProjectId
from squadron.metrology.replay_models import ReplayPhase
from squadron.metrology.slice_case_models import SliceCandidateRejection
from squadron.metrology.slice_range import SliceRangeResult, record_slice_ranges
from squadron.metrology.slice_range_models import RangeUnresolvedReason, SliceLanding
from squadron.replay.start_point import ARTIFACT_KINDS
from squadron.review.git_utils import resolve_diff_base

_logger = logging.getLogger(__name__)

BUILT_BY = "sq benchmark slice-cases build"
SOURCE_REF = "slice:{index}@{after_sha}"
_SOURCE_REF = re.compile(r"^slice:(?P<index>\d+)@(?P<after>\w+)$")
_SHA_PREVIEW = 12
#: The order the counts line lists outcomes in: the build's own rejections, then 403's reasons.
_OUTCOME_ORDER = (
    SliceCandidateRejection.NO_DESIGN_AT_FORK.value,
    SliceCandidateRejection.NO_TASKS_AT_FORK.value,
    SliceCandidateRejection.NO_CODE_CHANGE.value,
    *(reason.value for reason in RangeUnresolvedReason),
)


def source_ref(index: int, landing_after_sha: str) -> str:
    """The case's provenance reference; not part of the case id."""
    return SOURCE_REF.format(index=index, after_sha=landing_after_sha)


def parse_source_ref(case: BenchmarkCase) -> tuple[int, str]:
    """The slice index and landing sha a slice case was built from; anything else raises."""
    match = _SOURCE_REF.match(case.provenance.source_ref)
    if match is None:
        raise ValueError(f"case {case.case_id} is not a slice case: {case.provenance.source_ref!r}")
    return int(match["index"]), match["after"]


@dataclass(frozen=True)
class SliceBuildResult:
    """Every line printed, the cases built, the set written (``None`` when no case was built)."""

    lines: tuple[str, ...]
    case_ids: tuple[str, ...]
    case_set: CaseSet | None


def build_slice_cases(
    repos: Sequence[Path],
    set_name: str,
    store: BenchmarkRecordStore,
    runner: ProcessRunner,
    on_line: Callable[[str], None],
    timeout_s: float = GIT_QUERY_TIMEOUT_SECONDS,
    target_of: Callable[[str], str] = resolve_diff_base,
) -> SliceBuildResult:
    """Build the cases of every repo and write them as one case set.

    *target_of* names the ref a repo's slices merge into (its integration branch, else main).
    A git call that does not answer raises ``BuildHalted`` and no set version is written;
    cases already written stay in the store, in no set.
    """
    lines: list[str] = []
    counts: dict[str, int] = {}
    case_ids: list[str] = []
    width = max(len(repo.name) for repo in repos)

    def emit(line: str) -> None:
        lines.append(line)
        on_line(line)

    for repo in repos:
        label = repo.name.ljust(width)
        try:
            outcomes = _build_repo(repo, target_of(str(repo)), store, runner, timeout_s)
        except SliceHarnessError as exc:
            raise halt(f"{repo.name}: {exc}") from exc
        except MetrologyStoreError as exc:
            raise halt(f"{repo.name}: could not write the build's records: {exc}") from exc
        for outcome in outcomes:
            emit(f"{label}  slice {outcome.index}  {outcome.text}")
            counts[outcome.key] = counts.get(outcome.key, 0) + 1
            if outcome.case_id is not None:
                case_ids.append(outcome.case_id)
    emit(_counts_line(counts))
    case_set = _write_set(store, set_name, case_ids)
    if case_set is not None:
        emit(f"case set {case_set.name} v{case_set.version}")
    return SliceBuildResult(tuple(lines), tuple(case_ids), case_set)


@dataclass(frozen=True)
class _SliceOutcome:
    index: int
    key: str  # "cases" or a rejection / unresolved reason value
    text: str
    case_id: str | None = None


def _build_repo(
    repo: Path, target: str, store: BenchmarkRecordStore, runner: ProcessRunner, timeout_s: float
) -> list[_SliceOutcome]:
    project = derive_project_id(str(repo))
    indices = _design_indices(repo, target, runner, timeout_s)
    results = record_slice_ranges(indices, str(repo), target, store.metrology_store, project)
    outcomes: list[_SliceOutcome] = []
    for result in sorted(results, key=lambda r: r.index):
        outcomes.append(_slice_outcome(result, repo, project, store, runner, timeout_s))
    return outcomes


def _design_indices(repo: Path, target: str, runner: ProcessRunner, timeout_s: float) -> list[int]:
    """The slice indices of the design files at *target*, archive subdirectories included."""
    kind = ARTIFACT_KINDS[ReplayPhase.DESIGN]
    listing = run_git(
        runner, repo, ("ls-tree", "-r", "-z", "--name-only", target, f"{kind.directory}/"), timeout_s
    )
    pattern = re.compile(rf"(?:^|/)(\d+)-{re.escape(kind.stem)}\..+\.md$")
    found = {int(m[1]) for path in listing.split("\0") if (m := pattern.search(path))}
    return sorted(found)


def _slice_outcome(
    result: SliceRangeResult,
    repo: Path,
    project: ProjectId,
    store: BenchmarkRecordStore,
    runner: ProcessRunner,
    timeout_s: float,
) -> _SliceOutcome:
    index = result.index
    if not result.landings:
        reason = result.reason
        if reason is RangeUnresolvedReason.GIT_ERROR or reason is None:
            raise SliceHarnessError(f"slice {index}: git could not resolve its landing")
        return _SliceOutcome(index, reason.value, reason.value)
    landing = result.landings[0].landing  # several landings: the first, oldest by landing order
    task = task_text_at(landing.fork_sha, index, repo, runner, timeout_s)
    if isinstance(task, TaskTextRejection):
        return _SliceOutcome(index, task.rejection.value, f"{task.rejection.value}: {task.detail}")
    paths = code_paths(landing.fork_sha, landing.tip_sha, repo, runner, timeout_s)
    if not paths:
        span = f"{landing.fork_sha[:_SHA_PREVIEW]}..{landing.tip_sha[:_SHA_PREVIEW]}"
        key = SliceCandidateRejection.NO_CODE_CHANGE.value
        return _SliceOutcome(index, key, f"{key}: no changed path survives normalization in {span}")
    case = _case_for(index, landing, task, project)
    store.write_case(case)
    detail = f"(fork {landing.fork_sha[:_SHA_PREVIEW]}, {len(paths)} code paths)"
    return _SliceOutcome(index, "cases", f"case {case.case_id}  {detail}", case.case_id)


def _case_for(index: int, landing: SliceLanding, task: TaskText, project: ProjectId) -> BenchmarkCase:
    return BenchmarkCase.build(
        project_id=project,
        kind=CaseKind.SLICE,
        start_sha=landing.fork_sha,
        reference_sha=landing.tip_sha,
        task_text=task.text,
        hidden_tests=(),
        hidden_fixtures=(),
        superseded_tests=(),
        excluded_tests=(),
        grader_commands=(),
        provenance=CaseProvenance(
            source_ref=source_ref(index, landing.after_sha),
            created_at=datetime.now(UTC),
            built_by=BUILT_BY,
        ),
    )


def _counts_line(counts: dict[str, int]) -> str:
    parts = [f"cases {counts.get('cases', 0)}"]
    parts += [f"{key} {counts[key]}" for key in _OUTCOME_ORDER if counts.get(key)]
    return " · ".join(parts)


def _write_set(store: BenchmarkRecordStore, name: str, case_ids: Sequence[str]) -> CaseSet | None:
    if not case_ids:
        return None
    try:
        return store.write_case_set(name, sorted(set(case_ids)))
    except MetrologyStoreError as exc:
        message = f"could not write case set '{name}': {exc}"
        _logger.exception(message)
        raise BuildHalted(message) from exc
