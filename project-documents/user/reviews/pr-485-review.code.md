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
verdict: CONCERNS
verdictSource: derived
sourceDocument: https://github.com/ecorkran/squadron/pull/485
aiModel: sonnet-high-behavior
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20270101
dateUpdated: 20270101
reviewedSha: e03034e2746b5442ffa7ad81609fc4765813dc28
injected: []
filesRead:
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-485-237d05ac/src/squadron/pipeline/item_resume.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-485-237d05ac/src/squadron/cli/commands/run.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-485-237d05ac/src/squadron/cli/commands/run_item.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-485-237d05ac/src/squadron/pipeline/run_resume.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-485-237d05ac/src/squadron/pipeline/producer_only.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-485-237d05ac/src/squadron/pipeline/until.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-485-237d05ac/src/squadron/pipeline/control_params.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-485-237d05ac/src/squadron/pipeline/executor.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-485-237d05ac/src/squadron/pipeline/actions/review.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-485-237d05ac/src/squadron/pipeline/head_stamp.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-485-237d05ac/docs/PIPELINES.md"
searches:
  - "grep RUN_MAX_COST|RUN_IO_DIR|RUN_PRODUCER_ONLY|RUN_UNTIL|narrow_for_run|item_params|retryable_indices|resume_item\\(|RUN_WIDE_PARAMS|select_producer_step|ProducerOnlyError|RESERVED_PARAMS in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-485-237d05ac/src"
  - "grep handle_item_resume|handle_flagged_resume|check_item_flags|_set_run_options|_apply_param_overrides|_refuse_effort_on_resume|RUN_WIDE in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-485-237d05ac/src/squadron/cli/commands/run.py"
  - "grep record_first_head|RUN_FIRST_HEAD|RUN_START_HEAD|RESUMED_FROM_HANDOFF|PARENT_CONFLICT_RULING in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-485-237d05ac/src/squadron"
  - "grep def resume_params in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-485-237d05ac/src/squadron/pipeline/state.py"
  - "grep single_each_step|enter_run_directory\\( in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-485-237d05ac/src"
  - "grep run_first_head|RUN_FIRST_HEAD|dropped stored in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-485-237d05ac/tests"
  - "grep (max-cost|cost cap|max_cost_usd).*(invocation|resume|per run|each item)|(invocation|resume|each item).*(max-cost|cost cap|max_cost_usd) in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-485-237d05ac"
  - "grep item_rerun in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-485-237d05ac/src/squadron/pipeline/executor.py"
  - "grep retryable_indices|--flagged|dropped stored in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-485-237d05ac/tests"
  - "grep max.cost|max_cost|io.dir|io_dir|RUN_MAX_COST|RUN_IO_DIR in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-485-237d05ac/tests"
  - "grep BudgetExhaustedError|RunSpend\\(|FlagKind\\.PAUSED|FlagKind\\.\\w*BUDGET|halt =  in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-485-237d05ac/src/squadron/pipeline"
  - "grep COST_CAP|is_cost_cap in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-485-237d05ac/src/squadron/pipeline"
turns: 25
promptTokens: 536188
cachedTokens: 460529
cacheWriteTokens: 75643
completionTokens: 12153
durationSeconds: 76.0
costUsd: 0.470933
squadronVersion: 0.26.18
findings:
  - id: F001
    severity: concern
    category: correctness
    summary: "A `--flagged` retry applies the cost cap to each item separately and continues after a cap failure"
    location: "src/squadron/pipeline/item_resume.py:302"
  - id: F002
    severity: note
    category: correctness
    summary: "Item resume still drops `run_first_head`"
    location: "src/squadron/pipeline/item_resume.py:292"
  - id: F003
    severity: note
    category: consistency-rot
    summary: "The override exemption is wider than its comment"
    location: "src/squadron/pipeline/item_resume.py:302"
  - id: F004
    severity: note
    category: error-handling-observability
    summary: "A missing or unparseable pipeline file is still not turned into a refusal"
    location: "src/squadron/pipeline/item_resume.py#_load_run"
  - id: F005
    severity: pass
    category: correctness
    summary: "Resume detection and the listing now use the same cut"
    location: "src/squadron/pipeline/item_resume.py:221"
  - id: F006
    severity: pass
    category: error-handling-observability
    summary: "An unknown step type is refused by name"
    location: "src/squadron/pipeline/producer_only.py:69-78"
