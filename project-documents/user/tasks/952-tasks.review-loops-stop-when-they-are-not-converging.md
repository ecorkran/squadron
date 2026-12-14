---
docType: tasks
slice: review-loops-stop-when-they-are-not-converging
project: squadron
lld: user/slices/952-slice.review-loops-stop-when-they-are-not-converging.md
dependencies:
- 438-pause-a-review-loop-on-a-parent-conflict
- 915-loop-checkpoint-pause-resume-correctness
projectState: 0.25.11 released; slice 952 design complete (review CONCERNS, responses
  committed); no 952 code exists
dateCreated: 20261213
dateUpdated: 20261213
status: in_progress
turns: 40
promptTokens: 2040782
cachedTokens: 1770402
cacheWriteTokens: 270352
completionTokens: 33893
durationSeconds: 291.4
costUsd: 3.195224
usageRounds: 1
pricedRounds: 1
usageByModel:
  claude-opus-5-5:
    rounds: 1
    costUsd: 3.1952241000000003
    completionTokens: 33893
---

# Tasks: Review Loops Stop When They Are Not Converging

## Context Summary
- A review-and-revise loop that sets `on_not_converging: checkpoint` compares its two latest reviews before each revise round and again when its rounds run out. When the later review is no better, the run pauses as `not_converging`, reports both reviews' finding counts and the document's size, and advises a split when the document is over a configured limit.
- All decisions live in the slice design (the `lld` above). Each task cites its decision (D1–D9). Read that part of the design before starting the task. The design governs where this file is brief.
- The model for almost every change is slice 438's parent-conflict pause: `pipeline/parent_conflict.py`, the `parent_conflict` code in `executor.py`, `state.py`, `run_outcome.py` and `cli/commands/run.py`, and its tests (`tests/pipeline/test_parent_conflict*.py`). Read `parent_conflict.py` first.
- Order: pure logic, config key, pause record, replay readers, CLI text, loop grammar with the executor, shipped pipelines, monitor text, docs. The shipped pipelines get the key only after everything that reads the pause exists.
- Out of scope (design § Technical Scope): review models and templates, automatic splitting, the `loop:` sub-field and nested loops, tasks and code loops, new resume flags, Amoeba.
- Next: Phase 6 on branch `952-slice.review-loops-stop-when-they-are-not-converging`, forked from the target (`cf config get git.integration_branch`, or `main` if empty).

### Rules for every task
- Use `.venv/bin/` tools. Before each commit: `ruff format`, `ruff check`, `pyright` (zero errors project-wide), and the tests for the touched area.
- **Existing tests.** Mechanical updates (a moved or renamed name, a changed signature, a pinned set, count or text) are made in the task that makes the change. A test changes what it asserts only where a named design decision reverses the behavior it pins; note each such test under the task. Tests named below are examples, not the whole list.
- Never repeat `on_not_converging`, `not_converging` or the config key as a string literal in `src/`: use the constant or enum member that defines it.
- Source paths below are relative to `src/squadron/`, test paths to the repository root.

---

## Part A — Rule and config key

## Task 1: `pipeline/convergence.py` — counts, rule, size, pause record (D1, D5, D7) — Effort 2
- [x] Create the module. It may import from `actions/review_outputs.py`, `loop_config.py`, `pipeline/models.py`, `review/models.py`, `documents/frontmatter.py` and `config/`. It must not import `executor.py` or `state.py`, because both will import it.
- [x] `severity_counts(findings)`: how many findings have each severity, as a dict keyed by the lowercase severity names in the order `fail`, `concern`, `note`, `pass`, all four always present
  - [x] Read a severity as `Severity(str(value).upper())`, as `parent_conflict.pausing_findings` does. Skip entries that are not dicts. An unknown severity raises `ValueError`.
- [x] `ComparedReview`: frozen dataclass with `verdict: str` and `counts: dict[str, int]`
- [x] `compare_reviews(earlier, later, accept)`: takes two `ActionResult | None` and the loop's accept `LoopCondition`; returns the two `ComparedReview`s, earlier first, when the loop is not converging by D1, else `None`. Check in this order:
  - [x] Either review missing: `None`
  - [x] Either verdict is `None`: log a WARNING that the pair cannot be compared, return `None`
  - [x] `review_input_files` differ: `None`
  - [x] Either verdict meets `accept` (`met_by_verdict`): `None`
  - [x] Either review has no FAIL and no CONCERN finding: log the same WARNING with its own reason, return `None`
  - [x] Otherwise apply the two count comparisons of D1
