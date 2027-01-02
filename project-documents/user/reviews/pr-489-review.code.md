---
docType: review
layer: project
reviewType: code
pr:
  host: github.com
  owner: ecorkran
  repository: squadron
  number: 489
  url: https://github.com/ecorkran/squadron/pull/489
targetKind: pr
rulesSource: project
projectRules: [general.md, python.md, sql.md, testing.md]
project: squadron
verdict: CONCERNS
verdictSource: derived
sourceDocument: https://github.com/ecorkran/squadron/pull/489
aiModel: sonnet-high-behavior
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20270102
dateUpdated: 20270102
reviewedSha: 2d35e234638a93c1ba50fed03adb5df4ed6200dd
injected: []
filesRead:
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-489-42d18f36/src/squadron/cli/commands/run_item.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-489-42d18f36/src/squadron/pipeline/run_spend.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-489-42d18f36/src/squadron/pipeline/executor.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-489-42d18f36/src/squadron/pipeline/item_resume.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-489-42d18f36/src/squadron/pipeline/sdk_session.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-489-42d18f36/src/squadron/pipeline/failure_kind.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-489-42d18f36/src/squadron/pipeline/actions/summary.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-489-42d18f36/src/squadron/cli/commands/run.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-489-42d18f36/src/squadron/pipeline/actions/compact.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-489-42d18f36/src/squadron/pipeline/actions/dispatch.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-489-42d18f36/src/squadron/pipeline/context_rotation.py"
searches:
  - "grep COST_CAP|BudgetExhaustedError|max_budget_usd|\\.spend\\.|cap_error|RunSpend|remaining_budget in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-489-42d18f36/src"
  - "grep def resume_item|def retryable_indices|run_body|BudgetExhaustedError|PipelineResult|FlagKind\\.|ResumeExit\\. in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-489-42d18f36/src/squadron/pipeline/item_resume.py"
  - "grep max.cost|max_cost|cost cap|flagged in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-489-42d18f36"
  - "grep COST_CAP|BudgetExhausted|failure_metadata|spend\\.|_item_outcome|fail_fast|cap_error|on_item_failure in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-489-42d18f36/src/squadron"
  - "grep failure_metadata\\b|failure_metadata\\(|except ProviderError|except ProviderAPIError|except Exception in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-489-42d18f36/src/squadron/pipeline"
  - "grep handle_flagged_resume|handle_item_resume|run_pipeline_sdk|_run_pipeline_sdk\\(|_run_pipeline\\(|RUN_MAX_COST|max_cost in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-489-42d18f36/src/squadron/cli/commands/run.py"
  - "grep --flagged|max-cost|cost cap in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-489-42d18f36/docs"
  - "grep cost_cap_stamp|BudgetExhausted|failure_kind\\. in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-489-42d18f36/src/squadron"
  - "grep PAUSED|usage_limit|UsageLimit in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-489-42d18f36/src/squadron/pipeline/executor.py"
  - "grep BudgetExhausted|ProviderError|seed_context|set_model|_ensure_usable|\\.dispatch\\( in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-489-42d18f36/src/squadron/pipeline"
  - "grep unreadable|cap_reached|SpendTally|mark_cap_reached in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-489-42d18f36/tests"
  - "grep class ResumeExit|^\\s+(RESOLVED|FLAGGED|REJECTED|HALTED) =  in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-489-42d18f36/src/squadron/pipeline/item_resume.py"
  - "grep async def set_model|async def dispatch|_ensure_usable|_reconnect\\( in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-489-42d18f36/src/squadron/pipeline/sdk_session.py"
  - "grep unreadable|cap_reached|SpendTally|mark_cap_reached in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-489-42d18f36/tests"
