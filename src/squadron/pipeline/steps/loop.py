"""LoopStepType — multi-step loop body with configurable retry semantics.

expand() returns [] — the executor handles iteration directly via
_execute_loop_body, mirroring the each and fan_out step patterns.
"""

from __future__ import annotations

from enum import StrEnum
from typing import cast

from squadron.pipeline.actions.gate import GatePolicy, policy_contract
from squadron.pipeline.dispatch_keys import FEEDBACK_KEY
from squadron.pipeline.loop_config import (
    NOT_CONVERGING_KEY,
    PARENT_CONFLICT_KEY,
    ExhaustBehavior,
    LoopCondition,
    LoopPauseBehavior,
    not_converging_problems,
)
from squadron.pipeline.loop_resolve import RESOLVE_KEY, RESOLVE_STEP_NAME
from squadron.pipeline.models import StepConfig, ValidationError
from squadron.pipeline.steps import StepTypeName, get_step_type, register_step_type
from squadron.pipeline.steps.branch import WHEN_PARAM, when_errors
from squadron.pipeline.steps.utils import any_step_needs_context_forge, unpack_inner_steps
from squadron.review.rounds.scope import ROUND_SCOPE_KEY, RoundScope

_VERDICT_BEARING_ACTION_TYPES = frozenset({"review", "gate"})
_COMMIT_ACTION_TYPE = "commit"
_KNOWN_KEYS = frozenset(
    {
        "max",
        "until",
        "accept_if",
        "skip_if_met",
        "on_exhaust",
        PARENT_CONFLICT_KEY,
        NOT_CONVERGING_KEY,
        "strategy",
        "commit_each_iteration",
        RESOLVE_KEY,
        WHEN_PARAM,
        "steps",
    }
)
# Resolve-step keys the loop sets itself (#287).
_RESOLVE_OWNED_KEYS = ("prompt", FEEDBACK_KEY)


def _is_placeholder(value: object) -> bool:
    """A ``{param}`` value, validated once it resolves at run time — the
    loader's ``_validate_model_alias`` convention."""
    return isinstance(value, str) and "{" in value


def _validate_condition_field(value: object, field: str, step_type: str) -> list[ValidationError]:
    if value is None or _is_placeholder(value):
        return []
    valid = [c.value for c in LoopCondition]
    if value in valid:
        return []
    return [
        ValidationError(
            field=field,
            message=f"'{field}' must be one of {valid}, got: {value!r}",
            action_type=step_type,
        )
    ]


def _validate_choice(
    value: object, field: str, choices: type[StrEnum], step_type: str, where: str = ""
) -> list[ValidationError]:
    """An optional key whose value must be one of *choices*; *where* leads the message."""
    if value is None:
        return []
    valid = [choice.value for choice in choices]
    if value in valid:
        return []
    return [
        ValidationError(
            field=field,
            message=f"{where}'{field}' must be one of {valid}, got: {value!r}",
            action_type=step_type,
        )
    ]


def _round_rules_scope(step: StepConfig) -> RoundScope | None:
    """The scope with round rules a review step, or a phase step's ``review:``, sets, if any."""
    review: object = step.config if step.step_type == StepTypeName.REVIEW else step.config.get("review")
    if not isinstance(review, dict):
        return None
    scope = cast(dict[str, object], review).get(ROUND_SCOPE_KEY)
    return next((s for s in (RoundScope.CHANGES, RoundScope.UNREVIEWED) if s == scope), None)


