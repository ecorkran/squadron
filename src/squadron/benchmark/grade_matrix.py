"""A config's identity as a row key (slice 420 D6).

Rows are keyed by model, profile, effort sent, ``tool_use`` and ``max_output_tokens``; the alias
is a label, never a key. The public report and the pair builders read it.
"""

from __future__ import annotations

import json
from dataclasses import dataclass

from squadron.metrology.benchmark_replay_models import ImplementationReplay
from squadron.metrology.replay_models import ProducerConfigRef


@dataclass(frozen=True)
class RowKey:
    """A config's identity as 420 D6 states it; ``prompt`` is set only on a split row."""

    model: str
    profile: str | None
    effort_sent: str | None
    tool_use: bool | None
    max_output_tokens: int | None
    prompt: str | None = None

    @property
    def identity_text(self) -> str:
        """Canonical JSON of the identity, the string a pair's seed is derived from."""
        return json.dumps(
            [
                self.model,
                self.profile,
                self.effort_sent,
                self.tool_use,
                self.max_output_tokens,
                self.prompt,
            ]
        )


def row_key_of(replay: ImplementationReplay) -> RowKey:
    """The row a replay belongs to: its config's identity without the prompt (420 D6)."""
    return row_key_of_config(replay.config)


def row_key_of_config(config: ProducerConfigRef) -> RowKey:
    """The row a config names, before any replay of it exists."""
    return RowKey(
        config.model, config.profile, config.effort_sent, config.tool_use, config.max_output_tokens
    )
