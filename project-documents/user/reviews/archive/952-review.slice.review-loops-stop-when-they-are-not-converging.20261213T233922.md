---
docType: review
layer: project
reviewType: slice
slice: review-loops-stop-when-they-are-not-converging
projectRules: [general.md]
project: squadron
verdict: FAIL
verdictSource: derived
sourceDocument: project-documents/user/slices/952-slice.review-loops-stop-when-they-are-not-converging.md
aiModel: haiku-xhigh-x2
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20261213
dateUpdated: 20261213
reviewedSha: 8958038c378164b1acbcc6979325a9c6e66d3cf9
reviewedBlob: 2c2a8c3441007813658a1c8f130ac6e1a307f021
reviewedBlobCurrent: false
parentBlob: 6ccdf450a407990d31fc877bffcf00f8638dadbd
parentBlobCurrent: true
injected:
  - key: input
    path: "project-documents/user/slices/952-slice.review-loops-stop-when-they-are-not-converging.md"
    chars: 21908
    sha256: 7e3ca6ead3d4a34e89c77dce8411db31f3a453fccda3f921d0f18c6d3486c20b
    whole: true
  - key: against
    path: "project-documents/user/architecture/900-arch.maintenance-and-refactoring.md"
    chars: 2090
    sha256: c5b8ecf451d99b9ec36789cc49909c7e9bfc246f12e1d7b97ba9a3d605d2609c
    whole: true
filesRead:
  - "project-documents/user/architecture/900-slices.maintenance-and-refactoring.md"
  - "src/squadron/pipeline/loop_config.py"
  - "src/squadron/pipeline/parent_conflict.py"
  - "src/squadron/pipeline/actions/review_outputs.py"
  - "src/squadron/pipeline/state.py"
  - "src/squadron/pipeline/executor.py"
  - "src/squadron/pipeline/run_outcome.py"
  - "src/squadron/pipeline/loader.py"
  - "src/squadron/pipeline/review_revise.py"
  - "src/squadron/data/pipelines/P4.yaml"
  - "src/squadron/cli/commands/review_revise.py"
  - "src/squadron/cli/commands/run.py"
  - "src/squadron/replay/judge.py"
  - "src/squadron/benchmark/replay_outcome.py"
  - "src/squadron/config/keys.py"
  - "docs/COMMANDS.md"
  - "src/squadron/pipeline/steps/loop.py"
  - "src/squadron/pipeline/models.py"
  - "src/squadron/data/pipelines/findings-addressed-cycle.yaml"
  - "src/squadron/documents/frontmatter.py"
  - "docs/PIPELINES.md"
  - "src/squadron/review/persistence.py"
  - "src/squadron/config/manager.py"
  - "src/squadron/review/models.py"
  - "src/squadron/pipeline/actions/review.py"
  - "tests/pipeline/test_builtin_pipelines.py"
  - "CHANGELOG.md"