---

# Review: code — PR #485

**Verdict:** CONCERNS
**Model:** sonnet-high-behavior

## Recipe

Recipe `sonnet-high-behavior`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review sonnet-high | review | sonnet-high | claude-sonnet-5-6 | ok | 6 findings | $0.4709 |

## Findings

### [CONCERN] A `--flagged` retry applies the cost cap to each item separately and continues after a cap failure

This line lets `--max-cost` through on item resume, and `RUN_WIDE_PARAMS` also keeps the stored cap. The cap does not bound a `--flagged` retry as a whole:

- `handle_flagged_resume` (`src/squadron/cli/commands/run_item.py:108-124`) calls `resume_item` once per item.
- Each call reaches `execute_pipeline`, which creates a new `RunSpend(cost_cap)` starting at $0 (`src/squadron/pipeline/executor.py:718`).
- An item that crosses the cap is only flagged, so the outcome is `FLAGGED`. The loop stops only for `PAUSED`, `REJECTED` or `HALTED`, so the next item starts with the full cap again.

`sq run --resume <id> --flagged --max-cost 2` over 10 items can therefore spend $20 or more. `docs/PIPELINES.md:1631-1633` says each `sq run --resume` counts from $0, and that a cap failure ends an `each` batch even with `on_item_failure: continue`. The flagged loop matches neither statement. The new comment at `src/squadron/pipeline/control_params.py:59-61` presents the kept cap as the limit on spend.

Either carry the spend across the loop, or stop the loop at the first item that fails on the cap. Add a test with two flagged items for whichever you choose.

Reviewer: sonnet-high

### [NOTE] Item resume still drops `run_first_head`

`sq run` records `RUN_FIRST_HEAD` at run creation so that every resume keeps it (`src/squadron/pipeline/head_stamp.py:35-42`). It is reserved but not in `RUN_WIDE_PARAMS`, so item resume removes it. The executor's `setdefault` (`executor.py:666`) then replaces it with the current HEAD.

The practical effect is small. The value only supplies a review's default diff when the params name no subject, and batch runs usually carry `plan`. The drop also logs "dropped stored run_first_head; a decision sets them", which is untrue for this key. This behavior predates the PR.

Reviewer: sonnet-high

### [NOTE] The override exemption is wider than its comment

The comment names `--max-cost` and `--io-dir`, but `RUN_WIDE_PARAMS` also exempts `run_until` and `run_producer_only` from the reserved-key rejection. The CLI rejects those from `-p` (`run.py:1715`, `run.py:1723`), so I found no reachable bug.

A `run_until` override passed straight into `ResumeRequest` would change the cut used to execute, but not the one `_load_run` used to find the `each` step. A separate two-key set for the overrides would keep the check tight.

Reviewer: sonnet-high

### [NOTE] A missing or unparseable pipeline file is still not turned into a refusal

`_load_run` now handles `ProducerOnlyError` and `UntilError`, but not load failures such as `FileNotFoundError`, YAML errors or validation errors. `retryable_indices` catches only `_Stop`, so `--flagged` would surface these as exceptions rather than a `REJECTED` outcome. This predates the PR.

The new `ProducerOnlyError` arm at line 224 also has no test through `_load_run`; the new parametrized cases reach only the `UntilError` path.

Reviewer: sonnet-high

### [PASS] Resume detection and the listing now use the same cut

`_load_run` and `_steps_of_run` (`run_resume.py:209`) both use `narrow_for_run`. The new test covers a cut that works, a cut that leaves two `each` steps, and a cut at a step that no longer exists.

Reviewer: sonnet-high

### [PASS] An unknown step type is refused by name

The check runs before `get_step_type`, logs a warning and raises `ProducerOnlyError`. `_steps_of_run` maps that to `PIPELINE_CHANGED`, and `_load_run_definition` prints it. Tests cover both the selector and the listing's resolution.

Reviewer: sonnet-high

### Run Digest

- Response length: 3931 chars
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
- Tokens — prompt / cached / cache write / completion / reasoning: 536188 / 460529 / 75643 / 12153 / not computed
- Duration: 76.0 s
- Cost: $0.47
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
