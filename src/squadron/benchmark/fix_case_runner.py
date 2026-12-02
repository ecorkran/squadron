"""The fix case runner and the pipeline driver it shares with the public runner (slice 424 D5)."""

from __future__ import annotations

import hashlib
from collections.abc import Callable
from dataclasses import dataclass

from squadron.benchmark.bench_plan import BenchConfig, Caps
from squadron.benchmark.case_runners import (
    COMMIT_TO_CURRENT,
    COMMIT_TO_PARAM,
    FIX_PIPELINE,
    FIX_PRODUCER_STEP,
    ISSUE_FILE_NAME,
    ISSUE_FILE_PARAM,
    NO_PAUSE_HOOK,
    PRODUCER_BRANCH,
    PRODUCER_ONLY_FLAG,
    ProducerRun,
    ReplaySandbox,
    Requalification,
    SqInvoker,
    resume_argv,
)
from squadron.benchmark.fix_case_candidate import issue_number
from squadron.benchmark.fix_discovery import FixCandidate
from squadron.benchmark.qualify import qualification_for, qualify_candidate
from squadron.benchmark.qualify_types import QualifyDeps
from squadron.benchmark.replay_outcome import ProducerClassification, classify_producer_run
from squadron.core.process_runner import ProcessResult
from squadron.metrology.benchmark_environment import EnvironmentIdentity
from squadron.metrology.benchmark_models import (
    BenchmarkCase,
)
from squadron.metrology.benchmark_replay_enums import ReplayArm
from squadron.pipeline.state import RunState
from squadron.providers.base import ProfileName


@dataclass(frozen=True)
class FixPipelineDriver:
    """Runs, resumes and classifies a pipeline whose producer is the ``fix`` step.

    The fix runner and the public runner differ in the pipeline they name and whether the
    review loop is stripped, not in how a producer is started, so both hold one of these.
    """

    #: The absolute path of the installed ``sq``, resolved once at harness start because the
    #: scrubbed ``PATH`` cannot reach it.
    sq_path: str
    invoker: SqInvoker
    pipeline: str

    def run(
        self,
        number: int,
        case: BenchmarkCase,
        config: BenchConfig,
        sandbox: ReplaySandbox,
        caps: Caps,
        record_id: str,
        *,
        producer_only: bool,
    ) -> ProducerRun:
        env = self._env(config, sandbox)
        (sandbox.output_dir / ISSUE_FILE_NAME).write_bytes(case.task_text.encode("utf-8"))
        sandbox.checkout_branch(PRODUCER_BRANCH)
        argv = [
            self.sq_path, "run", self.pipeline, str(number),
            "-m", config.alias,
            *([PRODUCER_ONLY_FLAG] if producer_only else []),
            "--max-cost", str(caps.per_replay_cap_usd),
            "-p", f"{ISSUE_FILE_PARAM}={ISSUE_FILE_NAME}",
            "-p", f"{COMMIT_TO_PARAM}={COMMIT_TO_CURRENT}",
            "--io-dir", str(sandbox.output_dir),
            "--run-id", record_id,
            NO_PAUSE_HOOK,
        ]  # fmt: skip
        return self.invoker(argv, cwd=sandbox.tree, env=env)

    def resume(
        self,
        config: BenchConfig,
        sandbox: ReplaySandbox,
        record_id: str,
        answer: str,
        max_cost_usd: float,
    ) -> ProducerRun:
        argv = resume_argv(self.sq_path, record_id, answer, max_cost_usd)
        return self.invoker(argv, cwd=sandbox.tree, env=self._env(config, sandbox))

    @staticmethod
    def _env(config: BenchConfig, sandbox: ReplaySandbox) -> dict[str, str]:
        if config.profile is None:
            raise ValueError(f"model alias '{config.alias}' resolves to no provider profile")
        return sandbox.producer_env(ProfileName(config.profile))

    @staticmethod
    def classify(
        case: BenchmarkCase,
        process: ProcessResult,
        state: RunState | None,
        head_before: str,
        head_after: str,
    ) -> ProducerClassification:
        # The run must have used the frozen issue text, so its hash is part of the verdict.
        issue_sha256 = hashlib.sha256(case.task_text.encode("utf-8")).hexdigest()
        return classify_producer_run(process, state, head_before, head_after, issue_sha256)


class FixCaseRunner:
    """Runs ``sq run fix`` producer-only on a fix case, and re-qualifies it from 422's store.

    Every collaborator is injected: the driver (the installed ``sq``, the invoker and the
    pipeline name), 422's ``QualifyDeps`` and the function that rebuilds a candidate from a case.
    """

    pipeline = FIX_PIPELINE
    producer_step = FIX_PRODUCER_STEP
    arms = (ReplayArm.PRODUCER_ONLY,)

    def __init__(
        self,
        *,
        sq_path: str,
        invoker: SqInvoker,
        qualify_deps: QualifyDeps,
        candidate_for: Callable[[BenchmarkCase], FixCandidate],
    ) -> None:
        self._driver = FixPipelineDriver(sq_path, invoker, FIX_PIPELINE)
        self._deps = qualify_deps
        self._candidate_for = candidate_for

    def requalify(self, case: BenchmarkCase, environment: EnvironmentIdentity) -> Requalification:
        existing = qualification_for(case, environment, self._deps.store, self._deps.repeats)
        if existing is not None:
            return existing
        return qualify_candidate(self._candidate_for(case), self._deps).record

    def run(
        self,
        case: BenchmarkCase,
        config: BenchConfig,
        sandbox: ReplaySandbox,
        caps: Caps,
        record_id: str,
        arm: ReplayArm,
    ) -> ProducerRun:
        # Fix cases have one arm, so *arm* changes nothing.
        number = issue_number(case)
        if number is None:
            raise ValueError(
                f"fix case {case.case_id} has no readable issue ref: {case.provenance.source_ref!r}"
            )
        return self._driver.run(number, case, config, sandbox, caps, record_id, producer_only=True)

    def resume(
        self,
        config: BenchConfig,
        sandbox: ReplaySandbox,
        record_id: str,
        answer: str,
        max_cost_usd: float,
    ) -> ProducerRun:
        return self._driver.resume(config, sandbox, record_id, answer, max_cost_usd)

    def classify(
        self,
        case: BenchmarkCase,
        process: ProcessResult,
        state: RunState | None,
        head_before: str,
        head_after: str,
    ) -> ProducerClassification:
        return self._driver.classify(case, process, state, head_before, head_after)
