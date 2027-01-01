---
docType: review
layer: project
reviewType: code
pr:
  host: github.com
  owner: ecorkran
  repository: squadron
  number: 486
  url: https://github.com/ecorkran/squadron/pull/486
targetKind: pr
rulesSource: project
projectRules: [general.md, python.md, sql.md, testing.md]
project: squadron
verdict: PASS
verdictSource: derived
sourceDocument: https://github.com/ecorkran/squadron/pull/486
aiModel: sonnet-high-behavior
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20270101
dateUpdated: 20270101
reviewedSha: 8b97543e98c8c93e485364759ea47b33a82d43a7
injected: []
filesRead:
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-486-cc7bae50/src/squadron/stats/usage_report.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-486-cc7bae50/src/squadron/pipeline/run_outcome.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-486-cc7bae50/src/squadron/pipeline/actions/review_unreviewed.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-486-cc7bae50/src/squadron/pipeline/actions/review_open_check.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-486-cc7bae50/src/squadron/pipeline/actions/summary.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-486-cc7bae50/src/squadron/cli/stats_views.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-486-cc7bae50/src/squadron/stats/producer_units.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-486-cc7bae50/src/squadron/stats/producer_report.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-486-cc7bae50/src/squadron/benchmark/replay_review_loop.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-486-cc7bae50/src/squadron/pipeline/summary_artifacts.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-486-cc7bae50/src/squadron/pipeline/summary_context.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-486-cc7bae50/tests/stats/test_producer_units.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-486-cc7bae50/src/squadron/pipeline/actions/dispatch.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-486-cc7bae50/src/squadron/events/builtin/usage_stamp.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-486-cc7bae50/src/squadron/data/pipelines/P6.yaml"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-486-cc7bae50/src/squadron/benchmark/slice_runner.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-486-cc7bae50/src/squadron/data/pipelines/tasks-plan.yaml"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-486-cc7bae50/tests/stats/test_report_json.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-486-cc7bae50/src/squadron/stats/report_json.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-486-cc7bae50/docs/COMMANDS.md"
searches:
  - "grep SKIPPED_KEY|is_skipped|\"skipped\"|'skipped' in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-486-cc7bae50/src"
  - "grep ActionType\\.REVIEW|ActionType\\.DISPATCH|== \"review\"|== \"dispatch\"|LLM_ACTION_TYPES|action_type.*review in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-486-cc7bae50/src"
  - "grep first_action|def _last_result|def _last_review_file in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-486-cc7bae50/src/squadron"
  - "grep outputs.*skipped|\"skipped\" in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-486-cc7bae50/tests"
  - "grep ^from|^import|skipped in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-486-cc7bae50/src/squadron/pipeline/models.py"
  - "grep skipped|\"unreadable\"|stats run in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-486-cc7bae50/docs"
  - "grep SKIPPED_KEY|_kept_outputs|kept is not None|NOTHING_TO_FIX|SKIPPED_ARTIFACT_EXISTS|SKIPPED_BRANCH_HAS_WORK|skipped_review\\( in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-486-cc7bae50/src/squadron/pipeline"
  - "grep without_dispatch|dispatch.*(kept|skipped) in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-486-cc7bae50"
  - "grep _keep_existing|_kept_|def _keep|_branch_work_outputs|_existing_artifact|outputs=kept|outputs=\\{SKIPPED_KEY in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-486-cc7bae50/src/squadron/pipeline/actions/dispatch.py"
  - "grep round_scope in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-486-cc7bae50/src/squadron"
  - "grep skipped in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-486-cc7bae50/tests/stats/test_report_json.py"
  - "grep stats run|stats runs|\"unreadable\"|`unreadable`|`reviews` in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-486-cc7bae50/docs/COMMANDS.md"
  - "grep existing: keep|existing: \"keep\"|existing: in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-486-cc7bae50/src/squadron"
  - "grep ReplayReview|review_loop_outcome\\( in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-486-cc7bae50/src/squadron"
  - "grep EXISTING_PARAM|ExistingArtifactPolicy\\. in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-486-cc7bae50/src/squadron"
  - "grep pipeline=\"P|\"P6\"|\"P4\"|\"P5\"|\"implement\"|REPLAY_PIPELINE|_PIPELINE\\b|_PIPELINE = in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-486-cc7bae50/src/squadron/benchmark"
  - "grep def step_actions in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-486-cc7bae50/src/squadron"
  - "grep merge in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-486-cc7bae50/src/squadron/benchmark"
  - "grep SLICE_UNTIL_STEP\\s*= in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-486-cc7bae50/src/squadron"
  - "grep _KEEP_CHECK\\b|class KeepCheck|class ExistingArtifactPolicy in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-486-cc7bae50/src/squadron/pipeline/steps/phase.py"
  - "grep #476|\\(476\\)|[Ss]kipped (review|action) in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-486-cc7bae50"
turns: 43
promptTokens: 1267809
cachedTokens: 1176507
cacheWriteTokens: 91272
completionTokens: 14096
durationSeconds: 90.3
costUsd: 0.624921
squadronVersion: 0.26.18
findings:
  - id: F001
    severity: note
    category: consistency-rot
    summary: "The summary action writes the skip key as a literal"
    location: "src/squadron/pipeline/actions/summary.py:269"
---

# Review: code — PR #486

**Verdict:** PASS
**Model:** sonnet-high-behavior

## Recipe

Recipe `sonnet-high-behavior`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review sonnet-high | review | sonnet-high | claude-sonnet-5-6 | ok | 4 findings | $0.6249 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| sonnet-high | test-debt | FAIL | src/squadron/stats/report_json.py:28 | The new `skipped` JSON key breaks an existing exact-match test |
| sonnet-high | documentation-drift | CONCERN | src/squadron/pipeline/run_outcome.py:251 | The docs still say `reviews` lists every recorded review |

## Outside the change

Verdict before these findings were moved: CONCERNS.

| Reason | Severity | Category | Location | Title |
|---|---|---|---|---|
| pre-existing | CONCERN | correctness | src/squadron/stats/producer_units.py:112-114 | The producer report still treats a skipped dispatch as a real one |

## Findings

### [NOTE] The summary action writes the skip key as a literal

The rotate-only skip returns `outputs={"skipped": ...}` rather than `SKIPPED_KEY`. `sq stats` now depends on this, because `summary` is one of `LLM_ACTION_TYPES` and `is_skipped` only matches it while the two strings agree. Using `SKIPPED_KEY` there would keep the key defined in one place.

Reviewer: sonnet-high

### Run Digest

- Response length: 2243 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 43
- Tokens — prompt / cached / cache write / completion / reasoning: 1267809 / 1176507 / 91272 / 14096 / not computed
- Duration: 90.3 s
- Cost: $0.62
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
