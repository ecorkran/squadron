"""Pipeline run state persistence.

Provides StateManager, RunState, StepState, CheckpointState, and
SchemaVersionError for storing and resuming pipeline execution state.

State files are written as JSON to ~/.config/squadron/runs/ using atomic
write-then-rename to prevent corruption on interrupted writes.
"""

from __future__ import annotations

import dataclasses
import json
import logging
import os
import re
import socket
import uuid
from collections.abc import Callable, Collection
from datetime import UTC, datetime
from enum import StrEnum
from pathlib import Path
from typing import TYPE_CHECKING, cast

from pydantic import BaseModel, ValidationError

from squadron.pipeline.control_params import RUN_FIRST_HEAD
from squadron.pipeline.convergence import ComparedReview, NotConvergingPause
from squadron.pipeline.executor import ExecutionStatus, PipelineResult, StepResult
from squadron.pipeline.loop_ledger import LoopCommitLedger
from squadron.pipeline.models import ActionResult, prior_output_key
from squadron.pipeline.run_claim import RunLiveError, claim_lock
from squadron.pipeline.run_log import remove_run_log, remove_stray_logs

if TYPE_CHECKING:
    from squadron.pipeline.models import PipelineDefinition
    from squadron.pipeline.run_observer import RunObserver

_logger = logging.getLogger(__name__)

__all__ = [
    "ExecutionMode",
    "StateManager",
    "RunState",
    "StepState",
    "CheckpointState",
    "CompactSummary",
    "SchemaVersionError",
]

_SCHEMA_VERSION = 5
_SUPPORTED_SCHEMA_VERSIONS = {3, 4, 5}

# Statuses that mean "not actually done" despite being recorded in
# completed_steps. FAILED is included because the top-level walk appends the
# step via the same unconditional _append_step before returning on failure
# (see executor.py), so a failed step is recorded complete by the identical
# mechanism a paused step is.
RESUMABLE_STATUSES = frozenset({ExecutionStatus.PAUSED.value, ExecutionStatus.FAILED.value})

# Status init_run writes for a live run. Not an ExecutionStatus member; typing
# RunState.status as an enum that includes it is a schema change (slice 199 D10).
RUNNING_STATUS = "running"


def first_unfinished_step_of(state: RunState, definition: PipelineDefinition) -> str | None:
    """Return name of the first step in *definition* not completed in *state*.

    A step recorded with a status in RESUMABLE_STATUSES (PAUSED, FAILED)
    is not treated as done, so resume returns to that step rather than
    past it.
    """
    completed = {s.step_name for s in state.completed_steps if s.status not in RESUMABLE_STATUSES}
    for step in definition.steps:
        if step.name not in completed:
            return step.name
    return None


# ---------------------------------------------------------------------------
# Enums
# ---------------------------------------------------------------------------


class ExecutionMode(StrEnum):
    """Identifies which runner was used to start a pipeline run."""

    SDK = "sdk"
    PROMPT_ONLY = "prompt-only"


# ---------------------------------------------------------------------------
# Exceptions
# ---------------------------------------------------------------------------


class SchemaVersionError(Exception):
    """Raised when a state file has an unsupported schema_version."""

    def __init__(self, version: object) -> None:
        super().__init__(f"Unsupported state file schema_version: {version!r}")
        self.version = version


# What reading a present run-state file can raise (StateManager._load_raw): unreadable
# file, undecodable text, corrupt JSON, unsupported schema version, or a shape that
# fails RunState validation.
STATE_READ_ERRORS: tuple[type[Exception], ...] = (
    OSError,
    UnicodeDecodeError,
    json.JSONDecodeError,
    SchemaVersionError,
    ValidationError,
)


# ---------------------------------------------------------------------------
# Pydantic models (external boundary: file I/O)
# ---------------------------------------------------------------------------


class StepState(BaseModel):
    """Persisted record of a single completed pipeline step."""

    step_name: str
    step_type: str
    status: str  # ExecutionStatus string value
    verdict: str | None = None
    # Numeric scoring foundation (slice 300): hoisted from the last non-None
    # action score, mirroring verdict. Default None → older state files load.
    score: float | None = None
    outputs: dict[str, object] = {}
    action_results: list[dict[str, object]] = []
    # Slice 176 D3: a loop's earlier rounds, one list of action dicts per round, in
    # order; the final round stays in ``action_results``. Defaults let older files load.
    prior_round_results: list[list[dict[str, object]]] = []
    # Slice 202: the commits a planning loop made. None for older files and other steps.
    loop_commits: LoopCommitLedger | None = None
    accepted: bool = False
    exhausted: bool = False
    iteration: int = 0
    completed_at: datetime


