---
docType: review
layer: project
reviewType: code
pr:
  host: github.com
  owner: ecorkran
  repository: squadron
  number: 469
  url: https://github.com/ecorkran/squadron/pull/469
targetKind: pr
rulesSource: project
projectRules: [general.md, python.md, sql.md, testing.md]
project: squadron
verdict: CONCERNS
verdictSource: derived
sourceDocument: https://github.com/ecorkran/squadron/pull/469
aiModel: sonnet-high-behavior
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20261230
dateUpdated: 20261230
reviewedSha: 34888988c1733d5d86cda91876355b98d397fac3
injected: []
filesRead:
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-469-b04c1947/src/squadron/pipeline/classification.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-469-b04c1947/src/squadron/pipeline/executor.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-469-b04c1947/src/squadron/pipeline/resolver.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-469-b04c1947/src/squadron/pipeline/loop_resolve.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-469-b04c1947/src/squadron/cli/commands/run.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-469-b04c1947/src/squadron/pipeline/run_session.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-469-b04c1947/tests/pipeline/test_classification.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-469-b04c1947/src/squadron/pipeline/effort_check.py"
searches:
  - "grep resolve in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-469-b04c1947/src/squadron/pipeline/executor.py"
  - "grep def resolve_step\\b|def configured_resolve_steps|def parse_resolve|\"resolve\"|model in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-469-b04c1947/src/squadron/pipeline/loop_resolve.py"
  - "grep def cascade_candidates|def resolve\\b|pipeline_model|param_model|cli_override in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-469-b04c1947/src/squadron"
  - "grep model_param\\b|cli_override|classify_pipeline\\(|model_override in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-469-b04c1947/src/squadron"
  - "grep \"model\"|step_model|resolver\\.resolve in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-469-b04c1947/src/squadron/pipeline/actions/dispatch.py"
  - "grep def _assemble_params in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-469-b04c1947/src/squadron/cli/commands/run.py"
  - "grep def expand in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-469-b04c1947/src/squadron/pipeline/steps/dispatch.py"
  - "grep _asking\\b|def _asking|def test_a_loops_resolve|opus-high|minimax4 in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-469-b04c1947/tests/pipeline/test_classification.py"
  - "grep opus-high|minimax4 in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-469-b04c1947/src/squadron/models"
  - "grep DISPATCH_FORWARDED_KEYS in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-469-b04c1947/src/squadron/pipeline"
  - "grep params\\.model|params\\[.model.\\]|\"model\" in params|no model at any cascade in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-469-b04c1947/tests/pipeline"
  - "grep model in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-469-b04c1947/src/squadron/pipeline/effort_check.py"
  - "grep \"model\" in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-469-b04c1947/src/squadron/pipeline/steps"
  - "grep params\\.get\\(\"model\"|params\\[\"model\"\\]|\"model\" in context\\.params|get\\(_?MODEL in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-469-b04c1947/src/squadron/pipeline/actions"
turns: 25
promptTokens: 509349
cachedTokens: 450689
cacheWriteTokens: 58642
completionTokens: 9793
durationSeconds: 68.6
costUsd: 0.377887
squadronVersion: 0.26.15
findings:
  - id: F001
    severity: concern
    category: correctness
    summary: "The `model` param is still ignored for other steps that name no model"
    location: "src/squadron/pipeline/classification.py:697-700"
  - id: F002
    severity: note
    category: test-debt
    summary: "No test shows that a resolve's own model beats the param"
    location: "tests/pipeline/test_classification.py:308-323"
  - id: F003
    severity: pass
    category: correctness
    summary: "The resolve step is now classified on the model it runs with"
    location: "src/squadron/pipeline/classification.py:697-700"
---

# Review: code — PR #469

**Verdict:** CONCERNS
**Model:** sonnet-high-behavior

## Recipe

Recipe `sonnet-high-behavior`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review sonnet-high | review | sonnet-high | claude-sonnet-5-6 | ok | 3 findings | $0.3779 |

## Findings

### [CONCERN] The `model` param is still ignored for other steps that name no model

The new merge applies the executor's "params sit under the action config" rule to resolve steps only. That rule holds for every action at run time (`executor.py:1282`).

`DispatchStepType.expand` leaves out `model` when the step doesn't name one (`steps/dispatch.py:179-181`). The run then reads `params["model"]` (`actions/dispatch.py:757`, `1246`, `1252`). The classifier never looks there at these call sites:
- **Top-level steps:** `classification.py:830`
- **Loop, `each` and other container body steps:** `classification.py:640`

Take `params: {model: opus-high}`, a step `dispatch: {effort: low}` and no `-m` override:
- **No pipeline `model:`:** the run is refused with "has no model at any cascade level".
- **Pipeline `model: minimax4`:** the step is classified on `minimax4`, but it runs on `opus-high`.

`summary` steps also leave the key out (`steps/summary.py:94-95`) and read the param at run time (`actions/summary.py:146`). `compact` steps do the same (`actions/compact.py:151`), though the classifier skips rather than refuses them when it finds no model.

The `-v` label has the same gap: `executor.py:1293-1298` passes the config without params, so it can show a model other than the one that runs.

`effort_check.py:199-201` already does this merge for every action. I suggest moving it into one helper and using it at `classification.py:640` and `:830`, as well as in `effort_check`. The special case in `_asking_resolve_steps` could then go. This also removes the second copy of the rule, and the convoluted one-key dict comprehension.

Check `review` and phase steps separately. Their `expand` writes `"model": None` rather than leaving the key out, so a "key is missing" test won't apply to them the same way.

Reviewer: sonnet-high

### [NOTE] No test shows that a resolve's own model beats the param

The new test covers only a resolve with no model. The existing resolve cases that name a model (lines 287-305) set no `model` param. If the merge order at `classification.py:700` were reversed, these tests would still pass. A case with `params={"model": "opus-high"}` and `resolve: {model: minimax4, effort: low}`, expecting no session, would cover it.

Reviewer: sonnet-high

### [PASS] The resolve step is now classified on the model it runs with

The resolve's own `model` still wins, and otherwise the `model` param comes ahead of the pipeline's model. This matches how the run merges them (`executor.py:1282`) and how `effort_check.py:199-201` reads them. The new test covers both failure cases described in the PR.

Reviewer: sonnet-high

### Run Digest

- Response length: 2945 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 25
- Tokens — prompt / cached / cache write / completion / reasoning: 509349 / 450689 / 58642 / 9793 / not computed
- Duration: 68.6 s
- Cost: $0.38
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
