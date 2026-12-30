"""Group the duplicate findings of two reviewer runs (slice 435, D4-D7).

The runs are one reviewer run twice, or two reviewers run once each. The first run's kept
CONCERN/FAIL findings are labeled ``A1, A2...`` and the second's ``B1, B2...``,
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

#: Label prefix of the first and the second run, in the measured prompt's terms.
RUN_PREFIXES = ("A", "B")
#: Highest first: the representative of a group has the highest severity (D6).
_SEVERITY_RANK = {Severity.FAIL: 0, Severity.CONCERN: 1, Severity.NOTE: 2, Severity.PASS: 3}
_JSON_OBJECT = re.compile(r"\{.*\}", re.DOTALL)

#: A parsed reply: groups of call labels, each of two or more.
LabelGroups = tuple[tuple[str, ...], ...]
#: One reviewer run: the reviewer and which of its runs.
RunKey = tuple[str | None, int]
#: Each run's own findings by finding id, the runs in recipe order.
RunSources = Mapping[RunKey, Mapping[str, ReviewFinding]]


def run_key(member: DedupeMember) -> RunKey:
    """The run *member* came from."""
    return (member.reviewer, member.repeat)


class DedupeReplyError(Exception):
    """The dedupe reply cannot be used (D7); ``reason`` names the failure."""

    def __init__(self, reason: str) -> None:
        super().__init__(reason)
        self.reason = reason


@dataclass(frozen=True)
class DedupeRun:
    """One reviewer run's kept findings, as the dedupe call gets them."""

    reviewer: str
    repeat: int
    findings: Sequence[RecallFinding]


@dataclass(frozen=True)
class LabeledFinding:
    """One finding as sent to the dedupe call: its label, its member identity, its text."""

    label: str
    member: DedupeMember
    finding: RecallFinding


def label_findings(first: DedupeRun, second: DedupeRun) -> tuple[LabeledFinding, ...]:
    """``A1, A2...`` for the first run's findings and ``B1, B2...`` for the second's, in order."""
    labeled: list[LabeledFinding] = []
    for prefix, run in zip(RUN_PREFIXES, (first, second), strict=True):
        for number, finding in enumerate(run.findings, start=1):
            member = DedupeMember(
                reviewer=run.reviewer, repeat=run.repeat, finding_id=finding.finding_id
            )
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
    if len({run_key(labels[label]) for label in group}) < 2:
        raise DedupeReplyError(f"group {list(group)} holds findings from one run only")
    return group


def _source(member: DedupeMember, sources: RunSources) -> ReviewFinding:
    return sources[run_key(member)][member.finding_id]


def _label_order(member: DedupeMember, sources: RunSources) -> tuple[int, int]:
    """Where *member*'s label falls: first run before second, then position in the run."""
    run = run_key(member)
    return (list(sources).index(run), list(sources[run]).index(member.finding_id))


def representative(group: Sequence[DedupeMember], sources: RunSources) -> DedupeMember:
    """The member a group is shown as (D6): highest severity, then first run, then earlier."""
    return min(
        group,
        key=lambda member: (
            _SEVERITY_RANK[_source(member, sources).severity],
            *_label_order(member, sources),
        ),
    )


def merge_group(
    group: Sequence[DedupeMember], sources: RunSources, marked: ReviewFinding
) -> ReviewFinding:
    """One finding for *group* (D6): *marked*, its representative as the review shows it, then
    every other member's title, location and whole description, so a wrong merge hides nothing."""
    chosen = representative(group, sources)
    also = [_also_raised(member, group, sources) for member in group if member != chosen]
    return replace(
        marked,
        description="\n\n".join([marked.description, *also]),
        conflicts_with=_merged_conflict(
            group, sources, merged_is_fail=marked.severity is Severity.FAIL
        ),
    )


def _merged_conflict(
    group: Sequence[DedupeMember], sources: RunSources, *, merged_is_fail: bool
) -> str | None:
    """The merged finding's tag (slice 438 D6): the first tagged member's, in label order.

    A FAIL group takes it only from a FAIL member, so a group pauses a loop exactly
    when one of its members would alone. A non-FAIL group keeps any member's tag.
    """
    for member in sorted(group, key=lambda m: _label_order(m, sources)):
        finding = _source(member, sources)
        eligible = finding.severity is Severity.FAIL or not merged_is_fail
        if eligible and finding.conflicts_with:
            return finding.conflicts_with
    return None


def _also_raised(member: DedupeMember, group: Sequence[DedupeMember], sources: RunSources) -> str:
    # A group always spans both runs, so one reviewer means that reviewer ran twice.
    one_reviewer = len({other.reviewer for other in group}) == 1
    by = f"in run {member.repeat}" if one_reviewer else f"by {member.reviewer}"
    finding = _source(member, sources)
    where = f" ({finding.location})" if finding.location else ""
    return f'Also raised {by}: "{finding.title}"{where}\n\n{finding.description}'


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
