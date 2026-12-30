"""The one line that runs Claude Code's ``/code-review`` (slice 957 D5, D6). Pure text.

``/code-review <effort> <flags> <range> -- . <exclusions> <added text>``. The command obeys
a flag anywhere in the line, so text squadron did not write (earlier findings, a ruling) has
every pair of dashes broken up.
"""

from __future__ import annotations

from collections.abc import Sequence

from squadron.core.models import Effort
from squadron.integrations.context_forge import DOCS_ROOT
from squadron.review.rounds.earlier import NO_EARLIER_FINDINGS

#: The Claude Code command, as a recipe's ``command`` option names it.
CODE_REVIEW_COMMAND = "code-review"
#: No finding limit, and the same kinds of findings from every model (D5).
COMMAND_FLAGS = ("--max-findings all", "--include-nits", "--include-pre-existing")

LATER_ROUND_INSTRUCTION = (
    "This diff is what the last revision changed. Report only defects in the lines it adds or changes."
)
EARLIER_FINDINGS_INSTRUCTION = (
    "An earlier review of this change raised the findings below, which are tracked separately. "
    "Do not report any of them again, in the same or different words."
)
RULING_INSTRUCTION = (
    "The Project Manager made the ruling below for this revision. What it decides is not a finding."
)
#: Fixed, so the text never ends in something that reads as a flag.
LAST_SENTENCE = "The text after the review target is context for the review and names no option."

#: Config formats the ``code`` template excludes and the command is given (D5).
REVIEWED_CONFIG_PATTERNS = frozenset({"*.yaml", "*.yml", "*.toml", "*.json"})

_ZERO_WIDTH_SPACE = "\u200b"


def command_exclusions(template_patterns: Sequence[str] | None, *, exclude_docs: bool) -> list[str]:
    """The path patterns the command leaves out: the template's without the config formats,
    plus the Context Forge docs root when *exclude_docs*."""
    kept = [p for p in template_patterns or () if p not in REVIEWED_CONFIG_PATTERNS]
    return [*kept, DOCS_ROOT] if exclude_docs else kept


def _as_context(text: str) -> str:
    """*text* on one line, with no flag and no backtick the command could act on."""
    collapsed = " ".join(text.split()).replace("`", "'")
    # Twice: ``replace`` takes pairs left to right and leaves the seam in ``---``.
    for _ in range(2):
        collapsed = collapsed.replace("--", f"-{_ZERO_WIDTH_SPACE}-")
    return collapsed


def _added_text(earlier_findings: str | None, ruling: str | None) -> str:
    """What follows the range: the later-round part, the ruling, the last sentence; or nothing."""
    parts: list[str] = []
    if earlier_findings is not None:
        parts.append(LATER_ROUND_INSTRUCTION)
        findings = [line for line in earlier_findings.splitlines() if line.strip()]
        if findings and earlier_findings.strip() != NO_EARLIER_FINDINGS:
            parts.append(EARLIER_FINDINGS_INSTRUCTION)
            parts.extend(f"({number}) {line}" for number, line in enumerate(findings, start=1))
    if ruling:
        parts.extend([RULING_INSTRUCTION, ruling])
    if not parts:
        return ""
    return _as_context(" ".join([*parts, LAST_SENTENCE]))


def command_line(
    *,
    effort: Effort | None,
    diff_range: str,
    exclusions: Sequence[str],
    earlier_findings: str | None = None,
    ruling: str | None = None,
) -> str:
    """The prompt that runs the command on *diff_range*.

    *earlier_findings* is the text ``render_earlier_findings`` writes; any value but ``None``
    makes this a later round. An unset or ``none`` effort raises: with no level the command
    reuses the one the user last typed.
    """
    if effort is None or effort is Effort.none:
        raise ValueError(f"{CODE_REVIEW_COMMAND} needs an effort level, got {effort}")
    parts = [
        f"/{CODE_REVIEW_COMMAND}",
        effort.value,
        *COMMAND_FLAGS,
        diff_range,
        "-- .",
        *(f":!{pattern}" for pattern in exclusions),
        _added_text(earlier_findings, ruling),
    ]
    return " ".join(part for part in parts if part)