- [x] `document_line_count(path, cwd)`: the number of lines in the body `split_document` returns, or in the whole text when it returns `None`. `path` resolves against `cwd`.
  - [x] The returned body starts with the newline that ends the closing `---` line. Drop that one newline before counting, so a document with a 300-line body counts 300.
  - [x] Catch `OSError` and `UnicodeDecodeError`: log a WARNING naming the path and the error, return `None`
- [x] `NotConvergingPause`: frozen dataclass with the fields D5 lists and the property `split_advised`. The property is true only when `max_lines` and `document_lines` are both set and the count is greater than the limit.
- [x] Success: the module is under 300 lines and holds no text meant for the operator beyond log messages

## Task 2: Tests for `convergence.py` — Effort 2
- [x] Create `tests/pipeline/convergence_support.py` with a helper that builds a review result from counts: FAIL, CONCERN, NOTE and PASS finding counts, a verdict, a review file and an input file. Build it on `review_result` in `tests/pipeline/parent_conflict_support.py`, which runs the real `structured_findings`, so severities are lowercase as in production.
- [x] Create `tests/pipeline/test_convergence.py`. Rule tests, parametrized where the shape is the same:
  - [x] (FAIL 2, CONCERN 8) then (FAIL 2, CONCERN 10): not converging, and the returned counts match
  - [x] Both counts equal: not converging
  - [x] FAIL drops while FAIL plus CONCERN rises: `None`
  - [x] FAIL rises while FAIL plus CONCERN drops: `None`
  - [x] NOTE rises while FAIL and CONCERN drop: `None`
  - [x] Only one review: `None`
  - [x] The two reviews have different input files: `None`
  - [x] The later review meets `accept`: `None`, with no WARNING
  - [x] Later review falls short with no FAIL or CONCERN finding: `None`, WARNING logged
  - [x] Earlier review falls short with no findings at all: `None`, WARNING logged
  - [x] A review in the pair has no verdict: `None`, WARNING logged
- [x] Size tests: a document with frontmatter counts its body only; one without frontmatter counts every line; a missing path, a directory and a file that is not UTF-8 each give `None` and a WARNING
- [x] `split_advised` tests: over the limit is true; equal to the limit, a null line count and an unset limit are each false
- [x] Success: all pass

**Commit**: `feat: add the review loop convergence rule`

## Task 3: Config key `pipeline.document_max_lines` (D7) — Effort 1
- [x] `config/keys.py`: add `DOCUMENT_MAX_LINES_KEY = "pipeline.document_max_lines"` with a comment naming its reader, and its `ConfigKey` (`int`, default `None`). The description says what is counted (body lines, without frontmatter), that over the limit a not-converging pause advises a split, and that unset means no split advice.
- [x] `convergence.py`: add a reader that takes the run's `cwd`, calls `get_config` with it, returns `None` for `None`, and passes any other value through `check_positive_int`. Pattern: `run_spend.read_cost_cap`.
- [x] Tests:
  - [x] `tests/config/test_keys.py`: the key is registered with type `int` and default `None`, and a set value round-trips
  - [x] `tests/pipeline/test_convergence.py`: unset gives `None`; 0 and a negative number each raise `ValueError` naming the key (use the `patch_config_paths` fixture)
  - [x] The reader uses its `cwd`: the value is in `.squadron.toml` of one directory and the process runs in another. `patch_config_paths` returns one project file for every directory, so it would hide the bug; this test patches only `squadron.config.manager.user_config_path`.
- [x] Success: tests pass

**Commit**: `feat: add the pipeline.document_max_lines config key`

---

## Part B — The pause record and its readers

