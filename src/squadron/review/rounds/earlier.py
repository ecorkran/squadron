"""Pure rules for a later review round: what stays open, what is carried (954 D6, D7).

``review/rounds/`` imports nothing from ``pipeline/``, as ``review/addressed/`` does not.
"""

from __future__ import annotations

from collections.abc import Collection, Iterable, Mapping, Sequence
from dataclasses import dataclass

from squadron.review.addressed.judge import one_line
from squadron.review.addressed.models import (
    FindingOutcome,
    FindingRecord,
    FindingStatus,
    SettlingScreen,
)
from squadron.review.addressed.screens import match_key
from squadron.review.cited_paths import UNVERIFIED_LOCATION
from squadron.review.models import ReviewFinding, Severity

#: What ``render_earlier_findings`` gives when the earlier review raised nothing.
NO_EARLIER_FINDINGS = "(none)"
#: The review input that carries that text; its presence makes the review a later round.
EARLIER_FINDINGS_INPUT = "earlier_findings"


@dataclass(frozen=True)
class EarlierFinding:
    """One finding of the earlier review, as the "Earlier findings" table lists it."""

    #: The id the finding has in the earlier review.
    finding_id: str
    severity: str
    location: str
    title: str
    open: bool
    #: The screen or judge that decided it; ``None`` when nothing did (the judge failed
    #: or gave no status line).
    screen: SettlingScreen | None
    note: str | None


def is_open(
    outcome: FindingOutcome | None, record: FindingRecord, new_gating_ids: Collection[str]
) -> bool:
    """Whether an earlier finding stays open (D6's status table).

    Open is the fail-closed direction: only a verified ``addressed`` closes a finding,
    and a ``moved`` whose successor does not gate in this round. A finding with no
    outcome is open. ``addressed`` on a record whose location is ``unverified`` stays
    open, since ``verify_outcomes`` cannot check the file the round was meant to touch.
    """
    if outcome is None:
        return True
    match outcome.status:
        case FindingStatus.ADDRESSED:
            return record.malformed or record.location == UNVERIFIED_LOCATION
        case FindingStatus.MOVED:
            return outcome.successor_id is None or outcome.successor_id not in new_gating_ids
        case FindingStatus.UNADDRESSED | FindingStatus.DISPUTED:
            return True


def repeat_ids(
    new_records: Sequence[FindingRecord],
    earlier_records: Sequence[FindingRecord],
    exact_match_outcomes: Iterable[FindingOutcome],
) -> set[str]:
    """Ids of new findings that repeat an earlier finding the exact-match screen settled.

    The reviewer raised it again despite the instruction not to: the earlier finding is
    carried and the new one dropped, so one finding is never listed twice.
    """
    settled = {
        outcome.finding_id
        for outcome in exact_match_outcomes
        if outcome.screen is SettlingScreen.EXACT_MATCH
    }
    keys = {
        key for record in earlier_records if record.finding_id in settled if (key := match_key(record))
    }
    return {record.finding_id for record in new_records if match_key(record) in keys}


def _text(raw: Mapping[str, object], key: str) -> str | None:
    value = raw.get(key)
    return value if isinstance(value, str) else None


def carried_finding(finding_dict: Mapping[str, object], earlier_round: int) -> ReviewFinding:
    """Rebuild an earlier finding from its result dict (``StructuredFinding.__dict__``).

    ``carried_from`` is the dict's own value when set, so a finding carried twice keeps
    the round that first raised it; otherwise ``earlier_round``. Raises ``ValueError``
    for a dict that names no readable severity or title: carrying it would invent one.
    """
    severity_raw = _text(finding_dict, "severity")
    title = _text(finding_dict, "summary")
    if severity_raw is None or title is None:
        raise ValueError(f"cannot carry a finding with no severity or summary: {dict(finding_dict)!r}")
    carried = finding_dict.get("carried_from")
    verified = finding_dict.get("location_verified")
    return ReviewFinding(
        severity=Severity(severity_raw.upper()),
        title=title,
        description=_text(finding_dict, "description") or "",
        category=_text(finding_dict, "category"),
        location=_text(finding_dict, "location"),
        location_verified=verified if isinstance(verified, bool) else None,
        raw_category=_text(finding_dict, "raw_category"),
        conflicts_with=_text(finding_dict, "conflicts_with"),
        carried_from=carried if isinstance(carried, int) else earlier_round,
    )


def compose(
    carried: Sequence[ReviewFinding],
    carried_reviewers: Sequence[tuple[str, ...]],
    new: Sequence[ReviewFinding],
    new_reviewers: Sequence[tuple[str, ...]] = (),
) -> tuple[list[ReviewFinding], tuple[tuple[str, ...], ...]]:
    """The later review's findings: carried first, in the earlier order, then new.

    The reviewers come back in the same order, so ``finding_reviewers`` lines up with
    ``findings``. A single-model review passes no reviewers and gets none back.
    """
    return [*carried, *new], (*carried_reviewers, *new_reviewers)


def render_earlier_findings(records: Sequence[FindingRecord]) -> str:
    """One line per earlier finding (severity, location, title), each collapsed to one line.

    Finding text is model-written; collapsing it keeps one finding per line.
    """
    if not records:
        return NO_EARLIER_FINDINGS
    return "\n".join(
        f"- [{one_line(r.severity)}] {one_line(r.location)} — {one_line(r.summary)}" for r in records
    )