def restored_action_results(step_state: StepState) -> list[tuple[int, ActionResult]]:
    """A step's stored action results as ``(index, ActionResult)``, earlier loop rounds first.

    The order and indices match how the executor accumulates ``prior_outputs``, so
    ``prior_output_key(step, type, index)`` rebuilds the original key. A record that
    cannot be reconstructed is skipped with a warning and leaves a gap in the indices.
    """
    stored = [
        *(d for round_ in step_state.prior_round_results for d in round_),
        *step_state.action_results,
    ]
    valid_fields = set(ActionResult.__dataclass_fields__)
    restored: list[tuple[int, ActionResult]] = []
    for idx, ar_dict in enumerate(stored):
        filtered = {k: v for k, v in ar_dict.items() if k in valid_fields}
        try:
            restored.append((idx, ActionResult(**filtered)))  # type: ignore[arg-type]
        except TypeError:
            # ActionResult is a plain dataclass; the only realistic failure from an
            # arbitrary stored dict is a missing required field (an older or
            # hand-edited state file). One bad record must not block restoring the rest.
            _logger.warning(
                "Could not reconstruct ActionResult from stored dict: %r", ar_dict, exc_info=True
            )
    return restored


class CheckpointState(BaseModel):
    """Metadata captured when a pipeline pauses at a checkpoint."""

    reason: str
    step: str
    verdict: str | None = None
    paused_at: datetime
    # Set by a parent-conflict pause (slice 438 D5) and a not-converging one (slice 952
    # D5): the review that paused and the round a resume runs. Only a parent conflict
    # records a question, what the Project Manager is asked. Absent in older files.
    question: str | None = None
    review_file: str | None = None
    resume_round: int | None = None
    # Set only by a not-converging pause (slice 952 D5). Absent in older files.
    compared_reviews: tuple[ComparedReview, ComparedReview] | None = None
    document_path: str | None = None
    document_lines: int | None = None
    max_lines: int | None = None
    # Whether this pause starts ``pipeline.on_pause_command`` (slice 481 D6). Absent in
    # older files, where it is not known.
    has_pause_command: bool | None = None

    @property
    def parent_conflict(self) -> bool:
        """True for a parent-conflict pause, the only kind that records a question."""
        return self.question is not None

    @property
    def not_converging(self) -> bool:
        """True for a not-converging pause, the only kind that records compared reviews."""
        return self.compared_reviews is not None

    def not_converging_pause(self) -> NotConvergingPause | None:
        """The recorded not-converging pause, or None for a pause of another kind."""
        if self.compared_reviews is None:
            return None
        if self.resume_round is None:
            raise ValueError(f"step {self.step}: a not-converging record has no resume round")
        return NotConvergingPause(
            review_file=self.review_file,
            resume_round=self.resume_round,
            verdict=self.verdict,
            compared_reviews=self.compared_reviews,
            document_path=self.document_path,
            document_lines=self.document_lines,
            max_lines=self.max_lines,
        )


class CompactSummary(BaseModel):
    """A persisted compact summary captured by a compact step.

    Keyed in ``RunState.compact_summaries`` by a string of the form
    ``"{source_step_index}:{source_step_name}"``. Slice 159 will extend
    this key with a branch suffix for fan-out branches.
    """

    key: str
    text: str
    summary_model: str | None
    source_step_index: int
    source_step_name: str
    created_at: datetime


class RunOwner(BaseModel):
    """The process that owns a running run (slice 174 D2)."""

    pid: int
    hostname: str
    claimed_at: datetime
    heartbeat_interval_s: int  # the writer's interval; readers judge staleness by it

    @classmethod
    def current(cls, heartbeat_interval_s: int) -> RunOwner:
        """An owner record for this process, claimed now."""
        return cls(
            pid=os.getpid(),
            hostname=socket.gethostname(),
            claimed_at=datetime.now(UTC),
            heartbeat_interval_s=heartbeat_interval_s,
        )


class ActiveItem(BaseModel):
    """The ``each`` item a run is working on now (slice 174 D2)."""

    position: int  # 0-based position in the each step's item list
    total: int
    index: str | None  # the item's own "index" field when present (plan slice index)


class ProducerOnlyRecord(BaseModel, frozen=True):
    """What ``sq run --producer-only`` kept and dropped (slice 424 D3)."""

    step: str  # the producer step the run executes
    skipped: list[str]  # every other top-level step, in definition order


