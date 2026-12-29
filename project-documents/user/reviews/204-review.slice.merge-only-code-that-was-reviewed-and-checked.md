---
docType: review
layer: project
reviewType: slice
slice: merge-only-code-that-was-reviewed-and-checked
projectRules: [general.md]
project: squadron
verdict: FAIL
verdictSource: derived
sourceDocument: project-documents/user/slices/204-slice.merge-only-code-that-was-reviewed-and-checked.md
aiModel: haiku-xhigh-x2
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20261228
dateUpdated: 20261228
reviewedSha: e10f7b939347defedbe4c94c5277c9e810f2cb3d
reviewedBlob: 258c68267875fa11f877e1d5a4e8e8b614d0d1e9
reviewedBlobCurrent: false
parentBlob: 35aff77a6fc2b5a9e4fcf71de361abbd93762bd9
parentBlobCurrent: false
injected:
  - key: input
    path: "project-documents/user/slices/204-slice.merge-only-code-that-was-reviewed-and-checked.md"
    chars: 26474
    sha256: ae425010a3db63c76ad9a20922e7e5e613de083ab928c5eaca1cd699cad45be8
    whole: true
  - key: against
    path: "project-documents/user/architecture/180-arch.pipeline-intelligence.md"
    chars: 40033
    sha256: f435abc844bd2e8c3f820fd23cd13f6c99d5e1270e0e0344d31a8e62bc931a70
    whole: true
filesRead:
  - "project-documents/user/architecture/180-slices.pipeline-intelligence.md"
  - "src/squadron/review/git_utils.py"
  - "src/squadron/pipeline/actions/review_rounds.py"
  - "src/squadron/data/templates/code.yaml"
  - "src/squadron/data/pipelines/P6.yaml"
  - "src/squadron/pipeline/loop_config.py"
  - "src/squadron/pipeline/executor.py"
  - "src/squadron/pipeline/actions/branch.py"
  - "src/squadron/pipeline/steps/branch.py"
  - "src/squadron/pipeline/branch_ops.py"
  - "src/squadron/pipeline/loop_accept.py"
  - "src/squadron/pipeline/actions/review_round_finish.py"
  - "src/squadron/pipeline/actions/review.py"
  - ".squadron.toml"
  - "src/squadron/config/manager.py"
  - "tests/pipeline/test_builtin_pipelines.py"
  - "tests/pipeline/test_branch_when.py"
  - "src/squadron/cli/commands/branch_run.py"
  - "src/squadron/core/process_runner.py"
  - "src/squadron/review/template_inputs.py"
  - "src/squadron/cli/commands/review.py"
  - "src/squadron/pipeline/actions/review_outputs.py"
  - "scripts/test-parallel"
  - "src/squadron/pipeline/dispatch_keys.py"
  - "src/squadron/pipeline/until.py"
  - "src/squadron/pipeline/batch_report.py"
  - "src/squadron/pipeline/pause_hook.py"
  - "src/squadron/config/keys.py"
  - "src/squadron/cli/commands/run.py"
  - "src/squadron/review/saved_review.py"
  - "tests/pipeline/steps/test_branch.py"
  - "src/squadron/data/pipelines/P56.yaml"
