"""Public-case import: ordering and qualification (slice 429 Task 20, D3).

See ``public_import_support`` for the doubles.
"""

from __future__ import annotations

import json
import logging
from pathlib import Path
from typing import Any

import pytest

from squadron.benchmark import public_harness
from squadron.benchmark.container_sandbox import InstructionFileTracked
from squadron.benchmark.public_import import (
    GOLD_RUN_ID,
    DockerDiskFullError,
    evaluate_gold,
    order_candidates,
    row_digest,
)
from squadron.metrology.benchmark_models import CaseKind, QualificationOutcome
from squadron.metrology.public_case_models import PublicRejection
from squadron.replay.history_free_sandbox import SandboxError
from tests.benchmark.public_import_support import (
    NO_REPORT,
    REVISION,
    TIMED_OUT_LOG,
    TRIAL_INSTANCE,
    UNRESOLVED,
    Env,
    make_env,
    rows,
)
from tests.benchmark.public_support import (
    docker_failed,
    docker_missing,
    docker_ok,
    docker_timeout,
    public_row,
)
from tests.metrology.test_benchmark_models import environment


@pytest.fixture
def env(tmp_path: Path) -> Env:
    return make_env(tmp_path)


class TestOrdering:
    def test_the_same_seed_gives_the_same_order_whatever_the_input_order(self) -> None:
        candidates = rows(12)
        first = order_candidates(candidates, 7, ())
        again = order_candidates(list(reversed(candidates)), 7, ())
        assert first == again
        assert first != order_candidates(candidates, 8, ())

    def test_a_larger_sample_keeps_the_earlier_prefix(self) -> None:
        candidates = rows(12)
        ordered = [public_harness.instance_id(r) for r in order_candidates(candidates, 3, ())]
        more = [*candidates, *rows(5, repo="p/q")]
        grown = [public_harness.instance_id(r) for r in order_candidates(more, 3, ())]
        # Adding rows only interleaves new ones; the old rows keep their relative order.
        assert [i for i in grown if i in ordered] == ordered

    def test_a_repo_filter_keeps_only_those_repositories_in_order(self) -> None:
        candidates = [*rows(6), *rows(6, repo="p/q")]
        filtered = order_candidates(candidates, 3, ["p/q"])
        assert {public_harness.repository(r) for r in filtered} == {"p/q"}
        full = [r for r in order_candidates(candidates, 3, ()) if public_harness.repository(r) == "p/q"]
        assert filtered == full


