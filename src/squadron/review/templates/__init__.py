"""ReviewTemplate dataclass, YAML loader, and template registry."""

from __future__ import annotations

import importlib
from collections.abc import Callable
from dataclasses import dataclass
from enum import StrEnum
from pathlib import Path
from typing import cast

import yaml

from squadron.providers.sdk.settings import REVIEW_SETTING_SOURCES
from squadron.review.models import TemplateValidationError


class BuiltinReviewTemplate(StrEnum):
    """Names of the review templates squadron ships that code refers to by name."""

    SLICE = "slice"  # the design review
    TASKS = "tasks"
    CODE = "code"
    ARCH = "arch"


class TemplateOutput(StrEnum):
    """What a template's reply must contain. A review needs a verdict and findings; a
    decisions template (e.g. the comb) writes its own line format, so no review recovery.
    A groups template (the dedupe, slice 435 D5) answers with a JSON object; the review
    path adds nothing to its system text or its prompt."""

    REVIEW = "review"
    DECISIONS = "decisions"
    GROUPS = "groups"


@dataclass
class InputDef:
    """Definition of a template input (CLI argument)."""

    name: str
    description: str
    default: str | None = None


@dataclass
class ReviewTemplate:
    """Runtime representation of a review workflow template. Loaded from YAML."""

    name: str
    description: str
    system_prompt: str
    allowed_tools: list[str]
    permission_mode: str
    # Never None: an absent or null key resolves to REVIEW_SETTING_SOURCES.
    setting_sources: list[str]
    required_inputs: list[InputDef]
    optional_inputs: list[InputDef]
    hooks: dict[str, object] | None = None
    model: str | None = None
    profile: str | None = None
    # Two independent exclusion lists, deliberately named for what each one filters. The
    # diff list narrows the *text handed to the model*; the tool list narrows the *paths the
    # model may read for itself*. A document can be absent from the diff and still readable
    # by tool, which is exactly how a review came to grade its own predecessors (#94), so
    # conflating the two would leave that hole open.
    diff_exclude_patterns: list[str] | None = None
    tool_exclude_patterns: list[str] | None = None
    judge: dict[str, object] | None = None
    # Opt-in write-time category normalization (402 D3). Only the code template sets it.
    normalize_categories: bool = False
    # The `input` and `against` documents are the subject of the review: always injected
    # whole, whatever the run can read for itself (#382). Document templates set it.
    inject_documents: bool = False
    # The output must carry a Coverage section naming every heading of `input` (#382).
    require_coverage: bool = False
    output: TemplateOutput = TemplateOutput.REVIEW

    # Prompt construction — exactly one of these is set (validated at load time)
    prompt_template: str | None = None
    prompt_builder: Callable[[dict[str, str]], str] | None = None

    @property
    def is_judge(self) -> bool:
        """Whether this template is a judge (identified by presence of a judge: block)."""
        return self.judge is not None

    def build_prompt(self, inputs: dict[str, str]) -> str:
        """Construct the review prompt from user-supplied inputs."""
        if self.prompt_builder is not None:
            return self.prompt_builder(inputs)
        if self.prompt_template is not None:
            return self.prompt_template.format(**inputs)
        raise ValueError(f"Template '{self.name}' has neither prompt_template nor prompt_builder")


# ---------------------------------------------------------------------------
# YAML Loader
# ---------------------------------------------------------------------------


def _resolve_builder(dotted_path: str) -> Callable[[dict[str, str]], str]:
    """Resolve a dotted Python path to a callable."""
    parts = dotted_path.rsplit(".", 1)
    if len(parts) != 2:
        raise TemplateValidationError(
            f"prompt_builder must be a dotted path (module.function), got: {dotted_path}"
        )
    module_path, func_name = parts
    try:
        module = importlib.import_module(module_path)
    except ImportError as exc:
        raise TemplateValidationError(
            f"Cannot import module '{module_path}' for prompt_builder"
        ) from exc

    func = getattr(module, func_name, None)
    if func is None:
        raise TemplateValidationError(f"Module '{module_path}' has no attribute '{func_name}'")
    if not callable(func):
        raise TemplateValidationError(f"'{dotted_path}' is not callable")
    return func  # type: ignore[return-value]


def _resolve_setting_sources(raw: object) -> list[str]:
    """Absent or null → the review policy; an explicit list (``[]`` included) is kept.

    With no ``--setting-sources`` flag the CLI loads user settings too (slice 932
    D9), so a review never inherits ``None``.
    """
    if raw is None:
        return list(REVIEW_SETTING_SOURCES)
    if not isinstance(raw, list):
        raise TemplateValidationError(f"setting_sources must be a list, got {raw!r}")
    return [str(source) for source in cast(list[object], raw)]


def _resolve_bool(key: str, raw: object) -> bool:
    """Absent → False; anything but a YAML bool is an error, never coerced."""
    if raw is None:
        return False
    if not isinstance(raw, bool):
        raise TemplateValidationError(f"{key} must be true or false, got {raw!r}")
    return raw


