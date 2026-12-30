"""Where a run resumes, and why that cannot always be told (slices 199, 481).

``sq runs list``, ``sq runs wait --json`` and the end of ``sq run`` all ask here, so they
cannot disagree. Imports neither ``run_outcome`` nor ``run_listing``, which import it.
"""

from __future__ import annotations

import logging
from collections.abc import Callable
from dataclasses import dataclass
from enum import StrEnum
from pathlib import Path

import yaml
from pydantic import ValidationError

from squadron.pipeline.batch_report import (
    BatchReport,
    BatchReportLoadError,
    ItemDecision,
    report_json_path,
    report_json_paths,
)
from squadron.pipeline.executor import ExecutionStatus
from squadron.pipeline.item_eligibility import (
    ItemResumeUnsupportedError,
    item_decisions,
    single_each_step,
)
from squadron.pipeline.loader import (
    load_named_pipeline,
    load_pipeline_file,
    pipeline_file_path,
    project_pipelines_dir,
)
from squadron.pipeline.models import PipelineDefinition
from squadron.pipeline.owned_record import RUNNING_STATUS
from squadron.pipeline.producer_only import ProducerOnlyError, narrow_for_params
from squadron.pipeline.run_liveness import RunLiveness
from squadron.pipeline.state import (
    RESUMABLE_STATUSES,
    RunState,
    first_unfinished_step_of,
)
from squadron.pipeline.until import UntilError, narrow_until_for_params

_logger = logging.getLogger(__name__)

DefinitionLoader = Callable[[RunState], PipelineDefinition]
ReportLoader = Callable[[Path], BatchReport]

# What a definition load may raise for a pipeline that is missing or broken (D7): the
# set discover_pipelines narrows to. Anything else propagates.
_DEFINITION_ERRORS = (OSError, UnicodeDecodeError, yaml.YAMLError, ValidationError)


class RunDirectoryUnknownError(Exception):
    """A run recorded no directory, so its project's pipelines cannot be located (D8).

    Not a pipeline that fails to load: the caller can name the directory and ask again.
    """

    def __init__(self, run_id: str) -> None:
        super().__init__(
            f"run {run_id} did not record the directory it started in; "
            "give the directory of its project"
        )
        self.run_id = run_id


def load_run_definition(state: RunState, unrecorded_directory: Path | None) -> PipelineDefinition:
    """The pipeline *state* belongs to, whole, looked up where the run started (D8).

    *unrecorded_directory* stands in for a directory that was not recorded or no longer
    exists. The current directory is never read. Raises ``RunDirectoryUnknownError`` when
    a pipeline has to be found by name and there is no directory at all.
    """
    if state.pipeline_path is not None:
        return load_pipeline_file(Path(state.pipeline_path))
    recorded = Path(state.working_directory) if state.working_directory is not None else None
    directory = recorded
    if unrecorded_directory is not None and (recorded is None or not recorded.is_dir()):
        directory = unrecorded_directory
    if directory is None:
        raise RunDirectoryUnknownError(state.run_id)
    # A resume in that directory runs a file of the pipeline's name before anything else.
    source_file = pipeline_file_path(str(directory / state.pipeline))
    if source_file is not None:
        return load_pipeline_file(source_file)
    return load_named_pipeline(state.pipeline, project_dir=project_pipelines_dir(directory))


def narrow_for_run(definition: PipelineDefinition, params: dict[str, object]) -> PipelineDefinition:
    """The steps a run with *params* has: ``--producer-only`` and ``--until`` cut some off.

    Raises ``ProducerOnlyError`` or ``UntilError`` when the pipeline no longer fits.
    """
    selection = narrow_for_params(definition, params)
    narrowed = definition if selection is None else selection.definition
    return narrow_until_for_params(narrowed, params)


class ResumeKind(StrEnum):
    STEP = "step"  # sq run --resume <run-id>
    ITEMS = "items"  # sq run --resume <run-id> --item N --decision ...


class ResumeProblem(StrEnum):
    """Why a run's resume point could not be determined, or cannot be used (199 D7, 481 D8)."""

    PIPELINE_UNAVAILABLE = "pipeline_unavailable"
    NO_UNFINISHED_STEP = "no_unfinished_step"
    ITEM_RESUME_UNSUPPORTED = "item_resume_unsupported"
    REPORT_UNREADABLE = "report_unreadable"
    DIRECTORY_UNKNOWN = "directory_unknown"  # recorded none, so its pipeline cannot be found
    DIRECTORY_GONE = "directory_gone"  # `sq run --resume` refuses a run whose directory is gone
    PIPELINE_CHANGED = "pipeline_changed"  # --producer-only or --until no longer fits the file


@dataclass(frozen=True)
class ResumePoint:
    kind: ResumeKind
    step_name: str
    open_items: int = 0  # 0 for STEP
    acceptable_items: int = 0  # 0 for STEP


_Resolution = tuple[ResumePoint | None, ResumeProblem | None]
_NOTHING_TO_RESUME: _Resolution = (None, None)


