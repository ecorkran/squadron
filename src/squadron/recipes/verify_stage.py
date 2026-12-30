"""The verify stages of a recipe run (slice 953, D2, D3, D5).

Run after the dedupe stage, one reviewer run at a time. The first verifier is sent the
run's gating CONCERN findings that no dedupe group holds; each later one is sent only what
all earlier ones answered DROP. A finding the last verifier answers DROP is disputed. A
KEEP, a missing decision or a failed stage leaves a finding gating, and any exception other
than ``ProviderError`` propagates.
"""

from __future__ import annotations

import dataclasses
from collections.abc import Collection, Sequence

from squadron.metrology.recall_run_models import StageKind
from squadron.recipes.dedupe import run_key
from squadron.recipes.kept_findings import apply_verifier, verifiable
from squadron.recipes.recipe import RequiredStage
from squadron.recipes.recipe_outcome import DisputedFinding, ReviewerOutcome, ok_dedupe_groups
from squadron.recipes.stage_run import StageRun, ok_runs, run_decision_stage


async def run_verify_stages(
    run: StageRun, verifiers: Sequence[str], outcomes: Sequence[ReviewerOutcome]
) -> list[ReviewerOutcome]:
    """*outcomes* in the same order, disputed findings moved from ``kept`` to ``disputed``.

    A run whose review stage failed is returned unchanged and gets no verify stage.
    """
    reviewed = ok_runs(run, outcomes)
    members = [member for group in ok_dedupe_groups(run.progress.stages) for member in group]
    verified: list[ReviewerOutcome] = []
    for outcome in outcomes:
        if outcome not in reviewed:
            verified.append(outcome)
            continue
        this_run = (outcome.reviewer, outcome.repeat)
        grouped_ids = {m.finding_id for m in members if run_key(m) == this_run}
        verified.append(await _verify_run(run, verifiers, outcome, grouped_ids))
    return verified


async def _verify_run(
    run: StageRun,
    verifiers: Sequence[str],
    outcome: ReviewerOutcome,
    grouped_ids: Collection[str],
) -> ReviewerOutcome:
    """One reviewer run's chain: every verifier gets a stage, with a call only when the
    one before left it something to decide."""
    sent = verifiable(outcome.kept, grouped_ids)
    reasons: dict[str, list[tuple[str, str | None]]] = {f.finding_id: [] for f in sent}
    for depth, verifier in enumerate(verifiers, start=1):
        required = RequiredStage(
            StageKind.VERIFY, outcome.reviewer, tuple(verifiers[:depth]), outcome.repeat
        )
        # ``None`` is a failed stage: it disputes nothing and passes on nothing.
        decisions = await run_decision_stage(run, required, sent) or {}
        sent = apply_verifier(sent, decisions)
        for finding in sent:
            reasons[finding.finding_id].append((verifier, decisions[finding.finding_id].reason))
    disputed_ids = {f.finding_id for f in sent}
    return dataclasses.replace(
        outcome,
        kept=tuple(f for f in outcome.kept if f.finding_id not in disputed_ids),
        disputed=tuple(DisputedFinding(f, tuple(reasons[f.finding_id])) for f in sent),
    )
