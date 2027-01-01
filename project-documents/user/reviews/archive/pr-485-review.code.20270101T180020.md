---
docType: review
layer: project
reviewType: code
pr:
  host: github.com
  owner: ecorkran
  repository: squadron
  number: 485
  url: https://github.com/ecorkran/squadron/pull/485
targetKind: pr
rulesSource: project
projectRules: [general.md, python.md, sql.md, testing.md]
project: squadron
verdict: FAIL
verdictSource: derived
sourceDocument: https://github.com/ecorkran/squadron/pull/485
aiModel: sonnet-high-behavior
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20270101
dateUpdated: 20270101
reviewedSha: 01e63618b2b00b24e20b49e79ef2277b78f83570
injected: []
filesRead:
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-485-fbbd98d4/src/squadron/pipeline/item_resume.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-485-fbbd98d4/src/squadron/pipeline/producer_only.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-485-fbbd98d4/src/squadron/pipeline/run_resume.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-485-fbbd98d4/src/squadron/pipeline/item_eligibility.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-485-fbbd98d4/src/squadron/pipeline/until.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-485-fbbd98d4/src/squadron/cli/commands/run.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-485-fbbd98d4/src/squadron/cli/commands/run_item.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-485-fbbd98d4/src/squadron/pipeline/steps/__init__.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-485-fbbd98d4/tests/pipeline/run_listing_support.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-485-fbbd98d4/tests/pipeline/test_run_resume.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-485-fbbd98d4/src/squadron/pipeline/control_params.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-485-fbbd98d4/src/squadron/pipeline/executor.py"
searches:
  - "grep narrow_for_run|ProducerOnlyError|UntilError|select_producer_step|narrow_to_producer|apply_until in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-485-fbbd98d4/src"
  - "grep item_resume|retryable_indices|load_pipeline|single_each_step in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-485-fbbd98d4/src"
  - "grep get_step_type\\( in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-485-fbbd98d4/src"
  - "grep def resume_params|def load_target in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-485-fbbd98d4/src/squadron/pipeline/state.py"
  - "grep def bootstrap_step_types in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-485-fbbd98d4/src/squadron/pipeline/steps"
  - "grep item_rerun in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-485-fbbd98d4/src/squadron/pipeline/executor.py"
  - "grep def first_unfinished_step_of in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-485-fbbd98d4/src/squadron/pipeline/state.py"
  - "grep RUN_UNTIL|run_until|RESERVED_PARAMS|RUN_PRODUCER_ONLY in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-485-fbbd98d4"
  - "grep item_params|resume_item\\(|item_rerun|run_until|RUN_UNTIL|until in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-485-fbbd98d4/tests/pipeline"
  - "grep item_rerun|RESERVED_PARAMS|narrow_ in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-485-fbbd98d4/src/squadron"
turns: 25
promptTokens: 424640
cachedTokens: 339716
cacheWriteTokens: 84910
completionTokens: 8784
durationSeconds: 56.5
costUsd: 0.462031
squadronVersion: 0.26.18
findings:
  - id: F001
    severity: fail
    category: correctness
    summary: "Accepted item resume runs past the run's `--until` step"
    location: "src/squadron/pipeline/item_resume.py:220"
  - id: F002
    severity: pass
    category: error-handling-observability
    summary: "An unknown step type no longer ends the run listing"
    location: "src/squadron/pipeline/producer_only.py:69-81"
  - id: F003
    severity: note
    category: error-handling-observability
    summary: "Pipeline load failures are still unhandled in `_load_run`"
    location: "src/squadron/pipeline/item_resume.py:218-225"
---

# Review: code — PR #485

**Verdict:** FAIL
**Model:** sonnet-high-behavior

## Recipe

Recipe `sonnet-high-behavior`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review sonnet-high | review | sonnet-high | claude-sonnet-5-6 | ok | 3 findings | $0.4620 |

## Findings

### [FAIL] Accepted item resume runs past the run's `--until` step

Line 220 now validates against the cut pipeline, but execution does not use that cut:

1. `item_params` (`item_resume.py:290`) removes every key in `RESERVED_PARAMS` from the stored params, including `run_until` (`control_params.py:54`).
2. The body runner passes those params to `_run_pipeline_sdk` (`run_item.py:148-157`).
3. `narrow_for_run` (`run.py:620`) and `narrow_until_for_params` (`run.py:473`) therefore leave the pipeline whole.
4. `execute_pipeline` starts at the `each` step and carries on through every later step (`executor.py:739-863`).

For the PR's own case (`--until slices`, with `each` steps `slices` and `fixes`):

- After `slices`, the `fixes` step also receives `item_rerun` (`executor.py:814`, `2636-2637`).
- It runs the same item through its body and replaces that item's record in the `slices` report.
- Any later non-`each` steps run as well.

This spends model calls and changes git for work that `--until` excluded. `--flagged` repeats it for every open item.

Before this change, the two-`each` case was rejected with "has 2 each steps", so this PR opens that path. A pipeline with one `each` step followed by other steps already passed validation and ran past the cut, from the same cause.

**Fix:** keep the stored `run_until` in the params handed to the body runner. It records how the run was shaped, not an earlier decision. `-p run_until=…` is still refused for overrides.

The same drop at line 290 also removes `run_max_cost_usd`, `run_io_dir` and `run_first_head`. Their definitions in `control_params.py` say a resume keeps them, so check those while fixing this.

**Test:** the new test (`tests/pipeline/test_item_resume_validation.py:192-214`) only calls `retryable_indices`, so it never reaches execution. Add one that runs `resume_item` on an `--until` run and asserts that no step after the cut runs.

Reviewer: sonnet-high

### [PASS] An unknown step type no longer ends the run listing

`_producer_candidates` now raises `ProducerOnlyError` and logs a warning naming the step, instead of letting `KeyError` escape from `get_step_type`. `_steps_of_run` (`run_resume.py:208-212`) and `_load_run_definition` (`run.py:303-307`) already handle that error. Refusing rather than skipping the step is reasonable, since it may be a misspelled producer. Both the definition path and the listing path have tests.

Reviewer: sonnet-high

### [NOTE] Pipeline load failures are still unhandled in `_load_run`

This predates the PR. A missing or malformed pipeline file raises from `load_pipeline`, and the new `except` clauses do not cover it. `retryable_indices` would end in a traceback instead of a `REJECTED` outcome. `_load_run_definition` (`run.py:308-314`) handles these cases for a plain `--resume`.

Reviewer: sonnet-high

### Run Digest

- Response length: 3119 chars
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
- Tokens — prompt / cached / cache write / completion / reasoning: 424640 / 339716 / 84910 / 8784 / not computed
- Duration: 56.5 s
- Cost: $0.46
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
