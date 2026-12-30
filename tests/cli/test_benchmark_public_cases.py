"""``sq benchmark public-cases`` (slice 429 Task 22): output, refusals and production wiring.

The commands run through their one seam, a services factory of doubles from
``public_import_support``, so no image is pulled and no harness runs.
"""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import replace
from pathlib import Path
from typing import Any

import pytest
import typer
from typer.testing import CliRunner

from squadron.benchmark import public_harness
from squadron.benchmark.public_harness import ExportedRows, PublicHarnessError
from squadron.cli.commands import benchmark_public_cases as cli_module
from squadron.cli.commands.benchmark_public_cases import (
    PublicCasesServices,
    make_import_command,
    make_show_command,
)
from squadron.core.process_runner import ProcessNotFoundError, ProcessResult, ProcessRunner
from tests.benchmark.public_import_support import (
    REVISION,
    UNRESOLVED,
    Env,
    make_env,
    rows,
)
from tests.benchmark.public_support import public_row

runner = CliRunner()


class PreflightRunner:
    """Answers ``docker info`` and ``uv --version``; everything else goes to *inner*."""

    def __init__(
        self, inner: ProcessRunner, docker: ProcessResult | Exception, uv: ProcessResult | Exception
    ) -> None:
        self._inner = inner
        self._answers = {("docker", "info"): docker, ("uv", "--version"): uv}

    def run(self, argv: Sequence[str], **kwargs: Any) -> ProcessResult:
        answer = self._answers.get(tuple(argv))
        if answer is None:
            return self._inner.run(argv, **kwargs)
        if isinstance(answer, Exception):
            raise answer
        return answer


OK = ProcessResult(("x",), 0, "", "")
DOCKER_DOWN = ProcessResult(("docker", "info"), 1, "", "Cannot connect to the Docker daemon")


@pytest.fixture
def env(tmp_path: Path) -> Env:
    made = make_env(tmp_path)
    made.export_result = ExportedRows(rows=tuple(rows(6)), dataset_revision=REVISION)
    return made


def invoke(
    env: Env,
    *args: str,
    docker: ProcessResult | Exception = OK,
    uv: ProcessResult | Exception = OK,
) -> Any:
    def factory(repo_root: Path) -> PublicCasesServices:
        deps = env.deps()
        deps = replace(deps, runner=PreflightRunner(deps.runner, docker, uv), report=typer.echo)
        return PublicCasesServices(deps=deps, store=env.store)

    app = typer.Typer()
    app.command("import")(make_import_command(factory))
    app.command("show")(make_show_command(factory))
    return runner.invoke(app, list(args))


class TestImport:
    def test_it_prints_the_bound_each_candidate_and_each_case_with_its_instance(self, env: Env) -> None:
        result = invoke(env, "import", "--set", "borrowed", "--count", "2", "--seed", "7")
        assert result.exit_code == 0, result.output
        lines = result.output.splitlines()
        assert "6 candidates" in lines[0] and "bound $0.00" in lines[0]
        written = env.records.get_case_set("borrowed")
        assert written is not None
        assert f"case set borrowed v{written.version}" in lines
        for case_id in written.case_ids:
            case = env.records.get_case(case_id)
            assert case is not None
            instance = next(line.split()[1] for line in lines if line.startswith(f"{case_id}  "))
            assert instance in case.provenance.source_ref

    def test_the_repo_option_is_repeatable(self, env: Env) -> None:
        env.export_result = ExportedRows(
            rows=(*rows(3), *rows(3, repo="p/q"), *rows(3, repo="a/b")), dataset_revision=REVISION
        )
        result = invoke(
            env, "import", "--set", "s", "--count", "1", "--seed", "1", "--repo", "p/q", "--repo", "a/b"
        )
        assert result.exit_code == 0, result.output
        assert "6 candidates" in result.output

    def test_docker_not_running_is_refused_before_any_pull(self, env: Env) -> None:
        result = invoke(env, "import", "--set", "s", "--count", "1", "--seed", "1", docker=DOCKER_DOWN)
        assert result.exit_code == 1
        assert "Docker" in result.output
        assert env.pulls() == []
        assert env.records.get_case_set("s") is None

    def test_a_missing_uv_is_refused(self, env: Env) -> None:
        result = invoke(
            env, "import", "--set", "s", "--count", "1", "--seed", "1", uv=ProcessNotFoundError("uv")
        )
        assert result.exit_code == 1
        assert "uv" in result.output
        assert env.pulls() == []

    def test_an_export_failure_is_an_error_naming_it(self, env: Env) -> None:
        env.export_result = PublicHarnessError("dataset export exited 1: no network")
        result = invoke(env, "import", "--set", "s", "--count", "1", "--seed", "1")
        assert result.exit_code == 1
        assert "dataset export exited 1" in result.output

    def test_running_out_of_candidates_exits_1_with_the_counts(self, env: Env) -> None:
        env.default_verdict = UNRESOLVED
        result = invoke(env, "import", "--set", "s", "--count", "1", "--seed", "1")
        assert result.exit_code == 1
        assert "only 0 of 1" in result.output and "gold_not_resolved: 6" in result.output
        assert env.records.get_case_set("s") is None

    def test_a_count_below_one_is_a_usage_error(self, env: Env) -> None:
        result = invoke(env, "import", "--set", "s", "--count", "0", "--seed", "1")
        assert result.exit_code == 2


