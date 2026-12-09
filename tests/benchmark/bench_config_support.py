"""A producer config as a replay records it (moved from report_support)."""

from __future__ import annotations

from typing import Any

from squadron.metrology.replay_models import ProducerConfigRef


def config(alias: str, **update: Any) -> ProducerConfigRef:
    """A config as the replay records it; ``update`` changes one identity field."""
    base: dict[str, Any] = {
        "alias": alias,
        "model": f"{alias}-model",
        "profile": "sdk",
        "effort_sent": "high",
        "tool_use": True,
        "max_output_tokens": None,
    }
    base.update(update)
    return ProducerConfigRef(**base)
