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
reviewedSha: 8f977e6f338dcd29f493cc9889bb1f9b5ff4cffd
reviewedBlob: d330b0cdf7bf01556afc1caa8db7ffc7381a6614
reviewedBlobCurrent: false
revision_number: 1
toolsGiven: [read_file, list_files, grep]
toolCallsMade: 137
injected:
  - key: input
    path: "project-documents/user/tasks/438-tasks.pause-a-review-loop-on-a-parent-conflict.md"
    chars: 32467
    sha256: 10520d208d4b23a42a8bf997945d517eb76f26e6624072aa8f686d11b8803eab
    whole: true
  - key: against
    path: "project-documents/user/slices/438-slice.pause-a-review-loop-on-a-parent-conflict.md"
    chars: 15439
    sha256: fe11b0a6efd2782b72c67799ec57213b4ebe4377286f41f5ca000b2bcef6ede4
    whole: true
filesRead:
  - "src/squadron/review/models.py"
  - "src/squadron/review/parsers.py"
  - "src/squadron/review/persistence.py"
  - "src/squadron/pipeline/actions/review_outputs.py"
  - "src/squadron/pipeline/actions/dispatch.py"
  - "src/squadron/pipeline/executor.py"
  - "src/squadron/pipeline/state.py"
  - "src/squadron/pipeline/run_outcome.py"
  - "src/squadron/pipeline/control_params.py"
  - "src/squadron/cli/commands/run.py"
  - "src/squadron/data/pipelines/P4.yaml"
  - "src/squadron/pipeline/review_revise.py"
  - "src/squadron/pipeline/loop_config.py"
  - "src/squadron/pipeline/steps/loop.py"
  - "src/squadron/pipeline/loader.py"
  - "src/squadron/recipes/reviewer_options.py"
  - "src/squadron/pipeline/actions/review_recipe.py"
  - "src/squadron/pipeline/actions/review.py"
  - "src/squadron/review/review_client.py"
  - "src/squadron/recipes/dedupe.py"
  - "src/squadron/data/templates/slice.yaml"
  - "tests/recipes/test_identity_pins.py"
  - "docs/PIPELINES.md"
  - "docs/COMMANDS.md"
  - "src/squadron/cli/commands/review.py"
  - "src/squadron/data/recipes/haiku-xhigh-x2.yaml"
  - "src/squadron/recipes/recipe_merge.py"
  - "tests/pipeline/test_builtin_pipelines.py"
  - "tests/pipeline/test_review_revise_integration.py"
  - "tests/benchmark/recall/stage_support.py"
  - "tests/pipeline/test_summary_context.py"
