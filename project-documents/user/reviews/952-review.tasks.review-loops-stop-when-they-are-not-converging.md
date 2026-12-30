---
docType: review
layer: project
reviewType: tasks
slice: review-loops-stop-when-they-are-not-converging
projectRules: [general.md]
project: squadron
verdict: CONCERNS
verdictSource: derived
sourceDocument: project-documents/user/tasks/952-tasks.review-loops-stop-when-they-are-not-converging.md
aiModel: haiku-xhigh-x2
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20261213
dateUpdated: 20261213
reviewedSha: 3ae44ca81773ccbd80f929ea82fecf205792c0a8
reviewedBlob: 190f70abe393c2234110a67899e043b2e916495f
reviewedBlobCurrent: false
injected:
  - key: input
    path: "project-documents/user/tasks/952-tasks.review-loops-stop-when-they-are-not-converging.md"
    chars: 28678
    sha256: 92156d00956ff21f003ce49c68a86551270c230740db7d4539967da4ee96bbbb
    whole: true
  - key: against
    path: "project-documents/user/slices/952-slice.review-loops-stop-when-they-are-not-converging.md"
    chars: 22453
    sha256: 69816a7991fc916d952959d88bbdbb4e0ffd90634dedac7d9b0850509da2f1b5
    whole: true
filesRead:
  - "src/squadron/pipeline/loop_config.py"
  - "src/squadron/pipeline/steps/loop.py"
  - "src/squadron/pipeline/review_revise.py"
  - "src/squadron/pipeline/loader.py"
  - "src/squadron/pipeline/state.py"
  - "src/squadron/pipeline/executor.py"
  - "src/squadron/cli/commands/run.py"
  - "src/squadron/pipeline/run_outcome.py"
  - "src/squadron/stats/producer_units.py"
  - "src/squadron/replay/outcome.py"
  - "tests/replay/test_outcome.py"
  - "tests/stats/test_producer_units.py"
  - "src/squadron/review/models.py"
  - "tests/pipeline/parent_conflict_support.py"
  - "src/squadron/documents/frontmatter.py"
  - "src/squadron/config/manager.py"
  - "src/squadron/pipeline/run_spend.py"
  - "src/squadron/pipeline/actions/review_outputs.py"
  - "tests/pipeline/test_loop_validation.py"
  - "tests/pipeline/test_builtin_pipelines.py"
  - "src/squadron/pipeline/steps/collection.py"
  - "src/squadron/benchmark/replay_outcome.py"
  - "src/squadron/data/pipelines/P4.yaml"
  - "src/squadron/benchmark/replay_one.py"
  - "tests/pipeline/test_parent_conflict_loop.py"
  - "tests/stats/test_producer_report.py"
  - "src/squadron/pipeline/loop_commit.py"
  - "src/squadron/pipeline/parent_conflict.py"
  - "src/squadron/pipeline/models.py"
  - "tests/config/test_cli_config.py"
  - "tests/cli/commands/test_run.py"
  - "docs/PIPELINES.md"
  - "tests/cli/test_install_commands.py"
  - "src/squadron/pipeline/loop_ledger.py"
  - "tests/pipeline/test_parent_conflict_e2e.py"
  - "tests/conftest.py"
  - "tests/pipeline/test_run_outcome.py"
  - "tests/pipeline/test_revise_artifact_kind.py"
  - "src/squadron/config/keys.py"
  - "tests/pipeline/test_state.py"
  - "tests/cli/test_review_max_cli.py"
  - "src/squadron/data/pipelines/findings-addressed-cycle.yaml"
