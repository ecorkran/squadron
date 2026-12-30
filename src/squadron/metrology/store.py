"""User-level metrology store.

One JSON file per record in ``~/.config/squadron/metrology/``, modeled
directly on ``StateManager`` (``pipeline/state.py``): Pydantic records at the
file boundary, a schema-version guard, atomic write-then-rename, and a
glob-and-filter query surface. No database dependency — the join and
aggregation this slice needs are satisfied by per-record JSON.
"""

from __future__ import annotations

import hashlib
import json
import logging
import os
import uuid
from collections.abc import Iterator
from datetime import UTC, datetime
from pathlib import Path
from typing import cast

from squadron.config.manager import get_config
from squadron.metrology.document_review_models import DocumentReviewRecord
from squadron.metrology.errors import MetrologyStoreError
from squadron.metrology.models import (
    RECORD_TYPE_AUDIT_FINDING,
    RECORD_TYPE_AUDIT_NOISE_FLOOR,
    RECORD_TYPE_CODE_REVIEW,
    RECORD_TYPE_CODE_SNAPSHOT,
    RECORD_TYPE_DOCUMENT_REVIEW,
    RECORD_TYPE_GRADUATED_CONFIG,
    RECORD_TYPE_PAIRWISE_JUDGMENT,
    RECORD_TYPE_PRODUCER_REPLAY,
    RECORD_TYPE_SAMPLE,
    RECORD_TYPE_SLICE_RANGES,
    AuditNoiseFloor,
    AuditRun,
    GraduatedConfig,
    JudgeConfigId,
    MetrologyRecord,
    ProjectId,
    SampleVerdict,
)
from squadron.metrology.replay_models import (
    JudgeRef,
    PairwiseJudgment,
    ProducerReplay,
    ReplayPhase,
)
from squadron.metrology.review_models import CodeReviewRecord
from squadron.metrology.slice_range_models import SliceRanges
from squadron.metrology.snapshot_models import CodeSnapshot

_logger = logging.getLogger(__name__)

#: Schema version stamped into every record. A record whose version is not in
#: the supported set is rejected on read (mirrors StateManager).
_SCHEMA_VERSION = 1
_SUPPORTED_SCHEMA_VERSIONS = {1}


def _default_store_dir() -> Path:
    return Path.home() / ".config" / "squadron" / "metrology"


class SchemaVersionError(Exception):
    """Raised when a metrology record file has an unsupported schema_version."""

    def __init__(self, version: object) -> None:
        super().__init__(f"Unsupported metrology record schema_version: {version!r}")
        self.version = version


def resolve_store_dir(cwd: str = ".") -> Path:
    """Resolve the store directory from config, else the user-level default.

    Reads ``metrology.store_dir`` (never a hard-coded call-site default); an
    unset key falls back to ``~/.config/squadron/metrology/``.
    """
    configured = get_config("metrology.store_dir", cwd=cwd)
    if isinstance(configured, str) and configured.strip():
        return Path(configured).expanduser()
    return _default_store_dir()


def generate_sample_id(now: datetime | None = None) -> str:
    """Return a unique ``sample-{YYYYMMDD}-{uuid8}`` id (mirrors run_id)."""
    stamp = (now or datetime.now(UTC)).strftime("%Y%m%d")
    return f"sample-{stamp}-{uuid.uuid4().hex[:8]}"


def generate_graduation_id(now: datetime | None = None) -> str:
    """Return a unique ``graduation-{YYYYMMDD}-{uuid8}`` id."""
    stamp = (now or datetime.now(UTC)).strftime("%Y%m%d")
    return f"graduation-{stamp}-{uuid.uuid4().hex[:8]}"


def generate_audit_run_id(now: datetime | None = None) -> str:
    """Return a unique ``audit-{YYYYMMDD}-{uuid8}`` id."""
    stamp = (now or datetime.now(UTC)).strftime("%Y%m%d")
    return f"audit-{stamp}-{uuid.uuid4().hex[:8]}"


