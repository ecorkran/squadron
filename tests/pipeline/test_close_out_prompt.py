"""The task close-out prompt of the implement pipelines (issue 189; audit 2026-12-22, 05 T1)."""

from __future__ import annotations

from typing import cast

import pytest
import yaml

from squadron.data import data_dir

_CLOSE_OUT_STEP = "close-out"
_CLOSE_OUT_PIPELINES = ("P6", "P56", "P456", "implement", "implement-plan")


def _close_out_prompt(name: str) -> str:
    """The prompt of the one close-out dispatch in pipeline *name*, at any depth."""
    found: list[str] = []

    def walk(value: object) -> None:
        if isinstance(value, dict):
            node = cast(dict[str, object], value)
            dispatch = node.get("dispatch")
            if isinstance(dispatch, dict):
                config = cast(dict[str, object], dispatch)
                if config.get("name") == _CLOSE_OUT_STEP:
                    found.append(str(config["prompt"]))
            for child in node.values():
                walk(child)
        elif isinstance(value, list):
            for child in cast(list[object], value):
                walk(child)

    text = (data_dir() / "pipelines" / f"{name}.yaml").read_text(encoding="utf-8")
    walk(yaml.safe_load(text)["steps"])
    (prompt,) = found
    return prompt


@pytest.mark.parametrize("name", _CLOSE_OUT_PIPELINES)
def test_an_item_with_nothing_in_the_diff_is_verified_by_its_result(name: str) -> None:
    prompt = _close_out_prompt(name)
    assert "check off ONLY the items the diff shows" not in prompt
    assert "cannot verify in the diff" not in prompt
    assert "leaves nothing in the diff" in prompt
    assert "a test run, a walkthrough step, opening a pull request" in prompt
    assert "one line under it saying what was run and what it showed" in prompt


@pytest.mark.parametrize("name", _CLOSE_OUT_PIPELINES)
def test_nothing_is_checked_off_on_trust(name: str) -> None:
    assert "Never check off an item you have not verified" in _close_out_prompt(name)


@pytest.mark.parametrize("name", _CLOSE_OUT_PIPELINES)
def test_an_item_stays_open_for_the_project_manager_only_for_the_five_reasons(name: str) -> None:
    prompt = _close_out_prompt(name)
    assert "a point that needs the Project Manager" not in prompt
    for reason in (
        "spending money beyond what is authorized",
        "credentials or access you do not have",
        "a merge or push to main that nobody has authorized",
        "an action that cannot be undone",
        "a change of scope, or of another slice's or repo's contract",
    ):
        assert reason in prompt


def test_the_five_pipelines_carry_the_same_close_out_prompt() -> None:
    assert len({_close_out_prompt(name) for name in _CLOSE_OUT_PIPELINES}) == 1