searches:
  - "list_files src/squadron/pipeline/**/*.py in ."
  - "list_files data/**/*.yaml in ."
  - "list_files tests/**/test_*.py in ."
  - "list_files project-documents/user/{slices,architecture,reviews}/* in ."
  - "list_files **/P4*.yaml in ."
  - "list_files **/templates/slice.yaml in ."
  - "list_files project-documents/user/{slices/434,slices/432,slices/437,slices/951,architecture/420}* in ."
  - "list_files tests/{pipeline/test_review_revise_integration.py,pipeline/test_executor_loop_body.py,pipeline/test_resume_paused_loop_contract.py,pipeline/test_loop_validation.py,pipeline/test_loader.py,pipeline/test_builtin_pipelines.py,pipeline/test_review_revise.py,cli/test_review_revise.py,cli/commands/test_ru\u2026 in ."
  - "grep _CATEGORY_RE|_LOCATION_RE|_TAG_FUSION_RE|def location_path|def _extract_findings|def structured_findings|def to_dict|class ReviewFinding|class StructuredFinding|class ReviewResult in /Users/manta/source/repos/manta/squadron/src/squadron/review"
  - "grep def yaml_escape|location|sf\\.__dict__|__dict__ in /Users/manta/source/repos/manta/squadron/src/squadron/review/persistence.py"
  - "grep __dict__ in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/actions/review.py"
  - "grep class Severity|_LOCATION_PATH_RE =|_SEVERITY_MAP|UNVERIFIED_LOCATION = in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep review_input_files|\"review_file\"|review_file=|review_file\\\"\\] in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep class ActionType|_latest_review|def latest_review|feedback.*review|\"review\"\\s*:\\s*|REVIEW = \"review\" in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep _latest_review in /Users/manta/source/repos/manta/squadron/tests"
  - "grep def _findings_block|def _apply_override|def _resolve_prompt|_apply_override\\(|_findings_block\\(|OVERRIDE_INSTRUCTIONS in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/actions/dispatch.py"
  - "grep def _run_loop_rounds|def _execute_loop_body|def _loop_exhaust_result|def _paused_unfinished|def execute_pipeline|def _execute_loop_step|def _execute_step|RESUMED_FROM_HANDOFF|resume_iteration_for|restored_action_results|earlier_rounds|running_prior|start_iteration|accept_if|skip_if_met|class StepRes\u2026 in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline"
  - "grep class CheckpointState|class StepState|class RunState|def _append_step|def record_step_completed|def resume_iteration_for|def restored_action_results|def from_dict|def to_dict|def _checkpoint_from|checkpoint=|CheckpointState\\(|def load\\(|json\\.loads|asdict|\\*\\* in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/state.py"
  - "grep class CheckpointKind|def _checkpoint_kind|def checkpoint_document|_checkpoint_kind\\(|def _reviews|def _review_file|LOOP_EXHAUSTED|loop_exhausted|exhausted|iteration|prior_round|round in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/run_outcome.py"
  - "grep _checkpoint_kind|checkpoint_document|CheckpointKind\\. in /Users/manta/source/repos/manta/squadron"
  - "grep def _resume_params|def _display_recovery|--instructions|--decision|OVERRIDE_INSTRUCTIONS|paused_unfinished|_paused_unfinished|agent_question|ACCEPT_DECISION|def _resume|resume_from|RESERVED|reserved in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/run.py"
  - "grep params=|\\.params\\b|merged_params\\s*=|dict\\(params\\)|create_run|def create|implicit|_paused_unfinished\\(|paused_unfinished in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/executor.py"
  - "grep _paused_unfinished|implicit|def _resume_implicit|paused run|status == .*PAUSED|resume_from =|_resume_params\\(|params=resume_params|resume_params in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/run.py"
  - "grep params: dict|params=params|\\.params\\s*=|params=dict|def start_run|def begin|def create_run|def init_run|RunState\\( in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/state.py"
  - "grep StateManager\\(|\\.create\\(|start_run\\(|record_run_start|create_run\\(|state_mgr\\.(create|start|init) in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline"
  - "grep loop:|on_exhaust|- name:|^\\s+- (dispatch|review|summary|cf-op|gate|each|design|branch|commit|compact|devlog|loop|implement|resolve)|^\\s+- \\w+:|name: |steps:|max:|skip_if_met|commit_each_iteration in /Users/manta/source/repos/manta/squadron/src/squadron/data/pipelines/P45.yaml"
  - "grep loop:|on_exhaust|skip_if_met|commit_each_iteration|max:|each:|^\\s+- \\w+: in /Users/manta/source/repos/manta/squadron/src/squadron/data/pipelines/P456.yaml"
  - "grep def validate_pipeline|def _body_steps|def unknown_key_errors|_body_steps\\(|unknown_key_errors\\(|on_exhaust|sub.?field|subfield|loop in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/loader.py"
  - "grep \\\"loop\\\"|'loop'|LOOP_KEY|loop_raw|\\\"loop\\\" in|get\\(\\\"loop\\\"\\) in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep class _PartSettings|def _run_part|_PartSettings\\(|class RecipePart|def run_recipe_part|def reviewer_call_options|reviewer_call_options|run_review_with_profile\\(|def run_review_with_profile|def assemble_system_prompt|assemble_system_prompt\\(|GROUPS|\"model\":|_run_review_call|review_call in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "list_files src/squadron/review/*.py in ."
  - "grep RecipePart\\(|def _run_recipe_part|ruling in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/actions/review.py"
  - "grep class CallRecord|class ScriptedReviewCall|def __call__|kwargs|class ScriptedReview|def run_recipe|def scripted|rules_content|CallRecord\\( in /Users/manta/source/repos/manta/squadron/tests/recipes/support.py"
  - "grep rawCategory|raw_category|\"summary\"\\]|\\[\"findings\"\\]|get\\(\"findings\"\\)|extra\\s*=\\s*\"forbid\"|extra=\\\"forbid\\\"|ConfigDict\\(extra in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep location:|NO_INVENTED_GATES_CRITERION|template_hash|hash|sha256 in /Users/manta/source/repos/manta/squadron/src/squadron/data/templates/slice.yaml"
  - "grep NO_INVENTED_GATES_CRITERION\\s*=|NO_INVENTED_GATES_CRITERION in /Users/manta/source/repos/manta/squadron/src"
  - "list_files src/squadron/data/templates/*.yaml in ."
  - "grep template_hash|system_prompt ==|golden|snapshot|_PINNED|hash ==|\"slice\"\\)|load_builtin|get_template\\(\"slice\" in /Users/manta/source/repos/manta/squadron/tests/review"
  - "grep tests/test_stage_4|conflicts|on_exhaust|ExhaustBehavior\\b.*==|for .* in \\(|frozenset\\(\\{|== \\{\"max\"|_KNOWN_KEYS in /Users/manta/source/repos/manta/squadron/tests"
  - "grep slice|PIN|pin|[0-9a-f]{12,} in /Users/manta/source/repos/manta/squadron/tests/recipes/test_identity_pins.py"
  - "grep template_hash|identity_hash|slice\\.yaml|\"slice\" in /Users/manta/source/repos/manta/squadron/tests"
  - "grep def test_|PINS|REVIEW_TEMPLATE_HASH|template in /Users/manta/source/repos/manta/squadron/tests/recipes/test_identity_pins.py"
  - "grep to_action_result|def _to_action_result|findings=\\[|\"findings\":|findings= in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/actions"
  - "grep haiku-xhigh-x2 in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep def _tag_finding|dict\\(|\\*\\*finding|\\{\\*\\*|return \\{|return dict|FINDING_INPUT_FILE in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/actions/review_fold.py"
  - "grep integration_branch in /Users/manta/source/repos/manta/squadron/src"
  - "grep \"--cwd\"|\"--model\"|\"-v\"|def review_slice|@review_app.command\\(\"slice\"\\)|command\\(\\s*\"slice\" in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/review.py"
  - "grep on_exhaust|conflicts|parent_conflict|checkpoint|--instructions|Unreleased in /Users/manta/source/repos/manta/squadron/docs/PIPELINES.md"
  - "grep kind|loop_exhausted|agent_question|usage_limit|--instructions in /Users/manta/source/repos/manta/squadron/docs/COMMANDS.md"
  - "list_files {tests/docs,CHANGELOG.md,project-documents/user/reviews/{434,432,437,951}-review.slice.*} in ."
  - "list_files tests/docs/**/*.py in ."
  - "list_files CHANGELOG.md in ."
  - "list_files project-documents/user/reviews/{434,432,437,951}-review.slice.*.md in ."
  - "grep ^## |Unreleased in /Users/manta/source/repos/manta/squadron/CHANGELOG.md"
  - "grep merge_group in /Users/manta/source/repos/manta/squadron/tests"
  - "grep recipe|_MODEL_OPTION_HELP = in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/review.py"
  - "grep ^from|^import|^def |^class |^[A-Z_]+ =  in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/actions/__init__.py"
  - "grep merge_group\\(|def merge|representative\\( in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep ReviewFinding\\(|replace\\(|def _mark in /Users/manta/source/repos/manta/squadron/src/squadron/recipes"
  - "grep location:|rawCategory|location_verified|raw_category|category: in /Users/manta/source/repos/manta/squadron/docs"
  - "grep review_call=\\s*(async\\s+)?def|async def fake_\\w+\\(\\s*template|def _fake_review|review_call=lambda in /Users/manta/source/repos/manta/squadron/tests"
  - "grep structured_findings|\"findings\"|findings\\[|finding fields|severity.*summary in /Users/manta/source/repos/manta/squadron/docs"
  - "list_files {DEVLOG.md,project-documents/**/DEVLOG*} in ."
  - "grep (?i)cost.bound|cost cap|ground.truth|ground truth in /Users/manta/source/repos/manta/squadron/project-documents/user/architecture/420-arch.model-benchmark.md"
  - "grep strict|P4\\b|\"P45\"|P456|on_exhaust in /Users/manta/source/repos/manta/squadron/tests/pipeline/test_builtin_pipelines.py"
  - "grep PIPELINES\\.md|COMMANDS\\.md|CHANGELOG in /Users/manta/source/repos/manta/squadron/tests"
  - "grep dispatch|_action_registry|register_action|class .*Action|def _fake|prompt in /Users/manta/source/repos/manta/squadron/tests/pipeline/test_review_revise_integration.py"
  - "grep def first_unfinished_step_of|def _unfinished|PAUSED|status ==|ExecutionStatus\\. in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/state.py"
  - "grep ActionType\\.SUMMARY|\"summary\"|expand|def expand in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/steps/summary.py"
  - "grep async def \\w+\\(\\s*template[^)]*\\)\\s*->\\s*ReviewResult|async def \\w+\\(\\s*template: ReviewTemplate,\\s*inputs: dict\\[str, str\\],\\s*\\*,|review_call\\s*=\\s*\\w+ in /Users/manta/source/repos/manta/squadron/tests"
  - "grep structured_findings|to_dict\\(\\)|\\[\"findings\"\\]\\s*==|\"findings\": \\[|location_verified|\"raw_category\"|raw_category= in /Users/manta/source/repos/manta/squadron/tests"
  - "grep \"location_verified\"|\"raw_category\": |\"category\": .*\"summary\"|\\.keys\\(\\)\\s*==|asdict\\(|== \\{\\s*\"id\"|\"id\": \"F00 in /Users/manta/source/repos/manta/squadron/tests"
  - "grep findings\\s*==\\s*\\[|\\]\\s*==\\s*\\[\\{|== \\[\\{\"|findings\\[0\\]\\s*==\\s*\\{|d\\s*==\\s*\\{|to_dict\\(\\)\\s*== in /Users/manta/source/repos/manta/squadron/tests"
  - "grep ^ in /Users/manta/source/repos/manta/squadron/src/squadron/review/parsers.py"
  - "grep ^ in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/state.py"
  - "grep ^ in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/actions/review.py"
  - "grep ^ in /Users/manta/source/repos/manta/squadron/src/squadron/review/review_client.py"
  - "grep ^ in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/executor.py"
  - "grep ^ in /Users/manta/source/repos/manta/squadron/src/squadron/review/persistence.py"
