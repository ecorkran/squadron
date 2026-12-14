---
docType: review
layer: project
reviewType: code
slice: review-loops-stop-when-they-are-not-converging
projectRules: [general.md, python.md, sql.md, testing.md]
project: squadron
verdict: CONCERNS
verdictSource: derived
sourceDocument: project-documents/user/slices/952-slice.review-loops-stop-when-they-are-not-converging.md
aiModel: haiku-line-pass
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20261213
dateUpdated: 20261213
reviewedSha: 916cce73f6f7e7ab0db5a4e8fb38305550543c32
reviewedBlob: 47ea9803d593df3246c1a2cb674d8610d57f87a3
reviewedBlobCurrent: true
parentBlob: 88d8b33e92158715edfb151c033a4b27750a55cf
parentBlobCurrent: true
revision_number: 2
injected: []
filesRead:
  - "src/squadron/pipeline/executor.py"
  - "src/squadron/cli/commands/run.py"
  - "commands/sq/monitor.md"
  - "src/squadron/pipeline/state.py"
  - "src/squadron/pipeline/run_outcome.py"
  - "src/squadron/documents/frontmatter.py"
  - "src/squadron/replay/outcome.py"
searches:
  - "grep ParentConflictBehavior|_print_parent_conflict|_confirm_new_run_over_conflict|parent_conflict_key_errors|_ran_no_rounds|_inner_step_configs|def check_positive_int|def split_document|def review_input_files|def latest_review|def review_file\\b in /Users/manta/source/repos/manta/squadron"
  - "grep not_converging|not converging|NOT_CONVERGING in /Users/manta/source/repos/manta/squadron"
  - "grep class Severity|class Verdict in /Users/manta/source/repos/manta/squadron/src/squadron/review"
  - "grep not_converging|parent_conflict|Step 3|Step 7|review_file in /Users/manta/source/repos/manta/squadron/commands"
  - "grep def get_commands_source in /Users/manta/source/repos/manta/squadron/src"
  - "grep async def _run_loop_rounds|def _loop_exhaust_result|async def _not_converging_result|prior_outputs|def _parent_conflict_result|cwd in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/executor.py"
  - "grep execute_pipeline\\(|cwd=|os\\.getcwd\\(\\)|read_document_max_lines|NOT_CONVERGING_KEY in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/run.py"
  - "grep decision in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/run.py"
  - "grep def record_decision_accept|def _loop_accept_decision_result|ItemDecision in /Users/manta/source/repos/manta/squadron/src"
  - "grep def (_inner_step_configs|_ran_no_rounds|check_positive_int|split_document|review_input_files|latest_review|review_file|met_by_verdict|get_config|_parse_pause_behavior|_misplaced_pause_keys)\\b in /Users/manta/source/repos/manta/squadron/src"
  - "grep parent_conflict_key_errors|PARENT_CONFLICT_KEY\\b in /Users/manta/source/repos/manta/squadron"
  - "grep not_converging|not converging|NOT_CONVERGING in /Users/manta/source/repos/manta/squadron"
  - "grep def get_positive_int_config|def get_typed_config|def set_config|def load_config|check_positive_int\\(|get_positive_int_config\\( in /Users/manta/source/repos/manta/squadron/src"
  - "grep \\breview_file\\b|\\bcheckpoint = |state\\.checkpoint = None|checkpoint=None in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline"
  - "grep class StepState\\b|def _loop_after|_loop_after\\(|def loop_rounds|loop_rounds\\( in /Users/manta/source/repos/manta/squadron/src"
  - "grep read_outcome\\(|from squadron.stats.producer_units import|from squadron.replay.outcome import in /Users/manta/source/repos/manta/squadron/src"
  - "grep line-length|line_length|\\[tool\\.ruff|E501|\\[tool\\.pyright\\]|typeCheckingMode|max-line in /Users/manta/source/repos/manta/squadron"
  - "grep resume_round|from_iteration\\s*=|def _resume_from_iteration|def resume_point in /Users/manta/source/repos/manta/squadron/src"
  - "grep $ in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/executor.py"
  - "grep $ in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/run.py"
  - "grep $ in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/state.py"
  - "grep $ in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/steps/loop.py"
  - "grep def unit_usage|def phase_accepted|def _ran_no_rounds|loop_step|loop\\.action_results|loop\\.iteration in /Users/manta/source/repos/manta/squadron/src/squadron/stats/producer_units.py"
  - "grep ParentConflictBehavior|_print_parent_conflict|_confirm_new_run_over_conflict in /Users/manta/source/repos/manta/squadron"
  - "grep checkpoint_document\\(|\"checkpoint\":|def run_outcome in /Users/manta/source/repos/manta/squadron/src"
  - "grep async def _run_pipeline|def _severity_counts|severity_counts\\(findings\\)|def _command_line|def parent_conflict_key_errors|def _loop_after\\(steps: list\\[StepState\\], phase|def _not_converging_result|def compare_reviews|def severity_counts|read_document_max_lines\\(os\\.getcwd\\(\\)\\)|def _run_loop_rounds in /Users/manta/source/repos/manta/squadron/src/squadron"
