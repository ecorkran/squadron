"""Combine a recipe's stages into one review result (slice 434, D5, D6).

Findings: reviewer 1's kept, reviewer 2's kept, then the NOTE/PASS findings in reviewer
order; each names its reviewer (and a failed comb it passed through) in its description.
A repeated reviewer's findings name their run (slice 435). With an OK dedupe stage, each
group of duplicates is one finding (D6), and the groups come before the findings raised
once: agreement is the strongest sign a finding is real (2026-12-08, ``e7.py`` of the
20261122-martian results). A failed dedupe leaves every finding unmerged (D7).
A comb's dropped findings appear nowhere. The reviser's feedback is built from the
review action's findings (``ReviewResult.findings``), not read from the review file.
Findings the category filter did not keep (437 D5, D6) and findings every verifier
disputed (953 D7) are not in that list: they appear only in the two tables under "Not
gating" in the Recipe section, where nothing acts on them. The verdict is
``verdict_from_findings`` over the merged findings, except that an incomplete recipe
cannot pass: incomplete with nothing kept is UNKNOWN, incomplete with a CONCERN/FAIL
kept is FAIL.
"""

from __future__ import annotations

import dataclasses
from collections import Counter
from collections.abc import Iterable

from squadron.core.models import Effort
from squadron.core.tool_calls import ToolCallRecord
from squadron.metrology.recall_run_models import CombVerdict, RecallFinding, StageKind, StageOutcome
from squadron.recipes.dedupe import RunKey, RunSources, merge_group, representative, run_key
from squadron.recipes.recipe_outcome import (
    DisputedFinding,
    RecipeOutcome,
    RecipeStageResult,
    ReviewerOutcome,
    ok_dedupe_groups,
    stage_totals,
)
from squadron.review.models import (
    RecipeReviewInfo,
    ReviewFinding,
    ReviewResult,
    Verdict,
    VerdictSource,
)
from squadron.review.parsers import merged_verdict
from squadron.review.table_cells import NO_VALUE, table

#: The heading of the stage section in the review file.
RECIPE_SECTION_HEADING = "## Recipe"
INCOMPLETE_FAIL_NOTE = (
    "The verdict is FAIL because the recipe is incomplete (a stage failed) while findings "
    "were kept; an incomplete recipe cannot pass."
)
INCOMPLETE_UNKNOWN_NOTE = (
    "The verdict is UNKNOWN because the recipe is incomplete (a stage failed) and no "
    "finding was kept; an incomplete recipe cannot pass."
)
#: A dedupe stage that made no call: one run failed, or too few findings to merge.
DEDUPE_NO_CALL = "no call"
#: What a verify stage's counts call a KEEP and a DROP (953 D1).
VERIFY_CONFIRMED_WORD = "confirmed"
VERIFY_DISPUTED_WORD = "disputed"
#: The heading over the not-gating and disputed tables, after the stage table (437 D6).
NOT_GATING_HEADING = "### Not gating"
#: Under the stage table when the review was asked to run at a level (slice 958 D8).
REVIEWER_EFFORT_LINE = "Reviewer effort for this review: {effort}."
_NOT_GATING_COLUMNS = ("Reviewer", "Category", "Severity", "Location", "Title")
_DISPUTED_COLUMNS = (*_NOT_GATING_COLUMNS, "Disputed by")


def _marked(finding: ReviewFinding, reviewer: str, failed_comb: str | None) -> ReviewFinding:
    mark = f"Reviewer: {reviewer}"
    if failed_comb is not None:
        mark += f" (not combed: {failed_comb} failed)"
    return dataclasses.replace(finding, description=f"{finding.description}\n\n{mark}")


def reviewer_name(reviewer: ReviewerOutcome | RecipeStageResult) -> str:
    """The reviewer, and its run when it ran more than once."""
    if reviewer.repeat_count > 1:
        return f"{reviewer.reviewer}, run {reviewer.repeat}"
    return reviewer.reviewer


def _mark(reviewer: ReviewerOutcome, finding_id: str, finding: ReviewFinding) -> ReviewFinding:
    return _marked(finding, reviewer_name(reviewer), reviewer.not_combed.get(finding_id))


#: A merged finding and the aliases that raised it, sorted, none twice (955 D6).
Attributed = tuple[ReviewFinding, tuple[str, ...]]


def _from(reviewer: ReviewerOutcome, findings: Iterable[RecallFinding]) -> list[Attributed]:
    alone = (reviewer.reviewer,)
    return [(_mark(reviewer, f.finding_id, reviewer.source[f.finding_id]), alone) for f in findings]