class LoopStepType:
    """Step type for multi-step loop bodies with retry semantics.

    The ``steps`` body is executed per iteration; the ``until`` condition is
    evaluated against the aggregated action results of each iteration.
    Nested loop: steps are banned at validation time.
    """

    @property
    def step_type(self) -> str:
        """Return the registered step-type name (``"loop"``)."""
        return StepTypeName.LOOP

    @property
    def known_keys(self) -> frozenset[str]:
        return _KNOWN_KEYS

    def validate(self, config: StepConfig) -> list[ValidationError]:  # noqa: C901
        """Validate the loop step config and return any errors found."""
        errors: list[ValidationError] = []
        cfg = config.config
        step_type = self.step_type
        errors.extend(when_errors(config))

        # max: required positive integer (bool is a subclass of int — reject it).
        # A {param} placeholder is checked when it resolves at run time (D6).
        max_val = cfg.get("max")
        if not _is_placeholder(max_val) and (
            isinstance(max_val, bool) or not isinstance(max_val, int) or max_val < 1
        ):
            errors.append(
                ValidationError(
                    field="max",
                    message="'max' is required and must be a positive integer",
                    action_type=step_type,
                )
            )

        # until / accept_if: optional LoopCondition values
        until_val = cfg.get("until")
        for field in ("until", "accept_if"):
            errors.extend(_validate_condition_field(cfg.get(field), field, step_type))

        # accept_if and skip_if_met both qualify `until`; meaningless without it.
        for field in ("accept_if", "skip_if_met"):
            if cfg.get(field) is not None and until_val is None:
                errors.append(
                    ValidationError(
                        field=field,
                        message=f"'{field}' requires 'until'",
                        action_type=step_type,
                    )
                )
        skip_if_met_val = cfg.get("skip_if_met")
        if skip_if_met_val is not None and not isinstance(skip_if_met_val, bool):
            errors.append(
                ValidationError(
                    field="skip_if_met",
                    message="'skip_if_met' must be a boolean",
                    action_type=step_type,
                )
            )

        # on_exhaust and the two pause keys: optional, closed sets of values. The CLI
        # prints only field and message, so a convergence message names the loop.
        for field, choices, where in (
            ("on_exhaust", ExhaustBehavior, ""),
            (PARENT_CONFLICT_KEY, LoopPauseBehavior, ""),
            (NOT_CONVERGING_KEY, LoopPauseBehavior, f"loop step '{config.name}': "),
        ):
            errors.extend(_validate_choice(cfg.get(field), field, choices, step_type, where))
        errors.extend(self._validate_not_converging(config))

        # strategy: optional, must be a string (strategies implemented in slice 184)
        strategy_val = cfg.get("strategy")
        if strategy_val is not None and not isinstance(strategy_val, str):
            errors.append(
                ValidationError(
                    field="strategy",
                    message="'strategy' must be a string",
                    action_type=step_type,
                )
            )

        # commit_each_iteration: optional, must be a bool (0/1 rejected —
        # bool is a subclass of int, but that is not what's accepted here)
        commit_each_iteration_val = cfg.get("commit_each_iteration")
        if commit_each_iteration_val is not None and not isinstance(commit_each_iteration_val, bool):
            errors.append(
                ValidationError(
                    field="commit_each_iteration",
                    message="'commit_each_iteration' must be a boolean",
                    action_type=step_type,
                )
            )

        errors.extend(self._validate_resolve(cfg, step_type))

        # steps: required, non-empty list
        steps_val = cfg.get("steps")
        if steps_val is None:
            errors.append(
                ValidationError(
                    field="steps",
                    message="'steps' is required",
                    action_type=step_type,
                )
            )
        elif not isinstance(steps_val, list):
            errors.append(
                ValidationError(
                    field="steps",
                    message="'steps' must be a list",
                    action_type=step_type,
                )
            )
        elif not steps_val:
            errors.append(
                ValidationError(
                    field="steps",
                    message="'steps' must be a non-empty list",
                    action_type=step_type,
                )
            )
        else:
            errors.extend(self._validate_inner_steps(cast(list[object], steps_val), step_type))
            errors.extend(self._validate_gate_ordering(cast(list[object], steps_val), step_type))
            errors.extend(
                self._validate_findings_addressed_gates(cast(list[object], steps_val), cfg, step_type)
            )
            errors.extend(self._validate_round_scope_vs_gate(config, cast(list[object], steps_val)))
            if until_val is not None:
                errors.extend(self._validate_verdict_count(cast(list[object], steps_val), step_type))
            if commit_each_iteration_val is True:
                errors.extend(
                    self._validate_commit_each_iteration(cast(list[object], steps_val), step_type)
                )

        return errors

    def _validate_not_converging(self, config: StepConfig) -> list[ValidationError]:
        """What the convergence check needs of its loop (952 D4)."""
        cfg = config.config
        if cfg.get(NOT_CONVERGING_KEY) is None:
            return []
        problems = not_converging_problems(cfg)
        steps = cfg.get("steps")
        if isinstance(steps, list) and any(
            inner.step_type == StepTypeName.GATE
            for inner in self._inner_step_configs(cast(list[object], steps))
        ):
            problems.append(
                f"'{NOT_CONVERGING_KEY}' may not be set on a loop with a gate: the gate "
                f"decides 'until', and the convergence check reads reviews"
            )
        return [
            ValidationError(
                field=NOT_CONVERGING_KEY,
                message=f"loop step '{config.name}': {problem}",
                action_type=self.step_type,
            )
            for problem in problems
        ]

    def _validate_resolve(self, cfg: dict[str, object], step_type: str) -> list[ValidationError]:
        """``resolve`` (#287): a dispatch config whose commit joins the loop's collapse."""
        raw = cfg.get(RESOLVE_KEY)
        if raw is None:
            return []

        def error(message: str) -> ValidationError:
            return ValidationError(field=RESOLVE_KEY, message=message, action_type=step_type)

        if not isinstance(raw, dict):
            return [error(f"'{RESOLVE_KEY}' must be a mapping of dispatch keys")]
        resolve_cfg = cast(dict[str, object], raw)
        errors: list[ValidationError] = []
        if cfg.get("commit_each_iteration") is not True:
            errors.append(
                error(
                    f"'{RESOLVE_KEY}' requires 'commit_each_iteration: true': the "
                    f"resolution is committed and collapsed with the loop's rounds"
                )
            )
        dispatch_type = get_step_type(StepTypeName.DISPATCH)
        for key in resolve_cfg:
            if key in _RESOLVE_OWNED_KEYS:
                errors.append(error(f"'{RESOLVE_KEY}' may not set '{key}'; the loop sets it"))
            elif key not in dispatch_type.known_keys:
                errors.append(error(f"'{RESOLVE_KEY}' has unknown dispatch key '{key}'"))
        dispatch = StepConfig(
            step_type=StepTypeName.DISPATCH, name=RESOLVE_STEP_NAME, config=resolve_cfg
        )
        for inner in dispatch_type.validate(dispatch):
            errors.append(error(f"'{RESOLVE_KEY}.{inner.field}': {inner.message}"))
        return errors

    def _validate_inner_steps(
        self,
        steps: list[object],
        step_type: str,
    ) -> list[ValidationError]:
        """Check nested-loop ban on each inner step."""
        errors: list[ValidationError] = []
        for idx, raw_inner in enumerate(steps):
            if not isinstance(raw_inner, dict) or len(raw_inner) != 1:  # type: ignore[arg-type]
                continue
            inner_step = cast(dict[str, object], raw_inner)
            inner_type = str(next(iter(inner_step)))
            inner_cfg = inner_step[inner_type]
            if isinstance(inner_cfg, dict):
                inner_cfg_typed = cast(dict[str, object], inner_cfg)
                inner_name = str(inner_cfg_typed.get("name", f"{inner_type}-{idx}"))
            else:
                inner_name = f"{inner_type}-{idx}"
            # Ban (a): inner step config carries a loop: sub-field
            if isinstance(inner_cfg, dict) and "loop" in cast(dict[str, object], inner_cfg):
                errors.append(
                    ValidationError(
                        field="steps",
                        message=(
                            f"inner step '{inner_name}' may not carry a 'loop:' "
                            f"sub-field; nested loops are not supported in v1"
                        ),
                        action_type=step_type,
                    )
                )
            # Ban (c): inner step type is each (slice 195 D3)
            if inner_type == StepTypeName.EACH:
                errors.append(
                    ValidationError(
                        field="steps",
                        message=(
                            f"inner step '{inner_name}' may not be of type 'each'; "
                            f"each inside a loop body is not supported"
                        ),
                        action_type=step_type,
                    )
                )
            # Ban (b): inner step type is loop
            if inner_type == StepTypeName.LOOP:
                errors.append(
                    ValidationError(
                        field="steps",
                        message=(
                            f"inner step '{inner_name}' may not be of type 'loop'; "
                            f"nested loops are not supported in v1"
                        ),
                        action_type=step_type,
                    )
                )
        return errors

    def _inner_step_configs(self, steps: list[object]) -> list[StepConfig]:
        """Unpack the raw body into StepConfigs, preserving body order."""
        raw_dicts = [cast(dict[str, object], s) for s in steps if isinstance(s, dict)]
        return unpack_inner_steps(raw_dicts)

    def _gate_reference_names(self, inner: StepConfig) -> list[str]:
        """Return the step names *inner* consumes as decision inputs.

        Empty for anything that is not a gate step, and for a gate whose
        policy is unrecognized (GateStepType.validate reports that). The
        fields are read from the policy's contract — this module does not
        restate them.
        """
        if inner.step_type != StepTypeName.GATE:
            return []
        contract = policy_contract(inner.config.get("policy"))
        if contract is None:
            return []
        return [
            value for field in contract.required if isinstance(value := inner.config.get(field), str)
        ]

    def _validate_gate_ordering(
        self,
        steps: list[object],
        step_type: str,
    ) -> list[ValidationError]:
        """A gate must run after every body step it names — for every policy.

        ``_validate_verdict_count`` excludes a named step from its count on the
        grounds that the gate is the decider. That holds only while
        ``last_with_verdict`` lands on the gate, and it walks the body in
        order: a gate placed *before* the step it names would leave that step's
        raw verdict gating ``until:`` with the gate bypassed entirely.

        A name that matches no step in this body is left alone here — it may
        refer to a step before the loop, which is resolvable and excludes
        nothing. Requiring the name to be in the body at all is a
        findings-addressed rule, reported where that rule lives.
        """
        inner_configs = self._inner_step_configs(steps)
        positions: dict[str, int] = {}
        for index, inner in enumerate(inner_configs):
            positions.setdefault(inner.name, index)

        errors: list[ValidationError] = []
        for index, inner in enumerate(inner_configs):
            for name in self._gate_reference_names(inner):
                if "{" in name:
                    continue  # contains a param placeholder — resolved at runtime
                position = positions.get(name)
                if position is not None and position >= index:
                    errors.append(
                        ValidationError(
                            field="steps",
                            message=(
                                f"gate '{inner.name}' references '{name}', which does not "
                                f"run before it in this loop body. A gate consumes the "
                                f"steps it names, so 'until:' would gate on '{name}' "
                                f"directly and the gate's decision would be discarded."
                            ),
                            action_type=step_type,
                        )
                    )
        return errors

    def _validate_round_scope_vs_gate(
        self, config: StepConfig, steps: list[object]
    ) -> list[ValidationError]:
        """Refuse a ``round_scope`` with round rules beside a ``findings-addressed`` gate (954 D4).

        The gate asks the same question of the same two reviews; with both, the judge runs
        twice and the gate's exact-match screen reads every carried finding as re-found.
        """
        inner_configs = self._inner_step_configs(steps)
        has_gate = any(
            inner.step_type == StepTypeName.GATE
            and inner.config.get("policy") == GatePolicy.FINDINGS_ADDRESSED
            for inner in inner_configs
        )
        if not has_gate:
            return []
        return [
            ValidationError(
                field=ROUND_SCOPE_KEY,
                message=(
                    f"loop step '{config.name}': step '{inner.name}' sets "
                    f"'{ROUND_SCOPE_KEY}: {scope}' in a loop body with a "
                    f"'{GatePolicy.FINDINGS_ADDRESSED}' gate; use one or the other"
                ),
                action_type=self.step_type,
            )
            for inner in inner_configs
            if (scope := _round_rules_scope(inner)) is not None
        ]

    def _validate_findings_addressed_gates(
        self,
        steps: list[object],
        cfg: dict[str, object],
        step_type: str,
    ) -> list[ValidationError]:
        """Loop-scoped preconditions for a findings-addressed gate in the body.

        Both checks are design decision 8 in force: a config error whose right
        action is knowable resolves here, at validation time, rather than
        degrading to a runtime UNKNOWN every round.

        A findings-addressed gate *outside* a loop is not rejected anywhere —
        that is the legitimate no-prior-round case, which the policy's first
        screen handles observably. Do not "fix" that by widening this check.
        """
        inner_configs = self._inner_step_configs(steps)
        gate_positions = [
            index
            for index, inner in enumerate(inner_configs)
            if inner.step_type == StepTypeName.GATE
            and inner.config.get("policy") == GatePolicy.FINDINGS_ADDRESSED
        ]
        if not gate_positions:
            return []

        errors: list[ValidationError] = []

        body_commits = any(
            _COMMIT_ACTION_TYPE in action_types
            for _inner, action_types in self._walk_valid_inner_action_types(steps)
        )
        if cfg.get("commit_each_iteration") is not True and not body_commits:
            errors.append(
                ValidationError(
                    field="commit_each_iteration",
                    message=(
                        f"loop body has a '{GatePolicy.FINDINGS_ADDRESSED}' gate but no "
                        f"per-round commit source, so the prior round's evidence is "
                        f"absent by configuration — set 'commit_each_iteration: true' "
                        f"on the loop, or use a body step that commits each round"
                    ),
                    action_type=step_type,
                )
            )

        body_names = {inner.name for inner in inner_configs}
        for index in gate_positions:
            gate = inner_configs[index]
            for name in self._gate_reference_names(gate):
                if "{" in name:
                    continue  # contains a param placeholder — resolved at runtime
                if name not in body_names:
                    errors.append(
                        ValidationError(
                            field="steps",
                            message=(
                                f"gate '{gate.name}' references '{name}', which is not a "
                                f"step in this loop body. This policy compares one round "
                                f"against the previous one, so its review must be produced "
                                f"per round; a step outside the body would hand it the same "
                                f"evidence every round. Ordering within the body is checked "
                                f"separately."
                            ),
                            action_type=step_type,
                        )
                    )

        return errors

    def _walk_valid_inner_action_types(
        self,
        steps: list[object],
    ) -> list[tuple[StepConfig, list[str]]]:
        """Return ``(inner_step, action_types)`` for each inner step that
        passes its own ``validate()``.

        Shared by ``_validate_verdict_count`` and
        ``_validate_commit_each_iteration``. An inner step that fails its own
        validate() may not have the fields expand() requires (e.g. review:
        with no template:) — ``_validate_inner_steps`` already reports shape
        errors for it, so it is skipped here rather than letting expand()
        raise on an incomplete config it was never guaranteed to receive.
        """
        results: list[tuple[StepConfig, list[str]]] = []
        for inner in self._inner_step_configs(steps):
            step_impl = get_step_type(inner.step_type)
            if step_impl.validate(inner):
                continue
            action_types = [action_type for action_type, _action_config in step_impl.expand(inner)]
            results.append((inner, action_types))
        return results

    def _validate_verdict_count(
        self,
        steps: list[object],
        step_type: str,
    ) -> list[ValidationError]:
        """Reject a loop body with more than one *unconsumed* verdict-bearing action.

        A verdict-bearing action ("review" or "gate") gates ``until:`` via
        ``last_with_verdict``, which only looks at the last such action in
        the body. Two or more makes that gating ambiguous, so this is
        rejected at validation time rather than resolved at runtime.

        An inner step named by a gate in the same body is *consumed*: the gate
        is the decider and that step's verdict is an input to the gate's
        decision, not a competing answer. ``last_with_verdict`` lands on the
        gate by construction, since a gate must follow the steps it names.
        """
        walked = self._walk_valid_inner_action_types(steps)
        consumed_names = {
            name for inner, _action_types in walked for name in self._gate_reference_names(inner)
        }

        offending_names: list[str] = []
        verdict_count = 0
        for inner, action_types in walked:
            if inner.name in consumed_names:
                continue
            inner_verdict_count = sum(1 for a in action_types if a in _VERDICT_BEARING_ACTION_TYPES)
            if inner_verdict_count:
                verdict_count += inner_verdict_count
                offending_names.append(inner.name)

        if verdict_count > 1:
            return [
                ValidationError(
                    field="steps",
                    message=(
                        f"loop body has {verdict_count} verdict-bearing actions "
                        f"({', '.join(offending_names)}) with 'until:' set — this "
                        f"makes 'until:' ambiguous, since only the last "
                        f"verdict-bearing action gates the loop. Split into "
                        f"sequential loops, one review/gate per loop body."
                    ),
                    action_type=step_type,
                )
            ]
        return []

    def _validate_commit_each_iteration(
        self,
        steps: list[object],
        step_type: str,
    ) -> list[ValidationError]:
        """Reject ``commit_each_iteration: true`` when the body already
        commits (a phase-shaped inner step commits on every iteration
        unconditionally), which would otherwise commit twice per round.
        """
        offending_names = [
            inner.name
            for inner, action_types in self._walk_valid_inner_action_types(steps)
            if _COMMIT_ACTION_TYPE in action_types
        ]
        if offending_names:
            return [
                ValidationError(
                    field="commit_each_iteration",
                    message=(
                        f"loop body already commits via {', '.join(offending_names)} "
                        f"(phase steps commit each iteration automatically) — "
                        f"remove 'commit_each_iteration' from the loop config"
                    ),
                    action_type=step_type,
                )
            ]
        return []

    def body_steps(self, config: StepConfig) -> list[StepConfig]:
        """The steps each iteration runs."""
        return self.inner_steps(config)

    def inner_steps(self, config: StepConfig) -> list[StepConfig]:
        raw: object = config.config.get("steps", [])
        if not isinstance(raw, list):
            return []
        raw_list = cast(list[object], raw)
        return unpack_inner_steps([cast(dict[str, object], s) for s in raw_list if isinstance(s, dict)])

    def needs_context_forge(self, config: StepConfig) -> bool:
        """A loop needs Context Forge when a step in its body does."""
        return any_step_needs_context_forge(self.body_steps(config))

    def expand(self, config: StepConfig) -> list[tuple[str, dict[str, object]]]:
        """Return empty — executor handles iteration via _execute_loop_body."""
        return []


register_step_type(StepTypeName.LOOP, LoopStepType())
