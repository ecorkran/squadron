---
docType: review
layer: project
reviewType: tasks
slice: head-to-head-slice-comparison
conventionsSource: none
projectRules: [general.md]
project: squadron
verdict: CONCERNS
verdictSource: stated
sourceDocument: project-documents/user/tasks/428-tasks.head-to-head-slice-comparison.md
aiModel: claude-haiku-5-5
aiProfile: sdk
status: complete
dateCreated: 20261208
dateUpdated: 20261208
reviewedSha: db0ca889a434dc1aef455a3c888947b23bb03cb3
reviewedBlob: 4cdffb61b1e06bcf9d3f4e430f40bdce4d4c34fd
reviewedBlobCurrent: false
revision_number: 1
toolsGiven: [read_file, list_files, grep]
toolCallsMade: 82
injected:
  - key: input
    path: "project-documents/user/tasks/428-tasks.head-to-head-slice-comparison.md"
    chars: 62938
    sha256: e7c3217124070f761978d9529a1fef1968d020412959376eb5985de1d64b5869
    whole: true
  - key: against
    path: "project-documents/user/slices/428-slice.head-to-head-slice-comparison.md"
    chars: 51809
    sha256: afd24eaf6f74d8179e9b61d254f3403c9bfca9a6aa7ee144a1f979ec75574a85
    whole: true
filesRead:
  - "src/squadron/benchmark/slice_discovery.py"
  - "src/squadron/benchmark/slice_task.py"
  - "src/squadron/benchmark/slice_case_build.py"
  - "src/squadron/benchmark/slice_qualify_run.py"
  - "src/squadron/metrology/slice_range.py"
  - "src/squadron/cli/commands/benchmark_slice.py"
  - "src/squadron/metrology/slice_range_models.py"
  - "src/squadron/benchmark/paired_stats.py"
  - "src/squadron/benchmark/grade_one.py"
  - "src/squadron/benchmark/grade_checks.py"
  - "src/squadron/cli/commands/benchmark_grade.py"
  - "src/squadron/cli/commands/benchmark_judge.py"
  - "src/squadron/cli/commands/benchmark_run.py"
  - "src/squadron/cli/commands/benchmark_common.py"
  - "src/squadron/pipeline/run_outcome.py"
  - "src/squadron/benchmark/replay_outcome.py"
  - "src/squadron/data/pipelines/P6.yaml"
  - "src/squadron/benchmark/slice_runner.py"
  - "src/squadron/benchmark/replay_one.py"
  - "src/squadron/benchmark/diff_pairs.py"
  - "src/squadron/benchmark/diff_judge_plan.py"
  - "tests/cli/test_benchmark_report.py"
  - "src/squadron/cli/commands/run.py"
  - "src/squadron/pipeline/control_params.py"
  - "src/squadron/pipeline/item_resume.py"
  - "src/squadron/benchmark/replay_review_loop.py"