def _kept(outcome: RecipeOutcome) -> list[Attributed]:
    """Each dedupe group once, then the findings raised once; both in recipe order."""
    sources: RunSources = {(r.reviewer, r.repeat): r.source for r in outcome.reviewers}
    group_of = {
        (run_key(member), member.finding_id): group
        for group in ok_dedupe_groups(outcome.stages)
        for member in group
    }
    aliases: dict[RunKey, str] = {(r.reviewer, r.repeat): r.reviewer for r in outcome.reviewers}
    agreed: list[Attributed] = []
    raised_once: list[Attributed] = []
    for reviewer in outcome.reviewers:
        run = (reviewer.reviewer, reviewer.repeat)
        for finding in reviewer.kept:
            marked = _mark(reviewer, finding.finding_id, reviewer.source[finding.finding_id])
            group = group_of.get((run, finding.finding_id))
            if group is None:
                raised_once.append((marked, (reviewer.reviewer,)))
                continue
            shown = representative(group, sources)
            if (run_key(shown), shown.finding_id) == (run, finding.finding_id):
                raisers = tuple(sorted({aliases[run_key(member)] for member in group}))
                agreed.append((merge_group(group, sources, marked), raisers))
    return agreed + raised_once


def merged_findings(
    outcome: RecipeOutcome,
) -> tuple[list[ReviewFinding], tuple[tuple[str, ...], ...]]:
    """Kept findings (duplicates merged and first), then NOTE/PASS, each in recipe order.

    The second list holds each finding's reviewers, from the same traversal.
    """
    merged = _kept(outcome) + [f for r in outcome.reviewers for f in _from(r, r.uncombed)]
    return [finding for finding, _ in merged], tuple(raisers for _, raisers in merged)


def _counts(stage: RecipeStageResult) -> str:
    if stage.kind is StageKind.REVIEW:
        return f"{len(stage.findings)} findings"
    if stage.kind is StageKind.DEDUPE:
        if stage.outcome is not StageOutcome.OK:
            return "not merged"
        if not stage.made_call:
            return DEDUPE_NO_CALL
        before = len(stage.findings)
        after = before - sum(len(group) - 1 for group in stage.groups)
        return f"{before} → {after} findings"
    tally = Counter(d.verdict for d in stage.decisions.values())
    if stage.kind is StageKind.VERIFY:
        if stage.outcome is not StageOutcome.OK:
            return f"{len(stage.findings)} not verified"
        return (
            f"{VERIFY_CONFIRMED_WORD} {tally[CombVerdict.KEEP]} / "
            f"{VERIFY_DISPUTED_WORD} {tally[CombVerdict.DROP]} / "
            f"undecided {tally[CombVerdict.UNDECIDED]}"
        )
    if stage.not_combed:
        return f"{len(stage.not_combed)} not combed"
    return (
        f"kept {tally[CombVerdict.KEEP]} / dropped {tally[CombVerdict.DROP]} / "
        f"undecided {tally[CombVerdict.UNDECIDED]}"
    )


def _answering_model(stage: RecipeStageResult) -> str:
    result = stage.result
    if result is None:
        return NO_VALUE
    if result.answering_models:
        return result.answering_models[-1]
    return result.model or NO_VALUE


def _cost(stage: RecipeStageResult) -> str:
    if not stage.made_call:
        return NO_VALUE
    cost = stage.usage.cost_usd
    return f"${cost:.4f}" if cost is not None else "unpriced"


def not_gating_count(outcome: RecipeOutcome) -> int:
    """Findings listed but not gating: the category filter's and the disputed ones."""
    return sum(len(r.not_gating) + len(r.disputed) for r in outcome.reviewers)


def _finding_cells(reviewer: ReviewerOutcome, finding: RecallFinding) -> tuple[str | None, ...]:
    """A finding's cells in the order of ``_NOT_GATING_COLUMNS``."""
    return (
        reviewer_name(reviewer),
        finding.category.value if finding.category is not None else None,
        finding.severity,
        finding.location,
        finding.title,
    )


def _disputed_by(disputed: DisputedFinding) -> str:
    return "; ".join(f"{alias}: {reason or NO_VALUE}" for alias, reason in disputed.reasons)


def _not_gating_tables(outcome: RecipeOutcome) -> list[str]:
    filtered = [_finding_cells(r, f) for r in outcome.reviewers for f in r.not_gating]
    disputed = [
        (*_finding_cells(r, d.finding), _disputed_by(d)) for r in outcome.reviewers for d in r.disputed
    ]
    tables = table(_NOT_GATING_COLUMNS, filtered) + table(_DISPUTED_COLUMNS, disputed)
    return ["", NOT_GATING_HEADING, *tables] if tables else []


def _command_lines(outcome: RecipeOutcome) -> list[str]:
    """One line per finished run of a reviewer that is a Claude Code command (957 D8)."""
    lines: list[str] = []
    for stage in outcome.stages:
        run = stage.result.command if stage.result is not None else None
        if run is None or stage.outcome is not StageOutcome.OK:
            continue
        repeat = f", run {stage.repeat}," if stage.repeat_count > 1 else ""
        version = run.cli_version or "version not reported"
        lines += [
            "",
            f"> `{stage.reviewer}`{repeat} ran Claude Code's `/{run.command}` at {run.effort.value} "
            f"effort on {_answering_model(stage)} (Claude Code {version}).",
        ]
    return lines