sectionsInDocument: 20
sectionsCovered: 2
sectionsNotCovered:
  - "Task 1: Branch"
  - "Task 2: The finding field (D1)"
  - "Task 3: Finding field tests"
  - "Task 4: A merged finding's tag (D6)"
  - "Task 5: Dedupe tag tests"
  - "Task 6: Template text (D1, D2)"
  - "Task 7: Shared latest-review lookup (D4)"
  - "Task 8: The loop key and its load rules (D4)"
  - "Task 9: The check module (D4)"
  - "Task 10: The pause record (D5)"
  - "Task 11: The loop pauses (D4, D5)"
  - "Task 12: Resume (D5)"
  - "Task 13: The ruling reaches the loop's revise and reviews (D7)"
  - "Task 14: `sq review --max` never pauses on a conflict (D4)"
  - "Task 15: The pipelines and the end-to-end fixture"
  - "Task 16: Docs and CHANGELOG"
  - "Task 17: The four-design check (Integration Requirements)"
  - "Task 18: Final validation"
effort: xhigh
turns: 138
promptTokens: 12920159
cachedTokens: 12608872
cacheWriteTokens: 311147
completionTokens: 199376
durationSeconds: 861.3
costUsd: 1.260874
costBasis: provider
runId: run-20261130-p5-a2b4b4d8
squadronVersion: 0.24.41
findings:
  - id: F001
    severity: concern
    category: code-fit
    summary: "A pre-round parent-conflict pause records a null verdict"
    location: "src/squadron/pipeline/state.py:633"
  - id: F002
    severity: concern
    category: tests
    summary: "E2E and resume tests assert on a prompt the fake dispatch never builds"
    location: "project-documents/user/tasks/438-tasks.pause-a-review-loop-on-a-parent-conflict.md:230"
  - id: F003
    severity: concern
    category: tests
    summary: "The P4 e2e fixture omits the summary action"
    location: "project-documents/user/tasks/438-tasks.pause-a-review-loop-on-a-parent-conflict.md:228"
  - id: F004
    severity: concern
    category: proportionality
    summary: "Task 15 bundles four fixtures and should be split"
    location: "project-documents/user/tasks/438-tasks.pause-a-review-loop-on-a-parent-conflict.md:225-236"
  - id: F005
    severity: concern
    category: process
    summary: "Task 17 deletes the review files its recorded results cite"
    location: "project-documents/user/tasks/438-tasks.pause-a-review-loop-on-a-parent-conflict.md:261"
  - id: F006
    severity: note
    category: step-detail
    summary: "Task 13 does not say the two constructors pass the ruling"
    location: "project-documents/user/tasks/438-tasks.pause-a-review-loop-on-a-parent-conflict.md:207"
  - id: F007
    severity: note
    category: proportionality
    summary: "Task 12 is large and could split along the executor/CLI line"
    location: "project-documents/user/tasks/438-tasks.pause-a-review-loop-on-a-parent-conflict.md:177-200"
  - id: F008
    severity: note
    category: proportionality
    summary: "Task 4 is too granular to stand alone"
    location: "project-documents/user/tasks/438-tasks.pause-a-review-loop-on-a-parent-conflict.md:88-90"
  - id: F009
    severity: note
    category: process
    summary: "Task 1 writes `main` as the fallback for an empty config"
    location: "project-documents/user/tasks/438-tasks.pause-a-review-loop-on-a-parent-conflict.md:58"
  - id: F010
    severity: note
    category: code-structure
    summary: "The large-files note leaves out other files the plan grows"
    location: "project-documents/user/tasks/438-tasks.pause-a-review-loop-on-a-parent-conflict.md:52"
  - id: F011
    severity: note
    category: clarity
    summary: "\"The accept-decision and skip_if_met returns stay ahead of the check\" is ambiguous at exhaustion"
    location: "project-documents/user/tasks/438-tasks.pause-a-review-loop-on-a-parent-conflict.md:165"
  - id: F012
    severity: note
    category: tests
    summary: "The e2e fixture must not copy the composed-definition model"
    location: "tests/pipeline/test_review_revise_integration.py:59"
  - id: F013
    severity: note
    category: edge-case
    summary: "A loop inside `each` or `fan_out` would resume without its ruling"
    location: "src/squadron/pipeline/executor.py:713"
  - id: F014
    severity: note
    category: process
    summary: "Task 17's rerun loop has no bound"
    location: "project-documents/user/tasks/438-tasks.pause-a-review-loop-on-a-parent-conflict.md:259"
  - id: F015
    severity: note
    category: edge-case
    summary: "Fusion splitting applies to every review, not only slice reviews"
    location: "src/squadron/review/parsers.py:559"
  - id: F016
    severity: pass
    category: verification
    summary: "Code references and current behavior match the plan"
    location: "project-documents/user/tasks/438-tasks.pause-a-review-loop-on-a-parent-conflict.md:31"
