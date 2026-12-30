---
docType: review
layer: project
reviewType: tasks
slice: pause-a-review-loop-on-a-parent-conflict
conventionsSource: none
projectRules: [general.md]
project: squadron
verdict: CONCERNS
verdictSource: stated
sourceDocument: project-documents/user/tasks/438-tasks.pause-a-review-loop-on-a-parent-conflict.md
aiModel: claude-haiku-5-5
aiProfile: sdk
status: complete
dateCreated: 20261129
dateUpdated: 20261129
reviewedSha: 0a751d921f1fbec519084e526f4b15f8dc9f51df
reviewedBlob: c9a7ff842f136ae5679a9b31b2cfe92dd5c0c602
reviewedBlobCurrent: false
revision_number: 2
toolsGiven: [read_file, list_files, grep]
toolCallsMade: 116
injected:
  - key: input
    path: "project-documents/user/tasks/438-tasks.pause-a-review-loop-on-a-parent-conflict.md"
    chars: 33988
    sha256: e0d268f93542c740bb368a9945b9de77849b0610865ffee0c4326e38ffc63557
    whole: true
  - key: against
    path: "project-documents/user/slices/438-slice.pause-a-review-loop-on-a-parent-conflict.md"
    chars: 15439
    sha256: fe11b0a6efd2782b72c67799ec57213b4ebe4377286f41f5ca000b2bcef6ede4
    whole: true
filesRead:
  - "src/squadron/pipeline/executor.py"
  - "src/squadron/pipeline/state.py"
  - "src/squadron/pipeline/run_outcome.py"
  - "src/squadron/pipeline/actions/review_outputs.py"
  - "src/squadron/pipeline/actions/dispatch.py"
  - "src/squadron/pipeline/loop_resolve.py"
  - "src/squadron/review/models.py"
  - "src/squadron/review/parsers.py"
  - "src/squadron/review/persistence.py"
  - "tests/pipeline/actions/test_review_action_single_file.py"
  - "src/squadron/metrology/review_ingest_fields.py"
  - "src/squadron/review/addressed/models.py"
  - "src/squadron/recipes/dedupe.py"
  - "src/squadron/review/review_client.py"
  - "src/squadron/pipeline/actions/review.py"
  - "src/squadron/pipeline/actions/review_recipe.py"
  - "src/squadron/recipes/reviewer_options.py"
  - "src/squadron/recipes/recipe_runner.py"
  - "tests/recipes/support.py"
  - "src/squadron/pipeline/control_params.py"
  - "src/squadron/pipeline/loader.py"
  - "src/squadron/cli/commands/run.py"
  - "src/squadron/pipeline/item_resume.py"
  - "src/squadron/pipeline/review_revise.py"
  - "src/squadron/data/pipelines/P4.yaml"
  - "src/squadron/data/pipelines/P45.yaml"
  - "src/squadron/data/pipelines/P456.yaml"
  - "docs/PIPELINES.md"
  - "docs/COMMANDS.md"
  - "src/squadron/cli/run_views.py"
  - "tests/pipeline/test_summary_context.py"
  - "tests/benchmark/recall/stage_support.py"