class TestQualified:
    def test_a_qualified_candidate_writes_the_sidecar_then_the_case_then_the_record(
        self, env: Env, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        events: list[str] = []
        put = env.store.rows.put
        monkeypatch.setattr(env.store.rows, "put", lambda data: (events.append("row"), put(data))[1])
        write_case, write_record = env.records.write_case, env.store.write_qualification
        monkeypatch.setattr(
            env.records, "write_case", lambda case: (events.append("case"), write_case(case))[1]
        )
        monkeypatch.setattr(
            env.store,
            "write_qualification",
            lambda record: (events.append("qualification"), write_record(record))[1],
        )
        record = env.qualify()
        assert events == ["row", "case", "qualification"]
        assert record.outcome is QualificationOutcome.QUALIFIED
        assert record.distribution_name == "sympy"
        assert record.dataset_revision == REVISION
        assert record.environment_digest == environment().identity_digest
        assert record.image_id == environment().lockfile_sha256
        assert record.wall_seconds > 0

    def test_the_case_holds_the_rows_facts_and_no_test_sets(self, env: Env) -> None:
        row = public_row()
        record = env.qualify(row)
        assert record.case_id is not None
        case = env.records.get_case(record.case_id)
        assert case is not None
        assert case.kind is CaseKind.PUBLIC
        assert case.project_id.value == "github.com/sympy/sympy"
        assert case.start_sha == public_harness.base_commit(row)
        assert case.task_text == public_harness.issue_text(row)
        assert case.reference_sha == row_digest(row)
        assert not (
            case.hidden_tests
            or case.hidden_fixtures
            or case.superseded_tests
            or case.excluded_tests
            or case.grader_commands
        )
        assert REVISION in case.provenance.source_ref and TRIAL_INSTANCE in case.provenance.source_ref
        assert json.loads(env.store.rows.get(row_digest(row))) == row

    def test_a_changed_row_is_a_new_case(self, env: Env) -> None:
        first = env.qualify()
        second = env.qualify(public_row(problem_statement="a different issue"))
        assert first.case_id is not None and second.case_id is not None
        assert first.case_id != second.case_id
        assert len(env.pulls()) == 2


class TestSkipping:
    def test_a_stored_candidate_is_skipped_with_no_pull(self, env: Env) -> None:
        first = env.qualify()
        env.entered.clear()
        again = env.qualify()
        assert again == first
        assert len(env.pulls()) == 1
        assert env.entered == []

    def test_a_final_rejection_is_stored_and_skipped(self, env: Env) -> None:
        env.default_verdict = UNRESOLVED
        first = env.qualify()
        assert first.rejection is PublicRejection.GOLD_NOT_RESOLVED
        assert env.qualify() == first
        assert len(env.pulls()) == 1


class TestRejections:
    def test_gold_not_resolving_is_rejected_and_stored(
        self, env: Env, caplog: pytest.LogCaptureFixture
    ) -> None:
        env.default_verdict = UNRESOLVED
        with caplog.at_level(logging.WARNING):
            record = env.qualify()
        assert record.outcome is QualificationOutcome.REJECTED
        assert record.rejection is PublicRejection.GOLD_NOT_RESOLVED
        assert env.stored() == [record]
        assert "gold_not_resolved" in caplog.text

    @pytest.mark.parametrize(
        ("outcome", "rejection"),
        [
            (docker_failed(code=1, stderr="manifest unknown"), PublicRejection.PULL_FAILED),
            (docker_missing(), PublicRejection.PULL_FAILED),
            (docker_timeout(timeout=111.0), PublicRejection.PULL_TIMEOUT),
        ],
    )
    def test_a_pull_failure_or_timeout_is_rejected_and_not_stored(
        self, env: Env, caplog: pytest.LogCaptureFixture, outcome: Any, rejection: PublicRejection
    ) -> None:
        env.docker.script("pull", outcome)
        with caplog.at_level(logging.WARNING):
            record = env.qualify()
        assert record.rejection is rejection
        assert record.image_id is None and record.environment_digest is None
        assert env.stored() == []
        assert env.entered == []
        assert rejection.value in caplog.text
        assert (env.docker.calls_to("pull")[0].timeout) == 111.0

    def test_a_pull_that_fills_dockers_disk_stops_the_import(self, env: Env) -> None:
        # Found by the django-50 import: every later candidate failed the same way in a
        # second each, so the import used up its candidates instead of stopping.
        stderr = "Error response from daemon: mkdir /var/lib/x/ingest/31: no space left on device"
        env.docker.script("pull", docker_failed(code=1, stderr=stderr))
        with pytest.raises(DockerDiskFullError, match="no space left on device"):
            env.qualify()
        assert env.stored() == []

    def test_the_pull_names_the_images_platform(self, env: Env) -> None:
        # Found by the walkthrough on an arm64 host: a pull with no platform has no manifest.
        env.qualify()
        argv = env.docker.calls_to("pull")[0].argv
        assert argv[1:] == (
            "pull",
            "--platform",
            public_harness.PUBLIC_IMAGE_PLATFORM,
            public_harness.image_reference(public_row()),
        )

    def test_a_gold_timeout_is_rejected_and_not_stored(
        self, env: Env, caplog: pytest.LogCaptureFixture
    ) -> None:
        env.default_verdict = NO_REPORT
        env.harness_outcome = docker_timeout(timeout=222.0)
        with caplog.at_level(logging.WARNING):
            record = env.qualify()
        assert record.rejection is PublicRejection.GOLD_TIMEOUT
        assert env.stored() == []
        assert "gold_timeout" in caplog.text
        assert env.harness is not None and env.harness.calls[0].timeout == 222.0

    def test_a_gold_timeout_read_from_the_instance_log_is_a_timeout(self, env: Env) -> None:
        env.default_verdict = TIMED_OUT_LOG
        assert env.qualify().rejection is PublicRejection.GOLD_TIMEOUT
        assert env.stored() == []

    def test_a_harness_failure_is_rejected_and_not_stored(
        self, env: Env, caplog: pytest.LogCaptureFixture
    ) -> None:
        env.default_verdict = NO_REPORT
        env.harness_outcome = docker_failed(code=3, stderr="docker daemon went away")
        with caplog.at_level(logging.WARNING):
            record = env.qualify()
        assert record.rejection is PublicRejection.HARNESS_FAILED
        assert "docker daemon went away" in record.detail
        assert env.stored() == []
        assert "harness_failed" in caplog.text

    @pytest.mark.parametrize(
        ("listing", "rejection"),
        [
            ("[]", PublicRejection.NO_EDITABLE_DISTRIBUTION),
            (
                json.dumps(
                    [
                        {"name": "a", "editable_project_location": "/testbed"},
                        {"name": "b", "editable_project_location": "/testbed"},
                    ]
                ),
                PublicRejection.SEVERAL_EDITABLE_DISTRIBUTIONS,
            ),
            (
                json.dumps([{"name": "a", "editable_project_location": "/elsewhere"}]),
                PublicRejection.NO_EDITABLE_DISTRIBUTION,
            ),
        ],
    )
    def test_not_exactly_one_editable_distribution_is_rejected_and_stored(
        self, env: Env, listing: str, rejection: PublicRejection
    ) -> None:
        env.listing = listing
        record = env.qualify()
        assert record.rejection is rejection
        assert env.stored() == [record]
        assert env.harness is not None and env.harness.calls == [], (
            "no gold evaluation after a sandbox rejection"
        )

    def test_an_unreadable_distribution_list_is_a_sandbox_failure(self, env: Env) -> None:
        env.listing = "no json here"
        assert env.qualify().rejection is PublicRejection.SANDBOX_FAILED
        assert env.stored() == []

    def test_a_tracked_instruction_file_is_its_own_final_rejection(self, env: Env) -> None:
        env.enter_error = InstructionFileTracked("the repository tracks CLAUDE.md")
        record = env.qualify()
        assert record.rejection is PublicRejection.INSTRUCTION_FILE_TRACKED
        assert "CLAUDE.md" in record.detail
        assert env.stored() == [record]

    def test_a_sandbox_enter_failure_carries_the_detail_and_is_not_stored(
        self, env: Env, caplog: pytest.LogCaptureFixture
    ) -> None:
        env.enter_error = SandboxError("docker cp exited 1: no such path")
        with caplog.at_level(logging.WARNING):
            record = env.qualify()
        assert record.rejection is PublicRejection.SANDBOX_FAILED
        assert "no such path" in record.detail
        assert env.stored() == []
        assert "no such path" in caplog.text


class TestEvaluateGold:
    def test_a_container_left_by_a_killed_gold_run_is_removed_first(self, env: Env) -> None:
        row = public_row()
        instance = public_harness.instance_id(row)
        env.docker.script("ps", docker_ok(stdout="deadbeef\n")).script("rm", docker_ok())
        deps = env.deps()
        assert evaluate_gold(row, deps).rejection is None
        (listing,) = env.docker.calls_to("ps")
        assert f"name={instance}.{GOLD_RUN_ID}" in listing.argv
        (removal,) = env.docker.calls_to("rm")
        assert removal.argv[-2:] == ("-f", "deadbeef")

    def test_it_runs_the_harness_on_the_gold_patch_alone(self, env: Env) -> None:
        row = public_row()
        deps = env.deps()
        outcome = evaluate_gold(row, deps)
        assert outcome.rejection is None
        assert env.harness is not None
        (call,) = env.harness.calls
        assert call.argv[:2] == ("uv", "run")
        assert call.cwd is not None and not Path(call.cwd).exists(), "the log directory is temporary"
