---
docType: review
layer: project
reviewType: code
pr:
  host: github.com
  owner: ecorkran
  repository: squadron
  number: 457
  url: https://github.com/ecorkran/squadron/pull/457
targetKind: pr
rulesSource: project
projectRules: [general.md, python.md, sql.md, testing.md]
project: squadron
verdict: CONCERNS
verdictSource: derived
sourceDocument: https://github.com/ecorkran/squadron/pull/457
aiModel: sonnet-high-behavior
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20261229
dateUpdated: 20261229
reviewedSha: 297607265031952c510263302a74953585f4258e
injected: []
filesRead:
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-457-99554184/src/squadron/pipeline/actions/checks.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-457-99554184/src/squadron/pipeline/run_outcome.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-457-99554184/src/squadron/pipeline/resume_options.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-457-99554184/src/squadron/pipeline/executor.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-457-99554184/src/squadron/pipeline/loop_rules.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-457-99554184/src/squadron/pipeline/checks.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-457-99554184/src/squadron/config/manager.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-457-99554184/src/squadron/pipeline/pause_kind.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-457-99554184/src/squadron/cli/commands/run.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-457-99554184/src/squadron/data/pipelines/implement.yaml"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-457-99554184/src/squadron/data/pipelines/implement-plan.yaml"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-457-99554184/src/squadron/cli/commands/doctor.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-457-99554184/src/squadron/pipeline/state.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-457-99554184/docs/COMMANDS.md"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-457-99554184/src/squadron/pipeline/steps/loop.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-457-99554184/src/squadron/pipeline/steps/checks.py"
searches:
  - "grep _checks|CHECKS|checks\\.commands|read_check_commands|LOOP_EXHAUSTED in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-457-99554184/src/squadron"
  - "grep prior_round_results|def append_step|def _step_state|iteration=|iteration:|action_results= in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-457-99554184/src/squadron/pipeline"
  - "grep checks:|- checks|loop:|each:|on_item_failure|on_exhaust|until: in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-457-99554184/src/squadron/data/pipelines"
  - "grep is not a loop|accept_completes_loop|is_merge_loop|ItemDecision\\.ACCEPT|_refuse.*accept|decision.*accept in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-457-99554184/src/squadron"
  - "grep checks|CHECKS in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-457-99554184/src/squadron/pipeline/steps"
  - "grep def project_config_path in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-457-99554184/src/squadron/config/manager.py"
  - "grep def _not_converging_result|def _loop_exhaust_result|def _loop_failure_status|exhausted=True in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-457-99554184/src/squadron/pipeline/executor.py"
  - "grep action\\.success|ACTION_SUCCESS|StepTypeName\\.CHECKS in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-457-99554184/src/squadron/pipeline/steps/loop.py"
  - "grep checks|wait --json|resume_options|untrusted in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-457-99554184/docs/COMMANDS.md"
  - "grep on_not_converging in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-457-99554184/src/squadron"
  - "grep _checks\\(|\"checks\"|resume_options|_runs_checks|LOOP_EXHAUSTED in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-457-99554184/tests/pipeline"
  - "grep resolve_check_commands|check_commands in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-457-99554184/tests"
  - "grep Setting up the checks in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-457-99554184/docs/PIPELINES.md"
turns: 31
promptTokens: 646384
cachedTokens: 536241
cacheWriteTokens: 110127
completionTokens: 13949
durationSeconds: 93.9
costUsd: 0.634829
squadronVersion: 0.26.10
findings:
  - id: F001
    severity: concern
    category: correctness
    summary: "`checks` can report `passed` for a batch run where an item was held by failed checks"
    location: "src/squadron/pipeline/run_outcome.py:198-204"
  - id: F002
    severity: note
    category: correctness
    summary: "\"Runs checks\" is used to mean \"merge loop\""
    location: "src/squadron/pipeline/resume_options.py:140-141"
  - id: F003
    severity: note
    category: correctness
    summary: "`checks.status` can be `passed` while the checks action failed"
    location: "src/squadron/pipeline/run_outcome.py:218-224"
  - id: F004
    severity: note
    category: error-handling-observability
    summary: "An unusable setting is hidden in default `sq doctor` output, and that path is only partly tested"
    location: "src/squadron/cli/commands/doctor_checks.py:665-668"
  - id: F005
    severity: pass
    category: other
    summary: "Loop round numbering and skipped checks are handled and tested"
    location: "src/squadron/pipeline/run_outcome.py:192-209"