searches:
  - "grep ParentConflictBehavior|_parse_parent_conflict|PARENT_CONFLICT_KEY|_KNOWN_KEYS|parent_conflict_key_errors in /Users/manta/source/repos/manta/squadron"
  - "grep paused_on_parent_conflict|_print_parent_conflict|_display_recovery|_confirm_new_run_over_conflict|parent_conflict_resume_question|Start a new run instead in /Users/manta/source/repos/manta/squadron"
  - "grep loop_rounds|_decide\\b|LOOP_EXHAUSTED|read_outcome in /Users/manta/source/repos/manta/squadron"
  - "grep on_parent_conflict in /Users/manta/source/repos/manta/squadron/src/squadron/data/pipelines"
  - "grep ParentConflictBehavior|_parse_parent_conflict|PARENT_CONFLICT_KEY|_KNOWN_KEYS|parent_conflict_key_errors in /Users/manta/source/repos/manta/squadron/src"
  - "grep ParentConflictBehavior|_parse_parent_conflict|PARENT_CONFLICT_KEY|_KNOWN_KEYS|parent_conflict_key_errors in /Users/manta/source/repos/manta/squadron/tests"
  - "grep paused_on_parent_conflict|_print_parent_conflict|_display_recovery|_confirm_new_run_over_conflict|Start a new run instead in /Users/manta/source/repos/manta/squadron/src"
  - "grep loop_rounds|def _decide|LOOP_EXHAUSTED|def read_outcome in /Users/manta/source/repos/manta/squadron/src"
  - "grep class StepResult|class ParentConflictPause|parent_conflict|def _loop_exhaust_result|def _seed_resume_outputs|def _run_loop_rounds|def _execute_loop_body|effective_cwd|def _parent_conflict_result|def _check_parent_conflict|PARENT_CONFLICT_RULING|latest_review|start_iteration|on_exhaust|def _resume_pa\u2026 in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/executor.py"
  - "grep def latest_review|def review_input_files|def review_file|def structured_findings|def split_document|def get_config|def check_positive_int|def read_cost_cap|DOCUMENT_MAX|def patch_config_paths|def patch_config_paths in /Users/manta/source/repos/manta/squadron/src"
  - "grep def patch_config_paths|def conflict_pipeline|def review_result|def structured_findings|def run_recorded|def resume_recorded|def test_only_the_design|def test_a_parent_conflict_pause_is_not_resumed|def test_a_completed_run_lists_every_review|def test_a_parent_conflict_pause_prints in /Users/manta/source/repos/manta/squadron/tests"
  - "grep finalize\\(|except Exception|except BaseException|except \\(|claim\\(|init_run\\(|def _resume_params|def _display_recovery|def _print_parent_conflict|def _confirm_new_run_over_conflict in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/run.py"
  - "grep finalize\\(|record_step_started|init_run\\(|\\.claim\\( in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline"
  - "grep loop_rounds|prior_round_results|iteration=|rounds == |rounds ==|\\.iteration ==|\"iteration\" in /Users/manta/source/repos/manta/squadron/tests/stats/test_producer_units.py"
  - "grep prior_round_results|iteration=|rounds ==|rounds: |median_revise|parent_conflict|paused in /Users/manta/source/repos/manta/squadron/tests/replay"
  - "grep findings|class ActionResult|severity in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/models.py"
  - "grep findings=|findings\\\"\\s*:|\\.findings|structured_findings in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/actions"
  - "grep class Severity|class StructuredFinding|severity: |def structured_findings|class Verdict|FAIL = |CONCERN = |NOTE = |PASS =  in /Users/manta/source/repos/manta/squadron/src/squadron/review/models.py"
  - "grep def step\\(|def run\\(|def action\\( in /Users/manta/source/repos/manta/squadron/tests/stats/producer_support.py"
  - "grep def _loop_after|def _ran_no_rounds|loop_rounds\\(|median_revise_rounds in /Users/manta/source/repos/manta/squadron/src"
  - "grep on_parent_conflict|PARENT_CONFLICT|parent_conflict|def test_.*parent in /Users/manta/source/repos/manta/squadron/tests"
  - "grep Step 3|Step 6|Step 7|exit 3|review_file|exit code 3|paused in /Users/manta/source/repos/manta/squadron/commands"
  - "grep \\.validate\\(|def _validate_step|body_steps\\(|inner_steps\\(|def validate_pipeline|for step in definition\\.steps|def _body_steps in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/loader.py"
  - "grep \\.validate\\(|_validate_inner|def validate in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/steps"
  - "grep def round_commit_params|def _review_scope|template|\\\"slice\\\"|UnmappedTemplateError|CommitScopeUnknownError|SLICE_PARAM|def _scope in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/loop_commit.py"
  - "grep Step 3|Step 6|review_file|exit 3|monitor|def test_ in /Users/manta/source/repos/manta/squadron/tests/cli/test_install_commands.py"
  - "grep ^#+ |Pausing on a parent conflict|Resuming an exhausted loop|Any other checkpoint|on_exhaust|pipeline\\.\\w+|loop_exhausted|parent_conflict in /Users/manta/source/repos/manta/squadron/docs"
  - "grep COST_CAP_KEY|ConfigKey\\(|CONFIG_KEYS|class ConfigKey|default: |def __init__ in /Users/manta/source/repos/manta/squadron/src/squadron/config/keys.py"
  - "grep def pausing_findings|Severity\\(|\\.upper\\(\\)|def parent_conflict_question in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/parent_conflict.py"
  - "grep \"--validate\"|\"--strict\"|validate: bool|strict: bool in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/run.py"
  - "grep Unreleased|### Added|^## \\[ in /Users/manta/source/repos/manta/squadron/CHANGELOG.md"
  - "list_files {tests/config/test_keys.py,tests/pipeline/test_run_spend.py,tests/pipeline/test_parent_conflict_e2e.py,tests/pipeline/test_parent_conflict_resume.py,tests/pipeline/test_state.py,tests/pipeline/test_run_outcome.py,tests/benchmark/test_replay_outcome.py,tests/stats/test_producer_units.py,tests/cli/tes\u2026 in /Users/manta/source/repos/manta/squadron"
  - "grep checkpoint|reviews|kind in /Users/manta/source/repos/manta/squadron/docs/COMMANDS.md"
  - "grep ^def |^async def |^class |^@pytest\\.fixture|^[A-Z_]+ =  in /Users/manta/source/repos/manta/squadron/tests/pipeline/test_parent_conflict_e2e.py"
  - "grep checkpoint_document|run_outcome\\(|checkpoint_kind in /Users/manta/source/repos/manta/squadron/src/squadron/cli"
  - "grep checkpoint_document|checkpoint_kind\\( in /Users/manta/source/repos/manta/squadron/src"
  - "grep CheckpointKind\\.|ANSWERED_CHECKPOINTS|checkpoint_kind\\(|\\.kind ==|kind in \\( in /Users/manta/source/repos/manta/squadron/src"
  - "grep for .* in CheckpointKind|list\\(CheckpointKind\\)|CheckpointKind\\)|len\\(CheckpointKind|loop_exhausted|\"parent_conflict\" in /Users/manta/source/repos/manta/squadron/tests"
  - "grep \\\"reviews\\\"|\\['reviews'\\]|\\[\\\"reviews\\\"\\]|\\\"round\\\": |\\\"template\\\":  in /Users/manta/source/repos/manta/squadron/tests"
  - "grep \\[\"reviews\"\\]|\\\"reviews\\\": \\[|== \\[\\{|== \\{\\\"path|\\\"round\\\": (1|2|None)|\\\"round\\\": None in /Users/manta/source/repos/manta/squadron/tests"
  - "grep median_revise_rounds|median_rounds|loop_rounds in /Users/manta/source/repos/manta/squadron/tests"
  - "grep RESUMABLE_STATUSES|status not in|not paused|can only resume|is not resumable|cannot resume|def _resolve_resume|find_matching_run\\(|status=\\\"paused\\\"|def _resume_target in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/run.py"
  - "grep RESUMABLE_STATUSES|ExecutionStatus.FAILED\\.value|\\\"failed\\\"|is_resumable|not resumable|nothing to resume in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/run.py"
  - "grep RESUMABLE_STATUSES|def _resume_state|resume_from is not None|from_step = |state.status ==|status not in \\( in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep RESOLVE_KEY|RESOLVE_STEP_NAME|def _run_resolve|def run_resolve|resolve_dispatch in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline"
  - "grep \"resets_at\"|\"paused_at\"|\"is_loop\"|\"max_rounds\" in /Users/manta/source/repos/manta/squadron/tests"
  - "grep model_dump\\(|== \\{\\s*\\\"run_id\\\"|golden|expected_json|\\\"checkpoint\\\": None|checkpoint\\\"\\] == \\{ in /Users/manta/source/repos/manta/squadron/tests"
  - "grep ParentConflictBehavior|_parse_parent_conflict|PARENT_CONFLICT_KEY|parent_conflict_key_errors|_KNOWN_KEYS in /Users/manta/source/repos/manta/squadron"
  - "list_files src/squadron/pipeline/*.py in /Users/manta/source/repos/manta/squadron"
  - "list_files tests/pipeline/test_parent_conflict*.py in /Users/manta/source/repos/manta/squadron"
  - "grep ParentConflictBehavior|_parse_parent_conflict|PARENT_CONFLICT_KEY|parent_conflict_key_errors|_KNOWN_KEYS in /Users/manta/source/repos/manta/squadron/src"
  - "grep ParentConflictBehavior|PARENT_CONFLICT_KEY|parent_conflict_key_errors in /Users/manta/source/repos/manta/squadron/tests"
  - "grep class ActionResult|class StepResult|class ValidationError|verdict|findings in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/models.py"
  - "grep class Severity|class Verdict|class StructuredFinding|def structured_findings|FAIL|CONCERN in /Users/manta/source/repos/manta/squadron/src/squadron/review/models.py"
  - "grep def |parent_conflict|class StepResult|start_iteration|_loop_exhaust_result|effective_cwd|latest_review in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/executor.py"
  - "grep \\.parent_conflict\\b|parent_conflict=|StepResult\\(|_run_loop_rounds\\(|_execute_loop_body\\( in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline"
  - "grep class CheckpointState|class RunState|def _append_step|def restored_action_results|def _checkpoint|question|review_file|resume_round|verdict|checkpoint:|checkpoint = in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/state.py"
  - "grep paused_on_parent_conflict|def loop_rounds|loop_rounds\\(|LOOP_EXHAUSTED|def _decide|def read_outcome|CheckpointKind|parent_conflict in /Users/manta/source/repos/manta/squadron/src"
  - "grep loop_rounds|parent_conflict|paused|iteration=|prior_round_results|exhausted= in /Users/manta/source/repos/manta/squadron/tests"
  - "grep loop:|until|accept_if|commit_each_iteration|on_parent_conflict|on_exhaust|max:|resolve:|name:  in /Users/manta/source/repos/manta/squadron/src/squadron/data/pipelines"
  - "grep def review_result|def run_recorded|def resume_recorded|def patch_config_paths|def conflict_pipeline|def _print_parent_conflict|def _display_recovery|def _confirm_new_run_over_conflict|def _resume_params|def read_cost_cap|def get_config|def check_positive_int|def split_document|def round_commit_param\u2026 in /Users/manta/source/repos/manta/squadron"
  - "grep class ConfigKey|CONFIG_KEYS|COST_CAP_KEY|pipeline\\.|ConfigKey\\(|int,|default=None|def load_config in /Users/manta/source/repos/manta/squadron/src/squadron/config"
  - "grep def test_|registered|ConfigKey|CONFIG_KEYS in /Users/manta/source/repos/manta/squadron/tests/config"
  - "grep PIPELINES\\.md|COMMANDS\\.md|CHANGELOG|docs/ in /Users/manta/source/repos/manta/squadron/tests"
  - "grep \"resets_at\"|\"paused_at\"|\"review_file\"|\"reviews\"|== \\{|keys\\(\\)|prior_round_results|loop_rounds|iteration in /Users/manta/source/repos/manta/squadron/tests"
  - "grep def step\\(|action_results|prior_round_results|def action\\( in /Users/manta/source/repos/manta/squadron/tests/stats/producer_support.py"
  - "grep _confirm_new_run_over_conflict|_print_parent_conflict|_display_recovery|paused_on_parent_conflict|Start a new run|Resume\\?|parent conflict|parent_conflict in /Users/manta/source/repos/manta/squadron/tests/cli"
  - "grep review_file|exit 3|Step 3|Step 6|Step 7|split|sq-monitor|monitor\\.md in /Users/manta/source/repos/manta/squadron/tests/cli/test_install_commands.py"
  - "grep Pausing on a parent conflict|Resuming an exhausted loop|Any other checkpoint|loop_exhausted|one more round|Config keys|pipeline\\.max_cost_usd|on_parent_conflict|\\| `checkpoint`|reviews in /Users/manta/source/repos/manta/squadron/docs"
  - "grep ^## \\[Unreleased\\]|^### Added|^## \\[0\\.25 in /Users/manta/source/repos/manta/squadron/CHANGELOG.md"
  - "grep \\| `(pipeline|review|metrology|agent)\\.[a-z_.]+` \\||kind|loop_exhausted|parent_conflict in /Users/manta/source/repos/manta/squadron/docs"
  - "grep ^## Step|exit 3|exit code 3|review_file|checkpoint|parent_conflict|Step 6|Step 7|Step 4 in /Users/manta/source/repos/manta/squadron/commands/sq/monitor.md"
  - "grep ^## Step|exit 3|exit code 3|review_file|parent_conflict|Step 6|Step 7|Step 4 in /Users/manta/source/repos/manta/squadron/commands/agents/sq-monitor/SKILL.md"
  - "grep def start_ledger|def collapse_completed_loop|def claim_actions|git|read_head|subprocess in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/loop_ledger.py"
  - "grep commit_each_iteration|fake_commit|\"commit\"|ActionType.COMMIT|tmp_path|git init|patch_config_paths in /Users/manta/source/repos/manta/squadron/tests/pipeline/test_loop_collapse_executor.py"
  - "grep def read_head in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep def temp_git_repo|def run_test_git in /Users/manta/source/repos/manta/squadron/tests"
  - "grep RUNNING_STATUS|status = ExecutionStatus\\.|set_running|mark_running|def init_run|def mark_|state\\.status =  in /Users/manta/source/repos/manta/squadron/src"
  - "grep init_run|begin_resume|mark_resumed|reopen|resume_run|set_status|\\.status = |_clear_pause|checkpoint = None in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/executor.py"
  - "grep \\.claim\\(|finalize\\( in /Users/manta/source/repos/manta/squadron/src"
  - "grep except |raise in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/executor.py"
  - "grep autouse|needs a top-level|on_parent_conflict|parent_conflict_key in /Users/manta/source/repos/manta/squadron/tests"
  - "grep needs a top-level|on_parent_conflict|parent_conflict_key|ParentConflictBehavior|PARENT_CONFLICT_KEY in /Users/manta/source/repos/manta/squadron/tests/pipeline"
  - "grep \\[\"checkpoint\"\\] ==|checkpoint\\] == \\{|\\\"checkpoint\\\": \\{|checkpoint == \\{|set\\(checkpoint\\)|set\\(doc\\[|keys\\(\\) ==  in /Users/manta/source/repos/manta/squadron/tests"
  - "grep \\\"P4\\\"|'P4'|\\\"P45\\\"|\\\"P456\\\"|P4\\.yaml|P45\\.yaml|P456\\.yaml|load_pipeline\\(\\\"P4|_shipped\\(\\\"P4 in /Users/manta/source/repos/manta/squadron/tests"
  - "grep execute_pipeline|_run_pipeline|run_recorded|review_result\\(|feedback in /Users/manta/source/repos/manta/squadron/tests"
  - "grep P4|P45|P456|shipped|load_pipeline|execute_pipeline|FAIL|verdict=|Verdict\\. in /Users/manta/source/repos/manta/squadron/tests/pipeline/test_revise_artifact_kind.py"
  - "grep P4|P45|P456|shipped|load_pipeline|execute_pipeline|verdict|FAIL in /Users/manta/source/repos/manta/squadron/tests/cli/test_run_producer_only.py"
  - "grep \"--validate\"|validate:|\"--strict\"|strict: in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/run.py"
  - "grep CheckpointKind\\)|in CheckpointKind|list\\(CheckpointKind|CheckpointState\\(|model_fields|fields\\(StepResult|fields\\(CheckpointState in /Users/manta/source/repos/manta/squadron/tests"
  - "grep known_keys|accepts \\[|_KNOWN_KEYS|\\\"on_exhaust\\\", \\\"|skip_if_met\\\", \\\"on_exhaust in /Users/manta/source/repos/manta/squadron/tests"
  - "grep PIPELINES|docs|md|on_parent|loop in /Users/manta/source/repos/manta/squadron/tests/pipeline/test_known_keys.py"
  - "grep patch_config_paths|project|cwd|\\.squadron\\.toml|project_dir in /Users/manta/source/repos/manta/squadron/tests/pipeline/test_run_spend.py"
  - "grep def project_dir|def user_config_dir in /Users/manta/source/repos/manta/squadron/tests/conftest.py"
