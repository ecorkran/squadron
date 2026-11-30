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
