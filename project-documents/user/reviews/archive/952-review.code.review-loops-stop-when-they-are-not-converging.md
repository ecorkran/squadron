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
reviewedSha: 355af2b81ea92c668105bd03f0f1ae76a03a1359
reviewedBlob: 2938d1798d2d7ca38be3db7913c7b6543dd4e57f
reviewedBlobCurrent: true
parentBlob: 88d8b33e92158715edfb151c033a4b27750a55cf
parentBlobCurrent: true
revision_number: 1
injected: []
filesRead:
  - "src/squadron/pipeline/convergence.py"
  - "src/squadron/pipeline/executor.py"
  - "src/squadron/cli/commands/run.py"
  - "src/squadron/pipeline/actions/review_outputs.py"
  - "src/squadron/documents/frontmatter.py"
  - "src/squadron/config/manager.py"
  - "src/squadron/pipeline/loop_config.py"
  - "src/squadron/pipeline/state.py"
  - "src/squadron/pipeline/run_outcome.py"
  - "src/squadron/stats/producer_units.py"
  - "src/squadron/replay/outcome.py"
  - "src/squadron/benchmark/replay_outcome.py"
  - "src/squadron/pipeline/steps/loop.py"
  - "project-documents/user/slices/952-slice.review-loops-stop-when-they-are-not-converging.md"
  - "commands/sq/monitor.md"
  - "tests/stats/test_producer_units.py"
searches:
  - "grep . in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/convergence.py"
  - "grep def (split_document|review_input_files|latest_review|review_file|check_positive_int|get_config|met_by_verdict|_ran_no_rounds|_inner_step_configs|parent_conflict_key_errors)\\b in /Users/manta/source/repos/manta/squadron/src"
  - "grep parent_conflict_key_errors|not_converging|NOT_CONVERGING|on_not_converging in /Users/manta/source/repos/manta/squadron"
  - "grep async def _run_loop_rounds|def _loop_exhaust_result|async def _run_loop_step|def _parent_conflict_result|_run_loop_rounds\\(|def _seed_resume_outputs|prior_outputs in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/executor.py"
  - "grep start_iteration|start_from_iteration|resume_round in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline"
  - "grep start_from_iteration|\\.iteration\\b in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/run.py"
  - "grep from_iteration in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands"
  - "grep resume_iteration|implicit_iteration in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/run.py"
  - "grep def resume_iteration_for in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/state.py"
  - "grep except (Exception|BaseException)|except: in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/executor.py"
  - "grep except (ValueError|Exception|typer\\.Exit|PluginLoadError)|finalize\\( in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/run.py"
  - "grep class ActionResult|findings|verdict: in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/models.py"
  - "grep class Severity|class Verdict|FAIL =|CONCERN =|NOTE =|PASS = in /Users/manta/source/repos/manta/squadron/src/squadron/review/models.py"
  - "grep \"severity\" in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/actions"
  - "grep Severity\\(|\\.findings\\s*=|findings= in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep checkpoint_document\\(|run_outcome\\( in /Users/manta/source/repos/manta/squadron/src"
  - "grep def _loop_after|from squadron.stats.producer_units import|_loop_after in /Users/manta/source/repos/manta/squadron/src/squadron/replay/outcome.py"
  - "grep def _loop_accept_decision_result|def _loop_skip_result in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/executor.py"
  - "grep parent_conflict_key_errors in /Users/manta/source/repos/manta/squadron"
  - "grep on_not_converging|on_parent_conflict in /Users/manta/source/repos/manta/squadron/src/squadron/data/pipelines"
  - "grep accept|CONCERNS|not_converging|D2|D3 in /Users/manta/source/repos/manta/squadron/project-documents/user/slices/952-slice.review-loops-stop-when-they-are-not-converging.md"
  - "grep class StepState\\b|class ParentConflictPause|class CheckpointState|def restored_action_results in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline"
  - "grep line-length|line_length|\\[tool\\.ruff|select\\s*=|extend-select in /Users/manta/source/repos/manta/squadron"
  - "grep ^.{105,}$ in /Users/manta/source/repos/manta/squadron"
  - "grep ParentConflictBehavior|_print_parent_conflict|_confirm_new_run_over_conflict in /Users/manta/source/repos/manta/squadron"
  - "grep not_converging|Not converging|not converging in /Users/manta/source/repos/manta/squadron/commands"
  - "grep \\breview_file\\b in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/executor.py"
  - "grep def finalize|error=|halt_message|Interrupted or unhandled in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/state.py"
  - "grep def _failure\\( in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/run_outcome.py"
turns: 57
promptTokens: 6674082
cachedTokens: 6419054
cacheWriteTokens: 254938
completionTokens: 115994
durationSeconds: 526.8
costUsd: 0.690725
runId: run-20261214-p6-d95ecdc4
squadronVersion: 0.25.11
findings:
  - id: F001
    severity: concern
    category: consistency-rot
    summary: "Accept-by-decision rounds are fixed in stats but not in the replay reader"
    location: "src/squadron/replay/outcome.py:171"
  - id: F002
    severity: concern
    category: error-handling-observability
    summary: "`severity_counts` silently drops non-dict findings in the pause decision"
    location: "src/squadron/pipeline/convergence.py:68"
  - id: F003
    severity: concern
    category: error-handling-observability
    summary: "A resume-time config error leaves the run FAILED with no recorded reason"
    location: "src/squadron/pipeline/executor.py:2070"
  - id: F004
    severity: note
    category: correctness
    summary: "Resumed loops drop pre-pause usage from producer stats"
    location: "src/squadron/stats/producer_units.py:239"
  - id: F005
    severity: note
    category: correctness
    summary: "Pause text names only the first file of a multi-file review"
    location: "src/squadron/pipeline/executor.py:1497"
  - id: F006
    severity: note
    category: test-debt
    summary: "`NotConvergingPause` test fixtures are copied across three test modules"
    location: "tests/cli/commands/test_run.py#_stalled_pause"
  - id: F007
    severity: note
    category: other
    summary: "Doubled space in the \"Run one more round anyway\" command label"
    location: "src/squadron/cli/commands/run.py#_not_converging_text"