def render_stage_section(
    outcome: RecipeOutcome,
    recipe_name: str,
    verdict: Verdict,
    reviewer_effort: Effort | None = None,
) -> str:
    """The review file's "Recipe" section: one row per stage, the effort asked for in this
    review, what each command reviewer ran, the not-gating tables, then failures."""
    lines = [
        RECIPE_SECTION_HEADING,
        "",
        f"Recipe `{recipe_name}`; complete: {'yes' if outcome.complete else 'no'}.",
        "",
        "| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |",
        "|---|---|---|---|---|---|---|",
    ]
    for stage in outcome.stages:
        cells = (
            stage.label,
            stage.kind.value,
            stage.alias,
            _answering_model(stage),
            stage.outcome.value,
            _counts(stage),
            _cost(stage),
        )
        lines.append("| " + " | ".join(cells) + " |")
    if reviewer_effort is not None:
        lines += ["", REVIEWER_EFFORT_LINE.format(effort=reviewer_effort.value)]
    lines.extend(_command_lines(outcome))
    lines.extend(_not_gating_tables(outcome))
    failed = [s for s in outcome.stages if s.outcome is not StageOutcome.OK]
    if failed:
        lines.append("")
        lines.extend(f"- Failed stage {s.label}: {s.reason}" for s in failed)
    if not outcome.complete:
        lines.append("")
        lines.append(INCOMPLETE_FAIL_NOTE if verdict is Verdict.FAIL else INCOMPLETE_UNKNOWN_NOTE)
    return "\n".join(lines)


def _summary(verdict: Verdict, section: str, findings: list[ReviewFinding]) -> str:
    body = [f"## Summary\n\n{verdict.value}", section, "## Findings"]
    body.extend(f"### [{f.severity.value}] {f.title}\n\n{f.description}" for f in findings)
    return "\n\n".join(body)


def _stage_tool_calls(results: list[ReviewResult]) -> list[ToolCallRecord] | None:
    """Every stage's tool calls in stage order (#382); None unless every stage reported its own."""
    if not results or any(result.tool_calls is None for result in results):
        return None
    return [record for result in results for record in result.tool_calls or []]


def _coverage_findings(outcome: RecipeOutcome) -> list[Attributed]:
    """What squadron found that a reviewer did not read, kept apart from its findings (#478)."""
    return [
        (_marked(finding, reviewer_name(stage), None), (stage.reviewer,))
        for stage in outcome.stages
        if stage.kind is StageKind.REVIEW and stage.result is not None
        for finding in stage.result.coverage_findings
    ]


def merge_recipe(
    outcome: RecipeOutcome,
    recipe_name: str,
    template_name: str,
    input_files: dict[str, str],
    *,
    sends_rules: bool = True,
    reviewer_effort: Effort | None = None,
) -> ReviewResult:
    """One ``ReviewResult`` for the whole recipe: kept findings, verdict, summed usage.

    *sends_rules* is the recipe's own (``Recipe.sends_rules``). *reviewer_effort* is the
    level asked for in this review; without one the review names no level (958 D8).
    """
    findings, finding_reviewers = merged_findings(outcome)
    verdict = merged_verdict(findings, outcome.complete)
    coverage = _coverage_findings(outcome)
    if verdict is Verdict.PASS and coverage:
        # What held the reviewer from PASS was filtered out; that it read too little was not.
        findings = [*(finding for finding, _ in coverage), *findings]
        finding_reviewers = (*(raisers for _, raisers in coverage), *finding_reviewers)
        verdict, coverage = merged_verdict(findings, outcome.complete), []
    section = render_stage_section(outcome, recipe_name, verdict, reviewer_effort)
    totals = stage_totals(outcome.stages)
    results = [stage.result for stage in outcome.stages if stage.result is not None]
    return ReviewResult(
        verdict=verdict,
        findings=findings,
        coverage_findings=[finding for finding, _ in coverage],
        raw_output=_summary(verdict, section, findings),
        template_name=template_name,
        input_files=input_files,
        model=recipe_name,
        verdict_source=VerdictSource.DERIVED,
        cost_usd=totals.cost_usd,
        duration_seconds=totals.duration_s,
        turns=totals.turns,
        tool_calls_made=totals.tool_calls,
        tool_calls=_stage_tool_calls(results),
        injected_files=next((r.injected_files for r in results if r.injected_files is not None), None),
        usage=totals.tokens,
        effort=reviewer_effort,
        recipe=RecipeReviewInfo(
            name=recipe_name,
            complete=outcome.complete,
            stage_section=section,
            not_gating=not_gating_count(outcome),
            finding_reviewers=finding_reviewers,
            sends_rules=sends_rules,
        ),
    )
