"""Core data models for the pipeline system.

All types are plain dataclasses (no Pydantic) — internal DTOs only.
Pydantic enters the pipeline in slice 148 for YAML loading.
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass, field
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from squadron.metrology.review_outcome_models import OutcomeStore
    from squadron.pipeline.resolver import ModelResolver
    from squadron.pipeline.sdk_session import SDKExecutionSession
    from squadron.pipeline.usage_capture import UsageCapture
    from squadron.recipes.recipe_record import RecipeRecordSink
    from squadron.review.persistence import CfClientProtocol

#: The value of a pipeline param that has no default: the caller must give one.
REQUIRED_PARAM = "required"

#: The ``outputs`` key of an action that succeeded without doing its work. Its value is
#: truthy: the reason, or ``True``.
SKIPPED_KEY = "skipped"


def is_skipped(outputs: Mapping[str, object]) -> bool:
    """Whether an action with these ``outputs`` succeeded without doing its work (#476)."""
    return bool(outputs.get(SKIPPED_KEY))


@dataclass
class ValidationError:
    """A single validation failure from an action or step-type validator."""

    field: str
    message: str
    action_type: str


@dataclass
class ActionResult:
    """Result returned by an action after execution."""

    success: bool
    action_type: str
    outputs: dict[str, object]
    error: str | None = None
    # A failed action that is waiting on a person, not broken: the run pauses instead of failing.
    awaits_human: bool = False
    metadata: dict[str, object] = field(default_factory=dict[str, object])
    verdict: str | None = None
    findings: list[object] = field(default_factory=list[object])
    # Numeric scoring foundation (slice 300) — mirror the optional verdict field.
    # provenance is reserved (added here, never set or read this slice — 301).
    score: float | None = None
    criteria: dict[str, float] | None = None
    provenance: str | None = None


# The metadata key a dispatch result carries the model it sent its prompt to under.
DISPATCH_MODEL_KEY = "model"


def prior_output_key(step_name: str, action_type: str, index: int) -> str:
    """The ``prior_outputs`` key for a step's *index*-th action result.

    Unique per step, so a later step never overwrites an earlier one's entry in
    place, which would put it out of execution order (#170).
    """
    return f"{step_name}:{action_type}-{index}"


def local_output_key(action_type: str, index: int) -> str:
    """The key an action's result has in ``prior_outputs`` while its own step still runs.

    The executor re-keys a step's results with :func:`prior_output_key` once the step
    completes; until then an action sees the step's earlier results under these keys.
    """
    return f"{action_type}-{index}"


def results_in_current_step(prior_outputs: Mapping[str, ActionResult]) -> list[ActionResult]:
    """The results the running step's earlier actions left, in action order.

    The inverse of :func:`local_output_key`: a key counts only when it is exactly the
    local key of its own result. Keys of earlier steps (``step:type-n``) and of earlier
    inner steps of a loop or ``each`` body (``i-type-n``) have another prefix and are
    skipped, so a result from another step is never taken for this step's own.
    """
    indexed: list[tuple[int, ActionResult]] = []
    for key, result in prior_outputs.items():
        prefix, _, index = key.rpartition("-")
        if index.isdecimal() and prefix == result.action_type:
            indexed.append((int(index), result))
    return [result for _, result in sorted(indexed, key=lambda pair: pair[0])]


def results_for_step(prior_outputs: Mapping[str, ActionResult], step_name: str) -> list[ActionResult]:
    """The results *step_name* left in *prior_outputs*, in action order.

    The inverse of :func:`prior_output_key`, kept beside it so the key format is defined in
    one module. A step name is a prefix of another step's keys only when that name itself
    contains ``:``, which an action type never does, so the match is exact.
    """
    prefix = f"{step_name}:"
    indexed: list[tuple[int, ActionResult]] = []
    for key, result in prior_outputs.items():
        if not key.startswith(prefix):
            continue
        action_type, _, index = key.removeprefix(prefix).rpartition("-")
        if action_type and ":" not in action_type and index.isdecimal():
            indexed.append((int(index), result))
    return [result for _, result in sorted(indexed, key=lambda pair: pair[0])]


@dataclass
class ActionContext:
    """Execution context passed to every action at runtime."""

    pipeline_name: str
    run_id: str
    params: dict[str, object]
    step_name: str
    step_index: int
    prior_outputs: dict[str, ActionResult]
    resolver: ModelResolver
    cf_client: CfClientProtocol
    cwd: str
    sdk_session: SDKExecutionSession | None = None
    # Step-name -> that step's verdict-bearing review ActionResult. Additive
    # read view alongside prior_outputs (which is lossy across same-typed
    # steps); does not change prior_outputs semantics or checkpoint behavior.
    step_outputs: dict[str, ActionResult] = field(default_factory=dict[str, ActionResult])
    # 0 = not executing inside a loop; >= 1 is the 1-based loop iteration index.
    iteration: int = 0
    # The previous loop iteration's step_outputs, scoped to the loop body's own
    # inner steps. An EMPTY dict is the sentinel for "no prior iteration": it is
    # what every step outside a loop sees, and what iteration 1 sees. Kept
    # separate from step_outputs (which carries the current round) so a policy
    # comparing rounds cannot accidentally read its own round's evidence.
    prior_iteration_step_outputs: dict[str, ActionResult] = field(
        default_factory=dict[str, ActionResult]
    )
    # The run's usage-record builder (slice 175 D4), set by the executor for every step.
    # None means a context with no LLM run (standalone branch_run / commit_run); an LLM
    # action that finds None raises rather than skipping capture.
    usage_capture: UsageCapture | None = None
    # Where a recipe review writes its record (slice 434 D8), set by the executor. None
    # means a context with no review (standalone branch_run / commit_run).
    recipe_sink: RecipeRecordSink | None = None
    # Where review outcomes are recorded (slice 955 D1), set by the executor. None records
    # nothing.
    outcome_store: OutcomeStore | None = None


@dataclass
class StepConfig:
    """Configuration for a single pipeline step as parsed from YAML."""

    step_type: str
    name: str
    config: dict[str, object]


@dataclass
class PipelineDefinition:
    """Top-level pipeline definition as parsed from YAML."""

    name: str
    description: str
    params: dict[str, object]
    steps: list[StepConfig]
    model: str | None = None
    auth_policy: str | None = None
    # Per-pipeline dollar cap (#241); ``sq run --max-cost`` overrides it.
    max_cost_usd: float | None = None