class RunState(BaseModel):
    """Complete persisted state of a pipeline run."""

    schema_version: int = _SCHEMA_VERSION
    run_id: str
    pipeline: str
    params: dict[str, object]
    execution_mode: ExecutionMode = ExecutionMode.SDK
    started_at: datetime
    updated_at: datetime
    status: str  # ExecutionStatus string value
    current_step: str | None = None
    completed_steps: list[StepState] = []
    checkpoint: CheckpointState | None = None
    compact_summaries: dict[str, CompactSummary] = {}

    pool_selections: list[dict[str, object]] = []

    # Liveness and progress (schema v5, slice 174 D2). None in v3/v4 files.
    owner: RunOwner | None = None
    heartbeat_at: datetime | None = None
    active_step: str | None = None  # the step running now; current_step keeps its meaning
    progress_at: datetime | None = None  # last step start, item start or step completion
    active_item: ActiveItem | None = None

    # Absolute source path when the run started from a pipeline file; None for
    # named runs and for states written before slice 940 (D4).
    pipeline_path: str | None = None

    # True for a run `sq replay` started: a controlled experiment, not an observed run
    # (#229). Absent in older files, which read as False.
    replay: bool = False

    # Set for a ``sq run --producer-only`` run (slice 424 D3). Absent in older files,
    # which read as None; no schema-version bump.
    producer_only: ProducerOnlyRecord | None = None

    # Absolute directory the run started in; resume keeps it (#303). None in older
    # files and in scratch runs that never record it.
    working_directory: str | None = None

    # Resolved root of the checkout the run started in; resume keeps it (slice 481 D7).
    # None in older files and when git could not be run.
    project_root: str | None = None

    # The log of a run that was started or resumed with ``sq run --background`` (slice
    # 482 D9). None in older files and for a run that never was in the background.
    log_path: str | None = None

    # The model a resume gave the run in place of its ``model`` param (#429). It stays out
    # of ``params``, which must equal those of the command that started the run for
    # ``find_matching_run()``. None in older files and while the run keeps its own model.
    resume_model: str | None = None

    # Set when a git fault ended the run before its step was recorded (#381).
    halt_step: str | None = None
    halt_message: str | None = None

    @property
    def load_target(self) -> str:
        """What ``load_pipeline`` is given to reload this run's pipeline (D4).

        The recorded source path when there is one (never lowercased), else the name.
        """
        return self.pipeline_path or self.pipeline

    def resume_params(self, model: str | None = None) -> dict[str, object]:
        """The params the run goes on with, on *model* or else on its last model (#429)."""
        params = dict(self.params)
        if (current := model or self.resume_model) is not None:
            params["model"] = current
        return params

    def use_model(self, model: str) -> None:
        """Go on with *model*, now and in every later resume that names none (#429)."""
        self.resume_model = model if model != self.params.get("model") else None

    def paused_on_parent_conflict(self, step_name: str) -> bool:
        """True while *step_name*'s latest record is its parent-conflict pause (438 D5).

        A step that finished, failed or paused again has a newer record or checkpoint.
        A run killed during the ruled round writes neither, so it resumes the same way.
        """
        checkpoint = self.checkpoint
        if checkpoint is None or not checkpoint.parent_conflict:
            return False
        return self._still_paused_at(step_name, checkpoint)

    def paused_not_converging(self, step_name: str) -> bool:
        """True while *step_name*'s latest record is its not-converging pause (952 D6)."""
        checkpoint = self.checkpoint
        if checkpoint is None or not checkpoint.not_converging:
            return False
        return self._still_paused_at(step_name, checkpoint)

    def _still_paused_at(self, step_name: str, checkpoint: CheckpointState) -> bool:
        """Whether *checkpoint* is *step_name*'s and no newer record of the step follows it."""
        if checkpoint.step != step_name:
            return False
        latest = next((s for s in reversed(self.completed_steps) if s.step_name == step_name), None)
        return latest is not None and latest.status == ExecutionStatus.PAUSED.value

    def active_compact_summary_for_resume(self, resume_step_index: int) -> CompactSummary | None:
        """Return the most recent applicable compact summary for resume.

        Returns the summary whose ``source_step_index`` is the highest value
        strictly less than ``resume_step_index``, or ``None`` if no such
        summary exists.
        """
        applicable = [
            s for s in self.compact_summaries.values() if s.source_step_index < resume_step_index
        ]
        if not applicable:
            return None
        return max(applicable, key=lambda s: s.source_step_index)


@dataclasses.dataclass(frozen=True)
class UnreadableRun:
    """A run-state file that could not be read (slice 174 D9)."""

    path: Path
    mtime: datetime | None  # None when even the file's metadata cannot be read
    reason: str
    # True for a file whose schema version this build does not read: it may be a
    # newer squadron's live run, so it is not junk.
    unsupported_schema: bool = False

    @property
    def run_id(self) -> str:
        return self.path.stem