turns: 199
promptTokens: 19633845
cachedTokens: 19011517
cacheWriteTokens: 622112
completionTokens: 307990
durationSeconds: 1368.1
costUsd: 2.075686
runId: run-20261214-p5-e752b02a
squadronVersion: 0.25.11
findings:
  - id: F001
    severity: concern
    category: correctness
    summary: "Task 11's `loop_rounds` rule undercounts rounds after a second pause"
    location: "src/squadron/stats/producer_units.py:179"
  - id: F002
    severity: concern
    category: spec-gap
    summary: "Task 4's loader errors hard-code the old key name"
    location: "src/squadron/pipeline/loader.py:362"
  - id: F003
    severity: concern
    category: error-handling
    summary: "A bad `pipeline.document_max_lines` on resume leaves the run `failed` with no failure text"
    location: "src/squadron/cli/commands/run.py:461"
  - id: F004
    severity: concern
    category: correctness
    summary: "Task 15 passes `prior_outputs` (a dict) to `latest_review`, which takes a sequence"
    location: "src/squadron/pipeline/actions/review_outputs.py:62"
  - id: F005
    severity: concern
    category: test-plan
    summary: "Task 5's container-test extension fails its own `[error] =` unpacking"
    location: "tests/pipeline/test_loop_validation.py:452"
  - id: F006
    severity: concern
    category: test-plan
    summary: "Task 18 asserts `resolve` does not run, but no fixture configures `resolve`"
    location: "tests/pipeline/parent_conflict_support.py:77"
  - id: F007
    severity: concern
    category: testing
    summary: "Task 17's cwd test cannot fail, and Task 6 copies the same blind spot"
    location: "tests/conftest.py:86"
  - id: F008
    severity: concern
    category: testing
    summary: "Committing loop tests outside a git repository log an extra WARNING"
    location: "src/squadron/pipeline/loop_ledger.py:111"
  - id: F009
    severity: concern
    category: sequencing
    summary: "The Task 5 commit ships a key that validates and never pauses"
    location: "src/squadron/pipeline/steps/loop.py:26"
  - id: F010
    severity: concern
    category: correctness
    summary: "On a gate-decided loop the rule compares review counts while `until` reads the gate"
    location: "src/squadron/pipeline/actions/review_outputs.py:62"
  - id: F011
    severity: concern
    category: proportionality
    summary: "Task 20 adds an end-to-end test and fixture refactor that no success criterion requires"
    location: "project-documents/user/tasks/952-tasks.review-loops-stop-when-they-are-not-converging.md:270"
  - id: F012
    severity: note
    category: spec-gap
    summary: "Task 13 does not name the reason source for the implicit-resume prompt"
    location: "src/squadron/pipeline/state.py:172"
  - id: F013
    severity: note
    category: spec-gap
    summary: "Task 15 does not say what happens when the later review has no input file"
    location: "project-documents/user/tasks/952-tasks.review-loops-stop-when-they-are-not-converging.md:211"
  - id: F014
    severity: note
    category: spec-gap
    summary: "Task 9 does not say how `ComparedReview.counts` becomes the D5 JSON shape"
    location: "project-documents/user/tasks/952-tasks.review-loops-stop-when-they-are-not-converging.md:149"
  - id: F015
    severity: note
    category: test-plan
    summary: "Loop-level coverage is narrower than the design's Test Cases for three edge cases"
    location: "project-documents/user/tasks/952-tasks.review-loops-stop-when-they-are-not-converging.md:236"
  - id: F016
    severity: note
    category: scope
    summary: "Task 23 says Task 20 covers walkthrough step 2, which it does not"
    location: "project-documents/user/tasks/952-tasks.review-loops-stop-when-they-are-not-converging.md:307"
  - id: F017
    severity: note
    category: proportionality
    summary: "Task 20's fixture move is the one optional refactor; the file is not overweight"
    location: "project-documents/user/tasks/952-tasks.review-loops-stop-when-they-are-not-converging.md:270"
  - id: F018
    severity: note
    category: metadata
    summary: "Frontmatter `dateUpdated` is after today's date"
    location: "project-documents/user/tasks/952-tasks.review-loops-stop-when-they-are-not-converging.md:12"
  - id: F019
    severity: pass
    category: coverage
    summary: "Every line of the design's Test Cases maps to a task"
    location: "project-documents/user/slices/952-slice.review-loops-stop-when-they-are-not-converging.md:275"
  - id: F020
    severity: pass
    category: existing-code
    summary: "P4, P45 and P456 already have the loop shape D4 requires"
    location: "src/squadron/data/pipelines/P4.yaml:23"
  - id: F021
    severity: pass
    category: existing-code
    summary: "`sq runs list --json` already reuses `checkpoint_document`"
    location: "src/squadron/pipeline/run_listing.py:220"
  - id: F022
    severity: pass
    category: existing-code
    summary: "Existing producer round pins keep their values under the corrected rule"
    location: "tests/stats/test_producer_report.py:116"
  - id: F023
    severity: note
    category: correctness
    summary: "Task 9 should flatten `compared_reviews` to the D5 shape"
    location: "project-documents/user/slices/952-slice.review-loops-stop-when-they-are-not-converging.md:165"
  - id: F024
    severity: note
    category: error-handling
    summary: "Task 1 should require the comment that a swallowed exception needs"
    location: "project-documents/user/tasks/952-tasks.review-loops-stop-when-they-are-not-converging.md:64"
  - id: F025
    severity: note
    category: testing
    summary: "Tasks 18 and 20 do not isolate the config"
    location: "tests/conftest.py:86"
  - id: F026
    severity: note
    category: error-handling
    summary: "Counting from `findings` should return `null` when the key is missing, not zeros"
    location: "src/squadron/pipeline/run_outcome.py:101"
  - id: F027
    severity: note
    category: testing
    summary: "The \"counts read from structured_findings\" Test Case is covered only by construction"
    location: "tests/pipeline/parent_conflict_support.py:48"
  - id: F028
    severity: note
    category: coverage
    summary: "Dropping walkthrough step 2 is a deliberate substitution"
    location: "project-documents/user/tasks/952-tasks.review-loops-stop-when-they-are-not-converging.md:307"
  - id: F029
    severity: note
    category: correctness
    summary: "Reading the limit before the accept early return blocks `--decision accept`"
    location: "project-documents/user/tasks/952-tasks.review-loops-stop-when-they-are-not-converging.md:206"
  - id: F030
    severity: pass
    category: coverage
    summary: "Every design Test Case has a task"
    location: "project-documents/user/slices/952-slice.review-loops-stop-when-they-are-not-converging.md:275"
  - id: F031
    severity: pass
    category: sequencing
    summary: "Sequencing, test-after-implementation, and commit markers follow the stated order"
    location: "project-documents/user/tasks/952-tasks.review-loops-stop-when-they-are-not-converging.md:36"
  - id: F032
    severity: pass
    category: coverage
    summary: "Existing-code references check out"
    location: "project-documents/user/tasks/952-tasks.review-loops-stop-when-they-are-not-converging.md:35"
