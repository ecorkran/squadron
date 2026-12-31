---
docType: review
layer: project
reviewType: code
pr:
  host: github.com
  owner: ecorkran
  repository: squadron
  number: 480
  url: https://github.com/ecorkran/squadron/pull/480
targetKind: pr
rulesSource: project
projectRules: [general.md, python.md, sql.md, testing.md]
project: squadron
verdict: PASS
verdictSource: derived
sourceDocument: https://github.com/ecorkran/squadron/pull/480
aiModel: sonnet-high-behavior
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20261231
dateUpdated: 20261231
reviewedSha: 6672e891b3d4bbb0533eee858148fef71bea0eef
injected: []
filesRead:
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-480-f14bf20d/src/squadron/pipeline/classification.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-480-f14bf20d/src/squadron/pipeline/executor.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-480-f14bf20d/src/squadron/pipeline/effort_check.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-480-f14bf20d/src/squadron/pipeline/resolver.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-480-f14bf20d/src/squadron/pipeline/steps/phase.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-480-f14bf20d/src/squadron/pipeline/steps/dispatch.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-480-f14bf20d/src/squadron/cli/commands/run.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-480-f14bf20d/src/squadron/pipeline/prompt_renderer.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-480-f14bf20d/src/squadron/pipeline/steps/fix.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-480-f14bf20d/src/squadron/pipeline/actions/cf_op.py"
searches:
  - "grep [\"'](step_)?model[\"'] in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-480-f14bf20d/src/squadron"
  - "grep with_model_param|asked_models|action_model_candidate in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-480-f14bf20d"
  - "grep params\\.get\\(\"(step_)?model|params\\[.(step_)?model|_MODEL_KEY in|\"(step_)?model\" in|DISPATCH_MODEL_KEY|MODEL_KEY\\b in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-480-f14bf20d/src/squadron"
  - "grep _SESSION_MODEL_ACTION_TYPES|_MODEL_DISPATCHING_ACTION_TYPES in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-480-f14bf20d/src/squadron/pipeline/classification.py"
  - "grep \\*\\*merged_params|\\*\\*context\\.params|\\*\\*params,|ActionContext\\( in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-480-f14bf20d/src/squadron"
  - "grep ^\\s+model:|^model: in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-480-f14bf20d/src/squadron/data/pipelines"
  - "grep model. param|step_model|names no model|without a model in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-480-f14bf20d/docs"
turns: 19
promptTokens: 274172
cachedTokens: 211204
cacheWriteTokens: 62958
completionTokens: 10365
durationSeconds: 71.8
costUsd: 0.377474
squadronVersion: 0.26.16
findings:
  - id: F001
    severity: pass
    category: correctness
    summary: "A step that names no model now falls through to the next model in line"
    location: "src/squadron/pipeline/executor.py:1283-1288"
  - id: F002
    severity: note
    category: test-debt
    summary: "Two of the affected paths have no execution test"
    location: "tests/pipeline/test_model_cascade_execution.py:103-113"
  - id: F003
    severity: note
    category: consistency-rot
    summary: "`--prompt-only` still ignores the `model` param for these steps"
    location: "src/squadron/pipeline/prompt_renderer.py:314"
---

# Review: code — PR #480

**Verdict:** PASS
**Model:** sonnet-high-behavior

## Recipe

Recipe `sonnet-high-behavior`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review sonnet-high | review | sonnet-high | claude-sonnet-5-6 | ok | 3 findings | $0.3775 |

## Findings

### [PASS] A step that names no model now falls through to the next model in line

- **The cause is fixed:** step types write `model: None` (`steps/phase.py:263`, `302` and `307`, `steps/fix.py:68`, `72` and `148`, and `steps/review.py:101`). `with_model_param` now treats that as absent, so the `model` param is no longer hidden.
- **The duplicate reads are gone:** `asked_models` (`resolver.py:48`) replaces the copies of the `str(context.params[...])` read. I found no remaining copy that would turn `None` into the string `"None"`. The reads in `summary.py:146` and `compact.py:151` already handle `None`.
- **Before and during the run agree:** classification, `effort_check.py:200` and the executor now share the same `None` rule.
- **Session reuse is unchanged:** `compact` is still the only action type exempt from the param.
- **Fan-out:** an inner step that writes `model: None` now picks up the branch's `model` (`executor.py:2965`) instead of hiding it.

Reviewer: sonnet-high

### [NOTE] Two of the affected paths have no execution test

The PR says the bug also hit `fix` steps and a phase step's `review:` block. The new tests run a `review` step and a `design` step that has no `review:` block.

Those two paths build their configs separately (`steps/phase.py:299-313` and `steps/fix.py:64-75` and `145-157`). They go through the same `_execute_step_once` code, so the risk is low. Adding `"review": "arch"` to the design case would cover the phase block cheaply.

Reviewer: sonnet-high

### [NOTE] `--prompt-only` still ignores the `model` param for these steps

This behavior predates the PR and doesn't crash. The prompt-only renderer fills placeholders but never applies `with_model_param`. So `_render_review`, and `_render_dispatch` at line 232, see `model: None` even when `-m` or `--param model=` was given. `effort_check.py:197` shows this is known.

The model order described in the PR therefore holds for `sq run`, but not for prompt-only mode. It could be a follow-up issue if the two modes should match.

Reviewer: sonnet-high

### Run Digest

- Response length: 2339 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 19
- Tokens — prompt / cached / cache write / completion / reasoning: 274172 / 211204 / 62958 / 10365 / not computed
- Duration: 71.8 s
- Cost: $0.38
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
