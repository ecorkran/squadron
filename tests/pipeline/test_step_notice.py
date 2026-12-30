"""The pipeline step notice (audit 2026-12-22 F01)."""

from __future__ import annotations

from squadron.pipeline.step_notice import PIPELINE_STEP_NOTICE, with_pipeline_step_notice
from squadron.pr.tasks import block_reasons_sentence


def test_the_notice_does_not_invite_every_stuck_step_to_ask() -> None:
    assert "If you cannot continue without an answer, ask" not in PIPELINE_STEP_NOTICE


def test_the_notice_allows_a_question_only_for_the_five_reasons() -> None:
    assert "Decide what you can" in PIPELINE_STEP_NOTICE
    assert f"End on a question only when going on needs {block_reasons_sentence()}" in (
        PIPELINE_STEP_NOTICE
    )


def test_the_notice_opens_the_prompt() -> None:
    assert with_pipeline_step_notice("do it") == f"{PIPELINE_STEP_NOTICE}\n\ndo it"
