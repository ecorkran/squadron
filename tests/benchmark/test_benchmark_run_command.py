"""``sq benchmark run``: options, refusals, output and exit codes (slice 424 Tasks 32-33).

The command runs against doubles through its one seam (``make_run_command``), so no model,
sandbox or network is involved. Aliases are the real built-in ones.
"""

from __future__ import annotations

import subprocess
from collections.abc import Callable, Sequence
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import pytest
import typer
from typer.testing import CliRunner

import squadron
from squadron.benchmark import public_run_checks as run_checks
from squadron.benchmark.auth_check import AuthAnswer
from squadron.benchmark.bench_configs import bench_config, producer_config_ref
from squadron.benchmark.bench_plan import (
    BenchConfig,
    BenchmarkRefusal,
    PlannedReplay,
    benchmark_id,
    config_key,
    replay_record_id,
)
from squadron.benchmark.bench_runner import EXIT_PARTIAL
from squadron.benchmark.build_errors import BuildHalted
from squadron.benchmark.case_repos import CaseRepos
from squadron.benchmark.public_import import build_public_case, row_digest
from squadron.benchmark.public_runner import FIX_REVIEWED_PIPELINE
from squadron.benchmark.replay_deps import ReplayStoreError
from squadron.benchmark.replay_review_loop import LoopReviewer
from squadron.benchmark.run_services import KeptSandbox, ReplayContext, RunServices
from squadron.benchmark.scrubbed_env import MissingCredentialError, MissingHarnessHomeError
from squadron.cli.commands import benchmark_run as run_module
from squadron.cli.commands.benchmark_run import make_run_command
from squadron.cli.commands.benchmark_run_report import ReplayReporter
from squadron.config.keys import BENCHMARK_PLANNED_SAMPLES_KEY, COST_CAP_KEY
from squadron.core.process_runner import SubprocessRunner
from squadron.metrology.benchmark_models import CaseKind
from squadron.metrology.benchmark_replay_enums import (
    AbsenceClass,
    LeakVerdict,
    ProducerOutcome,
    ReplayArm,
)
from squadron.metrology.benchmark_replay_models import (
    ImplementationReplay,
    LeakScanResult,
    ReviewLoopOutcome,
)
from squadron.metrology.benchmark_store import BenchmarkRecordStore
from squadron.metrology.store import MetrologyStore
from squadron.providers.base import ProfileName
from squadron.review.models import Verdict
from tests.benchmark.public_support import public_row
from tests.benchmark.runner_support import fix_case
from tests.metrology.test_benchmark_replay_models import _replay as make_replay

NOW = datetime(2026, 11, 14, 12, tzinfo=UTC)
PLAIN_SWEEP = "plain"
CONTAINER_SWEEP = "container"
TRANSCRIPT_PROFILES = {ProfileName.SDK, ProfileName.OPENAI_OAUTH}
CLEAN_LEAK = LeakScanResult(
    verdict=LeakVerdict.NO_LEAK_DETECTED, rules_version=1, tool_calls_seen=3, hits=(), detail=""
)


class _KindRunner:
    """A runner double for planning: it only declares its arms."""

    arms = (ReplayArm.PRODUCER_ONLY,)