searches:
  - "grep def strip_frontmatter|def latest_review|def review_input_files|def review_file\\b|PARENT_CONFLICT_KEY|def parent_conflict_key_errors|class LoopCondition|def met_by_verdict|class CheckpointKind|def checkpoint_document|def _checkpoint_kind|def _run_loop_rounds|def _confirm_new_run_over_conflict|class C\u2026 in ."
  - "list_files **/{convergence,parent_conflict,loop_config,review_outputs,judge,frontmatter,run_outcome,state,executor,loader,loop,persistence,keys,manager,run}.py in ."
  - "list_files **/{P4,P45,P456}.yaml in ."
  - "list_files project-documents/user/slices/*{438,915,952,900}* in ."
  - "grep def strip_frontmatter|def latest_review|def review_input_files|def review_file\\b|def parent_conflict_key_errors|def met_by_verdict|def _checkpoint_kind|def checkpoint_document|def _run_loop_rounds|def _confirm_new_run_over_conflict|def _parent_conflict_result|PARENT_CONFLICT_KEY\\s*=|class Checkpoint\u2026 in src/squadron"
  - "grep 952|438|915|review-loops|not.converging|on_not_converging|document_max_lines in project-documents/user/slices"
  - "grep 952|review-loops|not.converging|document_max_lines|convergence in project-documents/user/architecture"
  - "grep ^.*(952|915|438|review loop|review-loop).*$ in project-documents/user/architecture/900-slices.maintenance-and-refactoring.md"
  - "grep def _seed_resume_outputs|start_iteration=|start_iteration =|prior_round_results|def _loop_accept_decision_result|def _loop_skip_result|def _loop_failure_status|def _degenerate_start_iteration_result|commit_each_iteration in src/squadron/pipeline"
  - "grep def _resume_start_iteration|def _resume_start in src/squadron/pipeline"
  - "grep PARENT_CONFLICT|parent_conflict|PARENT_CONFLICT_RULING|_confirm_new_run_over_conflict|paused_on_parent_conflict|ON_PARENT_CONFLICT in src/squadron"
  - "grep build_review_revise_definition|def prior_output_key|REVIEW_REVISE|review_revise in src"
  - "grep build_review_revise_definition|PARENT_CONFLICT_KEY|on_parent_conflict in tests"
  - "grep on_parent_conflict|PARENT_CONFLICT|parent_conflict|on_exhaust|CheckpointKind|checkpoint_kind in tests/pipeline/test_review_revise.py"
  - "grep on_parent_conflict|PARENT_CONFLICT|parent_conflict|CheckpointKind|checkpoint_kind|PARENT in tests"
  - "grep CheckpointKind|checkpoint_kind|PARENT_CONFLICT|parent_conflict|_confirm_new_run_over_conflict|loop_exhausted|LOOP_EXHAUSTED in benchmark"
  - "grep _confirm_new_run_over_conflict|paused_on_parent_conflict in tests"
  - "grep def strip_frontmatter|^def |^import|^from in src/squadron/documents/frontmatter.py"
  - "grep strip_frontmatter in ."
  - "list_files **/{replay_outcome,monitor,COMMANDS,PIPELINES,CHANGELOG}* in ."
  - "list_files commands/agents/sq-monitor/SKILL.md in ."
  - "grep CheckpointKind|checkpoint_kind|kind|PARENT|parent_conflict|LOOP_EXHAUSTED|loop_exhausted in src/squadron/benchmark/replay_outcome.py"
  - "grep ^#|exit 3|exit code 3|review_file|hold|parent|loop_exhausted|kind in commands/sq/monitor.md"
  - "grep ^#|exit 3|exit code 3|review_file|hold list|parent_conflict|loop_exhausted|kind in commands/agents/sq-monitor/SKILL.md"
  - "grep \\\"P4\\\"|'P4'|P4\\.yaml|load_pipeline\\(|pipeline=|PIPELINE|\\\"P4[0-9]*\\\"|replay- in src/squadron"
  - "grep TestPausesByCheckpointKind in tests/benchmark/test_replay_one.py"
  - "grep pipeline\\.|PIPELINE|class .*Key|def |default in src/squadron/config/keys.py"
  - "grep pipeline\\.|def get_|def set_|def _validate|None|positive|int\\( in src/squadron/config/manager.py"
  - "grep context_rotate_tokens|CONTEXT_WARN_SHARE_KEY|max_cost_usd|COST_CAP_KEY in ."
  - "grep loop_exhausted|awaits_human|parent_conflict|checkpoint\\.kind|\"kind\"|kind in docs/COMMANDS.md"
  - "grep checkpoint_document\\(|checkpoint_kind\\(|run_outcome\\( in src/squadron"
  - "grep len\\(|pipeline\\.|KEYS|ConfigKey|all_keys|sorted\\( in tests/config/test_keys.py"
  - "grep ANSWERED_CHECKPOINTS in src/squadron"
  - "grep checkpoint|paused|exit code 3|exit 3 in docs/COMMANDS.md"
  - "grep decision|DECISION|ACCEPT in src/squadron/cli/commands/run.py"
  - "grep class Severity|class Verdict|UNKNOWN\\s*=|FAIL\\s*=|CONCERN\\s*=|NOTE\\s*=|PASS\\s*=|class StructuredFinding|\"severity\"|severity\\s*:\\s*str in src/squadron/review"
  - "grep loop_commits\\s*=|def _execute_loop_body|def _attach|claim_actions\\(|collapse in src/squadron/pipeline/executor.py"
  - "grep until|accept_if|on_parent_conflict|findings.addressed|judge|max-revisions|max: in src/squadron/data/pipelines"
  - "grep def _resolve_resume_iteration|def _resume_iteration in src/squadron/cli/commands/run.py"
  - "grep F401|\\[tool\\.ruff|select\\s*=|ignore\\s*=|per-file|reportUnusedImport|typeCheckingMode|__all__ in pyproject.toml"
  - "grep def resume_iteration_for in src/squadron/pipeline/state.py"
  - "grep __all__|strip_frontmatter|_FRONTMATTER_DELIMITER in src/squadron/replay/judge.py"
  - "grep known_keys|_KNOWN_KEYS|accepts \\[|sorted\\(.*known|CheckpointKind\\)|list\\(CheckpointKind|for kind in CheckpointKind|len\\(list\\(CheckpointKind|set\\(CheckpointKind|StepTypeName\\.LOOP\\)\\.known in tests"
  - "grep test_the_composed_loop_never_pauses_on_a_parent_conflict|def _loop\\(|def _shipped in tests/pipeline/test_review_revise.py"
  - "grep loop_exhausted|parent_conflict|\"paused on|kind == |kind is  in ."
  - "grep parent_conflict|parent-conflict|loop_exhausted|exhausted in docs/PIPELINES.md"
  - "grep findings in src/squadron/review/persistence.py"
  - "grep findings\\s*:|exhausted\\s*:|class ActionResult|class StepState in src/squadron/pipeline"
  - "grep findings=|structured_findings|\"findings\" in src/squadron/pipeline/actions/review.py"
  - "grep ^interfaces:|^dependencies:|^- [0-9]{3}- in project-documents/user/slices"
  - "grep def outcome_of|PAUSED|paused|exit_code in src/squadron/pipeline/review_revise_outcome.py"
  - "grep def outcome_of in src"
  - "grep def record_decision_accept|latest_review\\(|def _accept_target in src/squadron"
  - "grep CheckpointKind|parent_conflict_key_errors|_confirm_new_run_over_conflict|strip_frontmatter|_run_loop_rounds|_seed_resume_outputs|on_parent_conflict|commit_each_iteration|review_input_files|latest_review|_checkpoint_kind in ."
  - "list_files project-documents/user/architecture/900-slices*.md in ."
  - "list_files **/{monitor.md,SKILL.md,P4.yaml,P45.yaml,P456.yaml,PIPELINES.md,COMMANDS.md,CHANGELOG.md} in ."
  - "list_files **/pipeline/{convergence,parent_conflict,executor,state,run_outcome,loop_config,loader}.py in ."
  - "grep 952|915|438|not.converg|converg in project-documents/user/architecture/900-slices.maintenance-and-refactoring.md"
  - "grep def _run_loop_rounds|def _parent_conflict_result|def _seed_resume_outputs|start_iteration|commit_each_iteration|prior_outputs|check_parent_conflict|class StepResult|pause|max_revisions|max-revisions in src/squadron/pipeline/executor.py"
  - "grep not.converg|review-loops|952|on_not_converging|document_max_lines in project-documents"
  - "grep def restored_action_results|class CheckpointState|def parent_conflict|def paused_on_parent_conflict|def reason|question|review_file|resume_round|exhausted|class StepState|iteration|def checkpoint_kind|def _checkpoint_kind|parent_conflict in src/squadron/pipeline/state.py"
  - "grep class CheckpointKind|PARENT_CONFLICT|LOOP_EXHAUSTED|REVIEW_FILE|def checkpoint_document|def checkpoint_kind|parent_conflict|convergence|question|review_file|resume_round|round in src/squadron/pipeline/run_outcome.py"
  - "grep PARENT_CONFLICT|ParentConflict|parent_conflict|class LoopConfig|class LoopCondition|def met_by_verdict|accept_if|max_revisions|max-revisions|commit_each_iteration|on_exhaust|skip_if_met|def parse_loop_config|REVIEW_THRESHOLD|until in src/squadron/pipeline/loop_config.py"
  - "grep parent_conflict|ParentConflict|PARENT_CONFLICT|top.level|def _loop|on_exhaust|until in src/squadron/pipeline/loader.py"
  - "grep ^\\s*- name:|loop:|until:|accept_if|max:|on_exhaust|on_parent_conflict|commit_each_iteration|type: loop|^\\s{4}(steps|max|until|on_exhaust):|max-revisions|review-model|design in src/squadron/data/pipelines/P45.yaml"
  - "grep ^\\s*- name:|loop:|until:|accept_if|max:|on_exhaust|on_parent_conflict|commit_each_iteration|max-revisions in src/squadron/data/pipelines/P456.yaml"
  - "grep ^def |^class |REVIEW_FILES|REVIEW_FILE\\b|input_files|findings in src/squadron/pipeline/actions/review_outputs.py"
  - "grep class Severity|class Verdict|FAIL|CONCERN|NOTE|PASS|UNKNOWN|class StructuredFinding|severity in src/squadron/review/models.py"
  - "grep strip_frontmatter in src"
  - "grep findings in src/squadron/pipeline/actions/review_outputs.py"
  - "grep severity|\\.lower\\(\\)|\\.upper\\(\\)|findings=|findings:|\"findings\" in src/squadron/pipeline/actions/review.py"
  - "grep severity|findings in src/squadron/review/persistence.py"
  - "list_files src/squadron/documents/**/*.py in ."
  - "grep ^def |^class |^[A-Z_]+ =  in src/squadron/documents/frontmatter.py"
  - "grep strip_frontmatter|test_judge|from squadron.replay.judge import|replay\\.judge in tests"
  - "grep pipeline\\.|class |def |default|positive|int\\b|_KEY|KEYS|Key\\(|validator|validate in src/squadron/config/keys.py"
  - "grep def |default|positive|None|int\\(|validate|pipeline in src/squadron/config/manager.py"
  - "grep _confirm_new_run_over_conflict|parent_conflict|paused_on_parent|review_file|checkpoint|decision|instructions|--resume|def _implicit|implicit|def run_command|resume in src/squadron/cli/commands/run.py"
  - "grep CONFIG_KEYS|document_max_lines|COST_CAP_KEY in tests"
  - "grep set\\(.*checkpoint|checkpoint.*keys|\\.keys\\(\\)|CheckpointKind|len\\(CheckpointKind|list\\(CheckpointKind|== \\{\\s*$|\"parent_conflict\"|PARENT_CONFLICT|_confirm_new_run_over_conflict|_print_parent_conflict|Resume with: \\[|\"resets_at\"|\"question\" in tests"
  - "grep on_exhaust|skip_if_met|commit_each_iteration|KNOWN_KEYS|known_keys|ALLOWED_KEYS|allowed_keys in src/squadron"
  - "grep PARENT_CONFLICT|parent_conflict|on_parent|def |import in src/squadron/pipeline/review_revise.py"
  - "grep review_revise|build_review_revise_definition in src"
  - "grep known_keys|PARENT_CONFLICT|parent_conflict|on_parent|def _validate|LOOP_KEYS|_LOOP_KEYS|frozenset|errors\\.|_key_errors in src/squadron/pipeline/steps/loop.py"
  - "grep CheckpointKind|checkpoint_document|checkpoint_kind|LOOP_EXHAUSTED|\"loop_exhausted\"|loop_exhausted in src"
  - "grep loop_exhausted|parent_conflict|review_file|exit 3|Exit 3|exit code 3|Step 4|Step 5|Step 7|Step 2|hold list|plain|--resume|kind in commands/sq/monitor.md"
  - "grep loop_exhausted|parent_conflict|review_file|exit 3|Exit 3|exit code 3|hold list|plain|--resume|kind|^##+  in commands/agents/sq-monitor/SKILL.md"
  - "grep def |resolve|accept|\"\"\" in src/squadron/pipeline/loop_resolve.py"
  - "grep \\\"input\\\"\\s*[:\\]]|inputs\\[\\\"input\\\"\\]|inputs\\[\\\"against\\\"\\]|def _resolve_inputs|def resolve_review_inputs|slice_info|INPUT_FILES|input_files\\s*=|def _inputs|relative_to|resolve\\(\\) in src/squadron/pipeline/actions/review.py"
  - "grep def build_review_inputs|def review_inputs|def _review_inputs|\"input\"\\]?\\s*=|inputs\\[\\\"input\\\"\\] =|\\\"input\\\": in src/squadron/pipeline"
  - "grep def _resolve_slice_inputs|slice_index|params\\.get\\(|params\\[|cf_client\\.|resolve_slice_info\\(|slice_path|design_path|def resolve_slice_info in src/squadron/pipeline/actions/review.py"
  - "grep review|artifact|\"input\"|input_file|slice in src/squadron/pipeline/actions/dispatch.py"
  - "grep \"input\"|artifact|\"slice\"|REVIEW|review in src/squadron/pipeline/steps/dispatch.py"
  - "grep \"slice\"|SLICE_PARAM|slice:|setdefault|review in src/squadron/pipeline/steps/phase.py"
  - "grep known_keys|_KNOWN_KEYS|\\[\"checkpoint\"\\] ==|checkpoint\"\\]\\s*==|\"checkpoint\": \\{|def test_.*keys|CONFIG_KEYS|COMMANDS\\.md|PIPELINES\\.md|_confirm_new_run_over_conflict|Start a new run|Resume with in tests"
  - "grep parent_conflict|loop_exhausted|checkpoint|on_exhaust in docs/COMMANDS.md"
  - "grep \\.parent_conflict\\b|paused_on_parent_conflict|ParentConflictPause|parent_conflict=|_parent_conflict\\(|parent conflict|PARENT_CONFLICT in src/squadron"
  - "grep \\\"P4\\\"|'P4'|P4\\.yaml|load_pipeline\\(|\\\"P45\\\"|P456|REPLAY_PIPELINE|replay.*pipeline in src/squadron/benchmark"
  - "grep accepts \\[|accepts \\{|_confirm_new_run|Start a new run|on_parent_conflict|PARENT_CONFLICT_KEY|parent_conflict_key_errors|needs a top-level in tests"
  - "grep \\.lower\\(\\)|severity.*==|severity ==|\"severity\"|Severity\\. in src/squadron/pipeline"
  - "grep run_id|StateManager|run_pipeline|state|resume in src/squadron/cli/commands/review_revise.py"
  - "grep ^\\s*(\\S+ *)?\\|?.*(Step 5|hold list|Step 6|hold) in commands/sq/monitor.md"
  - "grep . in src/squadron/pipeline/executor.py"
  - "grep . in src/squadron/pipeline/state.py"
  - "grep . in src/squadron/cli/commands/run.py"
