"""Branch step type — enter, update or merge a slice's branch (slices 196 D4, 204 D6)."""

from __future__ import annotations

from enum import StrEnum

from squadron.pipeline.actions import ActionType
from squadron.pipeline.actions.cf_op import CfOperation
from squadron.pipeline.commit_plan import SLICE_PARAM
from squadron.pipeline.loop_config import LoopCondition, parse_verdict_threshold
from squadron.pipeline.models import StepConfig, ValidationError
from squadron.pipeline.steps import StepTypeName, register_step_type

# The slice a branch step acts on unless it names another (for example ``{slice.index}``).
DEFAULT_SLICE_REF = "{slice}"


class BranchOp(StrEnum):
    """What a branch step does."""

    ENTER = "enter"
    UPDATE = "update"  # commit the round's work and merge the target in
    MERGE = "merge"


# The action param naming the op; the slice uses the shared ``SLICE_PARAM``.
OP_PARAM = "op"
# Optional arch index: cf is aligned to it before the branch action (197 D6).
PLAN_PARAM = "plan"
# Optional on/off switch, usually a pipeline param (``when: "{merge}"``): "true" or "false".
# A ``loop:`` step takes it too.
WHEN_PARAM = "when"
# The lowest review verdict a merge accepts (204 D5): ``review.pass`` or
# ``review.concerns_or_better``, usually through a pipeline param.
ACCEPT_PARAM = "accept"
ACCEPT_REQUIRED = (
    f"'{ACCEPT_PARAM}' is required on a merge: the lowest review verdict it accepts, for example "
    "review.concerns_or_better. A merge also needs a code review and passed checks; copy the "
    "merge loop in docs/PIPELINES.md"
)
_ALLOWED_KEYS = frozenset({OP_PARAM, SLICE_PARAM, PLAN_PARAM, WHEN_PARAM, ACCEPT_PARAM})
_WHEN_VALUES = {"true": True, "false": False}


def parse_when(value: object) -> bool:
    """Whether a step with ``when`` runs: absent means yes; otherwise ``true`` or ``false``.

    Raises ValueError for anything else, including an unresolved ``{param}``.
    """
    if value is None or isinstance(value, bool):
        return value is not False
    enabled = _WHEN_VALUES.get(str(value).strip().lower())
    if enabled is None:
        raise ValueError(f"'{WHEN_PARAM}' must be true or false, got {value!r}")
    return enabled


def parse_accept(value: object) -> LoopCondition:
    """A merge's ``accept``, the lowest review verdict it takes.

    Raises ValueError when it is missing or is not a verdict threshold, including an
    unresolved ``{param}``.
    """
    if value is None:
        raise ValueError(ACCEPT_REQUIRED)
    try:
        return parse_verdict_threshold(value)
    except ValueError as exc:
        raise ValueError(f"'{ACCEPT_PARAM}' {exc}") from exc


def when_errors(config: StepConfig) -> list[ValidationError]:
    """A ``when`` of the wrong type. A string is checked at run time, once it is resolved."""
    when = config.config.get(WHEN_PARAM)
    if when is None or isinstance(when, str | bool):
        return []
    message = f"'{WHEN_PARAM}' must be true or false"
    return [ValidationError(field=WHEN_PARAM, message=message, action_type=config.step_type)]


class BranchStepType:
    """Step type that expands to a single ``branch`` action."""

    @property
    def step_type(self) -> str:
        return StepTypeName.BRANCH

    @property
    def known_keys(self) -> frozenset[str]:
        return _ALLOWED_KEYS

    def validate(self, config: StepConfig) -> list[ValidationError]:
        errors: list[ValidationError] = []
        cfg = config.config

        op = cfg.get(OP_PARAM)
        valid_ops = [o.value for o in BranchOp]
        if op is None:
            errors.append(self._error(OP_PARAM, f"'{OP_PARAM}' is required; one of {valid_ops}"))
        elif op not in valid_ops:
            errors.append(self._error(OP_PARAM, f"'{op}' is not a valid branch op; one of {valid_ops}"))

        plan = cfg.get(PLAN_PARAM)
        if plan is not None and not isinstance(plan, str | int):
            errors.append(self._error(PLAN_PARAM, f"'{PLAN_PARAM}' must be an architecture index"))
        if plan is not None and op in (BranchOp.UPDATE, BranchOp.MERGE):
            # The implement step has aligned cf by the time these run.
            errors.append(self._error(PLAN_PARAM, f"'{PLAN_PARAM}' applies to enter only"))

        errors.extend(self._accept_errors(cfg.get(ACCEPT_PARAM), op))
        errors.extend(when_errors(config))

        for key in sorted(set(cfg) - _ALLOWED_KEYS):
            errors.append(
                self._error(key, f"unknown key '{key}'; branch accepts {sorted(_ALLOWED_KEYS)}")
            )
        return errors

    def _accept_errors(self, accept: object, op: object) -> list[ValidationError]:
        if op != BranchOp.MERGE:
            if accept is None:
                return []
            return [self._error(ACCEPT_PARAM, f"'{ACCEPT_PARAM}' applies to merge only")]
        if isinstance(accept, str) and "{" in accept:
            return []  # the action checks it once it is resolved
        try:
            parse_accept(accept)
        except ValueError as exc:
            return [self._error(ACCEPT_PARAM, str(exc))]
        return []

    def needs_context_forge(self, config: StepConfig) -> bool:
        """Treated as needing Context Forge: sq run checks it before the first step."""
        return True

    def expand(self, config: StepConfig) -> list[tuple[str, dict[str, object]]]:
        cfg = config.config
        params: dict[str, object] = {
            OP_PARAM: BranchOp(str(cfg[OP_PARAM])),
            SLICE_PARAM: cfg.get(SLICE_PARAM, DEFAULT_SLICE_REF),
        }
        for key in (WHEN_PARAM, ACCEPT_PARAM):
            if key in cfg:
                params[key] = cfg[key]
        actions: list[tuple[str, dict[str, object]]] = [(ActionType.BRANCH, params)]
        # Enter resolves the slice through cf's active plan, so align cf first, in the
        # order phase steps use (195 D2).
        if PLAN_PARAM in cfg:
            actions.insert(
                0,
                (ActionType.CF_OP, {"operation": CfOperation.SET_ARCH, PLAN_PARAM: cfg[PLAN_PARAM]}),
            )
        return actions

    def _error(self, field: str, message: str) -> ValidationError:
        return ValidationError(field=field, message=message, action_type=self.step_type)


register_step_type(StepTypeName.BRANCH, BranchStepType())
