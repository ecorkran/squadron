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
reviewedSha: 9fb7e41e491ec780703748403f71f35a63daee90
reviewedBlob: f7d2cd97fbab7cb88d2bb49558fbb7cf747a710f
reviewedBlobCurrent: true
parentBlob: 88d8b33e92158715edfb151c033a4b27750a55cf
parentBlobCurrent: true
injected: []
filesRead:
  - "src/squadron/pipeline/executor.py"
  - "commands/agents/sq-monitor/SKILL.md"
  - "src/squadron/pipeline/actions/review_outputs.py"
  - "src/squadron/documents/frontmatter.py"
  - "src/squadron/stats/producer_units.py"
  - "src/squadron/cli/commands/run.py"
  - "src/squadron/pipeline/run_outcome.py"
  - "src/squadron/benchmark/replay_outcome.py"
  - "src/squadron/pipeline/state.py"
  - "src/squadron/review/models.py"
  - "tests/pipeline/parent_conflict_support.py"
  - "src/squadron/pipeline/actions/review_fold.py"
  - "CHANGELOG.md"
searches:
  - "grep def _run_loop_rounds|def _not_converging_result|def _loop_exhaust_result|def _parent_conflict_result|on_not_converging|not_converging in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/executor.py"
  - "list_files **/monitor.md in /Users/manta/source/repos/manta/squadron/src"
  - "list_files **/sq-monitor/SKILL.md in /Users/manta/source/repos/manta/squadron"
  - "grep ParentConflictBehavior|parent_conflict_key_errors|_print_parent_conflict|_confirm_new_run_over_conflict in /Users/manta/source/repos/manta/squadron"
  - "grep monitor|Step 3|not_converging|NOT_CONVERGING in /Users/manta/source/repos/manta/squadron/commands/agents/sq-monitor/SKILL.md"
  - "grep def get_commands_source in /Users/manta/source/repos/manta/squadron/src"
  - "list_files **/monitor.md in /Users/manta/source/repos/manta/squadron/commands"
  - "grep ^def |^class |^    [A-Z_]+ =  in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/actions/review_outputs.py"
  - "grep class Severity|class Verdict|FAIL|CONCERN|NOTE|PASS|class StructuredFinding|severity in /Users/manta/source/repos/manta/squadron/src/squadron/review/models.py"
  - "grep def split_document|def check_positive_int|def get_config\\b|def get_config\\( in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep ACTION_SUCCESS|def met_by_verdict|class LoopCondition in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/loop_config.py"
  - "grep def _loop_accept_decision_result|def _loop_skip_result|def _degenerate_start_iteration_result in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/executor.py"
  - "grep loop_rounds\\(|def _loop_after|prior_round_results in /Users/manta/source/repos/manta/squadron/src"
  - "grep ^from |^import |ItemDecision|escape\\(|rprint in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/run.py"
  - "grep def _display_result|def _display_recovery|_command_line\\(|def _confirm_new_run_over_pause|_held_pause_text\\(|_not_converging\\(result|raise ValueError\\(f\"step \\{sr in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/run.py"
  - "grep def _inner_step_configs|def _validate_resolve|def validate|_validate_not_converging|StepTypeName in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/steps/loop.py"
  - "grep \"severity\"|severity=|\\.severity\\b in /Users/manta/source/repos/manta/squadron/src/squadron/review"
  - "grep line-length|line_length|max-line|E501 in /Users/manta/source/repos/manta/squadron"
  - "grep ^.{101,}$ in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/executor.py"
  - "grep ^.{101,}$ in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/run.py"
  - "grep ^ in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/executor.py"
  - "grep ^def (conflict_finding|review_result|fake_registry|contexts|dispatched|resume_recorded|run_recorded|step|action|run|restored_action_results)\\(|^(DESIGN|LOOP_STEP|PARENT|PRE_STEP|REVIEW_FILE) = in /Users/manta/source/repos/manta/squadron/tests"
  - "grep not_converging in /Users/manta/source/repos/manta/squadron/commands"
  - "grep ^_CAP|^def _round|^def _phase|^def run\\(|^def step\\( in /Users/manta/source/repos/manta/squadron/tests"
  - "grep on_parent_conflict|pipeline\\.max_cost_usd|pipeline\\.on_pause_command|ON_PAUSE_COMMAND_KEY|COST_CAP_KEY in /Users/manta/source/repos/manta/squadron"
  - "grep findings=|structured_findings in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/actions"
  - "grep on_parent_conflict|on_not_converging|on_exhaust|not_converging|document_max_lines in /Users/manta/source/repos/manta/squadron/docs/PIPELINES.md"
  - "grep ACCEPT = |class ItemDecision in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/batch_report.py"
  - "grep parent.conflict|438|slice 43|Unreleased in /Users/manta/source/repos/manta/squadron/CHANGELOG.md"
  - "grep converg|not_converging|document_max_lines|952 in /Users/manta/source/repos/manta/squadron"
  - "grep commit_each_iteration in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/steps/loop.py"
  - "grep def _is_placeholder in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/steps/loop.py"
