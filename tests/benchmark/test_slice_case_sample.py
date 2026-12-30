"""``sample_cases`` and ``slice-cases sample`` (slice 428 D13)."""

from __future__ import annotations

from datetime import UTC, datetime
from pathlib import Path

import pytest
from typer.testing import CliRunner

from squadron.benchmark.build_errors import BuildHalted
from squadron.benchmark.slice_case_sample import sample_cases, write_sample
from squadron.cli.app import app
from squadron.cli.commands import benchmark_common as common_module
from squadron.metrology.benchmark_models import BenchmarkCase, CaseKind, CaseProvenance
from squadron.metrology.benchmark_store import BenchmarkRecordStore
from squadron.metrology.project_id import ProjectId, ProjectIdSource
from squadron.metrology.store import MetrologyStore

SOURCE = "all"
runner = CliRunner()


def _case(project: str, number: int) -> BenchmarkCase:
    return BenchmarkCase.build(
        project_id=ProjectId(value=project, source=ProjectIdSource.REMOTE),
        kind=CaseKind.SLICE,
        start_sha=f"{number:040x}",
        reference_sha=f"{number + 1000:040x}",
        task_text=f"task {project} {number}",
        provenance=CaseProvenance(
            source_ref=f"slice:{number}@{number:040x}",
            created_at=datetime(2026, 11, 1, tzinfo=UTC),
            built_by="test",
        ),
    )


def _cases(per_project: dict[str, int]) -> list[BenchmarkCase]:
    return [_case(project, n) for project, size in per_project.items() for n in range(size)]


def _ids(cases: list[BenchmarkCase]) -> list[str]:
    return [case.case_id for case in cases]


def test_two_projects_and_a_count_of_two_or_more_take_a_case_of_each() -> None:
    cases = _cases({"github.com/a/alpha": 5, "github.com/b/beta": 1})

    chosen = sample_cases(cases, 2, seed=7)

    assert {case.project_id.value for case in chosen} == {"github.com/a/alpha", "github.com/b/beta"}


def test_a_larger_count_with_the_same_seed_keeps_the_smaller_samples_cases() -> None:
    cases = _cases({"github.com/a/alpha": 6, "github.com/b/beta": 4})

    small = _ids(sample_cases(cases, 3, seed=11))
    large = _ids(sample_cases(cases, 7, seed=11))

    assert large[: len(small)] == small


def test_a_different_seed_changes_the_order() -> None:
    cases = _cases({"github.com/a/alpha": 8})

    assert _ids(sample_cases(cases, 8, seed=1)) != _ids(sample_cases(cases, 8, seed=2))


def test_the_input_order_does_not_matter() -> None:
    cases = _cases({"github.com/a/alpha": 4, "github.com/b/beta": 4})

    assert _ids(sample_cases(cases, 5, seed=3)) == _ids(sample_cases(cases[::-1], 5, seed=3))


def test_a_count_over_the_source_takes_all() -> None:
    cases = _cases({"github.com/a/alpha": 2, "github.com/b/beta": 1})

    assert sorted(_ids(sample_cases(cases, 10, seed=0))) == sorted(_ids(cases))


def test_a_count_below_one_is_refused() -> None:
    with pytest.raises(ValueError, match="at least 1"):
        sample_cases(_cases({"github.com/a/alpha": 1}), 0, seed=0)


def _store_with_set(tmp_path: Path, per_project: dict[str, int]) -> BenchmarkRecordStore:
    store = BenchmarkRecordStore(MetrologyStore(store_dir=tmp_path / "store"))
    cases = _cases(per_project)
    for case in cases:
        store.write_case(case)
    store.write_case_set(SOURCE, sorted(_ids(cases)))
    return store


def test_write_sample_prints_the_cases_per_project_and_the_set_line(tmp_path: Path) -> None:
    store = _store_with_set(tmp_path, {"github.com/a/alpha": 3, "github.com/b/beta": 3})
    lines: list[str] = []

    written = write_sample(store, SOURCE, "pilot", 4, 5, lines.append)

    assert len(written.case_ids) == 4
    assert lines[:2] == ["github.com/a/alpha  2 cases", "github.com/b/beta  2 cases"]
    assert lines[-1] == "case set pilot v1"


def test_write_sample_says_how_many_it_took_when_the_source_is_smaller(tmp_path: Path) -> None:
    store = _store_with_set(tmp_path, {"github.com/a/alpha": 2})
    lines: list[str] = []

    written = write_sample(store, SOURCE, "pilot", 9, 5, lines.append)

    assert len(written.case_ids) == 2
    assert "has 2 cases: taking all of them" in lines[0]


def test_an_unknown_source_set_halts(tmp_path: Path) -> None:
    store = BenchmarkRecordStore(MetrologyStore(store_dir=tmp_path / "store"))

    with pytest.raises(BuildHalted, match="no case set named 'all'"):
        write_sample(store, SOURCE, "pilot", 1, 0, lambda line: None)


def test_an_excluded_case_is_not_sampled(tmp_path: Path) -> None:
    store = _store_with_set(tmp_path, {"github.com/a/alpha": 3})
    source = store.get_case_set(SOURCE)
    assert source is not None
    left_out = source.case_ids[0]

    written = write_sample(store, SOURCE, "pilot", 9, 5, lambda line: None, [left_out])

    assert sorted(written.case_ids) == sorted(source.case_ids[1:])


def test_excluding_a_case_the_source_does_not_hold_halts(tmp_path: Path) -> None:
    store = _store_with_set(tmp_path, {"github.com/a/alpha": 1})

    with pytest.raises(BuildHalted, match="no case case-nope"):
        write_sample(store, SOURCE, "pilot", 1, 0, lambda line: None, ["case-nope"])


def test_the_command_writes_a_new_set_version_for_a_changed_sample(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    store = _store_with_set(tmp_path, {"github.com/a/alpha": 4, "github.com/b/beta": 4})
    monkeypatch.setattr(common_module, "resolve_store_dir", lambda cwd: tmp_path / "store")

    def sample(count: int) -> str:
        args = ["benchmark", "slice-cases", "sample", "--from", SOURCE, "--set", "pilot"]
        result = runner.invoke(app, [*args, "--count", str(count), "--seed", "9"])
        assert result.exit_code == 0, result.output
        return result.output

    assert "case set pilot v1" in sample(3)
    assert "case set pilot v1" in sample(3)  # unchanged sample: same version
    assert "case set pilot v2" in sample(5)
    latest = store.get_case_set("pilot")
    assert latest is not None and len(latest.case_ids) == 5


def test_the_command_exits_1_for_an_unknown_source(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(common_module, "resolve_store_dir", lambda cwd: tmp_path / "store")
    args = ["benchmark", "slice-cases", "sample", "--from", "nope", "--set", "p"]

    result = runner.invoke(app, [*args, "--count", "1", "--seed", "0"])

    assert result.exit_code == 1
    assert "no case set named 'nope'" in result.output
