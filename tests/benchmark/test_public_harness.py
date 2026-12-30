"""The pinned harness module, against real harness 5.0.2 output (slice 429 Task 11)."""

from __future__ import annotations

import json
import logging
import shutil
from collections.abc import Mapping, Sequence
from pathlib import Path

import pytest

from squadron.benchmark.bench_plan import BenchmarkRefusal
from squadron.benchmark.public_harness import (
    ACTIVATION_COMMAND,
    APPLY_FAILED_MARKER,
    CONTAINER_WORKDIR,
    PREDICTION_MODEL_NAME,
    PUBLIC_DATASET_NAME,
    PUBLIC_HARNESS_VERSION,
    InstanceVerdict,
    PublicHarnessError,
    PublicRowError,
    base_commit,
    editable_distributions_command,
    evaluate,
    export_rows,
    fail_to_pass,
    gold_patch,
    image_reference,
    instance_id,
    issue_text,
    parse_editable_distributions,
    pass_to_pass,
    patched_test_files,
    preflight,
    read_reports,
    repository,
    write_dataset_file,
    write_predictions_file,
)
from squadron.core.process_runner import (
    ProcessNotFoundError,
    ProcessResult,
    ProcessTimedOutError,
)
from squadron.metrology.public_case_models import PassCount
from tests.benchmark.public_support import (
    PUBLIC_HARNESS_FIXTURES,
    DockerScript,
    HarnessScript,
    docker_failed,
    docker_ok,
    docker_timeout,
    public_row,
)

INSTANCE = "sympy__sympy-20590"
RUN_ID = "run-1"
REAL_EDITABLE_LISTING = (
    '[{"name": "sympy", "version": "1.7.1", "editable_project_location": "/testbed"}]'
)


def lay_out(
    log_dir: Path, *, report: str | None = None, log: str | None = None, text: str | None = None
) -> None:
    """Copy fixture files to where the harness leaves them under a log directory."""
    instance_dir = log_dir / "logs" / "run_evaluation" / RUN_ID / PREDICTION_MODEL_NAME / INSTANCE
    instance_dir.mkdir(parents=True)
    if report is not None:
        shutil.copy(PUBLIC_HARNESS_FIXTURES / report, instance_dir / "report.json")
    if log is not None:
        shutil.copy(PUBLIC_HARNESS_FIXTURES / log, instance_dir / "run_instance.log")
    if text is not None:
        (instance_dir / "report.json").write_text(text)


def read_one(log_dir: Path):  # noqa: ANN201 - the return type is the module's own report
    return read_reports(log_dir, RUN_ID, [INSTANCE])[INSTANCE]


