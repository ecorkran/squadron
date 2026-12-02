"""The case runner for ``public`` cases (slice 429 D5, D7, D10).

A public replay runs ``fix-reviewed`` in a container sandbox: producer only, or with the review
loop. Qualification is the stored ``PublicQualification`` for the sandbox's environment; when
none matches, the gold patch is evaluated again. Every collaborator is injected.
"""

from __future__ import annotations

import logging
from collections.abc import Callable, Iterable, Mapping
from dataclasses import dataclass
from datetime import datetime
from typing import Any

from squadron.benchmark import public_harness
from squadron.benchmark.bench_plan import BenchConfig, BenchmarkRefusal, Caps
from squadron.benchmark.case_runners import (
    FIX_PRODUCER_STEP,
    ProducerRun,
    ReplaySandbox,
    Requalification,
    SqInvoker,
)
from squadron.benchmark.fix_case_runner import FixPipelineDriver
from squadron.benchmark.public_import import GoldEvaluation
from squadron.benchmark.replay_outcome import ProducerClassification
from squadron.benchmark.replay_review_loop import REVIEW_MODEL_PARAM
from squadron.core.process_runner import ProcessResult
from squadron.metrology.benchmark_environment import EnvironmentIdentity
from squadron.metrology.benchmark_models import BenchmarkCase, QualificationOutcome
from squadron.metrology.benchmark_replay_enums import ReplayArm
from squadron.metrology.benchmark_replay_models import ImplementationReplay
from squadron.metrology.public_case_models import FINAL_REJECTIONS, PublicQualification
from squadron.metrology.public_case_store import PublicCaseRecordStore
from squadron.pipeline.models import PipelineDefinition
from squadron.pipeline.state import RunState
from squadron.recipes.model_ref import RecipeRef, ReviewModelRef, classify_review_model
from squadron.recipes.recipe_search import shipped_recipes_dir

_logger = logging.getLogger(__name__)

#: The pipeline both arms run; the producer-only arm strips its review and loop.
FIX_REVIEWED_PIPELINE = "fix-reviewed"
#: The issue number every public replay passes. The number that ends an instance id is the
#: upstream pull request, which holds the answer, so it is never passed; the issue text is the
#: frozen file and the sandbox's repository has no issues of its own.
PUBLIC_ISSUE_NUMBER = 1
#: Joins the models of a recipe's reviewers in a ``LoopReviewer``.
MODEL_JOIN = "+"


@dataclass(frozen=True)
class LoopReviewer:
    """The reviewer a loop-on replay uses: its alias and the model the alias resolves to."""

    alias: str
    model: str


#: Evaluates a row's gold patch in the harness (``public_import.evaluate_gold``, bound).
GoldFunction = Callable[[Mapping[str, Any]], GoldEvaluation]
PipelineLoader = Callable[[str], PipelineDefinition]
#: Says whether a review model name is a model alias or a recipe (``classify_review_model``).
ReviewModelClassifier = Callable[[str], ReviewModelRef]


def classify_shipped_reviewer(name: str) -> ReviewModelRef:
    """A review model name as a replay's own ``sq run`` sees it: its scrubbed home and a project
    that is not squadron's leave only the shipped recipes."""
    return classify_review_model(name, profile_source=False, search_dirs=[shipped_recipes_dir()])


def resolve_loop_reviewer(
    pipelines: PipelineLoader,
    classify: ReviewModelClassifier,
    config_for: Callable[[str], BenchConfig],
) -> LoopReviewer:
    """``fix-reviewed``'s ``review-model`` default, resolved to a model as a benchmark config is.

    The default is a model alias or a recipe. An alias resolves to its model; a recipe keeps its
    name as the alias and its model is its reviewers' models in recipe order, joined by ``+``.
    """
    declared = pipelines(FIX_REVIEWED_PIPELINE).params.get(REVIEW_MODEL_PARAM)
    if not isinstance(declared, str) or not declared:
        raise ValueError(f"pipeline {FIX_REVIEWED_PIPELINE} declares no '{REVIEW_MODEL_PARAM}' default")
    ref = classify(declared)
    if isinstance(ref, RecipeRef):
        models = [config_for(alias).model for alias in ref.recipe.reviewers]
        return LoopReviewer(alias=ref.recipe.name, model=MODEL_JOIN.join(models))
    return LoopReviewer(alias=declared, model=config_for(ref.name).model)