def generate_noise_floor_id(now: datetime | None = None) -> str:
    """Return a unique ``floor-{YYYYMMDD}-{uuid8}`` id."""
    stamp = (now or datetime.now(UTC)).strftime("%Y%m%d")
    return f"floor-{stamp}-{uuid.uuid4().hex[:8]}"


def generate_replay_id(now: datetime | None = None) -> str:
    """Return a unique ``replay-{YYYYMMDD}-{uuid8}`` id."""
    stamp = (now or datetime.now(UTC)).strftime("%Y%m%d")
    return f"replay-{stamp}-{uuid.uuid4().hex[:8]}"


def generate_judgment_id(now: datetime | None = None) -> str:
    """Return a unique ``pair-{YYYYMMDD}-{uuid8}`` id."""
    stamp = (now or datetime.now(UTC)).strftime("%Y%m%d")
    return f"pair-{stamp}-{uuid.uuid4().hex[:8]}"


def _review_file_record_id(prefix: str, project_id: ProjectId, review_path: str) -> str:
    project_digest = hashlib.sha256(project_id.value.encode("utf-8")).hexdigest()[:12]
    path_digest = hashlib.sha256(review_path.encode("utf-8")).hexdigest()[:12]
    return f"{prefix}-{project_digest}-{path_digest}"


def code_review_record_id(project_id: ProjectId, review_path: str) -> str:
    """The deterministic record id of an ingested code review: one per (project, path)."""
    return _review_file_record_id("codereview", project_id, review_path)


def document_review_record_id(project_id: ProjectId, review_path: str) -> str:
    """The deterministic record id of an ingested document review: one per (project, path)."""
    return _review_file_record_id("docreview", project_id, review_path)


def snapshot_record_id(project_id: ProjectId, commit_sha: str) -> str:
    """The deterministic record id of a code snapshot: one per (project, commit)."""
    project_digest = hashlib.sha256(project_id.value.encode("utf-8")).hexdigest()[:12]
    return f"snapshot-{project_digest}-{commit_sha[:12]}"


def slice_ranges_record_id(project_id: ProjectId) -> str:
    """The deterministic record id of a project's slice ranges: one per project."""
    project_digest = hashlib.sha256(project_id.value.encode("utf-8")).hexdigest()[:12]
    return f"sliceranges-{project_digest}"


def _judge_config_matches(stored: JudgeConfigId, wanted: JudgeConfigId) -> bool:
    """Whether a stored judge-config matches a filter.

    Always compares ``(template_name, model)``. ``template_content_hash`` is a
    322 version refinement that may be populated on the stored record but absent
    on a template+model filter — so it is compared **only when the filter
    specifies one**. Otherwise a template+model filter would silently return
    nothing once records start carrying a hash.
    """
    if stored.template_name != wanted.template_name or stored.model != wanted.model:
        return False
    if wanted.template_content_hash is None:
        return True
    return stored.template_content_hash == wanted.template_content_hash