class Harness:
    """Fake services over a real record store, with an ordered event log."""

    def __init__(self, tmp_path: Path) -> None:
        self.events: list[str] = []
        self.store = BenchmarkRecordStore(MetrologyStore(store_dir=tmp_path / "store"))
        cases = [fix_case(task=f"issue {n}") for n in range(2)]
        for case in cases:
            self.store.write_case(case)
        self.case_ids = [case.case_id for case in cases]
        self.store.write_case_set("fixes", self.case_ids)
        self.config: dict[str, object] = {COST_CAP_KEY: 2.0, BENCHMARK_PLANNED_SAMPLES_KEY: 1}
        self.unpriced: set[str] = set()
        self.cost: float | None = 0.5
        self.outcome = ProducerOutcome.COMMITTED
        self.failure_detail: str | None = None
        self.absence = AbsenceClass.CONFIG
        self.store_failure = False
        self.replay_failure: Exception | None = None
        self.kept: list[KeptSandbox] = []
        self.public_facts_refusal: BenchmarkRefusal | None = None
        self.preflight_refusal: BenchmarkRefusal | None = None
        self.sweeps: list[str] = []
        self.reviewer = LoopReviewer("haiku-line-pass", "claude-haiku-5-5", False)
        self.contexts: list[ReplayContext] = []
        self.auth_requests: list[list[str]] = []
        self.lock_root = tmp_path / "locks"
        self.repos: CaseRepos | None = None
        self.checkout_projects: dict[Path, str] = {}
        self.repo = tmp_path / "repo"
        self.repo.mkdir()
        subprocess.run(["git", "init", "-q", str(self.repo)], check=True)

    def replay_function(
        self, context: ReplayContext
    ) -> Callable[[Any, BenchConfig, int, ReplayArm], Any]:
        self.contexts.append(context)

        def replay(case: Any, config: BenchConfig, sample: int, arm: ReplayArm) -> ImplementationReplay:
            self.events.append(f"replay:{config.alias}:{sample}")
            if self.store_failure:
                raise ReplayStoreError("cannot store the diff")
            if self.replay_failure is not None:
                raise self.replay_failure
            record_id = replay_record_id(
                context.benchmark_id, case.case_id, config_key(config), sample, ReplayArm.PRODUCER_ONLY
            )
            committed = self.outcome is ProducerOutcome.COMMITTED
            record = make_replay().model_copy(
                update={
                    "benchmark_id": context.benchmark_id,
                    "case_id": case.case_id,
                    "sample": sample,
                    "run_id": record_id,
                    "outcome": self.outcome,
                    "absence": None if committed else self.absence,
                    "failure_detail": self.failure_detail,
                    "leak": CLEAN_LEAK,
                    "cost_usd": self.cost,
                    "config": producer_config_ref(config.alias),
                    "squadron_version": squadron.__version__,
                }
            )
            self.store.write_replay(record_id, record)
            return record

        return replay

    def preflight_public(self) -> None:
        self.events.append("preflight")
        if self.preflight_refusal is not None:
            raise self.preflight_refusal

    def check_public_facts(self, case: Any) -> None:
        self.events.append(f"facts:{case.kind.value}")
        if self.public_facts_refusal is not None:
            raise self.public_facts_refusal

    def auth_check(self, aliases: Sequence[str]) -> dict[ProfileName, AuthAnswer]:
        self.auth_requests.append(list(aliases))
        return {profile: AuthAnswer.YES for profile in TRANSCRIPT_PROFILES}

    def services(self, command_dir: Path, repos: CaseRepos) -> RunServices:
        self.repos = repos
        return RunServices(
            command_dir=command_dir,
            store=self.store,
            process_runner=SubprocessRunner(),
            lock_root=self.lock_root,
            sweep=lambda runner, root: self.sweeps.append(PLAIN_SWEEP),
            container_sweep=lambda runner, root: self.sweeps.append(CONTAINER_SWEEP),
            preflight_public=self.preflight_public,
            clock=lambda: NOW,
            runners=lambda kind: _KindRunner(),  # type: ignore[arg-type,return-value]
            transcript_sources=lambda profile: object() if profile in TRANSCRIPT_PROFILES else None,  # type: ignore[arg-type,return-value]
            read_config=self.config.get,
            auth_check=self.auth_check,
            unpriced_aliases=lambda aliases: frozenset(a for a in aliases if a in self.unpriced),
            replay_function=self.replay_function,
            check_public_facts=self.check_public_facts,
            loop_reviewer=lambda kind: self.reviewer,
            kept_sandboxes=lambda: list(self.kept),
        )

    def invoke(self, *args: str, repos: Sequence[Path] | None = None) -> Any:
        app = typer.Typer()
        app.command("run")(make_run_command(self.services, project_id_of=self.project_of))
        app.callback()(lambda: None)
        flags = [flag for path in (repos or [self.repo]) for flag in ("--repo", str(path))]
        return CliRunner().invoke(app, ["run", "--set", "fixes", *flags, *args])

    def project_of(self, path: Path) -> str:
        """The project id of a checkout: every checkout is the fixture cases' project, unless told."""
        return self.checkout_projects.get(path, PROJECT_OF_CASES)


@pytest.fixture
def harness(tmp_path: Path) -> Harness:
    return Harness(tmp_path)


#: The project every fixture case belongs to; the checkout's project id is stubbed to match.
PROJECT_OF_CASES = "proj"
CAPS = ["--max-cost", "10", "--max-cost-per-replay", "2"]