def refuse_changed_reviewer(current: LoopReviewer, recorded: Iterable[ImplementationReplay]) -> None:
    """Raise ``BenchmarkRefusal`` when a recorded loop-on replay used another reviewer.

    Loop-on replays of one benchmark are compared with each other, so they must share a
    reviewer; the message names the recorded one and the current one. The alias decides: a
    review call records the model that answered, which is not always the one requested.
    """
    for replay in recorded:
        loop = replay.review_loop
        if loop is None:
            continue
        if loop.reviewer_alias != current.alias:
            raise BenchmarkRefusal(
                f"the benchmark's recorded review-loop replays used reviewer "
                f"'{loop.reviewer_alias}' ({loop.reviewer_model}), but {FIX_REVIEWED_PIPELINE} "
                f"now reviews with '{current.alias}' ({current.model}); a benchmark keeps one "
                f"reviewer, so restore the reviewer or start a new benchmark"
            )


class PublicCaseRunner:
    """Runs ``fix-reviewed`` on a public case, and requalifies it from the public store."""

    pipeline = FIX_REVIEWED_PIPELINE
    producer_step = FIX_PRODUCER_STEP
    arms = (ReplayArm.PRODUCER_ONLY, ReplayArm.REVIEW_LOOP)

    def __init__(
        self,
        *,
        sq_path: str,
        invoker: SqInvoker,
        store: PublicCaseRecordStore,
        gold: GoldFunction,
        pipelines: PipelineLoader,
        classify_reviewer: ReviewModelClassifier,
        config_for: Callable[[str], BenchConfig],
        clock: Callable[[], datetime],
        timer: Callable[[], float],
    ) -> None:
        self._driver = FixPipelineDriver(sq_path, invoker, FIX_REVIEWED_PIPELINE)
        self._store = store
        self._gold = gold
        self._pipelines = pipelines
        self._classify = classify_reviewer
        self._config_for = config_for
        self._clock = clock
        self._timer = timer

    def loop_reviewer(self) -> LoopReviewer:
        return resolve_loop_reviewer(self._pipelines, self._classify, self._config_for)

    def requalify(self, case: BenchmarkCase, environment: EnvironmentIdentity) -> Requalification:
        qualifications = self._store.qualifications_for_case(case.case_id)
        for stored in qualifications:
            if (
                stored.outcome is QualificationOutcome.QUALIFIED
                and stored.environment_digest == environment.identity_digest
                and stored.harness_version == public_harness.PUBLIC_HARNESS_VERSION
            ):
                return stored
        if not qualifications:
            raise ValueError(f"public case {case.case_id} has no stored qualification")
        _logger.info(
            "case %s has no qualification for environment %s; evaluating its gold patch again",
            case.case_id,
            environment.identity_digest,
        )
        return self._requalified_again(case, environment, qualifications[0])

    def _requalified_again(
        self, case: BenchmarkCase, environment: EnvironmentIdentity, basis: PublicQualification
    ) -> PublicQualification:
        started = self._timer()
        gold = self._gold(self._store.row(case.reference_sha))
        qualified = gold.rejection is None
        record = PublicQualification(
            instance_id=basis.instance_id,
            row_digest=basis.row_digest,
            image_reference=basis.image_reference,
            image_id=environment.lockfile_sha256,
            environment_digest=environment.identity_digest,
            harness_version=public_harness.PUBLIC_HARNESS_VERSION,
            dataset_revision=basis.dataset_revision,
            distribution_name=basis.distribution_name,
            wall_seconds=self._timer() - started,
            outcome=QualificationOutcome.QUALIFIED if qualified else QualificationOutcome.REJECTED,
            case_id=case.case_id if qualified else None,
            rejection=gold.rejection,
            detail=gold.detail,
            created_at=self._clock(),
        )
        if qualified or gold.rejection in FINAL_REJECTIONS:
            self._store.write_qualification(record)
        else:
            # Import skips a candidate that has a stored record, so a rejection a retry can
            # change (a timeout, a harness failure) is reported to the run and not stored.
            _logger.warning(
                "case %s: gold evaluation rejected (%s), not stored so a later import retries: %s",
                case.case_id,
                gold.rejection.value if gold.rejection else record.outcome.value,
                gold.detail,
            )
        return record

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
