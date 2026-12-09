"""``sq benchmark prune-legacy`` (slice 428 Task 33): what is legacy, what depends on it, resume."""

from __future__ import annotations

import json
import logging
import re
from pathlib import Path
from typing import Any

import pytest
import typer
from click.testing import Result
from typer.testing import CliRunner

from squadron.benchmark.legacy_prune import Reason, apply_plan, plan_prune
from squadron.cli.commands.benchmark_prune import make_prune_command
from squadron.metrology.benchmark_models import BenchmarkCase
from squadron.metrology.benchmark_store import BenchmarkRecordStore
from squadron.metrology.errors import MetrologyStoreError
from squadron.metrology.grade_models import GRADE_ABSENCE_CLASS, GRADER_VERSION, GradeAbsence
from squadron.metrology.grade_store import GradeRecordStore
from squadron.metrology.public_case_store import PublicCaseRecordStore
from squadron.metrology.slice_case_store import SliceCaseRecordStore
from squadron.metrology.store import MetrologyStore
from tests.benchmark.slice_case_support import (
    judge_check,
    judgment,
    over_size,
)
from tests.benchmark.test_grade_identity import make_identity
from tests.benchmark.test_grade_records import make_implementation, make_reference
from tests.metrology.test_benchmark_replay_models import (  # pyright: ignore[reportPrivateUsage]
    _replay,
    _run,
)
from tests.metrology.test_benchmark_store import make_case
from tests.metrology.test_public_case_store import qualification

runner = CliRunner()
STORE_SCAN_WARNING = "Skipping unreadable metrology record"
OLD_GRADER_VERSION = GRADER_VERSION - 1


