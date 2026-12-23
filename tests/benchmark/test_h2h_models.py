"""The head-to-head report says what each alias ran as."""

from __future__ import annotations

from types import SimpleNamespace
from typing import Any, cast

from squadron.benchmark.h2h_footer import _models  # pyright: ignore[reportPrivateUsage]
from squadron.metrology.replay_models import JudgeRef, ProducerConfigRef


def test_models_name_the_model_and_effort_of_every_writer_and_judge() -> None:
    writer = ProducerConfigRef(alias="opus", model="claude-opus-5-5", profile="sdk", effort_sent="high")
    judge = JudgeRef(alias="sol-r", model="openai/gpt-6.1-sol", prompt_hash="p")
    comparable = SimpleNamespace(
        replays=[("r1", SimpleNamespace(config=writer)), ("r2", SimpleNamespace(config=writer))],
        judgments=[SimpleNamespace(judge=judge)],
        over_size=[],
    )
    assert _models(cast(Any, comparable)) == (
        "opus = claude-opus-5-5 (high)",
        "sol-r = openai/gpt-6.1-sol (default effort)",
    )