turns: 174
promptTokens: 10876701
cachedTokens: 10367064
cacheWriteTokens: 509487
completionTokens: 320029
durationSeconds: 1407.8
costUsd: 1.504822
runId: run-20261213-p4-00f4acb5
squadronVersion: 0.25.11
findings:
  - id: F001
    severity: fail
    category: correctness
    summary: "`sq review --max` inherits the new pause, and nothing removes it"
    location: "src/squadron/pipeline/review_revise.py:49-50"
  - id: F002
    severity: concern
    category: under-specification
    summary: "Run-level predicates still test only `parent_conflict`"
    location: "project-documents/user/slices/952-slice.review-loops-stop-when-they-are-not-converging.md:202"
  - id: F003
    severity: concern
    category: integration
    summary: "Value promises Amoeba behavior the design leaves unverified"
    location: "project-documents/user/slices/952-slice.review-loops-stop-when-they-are-not-converging.md:40"
  - id: F004
    severity: concern
    category: proportionality
    summary: "Overweight for a maintenance slice"
    location: "project-documents/user/slices/952-slice.review-loops-stop-when-they-are-not-converging.md"
    conflictsWith: "project-documents/user/architecture/900-arch.maintenance-and-refactoring.md"
  - id: F005
    severity: concern
    category: integration
    summary: "The replay outcome does need a change; the design says it doesn't"
    location: "src/squadron/replay/runner.py:54"
  - id: F006
    severity: concern
    category: correctness
    summary: "Convergence history loses earlier rounds after a second resume"
    location: "src/squadron/pipeline/executor.py:951-957"
  - id: F007
    severity: concern
    category: correctness
    summary: "`/sq:monitor` can accept a FAIL document after unreviewed edits"
    location: "project-documents/user/slices/952-slice.review-loops-stop-when-they-are-not-converging.md:238"
  - id: F008
    severity: concern
    category: correctness
    summary: "Moving `strip_frontmatter` breaks `ruff check` as written"
    location: "project-documents/user/slices/952-slice.review-loops-stop-when-they-are-not-converging.md:90"
  - id: F009
    severity: concern
    category: docs
    summary: "The recovery table would send this pause to a plain resume"
    location: "project-documents/user/slices/952-slice.review-loops-stop-when-they-are-not-converging.md:279-281"
  - id: F010
    severity: fail
    category: correctness
    summary: "Severity comparisons never match: finding dicts carry lowercase severity, so the check counts zero"
    location: "src/squadron/review/models.py:530"
  - id: F011
    severity: concern
    category: correctness
    summary: "`--decision accept` skips the loop's `resolve` step; D6 says it runs"
    location: "src/squadron/pipeline/executor.py:1814"
  - id: F012
    severity: concern
    category: under-specification
    summary: "Two competing types for the pause record"
    location: "project-documents/user/slices/952-slice.review-loops-stop-when-they-are-not-converging.md:105"
  - id: F013
    severity: concern
    category: correctness
    summary: "An earlier review with no parsed findings can produce a false pause"
    location: "project-documents/user/slices/952-slice.review-loops-stop-when-they-are-not-converging.md:126"
  - id: F014
    severity: concern
    category: correctness
    summary: "An exhaustion resume with `max: 1` redoes round 1 with the pre-loop review as feedback"
    location: "project-documents/user/slices/952-slice.review-loops-stop-when-they-are-not-converging.md:340"
  - id: F015
    severity: concern
    category: correctness
    summary: "A loop without `commit_each_iteration` leaves uncommitted edits at a pause, but D2 says it cannot"
    location: "project-documents/user/slices/952-slice.review-loops-stop-when-they-are-not-converging.md:145"
  - id: F016
    severity: concern
    category: dependencies
    summary: "Slice 915 is a hidden dependency, and the frontmatter omits the provided interfaces"
    location: "project-documents/user/slices/952-slice.review-loops-stop-when-they-are-not-converging.md:6-8"
  - id: F017
    severity: concern
    category: duplication
    summary: "Duplicate frontmatter stripping instead of reuse"
    location: "project-documents/user/slices/952-slice.review-loops-stop-when-they-are-not-converging.md:90"
  - id: F018
    severity: concern
    category: duplication
    summary: "A second one-member behaviour enum with its own parser and validation"
    location: "project-documents/user/slices/952-slice.review-loops-stop-when-they-are-not-converging.md:150"
  - id: F019
    severity: concern
    category: scope
    summary: "The pause shows FAIL and CONCERN counts only; the plan asks for counts by severity"
    location: "project-documents/user/slices/952-slice.review-loops-stop-when-they-are-not-converging.md:218-222"
  - id: F020
    severity: note
    category: error-handling
    summary: "`accept_if: action.success` crashes the new check"
    location: "project-documents/user/slices/952-slice.review-loops-stop-when-they-are-not-converging.md:120"
  - id: F021
    severity: note
    category: correctness
    summary: "`--decision accept` at a `max: 1` exhaustion pause stamps the pre-loop review"
    location: "project-documents/user/slices/952-slice.review-loops-stop-when-they-are-not-converging.md:197"
  - id: F022
    severity: note
    category: dependency
    summary: "Hidden dependency on slice 915; empty `interfaces`"
    location: "project-documents/user/slices/952-slice.review-loops-stop-when-they-are-not-converging.md:8"
  - id: F023
    severity: note
    category: traceability
    summary: "Slice number 952 is booked for another slice"
    location: "project-documents/user/slices/952-slice.review-loops-stop-when-they-are-not-converging.md"
  - id: F024
    severity: note
    category: traceability
    summary: "The motivating-run claim is unsourced, and the judge rejection is overstated"
    location: "project-documents/user/slices/952-slice.review-loops-stop-when-they-are-not-converging.md:132"
  - id: F025
    severity: note
    category: error-handling
    summary: "`get_positive_int_config` rejects the unset default"
    location: "project-documents/user/slices/952-slice.review-loops-stop-when-they-are-not-converging.md:207"
  - id: F026
    severity: note
    category: scope
    summary: "Say why this is filed as an operational fix, not a new feature"
    location: "project-documents/user/slices/952-slice.review-loops-stop-when-they-are-not-converging.md:32-34"
  - id: F027
    severity: note
    category: code-structure
    summary: "`_run_loop_rounds` and the touched files are far over the size guideline"
    location: "project-documents/user/slices/952-slice.review-loops-stop-when-they-are-not-converging.md:365"
  - id: F028
    severity: note
    category: error-handling
    summary: "Exception types and non-integer config values on the new I/O paths are not named"
    location: "project-documents/user/slices/952-slice.review-loops-stop-when-they-are-not-converging.md:209"
  - id: F029
    severity: note
    category: traceability
    summary: "Slice number 952 is used twice in the slice plan"
    location: "project-documents/user/architecture/900-slices.maintenance-and-refactoring.md:539"
  - id: F030
    severity: note
    category: clarity
    summary: "The resume message says \"the next round\" where the resume re-runs round `max`"
    location: "project-documents/user/slices/952-slice.review-loops-stop-when-they-are-not-converging.md:225"
  - id: F031
    severity: note
    category: testing
    summary: "A pinned pipeline test needs a companion for the new key"
    location: "project-documents/user/slices/952-slice.review-loops-stop-when-they-are-not-converging.md:270"
