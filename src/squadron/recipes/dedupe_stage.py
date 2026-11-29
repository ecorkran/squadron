"""The dedupe stage of a recipe run (slice 435, D3, D7).

Runs once, after both runs of the repeated reviewer, on the CONCERN/FAIL findings they
kept. It makes no call when only one run succeeded or when fewer than two findings were
kept. A provider error or an unusable reply fails the stage and the findings pass through
unmerged; any other exception propagates. The labeling, parsing and merging live in
``dedupe``.
"""

from __future__ import annotations

from collections.abc import Sequence

from squadron.metrology.recall_run_models import RecallFinding, StageKind, StageOutcome
from squadron.providers.errors import ProviderError
from squadron.recipes.dedupe import DedupeReplyError, LabeledFinding, label_findings
from squadron.recipes.recipe import RequiredStage
from squadron.recipes.recipe_outcome import ReviewerOutcome
from squadron.recipes.stage_config import RecipePlan
from squadron.recipes.stage_run import StageRun, stage_result

#: The fewest findings worth a dedupe call: one needs a second to duplicate.
MIN_FINDINGS_TO_DEDUPE = 2


def _ok_runs(run: StageRun, outcomes: Sequence[ReviewerOutcome]) -> list[ReviewerOutcome]:
    """The reviewer runs whose review stage succeeded, in repeat order."""
    ok = {
        stage.repeat
        for stage in run.progress.stages
        if stage.kind is StageKind.REVIEW and stage.outcome is StageOutcome.OK
    }
    return [outcome for outcome in outcomes if outcome.repeat in ok]


def _sent(labeled: Sequence[LabeledFinding]) -> tuple[RecallFinding, ...]:
    """The findings as the stage records them: what it sent, each under its call label."""
    return tuple(item.finding.model_copy(update={"finding_id": item.label}) for item in labeled)


async def run_dedupe_stage(
    run: StageRun, alias: str, plan: RecipePlan, outcomes: Sequence[ReviewerOutcome]
) -> None:
    """Group the duplicates of the two runs' kept findings; the stage goes in ``run.progress``."""
    required = RequiredStage(StageKind.DEDUPE, alias, ())
    ok_runs = _ok_runs(run, outcomes)
    if len(ok_runs) < 2 or sum(len(o.kept) for o in ok_runs) < MIN_FINDINGS_TO_DEDUPE:
        run.record(stage_result(run, required, outcome=StageOutcome.OK))
        return
    dedupe_call = run.call.dedupe_call
    template = plan.dedupe_template
    if dedupe_call is None or template is None:
        raise ValueError(f"recipe {run.recipe.name} has dedupe but no dedupe call or template")
    labeled = label_findings(ok_runs[0].kept, ok_runs[1].kept)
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
