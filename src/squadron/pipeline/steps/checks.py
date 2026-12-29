"""Checks step type — run the project's configured commands (slice 204 D4).

``- checks:`` takes no keys: the commands come from the project's ``.squadron.toml``.
"""

from __future__ import annotations

from squadron.pipeline.actions import ActionType
from squadron.pipeline.models import StepConfig, ValidationError
from squadron.pipeline.steps import StepTypeName, register_step_type


class ChecksStepType:
    """Step type that expands to a single ``checks`` action."""

    @property
    def step_type(self) -> str:
        return StepTypeName.CHECKS

    @property
    def known_keys(self) -> frozenset[str]:
        return frozenset()

    def validate(self, config: StepConfig) -> list[ValidationError]:
        return [
            ValidationError(
                field=key, message=f"unknown key '{key}'; checks takes none", action_type=self.step_type
            )
            for key in sorted(config.config)
        ]

    def needs_context_forge(self, config: StepConfig) -> bool:
        """The commands and their record need git only."""
        return False

    def expand(self, config: StepConfig) -> list[tuple[str, dict[str, object]]]:
        return [(ActionType.CHECKS, {})]


register_step_type(StepTypeName.CHECKS, ChecksStepType())