turns: 39
promptTokens: 4415628
cachedTokens: 4160191
cacheWriteTokens: 255373
completionTokens: 111549
durationSeconds: 489.8
costUsd: 0.530175
runId: run-20261214-p6-d95ecdc4
squadronVersion: 0.25.11
findings:
  - id: F001
    severity: concern
    category: correctness
    summary: "Replay reader keeps the pre-fix loop record, so accept-by-decision runs are misreported"
    location: "src/squadron/replay/outcome.py:171"
  - id: F002
    severity: concern
    category: correctness
    summary: "Pre-run convergence check reads the limit from the process directory, not the run's directory"
    location: "src/squadron/cli/commands/run.py:401"
  - id: F003
    severity: note
    category: consistency-rot
    summary: "`parent_conflict_key_errors` now also validates `on_not_converging`"
    location: "src/squadron/pipeline/loader.py:350"
  - id: F004
    severity: note
    category: other
    summary: "Doubled space in the commands the operator copies"
    location: "src/squadron/cli/commands/run.py:853"
  - id: F005
    severity: note
    category: type-contract-debt
    summary: "A `type: ignore` hides an unknown-type argument instead of narrowing it"
    location: "src/squadron/pipeline/run_outcome.py:131"
  - id: F006
    severity: note
    category: performance-resource
    summary: "Synchronous config read on the async CLI path"
    location: "src/squadron/cli/commands/run.py:403"
  - id: F007
    severity: note
    category: other
    summary: "Double space in two operator-facing labels"
    location: "src/squadron/cli/commands/run.py:_not_converging_text"
---

# Review: code — slice 952

**Verdict:** CONCERNS
**Model:** haiku-line-pass

## Recipe

Recipe `haiku-line-pass`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh | review | haiku-xhigh | claude-haiku-5-5 | ok | 6 findings | $0.5022 |
| review haiku | review | haiku | claude-haiku-5-5 | ok | 3 findings | $0.0276 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 2 → 2 findings | $0.0003 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| haiku-xhigh | architectural-decay | CONCERN | src/squadron/cli/commands/run.py:824 | Rendering block added to run.py, which is already far past the size guideline |
| haiku | test-debt | CONCERN | tests/pipeline/test_builtin_pipelines.py\#test_only_the_design_loops_of_p4_p45_and_p456_pause_for_a_person | Test asserts P4/P45/P456 design loops set `on_not_converging`, but no pipeline YAML is in the diff |

## Findings

### [CONCERN] Replay reader keeps the pre-fix loop record, so accept-by-decision runs are misreported

`read_outcome` (`replay/outcome.py:107-118`) takes the loop record from its own `_loop_after`, which returns the last loop record. After `sq run --resume <id> --decision accept` on a paused loop, that record is the zero-round accept record: `iteration=0`, no `action_results`, no `prior_round_results`. So `loop_rounds` returns 0 and `rounds` is 1, which counts only the phase. `unit_usage(state.run_id, phase, loop)` then sums only the phase's actions, so the paused rounds' LLM actions and cost are dropped. A run that paused before round 2 (one revise round ran) is reported as 1 round where 2 ran.

