"""The PR judge: one model call that checks a review's findings before they are posted (389).

The shipped comb template is sent unchanged (D2) with every ``concern`` and ``fail`` finding
in one call (D3). ``KEEP`` and ``DROP`` come back under the review's own ids. No
``codehost`` and no CLI import: the caller makes the worktree and supplies the review call.
"""

from __future__ import annotations

import asyncio
from collections.abc import Sequence
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path

from pydantic import AwareDatetime, BaseModel, field_validator

from squadron.metrology.recall_run_models import CombDecision, CombVerdict
from squadron.providers.errors import ProviderError
from squadron.recipes.comb_call import ReviewCall, StageModel, call_comb
from squadron.recipes.kept_findings import decisions_by_finding
from squadron.recipes.recipe_outcome import recall_findings_from_structured
from squadron.recipes.stage_config import COMB_TEMPLATE_NAME, builtin_template
from squadron.review.coverage import COVERAGE_CATEGORY
from squadron.review.models import SCORED_SEVERITIES, StructuredFinding
from squadron.review.postable_review import PostableReview
from squadron.review.run_cost import RunCost

#: What a saved review's name holds, and what its judge record's name holds instead (D7).
_REVIEW_SEGMENT = "-review."
_JUDGE_SEGMENT = "-judge."
_RECORD_SUFFIX = ".json"


class JudgeError(Exception):
    """The judge could not answer, or its answer could not be recorded: nothing is posted."""


@dataclass(frozen=True)
class Judgement:
    """What the judge decided. ``decisions`` holds one entry per finding sent, keyed by the
    review's own id, in the review's order; it is empty when there was nothing to judge."""

    alias: str
    model: str
    decisions: dict[str, CombDecision]
    cost: RunCost
    duplicate_decisions: int
    unknown_ids: int

    @classmethod
    def nothing_to_judge(cls, model: StageModel) -> Judgement:
        """The judgement of a review with no finding to send: no decision, no spend."""
        return cls(model.alias, model.model, {}, RunCost(), 0, 0)

    @property
    def dropped_ids(self) -> list[str]:
        return [
            finding_id
            for finding_id, decision in self.decisions.items()
            if decision.verdict is CombVerdict.DROP
        ]


def judged_findings(review: PostableReview) -> list[StructuredFinding]:
    """The findings the judge is sent: ``concern`` and ``fail``, in the review's order.

    Squadron's own coverage finding says the review read too little, which the code cannot
    disprove, so it is never sent and never dropped (D5).
    """
    return [
        finding
        for finding in review.findings
        if finding.level.value in SCORED_SEVERITIES and finding.category != COVERAGE_CATEGORY
    ]


async def judge_review(
    review: PostableReview,
    *,
    worktree: Path,
    changed_paths: Sequence[str],
    model: StageModel,
    review_call: ReviewCall,
) -> Judgement:
    """Ask the judge about *review*'s findings, reading the code in *worktree*.

    Raises ``JudgeError`` for a provider failure or an answer that decides no finding.
    """
    sent = judged_findings(review)
    if not sent:
        return Judgement.nothing_to_judge(model)
    findings = recall_findings_from_structured(sent)
    # The template is read from a file.
    template = await asyncio.to_thread(builtin_template, COMB_TEMPLATE_NAME)
    try:
        call = await call_comb(
            template=template,
            findings=list(findings),
            changed="\n".join(changed_paths),
            cwd=worktree,
            model=model,
            review_call=review_call,
        )
    except ProviderError as exc:
        cost = RunCost.from_error(exc).cost_text()
        raise JudgeError(f"the judge call failed: {exc}; cost {cost}") from exc
    decisions = decisions_by_finding(findings, call.parsed.decisions)
    # Not ``parsed.is_empty``: lines that name only unknown ids leave every id sent
    # UNDECIDED, which is just as much no answer (D6).
    if all(d.verdict is CombVerdict.UNDECIDED for d in decisions.values()):
        raise JudgeError(
            f"the judge ({model.alias}) decided none of the {len(sent)} findings sent; "
            f"cost {call.result.run_cost.cost_text()}"
        )
    return Judgement(
        alias=model.alias,
        model=model.model,
        decisions=decisions,
        cost=call.result.run_cost,
        duplicate_decisions=call.parsed.duplicate_decisions,
        unknown_ids=call.parsed.unknown_ids,
    )


class JudgeModelRef(BaseModel):
    alias: str
    model: str


class JudgeDecision(BaseModel):
    id: str
    verdict: CombVerdict
    reason: str | None


class JudgeRecord(BaseModel):
    """The file saved beside a judged review (D7): what the judge decided about it.

    ``review_sha256`` is over the review file's bytes, so a record left by an earlier
    review of the same PR is not mistaken for one about the file now there. It says
    nothing about whether a post went through.
    """

    review_file: str
    review_sha256: str
    reviewed_sha: str
    judged_at: AwareDatetime
    judge: JudgeModelRef
    #: ``RunCost.json_fields()``: the keys a saved review's JSON has, null when not reported.
    cost: dict[str, object]
    duplicate_decisions: int
    unknown_ids: int
    decisions: list[JudgeDecision]

    @field_validator("judged_at")
    @classmethod
    def _utc_seconds(cls, value: datetime) -> datetime:
        return value.astimezone(UTC).replace(microsecond=0)

    @classmethod
    def of(
        cls, judgement: Judgement, *, review_file: str, review_sha256: str, reviewed_sha: str
    ) -> JudgeRecord:
        """The record of *judgement* about that review file, judged now."""
        return cls(
            review_file=review_file,
            review_sha256=review_sha256,
            reviewed_sha=reviewed_sha,
            judged_at=datetime.now(UTC),
            judge=JudgeModelRef(alias=judgement.alias, model=judgement.model),
            cost=judgement.cost.json_fields(),
            duplicate_decisions=judgement.duplicate_decisions,
            unknown_ids=judgement.unknown_ids,
            decisions=[
                JudgeDecision(id=finding_id, verdict=decision.verdict, reason=decision.reason)
                for finding_id, decision in judgement.decisions.items()
            ],
        )


def judge_record_path(review_file: Path) -> Path:
    """``pr-42-review.code.md`` -> ``pr-42-judge.code.md.json``, beside the review (D7).

    The whole name is kept, so two review files never share a record and a record never
    has its review's name.
    """
    name = review_file.name.replace(_REVIEW_SEGMENT, _JUDGE_SEGMENT, 1)
    return review_file.with_name(f"{name}{_RECORD_SUFFIX}")