---

# Review: tasks — slice 438

**Verdict:** CONCERNS
**Model:** claude-haiku-5-5

## Findings

### [CONCERN] A pre-round parent-conflict pause records a null verdict

Task 10 (line 149) makes `_append_step` copy only the three new fields. The checkpoint's `verdict` is hoisted from `step_result.action_results` (state.py:583-588), which is empty for a pause before round N (Context line 40). `checkpoint_document` reports `recorded.verdict` (run_outcome.py:137). So `checkpoint.verdict` is `null` on every pre-round pause, although `docs/COMMANDS.md:685` defines `verdict` as "last review" and the paused review has one. Exhaustion pauses carry their final round and are not affected. Fix: have Task 10 set the record's verdict from the paused review, or change the docs.

### [CONCERN] E2E and resume tests assert on a prompt the fake dispatch never builds

Task 15 (line 230) says "the dispatch fake sees the ruling block in its prompt". The design makes dispatch a fake (Context line 50), and the fixture it names, `tests/pipeline/test_review_revise_integration.py:78-80`, registers `"dispatch": _action(revise)`. That fake never runs `DispatchAction._resolve_prompt`, where Task 13 adds `_apply_ruling` (dispatch.py:931). Task 12 (line 188, "the resumed revise's prompt lists the findings") and Task 15 (line 232, "the ruling is in the design loop's revise") have the same problem. Fix: assert on `context.params[PARENT_CONFLICT_RULING]` and on the latest review in `context.prior_outputs` inside the fakes, and keep prompt assertions in Task 13's unit tests against `DispatchAction`.

