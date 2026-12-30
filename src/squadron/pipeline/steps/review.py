"""Review step type — standalone review with optional checkpoint."""

from __future__ import annotations

from squadron.pipeline.actions.checkpoint import CheckpointTrigger
from squadron.pipeline.models import StepConfig, ValidationError
from squadron.pipeline.step_effort import EFFORT_KEY, forwarded_effort
from squadron.pipeline.steps import StepTypeName, register_step_type
from squadron.pipeline.steps.utils import validate_allowed_tools, validate_round_scope
from squadron.review.rounds.scope import ROUND_SCOPE_KEY

_KNOWN_KEYS = frozenset(
    {
        "template",
        "model",
        EFFORT_KEY,
        "slice",
        "judge",
        "allowed_tools",
        "checkpoint",
        ROUND_SCOPE_KEY,
    }
)


class ReviewStepType:
    """Step type that expands to a review action and optional checkpoint."""

    @property
    def known_keys(self) -> frozenset[str]:
        return _KNOWN_KEYS

    @property
    def step_type(self) -> str:
        return StepTypeName.REVIEW

    def validate(self, config: StepConfig) -> list[ValidationError]:
        errors: list[ValidationError] = []
        cfg = config.config

        if "template" not in cfg:
            errors.append(
                ValidationError(
                    field="template",
                    message="'template' is required",
                    action_type=self.step_type,
                )
            )

        checkpoint = cfg.get("checkpoint")
        if checkpoint is not None:
            valid_triggers = [t.value for t in CheckpointTrigger]
            if checkpoint not in valid_triggers:
                errors.append(
                    ValidationError(
                        field="checkpoint",
                        message=(
                            f"'{checkpoint}' is not a valid checkpoint trigger. "
                            f"Valid values: {valid_triggers}"
                        ),
                        action_type=self.step_type,
                    )
                )

        model = cfg.get("model")
        if model is not None and not isinstance(model, str):
            errors.append(
                ValidationError(
                    field="model",
                    message="'model' must be a string",
                    action_type=self.step_type,
                )
            )

        errors.extend(validate_allowed_tools(config, self.step_type))
        errors.extend(
            validate_round_scope(
                cfg, step_name=config.name, field=ROUND_SCOPE_KEY, action_type=self.step_type
            )
        )

        return errors

    def needs_context_forge(self, config: StepConfig) -> bool:
        """Only a review of a slice reads Context Forge (slice 429 D4).

        The slice is this step's own ``slice`` config, never a pipeline param: a review
        with none reviews a diff or files and needs no project, so it runs in a
        repository that is not a cf project. ``sq run`` checks cf before the first step.
        """
        return "slice" in config.config

    def expand(self, config: StepConfig) -> list[tuple[str, dict[str, object]]]:
        cfg = config.config

        # ``slice`` is always written, ``None`` when the step has none: the action's params
        # are the pipeline's merged under its config, so an absent key would let a pipeline
        # ``slice`` param reach a review that is not about a slice (slice 429 D4).
        review_dict: dict[str, object] = {
            "template": cfg["template"],
            "model": cfg.get("model"),
            "slice": cfg.get("slice"),
        }
        if "judge" in cfg:
            review_dict["judge"] = cfg["judge"]
        if "allowed_tools" in cfg:
            review_dict["allowed_tools"] = cfg["allowed_tools"]
        if ROUND_SCOPE_KEY in cfg:
            review_dict[ROUND_SCOPE_KEY] = cfg[ROUND_SCOPE_KEY]
        review_dict.update(forwarded_effort(cfg))

        actions: list[tuple[str, dict[str, object]]] = [
            ("review", review_dict),
        ]

        if "checkpoint" in cfg:
            actions.append(("checkpoint", {"trigger": cfg["checkpoint"]}))

        return actions


register_step_type(StepTypeName.REVIEW, ReviewStepType())