searches:
  - "grep _latest_review|_checkpoint_kind|_paused_unfinished|_resolve_final_notes|_loop_exhaust_result|_run_loop_rounds|_execute_loop_body|resume_iteration_for|restored_action_results|RESUMED_FROM_HANDOFF in /Users/manta/source/repos/manta/squadron"
  - "grep RESERVED_PARAMS|OVERRIDE_INSTRUCTIONS|PARENT_CONFLICT|CONTROL_PARAM in /Users/manta/source/repos/manta/squadron"
  - "grep class ReviewFinding|class StructuredFinding|class ReviewResult|def to_dict|def structured_findings|__dict__|__slots__ in /Users/manta/source/repos/manta/squadron/src"
  - "grep ^(async )?def |^class  in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/executor.py"
  - "grep ^(async )?def |^class |^[A-Z_]+ =  in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/state.py"
  - "grep def _append_step|def record_step_completed|CheckpointState\\(|def resume_iteration_for|def record_|verdict=|prior_round_results=|iteration=|exhausted=|def checkpoint|PAUSED in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/state.py"
  - "grep _checkpoint_kind|def checkpoint_document|def _reviews|class CheckpointKind|recorded|exhausted|LOOP_EXHAUSTED|loop_exhausted|iteration|prior_rounds|verdict in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/run_outcome.py"
  - "grep checkpoint = None|\\.checkpoint\\b|checkpoint_document|_checkpoint_kind in /Users/manta/source/repos/manta/squadron/src"
  - "grep _latest_review|latest_review in /Users/manta/source/repos/manta/squadron"
  - "grep _CATEGORY_RE|_LOCATION_RE|_TAG_FUSION_RE|def location_path|def _extract_findings|def _strip|category:|location:|_FUSION|re\\.compile in /Users/manta/source/repos/manta/squadron/src/squadron/review/parsers.py"
  - "grep yaml_escape|location in /Users/manta/source/repos/manta/squadron/src/squadron/review/persistence.py"
  - "grep \"raw_category\"|raw_category in /Users/manta/source/repos/manta/squadron/tests"
  - "grep location_verified in /Users/manta/source/repos/manta/squadron/src"
  - "grep structured_findings|\\\"findings\\\"\\]|== \\{|assert .*findings.*==|to_dict\\(\\)|\\\"structured_findings\\\" in /Users/manta/source/repos/manta/squadron/tests"
  - "grep \"location_verified\"|\"raw_category\"|\\\"rawCategory\\\"|conflict in /Users/manta/source/repos/manta/squadron/tests"
  - "grep structured_findings|\"findings\": \\[ in /Users/manta/source/repos/manta/squadron/tests"
  - "grep rawCategory|\\*\\*f\\b|\\*\\*finding|\\*\\*sf\\b|\\*\\*d\\)|\\*\\*item|finding_fields|KNOWN_FINDING|unknown key|extra=\"forbid\"|extra=.forbid in /Users/manta/source/repos/manta/squadron/src"
  - "grep def merge_group|def _rank|replace\\(|def _label|label|run|position|sort|key= in /Users/manta/source/repos/manta/squadron/src/squadron/recipes/dedupe.py"
  - "grep class _PartSettings|def _run_part|class RecipePart|def run_recipe_part|def reviewer_call_options|def assemble_system_prompt|def run_review_with_profile|^GROUPS|def _findings_block|def _apply_pre_emption_fragment|def _resolve_prompt\\b|def _resolve_prompt\\(|def run_recipe\\b|class ScriptedReviewCall|cl\u2026 in /Users/manta/source/repos/manta/squadron"
  - "grep GROUPS\\b in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep RecipePart\\(|def recipe_review_request|def _review_call|review_call\\(|run_review_with_profile\\(|assemble_system_prompt\\(|reviewer_call_options\\( in /Users/manta/source/repos/manta/squadron/src"
  - "grep RecipePart\\(|assemble_system_prompt\\(|run_recipe_part\\(|_PartSettings\\( in /Users/manta/source/repos/manta/squadron/tests"
  - "grep on_exhaust|ExhaustBehavior|class |def parse_loop_config|ValueError|_KNOWN|def validate in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/loop_config.py"
  - "grep on_exhaust|_KNOWN_KEYS|def validate|class |ValidationError\\(|def _execute|_execute_loop_step|_execute_loop_body in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/steps/loop.py"
  - "grep def validate_pipeline|def _body_steps|def unknown_key_errors|def _unpack_body|loop|_execute_loop_step|LOOP in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/loader.py"
  - "grep _execute_loop_step\\(|_execute_loop_body\\(|is_loop|\"loop\" in|\\\"loop\\\"|loop_mapping|config\\.get\\(\"loop\"\\)|\"loop\"\\) in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/executor.py"
  - "grep def _resume_params|def _display_recovery|agent_question|AGENT_QUESTION|--instructions|--decision|OVERRIDE_INSTRUCTIONS|paused_unfinished|_paused_unfinished|def _resume|def run_resume|ACCEPT_DECISION|paused_on|--strict in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/run.py"
  - "grep reserved_param_error|RESERVED_PARAMS in /Users/manta/source/repos/manta/squadron/src"
  - "grep params=|\\.params\\[|state\\.params|\\.params = in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline"
  - "list_files **/P4*.yaml in /Users/manta/source/repos/manta/squadron"
  - "list_files **/templates/slice.yaml in /Users/manta/source/repos/manta/squadron"
  - "grep on_exhaust|--instructions|loop keys|^\\| `?on_|Unreleased|parent|loop_exhausted|kind in /Users/manta/source/repos/manta/squadron/docs/PIPELINES.md"
  - "grep loop_exhausted|kind|--instructions|checkpoint in /Users/manta/source/repos/manta/squadron/docs/COMMANDS.md"
  - "list_files tests/docs/**/*.py in /Users/manta/source/repos/manta/squadron"
  - "grep ^## |^###  in /Users/manta/source/repos/manta/squadron/CHANGELOG.md"
  - "grep kind in /Users/manta/source/repos/manta/squadron/docs/COMMANDS.md"
  - "grep ActionType\\.|CfOperation|ActionType\\(|action_type|\"cf-op\"|\"dispatch\"|\"review\"|\"commit\"|\"checkpoint\"|\"gate\" in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/steps/phase.py"
  - "grep ^class ActionType|^class Severity|^class Verdict|^from squadron\\.pipeline\\.actions|^from squadron\\.pipeline\\.models|^from squadron\\.pipeline\\.executor|^from squadron\\.pipeline\\.state|^from squadron\\.pipeline\\.loop_config|^from squadron\\.pipeline\\.control_params in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep _PartSettings\\(|RecipePart\\(|ReviewFinding\\(|StructuredFinding\\( in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "list_files tests/**/{test_loop_validation,test_loader,test_executor_loop_body,test_resume_paused_loop_contract,test_review_revise,test_review_revise_integration,test_builtin_pipelines,test_run,test_dedupe,test_recipe_merge,test_persistence,test_models,test_run_outcome,test_state,test_executor}.py in /Users/manta/source/repos/manta/squadron"
  - "list_files tests/**/*run_outcome*.py in /Users/manta/source/repos/manta/squadron"
  - "list_files tests/**/*{state,executor}*.py in /Users/manta/source/repos/manta/squadron"
  - "grep CheckpointKind|RESERVED_PARAMS|_checkpoint_kind\\(|checkpoint_document\\(|CheckpointState\\(|\\\"checkpoint\\\": \\{|checkpoint == |_paused_unfinished\\(|RESUMED_FROM_HANDOFF in /Users/manta/source/repos/manta/squadron/tests"
  - "grep strict|def test_.*(valid|load) in /Users/manta/source/repos/manta/squadron/tests/pipeline/test_builtin_pipelines.py"
  - "grep ^def run_recipe|^async def run_recipe|def run_recipe|^from|^import in /Users/manta/source/repos/manta/squadron/tests/recipes/support.py"
  - "list_files project-documents/user/slices/{434,432,437,951}-slice.*.md in /Users/manta/source/repos/manta/squadron"
  - "list_files project-documents/user/reviews/{434,432,437,951}-review.slice.* in /Users/manta/source/repos/manta/squadron"
  - "list_files project-documents/user/reviews/archive/{434,432,437,951}-review.slice.* in /Users/manta/source/repos/manta/squadron"
  - "list_files project-documents/user/architecture/420-arch.model-benchmark.md in /Users/manta/source/repos/manta/squadron"
  - "list_files src/squadron/data/templates/*.yaml in /Users/manta/source/repos/manta/squadron"
  - "grep haiku-xhigh-x2 in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep \"--cwd\"|\"--model\"|\"-v\"|\"--verbose\"|def review_slice|def _review_recipe|recipe.*cwd|recipes_dir|def find_recipe|def load_recipe in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep class Severity|^    (FAIL|CONCERN|NOTE|PASS)\\b.*=|_SEVERITY_MAP|^    \"(FAIL|CONCERN)\" in /Users/manta/source/repos/manta/squadron/src/squadron/review/models.py"
  - "grep _action_registry|def test_.*loop|def run_loop|get_action_fn in /Users/manta/source/repos/manta/squadron/tests/pipeline"
  - "grep ^def load_pipeline|^def load_pipeline\\( in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/loader.py"
  - "grep _action_registry|get_action_fn=|def _fake|class _Fake|def fake_ in /Users/manta/source/repos/manta/squadron/tests/pipeline"
  - "grep location:|### \\[|conflicts|NO_INVENTED|category: in /Users/manta/source/repos/manta/squadron/src/squadron/data/templates/slice.yaml"
  - "grep NO_INVENTED_GATES_CRITERION\\s*= in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep _execute_loop_body|_run_loop_rounds|_execute_loop_step in /Users/manta/source/repos/manta/squadron/src/squadron"