---

# Review: slice — slice 952

**Verdict:** FAIL
**Model:** haiku-xhigh-x2

## Recipe

Recipe `haiku-xhigh-x2`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh, 1 of 2 | review | haiku-xhigh | claude-haiku-5-5 | ok | 15 findings | $0.7393 |
| review haiku-xhigh, 2 of 2 | review | haiku-xhigh | claude-haiku-5-5 | ok | 20 findings | $0.7630 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 23 → 19 findings | $0.0024 |

## Findings

### [FAIL] `sq review --max` inherits the new pause, and nothing removes it

Description: `build_review_revise_definition` copies P4's loop config and removes only `on_parent_conflict` (line 50). Its docstring says the composed run writes no resumable state, because its state is a temp directory deleted at exit (`cli/commands/review_revise.py:249-252`). P4's design loop will carry `on_not_converging: checkpoint` (design line 92), and the design never removes it. `review_revise.py` is absent from the Component Structure table (design lines 80-93). A non-converging `sq review <kind> --max N` would stop at the pause. `outcome_of` maps that to exit 1 before the first revise, or exit 2 at exhaustion (`cli/commands/review_revise.py:151-154`), with no resume path. Today it runs to exhaustion. No existing test fails: `test_the_composed_loop_never_pauses_on_a_parent_conflict` (`tests/pipeline/test_review_revise.py:102-111`) checks only the parent-conflict key. Fix: pop the new key beside line 50, add the component row, and add a test line: the composed P4 loop has no `on_not_converging` key.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "`sq review <kind> --max` clones P4's loop and would inherit the new key, giving an unresumable pause" (project-documents/user/slices/952-slice.review-loops-stop-when-they-are-not-converging.md:147-154)