searches:
  - "grep RESERVED_PARAMS|RUN_UNTIL|producer_only_definition|narrow_for_params|def producer_only|class CheckpointKind|LOOP_EXHAUSTED|def _checkpoint_kind|def run_outcome in /Users/manta/source/repos/manta/squadron/src"
  - "grep classify_producer_run|absence_and_detail|class RequalifyCache|class ProducerOutcome|_ABSENCE\\b|class AbsenceClass|MAX_PAUSES_ANSWERED in /Users/manta/source/repos/manta/squadron/src"
  - "grep harness_absent|case_judgeable|def combine|def judge_pair|def fit\\b|def check_size|class JudgePlan in /Users/manta/source/repos/manta/squadron/src"
  - "grep _collect_node_ids|inject_hidden|def run_hidden|def run_regression|record_baseline|load_baseline|take_baseline|failed_reference_detail|REFERENCE_FAILED in /Users/manta/source/repos/manta/squadron/src"
  - "list_files src/squadron/benchmark/*.py in /Users/manta/source/repos/manta/squadron"
  - "list_files tests/benchmark/**/*.py in /Users/manta/source/repos/manta/squadron"
  - "list_files src/squadron/metrology/*.py in /Users/manta/source/repos/manta/squadron"
  - "list_files tests/**/*.py in /Users/manta/source/repos/manta/squadron/tests/cli"
  - "grep def (two_landings_of_one_slice|branch_with_target_merge|no_design_at_fork|no_task_file_at_fork|docs_only_slice|no_landing)|two_landings_of_one_slice|branch_with_target_merge|no_task_file_at_fork|docs_only_slice in /Users/manta/source/repos/manta/squadron/tests"
  - "grep def load_context|def derive_project_id|def resolve_store_dir|def open_store|def repo_root_for|def stderr_exit|RepoOption|def make_sandbox_factory in /Users/manta/source/repos/manta/squadron/src"
  - "grep def normalize|def is_dropped|def order_candidates|def build_public_case|def compute_case_id|def bootstrap_mean_interval|def compare_pair|def pair_seed|def fit|def derive_project_id in /Users/manta/source/repos/manta/squadron/src"
  - "grep RequalifyCache|class Requalification|Requalification\\b|def requalify|_requalified|class CaseDrop|case_drops|restore_test|def restore|class GraderCommand|def grader_commands_for|class PythonGradingAdapter|class GradingAdapter|def grader_commands in /Users/manta/source/repos/manta/squadron/src"
  - "grep LoopReviewer|MODEL_JOIN|ReviewModelClassifier|classify_shipped_reviewer|resolve_loop_reviewer|refuse_changed_reviewer|def check_loop_reviewer|class ProducerConfigRef|squadron_version|max_output_tokens|tool_use:|class ImplementationReplay|first_review|class DiffRef|class ReviewLoopOutcome|class Repla\u2026 in /Users/manta/source/repos/manta/squadron/src"
  - "grep class DiffJudgment|class OverSizeCase|over_size_case|class JudgeCheck|def forfeit_for|def forfeit_judgment|class Judgeability|class PairState|FIRST_REVIEW_SUFFIX|judge_max_prompt_chars|qualification_repeats|target_pass_rate_difference|check_target_difference in /Users/manta/source/repos/manta/squadron/src"
  - "grep ^(from|import|def |class |[A-Z_]+ =) in /Users/manta/source/repos/manta/squadron/src/squadron/benchmark/grade_estimate.py"
  - "grep paired_stats|separability|grade_estimate|estimate_for|latest_estimate|write_estimate in /Users/manta/source/repos/manta/squadron/src"
  - "grep repo_root|repos\\[|repos\\.get|class _Sandboxes|def make_deps|def repo_root_for|class LeakRuleSource|class ReferenceDiffReader in /Users/manta/source/repos/manta/squadron/src/squadron/benchmark"
  - "grep repo_root|repos|open_store|build_production_services|build_production_grade_services|judge_deps|RepoOption|def _issue_repository|CaseKind\\.FIX|fix-cases|yield in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands"
  - "grep on_exhaust|exhausted: bool|\\.exhausted\\b|exhausted= in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline"
  - "grep \"committed\"|COMMITTED_KEY|\"sha\"|SHA_KEY|class CommitOutputKey|committed: in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/actions"
  - "grep definition\\.|PipelineDefinition\\(|P6|def narrow_until|producer_only_definition|dataclasses\\.replace|^from|^import in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/producer_only.py"
  - "grep revise-code|close-out|devlog-4|summary-6|branch-5|implement-1 in /Users/manta/source/repos/manta/squadron/src/squadron/data"
  - "grep hidden_tests|hidden_fixtures|superseded_tests|excluded_tests|grader_commands in /Users/manta/source/repos/manta/squadron/src"
  - "grep hidden_tests|hidden_fixtures|superseded_tests|excluded_tests|grader_commands in /Users/manta/source/repos/manta/squadron/tests"
  - "grep pytest_trace|executionEnvironments|addopts|trace|suite in /Users/manta/source/repos/manta/squadron/pyproject.toml"
  - "list_files **/pytest_trace/**/*.py in /Users/manta/source/repos/manta/squadron/src"
  - "grep harness|case_judgeable|harness_absent|def test_ in /Users/manta/source/repos/manta/squadron/tests/benchmark/test_diff_judge_refusals.py"
  - "grep from squadron\\.benchmark\\.(report_models|pairwise_models|grade_matrix|report_rows|bench_report|bench_report_render|report_tables|pairwise_report|pairwise_render|report_fix_table|report_slice_table|paired_stats|pair_row|grade_plan|grade_estimate)\\b in /Users/manta/source/repos/manta/squadron/src"
  - "grep report_support|pairwise_support|bench_report|pairwise_report|report_tables|report_golden|slice_qualify_support|run_trace_plugin|fixfair_|git_log_samples|test_fix_case_runner|fix_case\\b|FakeSandbox|RecordingInvoker|from tests\\.benchmark\\.grading_fixtures|interrupt_support in /Users/manta/source/repos/manta/squadron/tests"
  - "grep squadron\\.benchmark\\.(fairness|python_fairness|python_boundary|python_injection|test_first|test_sets|trace_verdict|qualify_survivors|qualify|qualify_sandbox|qualify_stages|qualify_types|file_states|diff_classify|fix_discovery|fix_case_candidate|case_build|issue_freeze|yield_report|yield_measured|sep\u2026 in /Users/manta/source/repos/manta/squadron/tests"
  - "grep ^from squadron\\.benchmark\\.(pairwise|report|bench_report|grade_estimate|registry|fairness|python_fairness|python_injection|qualify|slice_qualify|fix_case)|^from tests\\.benchmark\\.(report_support|pairwise|diff_judge|bench_config|test_fix) in /Users/manta/source/repos/manta/squadron/tests/benchmark"
  - "grep report_support|ReportWorld in /Users/manta/source/repos/manta/squadron/tests"
  - "grep pairwise_support|diff_judge_support|over_size_record|bench_config_support in /Users/manta/source/repos/manta/squadron/tests"
  - "grep def _canonical_identity|def build\\b|def compute_case_id|hidden_tests|superseded_tests|grader_commands in /Users/manta/source/repos/manta/squadron/src/squadron/metrology/benchmark_models.py"
  - "grep build_public_case|grader_commands|hidden_tests|superseded_tests|order_candidates|sha256 in /Users/manta/source/repos/manta/squadron/src/squadron/benchmark/public_import.py"
  - "list_files tests/metrology/fixtures/**/*public* in /Users/manta/source/repos/manta/squadron"
  - "grep v0\\.25\\.2|v0\\.25\\.3 in /Users/manta/source/repos/manta/squadron/.git"
  - "list_files {commands/sq/benchmark.md,commands/agents/sq-benchmark/SKILL.md,docs/PIPELINES.md,CHANGELOG.md,tests/cli/test_benchmark_slash_command.py,data/benchmark/pairwise-diff-judge.md,tests/benchmark/fixtures/slice_diff.diff,src/squadron/data/benchmark/pairwise-diff-judge.md,src/squadron/data/recipes/haiku-l\u2026 in /Users/manta/source/repos/manta/squadron"
  - "grep ^version|^name = |squadron-ai in /Users/manta/source/repos/manta/squadron/pyproject.toml"
  - "list_files .git/{packed-refs,refs/tags/*,HEAD,config} in /Users/manta/source/repos/manta/squadron"
  - "grep 0\\.25\\.2|0\\.25\\.3|Unreleased in /Users/manta/source/repos/manta/squadron/CHANGELOG.md"
  - "grep ^\\[aliases\\.(sol|sonnet|opus|fable|haiku)\\]|^\\[aliases\\.sol\\]|^\\[aliases\\.fable\\]|^\\[aliases\\.haiku\\] in /Users/manta/source/repos/manta/squadron/src/squadron/data/models.toml"
  - "grep \\.passed\\b|hidden_|regression_|RECORD_TYPE_(REFERENCE|IMPLEMENTATION|PUBLIC)_?GRADE|RECORD_TYPE_.*GRADE|reference_grade|implementation_grade|public_grade in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep def is_test_side|def is_test_source|class HarnessFailure|def harness_failure|def trace_plugin_dir|def copy_trace_plugin|PLUGIN_SUBDIR =|class PythonFixCaseAdapter|class FixCaseAdapter|def fix_case_adapter_for|def _register_fix_runner|def _issue_repository|FIX_PIPELINE =|class FixCaseRunner|class Fix\u2026 in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep from tests\\.benchmark\\.test_fix_case_runner import|import test_fix_case_runner in /Users/manta/source/repos/manta/squadron/tests"
  - "grep load_pipeline\\(|load_definition|dry_run|dry-run|narrow_for_params|producer_only|def _handle_prompt_only_init|RESUME|def run_command|def _run_definition in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/run.py"
  - "grep hidden|regression|estimate|grader_commands|requalif|CaseDrop|case_drops|passed\\b|import in /Users/manta/source/repos/manta/squadron/tests/load/test_benchmark_grading_volume.py"
  - "grep CaseDrop|case_drops|requalif|Requalif in /Users/manta/source/repos/manta/squadron/tests"
  - "list_files tests/**/{test_run_outcome,test_control_params,test_replay_outcome,test_report_public,test_public_grade,test_diff_prompt,test_config_keys,test_benchmark_report_public,test_slice_pipeline_end_to_end,test_public_import,test_grade_runner,test_bench_runner_begin}.py in /Users/manta/source/repos/manta/squadron"
  - "list_files tests/**/{slice_range_repos,slice_repos,slice_pipeline_grading,slice_pipeline_support,slice_runner_support,slice_case_support,public_import_support,grading_fixtures,grade_support,runner_support,bench_config_support,report_support,pairwise_support,interrupt_support}.py in /Users/manta/source/repos/manta/squadron"
  - "grep _dispatch-run|prompt-file|\"--profile\"|hidden=True in /Users/manta/source/repos/manta/squadron/src/squadron/cli"
  - "grep class QualityContext|target: str|\\.target\\b|def slice_ranges|load_context\\( in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands"
  - "grep def review_loop_outcome|review_loop_outcome\\(|review_loop=|ReviewLoopOutcome\\(|loop_reviewer|\\.review_loop\\b in /Users/manta/source/repos/manta/squadron/src/squadron/benchmark"
  - "grep extra=|model_config|class GradeResult|class ReferenceGrade|class ImplementationGrade|result: GradeResult|absence:  in /Users/manta/source/repos/manta/squadron/src/squadron/metrology"
  - "grep model_validator|field_validator|def _check|compute_case_id\\(|case_id != |does not match|mismatch in /Users/manta/source/repos/manta/squadron/src/squadron/metrology/benchmark_models.py"