sectionsInDocument: 22
sectionsCovered: 22
effort: xhigh
turns: 117
promptTokens: 9471468
cachedTokens: 9177000
cacheWriteTokens: 294354
completionTokens: 176311
durationSeconds: 756.9
costUsd: 1.019821
costBasis: provider
runId: run-20261130-p5-a2b4b4d8
squadronVersion: 0.24.41
findings:
  - id: F001
    severity: concern
    category: correctness
    summary: "A loop inside `each` loses its parent-conflict pause and leaks the ruling"
    location: "src/squadron/pipeline/executor.py:2311"
  - id: F002
    severity: concern
    category: completeness
    summary: "Task 13 does not say where the recipe path gets the ruling"
    location: "src/squadron/pipeline/actions/review.py:671"
  - id: F003
    severity: concern
    category: docs
    summary: "Task 18 leaves the pause-kind table in PIPELINES.md stale"
    location: "docs/PIPELINES.md:1087"
  - id: F004
    severity: concern
    category: testability
    summary: "Task 17 cannot be built as written: P456's later steps are unnamed and unclassified"
    location: "src/squadron/data/pipelines/P456.yaml:60"
  - id: F005
    severity: concern
    category: error-handling
    summary: "Task 1 falls back to `main` silently"
    location: "project-documents/user/tasks/438-tasks.pause-a-review-loop-on-a-parent-conflict.md"
  - id: F006
    severity: concern
    category: proportionality
    summary: "The task file is heavier than the slice needs"
    location: "project-documents/user/tasks/438-tasks.pause-a-review-loop-on-a-parent-conflict.md"
  - id: F007
    severity: note
    category: correctness
    summary: "Task 4 must sort the merge group, not iterate it"
    location: "src/squadron/recipes/dedupe.py:130"
  - id: F008
    severity: note
    category: testing
    summary: "Task 16's fake list omits the `checkpoint` action the design phase runs"
    location: "src/squadron/pipeline/steps/phase.py:303"
  - id: F009
    severity: note
    category: commit
    summary: "Task 19's commit prefix does not match a template edit"
    location: "project-documents/user/tasks/438-tasks.pause-a-review-loop-on-a-parent-conflict.md"
  - id: F010
    severity: note
    category: correctness
    summary: "Task 6's format line can make reviewers emit a placeholder tag"
    location: "src/squadron/data/templates/slice.yaml:68"
  - id: F011
    severity: note
    category: testing
    summary: "Test gates skip metrology and benchmark"
    location: "project-documents/user/tasks/438-tasks.pause-a-review-loop-on-a-parent-conflict.md"
  - id: F012
    severity: note
    category: docs
    summary: "The design cites a decision that does not exist"
    location: "project-documents/user/slices/438-slice.pause-a-review-loop-on-a-parent-conflict.md:66"
  - id: F013
    severity: note
    category: completeness
    summary: "The Amoeba report is deferred with no owner"
    location: "project-documents/user/slices/438-slice.pause-a-review-loop-on-a-parent-conflict.md:148"
  - id: F014
    severity: pass
    category: correctness
    summary: "Round numbering of a pause matches the run-outcome code"
    location: "src/squadron/pipeline/run_outcome.py:77"
  - id: F015
    severity: pass
    category: correctness
    summary: "The `latest_review` consolidation is behavior-equivalent, and no test names either copy"
    location: "src/squadron/pipeline/actions/dispatch.py:935"
  - id: F016
    severity: pass
    category: correctness
    summary: "The finding-field and frontmatter claims hold"
    location: "src/squadron/review/models.py:512"