## Task 4: Record the pause in run state (D5) — Effort 2
- [x] `pipeline/executor.py`: add `StepResult.not_converging: NotConvergingPause | None = None`. Nothing sets it yet; Task 15 does.
- [x] `pipeline/state.py`, `CheckpointState`: add `compared_reviews` (a pair of `ComparedReview`), `document_path`, `document_lines` and `max_lines`, all optional with default `None`. Update the comment above `question`, which says the three existing fields are set only by a parent conflict.
- [x] Add the property `CheckpointState.not_converging` (`compared_reviews is not None`)
- [x] Add a method that rebuilds the `NotConvergingPause` from a not-converging record and returns `None` for any other. Tasks 6 and 10 read the pause through it, so `split_advised` has one definition.
- [x] Add `RunState.paused_not_converging(step_name)`. It follows the same rule as `paused_on_parent_conflict`; move the shared part into one helper.
- [x] `_append_step`: verdict, review file and resume round come from `step_result.parent_conflict or step_result.not_converging`. `question` comes from the parent conflict only. The four new fields come from the not-converging pause only.
- [x] Success: no schema-version bump, and existing state tests pass unchanged

## Task 5: Tests for the state record — Effort 1
- [x] In `tests/pipeline/test_state.py`, beside the slice 438 section:
  - [x] The four fields round-trip through the JSON file, and the rebuilt pause equals the one recorded
  - [x] A not-converging record has `parent_conflict` false, and `question` is `None`
  - [x] A state file without the four fields loads, and `not_converging` is false
  - [x] `paused_not_converging` is true for the paused step only, and false after a newer record of that step (completed, failed, or paused another way)
- [x] Success: tests pass

## Task 6: `CheckpointKind.NOT_CONVERGING`, `convergence` and `counts` in the run JSON (D5) — Effort 2
- [x] `pipeline/run_outcome.py`: add the enum member with a one-line comment like its neighbors
- [x] `_checkpoint_kind` returns it when the record is not-converging, after the parent-conflict test and before `step.exhausted`
- [x] `checkpoint_document`: for this pause, `round` and `review_file` also come from the record. Add `convergence` in the D5 shape, `null` for every other kind.
- [x] `_review_entry`: add `counts`, from `severity_counts` over the action's findings. If the stored findings cannot be counted, log a WARNING and report `null`, per the module's rule for values that cannot be determined.
- [x] Success: `sq runs list --json` needs no change, because it reuses `checkpoint_document`

## Task 7: Tests for the run JSON — Effort 1
- [x] In `tests/pipeline/test_run_outcome.py`:
  - [x] A not-converging pause before a round, and one at exhaustion: kind is `not_converging`, not `loop_exhausted`; `round`, `review_file` and `verdict` come from the record; `convergence` matches D5 key for key
  - [x] `convergence` is `null` for an exhausted loop and for a parent conflict
  - [x] An old state file's exhausted loop is still `loop_exhausted`
  - [x] Every `reviews` entry carries `counts` for the four severities; an entry whose stored severity is unknown has `counts: null` and logs a WARNING
- [x] Mechanical: `test_a_completed_run_lists_every_review_in_order` compares whole entries, so it gains `counts`
- [x] Success: tests pass

**Commit**: `feat: record and report not_converging pauses`

## Task 8: The replay readers treat the pause as an exhausted loop (D3) — Effort 2
- [x] `stats/producer_units.py`, `loop_rounds`: return the loop's `iteration` when `action_results` is not empty, else `iteration - 1`, never below 0. Do not count `prior_round_results`: after a resume they hold only the rounds that process ran. This also corrects the count of a parent-conflict pause; say so in the docstring.
  - [x] Check both callers: `replay/outcome.py` and `stats/producer_report.py`
- [x] `replay/outcome.py`: `_decide` takes a flag for whether the loop paused as not converging and returns `EXHAUSTED` for it. `read_outcome` passes `state.paused_not_converging(loop step name)`, or false when there is no loop.
- [x] `benchmark/replay_outcome.py`: a `NOT_CONVERGING` checkpoint with HEAD moved is `COMMITTED`, beside `LOOP_EXHAUSTED`. Update the comment.