turns: 53
promptTokens: 3426993
cachedTokens: 3159235
cacheWriteTokens: 267708
completionTokens: 108008
durationSeconds: 468.3
costUsd: 0.499272
runId: run-20261214-p6-d95ecdc4
squadronVersion: 0.25.11
findings:
  - id: F001
    severity: concern
    category: correctness
    summary: "Accepting a not-converging pause records zero revise rounds"
    location: "src/squadron/stats/producer_units.py:179"
  - id: F002
    severity: concern
    category: correctness
    summary: "Built-in pipeline YAMLs may not set `on_not_converging`, which the tests assume"
    location: "tests/pipeline/test_builtin_pipelines.py"
  - id: F003
    severity: concern
    category: correctness
    summary: "`StepTypeName` and `_inner_step_configs` may not be defined in `loop.py`"
    location: "src/squadron/pipeline/steps/loop.py#_validate_not_converging"
  - id: F004
    severity: note
    category: documentation-drift
    summary: "The resume labels are wrong for an exhaustion pause, and the rendered line has a double space"
    location: "src/squadron/cli/commands/run.py:849"
  - id: F005
    severity: note
    category: documentation-drift
    summary: "`_not_converging_result` says it returns None only when the loop is converging"
    location: "src/squadron/pipeline/executor.py:1483"
  - id: F006
    severity: note
    category: error-handling-observability
    summary: "Unknown severities are handled in one caller and raise in the other"
    location: "src/squadron/pipeline/convergence.py#compare_reviews"
  - id: F007
    severity: note
    category: correctness
    summary: "A trailing space in the label gives a double space before the command"
    location: "src/squadron/cli/commands/run.py#_not_converging_text"
---

# Review: code — slice 952

**Verdict:** CONCERNS
**Model:** haiku-line-pass

## Recipe

Recipe `haiku-line-pass`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh | review | haiku-xhigh | claude-haiku-5-5 | ok | 5 findings | $0.4720 |
| review haiku | review | haiku | claude-haiku-5-5 | ok | 3 findings | $0.0268 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 3 → 3 findings | $0.0004 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| haiku-xhigh | architectural-decay | CONCERN | src/squadron/pipeline/executor.py:2137 | The round loop gains another eight-argument call and grows an already oversized function |

## Findings

### [CONCERN] Accepting a not-converging pause records zero revise rounds

`--decision accept` on a not-converging pause is the option the monitor skill and `docs/PIPELINES.md` recommend. It ends the loop in `_loop_accept_decision_result` (`src/squadron/pipeline/executor.py:1346-1361`) with `iteration=0` and no action results. That record is the loop's last record, so `loop_rounds` returns 0 (`producer_units.py:189`). Replay (`replay/outcome.py:130`) and the stats median (`producer_report.py:166`) both count zero revise rounds, although the paused process ran at least one.

