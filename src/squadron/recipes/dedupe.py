"""Group the duplicate findings of a reviewer run twice (slice 435, D4-D7).

Run 1's kept CONCERN/FAIL findings are labeled ``A1, A2...`` and run 2's ``B1, B2...``,
rendered below the ``dedupe`` template's instructions in the measured script's format
(``20261129-dedupe/dedupe_spike.py``), and sent in one call with no tools. The reply's
groups are validated (D7) and each group becomes one finding (D6). No provider code: the
review call is injected.
"""

from __future__ import annotations

import re
from collections.abc import Awaitable, Callable, Mapping, Sequence
from dataclasses import dataclass, replace

from pydantic import BaseModel, StrictStr, ValidationError

from squadron.metrology.recall_run_models import RecallFinding
from squadron.metrology.recipe_review_models import DedupeMember
from squadron.recipes.comb_call import ReviewCall, StageModel
from squadron.review.models import ReviewFinding, ReviewResult, Severity
from squadron.review.templates import ReviewTemplate

#: Label prefix per repeat, in the measured prompt's terms.
RUN_PREFIXES = {1: "A", 2: "B"}
#: Highest first: the representative of a group has the highest severity (D6).
_SEVERITY_RANK = {Severity.FAIL: 0, Severity.CONCERN: 1, Severity.NOTE: 2, Severity.PASS: 3}
_JSON_OBJECT = re.compile(r"\{.*\}", re.DOTALL)

#: A parsed reply: groups of call labels, each of two or more.
LabelGroups = tuple[tuple[str, ...], ...]


class DedupeReplyError(Exception):
    """The dedupe reply cannot be used (D7); ``reason`` names the failure."""

    def __init__(self, reason: str) -> None:
        super().__init__(reason)
        self.reason = reason


@dataclass(frozen=True)
class LabeledFinding:
    """One finding as sent to the dedupe call: its label, its member identity, its text."""

    label: str
    member: DedupeMember
    finding: RecallFinding


def label_findings(
    run1: Sequence[RecallFinding], run2: Sequence[RecallFinding]
) -> tuple[LabeledFinding, ...]:
    """``A1, A2...`` for run 1's findings and ``B1, B2...`` for run 2's, in their order."""
    labeled: list[LabeledFinding] = []
    for repeat, findings in ((1, run1), (2, run2)):
        prefix = RUN_PREFIXES[repeat]
        for number, finding in enumerate(findings, start=1):
            member = DedupeMember(repeat=repeat, finding_id=finding.finding_id)
            labeled.append(LabeledFinding(f"{prefix}{number}", member, finding))
    return tuple(labeled)


def render_labeled_findings(labeled: Sequence[LabeledFinding]) -> str:
    """The measured script's finding blocks, joined by a newline."""
    blocks = [
        f"{item.label} [{item.finding.severity}] {item.finding.title}\n"
        f"  location: {item.finding.location}\n  {' '.join(item.finding.description.split())}\n"
        for item in labeled
    ]
    return "\n".join(blocks)


class _DedupeReply(BaseModel):
    """The reply's JSON object: label groups (the measured prompt's shape)."""

    groups: list[list[StrictStr]]


def parse_groups(reply: str, labels: Mapping[str, DedupeMember]) -> LabelGroups:
    """The groups in *reply*, from its first ``{`` to its last ``}``; D7 failures raise."""
    found = _JSON_OBJECT.search(reply)
    if found is None:
        raise DedupeReplyError("the reply holds no JSON object")
    try:
        parsed = _DedupeReply.model_validate_json(found.group(0))
    except ValidationError as exc:
        raise DedupeReplyError(f"the reply is not a groups object: {_first_error(exc)}") from exc
    seen: set[str] = set()
    return tuple(_checked_group(tuple(group), labels, seen) for group in parsed.groups)


def _first_error(exc: ValidationError) -> str:
    error = exc.errors()[0]
    location = ".".join(str(part) for part in error["loc"])
    return f"{location}: {error['msg']}" if location else str(error["msg"])


