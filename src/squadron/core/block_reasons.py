"""The only reasons work may pause on the Project Manager (the guide's rules/general.md, "BLOCKED").

One definition: the ``BLOCKED:`` classifier, the implement prompt, the step notice,
the checkpoint text and the reviewer criterion are all built from it. It lives in
``core`` so the review engine can use it without depending on ``pr`` or ``pipeline``.
"""

from __future__ import annotations

from enum import StrEnum
from typing import Final

#: The word an implementing agent writes under a task it cannot finish alone.
BLOCKED_MARKER = "BLOCKED"


class BlockReason(StrEnum):
    """Why only the Project Manager can unblock a task: the guide's five reasons
    (rules/general.md, "BLOCKED"). A marker that names none of them does not pause a run.
    """

    SPEND = "spend"  # spending money beyond what is already authorized
    ACCESS = "access"  # credentials or access the agent does not have
    RELEASE = "release"  # an unauthorized deploy, release, or merge or push to main
    IRREVERSIBLE = "irreversible"  # an action that cannot be undone
    CONTRACT = "contract"  # a change of scope, or of another slice's or repo's contract


#: Each reason in the guide's words, addressed to the agent. The one definition every
#: prompt that lists the reasons is built from.
BLOCK_REASON_WORDING: Final[dict[BlockReason, str]] = {
    BlockReason.SPEND: "spending money beyond what is already authorized",
    BlockReason.ACCESS: "credentials or access you do not have",
    BlockReason.RELEASE: (
        "a deploy, a release, or a merge or push to `main` that nobody has authorized"
    ),
    BlockReason.IRREVERSIBLE: "an action that cannot be undone",
    BlockReason.CONTRACT: "a change of scope, or of another slice's or repo's contract",
}


def block_reasons_sentence() -> str:
    """The five reasons as one clause: ``a; b; c; d; or e`` (no closing period)."""
    *first, last = BLOCK_REASON_WORDING.values()
    return f"{'; '.join(first)}; or {last}"