---

# Review: tasks — slice 952

**Verdict:** CONCERNS
**Model:** haiku-xhigh-x2

## Recipe

Recipe `haiku-xhigh-x2`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh, 1 of 2 | review | haiku-xhigh | claude-haiku-5-5 | ok | 17 findings | $0.8932 |
| review haiku-xhigh, 2 of 2 | review | haiku-xhigh | claude-haiku-5-5 | ok | 18 findings | $1.1807 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 14 → 11 findings | $0.0018 |

## Findings

### [CONCERN] Task 11's `loop_rounds` rule undercounts rounds after a second pause

Task 11 counts rounds from the latest loop record's `prior_round_results` (tasks:165, 171; design D3 at slice:140). The executor starts `earlier_rounds` empty in every `_run_loop_rounds` call (executor.py:2005, 2043-2044), so after a resume the latest record holds only the rounds that process ran. Example: a pause before round 2 writes iteration 2 with prior [R1]. The resume runs round 2 and pauses before round 3, writing iteration 3 with prior [R2] and no action results. Task 11's rule gives `loop_rounds` = 1, so `_decide` (replay/outcome.py:129) reports 2 rounds where 3 ran. A resumed run that exhausts (prior [R2], action [R3], iteration 3) reports 3 rounds where 4 ran. `run_outcome._reviews` already derives round numbers from the absolute `iteration` (run_outcome.py:89-90). Count `iteration` when `action_results` is non-empty, and `iteration - 1` when it is empty, floored at 0. That gives every Task 12 value and fixes the resume case. The design's cases (slice:303) use one pause, so they would not catch this.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "Task 11's `loop_rounds` rule undercounts a loop resumed before a later pause" (src/squadron/stats/producer_units.py:183)

