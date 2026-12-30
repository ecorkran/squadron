"""The pinned SWE-bench harness: the one module that knows its fields, command line and layout.

Nothing else in squadron names a SWE-bench row field, the harness command line, its report
layout or its image naming (slice 429 D3, D8). Everything here was read from harness
``PUBLIC_HARNESS_VERSION``'s source and checked against real output kept under
``tests/benchmark/fixtures/public_harness/`` (its README holds the same commands).

The dataset rows come from ``data/benchmark/export_public_rows.py``, run in the harness's
environment because the dataset loader is not a squadron dependency::

    uv run --no-project --with swebench==5.0.2 python -I export_public_rows.py \\
        SWE-bench/SWE-bench_Verified test <rows.json>

One harness run, with its log directory as the working directory, a dataset file written
from the stored rows and a predictions file of one JSON line per replay::

    uv run --no-project --with swebench==5.0.2 python -m swebench.harness.run_evaluation \\
        --dataset_name <dataset.json> --predictions_path <predictions.jsonl> \\
        --run_id <run id> --max_workers 1 --timeout <seconds per instance>

A patch that does not apply, and a test run that times out, leave no ``report.json``: the
harness raises before it writes one, so those two are read from the instance's
``run_instance.log``. The image of an instance is the row's own ``image`` field.
"""

from __future__ import annotations

import json
import logging
import re
import time
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from enum import StrEnum
from pathlib import Path
from typing import Any

from squadron.benchmark.bench_plan import BenchmarkRefusal
from squadron.core.process_runner import (
    ProcessNotFoundError,
    ProcessRunner,
    ProcessTimedOutError,
)
from squadron.data import data_dir
from squadron.metrology.public_case_models import PassCount

_logger = logging.getLogger(__name__)

PUBLIC_HARNESS_VERSION = "5.0.2"
PUBLIC_DATASET_NAME = "SWE-bench/SWE-bench_Verified"
PUBLIC_DATASET_SPLIT = "test"
#: The platform the set's images are built for. An arm64 host pulls and runs them under
#: emulation, so a pull must name it: without it the registry has no matching manifest.
PUBLIC_IMAGE_PLATFORM = "linux/amd64"

# Row fields (dataset ``SWE-bench_Verified`` as harness 5.0.2 loads it).
ROW_INSTANCE_ID = "instance_id"
ROW_REPOSITORY = "repo"
ROW_BASE_COMMIT = "base_commit"
ROW_IMAGE = "image"
ROW_ISSUE_TEXT = "problem_statement"
ROW_GOLD_PATCH = "patch"
ROW_TEST_PATCH = "test_patch"
ROW_FAIL_TO_PASS = "FAIL_TO_PASS"
ROW_PASS_TO_PASS = "PASS_TO_PASS"

# Predictions-file and report-file fields, and where a run leaves its files.
PREDICTION_INSTANCE_ID = "instance_id"
PREDICTION_MODEL = "model_name_or_path"
PREDICTION_PATCH = "model_patch"
PREDICTION_MODEL_NAME = "squadron"
RUN_LOG_ROOT = Path("logs") / "run_evaluation"
REPORT_FILE = "report.json"
INSTANCE_LOG_FILE = "run_instance.log"
REPORT_TESTS_STATUS = "tests_status"
REPORT_RESOLVED = "resolved"
REPORT_INFRA_REASON = "infra_failure_reason"
STATUS_FAIL_TO_PASS = "FAIL_TO_PASS"
STATUS_PASS_TO_PASS = "PASS_TO_PASS"
STATUS_SUCCESS = "success"
STATUS_FAILURE = "failure"
APPLY_FAILED_MARKER = ">>>>> Patch Apply Failed"
TIMED_OUT_MARKER = "Test timed out after"

# Inside an instance image: the repository, and the line that makes its environment current.
CONTAINER_WORKDIR = "/testbed"
ACTIVATION_COMMAND = "source /opt/miniconda3/bin/activate && conda activate testbed"
EXPORT_SCRIPT = "export_public_rows.py"
PREFLIGHT_TIMEOUT_S = 60.0
STDERR_TAIL_CHARS = 2000