@dataclasses.dataclass(frozen=True)
class RunScan:
    states: list[RunState]
    unreadable: list[UnreadableRun]


def _unreadable(path: Path, exc: Exception) -> UnreadableRun:
    try:
        mtime: datetime | None = datetime.fromtimestamp(path.stat().st_mtime, UTC)
    except OSError:
        mtime = None  # the file vanished or its directory is unreadable; age is unknown
    return UnreadableRun(
        path,
        mtime,
        f"{type(exc).__name__}: {exc}",
        unsupported_schema=isinstance(exc, SchemaVersionError),
    )


# ---------------------------------------------------------------------------
# StateManager
# ---------------------------------------------------------------------------

_SLUG_RE = re.compile(r"[^a-z0-9]+")
# A caller-chosen run id becomes a file name, so it may not contain path separators.
_RUN_ID_RE = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]{0,127}")


def check_run_id(run_id: str) -> None:
    """Raise ``ValueError`` unless *run_id* is a valid caller-chosen run id."""
    if not _RUN_ID_RE.fullmatch(run_id):
        raise ValueError(
            f"invalid run id '{run_id}': use letters, digits, '.', '_' or '-', "
            "starting with a letter or digit, at most 128 characters"
        )


def new_run_id(pipeline_name: str) -> str:
    """A run id nobody has used yet: the date, the pipeline's name and a random part."""
    date = datetime.now(UTC).strftime("%Y%m%d")
    slug = _SLUG_RE.sub("-", pipeline_name.lower()).strip("-")
    return f"run-{date}-{slug}-{uuid.uuid4().hex[:8]}"


def state_file_name(run_id: str) -> str:
    """The run-state file name for *run_id*; reports beside it share the prefix."""
    return f"{run_id}.json"


_RUNS_DIR_UNDER_HOME = Path(".config") / "squadron" / "runs"


def runs_dir_under(home: Path) -> Path:
    """Where run state lives for a process whose ``HOME`` is *home*."""
    return home / _RUNS_DIR_UNDER_HOME


def _default_runs_dir() -> Path:
    return runs_dir_under(Path.home())