D3 sets `on_not_converging: checkpoint` on P4's design loop, but the design does not mention the caller that copies that loop. `src/squadron/pipeline/review_revise.py:29-50` builds a `[review, loop]` definition from P4's loop for `sq review slice --max N`. It sets `on_exhaust` to `fail` and pops `on_parent_conflict`, because "no resumable state is written here" (lines 32–35). `src/squadron/cli/commands/review_revise.py:250` says that run "is not resumable (D4)". With the key inherited, a not-converging pause prints "Run the next round anyway: sq run --resume <run-id>" (D8, line 225) for a run that cannot be resumed. Fix: pop the new key next to `PARENT_CONFLICT_KEY` at `review_revise.py:50`, and extend `tests/pipeline/test_review_revise.py:110-111` to cover it.

### [CONCERN] Run-level predicates still test only `parent_conflict`

Description: Three places in the design assume the parent-conflict predicate and need an explicit change:
- Line 183 says `checkpoint_document` takes `review_file` "from the record, as it does for a parent conflict." The code does that only when `recorded.parent_conflict` is true (`pipeline/run_outcome.py:155`). Otherwise `review_file` comes from `_review_file(step)` (line 157), which reads action results. A before-round pause has none, so `checkpoint.review_file` would be null, and the monitor (line 238) needs it.
- Line 202 says an interactive `sq run` shows the pause and asks "Start a new run instead?". `cli/commands/run.py:1659` branches on `paused_on_parent_conflict`. A not-converging pause would reach the "Resume?" prompt, which defaults to yes (line 1661).
- `_confirm_new_run_over_conflict` asserts `checkpoint.question is not None` (`run.py:829`), which this pause never sets. `_display_recovery` prints a pause only through `_parent_conflict` (`run.py:797-798`).
Fix: name each predicate as `convergence is not None`, drop the assert, and add `_display_recovery` to the `run.py` row.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "Checkpoint readers and CLI branches are keyed on parent conflict, and the design names only some of them" (project-documents/user/slices/952-slice.review-loops-stop-when-they-are-not-converging.md:183)

D5 says `checkpoint_document` takes round, review file and verdict from the record "as it does for a parent conflict." The code does that only when `recorded.parent_conflict` is true (`src/squadron/pipeline/run_outcome.py:155`). `_checkpoint_kind` tests the parent conflict at `run_outcome.py:194`. `paused_on_parent_conflict` gates resume (`state.py:291-301`). The StateManager pause write reads only `step_result.parent_conflict` (`state.py:660-669`), so the new pause's verdict and review file are dropped. In the CLI, implicit resume branches on `paused_on_parent_conflict` (`cli/commands/run.py:1659`). `_confirm_new_run_over_conflict` asserts `checkpoint.question is not None` (`run.py:829`) and would fail on the new kind. `_display_recovery` prints a plain `Resume with: sq run --resume` for any pause that `_parent_conflict(result)` does not match (`run.py:797-804`). The design needs a not-converging predicate on `CheckpointState`, each of these sites listed in the component table, and the assert removed. Without the review file, the monitor cannot run Step 4 on a pre-round pause.

### [CONCERN] Value promises Amoeba behavior the design leaves unverified

Description: Line 40 says `/sq:monitor` and Amoeba "can tell this pause ... and stop retrying it." Line 187 defers what Amoeba does with an unknown kind until "the work reaches that repository." `docs/COMMANDS.md:676` enumerates the kinds as the contract, and this slice adds one. A consumer that treats an unlisted kind as an ordinary pause may resume it, which is the retry this slice exists to stop. Fix: state in COMMANDS.md what consumers must do with an unlisted kind, reword the Value to what this slice delivers, and file the Amoeba follow-up before merge.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "Value promises that Amoeba stops retrying the pause, but Amoeba is out of scope and its unknown-kind handling is deferred" (project-documents/user/slices/952-slice.review-loops-stop-when-they-are-not-converging.md:40)