---

# Review: tasks — slice 438

**Verdict:** CONCERNS
**Model:** claude-haiku-5-5

## Findings

### [CONCERN] A loop inside `each` loses its parent-conflict pause and leaks the ruling

`_execute_each_step` returns a new `StepResult` with only name, type, status, action results and batch report (executor.py:2311-2317). `_item_outcome` returns PAUSED for a paused item (executor.py:2401-2402), so the `each` step is PAUSED but carries no `parent_conflict`, `iteration` or `prior_rounds`. Consequences:
- The record's `checkpoint.parent_conflict` is false, so `paused_on_parent_conflict` (Task 10) is false. `--instructions` then goes to `OVERRIDE_INSTRUCTIONS` (Task 12), and the same check pauses again on resume.
- Resume restarts the inner loop at round 1, because `_resume_start_iteration` applies only to the step named by `start_from` (executor.py:1418-1419).
- Task 12 puts `PARENT_CONFLICT_RULING` into the outer `merged_params`. Each item copies that dict (executor.py:2268, `{**merged_params, as_name: item}`). Only the item's copy is popped at loop end. The top-level pop at executor.py:746-748 handles `RESUMED_FROM_HANDOFF` and `ACCEPT_DECISION` but not the new key, so later items and every later top-level step keep the ruling.