Task 11 (task file line 165) counts `prior_round_results` plus one only when `action_results` is non-empty. But `_run_loop_rounds` starts `earlier_rounds` empty and appends only rounds it runs in this process (src/squadron/pipeline/executor.py:2005, 2043-2044). A loop resumed at round 2 and paused before round 3 stores `prior_round_results=[round 2]`, empty `action_results`, and `iteration=3`. The current formula returns 2, which is correct. The rule as written returns 1, a regression for `max` of 3 or more. Design D3 (line 140) has the same arithmetic. Derive the count from the absolute `iteration`: 0 when it is 0, otherwise `iteration - 1` when `action_results` is empty and `iteration` otherwise. Add a resumed-pause case to Task 12 (line 171).

### [CONCERN] Task 4's loader errors hard-code the old key name

`parent_conflict_key_errors` builds its message from `PARENT_CONFLICT_KEY` (loader.py:362) and uses the constant for the field (loader.py:370, 378). Task 4 says to check both keys "with the same two errors ... for each" (tasks:102), and D4 requires each error to name the key (slice:147). Followed literally, a sub-field `on_not_converging` reports "'on_parent_conflict' needs a top-level 'loop:' step" with field `...on_parent_conflict`. The task should say the message and field use the key that was found.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "Task 4's loader rule names the parent-conflict key for the new key's errors" (src/squadron/pipeline/loader.py:362)