class StateManager:
    """Manages pipeline run state files on disk."""

    def __init__(self, runs_dir: Path | None = None) -> None:
        self._runs_dir = runs_dir if runs_dir is not None else _default_runs_dir()
        self._runs_dir.mkdir(parents=True, exist_ok=True)

    @property
    def runs_dir(self) -> Path:
        """Where run state files live; per-run artifacts sit beside them."""
        return self._runs_dir

    # ------------------------------------------------------------------
    # Private helpers
    # ------------------------------------------------------------------

    def _state_path(self, run_id: str) -> Path:
        return self._runs_dir / state_file_name(run_id)

    def _write_atomic(self, path: Path, data: str) -> None:
        """Write *data* to *path* atomically via a sibling .tmp file."""
        tmp = path.with_suffix(".tmp")
        tmp.write_text(data, encoding="utf-8")
        tmp.replace(path)

    def _load_raw(self, path: Path) -> RunState:
        """Read, parse, and validate a state file. Raises on version mismatch."""
        raw = json.loads(path.read_text(encoding="utf-8"))
        if not isinstance(raw, dict):
            raise ValueError(f"run state {path} is not a JSON object")
        version = cast(dict[str, object], raw).get("schema_version")
        if version not in _SUPPORTED_SCHEMA_VERSIONS:
            raise SchemaVersionError(version)
        return RunState.model_validate(raw)

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def init_run(
        self,
        pipeline_name: str,
        params: dict[str, object],
        run_id: str | None = None,
        execution_mode: ExecutionMode = ExecutionMode.SDK,
        *,
        owner: RunOwner | None = None,
        pipeline_path: str | None = None,
        replay: bool = False,
        working_directory: str | None = None,
        project_root: str | None = None,
        producer_only: ProducerOnlyRecord | None = None,
        log_path: str | None = None,
    ) -> str:
        """Create an initial state file and return the run_id.

        With *replay*, the run is marked as a replay experiment so observed-run
        reports leave it out (#229). *producer_only* records a ``--producer-only``
        run's kept step and skipped steps (slice 424).

        With *owner*, the write that creates the ``running`` file also records
        the owner, so no v5 ``running`` file is ever ownerless (slice 174 D13).
        With *pipeline_path*, the absolute source file of a path run is kept so
        resume reloads that file rather than a same-named pipeline (slice 940 D4).
        *working_directory* is where the run started, so an outside tool can find
        the checkout to resume it in (#303). *project_root* is that checkout's root
        (slice 481 D7). *log_path* is the log of a background run (slice 482 D9).

        A given *run_id* names a new run: an existing file for it raises
        ``FileExistsError`` rather than being overwritten (slice 177 D4). Resuming
        an existing run is ``claim``, not ``init_run``. An invalid given id raises
        ``ValueError`` (``check_run_id``).
        """
        pipeline_name = pipeline_name.lower()
        now = datetime.now(UTC)
        if run_id is None:
            run_id = new_run_id(pipeline_name)
        else:
            check_run_id(run_id)
            if self.has_record(run_id):
                raise FileExistsError(f"run state for '{run_id}' already exists")

        state = RunState(
            run_id=run_id,
            pipeline=pipeline_name,
            params=params,
            execution_mode=execution_mode,
            started_at=now,
            updated_at=now,
            status=RUNNING_STATUS,
            owner=owner,
            heartbeat_at=now if owner is not None else None,
            progress_at=now if owner is not None else None,
            pipeline_path=pipeline_path,
            replay=replay,
            producer_only=producer_only,
            working_directory=working_directory,
            project_root=project_root,
            log_path=log_path,
        )
        self._save(state)
        self.prune(pipeline_name)
        remove_stray_logs(self._runs_dir, self.has_record)
        return run_id

    def has_record(self, run_id: str) -> bool:
        """Whether *run_id* has a state file, readable or not."""
        return self._state_path(run_id).exists()

    def observer(self, run_id: str, has_pause_command: Callable[[], bool] | None = None) -> RunObserver:
        """Return the ``RunObserver`` that records *run_id*'s progress (D12).

        *has_pause_command* is passed on to ``record_step_completed()``.
        """
        from squadron.pipeline.run_observer import RunStateRecorder

        return RunStateRecorder(self, run_id, has_pause_command)

    def record_step_completed(
        self,
        run_id: str,
        step_result: StepResult,
        has_pause_command: Callable[[], bool] | None = None,
    ) -> None:
        """Append a completed step and record any compact summaries it produced.

        *has_pause_command* tells whether a pause starts the configured command. It is
        called only when the step paused; without it no command starts (slice 481 D6).
        """
        self._append_step(run_id, step_result, has_pause_command)
        self._maybe_record_compact_summaries(run_id, step_result)

    def claim(
        self,
        run_id: str,
        owner: RunOwner,
        *,
        log_path: str | None = None,
        model: str | None = None,
    ) -> None:
        """Mark a resumed run ``running`` under *owner*, in one write (D13).

        With *log_path*, the same write records it; without one, the run keeps the path
        it has (slice 482 D9). *model* works the same way (#429).

        Raises ``RunLiveError`` when the run is already ``running`` under a live owner.
        The check and the write happen under ``claim_lock()``, so of two simultaneous
        resumes only one succeeds. It can wait for that lock, so call it off the event loop.
        """
        from squadron.pipeline.run_liveness import is_live

        with claim_lock(self._runs_dir, run_id):
            state = self.load(run_id)
            now = datetime.now(UTC)
            if state.owner is not None and is_live(state, now=now, hostname=owner.hostname):
                raise RunLiveError(run_id, state.owner)
            state.status = RUNNING_STATUS
            state.owner = owner
            state.heartbeat_at = now
            state.progress_at = now
            state.updated_at = now
            if log_path is not None:
                state.log_path = log_path
            if model is not None:
                state.use_model(model)
            self._save(state)

    def record_resume_model(self, run_id: str, model: str) -> None:
        """Save *model* for a prompt-only run, which nothing claims (#429)."""
        state = self.load(run_id)
        state.use_model(model)
        state.updated_at = datetime.now(UTC)
        self._save(state)

    def heartbeat(self, run_id: str) -> None:
        """Rewrite ``heartbeat_at`` only; an I/O or read failure logs a WARNING (D6)."""

        def beat(state: RunState, now: datetime) -> None:
            state.heartbeat_at = now

        self._write_progress(run_id, beat, "heartbeat")

    def record_step_started(self, run_id: str, step_name: str) -> None:
        """Record *step_name* as the active step; I/O failure logs a WARNING (D6)."""

        def start(state: RunState, now: datetime) -> None:
            state.active_step = step_name
            state.active_item = None
            state.progress_at = now

        self._write_progress(run_id, start, "step start")

    def record_item_started(self, run_id: str, item: ActiveItem) -> None:
        """Record *item* as the active ``each`` item; I/O failure logs a WARNING (D6)."""

        def start(state: RunState, now: datetime) -> None:
            state.active_item = item
            state.progress_at = now

        self._write_progress(run_id, start, "item start")

    def _write_progress(
        self, run_id: str, change: Callable[[RunState, datetime], None], what: str
    ) -> None:
        """Load, *change* and rewrite the run's state; expected failures are not fatal.

        A run is not killed because its bookkeeping failed: an I/O or read
        error is logged and the run continues, turning stale if it persists
        (D6). Any other exception is a defect and propagates.
        """
        try:
            state = self.load(run_id)
            change(state, datetime.now(UTC))
            self._save(state)
        except STATE_READ_ERRORS as exc:
            _logger.warning("run %s: %s write failed: %s", run_id, what, exc)

    def _save(self, state: RunState) -> None:
        self._write_atomic(
            self._state_path(state.run_id),
            json.dumps(state.model_dump(mode="json"), indent=2),
        )

    def _maybe_record_compact_summaries(self, run_id: str, step_result: StepResult) -> None:
        """Inspect action results for compact summaries and persist them."""
        for ar in step_result.action_results:
            if ar.action_type != "summary" or not ar.success:
                continue
            outputs = ar.outputs
            if "summary" not in outputs or "source_step_index" not in outputs:
                continue
            # Only record when a successful rotate emit is present.
            emit_results = outputs.get("emit_results")
            if not isinstance(emit_results, list):
                continue
            has_rotate = False
            for entry in cast(list[object], emit_results):
                if not isinstance(entry, dict):
                    continue
                entry_dict = cast(dict[str, object], entry)
                if entry_dict.get("destination") == "rotate" and entry_dict.get("ok") is True:
                    has_rotate = True
                    break
            if not has_rotate:
                continue
            key = f"{outputs['source_step_index']}:{outputs['source_step_name']}"
            summary_model = outputs.get("summary_model")
            summary = CompactSummary(
                key=key,
                text=str(outputs["summary"]),
                summary_model=(str(summary_model) if isinstance(summary_model, str) else None),
                source_step_index=int(outputs["source_step_index"]),  # type: ignore[arg-type]
                source_step_name=str(outputs["source_step_name"]),
                created_at=datetime.now(UTC),
            )
            self.record_compact_summary(run_id, summary)

    def _append_step(
        self,
        run_id: str,
        step_result: StepResult,
        has_pause_command: Callable[[], bool] | None = None,
    ) -> None:
        """Append a completed step to the persisted run state."""
        state = self.load(run_id)
        now = datetime.now(UTC)

        # Extract verdict from last non-None action verdict
        verdict: str | None = None
        for ar in reversed(step_result.action_results):
            if ar.verdict is not None:
                verdict = ar.verdict
                break

        # Numeric scoring foundation (slice 300): hoist the last non-None
        # action score, mirroring the verdict hoist above.
        score: float | None = None
        for ar in reversed(step_result.action_results):
            if ar.score is not None:
                score = ar.score
                break

        # Extract outputs from last action
        outputs: dict[str, object] = {}
        if step_result.action_results:
            outputs = step_result.action_results[-1].outputs

        # Serialize action_results as plain dicts
        action_results_dicts = [dataclasses.asdict(ar) for ar in step_result.action_results]
        prior_round_dicts = [
            [dataclasses.asdict(ar) for ar in round_results]
            for round_results in step_result.prior_rounds
        ]

        step_state = StepState(
            step_name=step_result.step_name,
            step_type=step_result.step_type,
            status=step_result.status.value,
            verdict=verdict,
            score=score,
            outputs=outputs,
            action_results=action_results_dicts,
            prior_round_results=prior_round_dicts,
            loop_commits=step_result.loop_commits,
            accepted=step_result.accepted,
            exhausted=step_result.exhausted,
            iteration=step_result.iteration,
            completed_at=now,
        )
        state.completed_steps.append(step_state)
        state.updated_at = now
        state.current_step = step_result.step_name
        state.active_item = None
        state.progress_at = now

        if step_result.status == ExecutionStatus.PAUSED:
            state.status = ExecutionStatus.PAUSED.value
            conflict = step_result.parent_conflict
            stalled = step_result.not_converging
            pause = conflict or stalled
            state.checkpoint = CheckpointState(
                reason=step_result.error or "checkpoint",
                step=step_result.step_name,
                # A pause before a round has no action results to read a verdict from.
                verdict=pause.verdict if pause else verdict,
                paused_at=now,
                question=conflict.question if conflict else None,
                review_file=pause.review_file if pause else None,
                resume_round=pause.resume_round if pause else None,
                compared_reviews=stalled.compared_reviews if stalled else None,
                document_path=stalled.document_path if stalled else None,
                document_lines=stalled.document_lines if stalled else None,
                max_lines=stalled.max_lines if stalled else None,
                has_pause_command=has_pause_command() if has_pause_command else False,
            )

        self._save(state)

    def record_compact_summary(self, run_id: str, summary: CompactSummary) -> None:
        """Add or replace a compact summary in the run state and persist.

        Keyed by ``summary.key``; an existing entry with the same key is
        overwritten.
        """
        state = self.load(run_id)
        state.compact_summaries[summary.key] = summary
        state.updated_at = datetime.now(UTC)
        self._save(state)

    def log_pool_selection(self, run_id: str, selection: object) -> None:
        """Append a pool selection record to the run's state file.

        ``selection`` must be a ``PoolSelection`` dataclass; the type is
        declared as ``object`` to avoid a module-level import of the pools
        package (which would create a circular dependency).
        """
        state = self.load(run_id)
        # PoolSelection is a frozen dataclass — access attrs directly.
        entry: dict[str, object] = {
            "pool_name": selection.pool_name,  # type: ignore[union-attr]
            "selected_alias": selection.selected_alias,  # type: ignore[union-attr]
            "strategy": selection.strategy,  # type: ignore[union-attr]
            "step_name": selection.step_name,  # type: ignore[union-attr]
            "action_type": selection.action_type,  # type: ignore[union-attr]
            "timestamp": selection.timestamp.isoformat(),  # type: ignore[union-attr]
        }
        state.pool_selections.append(entry)
        state.updated_at = datetime.now(UTC)
        self._save(state)

    def finalize(self, run_id: str, result: PipelineResult, *, halt_message: str | None = None) -> None:
        """Write terminal status to the run file, with the fault that halted it, if any."""
        state = self.load(run_id)
        state.halt_message = halt_message
        state.halt_step = state.active_step if halt_message is not None else None
        state.status = result.status.value
        state.updated_at = datetime.now(UTC)
        # Clear current_step for terminal statuses
        if result.status in (ExecutionStatus.COMPLETED, ExecutionStatus.FAILED):
            state.current_step = None
        # The owner record stays as history; liveness is assessed only while running.
        state.active_step = None
        state.active_item = None
        self._save(state)

    def record_step_done(
        self,
        run_id: str,
        step_name: str,
        step_type: str,
        verdict: str | None = None,
    ) -> None:
        """Mark a step as completed in prompt-only mode.

        Constructs a minimal ``StepResult`` and delegates to
        ``_append_step()`` for persistence.

        Raises FileNotFoundError if the run does not exist.
        """
        action_results: list[ActionResult] = []
        if verdict is not None:
            action_results.append(
                ActionResult(
                    success=True,
                    action_type="prompt-only-feedback",
                    outputs={},
                    verdict=verdict,
                )
            )

        step_result = StepResult(
            step_name=step_name,
            step_type=step_type,
            status=ExecutionStatus.COMPLETED,
            action_results=action_results,
        )
        self._append_step(run_id, step_result)

    def load(self, run_id: str) -> RunState:
        """Load and validate a run state file.

        Raises FileNotFoundError if the file does not exist.
        Raises SchemaVersionError if schema_version is not supported.
        """
        path = self._state_path(run_id)
        if not path.exists():
            raise FileNotFoundError(f"No state file for run_id={run_id!r}")
        return self._load_raw(path)

    def load_prior_outputs(
        self, run_id: str, step_names: Collection[str] | None = None
    ) -> dict[str, ActionResult]:
        """Reconstruct prior_outputs from stored action_results.

        With *step_names*, only those steps' results are restored (resume scope, #219).
        """
        prior: dict[str, ActionResult] = {}
        for step_state in self.load(run_id).completed_steps:
            if step_names is not None and step_state.step_name not in step_names:
                continue
            for idx, action_result in restored_action_results(step_state):
                prior[prior_output_key(step_state.step_name, action_result.action_type, idx)] = (
                    action_result
                )
        return prior

    def first_unfinished_step(self, run_id: str, definition: PipelineDefinition) -> str | None:
        """Load *run_id* and return its first unfinished step (see first_unfinished_step_of)."""
        return first_unfinished_step_of(self.load(run_id), definition)

    def resume_iteration_for(self, run_id: str, step_name: str) -> int:
        """Return the recorded loop iteration to resume *step_name* at.

        First reader of StepState.iteration. Returns 0 (the established
        "not in a loop" sentinel; see ActionContext.iteration and
        _execute_step_once) when the step is absent from completed_steps or
        its recorded iteration is 0. If the step name appears more than
        once, returns the last occurrence's iteration.
        """
        state = self.load(run_id)
        iteration = 0
        for step_state in state.completed_steps:
            if step_state.step_name == step_name:
                iteration = step_state.iteration
        return iteration

    def loop_ledger_for(self, run_id: str, step_name: str) -> LoopCommitLedger | None:
        """The commit ledger a paused loop *step_name* left to resume with (slice 202).

        Mirrors ``resume_iteration_for``: the last occurrence of the step name wins.
        ``None`` means the step has no record, so the caller opens a fresh ledger. A
        record written before ledgers existed carries an unprovable one, so collapse
        refuses rather than guess which commits were the loop's.
        """
        record = None
        for step_state in self.load(run_id).completed_steps:
            if step_state.step_name == step_name:
                record = step_state
        if record is None:
            return None
        return record.loop_commits or LoopCommitLedger(base_sha="", tip_sha="", unprovable=True)

    def scan_runs(self) -> RunScan:
        """Every run-state file: the readable states and the unreadable files (174 D9).

        Unlike ``list_runs``, an unreadable file is returned, not logged, so a
        caller can act on it (``sq runs prune``).
        """
        states: list[RunState] = []
        unreadable: list[UnreadableRun] = []
        for path in self._state_files():
            try:
                states.append(self._load_raw(path))
            except STATE_READ_ERRORS as exc:
                unreadable.append(_unreadable(path, exc))
        return RunScan(states, unreadable)

    def _state_files(self) -> list[Path]:
        """Run-state files in the runs dir; batch reports beside them are not runs."""
        from squadron.pipeline.batch_report import REPORT_JSON_SUFFIX

        return [
            path
            for path in self._runs_dir.glob("*.json")
            if not path.name.endswith(REPORT_JSON_SUFFIX)  # slice 197 D7
        ]

    def list_runs(
        self,
        pipeline: str | None = None,
        status: str | None = None,
    ) -> list[RunState]:
        """List all run states, optionally filtered, sorted by started_at desc."""
        runs: list[RunState] = []
        for path in self._state_files():
            try:
                run = self._load_raw(path)
            except STATE_READ_ERRORS:
                # One bad run-state file must not stop the rest of the listing.
                _logger.warning("Skipping unreadable state file: %s", path, exc_info=True)
                continue
            if pipeline is not None and run.pipeline != pipeline:
                continue
            if status is not None and run.status != status:
                continue
            runs.append(run)
        runs.sort(key=lambda r: r.started_at, reverse=True)
        return runs

    def find_matching_run(
        self,
        pipeline_name: str,
        params: dict[str, object],
        status: str | None = "paused",
        *,
        project_root: Path | None = None,
    ) -> RunState | None:
        """Find most recent run matching pipeline+params with given status.

        With *project_root*, as ``checkout_root()`` gives it, only a run of that checkout
        counts, and one whose checkout cannot be told (slice 482 D5).
        """
        from squadron.pipeline.run_project import run_checkout_root

        for run in self.list_runs(pipeline=pipeline_name, status=status):
            # The first head is recorded by the run itself, never typed by the caller.
            stored = {k: v for k, v in run.params.items() if k != RUN_FIRST_HEAD}
            if stored != params:
                continue
            if project_root is None or run_checkout_root(run) in (project_root, None):
                return run
        return None

    def prune(self, pipeline_name: str, keep: int = 10) -> int:
        """Delete oldest completed/failed runs beyond *keep* for *pipeline_name*, and their logs.

        Paused runs are never pruned. Returns count of deleted files.
        """
        terminal_statuses = {
            ExecutionStatus.COMPLETED.value,
            ExecutionStatus.FAILED.value,
        }
        candidates = [
            r for r in self.list_runs(pipeline=pipeline_name) if r.status in terminal_statuses
        ]
        # list_runs returns desc; reverse to get oldest-first
        candidates.sort(key=lambda r: r.started_at)

        to_delete = candidates[: max(0, len(candidates) - keep)]
        deleted = 0
        for run in to_delete:
            path = self._state_path(run.run_id)
            try:
                path.unlink()
                deleted += 1
            except FileNotFoundError:
                continue  # another process pruned it
            try:
                remove_run_log(self._runs_dir, run.run_id)
            except OSError as exc:
                # Housekeeping: a leftover log must not stop the run that is starting.
                _logger.warning("cannot remove the log of run %s: %s", run.run_id, exc)
        return deleted
