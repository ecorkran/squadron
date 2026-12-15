"""Tests for ReviewTemplate dataclass, YAML loader, and template registry."""

from __future__ import annotations

from pathlib import Path
from typing import cast

import pytest

from squadron.providers.sdk.settings import REVIEW_SETTING_SOURCES
from squadron.review.models import TemplateValidationError
from squadron.review.templates import (
    InputDef,
    ReviewTemplate,
    TemplateOutput,
    clear_registry,
    get_template,
    list_templates,
    load_template,
    register_template,
)

# -- Fixtures ---------------------------------------------------------------

VALID_YAML = """\
name: test-template
description: A test template
system_prompt: You are a reviewer.
allowed_tools: [Read, Glob]
permission_mode: bypassPermissions
setting_sources: null
inputs:
  required:
    - name: input
      description: File to review
  optional:
    - name: cwd
      description: Working directory
      default: "."
prompt_template: |
  Review the file at {input} in directory {cwd}.
"""

BOTH_PROMPT_YAML = """\
name: bad
description: Both prompt fields
system_prompt: x
allowed_tools: []
permission_mode: bypassPermissions
prompt_template: "hello {input}"
prompt_builder: some.module.func
inputs:
  required: []
"""

NEITHER_PROMPT_YAML = """\
name: bad
description: Neither prompt field
system_prompt: x
allowed_tools: []
permission_mode: bypassPermissions
inputs:
  required: []
"""

BUILDER_YAML = """\
name: builder-test
description: Uses prompt_builder
system_prompt: You review code.
allowed_tools: [Read]
permission_mode: bypassPermissions
inputs:
  required: []
prompt_builder: squadron.review.tests_helpers.sample_builder
"""

JUDGE_YAML = """\
name: judge-template
description: A judge template
system_prompt: You are a judge.
allowed_tools: [Read]
permission_mode: bypassPermissions
judge:
  pass_floor: 80
  concerns_floor: 40
inputs:
  required: []
prompt_template: "judge this: {input}"
"""


# -- Helper for prompt_builder tests ----------------------------------------
# We need a real importable function. Create a mini module in-memory.


def _write_yaml(tmp_path: Path, content: str) -> Path:
    p = tmp_path / "template.yaml"
    p.write_text(content)
    return p


# -- Tests -------------------------------------------------------------------