Task 4 (line 102) says `parent_conflict_key_errors` checks both keys "with the same two errors ... for each" and only updates the docstring. Today the message is built from `PARENT_CONFLICT_KEY` (line 362), and the field names use it too (lines 370, 378). The error for `on_not_converging` would say `'on_parent_conflict' needs a top-level 'loop:' step` with field `...loop.on_parent_conflict`. D4 requires errors that name the key. Task 5 (line 108) asserts the key appears, so that test would fail. Build the message and field from the key being checked. The existing tests (test_loop_validation.py:449, 476) assert only the substring "needs a top-level 'loop:' step", which survives.

### [CONCERN] A bad `pipeline.document_max_lines` on resume leaves the run `failed` with no failure text

Task 15 lets the `ValueError` propagate (tasks:207), which the plan intends. The CLI's `except BaseException` then calls `finalize(FAILED)` (run.py:461-471). That sets the run status to FAILED and writes no step record (state.py:706-719). `halt_message` is set only for `GitEnvironmentError` (run.py:469), so `failure` in `sq runs wait --json` is all null (run_outcome.py:264-287). Effects: the run is no longer `paused`, so the implicit-resume lookup (run.py:1656) and the monitor's paused branch skip it. The pause record survives and an explicit `--resume` still works, because `FAILED` is resumable (run_listing.py:230). Task 18 (tasks:252) asserts only that the record stays. The task should decide whether the message reaches state and should say the status changes.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "A bad limit on resume leaves the run `failed`, not paused" (src/squadron/cli/commands/run.py:461)

Task 15 (line 207) lets the `ValueError` propagate so the pause record survives. Task 18 (line 252) says the pause "stays in place". But `_run_pipeline_sdk` catches `BaseException` and finalizes the run as `FAILED` with the generic message "Interrupted or unhandled exception" (run.py:461-471). The run's `checkpoint` and step record survive, so an explicit `sq run --resume` still works. But `run_outcome` reports a checkpoint only for `PAUSED` runs (run_outcome.py:74-75), and implicit resume searches `status="paused"` (run.py:1656). So `sq runs wait`, `/sq:monitor` and implicit resume stop showing a pause, and the error text does not name the key. Decide whether that status is acceptable. If it is, Task 18 should assert it and the error should name `pipeline.document_max_lines`.

### [CONCERN] Task 15 passes `prior_outputs` (a dict) to `latest_review`, which takes a sequence

Task 15 says `latest_review(prior_outputs)` at loop entry (tasks:208). `latest_review` takes `Sequence[ActionResult]` and iterates with `reversed`. Passed a dict, it fails pyright, and at runtime `reversed(dict)` yields key strings, so `.action_type` raises on the first loop that sets the key. The existing check passes `list(running_prior.values())` (executor.py:2048). The task should say `latest_review(list(prior_outputs.values()))`.

Reviewer: haiku-xhigh, run 1

### [CONCERN] Task 5's container-test extension fails its own `[error] =` unpacking

`_NESTED_LOOP` has neither `until` nor `commit_each_iteration`. `each` validates its body with each inner step's own `validate()` (steps/collection.py:127), so `LoopStepType.validate` adds D4 errors on field `on_not_converging` (no `until`, no `commit_each_iteration`) alongside the loader's error. The `[error] = [e for e in errors if e.field.endswith(KEY)]` assertion at lines 469-476 then sees three or more errors for the new variant. Task 5 (tasks:110) should give the not-converging variant a nested config that passes D4, or narrow the assertion to the loader's message. A real nested loop would also get duplicate reports for one mistake, which the task should mention.

Reviewer: haiku-xhigh, run 1

### [CONCERN] Task 18 asserts `resolve` does not run, but no fixture configures `resolve`

`conflict_pipeline` has no `resolve` key, and Task 17's fixture spec (tasks:224-228) does not add one. Task 18 (tasks:250) asserts that `resolve` does not run, which cannot fail without a `resolve` config. Task 17's fixture should configure `resolve`, which D4 already requires alongside `commit_each_iteration: true`.

Reviewer: haiku-xhigh, run 1

### [CONCERN] Task 17's cwd test cannot fail, and Task 6 copies the same blind spot

Task 17 (line 238) requires the limit to come from the project config of the run's directory, not the process directory. Line 228 requires `patch_config_paths` for every test. That fixture (tests/conftest.py:86-111) makes `project_config_path` return one fixed file for any argument. `load_config` reads `project_config_path(cwd)` (src/squadron/config/manager.py:100). A reader that wrongly used "." still reads that file, so the assertion passes with the bug. Task 6 (line 120) follows `test_run_spend.py`, which has the same gap. Fix: in this test, patch `squadron.config.manager.project_config_path` with a side effect that maps its argument, and run from a different process directory.

Reviewer: haiku-xhigh, run 2

### [CONCERN] Committing loop tests outside a git repository log an extra WARNING

Any loop with `commit_each_iteration: true` calls `open_ledger`, which calls `read_head(cwd)` (loop_ledger.py:111). Outside a repository that returns `None` (head_stamp.py:27-32), and the ledger logs its own WARNING at line 113. Task 17 (lines 224-242) runs such loops in a plain `tmp_path` and asserts "one WARNING carrying the reason" (line 230). The count will be wrong. Use the `temp_git_repo` fixture (tests/conftest.py:183-196), as test_loop_collapse_executor.py does, and say so in Task 17.

Reviewer: haiku-xhigh, run 2

### [CONCERN] The Task 5 commit ships a key that validates and never pauses

Tasks 3–5 add the key to the grammar, `LoopConfig`, and `_KNOWN_KEYS`. The commit at task file line 113 lands them, but nothing enforces the key until Task 15 (lines 205-216). A pipeline that sets `on_not_converging` validates cleanly and silently never pauses, which is the silent-fallback case the general rules forbid. Move that commit marker to the Part C commit (line 255), or hold the key out of `_KNOWN_KEYS` until then.

Reviewer: haiku-xhigh, run 2

### [CONCERN] On a gate-decided loop the rule compares review counts while `until` reads the gate

`latest_review` returns only `ActionType.REVIEW` results. In `findings-addressed-cycle.yaml`, `until: review.pass` (line 19) is decided by the `settled` gate (lines 38-44), which is the last verdict-bearing action. Under D1 the check would compare the fresh review's verdicts and counts, which the gate does not use. The key could pause as not converging while the gate still wants another round. D4, as the task file lists it (lines 92-96), does not reject a body that decides by a gate. Add a D4 rule rejecting the key when the body contains a gate, or define the check on the gate's verdict.