def write_public_set(harness: Harness) -> None:
    row = public_row()
    public = build_public_case(row, row_digest(row), "rev-1", NOW)
    harness.store.write_case(public)
    harness.store.write_case_set("pub", [public.case_id])


class TestPublicSets:
    def test_a_public_set_runs_the_container_sweep(self, harness: Harness) -> None:
        write_public_set(harness)
        result = harness.invoke("--model", "opus", *CAPS, "--set", "pub")
        assert result.exit_code == 0, result.output
        assert harness.sweeps == [CONTAINER_SWEEP]
        assert harness.events[:2] == ["preflight", "facts:public"]

    def test_a_fix_set_runs_the_plain_sweep_and_no_public_check(self, harness: Harness) -> None:
        result = harness.invoke("--model", "opus", *CAPS)
        assert result.exit_code == 0, result.output
        assert harness.sweeps == [PLAIN_SWEEP]
        assert "preflight" not in harness.events
        assert not any(event.startswith("facts:") for event in harness.events)

    def test_docker_not_running_refuses_before_any_dispatch(self, harness: Harness) -> None:
        write_public_set(harness)
        harness.preflight_refusal = BenchmarkRefusal("Docker is not running or not reachable")
        result = harness.invoke("--model", "opus", *CAPS, "--set", "pub")
        assert result.exit_code == 1
        assert "Docker is not running" in result.output and "bound:" not in result.output
        assert harness.events == ["preflight"] and harness.sweeps == []


class TestCheckoutMap:
    def test_a_repo_given_twice_for_one_project_is_refused_naming_it(
        self, harness: Harness, tmp_path: Path
    ) -> None:
        second = tmp_path / "second"
        second.mkdir()
        subprocess.run(["git", "init", "-q", str(second)], check=True)
        result = harness.invoke("--model", "opus", *CAPS, repos=[harness.repo, second])
        assert result.exit_code == 1
        assert PROJECT_OF_CASES in result.output and "--repo" in result.output
        assert harness.events == [] and harness.contexts == [] and "bound:" not in result.output

    def test_a_case_whose_project_no_repo_matches_is_refused_before_any_dispatch(
        self, harness: Harness
    ) -> None:
        harness.checkout_projects[harness.repo.resolve()] = "somewhere-else"
        result = harness.invoke("--model", "opus", *CAPS)
        assert result.exit_code == 1
        assert PROJECT_OF_CASES in result.output and "--repo" in result.output
        assert harness.events == [] and harness.sweeps == []
        assert harness.contexts == [] and "bound:" not in result.output

    def test_the_order_of_repo_does_not_change_the_checkout_a_case_gets(
        self, harness: Harness, tmp_path: Path
    ) -> None:
        other = tmp_path / "other"
        other.mkdir()
        subprocess.run(["git", "init", "-q", str(other)], check=True)
        harness.checkout_projects[other.resolve()] = "another-project"
        cases = [case for case_id in harness.case_ids if (case := harness.store.get_case(case_id))]
        assert len(cases) == len(harness.case_ids)
        for order in ([harness.repo, other], [other, harness.repo]):
            result = harness.invoke("--model", "opus", *CAPS, repos=order)
            assert result.exit_code == 0, result.output
            assert harness.repos is not None
            checkouts = [harness.repos.checkout_for(case) for case in cases]
            assert checkouts == [harness.repo.resolve()] * len(cases)


