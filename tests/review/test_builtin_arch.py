"""Tests for the slice (formerly arch) built-in review template."""

from __future__ import annotations

from pathlib import Path

import pytest

from squadron.review.templates import load_template


def _slice_yaml() -> Path:
    from squadron.data import data_dir

    return data_dir() / "templates" / "slice.yaml"


class TestArchTemplate:
    """Test slice.yaml template loading and prompt construction."""

    def test_load_template(self) -> None:
        t = load_template(_slice_yaml())
        assert t.name == "slice"
        assert "slice design review" in t.description.lower()
        assert t.allowed_tools == ["read_file", "list_files", "grep"]
        assert t.permission_mode == "bypassPermissions"
        assert t.setting_sources == []
        assert t.prompt_builder is None
        assert t.prompt_template is not None
        assert t.model == "haiku-xhigh"

    def test_required_inputs(self) -> None:
        t = load_template(_slice_yaml())
        names = [i.name for i in t.required_inputs]
        assert "input" in names
        assert "against" in names

    def test_optional_inputs(self) -> None:
        t = load_template(_slice_yaml())
        names = [i.name for i in t.optional_inputs]
        assert "cwd" in names
        cwd_def = next(i for i in t.optional_inputs if i.name == "cwd")
        assert cwd_def.default == "."

    def test_build_prompt_required_inputs(self) -> None:
        t = load_template(_slice_yaml())
        prompt = t.build_prompt({"input": "slices/105-slice.md", "against": "arch/050-arch.md"})
        assert "slices/105-slice.md" in prompt
        assert "arch/050-arch.md" in prompt

    def test_build_prompt_with_optional_cwd(self) -> None:
        t = load_template(_slice_yaml())
        prompt = t.build_prompt(
            {
                "input": "slice.md",
                "against": "arch.md",
                "cwd": "/project/root",
            }
        )
        assert "slice.md" in prompt
        assert "arch.md" in prompt


def test_slice_template_asks_for_the_conflict_tag() -> None:
    """Slice 438 D1: the design review names the file a finding contradicts."""
    assert "conflicts-with:" in load_template(_slice_yaml()).system_prompt


@pytest.mark.parametrize("name", ["tasks", "arch", "code"])
def test_other_templates_do_not_ask_for_the_conflict_tag(name: str) -> None:
    """Slice 438 D3: only design reviews tag parent conflicts."""
    template = load_template(_slice_yaml().with_name(f"{name}.yaml"))

    assert "conflicts-with" not in template.system_prompt


def _slice_prompt() -> str:
    return " ".join(load_template(_slice_yaml()).system_prompt.split())


def test_conflict_tag_is_only_for_a_change_of_scope_or_contract() -> None:
    """Audit 2026-12-22 (05 S2): a name or count that differs is the writer's to fix."""
    prompt = _slice_prompt()
    assert "would change this slice's scope or another slice's contract" in prompt
    assert "the writer changes the design to match the parent" in prompt
    assert "only for a contradiction of a named file" not in prompt


def test_a_design_step_handed_to_a_person_is_a_finding() -> None:
    """Audit 2026-12-22 (05 T5)."""
    prompt = _slice_prompt()
    assert "the design hands to a person" in prompt
    assert "the Project Manager, an operator" in prompt
    assert "an action that cannot be undone" in prompt
    assert "names the command the agent runs instead" in prompt
    assert "merges or pushes the slice branch or the target branch is a CONCERN" in prompt


@pytest.mark.parametrize("name", ["slice", "arch"])
def test_design_reviews_walk_the_design_as_the_person_who_runs_it(name: str) -> None:
    """Both levels ask it: a dead end the architecture decides is inherited by every slice."""
    prompt = " ".join(load_template(_slice_yaml().with_name(f"{name}.yaml")).system_prompt.split())
    assert "from a clean start and from an existing installation" in prompt
    assert "only a person editing files" in prompt


def test_an_architecture_review_asks_about_limits_and_what_is_written() -> None:
    prompt = " ".join(load_template(_slice_yaml().with_name("arch.yaml")).system_prompt.split())
    assert "every cap, timeout and retry limit" in prompt
    assert "What does the system write, where, and what removes it?" in prompt
