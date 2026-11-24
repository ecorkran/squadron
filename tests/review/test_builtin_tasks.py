"""Tests for the tasks built-in review template."""

from __future__ import annotations

from pathlib import Path

from squadron.review.templates import load_template


def _tasks_yaml() -> Path:
    from squadron.data import data_dir

    return data_dir() / "templates" / "tasks.yaml"


class TestTasksTemplate:
    """Test tasks.yaml template loading and prompt construction."""

    def test_load_template(self) -> None:
        t = load_template(_tasks_yaml())
        assert t.name == "tasks"
        assert "task" in t.description.lower()
        assert t.allowed_tools == ["read_file", "list_files", "grep"]
        assert t.permission_mode == "bypassPermissions"
        assert t.setting_sources == []
        assert t.prompt_builder is None
        assert t.prompt_template is not None
        assert t.model == "haiku-xhigh"

    def test_required_inputs(self) -> None:
        t = load_template(_tasks_yaml())
        names = [i.name for i in t.required_inputs]
        assert "input" in names
        assert "against" in names

    def test_build_prompt_with_required_inputs(self) -> None:
        t = load_template(_tasks_yaml())
        prompt = t.build_prompt({"input": "tasks/105-tasks.md", "against": "slices/105-slice.md"})
        assert "tasks/105-tasks.md" in prompt
        assert "slices/105-slice.md" in prompt

    def test_unnamed_test_is_a_finding_only_when_no_rule_covers_it(self) -> None:
        # Issue #402: a task file that states a rule for which tests change is not
        # failed for every test it did not list by name.
        t = load_template(_tasks_yaml())
        assert "only when no rule in the task file covers it" in " ".join(t.system_prompt.split())
