"""A parent-conflict ruling in a review's system prompt (slice 438 D7)."""

from __future__ import annotations

from unittest.mock import patch

import pytest

from squadron.providers.profiles import ProviderProfile
from squadron.review.review_client import (
    NO_TOOLS_NOTICE,
    assemble_system_prompt,
    run_review_with_profile,
)
from tests.review.test_review_client import (  # pyright: ignore[reportPrivateUsage]
    _make_mock_provider,
    _make_template,
)

_P = "squadron.review.review_client"
_RULING = "The parent wins."
_SECTION = (
    "\n\n## Project Manager's Ruling for This Revision\n\n"
    f"{_RULING}\n\n"
    "What this ruling decides is not a finding."
)


def test_a_ruling_follows_the_rules_block() -> None:
    before = assemble_system_prompt(_make_template(), "Use tabs.")

    ruled = assemble_system_prompt(_make_template(), "Use tabs.", ruling=_RULING)

    assert before.endswith("Use tabs.")
    assert ruled == before + _SECTION


def test_without_a_ruling_the_prompt_is_unchanged() -> None:
    before = assemble_system_prompt(_make_template(), "Use tabs.")

    assert assemble_system_prompt(_make_template(), "Use tabs.", ruling=None) == before
    assert "Ruling" not in before


def test_the_no_tools_notice_stays_last() -> None:
    ruled = assemble_system_prompt(_make_template(), None, no_tools=True, ruling=_RULING)

    assert ruled.endswith(_SECTION + NO_TOOLS_NOTICE)


@pytest.mark.asyncio
async def test_the_review_call_sends_the_ruling() -> None:
    with (
        patch(f"{_P}.get_profile") as mock_get_profile,
        patch(f"{_P}.get_provider", return_value=_make_mock_provider()),
        patch(f"{_P}.ensure_provider_loaded"),
    ):
        mock_get_profile.return_value = ProviderProfile(
            name="openai", provider="openai", api_key_env="OPENAI_API_KEY"
        )
        result = await run_review_with_profile(
            _make_template(model="test-model"),
            {"input": "x"},
            profile="openai",
            model="test-model",
            verbosity=2,
            ruling=_RULING,
        )

    assert result.system_prompt is not None
    assert _SECTION in result.system_prompt
