"""The case runner for ``public`` cases (slice 429 D5, D7, D10).

A public replay runs ``fix-reviewed`` in a container sandbox: producer only, or with the review
loop. Every collaborator is injected.
"""

from __future__ import annotations

import logging
from collections.abc import Callable

from squadron.benchmark.bench_plan import BenchConfig, Caps
from squadron.benchmark.case_runners import (
    FIX_PRODUCER_STEP,
    ProducerRun,
    ReplaySandbox,
    SqInvoker,
)
from squadron.benchmark.fix_case_runner import FixPipelineDriver
from squadron.benchmark.replay_outcome import ProducerClassification
from squadron.benchmark.replay_review_loop import (
    LoopReviewer,
    PipelineLoader,
    ReviewModelClassifier,
    resolve_loop_reviewer,
)
from squadron.core.process_runner import ProcessResult
from squadron.metrology.benchmark_models import BenchmarkCase
from squadron.metrology.benchmark_replay_enums import ReplayArm
from squadron.pipeline.state import RunState

_logger = logging.getLogger(__name__)

#: The pipeline both arms run; the producer-only arm strips its review and loop.
FIX_REVIEWED_PIPELINE = "fix-reviewed"
#: The issue number every public replay passes. The number that ends an instance id is the
#: upstream pull request, which holds the answer, so it is never passed; the issue text is the
#: frozen file and the sandbox's repository has no issues of its own.
PUBLIC_ISSUE_NUMBER = 1


class PublicCaseRunner:
    """Runs ``fix-reviewed`` on a public case."""

    pipeline = FIX_REVIEWED_PIPELINE
    producer_step = FIX_PRODUCER_STEP
    arms = (ReplayArm.PRODUCER_ONLY, ReplayArm.REVIEW_LOOP)

    def __init__(
        self,
        *,
        sq_path: str,
        invoker: SqInvoker,
        pipelines: PipelineLoader,
        classify_reviewer: ReviewModelClassifier,
        config_for: Callable[[str], BenchConfig],
    ) -> None:
        self._driver = FixPipelineDriver(sq_path, invoker, FIX_REVIEWED_PIPELINE)
        self._pipelines = pipelines
        self._classify = classify_reviewer
        self._config_for = config_for

    def loop_reviewer(self) -> LoopReviewer:
        return resolve_loop_reviewer(
            FIX_REVIEWED_PIPELINE, self._pipelines, self._classify, self._config_for
        )

    def run(
        self,
        case: BenchmarkCase,
        config: BenchConfig,
        sandbox: ReplaySandbox,
        caps: Caps,
        record_id: str,
        arm: ReplayArm,
    ) -> ProducerRun:
        producer_only = arm is ReplayArm.PRODUCER_ONLY
        return self._driver.run(
            PUBLIC_ISSUE_NUMBER, case, config, sandbox, caps, record_id, producer_only=producer_only
        )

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