class Seeded:
    """A store holding records of the two worlds: the current benchmarks and a legacy one."""

    def __init__(self, tmp_path: Path) -> None:
        self.metrology = MetrologyStore(store_dir=tmp_path / "store")
        self.records = BenchmarkRecordStore(self.metrology)
        self.grades = GradeRecordStore(self.records)
        self.slice_store = SliceCaseRecordStore(self.records)
        self.current_ids: set[str] = set()
        self.legacy_ids: set[str] = set()
        self.dependent_ids: set[str] = set()
        self.legacy_case = self._seed_world("legacy", "bench-1111111111111111", keep=False)
        self._seed_old_grade_on_current_replay(self._seed_world("current", "bench-2222222222222222"))
        self._seed_retired_types()
        self._seed_sidecar()

    def _seed_world(self, name: str, benchmark_id: str, *, keep: bool = True) -> BenchmarkCase:
        """One case, its set, run, replay, grade, judgment, over-size pair and check."""
        case = make_case(task=name)
        set_name = f"{name}-set"
        self.records.write_case(case)
        self.records.write_case_set(set_name, [case.case_id])
        run = _run().model_copy(update={"benchmark_id": benchmark_id, "case_set": set_name})
        self.records.write_run(run)
        replay_id = f"implreplay-{name}-0001"
        replay = _replay().model_copy(
            update={
                "benchmark_id": benchmark_id,
                "case_id": case.case_id,
                "case_set": set_name,
                "case_set_version": 1,
            }
        )
        self.records.write_replay(replay_id, replay)
        keys = {"benchmark_id": benchmark_id, "case_id": case.case_id}
        records = [
            self.grades.write_reference_grade(make_reference(case_id=case.case_id)),
            self.grades.write_grade(
                make_implementation(replay_id=replay_id, **keys, grader=make_identity())
            ),
            self.slice_store.write_diff_judgment(judgment(a=replay_id).model_copy(update=keys)),
            self.slice_store.write_over_size_pair(over_size(a=replay_id).model_copy(update=keys)),
            self.slice_store.write_judge_check(judge_check(a=replay_id).model_copy(update=keys)),
        ]
        ids = {case.case_id, case.case_id, benchmark_id, replay_id, *records}
        ids |= {self.records.get_case_set(set_name, 1).record_id}  # pyright: ignore[reportOptionalMemberAccess]
        (self.current_ids if keep else self.dependent_ids).update(ids)
        if not keep:
            self.dependent_ids.discard(case.case_id)
            self._tamper_with(case)
        return case

    def _tamper_with(self, case: BenchmarkCase) -> None:
        """Make the stored case what slice 426 wrote: its id no longer matches its content."""
        path = self.metrology.record_location(case.case_id)
        envelope = json.loads(path.read_text(encoding="utf-8"))
        envelope["benchmark_case"]["task_text"] = "a task text the id was not computed from"
        path.write_text(json.dumps(envelope), encoding="utf-8")
        self.legacy_ids.add(case.case_id)

    def _seed_old_grade_on_current_replay(self, case: BenchmarkCase) -> None:
        """A version-2 absence-only grade (legacy) beside current grades of the same benchmark."""
        replay_id = "implreplay-current-0001"
        absence = GradeAbsence.SUITE_ERROR
        old = make_implementation(
            replay_id=replay_id,
            benchmark_id="bench-2222222222222222",
            case_id=case.case_id,
            grader=make_identity(grader_version=OLD_GRADER_VERSION),
            result=None,
            absence=absence,
            absence_class=GRADE_ABSENCE_CLASS[absence],
            detail="suite crashed",
        )
        self.legacy_ids.add(self.grades.write_grade(old))
        current_absent = old.model_copy(
            update={"grader": make_identity(review_floor_runs=7), "detail": "suite crashed again"}
        )
        self.current_ids.add(self.grades.write_grade(current_absent))

    def _seed_retired_types(self) -> None:
        for record_type in ("fix_qualification", "slice_qualification", "over_size_case"):
            self.legacy_ids.add(self._raw(f"{record_type}-0001", record_type))
        self.legacy_ids.add(self._raw("sampleestimate-0001", "sample_size_estimate"))
        public = PublicCaseRecordStore(self.records)
        self.current_ids.add(public.write_qualification(qualification()))

    def _raw(self, record_id: str, record_type: str) -> str:
        envelope: dict[str, Any] = {
            "schema_version": 1,
            "record_type": record_type,
            record_type: {"case_id": "case-0000000000000000"},
        }
        self.metrology.record_location(record_id).write_text(json.dumps(envelope), encoding="utf-8")
        return record_id

    def _seed_sidecar(self) -> None:
        self.sidecar = self.metrology.store_dir / "diffs" / "abc.diff"
        self.sidecar.parent.mkdir()
        self.sidecar.write_text("diff --git a/x b/x\n", encoding="utf-8")

    def present(self) -> set[str]:
        return {path.stem for path in self.metrology.store_dir.glob("*.json")}

    def invoke(self, *args: str) -> Result:
        app = typer.Typer()
        app.command()(make_prune_command(lambda _: self.metrology))
        return runner.invoke(app, list(args))


@pytest.fixture
def seeded(tmp_path: Path) -> Seeded:
    return Seeded(tmp_path)


def doomed_ids(seeded: Seeded) -> set[str]:
    return {item.record_id for item in plan_prune(seeded.metrology).doomed}


def test_listing_counts_every_legacy_and_dependent_record_and_deletes_nothing(seeded: Seeded) -> None:
    before = seeded.present()

    result = seeded.invoke()

    assert result.exit_code == 0, result.output
    assert seeded.present() == before
    counts = plan_prune(seeded.metrology).counts()
    assert counts["benchmark_case"][Reason.LEGACY] == 1
    for record_type in ("case_set", "benchmark_run", "implementation_replay", "diff_judgment"):
        assert counts[record_type][Reason.DEPENDENT] == 1, record_type
    assert counts["implementation_grade"] == {Reason.LEGACY: 1, Reason.DEPENDENT: 1}
    assert doomed_ids(seeded) == seeded.legacy_ids | seeded.dependent_ids
    assert "Nothing was deleted" in result.output
    assert re.search(r"implementation_grade +1 legacy, 1 dependent", result.output)


