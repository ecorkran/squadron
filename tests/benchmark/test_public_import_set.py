"""``import_cases``: the set, resume and messages (slice 429 Task 21, D3)."""

from __future__ import annotations

import logging
from collections.abc import Sequence
from dataclasses import replace
from pathlib import Path
from typing import Any

import pytest

from squadron.benchmark import public_harness
from squadron.benchmark.public_harness import ExportedRows, PublicHarnessError
from squadron.benchmark.public_import import order_candidates
from squadron.benchmark.public_import_set import PublicImportError, import_cases
from squadron.core.process_runner import ProcessResult, ProcessTimedOutError
from squadron.metrology.public_case_models import PublicRejection
from tests.benchmark.public_import_support import (
    NO_REPORT,
    REVISION,
    UNRESOLVED,
    Env,
    make_env,
    rows,
)
from tests.benchmark.public_support import docker_ok, docker_timeout

SET = "borrowed"


@pytest.fixture
def env(tmp_path: Path) -> Env:
    made = make_env(tmp_path)
    made.export_result = ExportedRows(rows=tuple(rows(8)), dataset_revision=REVISION)
    return made


def set_ids(env: Env, version: int | None = None) -> tuple[str, ...]:
    stored = env.records.get_case_set(SET, version)
    assert stored is not None
    return stored.case_ids


def versions(env: Env) -> int:
    stored = env.records.get_case_set(SET)
    return 0 if stored is None else stored.version


def test_the_same_seed_and_count_twice_gives_the_same_ids_and_no_new_version(env: Env) -> None:
    first = import_cases(SET, 3, 7, (), env.deps())
    again = import_cases(SET, 3, 7, (), env.deps())
    assert again == first
    assert versions(env) == 1
    assert len(env.pulls()) == 3, "the second import pulled nothing"


def test_a_larger_count_is_a_new_version_holding_the_earlier_cases_plus_new_ones(env: Env) -> None:
    first = import_cases(SET, 2, 7, (), env.deps())
    larger = import_cases(SET, 4, 7, (), env.deps())
    assert larger[:2] == first
    assert versions(env) == 2
    assert set(set_ids(env, 1)) < set(set_ids(env, 2))
    assert set(set_ids(env, 2)) == {item.case_id for item in larger}


def test_a_smaller_count_is_a_new_version_holding_the_first_n(env: Env) -> None:
    larger = import_cases(SET, 4, 7, (), env.deps())
    smaller = import_cases(SET, 2, 7, (), env.deps())
    assert smaller == larger[:2]
    assert versions(env) == 2
    assert set(set_ids(env, 2)) == {item.case_id for item in smaller}
    assert len(set_ids(env, 1)) == 4, "the earlier version stays"


def test_the_returned_pairs_name_each_instance(env: Env) -> None:
    imported = import_cases(SET, 2, 7, (), env.deps())
    for item in imported:
        case = env.records.get_case(item.case_id)
        assert case is not None
        assert item.instance_id in case.provenance.source_ref


def test_import_sweeps_first_and_prints_the_bound_before_the_first_pull(env: Env) -> None:
    deps = env.deps()
    import_cases(SET, 1, 7, (), deps)
    assert env.sweeps == [deps.root]
    assert "bound $0.00" in env.reported[0] and "8 candidates" in env.reported[0]
    assert env.pulls_at_report[0] == 0
    assert len(env.reported) == 2
    assert "qualified case-" in env.reported[1] and env.reported[1].endswith("s")


def test_the_repo_filter_limits_the_candidates(env: Env) -> None:
    env.export_result = ExportedRows(rows=(*rows(3), *rows(3, repo="p/q")), dataset_revision=REVISION)
    imported = import_cases(SET, 2, 7, ["p/q"], env.deps())
    assert all("p__q" in item.instance_id for item in imported)
    assert "3 candidates" in env.reported[0]


class UvRunner:
    """Answers the export's ``uv`` call with a failure or a timeout."""

    def __init__(self, result: ProcessResult | Exception) -> None:
        self._result = result

    def run(self, argv: Sequence[str], **kwargs: Any) -> ProcessResult:
        if isinstance(self._result, Exception):
            raise self._result
        return self._result