sectionsInDocument: 38
sectionsCovered: 38
effort: xhigh
turns: 83
promptTokens: 9681594
cachedTokens: 9353901
cacheWriteTokens: 327605
completionTokens: 182599
durationSeconds: 758.2
costUsd: 1.145157
costBasis: provider
runId: run-20261208-p5-372af785
squadronVersion: 0.25.3
findings:
  - id: F001
    severity: concern
    category: sequencing
    summary: "Task 1 commits the design to the target branch before the slice branch exists"
    location: "project-documents/user/tasks/428-tasks.head-to-head-slice-comparison.md:65-68"
  - id: F002
    severity: concern
    category: sequencing
    summary: "Task 20 leaves kept tests importing the helpers it deletes"
    location: "tests/cli/test_benchmark_report.py:15-23"
  - id: F003
    severity: concern
    category: commit-marker
    summary: "The Task 26 commit lands with a dangling caller"
    location: "src/squadron/benchmark/diff_judge_runner.py:143"
  - id: F004
    severity: concern
    category: error-handling
    summary: "A git failure in the build is printed as a slice reason, not raised"
    location: "src/squadron/metrology/slice_range.py:75-81"
  - id: F005
    severity: concern
    category: correctness
    summary: "Before-review contestants collide with a writer's final results"
    location: "src/squadron/benchmark/diff_pairs.py:136-142"
  - id: F006
    severity: concern
    category: existing-code
    summary: "Task 16 says public replays build the review-loop summary a way they don't"
    location: "src/squadron/benchmark/replay_review_loop.py:71-96"
  - id: F007
    severity: concern
    category: sequencing
    summary: "Adding RUN_UNTIL to RESERVED_PARAMS drops the stop on an item resume"
    location: "src/squadron/pipeline/item_resume.py:276-289"
  - id: F008
    severity: concern
    category: existing-code
    summary: "Task 5's premise about where narrow_for_params runs is wrong"
    location: "src/squadron/cli/commands/run.py:1619-1630"
  - id: F009
    severity: concern
    category: correctness
    summary: "Task 21 reorders the snapshot after the test restore without saying so"
    location: "src/squadron/benchmark/grade_checks.py:184-189"
  - id: F010
    severity: concern
    category: existing-code
    summary: "Task 21 leaves the callers of the removed GradeResult fields unnamed"
    location: "src/squadron/benchmark/grade_result.py:14-26"
  - id: F011
    severity: concern
    category: existing-code
    summary: "Task 21 names the estimate and target-difference deletions but not their callers"
    location: "src/squadron/cli/commands/benchmark_grade.py:183-197"
  - id: F012
    severity: concern
    category: data-retention
    summary: "The grade legacy rule keeps old absent grades that D3 names as legacy"
    location: "src/squadron/metrology/grade_records.py:35-48"
  - id: F013
    severity: concern
    category: CLI-contract
    summary: "Task 7 leaves report's --repo in place, though D12 removes it"
    location: "src/squadron/cli/commands/benchmark_grade.py:282-285"
  - id: F014
    severity: concern
    category: existing-code
    summary: "Task 13 changes a signature whose callers it does not name"
    location: "src/squadron/benchmark/public_runner.py:143-144"
  - id: F015
    severity: concern
    category: consistency
    summary: "Stale user-facing text after hidden-test grading is deleted"
    location: "src/squadron/cli/commands/benchmark_grade.py:170-175"
  - id: F016
    severity: concern
    category: test-coverage
    summary: "The ranking arithmetic has no test"
    location: "project-documents/user/tasks/428-tasks.head-to-head-slice-comparison.md:354-370"
  - id: F017
    severity: concern
    category: sizing
    summary: "Task 21 bundles too much for one task"
    location: "project-documents/user/tasks/428-tasks.head-to-head-slice-comparison.md:237-249"
  - id: F018
    severity: note
    category: scope
    summary: "paired_stats keeps two constants the design deletes"
    location: "src/squadron/benchmark/paired_stats.py:24-27"
  - id: F019
    severity: note
    category: existing-code
    summary: "Task 27 places case_judgeable in the wrong file"
    location: "src/squadron/benchmark/diff_pairs.py:73-85"
  - id: F020
    severity: note
    category: existing-code
    summary: "Task 22 describes is_test_side as a module function; it is a method"
    location: "src/squadron/benchmark/python_fairness.py:93-104"
  - id: F021
    severity: note
    category: sequencing
    summary: "Tasks 21 and 22 disagree on what the grade split uses"
    location: "project-documents/user/tasks/428-tasks.head-to-head-slice-comparison.md:251-256"
  - id: F022
    severity: note
    category: scope
    summary: "Task 10 leaves dead helpers and leaves store and runner inputs unspecified"
    location: "src/squadron/benchmark/slice_task.py:114-130"
  - id: F023
    severity: note
    category: sequencing
    summary: "Task 16 must check out the base branch, not only create it"
    location: "src/squadron/benchmark/slice_runner.py:165-178"
  - id: F024
    severity: note
    category: existing-code
    summary: "Task 25 leaves the identity property reading the removed fields"
    location: "src/squadron/metrology/benchmark_models.py:137-143"
  - id: F025
    severity: note
    category: sizing
    summary: "Task 3 is a separate task for a check Task 15 can carry"
    location: "project-documents/user/tasks/428-tasks.head-to-head-slice-comparison.md:79-82"
  - id: F026
    severity: note
    category: existing-code
    summary: "Task 7 says grade and judge need --repo made repeatable, but they already are"
    location: "src/squadron/cli/commands/benchmark_grade.py:248-253"
  - id: F027
    severity: note
    category: coverage
    summary: "Walkthrough does not run grade-public or run on a public set"
    location: "project-documents/user/tasks/428-tasks.head-to-head-slice-comparison.md:402-412"
  - id: F028
    severity: note
    category: coverage
    summary: "A load test the plan does not name imports code Task 21 changes"
    location: "tests/load/test_benchmark_grading_volume.py:16-20"
  - id: F029
    severity: pass
    category: coverage
    summary: "Every design success criterion has a task"
    location: "project-documents/user/slices/428-slice.head-to-head-slice-comparison.md:341-368"
  - id: F030
    severity: pass
    category: coverage
    summary: "Every design Test Cases line is covered by a test task"
    location: "project-documents/user/slices/428-slice.head-to-head-slice-comparison.md:415-476"