The same undercount happened before this branch after an exhaustion pause followed by accept. This branch changed `loop_rounds` to say it counts the rounds that ran, and it made accept the normal answer to the new pause, so the gap now matters more. No test covers accept after a pause. The `loop_rounds` parametrization in `tests/stats/test_producer_units.py` has no accept case.

A fix has to carry the rounds run before the pause onto the accept record, or have the readers total the loop's earlier records. `_ran_no_rounds` (`producer_units.py:215-216`) tests `iteration == 0`, so it has to change with the fix.

Reviewer: haiku-xhigh

### [CONCERN] Built-in pipeline YAMLs may not set `on_not_converging`, which the tests assume

`test_only_the_design_loops_of_p4_p45_and_p456_pause_for_a_person` is now parametrized over `NOT_CONVERGING_KEY`. It expects the P4, P45 and P456 design loops to carry `on_not_converging: checkpoint`. `test_the_composed_loop_never_pauses_for_a_person` in `tests/pipeline/test_review_revise.py` makes the same assumption about the P4 loop. No pipeline YAML appears in the diff. If the YAMLs were not updated, these tests fail, and the convergence pause never activates for the built-in design loops. Please confirm the YAML changes exist outside the shown diff.

Reviewer: haiku

### [CONCERN] `StepTypeName` and `_inner_step_configs` may not be defined in `loop.py`

`_validate_not_converging` uses `StepTypeName.GATE` and `self._inner_step_configs(...)`. The shown hunks do not add an import for `StepTypeName` to this file, and I could not confirm that it is already imported or that `_inner_step_configs` exists. If either is missing, every loop that sets `on_not_converging` raises during validation. Confirm both names resolve.

Reviewer: haiku

### [NOTE] The resume labels are wrong for an exhaustion pause, and the rendered line has a double space

`_not_converging_text` prints "Run one more round anyway:" for every not-converging pause. For a pause at `max`, the resume re-runs round `max` and does not add a round past it. `test_an_exhaustion_pause_at_max_one_resumes_from_the_paused_review` asserts `revise.iteration == 1` with `max=1`. `docs/PIPELINES.md` says "the last one again."

The label also ends in a space, and `_command_line` adds another, so the output reads "anyway:  sq run…". The test passes only because it collapses whitespace. For an exhaustion pause, the label should say the last round runs again, and the trailing space should go.

Reviewer: haiku-xhigh

### [NOTE] `_not_converging_result` says it returns None only when the loop is converging

The docstring says None means the loop "does not set `on_not_converging` or is converging." The function also returns None when `compare_reviews` cannot compare the two reviews, for example when a review is missing, the input files differ, or there is no FAIL or CONCERN finding. Those cases are not convergence. `compare_reviews` logs a warning for some of them and not for others. The docstring should list them.

Reviewer: haiku-xhigh

### [NOTE] Unknown severities are handled in one caller and raise in the other

`run_outcome._severity_counts` catches the `ValueError` that `severity_counts` raises for an unknown severity and reports the counts as unknown. `compare_reviews` calls `severity_counts` with no guard, so the same bad value would abort the round loop. Review findings come from `Severity`-validated output (`review/models.py`, the `structured_findings` path), so this cannot happen today. Pick one behavior for both callers, or note why they differ.

Reviewer: haiku-xhigh

### [NOTE] A trailing space in the label gives a double space before the command

`_not_converging_text` calls `_command_line("Run one more round anyway: ", resume)` and `_command_line("Accept the document as is: ", accept)`. `_command_line` formats `f"{label} [bold]..."`, so the rendered line has two spaces before the command. The tests pass because they collapse whitespace, so the defect is not caught. Remove the trailing space from the labels.

Reviewer: haiku

### Run Digest

- Response length: 5378 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 53
- Tokens — prompt / cached / cache write / completion / reasoning: 3426993 / 3159235 / 267708 / 108008 / not computed
- Duration: 468.3 s
- Cost: $0.50
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
