"""The dedupe stage of a recipe run (slice 435, D3, D7).

Runs once, after both reviewer runs (one reviewer twice, or two reviewers), on the
CONCERN/FAIL findings they kept. It makes no call when only one run succeeded or when
either kept nothing, since a group needs a finding from each. A provider error or an
unusable reply fails the stage and the findings pass through unmerged; any other exception
propagates. The labeling, parsing and merging live in ``dedupe``.
"""

from __future__ import annotations

from collections.abc import Sequence

from squadron.metrology.recall_run_models import RecallFinding, StageKind, StageOutcome
from squadron.providers.errors import ProviderError
from squadron.recipes.dedupe import DedupeReplyError, DedupeRun, LabeledFinding, label_findings
from squadron.recipes.recipe import DEDUPE_RUNS, RequiredStage
from squadron.recipes.recipe_outcome import ReviewerOutcome
from squadron.recipes.stage_config import RecipePlan
from squadron.recipes.stage_run import StageRun, stage_result


def _ok_runs(run: StageRun, outcomes: Sequence[ReviewerOutcome]) -> list[ReviewerOutcome]:
    """The reviewer runs whose review stage succeeded, in recipe order."""
    ok = {
        (stage.reviewer, stage.repeat)
        for stage in run.progress.stages
        if stage.kind is StageKind.REVIEW and stage.outcome is StageOutcome.OK
    }
    return [outcome for outcome in outcomes if (outcome.reviewer, outcome.repeat) in ok]


def _sent(labeled: Sequence[LabeledFinding]) -> tuple[RecallFinding, ...]:
    """The findings as the stage records them: what it sent, each under its call label."""
    return tuple(item.finding.model_copy(update={"finding_id": item.label}) for item in labeled)


async def run_dedupe_stage(
    run: StageRun, alias: str, plan: RecipePlan, outcomes: Sequence[ReviewerOutcome]
) -> None:
    """Group the duplicates of the two runs' kept findings; the stage goes in ``run.progress``."""
    required = RequiredStage(StageKind.DEDUPE, alias, ())
    ok_runs = _ok_runs(run, outcomes)
    if len(ok_runs) < DEDUPE_RUNS or not all(outcome.kept for outcome in ok_runs):
        run.record(stage_result(run, required, outcome=StageOutcome.OK))
        return
    dedupe_call = run.call.dedupe_call
    template = plan.dedupe_template
    if dedupe_call is None or template is None:
        raise ValueError(f"recipe {run.recipe.name} has dedupe but no dedupe call or template")
    first, second = (DedupeRun(o.reviewer, o.repeat, o.kept) for o in ok_runs)
    labeled = label_findings(first, second)
    findings = _sent(labeled)
    call = dedupe_call(
        template=template, labeled=labeled, model=run.models[alias], review_call=run.call.review_call
    )
    try:
        answer = await run.timed(run.label(required), alias, call)
    except ProviderError as exc:
        failed = stage_result(
            run,
            required,
            outcome=StageOutcome.HARNESS_FAILURE,
            error=exc,
            findings=findings,
            reason=str(exc),
        )
        run.record(failed)
        return
    if isinstance(answer.parsed, DedupeReplyError):
        failed = stage_result(
            run,
            required,
            outcome=StageOutcome.CONFIG_FAILURE,
            result=answer.result,
            findings=findings,
            reason=answer.parsed.reason,
        )
        run.record(failed)
        return
    members = {item.label: item.member for item in labeled}
    groups = tuple(tuple(members[label] for label in group) for group in answer.parsed)
    run.record(
        stage_result(
            run,
            required,
            outcome=StageOutcome.OK,
            result=answer.result,
            findings=findings,
            groups=groups,
        )
    )