---

# Review: tasks — slice 428

**Verdict:** CONCERNS
**Model:** claude-haiku-5-5

## Findings

### [CONCERN] Task 1 commits the design to the target branch before the slice branch exists

The commit marker (line 65) comes before the `git checkout -b` step (line 67). The design correction therefore lands on the target branch, and the slice branch is cut after it. Create or switch to the slice branch first, then edit and commit there, or state that the commit goes to the target.

### [CONCERN] Task 20 leaves kept tests importing the helpers it deletes

Task 20 deletes `report_support.py` (line 229) and keeps `tests/cli/test_benchmark_report.py` for its public cases (line 232). That file imports `ReportWorld` and `fixture_world` from `report_support` (line 22), `render_json`/`render_text` from `bench_report_render` (line 15), `BenchmarkReport` from `report_models` (line 17) and `estimate_for` from `test_bench_report_review` (line 23). `tests/benchmark/pairwise_support.py:12` also imports `ReportWorld` from `report_support`, and it stays until Task 26 (line 294). Task 2 moves only `config()` (line 72). The commit marker at line 235 therefore does not run green. Name a kept support module for `ReportWorld`, `fixture_world` and `make_world`, and move them in Task 2 or Task 20.

### [CONCERN] The Task 26 commit lands with a dangling caller

