"""The real collaborators of ``sq benchmark run`` (slice 424 Task 32).

Everything a replay needs that is not a decision of the command: the sandbox factory, 422's
qualification deps for re-qualifying a case, the leak-rule source and the installed ``sq``.
A missing input refuses naming it; nothing here has a default.
"""

from __future__ import annotations

import os
import shutil
from collections.abc import Callable, Sequence
from datetime import UTC, datetime
from functools import partial
from pathlib import Path
from tempfile import TemporaryDirectory

from squadron.benchmark import public_harness
from squadron.benchmark.auth_check import (
    AuthAnswer,
    ProbeStartError,
    UnresolvedProfileError,
    run_auth_check,
)
from squadron.benchmark.bench_configs import aliases_without_cost, producer_config_ref
from squadron.benchmark.bench_plan import BenchmarkRefusal
from squadron.benchmark.bench_runner import ReplayFunction
from squadron.benchmark.case_repos import CaseRepos
from squadron.benchmark.case_runners import case_runner_for, register_case_runner
from squadron.benchmark.container_sandbox import ContainerSandbox
from squadron.benchmark.fix_case_candidate import candidate_from_case
from squadron.benchmark.fix_case_runner import FixCaseRunner
from squadron.benchmark.leak_rule_source import LeakRuleSource, installed_package_location, uv_cache_dir
from squadron.benchmark.public_runner import PublicCaseRunner
from squadron.benchmark.public_runner_wiring import PublicSandboxes, register_public_runner
from squadron.benchmark.python_fairness import PythonFixCaseAdapter
from squadron.benchmark.qualify_sandbox import qualify_in_sandbox
from squadron.benchmark.qualify_types import QualifyDeps
from squadron.benchmark.registry import adapter_for
from squadron.benchmark.replay_deps import ReplayOneDeps
from squadron.benchmark.replay_one import replay_one
from squadron.benchmark.replay_review_loop import LoopReviewer
from squadron.benchmark.run_services import KeptSandbox, ReplayContext, RunServices
from squadron.benchmark.sandbox import (
    BenchmarkSandbox,
    benchmark_root,
    generate_sandbox_id,
    sweep_benchmark_orphans,
)
from squadron.benchmark.scrubbed_env import MissingHarnessHomeError, MissingHarnessToolError
from squadron.benchmark.slice_runner import SliceCaseRunner
from squadron.benchmark.slice_runner_wiring import register_slice_runner
from squadron.benchmark.transcripts import transcript_source_for
from squadron.codehost.git_refs import GIT_QUERY_TIMEOUT_SECONDS
from squadron.codehost.github_cli import build_github_host
from squadron.codehost.protocol import CodeHost
from squadron.config.keys import (
    BENCHMARK_AUTH_PROBE_TIMEOUT_KEY,
    BENCHMARK_INSTALL_TIMEOUT_KEY,
    BENCHMARK_QUALIFICATION_REPEATS_KEY,
    BENCHMARK_SUITE_TIMEOUT_KEY,
)
from squadron.config.manager import get_config, get_positive_int_config
from squadron.core.process_runner import ProcessRunner, SubprocessRunner
from squadron.metrology.benchmark_models import BenchmarkCase, CaseKind
from squadron.metrology.benchmark_store import BenchmarkRecordStore
from squadron.metrology.identity import derive_project_id
from squadron.metrology.public_case_store import PublicCaseRecordStore
from squadron.metrology.snapshot_models import SourceLanguage
from squadron.metrology.store import MetrologyStore, resolve_store_dir
from squadron.pipeline.state import StateManager
from squadron.providers.base import ProfileName
from squadron.replay.runner import run_sq_subprocess

SQ_COMMAND = "sq"
#: Cases record no language yet, and Python is the only language with a benchmark adapter.
CASE_LANGUAGE = SourceLanguage.PYTHON


def resolve_sq_path() -> str:
    """The installed ``sq``, absolute: the scrubbed ``PATH`` cannot reach it."""
    found = shutil.which(SQ_COMMAND)
    if found is None:
        raise BenchmarkRefusal(f"{SQ_COMMAND} is not on PATH; the producer runs it by absolute path")
    return str(Path(found).resolve())