def _resolve_output(raw: object) -> TemplateOutput:
    """Absent or null → review; any other value must name a TemplateOutput."""
    if raw is None:
        return TemplateOutput.REVIEW
    try:
        return TemplateOutput(raw)
    except ValueError as exc:
        valid = ", ".join(output.value for output in TemplateOutput)
        raise TemplateValidationError(f"output must be one of {valid}, got {raw!r}") from exc


def load_template(path: Path) -> ReviewTemplate:
    """Load a ReviewTemplate from a YAML file."""
    with open(path, encoding="utf-8") as f:
        raw = yaml.safe_load(f)

    if not isinstance(raw, dict):
        raise TemplateValidationError(f"Template file is not a YAML mapping: {path}")

    data = cast(dict[str, object], raw)

    # Validate mutually exclusive prompt fields
    has_template = "prompt_template" in data
    has_builder = "prompt_builder" in data
    if has_template and has_builder:
        raise TemplateValidationError(
            f"Template '{path}' specifies both prompt_template and prompt_builder"
        )
    if not has_template and not has_builder:
        raise TemplateValidationError(
            f"Template '{path}' must specify prompt_template or prompt_builder"
        )

    # Resolve prompt_builder to callable if specified
    builder = None
    if has_builder:
        builder = _resolve_builder(str(data["prompt_builder"]))

    # Parse input definitions
    inputs_raw = data.get("inputs", {})
    inputs_data = cast(dict[str, object], inputs_raw if isinstance(inputs_raw, dict) else {})
    req_list: list[object] = list(inputs_data.get("required") or [])  # type: ignore[arg-type]
    opt_list: list[object] = list(inputs_data.get("optional") or [])  # type: ignore[arg-type]
    required = [InputDef(**i) for i in req_list]  # type: ignore[arg-type]
    optional = [InputDef(**i) for i in opt_list]  # type: ignore[arg-type]

    setting_src = data.get("setting_sources")
    hooks_raw = data.get("hooks")
    judge_raw = data.get("judge")

    return ReviewTemplate(
        name=str(data["name"]),
        description=str(data["description"]),
        system_prompt=str(data["system_prompt"]),
        allowed_tools=list(data["allowed_tools"]),  # type: ignore[arg-type]
        permission_mode=str(data["permission_mode"]),
        setting_sources=_resolve_setting_sources(setting_src),
        required_inputs=required,
        optional_inputs=optional,
        hooks=dict(hooks_raw) if isinstance(hooks_raw, dict) else None,  # type: ignore[arg-type]
        model=str(data["model"]) if "model" in data else None,
        profile=str(data["profile"]) if "profile" in data else None,
        diff_exclude_patterns=(
            [str(p) for p in data["diff_exclude_patterns"]]  # type: ignore[union-attr]
            if "diff_exclude_patterns" in data
            else None
        ),
        tool_exclude_patterns=(
            [str(p) for p in data["tool_exclude_patterns"]]  # type: ignore[union-attr]
            if "tool_exclude_patterns" in data
            else None
        ),
        judge=dict(judge_raw) if isinstance(judge_raw, dict) else None,  # type: ignore[arg-type]
        normalize_categories=_resolve_bool("normalize_categories", data.get("normalize_categories")),
        inject_documents=_resolve_bool("inject_documents", data.get("inject_documents")),
        require_coverage=_resolve_bool("require_coverage", data.get("require_coverage")),
        output=_resolve_output(data.get("output")),
        prompt_template=(str(data["prompt_template"]) if "prompt_template" in data else None),
        prompt_builder=builder,
    )


# ---------------------------------------------------------------------------
# Template Registry
# ---------------------------------------------------------------------------

_TEMPLATES: dict[str, ReviewTemplate] = {}


def register_template(template: ReviewTemplate) -> None:
    """Register a template by name."""
    _TEMPLATES[template.name] = template


def get_template(name: str) -> ReviewTemplate | None:
    """Look up a template by name. Returns None if not found."""
    return _TEMPLATES.get(name)


def list_templates() -> list[ReviewTemplate]:
    """Return all registered templates."""
    return list(_TEMPLATES.values())


def clear_registry() -> None:
    """Remove all registered templates. Useful for testing."""
    _TEMPLATES.clear()


def user_templates_dir() -> Path:
    """Return the directory holding user review-template overrides."""
    return Path.home() / ".config" / "squadron" / "templates"


def load_all_templates(
    user_dir: Path | None = None,
) -> None:
    """Load built-in and user templates.

    Built-in templates are loaded first, then user templates from
    ~/.config/squadron/templates/. User templates with the same name
    override built-in ones.
    """
    # Built-in templates
    from squadron.data import data_dir

    builtin_dir = data_dir() / "templates"
    if builtin_dir.is_dir():
        for yaml_file in sorted(builtin_dir.glob("*.yaml")):
            template = load_template(yaml_file)
            register_template(template)

    # User templates (override built-in by name)
    user_templates = user_dir or user_templates_dir()
    if user_templates.is_dir():
        for yaml_file in sorted(user_templates.glob("*.yaml")):
            template = load_template(yaml_file)
            register_template(template)


# Backward-compatible alias
load_builtin_templates = load_all_templates