Value (line 40) says "`/sq:monitor` and Amoeba can tell this pause ... and stop retrying it." Scope excludes Amoeba, and D5 (line 187) defers "what it does with a kind it does not know" to the other repository. No success criterion covers Amoeba. The failure mode, where Amoeba meets `not_converging` and does not know it, has no handling in this slice, and the Value claim depends on behaviour nothing here delivers. Either remove Amoeba from Value and record the contract change as a follow-up, or add an explicit line to `docs/COMMANDS.md` (the stated contract, which currently lists kinds at line 676 without `not_converging`) saying an unknown kind is not retried, and name it under Integration Requirements.

### [CONCERN] Overweight for a maintenance slice

Description: The architecture asks for "lighter-weight" process "given the maintenance nature" (900-arch:41) and sizing "by process cost" (line 38). The design has nine decisions, a new module, a pydantic record plus a dataclass for the same pause, a parallel `review_history` beside `earlier_rounds` (`executor.py:2005`), and a derived stored field. It also restates the same requirements in Test Cases (329-345), Functional (263-271), Technical (275-277), and Verification (287-325). Cuts:
1. Drop `split_advised` from the state record. Compute it on read from `documents` and `max_lines` (line 180).
2. Keep one pause shape, not `NotConvergingPause` (line 168) and `convergence` (170-181).
3. Use one history source (see the history finding), not a parallel list.
4. Keep Test Cases as the only list. Cut the restated requirements, and reduce the Patterns section (244-245) to one line.
5. Drop the `strip_frontmatter` move (see the lint finding).

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "Overweight: sections restate others, and derived data is stored" (project-documents/user/slices/952-slice.review-loops-stop-when-they-are-not-converging.md:95-107)

Cut or fold these:
- Data Flow (95–101) and State Management (103–107) restate D2, D5 and D6.
- The walkthrough (283–325) restates Success Criteria (263–271) and Test Cases (329–345). Walkthrough step 4 repeats D8's example.
- Value (36–40) restates Overview (30–34).
- `split_advised` (line 180) is derived from `max_lines` and `documents`. Compute it in `checkpoint_document` and do not store it.
- The unreadable-file sentence at line 209 repeats Test Case line 341.
- The multi-part case (Test Case line 344) covers a shape the design loops never produce. The slice template reviews one file, and splitting applies to task files, which are excluded. Drop it.
- The one-member enum (above) is one more abstraction to drop.

The mechanism list the slice plan needs (a loop option, a record, a kind, a config key, a resume path, two monitor files, docs) stays. The cuts are prose and derived fields.

### [CONCERN] The replay outcome does need a change; the design says it doesn't

Description: Design line 187 says `benchmark/replay_outcome.py` needs no change because "the replay pipelines do not set the key." The replay runner runs P4 for the design phase (`ReplayPhase.DESIGN: "P4"`, `replay/runner.py:53-54`), and P4 will set the key. `replay_outcome.py` maps only `LOOP_EXHAUSTED` with commits to `COMMITTED` (lines 220-221). A not-converging pause falls through to `PRODUCER_FAILED` (lines 228-229). It is also not in `ANSWERED_CHECKPOINTS` (`benchmark/pause_answer.py:23`), so the replay ends there. The comment at `pause_answer.py:20-22` says a loop that runs out of rounds ends the replay, which is the same situation. Fix: add the kind to the branch at `replay_outcome.py:220`, correct line 187, and add a test line beside `tests/benchmark/test_replay_one.py:471-481`.

Reviewer: haiku-xhigh, run 1

### [CONCERN] Convergence history loses earlier rounds after a second resume

