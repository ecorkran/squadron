"""The review key that turns on the round rules (954 D4). A leaf module: imports nothing."""

from __future__ import annotations

from enum import StrEnum

#: The review config key (a pipeline review step, or a phase step's embedded ``review:``).
ROUND_SCOPE_KEY = "round_scope"


class RoundScope(StrEnum):
    """What a code review's rounds look at."""

    #: Today's behavior: every review sees the whole diff and gates on every finding.
    WHOLE = "whole"
    #: Findings outside the change do not gate; later rounds see only the last revise's
    #: changes and are told the earlier findings.
    CHANGES = "changes"
    #: Only the code no review of the slice has read, and nothing when there is none (204 D2).
    UNREVIEWED = "unreviewed"
