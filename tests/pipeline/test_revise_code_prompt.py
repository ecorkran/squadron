"""The code revise step keeps the slice's plan when a finding argues with it."""

from __future__ import annotations

from typing import cast

import pytest
import yaml

from squadron.data import data_dir

_REVISE_LOOP = "revise-code"
_CODE_PIPELINES = ("P6", "P56", "P456", "implement", "implement-plan")


def _revise_config(name: str) -> dict[str, object]:
    """The dispatch config of the one code revise loop in pipeline *name*, at any depth."""
    found: list[dict[str, object]] = []

    def walk(value: object) -> None:
        if isinstance(value, dict):
            node = cast(dict[str, object], value)
            loop = node.get("loop")
            if isinstance(loop, dict):
                config = cast(dict[str, object], loop)
                if config.get("name") == _REVISE_LOOP:
                    steps = cast(list[dict[str, dict[str, object]]], config["steps"])
                    found.extend(step["dispatch"] for step in steps if "dispatch" in step)
            for child in node.values():
                walk(child)
        elif isinstance(value, list):
            for child in cast(list[object], value):
                walk(child)

    text = (data_dir() / "pipelines" / f"{name}.yaml").read_text(encoding="utf-8")
    walk(yaml.safe_load(text)["steps"])
    (config,) = found
    return config


@pytest.mark.parametrize("name", _CODE_PIPELINES)
def test_a_finding_that_contradicts_the_plan_is_answered_intended(name: str) -> None:
    config = _revise_config(name)
    assert config["feedback"] == "review"
    prompt = str(config["prompt"])
    assert "The slice design and task file are binding" in prompt
    assert "answer that finding `intended`" in prompt
    assert "Never edit the design or task file to make a finding's fix fit" in prompt


def test_the_code_pipelines_carry_the_same_revise_prompt() -> None:
    assert len({str(_revise_config(name)["prompt"]) for name in _CODE_PIPELINES}) == 1
