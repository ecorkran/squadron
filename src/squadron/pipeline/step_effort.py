"""The effort a pipeline step asks for (slice 958 D2).

A step writes ``effort:``; its type forwards that to the action as ``step_effort``. The
names differ because the executor merges the pipeline's params under every action's
config: a param named ``effort`` would otherwise reach the steps that did not ask.

Imports only ``core`` and ``models``, so steps, actions, classification and the pre-run
check can all use it.
"""

from __future__ import annotations

from collections.abc import Mapping
from typing import TypedDict

from squadron.core.models import Effort
from squadron.models.aliases import EffortRefusedError, parse_effort, unknown_effort_text

# The key a user writes on a step or in its ``review:`` block.
EFFORT_KEY = "effort"
# The key the step's action reads. Reserved, so no param can set it.
STEP_EFFORT_KEY = "step_effort"


def forwarded_effort(config: Mapping[str, object]) -> dict[str, object]:
    """A step's (or its ``review:`` block's) level under the action's key.

    Empty without the key, so the expanded config of a step that does not ask is unchanged.
    """
    return {STEP_EFFORT_KEY: config[EFFORT_KEY]} if EFFORT_KEY in config else {}


class EffortArgument(TypedDict, total=False):
    """The ``effort=`` argument of a resolve call; empty when no level was asked."""

    effort: Effort


def asked_effort(config: Mapping[str, object], key: str) -> Effort | None:
    """The level ``config`` asks for under ``key``; ``None`` when it asks for none.

    An empty string is "not set", so a pipeline can declare ``effort: ""`` and leave the
    choice to ``-p``. Anything else that is no level raises ``EffortRefusedError``.
    """
    raw = config.get(key)
    if raw is None or raw == "":
        return None
    level = parse_effort(raw)
    if level is None:
        raise EffortRefusedError(unknown_effort_text(raw))
    return level


def readable_effort(config: Mapping[str, object], key: str) -> Effort | None:
    """As :func:`asked_effort`, reading a value that is no level as none.

    For planning code; the check before the run or the step's own action reports the value.
    """
    try:
        return asked_effort(config, key)
    except EffortRefusedError:
        # Reported elsewhere, as above: this caller only picks a session's level.
        return None


def step_effort_argument(params: Mapping[str, object]) -> EffortArgument:
    """An action's asked level, to pass on with ``**``.

    Empty without one, so a call for a step without the key is the call it always was.
    """
    level = asked_effort(params, STEP_EFFORT_KEY)
    return {} if level is None else {"effort": level}


def require_session_effort(
    params: Mapping[str, object], step_name: str, session_effort: Effort | None
) -> None:
    """Raise ``EffortRefusedError`` when the step asks for another level than its session's.

    The check before the run refuses this too. A prompt-only run that ``sq run --resume``
    finishes does not pass that check (slice 958 D4).
    """
    level = asked_effort(params, STEP_EFFORT_KEY)
    if level is None or level == session_effort:
        return
    opened = "without an effort" if session_effort is None else f"at effort {session_effort}"
    raise EffortRefusedError(
        f"step '{step_name}' asks for effort {level}, but it shares a Claude session that "
        f"opened {opened}; one run's session has one level"
    )