The Context Summary's "including a loop inside `each`" (task file line 42) is not true of the code. No shipped pipeline puts the key inside `each` (P4, P45 and P456 are top-level), but `on_parent_conflict` is a user-settable loop key. Either reject the key at load on a loop nested in `each` or `fan_out` (extend the walk Task 8 already adds), or propagate `parent_conflict` through `_execute_each_step` and pop the ruling at top level after the restarted step. Either way, add a test.

### [CONCERN] Task 13 does not say where the recipe path gets the ruling

Task 13 (task file line 208) says `_run_part` passes `ruling=settings.ruling` and that `RecipePart` gets `ruling`. The only `RecipePart(` construction is in `_run_recipe_part` (review.py:671-679), which `_run_part` reaches through review.py:573. So no step tells the implementer to pass the ruling there. `_PartSettings(` (review.py:352) also needs the value. If `RecipePart.ruling` has no default, that construction and the direct one at `tests/pipeline/actions/test_review_recipe.py:458` raise TypeError on every recipe review. Also, `_PartSettings` ends with the defaulted field `recipe_spent` (review.py:183). A new non-default `ruling` placed after it breaks the module at import. Name the call sites and give both new fields a `None` default.

### [CONCERN] Task 18 leaves the pause-kind table in PIPELINES.md stale

The "Recovering a batch" table maps each pause to its resume command. Its "Checkpoint, hand-off or interrupt" row says plain `sq run --resume <run_id>`, which is wrong for a parent-conflict pause that needs `--instructions` (the design says so). Task 18 (lines 250-254) covers the loop-key table, a new section and the line-426 sentence, but not this table. Its success check (line 258) would pass on the new section alone. Add a `checkpoint.kind: parent_conflict` row and narrow the checkpoint row.

### [CONCERN] Task 17 cannot be built as written: P456's later steps are unnamed and unclassified

Task 17 (lines 243-245) says "same fakes, plus whatever actions those pipelines' later steps run". P456's later steps are `summary` (60), `compact` (65), `summary: restore` (67), `branch: enter` (70), `implement` in phase 6 with a recipe code review (71-76), `dispatch close-out` (77), the `revise-code` loop (81-91), `devlog: auto` (92) and `branch: merge` (93). Several are step types with git side effects, not actions a fake can replace cleanly. The task does not say which steps run for real, which are faked, or how the throwaway repo gets the slice branch that `branch: enter` needs. A junior would have to design the fixture. List each later step as real or fake, or cut the definition after the first post-design step that records the context the test needs.

### [CONCERN] Task 1 falls back to `main` silently

Line 58 says to read `git.integration_branch` "(its value, or `main` when empty)". The general rules forbid silent fallback values and require failing explicitly. Have the step use the configured value and stop with an error when it is empty. The Context Summary already records the target as `main`.

### [CONCERN] The task file is heavier than the slice needs

