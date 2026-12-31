---
docType: review
layer: project
reviewType: code
slice: choose-the-effort-for-one-review-or-one-pipeline-step
projectRules: [general.md, python.md, sql.md, testing.md]
project: squadron
verdict: CONCERNS
verdictSource: derived
sourceDocument: project-documents/user/slices/958-slice.choose-the-effort-for-one-review-or-one-pipeline-step.md
aiModel: sonnet-high-behavior
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20261230
dateUpdated: 20261230
reviewedSha: cb2951a30e7b4d5afbe366fbdd5d7f059224980a
reviewedTree: 1577ce595ca5dfc3fcfa8d1964b4c77ae02bc2a9
reviewedBlob: ede03f908da8e1b755f517038cefbe9183904b81
reviewedBlobCurrent: true
parentBlob: d3eda48bc6a317417c12a1b25597830652389c77
parentBlobCurrent: true
revision_number: 1
injected: []
filesRead:
  - "src/squadron/pipeline/classification.py"
  - "src/squadron/pipeline/effort_check.py"
  - "src/squadron/pipeline/loop_resolve.py"
  - "src/squadron/pipeline/executor.py"
  - "src/squadron/cli/commands/review.py"
  - "docs/COMMANDS.md"
  - "src/squadron/pipeline/step_effort.py"
  - "src/squadron/cli/commands/run_background_checks.py"
  - "src/squadron/cli/commands/run.py"
  - "src/squadron/pipeline/steps/dispatch.py"
  - "src/squadron/pipeline/resolver.py"
  - "src/squadron/pipeline/run_session.py"
  - "docs/PIPELINES.md"
searches:
  - "grep _session_level_asked|session_effort|needs_persistent_session|only_when_asked|configured_resolve_steps|\\.steps\\b in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep _session_level_asked|session_effort|needs_persistent_session|session_opener|classification\\.steps|\\.container_path in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep RESOLVE_KEY|resolve_step\\(|def _run_resolve|lazy|session_level in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/executor.py"
  - "grep \"review slice\"|review_app\\.command|@review\\w*\\.command|def review_slice|--against|--revise-model|\"--max\" in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands"
  - "grep resolve:|RESOLVE_KEY in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep pipeline_model\\s*=|ModelResolver\\( in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep merged_params|\\*\\*step|_MODEL_KEY|params=\\{ in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/executor.py"
  - "grep effort in /Users/manta/source/repos/manta/squadron/docs/PIPELINES.md"
  - "grep action_model\\s*=|step_model\\s*=|\\.get\\(\"model\"\\)|params\\.get\\(\"step_model\"\\) in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/actions/dispatch.py"
  - "grep _session_level_asked|passed_over|_loops_resolve|resolve.*effort|effort.*resolve in /Users/manta/source/repos/manta/squadron/tests"
turns: 27
promptTokens: 487534
cachedTokens: 406190
cacheWriteTokens: 81330
completionTokens: 10882
durationSeconds: 71.5
costUsd: 0.475491
runId: run-20261230-p456-7c967283
squadronVersion: 0.26.15
findings:
  - id: F001
    severity: concern
    category: correctness
    summary: "A resolve with `effort:` but no `model:` is classified by a different model rule than it runs by"
    location: "src/squadron/pipeline/classification.py:793"
  - id: F002
    severity: pass
    category: documentation-drift
    summary: "The `review slice` docs match the command"
    location: "docs/COMMANDS.md:69-93"
---

# Review: code — slice 958

**Verdict:** CONCERNS
**Model:** sonnet-high-behavior
**Earlier findings:** carried 0, new 2, closed 0

## Recipe

Recipe `sonnet-high-behavior`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review sonnet-high | review | sonnet-high | claude-sonnet-5-6 | ok | 2 findings | $0.4755 |

## Earlier findings

Round diff: 8bb084f4e8e5f4be516b93980afa0c3bf198d913..1577ce595ca5dfc3fcfa8d1964b4c77ae02bc2a9.

## Findings

### [CONCERN] A resolve with `effort:` but no `model:` is classified by a different model rule than it runs by

Asking resolve steps now go through `_classify_container_inner`. That function looks for a model only in the action config, then in the resolver's cascade: `--model`, the pipeline's `model:`, then the config default. It does not look at `params["model"]`.

The run does look there. The executor merges params under the action config (`executor.py:1282`), and dispatch reads `context.params["model"]` (`dispatch.py:757`). `effort_check._models` (`effort_check.py:200-201`) and `_claude_candidate` (`executor.py:963`) do the same.

- **Rejected run:** take a pipeline with `params: {model: opus}`, no top-level `model:`, body steps that use `"{model}"`, and `resolve: {effort: low}`. Unless `--model` or `-p model=` is given, classification now raises `Container step ... inner step 'resolve' action 'dispatch' has no model at any cascade level`. Before this change the resolve had no row, so this error could not occur.
- **Wrong row:** if the pipeline also has a top-level `model:` that differs from `params.model`, the resolve row is classified on a model it won't run on. That can change whether a session opens, and at what level.

Shipped pipelines all set `model:` on `resolve`, so only user-written pipelines are exposed.

To fix it, have `_asking_resolve_steps` fill `model` from `classify_params` when the resolve config has none, as `effort_check._models` does. Add a case without a `model` key to `test_a_loops_resolve_opens_a_session_only_when_it_asks_a_level_there`. All four current cases name a model.

Reviewer: sonnet-high

### [PASS] The `review slice` docs match the command

The arguments and the `--against`, `--effort`, `--max` and `--revise-model` rows agree with `review_slice` in `src/squadron/cli/commands/review.py:1221-1293`.

Reviewer: sonnet-high

### Run Digest

- Response length: 2176 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 27
- Tokens — prompt / cached / cache write / completion / reasoning: 487534 / 406190 / 81330 / 10882 / not computed
- Duration: 71.5 s
- Cost: $0.48
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