class DefinitionCache:
    """Loads each pipeline of each directory at most once per command (199 D12, 481 D8).

    Failures are remembered too. ``RunDirectoryUnknownError`` is not one: it passes through.
    """

    def __init__(self, load_definition: DefinitionLoader) -> None:
        self._load = load_definition
        # Keyed by load target and recorded directory; None for one that does not load.
        self._definitions: dict[tuple[str, str | None], PipelineDefinition | None] = {}
        self._failures: dict[str, str] = {}  # pipeline -> why it could not be loaded

    @property
    def failures(self) -> dict[str, str]:
        return dict(self._failures)

    def get(self, state: RunState) -> PipelineDefinition | None:
        """The run's whole definition, or ``None`` when it cannot be loaded.

        A failure is logged once per pipeline at DEBUG; the CLI reports it in one
        summary line rather than per run (174 D10).
        """
        key = (state.load_target, state.working_directory)
        if key not in self._definitions:
            try:
                self._definitions[key] = self._load(state)
            except _DEFINITION_ERRORS as exc:
                # Renamed, deleted or broken pipeline: the row shows a marker (D7).
                self._definitions[key] = None
                self._failures[state.load_target] = str(exc)
                _logger.debug("pipeline %s unavailable: %s", state.load_target, exc)
        return self._definitions[key]


def run_definition_loader(unrecorded_directory: Path | None) -> DefinitionLoader:
    """``load_run_definition`` with the directory for runs that recorded none."""
    return lambda state: load_run_definition(state, unrecorded_directory)


def resolve_resume(
    state: RunState,
    runs_dir: Path,
    definitions: DefinitionCache,
    load_report: ReportLoader,
    liveness: RunLiveness | None,
) -> _Resolution:
    """Where *state* resumes, or why that cannot be told; neither when nothing is open.

    *liveness* is that of a run still ``running``: an orphaned one resumes like a failed
    one, and any other may still be worked on. ``None`` for a run that has ended.
    Raises ``RunDirectoryUnknownError`` when *definitions* cannot tell where to look.
    """
    orphaned = state.status == RUNNING_STATUS and liveness is RunLiveness.ORPHANED
    if state.status in RESUMABLE_STATUSES or orphaned:
        resume, problem = _resolve_step(state, definitions)
    elif state.status == ExecutionStatus.COMPLETED.value:
        resume, problem = _resolve_items(state, runs_dir, definitions, load_report)
    else:
        return _NOTHING_TO_RESUME  # still running, or an unknown status
    if resume is not None and _directory_is_gone(state):
        return None, ResumeProblem.DIRECTORY_GONE
    return resume, problem


def _directory_is_gone(state: RunState) -> bool:
    return state.working_directory is not None and not Path(state.working_directory).is_dir()


def _steps_of_run(
    state: RunState, definitions: DefinitionCache
) -> tuple[PipelineDefinition | None, ResumeProblem | None]:
    """The run's pipeline cut to the steps the run has, or why there is none."""
    definition = definitions.get(state)
    if definition is None:
        return None, ResumeProblem.PIPELINE_UNAVAILABLE
    try:
        return narrow_for_run(definition, state.params), None
    except (ProducerOnlyError, UntilError):
        # The file changed since the run started; a resume refuses it the same way.
        return None, ResumeProblem.PIPELINE_CHANGED


def _resolve_step(state: RunState, definitions: DefinitionCache) -> _Resolution:
    """A paused, failed or orphaned run resumes at the step ``--resume`` would pick (D4)."""
    definition, problem = _steps_of_run(state, definitions)
    if definition is None:
        return None, problem
    step_name = first_unfinished_step_of(state, definition)
    if step_name is None:
        _logger.warning("run %s: %s but no unfinished step", state.run_id, state.status)
        return None, ResumeProblem.NO_UNFINISHED_STEP
    return ResumePoint(ResumeKind.STEP, step_name), None


def _resolve_items(
    state: RunState, runs_dir: Path, definitions: DefinitionCache, load_report: ReportLoader
) -> _Resolution:
    """A completed batch run resumes at its open items (slice 197 item resume)."""
    if not report_json_paths(runs_dir, state.run_id):
        return _NOTHING_TO_RESUME  # never ran an each step; no definition load
    definition, problem = _steps_of_run(state, definitions)
    if definition is None:
        return None, problem
    try:
        each = single_each_step(definition)
    except ItemResumeUnsupportedError as exc:
        _logger.warning(
            "run %s: pipeline %s has %d each steps; item resume needs exactly one",
            state.run_id,
            exc.pipeline,
            exc.each_count,
        )
        return None, ResumeProblem.ITEM_RESUME_UNSUPPORTED
    path = report_json_path(runs_dir, state.run_id, each.name)
    try:
        report = load_report(path)
    except BatchReportLoadError as exc:
        _logger.warning("run %s: report %s unreadable: %s", state.run_id, path, exc)
        return None, ResumeProblem.REPORT_UNREADABLE
    decisions = [item_decisions(record) for record in report.records]
    open_items = sum(1 for d in decisions if d)
    if open_items == 0:
        return _NOTHING_TO_RESUME
    acceptable = sum(1 for d in decisions if ItemDecision.ACCEPT in d)
    return ResumePoint(ResumeKind.ITEMS, each.name, open_items, acceptable), None