searches:
  - "grep def (_snapshot_working_tree|snapshot_working_tree|changed_paths|resolve_slice_diff_range|resolve_round|stamp_range_end|_catch_up|_require_checked_tasks|merge_slice_branch|update_slice_branch|_execute_loop_step|latest_review|list_review_files)\\b in /Users/manta/source/repos/manta/squadron"
  - "grep DOCS_ROOT|DEVLOG_FILE|GitStateUnknownError|pmAccepted|reviewedSha|on_pause_command|GIT_DIR|squadron-checks|reviewedTree in /Users/manta/source/repos/manta/squadron/src"
  - "list_files **/data/pipelines/*.yaml in /Users/manta/source/repos/manta/squadron/src"
  - "list_files project-documents/user/slices/*954* in /Users/manta/source/repos/manta/squadron"
  - "grep ^\\s*[-*]?\\s*\\*?\\*?(204|954)\\b|\\b204\\b.*slice|\\b954\\b in /Users/manta/source/repos/manta/squadron/project-documents/user/architecture/180-slices.pipeline-intelligence.md"
  - "grep ^(async )?def (_snapshot_working_tree|snapshot_working_tree|changed_paths|resolve_slice_diff_range|resolve_round|stamp_range_end|_catch_up|_require_checked_tasks|merge_slice_branch|update_slice_branch|_execute_loop_step|latest_review|is_ancestor|enter_slice_branch)\\b in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep 204|954|reviewedTree|merge only|merge-only in /Users/manta/source/repos/manta/squadron/project-documents/user/architecture/180-slices.pipeline-intelligence.md"
  - "grep ^(\\s*#+ .*|.*\\b20[0-9]\\b.*)$ in /Users/manta/source/repos/manta/squadron/project-documents/user/architecture/180-slices.pipeline-intelligence.md"
  - "grep _snapshot_working_tree|snapshot_working_tree in /Users/manta/source/repos/manta/squadron"
  - "grep resolve_slice_diff_range|resolve_round\\(|stamp_range_end\\(|_execute_loop_step\\(|latest_review\\( in /Users/manta/source/repos/manta/squadron/src"
  - "grep def round_exclusions|def range_end|DOCS_ROOT|DEVLOG|ROUND_EXCLUDE|def is_reviewable|_EXCLUDE|diff_exclude_patterns|reviewable|nothing reviewable|hidden in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep def round_exclusions|def range_end|_ROUND_EXCLUS|ROUND_EXCL|def changed_lines in /Users/manta/source/repos/manta/squadron/src/squadron/review/rounds"
  - "grep op:\\s*merge|branch:|accept-threshold|merge|on_exhaust|pass-threshold|review-model|max-revisions in /Users/manta/source/repos/manta/squadron/src/squadron/data/pipelines"
  - "grep op:\\s*merge|op:\\s*enter|\\\"merge\\\"|'merge'|MERGE in /Users/manta/source/repos/manta/squadron"
  - "grep action\\.success|until.*action|\"action\\.|on_exhaust</feedback|VALID_UNTIL|UNTIL_|feedback in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline"
  - "grep def _loop_exhaust_result|def _loop_accept_decision_result|def _execute_step_once|WHEN_KEY|evaluate_when|\\\"when\\\"|when_cond|skipped|def success|success: bool|def _loop_skip_result in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline"
  - "grep _stamp_range_end|stamp_range_end|RANGE_END_KEY|reviewed_sha|reviewedSha|def _save|def save_review|persist_review|review_range_end in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "list_files src/squadron/**/{code_content,checks,merge_gate,checks_run,branch_run,loop_accept}.py in /Users/manta/source/repos/manta/squadron"
  - "list_files {.squadron.toml,CHANGELOG.md,docs/PIPELINES.md,scripts/test-parallel,DEVLOG.md} in /Users/manta/source/repos/manta/squadron"
  - "grep CHECKS|\"checks|checks\\.|StepTypeName\\.|class StepTypeName in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep def _merge_message|Closes|awaits_human|def record_decision_accept|def _record_accept|pmAccepted|PM_ACCEPTED_KEY|def latest_review|def _loop_exhaust_result|verdict.*exhaust|exhausted.*verdict in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline"
  - "grep def _unreviewed_round|async def _unreviewed_round|no_reviewer_result\\(|EMPTY_ROUND_NOTE|def open_check|async def open_check in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline"
  - "grep class ConfigType|ConfigType\\.|def _coerce|def coerce|def parse_value|def set_config|def get_config|str_list|list\\[str\\]|TOML array|isinstance\\(value, list|tomllib|tomli|def _validate in /Users/manta/source/repos/manta/squadron/src/squadron/config"
  - "grep merge_slice_branch|BranchOp\\.MERGE|op.*merge|\\\"merge\\\"|_snapshot_working_tree|resolve_slice_diff_range|changed_paths\\(|five pipelines|P456.*P6|BRANCH_PIPELINES|MERGE_PIPELINES in /Users/manta/source/repos/manta/squadron/tests"
  - "grep def test_|pipelines|\\bP6\\b|implement-plan in /Users/manta/source/repos/manta/squadron/tests/pipeline/test_builtin_pipelines.py"
  - "grep \\.params ==|params == \\{|assert .*params\\b.*== in /Users/manta/source/repos/manta/squadron/tests"
  - "grep ^def test_|^async def test_|merge_slice_branch\\(|MergeOutcome\\.|assert result\\.outcome|outcome == in /Users/manta/source/repos/manta/squadron/tests/pipeline/test_branch_merge.py"
  - "grep merge_slice_branch|op.*merge|\\\"merge\\\"|MERGED|outcome|_merge|merge step|review\\.md|reviews/ in /Users/manta/source/repos/manta/squadron/tests/pipeline/test_code_pipelines_branching.py"
  - "grep expand\\(|len\\(.*expand|== \\[\\(ActionType\\.BRANCH|ActionType\\.BRANCH, \\{ in /Users/manta/source/repos/manta/squadron/tests/pipeline"
  - "grep def slice_review_stem|def slice_review_path|review.code|def review_stem|\\{index\\}-review|f\"\\{.*\\}-review in /Users/manta/source/repos/manta/squadron/src/squadron/review/persistence.py"
  - "grep StepTypeName|ActionType\\)|list\\(ActionType|set\\(ActionType|registered_|known_step|step_types\\(\\)|ACTION_TYPES|sorted\\(ActionType in /Users/manta/source/repos/manta/squadron/tests"
  - "grep merge|_branch|BRANCH in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/prompt_renderer.py"
  - "grep shlex|start_new_session|killpg|getpgid|process group|create_subprocess|subprocess\\.run|Popen in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep dry.run|--decision|--resume in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/run.py"
  - "grep pyright|ruff|\\[tool\\.pyright\\]|\\[tool\\.ruff in /Users/manta/source/repos/manta/squadron/pyproject.toml"
  - "grep ruff_cache|pytest_cache|pycache|\\.pyright|\\.venv|coverage|\\.env|squadron-checks|^\\*\\.pyc in /Users/manta/source/repos/manta/squadron/.gitignore"
  - "grep ^\\s{2}(model|review-model|code-review-model|accept-threshold|merge|pass-threshold): in /Users/manta/source/repos/manta/squadron/src/squadron/data/pipelines"
  - "grep \\\"config\\\"|config_app|def config_set|project: bool|--project in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands"
  - "grep step_failed|branch_conflict|review_unresolved|class FlagKind|STEP_FAILED|BRANCH_CONFLICT|REVIEW_UNRESOLVED in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep LOOP_KEY|\\\"loop\\\"|'loop'|loop_key in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline"
  - "grep MERGE_HEAD|merge --abort|def verify_git_state|def dirty_paths in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline"
  - "grep ^from squadron\\.pipeline|^import squadron\\.pipeline in /Users/manta/source/repos/manta/squadron/src/squadron/review"
  - "grep importlinter|import-linter|\\[tool\\.importlinter|forbidden|layers in /Users/manta/source/repos/manta/squadron/pyproject.toml"
  - "grep merge|accept in /Users/manta/source/repos/manta/squadron/tests/cli/test_branch_run.py"
  - "grep changed_paths|resolve_slice_diff_range in /Users/manta/source/repos/manta/squadron/tests/review/test_git_utils.py"
  - "grep def test_.*merge|merge.*\\(|assert .*merge in /Users/manta/source/repos/manta/squadron/tests/cli/test_branch_run.py"
  - "grep def test_.*(changed|diff_range|resolve_slice) in /Users/manta/source/repos/manta/squadron/tests/review/test_git_utils.py"
  - "grep 204|954|merge-only|reviewed-and-checked in project-documents/user/architecture/180-slices.pipeline-intelligence.md"
  - "list_files src/squadron/review/*.py in ."
  - "list_files src/squadron/pipeline/**/*.py in ."
  - "list_files src/squadron/data/pipelines/* in ."
  - "grep _snapshot_working_tree|snapshot_working_tree|changed_paths|resolve_slice_diff_range in /Users/manta/source/repos/manta/squadron"
  - "grep _snapshot_working_tree|snapshot_working_tree|def changed_paths|_changed_paths|def resolve_slice_diff_range in /Users/manta/source/repos/manta/squadron"
  - "grep stamp_range_end|reviewedSha|reviewedTree|pmAccepted|providerFailure|provider_failure in /Users/manta/source/repos/manta/squadron/src"
  - "grep resolve_round\\(|round_plan=|round_scope|_unreviewed_round\\(|def _review_inputs|is_later|reviewable_files|whole_range in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/actions/review.py"
  - "grep def _execute_loop_step|on_exhaust|\"when\"|WHEN|def _when|skipped|loop_state|prior_outputs|until|exhaust in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/executor.py"
  - "grep feedback|\"review\"|FEEDBACK|def _feedback in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/actions/dispatch.py"
  - "grep class ExitCode|CONFIG_KEY|checkpoint|fail|skip|on_exhaust in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/loop_config.py"
  - "grep def evaluate_condition|action\\.success|ACTION_SUCCESS|UntilCondition|class .*Until in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline"
  - "grep def success|class ActionResult|class ActionStatus|SKIPPED|skipped in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/models.py"
  - "grep FAIL_KINDS|class FlagKind|BRANCH_CONFLICT|STEP_FAILED|REVIEW_UNRESOLVED|branch_conflict|review_unresolved|step_failed in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep DOCS_ROOT\\s*=|DEVLOG_FILE\\s*=|on_pause_command|shlex|class FlagKind|pipeline\\.on_pause_command in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "list_files {.squadron.toml,scripts/test-parallel*,docs/PIPELINES.md,CHANGELOG.md,src/squadron/cli/commands/branch_run.py,src/squadron/cli/commands/checks_run.py,src/squadron/config/*.py,src/squadron/pipeline/actions/branch.py,src/squadron/pipeline/prompt_renderer.py} in /Users/manta/source/repos/manta/squadron"
  - "grep op: merge|op: enter|branch: in /Users/manta/source/repos/manta/squadron/src/squadron/data/pipelines"
  - "grep class .*Type|class ConfigKey|kind:|value_type|ValueKind|def set_value|def validate|list\\[str\\]|TOML|tomllib|def _coerce|def parse_value in /Users/manta/source/repos/manta/squadron/src/squadron/config"
  - "grep sq config set|config set|def _set|def set_key|def set\\( in /Users/manta/source/repos/manta/squadron/src/squadron/cli"
  - "grep --project|project:|set_config\\(|def config_set|ValueError in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/config.py"
  - "grep @.*command|def |typer.Option\\(|typer.Argument\\(|lock|run_lock|acquire in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/branch_run.py"
  - "grep \"--diff\"|\"--decision\"|\"--json\"|\"--commit\"|\"--accept\"|\"show\"|reviewSha|def review_show|def review_code|diff_range|resolve_slice_diff_range in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/review.py"
  - "grep --decision|record_decision_accept|decision in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/run.py"
  - "grep def _loop_accept_decision_result|ACCEPT_DECISION|def _loop_skip_result|def record_decision_accept in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline"
  - "list_files project-documents/user/reviews/*-review.code.*.md in /Users/manta/source/repos/manta/squadron"
  - "grep op: merge|op=BranchOp.MERGE|BranchOp\\.MERGE|\"merge\"\\]|\\bALREADY\\b|MergeOutcome\\.ALREADY in /Users/manta/source/repos/manta/squadron/tests"
  - "grep reviewedSha:|merge: slice|loop exhausted at|exhausted at|prior_rounds|five pipelines|P6.*P56|_SLICE_PIPELINES|SLICE_PIPELINES|P56|P456 in /Users/manta/source/repos/manta/squadron/tests"
  - "grep def test_.*(independent|isolat|not_see|earlier_round|prior_round|sees) in /Users/manta/source/repos/manta/squadron/tests/pipeline"
  - "grep MergeOutcome|ALREADY|message|--no-ff|log -1|%B|subject|assert .*== \"merge|op: merge|review|accept in /Users/manta/source/repos/manta/squadron/tests/pipeline/test_branch_merge.py"
  - "grep P6|P56|P456|implement|implement-plan|five|merge|MERGE|branch in /Users/manta/source/repos/manta/squadron/tests/pipeline/test_builtin_pipelines.py"
  - "grep _CODE_REVIEWER_PARAM\\s*[:=]|_DOCUMENT_REVIEWER_PARAM\\s*[:=]|\"P56\":|\"P456\":|\"P6\":|\"implement\":|\"implement-plan\": in /Users/manta/source/repos/manta/squadron/tests/pipeline/test_builtin_pipelines.py"
  - "grep known_keys|accepts|unknown key|when|BranchOp|merge|sorted\\( in /Users/manta/source/repos/manta/squadron/tests/pipeline/steps/test_branch.py"
  - "grep merge_slice_branch\\(|enter_slice_branch\\(|_catch_up\\(|latest_review\\( in /Users/manta/source/repos/manta/squadron"
  - "grep \"loop\"|LOOP_KEY|\"fix\"|FIX_KEY|known_keys|_ALLOWED in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline"
  - "grep loop|sub-field|sub_field|LOOP in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/steps/__init__.py"
  - "grep async def _execute_step_once|async def _run_expanded|for .* in .*expand|if not .*success|break$|\\.success:|not action_result\\.success|action_result\\.success in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/executor.py"
  - "grep _branch|BranchOp|BRANCH|loop|#145|def _render_branch|_render_loop in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/prompt_renderer.py"
  - "grep DEVLOG_FILE|DEVLOG.md in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline"
  - "grep def review_show|\"show\"|command\\(\"show\" in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/review.py"
  - "grep review.*show|\"show\"|def show in /Users/manta/source/repos/manta/squadron/src/squadron/cli"
  - "grep reviewedSha|reviewed_sha in /Users/manta/source/repos/manta/squadron/tests"
  - "grep json|reviewed|frontmatter|SavedReview|def |to_dict|asdict in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/review_show.py"
  - "grep op: merge|op: enter in /Users/manta/source/repos/manta/squadron/tests/pipeline/fixtures/pipelines/slice.yaml"
  - "grep def test_.*(loop|round).*(prior|see|isolat|earlier|result)|prior_outputs.*iteration|iteration.*prior_outputs in /Users/manta/source/repos/manta/squadron/tests/pipeline"
  - "grep dry.run|\"--dry-run\" in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/run.py"
  - "grep ruff|pyright|pytest-xdist|xdist|\\[tool\\.pyright\\]|timing|live_docker in /Users/manta/source/repos/manta/squadron/pyproject.toml"
  - "grep max: |max:|review-model|code-review-model|accept-threshold|pass-threshold in /Users/manta/source/repos/manta/squadron/src/squadron/data/pipelines/P6.yaml"
  - "grep def resume_iteration_for|def _degenerate_start_iteration_result|def _resume_iteration|start_iteration\\s*=|exhausted in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline"
  - "grep def _resume_start_iteration|def resume_iteration_for|def _degenerate_start_iteration_result in /Users/manta/source/repos/manta/squadron/src"
  - "grep reviewedSha in /Users/manta/source/repos/manta/squadron/tests/review/test_persistence.py"
  - "grep ^from squadron\\.pipeline|^import squadron\\.pipeline|from squadron\\.pipeline in /Users/manta/source/repos/manta/squadron/src/squadron/review"
  - "grep ^from squadron\\.(review|integrations|pipeline)|^import squadron in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/commit_plan.py"
turns: 159
promptTokens: 15288363
cachedTokens: 14699726
cacheWriteTokens: 588459
completionTokens: 340213
durationSeconds: 1419.5
costUsd: 1.888893
runId: run-20261229-p456-c3b3eb54
squadronVersion: 0.26.10
findings:
  - id: F001
    severity: concern
    category: architecture
    summary: "Grammar changes fall outside the architecture's stated boundary"
    location: "project-documents/user/slices/204-slice.merge-only-code-that-was-reviewed-and-checked.md:268-271"
    conflictsWith: "project-documents/user/architecture/180-arch.pipeline-intelligence.md"
  - id: F002
    severity: concern
    category: proportionality
    summary: "The standalone `checks:` step type has no consumer in this slice"
    location: "project-documents/user/slices/204-slice.merge-only-code-that-was-reviewed-and-checked.md:98-99"
  - id: F003
    severity: concern
    category: interfaces
    summary: "`changed_paths` is not the helper the design needs"
    location: "project-documents/user/slices/204-slice.merge-only-code-that-was-reviewed-and-checked.md:79"
  - id: F004
    severity: concern
    category: architecture
    summary: "`update` stages the whole tree, against the architecture's staging rule"
    location: "project-documents/user/slices/204-slice.merge-only-code-that-was-reviewed-and-checked.md:124"
  - id: F005
    severity: concern
    category: layering
    summary: "The excluded-path list reaches across layers and is a third definition"
    location: "project-documents/user/slices/204-slice.merge-only-code-that-was-reviewed-and-checked.md:157"
  - id: F006
    severity: concern
    category: config
    summary: "Config: the write path and the list type are unspecified"
    location: "project-documents/user/slices/204-slice.merge-only-code-that-was-reviewed-and-checked.md:195"
  - id: F007
    severity: concern
    category: failure-modes
    summary: "The failure table has no row for a provider failure in the difference review"
    location: "project-documents/user/slices/204-slice.merge-only-code-that-was-reviewed-and-checked.md:297-306"
  - id: F008
    severity: concern
    category: tests
    summary: "The test plan omits existing merge tests that this design breaks"
    location: "project-documents/user/slices/204-slice.merge-only-code-that-was-reviewed-and-checked.md:379-384"
  - id: F009
    severity: concern
    category: tests
    summary: "Existing pins break: params dict, branch-step validation and expansion, and a private import"
    location: "project-documents/user/slices/204-slice.merge-only-code-that-was-reviewed-and-checked.md:264-266"
  - id: F010
    severity: fail
    category: correctness
    summary: "The difference review reviews the target's files, because 954's round range overrides the synthetic tree"
    location: "src/squadron/pipeline/actions/review_rounds.py:201"
  - id: F011
    severity: concern
    category: proportionality
    summary: "The merge is built as a branch-step expansion where the 194 loop body already fits"
    location: "project-documents/user/slices/204-slice.merge-only-code-that-was-reviewed-and-checked.md:264-270"
  - id: F012
    severity: concern
    category: state
    summary: "\"No unreviewed files\" has two outcomes, and one contradicts D7"
    location: "project-documents/user/slices/204-slice.merge-only-code-that-was-reviewed-and-checked.md:130"
  - id: F013
    severity: concern
    category: state
    summary: "Skipped actions' success is undefined, and the loop's exit depends on it"
    location: "project-documents/user/slices/204-slice.merge-only-code-that-was-reviewed-and-checked.md:138"
  - id: F014
    severity: concern
    category: state
    summary: "An already-merged branch does not reach the stated failure"
    location: "project-documents/user/slices/204-slice.merge-only-code-that-was-reviewed-and-checked.md:240-241"
  - id: F015
    severity: concern
    category: state
    summary: "A kill during the merge leaves MERGE_HEAD with no resume path"
    location: "project-documents/user/slices/204-slice.merge-only-code-that-was-reviewed-and-checked.md:306"
  - id: F016
    severity: concern
    category: duplication
    summary: "A second subprocess runner duplicates `core/process_runner.py`"
    location: "project-documents/user/slices/204-slice.merge-only-code-that-was-reviewed-and-checked.md:96"
  - id: F017
    severity: concern
    category: integration
    summary: "The tree a review records has no stated derivation or resolution site for whole-slice reviews"
    location: "src/squadron/pipeline/actions/review.py:353-355"
  - id: F018
    severity: concern
    category: sequence
    summary: "`--decision accept` on the merge step is refused by the CLI"
    location: "src/squadron/cli/commands/run.py:377-386"
  - id: F019
    severity: concern
    category: integration
    summary: "`merge_slice_branch` gets a new input, and its callers and the already-merged path are not listed"
    location: "src/squadron/pipeline/branch_ops.py:319"
  - id: F020
    severity: concern
    category: integration
    summary: "The merge step must use each pipeline's code-reviewer param"
    location: "project-documents/user/slices/204-slice.merge-only-code-that-was-reviewed-and-checked.md:259"
  - id: F021
    severity: note
    category: dependencies
    summary: "954 is a dependency the slice plan does not list"
    location: "project-documents/user/slices/204-slice.merge-only-code-that-was-reviewed-and-checked.md:7-9"
  - id: F022
    severity: note
    category: docs
    summary: "Merge-step param names are not stated per pipeline"
    location: "project-documents/user/slices/204-slice.merge-only-code-that-was-reviewed-and-checked.md:254-262"
  - id: F023
    severity: note
    category: docs
    summary: "`data/pipelines/example.yaml` will fail validation after this change and is not in the CHANGED list"
    location: "project-documents/user/slices/204-slice.merge-only-code-that-was-reviewed-and-checked.md:115"
  - id: F024
    severity: note
    category: interfaces
    summary: "The prompt-only `--accept` option is missing from the CHANGED list"
    location: "project-documents/user/slices/204-slice.merge-only-code-that-was-reviewed-and-checked.md:113"
  - id: F025
    severity: note
    category: interfaces
    summary: "`update_slice_branch()` is labelled CHANGED but does not exist"
    location: "project-documents/user/slices/204-slice.merge-only-code-that-was-reviewed-and-checked.md:101"
  - id: F026
    severity: note
    category: interfaces
    summary: "The gate's review-file lookup is not specified"
    location: "project-documents/user/slices/204-slice.merge-only-code-that-was-reviewed-and-checked.md:234"
  - id: F027
    severity: note
    category: architecture
    summary: "The design adds a catch-up trigger that the architecture does not list"
    location: "project-documents/user/slices/204-slice.merge-only-code-that-was-reviewed-and-checked.md:126"
  - id: F028
    severity: note
    category: proportionality
    summary: "Prose and duplication that can be cut"
    location: "project-documents/user/slices/204-slice.merge-only-code-that-was-reviewed-and-checked.md:50-60"
  - id: F029
    severity: note
    category: tests
    summary: "Test Cases lack one-line entries for likely edge cases"
    location: "project-documents/user/slices/204-slice.merge-only-code-that-was-reviewed-and-checked.md:392-413"
  - id: F030
    severity: note
    category: interfaces
    summary: "The no-commands WARNING names no hook"
    location: "project-documents/user/slices/204-slice.merge-only-code-that-was-reviewed-and-checked.md:198"
  - id: F031
    severity: note
    category: state
    summary: "\"Which also names reviewedTree\" is unclear"
    location: "project-documents/user/slices/204-slice.merge-only-code-that-was-reviewed-and-checked.md:281"
  - id: F032
    severity: note
    category: sequence
    summary: "The resume of an exhausted loop runs one more attempt at the last round"
    location: "project-documents/user/slices/204-slice.merge-only-code-that-was-reviewed-and-checked.md:408"
  - id: F033
    severity: note
    category: callers
    summary: "The `latest_review` change is global"
    location: "src/squadron/pipeline/actions/review_outputs.py:64-69"
  - id: F034
    severity: note
    category: integration
    summary: "Already-merged detection does not say how the merge commit is found"
    location: "project-documents/user/slices/204-slice.merge-only-code-that-was-reviewed-and-checked.md:240"
  - id: F035
    severity: note
    category: flags
    summary: "Gate refusals have no stated flag kind"
    location: "project-documents/user/slices/204-slice.merge-only-code-that-was-reviewed-and-checked.md:273"
  - id: F036
    severity: note
    category: definitions
    summary: "\"Count as code\" names two different sets"
    location: "project-documents/user/slices/204-slice.merge-only-code-that-was-reviewed-and-checked.md:90"
  - id: F037
    severity: note
    category: implementation
    summary: "The process-group kill needs `Popen`, not `subprocess.run`"
    location: "project-documents/user/slices/204-slice.merge-only-code-that-was-reviewed-and-checked.md:194"
  - id: F038
    severity: note
    category: proportionality
    summary: "The prompt-only remedy reviews the whole slice, not the difference"
    location: "project-documents/user/slices/204-slice.merge-only-code-that-was-reviewed-and-checked.md:295"
  - id: F039
    severity: note
    category: architecture-doc
    summary: "The architecture's Git-Mutating section does not list the merge-time catch-up"
    location: "project-documents/user/slices/204-slice.merge-only-code-that-was-reviewed-and-checked.md:126"
  - id: F040
    severity: note
    category: concurrency
    summary: "`sq _branch update` and `merge` take no per-checkout lock"
    location: "project-documents/user/slices/204-slice.merge-only-code-that-was-reviewed-and-checked.md:113"
  - id: F041
    severity: note
    category: accuracy
    summary: "The Value example is not what the close-out prompt does"
    location: "project-documents/user/slices/204-slice.merge-only-code-that-was-reviewed-and-checked.md:45"
  - id: F042
    severity: note
    category: logic
    summary: "A catch-up conflict is retried three times with the same result"
    location: "project-documents/user/slices/204-slice.merge-only-code-that-was-reviewed-and-checked.md:274"
  - id: F043
    severity: note
    category: definitions
    summary: "\"The code differs\" in the no-change-by-commands rule should use D1's exclusions"
    location: "project-documents/user/slices/204-slice.merge-only-code-that-was-reviewed-and-checked.md:226"
  - id: F044
    severity: note
    category: docs
    summary: "The shipped example teaches the bare merge form that D6 rejects"
    location: "project-documents/user/slices/204-slice.merge-only-code-that-was-reviewed-and-checked.md:266"
  - id: F045
    severity: note
    category: architecture
    summary: "The merge fix loop sends all review findings to the model, with no triage"
    location: "project-documents/user/slices/204-slice.merge-only-code-that-was-reviewed-and-checked.md:267"
  - id: F046
    severity: pass
    category: uncategorized
    summary: "Scope matches the plan entry"
    location: "project-documents/user/slices/204-slice.merge-only-code-that-was-reviewed-and-checked.md:32"
  - id: F047
    severity: pass
    category: uncategorized
    summary: "Most existing-code claims check out"
    location: "project-documents/user/slices/204-slice.merge-only-code-that-was-reviewed-and-checked.md:79-82"
---

# Review: slice — slice 204

**Verdict:** FAIL
**Model:** haiku-xhigh-x2

## Recipe

Recipe `haiku-xhigh-x2`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh, 1 of 2 | review | haiku-xhigh | claude-haiku-5-5 | ok | 27 findings | $0.9506 |
| review haiku-xhigh, 2 of 2 | review | haiku-xhigh | claude-haiku-5-5 | ok | 30 findings | $0.9343 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 30 → 20 findings | $0.0040 |

## Findings

### [CONCERN] Grammar changes fall outside the architecture's stated boundary

Architecture 180 (line 730) keeps 140's grammar out of scope "beyond the general batch-pipeline pieces added by 194–197". This slice adds a new step type (lines 98-99), `accept` on a branch step (266), `feedback: merge` (267), `when` honored on any action (271), and loop rounds that see each other's results (269). None of these is one of the 194–197 pieces. Either the architecture names this slice as an extension (a PM decision), or the grammar additions shrink as the findings below suggest.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "The engine grammar changes go beyond the architecture's stated scope" (project-documents/user/slices/204-slice.merge-only-code-that-was-reviewed-and-checked.md:99)

The architecture limits changes to 140's grammar to the batch-pipeline slices 194–197, with 202 extending the engine for planning loops (180-arch lines 40, 52, 730). This design adds a `checks:` step type (line 99), `when` on any action (line 108), `feedback: merge` (line 107), required `review`/`accept` on branch merge (line 266), loop rounds that see earlier results, and exhaust and flag changes (lines 268-274). None of that is assigned to 204 in the architecture. Bringing the design back in line would change this slice's scope, or amend the architecture's Out of Scope bullet. The PM has to choose, and the design should say which.

### [CONCERN] The standalone `checks:` step type has no consumer in this slice

In this slice the checks action runs only inside the merge expansion (data flow line 127, expansion line 264). No pipeline here writes a bare `checks:` step. The only other reference is "usable in any pipeline" (line 312). Cut `steps/checks.py` and its registration, and keep `actions/checks.py`, which the merge expansion and `sq _checks` use. The plan's "new step" (slice plan entry 20(b)) is met by the merge expansion.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "The checks step type and `CommandResult.duration_s` have no consumer" (project-documents/user/slices/204-slice.merge-only-code-that-was-reviewed-and-checked.md:99)

The `checks:` step type (line 99, provided at line 312) is used by no pipeline in this slice. All five pipelines get checks through the merge step's expansion. The plan's "A new step" (180-slices line 71) is met by the checks action inside the merge step, so the standalone type should be cut, or given a named consumer. `duration_s` (line 214) is written, but no decision reads it: the gate uses status, tree and commands. Cut it unless someone reads it. The design is about 20 files and nine decisions for effort 3/5 (line 431). Name which parts can follow in a later slice.

### [CONCERN] `changed_paths` is not the helper the design needs

Interfaces Required lists `changed_paths` as an existing helper to reuse. The existing `changed_paths(diff, cwd, exclude_patterns)` (`src/squadron/review/git_utils.py:644-657`) takes one range string, passes no `--no-renames`, and uses cwd-relative pathspecs (`.`, `:!pattern`). D1 (lines 156-158) needs a two-tree comparison with `--no-renames` and repo-root pathspecs. Under git's default rename detection, `--name-only` lists only the new name, so Test Case 397 ("both names are unreviewed") would fail. Add a tree-to-tree function and leave `changed_paths` alone, since `resolve_round` (`src/squadron/pipeline/actions/review_rounds.py:202-204`) depends on it.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "`changed_paths` does not do what D1 needs" (src/squadron/review/git_utils.py:651-653)

The design lists `changed_paths` as the interface for the unreviewed comparison (line 79). D1 requires `git diff --name-only --no-renames` with root-anchored pathspecs (lines 156-158). The existing function runs `git diff --name-only <diff>` with no `--no-renames`. Under `diff.renames`, a renamed file shows only its new name, so the old name is never unreviewed and test case 397 cannot pass. With exclusions it passes `.` and `:!pattern`, which git resolves relative to the cwd, so a project in a subdirectory is compared only below that directory. Add a new function in `code_content.py` that uses `--no-renames` and `:(top)` pathspecs, and leave `changed_paths` for its existing callers (review_rounds.py:202 and the guard in git_utils.py:679-698).

### [CONCERN] `update` stages the whole tree, against the architecture's staging rule

"Commit what the fix left uncommitted" (124) and D8's "uncommitted edits made during a pause are committed" (290) stage everything: `project-documents/`, `DEVLOG.md`, and any PM edit to a non-code file. Architecture line 63 says: "Commits stage only what the step produced, except code on its own slice branch." Stage only the code files the fix changed (code_content's set).

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "The `update` op's staging scope is not stated, and it can commit files the git rule excludes" (project-documents/user/slices/204-slice.merge-only-code-that-was-reviewed-and-checked.md:124)

The architecture allows a commit to stage only what its step produced, with code on its own slice branch as the exception (180-arch line 63). Line 124 says `update` "commit[s] what the fix left uncommitted", and D8 commits "uncommitted edits made during a pause" (line 290). The existing precedent, `restore_target`, stages with `git add -A` (branch_ops.py:196-197). A stray or planning-document edit made during a pause would therefore be committed and merged into the target. Name the staged set: the code paths plus the review file.

### [CONCERN] The excluded-path list reaches across layers and is a third definition

`review/code_content.py` would take `DEVLOG_FILE` from `src/squadron/pipeline/commit_plan.py:39`. `review/` has no module-level import from `pipeline/`, so this adds an upward dependency. `DOCS_ROOT` lives in `integrations/context_forge.py:22`. Two lists already exist: `round_exclusions()` (`review/rounds/changed_lines.py:128-133`) and the template's `diff_exclude_patterns` (`data/templates/code.yaml:110-123`). "Defined once" is therefore not true today. State where the devlog name lives and how the three lists relate.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "The dependency direction is inverted for the excluded-path list" (project-documents/user/slices/204-slice.merge-only-code-that-was-reviewed-and-checked.md:90)

`code_content.py` sits in `review/`, but its excluded paths include `DEVLOG_FILE` (line 157), which is defined in `pipeline/commit_plan.py:39`. `commit_plan.py` already imports from `review/` (its imports at lines 18-33). If `review/` imports `DEVLOG_FILE`, `review/` depends on `pipeline/` and an import cycle becomes possible. Today the only `review/` import of `pipeline/` is `review/addressed/models.py`. Define the excluded paths in `review/`, and have `commit_plan.py` import them.

### [CONCERN] Config: the write path and the list type are unspecified

`sq config set` writes user config unless `--project` is given (`src/squadron/cli/commands/config.py:41-45`). Line 195 says `sq config set checks.commands` takes a TOML array, but as written it writes `~/.config` and runs those commands in every project without its own key. `set_config` coerces only bool, int, float and str, and raises "Unsupported config type" for anything else (`src/squadron/config/manager.py:74-85`). `get_typed_config` has no list branch (126-152), and `load_config` does not type-check `.squadron.toml` (100-106), so the "string or number" error at Test Case 405 needs a read-time check. Specify `--project`, the parse path, and where validation happens.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "The documented `sq config set` writes the user config, not the committed `.squadron.toml`" (project-documents/user/slices/204-slice.merge-only-code-that-was-reviewed-and-checked.md:195)

`sq config set` writes the user file unless `--project` is passed (src/squadron/cli/commands/config.py:45; manager.py:192). Line 195 says `sq config set checks.commands` takes a TOML array, with no flag, while D3 says the commands live in the committed `.squadron.toml` (line 179). Following the text stores them in `~/.config/squadron/config.toml`, where they apply to every project and are not committed. `set_config` takes a string, and `_coerce_value` has no list branch (manager.py:74-85), so the design must also say how the TOML array string is parsed. Walkthrough step 4 (lines 363-369) assumes no user-level value. Give `sq config set --project checks.commands '[...]'`.

### [CONCERN] The failure table has no row for a provider failure in the difference review

D5 (line 234) makes a review file that "records a provider failure" a gate problem. The table has no row for it and does not say what the attempt does next. Add a row that states the outcome. The same gap covers a review file whose `reviewedTree` is unreadable, which D5 also treats as a gate problem.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "The failure table has no row for a provider failure in the merge's own actions" (project-documents/user/slices/204-slice.merge-only-code-that-was-reviewed-and-checked.md:299-306)

The merge's review (action 4) and fix dispatch (action 1) can each fail on a provider error, and no row says what happens. In a loop a failed action is transient (executor.py:1729), so the next attempt starts. Its dispatch then has no feedback, because nothing failed in checks and no findings exist (line 267), so the attempt repeats with the same code. A provider failure saved as a review file makes the gate refuse the slice (line 234), with no stated recovery. Add rows for both, with the log line and the outcome.

### [CONCERN] The test plan omits existing merge tests that this design breaks

Verification step 6 names four files and says they cover FR1–8. Existing tests call the merge path with no review file or check record, and the gate would refuse them: `tests/pipeline/test_branch_merge.py:94-97` and `122-128` (expect `MERGED`), `135-142` (expects `ALREADY` without a gate), and `388-393` (expects `MERGED`); `tests/cli/test_branch_run.py:73-86` (`sq _branch merge` prints "merged …"). Name each one and say whether its fixture gains a review file and check record or its expectation changes.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "Existing tests and a fixture that pin the old merge behavior are not accounted for" (tests/pipeline/steps/test_branch.py:22-24)

These fail under the design, and the Test Cases and Technical Requirements do not say they are rewritten. `test_valid_ops_pass_validation` (lines 22-24) passes `{op: merge}` alone, which D6 now rejects for missing `review` and `accept` (line 266). `test_expands_to_one_branch_action` (lines 52-54) expects one action, and the design makes five. In `tests/pipeline/test_branch_merge.py`, lines 97, 117-129, 137-142 and 393 expect `MERGED`, an exact message without the `Reviewed:`/`Checks:` lines, and `ALREADY`, all with no review file, so the gate refuses them. The fixture `tests/pipeline/fixtures/pipelines/slice.yaml:56` uses a bare `op: merge` and will fail validation. Name these as rewritten, and name the gate tests that replace them.

### [CONCERN] Existing pins break: params dict, branch-step validation and expansion, and a private import

- `tests/pipeline/test_builtin_pipelines.py:59-67` pins implement-plan's params dict exactly, so adding `merge-attempts` (265) breaks it.
- `tests/pipeline/test_branch_when.py:42` expects no validation errors for `{op: merge, when}`, which the required `review` and `accept` (266) break. Lines 43 and 53 unpack exactly one expanded action, which the five-action expansion (264) breaks.
- `tests/review/rounds/test_changed_lines.py:121` imports `_snapshot_working_tree` by its private name, which the rename at line 79 breaks.

Add these to the test list.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "Making `_snapshot_working_tree` public breaks an existing test import" (tests/review/rounds/test_changed_lines.py:121)

Component Structure (line 92) makes the function public, but this test imports `_snapshot_working_tree` by its private name, with a pyright ignore. The module fails to import after the rename. Name the test's import change, or keep an alias, in line 92.

### [FAIL] The difference review reviews the target's files, because 954's round range overrides the synthetic tree

The design makes the merge's difference review 954's later round (slice line 74: "It reviews `earlier end..this end`") and gives it the range "synthetic tree to B" (line 172). `resolve_round` does not use a synthetic tree. It sets `round_range = f"{earlier_end}..{this_end}"` (review_rounds.py:201), where `earlier_end` is the earlier review's stamped range end (R). `later_round_inputs` passes that range as `diff` (review_rounds.py:147-149), and `reviewable_files` is built from it (202-221). After the catch-up, R..B contains every file the target changed since the review. The reviewer would therefore read target-only changes, and the unreviewed skip (line 130) would not fire for them. That breaks D2 (lines 169-171), FR 5 (line 328) and test case line 399. The sentence "the rest of the review code needs no path filter" (line 172) holds only if `unreviewed_only` builds its own plan, with `round_range` and `reviewable_files` taken from the synthetic-to-B diff and the unreviewed set, and skips the R..B branch of `resolve_round`. The design should say so.

Reviewer: haiku-xhigh, run 2

Also raised in run 1: "Prerequisite 954 does not provide "review only the difference"" (project-documents/user/slices/204-slice.merge-only-code-that-was-reviewed-and-checked.md:74)

954's later round reviews `review_range_end..this_end` (`review_rounds.py:201`). After a catch-up that range includes the target's files, which D2 (line 169) excludes. D2's synthetic tree is therefore required. Line 74 should say so, or the implementer may use 954's range as written.

### [CONCERN] The merge is built as a branch-step expansion where the 194 loop body already fits

D6 changes the executor (rounds see earlier results at 269, exhaust reason at 270, `when` on any action at 271) and expands a git step into a dispatch, a review, checks and two git ops. The 194 `loop:` step type already runs an ordered `steps:` body per round, and its rounds already carry prior results forward (`src/squadron/pipeline/executor.py:2114-2120`, `running_prior` and `prior_iteration_step_outputs`). Writing the merge as that body would drop the single-step loop change at 269 and the branch expansion at 264. If the branch route stays, the design should say why.

Reviewer: haiku-xhigh, run 1

### [CONCERN] "No unreviewed files" has two outcomes, and one contradicts D7

Line 130 says `unreviewed_only` with nothing unreviewed is "skipped" and saves no file. Line 174 sends hidden-only changes to the existing "nothing reviewable changed" path, which saves a file with the new tree. That path (`src/squadron/pipeline/actions/review.py:816-856`) runs `open_check`, which carries open earlier findings forward with `EMPTY_ROUND_NOTE` (`review_open_check.py:41, 117-123`) and derives the verdict from them. D7 (line 282) says the verdict comes "from the difference alone". Pick one outcome for each case and state the verdict it gives.

Reviewer: haiku-xhigh, run 1

### [CONCERN] Skipped actions' success is undefined, and the loop's exit depends on it

`until: action.success` is `all(r.success)` over the round (`src/squadron/pipeline/loop_config.py:65-66`). The design says only that a skipped `feedback: merge` "succeeds as skipped" (267). It does not say what a skipped review (action 4) or a `when`-skipped action returns. If those report `success=False`, P6 with no change after review (FR1, line 324) and `merge=false` (FR8, line 331) exhaust into a pause. The existing skip result, `SKIPPED_OUTPUT` in `actions/branch.py:85-89`, is `success=True`. State that every skipped action succeeds.

Reviewer: haiku-xhigh, run 1

### [CONCERN] An already-merged branch does not reach the stated failure

Action 2 runs before the gate. On a branch the agent already merged, the target has a merge commit the branch lacks, so `update` runs `_catch_up` (`src/squadron/pipeline/branch_ops.py:274-277`), which fast-forwards the branch to the target. The `ALREADY` return (`branch_ops.py:339-340`) runs only while the checkout is still on the target, and action 2 changes that. Action 4 then supplies the missing `reviewedTree` (D2: whole slice when none exists), the gate passes, and the step ends as a merge. Test Case 411 expects a failure. Check for an already-merged branch before action 2 and fail there with the stated message.

Reviewer: haiku-xhigh, run 1

### [CONCERN] A kill during the merge leaves MERGE_HEAD with no resume path

A kill during `git merge --no-ff` (`branch_ops.py:355`) leaves `MERGE_HEAD`. `verify_git_state` refuses it (`src/squadron/pipeline/git_ops.py:132-136`). Nothing on resume clears it, and `_abort_merge` (`branch_ops.py:446-449`) runs only inside the same call. The failure table says the run ends "as today", which leaves the person to abort. Add a resume step: if `MERGE_HEAD` is present and the slice branch is its second parent, run `git merge --abort`, then rerun the merge.

Reviewer: haiku-xhigh, run 1

### [CONCERN] A second subprocess runner duplicates `core/process_runner.py`

`SubprocessRunner.run` (`src/squadron/core/process_runner.py:113-167`) already starts each child in its own process group, kills the group on timeout (170-178), raises `ProcessNotFoundError` and `ProcessTimedOutError`, and returns stdout and stderr. D3 (192-194) and the failure table (301-303) describe this behavior again. `pipeline/checks.py` should wrap `SubprocessRunner` through `asyncio.to_thread`, which also satisfies "subprocesses run off the event loop".

Reviewer: haiku-xhigh, run 1

### [CONCERN] The tree a review records has no stated derivation or resolution site for whole-slice reviews

D1 says the tree "is taken when the range is resolved" (line 161), and Component Structure says "range end stamped on every slice code review" (line 105). Neither says how the tree is derived. `resolve_slice_diff_range` returns a range string (git_utils.py:790-885): a snapshot tree, a branch tip, `merge^1..merge^2`, or a fork-to-tip range. The tree must come from `rev-parse <end>^{tree}`, and the design should say so. Today the range end is stamped only when `round_plan` exists (review.py:353-355, 884-885), which requires `round_scope: changes`. A whole-slice review in the pipeline therefore has no stamp path. The design names the CLI site (line 114) but not the pipeline one, and it does not say how a later round learns that its earlier review was whole (line 160).

Reviewer: haiku-xhigh, run 2

### [CONCERN] `--decision accept` on the merge step is refused by the CLI

D7 (line 284) says `--decision accept` on a paused merge step stamps the review and runs the attempts. `_resume_params` accepts `--decision accept` only when the paused step's type is `LOOP`, and otherwise raises "needs a run paused at a loop step". The merge step is a `branch` step with a `loop:` sub-field (line 261), so the operator's accept is refused. The design changes the executor's `_loop_accept_decision_result` (executor.py:1374-1389, which returns COMPLETED with zero rounds) but not this guard. Name the guard change alongside the executor change.

Reviewer: haiku-xhigh, run 2

### [CONCERN] `merge_slice_branch` gets a new input, and its callers and the already-merged path are not listed

D5 has `merge_slice_branch` call `merge_problems(slice, accept, cwd, cf_client)` (lines 232-233), so it needs an `accept` input. Its callers are not listed. The production caller is `actions/branch.py:124`, and `BranchAction.execute` reads only OP, SLICE and WHEN (actions/branch.py:79-82), so it must read `accept` too. `cli/commands/branch_run.py` needs the `--accept` option (line 295), and five test callers exist in `tests/pipeline/test_branch_merge.py:78,382,391,401,412`. The already-merged branch returns `ALREADY` at branch_ops.py:339-340, which the design replaces (line 240). Name the signature change and the callers.

Reviewer: haiku-xhigh, run 2

### [CONCERN] The merge step must use each pipeline's code-reviewer param

D6's example hard-codes `review: { template: code, model: "{review-model}" }`. In P56, `review-model` is the document reviewer (haiku-xhigh, P56.yaml:12) and `code-review-model` is the code reviewer (sonnet-high-behavior, P56.yaml:16). A merge step copied from this example reviews code with the document model, and it fails `tests/pipeline/test_builtin_pipelines.py:147-149`, which requires P56 and P456 code reviews to use `{code-review-model}`. Say the merge step takes the pipeline's code-reviewer param: `review-model` in P6, `implement` and `implement-plan`, and `code-review-model` in P56 and P456.

Reviewer: haiku-xhigh, run 2

### [NOTE] 954 is a dependency the slice plan does not list

Slice plan entry 20 (`180-slices.pipeline-intelligence.md:71`) lists `[196, 197]`. The design also needs 954 (D2, D7), which is complete. Add 954 to the plan entry. No scope change.

Reviewer: haiku-xhigh, run 1

### [NOTE] Merge-step param names are not stated per pipeline

The YAML uses `{review-model}`. P56 and P456 name their code reviewer `code-review-model` (`data/pipelines/P56.yaml:16`, `P456.yaml:17`), and `test_builtin_pipelines.py:82-91` pins that. State which param the merge step uses in each of the five pipelines.

Reviewer: haiku-xhigh, run 1

### [NOTE] `data/pipelines/example.yaml` will fail validation after this change and is not in the CHANGED list

`example.yaml:193-194` documents a bare `branch: { op: merge }`. Once `review` and `accept` are required, a user who uncomments it gets a validation error. Add the file to the CHANGED list.

Reviewer: haiku-xhigh, run 1

### [NOTE] The prompt-only `--accept` option is missing from the CHANGED list

D9 (line 295) renders `sq _branch merge --accept …`, but `src/squadron/cli/commands/branch_run.py:29-33` has no `--accept` option, and line 113 lists only `update` as CHANGED. Add the option.

Reviewer: haiku-xhigh, run 1

### [NOTE] `update_slice_branch()` is labelled CHANGED but does not exist

No `update_slice_branch` exists. The catch-up is `_catch_up` (`branch_ops.py:268`). Mark it NEW, or name `_catch_up` as the code it wraps.

Reviewer: haiku-xhigh, run 1

### [NOTE] The gate's review-file lookup is not specified

"No code review file" needs a single path rule. `slice_review_stem(index, review_type, slice_name)` (`src/squadron/review/persistence.py:128-131`) is the one definition the save path uses. Name it so the gate and the saved file agree.

Reviewer: haiku-xhigh, run 1

### [NOTE] The design adds a catch-up trigger that the architecture does not list

Architecture lines 59-62 tie catch-up to `branch enter`. The merge-time `update` adds a second trigger for the same only-merge operation. The architecture's Git-Mutating section should list it when this lands. No scope change.

Reviewer: haiku-xhigh, run 1

### [NOTE] Prose and duplication that can be cut

Technical Scope restates the component list (86-116). D4 defines each record twice, as frozen dataclasses and as a Pydantic read model (201-222). The merge-commit lines (245-249) are not in the plan entry. Cut the first restatement and merge the two record models. Keep the merge-commit lines only if they are cheap.

Reviewer: haiku-xhigh, run 1

### [NOTE] Test Cases lack one-line entries for likely edge cases

Add one line each for: a configured command that cannot start (failure table, 303); a corrupt check record reads as no record (D4, 224); a skipped action counts as success (finding above); `merge=false` leaves the target unchanged with no pause.

Reviewer: haiku-xhigh, run 1

### [NOTE] The no-commands WARNING names no hook

"A WARNING before the first step spends anything" names no place. `BranchAction.preflight` (`src/squadron/pipeline/actions/branch.py:64-76`) is the existing pre-run check for branch steps and is the natural hook.

Reviewer: haiku-xhigh, run 1

### [NOTE] "Which also names reviewedTree" is unclear

The existing `stamp_pm_acceptance` (`src/squadron/pipeline/loop_accept.py:30-58`) writes only `pmAccepted` and skips PASS files. State whether the accept also writes `reviewedTree`.

Reviewer: haiku-xhigh, run 1

### [NOTE] The resume of an exhausted loop runs one more attempt at the last round

`_resume_start_iteration` re-enters a loop at the recorded iteration (executor.py:1570-1586), which `resume_iteration_for` reads from state (state.py:892-906). A merge loop paused at round `max` therefore runs round `max` again, for one more attempt, not a new budget. Line 408 implies this but does not say it. Say it, so "attempts" is not read as a total.

Reviewer: haiku-xhigh, run 2

### [NOTE] The `latest_review` change is global

Line 272 makes `latest_review` skip skipped reviews. It has about a dozen callers: dispatch feedback (dispatch.py:656, 1113, 1134, 1190), review_outcomes.py:110, loop_accept.py:67, loop_resolve.py:51-52, parent_conflict.py:118, the executor (executor.py:2147, 2360) and review_rounds.py:194. The new behavior reaches all of them, including the parent-conflict pause and loop acceptance. It is probably right, but say so and list the callers.

Reviewer: haiku-xhigh, run 2

### [NOTE] Already-merged detection does not say how the merge commit is found

The design needs "the merge commit's first parent" but does not say how to find the commit. `_find_merge_commit` (review/git_utils.py:361) searches the target for a message naming the slice. That works for `merge: slice N — …`, and it fails for an agent-made merge with another message (test line 137), which then fails closed as the design intends. Name the function, which is missing from Interfaces Required (lines 79-82).

Reviewer: haiku-xhigh, run 2

### [NOTE] Gate refusals have no stated flag kind

`BranchAction._failure` defaults to `BranchFailure.OTHER` (actions/branch.py:102), so a gate refusal (unreviewed files, verdict below accept, stale checks) would become `step_failed`. Line 273 names the kind only for conflicts and checks. `review_unresolved` is the batch kind for a loop exhausted below accept (batch_report.py:104). State the mapping.

Reviewer: haiku-xhigh, run 2

### [NOTE] "Count as code" names two different sets

Line 90 says `code_content.py` decides "which files count as code". D1 excludes only `project-documents/` and `DEVLOG.md` (line 157). D2 says the template-hidden types (`*.md`, `*.yaml`, `*.toml`, lock files) are still unreviewed (line 174). Use one term for the gate's excluded set and another for the reviewer's hidden set.

Reviewer: haiku-xhigh, run 2

### [NOTE] The process-group kill needs `Popen`, not `subprocess.run`

Line 194 requires the whole process group to stop on timeout. `subprocess.run(timeout=)` kills only the direct child, and `scripts/test-parallel` runs `pytest -n auto`, whose xdist workers would survive. The existing pattern is `Popen(..., start_new_session=True)` (pause_hook.py:86-94). Name it, and name `os.killpg` for the stop.

Reviewer: haiku-xhigh, run 2

### [NOTE] The prompt-only remedy reviews the whole slice, not the difference

Line 295 tells the agent to run `sq review code <slice>` when unreviewed files remain. That CLI path resolves the whole slice range (review.py:1716), so the review covers the full slice, not the difference. The result is correct but costs more. Say so, or add an option to review only the unreviewed files.

Reviewer: haiku-xhigh, run 2

### [NOTE] The architecture's Git-Mutating section does not list the merge-time catch-up

The architecture describes catch-up only under `branch enter` (180-arch lines 59-62). This design adds a second trigger, the merge-step `update`. It still uses `_catch_up` and remains the only target-into-slice merge, so there is no violation. The design should say that the architecture section needs the new trigger.

Reviewer: haiku-xhigh, run 2

### [NOTE] `sq _branch update` and `merge` take no per-checkout lock

The architecture requires one git-mutating run per checkout (180-arch line 50). `branch_run.py` takes no lock, and neither does `sq _branch enter` or `merge`. The new `update` op adds one more unlocked mutator. This predates the design, so it is a note.

Reviewer: haiku-xhigh, run 2

### [NOTE] The Value example is not what the close-out prompt does

The close-out dispatch edits task-file checkboxes and commits them (P56.yaml:63). It does not change code. The real cases are a hand edit during a pause and a revise round.

Reviewer: haiku-xhigh, run 2

### [NOTE] A catch-up conflict is retried three times with the same result

A conflict produces no feedback (lines 266-267), so the next attempt repeats the same catch-up and conflicts again. The design decides this explicitly. The cost is three `update` calls and aborts, not wrong code. If it stays, say so in the test cases. Ending the loop on `BranchFailure.CONFLICT` would avoid it.

Reviewer: haiku-xhigh, run 2

### [NOTE] "The code differs" in the no-change-by-commands rule should use D1's exclusions

A command that writes to `project-documents/` or `DEVLOG.md` should not fail the record. Say the before-and-after comparison uses D1's exclusions.

Reviewer: haiku-xhigh, run 2

### [NOTE] The shipped example teaches the bare merge form that D6 rejects

`src/squadron/data/pipelines/example.yaml:193-194` shows `- branch: { op: merge }`. Once D6 lands, anyone who uncomments it gets a validation error. Update the example with the CHANGELOG.

Reviewer: haiku-xhigh, run 2

### [NOTE] The merge fix loop sends all review findings to the model, with no triage

The architecture routes architecture- and process-scope findings to the PM instead of an auto-fix (180-arch lines 429-482). `feedback: merge` sends every finding below accept to the implementing model, as the existing revise loop does. Triage is not built (`pipeline/intelligence/` has no triage module), so this behavior is inherited. Say so in the design.

Reviewer: haiku-xhigh, run 2

### [PASS] Scope matches the plan entry

The design covers plan entry 204 (180-slices line 71): the reviewed tree (a), a checks step with bounded rounds (b), and the comparison with excluded paths and catch-up checks (c). It decides the four things the plan asks for: config location, the no-commands case, PM acceptance and resume. The plan already excludes `DEVLOG.md`, so D1's exclusion is in the plan too.

Reviewer: haiku-xhigh, run 2

### [PASS] Most existing-code claims check out

Verified in code: `resolve_round`, `stamp_range_end`, `_catch_up`, `_require_checked_tasks`, `merge_slice_branch`, `FlagKind` values, `pause_hook`'s split-and-Popen pattern, the `loop:` sub-field on any step (loader.py), and `_execute_loop_step` passing a fixed `prior_outputs` to every round (executor.py:1678-1683), which supports the claim at line 269. The `DEVLOG.md` commit (steps/devlog.py), prompt-only `_render_branch`, `--dry-run`, `scripts/test-parallel`, and the ruff and pyright configuration also match. The two wrong claims are `changed_paths` and the `--decision accept` guard, above.

Reviewer: haiku-xhigh, run 2

### Run Digest

- Response length: 31856 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 159
- Tokens — prompt / cached / cache write / completion / reasoning: 15288363 / 14699726 / 588459 / 340213 / not computed
- Duration: 1419.5 s
- Cost: $1.89
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