The stats copy in `stats/producer_units.py:137-147` was fixed in this diff to return the paused record with `accepted=True`, and `test_a_loop_accepted_by_decision_keeps_the_rounds_it_accepted` covers it. The replay copy was not changed, and none of the new tests in `tests/replay/test_outcome.py` cover the accept case. `read_outcome` feeds `replay/runner.py:286`. Suggested fix: make the stats `_loop_after` public, call it from replay so there is one definition, and add a replay test that mirrors the stats one.

Reviewer: haiku-xhigh

### [CONCERN] Pre-run convergence check reads the limit from the process directory, not the run's directory

`_run_pipeline` calls `read_document_max_lines(os.getcwd())` before the run is created. The executor reads the same limit from the run's `cwd` (`_run_loop_rounds` calls `read_document_max_lines(cwd)`), and `test_the_limit_comes_from_the_runs_directory` in `tests/pipeline/test_convergence_loop.py` asserts that the run directory is the source. If `_run_pipeline` has a run-directory variable in scope, this call should use it. If it does not, the pre-check can accept or refuse a different value from the one the loop later uses. I could not verify which variable is in scope from the diff.

Reviewer: haiku

### [NOTE] `parent_conflict_key_errors` now also validates `on_not_converging`

The function still has the parent-conflict name, but it now checks both pause keys through `_misplaced_pause_keys` (`loader.py:372`). Its docstring already says "a loop's pause keys". Renaming it to something like `loop_pause_key_errors` is low-risk: the call sites are `loader.py:368` and `loader.py:491`, and no test imports the name.

Reviewer: haiku-xhigh

### [NOTE] Doubled space in the commands the operator copies

`_command_line` returns `f"{label} [bold]..."`, and both callers at lines 853-854 pass labels that already end in a space (`"Run one more round anyway: "`, `"Accept the document as is: "`). The printed line therefore has two spaces before the command. The tests collapse whitespace with `" ".join(out.split())`, so they cannot catch it. Drop the trailing spaces from the labels, and assert on the raw line once.

Reviewer: haiku-xhigh

### [NOTE] A `type: ignore` hides an unknown-type argument instead of narrowing it

After `isinstance(findings, list)`, `findings` is `list[Unknown]`, so passing it to `severity_counts` will likely trip `reportUnknownArgumentType` under the strict pyright config. The ignore names `arg-type`, which is not the actual problem. I have not confirmed the exact pyright diagnostic. Narrowing with `cast(list[object], findings)` at the boundary, as `severity_counts` already does internally, removes the suppression.

Reviewer: haiku-xhigh

### [NOTE] Synchronous config read on the async CLI path

`_run_pipeline` is `async def` (`run.py:356`). The pre-check at line 403 calls `read_document_max_lines`, which reads the user and project TOML on the event loop. The project rule says synchronous work inside an async function must be provably under 1 ms, or go through `to_thread`. The executor already does this correctly (`executor.py:2071`). `_run_pipeline` already does synchronous I/O in `validate_pipeline` (line 393), and no other task is running at this point, so the practical risk is low. The one-line fix is `await asyncio.to_thread(read_document_max_lines, os.getcwd())`.

Reviewer: haiku-xhigh

### [NOTE] Double space in two operator-facing labels

The labels `"Run one more round anyway: "` and `"Accept the document as is: "` end with a space, and `_command_line` adds another space before the `[bold]` command. The printed output has two spaces after each colon. The tests collapse whitespace, so they do not catch it. Dropping the trailing space from the labels would fix it.

Reviewer: haiku

### Run Digest

- Response length: 5457 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 39
- Tokens — prompt / cached / cache write / completion / reasoning: 4415628 / 4160191 / 255373 / 111549 / not computed
- Duration: 489.8 s
- Cost: $0.53
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