Twenty tasks and sixteen commit markers for a slice with seven decisions and twelve Test Cases. Cut or merge:
- Task 4 into Task 5. Task 4 has no test or commit of its own; its only success line is `pyright`.
- Task 14 into Task 15. Task 15 already depends on it, and the strip is a one-line change with its own test.
- Tasks 16 and 17. Both extend `tests/pipeline/test_parent_conflict_e2e.py` and share fakes.
- Commit markers. Sixteen of twenty tasks carry one, which tracks tasks rather than working points. Keep markers at the working points (for example, after Tasks 3, 5, 8, 9, 11, 13, 15 and 18).
- Task 20's DEVLOG entry (line 282) traces to no success criterion. Keep it only if the project process requires it.

### [NOTE] Task 4 must sort the merge group, not iterate it

`merge_group` receives `group` in reply order from `parse_groups` (dedupe.py:80-112). Task 4 explains the label order (line 89) but does not say to sort. Sort by `(member.repeat, position in its run)`, which is `_rank` without the severity term (dedupe.py:115-120). The B2/A1 test in Task 5 catches a wrong order only if it builds the group in that order.

### [NOTE] Task 16's fake list omits the `checkpoint` action the design phase runs

Phase steps append a `checkpoint` action (phase.py:303-304) and a `commit` action (phase.py:312). Task 16 (lines 235-238) names fakes for `review`, `dispatch`, `cf-op` and `summary`, and says commit is real. State that `checkpoint` is real too (trigger `never`).

### [NOTE] Task 19's commit prefix does not match a template edit

Line 270 allows a template fix in Task 19, and line 277 commits everything under `test: record the slice 438 four-design tag check`. A template change under a `test:` message is not semantic. Commit the template fix separately as `feat:` or `fix:`.

### [NOTE] Task 6's format line can make reviewers emit a placeholder tag

Task 6 (line 103) adds `conflicts-with: <path>  (only for a contradiction of a named file)` to the fenced format, beside `location: <path:line | ...>`. A reviewer that copies the placeholder writes a value starting with `<`, which `location_path` rejects (review/parsers.py:262-279). Every such finding then logs a WARNING. Consider a format line that shows only `conflicts-with: <path>` and states the omission rule in prose.

### [NOTE] Test gates skip metrology and benchmark

The gates at line 71 (Task 2) and line 280 (Task 20) cover review, pipeline, recipes, cli and docs. `to_dict` and the frontmatter writer feed `metrology/review_ingest*.py`, which reads finding fields by key. I checked the metrology and benchmark tests that touch findings: they use key assertions and input fixtures, not whole-dict equality, so I expect no breakage. Adding `tests/metrology tests/benchmark` to Task 20's run is cheap insurance.

### [NOTE] The design cites a decision that does not exist

The Architecture table cites "(D8)" for the ruling in reviews. The design has no D8; the decision is D7. The Context Summary notes this (task file line 31), but the design itself is uncorrected.

### [NOTE] The Amoeba report is deferred with no owner

The design's Integration Points say to report the new kind with `report_release` after release. The Context Summary (task file line 33) defers it to release, and no task or checklist item tracks it. Amoeba parses unknown kinds, so nothing breaks. Add a line to Task 20 or the release checklist.

### [PASS] Round numbering of a pause matches the run-outcome code

`_reviews` numbers a record's rounds back from `iteration` (run_outcome.py:86-88), and `resume_iteration_for` reads the last record's iteration (state.py:752-766). For a pre-round pause, `prior_rounds` holds this invocation's rounds and `action_results` is empty. The arithmetic gives the paused review its real round, as Context Summary line 40 says. The top-of-iteration check position (executor.py:1893-1895) is also where the plan puts it.

### [PASS] The `latest_review` consolidation is behavior-equivalent, and no test names either copy

`DispatchAction._latest_review` (dispatch.py:935-941) walks `reversed(list(prior_outputs))` and reads values; `loop_resolve._latest_review` (loop_resolve.py:39-43) walks a sequence in reverse. Both pick the last REVIEW result, so `list(prior_outputs.values())` reproduces the old behavior. No file under `tests/` names either function, so Task 7's "no other test changed" holds.