Task 26 deletes the over-size-case store methods (line 293). `diff_judge_runner.py:49` (the writer protocol) and `:143` (`store.write_over_size_case(record)`) still use them until Task 28 changes the runner (lines 313-314). The commit marker at line 311 comes after Task 27, so that commit carries the broken reference, and Task 26's own "pyright is clean" criterion (line 295) cannot hold. Move the writer change into Task 26, or move the marker to after Task 28.

### [CONCERN] A git failure in the build is printed as a slice reason, not raised

`record_slice_ranges` never raises on a failed git call. `resolve_slice_landings` logs a WARNING and returns `RangeUnresolvedReason.GIT_ERROR`, which comes back in `SliceRangeResult.reason`. Task 10 says each slice either builds or prints its reason (line 140), and separately that a git failure raises a named error. D1 requires that a git call that does not answer stops the build with no set version (design line 156). As written, `GIT_ERROR` is printed as a reason and the set is still written without that slice. Task 10 should say that `GIT_ERROR`, and the `SliceHarnessError` from `slice_task`'s `run_git` calls, raise the named error. Test 11.9 (line 156) should assert that path.

### [CONCERN] Before-review contestants collide with a writer's final results

`pairs_for` keys replays by config identity and then by sample (`by_config[...][contestant.sample] = contestant`). A before-review contestant (`<replay id>@first-review`) has the same config and sample as its final result, so it overwrites that final result and silently drops that writer's pairs. `contestants_for` also raises `ValueError` on a harness absence (`diff_pairs.py:112-113`), but Task 27 (line 299) requires such a side to be skipped. Task 27 should name how before-review contestants are kept apart (a separate kind or key) and how a skipped side is represented. Test 1 (line 302) would catch this only if the implementer counted pairs.

