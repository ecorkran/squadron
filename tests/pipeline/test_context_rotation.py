"""Rotation instructions and prompt (slice 951 D5, D6)."""

from __future__ import annotations

from pathlib import Path
from unittest.mock import patch

import pytest

from squadron.config.keys import COMPACT_TEMPLATE_KEY
from squadron.config.manager import set_config
from squadron.pipeline.context_rotation import (
    ROTATION_KEEP,
    ROTATION_NOTICE,
    rotation_instructions,
    rotation_prompt,
)
from squadron.providers.errors import ProviderError

PARAMS: dict[str, object] = {"slice": "951"}
USER_TEMPLATE = """\
name: house
description: a user template
instructions: |
  Summarise slice {slice} for the next session.
suffix: |
  USER-SUFFIX-WAIT-FOR-THE-HUMAN
"""
# Text only a built-in template's suffix carries (minimal-sdk.yaml).
BUILTIN_SUFFIX_TEXT = "Acknowledge this context restore"


@pytest.fixture(autouse=True)
def _config(patch_config_paths: dict[str, Path]) -> None:
    """Config reads go to temp files, so the developer's own settings never leak in."""


class TestRotationInstructions:
    def test_default_template_has_no_keep_slot_and_still_gets_the_keep_block(self) -> None:
        text = rotation_instructions(PARAMS, ".")

        assert text.endswith(ROTATION_KEEP)
        assert "{keep_section}" not in text
        assert "951" in text  # the step's params render the template

    def test_a_configured_template_with_a_suffix_sends_no_suffix(self) -> None:
        set_config(COMPACT_TEMPLATE_KEY, "minimal-sdk")

        text = rotation_instructions(PARAMS, ".")

        assert text.endswith(ROTATION_KEEP)
        assert BUILTIN_SUFFIX_TEXT not in text
        assert "{keep_section}" not in text

    def test_a_user_template_of_the_configured_name_is_used(self, tmp_path: Path) -> None:
        (tmp_path / "house.yaml").write_text(USER_TEMPLATE)
        set_config(COMPACT_TEMPLATE_KEY, "house")

        with patch(
            "squadron.pipeline.compaction_templates._user_compaction_dir", return_value=tmp_path
        ):
            text = rotation_instructions(PARAMS, ".")

        assert text.startswith("Summarise slice 951 for the next session.")
        assert text.endswith(ROTATION_KEEP)
        assert "USER-SUFFIX" not in text

    def test_a_missing_template_raises_naming_it(self) -> None:
        set_config(COMPACT_TEMPLATE_KEY, "no-such-template")

        with pytest.raises(ProviderError, match="no-such-template"):
            rotation_instructions(PARAMS, ".")

    def test_given_params_replace_the_context_forge_lookup(self) -> None:
        with patch(
            "squadron.pipeline.summary_render.gather_cf_params",
            side_effect=AssertionError("must not be consulted"),
        ):
            rotation_instructions(PARAMS, ".")

    def test_a_placeholder_with_no_param_renders_as_its_own_text(self) -> None:
        text = rotation_instructions({}, ".")

        assert "{slice}" in text


class TestRotationPrompt:
    def test_equal_prompts_give_the_step_prompt_once(self) -> None:
        prompt = rotation_prompt("do the work", interrupted="do the work")

        assert prompt == f"{ROTATION_NOTICE}\n\ndo the work"
        assert prompt.count("do the work") == 1

    def test_a_continuation_prompt_follows_the_step_prompt(self) -> None:
        prompt = rotation_prompt("do the work", interrupted="finish the unchecked items")

        assert prompt == f"{ROTATION_NOTICE}\n\ndo the work\n\nfinish the unchecked items"

    def test_the_notice_points_at_git_and_forbids_redoing_checked_items(self) -> None:
        assert "git status" in ROTATION_NOTICE
        assert "Do not redo them" in ROTATION_NOTICE