### [PASS] The finding-field and frontmatter claims hold

`StructuredFinding` is built field by field in `structured_findings` (models.py:517-525), which is where Task 2 adds `conflicts_with=`. The action's finding dicts come from `sf.__dict__` (review.py:862), so the key reaches `_findings_block`. The frontmatter block (persistence.py:711-723) writes optional keys only when set, so untagged reviews stay byte-identical. The one whole-dict pin, `tests/pipeline/actions/test_review_action_single_file.py:120-132`, is covered by Task 2's rule for mechanical updates.

### Run Digest

- Response length: 25767 chars
- Response is newline-free: no
- Tool calls made: 116
- Tool calls failed: 1
- Stop reason: end_turn
- Output budget: backend default
- System prompt: preset+append
- Settings sources: none
- Reasoning characters: 0
- Effort: xhigh
- Turns: 117
- Tokens — prompt / cached / cache write / completion / reasoning: 9471468 / 9177000 / 294354 / 176311 / not computed
- Duration: 756.9 s
- Cost: $1.02 (provider)
- `## Summary` located: yes
- `## Findings` located: yes
- Finding-shaped matches — whole response: 16
- Finding-shaped matches — inside fences: 0
- Finding-shaped matches — in findings section: 16
- Finding-shaped matches — surviving validation: 16

## Resolution

- [CONCERN] Loop inside `each` loses its pause and leaks the ruling: decided. `on_parent_conflict` is now rejected at load on a loop inside an `each` or `fan_out` body, as well as on a sub-field loop (Context Summary, Loop key; Task 7 with tests). Removed "including a loop inside `each`" from the Pop point.
- [CONCERN] Task 13 does not say where the recipe path gets the ruling: changed. Task 12 names the `_PartSettings(...)` construction (`review.py:352`) and the `RecipePart(...)` construction in `_run_recipe_part` (`review.py:671`), and gives both new fields a `None` default after the existing defaulted fields.
- [CONCERN] PIPELINES.md pause-kind table left stale: changed. Task 15 adds a `checkpoint.kind: parent_conflict` row to the resume table near line 1087, narrows the checkpoint row, and checks for the row in its success line.
- [CONCERN] Task 17 cannot be built (P456 later steps): changed. The P45/P456 test is merged into the end-to-end task (Task 14). It lists each real and fake step, runs P45 whole, and cuts P456 after the `revise-tasks` loop. Implement and the later steps read the same `merged_params` as the tasks phase, so the cut definition covers them.
- [CONCERN] Task 1 falls back to `main` silently: rejected. Treating an empty `git.integration_branch` as `main` is the project's documented rule ("call its value (or `main` if empty) the target", CLAUDE.md Git Rules), not a silent fallback.
- [CONCERN] Task file heavier than needed: changed. Merged the old Task 4 into the dedupe test task, the strip into the pipelines task, and the two end-to-end tasks into one. The template task now shares the finding-field commit, and resume shares the ruling commit. That leaves 17 tasks and 12 commit markers. The DEVLOG entry stays; the project process requires one when the phase completes.
- [NOTE] Task 4 must sort the merge group: no change. The text already defines label order; a NOTE adds no material.
- [NOTE] Task 16 fake list omits `checkpoint`: done as part of the Task 17 concern. The end-to-end task's real/fake list now names the phase steps' `checkpoint` action as real (trigger `never`).
- [NOTE] Task 19 commit prefix for a template edit: no change; a NOTE adds no material.
- [NOTE] Task 6 placeholder tag in the format line: no change; a NOTE adds no material, and Task 16's four-design check catches placeholder tags.
- [NOTE] Test gates skip metrology and benchmark: no change. The finding says those tests don't compare whole dicts.
- [NOTE] Design cites D8: no change here. The fix belongs to the design document, which this revision does not edit. The task file already records it.
- [NOTE] Amoeba report deferred with no owner: no change. It is a release step, outside Phase 6; the Context Summary records it.
- [PASS] Round numbering matches run-outcome code: no change.
- [PASS] `latest_review` consolidation is behavior-equivalent: no change.
- [PASS] Finding-field and frontmatter claims hold: no change.
