"""The ``effort`` key as a pipeline file has it (slice 958 D2).

Unlike other unknown keys, an ``effort`` nothing reads is an error in every run and not
only with ``--strict``: it would be a quiet drop. What the file cannot say, because a
param has no value yet or a model is not known, is left to ``effort_check``.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from typing import cast

from squadron.core.models import Effort
from squadron.models.aliases import EffortRefusedError
from squadron.pipeline.executor import resolve_placeholders
from squadron.pipeline.loader import body_steps
from squadron.pipeline.loop_resolve import RESOLVE_KEY
from squadron.pipeline.models import REQUIRED_PARAM, StepConfig, ValidationError
from squadron.pipeline.step_effort import EFFORT_KEY, asked_effort
from squadron.pipeline.steps import StepTypeName, get_step_type, list_step_types

# The step keys whose mapping may hold a level of its own: a step's review and the
# dispatch a loop resolves its last notes with.
_NESTED_CONFIG_KEYS = ("review", RESOLVE_KEY)


def possible_levels(raw: object, defaults: Mapping[str, object]) -> list[Effort | None]:
    """The levels a step whose ``effort`` is ``raw`` may run at, its default first.

    One entry for a literal. A ``{param}`` can be set with ``-p``, so it may be any level.
    A bad level reads as none here; ``effort_key_errors`` reports it.
    """
    try:
        default = asked_effort({EFFORT_KEY: _filled(raw, defaults)}, EFFORT_KEY)
    except EffortRefusedError:
        default = None
    return [default, *Effort] if has_placeholder(raw) else [default]


def effort_key_errors(
    steps: Sequence[StepConfig], defaults: Mapping[str, object]
) -> list[ValidationError]:
    """One error per ``effort`` that nothing reads or that names no level, at any depth."""
    registered = list_step_types()
    errors: list[ValidationError] = []
    for step in steps:
        if step.step_type not in registered:
            continue  # an error elsewhere
        step_impl = get_step_type(step.step_type)
        errors.extend(_step_errors(step, step_impl.known_keys, defaults))
        errors.extend(effort_key_errors(body_steps(step_impl, step), defaults))
    return errors


def _step_errors(
    step: StepConfig, known_keys: frozenset[str], defaults: Mapping[str, object]
) -> list[ValidationError]:
    problems: list[tuple[str, str]] = []
    if EFFORT_KEY in step.config:
        problem = _misplaced(step, known_keys) or _bad_level(step.config[EFFORT_KEY], defaults)
        if problem is not None:
            problems.append((EFFORT_KEY, problem))
    for key in _NESTED_CONFIG_KEYS:
        nested = step.config.get(key)
        if key not in known_keys or not isinstance(nested, dict):
            continue
        problem = _bad_level(cast(dict[str, object], nested).get(EFFORT_KEY), defaults)
        if problem is not None:
            problems.append((f"{key}.{EFFORT_KEY}", problem))
    return [
        ValidationError(
            field=f"steps[{step.name}].{field}", message=message, action_type=step.step_type
        )
        for field, message in problems
    ]


def _misplaced(step: StepConfig, known_keys: frozenset[str]) -> str | None:
    if EFFORT_KEY not in known_keys:
        return f"'{EFFORT_KEY}' has no effect on a {step.step_type} step"
    if step.step_type == StepTypeName.SUMMARY and step.config.get("restore") is True:
        return f"'{EFFORT_KEY}' has no effect on a {step.step_type} step with 'restore: true'"
    return None


def _bad_level(raw: object, defaults: Mapping[str, object]) -> str | None:
    value = _filled(raw, defaults)
    if has_placeholder(value):
        return None
    try:
        asked_effort({EFFORT_KEY: value}, EFFORT_KEY)
    except EffortRefusedError as exc:
        # The caller reports every problem of the file at once.
        return str(exc)
    return None


def _filled(raw: object, defaults: Mapping[str, object]) -> object:
    known = {name: value for name, value in defaults.items() if value != REQUIRED_PARAM}
    return resolve_placeholders({EFFORT_KEY: raw}, known)[EFFORT_KEY]


def has_placeholder(value: object) -> bool:
    return isinstance(value, str) and "{" in value