turns: 28
promptTokens: 604792
cachedTokens: 516146
cacheWriteTokens: 88628
completionTokens: 12576
durationSeconds: 82.4
costUsd: 0.532961
squadronVersion: 0.26.18
findings:
  - id: F001
    severity: concern
    category: error-handling-observability
    summary: "Stop message gives the wrong cause and remedy for an unreadable usage record"
    location: "src/squadron/cli/commands/run_item.py:130-134"
  - id: F002
    severity: note
    category: correctness
    summary: "Some budget refusals are not stamped as cost cap, so the tally misses them"
    location: "src/squadron/pipeline/executor.py:1367-1368"
  - id: F003
    severity: note
    category: error-handling-observability
    summary: "Stopping at the cap is printed but not logged"
    location: "src/squadron/cli/commands/run_item.py:130-136"
  - id: F004
    severity: pass
    category: correctness
    summary: "Items share one cap through the existing run path"
    location: "src/squadron/cli/commands/run_item.py:110-136"
---

# Review: code — PR #489

**Verdict:** CONCERNS
**Model:** sonnet-high-behavior

## Recipe

Recipe `sonnet-high-behavior`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review sonnet-high | review | sonnet-high | claude-sonnet-5-6 | ok | 5 findings | $0.5330 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| sonnet-high | test-debt | CONCERN | src/squadron/pipeline/run_spend.py:156-157 | The unreadable-record stop across items has no test |

## Findings

### [CONCERN] Stop message gives the wrong cause and remedy for an unreadable usage record

`cap_reached` is also set when a usage record can't be read while a cap is set (`src/squadron/pipeline/run_spend.py:156-157`). The loop then prints "Stopped at the cost cap after $X… Raise the cap with --max-cost to go on", where `$X` may be far below the cap.

In that case the cap was not reached, and raising it isn't what lets you go on. A new `--flagged` run starts with an empty tally whatever the cap is. The user may raise their spending limit for nothing and never look into the bad record.

The SDK-stopped case reads oddly too, since it can say "Stopped at the cost cap after $0.10" under a $1 cap.

Record why the tally stopped (spend, SDK stop or unreadable record) and word the message to match. For an unreadable record, name the steps in `tally.unreadable_steps`.

Reviewer: sonnet-high

### [NOTE] Some budget refusals are not stamped as cost cap, so the tally misses them

`mark_cap_reached` depends on the action result carrying `FailureKind.COST_CAP`. A `BudgetExhaustedError` from a session reconnect loses that stamp in two places:
- **Summary restore:** `src/squadron/pipeline/actions/summary.py:190-200` catches it and returns a result with no metadata.
- **Model switch:** `src/squadron/pipeline/actions/dispatch.py:773-777` re-wraps it as a plain `ProviderError`, so `cost_cap_stamp` adds nothing. This applies when `set_model` first has to replace an unusable session.

If the SDK's count is spent while known spend is still under the cap, the loop would go on to the next item. I expect this to be rare, and I have not reproduced it. Both handlers predate this PR. Applying `cost_cap_stamp(exc)` in each would close the gap.

Reviewer: sonnet-high

### [NOTE] Stopping at the cap is printed but not logged

The new stop path only calls `rprint`. If a passing item spends the cap exactly, no action fails, so nothing is logged at WARNING or above. The project's failure-mode rule asks for that. A `_logger.warning` with the spend and the items not retried would cover it.

Reviewer: sonnet-high

### [PASS] Items share one cap through the existing run path

- The `cap_reached` threshold (`known >= cap`) matches `remaining_budget`'s refusal (`cap - spent <= 0`). The loop therefore stops before the next item's session would raise.
- Exit codes keep the worst value seen and are raised to at least `FLAGGED` when items are left over.
- Plain `--resume` and `--item` pass no tally and still start at $0.
- `docs/PIPELINES.md` and `CHANGELOG.md` describe the new behaviour.

Reviewer: sonnet-high

### Run Digest

- Response length: 3133 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 28
- Tokens — prompt / cached / cache write / completion / reasoning: 604792 / 516146 / 88628 / 12576 / not computed
- Duration: 82.4 s
- Cost: $0.53
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