def _positive_int(key: str, command_dir: Path) -> int:
    try:
        return get_positive_int_config(key, cwd=str(command_dir))
    except ValueError as exc:
        raise BenchmarkRefusal(str(exc)) from exc


def _auth_check(
    aliases: Sequence[str], runner: ProcessRunner, sq_path: str, command_dir: Path
) -> dict[ProfileName, AuthAnswer]:
    timeout_s = _positive_int(BENCHMARK_AUTH_PROBE_TIMEOUT_KEY, command_dir)
    try:
        with TemporaryDirectory(prefix="sq-benchmark-auth-") as root:
            rows = run_auth_check(aliases, runner, Path(root), dict(os.environ), sq_path, timeout_s)
    except (
        UnresolvedProfileError,
        ProbeStartError,
        MissingHarnessToolError,
        MissingHarnessHomeError,
    ) as exc:
        raise BenchmarkRefusal(str(exc)) from exc
    return {row.profile: row.answer for row in rows}


class _Sandboxes:
    """Builds sandboxes at a commit and remembers them, so the run can say which survive."""

    def __init__(
        self,
        repos: CaseRepos,
        runner: ProcessRunner,
        install_timeout_s: int,
        suite_timeout_s: int,
        public: PublicSandboxes,
    ) -> None:
        self._repos, self._runner = repos, runner
        self._public = public
        self._install_timeout_s, self._suite_timeout_s = install_timeout_s, suite_timeout_s
        self._created: list[BenchmarkSandbox] = []

    def at(self, start_sha: str, repo_root: Path) -> BenchmarkSandbox:
        sandbox = BenchmarkSandbox(
            start_sha=start_sha,
            sandbox_id=generate_sandbox_id(),
            repo_root=repo_root,
            runner=self._runner,
            adapter=adapter_for(CASE_LANGUAGE),
            harness_env=dict(os.environ),
            install_timeout_s=self._install_timeout_s,
            suite_timeout_s=self._suite_timeout_s,
        )
        self._created.append(sandbox)
        return sandbox

    def for_case(self, case: BenchmarkCase) -> BenchmarkSandbox | ContainerSandbox:
        """The sandbox *case* replays in: a container for a public case, else a tree at its start."""
        if case.kind is CaseKind.PUBLIC:
            return self._public.for_case(case)
        return self.at(case.start_sha, self._repos.checkout_for(case))

    def kept(self) -> list[KeptSandbox]:
        own = [
            KeptSandbox(tree=s.tree, home=s.home, output_dir=s.output_dir)
            for s in self._created
            if s.tree.exists()
        ]
        return [*own, *self._public.kept()]


def _real_home() -> Path:
    home = os.environ.get("HOME")
    if not home:
        raise BenchmarkRefusal("HOME is not set; the leak scan needs the real home directory")
    return Path(home)


def _register_fix_runner(
    *,
    sq_path: str,
    repo_root: Path,
    runner: ProcessRunner,
    host: CodeHost,
    store: BenchmarkRecordStore,
    sandboxes: _Sandboxes,
) -> None:
    """Register the runner of fix cases, with 422's qualification deps for re-qualifying."""
    qualify_deps = QualifyDeps(
        repo_root=repo_root,
        project_id=derive_project_id(str(repo_root)),
        host=host,
        store=store,
        runner=runner,
        adapter=PythonFixCaseAdapter(),
        sandbox_stages=qualify_in_sandbox,
        sandbox_factory=lambda sha: sandboxes.at(sha, repo_root),
        suite_runner=adapter_for(CASE_LANGUAGE),
        repeats=_positive_int(BENCHMARK_QUALIFICATION_REPEATS_KEY, repo_root),
        git_timeout_seconds=GIT_QUERY_TIMEOUT_SECONDS,
    )
    register_case_runner(
        CaseKind.FIX,
        FixCaseRunner(
            sq_path=sq_path,
            invoker=run_sq_subprocess,
            qualify_deps=qualify_deps,
            candidate_for=lambda case: candidate_from_case(
                case, runner, repo_root, GIT_QUERY_TIMEOUT_SECONDS
            ),
        ),
    )


