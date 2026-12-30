---
docType: review
layer: project
reviewType: tasks
slice: merge-only-code-that-was-reviewed-and-checked
projectRules: [general.md]
project: squadron
verdict: CONCERNS
verdictSource: derived
sourceDocument: project-documents/user/tasks/204-tasks.merge-only-code-that-was-reviewed-and-checked.md
aiModel: haiku-xhigh-x2
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20261228
dateUpdated: 20261228
reviewedSha: 5d997df7b890cbe99c1ae5fb96f662924f5e1044
reviewedBlob: f6574a9ae6a0a8b3ea65a16bd352fd0329a9d198
reviewedBlobCurrent: false
injected:
  - key: input
    path: "project-documents/user/tasks/204-tasks.merge-only-code-that-was-reviewed-and-checked.md"
    chars: 36453
    sha256: d9be84ce120e6b84fea14b8c698c8aeeba577f1d6fd6b89f62651af81d467937
    whole: true
  - key: against
    path: "project-documents/user/slices/204-slice.merge-only-code-that-was-reviewed-and-checked.md"
    chars: 41300
    sha256: 7f4d77b4012c7456a697d3cea16f8b6b82560d6a547d05f22386f21c47d4b51e
    whole: true
filesRead:
  - "src/squadron/review/saved_review.py"
  - "src/squadron/core/process_runner.py"
  - "src/squadron/review/rounds/scope.py"
  - "src/squadron/review/git_utils.py"
  - "src/squadron/pipeline/steps/branch.py"
  - "src/squadron/pipeline/actions/branch.py"
  - "src/squadron/pipeline/executor.py"
  - "src/squadron/pipeline/loop_accept.py"
  - "tests/pipeline/test_executor.py"
  - "src/squadron/pipeline/steps/loop.py"
  - "src/squadron/pipeline/branch_ops.py"
  - "src/squadron/cli/commands/branch_run.py"
  - "src/squadron/pipeline/prompt_renderer.py"
  - "src/squadron/config/manager.py"
  - "src/squadron/config/keys.py"
  - "src/squadron/pipeline/actions/review_rounds.py"
  - "src/squadron/pipeline/actions/review.py"
  - "src/squadron/pipeline/guarded_commit.py"
  - "src/squadron/pipeline/commit_plan.py"
  - "src/squadron/pipeline/actions/review_round_finish.py"
  - "src/squadron/pipeline/git_ops.py"
  - "src/squadron/review/frontmatter_usage.py"
  - "src/squadron/review/rounds/changed_lines.py"
  - "tests/pipeline/test_branch_when.py"
  - "src/squadron/pipeline/loop_config.py"
  - "tests/pipeline/test_executor_loop_body.py"
  - "src/squadron/review/persistence.py"
  - "src/squadron/cli/commands/review.py"
  - "src/squadron/data/pipelines/P6.yaml"
  - "src/squadron/pipeline/steps/__init__.py"
  - "src/squadron/pipeline/steps/utils.py"
  - "src/squadron/pipeline/actions/review_outputs.py"
  - "src/squadron/pipeline/actions/review_open_check.py"
  - "src/squadron/pipeline/steps/dispatch.py"
  - "src/squadron/pipeline/actions/dispatch.py"
  - "src/squadron/data/templates/code.yaml"
  - "tests/pipeline/test_code_pipelines_branching.py"
