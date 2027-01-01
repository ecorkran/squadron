---
docType: review
layer: project
reviewType: code
pr:
  host: github.com
  owner: ecorkran
  repository: squadron
  number: 487
  url: https://github.com/ecorkran/squadron/pull/487
targetKind: pr
rulesSource: project
projectRules: [general.md, python.md, sql.md, testing.md]
project: squadron
verdict: CONCERNS
verdictSource: derived
sourceDocument: https://github.com/ecorkran/squadron/pull/487
aiModel: sonnet-high-behavior
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20270101
dateUpdated: 20270101
reviewedSha: 0962d9747a1332900505dc60b8d635f8e84f05bd
injected: []
filesRead:
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-487-e407e4b5/src/squadron/pipeline/effort_check.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-487-e407e4b5/src/squadron/pipeline/classification.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-487-e407e4b5/src/squadron/pipeline/loader.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-487-e407e4b5/src/squadron/pipeline/control_params.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-487-e407e4b5/src/squadron/pipeline/loop_resolve.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-487-e407e4b5/src/squadron/pipeline/executor.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-487-e407e4b5/src/squadron/pipeline/steps/dispatch.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-487-e407e4b5/src/squadron/cli/commands/run.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-487-e407e4b5/docs/PIPELINES.md"
searches:
  - "grep step_model|asked_models|step_step_model in ."
  - "grep validate_pipeline\\(|removed_key_errors|unknown_key_errors in src"
  - "grep def body_steps|def inner_steps|def configured_resolve_steps|def _parse_resolve|resolve: in src/squadron/pipeline"
  - "grep compact|COMPACT in src/squadron/pipeline"
  - "grep load_pipeline\\(|RESOLVE_KEY|resolve_step\\(|configured_resolve_steps\\( in src"
  - "grep step_model|step model|step-level model|Step-level|[45]-level|five-level in ."
  - "grep _load_run_definition|_definition_for_resume|_run_pipeline\\(|_run_pipeline_sdk\\(|_execute_run\\(|def _\\w*resume\\w*\\( in src/squadron/cli/commands/run.py"
  - "grep load_pipeline|validate_pipeline in src/squadron/pipeline"
  - "grep def _assemble_params in src/squadron/cli/commands/run.py"
turns: 22
promptTokens: 639345
cachedTokens: 554739
cacheWriteTokens: 84590
completionTokens: 13541
durationSeconds: 90.0
costUsd: 0.531296
squadronVersion: 0.26.18
findings:
  - id: F001
    severity: concern
    category: correctness
    summary: "`step_model` passed as a param is now silently ignored"
    location: "src/squadron/pipeline/resolver.py:47-54"
  - id: F002
    severity: note
    category: other
    summary: "Skipping `compact` rows can now refuse a pipeline that used to start"
    location: "src/squadron/pipeline/classification.py:297"
  - id: F003
    severity: pass
    category: correctness
    summary: "A pool no longer hides a session-written `summary` from the effort check"
    location: "src/squadron/pipeline/effort_check.py:201-209"
  - id: F004
    severity: pass
    category: correctness
    summary: "The removed step key is refused without `--strict`"
    location: "src/squadron/pipeline/loader.py:352-368"
---

# Review: code — PR #487

**Verdict:** CONCERNS
**Model:** sonnet-high-behavior

## Recipe

Recipe `sonnet-high-behavior`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review sonnet-high | review | sonnet-high | claude-sonnet-5-6 | ok | 4 findings | $0.5313 |

## Findings

### [CONCERN] `step_model` passed as a param is now silently ignored

The step key `step_model` had no effect at run time, but the param of the same name did. The executor merges run params under every action's config (`src/squadron/pipeline/executor.py:1280`), and the old `asked_models` read `params["step_model"]`. So `-p step_model=opus`, or `params: {step_model: ...}` in a pipeline, took priority over the CLI model and the pipeline model. The old `test_execute_model_resolution` exercised this path.

After this change, nothing reads or rejects that param:
- `removed_key_errors` only looks at `step.config`.
- `_assemble_params` accepts undeclared `-p` keys.
- The run goes ahead on a different model with no message, which is the failure #481 describes.

The same removed read affects:
- `dispatch.py` (session and one-shot paths)
- `review.py` (`_classify_recipe` and model resolution)
- `findings_addressed/judge.py`
- `cf_op.py`
- `executor.py:962-965` (`_claude_candidate`)

Refuse the param at both entry points. One way is to add `step_model` to `RESERVED_PARAMS` in `control_params.py`, which already covers declared pipeline params and `-p`, with text pointing to `--model` or `model:`. Add a test for each entry point.

Reviewer: sonnet-high

### [NOTE] Skipping `compact` rows can now refuse a pipeline that used to start

This affects a `compact` whose model alias carries an effort, for example `high`, in `[compact, dispatch (no key), dispatch effort: high]`.

- **Before:** the compact opened the session at `high`, the level matched the request, and the run started.
- **Now:** the keyless dispatch opens the session without an effort, so the third step is refused.

This follows the stated rule that `compact` no longer decides the level when a step asks for one. Adding `effort: high` to the second step clears the refusal. No test covers a compact alias that has its own effort.

Reviewer: sonnet-high

### [PASS] A pool no longer hides a session-written `summary` from the effort check

A `summary` without a model now keeps only the pool's Claude members. With none left, `in_claude_session` still counts it through `uses_session_model`, so a changed session level is refused. The new test covers both a single non-Claude model and a pool.

Reviewer: sonnet-high

### [PASS] The removed step key is refused without `--strict`

`validate_pipeline` calls `removed_key_errors` regardless of `strict`, and both the SDK and prompt-only run paths call `validate_pipeline`, including `--resume`. The tests cover the top level and `loop`, `each` and `fan_out` bodies, and `unknown_key_errors` does not report the key a second time. `docs/PIPELINES.md` already describes the 4-level cascade.

Reviewer: sonnet-high

### Run Digest

- Response length: 3023 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 22
- Tokens — prompt / cached / cache write / completion / reasoning: 639345 / 554739 / 84590 / 13541 / not computed
- Duration: 90.0 s
- Cost: $0.53
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