Reviewer: haiku-xhigh, run 2

### [CONCERN] Task 20 adds an end-to-end test and fixture refactor that no success criterion requires

The design's success criteria (slice lines 240-252) require the key on P4, P45 and P456 and strict validation, which Task 20's first bullets already cover. No design Test Case needs the end-to-end pause. Moving the fakes and fixture out of tests/pipeline/test_parent_conflict_e2e.py (lines 58-151) is refactoring the task does not need. Cut the refactor. If one shipped-pipeline pause test is wanted, write it in the new file with its own fixture.

Reviewer: haiku-xhigh, run 2

### [NOTE] Task 13 does not name the reason source for the implicit-resume prompt

Task 13 takes the implicit prompt's text from Task 7's method (tasks:187). That method returns a `NotConvergingPause`, which has no reason. The reason is the stored `CheckpointState.reason`, which Task 7 leaves unchanged. Name it.

Reviewer: haiku-xhigh, run 1

### [NOTE] Task 15 does not say what happens when the later review has no input file

`review_input_files` returns `[]` when no input is recorded (review_outputs.py:83-88), so `document_path` can be None. Task 15 says to count lines with `asyncio.to_thread` but not what happens with no path. It should say no read is attempted and `document_lines` is null, as the "(no input file recorded)" case at slice:193 implies.

Reviewer: haiku-xhigh, run 1

### [NOTE] Task 9 does not say how `ComparedReview.counts` becomes the D5 JSON shape

D5's example flattens each entry to `{verdict, fail, concern, note, pass}` (slice:166-173). Task 1 defines `ComparedReview` with a nested `counts` dict (tasks:54). The task should say `checkpoint_document` flattens `counts` into each entry.

Reviewer: haiku-xhigh, run 1

### [NOTE] Loop-level coverage is narrower than the design's Test Cases for three edge cases

Slice:295 requires that a missing, directory or non-UTF-8 document at pause time records the pause with a null line count. Task 17 tests only the missing case (tasks:236). Task 2 covers all three at the function level (tasks:82), so the gap is the pause-recording path. Slice:297 requires a negative limit to fail at loop entry. Task 17 tests only 0 (tasks:239). Task 6 covers 0 and negative at the reader level (tasks:120). Task 2 also needs the helper to allow a review with no verdict, which `review_result` (parent_conflict_support.py:48-68) does not.

Reviewer: haiku-xhigh, run 1

### [NOTE] Task 23 says Task 20 covers walkthrough step 2, which it does not

Slice:266-273 makes step 2 part of the demo, but says "when one occurs." Task 20's e2e test covers the checkpoint JSON and the pause (tasks:270). It does not cover exit code 3 from `sq runs wait`, the `sq run` text, or `/sq:monitor`. Say which parts of step 2 are not verified.

Reviewer: haiku-xhigh, run 1

### [NOTE] Task 20's fixture move is the one optional refactor; the file is not overweight

23 tasks and 11 commit points for a nine-decision slice is proportionate, and every test task follows its implementation. Moving the fakes out of `test_parent_conflict_e2e.py` is needed only for the new e2e test. Cut it if the e2e test is cut.

Reviewer: haiku-xhigh, run 1

### [NOTE] Frontmatter `dateUpdated` is after today's date

`dateUpdated: 20261214` is after today's date, 2026-12-13.

Reviewer: haiku-xhigh, run 1

### [PASS] Every line of the design's Test Cases maps to a task

All 31 test-case lines (slice:277-307) map to a named task test. D1–D9 each have an implementing task. The only gap is walkthrough step 2 (see the NOTE above).

Reviewer: haiku-xhigh, run 1

### [PASS] P4, P45 and P456 already have the loop shape D4 requires

P4's loop has `until` and `accept_if` as placeholders that resolve to `review.concerns_or_better`, `commit_each_iteration: true`, a `resolve` block and `on_parent_conflict`. Task 19's edit (add the key beside `on_parent_conflict`) is valid.

Reviewer: haiku-xhigh, run 1

### [PASS] `sq runs list --json` already reuses `checkpoint_document`

Task 9's claim that `sq runs list --json` needs no change is correct.

Reviewer: haiku-xhigh, run 1

### [PASS] Existing producer round pins keep their values under the corrected rule

The pins at lines 116, 150 and 284 use records whose iteration and action results agree, so they hold under Task 11's rule and under the iteration-based fix proposed above.

Reviewer: haiku-xhigh, run 1

### [NOTE] Task 9 should flatten `compared_reviews` to the D5 shape

D5's JSON shows each entry flat: `{verdict, fail, concern, note, pass}`. `ComparedReview` holds `counts: dict[str, int]`, so Task 9 (line 149) should say to flatten it, or the JSON will nest counts under a `counts` key.

Reviewer: haiku-xhigh, run 2

### [NOTE] Task 1 should require the comment that a swallowed exception needs

`document_line_count` catches `OSError` and `UnicodeDecodeError` and returns `None` after a WARNING. General rule (b) requires a comment explaining why swallowing is correct. Task 1 does not ask for one.

Reviewer: haiku-xhigh, run 2

### [NOTE] Tasks 18 and 20 do not isolate the config

`patch_config_paths` is not autouse. Task 17 requires it (line 228), but Tasks 18 (lines 244-253) and 20 (lines 269-271) do not. Without it, `get_config` reads the developer's user config, so a set `pipeline.document_max_lines` could change split advice in those tests. Add the same rule to both.

Reviewer: haiku-xhigh, run 2

### [NOTE] Counting from `findings` should return `null` when the key is missing, not zeros

Task 9 (line 150) says counts come from `severity_counts` over the action's findings. If an older state file lacks the `findings` key, reading it as an empty list yields four zeros, which looks like a real count. The module's rule is that an undeterminable value is `null`. State that an absent key is `null`.

Reviewer: haiku-xhigh, run 2

### [NOTE] The "counts read from structured_findings" Test Case is covered only by construction

The design lists "Counts are read from findings built by the real `structured_findings` (lowercase): same result" (slice line 278). Task 2 (line 69) builds the helper on `review_result`, which runs `structured_findings`, but no test names this case. Add one assertion that counts from that output match the expected counts.

Reviewer: haiku-xhigh, run 2

### [NOTE] Dropping walkthrough step 2 is a deliberate substitution