searches:
  - "grep _snapshot_working_tree|snapshot_working_tree in /Users/manta/source/repos/manta/squadron"
  - "grep DEVLOG_FILE|SKIPPED_OUTPUT|SKIPPED_KEY|PM_ACCEPTED_KEY in /Users/manta/source/repos/manta/squadron"
  - "grep def (_find_merge_commit|_catch_up|_require_checked_tasks|verify_git_state|_write_or_unknown|merge_slice_branch|changed_paths|resolve_slice_diff_range|range_end|read_integration_target|parse_when)\\b in /Users/manta/source/repos/manta/squadron/src"
  - "grep class (BranchFailure|BranchOp|MergeFailedError|RoundScope|DispatchFeedback|CommitSubject|LoopCondition|ActionType|StepTypeName|FlagKind)\\b|MERGED_OUTPUT\\s*=|ALREADY|class MergeOutcome|def met_by_verdict|def require_diff|class RoundScopeError|UNREVIEWED in /Users/manta/source/repos/manta/squadron/src"
  - "grep def (latest_review|_flag_kind|_loop_failure_status|_execute_loop_body|later_round_inputs|finish_later_round|open_check|resolve_round|bootstrap_step_types|writer_models|record_answers|start_answer|stamp_pm_acceptance|_loop_exhaust|parse_when)\\b|class (RoundPlan|SavedReview|ProcessRunner|SubprocessRun\u2026 in /Users/manta/source/repos/manta/squadron/src"
  - "grep latest_review\\( in /Users/manta/source/repos/manta/squadron/src"
  - "grep def (save_review_result|format_review_markdown|_review_frontmatter_lines|slice_review_stem|read_saved_review|read_review|_read_saved|save_review|review_file|saved_review)\\w*|^REVIEWS_DIR|reviewedSha|providerFailure|PROVIDER_FAILURE|def subject_paths|def _candidates|record_answers\\(|DispatchFeedback\\\u2026 in /Users/manta/source/repos/manta/squadron/src"
  - "grep def (_save_and_report|_unreviewed_round|_save_part|_part_result|_review|_PartSettings|resolve_round|_earlier_end|_diff_range|resolve_slice_diff_range|require_diff|save_review|_review_settings)\\b|class _PartSettings|class RoundScope|UNREVIEWED|CHANGES\\s*=|WHOLE\\s*=|diff_exclude_patterns|def round_exc\u2026 in /Users/manta/source/repos/manta/squadron/src"
  - "grep resolve_slice_diff_range|save_review_result|save_review_file|_save_and_report in /Users/manta/source/repos/manta/squadron/src"
  - "grep ^ in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "list_files tests/**/{test_branch_merge,test_branch_run,test_branch_composition,test_branch_when,test_known_keys,test_builtin_pipelines,test_prompt_renderer,test_code_pipelines_branching,test_implement_plan,test_executor_loop_body,test_loop_accept,test_review_outputs,test_run_md_actions,test_changed_lines,test_\u2026 in /Users/manta/source/repos/manta/squadron"
  - "list_files tests/**/{temp_git_repo,run_test_git,conftest}*.py in /Users/manta/source/repos/manta/squadron"
  - "grep ^ in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/executor.py"
  - "grep def (temp_git_repo|run_test_git)\\b|def _cf\\b|class .*BranchFailure|GATE in /Users/manta/source/repos/manta/squadron/tests"
  - "grep _failed_dispatch_error\\(|ACTION_SUCCESS|action\\.success|def _run_loop_rounds|def _exhaust_message|verdict.*exhaust|exhaust.*verdict|def _decision_accept|ACCEPT_DECISION|def _loop_result_message|resume.*accept in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline"
  - "grep loop exhausted at|transient|record_decision_accept|_loop_accept_decision_result\\(|def _execute_loop_step|def _execute_loop_body|_execute_loop_step\\(|_execute_loop_body\\( in /Users/manta/source/repos/manta/squadron"
  - "grep loop exhausted at|def _execute_loop_step|_execute_loop_step\\(|_execute_loop_body\\(|_run_loop_rounds\\( in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline"
  - "grep loop exhausted at|ACTION_SUCCESS|action\\.success in /Users/manta/source/repos/manta/squadron/tests"
  - "grep def _execute_loop_step|@ action|BRANCH|branch|checks|skip_if_met|when in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/steps/loop.py"
  - "grep skip_if_met|commit_each_iteration in /Users/manta/source/repos/manta/squadron/tests"
  - "grep _KNOWN_KEYS|known_keys|\"commit_each_iteration\"|\"skip_if_met\" in /Users/manta/source/repos/manta/squadron/tests/pipeline"
  - "grep loop exhausted|_flag_kind|REVIEW_UNRESOLVED|on_exhaust in /Users/manta/source/repos/manta/squadron/tests/pipeline/test_implement_plan.py"
  - "grep branch|BRANCH|merge|_render_branch|def _render_|sq _ in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/prompt_renderer.py"
  - "grep ^#{1,4} |action_type|branch|dispatch in /Users/manta/source/repos/manta/squadron/src/squadron/data/commands/sq/run.md"
  - "grep def writer_models|return|prior_outputs in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/writer_trailer.py"
  - "list_files **/sq/run.md in /Users/manta/source/repos/manta/squadron"
  - "grep ^#{1,4}  in /Users/manta/source/repos/manta/squadron/commands/sq/run.md"
  - "grep branch|accept-threshold|review-model|code-review-model|merge|slice:|^params:|^  [a-z-]+:|on_exhaust|pipeline: in /Users/manta/source/repos/manta/squadron/src/squadron/data/pipelines"
  - "grep squadron\\.toml|^## Unreleased|^## \\[?Unreleased|^### branch|^## branch|^#+ .*branch|checks in /Users/manta/source/repos/manta/squadron"
  - "list_files .squadron.toml in /Users/manta/source/repos/manta/squadron"
  - "grep action_type in /Users/manta/source/repos/manta/squadron/commands/sq/run.md"
  - "grep def (project_config_path|user_config_path|load_config|set_config|_check_type)\\b|Unsupported config type|check-ignore|metrology\\.|\"checks|class ConfigKey|KeyType|\\\"list\\\"|type=list|list\\b.*default in /Users/manta/source/repos/manta/squadron/src/squadron/config"
  - "list_files scripts/test-parallel* in /Users/manta/source/repos/manta/squadron"
  - "grep resolve_round\\(|require_diff\\(|round_scope_of\\(|later_round_inputs\\(|finish_later_round\\(|RoundScope\\.|plan\\.|_PartSettings\\(|def _review|def _save_part|def _part_result|async def _unreviewed_round in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/actions/review.py"
  - "grep _round_scope_errors|ROUND_SCOPE_KEY|RoundScope\\b|round_scope in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep _loop_accept_decision_result\\(|record_decision_accept\\(|_commit_decision_accept\\(|awaits_human in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline"
  - "grep record_decision_accept|stamp_pm_acceptance in /Users/manta/source/repos/manta/squadron/src"
  - "grep ^DOCS_ROOT|DOCS_ROOT\\s*= in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep earlier_end|concern_plus|def open_check|if not|return OpenCheck|plan\\. in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/actions/review_open_check.py"
  - "grep reviewedSha in /Users/manta/source/repos/manta/squadron/tests"
  - "grep snapshot|golden|== .*\\\\n---|assert text ==|\\.read_text\\(\\) == in /Users/manta/source/repos/manta/squadron/tests/review/test_persistence.py"
  - "grep def test_|P6|P56|P456|implement\\b|_action_registry|merged|ALREADY|already in /Users/manta/source/repos/manta/squadron/tests/pipeline/test_code_pipelines_branching.py"
  - "grep slice_review_stem\\(|REVIEWS_DIR\\b|def save_review_result in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep reportUnnecessaryTypeIgnoreComment|reportPrivateUsage|enableTypeIgnoreComments|typeCheckingMode|\\[tool\\.pyright\\] in /Users/manta/source/repos/manta/squadron/pyproject.toml"
  - "grep _enter_through_merge|transient|continues to the next round|round continues|next round in /Users/manta/source/repos/manta/squadron/tests/pipeline"
  - "list_files tests/docs/**/*.py in /Users/manta/source/repos/manta/squadron"
  - "grep loop|LOOP|_KNOWN_KEYS|known_keys in /Users/manta/source/repos/manta/squadron/tests/pipeline/test_known_keys.py"
  - "grep start_answer\\(|record_answers\\(|FEEDBACK_KEY in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline"
  - "list_files src/**/review/git_utils.py in /Users/manta/source/repos/manta/squadron"
  - "grep _snapshot_working_tree|snapshot_working_tree in /Users/manta/source/repos/manta/squadron"
  - "grep DEVLOG_FILE|DOCS_ROOT in /Users/manta/source/repos/manta/squadron"
  - "grep SKIPPED_KEY|SKIPPED_OUTPUT in /Users/manta/source/repos/manta/squadron"
  - "grep PM_ACCEPTED_KEY|pmAccepted in /Users/manta/source/repos/manta/squadron"
  - "grep ^(async )?def (_find_merge_commit|_catch_up|_require_checked_tasks|merge_slice_branch|changed_paths|range_end|resolve_slice_diff_range|latest_review|parse_when|_write_or_unknown|verify_git_state|guarded_commit|writer_models|read_integration_target|require_diff|resolve_round|later_round_inputs|finish\u2026 in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep ^class (RoundPlan|RoundScope|BranchFailure|BranchOp|DispatchFeedback|SubprocessRunner|ProcessRunner|CommandResult|SavedReview|SavedReviewError|StepTypeName|ActionType|CommitSubject|GitEnvironmentError|GitStateUnknownError|MergeFailedError|DiffRangeUnresolvedError|RoundScopeError|PipelineRunState|Loo\u2026 in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep _unreviewed_round|class _PartSettings|def _save_part|def _part_result|def _review\\b|async def _review\\b|REVIEWED_TREE|reviewed_tree|diff_exclude_patterns|round_exclusions in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep class SavedReview\\b|class SavedReviewError|SavedReviewError|from squadron.review.saved_review import|from squadron.review.saved_pr_review import|read_saved_review\\( in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep _catch_up\\b|_require_checked_tasks\\b|merge_slice_branch\\b|parse_when\\b|latest_review\\b|_find_merge_commit\\b|BranchFailure\\.|_loop_failure_status\\b|_flag_kind\\b in /Users/manta/source/repos/manta/squadron"
  - "grep accept-threshold|accept_threshold|merge-attempts|review-model|code-review-model|^  merge:|merge: \"true\"|op: merge|op: enter in /Users/manta/source/repos/manta/squadron/src/squadron/data/pipelines"
  - "list_files tests/**/{test_code_content,test_review_reviewed_tree,test_checks,test_checks_action,test_checks,test_review_unreviewed,test_merge_gate,test_merge_feedback,test_branch_update,test_merge_loop,test_merge_loop_resume,merge_support,test_executor_loop_body,test_loop_accept,test_branch_composition,test_sa\u2026 in /Users/manta/source/repos/manta/squadron"
  - "list_files tests/**/{test_branch_run,test_run_md_actions,test_review_save,test_review_show,test_checks_run,test_known_keys,test_checks}.py in /Users/manta/source/repos/manta/squadron"
  - "grep merge|_enter_through_merge|registry|register_action|reviewedTree|fake_review|def _fake in /Users/manta/source/repos/manta/squadron/tests/pipeline/test_code_pipelines_branching.py"
  - "grep _enter_through_merge|merge|def test_.*(merge|slice_pipeline_body|shared) in /Users/manta/source/repos/manta/squadron/tests/pipeline/test_builtin_pipelines.py"
  - "grep merge|branch|checks|registry|register_action in /Users/manta/source/repos/manta/squadron/tests/pipeline/test_implement_plan.py"
  - "grep record_decision_accept|ACCEPT|decision|def _loop_failure_status|def _execute_loop|async def _execute_loop_step|def _resume_loop|commit_each_iteration|skip_if_met in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/executor.py"
  - "grep _failed_dispatch_error|async def _run_loop_rounds|async def _execute_loop_step|def _round_failed|awaits_human|record_decision_accept|PAUSED|exhausted_message|loop exhausted in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/executor.py"
  - "grep feedback|FEEDBACK|DispatchFeedback in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/steps/dispatch.py"
  - "grep record_answers|start_answer|DispatchFeedback\\. in /Users/manta/source/repos/manta/squadron/src"
  - "grep ^def (project_config_path|user_config_path|load_config|check_ignore|is_ignored)|Unsupported config type|def set_value|def _set|checks\\.|metrology\\. in /Users/manta/source/repos/manta/squadron/src/squadron/config"
  - "grep squadron\\.toml|metrology|^## |^### branch|^### checks|^## Unreleased|^## \\[?Unreleased in /Users/manta/source/repos/manta/squadron"
  - "grep class ConfigKey|type_: |type_=|Literal\\[|KeyType|ConfigType in /Users/manta/source/repos/manta/squadron/src/squadron/config/keys.py"
  - "list_files **/sq/run.md in /Users/manta/source/repos/manta/squadron"
  - "grep ^#{2,3}  in /Users/manta/source/repos/manta/squadron/docs/PIPELINES.md"
  - "grep ^#{2,3} |action_type|branch in /Users/manta/source/repos/manta/squadron/commands/sq/run.md"
  - "grep ^from squadron\\.pipeline\\.actions\\.|^    (import|from) |import squadron\\.pipeline\\.actions|register_action|# noqa: F401 in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/executor.py"
  - "grep resolve_slice_diff_range|_save_and_report\\(|def _save_part|save_review_result\\(|reviewed_sha|reviewedSha|def _review_code|diff_spec|--files|--commit|--diff in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/review.py"
  - "grep def subject_paths|CODE = |class CommitSubject|DEVLOG_FILE|def round_commit_params|def changed_paths|def guarded_commit|def commit_scope|archived|archive in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline"
  - "grep shorthand|scalar|is None|not isinstance\\(.*dict|config = \\{\\}|or \\{\\} in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/loader.py"
  - "grep def unpack_inner_steps|def _unpack|config=|config or|isinstance\\(.*None|dict\\(\\) in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/steps/utils.py"
  - "grep FEEDBACK_KEY|DispatchFeedback|def execute|def _resolve_model|feedback_prompt|def _feedback in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/actions/dispatch.py"
  - "grep round_scope|RoundScope|UNREVIEWED|CHANGES|WHOLE|class RoundScope in /Users/manta/source/repos/manta/squadron/src/squadron/review/rounds/scope.py"
  - "grep \"reviewed_sha\"|reviewed_sha=|SavedReview\\(|\"provider_failure\"|untrusted_text in /Users/manta/source/repos/manta/squadron/tests"
  - "grep SkippedOutput|_snapshot_working_tree|DEVLOG_FILE|from squadron.pipeline.commit_plan import|class ProcessResult|CommandResult in /Users/manta/source/repos/manta/squadron/src"
  - "grep fake|writes|reviewedTree|def _fake_review|reviewed in /Users/manta/source/repos/manta/squadron/tests/pipeline/test_code_pipelines_branching.py"
  - "grep def _search_merge_commit|--grep|grep=|Merge|slice \\{|f\"slice|--fixed-strings|--format in /Users/manta/source/repos/manta/squadron/src/squadron/review/git_utils.py"
  - "list_files {scripts/test-parallel,scripts/test-parallel.*,tests/docs/*.py,tests/pipeline/fixtures/pipelines/slice.yaml,tests/pipeline/steps/test_branch.py,tests/pipeline/actions/test_review_outputs.py} in /Users/manta/source/repos/manta/squadron"
  - "grep ^(temp_git_repo|def temp_git_repo|def run_test_git|def run_test_git)\\b|def run_test_git|def temp_git_repo in /Users/manta/source/repos/manta/squadron/tests"
  - "grep ROUND_SCOPE|round_scope|RoundScope in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep def validate_round_scope|RoundScope|CHANGES|WHOLE in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/steps/utils.py"
  - "grep loop|LOOP|WARNING|_logger\\.(warning|info) in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/prompt_renderer.py"
  - "grep commit|git|DEVLOG_FILE|def execute|auto in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/actions/devlog.py"
  - "grep CommitSubject\\.DEVLOG|subject=CommitSubject|DEVLOG in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/steps/devlog.py"
  - "grep devlog|op: merge|op: enter|- loop:|name: revise in /Users/manta/source/repos/manta/squadron/src/squadron/data/pipelines"
  - "list_files {src/squadron/review/code_content.py,src/squadron/pipeline/checks.py,src/squadron/pipeline/merge_gate.py,src/squadron/pipeline/branch_update.py,src/squadron/pipeline/actions/review_unreviewed.py,src/squadron/pipeline/actions/merge_feedback.py,src/squadron/pipeline/actions/checks.py,src/squadron/pipe\u2026 in /Users/manta/source/repos/manta/squadron"
  - "grep snapshot_working_tree|_snapshot_working_tree|def _checked_out_with_uncommitted_work|def _resolve_rev|def _find_slice_branch in /Users/manta/source/repos/manta/squadron/src/squadron/review/git_utils.py"
  - "grep branch_run|_branch|hidden=True|def _cf\\( in /Users/manta/source/repos/manta/squadron"
turns: 180
promptTokens: 17476656
cachedTokens: 16884507
cacheWriteTokens: 591957
completionTokens: 353625
durationSeconds: 1403.9
costUsd: 2.068464
runId: run-20261229-p456-c3b3eb54
squadronVersion: 0.26.10
findings:
  - id: F001
    severity: concern
    category: testing
    summary: "Required log lines in the failure table are not asserted by the tests"
    location: "project-documents/user/tasks/204-tasks.merge-only-code-that-was-reviewed-and-checked.md:236-244"
  - id: F002
    severity: concern
    category: sequencing
    summary: "Task 14 renders a merge command that Task 15 makes invalid"
    location: "src/squadron/pipeline/prompt_renderer.py:428"
  - id: F003
    severity: concern
    category: spec-gap
    summary: "Nothing says `BranchAction` reads `accept`; an unset value silently skips the verdict check"
    location: "src/squadron/pipeline/actions/branch.py:124"
  - id: F004
    severity: concern
    category: correctness
    summary: "Task 13.2 does not handle the error return of `guarded_commit.changed_paths`"
    location: "src/squadron/pipeline/guarded_commit.py:28"
  - id: F005
    severity: concern
    category: spec-gap
    summary: "Prompt-only `sq _branch update` commits carry no writer trailers, and the task does not say so"
    location: "src/squadron/cli/commands/branch_run.py:45"
  - id: F006
    severity: concern
    category: spec-gap
    summary: "`start_answer` is called from the dispatch action, not the executor"
    location: "src/squadron/pipeline/actions/dispatch.py:655"
  - id: F007
    severity: concern
    category: consistency
    summary: "Task 1.2 writes literal path values where the design names constants"
    location: "project-documents/user/tasks/204-tasks.merge-only-code-that-was-reviewed-and-checked.md:102-103"
  - id: F008
    severity: concern
    category: size
    summary: "The size decision omits the large files this breakdown edits"
    location: "src/squadron/pipeline/executor.py"
  - id: F009
    severity: concern
    category: duplication
    summary: "Task 2.3's \"name the file once\" helper leaves an existing copy of the same lookup"
    location: "src/squadron/pipeline/sources.py:226"
  - id: F010
    severity: concern
    category: size
    summary: "Task 15 is six parts in one commit, and its gate part can land earlier"
    location: "project-documents/user/tasks/204-tasks.merge-only-code-that-was-reviewed-and-checked.md:437-475"
  - id: F011
    severity: concern
    category: correctness
    summary: "`sq review code <slice> --files` records a whole-slice reviewedTree"
    location: "src/squadron/cli/commands/review.py:1712-1716"
  - id: F012
    severity: concern
    category: integration
    summary: "`feedback: merge` still builds the review-revise prompt"
    location: "src/squadron/pipeline/actions/dispatch.py:1006-1007"
  - id: F013
    severity: concern
    category: data-integrity
    summary: "An untracked check output is committed and can be merged"
    location: "project-documents/user/tasks/204-tasks.merge-only-code-that-was-reviewed-and-checked.md:385-392"
  - id: F014
    severity: concern
    category: test-coverage
    summary: "One Test Cases sentence has no test"
    location: "project-documents/user/tasks/204-tasks.merge-only-code-that-was-reviewed-and-checked.md:182-188"
  - id: F015
    severity: note
    category: naming
    summary: "`_unreviewed_round` already exists with a similar name"
    location: "src/squadron/pipeline/actions/review.py:816"
  - id: F016
    severity: note
    category: clarity
    summary: "Task 3.2 hedges on the test file"
    location: "project-documents/user/tasks/204-tasks.merge-only-code-that-was-reviewed-and-checked.md:159"
  - id: F017
    severity: note
    category: clarity
    summary: "Task 5.1's list of importers is incomplete"
    location: "src/squadron/pipeline/actions/branch.py:18"
  - id: F018
    severity: note
    category: naming
    summary: "Two different classes are named `SavedReview`"
    location: "src/squadron/review/saved_review.py:31"
  - id: F019
    severity: pass
    category: coverage
    summary: "Every Test Cases line in the design has a covering test"
    location: "project-documents/user/slices/204-slice.merge-only-code-that-was-reviewed-and-checked.md:445-479"
  - id: F020
    severity: pass
    category: coverage
    summary: "Functional requirements 1-8 each have a covering test"
    location: "project-documents/user/slices/204-slice.merge-only-code-that-was-reviewed-and-checked.md:369-376"
  - id: F021
    severity: pass
    category: accuracy
    summary: "Facts section matches the code where I checked it"
    location: "project-documents/user/tasks/204-tasks.merge-only-code-that-was-reviewed-and-checked.md:62-76"
  - id: F022
    severity: note
    category: error-handling
    summary: "`changed_paths` can return a string"
    location: "src/squadron/pipeline/guarded_commit.py:28-32"
  - id: F023
    severity: note
    category: completeness
    summary: "`accept` is not in the merge step's allowed keys"
    location: "src/squadron/pipeline/steps/branch.py:30"
  - id: F024
    severity: note
    category: sequencing
    summary: "Some tests depend on results that land in a later task"
    location: "project-documents/user/tasks/204-tasks.merge-only-code-that-was-reviewed-and-checked.md:432-433"
  - id: F025
    severity: note
    category: clarity
    summary: "`SavedReview` and `SavedReviewError` are each defined twice"
    location: "src/squadron/review/saved_review.py:31"
  - id: F026
    severity: note
    category: maintainability
    summary: "`project-documents/` is written as a literal, not `DOCS_ROOT`"
    location: "src/squadron/integrations/context_forge.py:22"
  - id: F027
    severity: note
    category: error-handling
    summary: "`checks.timeout_s` is not type-checked"
    location: "src/squadron/config/manager.py:88"
  - id: F028
    severity: note
    category: error-handling
    summary: "A check that writes docs or DEVLOG.md stops the run a round later"
    location: "project-documents/user/tasks/204-tasks.merge-only-code-that-was-reviewed-and-checked.md:386-388"
  - id: F029
    severity: note
    category: task-size
    summary: "Commit markers and task size"
    location: "project-documents/user/tasks/204-tasks.merge-only-code-that-was-reviewed-and-checked.md:393-401"
  - id: F030
    severity: note
    category: code-structure
    summary: "`_review` is already about 140 lines"
    location: "src/squadron/pipeline/actions/review.py:321"
---

# Review: tasks — slice 204

**Verdict:** CONCERNS
**Model:** haiku-xhigh-x2

## Recipe

Recipe `haiku-xhigh-x2`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh, 1 of 2 | review | haiku-xhigh | claude-haiku-5-5 | ok | 17 findings | $0.8089 |
| review haiku-xhigh, 2 of 2 | review | haiku-xhigh | claude-haiku-5-5 | ok | 14 findings | $1.2576 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 15 → 14 findings | $0.0020 |

## Findings

### [CONCERN] Required log lines in the failure table are not asserted by the tests

The design requires tests to assert the log line of each failure-table row that logs (slice design line 381). Task 7.2 asserts only "the WARNING" and "the ERROR", without their text. It does not assert the WARNING for a non-zero exit (design line 341), the `timed out after N s` text (line 342), or the ERROR that names the command and `checks.commands` (line 343). Task 13.5 (lines 408-411) does not assert the ERROR for a refused commit (design line 347) or a failed abort (line 350). `SubprocessRunner` also logs its own WARNING on a timeout and on a missing program (core/process_runner.py:151-160), so Task 7.1's table would log twice for one event. The task should say which log is the record.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "The non-zero-exit WARNING is not asserted" (project-documents/user/tasks/204-tasks.merge-only-code-that-was-reviewed-and-checked.md:236-244)

Slice line 381 requires a test to assert the log line of each failure-table row that logs. Row 341 (a command exits non-zero, WARNING with command and exit code) has no test. 7.2 asserts only the timeout WARNING and the missing-program ERROR, and 8.4 covers only the action's outcomes. Two more logging rows are unasserted: `update` cannot abort (ERROR, slice line 350) and git failing to build the synthetic tree (WARNING, line 346). Fix: add the exit-code WARNING to 7.2, and log assertions to 10.4 and 13.5.

### [CONCERN] Task 14 renders a merge command that Task 15 makes invalid

Task 14 (task lines 423-435) is committed before Task 15. The merge it renders comes from `_render_branch`, which builds `sq _branch merge --slice N` with no `--accept` (prompt_renderer.py:428). Task 15.2 (task line 454) makes `--accept` required on `sq _branch merge`, and D9 says the rendered command is `sq _branch merge --accept …`. At the Task 14 commit the rendered merge is therefore either wrong against D9 or refused once 15.2 lands. Task 14.3 (lines 432-433) cannot assert "the three commands in order" against D9 until 15.2 exists. Either give `_render_branch` the accept value in Task 14, or move the merge-loop rendering (14.1's merge case and 14.3's merge case) into Task 15's commit.

Reviewer: haiku-xhigh, run 1

### [CONCERN] Nothing says `BranchAction` reads `accept`; an unset value silently skips the verdict check

Task 15.1 (lines 441-449) gives `merge_slice_branch` a required `accept` and says `BranchAction` puts the gate kinds into its outputs. It does not say `BranchAction.execute` reads `accept` from `context.params`. Today the merge call is `merge_slice_branch(slice_index, context.cwd, context.cf_client)` (actions/branch.py:124). The design says the action "reads `accept` and passes it to the merge" (slice design line 103). Task 11.2 (lines 338-340) says `accept=None` leaves the verdict out. An implementer who omits the read would merge a FAIL review without any error. The task should say to read `accept` in `execute`, fail the result on an unresolved `{param}` the way `parse_when` does (actions/branch.py:40-50), and pass it through `_run_op` (lines 114-129).

Reviewer: haiku-xhigh, run 1

### [CONCERN] Task 13.2 does not handle the error return of `guarded_commit.changed_paths`

`changed_paths` returns `list[str] | str`. A `str` is git's error text when `git status` fails (guarded_commit.py:31-32). Task 13.2 (lines 386-388) says to sort "the paths of `guarded_commit.changed_paths`" and does not mention the `str` case. Iterating the string yields single characters, which all fall into "the rest" and raise `GitEnvironmentError` with a list of letters, so the real cause is hidden. `guarded_plan` already handles this at guarded_commit.py:84-85. The task should say to raise `GitEnvironmentError` with the string.

Reviewer: haiku-xhigh, run 1

### [CONCERN] Prompt-only `sq _branch update` commits carry no writer trailers, and the task does not say so

Task 13.4 (line 403) passes `writer_models(context.prior_outputs)` to the update action, and D6 says update commits carry the writer trailers other commits carry. `sq _branch` builds its `ActionContext` with `prior_outputs={}` (branch_run.py:45). `writer_models` returns an empty tuple for an empty mapping (writer_trailer.py:20-38). A prompt-only update commit therefore has no trailers, while an SDK run's has them. The task should either state this difference or say how the command receives the writers.

Reviewer: haiku-xhigh, run 1

### [CONCERN] `start_answer` is called from the dispatch action, not the executor

Task 12.2 (line 367) says `start_answer` and `record_answers` run "in the executor" only for `feedback: review`. `record_answers` is in the executor (executor.py:1312-1315, guarded by `is not None` today). `start_answer` is called inside the dispatch action (dispatch.py:655-658), under `if context.params.get(FEEDBACK_KEY) is not None`. An implementer who changes only the executor leaves `start_answer` running for `feedback: merge`, which starts an answer record. D6 and Task 12.3 (line 375) forbid that. The task should name dispatch.py:655 for `start_answer`.

Reviewer: haiku-xhigh, run 1

### [CONCERN] Task 1.2 writes literal path values where the design names constants

Task 1.2 gives `{prefix}project-documents/` and `{prefix}DEVLOG.md` as literals. The design names `DOCS_ROOT` (integrations/context_forge.py:22, value `"project-documents"`) and `DEVLOG_FILE` (commit_plan.py:39, which Task 1.1 line 98 moves). The file's own rule (line 89) says every compared value is defined once. The task should name the two constants.

Reviewer: haiku-xhigh, run 1

### [CONCERN] The size decision omits the large files this breakdown edits

The decision at lines 59-60 says `branch_ops.py`, `review.py` and `dispatch.py` are already over the size guideline and "only get calls". Measured line counts: `executor.py` 2,942; `cli/commands/review.py` 1,833; `review/persistence.py` 1,280; `prompt_renderer.py` 693; `steps/loop.py` 633; `branch_ops.py` 481. Task 9 (lines 273-295) adds four loop rules and a `_flag_kind` rule to `executor.py`. Task 13.1 (lines 383-384) adds a new function, `merge_commit_of`, to `branch_ops.py`, which contradicts "only get calls". Task 2.1 (lines 137-139) edits `persistence.py`. The decision should name these files and say the edits are calls, or put the new loop and branch rules in new modules as it does for other new code.

Reviewer: haiku-xhigh, run 1

### [CONCERN] Task 2.3's "name the file once" helper leaves an existing copy of the same lookup

Task 2.3 (lines 143-144) adds a helper that gives a slice review's path from `slice_review_stem` and `REVIEWS_DIR`. `sources.py:226-229` already builds a slice review path the same way. The task should say to switch `sources.py` to the helper, or the path is defined twice.

Reviewer: haiku-xhigh, run 1

### [CONCERN] Task 15 is six parts in one commit, and its gate part can land earlier

Task 15 has six sub-items, changes five pipelines, updates existing tests through 15.5, and adds gate tests in 15.6. Its single-commit justification (line 439) holds for the required `accept` and the pipeline change. The gate in 15.1, and its gate tests in 15.6 (lines 469-472), do not need the pipeline change and could land first with `accept` optional. Splitting them out would make the risky commit smaller.

Reviewer: haiku-xhigh, run 1

### [CONCERN] `sq review code <slice> --files` records a whole-slice reviewedTree

`if not diff:` resolves the slice's whole range whenever `--diff` and `--commit` are absent. That includes `--files`, which is read at lines 1763-1764. Task 3.1 (task file lines 154-158) says to take `range_end_tree` where that call sits. The no-tree rule for `--files` appears only in its next bullet. Task 3.2 (lines 159-162) tests `--diff` but not `--files`. A file-scoped review stamped with the whole slice's tree would let the gate merge code nobody read, which is the risk slice line 166 names for `--diff`. Fix: state the condition as "slice resolved and no `--diff`, `--commit` or `--files`", and add a `--files` case to 3.2.

Reviewer: haiku-xhigh, run 2

### [CONCERN] `feedback: merge` still builds the review-revise prompt

Any `feedback` value reaches `_resolve_feedback_prompt` (lines 1117-1148). That function accepts every `DispatchFeedback` member (the validator at `steps/dispatch.py:92` enumerates the enum). It then builds a "Revise `<file>` in place" prompt from `latest_review`, and raises "feedback: review but no prior review in scope" when none exists (lines 1134-1136). Task 12.2 (lines 364-368) adds `MERGE` and covers the skip and `start_answer`, but does not say `merge_prompt` replaces this path. As written, the fix dispatch would be a review revise. Fix: 12.2 routes `MERGE` to `merge_prompt` and keeps `_resolve_feedback_prompt` for `REVIEW` only.

Reviewer: haiku-xhigh, run 2

### [CONCERN] An untracked check output is committed and can be merged

D4 makes a check that writes an untracked, non-ignored file a `failed` run, because the snapshot includes untracked files (slice lines 160 and 242). The error names the file. But 12.1 (lines 358-363) builds the fix prompt only from commands with a non-zero exit, and this command exits 0. So no fix is dispatched. The next round's `update` then commits the file as code, since `changed_paths` uses `--untracked-files=all` (`src/squadron/pipeline/guarded_commit.py:30`). If the check then passes, the file is reviewed and merged. If it changes on every run (a coverage report), the loop exhausts after committing it. Neither 7.2 nor 16.1 covers this. Fix: decide what check-written code files do (for example, have the feedback name the changed files), and add a test.

Reviewer: haiku-xhigh, run 2

### [CONCERN] One Test Cases sentence has no test

Slice line 448 says "A revise round that edits only `*.py` files adds no difference review." Task 4.3 asserts only the recorded tree. No task asserts that the merge loop makes no review call for that case, and 16.1 (line 484) covers only the `pyproject.toml` half. Fix: add a `*.py`-only revise case to 16.1 that asserts no unreviewed review runs.

Reviewer: haiku-xhigh, run 2

### [NOTE] `_unreviewed_round` already exists with a similar name

`_unreviewed_round` is the 954 path for a later round with no reviewable files (review.py:383-395). The new scope `round_scope: unreviewed`, `RoundScope.UNREVIEWED` and `review_unreviewed.py` are close to it. Tasks 4.2 and 10.3 say which is which, so this is a readability risk only.

Reviewer: haiku-xhigh, run 1

### [NOTE] Task 3.2 hedges on the test file

"`tests/cli/test_review_save.py` (or the file that holds this command's save tests)" names a file that exists (confirmed by glob). Drop the hedge.

Reviewer: haiku-xhigh, run 1

### [NOTE] Task 5.1's list of importers is incomplete

Task 5.1 (lines 195-196) lists "event actions, branch_run.py, tests". The event handlers import `SKIPPED_KEY` (events/builtin/blocked_tasks.py:23, dispatch_artifact.py:27, dispatch_branch_work.py:16, revision_stamp.py:20). The importers of `SKIPPED_OUTPUT` are branch_run.py:19, actions/branch.py:18 (not named), and tests/pipeline/test_branch_when.py:10. "Every importer" covers them, but naming the files avoids a missed import.

Reviewer: haiku-xhigh, run 1

### [NOTE] Two different classes are named `SavedReview`

`pipeline/background_review.py:80` has another `SavedReview`, a pydantic model. Task 2.2 (lines 140-142) adds fields to the TypedDict in `saved_review.py`. The implementer should import the right one explicitly.

Reviewer: haiku-xhigh, run 1

### [PASS] Every Test Cases line in the design has a covering test

I checked all 35 lines against Tasks 1-18. Each maps to a named test: for example, the reviewed-tree and round-commit cases to Task 4.3, the renamed and deleted files to Task 1.4, the hook refusal to Tasks 13.5 and 15.6, and the resume cases to Tasks 16.2 and 16.3.

Reviewer: haiku-xhigh, run 1

### [PASS] Functional requirements 1-8 each have a covering test

FR1-FR8 map to the scenarios in Task 16.1 (task lines 482-493) and 16.3, with the gate and merge cases in Tasks 11.3 and 15.6.

Reviewer: haiku-xhigh, run 1

### [PASS] Facts section matches the code where I checked it

Verified: `verify_git_state` fails on tracked changes (pipeline/git_ops.py:123-152); `commands/sq/run.md` has no `### branch` section; the executor import list is at executor.py:572; `latest_review` has the seven callers listed; `open_check` reads `earlier_end` only when there are concern-level earlier findings (review_open_check.py:104-106); `test_code_pipelines_branching.py` builds P6 with a fixed registry (line 154). I did not verify line 66 (the `git diff` prefix) or line 71 (the resume claim).

Reviewer: haiku-xhigh, run 1

### [NOTE] `changed_paths` can return a string

On a git failure it returns the error text as a `str`, not a list. Task 13.2 says to sort "the paths of `guarded_commit.changed_paths`" with no handling, and iterating the string yields characters. The run would end with a misleading message rather than corrupt data. Fix: raise `GitEnvironmentError` with that text.

Reviewer: haiku-xhigh, run 2

### [NOTE] `accept` is not in the merge step's allowed keys

`_ALLOWED_KEYS` lists only op, slice, plan and when, and validation (lines 66-69) rejects any other key. Task 15.2 says `expand` forwards `accept` but does not say to allow the key, so no merge could carry it. Fix: add it in 15.2 and update `test_known_keys.py`.

Reviewer: haiku-xhigh, run 2

### [NOTE] Some tests depend on results that land in a later task

14.3 asserts three rendered commands before 15.2 adds `--accept`, so that expectation changes in 15 and is covered only by the table rule. 9.3's refused merge and 12.1's `GATE_PROBLEMS_OUTPUT` come from 15.1. Until then, those tests need hand-built results, and the plan should say so.

Reviewer: haiku-xhigh, run 2

### [NOTE] `SavedReview` and `SavedReviewError` are each defined twice

`SavedReview` is also in `pipeline/background_review.py:80` (a BaseModel). `SavedReviewError` is also in `review/saved_pr_review.py:27` (a ValueError). Tasks 2.2 and 11.2 do not say which one they mean. Fix: name `review/saved_review.py` in both.

Reviewer: haiku-xhigh, run 2

### [NOTE] `project-documents/` is written as a literal, not `DOCS_ROOT`

Tasks 1.2 and 1.4 write the literal. The design names `DOCS_ROOT` (slice line 162), and the plan's own rules say compared values are defined once. Use the constant.

Reviewer: haiku-xhigh, run 2

### [NOTE] `checks.timeout_s` is not type-checked

Task 6.2 checks only `checks.commands`. A string timeout reaches `subprocess` and raises a TypeError outside the failure table. This is an edge case, so check it alongside the commands.

Reviewer: haiku-xhigh, run 2

### [NOTE] A check that writes docs or DEVLOG.md stops the run a round later

D4 counts only code files as changes, so such a write does not fail the checks. The next round's `update` then finds a stray file and stops the run, which in a batch ends every later item. Decide whether such writes should fail the checks.

Reviewer: haiku-xhigh, run 2

### [NOTE] Commit markers and task size

Tasks 2 and 6 have no marker and ride with the next commit, which is acceptable. 13.3 is one function with six states. Task 15 is one commit with six items; the single commit is justified, since the required `accept` breaks five pipelines. 13.3 could split its interrupted-merge states from the already-merged path.

Reviewer: haiku-xhigh, run 2

### [NOTE] `_review` is already about 140 lines

Tasks 4.2 and 10.3 add branches to it. Put the new work in a helper so `_review` gains one call.

Reviewer: haiku-xhigh, run 2

### Run Digest

- Response length: 16238 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 180
- Tokens — prompt / cached / cache write / completion / reasoning: 17476656 / 16884507 / 591957 / 353625 / not computed
- Duration: 1403.9 s
- Cost: $2.07
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed

## Resolution

Task numbers are the current ones: old Task 15 is now Tasks 14 and 16, old 14 is 15, and old 16 to 18 are 17 to 19.

- F001: changed. A rule for every task says a test of a logged failure row asserts its level, logger and text. 7.2, 10.4 and 13.5 name the missing lines, and the facts say `pipeline/checks.py`'s lines are the ones the table means.
- F002: changed. Task 14 now adds `accept` to the step, the command and the renderer before Task 15 renders the loop.
- F003: changed. 14.1 has `BranchAction.execute` read `accept` before any git call and fail on a value that is not a threshold; 14.3 tests both.
- F004: changed. 13.2 raises `GitEnvironmentError` with git's text when `changed_paths` returns a string; 13.5 tests it.
- F005: changed. 13.4 states that `sq _branch update` commits have no writer trailers, and why.
- F006: changed. 12.2 names `DispatchAction._dispatch` for `start_answer` and `executor.py` for `record_answers`.
- F007: changed. 1.2 names `DOCS_ROOT` and `DEVLOG_FILE`.
- F008: changed. The decision lists all the large files. The loop rules go to the new `loop_rules.py`, `merge_commit_of` to `git_ops.py`, and the shared commits to the new `branch_commits.py`, which also avoids a circular import between `branch_ops.py` and `branch_update.py`.
- F009: changed. The new helper is cut. The review file is named by the existing `review_artifact_stems`. `sources.py` is unchanged: it starts from another record type and also handles split reviews.
- F010: changed. The gate lands in Task 14 with `accept` optional. Task 16 makes it required, together with the pipelines.
- F011: changed. 3.1 states the condition with `--files`; 3.2 tests it.
- F012: changed. 12.2 routes `MERGE` to `merge_prompt` and keeps `_resolve_feedback_prompt` for `REVIEW`; 12.3 tests it.
- F013: changed. Files a check command creates are recorded and sent to the fix dispatch, in the design (D4, D6) and in 7.1, 7.2, 8.1, 12.1, 12.3 and 17.1.
- F014: changed. 17.1 has the case of a revise round that edited only `*.py` files.
- F015: no change. The review itself calls it a readability risk only, and the tasks say which is which.
- F016: changed. The hedge is removed.
- F017: changed. The incomplete list is removed; "every importer" stays.
- F018: no change. 2.2 moves a constant into `saved_review.py`, which identifies the file.
- F019: no change needed (pass). F014 names the one case it missed, now added.
- F020: no change needed (pass).
- F021: no change needed (pass).
- F022: changed with F004.
- F023: changed with F003: 14.1 makes `accept` an allowed key.
- F024: changed in part. The renderer now follows the `accept` change. The earlier loop and feedback tests use hand-built results, as unit tests of those rules do.
- F025: no change, as F018.
- F026: changed with F007. The test lines in 1.4 keep the path, which reads as an example.
- F027: rejected as an addition. The config layer already has `get_positive_int_config` for such keys, which raises an error naming the key.
- F028: no change. D6 already decides it: a dirty planning document stops the run with its path.
- F029: no change to the markers. Old Task 15 is split (F010).
- F030: no change. 4.1 and 10.2 already put the logic in functions outside `_review`.