_UV = "uv"
_DOCKER_INFO = ("docker", "info")
_HARNESS_ENVIRONMENT = ("--no-project", "--with", f"swebench=={PUBLIC_HARNESS_VERSION}")
_DIFF_FILE = re.compile(r"^diff --git a/(?P<path>.+) b/(?P=path)$", re.MULTILINE)


class PublicHarnessError(RuntimeError):
    """A harness step failed in a way the caller must see."""


class PublicRowError(ValueError):
    """A stored row lacks a field, or holds the wrong type for it."""


# ----------------------------------------------------------------------------- rows


def _field(row: Mapping[str, Any], name: str, kind: type) -> Any:
    value = row.get(name)
    if not isinstance(value, kind):
        raise PublicRowError(f"row {row.get(ROW_INSTANCE_ID)!r} has no {kind.__name__} {name!r}")
    return value


def dataset_path() -> tuple[str, str]:
    """The dataset's ``(owner, name)`` path segments on the dataset host."""
    owner, name = PUBLIC_DATASET_NAME.split("/", 1)
    return owner, name


def instance_id(row: Mapping[str, Any]) -> str:
    return _field(row, ROW_INSTANCE_ID, str)


def repository(row: Mapping[str, Any]) -> str:
    """``owner/name`` of the project the instance is from."""
    return _field(row, ROW_REPOSITORY, str)


def base_commit(row: Mapping[str, Any]) -> str:
    return _field(row, ROW_BASE_COMMIT, str)


def image_reference(row: Mapping[str, Any]) -> str:
    return _field(row, ROW_IMAGE, str)


def issue_text(row: Mapping[str, Any]) -> str:
    return _field(row, ROW_ISSUE_TEXT, str)


def gold_patch(row: Mapping[str, Any]) -> str:
    return _field(row, ROW_GOLD_PATCH, str)


def fail_to_pass(row: Mapping[str, Any]) -> tuple[str, ...]:
    return _test_list(row, ROW_FAIL_TO_PASS)


def pass_to_pass(row: Mapping[str, Any]) -> tuple[str, ...]:
    return _test_list(row, ROW_PASS_TO_PASS)


def _test_list(row: Mapping[str, Any], name: str) -> tuple[str, ...]:
    names = _field(row, name, list)
    if not all(isinstance(item, str) for item in names):
        raise PublicRowError(f"row {instance_id(row)!r} {name!r} holds a non-string test name")
    return tuple(names)


def patched_test_files(row: Mapping[str, Any]) -> tuple[str, ...]:
    """The files the set's test patch touches, in patch order; the harness overwrites them."""
    return diff_files(_field(row, ROW_TEST_PATCH, str))


def diff_files(patch: str) -> tuple[str, ...]:
    """The paths a unified diff touches, in diff order, each once."""
    return tuple(dict.fromkeys(match.group("path") for match in _DIFF_FILE.finditer(patch)))


def write_dataset_file(path: Path, rows: Sequence[Mapping[str, Any]]) -> None:
    """The JSON dataset file the harness reads, written from stored rows."""
    path.write_text(json.dumps(list(rows)), encoding="utf-8")


def write_predictions_file(path: Path, patches: Mapping[str, str]) -> None:
    """One prediction per instance id: its replay's diff."""
    lines = (
        json.dumps(
            {
                PREDICTION_INSTANCE_ID: instance,
                PREDICTION_MODEL: PREDICTION_MODEL_NAME,
                PREDICTION_PATCH: patch,
            }
        )
        for instance, patch in patches.items()
    )
    path.write_text("".join(f"{line}\n" for line in lines), encoding="utf-8")


# ---------------------------------------------------------------------------- export


@dataclass(frozen=True)
class ExportedRows:
    """Every row of the dataset and the revision it was read at."""

    rows: tuple[dict[str, Any], ...]
    dataset_revision: str