## Task 9: Tests for the replay readers — Effort 1
- [x] `tests/stats/test_producer_units.py`, for `loop_rounds`: prior rounds plus a final round; prior rounds and no final round; a pause before round 1 with no rounds (0); an older record with only an `iteration` and a final round; a loop resumed at round 2 and paused before round 3 (`iteration` 3, one prior round, no final round: 2)
- [x] `tests/replay/test_outcome.py`: a not-converging pause before round 2 reads as `EXHAUSTED` with 2 rounds; one at exhaustion reads as `EXHAUSTED`; a parent-conflict pause before round 2 keeps the outcome it has today
- [x] `tests/benchmark/test_replay_outcome.py`: a `not_converging` pause with commits is `COMMITTED`; without commits it is not
- [x] Success: tests pass

**Commit**: `feat: read not_converging replays as exhausted loops`

## Task 10: `sq run` prints the pause and does not offer to resume it (D6, D8) — Effort 2
- [x] `cli/commands/run.py`: one helper formats a labelled command line. `_print_parent_conflict` and the new text both use it; the parent-conflict output does not change.
- [x] `_print_not_converging` prints the D8 text from the run id, the pause's reason and the `NotConvergingPause`. The first line is the reason (`loop <step> is not converging (paused before round N)`, or `(exhausted at round N)`) with a capital letter and a full stop.
  - [x] The document line ends with `(limit N)`, or with the D8 text naming the config key when no limit is set
  - [x] No document path: `Document: (no input file recorded)`. A null line count: say the line count is unavailable in place of the number.
  - [x] No review file: leave the `Review:` line out, as the parent-conflict text does
  - [x] `split_advised`: the split line and no command. Otherwise the two command lines.
  - [x] Escape every value before it reaches `rprint`
- [x] `_display_recovery`: look for `StepResult.not_converging` after the parent conflict, print its text from the in-memory result, and return. It reads no state file.
- [x] Implicit resume: the branch tests `paused_on_parent_conflict` or `paused_not_converging`. `_confirm_new_run_over_conflict` takes the text to show and loses its `question` assert. For a not-converging pause, the reason is `CheckpointState.reason` and the pause comes from Task 4's method. Rename the function if its name no longer fits.
- [x] Success: a paused run of any other kind prints what it printed before
  - Decided: both pause texts are built by functions that return a string (`_parent_conflict_text`, `_not_converging_text`), so `_confirm_new_run_over_pause` (the renamed `_confirm_new_run_over_conflict`) takes the text itself.

## Task 11: Tests for the `sq run` text — Effort 2
- [x] In `tests/cli/commands/test_run.py`, beside the parent-conflict print test:
  - [x] No split advised: both reviews' verdicts and counts, the document line with its limit, the review line and both commands
  - [x] `split_advised`: the split line and no `sq run --resume` anywhere in the output
  - [x] No limit set: the document line names `pipeline.document_max_lines`, and there is no split line
  - [x] Null line count, no document path and no review file each print without error
- [x] Extend `test_a_parent_conflict_pause_is_not_resumed_implicitly`, or add a sibling: an interactive `sq run` over a not-converging pause shows the pause, asks `Start a new run instead?`, and never asks `Resume?`
- [x] Success: tests pass

**Commit**: `feat: print why a loop stopped converging`

---

## Part C — The loop key and the executor

Tasks 12–18 share one commit, so no commit accepts a key that never pauses.

## Task 12: One pause-behavior type and the `on_not_converging` key in `loop_config.py` (D3, D4) — Effort 2
- [x] Rename `ParentConflictBehavior` to `LoopPauseBehavior`, with no alias, and generalize its docstring. Update every import: `pipeline/steps/loop.py`, `tests/pipeline/test_builtin_pipelines.py`, `test_loop_validation.py`, `test_review_revise.py`.
- [x] Replace `_parse_parent_conflict` with one parser that takes the key name and serves both keys. The existing error text for `on_parent_conflict` does not change.
- [x] Add `NOT_CONVERGING_KEY = "on_not_converging"` beside `PARENT_CONFLICT_KEY`, and `LoopConfig.on_not_converging: LoopPauseBehavior | None = None`
- [x] Add one function that returns the D4 problems of a loop that sets the key, as messages naming the key. It works on raw config values, so the validator and the parser share it:
  - [x] `until` is absent or is `action.success`
  - [x] `accept_if` is `action.success`
  - [x] `commit_each_iteration` is not `true`