class MetrologyStore:
    """Manages metrology record files on disk."""

    def __init__(self, store_dir: Path | None = None) -> None:
        self._store_dir = store_dir if store_dir is not None else _default_store_dir()
        self._warned_unreadable: set[Path] = set()
        try:
            self._store_dir.mkdir(parents=True, exist_ok=True)
        except OSError as exc:
            raise MetrologyStoreError(
                f"Could not create metrology store dir {self._store_dir}: {exc}"
            ) from exc

    @property
    def store_dir(self) -> Path:
        return self._store_dir

    # ------------------------------------------------------------------
    # Private helpers
    # ------------------------------------------------------------------

    def _record_path(self, sample_id: str) -> Path:
        return self._store_dir / f"{sample_id}.json"

    def _write_atomic(self, path: Path, data: str) -> None:
        """Write *data* to *path* atomically via a sibling ``.tmp`` file.

        On failure no partial record is left at the final path — the write
        lands on the ``.tmp`` sibling and only an atomic replace publishes it.
        ``Path.replace`` overwrites on every platform; ``Path.rename`` raises
        ``FileExistsError`` on Windows when the target already exists.
        """
        tmp = path.with_suffix(".tmp")
        try:
            tmp.write_text(data, encoding="utf-8")
            tmp.replace(path)
        except OSError as exc:
            raise MetrologyStoreError(f"Failed to write metrology record {path}: {exc}") from exc

    def _load_raw(self, path: Path) -> MetrologyRecord:
        """Read, version-check, and validate one record file."""
        loaded: object = json.loads(path.read_text(encoding="utf-8"))
        if not isinstance(loaded, dict):
            raise SchemaVersionError(None)
        raw = cast("dict[str, object]", loaded)
        version = raw.get("schema_version")
        if version not in _SUPPORTED_SCHEMA_VERSIONS:
            raise SchemaVersionError(version)
        return MetrologyRecord.model_validate(raw)

    def _iter_records(self) -> Iterator[tuple[str, MetrologyRecord]]:
        """Yield ``(record_id, record)`` for every readable file, in path order.

        An unreadable or unknown-version sibling is skipped with a WARNING: one
        corrupt record must not sink a whole scan. A targeted read of a single
        file (``load_record``) surfaces the same problem loudly instead.
        """
        for path in sorted(self._store_dir.glob("*.json")):
            try:
                record = self._load_raw(path)
            except (OSError, ValueError, SchemaVersionError):
                # One report scans the store many times; warn once per file.
                if path not in self._warned_unreadable:
                    self._warned_unreadable.add(path)
                    _logger.warning("Skipping unreadable metrology record: %s", path)
                continue
            yield path.stem, record

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def write_sample(self, sample: SampleVerdict) -> str:
        """Envelope and persist a sample verdict; return its ``sample_id``."""
        record = MetrologyRecord(
            schema_version=_SCHEMA_VERSION,
            record_type=RECORD_TYPE_SAMPLE,
            sample=sample,
        )
        self._write_atomic(
            self._record_path(sample.sample_id),
            json.dumps(record.model_dump(mode="json"), indent=2),
        )
        return sample.sample_id

    def write_graduation(self, graduated: GraduatedConfig, record_id: str | None = None) -> str:
        """Envelope and persist a graduated-config record; return its record id.

        ``record_id`` lets a caller overwrite an existing record in place
        (322's idempotent re-graduate: same identity updates the evidence
        snapshot rather than creating a second record). Omit it to mint a
        new id.
        """
        record_id = record_id or generate_graduation_id()
        record = MetrologyRecord(
            schema_version=_SCHEMA_VERSION,
            record_type=RECORD_TYPE_GRADUATED_CONFIG,
            graduated_config=graduated,
        )
        self._write_atomic(
            self._record_path(record_id),
            json.dumps(record.model_dump(mode="json"), indent=2),
        )
        return record_id

    def list_graduations(self) -> list[tuple[str, GraduatedConfig]]:
        """Return all stored ``(record_id, GraduatedConfig)`` pairs.

        Tolerantly skips an unreadable sibling with a WARNING (mirrors
        ``list_samples``) — one corrupt record must not sink the whole scan.
        """
        return [
            (record_id, record.graduated_config)
            for record_id, record in self._iter_records()
            if record.record_type == RECORD_TYPE_GRADUATED_CONFIG
            and record.graduated_config is not None
        ]

    def write_audit_run(self, run: AuditRun) -> str:
        """Envelope and persist one complete audit run; return its ``run_id``.

        A run is persisted as a whole or not at all — callers must not write
        a partially-parsed run, since a truncated audit would enter a noise
        floor as a spuriously low finding count.
        """
        record = MetrologyRecord(
            schema_version=_SCHEMA_VERSION,
            record_type=RECORD_TYPE_AUDIT_FINDING,
            audit_run=run,
        )
        self._write_atomic(
            self._record_path(run.run_id),
            json.dumps(record.model_dump(mode="json"), indent=2),
        )
        return run.run_id

    def write_noise_floor(self, floor: AuditNoiseFloor, record_id: str | None = None) -> str:
        """Envelope and persist a noise-floor record; return its record id.

        ``record_id`` lets a caller replace an existing floor in place — a
        floor recomputed after more runs are added updates rather than
        accumulating a second record for the same series. Omit it to mint a
        new id.
        """
        record_id = record_id or generate_noise_floor_id()
        record = MetrologyRecord(
            schema_version=_SCHEMA_VERSION,
            record_type=RECORD_TYPE_AUDIT_NOISE_FLOOR,
            audit_noise_floor=floor,
        )
        self._write_atomic(
            self._record_path(record_id),
            json.dumps(record.model_dump(mode="json"), indent=2),
        )
        return record_id

    def list_audit_runs(
        self,
        project_id: str | None = None,
        audit_prompt_hash: str | None = None,
    ) -> list[AuditRun]:
        """Return stored audit runs, optionally filtered in memory.

        ``audit_prompt_hash`` is the comparability guard: runs taken under
        different instruments are never pooled, so a caller reducing a
        variance series filters on it explicitly.

        Tolerantly skips an unreadable sibling with a WARNING — one corrupt
        record must not sink the whole scan.
        """
        runs: list[AuditRun] = []
        for _, record in self._iter_records():
            run = record.audit_run
            if run is None or record.record_type != RECORD_TYPE_AUDIT_FINDING:
                continue
            if project_id is not None and run.project_id.value != project_id:
                continue
            if audit_prompt_hash is not None and run.audit_prompt_hash != audit_prompt_hash:
                continue
            runs.append(run)
        runs.sort(key=lambda r: r.measured_at, reverse=True)
        return runs

    def list_noise_floors(self, project_id: str | None = None) -> list[tuple[str, AuditNoiseFloor]]:
        """Return all stored ``(record_id, AuditNoiseFloor)`` pairs.

        The record id is returned alongside the payload so a caller
        recomputing a floor can replace it in place via ``write_noise_floor``
        rather than accumulating duplicates for one series.
        """
        floors: list[tuple[str, AuditNoiseFloor]] = []
        for record_id, record in self._iter_records():
            floor = record.audit_noise_floor
            if floor is None or record.record_type != RECORD_TYPE_AUDIT_NOISE_FLOOR:
                continue
            if project_id is not None and floor.project_id.value != project_id:
                continue
            floors.append((record_id, floor))
        # Newest first, matching ``list_audit_runs``. Glob order sorts by
        # path, so a caller reaching for "the latest floor" would otherwise
        # get whichever record id happened to sort last.
        floors.sort(key=lambda pair: pair[1].measured_at, reverse=True)
        return floors

    def write_replay(self, replay: ProducerReplay) -> str:
        """Envelope and persist one producer replay; return its minted record id."""
        record_id = generate_replay_id()
        record = MetrologyRecord(
            schema_version=_SCHEMA_VERSION,
            record_type=RECORD_TYPE_PRODUCER_REPLAY,
            producer_replay=replay,
        )
        self._write_atomic(
            self._record_path(record_id),
            json.dumps(record.model_dump(mode="json"), indent=2),
        )
        return record_id

    def list_replays(
        self,
        project_id: str,
        phase: ReplayPhase | None = None,
        replay_set: str | None = None,
    ) -> list[tuple[str, ProducerReplay]]:
        """Return stored ``(record_id, ProducerReplay)`` pairs, newest first.

        The id comes with the payload because a pairwise judgment refers to a
        contestant by replay record id.
        """
        replays: list[tuple[str, ProducerReplay]] = []
        for record_id, record in self._iter_records():
            replay = record.producer_replay
            if replay is None or record.record_type != RECORD_TYPE_PRODUCER_REPLAY:
                continue
            if replay.project_id.value != project_id:
                continue
            if phase is not None and replay.phase != phase:
                continue
            if replay_set is not None and replay.replay_set != replay_set:
                continue
            replays.append((record_id, replay))
        replays.sort(key=lambda pair: pair[1].created_at, reverse=True)
        return replays

    def write_judgment(self, judgment: PairwiseJudgment) -> str:
        """Envelope and persist one pairwise judgment; return its minted record id."""
        record_id = generate_judgment_id()
        record = MetrologyRecord(
            schema_version=_SCHEMA_VERSION,
            record_type=RECORD_TYPE_PAIRWISE_JUDGMENT,
            pairwise_judgment=judgment,
        )
        self._write_atomic(
            self._record_path(record_id),
            json.dumps(record.model_dump(mode="json"), indent=2),
        )
        return record_id

    def list_judgments(
        self,
        project_id: str,
        phase: ReplayPhase | None = None,
        judge: JudgeRef | None = None,
    ) -> list[PairwiseJudgment]:
        """Return stored pairwise judgments, newest first.

        ``judge`` matches the full identity (alias, model, prompt hash): a
        judgment made under a different judge prompt is a different instrument
        and is never pooled with this one.
        """
        judgments: list[PairwiseJudgment] = []
        for _, record in self._iter_records():
            judgment = record.pairwise_judgment
            if judgment is None or record.record_type != RECORD_TYPE_PAIRWISE_JUDGMENT:
                continue
            if judgment.project_id.value != project_id:
                continue
            if phase is not None and judgment.phase != phase:
                continue
            if judge is not None and judgment.judge != judge:
                continue
            judgments.append(judgment)
        judgments.sort(key=lambda j: j.created_at, reverse=True)
        return judgments

    def write_record(self, record_id: str, record: MetrologyRecord) -> None:
        """Atomically persist an already-enveloped record under *record_id*.

        The public primitive for record types whose I/O lives outside this
        module (benchmark records, slice 421 D3).
        """
        self._write_atomic(
            self._record_path(record_id),
            json.dumps(record.model_dump(mode="json"), indent=2),
        )

    def create_record(self, record_id: str, record: MetrologyRecord) -> None:
        """Atomically create a record, failing with ``FileExistsError`` if it exists.

        For versioned records two writers may both pick the next version; the loser must
        see the winner's file instead of replacing it. The data lands on a uniquely named
        temp file, then ``os.link`` publishes it only if the final path is free.
        """
        path = self._record_path(record_id)
        tmp = path.with_name(f"{path.name}.{uuid.uuid4().hex}.tmp")
        try:
            tmp.write_text(json.dumps(record.model_dump(mode="json"), indent=2), encoding="utf-8")
            os.link(tmp, path)
        except FileExistsError:
            raise
        except OSError as exc:
            raise MetrologyStoreError(f"Failed to write metrology record {path}: {exc}") from exc
        finally:
            tmp.unlink(missing_ok=True)

    def delete_record(self, record_id: str) -> bool:
        """Remove the record stored under *record_id*; ``False`` when there was none.

        The storage layer owns removal, as it owns writing: callers do not unlink record
        paths themselves.
        """
        try:
            self._record_path(record_id).unlink()
        except FileNotFoundError:
            return False
        except OSError as exc:
            raise MetrologyStoreError(f"Failed to delete metrology record {record_id}: {exc}") from exc
        return True

    def iter_records(self) -> Iterator[tuple[str, MetrologyRecord]]:
        """Yield ``(record_id, record)`` for every readable file; corrupt ones warn and skip."""
        return self._iter_records()

    def record_location(self, record_id: str) -> Path:
        """Where the record with *record_id* is (or would be) stored."""
        return self._record_path(record_id)

    def write_snapshot(self, snapshot: CodeSnapshot) -> str:
        """Envelope and persist a code snapshot; return its record id.

        The id is deterministic per (project, commit), so re-measuring a commit
        replaces the earlier record in place (D3) and leaves one consistent
        record. The replaced record isn't kept and no diff is computed.
        """
        record_id = snapshot_record_id(snapshot.project_id, snapshot.commit_sha)
        if snapshot.snapshot_id != record_id:
            raise MetrologyStoreError(
                f"Snapshot id {snapshot.snapshot_id!r} does not match the record id "
                f"{record_id!r} for this project and commit"
            )
        path = self._record_path(record_id)
        if path.exists():
            _logger.info("Replaced the earlier code snapshot of commit %s", snapshot.commit_sha)
        record = MetrologyRecord(
            schema_version=_SCHEMA_VERSION,
            record_type=RECORD_TYPE_CODE_SNAPSHOT,
            code_snapshot=snapshot,
        )
        self._write_atomic(path, json.dumps(record.model_dump(mode="json"), indent=2))
        return record_id

    def list_snapshots(
        self, project_id: ProjectId, commit_sha: str | None = None
    ) -> list[CodeSnapshot]:
        """Return a project's stored code snapshots, newest first.

        ``commit_sha`` narrows to one commit. Tolerantly skips an unreadable
        sibling with a WARNING, like the other list methods.
        """
        snapshots: list[CodeSnapshot] = []
        for _, record in self._iter_records():
            snapshot = record.code_snapshot
            if snapshot is None or record.record_type != RECORD_TYPE_CODE_SNAPSHOT:
                continue
            if snapshot.project_id.value != project_id.value:
                continue
            if commit_sha is not None and snapshot.commit_sha != commit_sha:
                continue
            snapshots.append(snapshot)
        snapshots.sort(key=lambda snap: snap.measured_at, reverse=True)
        return snapshots

    def write_code_review(self, review: CodeReviewRecord) -> str:
        """Envelope and persist an ingested code review; return its record id.

        The id is deterministic per (project, review path), so re-ingesting a file
        replaces its record in place (402 D5).
        """
        record_id = code_review_record_id(review.project_id, review.review_path)
        if review.record_id != record_id:
            raise MetrologyStoreError(
                f"Code review id {review.record_id!r} does not match the record id "
                f"{record_id!r} for this project and path"
            )
        record = MetrologyRecord(
            schema_version=_SCHEMA_VERSION,
            record_type=RECORD_TYPE_CODE_REVIEW,
            code_review=review,
        )
        self._write_atomic(
            self._record_path(record_id), json.dumps(record.model_dump(mode="json"), indent=2)
        )
        return record_id

    def list_code_reviews(self, project_id: ProjectId) -> list[CodeReviewRecord]:
        """Return a project's ingested code reviews, newest ``reviewed_at`` first.

        Tolerantly skips an unreadable sibling with a WARNING, like the other list methods.
        """
        reviews: list[CodeReviewRecord] = []
        for _, record in self._iter_records():
            review = record.code_review
            if review is None or record.record_type != RECORD_TYPE_CODE_REVIEW:
                continue
            if review.project_id.value != project_id.value:
                continue
            reviews.append(review)
        reviews.sort(key=lambda item: item.reviewed_at, reverse=True)
        return reviews

    def write_document_review(self, review: DocumentReviewRecord) -> str:
        """Envelope and persist an ingested document review; return its record id.

        The id is deterministic per (project, review path), so re-ingesting a file
        replaces its record in place.
        """
        record_id = document_review_record_id(review.project_id, review.review_path)
        if review.record_id != record_id:
            raise MetrologyStoreError(
                f"Document review id {review.record_id!r} does not match the record id "
                f"{record_id!r} for this project and path"
            )
        record = MetrologyRecord(
            schema_version=_SCHEMA_VERSION,
            record_type=RECORD_TYPE_DOCUMENT_REVIEW,
            document_review=review,
        )
        self._write_atomic(
            self._record_path(record_id), json.dumps(record.model_dump(mode="json"), indent=2)
        )
        return record_id

    def list_document_reviews(self, project_id: ProjectId) -> list[DocumentReviewRecord]:
        """Return a project's ingested document reviews, newest ``reviewed_at`` first."""
        reviews: list[DocumentReviewRecord] = []
        for _, record in self._iter_records():
            review = record.document_review
            if review is None or record.record_type != RECORD_TYPE_DOCUMENT_REVIEW:
                continue
            if review.project_id.value != project_id.value:
                continue
            reviews.append(review)
        reviews.sort(key=lambda item: item.reviewed_at, reverse=True)
        return reviews

    def write_slice_ranges(self, ranges: SliceRanges) -> str:
        """Envelope and persist a project's slice ranges; return the record id.

        One record per project (403 D1): writing replaces the earlier record in place.
        """
        record_id = slice_ranges_record_id(ranges.project_id)
        if ranges.record_id != record_id:
            raise MetrologyStoreError(
                f"Slice ranges id {ranges.record_id!r} does not match the record id "
                f"{record_id!r} for this project"
            )
        record = MetrologyRecord(
            schema_version=_SCHEMA_VERSION,
            record_type=RECORD_TYPE_SLICE_RANGES,
            slice_ranges=ranges,
        )
        self._write_atomic(
            self._record_path(record_id), json.dumps(record.model_dump(mode="json"), indent=2)
        )
        return record_id

    def get_slice_ranges(self, project_id: ProjectId) -> SliceRanges | None:
        """Return the project's slice ranges, or None when none are stored.

        A record that exists but cannot be read raises: a corrupt range record
        is never treated as empty, because the next write would replace it.
        """
        path = self._record_path(slice_ranges_record_id(project_id))
        if not path.exists():
            return None
        try:
            record = self._load_raw(path)
        except (OSError, ValueError, SchemaVersionError) as exc:
            raise MetrologyStoreError(f"Unreadable slice ranges record {path}: {exc}") from exc
        if record.record_type != RECORD_TYPE_SLICE_RANGES or record.slice_ranges is None:
            raise MetrologyStoreError(f"Record {path} is not a slice ranges record")
        return record.slice_ranges

    def load_record(self, sample_id: str) -> MetrologyRecord:
        """Load and validate one record by id.

        Raises:
            FileNotFoundError: no record file for ``sample_id``.
            SchemaVersionError: the file's ``schema_version`` is unsupported.

        Unlike ``list_samples`` (which tolerantly skips a bad sibling so one
        corrupt file can't sink a whole query), this targeted read surfaces a
        version mismatch loudly.
        """
        path = self._record_path(sample_id)
        if not path.exists():
            raise FileNotFoundError(f"No metrology record for sample_id={sample_id!r}")
        return self._load_raw(path)

    def list_samples(
        self,
        project_id: str | None = None,
        judge_config: JudgeConfigId | None = None,
    ) -> list[SampleVerdict]:
        """Return stored sample verdicts, optionally filtered in memory.

        Globs the store dir, loads and validates each record, and filters by
        ``project_id`` and/or ``judge_config``. Unreadable / unknown-version
        files are skipped with a WARNING (a corrupt sibling must not sink the
        whole query) — a SchemaVersionError on a *specific* load surfaces
        only through the read path that targets one file, not this scan.
        """
        samples: list[SampleVerdict] = []
        for _, record in self._iter_records():
            sample = record.sample
            if sample is None or record.record_type != RECORD_TYPE_SAMPLE:
                continue
            if project_id is not None and sample.project_id.value != project_id:
                continue
            if judge_config is not None and not _judge_config_matches(
                sample.judge_config, judge_config
            ):
                continue
            samples.append(sample)
        samples.sort(key=lambda s: s.captured_at, reverse=True)
        return samples

    def count_samples(self, project_id: str) -> int:
        """Number of sample verdicts recorded for one project (budget check)."""
        return len(self.list_samples(project_id=project_id))
