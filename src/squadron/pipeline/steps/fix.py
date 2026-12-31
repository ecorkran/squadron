"""Fix step type: fix an issue with a test, a change, the gates and one commit (slice 423 D1).

Expands to ``fix-context`` (issue text, preconditions, prompt), ``dispatch`` (the agent)
and ``commit`` with the ``fix`` subject (the checked report becomes one commit). An optional
``review`` key (slice 429 D4), shaped as ``implement``'s is, adds a review of that commit.
"""

from __future__ import annotations

import re
from typing import cast

from squadron.pipeline.actions import ActionType
from squadron.pipeline.commit_plan import SUBJECT_PARAM, CommitSubject
from squadron.pipeline.dispatch_keys import path_error
from squadron.pipeline.fix_issue import parse_issue_ref
from squadron.pipeline.fix_keys import (
    COMMIT_TO_PARAM,
    COMMIT_TO_VALUES,
    ISSUE_FILE_PARAM,
    ISSUE_PARAM,
    OUTSIDE_TEXT_PARAM,
    OUTSIDE_TEXT_VALUES,
)
from squadron.pipeline.models import StepConfig, ValidationError
from squadron.pipeline.producer_only import config_without_keys
from squadron.pipeline.step_effort import EFFORT_KEY, forwarded_effort
from squadron.pipeline.steps import StepTypeName, register_step_type
from squadron.pipeline.steps.phase import RULES_STEP_PARAM

MODEL_KEY = "model"
REVIEW_KEY = "review"
_ALLOWED_KEYS = frozenset(
    {
        ISSUE_PARAM,
        MODEL_KEY,
        EFFORT_KEY,
        ISSUE_FILE_PARAM,
        COMMIT_TO_PARAM,
        OUTSIDE_TEXT_PARAM,
        REVIEW_KEY,
    }
)
# A value that is exactly one ``{name}`` token is a param still to be bound (the loader
# validates before params are bound); the resolved value is checked when the action runs.
_PLACEHOLDER = re.compile(r"\{[A-Za-z0-9_.\-]+\}")


def _is_placeholder(value: object) -> bool:
    return isinstance(value, str) and _PLACEHOLDER.fullmatch(value.strip()) is not None


def _review_problem(review: object) -> str | None:
    """Why *review* is not a template name or a dict with a ``template`` key, if it is not."""
    if isinstance(review, dict):
        if "template" not in cast(dict[str, object], review):
            return "review dict must contain 'template' key"
        return None
    if not isinstance(review, str):
        return "'review' must be a string or dict with 'template' key"
    return None


def _review_config(review: object) -> dict[str, object]:
    """The review action's config. ``slice`` is always ``None``: a fix has no slice, and
    a pipeline ``slice`` param must not reach this review (slice 429 D4)."""
    if isinstance(review, str):
        return {"template": review, "model": None, "slice": None}
    review_dict = cast(dict[str, object], review)
    return {
        "template": review_dict["template"],
        "model": review_dict.get("model"),
        "slice": None,
        **forwarded_effort(review_dict),
    }


class FixStepType:
    """Step type that expands to ``fix-context``, ``dispatch`` and a ``fix`` commit."""

    @property
    def step_type(self) -> str:
        return StepTypeName.FIX

    @property
    def known_keys(self) -> frozenset[str]:
        return _ALLOWED_KEYS

    def validate(self, config: StepConfig) -> list[ValidationError]:
        cfg = config.config
        errors: list[ValidationError] = []

        for key in (ISSUE_PARAM, COMMIT_TO_PARAM):
            if key not in cfg:
                errors.append(self._error(key, f"'{key}' is required"))
        if ISSUE_PARAM in cfg and not _is_placeholder(cfg[ISSUE_PARAM]):
            try:
                parse_issue_ref(str(cfg[ISSUE_PARAM]))
            except ValueError as exc:
                errors.append(self._error(ISSUE_PARAM, str(exc)))
        choices = ((COMMIT_TO_PARAM, COMMIT_TO_VALUES), (OUTSIDE_TEXT_PARAM, OUTSIDE_TEXT_VALUES))
        for key, allowed in choices:
            value = cfg.get(key)
            if value is not None and not _is_placeholder(value) and value not in allowed:
                errors.append(self._error(key, f"'{value}' is not one of {list(allowed)}"))
        errors.extend(self._validate_issue_file(cfg))
        model = cfg.get(MODEL_KEY)
        if model is not None and not isinstance(model, str):
            errors.append(self._error(MODEL_KEY, f"'{MODEL_KEY}' must be a string, got {model!r}"))
        if REVIEW_KEY in cfg and (problem := _review_problem(cfg[REVIEW_KEY])) is not None:
            errors.append(self._error(REVIEW_KEY, problem))
        for key in sorted(set(cfg) - _ALLOWED_KEYS):
            errors.append(self._error(key, f"unknown key '{key}'; fix accepts {sorted(_ALLOWED_KEYS)}"))
        return errors

    def _validate_issue_file(self, cfg: dict[str, object]) -> list[ValidationError]:
        value = cfg.get(ISSUE_FILE_PARAM)
        if value is None or _is_placeholder(value):
            return []
        if not isinstance(value, str):
            return [self._error(ISSUE_FILE_PARAM, f"'{ISSUE_FILE_PARAM}' must be a string")]
        # An empty value is the documented fetch mode, not a missing path.
        if value and (problem := path_error(value)) is not None:
            return [self._error(ISSUE_FILE_PARAM, f"'{ISSUE_FILE_PARAM}': {problem}")]
        return []

    def needs_context_forge(self, config: StepConfig) -> bool:
        """False: cf is read only under ``commit-to: target``, where reading it fails the
        action with a clear message, so a ``current`` run in a bare repository needs none."""
        return False

    def expand(self, config: StepConfig) -> list[tuple[str, dict[str, object]]]:
        cfg = config.config
        context_params: dict[str, object] = {
            ISSUE_PARAM: cfg[ISSUE_PARAM],
            COMMIT_TO_PARAM: cfg[COMMIT_TO_PARAM],
        }
        for key in (ISSUE_FILE_PARAM, OUTSIDE_TEXT_PARAM):
            if key in cfg:
                context_params[key] = cfg[key]
        actions: list[tuple[str, dict[str, object]]] = [
            (ActionType.FIX_CONTEXT, context_params),
            # RULES_STEP_PARAM marks the dispatch as a write step (Codex runs it
            # workspace-write) and picks the project rules a fix gets (#330).
            (
                ActionType.DISPATCH,
                {
                    MODEL_KEY: cfg.get(MODEL_KEY),
                    RULES_STEP_PARAM: StepTypeName.FIX,
                    **forwarded_effort(cfg),
                },
            ),
            (ActionType.COMMIT, {SUBJECT_PARAM: CommitSubject.FIX}),
        ]
        if REVIEW_KEY in cfg:
            # After the fix commit, because the review reads its diff from commits.
            actions.append((ActionType.REVIEW, _review_config(cfg[REVIEW_KEY])))
        return actions

    def producer_only_config(self, config: StepConfig) -> StepConfig:
        """A copy of *config* without its review (slice 424 D2, slice 429 D4): the
        producer-only arm stops at the fix commit."""
        return config_without_keys(config, (REVIEW_KEY,))

    def _error(self, field: str, message: str) -> ValidationError:
        return ValidationError(field=field, message=message, action_type=self.step_type)


register_step_type(StepTypeName.FIX, FixStepType())