- [x] `parse_loop_config` raises `ValueError` with those messages. This covers a `{param}` value that resolves to `action.success` at run time.
- [x] Success: `grep -rn ParentConflictBehavior src tests` finds nothing

## Task 13: Load-time validation of the key (D4) — Effort 2
- [x] `pipeline/steps/loop.py`: add `NOT_CONVERGING_KEY` to `_KNOWN_KEYS` and to the existing choice check
- [x] `LoopStepType.validate` reports Task 12's problems as `ValidationError`s with field `on_not_converging`. Each message names the loop step (`config.name`), because the CLI prints only field and message. A `{param}` placeholder in `until` or `accept_if` passes here.
- [x] `LoopStepType.validate` also rejects the key when the loop body has a gate (D4): the gate decides `until`, and the rule reads reviews
- [x] `pipeline/loader.py`: `parent_conflict_key_errors` keeps its name and checks both keys, with the same two errors (sub-field loop, loop inside another step) for each. The message and the field name the key that was found; today both are built from `PARENT_CONFLICT_KEY`. Update its docstring.
- [x] Success: existing `on_parent_conflict` tests in `tests/pipeline/test_loop_validation.py` pass with no assertion changed

## Task 14: Tests for the key's grammar and validation — Effort 2
- [x] In `tests/pipeline/test_loop_validation.py`, beside the slice 438 section:
  - [x] A valid top-level loop with the key validates cleanly and parses to `LoopPauseBehavior.CHECKPOINT`; without the key the field is `None`
  - [x] Each D4 error, asserting the key and the step name appear: a sub-field loop, a loop inside `each` and inside `fan_out`, `until` absent, `until: action.success`, `accept_if: action.success`, no `commit_each_iteration`, a gate in the body, and a value other than `checkpoint`
  - [x] `parse_loop_config` raises `ValueError` naming the key for `accept_if: action.success`
- [x] Extend the existing parametrized container test to both keys instead of copying it. Give its nested loop `until: review.pass` and `commit_each_iteration: true`: `each` also runs the loop's own validation, and without them the D4 errors would break the test's single-error unpacking.
- [x] Success: `tests/pipeline/test_loop_validation.py`, `test_builtin_pipelines.py` and `test_review_revise.py` pass

## Task 15: Run the check in `_run_loop_rounds` (D2, D7) — Effort 3
- [x] When `on_not_converging` is set, read the document limit with Task 3's reader, passing `cwd`, before any early return (decision accept, `skip_if_met`) and before any round
  - [x] Let a bad value's `ValueError` propagate, as a bad `loop.max` does today. Do not turn it into a FAILED step result: that would add a newer record of the step, and a paused run resumed with a bad value would then lose its resume round and its pause record.
  - [x] Accepted result, the same as for a mistyped cost cap: the error names the key, `sq run` finalizes the run as `failed`, and `checkpoint` and `failure` in the run JSON say nothing about it. `sq run --resume <id>` with the value fixed continues from the pause. Add no state field for it.
- [x] Track two reviews: `latest_review(list(prior_outputs.values()))` at loop entry, then after each completed round that round's `latest_review(...)` becomes the later one and the previous one the earlier
- [x] Write one async helper outside `_run_loop_rounds` that runs `compare_reviews`, and for a pair that is not converging builds and returns the PAUSED `StepResult`; otherwise it returns `None`
  - [x] The accept condition is `accept_if` when set, else `until`
  - [x] The document path is the later review's first input file, or `None`. Count its lines with `asyncio.to_thread`.
  - [x] `error` is the D5 reason text; log it once at WARNING
  - [x] `resume_round` and `iteration` are the round; `exhausted` is set only at exhaustion
- [x] Call it before a round, after the parent-conflict check, and never when `iteration == start_iteration`. Pass `action_results=[]` and the finished rounds as `prior_rounds`, as the parent-conflict pause does.
- [x] Call it at exhaustion, after the parent-conflict check and before `_loop_exhaust_result`, with the final round's results
- [x] `_run_loop_rounds` gains only the limit, the two reviews and the two calls