class TestShow:
    def test_it_prints_every_field(self, env: Env) -> None:
        env.export_result = ExportedRows(rows=(public_row(),), dataset_revision=REVISION)
        invoke(env, "import", "--set", "s", "--count", "1", "--seed", "1")
        written = env.records.get_case_set("s")
        assert written is not None
        (case_id,) = written.case_ids
        row = public_row()
        output = invoke(env, "show", case_id).output
        for expected in (
            case_id,
            public_harness.instance_id(row),
            public_harness.repository(row),
            public_harness.base_commit(row),
            public_harness.image_reference(row),
            "distribution: sympy",
            f"dataset revision: {REVISION}",
            f"harness: {public_harness.PUBLIC_HARNESS_VERSION}",
            public_harness.issue_text(row).splitlines()[0],
            f"{public_harness.ROW_FAIL_TO_PASS} ({len(public_harness.fail_to_pass(row))}):",
            f"{public_harness.ROW_PASS_TO_PASS} ({len(public_harness.pass_to_pass(row))}):",
            public_harness.fail_to_pass(row)[0],
            public_harness.pass_to_pass(row)[0],
        ):
            assert expected in output, expected

    def test_an_unknown_case_id_is_refused(self, env: Env) -> None:
        result = invoke(env, "show", "case-0000000000000000")
        assert result.exit_code == 1
        assert "no case case-0000000000000000" in result.output

    def test_a_case_of_another_kind_is_refused(self, env: Env) -> None:
        from tests.metrology.test_benchmark_models import build

        stored = build()
        env.records.write_case(stored)
        result = invoke(env, "show", stored.case_id)
        assert result.exit_code == 1
        assert "not a public one" in result.output

    def test_a_missing_row_sidecar_is_refused_not_a_traceback(self, env: Env, tmp_path: Path) -> None:
        env.export_result = ExportedRows(rows=(public_row(),), dataset_revision=REVISION)
        invoke(env, "import", "--set", "s", "--count", "1", "--seed", "1")
        written = env.records.get_case_set("s")
        assert written is not None
        for sidecar in (tmp_path / "store").rglob("*public_rows*"):
            if sidecar.is_dir():
                for entry in sidecar.iterdir():
                    entry.unlink()
        result = invoke(env, "show", written.case_ids[0])
        assert result.exit_code == 1
        assert "public_rows sidecar" in result.output and "is missing" in result.output


class TestProduction:
    def test_the_production_services_use_the_container_sweep(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        monkeypatch.chdir(tmp_path)
        services = cli_module.build_public_cases_services(tmp_path)
        sweep = services.deps.sweep
        assert getattr(sweep, "keywords", None) == {"containers": True}
        assert services.deps.pull_timeout_s == 3600

    def test_the_group_is_registered_under_benchmark(self) -> None:
        from squadron.cli.app import app

        result = runner.invoke(app, ["benchmark", "public-cases", "--help"])
        assert result.exit_code == 0
        assert "import" in result.output and "show" in result.output