def export_rows(runner: ProcessRunner, out_path: Path, timeout_s: float) -> ExportedRows:
    """Run the export script under the pinned harness; a failure raises naming the export."""
    argv = (
        _UV,
        "run",
        *_HARNESS_ENVIRONMENT,
        "python",
        "-I",
        str(data_dir() / "benchmark" / EXPORT_SCRIPT),
        PUBLIC_DATASET_NAME,
        PUBLIC_DATASET_SPLIT,
        str(out_path),
    )
    try:
        result = runner.run(argv, cwd=None, timeout=timeout_s)
    except ProcessTimedOutError as exc:
        _logger.exception("dataset export timed out after %ss", timeout_s)
        raise PublicHarnessError(f"dataset export timed out after {timeout_s}s") from exc
    if result.returncode != 0:
        tail = result.stderr.strip()[-STDERR_TAIL_CHARS:]
        _logger.error("dataset export exited %s: %s", result.returncode, tail)
        raise PublicHarnessError(f"dataset export exited {result.returncode}: {tail}")
    return _read_export(out_path)


def _read_export(out_path: Path) -> ExportedRows:
    try:
        payload = json.loads(out_path.read_text(encoding="utf-8"))
        rows = tuple(payload["rows"])
        revision = payload["revision"]
    except (OSError, ValueError, KeyError, TypeError) as exc:
        _logger.exception("dataset export output %s is unreadable", out_path)
        raise PublicHarnessError(f"dataset export output {out_path} is unreadable: {exc}") from exc
    if not isinstance(revision, str) or not revision:
        raise PublicHarnessError(f"dataset export output {out_path} has no revision")
    return ExportedRows(rows=rows, dataset_revision=revision)


# -------------------------------------------------------------------------- evaluate


@dataclass(frozen=True)
class HarnessRun:
    """How one harness subprocess ended; the reports say what it found."""

    returncode: int | None
    timed_out: bool
    wall_seconds: float
    stderr_tail: str


def evaluate(
    runner: ProcessRunner,
    dataset_file: Path,
    predictions_file: Path,
    run_id: str,
    log_dir: Path,
    instance_timeout_s: float,
    overall_timeout_s: float,
) -> HarnessRun:
    """One harness run, one worker, with *log_dir* as its working directory.

    A timeout or a non-zero exit is logged at WARNING and returned, not raised: the caller
    grades each instance from its reports, and an instance without one is infrastructure.
    """
    argv = (
        _UV,
        "run",
        *_HARNESS_ENVIRONMENT,
        "python",
        "-m",
        "swebench.harness.run_evaluation",
        "--dataset_name",
        str(dataset_file),
        "--predictions_path",
        str(predictions_file),
        "--run_id",
        run_id,
        "--max_workers",
        "1",
        "--timeout",
        str(int(instance_timeout_s)),
    )
    started = time.monotonic()
    try:
        result = runner.run(argv, cwd=str(log_dir), timeout=overall_timeout_s)
    except ProcessTimedOutError:
        # Not swallowed: a timeout is a result. It is logged here and returned as
        # ``timed_out``, which grading records as ``grader_timeout`` on each instance.
        _logger.warning("harness run %s timed out after %ss", run_id, overall_timeout_s)
        return HarnessRun(None, True, time.monotonic() - started, "")
    tail = result.stderr.strip()[-STDERR_TAIL_CHARS:]
    if result.returncode != 0:
        _logger.warning("harness run %s exited %s: %s", run_id, result.returncode, tail)
    return HarnessRun(result.returncode, False, time.monotonic() - started, tail)


# --------------------------------------------------------------------------- reports


class InstanceVerdict(StrEnum):
    """What the harness found for one instance."""

    RESOLVED = "resolved"
    UNRESOLVED = "unresolved"
    NOT_APPLIED = "not_applied"
    TIMED_OUT = "timed_out"
    #: The patch applied but no test output could be read, or the report names an infra fault.
    NO_TEST_RESULT = "no_test_result"


@dataclass(frozen=True)
class InstanceReport:
    verdict: InstanceVerdict
    #: Present for ``resolved`` and ``unresolved`` only.
    fail_to_pass: PassCount | None
    pass_to_pass: PassCount | None
    detail: str


def read_reports(
    log_dir: Path, run_id: str, instance_ids: Sequence[str]
) -> dict[str, InstanceReport | None]:
    """Each instance's result, or ``None`` when the harness left nothing readable for it."""
    return {
        instance: _read_instance(
            log_dir / RUN_LOG_ROOT / run_id / PREDICTION_MODEL_NAME / instance, instance
        )
        for instance in instance_ids
    }