def _replay_function_factory(
    *,
    runner: ProcessRunner,
    store: BenchmarkRecordStore,
    sandboxes: _Sandboxes,
    leak_rules: LeakRuleSource,
) -> Callable[[ReplayContext], ReplayFunction]:
    def replay_function(context: ReplayContext) -> ReplayFunction:
        deps = ReplayOneDeps(
            benchmark_id=context.benchmark_id,
            case_set=context.case_set,
            case_set_version=context.case_set_version,
            caps=context.caps,
            keep=context.keep,
            git_timeout_s=GIT_QUERY_TIMEOUT_SECONDS,
            sandbox_factory=sandboxes.for_case,
            runners=case_runner_for,
            store=store,
            state_reader_for=lambda runs_dir: StateManager(runs_dir=runs_dir),
            transcript_sources=transcript_source_for,
            leak_rules_for=leak_rules.rules_for,
            config_ref_for=lambda config: producer_config_ref(config.alias),
            process_runner=runner,
            clock=lambda: datetime.now(UTC),
        )
        return lambda case, config, sample, arm: replay_one(case, config, sample, arm, deps)

    return replay_function


def _loop_reviewer_for(
    slice_runner: SliceCaseRunner, public_runner: PublicCaseRunner
) -> Callable[[CaseKind], LoopReviewer]:
    """Each loop-capable kind's reviewer resolver; any other kind has no review loop."""

    def resolve(kind: CaseKind) -> LoopReviewer:
        if kind is CaseKind.SLICE:
            return slice_runner.loop_reviewer()
        if kind is CaseKind.PUBLIC:
            return public_runner.loop_reviewer()
        raise ValueError(f"case kind '{kind.value}' has no review loop")

    return resolve


def build_production_services(command_dir: Path, repos: CaseRepos) -> RunServices:
    """The real collaborators for a benchmark run started in *command_dir*.

    The store and the benchmark settings come from *command_dir*; each case's checkout comes
    from *repos* (slice 428 D12).
    """
    runner = SubprocessRunner()
    store = BenchmarkRecordStore(MetrologyStore(store_dir=resolve_store_dir(cwd=str(command_dir))))
    public_store = PublicCaseRecordStore(store)
    sq_path = resolve_sq_path()
    host = build_github_host(runner)
    install_s = _positive_int(BENCHMARK_INSTALL_TIMEOUT_KEY, command_dir)
    suite_s = _positive_int(BENCHMARK_SUITE_TIMEOUT_KEY, command_dir)
    sandboxes = _Sandboxes(
        repos,
        runner,
        install_s,
        suite_s,
        PublicSandboxes(
            runner=runner, store=public_store, install_timeout_s=install_s, suite_timeout_s=suite_s
        ),
    )
    leak_rules = LeakRuleSource(
        runner=runner,
        repos=repos,
        host=host,
        public_store=public_store,
        real_home=_real_home(),
        install_location=installed_package_location(),
        uv_cache=uv_cache_dir(runner),
        timeout_s=GIT_QUERY_TIMEOUT_SECONDS,
    )
    # The fix runner (removed with fix cases) is built from the first checkout.
    first = repos.first_checkout
    _register_fix_runner(
        sq_path=sq_path, repo_root=first, runner=runner, host=host, store=store, sandboxes=sandboxes
    )
    slice_runner = register_slice_runner(sq_path=sq_path, runner=runner)
    public_runner = register_public_runner(sq_path=sq_path)
    return RunServices(
        command_dir=command_dir,
        store=store,
        process_runner=runner,
        lock_root=benchmark_root(),
        sweep=sweep_benchmark_orphans,
        container_sweep=partial(sweep_benchmark_orphans, containers=True),
        preflight_public=partial(public_harness.preflight, runner),
        clock=lambda: datetime.now(UTC),
        runners=case_runner_for,
        transcript_sources=transcript_source_for,
        read_config=lambda key: get_config(key, cwd=str(command_dir)),
        auth_check=lambda aliases: _auth_check(aliases, runner, sq_path, command_dir),
        unpriced_aliases=aliases_without_cost,
        replay_function=_replay_function_factory(
            runner=runner, store=store, sandboxes=sandboxes, leak_rules=leak_rules
        ),
        check_public_facts=leak_rules.check_public_facts,
        loop_reviewer=_loop_reviewer_for(slice_runner, public_runner),
        kept_sandboxes=sandboxes.kept,
    )
