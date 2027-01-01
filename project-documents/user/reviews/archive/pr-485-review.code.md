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
reviewedSha: d898f42d2420fd954b6c1e4ef9a87a41ea0c2465
injected: []
filesRead:
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-485-5ef9a431/src/squadron/pipeline/item_resume.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-485-5ef9a431/src/squadron/pipeline/control_params.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-485-5ef9a431/src/squadron/pipeline/run_resume.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-485-5ef9a431/src/squadron/pipeline/producer_only.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-485-5ef9a431/src/squadron/cli/commands/run.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-485-5ef9a431/src/squadron/cli/commands/run_item.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-485-5ef9a431/src/squadron/pipeline/until.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-485-5ef9a431/src/squadron/pipeline/executor.py"
searches:
  - "grep RUN_UNTIL|RUN_MAX_COST|RUN_IO_DIR|RUN_PRODUCER_ONLY|RUN_WIDE_PARAMS|RESERVED_PARAMS|reserved_param_error in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-485-5ef9a431/src"
  - "grep select_producer_step|_producer_candidates|narrow_for_run|narrow_to_producer|ProducerOnlyError in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-485-5ef9a431/src"
  - "grep resume_item|retryable_indices|ItemResume|BodyRunner|run_body|ItemRerun in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-485-5ef9a431/src"
  - "grep def resume_params in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-485-5ef9a431/src/squadron/pipeline/state.py"
  - "grep item_rerun|RUN_MAX_COST|cost_cap|read_cost_cap|spent|RUN_START_HEAD|RUN_FIRST_HEAD|record_first_head in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-485-5ef9a431/src/squadron/pipeline/executor.py"
  - "grep run_producer_only|RUN_PRODUCER_ONLY|run_until|RUN_UNTIL|item_params in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-485-5ef9a431/tests"
  - "grep list_step_types|def get_step_type|def bootstrap_step_types in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-485-5ef9a431/src/squadron/pipeline/steps/__init__.py"
  - "grep handle_item_resume|handle_flagged_resume|_set_run_options|_check_io_dir|_apply_param_overrides|max_cost|io_dir|overrides|apply_until|apply_producer_only|check_until|check_producer_only in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-485-5ef9a431/src/squadron/cli/commands/run.py"
  - "grep _load_run|single_each_step|--item|flagged in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-485-5ef9a431/src/squadron/pipeline/item_eligibility.py"
  - "grep max-cost|--io-dir|RUN_MAX_COST|run_max_cost_usd in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-485-5ef9a431/tests/cli"
  - "grep param_overrides|_set_run_options|handle_item_resume|handle_flagged_resume in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-485-5ef9a431"
turns: 20
promptTokens: 435144
cachedTokens: 369010
cacheWriteTokens: 66120
completionTokens: 9512
durationSeconds: 63.8
costUsd: 0.397226
squadronVersion: 0.26.18
findings:
  - id: F001
    severity: fail
    category: correctness
    summary: "Item resume rejects `--max-cost` and `--io-dir`, so the kept values can't be replaced"
    location: "src/squadron/pipeline/item_resume.py:292"
  - id: F002
    severity: note
    category: test-debt
    summary: "The `ProducerOnlyError` branch in `_load_run` has no test"
    location: "src/squadron/pipeline/item_resume.py:224-226"
  - id: F003
    severity: note
    category: consistency-rot
    summary: "The \"changed shape\" message is written twice"
    location: "src/squadron/pipeline/item_resume.py:225"
  - id: F004
    severity: pass
    category: correctness
    summary: "Resume point and unknown step types are handled consistently"
    location: "src/squadron/pipeline/item_resume.py:221"
---

# Review: code — PR #485

**Verdict:** FAIL
**Model:** sonnet-high-behavior

## Recipe

Recipe `sonnet-high-behavior`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review sonnet-high | review | sonnet-high | claude-sonnet-5-6 | ok | 4 findings | $0.3972 |

## Findings

### [FAIL] Item resume rejects `--max-cost` and `--io-dir`, so the kept values can't be replaced

The path is:

1. `run.py:1724` (`--item`) and `run.py:1716` (`--flagged`) call `_set_run_options`, which writes `RUN_MAX_COST` and `RUN_IO_DIR` into the overrides dict.
2. `run_item.py:145` passes that dict as `ResumeRequest.param_overrides`.
3. The override loop at `item_resume.py:300-302` runs `reserved_param_error` on every key. Both keys are in `RESERVED_PARAMS`.

So `sq run --resume <id> --item 1 --decision retry --max-cost 5` ends REJECTED with `'run_max_cost_usd' is reserved; use --max-cost`, even though that flag is what the user typed. `--io-dir` fails the same way, and `--flagged` stops at its first item.

The rejection predates this PR, but its effect is now worse. Before, the stored values were dropped on item resume. Now they are enforced and can't be changed:

- An item that needs more than the stored cap can't be given a higher one. Each rerun builds a new `RunSpend` with the old cap (`executor.py:718`).
- A run whose stored I/O directory has since moved can't be pointed at the new one.

This also contradicts the `--max-cost` help text ("On --resume it replaces the run's cap") and the comment at `control_params.py:20-21`.

**Suggested fix:** give `ResumeRequest` its own `max_cost` and `io_dir` fields, and have `item_params` apply them after the stored values. This keeps reserved keys refused in `param_overrides`. Add a test that runs the CLI item resume with `--max-cost` against a run that has a stored cap, and checks that the new value reaches the body runner. The new test at `test_item_resume_params.py:30` only checks that stored values survive.

Reviewer: sonnet-high

### [NOTE] The `ProducerOnlyError` branch in `_load_run` has no test

The new parametrized test reaches this `except` only through `UntilError` (the `"removed"` case). Nothing covers an item resume of a `--producer-only` run whose pipeline file now has an unknown step type. The listing path for that case is covered in `test_run_resume.py`.

Reviewer: sonnet-high

### [NOTE] The "changed shape" message is written twice

`run.py:307` builds nearly the same message for the same two exceptions. They already differ slightly ("since the run started" and "since run {run_id} started"). A shared helper next to `narrow_for_run` would keep them in step.

Reviewer: sonnet-high

### [PASS] Resume point and unknown step types are handled consistently

- **Same cut everywhere:** item resume now uses `narrow_for_run`, as `_steps_of_run` does for `sq runs list` and `_load_run_definition` does for a plain resume.
- **No more `KeyError`:** `_producer_candidates` raises `ProducerOnlyError` for an unknown step type. The listing maps that to `PIPELINE_CHANGED`, and `--resume` prints it with the step's name.
- **`--until` is kept:** `item_params` now preserves it, so the rerun's narrowing in `_run_pipeline_sdk` and `_run_pipeline` stops at the same step.

Reviewer: sonnet-high

### Run Digest

- Response length: 3270 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 20
- Tokens — prompt / cached / cache write / completion / reasoning: 435144 / 369010 / 66120 / 9512 / not computed
- Duration: 63.8 s
- Cost: $0.40
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