Description: Design line 97 says `review_history` is built from `prior_outputs`, and that a resumed loop "holds the loop's restored earlier rounds, latest last." After a second pause that is false. `restored_action_results` numbers each StepState record's results from 0 (`pipeline/state.py:149-156`), and `prior_output_key` is `step:action_type-index` (`pipeline/models.py:60`). Each pause writes its own record, so restoring two records overwrites the earlier round's keys (`executor.py:956-957`; the comment at 954-955 notes this for the latest review). Trace with P4 (max 2): pause before round 2 (record A holds round 1); resume, round 2 exhausts (record B holds round 2 at the same indices); a second resume restores both, so round 1 is overwritten. The next pause reports `convergence.reviews` as [R0, R2, R2'], missing R1. The decision itself still holds, because the last two reviews survive. But design line 174, the D8 table (lines 219-222), and verification step 5 (line 325, "one entry per review") are wrong. A second resume is the normal "revise once more" path (line 200). Fix: build the history by walking the loop's StepState records in order, as `run_outcome._reviews` already does (`pipeline/run_outcome.py:81-94`). Add a test line: a loop paused twice across processes lists every review.

Reviewer: haiku-xhigh, run 1

### [CONCERN] `/sq:monitor` can accept a FAIL document after unreviewed edits

Description: Line 238 says that when nothing is on the hold list, the monitor runs `--decision accept`. Line 240 says this matches the monitor's behavior after a completed run. It does not. A completed run has already passed its review. This pause's latest review falls short, and P4's accept threshold is concerns-or-better, so the verdict is FAIL. The monitor's Step 5 edits the document and commits, and line 240 notes that no review follows. `--decision accept` then stamps the review as accepted (`pipeline/loop_accept.py:61-67`). A FAIL review would therefore gate a document no review has seen. Fix: accept only when the monitor made no edit. If it edited, report and go to Step 7.

Reviewer: haiku-xhigh, run 1

### [CONCERN] Moving `strip_frontmatter` breaks `ruff check` as written

Description: Line 90 moves `strip_frontmatter` to `documents/frontmatter.py` and says `replay/judge.py` imports it. Nothing else in `judge.py` uses it (`replay/judge.py:65` is the only use), so the import is unused. Ruff's `F` rules are on (`pyproject.toml:89`), and line 275 requires `ruff check` to be clean. The three importers (`replay/judging.py:31`, `benchmark/diff_prompt.py:14`, `tests/replay/test_judge.py:23`) import from `replay.judge`. `_FRONTMATTER_DELIMITER` (`judge.py:22`) would be stranded. The module already has `split_document` (`documents/frontmatter.py:42-58`), which returns the body of a fenced block. The size count could reuse it and skip the move. Either way, update the importers.

Reviewer: haiku-xhigh, run 1

### [CONCERN] The recovery table would send this pause to a plain resume

Description: `docs/PIPELINES.md:1134-1140` maps each pause to a command. Its last row, "Any other checkpoint ... `sq run --resume <run_id>`" (line 1139), would send a not-converging pause to the plain resume that D9 forbids (line 236). Integration Requirements (lines 279-281) list only the COMMANDS and PIPELINES key/rule entries. Fix: add a `not_converging` row that says to split when `split_advised`, and otherwise offers `--decision accept` or a plain resume.

Reviewer: haiku-xhigh, run 1

### [FAIL] Severity comparisons never match: finding dicts carry lowercase severity, so the check counts zero

D1 (line 116) counts findings "with severity FAIL" and "with severity CONCERN", and line 245 says comparisons use `Severity.FAIL` and `Severity.CONCERN`. The dicts the check reads come from `ActionResult.findings`, built as `[sf.__dict__ for sf in result.structured_findings]` (`src/squadron/pipeline/actions/review.py:879`). `structured_findings` sets `severity=f.severity.value.lower()` (`review/models.py:530`), so the values are `"fail"`, `"concern"`, and so on. `Severity` is a `StrEnum`, so `"fail" == Severity.FAIL` is false. Every review then counts 0 and 0, takes the "cannot be compared" branch at line 126, and logs a WARNING. The pause never fires, so Success Criteria line 263 and walkthrough step 2 (line 301) fail. The design's claim at line 71 that this is the same list the review file's `findings:` frontmatter is written from is correct, but that frontmatter also holds lowercase values (`review/persistence.py:723`). `parent_conflict.py:64` already normalises with `Severity(str(...).upper())`. Normalise the same way and add a test fixture built from real `structured_findings` output, since the parser-test rule requires the production format.

Reviewer: haiku-xhigh, run 2

### [CONCERN] `--decision accept` skips the loop's `resolve` step; D6 says it runs

D6 (line 197) says accept runs "the loop's `resolve` step ... Existing behavior." `_loop_accept_decision_result` returns `iteration=0, accepted=True` (`executor.py:1338-1344`). The resolve step returns early for `result.accepted and result.iteration == 0`, with the comment "the operator accepted the work as it stands" (`executor.py:1814-1816`). D8's wording, "Accept the document as is" (line 226), matches the code, and D6 does not. Fix D6's row to say resolve is skipped and the review's open notes stay. The D9 monitor flow depends on this: a resolve step that ran after the monitor's own Step 5 fixes would work the same notes a second time.

Reviewer: haiku-xhigh, run 2

### [CONCERN] Two competing types for the pause record

State Management (line 105) says `CheckpointState.convergence` is "a pydantic model (D5)." D5 says `NotConvergingPause` is a frozen dataclass in `convergence.py` (line 168) and that `CheckpointState.convergence` "stores this model" (line 170). `CheckpointState` is a pydantic `BaseModel` (`state.py:169`). Pick one: a pydantic model in `state.py`, or the dataclass embedded in the pydantic model. Line 180 also stores `split_advised` in the YAML, but the dataclass fields at line 168 have no such field. See the proportionality finding on dropping it.

Reviewer: haiku-xhigh, run 2

### [CONCERN] An earlier review with no parsed findings can produce a false pause

Line 126 says a review that falls short with `fail + concern == 0` "cannot be compared" and returns None. It does not say whether this applies to the earlier review of the pair, and Test Case line 335 covers only the later one. If the earlier review is FAIL with no findings parsed (0, 0) and the later one is FAIL with 2 and 8, then 2 ≥ 0 and 10 ≥ 0, so the check pauses and shows "1: FAIL 0 0", which a reader would take as a clean review. Unparsed findings are a real path: `review/persistence.py:251` has a dedicated "findings not parsed" section. State that the zero rule applies to either review in the pair, and add the test line "earlier review with no findings parsed: no pause, WARNING logged."

Reviewer: haiku-xhigh, run 2

### [CONCERN] An exhaustion resume with `max: 1` redoes round 1 with the pre-loop review as feedback

At an exhaustion pause, a resume re-runs the last round number (D6, line 196). The executor restores a loop's own rounds only above round 1. `_seed_resume_outputs` says round-1 results "belong to the attempt being redone" (`src/squadron/pipeline/executor.py:928-929`, gate at 943-947). With `max: 1`, the redone round 1 therefore takes `feedback: review` from the pre-loop review, which is the same input the first attempt revised from. A plain resume repeats the first attempt, though D6 calls it "revise once more." Test Case line 340 locks this in. For `max` of 2 or more, the restored round includes the exhaustion review, so the feedback is the latest review, which is correct. Fix: reject `on_not_converging` with `max: 1` at load time, or restore the exhaustion record for round 1 too, and say which in D6.

Reviewer: haiku-xhigh, run 2

### [CONCERN] A loop without `commit_each_iteration` leaves uncommitted edits at a pause, but D2 says it cannot

D2 says round N-1 "is already committed (commit_each_iteration), so the pause leaves nothing uncommitted." That holds only when the loop sets `commit_each_iteration`. D4 does not require it, and line 252 opens the key to any pipeline. `steps/loop.py` already refuses `resolve` without `commit_each_iteration: true` (`_validate_resolve`, lines 231-235). Add the same load-time error to D4.

Reviewer: haiku-xhigh, run 2

### [CONCERN] Slice 915 is a hidden dependency, and the frontmatter omits the provided interfaces

The frontmatter lists only 438 (lines 6–7) and `interfaces: []` (line 8). The design relies on 915's resume-round behaviour (`_seed_resume_outputs` restoring a loop's earlier rounds, `executor.py:914-947`, and Consumes line 257). It also provides `checkpoint.kind: not_converging` and `on_not_converging` (lines 251–252). The slice plan records 915 as complete (`900-slices...md:194-202`), so there is no sequencing risk, but the dependency is hidden. Add 915 to `dependencies`, and the two provided interfaces to `interfaces`.

Reviewer: haiku-xhigh, run 2

### [CONCERN] Duplicate frontmatter stripping instead of reuse

The component table moves `strip_frontmatter` into `documents/frontmatter.py` (line 90). That module already has `split_document(text)` (`src/squadron/documents/frontmatter.py:42-58`), which returns the body after the fence. The two differ in edge behaviour: `strip_frontmatter` needs the fence on its own line and returns the text unchanged when unclosed, while `split_document` splits on the first `---` substring. The design should decide which rule the size count uses rather than leave two in one module. Under the no-duplicate-logic rule, either build on `split_document` or pin the CRLF and unclosed cases the existing tests cover (`tests/replay/test_judge.py:98-113`).

Reviewer: haiku-xhigh, run 2

### [CONCERN] A second one-member behaviour enum with its own parser and validation