@pytest.mark.parametrize(
    ("result", "message"),
    [
        (ProcessResult(("uv",), 1, "", "no network"), "dataset export exited 1: no network"),
        (ProcessTimedOutError(("uv",), 111.0), "dataset export timed out after 111.0s"),
    ],
)
def test_an_export_failure_is_logged_raised_naming_it_and_writes_nothing(
    env: Env, caplog: pytest.LogCaptureFixture, result: ProcessResult | Exception, message: str
) -> None:
    deps = replace(env.deps(), runner=UvRunner(result), export=public_harness.export_rows)
    with caplog.at_level(logging.ERROR), pytest.raises(PublicHarnessError, match=message):
        import_cases(SET, 2, 7, (), deps)
    assert message in caplog.text
    assert env.records.get_case_set(SET) is None
    assert env.pulls() == []


def test_running_out_of_candidates_raises_with_counts_by_reason_and_writes_no_set(
    env: Env, caplog: pytest.LogCaptureFixture
) -> None:
    env.export_result = ExportedRows(rows=tuple(rows(4)), dataset_revision=REVISION)
    env.verdicts = {row["instance_id"]: UNRESOLVED for row in rows(4)[:3]}
    with caplog.at_level(logging.ERROR), pytest.raises(PublicImportError) as raised:
        import_cases(SET, 2, 7, (), env.deps())
    message = str(raised.value)
    assert "only 1 of 2" in message
    assert f"{PublicRejection.GOLD_NOT_RESOLVED.value}: 3" in message
    assert env.records.get_case_set(SET) is None
    assert "only 1 of 2" in caplog.text


def test_after_a_run_out_a_smaller_count_repeats_no_work(env: Env) -> None:
    env.export_result = ExportedRows(rows=tuple(rows(4)), dataset_revision=REVISION)
    env.verdicts = {row["instance_id"]: UNRESOLVED for row in rows(4)[:3]}
    with pytest.raises(PublicImportError):
        import_cases(SET, 2, 7, (), env.deps())
    pulled = len(env.pulls())
    imported = import_cases(SET, 1, 7, (), env.deps())
    assert len(imported) == 1
    assert len(env.pulls()) == pulled


def test_an_interrupted_import_rerun_pulls_nothing_for_the_recorded_candidate(env: Env) -> None:
    class Stop(Exception):
        pass

    entered: list[str] = []

    def stop_on_second(instance: str) -> None:
        entered.append(instance)
        if len(entered) == 2:
            raise Stop

    env.on_enter = stop_on_second
    with pytest.raises(Stop):
        import_cases(SET, 3, 7, (), env.deps())
    recorded = entered[0]
    env.on_enter = None
    import_cases(SET, 3, 7, (), env.deps())
    assert env.pulls().count(f"img/{recorded}") == 1, "the recorded candidate is not pulled again"


def test_a_candidate_rejected_by_a_pull_timeout_is_pulled_again_by_the_next_import(env: Env) -> None:
    ordered = [public_harness.instance_id(r) for r in order_candidates(rows(8), 7, ())]
    first, second = (f"img/{instance}" for instance in ordered[:2])
    env.docker.script("pull", docker_timeout(timeout=111.0), docker_ok())
    import_cases(SET, 1, 7, (), env.deps())
    assert env.pulls() == [first, second]
    env.docker.script("pull", docker_ok())
    again = import_cases(SET, 1, 7, (), env.deps())
    assert env.pulls() == [first, second, first], "the timed-out candidate was tried again"
    assert again[0].instance_id == ordered[0]


def test_a_no_report_harness_failure_is_not_stored_and_is_tried_again(env: Env) -> None:
    env.default_verdict = NO_REPORT
    env.export_result = ExportedRows(rows=tuple(rows(2)), dataset_revision=REVISION)
    with pytest.raises(PublicImportError, match=PublicRejection.HARNESS_FAILED.value):
        import_cases(SET, 1, 7, (), env.deps())
    first_pulls = len(env.pulls())
    with pytest.raises(PublicImportError):
        import_cases(SET, 1, 7, (), env.deps())
    assert len(env.pulls()) == 2 * first_pulls, "nothing was stored, so both candidates were retried"