def _checked_group(
    group: tuple[str, ...], labels: Mapping[str, DedupeMember], seen: set[str]
) -> tuple[str, ...]:
    for label in group:
        if label not in labels:
            raise DedupeReplyError(f"label {label} names no finding")
        if label in seen:
            raise DedupeReplyError(f"label {label} is in two groups or twice in one")
        seen.add(label)
    if len(group) < 2:
        raise DedupeReplyError(f"group {list(group)} has fewer than two labels")
    if len({labels[label].repeat for label in group}) < 2:
        raise DedupeReplyError(f"group {list(group)} holds findings from one run only")
    return group


def _label_order(
    member: DedupeMember, sources: Mapping[int, Mapping[str, ReviewFinding]]
) -> tuple[int, int]:
    """Where *member*'s label falls: run 1 before run 2, then position in the run."""
    return (member.repeat, list(sources[member.repeat]).index(member.finding_id))


def _rank(
    member: DedupeMember, sources: Mapping[int, Mapping[str, ReviewFinding]]
) -> tuple[int, int, int]:
    severity = _SEVERITY_RANK[sources[member.repeat][member.finding_id].severity]
    return (severity, *_label_order(member, sources))


def representative(
    group: Sequence[DedupeMember], sources: Mapping[int, Mapping[str, ReviewFinding]]
) -> DedupeMember:
    """The member a group is shown as (D6): highest severity, then lower run, then earlier."""
    return min(group, key=lambda member: _rank(member, sources))


def merge_group(
    group: Sequence[DedupeMember], sources: Mapping[int, Mapping[str, ReviewFinding]]
) -> ReviewFinding:
    """One finding for *group* (D6): the representative, naming every other member."""
    chosen = representative(group, sources)
    kept = sources[chosen.repeat][chosen.finding_id]
    also = [
        _also_raised(member, sources[member.repeat][member.finding_id])
        for member in group
        if member != chosen
    ]
    return replace(
        kept,
        description="\n\n".join([kept.description, "\n".join(also)]),
        conflicts_with=_merged_conflict(group, sources, merged_is_fail=kept.severity is Severity.FAIL),
    )


def _merged_conflict(
    group: Sequence[DedupeMember],
    sources: Mapping[int, Mapping[str, ReviewFinding]],
    *,
    merged_is_fail: bool,
) -> str | None:
    """The merged finding's tag (slice 438 D6): the first tagged member's, in label order.

    A FAIL group takes it only from a FAIL member, so a group pauses a loop exactly
    when one of its members would alone. A non-FAIL group keeps any member's tag.
    """
    for member in sorted(group, key=lambda m: _label_order(m, sources)):
        finding = sources[member.repeat][member.finding_id]
        eligible = finding.severity is Severity.FAIL or not merged_is_fail
        if eligible and finding.conflicts_with:
            return finding.conflicts_with
    return None


def _also_raised(member: DedupeMember, finding: ReviewFinding) -> str:
    return f'Also raised in run {member.repeat}: "{finding.title}" ({finding.location})'


@dataclass(frozen=True)
class DedupeCallResult:
    """One dedupe call's result and its parse: the groups, or why they cannot be used."""

    result: ReviewResult
    parsed: LabelGroups | DedupeReplyError


async def call_dedupe(
    *,
    template: ReviewTemplate,
    labeled: Sequence[LabeledFinding],
    model: StageModel,
    review_call: ReviewCall,
) -> DedupeCallResult:
    """Send *labeled* to the dedupe model with no tools; parse its groups."""
    result = await review_call(
        template,
        {"findings": render_labeled_findings(labeled)},
        profile=model.profile,
        model=model.model,
        no_tools=True,
        allowed_tools=[],
        effort=model.effort,
        alias=model.alias,
        max_output_tokens=model.max_output_tokens,
    )
    labels = {item.label: item.member for item in labeled}
    try:
        parsed: LabelGroups | DedupeReplyError = parse_groups(result.raw_output, labels)
    except DedupeReplyError as exc:
        # D7: an unusable reply is a stage failure the caller records, not an abort.
        parsed = exc
    return DedupeCallResult(result=result, parsed=parsed)


DedupeCall = Callable[..., Awaitable[DedupeCallResult]]