The design's step 2 is a live pause (slice lines 266-273), and it says "when one occurs". Task 20's test covers the executor path without an LLM. It does not cover `/sq:monitor` or the `sq run` text on a live run. Task 14 covers the text, and nothing covers the monitor's behavior on a live pause. Keep the substitution, and say in the final report that the monitor path is untested end to end.

Reviewer: haiku-xhigh, run 2

### [NOTE] Reading the limit before the accept early return blocks `--decision accept`

Task 15 reads the limit "before any early return (decision accept, skip_if_met)". Design D7 requires reading it at loop entry, before any round. Placing it before the accept return means an operator cannot accept a paused loop while the config value is bad, even though accept runs no round. That fits the fail-explicit rule, but the trade-off should be stated.

Reviewer: haiku-xhigh, run 2

### [PASS] Every design Test Case has a task

I mapped each Test Case line (277-307) to a bullet in Tasks 2, 5, 6, 8, 10, 12, 14, 17 and 18. The two WARNING requirements (slice line 247) are covered by Tasks 2 and 17.

Reviewer: haiku-xhigh, run 2

### [PASS] Sequencing, test-after-implementation, and commit markers follow the stated order

Each implementation task is followed by its tests. Dependencies run in order: `NotConvergingPause` (Task 1) before the state method (Task 7), which Tasks 9, 11, 13 and 16 read. The shipped pipelines get the key only after the executor exists (Task 19). Commit markers are plain lines, not checkboxes.

Reviewer: haiku-xhigh, run 2

### [PASS] Existing-code references check out

I opened each named file, function, constant, test helper and fixture, plus the shipped YAML and docs locations. All exist as described. The existing error text the plan preserves is pinned in test_loop_validation.py:425, and the `loop_rounds` callers are where the plan says.

Reviewer: haiku-xhigh, run 2

### Run Digest

- Response length: 18543 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 199
- Tokens — prompt / cached / cache write / completion / reasoning: 19633845 / 19011517 / 622112 / 307990 / not computed
- Duration: 1368.1 s
- Cost: $2.08
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed

## Resolution

Task numbers in the findings are the old ones. Old Tasks 3–5 (loop key grammar, validation, tests) are now Tasks 12–14, and old Tasks 6–14 are now Tasks 3–11.

- [concern] `loop_rounds` undercounts rounds after a second pause: changed. Task 8 derives the count from the absolute `iteration` (`iteration - 1` when there is no final round, never below 0), Task 9 has a resumed-pause case, and design D3 says the same.
- [concern] Loader errors hard-code the old key name: changed. Task 13 says the message and the field name the key that was found.
- [concern] A bad `pipeline.document_max_lines` on resume leaves the run `failed` with no failure text: changed. Task 15 states this as the accepted result, the same as for a mistyped cost cap: the error names the key, and `sq run --resume` with the value fixed continues from the pause. Task 18 tests it after the run is finalized as `failed`. No state field is added.
- [concern] `prior_outputs` passed to `latest_review`: changed. Task 15 says `latest_review(list(prior_outputs.values()))`.
- [concern] Container-test extension fails its `[error] =` unpacking: changed. Task 14 gives the nested loop `until` and `commit_each_iteration: true`, so only the loader's error remains.
- [concern] `resolve` asserted but not configured: changed. Task 18's accept test gives its loop a `resolve` and asserts that nothing is dispatched.
- [concern] The cwd tests cannot fail: changed. In Tasks 3 and 17 these tests run the process in another directory and patch only `user_config_path`, so the project config path is the real one.
- [concern] Loop tests outside a git repository log an extra WARNING: changed. Task 17's project is a git repository from `temp_git_repo`.
- [concern] A commit ships a key that validates and never pauses: changed. The grammar, validation and their tests moved to Part C and share the executor's commit.
- [concern] Review counts compared while a gate decides `until`: changed. Design D4 and Task 13 reject the key on a loop whose body has a gate; Task 14 and the design's Test Cases cover it.
- [concern] End-to-end test and fixture refactor not required: cut. Task 20 keeps only the shipped-pipeline and composed-loop checks.
- [note] Reason source for the implicit-resume prompt: changed. Task 10 names `CheckpointState.reason`; the old text wrongly said the method supplied it.
- [note] Later review with no input file: no change. Task 15 already allows a path of `None`, and the line count is optional.
- [note] How `ComparedReview.counts` becomes the D5 JSON shape: no change. Task 6 says "in the D5 shape" and Task 7 asserts it key for key.
- [note] Loop-level coverage narrower for three edge cases: no change. Tasks 2 and 3 cover each case at the function the loop calls.
- [note] Task 23 says Task 20 covers walkthrough step 2: changed. Task 23 now says what Tasks 17 and 11 cover and that `/sq:monitor` on a live pause stays unverified.
- [note] Task 20's fixture move is optional: cut with the end-to-end test.
- [note] `dateUpdated` is after today's date: changed to 20261213.
- [pass] Every line of the design's Test Cases maps to a task: no change needed.
- [pass] P4, P45 and P456 already have the loop shape D4 requires: no change needed. Their loop bodies have no gate, so the new D4 rule accepts them too.
- [pass] `sq runs list --json` already reuses `checkpoint_document`: no change needed.
- [pass] Existing producer round pins keep their values: no change needed.
- [note] Flatten `compared_reviews` to the D5 shape: no change, for the reason given above.
- [note] Comment for a swallowed exception: no change. The project's Python rules already require it.
- [note] Tasks 18 and 20 do not isolate the config: changed in part. Task 17's rule now covers every test built on its pipeline, Task 18's included. Task 20 no longer runs a loop.
- [note] `counts` should be `null` when `findings` is missing: no change. Task 6 reports `null` when the stored findings cannot be counted.
- [note] The `structured_findings` Test Case is covered only by construction: no change. Task 2's counts assertion runs on findings the real `structured_findings` built.
- [note] Dropping walkthrough step 2 is a deliberate substitution: kept. Task 23 names the unverified part.
- [note] Reading the limit before the accept return blocks `--decision accept`: no change. Design D7 reads the limit at loop entry, and the error names the key to fix.
- [pass] Every design Test Case has a task: no change needed.
- [pass] Sequencing, test-after-implementation and commit markers: no change needed.
- [pass] Existing-code references check out: no change needed.