### [CONCERN] The P4 e2e fixture omits the summary action

Task 15 (line 228) lists fake "review, dispatch and cf-op actions" for the P4 run. P4 ends with a `summary` step (`src/squadron/data/pipelines/P4.yaml:34-37`), which expands to a `summary` action (`src/squadron/pipeline/steps/summary.py:100`). Left unfaked, it calls a model in a test, which the design rules out (Context line 50). Add `summary` to the fake list for P4, P45 and P456.

### [CONCERN] Task 15 bundles four fixtures and should be split

Task 15 covers the YAML for three pipelines, the builtin test, a P4 e2e, a P45/P456 e2e, and a `sq review --max` CLI test. The P45/P456 fixture is the heavy part. P45 runs the tasks phase and its loop (`P45.yaml:36-54`). P456 also runs `branch enter`, `implement`, `devlog` and `branch merge` (`P456.yaml:70-93`). Every one of those would need a fake, and the task names none of them. Split it: keep the YAML, builtin test and P4 e2e together; make the P45/P456 e2e its own task with its fake list spelled out; move the `--max` CLI check into Task 14, which already owns the `--max` strip.

### [CONCERN] Task 17 deletes the review files its recorded results cite

Line 256 runs `sq review slice ... --cwd <worktree>`, so each review file is written into its worktree. Line 261 then runs `git worktree remove --force`, which deletes those untracked files. Line 262 still requires the design to record "the review file" and to show that every tag on 437 and 951 is right, and nothing can be rechecked after removal. Copy each review file to a distinct evidence path before removal, and include it in the commit at line 266. Do not write to the existing `reviews/<n>-review.slice.*` names: those hold the first reviews, and writing there would archive them.

