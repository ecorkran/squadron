---
docType: review
layer: project
reviewType: code
slice: choose-the-effort-for-one-review-or-one-pipeline-step
projectRules: [general.md, python.md, sql.md, testing.md]
project: squadron
verdict: PASS
verdictSource: derived
sourceDocument: project-documents/user/slices/958-slice.choose-the-effort-for-one-review-or-one-pipeline-step.md
aiModel: sonnet-high-behavior
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20261230
dateUpdated: 20261230
reviewedSha: 6a8c3cc6582fd18ef4105f50818b9444854ee2f4
reviewedTree: baba81004d0ca549f496d398e7816c4a5e10d65b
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
  - "src/squadron/cli/commands/run.py"
  - "src/squadron/cli/commands/run_background_checks.py"
  - "src/squadron/pipeline/steps/__init__.py"
searches:
  - "grep classify_pipeline|\\.steps\\b.*classif|classification\\.steps|StepClassification|session_effort|needs_persistent_session|_session_level_asked|configured_resolve_steps|resolve_step\\( in /Users/manta/source/repos/manta/squadron/src"
  - "grep def body_steps|def readable_effort|def asked_effort|def calls_no_new_model|STEP_EFFORT_KEY =|EFFORT_KEY = in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep RESOLVE_KEY|resolve_config|\\\"resolve\\\" in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep resolve_config|loop_config\\.resolve|_resolve_loop_notes|def _execute_loop_body|def _execute_loop_step|parse_loop_config\\(|_parse_resolve|_validate_resolve|_resolve_errors in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline"
  - "grep _SESSION_MODEL_ACTION_TYPES =|_MODEL_DISPATCHING_ACTION_TYPES = in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline"
  - "grep class DispatchStepType in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/steps"
  - "grep ^from|^import|bootstrap_step_types in /Users/manta/source/repos/manta/squadron/tests/cli/commands/test_run_pipeline_lazy.py"
  - "grep ^(from|import) .*steps|^\\s+(from|import) squadron\\.pipeline\\.steps|bootstrap_step_types\\(\\) in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline"
  - "grep steps\\.loop|steps import|loop_commit|merge_loop_render|review_revise|steps\\.utils in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/executor.py"
  - "grep bootstrap_step_types|steps\\.loop in /Users/manta/source/repos/manta/squadron/tests/conftest.py"
  - "list_files tests/**/conftest.py in ."
  - "grep ^bootstrap_step_types\\(\\)|^\\S.*bootstrap_step_types\\(\\)|steps\\.loop\\b in /Users/manta/source/repos/manta/squadron/src"
  - "grep bootstrap_step_types|_session_level_asked|autouse in /Users/manta/source/repos/manta/squadron/tests/cli"
  - "grep bootstrap_step_types|autouse|steps\\.loop in /Users/manta/source/repos/manta/squadron/tests"
turns: 24
promptTokens: 489889
cachedTokens: 413904
cacheWriteTokens: 75971
completionTokens: 12975
durationSeconds: 85.7
costUsd: 0.475695
runId: run-20261230-p456-7c967283
squadronVersion: 0.26.15
findings:
  - id: F001
    severity: pass
    category: correctness
    summary: "Resolve dispatch is handled consistently by classification, the effort check and the executor"
    location: "src/squadron/pipeline/loop_resolve.py:61-70"
---

# Review: code — slice 958

**Verdict:** PASS
**Model:** sonnet-high-behavior
**Earlier findings:** carried 0, new 1, closed 1

## Recipe

Recipe `sonnet-high-behavior`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review sonnet-high | review | sonnet-high | claude-sonnet-5-6 | ok | 2 findings | $0.4757 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| sonnet-high | test-debt | CONCERN | tests/cli/commands/test_run_pipeline_lazy.py:300-307 | New lazy-session test depends on another test registering the `loop` step type |

## Earlier findings

Round diff: 32af1a59b5f2614c10aa9fed6748d9463dba7378..6a8c3cc6582fd18ef4105f50818b9444854ee2f4.

| Id | Severity | Location | Title | Result | Decided by | Note |
|---|---|---|---|---|---|---|
| F001 | CONCERN | src/squadron/pipeline/classification.py:289-295 | A loop's `resolve:` level is checked against a session level picked without it | closed | judge | — |

## Findings

### [PASS] Resolve dispatch is handled consistently by classification, the effort check and the executor

- **Shared construction:** `configured_resolve_steps` replaces the inline version in `effort_check.py`, and all three readers now use it.
- **Effect on keyless steps:** `only_when_asked` rows are left out of the no-key comparison in `_session_refusals`, so a resolve's level cannot silently change a later step that has none.
- **Coverage:** the new tests cover the asking, no-key, no-tools and other-provider cases, and both refusal outcomes.

Reviewer: sonnet-high

### Run Digest

- Response length: 1124 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 24
- Tokens — prompt / cached / cache write / completion / reasoning: 489889 / 413904 / 75971 / 12975 / not computed
- Duration: 85.7 s
- Cost: $0.48
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