def _read_instance(instance_dir: Path, instance: str) -> InstanceReport | None:
    report_path = instance_dir / REPORT_FILE
    if report_path.is_file():
        return _parse_report(report_path, instance)
    log_path = instance_dir / INSTANCE_LOG_FILE
    if not log_path.is_file():
        return None
    log = log_path.read_text(encoding="utf-8", errors="replace")
    if APPLY_FAILED_MARKER in log:
        return InstanceReport(InstanceVerdict.NOT_APPLIED, None, None, "patch did not apply")
    if TIMED_OUT_MARKER in log:
        return InstanceReport(InstanceVerdict.TIMED_OUT, None, None, "tests timed out")
    return None


def _parse_report(path: Path, instance: str) -> InstanceReport | None:
    try:
        entry = json.loads(path.read_text(encoding="utf-8"))[instance]
        resolved = entry[REPORT_RESOLVED]
        if not isinstance(resolved, bool):
            raise TypeError(f"{REPORT_RESOLVED} is not a boolean")
        status = entry.get(REPORT_TESTS_STATUS)
        if status is None:
            reason = entry.get(REPORT_INFRA_REASON) or "no parseable test output"
            return InstanceReport(InstanceVerdict.NO_TEST_RESULT, None, None, str(reason))
        failing, passing = _count(status[STATUS_FAIL_TO_PASS]), _count(status[STATUS_PASS_TO_PASS])
    except (OSError, ValueError, KeyError, TypeError) as exc:
        # Not swallowed: an unreadable report is a result. It is logged here and returned as
        # ``None``, which grading records as ``grader_infra_failure``.
        _logger.warning("harness report %s is unreadable: %s", path, exc)
        return None
    verdict = InstanceVerdict.RESOLVED if resolved else InstanceVerdict.UNRESOLVED
    return InstanceReport(verdict, failing, passing, "")


def _count(listing: Mapping[str, Sequence[str]]) -> PassCount:
    passed = len(listing[STATUS_SUCCESS])
    return PassCount(passed=passed, total=passed + len(listing[STATUS_FAILURE]))


# --------------------------------------------------------- container introspection


def editable_distributions_command() -> str:
    """Shell text run in the container, after the activation, listing editable installs."""
    return "python -m pip list --editable --format=json"


def parse_editable_distributions(stdout: str, workdir: str) -> list[str]:
    """Names of the distributions installed editable from *workdir*, in listed order."""
    start = stdout.find("[")
    if start < 0:
        raise PublicHarnessError(f"pip printed no distribution list: {stdout.strip()[-200:]!r}")
    try:
        listing, _ = json.JSONDecoder().raw_decode(stdout[start:])
        return [
            str(item["name"])
            for item in listing
            if str(item.get("editable_project_location", "")).rstrip("/") == workdir.rstrip("/")
        ]
    except (ValueError, TypeError, AttributeError) as exc:
        raise PublicHarnessError(f"pip's distribution list is malformed: {exc}") from exc


# -------------------------------------------------------------------------- preflight


def preflight(runner: ProcessRunner) -> None:
    """Refuse, naming what is missing, when Docker is unreachable or ``uv`` is not installed."""
    try:
        docker = runner.run(_DOCKER_INFO, cwd=None, timeout=PREFLIGHT_TIMEOUT_S)
    except (ProcessNotFoundError, ProcessTimedOutError) as exc:
        raise BenchmarkRefusal(f"Docker is not usable: {exc}") from exc
    if docker.returncode != 0:
        raise BenchmarkRefusal(
            f"Docker is not running or not reachable (docker info exited {docker.returncode})"
        )
    try:
        runner.run((_UV, "--version"), cwd=None, timeout=PREFLIGHT_TIMEOUT_S)
    except (ProcessNotFoundError, ProcessTimedOutError) as exc:
        raise BenchmarkRefusal(
            f"uv is not usable: {exc}; the SWE-bench harness runs through uv"
        ) from exc