### [NOTE] Task 13 does not say the two constructors pass the ruling

`_PartSettings` is built at `pipeline/actions/review.py:352`, and `RecipePart` at `review.py:671`. Line 207 adds `ruling` to both types but does not say the constructors pass it (`ruling=settings.ruling`). If the field defaults to None, the recipe path drops the ruling silently. The recipe test on line 213 would catch that, so this is a NOTE.

### [NOTE] Task 12 is large and could split along the executor/CLI line

Six code edits across `executor.py` and `cli/commands/run.py`, plus ten test bullets. Splitting into "executor resume" and "CLI routing and display" would let each commit be tested alone. Not blocking.

### [NOTE] Task 4 is too granular to stand alone

One `replace(...)` argument, a `pyright` check, and no test until Task 5. Fold it into Task 5, which already shares its commit.

### [NOTE] Task 1 writes `main` as the fallback for an empty config

"or `main` when empty" is a hard-coded default in the plan, and the general rules forbid silent fallbacks. It works today, because the config is empty. Make the step fail with an error on an empty value, or state the fallback as a deliberate choice.

### [NOTE] The large-files note leaves out other files the plan grows

Line 52 names four files. The plan also adds code to `review/persistence.py` (1212 lines, Task 2), `review/parsers.py` (1109, Task 2), `pipeline/actions/review.py` (924, Task 13), `review/review_client.py` (905, Task 13), `pipeline/state.py` (867, Task 10) and `pipeline/steps/loop.py` (about 545, Task 8). Either name them, or state the "only call sites and short helpers" rule as general.