class TestReports:
    def test_gold_report_is_resolved_with_both_counts(self, tmp_path: Path) -> None:
        lay_out(tmp_path, report="gold_report.json")

        report = read_one(tmp_path)

        assert report is not None
        assert report.verdict is InstanceVerdict.RESOLVED
        assert report.fail_to_pass == PassCount(passed=1, total=1)
        assert report.pass_to_pass == PassCount(passed=21, total=21)

    def test_a_patch_that_applies_and_fixes_nothing_is_unresolved(self, tmp_path: Path) -> None:
        lay_out(tmp_path, report="unresolved_report.json")

        report = read_one(tmp_path)

        assert report is not None
        assert report.verdict is InstanceVerdict.UNRESOLVED
        assert report.fail_to_pass == PassCount(passed=0, total=1)
        assert report.pass_to_pass == PassCount(passed=21, total=21)

    def test_a_patch_that_does_not_apply_has_no_report_and_is_read_from_the_log(
        self, tmp_path: Path
    ) -> None:
        lay_out(tmp_path, log="notapplied_run_instance.log")

        report = read_one(tmp_path)

        assert report is not None
        assert report.verdict is InstanceVerdict.NOT_APPLIED
        assert (report.fail_to_pass, report.pass_to_pass) == (None, None)

    def test_a_test_timeout_has_no_report_and_is_read_from_the_log(self, tmp_path: Path) -> None:
        lay_out(tmp_path, log="timeout_run_instance.log")

        report = read_one(tmp_path)

        assert report is not None
        assert report.verdict is InstanceVerdict.TIMED_OUT

    def test_a_report_without_test_output_is_no_test_result_with_the_harness_reason(
        self, tmp_path: Path
    ) -> None:
        entry = {"resolved": False, "infra_failure": True, "infra_failure_reason": "out_of_memory"}
        lay_out(tmp_path, text=json.dumps({INSTANCE: entry}))

        report = read_one(tmp_path)

        assert report is not None
        assert report.verdict is InstanceVerdict.NO_TEST_RESULT
        assert report.detail == "out_of_memory"

    def test_a_missing_report_is_none(self, tmp_path: Path) -> None:
        assert read_one(tmp_path) is None

    def test_an_instance_directory_with_nothing_readable_is_none(self, tmp_path: Path) -> None:
        lay_out(tmp_path)

        assert read_one(tmp_path) is None

    @pytest.mark.parametrize(
        "text",
        [
            "{not json",
            json.dumps({"other-instance": {"resolved": True}}),
            json.dumps({INSTANCE: {"resolved": "yes"}}),
            json.dumps({INSTANCE: {"resolved": True, "tests_status": {"FAIL_TO_PASS": {}}}}),
        ],
        ids=["not-json", "wrong-instance", "resolved-not-bool", "missing-lists"],
    )
    def test_a_malformed_report_is_none_with_a_warning(
        self, text: str, tmp_path: Path, caplog: pytest.LogCaptureFixture
    ) -> None:
        lay_out(tmp_path, text=text)

        with caplog.at_level(logging.WARNING):
            report = read_one(tmp_path)

        assert report is None
        assert any(
            record.levelno == logging.WARNING and "unreadable" in record.getMessage()
            for record in caplog.records
        )

    def test_each_instance_is_read_on_its_own(self, tmp_path: Path) -> None:
        lay_out(tmp_path, report="gold_report.json")

        reports = read_reports(tmp_path, RUN_ID, [INSTANCE, "other__repo-1"])

        assert reports["other__repo-1"] is None
        assert reports[INSTANCE] is not None

    @pytest.mark.parametrize(
        ("summary", "verdict"),
        [
            ("gold_summary.json", InstanceVerdict.RESOLVED),
            ("unresolved_summary.json", InstanceVerdict.UNRESOLVED),
            ("notapplied_summary.json", InstanceVerdict.NOT_APPLIED),
            ("timeout_summary.json", InstanceVerdict.TIMED_OUT),
        ],
    )
    def test_the_kept_run_summaries_agree_with_the_verdicts(
        self, summary: str, verdict: InstanceVerdict
    ) -> None:
        document = json.loads((PUBLIC_HARNESS_FIXTURES / summary).read_text())
        failed = verdict in (InstanceVerdict.NOT_APPLIED, InstanceVerdict.TIMED_OUT)

        assert (INSTANCE in document["error_ids"]) is failed
        assert (INSTANCE in document["resolved_ids"]) is (verdict is InstanceVerdict.RESOLVED)
        assert (INSTANCE in document["unresolved_ids"]) is (verdict is InstanceVerdict.UNRESOLVED)


class TestRowAccessors:
    def test_accessors_read_the_captured_row(self) -> None:
        row = public_row()

        assert instance_id(row) == INSTANCE
        assert repository(row) == "sympy/sympy"
        assert base_commit(row) == "cffd4e0f86fefd4802349a9f9b19ed70934ea354"
        assert image_reference(row) == "swebench/sweb.eval.x86_64.sympy_1776_sympy-20590:latest"
        assert issue_text(row).startswith("Symbol instances have __dict__ since 1.7?")
        assert gold_patch(row).startswith("diff --git a/sympy/core/_print_helpers.py")
        assert fail_to_pass(row) == ("test_immutable",)
        assert len(pass_to_pass(row)) == 21

    def test_patched_test_files_lists_each_touched_file_once(self) -> None:
        assert patched_test_files(public_row()) == ("sympy/core/tests/test_basic.py",)

    def test_patched_test_files_keeps_patch_order_and_spaces_in_paths(self) -> None:
        patch = (
            "diff --git a/b/two words.py b/b/two words.py\n--- a/b/two words.py\n"
            "diff --git a/a.py b/a.py\n--- a/a.py\n"
            "diff --git a/b/two words.py b/b/two words.py\n"
        )

        assert patched_test_files(public_row(test_patch=patch)) == ("b/two words.py", "a.py")

    @pytest.mark.parametrize("field", ["repo", "base_commit", "image", "patch", "FAIL_TO_PASS"])
    def test_a_row_missing_a_field_raises_naming_it(self, field: str) -> None:
        row = public_row()
        del row[field]
        accessors = {
            "repo": repository,
            "base_commit": base_commit,
            "image": image_reference,
            "patch": gold_patch,
            "FAIL_TO_PASS": fail_to_pass,
        }

        with pytest.raises(PublicRowError, match=field):
            accessors[field](row)

    def test_a_test_list_of_non_strings_raises(self) -> None:
        with pytest.raises(PublicRowError, match="non-string"):
            fail_to_pass(public_row(FAIL_TO_PASS=[1]))

    def test_container_constants_match_the_rows_own_eval_script(self) -> None:
        script = public_row()["eval_script"]

        assert f"cd {CONTAINER_WORKDIR}" in script
        assert all(part in script for part in ACTIVATION_COMMAND.split(" && "))