class TestLoadTemplate:
    """Test load_template with valid and invalid YAML."""

    def test_valid_inline_yaml(self, tmp_path: Path) -> None:
        path = _write_yaml(tmp_path, VALID_YAML)
        t = load_template(path)

        assert t.name == "test-template"
        assert t.description == "A test template"
        assert t.system_prompt.strip() == "You are a reviewer."
        assert t.allowed_tools == ["Read", "Glob"]
        assert t.permission_mode == "bypassPermissions"
        assert t.setting_sources == list(REVIEW_SETTING_SOURCES)
        assert len(t.required_inputs) == 1
        assert t.required_inputs[0].name == "input"
        assert len(t.optional_inputs) == 1
        assert t.optional_inputs[0].default == "."
        assert t.prompt_template is not None
        assert t.prompt_builder is None
        assert t.model is None  # no model in YAML → None

    def test_exclusion_fields_default_to_none(self, tmp_path: Path) -> None:
        path = _write_yaml(tmp_path, VALID_YAML)
        t = load_template(path)
        assert t.diff_exclude_patterns is None
        assert t.tool_exclude_patterns is None

    def test_tool_exclude_patterns_parsed_from_yaml(self, tmp_path: Path) -> None:
        yaml_with_excludes = VALID_YAML.replace(
            "permission_mode: bypassPermissions",
            "permission_mode: bypassPermissions\n"
            "tool_exclude_patterns:\n"
            "  - project-documents/user/reviews\n"
            "  - some/other/dir",
        )
        path = _write_yaml(tmp_path, yaml_with_excludes)
        t = load_template(path)
        assert t.tool_exclude_patterns == ["project-documents/user/reviews", "some/other/dir"]

    def test_tool_and_diff_exclusions_do_not_bleed_into_each_other(self, tmp_path: Path) -> None:
        """The two lists are independent — one was written by copying the other (#94).

        A template declaring only one must leave the other None, in both directions. A loader
        that reuses the wrong key populates both from one declaration and the exclusion
        silently applies where it was never asked for.
        """
        tool_only = VALID_YAML.replace(
            "permission_mode: bypassPermissions",
            "permission_mode: bypassPermissions\ntool_exclude_patterns: [reviews]",
        )
        diff_only = VALID_YAML.replace(
            "permission_mode: bypassPermissions",
            "permission_mode: bypassPermissions\ndiff_exclude_patterns: ['*.md']",
        )

        t_tool = load_template(_write_yaml(tmp_path, tool_only))
        assert t_tool.tool_exclude_patterns == ["reviews"]
        assert t_tool.diff_exclude_patterns is None

        t_diff = load_template(_write_yaml(tmp_path, diff_only))
        assert t_diff.diff_exclude_patterns == ["*.md"]
        assert t_diff.tool_exclude_patterns is None

    def test_profile_field_parsed_from_yaml(self, tmp_path: Path) -> None:
        yaml_with_profile = VALID_YAML.replace(
            "permission_mode: bypassPermissions",
            "permission_mode: bypassPermissions\nprofile: openrouter",
        )
        path = _write_yaml(tmp_path, yaml_with_profile)
        t = load_template(path)
        assert t.profile == "openrouter"

    def test_profile_field_defaults_to_none(self, tmp_path: Path) -> None:
        path = _write_yaml(tmp_path, VALID_YAML)
        t = load_template(path)
        assert t.profile is None

    def test_review_template_has_profile_attribute(self) -> None:
        t = ReviewTemplate(
            name="t",
            description="d",
            system_prompt="s",
            allowed_tools=[],
            permission_mode="bypassPermissions",
            setting_sources=list(REVIEW_SETTING_SOURCES),
            required_inputs=[],
            optional_inputs=[],
            prompt_template="hello",
            profile="sdk",
        )
        assert t.profile == "sdk"

    def test_model_field_parsed_from_yaml(self, tmp_path: Path) -> None:
        yaml_with_model = VALID_YAML.replace(
            "permission_mode: bypassPermissions",
            "permission_mode: bypassPermissions\nmodel: opus",
        )
        path = _write_yaml(tmp_path, yaml_with_model)
        t = load_template(path)
        assert t.model == "opus"

    def test_build_prompt_with_template(self, tmp_path: Path) -> None:
        path = _write_yaml(tmp_path, VALID_YAML)
        t = load_template(path)
        prompt = t.build_prompt({"input": "file.md", "cwd": "/project"})
        assert "file.md" in prompt
        assert "/project" in prompt

    def test_both_prompt_fields_raises(self, tmp_path: Path) -> None:
        path = _write_yaml(tmp_path, BOTH_PROMPT_YAML)
        with pytest.raises(TemplateValidationError, match="both"):
            load_template(path)

    def test_neither_prompt_field_raises(self, tmp_path: Path) -> None:
        path = _write_yaml(tmp_path, NEITHER_PROMPT_YAML)
        with pytest.raises(TemplateValidationError, match="must specify"):
            load_template(path)

    def test_prompt_builder_resolution(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
        """Test prompt_builder dotted-path resolution with a real function."""
        import types

        # Create a temporary module with a sample builder
        mod = types.ModuleType("squadron.review.tests_helpers")
        mod.sample_builder = lambda inputs: f"reviewing {inputs.get('cwd', '.')}"  # type: ignore[attr-defined]
        import sys

        monkeypatch.setitem(sys.modules, "squadron.review.tests_helpers", mod)

        path = _write_yaml(tmp_path, BUILDER_YAML)
        t = load_template(path)
        assert t.prompt_builder is not None
        assert callable(t.prompt_builder)
        result = t.build_prompt({"cwd": "/test"})
        assert result == "reviewing /test"

    def test_unresolvable_builder_raises(self, tmp_path: Path) -> None:
        yaml_content = """\
name: bad-builder
description: Unresolvable builder
system_prompt: x
allowed_tools: []
permission_mode: bypassPermissions
inputs:
  required: []
prompt_builder: nonexistent.module.func
"""
        path = _write_yaml(tmp_path, yaml_content)
        with pytest.raises(TemplateValidationError, match="Cannot import"):
            load_template(path)

    def test_judge_block_parsed_from_yaml(self, tmp_path: Path) -> None:
        path = _write_yaml(tmp_path, JUDGE_YAML)
        t = load_template(path)
        assert t.is_judge is True
        assert t.judge == {"pass_floor": 80, "concerns_floor": 40}

    def test_no_judge_block_yields_not_judge(self, tmp_path: Path) -> None:
        path = _write_yaml(tmp_path, VALID_YAML)
        t = load_template(path)
        assert t.is_judge is False
        assert t.judge is None

    def test_normalize_categories_defaults_to_false(self, tmp_path: Path) -> None:
        assert load_template(_write_yaml(tmp_path, VALID_YAML)).normalize_categories is False

    def test_normalize_categories_true_is_read(self, tmp_path: Path) -> None:
        path = _write_yaml(tmp_path, VALID_YAML + "normalize_categories: true\n")

        assert load_template(path).normalize_categories is True

    @pytest.mark.parametrize("value", ['"yes"', "1", "[true]"])
    def test_non_bool_normalize_categories_fails_to_load(self, tmp_path: Path, value: str) -> None:
        path = _write_yaml(tmp_path, VALID_YAML + f"normalize_categories: {value}\n")

        with pytest.raises(TemplateValidationError, match="normalize_categories"):
            load_template(path)

    def test_output_defaults_to_review(self, tmp_path: Path) -> None:
        assert load_template(_write_yaml(tmp_path, VALID_YAML)).output is TemplateOutput.REVIEW

    def test_output_decisions_is_read(self, tmp_path: Path) -> None:
        path = _write_yaml(tmp_path, VALID_YAML + "output: decisions\n")

        assert load_template(path).output is TemplateOutput.DECISIONS

    @pytest.mark.parametrize("value", ['"verdict"', "1", "[decisions]"])
    def test_unknown_output_fails_to_load(self, tmp_path: Path, value: str) -> None:
        path = _write_yaml(tmp_path, VALID_YAML + f"output: {value}\n")

        with pytest.raises(TemplateValidationError, match="output must be one of"):
            load_template(path)


class TestBuildPrompt:
    """Test ReviewTemplate.build_prompt edge cases."""

    def test_raises_when_neither_set(self) -> None:
        t = ReviewTemplate(
            name="empty",
            description="No prompt",
            system_prompt="x",
            allowed_tools=[],
            permission_mode="bypassPermissions",
            setting_sources=list(REVIEW_SETTING_SOURCES),
            required_inputs=[],
            optional_inputs=[],
        )
        with pytest.raises(ValueError, match="neither"):
            t.build_prompt({})


class TestIsJudge:
    """Test ReviewTemplate.is_judge computed property."""

    def test_without_judge_kwarg(self) -> None:
        t = ReviewTemplate(
            name="standard",
            description="d",
            system_prompt="s",
            allowed_tools=[],
            permission_mode="bypassPermissions",
            setting_sources=list(REVIEW_SETTING_SOURCES),
            required_inputs=[],
            optional_inputs=[],
            prompt_template="hello",
        )
        assert t.is_judge is False

    def test_with_judge_kwarg(self) -> None:
        t = ReviewTemplate(
            name="judge",
            description="d",
            system_prompt="s",
            allowed_tools=[],
            permission_mode="bypassPermissions",
            setting_sources=list(REVIEW_SETTING_SOURCES),
            required_inputs=[],
            optional_inputs=[],
            prompt_template="hello",
            judge={"pass_floor": 75, "concerns_floor": 50},
        )
        assert t.is_judge is True


class TestRegistry:
    """Test template registry operations."""

    @pytest.fixture(autouse=True)
    def _clean_registry(self) -> None:
        clear_registry()

    def test_register_and_get(self) -> None:
        t = ReviewTemplate(
            name="my-template",
            description="Test",
            system_prompt="x",
            allowed_tools=[],
            permission_mode="bypassPermissions",
            setting_sources=list(REVIEW_SETTING_SOURCES),
            required_inputs=[],
            optional_inputs=[],
            prompt_template="hello",
        )
        register_template(t)
        assert get_template("my-template") is t

    def test_get_missing_returns_none(self) -> None:
        assert get_template("nonexistent") is None

    def test_list_templates(self) -> None:
        for name in ("a", "b", "c"):
            register_template(
                ReviewTemplate(
                    name=name,
                    description=f"Template {name}",
                    system_prompt="x",
                    allowed_tools=[],
                    permission_mode="bypassPermissions",
                    setting_sources=list(REVIEW_SETTING_SOURCES),
                    required_inputs=[],
                    optional_inputs=[],
                    prompt_template="hello",
                )
            )
        templates = list_templates()
        assert len(templates) == 3
        names = {t.name for t in templates}
        assert names == {"a", "b", "c"}


class TestInputDef:
    """Test InputDef dataclass."""

    def test_with_default(self) -> None:
        i = InputDef(name="cwd", description="Working dir", default=".")
        assert i.default == "."

    def test_without_default(self) -> None:
        i = InputDef(name="input", description="File to review")
        assert i.default is None


# ---------------------------------------------------------------------------
# T8: Prompt hardening present in all three builtin templates
# ---------------------------------------------------------------------------


class TestBuiltinTemplateHardening:
    """Test that all three builtin templates have the CRITICAL consistency block."""

    @pytest.fixture(autouse=True)
    def _load(self) -> None:
        from squadron.review.templates import load_all_templates

        load_all_templates()

    def _get(self, name: str) -> ReviewTemplate:
        t = get_template(name)
        assert t is not None, f"Template '{name}' not found"
        return t

    def test_slice_template_has_consistency_instruction(self) -> None:
        t = self._get("slice")
        assert "CRITICAL" in t.system_prompt

    def test_tasks_template_has_consistency_instruction(self) -> None:
        t = self._get("tasks")
        assert "CRITICAL" in t.system_prompt

    def test_code_template_has_consistency_instruction(self) -> None:
        t = self._get("code")
        assert "CRITICAL" in t.system_prompt

    def test_all_four_templates_registered(self) -> None:
        """load_all_templates registers all four expected template names."""
        for name in ("code", "slice", "tasks", "arch"):
            t = get_template(name)
            assert t is not None, f"Template '{name}' not registered"


# ---------------------------------------------------------------------------
# 302: built-in judge templates (judge.tasks-vs-slice, judge.slice-vs-arch)
# ---------------------------------------------------------------------------

# Single source of truth for each judge template's default thresholds, so the
# per-template checks below and the cross-template differentiation check
# reference the same values instead of repeating them as bare literals.
JUDGE_TEMPLATE_THRESHOLDS: dict[str, dict[str, int]] = {
    "judge.tasks-vs-slice": {"pass_floor": 78, "concerns_floor": 55},
    "judge.slice-vs-arch": {"pass_floor": 82, "concerns_floor": 60},
}


@pytest.mark.parametrize("template_name", list(JUDGE_TEMPLATE_THRESHOLDS))
class TestBuiltinJudgeTemplates:
    """Test each built-in judge template loads with the correct shape."""

    @pytest.fixture(autouse=True)
    def _load(self) -> None:
        from squadron.review.templates import load_all_templates

        load_all_templates()

    def _get(self, template_name: str) -> ReviewTemplate:
        t = get_template(template_name)
        assert t is not None, f"Template '{template_name}' not found"
        return t

    def test_is_judge(self, template_name: str) -> None:
        assert self._get(template_name).is_judge is True

    def test_default_thresholds(self, template_name: str) -> None:
        assert self._get(template_name).judge == JUDGE_TEMPLATE_THRESHOLDS[template_name]

    def test_required_inputs(self, template_name: str) -> None:
        names = {i.name for i in self._get(template_name).required_inputs}
        assert names == {"input", "against"}

    def test_registered_in_list_templates(self, template_name: str) -> None:
        names = {t.name for t in list_templates()}
        assert template_name in names


def test_findings_addressed_judge_answers_in_status_lines_not_a_review() -> None:
    """Its reply is status lines. As a review-output template, every judge call would
    be followed by a second turn asking for a review (found in the 954 walkthrough)."""
    from squadron.review.addressed.judge import JUDGE_TEMPLATE_NAME
    from squadron.review.templates import load_all_templates

    load_all_templates()
    template = get_template(JUDGE_TEMPLATE_NAME)
    assert template is not None
    assert template.output is TemplateOutput.DECISIONS


def test_judge_template_default_thresholds_differ_by_ground_truth_strength() -> None:
    """Ground-truth-strength differentiation: judge.slice-vs-arch's pass_floor
    must be stricter than judge.tasks-vs-slice's — regression guard for the
    LLD's differentiated-thresholds requirement."""
    from squadron.review.templates import load_all_templates

    load_all_templates()
    slice_vs_arch = get_template("judge.slice-vs-arch")
    tasks_vs_slice = get_template("judge.tasks-vs-slice")
    assert slice_vs_arch is not None
    assert tasks_vs_slice is not None
    assert slice_vs_arch.judge is not None
    assert tasks_vs_slice.judge is not None
    assert (
        slice_vs_arch.judge["pass_floor"]
        == JUDGE_TEMPLATE_THRESHOLDS["judge.slice-vs-arch"]["pass_floor"]
    )
    assert (
        tasks_vs_slice.judge["pass_floor"]
        == JUDGE_TEMPLATE_THRESHOLDS["judge.tasks-vs-slice"]["pass_floor"]
    )
    assert cast(float, slice_vs_arch.judge["pass_floor"]) > cast(
        float, tasks_vs_slice.judge["pass_floor"]
    )


# ---------------------------------------------------------------------------
# Slice 917 Part 3: the required-format specimen is fenced (#91, #25)
# ---------------------------------------------------------------------------

_SPECIMEN_TEMPLATES = [
    "code.yaml",
    "slice.yaml",
    "tasks.yaml",
    "arch.yaml",
    "judge-slice-vs-arch.yaml",
    "judge-tasks-vs-slice.yaml",
]


@pytest.mark.parametrize("template_file", _SPECIMEN_TEMPLATES)
def test_specimen_does_not_parse_as_a_finding(template_file: str) -> None:
    """A template's own instructions must not read as review findings.

    When a model restates the required format before using it, that echo is
    parsed like any other text. Fencing the specimen makes it invisible to
    the scan, so a template whose specimen still parses would reintroduce the
    phantom findings of #91.
    """
    import yaml

    from squadron.review.parsers import parse_review_output

    path = Path(__file__).parents[2] / "src/squadron/data/templates" / template_file
    loaded = yaml.safe_load(path.read_text(encoding="utf-8"))
    system_prompt = str(loaded["system_prompt"])

    result = parse_review_output(system_prompt, "slice", {})

    assert result.findings == []
    assert result.finding_scan is not None
    assert result.finding_scan.surviving == 0


@pytest.mark.parametrize("template_file", _SPECIMEN_TEMPLATES)
def test_specimen_is_inside_a_fence(template_file: str) -> None:
    """Pins the mechanism, not just the outcome.

    The specimen currently uses a severity alternation that the finding regex
    happens not to match, so the previous test would pass even unfenced. The
    fence is what holds when a model substitutes a real severity.
    """
    import yaml

    from squadron.review.parsers import parse_review_output

    path = Path(__file__).parents[2] / "src/squadron/data/templates" / template_file
    loaded = yaml.safe_load(path.read_text(encoding="utf-8"))
    system_prompt = str(loaded["system_prompt"])
    assert "Finding title" in system_prompt

    # Substituting a real severity is what a model actually echoes, and it is
    # what the fence has to stop. Unfenced, this parses as a finding.
    substituted = system_prompt.replace("### [PASS|CONCERN|FAIL]", "### [CONCERN]")
    result = parse_review_output(substituted, "slice", {})

    assert result.findings == []
    assert result.finding_scan is not None
    assert result.finding_scan.total > 0
    assert result.finding_scan.in_fences == result.finding_scan.total


class TestSettingSourcesResolution:
    """Slice 932 D10: a review never inherits None."""

    @pytest.mark.parametrize(
        "yaml_path",
        sorted((Path(__file__).parents[2] / "src/squadron/data/templates").glob("*.yaml")),
        ids=lambda p: p.stem,
    )
    def test_no_builtin_template_loads_claude_settings(self, yaml_path: Path) -> None:
        """Squadron injects conventions and rules itself; the CLI must not load them again."""
        assert load_template(yaml_path).setting_sources == []

    @pytest.mark.parametrize(
        ("line", "expected"),
        [
            ("", list(REVIEW_SETTING_SOURCES)),
            ("setting_sources: null\n", list(REVIEW_SETTING_SOURCES)),
            ("setting_sources: []\n", []),
            ("setting_sources: [user, project]\n", ["user", "project"]),
        ],
        ids=["missing", "null", "empty-stays-empty", "explicit"],
    )
    def test_custom_template_resolution(self, tmp_path: Path, line: str, expected: list[str]) -> None:
        text = VALID_YAML.replace("setting_sources: null\n", line)
        assert load_template(_write_yaml(tmp_path, text)).setting_sources == expected

    def test_non_list_value_is_rejected(self, tmp_path: Path) -> None:
        text = VALID_YAML.replace("setting_sources: null", "setting_sources: project")
        with pytest.raises(TemplateValidationError, match="setting_sources must be a list"):
            load_template(_write_yaml(tmp_path, text))