def test_yes_removes_them_and_keeps_the_current_records(
    seeded: Seeded, caplog: pytest.LogCaptureFixture
) -> None:
    with caplog.at_level(logging.WARNING):
        list(seeded.metrology.iter_records())
    assert STORE_SCAN_WARNING in caplog.text  # the tampered case is what the scan warns about
    caplog.clear()

    result = seeded.invoke("--yes")

    assert result.exit_code == 0, result.output
    assert seeded.present() == seeded.current_ids
    assert seeded.sidecar.exists()
    with caplog.at_level(logging.WARNING):
        remaining = [record_id for record_id, _ in seeded.metrology.iter_records()]
    assert STORE_SCAN_WARNING not in caplog.text
    assert set(remaining) == seeded.current_ids
    assert f"Removed {len(seeded.legacy_ids | seeded.dependent_ids)} of" in result.output


def test_a_current_version_grade_with_a_result_and_one_without_both_remain(seeded: Seeded) -> None:
    seeded.invoke("--yes")

    kept = seeded.grades.grades_for("bench-2222222222222222")

    assert {grade.absence is None for _, grade in kept} == {True, False}
    assert all(grade.grader.grader_version == GRADER_VERSION for _, grade in kept)


@pytest.mark.parametrize("killed_after", ["cases", "sets"])
def test_a_rerun_after_a_kill_removes_every_remaining_dependent_record(
    seeded: Seeded, killed_after: str
) -> None:
    for record_id in list(seeded.legacy_ids):
        if record_id.startswith("case-"):
            seeded.metrology.delete_record(record_id)
    if killed_after == "sets":
        for item in plan_prune(seeded.metrology).doomed:
            if item.record_type == "case_set":
                seeded.metrology.delete_record(item.record_id)

    result = seeded.invoke("--yes")

    assert result.exit_code == 0, result.output
    assert seeded.present() == seeded.current_ids


def test_nothing_to_remove_prints_zero_and_exits_zero(tmp_path: Path) -> None:
    empty = Seeded(tmp_path)
    empty.invoke("--yes")

    result = empty.invoke()

    assert result.exit_code == 0
    assert "0 record(s) to remove." in result.output
    assert "Nothing was deleted" not in result.output


def test_a_failed_delete_is_logged_exits_non_zero_and_a_rerun_continues(
    seeded: Seeded, monkeypatch: pytest.MonkeyPatch, caplog: pytest.LogCaptureFixture
) -> None:
    stuck = next(iter(sorted(seeded.dependent_ids)))
    real_delete = MetrologyStore.delete_record

    def failing_delete(self: MetrologyStore, record_id: str) -> bool:
        if record_id == stuck:
            raise MetrologyStoreError(f"Failed to delete metrology record {record_id}: busy")
        return real_delete(self, record_id)

    monkeypatch.setattr(MetrologyStore, "delete_record", failing_delete)
    with caplog.at_level(logging.ERROR):
        result = seeded.invoke("--yes")

    assert result.exit_code == 1
    assert stuck in caplog.text
    assert seeded.present() == seeded.current_ids | {stuck}

    monkeypatch.undo()
    rerun = seeded.invoke("--yes")

    assert rerun.exit_code == 0, rerun.output
    assert seeded.present() == seeded.current_ids


def test_a_file_that_is_not_a_json_object_is_left_alone(seeded: Seeded) -> None:
    stray = seeded.metrology.record_location("notes-0001")
    stray.write_text("not json", encoding="utf-8")

    plan = plan_prune(seeded.metrology)
    apply_plan(seeded.metrology, plan)

    assert plan.unreadable == ("notes-0001",)
    assert stray.read_text(encoding="utf-8") == "not json"