class TestFiles:
    def test_predictions_file_holds_one_line_per_instance(self, tmp_path: Path) -> None:
        path = tmp_path / "predictions.jsonl"

        write_predictions_file(path, {"a__b-1": "patch one", "c__d-2": "patch two"})

        lines = [json.loads(line) for line in path.read_text().splitlines()]
        assert lines == [
            {
                "instance_id": "a__b-1",
                "model_name_or_path": PREDICTION_MODEL_NAME,
                "model_patch": "patch one",
            },
            {
                "instance_id": "c__d-2",
                "model_name_or_path": PREDICTION_MODEL_NAME,
                "model_patch": "patch two",
            },
        ]

    def test_dataset_file_is_the_rows_as_a_json_list(self, tmp_path: Path) -> None:
        path = tmp_path / "dataset.json"

        write_dataset_file(path, [public_row()])

        assert json.loads(path.read_text()) == [public_row()]


class TestEvaluate:
    def run_evaluate(self, runner: HarnessScript, tmp_path: Path):  # noqa: ANN201
        return evaluate(
            runner,
            tmp_path / "dataset.json",
            tmp_path / "predictions.jsonl",
            RUN_ID,
            tmp_path,
            instance_timeout_s=1800.0,
            overall_timeout_s=2400.0,
        )

    def test_argv_pins_the_version_and_one_worker_and_runs_in_the_log_directory(
        self, tmp_path: Path
    ) -> None:
        runner = HarnessScript()

        run = self.run_evaluate(runner, tmp_path)

        (call,) = runner.calls
        assert call.argv[:6] == (
            "uv",
            "run",
            "--no-project",
            "--with",
            f"swebench=={PUBLIC_HARNESS_VERSION}",
            "python",
        )
        assert "swebench.harness.run_evaluation" in call.argv
        assert call.argv[call.argv.index("--max_workers") + 1] == "1"
        assert call.argv[call.argv.index("--timeout") + 1] == "1800"
        assert call.argv[call.argv.index("--run_id") + 1] == RUN_ID
        assert call.cwd == str(tmp_path)
        assert call.timeout == 2400.0
        assert (run.returncode, run.timed_out) == (0, False)

    def test_a_timeout_is_returned_and_logged_at_warning(
        self, tmp_path: Path, caplog: pytest.LogCaptureFixture
    ) -> None:
        runner = HarnessScript(outcome=docker_timeout(timeout=2400.0))

        with caplog.at_level(logging.WARNING):
            run = self.run_evaluate(runner, tmp_path)

        assert (run.returncode, run.timed_out) == (None, True)
        assert any(
            record.levelno == logging.WARNING and "timed out" in record.getMessage()
            for record in caplog.records
        )

    def test_a_non_zero_exit_is_returned_with_its_stderr_and_logged(
        self, tmp_path: Path, caplog: pytest.LogCaptureFixture
    ) -> None:
        runner = HarnessScript(outcome=docker_failed(code=3, stderr="boom"))

        with caplog.at_level(logging.WARNING):
            run = self.run_evaluate(runner, tmp_path)

        assert (run.returncode, run.timed_out, run.stderr_tail) == (3, False, "boom")
        assert any("exited 3" in record.getMessage() for record in caplog.records)


class ExportRunner:
    """Stands in for ``uv`` running the export script: writes the JSON its last argument names."""

    def __init__(self, payload: Mapping[str, object] | None, result: ProcessResult | Exception) -> None:
        self.payload = payload
        self.result = result
        self.argv: tuple[str, ...] = ()

    def run(
        self,
        argv: Sequence[str],
        *,
        cwd: str | None,
        timeout: float,
        env: Mapping[str, str] | None = None,
        stdin: str | None = None,
        replace_env: bool = False,
    ) -> ProcessResult:
        self.argv = tuple(argv)
        if isinstance(self.result, Exception):
            raise self.result
        if self.payload is not None:
            Path(argv[-1]).write_text(json.dumps(self.payload))
        return self.result