D3 says the key is "parsed like `on_parent_conflict`," and Component Structure adds `NotConvergingBehavior` (line 83). That duplicates `ParentConflictBehavior` (`src/squadron/pipeline/loop_config.py:88-91`), `_parse_parent_conflict` (`loop_config.py:147-154`), and the choice check in `steps/loop.py:145-150`. The loader already shares one function over both keys (line 161). Use one behaviour type and one parser for both keys, so the value is defined once.

Reviewer: haiku-xhigh, run 2

### [CONCERN] The pause shows FAIL and CONCERN counts only; the plan asks for counts by severity

Slice plan entry 952 (`900-slices...md:518`) says the pause "reports the per-round finding counts by severity." D5 (lines 175–176) and D8's shape (lines 220–222) show FAIL and CONCERN only. The rule can keep counting just those two, but the pause the Project Manager reads should show all four severities, or D8 should say NOTE and PASS are omitted and why.

Reviewer: haiku-xhigh, run 2

### [NOTE] `accept_if: action.success` crashes the new check

Description: `LoopCondition.met_by_verdict` raises `ValueError` for `action.success` (`pipeline/loop_config.py:39-40`). Line 120 defines the accept condition as `accept_if` when set. D4 validates only `until` (line 162). `steps/loop.py:122-123` accepts any `LoopCondition` for `accept_if`, so the bad config passes validation and then fails at the check. This is not normal use. Fix: reject `accept_if: action.success` in D4, and add a test line.

Reviewer: haiku-xhigh, run 1

### [NOTE] `--decision accept` at a `max: 1` exhaustion pause stamps the pre-loop review

Description: `record_decision_accept` stamps the latest review in `prior_outputs` (`pipeline/loop_accept.py:67`). A resume at round 1 restores no loop records (`executor.py:943-946`), so the latest review is the pre-loop one, not the pause's review. The existing `loop_exhausted` path has the same flaw. P4 uses max 2, so no shipped pipeline is affected. Note it in D6 or add a test line.

Reviewer: haiku-xhigh, run 1

### [NOTE] Hidden dependency on slice 915; empty `interfaces`

Description: Line 257 relies on slice 915's `_seed_resume_outputs` behavior, but the frontmatter `dependencies` lists only 438 (line 7). Slice 915 is complete, so nothing is blocked. The reliance is still hidden. Separately, `interfaces: []` (line 8) conflicts with the two interfaces listed under Provides (lines 251-252). Fix: list 915 under dependencies and fill `interfaces`.

Reviewer: haiku-xhigh, run 1

### [NOTE] Slice number 952 is booked for another slice

Description: The plan's Future Slices names `user/slices/952-slice.design-approval-gate-...md` (`900-slices.maintenance-and-refactoring.md:539`), and `140-slices.pipeline-foundation.md:148` says "slice 952 covers that" (estimate drift). No design-approval file exists. The plan uses 952 for three different things. This is a plan fix, not a design fix, but it affects file and branch names.

Reviewer: haiku-xhigh, run 1

### [NOTE] The motivating-run claim is unsourced, and the judge rejection is overstated

Description: Line 132 says that in the motivating run each revise addressed the previous findings. Line 367 says that run's state is not on this machine, so the claim has no source here. The same line says no shipped design loop runs the findings-addressed judge. `data/pipelines/findings-addressed-cycle.yaml` runs that policy in a loop over the slice template (lines 1-2 and 36-43). Cite a source for the claim, and narrow the rejection to P4, P45 and P456.

Reviewer: haiku-xhigh, run 1

### [NOTE] `get_positive_int_config` rejects the unset default

Description: The key defaults to `None` (line 207), and unset means no split advice (line 211). `get_positive_int_config` passes the value to `check_positive_int`, which raises on `None` (`config/manager.py:155-164`). An implementation that uses that helper directly fails every run that leaves the key unset. Name the reader and handle `None` before the positive check.

Reviewer: haiku-xhigh, run 1

### [NOTE] Say why this is filed as an operational fix, not a new feature

The architecture keeps "new feature areas" out and keeps operational work in. This slice adds a loop option any pipeline can set, a public checkpoint kind Amoeba reads, and a config key. The slice plan put it here, and that is defensible as an operational fix for wasted rounds. One sentence in the Overview saying so would put the placement on record.

Reviewer: haiku-xhigh, run 2

### [NOTE] `_run_loop_rounds` and the touched files are far over the size guideline

`_run_loop_rounds` spans about 316 lines (`src/squadron/pipeline/executor.py:1961-2276`). `executor.py` is 2,501 lines, `state.py` 745, and `cli/commands/run.py` 1,519. Line 365 says the function "does not grow by more than the two call sites." The change also needs per-round history bookkeeping, an exhaustion restructure, a size read and a result builder. `_loop_exhaust_result` returns the `on_exhaust` result directly (`executor.py:1387-1426`), so the not-converging check must sit between the `accept_if` evaluation and that return. Say where, and keep new logic in `convergence.py` as D1 intends.

Reviewer: haiku-xhigh, run 2

### [NOTE] Exception types and non-integer config values on the new I/O paths are not named

"A file that cannot be read gets `lines: null`" does not name the exceptions caught, which the rule requires (a specific handler with a comment, or a re-raise). Likely `OSError` and `UnicodeDecodeError`. Test line 342 covers only zero and negative config values, not non-integers. Name the caught exceptions and add a non-integer config line.

Reviewer: haiku-xhigh, run 2

### [NOTE] Slice number 952 is used twice in the slice plan

The deferred "design approval gate" entry (plan line 539) is also numbered 952, and this design is the entry at line 518. Renumber one before the design is filed.

Reviewer: haiku-xhigh, run 2

### [NOTE] The resume message says "the next round" where the resume re-runs round `max`

At an exhaustion pause the resume re-runs round `max` (D6, line 196), not a new round. Name the round the resume runs in the message.

Reviewer: haiku-xhigh, run 2

### [NOTE] A pinned pipeline test needs a companion for the new key

`tests/pipeline/test_builtin_pipelines.py:292-301` pins exactly which shipped pipelines set `on_parent_conflict`. Nothing breaks when P4, P45 and P456 gain the new key, but Success Criteria line 270 should name a companion pin so that a later pipeline cannot set it unnoticed.

Reviewer: haiku-xhigh, run 2

### Run Digest

- Response length: 26476 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 174
- Tokens — prompt / cached / cache write / completion / reasoning: 10876701 / 10367064 / 509487 / 320029 / not computed
- Duration: 1407.8 s
- Cost: $1.50
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