---

# Review: code — slice 952

**Verdict:** CONCERNS
**Model:** haiku-line-pass

## Recipe

Recipe `haiku-line-pass`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh | review | haiku-xhigh | claude-haiku-5-5 | ok | 7 findings | $0.6678 |
| review haiku | review | haiku | claude-haiku-5-5 | ok | 1 findings | $0.0229 |
| dedupe haiku | dedupe | haiku | — | ok | no call | — |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| haiku-xhigh | architectural-decay | CONCERN | src/squadron/pipeline/executor.py:2029 | `_run_loop_rounds` is about 355 lines and keeps growing |

## Findings

### [CONCERN] Accept-by-decision rounds are fixed in stats but not in the replay reader

`_loop_after` here still returns the last record of the loop. The copy in `stats/producer_units.py:137-150` was changed in this diff to return the paused record's rounds when the last record is a `--decision accept`. Here the accept record is returned instead. That record has `iteration=0` and no action results (`executor.py:1354-1361`), so `loop_rounds` gives 0 and `read_outcome` reports `rounds = 1` even though the loop ran rounds before the pause. The replay copy was already wrong before this diff. The new test `test_a_loop_accepted_by_decision_keeps_the_rounds_it_accepted` covers only the stats copy. Keep one `_loop_after` in a shared module and call it from both readers, and add a replay test for accept-by-decision after a pause.

Reviewer: haiku-xhigh

### [CONCERN] `severity_counts` silently drops non-dict findings in the pause decision

Lines 68-70 `continue` past any entry that is not a dict, with no log. The counts feed `compare_reviews`, so a malformed entry lowers `fail` or `concern` and can change whether the loop pauses, with nothing in the log. This goes against the project rule "Never use silent fallback values", and against `run_outcome._severity_counts`, which says it reports counts as unknown "never as a partial tally". Unknown severities already raise at line 72, and `run_outcome` already catches that `ValueError`. Raising for a non-dict entry would be consistent with both. The test `test_severity_counts_orders_keys_and_skips_non_dicts` would need to change.

Reviewer: haiku-xhigh

### [CONCERN] A resume-time config error leaves the run FAILED with no recorded reason

`read_document_max_lines` raises `ValueError` at loop entry. Propagating it is deliberate, so the pause record survives. That part works: the record survives and resume succeeds once the value is fixed. But the outer handler (`cli/commands/run.py:463-473`) finalizes the run as FAILED with no step records. `StateManager.finalize` (`state.py:753-766`) stores only `halt_message`, which is set for git faults only. `run_outcome._failure` then finds no failed step and returns an empty kind and message (`run_outcome.py:300-318`). So `sq runs wait --json` and the monitor see a failed run with no cause, and the message appears only in the one terminal session. `test_a_resume_with_a_bad_limit_keeps_the_pause` checks the record and the resume, but not the status or the failure. Record the message somewhere the monitor can read, and assert it in that test.

Reviewer: haiku-xhigh

### [NOTE] Resumed loops drop pre-pause usage from producer stats

Pre-existing and not introduced here. `_loop_after` returns the last record of a resumed loop, and `unit_usage` sums only that record's `prior_round_results` and `action_results`. `_run_loop_rounds` starts `earlier_rounds` empty in each process (`executor.py:2079`), so the record written after a resume leaves out the rounds that ran before the pause. Their LLM actions and usage are then lost, while `loop_rounds` still counts them through `iteration`. The accept-by-decision fix covers only the accept path. The new `loop_rounds` docstring says the persisted rounds are partial after a resume, which makes this mismatch visible.

Reviewer: haiku-xhigh

### [NOTE] Pause text names only the first file of a multi-file review

`path = next(iter(review_input_files(later)), None)` takes the first input file. When a review covers several files (`review_fold.py` builds those lists), the printed "Document:" line and the split advice use one file's path and line count, and the message does not say so. Either count all parts or label the line as the first part.

Reviewer: haiku-xhigh

### [NOTE] `NotConvergingPause` test fixtures are copied across three test modules

`_stalled_pause` here, `_stalled_step` in `tests/pipeline/test_run_outcome.py`, and `_not_converging` in `tests/pipeline/test_state.py` each build the same pause with the same counts. `tests/pipeline/convergence_support.py` already exists for this slice. Move one shared factory there.

Reviewer: haiku-xhigh

### [NOTE] Doubled space in the "Run one more round anyway" command label

The label passed to `_command_line` is `"Run one more round anyway: "`, with a trailing space. `_command_line` then joins label and command with another space, so the operator sees `anyway:  sq run --resume ...` with two spaces. The "Accept the document as is:" label has no trailing space, so the two lines are inconsistent. The tests collapse whitespace with `" ".join(output.split())`, so they do not catch this. Dropping the trailing space in the label fixes it.

Reviewer: haiku

### Run Digest

- Response length: 5351 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 57
- Tokens — prompt / cached / cache write / completion / reasoning: 6674082 / 6419054 / 254938 / 115994 / not computed
- Duration: 526.8 s
- Cost: $0.69
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