## Task 16: Resume restores the paused loop's rounds (D6) — Effort 1
- [x] `_seed_resume_outputs`: also restore the paused loop's rounds when `state.paused_not_converging(start_from)`. Update the docstring.
- [x] Do not set `PARENT_CONFLICT_RULING` for this pause. `--instructions` stays the ordinary override (`_resume_params` needs no change).
- [x] Success: every file in `tests/pipeline/test_parent_conflict*.py` passes unchanged

## Task 17: Loop tests — Effort 3
- [x] Extend `tests/pipeline/convergence_support.py` with a pipeline like `conflict_pipeline`: a review step, then a revise-and-review loop that sets the key and `commit_each_iteration: true`
  - [x] Its review step expands to a config with `template: slice` and a `slice`, because the round commit reads its scope from there (`pipeline/loop_commit.py`)
  - [x] The registry gets a fake `commit` action that always succeeds
  - [x] The project is a git repository (the `temp_git_repo` fixture) holding the reviewed document. Outside a repository the loop's commit ledger logs a WARNING of its own.
  - [x] Every test built on this pipeline uses `patch_config_paths`, except the one that checks which directory's config is read. A limit in the developer's own config then cannot change a result.
- [x] Create `tests/pipeline/test_convergence_loop.py`:
  - [x] (FAIL 2, CONCERN 8) then (FAIL 2, CONCERN 10): pauses before round 2 with one revise dispatched, `iteration` 2, one prior round, and one WARNING carrying the reason
  - [x] Only the pre-loop review exists: round 1 runs
  - [x] The pre-loop review read a different file: no pause after round 1
  - [x] The later review meets `accept_if` but not `until`: no pause before the round, and at exhaustion the loop completes as accepted
  - [x] Not converging at exhaustion: paused, `exhausted` true, and the kind is `not_converging`. Run it with `on_exhaust` set to `checkpoint`, `fail` and `skip`.
  - [x] Parent conflict and non-convergence both true before a round: pauses as `parent_conflict`
  - [x] Reviewed file missing at pause time: `document_lines` is null, WARNING logged, and the pause is still recorded
  - [x] `pipeline.document_max_lines` unset: the loop runs, and the pause has a line count and no split advice
  - [x] The limit is set in the project config of the run's directory, and the process runs in another directory: the pause carries that limit, and `split_advised` is true for a longer document. Patch only `user_config_path`, as in Task 3.
  - [x] Limit 0: `ValueError` naming the key, nothing dispatched
  - [x] `accept_if` is a placeholder that resolves to `action.success`: `ValueError` naming `on_not_converging`, nothing dispatched
  - [x] Without the key, the same reviews run every round and end as an ordinary exhausted loop
- [x] Success: tests pass

## Task 18: Resume tests — Effort 2
- [x] Create `tests/pipeline/test_convergence_resume.py`, on the pattern of `test_parent_conflict_resume.py` (`run_recorded`, `resume_recorded`):
  - [x] Resume of a pause before round N runs round N without a check, revising from the review that paused
  - [x] That round is no better and rounds remain: pauses before round N+1. Round N was the last: pauses at exhaustion.
  - [x] That round meets `until`: the loop completes
  - [x] `max: 1`, paused at exhaustion, then resumed: round 1 revises from the review that paused and is compared with it
  - [x] `--decision accept`: no round runs, the loop completes as accepted, and nothing is dispatched. Give this test's loop a `resolve`, which would dispatch if it ran.
  - [x] `--instructions`: the text reaches the dispatch as `OVERRIDE_INSTRUCTIONS`, not as a ruling
  - [x] A resume that fails on a bad `pipeline.document_max_lines` raises `ValueError` naming the key. After the run is finalized as `failed`, as `sq run` does, the pause record is still in place, and a second resume with the value fixed runs round N from the review that paused
- [x] Success: the new tests and the full `tests/pipeline` suite pass

**Commit**: `feat: pause a review loop that is not converging`

---

## Part D — Shipped pipelines, monitor, docs