### [CONCERN] Task 16 says public replays build the review-loop summary a way they don't

Task 16 (line 199) says to build the slice `ReviewLoopOutcome` "as public replays do, with the reviewer from `resolve_loop_reviewer`". Public replays don't. `review_loop_outcome(state)`, called from `replay_outcome.py:158`, takes the alias from the `review-model` param and the model and effort from the first review call's metadata (lines 81-96). D5 (design line 189) says a recipe's model must not come from that metadata. The change to `review_loop_outcome`, or a reviewer override after classification, is not named, and Task 16's test 3 (line 204) fails as written.

### [CONCERN] Adding RUN_UNTIL to RESERVED_PARAMS drops the stop on an item resume

Task 4 (line 85) adds `RUN_UNTIL` to `RESERVED_PARAMS`. `item_params` pops every reserved key from the stored params and logs "dropped stored …; a decision sets them" (lines 283-289). An item resume of an `--until` run would lose its stop, keep going past `revise-code`, and log a WARNING that says the opposite. D5 (design line 186) says a resume keeps the stop, and no test covers an item resume. Exempt `RUN_UNTIL` from `item_params`, or state that an item resume ends it, and add a test. Also, values in `RESERVED_PARAMS` are display strings (`control_params.py:40-50`). Put `"--until STEP"` there; do not import `UNTIL_FLAG` from `until.py`, because `until.py` imports `RUN_UNTIL` and that forms a cycle.

### [CONCERN] Task 5's premise about where narrow_for_params runs is wrong

`narrow_for_params` is called only at `run.py:258`, `:390` and `:510`. The dry-run path (`:1512`) and the prompt-only path (`:955`) call `apply_producer_only` directly. The standard path loads the definition at `:1619` and calls `apply_producer_only` at `:1628`, with no `narrow_for_params`, and reaches `_run_pipeline` later. Task 5 (line 93) names sites by a premise that is false for three of them. List the load sites by line and say where `--until` is applied on the standard and dry-run paths.

### [CONCERN] Task 21 reorders the snapshot after the test restore without saying so

Task 21 (line 239) orders the steps: prepare, restore, run the suite, split counts, snapshot, suppressions. Today the snapshot comes before `restore_tests` (`grade_one.py:117-118`), and the docstring at `grade_checks.py:186-188` says the snapshot "measures the producer's tree, test code included". With the new order, the lint and type totals stored on every grade measure the restored tests. D9 (design lines 224-226) keeps the snapshot and does not move it. Keep the snapshot first, or state the new meaning.

### [CONCERN] Task 21 leaves the callers of the removed GradeResult fields unnamed