class TestExport:
    def test_export_reads_the_rows_and_revision(self, tmp_path: Path) -> None:
        payload = {"rows": [public_row()], "revision": "abc123"}
        runner = ExportRunner(payload, ProcessResult(("uv",), 0, "", ""))

        exported = export_rows(runner, tmp_path / "rows.json", 600.0)

        assert exported.rows == (public_row(),)
        assert exported.dataset_revision == "abc123"
        assert runner.argv[:5] == ("uv", "run", "--no-project", "--with", "swebench==5.0.2")
        assert PUBLIC_DATASET_NAME in runner.argv
        assert runner.argv[-1] == str(tmp_path / "rows.json")

    def test_a_timeout_logs_error_and_raises_naming_the_export(
        self, tmp_path: Path, caplog: pytest.LogCaptureFixture
    ) -> None:
        runner = ExportRunner(None, ProcessTimedOutError(("uv",), 600.0))

        with caplog.at_level(logging.ERROR), pytest.raises(PublicHarnessError, match="dataset export"):
            export_rows(runner, tmp_path / "rows.json", 600.0)

        assert any(
            record.levelno == logging.ERROR and "dataset export" in record.getMessage()
            for record in caplog.records
        )

    def test_a_non_zero_exit_logs_error_and_raises_with_the_stderr(
        self, tmp_path: Path, caplog: pytest.LogCaptureFixture
    ) -> None:
        runner = ExportRunner(None, ProcessResult(("uv",), 1, "", "no network"))

        with caplog.at_level(logging.ERROR), pytest.raises(PublicHarnessError, match="no network"):
            export_rows(runner, tmp_path / "rows.json", 600.0)

        assert any(record.levelno == logging.ERROR for record in caplog.records)

    @pytest.mark.parametrize(
        "payload",
        [None, {"rows": []}, {"rows": [], "revision": ""}],
        ids=["no-file", "no-revision", "empty-revision"],
    )
    def test_output_that_cannot_be_read_raises(
        self, payload: dict[str, object] | None, tmp_path: Path
    ) -> None:
        runner = ExportRunner(payload, ProcessResult(("uv",), 0, "", ""))

        with pytest.raises(PublicHarnessError, match="dataset export output"):
            export_rows(runner, tmp_path / "rows.json", 600.0)


class TestEditableDistributions:
    def test_one_distribution_installed_from_the_workdir(self) -> None:
        assert parse_editable_distributions(REAL_EDITABLE_LISTING, CONTAINER_WORKDIR) == ["sympy"]

    def test_none_installed(self) -> None:
        assert parse_editable_distributions("[]", CONTAINER_WORKDIR) == []

    def test_several_installed_from_the_workdir_are_all_listed(self) -> None:
        listing = json.dumps(
            [
                {"name": "one", "version": "1", "editable_project_location": "/testbed"},
                {"name": "other", "version": "1", "editable_project_location": "/elsewhere"},
                {"name": "two", "version": "1", "editable_project_location": "/testbed/"},
            ]
        )

        assert parse_editable_distributions(listing, CONTAINER_WORKDIR) == ["one", "two"]

    def test_output_after_noise_on_stdout_is_found(self) -> None:
        assert parse_editable_distributions("warning\n" + REAL_EDITABLE_LISTING + "\n", "/testbed") == [
            "sympy"
        ]

    @pytest.mark.parametrize("stdout", ["", "no list here", "[{broken"])
    def test_output_that_is_not_a_listing_raises(self, stdout: str) -> None:
        with pytest.raises(PublicHarnessError):
            parse_editable_distributions(stdout, CONTAINER_WORKDIR)

    def test_the_command_is_pips_editable_listing_as_json(self) -> None:
        assert editable_distributions_command() == "python -m pip list --editable --format=json"


class UvRunner:
    """Answers ``uv`` itself: absent, or present."""

    def __init__(self, *, present: bool) -> None:
        self.present = present

    def run(
        self,
        argv: Sequence[str],
        *,
        cwd: str | None,
        timeout: float,
        env: Mapping[str, str] | None = None,
        stdin: str | None = None,
        replace_env: bool = False,
    ) -> ProcessResult:
        if not self.present:
            raise ProcessNotFoundError("uv")
        return ProcessResult(tuple(argv), 0, "uv 0.0\n", "")


class TestPreflight:
    def test_passes_when_docker_answers_and_uv_is_installed(self) -> None:
        runner = DockerScript(inner=UvRunner(present=True)).script("info", docker_ok())

        preflight(runner)

    def test_refuses_naming_docker_when_docker_info_fails(self) -> None:
        runner = DockerScript(inner=UvRunner(present=True)).script("info", docker_failed())

        with pytest.raises(BenchmarkRefusal, match="Docker"):
            preflight(runner)

    def test_refuses_naming_docker_when_docker_info_times_out(self) -> None:
        runner = DockerScript(inner=UvRunner(present=True)).script("info", docker_timeout())

        with pytest.raises(BenchmarkRefusal, match="Docker"):
            preflight(runner)

    def test_refuses_naming_uv_when_it_is_not_installed(self) -> None:
        runner = DockerScript(inner=UvRunner(present=False)).script("info", docker_ok())

        with pytest.raises(BenchmarkRefusal, match="uv"):
            preflight(runner)


def test_the_apply_failed_marker_is_in_the_real_log() -> None:
    log = (PUBLIC_HARNESS_FIXTURES / "notapplied_run_instance.log").read_text()

    assert APPLY_FAILED_MARKER in log