class TestRefusals:
    def test_a_public_case_with_a_missing_leak_fact_is_refused_before_the_bound(
        self, harness: Harness
    ) -> None:
        row = public_row()
        public = build_public_case(row, row_digest(row), "rev-1", NOW)
        harness.store.write_case(public)
        harness.store.write_case_set("pub", [public.case_id])
        harness.public_facts_refusal = BenchmarkRefusal("public case has no qualification")
        result = harness.invoke("--model", "opus", *CAPS, "--set", "pub")
        assert result.exit_code == 1
        assert "no qualification" in result.output and "bound:" not in result.output
        assert harness.events == ["preflight", "facts:public"]

    def test_a_changed_loop_reviewer_is_refused_before_the_bound(
        self, harness: Harness, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        # The harness's cases are fix cases (removed in Task 23); give them a loop pipeline.
        monkeypatch.setitem(run_checks.LOOP_PIPELINES, CaseKind.FIX, FIX_REVIEWED_PIPELINE)
        config = bench_config("opus")
        benchmark = benchmark_id("fixes", 1, [config_key(config)], 1)
        record_id = replay_record_id(
            benchmark, harness.case_ids[0], config_key(config), 0, ReplayArm.REVIEW_LOOP
        )
        recorded = make_replay().model_copy(
            update={
                "benchmark_id": benchmark,
                "case_id": harness.case_ids[0],
                "run_id": record_id,
                "arm": ReplayArm.REVIEW_LOOP,
                "config": producer_config_ref("opus"),
                "squadron_version": squadron.__version__,
                "review_loop": ReviewLoopOutcome(
                    reviewer_alias="old-reviewer",
                    reviewer_model="old-model",
                    effort_sent=None,
                    max_revisions=2,
                    reviews_run=1,
                    revisions_run=0,
                    final_verdict=Verdict.PASS,
                    review_cost_usd=None,
                ),
            }
        )
        harness.store.write_replay(record_id, recorded)
        result = harness.invoke("--model", "opus", *CAPS)
        assert result.exit_code == 1
        assert "old-reviewer" in result.output and "haiku-line-pass" in result.output
        assert "bound:" not in result.output and harness.events == []

    def test_a_resumed_run_after_max_output_tokens_changed_is_refused_before_any_dispatch(
        self, harness: Harness, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        assert harness.invoke("--model", "opus", *CAPS).exit_code == 0
        harness.events.clear()
        stored = producer_config_ref("opus")
        changed = stored.model_copy(update={"max_output_tokens": 12345})
        monkeypatch.setattr(run_module, "producer_config_ref", lambda alias: changed)

        result = harness.invoke("--model", "opus", *CAPS)

        assert result.exit_code == 1
        assert "max_output_tokens" in result.output and "12345" in result.output
        assert str(stored.max_output_tokens) in result.output
        assert "bound:" not in result.output and harness.events == []

    def test_a_resumed_run_after_tool_use_changed_is_refused_naming_it(
        self, harness: Harness, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        assert harness.invoke("--model", "opus", *CAPS).exit_code == 0
        stored = producer_config_ref("opus")
        changed = stored.model_copy(update={"tool_use": not stored.tool_use})
        monkeypatch.setattr(run_module, "producer_config_ref", lambda alias: changed)

        result = harness.invoke("--model", "opus", *CAPS)

        assert result.exit_code == 1 and "tool_use of 'opus'" in result.output

    def test_a_resumed_run_after_the_squadron_version_changed_is_refused(
        self, harness: Harness, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        assert harness.invoke("--model", "opus", *CAPS).exit_code == 0
        harness.events.clear()
        monkeypatch.setattr(squadron, "__version__", "99.0.0")

        result = harness.invoke("--model", "opus", *CAPS)

        assert result.exit_code == 1
        assert "squadron_version" in result.output and "99.0.0" in result.output
        assert harness.events == []

    def test_an_unchanged_setup_resumes_and_a_new_benchmark_is_never_compared(
        self, harness: Harness
    ) -> None:
        assert harness.invoke("--model", "opus", *CAPS).exit_code == 0
        again = harness.invoke("--model", "opus", *CAPS)
        assert again.exit_code == 0 and "pending 0 of 2" in again.output

    def test_retry_harness_after_an_environment_failure_runs_that_replay_again(
        self, harness: Harness
    ) -> None:
        harness.outcome = ProducerOutcome.ENVIRONMENT_FAILED
        harness.absence = AbsenceClass.HARNESS
        harness.invoke("--model", "opus", *CAPS)
        harness.events.clear()
        harness.outcome = ProducerOutcome.COMMITTED

        retried = harness.invoke("--model", "opus", "--retry-harness", *CAPS)

        assert retried.exit_code == 0
        assert harness.events == ["replay:opus:0", "replay:opus:0"]

    def test_missing_run_cap_exits_1_naming_the_flag(self, harness: Harness) -> None:
        result = harness.invoke("--model", "opus", "--max-cost-per-replay", "2")
        assert result.exit_code == 1
        assert "Error:" in result.output and "--max-cost" in result.output

    def test_no_per_replay_cap_names_both_sources(self, harness: Harness) -> None:
        harness.config.pop(COST_CAP_KEY)
        result = harness.invoke("--model", "opus", "--max-cost", "10")
        assert result.exit_code == 1
        assert "--max-cost-per-replay" in result.output and COST_CAP_KEY in result.output

    def test_an_alias_with_no_transcript_source_is_refused_before_any_auth_probe(
        self, harness: Harness
    ) -> None:
        result = harness.invoke("--model", "gpt54", *CAPS)
        assert result.exit_code == 1
        assert "no transcript source" in result.output
        assert harness.auth_requests == []
        assert harness.events == []

    def test_an_unknown_alias_is_refused_naming_it(self, harness: Harness) -> None:
        result = harness.invoke("--model", "no-such-alias", *CAPS)
        assert result.exit_code == 1
        assert "no-such-alias" in result.output

    def test_an_unknown_case_set_is_refused(self, harness: Harness) -> None:
        result = harness.invoke("--model", "opus", "--set-version", "9", *CAPS)
        assert result.exit_code == 1
        assert "fixes v9" in result.output

    def test_a_repeated_model_is_refused(self, harness: Harness) -> None:
        result = harness.invoke("--model", "opus", "--model", "opus", *CAPS)
        assert result.exit_code == 1
        assert "more than once" in result.output

    def test_a_refusal_prints_no_stack_trace(self, harness: Harness) -> None:
        result = harness.invoke("--model", "opus")
        assert "Traceback" not in result.output


class TestSamples:
    def pending(self, result: Any) -> str:
        return next(line for line in result.output.splitlines() if line.startswith("pending"))

    def test_absent_flag_uses_the_config_key(self, harness: Harness) -> None:
        harness.config[BENCHMARK_PLANNED_SAMPLES_KEY] = 3
        result = harness.invoke("--model", "opus", *CAPS)
        assert result.exit_code == 0, result.output
        assert self.pending(result).startswith("pending 6 of 6")

    def test_the_flag_wins_over_the_key(self, harness: Harness) -> None:
        harness.config[BENCHMARK_PLANNED_SAMPLES_KEY] = 3
        result = harness.invoke("--model", "opus", "--samples", "1", *CAPS)
        assert self.pending(result).startswith("pending 2 of 2")

    def test_neither_refuses_naming_both(self, harness: Harness) -> None:
        harness.config.pop(BENCHMARK_PLANNED_SAMPLES_KEY)
        result = harness.invoke("--model", "opus", *CAPS)
        assert result.exit_code == 1
        assert "--samples" in result.output and BENCHMARK_PLANNED_SAMPLES_KEY in result.output

    @pytest.mark.parametrize("value", ["0", "-2"])
    def test_a_non_positive_flag_refuses(self, harness: Harness, value: str) -> None:
        result = harness.invoke("--model", "opus", "--samples", value, *CAPS)
        assert result.exit_code == 1
        assert "--samples must be a positive integer" in result.output

    def test_a_non_positive_config_value_refuses_naming_the_key(self, harness: Harness) -> None:
        harness.config[BENCHMARK_PLANNED_SAMPLES_KEY] = 0
        result = harness.invoke("--model", "opus", *CAPS)
        assert result.exit_code == 1
        assert f"{BENCHMARK_PLANNED_SAMPLES_KEY} must be a positive integer" in result.output

    def test_a_second_model_doubles_the_plan(self, harness: Harness) -> None:
        result = harness.invoke("--model", "opus", "--model", "sol", *CAPS)
        assert self.pending(result).startswith("pending 4 of 4")


def test_help_lists_every_option() -> None:
    app = typer.Typer()
    app.command("run")(make_run_command(lambda root: pytest.fail("no services for --help")))
    app.callback()(lambda: None)
    # Read the options off the command: CI forces colour, which splits option names in
    # the rendered --help text.
    command = typer.main.get_command(app).commands["run"]  # type: ignore[attr-defined]
    options = {opt for param in command.params for opt in param.opts}
    assert options >= {
        "--set", "--set-version", "--model", "--samples", "--max-cost",
        "--max-cost-per-replay", "--case", "--sample", "--retry-harness", "--keep",
    }  # fmt: skip


class TestOutput:
    def test_the_bound_is_printed_before_the_first_replay(
        self, harness: Harness, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        real_format_bound = run_module.format_bound

        def logged(*args: Any, **kwargs: Any) -> str:
            harness.events.append("bound")
            return real_format_bound(*args, **kwargs)

        monkeypatch.setattr(run_module, "format_bound", logged)
        result = harness.invoke("--model", "opus", *CAPS)
        assert result.exit_code == 0
        assert harness.events == ["bound", "replay:opus:0", "replay:opus:0"]

    def test_a_full_run_exits_0_and_prints_lines_and_summary(self, harness: Harness) -> None:
        result = harness.invoke("--model", "opus", *CAPS)
        assert result.exit_code == 0, result.output
        lines = [line for line in result.output.splitlines() if line.startswith("implreplay-")]
        assert len(lines) == 2
        assert all(
            "committed" in line and "no_leak_detected" in line and "$0.5000" in line for line in lines
        )
        assert "benchmark bench-" in result.output and ": complete" in result.output
        assert "outcomes: committed 2" in result.output
        assert "leak: no_leak_detected 2" in result.output
        assert "spent: $1.0000 of run cap $10.00" in result.output

    def test_a_capped_run_exits_2(self, harness: Harness) -> None:
        result = harness.invoke("--model", "opus", "--max-cost", "0.4", "--max-cost-per-replay", "2")
        assert result.exit_code == 2
        assert ": partial" in result.output
        assert len(harness.events) == 1

    def test_a_store_failure_exits_1_and_leaves_the_run_running(self, harness: Harness) -> None:
        harness.store_failure = True
        result = harness.invoke("--model", "opus", *CAPS)
        assert result.exit_code == 1
        assert "Error: cannot store the diff" in result.output
        assert [run.status.value for run in harness.store.list_runs()] == ["running"]
        assert not list(harness.lock_root.glob("*.lock"))

    @pytest.mark.parametrize(
        "failure",
        [
            BuildHalted("git log could not run"),
            MissingCredentialError("OPENAI_API_KEY"),
            MissingHarnessHomeError(),
        ],
        ids=["build_halted", "missing_credential", "missing_harness_home"],
    )
    def test_a_replay_environment_failure_is_a_refusal_not_a_traceback(
        self, harness: Harness, failure: Exception
    ) -> None:
        harness.replay_failure = failure
        result = harness.invoke("--model", "opus", *CAPS)
        assert result.exit_code == 1
        assert f"Error: {failure}" in result.output
        assert "Traceback" not in result.output
        assert not list(harness.lock_root.glob("*.lock"))

    def test_keep_prints_the_paths_and_the_auth_copy_warning(
        self, harness: Harness, tmp_path: Path
    ) -> None:
        harness.kept = [KeptSandbox(tmp_path / "t", tmp_path / "t.home", tmp_path / "t.out")]
        result = harness.invoke("--model", "opus", "--keep", *CAPS)
        assert harness.contexts[0].keep is True
        assert f"tree: {tmp_path / 't'}" in result.output
        assert f"home: {tmp_path / 't.home'}" in result.output
        assert "copies of your auth files" in result.output

    def test_without_kept_sandboxes_no_warning_is_printed(self, harness: Harness) -> None:
        result = harness.invoke("--model", "opus", *CAPS)
        assert "auth files" not in result.output

    def test_no_run_state_prints_the_auth_check_reminder_once_per_profile(
        self, harness: Harness
    ) -> None:
        harness.outcome = ProducerOutcome.NO_RUN_STATE
        result = harness.invoke("--model", "opus", "--model", "sol", *CAPS)
        reminders = [line for line in result.output.splitlines() if "sq benchmark auth-check" in line]
        assert len(reminders) == 2
        assert {"sdk" in line or "openai-oauth" in line for line in reminders} == {True}

    def test_a_later_no_run_state_in_a_seen_profile_is_not_reminded_again(
        self, harness: Harness
    ) -> None:
        harness.outcome = ProducerOutcome.NO_RUN_STATE
        result = harness.invoke("--model", "opus", *CAPS)
        assert result.output.count("sq benchmark auth-check") == 1

    def test_a_no_run_state_after_a_committed_first_replay_still_gets_the_reminder(self) -> None:
        printed: list[str] = []
        reporter = ReplayReporter(printed.append)
        config = BenchConfig("opus", "claude-opus-5-5", "sdk", None)

        def planned(sample: int) -> PlannedReplay:
            return PlannedReplay(
                "case-x", sample, config, f"implreplay-{sample}", ReplayArm.PRODUCER_ONLY
            )

        committed = make_replay()
        silent = committed.model_copy(update={"outcome": ProducerOutcome.NO_RUN_STATE})
        for sample, result in enumerate([committed, silent, silent]):
            reporter(planned(sample), result)
        reminders = [line for line in printed if "sq benchmark auth-check" in line]
        assert len(reminders) == 1
        assert printed.index(reminders[0]) == 2  # right after the first no_run_state line

    @pytest.mark.parametrize("arm", list(ReplayArm))
    def test_each_replay_line_names_its_arm(self, arm: ReplayArm) -> None:
        printed: list[str] = []
        config = BenchConfig("opus", "claude-opus-5-5", "sdk", None)
        ReplayReporter(printed.append)(
            PlannedReplay("case-x", 0, config, "implreplay-0", arm), make_replay()
        )
        assert printed[0].split()[:2] == ["implreplay-0", arm.value]

    def test_unpriced_replays_are_counted_and_their_config_is_not_bounded(
        self, harness: Harness
    ) -> None:
        harness.unpriced = {"sol"}
        harness.cost = None
        result = harness.invoke("--model", "sol", *CAPS)
        assert "not bounded: sol (openai-oauth) — reports no cost" in result.output
        assert "(2 replays reported no cost)" in result.output
        assert "unpriced" in result.output

    def test_case_filter_limits_the_plan_without_changing_the_benchmark(self, harness: Harness) -> None:
        full = harness.invoke("--model", "opus", *CAPS)
        full_id = next(w for w in full.output.split() if w.startswith("bench-"))
        harness.events.clear()
        filtered = harness.invoke("--model", "opus", "--case", harness.case_ids[0], *CAPS)
        assert full_id in filtered.output
        assert "pending 0 of 1" in filtered.output
        assert harness.events == []

    def test_sample_filter_limits_the_plan_without_changing_the_benchmark(
        self, harness: Harness
    ) -> None:
        full = harness.invoke("--model", "opus", "--samples", "2", *CAPS)
        full_id = next(w for w in full.output.split() if w.startswith("bench-"))
        harness.events.clear()
        filtered = harness.invoke("--model", "opus", "--samples", "2", "--sample", "0", *CAPS)
        assert full_id in filtered.output
        assert "pending 0 of 2" in filtered.output
        assert harness.events == []

    def test_a_sample_outside_the_benchmark_is_refused(self, harness: Harness) -> None:
        result = harness.invoke("--model", "opus", "--samples", "2", "--sample", "2", *CAPS)
        assert result.exit_code == 1
        assert "--sample" in result.output

    def test_retry_harness_deletes_only_harness_records_and_runs_them_again(
        self, harness: Harness
    ) -> None:
        harness.outcome = ProducerOutcome.NO_RUN_STATE
        harness.absence = AbsenceClass.HARNESS
        harness.invoke("--model", "opus", *CAPS)
        harness.events.clear()
        plain = harness.invoke("--model", "opus", *CAPS)
        assert "pending 0 of 2" in plain.output and harness.events == []
        retried = harness.invoke("--model", "opus", "--retry-harness", *CAPS)
        assert "deleted 2 harness-absent replay records" in retried.output
        assert "pending 2 of 2" in retried.output
        assert harness.events == ["replay:opus:0", "replay:opus:0"]

    def test_a_usage_limit_stops_the_run_naming_the_replay_and_the_reset_time(
        self, harness: Harness
    ) -> None:
        harness.outcome = ProducerOutcome.USAGE_LIMIT
        harness.absence = AbsenceClass.HARNESS
        harness.failure_detail = "usage limit reached; resets at 2027-01-15T08:00:00+00:00"

        result = harness.invoke("--model", "opus", *CAPS)

        assert result.exit_code == EXIT_PARTIAL
        assert harness.events == ["replay:opus:0"]  # no later replay was dispatched
        assert "implreplay-" in result.output
        assert "resets at 2027-01-15T08:00:00+00:00" in result.output
        assert "benchmark bench-" in result.output and ": partial" in result.output

        harness.events.clear()
        retried = harness.invoke("--model", "opus", "--retry-harness", *CAPS)
        assert "deleted 1 harness-absent replay records" in retried.output
        assert harness.events == ["replay:opus:0"]

    def test_retry_harness_leaves_config_absences_alone(self, harness: Harness) -> None:
        harness.outcome = ProducerOutcome.NO_COMMIT
        harness.invoke("--model", "opus", *CAPS)
        harness.events.clear()
        retried = harness.invoke("--model", "opus", "--retry-harness", *CAPS)
        assert "deleted 0 harness-absent replay records" in retried.output
        assert harness.events == []