Task 21 removes `hidden_*`, `regression_*` and `passed` from `GradeResult`. It doesn't name the other code that reads them: `grade_result.build_result` (lines 14-26), `grade_run.GradeRun` (fields at `grade_run.py:64-70`), the grade summary (`grade_runner.py:74-96` uses `result.passed` and the hidden and regression counts), and `benchmark_grade.summary_lines` (`passed`/`failed` at `benchmark_grade.py:152-153`). Its own success grep (`grep -rn "hidden_\|regression_\|def passed" src/squadron/benchmark/grade_*`) would still match `grade_result.py` and `grade_run.py`. The task also does not say what "passed" counts after the change.

### [CONCERN] Task 21 names the estimate and target-difference deletions but not their callers

Task 21 (line 241) deletes `grading_config.check_target_difference`, `grade_estimate` and the estimate store methods. Not named: `benchmark_grade.py` imports `check_target_difference` (line 29), reads `benchmark.target_pass_rate_difference` (line 183), builds `EstimateInputs` (lines 184-189) and passes `estimate=` to `run_grading` (line 197). `grade_runner.py:22` and `:197` write the estimate, and `grade_deps.py:139` declares it in the protocol.

### [CONCERN] The grade legacy rule keeps old absent grades that D3 names as legacy

Task 33 (line 382) treats a grade as legacy only if it fails validation under the new `GradeResult`. The models set only `frozen=True` (`grade_records.py:43`), so pydantic ignores removed fields. An old absent grade (`result=None`) still validates and is kept. D3 (design line 171) says every `reference_grade` and `implementation_grade` from `grade_one` is legacy. Pick one rule and state it; otherwise old absent grades stay in the store.

### [CONCERN] Task 7 leaves report's --repo in place, though D12 removes it

D12 (design line 258) and the API contract (line 303) give `report` no `--repo`. The current `report` takes `--repo` and resolves the store from it (`_report`, line 285). Task 7 covers only `run`, `grade` and `judge`, and Task 32 (line 374) touches `report` only for `--judge-model`. Name the removal.

### [CONCERN] Task 13 changes a signature whose callers it does not name

Making `resolve_loop_reviewer` take a pipeline name breaks `PublicRunner.loop_reviewer` (lines 143-144), which feeds `RunServices.loop_reviewer` (`run_services.py:71`) and `production_deps.py:287`. `public_runner_wiring.py:20` and `:100` import `classify_shipped_reviewer`. Task 13 names none of these. It also gives `check_loop_reviewer(services, benchmark_id)` (`public_run_checks.py:33`) no way to see the case kind, so the implementer has to read the cases from the store. Say how.

### [CONCERN] Stale user-facing text after hidden-test grading is deleted

`kept_lines` says a kept sandbox "holds the reference's hidden tests" (line 173), and the `--keep` help says "hidden tests included" (line 262). After Tasks 21 and 24 this is wrong, and no task names these strings. The success-criteria greps (`hidden_tests`, `hidden_`) do not match the words.

### [CONCERN] The ranking arithmetic has no test

Task 31 sets the ranking rules: per-case mean over scored pairs (win 1, tie or disagreement 0.5, loss 0), the mean over cases, the interval, Bradley-Terry strength, ordering and the "not distinguishable" mark. Its tests (lines 361-369) check exclusions, counts, sections and absences. None asserts a score, an interval, an order, a Bradley-Terry strength or a "not distinguishable" mark, though the success criterion (design line 354) depends on them. Add a test on built records for each.

### [CONCERN] Task 21 bundles too much for one task

Task 21 rewrites the grade steps (suite split, restore, snapshot order), removes fields and the failed-reference path, deletes the estimate stack across grade, metrology and config, and adds four tests plus mechanical updates to about eight test files. Split the estimate deletion into its own task, and split the suite-split rewrite from the field removal.

### [NOTE] paired_stats keeps two constants the design deletes

"From `PerCaseSamples` to the end" leaves `PROJECTED_SAMPLE_COUNTS` and `MIN_SAMPLES_FOR_VARIANCE` (lines 25 and 27), which the design lists for deletion (design line 286). Name them.

### [NOTE] Task 27 places case_judgeable in the wrong file

Task 27 (line 300) says to delete `case_judgeable` from `diff_judge_plan.py`. It is defined here with `Judgeability` (lines 73-85) and imported by the plan (`diff_judge_plan.py:19`). The module docstring (lines 5-6) still describes the whole-case refusal.

### [NOTE] Task 22 describes is_test_side as a module function; it is a method

`is_test_side` and `is_test_source` are methods on `PythonFixCaseAdapter`, not module functions. Moving them into `python_test_side.py` means making them functions and updating the callers in `python_suppressions` and `python_grading`, which Task 22 does not say.

