---
docType: tasks
slice: pause-a-review-loop-on-a-parent-conflict
project: squadron
lld: user/slices/438-slice.pause-a-review-loop-on-a-parent-conflict.md
dependencies:
- 435
projectState: Slice 435 complete on main. Slice 438 design revised under decide/test/cut
  rules (a2df932f). Target is main (git.integration_branch empty).
dateCreated: 20261129
dateUpdated: 20261130
status: in_progress
turns: 92
promptTokens: 11547353
cachedTokens: 11325499
cacheWriteTokens: 221676
completionTokens: 75693
durationSeconds: 782.7
costUsd: 5.553431
usageRounds: 3
pricedRounds: 3
usageByModel:
  claude-opus-5-5:
    rounds: 3
    costUsd: 5.5534308
    completionTokens: 75693
revision_number: 2
---

## Context Summary
- Working on slice 438. A design review finding can carry `conflicts-with: <file>`. A design loop with `on_parent_conflict: checkpoint` pauses as `parent_conflict` before spending a revise round on a FAIL finding whose tag names a real file, and at exhaustion. The Project Manager answers with `sq run --resume <id> --instructions "<ruling>"`. The ruling goes to that loop's revise and reviews and to nothing after the loop. Design: `user/slices/438-slice.pause-a-review-loop-on-a-parent-conflict.md`. Its decisions (D1 to D7) are cited below, not repeated, so read the cited decision before each task. The design's Architecture table cites "D8" for the ruling in reviews; that decision is D7.
- Paths: source modules are relative to `src/squadron/`, tests to the repo root, `user/...` documents to `project-documents/`.
- Excluded (design Technical Scope): task, architecture and code reviews; tasks loops; batch pipelines; editing the parent; matching findings across rounds; Amoeba answering the kind; replays (#409). Reporting the kind to Amoeba with `report_release` happens at release, not in this file.
- Shapes this file settles. The design leaves each of these to implementation.
  - **Finding field.** `ReviewFinding` and `StructuredFinding` get `conflicts_with: str | None = None`. Finding dicts in action results come from `sf.__dict__` (`pipeline/actions/review.py:862`), so they carry the key `conflicts_with`. `ReviewResult.to_dict` writes it in both finding lists. Frontmatter writes `conflictsWith` only when set.
  - **Path normalizing.** The tag value goes through the existing `location_path` (`review/parsers.py:262`), which already drops `:line` and `#anchor`. Empty, `-` and `none` (any case) are absent.
  - **Shared review lookup.** `latest_review(results: Sequence[ActionResult]) -> ActionResult | None` goes in `pipeline/actions/review_outputs.py`. It takes a sequence because it walks it with `reversed()`, so callers holding a dict pass `list(d.values())`. It replaces `DispatchAction._latest_review` (`pipeline/actions/dispatch.py:935`) and the duplicate `_latest_review` in `pipeline/loop_resolve.py:39`.
  - **Loop key.** `ParentConflictBehavior(StrEnum)` with the single member `CHECKPOINT = "checkpoint"` in `pipeline/loop_config.py`; `LoopConfig.on_parent_conflict: ParentConflictBehavior | None = None`. The key is accepted only on a top-level `loop:` step. It is rejected at load on a sub-field loop (D4) and on a loop inside an `each` or `fan_out` body. `_execute_each_step` builds its own `StepResult` and copies `merged_params` per item, so a nested loop's pause record and ruling scope would be lost. Batch pipelines are out of scope (D3).
  - **Pause record.** `pipeline/parent_conflict.py` defines a frozen `ParentConflictPause(question: str, review_file: str | None, resume_round: int, verdict: str | None)`, where `verdict` is the verdict of the review that paused. `StepResult` gets `parent_conflict: ParentConflictPause | None = None`. `CheckpointState` gets `question`, `review_file` and `resume_round`, all defaulting to `None`, and a property `parent_conflict` (true when `question` is set). Only a parent-conflict pause sets `question` on `CheckpointState`, and every reader asks through the property.
  - **Round numbering of a pause.** A pause before round N carries `iteration=N`, empty `action_results`, and `prior_rounds` = every round this invocation ran (none when N is the first). `_reviews` in `pipeline/run_outcome.py` numbers a step's rounds back from `iteration`, so the reviews keep their real round numbers, and `restored_action_results` still restores the review that paused. A pause at exhaustion carries `iteration=max` and the final round's results, with `exhausted=True`. `resume_round` equals `iteration`, so the existing `resume_iteration_for` resumes at that round.
  - **Resume detection.** One predicate, `RunState.paused_on_parent_conflict(step_name)` in `pipeline/state.py`. It is true when `checkpoint.parent_conflict` is true, `checkpoint.step == step_name`, and the latest record of `step_name` in `completed_steps` is PAUSED. Once the loop finishes it has a newer record, so the predicate turns false. A run killed during the ruled round writes no new record, so it is resumed the same way (D5). `_resume_params` and the executor both use it. D5 says the param is "detected in `_paused_unfinished`". The executor's check goes in a sibling, `_paused_on_parent_conflict(runs_dir, run_id, step_name)`, which loads the state and asks the predicate. If `_paused_unfinished` returned true it would also set `RESUMED_FROM_HANDOFF`, which a parent-conflict resume must not set. When the sibling is true the executor does `merged_params.setdefault(PARENT_CONFLICT_RULING, "")`. That covers `--resume` with no instructions and the implicit paused-run resume, which never calls `_resume_params`.
  - **Pop point.** `_execute_loop_body` pops `PARENT_CONFLICT_RULING` right after `_run_loop_rounds` returns, before `_resolve_final_notes`. So the resolve dispatch, the tasks loop and later steps never see it.
  - **Exhaustion order.** At exhaustion the check runs before `_loop_exhaust_result`, so before `accept_if`. That matches the mid-loop check, which runs whatever the verdict was.
- What depends on what this slice changes. Each item is handled in the task that changes it:
  - Tests that compare a whole finding dict, the `StructuredFinding` fields or `to_dict` output gain `conflicts_with` (Task 2).
  - `_checkpoint_kind(step)` gains the recorded checkpoint as a second argument. `checkpoint_document` is its only caller (Task 9).
  - `build_review_revise_definition` copies P4's loop, so the strip lands in the same task as P4's key (Task 13).
  - `--instructions` is described as reaching every dispatch in its help text (`cli/commands/run.py:1255`, Task 11) and in `docs/PIPELINES.md:426` (Task 15). `docs/COMMANDS.md:685` lists the checkpoint kinds, and the resume table at `docs/PIPELINES.md:1087` maps each pause to its command (Task 15).
- Existing tests: mechanical updates (a changed signature, a moved name, a pinned set, a count, a dict's keys) are made in the task that makes the change. A test may change what it asserts only where a named design decision reverses the behavior it pins. The implementer notes each such test under its task. No reversal is known.
- Tests run no model. Review and dispatch are fake actions in `_action_registry`. The models for that are `tests/pipeline/test_review_revise_integration.py` (real loop, commit and git on a throwaway repo), `tests/pipeline/test_executor_loop_body.py`, and `tests/pipeline/test_resume_paused_loop_contract.py`. A fake dispatch builds no prompt, so the delivered prompt is tested on `DispatchAction` itself (Task 12); loop, resume and end-to-end tests assert on the `ActionContext` each fake receives. The only model calls are in Task 16.
- Gates before every commit: `ruff format`, `ruff check`, `pyright` (zero errors), and the touched area's tests. Nothing here pushes or merges.
- Large files: `pipeline/executor.py` (2609 lines), `cli/commands/run.py` (1663), `pipeline/actions/dispatch.py` (1261) and `pipeline/loader.py` (665) are over the guideline. They gain only call sites and short helpers; the check logic lives in `pipeline/parent_conflict.py`.
- Effort 4/5. Next planned slice: per the 420 plan.

## Tasks

### Task 1: Branch
- [x] Read the target with `cf config get git.integration_branch` (its value, or `main` when empty) and check it out. If `git status --short` lists this task file, commit it there by path as `docs: add slice 438 tasks`
- [x] Create `438-slice.pause-a-review-loop-on-a-parent-conflict` from the target and switch to it
- [x] Success: `git branch --show-current` prints the slice branch; `git status --short` is empty

### Task 2: The finding field (D1)
- [x] `review/models.py`: add `conflicts_with: str | None = None` to `ReviewFinding` and `StructuredFinding`. `structured_findings` copies it. `to_dict` writes `"conflicts_with"` in both the `findings` and `structured_findings` entries
- [x] `review/parsers.py`:
  - [x] Add `_CONFLICTS_WITH_RE`, `^conflicts-with:[ \t]*(.*)$`, case-insensitive and multiline, beside `_CATEGORY_RE` and `_LOCATION_RE`
  - [x] Add `conflicts-with:` to the alternation in `_TAG_FUSION_RE`, so a tag fused to a title or prose line is split onto its own line
  - [x] In `_extract_findings`, search the body for the tag and strip every match from the body, the same way `category:` and `location:` are handled. Normalize with a small helper: strip, treat empty, `-` and `none` (any case) as absent, else `location_path(value)`. When `location_path` returns `None`, the tag is absent and a WARNING names the finding and the raw value
  - [x] Set `conflicts_with` on the `ReviewFinding`
- [x] `review/persistence.py` (the frontmatter findings block near line 711): write `    conflictsWith: "<escaped>"` after `location` when `sf.conflicts_with` is set, using `yaml_escape` like `location`. Nothing is written when it is unset, so every untagged review's frontmatter is unchanged
- [x] Update the tests that compare whole finding dicts, `StructuredFinding` fields or `to_dict` output in this task
- [x] Success: `pyright` clean; `pytest tests/review tests/pipeline/actions` passes

### Task 3: Finding field tests
- [x] In `tests/review/` (the parser tests and `test_persistence.py`), cover the design's Test Cases:
  - [x] Tag on its own line under the heading: parsed, path kept, tag text gone from `description`
  - [x] Tag fused to the title line and fused to a prose line: split, parsed, no tag text left in `title` or `description`
  - [x] `CONFLICTS-WITH:` in upper case: parsed
  - [x] Value with `:212`, with `#Some-Heading`, and with both: path only
  - [x] Empty, `-`, `none`, `None`: `conflicts_with is None`
  - [x] `category:`, `location:` and `conflicts-with:` together, in any order: all three parsed
  - [x] Frontmatter: a tagged finding writes `conflictsWith`; an untagged review's frontmatter is byte-identical to before
  - [x] `to_dict` and the action-result finding dict carry `conflicts_with`
- [x] Use the design's Implementation Details example (the 434 finding) as one fixture. It is the format the template asks for
- [x] Success: new tests pass with the review suite

### Task 4: Template text (D1, D2)
- [x] `data/templates/slice.yaml`: after the `location:` guidance, add when to add `conflicts-with:`. Tag a finding when the design states a decision, requirement or rule that contradicts a named file (the architecture document or slice plan it was written from). Never tag an omission: something the parent requires that the design leaves out is the writer's to add. The value is a path relative to the project root. Add `conflicts-with: <path>  (only for a contradiction of a named file)` as an optional line in the fenced finding format, after `location:`
- [x] Do not edit `NO_INVENTED_GATES_CRITERION` (D2)
- [x] Add a test in `tests/review/` that loads the built-in `slice` template and asserts its system prompt names `conflicts-with:`, and that the `tasks`, `arch` and `code` templates do not (D3)
- [x] Success: template tests and `pytest tests/review` pass

**Commit**: `feat: tag review findings that contradict a parent file`

### Task 5: A merged finding's tag (D6)
- [x] `recipes/dedupe.py` `merge_group`: set `conflicts_with` explicitly in the `replace(...)` call. Use the value of the first FAIL member that has one, in label order, else `None`. Label order means run 1 before run 2, then position in the run, the same order `_rank` uses after severity. The representative's own value is not used unless it is that member
- [x] In `tests/recipes/` (beside the existing `merge_group` tests), cover the design's Test Cases:
  - [x] A tagged FAIL member with an untagged FAIL representative: the merged finding gets the member's value
  - [x] Only a CONCERN member tagged: `None`, even when the CONCERN is in the group
  - [x] Two tagged FAIL members: the first in label order wins (B2 tagged, A1 tagged: A1's value)
- [x] A recipe review through `run_recipe` with `ScriptedReviewCall` (`tests/recipes/support.py`), whose reviewer output has a tagged FAIL finding, returns a merged result whose finding keeps `conflicts_with` (design Functional Requirement 1)
- [x] Success: `pyright` clean; `pytest tests/recipes` passes

**Commit**: `feat: merged dedupe findings take the conflict tag from a FAIL member`

### Task 6: Shared latest-review lookup (D4)
- [x] Add `latest_review(results: Sequence[ActionResult]) -> ActionResult | None` to `pipeline/actions/review_outputs.py`. It returns the last result whose `action_type` is `ActionType.REVIEW`. If importing `ActionType` from `pipeline/actions` would create an import cycle, compare against the review action-type value defined once in that module
- [x] Replace `DispatchAction._latest_review` (callers pass `list(context.prior_outputs.values())`) and `loop_resolve._latest_review` with it, and delete both
- [x] Add a unit test of `latest_review`: the last of several reviews, none, and a review followed by a dispatch
- [x] Success: `pytest tests/pipeline` passes with no other test changed

**Commit**: `refactor: share the latest-review lookup between dispatch and loops`

### Task 7: The loop key and its load rules (D4)
- [x] `pipeline/loop_config.py`: add `ParentConflictBehavior` and `LoopConfig.on_parent_conflict` (Context Summary). `parse_loop_config` reads `on_parent_conflict`: absent means `None`, and any other value than `checkpoint` raises `ValueError` naming the valid values, like `on_exhaust`
- [x] `pipeline/steps/loop.py`: add `on_parent_conflict` to `_KNOWN_KEYS`. `validate` rejects any value other than `checkpoint` with a `ValidationError` on field `on_parent_conflict`, like the `on_exhaust` check
- [x] `pipeline/loader.py`: in `validate_pipeline`, reject `on_parent_conflict` everywhere except a top-level `loop:` step (Context Summary, Loop key):
  - [x] A sub-field loop: a non-loop step whose config has a `loop:` mapping, the shape `_execute_step` routes to `_execute_loop_step`. The error is on `steps[<name>].loop.on_parent_conflict` and says the key needs a top-level `loop:` step
  - [x] A `loop:` step inside an `each` or `fan_out` body, found by walking container bodies through `_body_steps`, as `unknown_key_errors` does. The error names the loop step and says the key needs a top-level `loop:` step
- [x] Tests in `tests/pipeline/test_loop_validation.py` and `tests/pipeline/test_loader.py`:
  - [x] `on_parent_conflict: checkpoint` on a top-level loop validates and parses
  - [x] `on_parent_conflict: fail` (or any other value): validation error and `ValueError` from `parse_loop_config`
  - [x] On a sub-field loop: load error naming the step
  - [x] On a loop inside `each`, and inside `fan_out`: load error naming the loop step
  - [x] A loop without the key parses with `on_parent_conflict is None`
- [x] Success: `pytest tests/pipeline` passes

Note: all the cases above that are listed under `tests/pipeline/test_loader.py` are in `tests/pipeline/test_loop_validation.py`; no test was added to `test_loader.py`.

**Commit**: `feat: add the on_parent_conflict loop key`

### Task 8: The check module (D4)
- [x] Create `pipeline/parent_conflict.py`. It must not import `pipeline/executor.py`. It holds:
  - [x] `ParentConflictPause` (Context Summary)
  - [x] `pausing_findings(review: ActionResult, project_root: Path) -> list[dict[str, object]]`. A finding pauses when `Severity(str(severity).upper()) is Severity.FAIL`, `conflicts_with` is set, and the path resolves to a file under the resolved project root (`is_file()` and `is_relative_to`). Each other tagged finding is logged at WARNING with its id, severity and value, and does not pause
  - [x] `parent_conflict_question(review, findings) -> str`. It lists the reviewed document (`review_input_files`), then per pausing finding its summary, conflicting file and location, then the review file (`review_file`), then the two usual answers: the document changes to agree with the parent, or the departure stands
  - [x] `check_parent_conflict(results: Sequence[ActionResult], project_root: Path, resume_round: int) -> ParentConflictPause | None`. It takes `latest_review(results)`; returns `None` when there is no review or no pausing finding; else a `ParentConflictPause` with the question, the review file, `resume_round` and the review's verdict
- [x] Tests in `tests/pipeline/test_parent_conflict.py` (findings as the dicts the review action writes, files in `tmp_path`):
  - [x] Tagged FAIL naming an existing file: pauses
  - [x] Tagged FAIL naming a directory, a path outside the root (`../x.md`), and a missing file: WARNING with the value (`caplog`), no pause
  - [x] Tagged CONCERN: no pause and no WARNING about a missing file
  - [x] Lowercase `"fail"` severity matches
  - [x] Question holds the reviewed document, each pausing finding's summary, file and location, the review file, and both answers
  - [x] No review in the results: `None`
- [x] Success: `pytest tests/pipeline/test_parent_conflict.py` passes; `pyright` clean

Note: `ParentConflictPause` also carries `files: tuple[str, ...] = ()`, so the loop's error and log can name the conflicting files; it is not written to the run record.

**Commit**: `feat: pick the findings that pause a loop on a parent conflict`

### Task 9: The pause record (D5)
- [x] `pipeline/state.py`: add `question`, `review_file` and `resume_round` to `CheckpointState` (all `None` by default) and the `parent_conflict` property. `_append_step` (called by `record_step_completed`) copies them from `step_result.parent_conflict` when it builds the `CheckpointState` of a PAUSED step, and takes `CheckpointState.verdict` from `parent_conflict.verdict`, since a pause before a round has no action results to read a verdict from. Add `RunState.paused_on_parent_conflict(step_name)` (Context Summary, Resume detection)
- [x] `pipeline/executor.py`: add `parent_conflict: ParentConflictPause | None = None` to `StepResult`
- [x] `pipeline/run_outcome.py`: add `CheckpointKind.PARENT_CONFLICT = "parent_conflict"`. Change `_checkpoint_kind(step)` to `_checkpoint_kind(step, recorded)`. It returns `PARENT_CONFLICT` when `recorded is not None and recorded.parent_conflict`, checked immediately before the `step.exhausted` test. In `checkpoint_document`, when `recorded.parent_conflict`, take `question`, `review_file` and `round` from the record instead of from action results
- [x] Tests in `tests/pipeline/` (the existing run-outcome and state tests):
  - [x] A state file written before this slice (a stored JSON with no new keys) loads, with the three fields `None` (design Test Case)
  - [x] A PAUSED `StepResult` with `parent_conflict` set records the three fields; `checkpoint_document` reports `kind: parent_conflict` with question, review file and round
  - [x] An exhausted step with a parent-conflict record reports `parent_conflict`, not `loop_exhausted`
  - [x] A pause before a round (empty `action_results`) records the paused review's verdict in `checkpoint.verdict`
  - [x] `paused_on_parent_conflict`: true for the paused step; false for another step name; false once a newer COMPLETED or FAILED record of that step follows the pause
  - [x] Every other kind is unchanged
- [x] Success: `pytest tests/pipeline` passes

### Task 10: The loop pauses (D4, D5)
- [x] `pipeline/executor.py` `_run_loop_rounds`, only when `loop_config.on_parent_conflict` is set:
  - [x] At the top of each iteration, after `earlier_rounds.append`, call `check_parent_conflict(list(running_prior.values()), Path(cwd), iteration)`. Skip this call when `iteration == start_iteration` and `PARENT_CONFLICT_RULING in merged_params`. Add that constant to `pipeline/control_params.py` here, with its comment, and register it in `RESERVED_PARAMS` with the flag text `--instructions (on a parent-conflict pause)`
  - [x] On a pause, return PAUSED with no inner step run, using the round numbering in Context Summary (`action_results=[]`, `prior_rounds=list(earlier_rounds)`), `error` naming the conflicting files, and `parent_conflict` set. Log the pause at WARNING with the step, round and files
  - [x] After the loop, before `_loop_exhaust_result`, run the same check (never skipped) with `resume_round=loop_config.max`. On a pause return PAUSED with `exhausted=True`
- [x] The accept-decision and `skip_if_met` returns stay ahead of the check
- [x] Tests in `tests/pipeline/test_executor_loop_body.py` or a new `tests/pipeline/test_parent_conflict_loop.py`, with fake review results carrying finding dicts:
  - [x] Pre-loop review with a pausing finding: PAUSED before round 1, the dispatch fake never called, `iteration == 1`, record names the pre-loop review file
  - [x] Round 1 review with a pausing finding, `max` 3: PAUSED before round 2, no dispatch in round 2, `iteration == 2`, `action_results == []`, `prior_rounds` holds round 1. Through `StateManager`, `run_outcome`'s `reviews` lists round 1's review with `round: 1`
  - [x] Final round's review with a pausing finding: PAUSED with `exhausted`, `iteration == max`
  - [x] Tagged CONCERN, and a tagged FAIL naming a missing file: the loop runs as before
  - [x] The same reviews with no `on_parent_conflict`: the loop runs exactly as before
  - [x] Through `StateManager`, `sq runs list --json`'s `checkpoint_document` shows `"kind": "parent_conflict"` with the question
- [x] Success: `pytest tests/pipeline` passes

Note: `PARENT_CONFLICT_RULING`'s param key is `parent_conflict_ruling`, following the module's naming; `-p parent_conflict_ruling=x` is what is rejected.

**Commit**: `feat: pause a design loop on a parent conflict`

### Task 11: Resume (D5)
- [x] `pipeline/executor.py`:
  - [x] Add `_paused_on_parent_conflict(runs_dir, run_id, step_name) -> bool` beside `_paused_unfinished`. It loads the state and returns `state.paused_on_parent_conflict(step_name)`. A missing state file returns false, as in `_paused_unfinished`
  - [x] In `execute_pipeline`, when resuming and that is true, `merged_params.setdefault(PARENT_CONFLICT_RULING, "")` before the restarted step runs
  - [x] In `_execute_loop_body`, pop `PARENT_CONFLICT_RULING` right after `_run_loop_rounds` returns (Context Summary, Pop point)
- [x] `cli/commands/run.py`:
  - [x] `_resume_params`: when `state.paused_on_parent_conflict(resume_from)` is true and `instructions` is given, write it to `PARENT_CONFLICT_RULING` instead of `OVERRIDE_INSTRUCTIONS`. All other resumes are unchanged
  - [x] `--instructions` help: say that on a parent-conflict pause the text is the ruling for that loop only, and otherwise it is prepended to the dispatches that run
  - [x] `_display_recovery`: when the paused step's `StepResult.parent_conflict` is set, print the question, the review file, and `sq run --resume <id> --instructions "<answer>"`, then return. This mirrors the `agent_question` branch
- [x] Tests (`tests/pipeline/test_resume_paused_loop_contract.py` style, and `tests/cli/commands/test_run.py`):
  - [x] `--instructions "<ruling>"`: the resumed round runs, no pause on the same review, the param is set during the round and absent after the loop
  - [x] The resumed revise's context has the review that paused as `latest_review(list(ctx.prior_outputs.values()))`, for a pause before round 1 (the pre-loop review) and a pause before round 2 (round 1's review) (design Test Case). That review is what `feedback: review` builds the prompt from
  - [x] No instructions, through `--resume` and through the implicit resume: the round runs with the param empty, no pause on the same review
  - [x] `--decision accept`: the loop completes as accepted, no rounds run
  - [x] Skip applies to the resumed round only: when the resumed round's own review has a pausing finding, the run pauses again before the next round, or at exhaustion
  - [x] Resume of an exhaustion pause runs round `max` once more and pauses again only on its new review
  - [x] The ruled round pauses for another reason (a usage-limit dispatch): the next resume without instructions pauses again on the conflict before any dispatch, and resuming with the instructions again runs the round with the ruling (D5, as for a killed run)
  - [x] After the parent-conflict loop completes, a later step fails or pauses for another reason: `--resume --instructions` writes `OVERRIDE_INSTRUCTIONS`, not the ruling
  - [x] A resume of a non-conflict pause with `--instructions` still writes `OVERRIDE_INSTRUCTIONS`
  - [x] `-p PARENT_CONFLICT_RULING=x` on `sq run`: rejected as reserved (design Test Case)
  - [x] `_display_recovery` prints the question, the review file and the resume command
- [x] Success: `pytest tests/pipeline tests/cli` passes

Note: `_seed_resume_outputs` needed two fixes for "resume revises from the paused review" (D5), each with a test that failed first: a parent-conflict pause now restores the loop's own results even at round 1 (an exhaustion pause with `max: 1`), and a step recorded twice now restores the later record's results after the earlier one's, so the latest review is the newest. One limit remains: with `max: 1`, if the ruled round of an exhaustion pause stops for another reason (usage limit), the next resume reads the pre-loop review.

### Task 12: The ruling reaches the loop's revise and reviews (D7)
- [x] `pipeline/actions/dispatch.py`:
  - [x] `_findings_block`: a finding with `conflicts_with` gets ` — conflicts with <file>` on its line
  - [x] Add `_apply_ruling(context, prompt)`, called in `_resolve_prompt` right after `_apply_override`. When `PARENT_CONFLICT_RULING` is non-empty, it prepends a delimited block headed as the Project Manager's ruling on a parent conflict. The block holds the ruling text, the conflicting files, and today's UTC date as `YYYYMMDD`, and asks the writer to record the ruling in the document as a decision that names those files and that date. The date comes from a module-level clock function that tests patch. The conflicting files are the `conflicts_with` values of `latest_review(list(context.prior_outputs.values()))`
- [x] `review/review_client.py`: `assemble_system_prompt` gains `ruling: str | None = None`. When set, it appends after the rules block a heading saying this is the Project Manager's ruling for this revision, then the ruling, then a line saying that what it decides is not a finding. `run_review_with_profile` gains `ruling: str | None = None` and passes it through. `GROUPS` templates are unchanged
- [x] `pipeline/actions/review.py` and `pipeline/actions/review_recipe.py`. Both new fields default to `None` and go after the existing defaulted fields:
  - [x] `_PartSettings` gets `ruling: str | None = None`. The `_PartSettings(...)` construction (`review.py:352`) sets it from a non-empty `context.params[PARENT_CONFLICT_RULING]`
  - [x] `_run_part` passes `ruling=settings.ruling` to `run_review_with_profile`
  - [x] `RecipePart` gets `ruling: str | None = None`. The `RecipePart(...)` construction in `_run_recipe_part` (`review.py:671`) passes `ruling=settings.ruling`
  - [x] `run_recipe_part` adds `"ruling": part.ruling` to the call options, so every reviewer stage gets it through `reviewer_call_options`
- [x] `tests/recipes/support.py`: `CallRecord` gets `ruling: str | None = None`, and `ScriptedReviewCall` records `kwargs.get("ruling")` into it
- [x] Tests:
  - [x] `_findings_block` names the conflicting file
  - [x] A dispatch with the param set and the clock patched: prompt starts with the ruling block, which names the file and the patched date and asks for the decision; with the param empty or absent the prompt is unchanged
  - [x] `assemble_system_prompt` with a ruling: the heading and text come after the rules block; without one the output is byte-identical to before
  - [x] A review action with the param set passes the ruling to the review call, single-model and recipe (the recipe case asserts `CallRecord.ruling` on every reviewer stage call)
- [x] Success: `pytest tests/pipeline tests/review tests/recipes` passes

Note: the ruling stays set for the loop's later rounds too. When the latest review there names no conflicting file, the ruling block lists none; its record request says "unless the document already records it."

**Commit**: `feat: resume a parent-conflict pause with the Project Manager's ruling`

### Task 13: The pipelines, and `sq review --max` never pauses (D4)
- [x] `pipeline/review_revise.py` `build_review_revise_definition`: delete `on_parent_conflict` from the copied loop config beside the `on_exhaust` override, and update the docstring
- [x] Add `on_parent_conflict: checkpoint` after `on_exhaust` on the design loop of `data/pipelines/P4.yaml`, and on the `revise-design` loop of `P45.yaml` and `P456.yaml`. Leave the `revise-tasks` and `revise-code` loops alone
- [x] Tests:
  - [x] `tests/pipeline/test_review_revise.py`: the definition built from P4 has no `on_parent_conflict`, and the loaded P4 still has it (not mutated)
  - [x] `tests/pipeline/test_builtin_pipelines.py`: the key is on the design loop of P4, P45 and P456 only; no other shipped pipeline sets it. The existing strict-validation test covers `--strict`
  - [x] `sq review slice N --max` with a scripted tagged FAIL runs to its ordinary exit with no pause (extend `tests/cli/test_review_revise.py` or `tests/pipeline/test_review_revise_integration.py`)
- [x] Success: `pytest tests/pipeline tests/cli` passes

**Commit**: `feat: pause P4, P45 and P456 design loops on a parent conflict`

### Task 14: End-to-end fixture
- [x] New `tests/pipeline/test_parent_conflict_e2e.py`. Borrow only the throwaway-repo and git setup from `test_review_revise_integration.py`; do not use the composed `build_review_revise_definition` it runs. Step by step:
  - [x] Real: the loop, state, `commit` action, and the phase steps' `checkpoint` action (trigger `never`)
  - [x] Fake, each recording the `ActionContext` it receives: `review`, `dispatch`, `cf-op` and `summary`
- [x] P4 (`load_pipeline("P4")`, all steps):
  - [x] The scripted reviewer's first review has a tagged FAIL naming an existing architecture file. The run pauses before the revise dispatch, and `checkpoint_document` shows `"kind": "parent_conflict"` and the question
  - [x] Resume with `--instructions "<ruling>"`. One revise round runs; the dispatch fake's context has the ruling in `params[PARENT_CONFLICT_RULING]` and the paused review as its latest review, and the next review fake's context has the ruling
  - [x] The summary fake's context has no `PARENT_CONFLICT_RULING`
- [x] P45 (all steps) and P456 (its steps up to and including the `revise-tasks` loop), each paused on a conflict at the design loop and resumed with a ruling: the ruling is in the design loop's revise and review contexts, and in no context of the tasks phase or the `revise-tasks` loop (design Test Case). Implement and every later P456 step read the same `merged_params` as the tasks phase, so the cut definition covers them
- [x] Success: `pytest tests/pipeline/test_parent_conflict_e2e.py` passes

**Commit**: `test: run P4, P45 and P456 through a parent-conflict pause and resume`

### Task 15: Docs and CHANGELOG
- [x] `docs/PIPELINES.md`:
  - [x] Add `on_parent_conflict` to the loop keys table near line 384, saying it is accepted only on a top-level `loop:` step
  - [x] Add a short section on the `conflicts-with:` tag, the pause, its question, and the three resumes (D5). Say that the ruling reaches only that loop's revise and reviews, that the writer records it in the document, and that a later invocation's review is not told
  - [x] Note that a project's own `slice.yaml` override lacks the tag text
  - [x] Line 426: the `--instructions` sentence says that on a parent-conflict pause the text is the ruling for that loop only
  - [x] The resume table near line 1087: add a `paused` (`checkpoint.kind: parent_conflict`) row whose command is `sq run --resume <run_id> --instructions "<ruling>"`, and narrow the "Checkpoint, hand-off or interrupt" row so it does not cover that kind
- [x] `docs/COMMANDS.md:685`: add `parent_conflict` to the `kind` values, and say that `question` and `review_file` are filled for it
- [x] `CHANGELOG.md`: one user-facing bullet under Unreleased: a P4, P45 or P456 design loop pauses on a design that contradicts its parent and asks the Project Manager
- [x] Run the docs tests (`pytest tests/docs`)
- [x] Success: docs tests pass; `grep -n` finds `on_parent_conflict` and `conflicts-with:` in `docs/PIPELINES.md`, `checkpoint.kind: parent_conflict` in its resume table, `parent_conflict` in `docs/COMMANDS.md`, and the new bullet in `CHANGELOG.md`

Note: the override note says a user's own `slice.yaml` in `~/.config/squadron/templates/` (as the design words it); review templates have no project-level override.

**Commit**: `docs: document the parent-conflict pause`

### Task 16: The four-design check (Integration Requirements)
- [x] Find each design's first-review commit with `git log --diff-filter=A --format=%h -- "project-documents/user/reviews/<n>-review.slice.*" | tail -1`. If the command prints nothing for a design, write `BLOCKED:` naming the design under this task and stop
- [x] For each of 434, 432, 437 and 951:
  - [x] If `../squadron-438-check-<n>` exists from an earlier attempt: it must appear in `git worktree list`, and `git -C ../squadron-438-check-<n> status --short` must list nothing outside `project-documents/user/reviews/`. Then remove it with `git worktree remove --force`. If either check fails, write `BLOCKED:` with what was found and stop
  - [x] `git worktree add --detach ../squadron-438-check-<n> <commit>`
  - [x] From this checkout, which is on the slice branch, run `uv run sq review slice <worktree>/project-documents/user/slices/<n>-slice.<name>.md --cwd <worktree> --model haiku-xhigh-x2 -v`
  - [x] `grep conflictsWith` on the review file the command reports writing
- [x] 434: a finding on D9 is tagged with `project-documents/user/architecture/420-arch.model-benchmark.md`. 432: a finding on flaw counting is tagged with the same file
- [x] 437 and 951: read each tag by hand against D2 (a contradiction, not an omission). If any tag is wrong, or a known conflict is untagged, fix the template text (Task 4's test still passes) and rerun all four reviews
- [x] Record the results in the slice design under Integration Requirements: per design, the commit, each tagged finding's title and `conflictsWith` value quoted from its review, whether the tag is right, and any template change. Do not cite the review files' paths; they go with the worktrees
- [x] Remove the four worktrees, with the same checks as above
- [x] Success: the 434 and 432 conflicts carry the tag, every tag on 437 and 951 is judged right, and the results are in the design

Unblocked (20261130): the 434 D9 conflict lost its tag because D6 dropped a CONCERN member's tag. D6 is amended (see the design): a merged CONCERN keeps the first member's tag, a merged FAIL still takes it only from a FAIL member, so pausing is unchanged. Rerun the 434 review at `58773eb3` and update its row in Results; the 437/951 tags and non-parent tags stand as recorded (a wrong FAIL tag costs one answer, per Risk Assessment).

Note: the 434 rerun at `58773eb3` tags the D9 finding (CONCERN) with the architecture file; results updated in the design.

Note: used `git log --all` (the command as written names the collapsed loop commit for 434 and 437), added `--against` (required for a path input), and captured 951 with `--output file` (this checkout's slice plan does not list 951). Reviews were saved into this checkout, not the worktrees; they were restored with git.

If the template cannot get the known conflicts tagged without wrong tags, write `BLOCKED:` and the review evidence under this task and stop.

**Commit**: `test: record the slice 438 four-design tag check`

### Task 17: Final validation
- [ ] `ruff format`, `ruff check`, `pyright` (zero errors), and `pytest tests/pipeline tests/review tests/recipes tests/cli tests/docs`, each run once
- [ ] Walk the design's Success Criteria; each was checked in the task that made it true (Tasks 3, 5, 7, 10, 11, 12, 13, 14, 15, 16)
- [ ] DEVLOG entry for the implementation
- [ ] Success: all gates pass; `git status --short` shows only this task file and DEVLOG

**Commit**: `docs: record slice 438 implementation`