## Task 19: Set the key on the shipped design loops and drop it from composed loops (D3) — Effort 2
- [x] `pipeline/review_revise.py`: remove `NOT_CONVERGING_KEY` from the composed loop beside `PARENT_CONFLICT_KEY`, and update the docstring
- [x] `data/pipelines/P4.yaml`, `P45.yaml`, `P456.yaml`: add `on_not_converging: checkpoint` under `on_parent_conflict` on the design loop only
- [x] If a test that runs a shipped design loop now pauses because its fake reviews repeat the same findings, D3 reverses what it pins. Change its reviews or its assertion, and note the test here.

## Task 20: Tests for the shipped pipelines — Effort 1
- [x] `tests/pipeline/test_builtin_pipelines.py`: make the helper behind `test_only_the_design_loops_of_p4_p45_and_p456_pause_on_a_parent_conflict` take the key, and assert the same three loops carry both keys and no other loop does
- [x] `tests/pipeline/test_review_revise.py`: the loop composed from P4 has no `on_not_converging` key, and the loaded pipeline still has it
- [x] Success: the tests pass, and `.venv/bin/sq run P4 --validate --strict` passes, as it does for `P45` and `P456`

**Commit**: `feat: stop P4, P45 and P456 design loops that are not converging`

## Task 21: `/sq:monitor` branch, both files (D9) — Effort 1
- [ ] `commands/sq/monitor.md`, Step 3, under exit 3: add the `not_converging` branch from D9, directly before the `review_file` branch. It says not to resume and not to edit the document, what to report, when to recommend the split, and to go to Step 7.
- [ ] `commands/agents/sq-monitor/SKILL.md`: the same branch
- [ ] Test in `tests/cli/test_install_commands.py`, parametrized over both files: Step 3 has the branch before the `review_file` branch, it forbids a resume, it names `split_advised`, and it ends at Step 7
- [ ] Success: the existing monitor tests pass (Step 3 must not mention Step 6)

**Commit**: `feat: make sq monitor hold a not_converging pause`

## Task 22: Documentation — Effort 2
- [ ] `docs/COMMANDS.md`, the `--json` outcome table:
  - [ ] `checkpoint`: the kind `not_converging`, and the `convergence` object with its fields
  - [ ] `reviews`: `counts`, and that it is `null` when the stored findings cannot be counted
  - [ ] A consumer must not resume a paused run whose `kind` it does not know
- [ ] `docs/PIPELINES.md`:
  - [ ] The `loop` field table: an `on_not_converging` row, with its requirements (a review threshold in `until`, `commit_each_iteration: true`, a top-level loop, no gate in the body)
  - [ ] A subsection after "Pausing on a parent conflict": the rule, where it runs, that the parent-conflict check goes first, that it replaces `on_exhaust` when the final reviews are not converging, which pipelines set it, the resume options, how to split a slice, and that `sq review slice <n> --max <rounds>` never pauses this way
  - [ ] "Resuming an exhausted loop is one more round": say that a loop with the key may pause as `not_converging` instead
  - [ ] The recovery table: the `not_converging` row above "Any other checkpoint", with the text the design gives
- [ ] Add `pipeline.document_max_lines` (no default) to the config key tables in both files
- [ ] `CHANGELOG.md`, `[Unreleased]` / `### Added`: one short user-facing bullet for the pause and one for the size limit
- [ ] Success: both docs name the kind, the key and the config key

**Commit**: `docs: document the not_converging pause`

## Task 23: Verification — Effort 1
- [ ] Run the full test suite once, with `ruff format`, `ruff check` and `pyright` clean
- [ ] Run design § Verification Walkthrough step 1: `sq run P4 952 --validate --strict` reports the pipeline valid. A scratch copy of `P4.yaml` outside the repository, with the loop's `until` set to `action.success`, is rejected with an error naming `on_not_converging` and the loop step.
- [ ] Update walkthrough step 1 in the design with the commands as run and their output
- [ ] Confirm that every line under the design's Test Cases has a passing test
- [ ] Success: the suite passes and step 1's output is recorded

Walkthrough step 2 needs a real design loop that stops converging, so it is not a task. Task 17 covers the pause and Task 11 the `sq run` text, both without an LLM. `/sq:monitor` on a live pause stays unverified.

**Commit**: `docs: record slice 952 verification walkthrough`