### [NOTE] Tasks 21 and 22 disagree on what the grade split uses

Task 22 (line 252) says to repoint "the grade split (Task 21)" to `python_test_side`. Task 21 says the split is by file existence at the start and never names a classifier. Design D9 (line 224) says the split is classified by `is_test_side`. If Task 21 uses the classifier, it depends on a module Task 22 creates. Say which.

### [NOTE] Task 10 leaves dead helpers and leaves store and runner inputs unspecified

Removing the rejection leaves `_plan_lists`, `_write_plans`, and their `plan_file_for` and `ARCHITECTURE_DIR` uses unused, although the design says deletion is real (design line 280). Separately, `build_slice_cases(repos, set_name, store, on_line)` (task line 140) does not say which store it takes. `record_slice_ranges` needs a `MetrologyStore` (`metrology_quality.py:65` passes `ctx.store`), while writing cases needs `BenchmarkRecordStore`. `has_code_change` also needs a runner and a timeout.

### [NOTE] Task 16 must check out the base branch, not only create it

`_enter_slice_branch` creates the base branch through `_checkout`, which checks it out. Task 16 (line 198) says "keep only creating" it. A plain branch create leaves HEAD detached, so P6's `branch: enter` would not fork from the base. Say to check it out. `_slice_branch` (lines 191-198) also becomes unused.

### [NOTE] Task 25 leaves the identity property reading the removed fields

The `identity` computation and the validator both read `IDENTITY_FIELDS` through `getattr`. Removing the five fields makes that raise `AttributeError` unless `IDENTITY_FIELDS` and that computation change. Task 25 names only `_canonical_identity`. The validator does make test 2 (line 284) fail validation, so the expected outcome is right; the path to it is not stated.

### [NOTE] Task 3 is a separate task for a check Task 15 can carry

Task 3 confirms `run_outcome`'s checkpoint kinds and adds two states that the tests in Task 15 would build anyway. It can fold into Task 15's test list. Its fallback (fix `_checkpoint_kind`) is already in D5.

### [NOTE] Task 7 says grade and judge need --repo made repeatable, but they already are

`grade` (`benchmark_grade.py:248-253`) and `judge` (`benchmark_judge.py:217-222`) already take `list[Path]`. Only `run` is singular (`benchmark_run.py:294-297`). The real change for those two is the option type and the store-directory source.

### [NOTE] Walkthrough does not run grade-public or run on a public set

Design line 367 requires `run`, `grade-public` and `report` on a public set to behave as in 0.25.2. Walkthrough step 8 checks only `report`. The `test_public_*` tests cover the code paths, but no walkthrough step runs the commands against the fixture.

### [NOTE] A load test the plan does not name imports code Task 21 changes

It imports `grade_one`, `grade_support` and `grading_fixtures`, and no task names it. The mechanical-update rule covers it, but nothing checks it. The design restates no NFR, so no new load test is needed.

### [PASS] Every design success criterion has a task

Each functional, technical and integration criterion maps to a task: the build (Task 11), the 100-case count (Task 35 step 2), `--until` (Tasks 5-6), replay fields (Tasks 16-17), the leak flag (Task 18), judging and refusal (Tasks 27-28), reasons (Task 29), `judge-check` (Task 30), the report (Tasks 31-32), prune (Task 33) and the first ranking (Task 36). The removed-name greps are in Tasks 24 and 35.

### [PASS] Every design Test Cases line is covered by a test task

I mapped all 60 lines to a test task. Examples: the first-landing case to Task 11.1, the usage-limit pause to Task 15.4, the judge-check interrupt to Task 30.7, the reason quote bounds to Task 29.6. None is uncovered.

### Run Digest

- Response length: 35680 chars
- Response is newline-free: no
- Tool calls made: 82
- Tool calls failed: 0
- Stop reason: end_turn
- Output budget: backend default
- System prompt: preset+append
- Settings sources: none
- Reasoning characters: 0
- Effort: xhigh
- Turns: 83
- Tokens — prompt / cached / cache write / completion / reasoning: 9681594 / 9353901 / 327605 / 182599 / not computed
- Duration: 758.2 s
- Cost: $1.15 (provider)
- `## Summary` located: yes
- `## Findings` located: yes
- Finding-shaped matches — whole response: 30
- Finding-shaped matches — inside fences: 0
- Finding-shaped matches — in findings section: 30
- Finding-shaped matches — surviving validation: 30