### [NOTE] "The accept-decision and skip_if_met returns stay ahead of the check" is ambiguous at exhaustion

Read literally, "accept-decision" could include `accept_if`, which the Context places after the exhaustion check (line 43). The sentence means the `--decision accept` return and the `skip_if_met` return at loop start (`executor.py:1884-1891`). Say so, so nobody moves the exhaustion check after `accept_if`.

### [NOTE] The e2e fixture must not copy the composed-definition model

That model builds its loop with `build_review_revise_definition`, which strips `on_parent_conflict` (Task 14). Copying it verbatim gives a run that never pauses, with no error. Task 15 says "real P4", so state that the fixture loads `load_pipeline("P4")` directly.

### [NOTE] A loop inside `each` or `fan_out` would resume without its ruling

The resume `setdefault` and the ruling apply only to the top-level `start_from` step. Task 8 does not reject `on_parent_conflict` inside an `each` or `fan_out` body. No shipped pipeline does this. Either reject it in Task 8, or note the limit in the docs.

### [NOTE] Task 17's rerun loop has no bound

"Fix the template text ... and rerun all four reviews" repeats until the tags come out right, with no cap. Spend is pre-authorized, but cap it (for example, one template revision, then `BLOCKED:`) so the check cannot loop.

### [NOTE] Fusion splitting applies to every review, not only slice reviews

Adding `conflicts-with:` to `_TAG_FUSION_RE` changes the text of all reviews. A prose sentence with "conflicts-with:" in mid-line would gain a line break. The same risk already exists for `location:`. Add one prose case to Task 3's tests.

### [PASS] Code references and current behavior match the plan

Confirmed: `location_path` (parsers.py:262), the tag regex block (parsers.py:116-117, 559), the frontmatter findings block and `yaml_escape` (persistence.py:194, 711-723), `_latest_review` in dispatch.py:935 and loop_resolve.py:39, `sf.__dict__` at review.py:862, `_checkpoint_kind` with one caller (run_outcome.py:129), `CheckpointState` as a pydantic model so new optional fields load, `RESERVED_PARAMS` as a dict, `_resume_params(state, definition, resume_from, decision, instructions)` (run.py:306), the `--instructions` help (run.py:1255), docs lines PIPELINES.md:384 and :426 and COMMANDS.md:685, the CHANGELOG Unreleased heading (line 16), and DEVLOG.md. Also confirmed: `first_unfinished_step_of` counts PAUSED steps as unfinished (state.py:62-73), so `--resume` lands on the loop. `haiku-xhigh-x2` is `repeat: 2` with `dedupe: haiku`, so P4's first review does go through `merge_group`. `reviewer_call_options` copies every key, and the recipe fakes take `**kwargs`. The `test_builtin_pipelines.py` drift test covers only the `enter`-to-`merge` span, so the design loops it does not touch.

### Run Digest

- Response length: 30856 chars
- Response is newline-free: no
- Tool calls made: 137
- Tool calls failed: 1
- Stop reason: end_turn
- Output budget: backend default
- System prompt: preset+append
- Settings sources: none
- Reasoning characters: 0
- Effort: xhigh
- Turns: 138
- Tokens — prompt / cached / cache write / completion / reasoning: 12920159 / 12608872 / 311147 / 199376 / not computed
- Duration: 861.3 s
- Cost: $1.26 (provider)
- `## Summary` located: yes
- `## Findings` located: yes
- Finding-shaped matches — whole response: 16
- Finding-shaped matches — inside fences: 0
- Finding-shaped matches — in findings section: 16
- Finding-shaped matches — surviving validation: 16