---

# Review: code — PR #457

**Verdict:** CONCERNS
**Model:** sonnet-high-behavior

## Recipe

Recipe `sonnet-high-behavior`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review sonnet-high | review | sonnet-high | claude-sonnet-5-6 | ok | 5 findings | $0.6348 |

## Findings

### [CONCERN] `checks` can report `passed` for a batch run where an item was held by failed checks

`_checks` returns the most recent checks action that was not skipped. An `each` step stores every item's actions as one flat list (`src/squadron/pipeline/executor.py:2647-2648`), so that action belongs to whichever item ran checks last.

The bundled `implement-plan` pipeline uses `on_item_failure: continue`, and its merge loop uses `on_exhaust: fail`. In this case:

1. Item 1 fails its checks and is flagged.
2. Item 2 passes and merges.
3. `sq runs wait --json` and `check_run` report `checks.status: "passed"`, with no failed command or output. `round` is `null`, and `step` is only the name of the `each` step.

The same happens when a later item stops before reaching checks: an earlier item's result is shown as the run's latest.

This is the case the change is meant to solve, an agent finding out which check held a merge. It also undercuts the `check_run` text "with a failed one's output".

For an `each` step, prefer the latest failed or `not_run` checks over a later pass, or report checks per item. Add a test with a failing item followed by a passing one; the new tests only cover loop rounds.

Reviewer: sonnet-high

### [NOTE] "Runs checks" is used to mean "merge loop"

`_runs_checks` is true for any loop whose final round has a checks action. Nothing I found restricts `checks` to `until: action.success` loops.

In a custom loop with, say, `until: review.pass`, `accept_completes_loop` (`src/squadron/pipeline/loop_rules.py:102-108`) ends the loop without running a round. The new text says the opposite: "run the round again; the checks must still pass".

The bundled loops that run checks are all `action.success` merge loops, so only custom pipelines are affected. Testing for the merge action as well as the checks action, or reading the loop's `until`, would make the wording match the behaviour.

Reviewer: sonnet-high

### [NOTE] `checks.status` can be `passed` while the checks action failed

If the commands pass but the record cannot be written, `_check` sets an error and leaves the record status as `passed` (`src/squadron/pipeline/actions/checks.py:104-110`). The action then has `success=False`, but the outcome shows `status: "passed"`. The merge is held, and only `error` says why. A caller that reads `status` alone will think the checks are not the problem.

Reviewer: sonnet-high

### [NOTE] An unusable setting is hidden in default `sq doctor` output, and that path is only partly tested

An unusable `checks.commands` (ignored file, unquoted key, wrong type) holds every merge. It is reported as `WARN`, which `_render_table` hides without `-v` (`src/squadron/cli/commands/doctor.py:66`), so the default output shows only a warning count.

The tests pass a ready-made error string to `check_project_checks`. None covers `resolve_check_commands` turning the `ValueError` into that string, or `doctor` passing it to `run_all_checks`.

Reviewer: sonnet-high

### [PASS] Loop round numbering and skipped checks are handled and tested

For loop steps, `step.iteration - offset` matches the numbering `_reviews` uses. A later skipped check does not hide the last one that ran, and a test covers this. `checks.error` and `checks.commands` are both listed in `untrusted_text`, and `docs/COMMANDS.md` documents them.

Reviewer: sonnet-high

### Run Digest

- Response length: 3662 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 31
- Tokens — prompt / cached / cache write / completion / reasoning: 646384 / 536241 / 110127 / 13949 / not computed
- Duration: 93.9 s
- Cost: $0.63
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
