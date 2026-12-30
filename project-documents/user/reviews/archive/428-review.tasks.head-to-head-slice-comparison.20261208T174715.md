---
docType: review
layer: project
reviewType: tasks
slice: head-to-head-slice-comparison
projectRules: [general.md]
project: squadron
verdict: FAIL
verdictSource: derived
sourceDocument: project-documents/user/tasks/428-tasks.head-to-head-slice-comparison.md
aiModel: haiku-xhigh-x2
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20261208
dateUpdated: 20261208
reviewedSha: f6cd4d34cc16f720b4850f9bfc62add76c79963f
reviewedBlob: c46f4710f7d22f151f59f421ba035dea93f5a984
reviewedBlobCurrent: false
injected:
  - key: input
    path: "project-documents/user/tasks/428-tasks.head-to-head-slice-comparison.md"
    chars: 62919
    sha256: 29e1be0889b2ad5484ba11972c0f90cba5e87c0446867b9e930b5138815a95b8
    whole: true
  - key: against
    path: "project-documents/user/slices/428-slice.head-to-head-slice-comparison.md"
    chars: 51809
    sha256: afd24eaf6f74d8179e9b61d254f3403c9bfca9a6aa7ee144a1f979ec75574a85
    whole: true
filesRead:
  - "src/squadron/benchmark/paired_stats.py"
  - "src/squadron/benchmark/grade_runner.py"
  - "src/squadron/data/pipelines/P6.yaml"
  - "src/squadron/benchmark/slice_task.py"
  - "src/squadron/benchmark/slice_discovery.py"
  - "src/squadron/cli/commands/metrology_quality.py"
  - "src/squadron/metrology/slice_range.py"
  - "src/squadron/benchmark/replay_outcome.py"
  - "src/squadron/benchmark/replay_one.py"
  - "src/squadron/metrology/benchmark_replay_enums.py"
  - "src/squadron/pipeline/run_outcome.py"
  - "src/squadron/benchmark/slice_runner.py"
  - "src/squadron/benchmark/replay_records.py"
  - "src/squadron/benchmark/grade_one.py"
  - "src/squadron/benchmark/replay_review_loop.py"
  - "src/squadron/benchmark/public_runner.py"
  - "src/squadron/benchmark/public_run_checks.py"
  - "src/squadron/benchmark/bench_refusals.py"
  - "src/squadron/metrology/benchmark_replay_models.py"
  - ".git/packed-refs"
  - "src/squadron/cli/commands/benchmark_grade.py"
  - "src/squadron/benchmark/slice_runner_wiring.py"
  - "src/squadron/benchmark/production_deps.py"
  - "src/squadron/pipeline/control_params.py"
  - "src/squadron/pipeline/item_resume.py"
  - "src/squadron/benchmark/public_import.py"
  - "src/squadron/pipeline/producer_only.py"
  - "src/squadron/cli/commands/run_producer_only.py"
  - "src/squadron/metrology/grade_models.py"
  - "src/squadron/benchmark/report_public.py"
  - "src/squadron/benchmark/slice_case_build.py"
  - "src/squadron/benchmark/python_fairness.py"
  - "src/squadron/metrology/benchmark_store.py"
  - "tests/benchmark/test_public_runner.py"
  - "src/squadron/benchmark/diff_judge_plan.py"
  - "src/squadron/benchmark/python_suite.py"
  - "src/squadron/pipeline/actions/branch.py"
searches:
  - "grep RESERVED_PARAMS|def producer_only_definition|def narrow_for_params|class CheckpointKind|def run_outcome|def _checkpoint_kind|LOOP_EXHAUSTED in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep classify_producer_run|class ProducerOutcome|_ABSENCE\\b|class RequalifyCache|RequalifyCache|absence_and_detail in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep harness_absent|def case_judgeable|def combine|def judge_pair|def fit\\b|def forfeit_for|def forfeit_judgment|def pairs_for|def check_size|JudgeHalted|_write_over_size in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep _collect_node_ids|def derive_project_id|class RepoOption|RepoOption\\b|make_sandbox_factory|def is_test_side|def is_test_source|fix_case_adapter_for|class FixCaseAdapter|PythonFixCaseAdapter|run_for_harness in /Users/manta/source/repos/manta/squadron/src"
  - "grep class GradeResult|hidden_|injection_|regression_|def passed|suite_|producer_new|lint_total|type_total|test_edits|config_edits|restore_tests|restore_test_files in /Users/manta/source/repos/manta/squadron/src/squadron/metrology"
  - "grep _merges_on_branch|BRANCH_CONTAINS_MERGES|multiple_landing|MULTIPLE_LANDINGS|NO_SLICE_PLAN_AT_FORK|def task_text_at|def parse_source_ref|_SOURCE_REF|def has_code_change|def record_slice_ranges|def load_context|slice_yield|def qualify_slice_candidate in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep class LoopReviewer|MODEL_JOIN|class ReviewModelClassifier|ReviewModelClassifier\\b|def classify_shipped_reviewer|def resolve_loop_reviewer|def refuse_changed_reviewer|def check_loop_reviewer|def _enter_slice_branch|BASE_BRANCH_PREFIX|SLICE_PRODUCER_STEP|SLICE_PIPELINE\\s*=|arms\\s*= in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep requalif|Requalification|CaseDrop|case_drops|_requalified|MAX_PAUSES_ANSWERED|def _produce|_diff_ref|def absence_and_detail in /Users/manta/source/repos/manta/squadron/src"
  - "grep class ReplayArm|REVIEW_LOOP|class ReviewLoopOutcome|class ImplementationReplay|class DiffRef|class ProducerConfigRef|tool_use|max_output_tokens|squadron_version in /Users/manta/source/repos/manta/squadron/src/squadron/metrology"
  - "list_files src/squadron/benchmark/{slice_discovery,slice_task,slice_case_build,slice_qualify*,slice_yield,slice_runner,slice_runner_wiring,replay_review_loop,public_runner,public_run_checks,bench_refusals,bench_runner,bench_report*,report_tables,report_fix_table,report_slice_table,pairwise_*,report_models,repo\u2026 in /Users/manta/source/repos/manta/squadron"
  - "list_files src/squadron/{pytest_trace,pipeline/until.py,cli/commands/run_until.py,cli/commands/benchmark_judge_check.py,cli/commands/benchmark_prune.py,benchmark/pytest_trace}/** in /Users/manta/source/repos/manta/squadron"
  - "grep \\.passed\\b|GradeMatrix|Exclusion|REFERENCE_FAILED|failed_reference_detail|pair_row|row_key_of|from squadron\\.benchmark\\.grade_matrix|from squadron\\.benchmark\\.report_rows|from squadron\\.benchmark\\.report_models|from squadron\\.benchmark\\.pairwise_models|latest_grader in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep restore_tests|restore_test_files|_grade_steps|run_hidden|run_regression|record_baseline|load_baseline|take_baseline|inject_hidden|REFERENCE_FAILED_GRADE|def grade_one|def _grade_steps in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep ^def |^class |^[A-Z_]+ =  in /Users/manta/source/repos/manta/squadron/src/squadron/benchmark/paired_stats.py"
  - "grep UnregisteredCaseKind|def report|fix-cases|def yield|CaseKind\\.FIX|FixCaseRunner|FIX_PIPELINE|_register_fix_runner|_issue_repository|_load_cases|public-cases import|slice-cases build in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep PerCaseSamples|estimate_sample_count|_pair_estimate|separability|import.*grade_estimate|from squadron.benchmark.grade_estimate in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "list_files tests/**/{test_fix_case_runner,runner_support,bench_config_support,report_support,interrupt_support,test_python_grading,test_grade_one,test_grade_one_hidden,test_grade_one_regression,test_grade_runner_resume,test_paired_stats,test_slice_requalify,test_mixed_kinds,test_public_runner,test_bench_report\u2026 in /Users/manta/source/repos/manta/squadron"
  - "list_files tests/**/{test_fix_case_runner,report_support,diff_judge_support,pairwise_support,test_benchmark_judge,test_public_wiring,test_replay_one,test_bench_runner_run,test_production_deps,test_benchmark_run_command,test_bench_refusals,test_public_leak_facts,test_public_runner,interrupt_support,test_run_out\u2026 in /Users/manta/source/repos/manta/squadron"
  - "list_files tests/**/{fixtures/*judge*,fixtures/slice_diff*,fixtures/judge_replies/*,fixtures/report_golden*,fixtures/fixfair_*,fixtures/git_log_samples*,fixtures/public_case*,fixtures/*.txt,*public_case*fixture*,*.json} in /Users/manta/source/repos/manta/squadron/tests/metrology"
  - "list_files tests/benchmark/fixtures/** in /Users/manta/source/repos/manta/squadron"
  - "grep harness_absent|case_judgeable|requalif|CaseDrop|case_drops|Requalification|REFERENCE_FAILED|reference_failed|OverSizeCase|over_size_case|over_size\\(|sample_size_estimate|SampleSizeEstimate|estimate_for|write_estimate|qualification_repeats|target_pass_rate|check_target_difference in /Users/manta/source/repos/manta/squadron/tests"
  - "grep hidden_|injection_|regression_|suite_|producer_new|\\.passed\\b|GradeResult\\( in /Users/manta/source/repos/manta/squadron/tests"
  - "grep superseded_tests|excluded_tests|grader_commands|hidden_tests|hidden_fixtures|fix_case_adapter_for|FixCaseAdapter|PythonFixCaseAdapter|is_test_side|is_test_source|derive_project_id|RepoOption|make_sandbox_factory in /Users/manta/source/repos/manta/squadron/tests"
  - "grep slice_qualification|SliceQualification|fix_qualification|FixQualification|QualificationOutcome|CandidateRejection|TestRejection|HiddenTestVerdict|fix_qualification_record_id|BRANCH_CONTAINS_MERGES|MULTIPLE_LANDINGS|multiple_landings|NO_SLICE_PLAN_AT_FORK|no_slice_plan_at_fork|NO_REGRESSION_SIGNAL in /Users/manta/source/repos/manta/squadron/tests"
  - "grep def open_store|def resolve_store_dir|def build_production_services|def build_production_grade_services|def judge_deps|class _Sandboxes|class LeakRuleSource|def make_deps|def subject_diff|def repo_root_for|class ReferenceDiffReader|def grader_commands_for|def trace_plugin_dir|def copy_trace_plugin|PL\u2026 in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep benchmark\\.target_pass_rate_difference|benchmark\\.qualification_repeats|benchmark\\.judge_max_prompt_chars|target_pass_rate|qualification_repeats|judge_max_prompt_chars|def check_target_difference in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep class OverSizeCase|class OverSizePair|class DiffJudgment|class LeakHit|class SliceCandidateRejection|class JudgeReason|excerpt|MAX_|class JudgeCheck|class SliceQualification|class CandidateRejection|class TestRejection|class HiddenTestVerdict|class QualificationOutcome|class FixQualification in /Users/manta/source/repos/manta/squadron/src/squadron/metrology"
  - "grep over_size|OverSize|fix_qualification|slice_qualification|sample_size_estimate|def write_|def .*_for\\(|def latest_|def delete_record|def record_location|qualification in /Users/manta/source/repos/manta/squadron/src/squadron/metrology"
  - "grep ^\\s*(name|step|type):|^\\s*- (name|step|type):|on_exhaust|^\\w+:\\s*$ in /Users/manta/source/repos/manta/squadron/data/pipelines"
  - "grep revise-code|devlog-4|summary-6|branch-5|close-out in /Users/manta/source/repos/manta/squadron"
  - "grep ^\\s*(sol|fable|opus|sonnet|haiku)\\s*=|^\\[aliases\\]|^\\[models|^aliases|sol\\s*= in /Users/manta/source/repos/manta/squadron/data"
  - "grep WINNER|REASON|Reply|reply format|^## |pick in /Users/manta/source/repos/manta/squadron/data/benchmark/pairwise-diff-judge.md"
  - "grep --samples|--max-cost-per-replay|--retry-harness|--producer-only|--keep|--repo|--set|--judge-cost|--judge-model|--review-model|--max-cost\\b|--no-pause-hook|--prompt-file|_dispatch-run in /Users/manta/source/repos/manta/squadron/src/squadron/cli"
  - "grep pytest_trace|executionEnvironments|addopts|tracing|trace in /Users/manta/source/repos/manta/squadron/pyproject.toml"
  - "list_files {commands/sq/benchmark.md,commands/agents/sq-benchmark/SKILL.md,docs/PIPELINES.md,CHANGELOG.md,project-documents/user/reference/head-to-head,project-documents/user/slices/428-slice.head-to-head-slice-comparison.md,project-documents/user/slices/archive/*.md} in /Users/manta/source/repos/manta/squadron"
  - "grep WINNER|REASON|^#|pick|quote in /Users/manta/source/repos/manta/squadron/src/squadron/data/benchmark/pairwise-diff-judge.md"
  - "grep archive|def record_slice_ranges|def _design|slices/|def _list|\\.target\\b|load_context in /Users/manta/source/repos/manta/squadron/src/squadron/metrology/slice_range.py"
  - "grep archive|slices/|slice-ranges|load_context|\\.target in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands"
  - "grep user/slices|slices/|archive|slice_index_of|def list_|def discover|design_files|_DESIGN in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "list_files project-documents/user/slices/**/*.md in /Users/manta/source/repos/manta/squadron"
  - "grep merge-base|merge_base|fork_sha|fork=|def _fork|first.parent|landing|def _indices|slices_dir|DESIGN|ARTIFACT in /Users/manta/source/repos/manta/squadron/src/squadron/metrology/slice_range.py"
  - "list_files project-documents/user/slices/{archive,archived}/** in /Users/manta/source/repos/manta/squadron"
  - "grep def review_loop_outcome|def resolve_loop_reviewer|effort_sent|LoopReviewer\\(|ReviewLoopOutcome\\(|def _loop_outcome in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep check_loop_reviewer|refuse_changed_reviewer|resolve_loop_reviewer|bench_refusals|def check_|def refuse in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands"
  - "grep \"sha\"|'sha'|committed|def .*commit in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/actions"
  - "grep loop_reviewer|def check_public_facts|def preflight_public|class RunServices|class JudgeServices|LoopReviewer in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep \\.absence\\b|absence_class|AbsenceClass\\.HARNESS|\\.leak\\b|leak\\.verdict|LeakVerdict in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep grader_commands|GraderCommand in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep extra\\s*=|ConfigDict\\(|model_config in /Users/manta/source/repos/manta/squadron/src/squadron/metrology"
  - "grep repo_root_for|repos\\b|class GradingAdapter|class PythonGradingAdapter|def normalize\\b|project_id|derive_project|def config\\(|GradingAdapter\\b in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep v0\\.25\\.2|v0\\.25\\.1 in /Users/manta/source/repos/manta/squadron/.git"
  - "grep def config\\(|import.*report_support|from tests\\.benchmark\\.report_support|report_support\\.config in /Users/manta/source/repos/manta/squadron/tests"
  - "grep pairwise_support|diff_judge_support|slice_case_support|public_import_support|grading_fixtures|grade_support|runner_support|slice_runner_support|slice_pipeline_support|interrupt_support in /Users/manta/source/repos/manta/squadron/tests"
  - "grep --repo|RepoOption|repo_root|open_store\\(|build_production_grade_services|build_production_services|judge_deps\\( in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/benchmark_grade.py"
  - "list_files /Users/manta/source/repos/manta/squadron/.git/refs/tags/v0.25* in ."
  - "grep --repo|RepoOption|repo_root_for|--judge-model|--judge-cost in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/benchmark_judge.py"
  - "grep --repo|RepoOption|repo_root_for|def run_command|def run\\( in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/benchmark_run.py"
  - "grep ^def |typer\\.Option\\(|narrow_for_params|producer_only|--producer-only in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/run.py"
  - "grep . in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/run.py"
  - "grep typer\\.Option\\(|@benchmark_slice|def |--keep|sweep|make_sandbox|build_deps|yield in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/benchmark_slice.py"
  - "grep make_sandbox_factory|RepoOption|--repo|requalif|CaseDrop|case_drops|harness_absent|GradeResult|hidden_|superseded|judge|run_slice|SliceCaseRunner in /Users/manta/source/repos/manta/squadron/tests/load"
  - "grep test_fix_case_runner in /Users/manta/source/repos/manta/squadron/tests"
  - "grep async def _run_pipeline|def _run_pipeline|async def _load_run_definition|def _run_pipeline_sdk|async def _run_pipeline_sdk in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands"
  - "grep over_size_record|slice_world in /Users/manta/source/repos/manta/squadron/tests"
  - "grep adapter|class FixCaseAdapter|class FixPipelineDriver|def collect|def inject_hidden|def restore_test_files|def is_test_side|def is_test_source in /Users/manta/source/repos/manta/squadron/src/squadron/benchmark/fairness.py"
  - "grep adapter in /Users/manta/source/repos/manta/squadron/src/squadron/benchmark/production_deps.py"
  - "grep adapter: |adapter=|class FixCaseRunner|self\\._adapter|def __init__ in /Users/manta/source/repos/manta/squadron/src/squadron/benchmark/fix_case_runner.py"
  - "grep WaitOutcome\\b|^from |^import  in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/run_outcome.py"
  - "grep adapter:|adapter\\s*:|class QualifyDeps in /Users/manta/source/repos/manta/squadron/src/squadron/benchmark"
  - "grep case_judgeable|harness_absent in /Users/manta/source/repos/manta/squadron/src/squadron/benchmark"
  - "grep dataclasses|replace\\(|def producer_only_definition|return ProducerOnlySelection in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/producer_only.py"
  - "grep ^\\s*(sol|fable|opus|sonnet|haiku)\\s*=|^\\[aliases\\]|^\\[aliases\\.|^(sol|fable|opus|sonnet|haiku)\\b in /Users/manta/source/repos/manta/squadron/src/squadron/data"
  - "grep max-cost-per-replay|--samples|--retry-harness|store_dir|metrology\\.store_dir|STORE_DIR in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep prompt-file|\"--model\"|\"--profile\"|def dispatch_run|typer\\.Option\\( in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/dispatch_run.py"
  - "grep _pairs\\b|2\\s*\\*\\s*share|2 \\* share|compare_pair in /Users/manta/source/repos/manta/squadron/src/squadron/benchmark/pairwise_report.py"
  - "grep fairness|requalif|CaseDrop|case_drops in /Users/manta/source/repos/manta/squadron/src"
  - "grep QUALIFICATION_REPEATS_KEY|TARGET_PASS_RATE_DIFFERENCE_KEY|JUDGE_MAX_PROMPT_CHARS_KEY|qualification_repeats|target_pass_rate in /Users/manta/source/repos/manta/squadron"
  - "grep fairness|requalif|CaseDrop|case_drops in /Users/manta/source/repos/manta/squadron/src/squadron/benchmark"
  - "grep def collect|def grader_commands|def restore_test_files|def inject_hidden|class GradingAdapter|class PythonGradingAdapter in /Users/manta/source/repos/manta/squadron/src/squadron/benchmark"
  - "grep NO_SLICE_PLAN_AT_FORK|no_slice_plan_at_fork|no_regression_signal|def parse_source_ref|def task_text_at in /Users/manta/source/repos/manta/squadron/src"
  - "grep def classify_producer_run|class RequalifyCache|def absence_and_detail|harness_absent|def combine|def judge_pair|def fit\\b|_collect_node_ids in /Users/manta/source/repos/manta/squadron/src"
  - "grep def derive_project_id|class RepoOption|RepoOption\\b|def make_sandbox_factory|def is_test_side|def is_test_source|fix_case_adapter_for|class FixCaseAdapter|run_for_harness in /Users/manta/source/repos/manta/squadron/src"
  - "list_files src/squadron/benchmark/*.py in /Users/manta/source/repos/manta/squadron"
  - "grep RESERVED_PARAMS|producer_only_definition|def narrow_for_params|UNTIL|RUN_UNTIL|class CheckpointKind|LOOP_EXHAUSTED|AGENT_QUESTION|AWAITS_HUMAN|USAGE_LIMIT|usage_limit|def _checkpoint_kind|resets_at in /Users/manta/source/repos/manta/squadron/src"
  - "grep class ProducerOutcome|class AbsenceClass|_ABSENCE\\b|MAX_PAUSES_ANSWERED|awaits_human|agent_question|standing in /Users/manta/source/repos/manta/squadron/src"
  - "grep SLICE_PIPELINE|SLICE_PRODUCER_STEP|BASE_BRANCH_PREFIX|_enter_slice_branch|producer-only|no-pause-hook|review-model|REVIEW_LOOP|ReviewLoopOutcome|def _diff_ref in /Users/manta/source/repos/manta/squadron/src"
  - "grep def resolve_loop_reviewer|def refuse_changed_reviewer|class LoopReviewer|MODEL_JOIN|class ReviewModelClassifier|def classify_shipped_reviewer|def check_loop_reviewer|import .*public_runner|from squadron.benchmark.public_runner in /Users/manta/source/repos/manta/squadron/src"
  - "grep class ProducerConfigRef|squadron_version|tool_use|max_output_tokens in /Users/manta/source/repos/manta/squadron/src"
  - "grep narrow_for_params|narrow_definition|_load_run_definition|def _run_pipeline|def _run_pipeline_sdk|def _handle_prompt_only_init|dry_run|PRODUCER_ONLY_FLAG|producer_only in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/run.py"
  - "grep ^(def |class |[A-Z_]+ = )|^    [a-z_]+: |separability|PerCaseSamples in /Users/manta/source/repos/manta/squadron/src/squadron/benchmark/paired_stats.py"
  - "grep restore_test|def restore_|lint_total|type_total|config_edits|test_edits|suite_passed|producer_new|grader_identity|class GradeResult|hidden_|regression_|def passed|injection_ in /Users/manta/source/repos/manta/squadron/src"
  - "grep GradeResult\\b|ReferenceGrade\\b|ImplementationGrade\\b|grade_one\\b|from squadron.benchmark.grade_one|import .*grade_one in /Users/manta/source/repos/manta/squadron/src"
  - "grep GRADE|grade_record|RECORD_TYPE|_grade\\b.*=|public in /Users/manta/source/repos/manta/squadron/src/squadron/metrology/models.py"
  - "grep write_grade|write_reference_grade|grade_one\\(|build_production_grade_services|grade_one|ImplementationGrade|reference_grade|implementation_grade in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands"
  - "grep class PublicGrade|GradeResult|ImplementationGrade|hidden_|regression_|\\.passed\\b in /Users/manta/source/repos/manta/squadron/src/squadron/metrology/public_case_models.py"
  - "grep PublicGrade\\b|public_grade\\b|grade_one|GradeResult in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "list_files tests/**/{test_run_outcome,test_control_params,test_run_producer_only*,test_slice_requalify,test_mixed_kinds,test_report_public,test_public_grade,test_public_leak_facts,test_public_runner,test_replay_one,test_replay_outcome,test_slice_runner,test_slice_pipeline_end_to_end,test_bench_refusals}*.py in /Users/manta/source/repos/manta/squadron"
  - "list_files tests/**/{test_slice_case_build,test_slice_discovery,test_slice_build_end_to_end,test_benchmark_slice_build,test_slice_case_sample,test_grade_one_hidden,test_grade_one_regression,test_python_grading_inject,test_python_grading_clashes,test_paired_stats_estimate,test_grade_runner_resume,test_grade_one\u2026 in /Users/manta/source/repos/manta/squadron"
  - "list_files tests/**/{test_fix_case_runner,test_python_fairness,test_python_boundary,test_python_trace*,test_trace_*,test_test_sets,test_test_first,test_python_injection_parse,test_slice_qualify*,test_slice_yield,test_real_commit_verdicts,test_file_states,test_diff_classify,test_case_build,test_issue_freeze,tes\u2026 in /Users/manta/source/repos/manta/squadron"
  - "list_files {tests/load/test_slice_runner_concurrency.py,tests/cli/test_benchmark_report_public.py,tests/cli/test_benchmark_slash_command.py,tests/cli/test_benchmark_judge.py,tests/cli/test_benchmark_grade.py,tests/cli/test_benchmark_report.py,tests/cli/test_benchmark_run_command.py,tests/benchmark/test_benchma\u2026 in /Users/manta/source/repos/manta/squadron"
  - "grep report_golden|from tests\\.benchmark\\.report_support|from tests\\.benchmark\\.test_fix_case_runner|test_fix_case_runner import|report_support import|import report_support|report_support\\.config|bench_config_support in /Users/manta/source/repos/manta/squadron/tests"
  - "grep derive_project_id|class RepoOption|RepoOption|def open_store|def resolve_store_dir|def build_production_grade_services|def build_production_services|def judge_deps|def build_production_judge|class _Sandboxes|class LeakRuleSource|def repo_root_for|class ReferenceDiffReader|repos:  in /Users/manta/source/repos/manta/squadron/src"
  - "list_files src/squadron/cli/commands/benchmark*.py in /Users/manta/source/repos/manta/squadron"
  - "grep pairwise_support|diff_judge_support|ReportWorld|fixture_world|make_world|def test_|slice|public in /Users/manta/source/repos/manta/squadron/tests/cli/test_benchmark_report.py"
  - "grep pairwise_support|diff_judge_support|pairwise_support import|from tests.benchmark.pairwise_support|from tests.benchmark.diff_judge_support in /Users/manta/source/repos/manta/squadron/tests"
  - "grep repo_root_for|def subject_diff in /Users/manta/source/repos/manta/squadron/src/squadron/benchmark"
  - "grep from squadron\\.benchmark\\.(report_rows|grade_matrix|report_models|pairwise_models|pairwise_report|bench_report|report_tables|pair_row|separability|grade_estimate|qualify_stages|file_states|diff_classify) import|import squadron\\.benchmark\\.(report_rows|grade_matrix) in /Users/manta/source/repos/manta/squadron"
  - "grep latest_grader|UnregisteredCaseKind|CaseKind\\.FIX|FIX_PIPELINE|FixCaseRunner|_register_fix_runner|_issue_repository|case_drops|CaseDrop\\b in /Users/manta/source/repos/manta/squadron"
  - "grep latest_grader|UnregisteredCaseKind|CaseKind\\.FIX|FIX_PIPELINE|FixCaseRunner|_register_fix_runner|_issue_repository|case_drops|CaseDrop\\b|write_estimate|EstimateInputs|estimate_for|latest_estimate in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep latest_grader|UnregisteredCaseKind|CaseKind\\.FIX|FixCaseRunner|case_drops|CaseDrop\\b|write_estimate|EstimateInputs|sample_size_estimate|estimate in /Users/manta/source/repos/manta/squadron/tests"
  - "grep public_runner import|from squadron\\.benchmark\\.public_runner import|import \\(|LoopReviewer|resolve_loop_reviewer|refuse_changed_reviewer|classify_shipped_reviewer|ReviewModelClassifier|MODEL_JOIN in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep loop_reviewer|LoopReviewer|resolve_loop_reviewer|refuse_changed_reviewer|from squadron\\.benchmark\\.public_runner import in /Users/manta/source/repos/manta/squadron/src/squadron/benchmark"
  - "grep _merges_on_branch|BRANCH_CONTAINS_MERGES|def has_code_change|def record_slice_ranges|def load_context|def build_slice_cases|def write_case|def write_case_set|def order_candidates|def _order_key|sha256\\(|OverSizeCase|over_size_case|def write_over_size|def over_size_cases_for|def case_judgeable|def fo\u2026 in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep def |RepoOption|make_sandbox_factory|build_deps|slice_yield|keep|sweep|suite|repeats|install|set_name|--set|@app|\\.command\\( in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/benchmark_slice.py"
  - "grep RequalifyCache|NO_REGRESSION_SIGNAL|no_regression_signal|class PythonGradingAdapter|class Python\\w*Adapter|def grader_commands_for|class GraderCommand|check_target_difference|target_pass_rate_difference|BENCHMARK_QUALIFICATION_REPEATS_KEY|qualification_repeats|class GradingAdapter|class .*Protocol in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "list_files {commands/sq/benchmark.md,commands/agents/sq-benchmark/SKILL.md,docs/PIPELINES.md,CHANGELOG.md,project-documents/user/architecture/420-arch.model-benchmark.md,project-documents/user/reference/head-to-head,tests/metrology/fixtures,tests/benchmark/runner_support.py,tests/benchmark/bench_config_support\u2026 in /Users/manta/source/repos/manta/squadron"
  - "grep grader_commands|case\\.grader_commands|def build_public_case|SEED_SEPARATOR =|def get_case\\b|def write_case_set|def get_case_set|check_loop_reviewer|def inject_hidden|inject_hidden in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep Absent is not zero in /Users/manta/source/repos/manta/squadron/project-documents/user/architecture/420-arch.model-benchmark.md"
  - "grep _dispatch-run|aliases\\.sol|^\\[aliases\\.sol\\]|sol\\s*=|fix-cases build|executionEnvironments|pytest_trace|addopts in /Users/manta/source/repos/manta/squadron"
  - "grep requalif|absence_and_detail|case_judgeable|harness_absent|REFERENCE_FAILED|test_grade_one_reference|def test_.*drop|judge-cost|judge_cost|max-cost-per-replay|max_cost_per_replay|leak.*absence|absence.*leak in /Users/manta/source/repos/manta/squadron/tests"
  - "grep def pairs_for|def diff_prompt|class LeakHit|excerpt|def public_report_text|def make_report_command|class DiffJudgment|def judge_check|JudgeCheck|def _judge_pair|def normalize\\b|PairState|FIRST_REVIEW|first_review in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep def two_landings_of_one_slice|def branch_with_target_merge|def no_design_at_fork|def no_task_file_at_fork|def docs_only_slice|def no_landing|two_landings_of_one_slice|branch_with_target_merge|no_task_file_at_fork|docs_only_slice in /Users/manta/source/repos/manta/squadron/tests"
  - "grep \"--samples\"|\"--retry-harness\"|\"--judge-model\"|\"--prompt-file\"|\"--profile\"|\"--set\"|\"--count\"|\"--seed\"|\"--keep\"|\"--producer-only\" in /Users/manta/source/repos/manta/squadron/src/squadron/cli"
  - "grep review_loop|ReviewLoopOutcome|loop_reviewer|resolve_loop_reviewer in /Users/manta/source/repos/manta/squadron/src/squadron/benchmark/public_runner.py"
  - "grep item_params\\(|def resume_item|def item_resume|ResumeRequest\\(|def resume_run|item_resume import|from squadron.pipeline.item_resume in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep exhausted\\b.*[:=]|class ProducerConfigRef|class ProducerConfigRef\\(|tool_use: |max_output_tokens: |squadron_version: |class StepState in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep HarnessFailure|harness_failure|trace_plugin_dir|copy_trace_plugin|PLUGIN_SUBDIR|is_test_side|is_test_source|_configured_testpaths in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep pytest_trace|trace_plugin|plugin_dir|squadron_suite|reporter|fixcase_plugin in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep PythonFixCaseAdapter|python_fairness import|from squadron\\.benchmark\\.python_fairness|from squadron\\.benchmark\\.python_boundary|from squadron\\.benchmark\\.python_injection|fix_case|FixCase in /Users/manta/source/repos/manta/squadron"
  - "grep candidate_from_case\\(|candidate_from_case,|issue_number\\( in /Users/manta/source/repos/manta/squadron/src/squadron/benchmark"
  - "grep def checkout_branch|ENTER|op == \"enter\"|BranchOp\\.ENTER|def _enter|clean|integration_target|read_integration_target in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep v0\\.25\\.2|v0\\.25\\.3 in /Users/manta/source/repos/manta/squadron/.git"
  - "list_files tests/metrology/fixtures/*.json in /Users/manta/source/repos/manta/squadron"
  - "list_files .git/{refs/tags/*,packed-refs,HEAD,config} in /Users/manta/source/repos/manta/squadron"
  - "grep ^v?0\\.25\\.[0-9] in /Users/manta/source/repos/manta/squadron/CHANGELOG.md"
  - "grep def _grade_steps|def take_baseline|def record_baseline|def load_baseline|def run_hidden|def run_regression|def failed_reference_detail|REFERENCE_FAILED_GRADE\\s*=|def grade_estimate|class SampleSizeEstimate|class PairEstimate|def estimate_sample_count|^def z_total|class Exclusion|class GradeMatrix|de\u2026 in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep merge-base|merge_base|def fork|fork_sha|first.parent|--first-parent|def _fork|landing in /Users/manta/source/repos/manta/squadron/src/squadron/benchmark"
  - "grep resets_at|usage_limit|USAGE_LIMIT|failure_detail in /Users/manta/source/repos/manta/squadron/src/squadron/metrology/benchmark_replay_models.py"
  - "grep merge-base|merge_base|fork_sha|first-parent|--first-parent|parent in /Users/manta/source/repos/manta/squadron/src/squadron/metrology/slice_range.py"
  - "grep from squadron\\.cli|import squadron\\.cli in /Users/manta/source/repos/manta/squadron/src/squadron/benchmark"
  - "grep def load_context|target|class QualityContext in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/metrology_quality_support.py"
  - "grep def resolve_diff_base|def _exit_git_failed|raise typer\\.Exit|sys\\.exit|raise SystemExit|typer\\.Exit\\(|class .*Exit in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep def resolve_diff_base|def _exit_git_failed in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep model_validator|field_validator|extra=|ConfigDict|compute_case_id|def build\\(|case_id ==|case_id !=|must match|does not match in /Users/manta/source/repos/manta/squadron/src/squadron/metrology/benchmark_models.py"
turns: 197
promptTokens: 19587301
cachedTokens: 18816582
cacheWriteTokens: 770553
completionTokens: 405570
durationSeconds: 1688.1
costUsd: 2.429407
runId: run-20261208-p5-372af785
squadronVersion: 0.25.3
findings:
  - id: F001
    severity: fail
    category: error-handling
    summary: "A git failure in the case build never raises, so Tasks 10 and 11 cannot pass as written"
    location: "src/squadron/metrology/slice_range.py:181-205"
  - id: F002
    severity: concern
    category: sequencing
    summary: "Task 22 breaks pyright before Task 23 removes the only caller that needs the fix adapter"
    location: "src/squadron/benchmark/production_deps.py:159-192"
  - id: F003
    severity: concern
    category: sequencing
    summary: "Task 1 commits the design correction to the target branch before the slice branch exists"
    location: "project-documents/user/tasks/428-tasks.head-to-head-slice-comparison.md:64"
  - id: F004
    severity: concern
    category: completeness
    summary: "Task 13 leaves the reviewer lookup's signature and wiring unnamed"
    location: "src/squadron/benchmark/run_services.py:71"
  - id: F005
    severity: concern
    category: claim-accuracy
    summary: "Tasks 13 and 16 say slice reviewer records are built \"as public replays do\", and they are not"
    location: "src/squadron/benchmark/replay_review_loop.py:71"
  - id: F006
    severity: concern
    category: completeness
    summary: "Task 14 leaves a `requalify` helper behind, and the grep criteria cannot pass in kept modules"
    location: "src/squadron/benchmark/public_runner.py:164"
  - id: F007
    severity: concern
    category: completeness
    summary: "Task 21 does not name the readers of `GradeResult.passed` or the estimate it removes"
    location: "src/squadron/benchmark/grade_runner.py:67-96"
  - id: F008
    severity: concern
    category: claim-accuracy
    summary: "Task 15 names `run_outcome` as the way to get `CheckpointKind`, but that function has a different shape"
    location: "src/squadron/pipeline/run_outcome.py:54"
  - id: F009
    severity: concern
    category: design
    summary: "Task 4 adds `run_until` to `RESERVED_PARAMS` without a flag value, and the obvious constant creates an import cycle"
    location: "src/squadron/pipeline/control_params.py:40"
  - id: F010
    severity: concern
    category: correctness
    summary: "Task 10 does not say which landing or function the new build uses"
    location: "src/squadron/benchmark/slice_discovery.py:87"
  - id: F011
    severity: concern
    category: claim-accuracy
    summary: "Task 27 places `case_judgeable` in the wrong file"
    location: "src/squadron/benchmark/diff_pairs.py:80"
  - id: F012
    severity: concern
    category: scope
    summary: "`report` keeps its `--repo` option, which the design removes"
    location: "src/squadron/cli/commands/benchmark_grade.py:321"
  - id: F013
    severity: concern
    category: sizing
    summary: "Task 24 bundles too many deletions into one commit"
    location: "project-documents/user/tasks/428-tasks.head-to-head-slice-comparison.md:268"
  - id: F014
    severity: concern
    category: sizing
    summary: "Task 31 is one task covering a model, a build, a ranking, a footer and nine tests"
    location: "project-documents/user/tasks/428-tasks.head-to-head-slice-comparison.md:353"
  - id: F015
    severity: concern
    category: format
    summary: "Thirteen task sub-lists lack the required checkboxes"
    location: "project-documents/user/tasks/428-tasks.head-to-head-slice-comparison.md:50"
  - id: F016
    severity: concern
    category: error-handling
    summary: "Task 33 does not say what `prune-legacy` does with an unreadable record file"
    location: "project-documents/user/tasks/428-tasks.head-to-head-slice-comparison.md:381"
  - id: F017
    severity: fail
    category: design-consistency
    summary: "Task 19 refuses resuming any benchmark whose replays predate the running version, contradicting the public-path criterion"
    location: "project-documents/user/tasks/428-tasks.head-to-head-slice-comparison.md:221"
  - id: F018
    severity: concern
    category: test-coverage
    summary: "Task 20 says to keep public cases in a test file that has none, and deletes the helper that file imports"
    location: "tests/cli/test_benchmark_report.py:22"
  - id: F019
    severity: concern
    category: test-coverage
    summary: "Task 14 gives the wrong count of requalification tests"
    location: "tests/benchmark/test_public_runner.py:174"
  - id: F020
    severity: concern
    category: dead-code
    summary: "Task 21 leaves two dead estimate constants in `paired_stats`"
    location: "src/squadron/benchmark/paired_stats.py:25"
  - id: F021
    severity: concern
    category: resume
    summary: "An `--until` stop is lost when the run is resumed through `--item`"
    location: "src/squadron/pipeline/item_resume.py:283"
  - id: F022
    severity: concern
    category: data-flow
    summary: "Nothing carries `resets_at` from the replay to `bench_runner`"
    location: "src/squadron/metrology/benchmark_replay_models.py#ImplementationReplay"
  - id: F023
    severity: concern
    category: error-handling
    summary: "The build takes its target from a CLI helper that can fall back silently"
    location: "src/squadron/review/git_utils.py:405"
  - id: F024
    severity: concern
    category: sequencing
    summary: "Task 22 leaves importers that survive until Tasks 23–24 and are broken by its own moves"
    location: "src/squadron/benchmark/python_fairness.py:33"
  - id: F025
    severity: concern
    category: test-coverage
    summary: "Test Case on quotes marked for the PM has no test"
    location: "project-documents/user/tasks/428-tasks.head-to-head-slice-comparison.md:339"
  - id: F026
    severity: concern
    category: dead-code
    summary: "Items that should be removed by the steps that make them dead are not named"
    location: "src/squadron/benchmark/slice_runner.py:59"
  - id: F027
    severity: note
    category: dead-code
    summary: "Task 21 leaves two dead constants above the lines it deletes"
    location: "src/squadron/benchmark/paired_stats.py:25"
  - id: F028
    severity: note
    category: dead-code
    summary: "Dead code left after Tasks 10 and 24"
    location: "src/squadron/benchmark/slice_task.py:114"
  - id: F029
    severity: note
    category: claim-accuracy
    summary: "The archive listing in Task 10 has no archive to read and no reader for one"
    location: "src/squadron/benchmark/slice_task.py:98"
  - id: F030
    severity: note
    category: test-coverage
    summary: "`pairwise_support.py` is dead once Tasks 14 and 20 run, and it imports a module Task 20 deletes"
    location: "tests/benchmark/pairwise_support.py:12"
  - id: F031
    severity: note
    category: test-coverage
    summary: "A load test pins the judge's pair counts and is not named"
    location: "tests/load/test_diff_judge_load.py:46"
  - id: F032
    severity: note
    category: completeness
    summary: "Task 16 does not say what the cf registration receives as its target"
    location: "src/squadron/benchmark/slice_runner.py:121"
  - id: F033
    severity: note
    category: claim-accuracy
    summary: "Task 7 describes `--repo` on `grade` and `judge` as new; both already take it, and `derive_project_id` takes a string"
    location: "src/squadron/cli/commands/benchmark_grade.py:248"
  - id: F034
    severity: note
    category: claim-accuracy
    summary: "Task 12's ordering key is a private helper with a different separator"
    location: "src/squadron/benchmark/public_import.py:161"
  - id: F035
    severity: note
    category: process
    summary: "Commit steps do not name paths, and the working tree already has unrelated edits"
    location: "project-documents/user/tasks/428-tasks.head-to-head-slice-comparison.md:64"
  - id: F036
    severity: pass
    category: claim-accuracy
    summary: "Most named code exists where the task file says, and the checked claims match"
    location: "project-documents/user/tasks/428-tasks.head-to-head-slice-comparison.md"
  - id: F037
    severity: pass
    category: coverage
    summary: "Every line of the design's Test Cases section has a task test"
    location: "project-documents/user/slices/428-slice.head-to-head-slice-comparison.md:415"
  - id: F038
    severity: pass
    category: claim-accuracy
    summary: "The tag Task 2 needs exists"
    location: ".git/refs/tags/v0.25.2"
  - id: F039
    severity: note
    category: sequencing
    summary: "Task 1 commits the design on the target before creating the slice branch"
    location: "project-documents/user/tasks/428-tasks.head-to-head-slice-comparison.md:64"
  - id: F040
    severity: note
    category: ambiguity
    summary: "Task 29 names an \"edited copy\" that is not in the repo, and a field the schema does not have"
    location: "project-documents/user/tasks/428-tasks.head-to-head-slice-comparison.md:322"
  - id: F041
    severity: note
    category: ambiguity
    summary: "Task 30's `--count` on a rerun is ambiguous"
    location: "project-documents/user/tasks/428-tasks.head-to-head-slice-comparison.md:337"
  - id: F042
    severity: note
    category: test-coverage
    summary: "Two report behaviours have no test"
    location: "project-documents/user/tasks/428-tasks.head-to-head-slice-comparison.md:357"
  - id: F043
    severity: note
    category: ambiguity
    summary: "Several steps leave a file choice open or name a private helper"
    location: "project-documents/user/tasks/428-tasks.head-to-head-slice-comparison.md:161"
  - id: F044
    severity: note
    category: ambiguity
    summary: "Task 15 has no public path to the checkpoint kind"
    location: "project-documents/user/tasks/428-tasks.head-to-head-slice-comparison.md:185"
  - id: F045
    severity: note
    category: ambiguity
    summary: "Task 17 does not name the classification and record fields it adds"
    location: "project-documents/user/tasks/428-tasks.head-to-head-slice-comparison.md:208"
  - id: F046
    severity: note
    category: ambiguity
    summary: "Task 25 does not say how the removed identity fields are hashed"
    location: "src/squadron/metrology/benchmark_models.py:137"
  - id: F047
    severity: note
    category: proportionality
    summary: "Proportionality: two tasks could be merged"
    location: "project-documents/user/tasks/428-tasks.head-to-head-slice-comparison.md:78"
---

# Review: tasks — slice 428

**Verdict:** FAIL
**Model:** haiku-xhigh-x2

## Recipe

Recipe `haiku-xhigh-x2`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh, 1 of 2 | review | haiku-xhigh | claude-haiku-5-5 | ok | 28 findings | $1.1197 |
| review haiku-xhigh, 2 of 2 | review | haiku-xhigh | claude-haiku-5-5 | ok | 25 findings | $1.3053 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 32 → 26 findings | $0.0044 |

## Findings

### [FAIL] A git failure in the case build never raises, so Tasks 10 and 11 cannot pass as written

`record_slice_ranges` does not raise on a git failure. `resolve_slice_landings` catches `_GitCallFailed`, logs a WARNING and returns `RangeUnresolvedReason.GIT_ERROR` (slice_range.py:75-81). `_merge_outcome` stores that as the slice's `reason` (:214-215). The CLI checks it afterwards with `_exit_if_git_failed` (cli/commands/metrology_quality.py:73). Task 10 (line 139) says "A git failure raises a named error; no set version is written", and Task 11 item 9 (line 155) expects a named error, a non-zero exit and no set version. Built as written, a failed landing lookup becomes an ordinary per-slice reason, the build finishes, and `write_case_set` writes a set that silently lacks those slices. Task 10 must say to check each result's `reason` for `GIT_ERROR` and raise before the set is written. Failures in `run_git` for the design-file listing do raise `SliceHarnessError` (slice_task.py:53-54), so the two paths behave differently and the plan should say so.

Reviewer: haiku-xhigh, run 1

### [CONCERN] Task 22 breaks pyright before Task 23 removes the only caller that needs the fix adapter

Task 22 (line 253) deletes `fix_case_adapter_for` and says to "repoint any remaining caller to the grading adapter". The live caller is `_register_fix_runner`, which builds `QualifyDeps(adapter=fix_case_adapter_for(...))` (production_deps.py:175). `QualifyDeps.adapter` is typed `FixCaseAdapter` (qualify_types.py:72), and that protocol has `collect` (fairness.py:129). `GradingAdapter` has `restore_test_files` and `inject_hidden` (grading_adapter.py:51-70) and no `collect`, so the repoint does not type-check. Task 23 (line 260) removes `_register_fix_runner` after Task 22's pyright criterion (line 255). Swap Tasks 22 and 23, or have Task 22 drop the fix-runner registration.

Reviewer: haiku-xhigh, run 1

### [CONCERN] Task 1 commits the design correction to the target branch before the slice branch exists

Task 1 reads the target and checks it out (line 48), edits the design there, and commits (line 64). Only after that does `git checkout -b 428-slice…` run (line 66). The first commit therefore lands on the target, and the slice branch starts from it. Create or switch to the slice branch first, then edit and commit on it.

Reviewer: haiku-xhigh, run 1

### [CONCERN] Task 13 leaves the reviewer lookup's signature and wiring unnamed

`RunServices.loop_reviewer` is a zero-argument `Callable[[], LoopReviewer]`. `check_loop_reviewer` calls `services.loop_reviewer()` (public_run_checks.py:45). It is wired as `loop_reviewer=public_runner.loop_reviewer` (production_deps.py:287), and the method is `PublicCaseRunner.loop_reviewer` (public_runner.py:143-144), which hard-codes `fix-reviewed` through `resolve_loop_reviewer(self._pipelines, …)`. Task 13 (line 170) asks `check_loop_reviewer` to resolve the reviewer for the case kind's pipeline "through the runner registered for the kind", but names none of these three. Name the new signature and the wiring change.

Also raised in run 2: "Slice benchmarks would check the reviewer against `fix-reviewed`, not `P6`" (src/squadron/benchmark/production_deps.py:287)

Reviewer: haiku-xhigh, run 1

### [CONCERN] Tasks 13 and 16 say slice reviewer records are built "as public replays do", and they are not

Task 16 (line 198) says to build the slice `ReviewLoopOutcome` "as public replays do, with the reviewer from `resolve_loop_reviewer(SLICE_PIPELINE, …)`". No replay does that. Every replay gets its record from `review_loop_outcome(state)` (replay_outcome.py:158). That function takes `reviewer_alias` from the `review-model` param and `reviewer_model` from the first review call's metadata (replay_review_loop.py:81-95). `resolve_loop_reviewer` is only used by the refusal check (public_run_checks.py:45, via public_runner.py:143). Changing `review_loop_outcome` also changes public records, which breaks the design's criterion that the public report is unchanged. The plan must say whether the change is scoped to slice replays. Design D5's claim about public replays (design line 189) is also wrong.

Also raised in run 2: ""As public replays do" is not what public replays do" (src/squadron/benchmark/replay_review_loop.py:71)

Reviewer: haiku-xhigh, run 1

### [CONCERN] Task 14 leaves a `requalify` helper behind, and the grep criteria cannot pass in kept modules

Task 14 removes `PublicCaseRunner.requalify` (line 175), but `_requalified_again` (public_runner.py:164) and the docstring at :115 survive. `public_runner.py` is kept, so the criterion at line 179 fails. Kept modules also contain "fairness" or "CaseDrop" in comments: `adapter.py:4`, `grading_adapter.py:4-5`, `python_tree_files.py:3`, `registry.py:35` and `replay_one.py:5`. Tasks 14 (line 179), 22 (line 255), 24 (line 274) and 35 (line 403) all require empty greps over `src/`. Name the helper and these comments.

Reviewer: haiku-xhigh, run 1

### [CONCERN] Task 21 does not name the readers of `GradeResult.passed` or the estimate it removes

Task 21 removes the `passed` property (grade_models.py:295), but `_result_text` reads `result.passed` (grade_runner.py:74) and `_tally` reads `record.result.passed` (:95). The printed grade summary depends on those. Task 21 also deletes `grade_estimate` but does not name its importer, `grade_runner.py:22`, or the `estimate_note` field (:64). The grade command imports `EstimateInputs` (benchmark_grade.py:21), prints `summary.passed` (:153) and reads `check_target_difference` (:183). None of these is named. D9 says the grade measures and never decides, so Task 21 should say what replaces the pass/fail tally and the estimate line.

Also raised in run 2: "Task 21 deletes `grade_estimate` but names none of its callers" (src/squadron/benchmark/grade_runner.py:197)

Reviewer: haiku-xhigh, run 1

### [CONCERN] Task 15 names `run_outcome` as the way to get `CheckpointKind`, but that function has a different shape

Task 15 (line 185) says to "compute the state's `CheckpointKind` with `run_outcome`". `run_outcome` takes a `WaitOutcome` argument (run_outcome.py:54-57) and returns a dict. The kind is `checkpoint_document(state, load_definition)["kind"]` (:126, :142), and the classifier `_checkpoint_kind` at :159 is private. The task should name `checkpoint_document` and state how to build its arguments, or say to make `_checkpoint_kind` public.

Reviewer: haiku-xhigh, run 1

### [CONCERN] Task 4 adds `run_until` to `RESERVED_PARAMS` without a flag value, and the obvious constant creates an import cycle

`RESERVED_PARAMS` maps each key to the CLI flag text for its rejection message (control_params.py:40-56). Task 4 (line 84) adds `RUN_UNTIL = "run_until"` with no value. The flag constant `UNTIL_FLAG` is to live in `pipeline/until.py` (line 85), and `narrow_until_for_params` there imports `RUN_UNTIL` from `control_params` (line 86). If `control_params` imports `UNTIL_FLAG`, the two modules import each other. The task should give the value (`"--until"`) directly or move `UNTIL_FLAG` into `control_params`.

Also raised in run 2: "Task 4 cannot give `RUN_UNTIL` a `RESERVED_PARAMS` value without a cycle or a duplicated literal" (src/squadron/pipeline/control_params.py:40)

Reviewer: haiku-xhigh, run 1

### [CONCERN] Task 10 does not say which landing or function the new build uses

`discover` takes `newest = landings[-1]` (slice_discovery.py:87) and rejects multi-landing slices (:88-94). Task 10 (line 137) says the build uses the first, oldest landing. The task does not say whether the build calls `discover` (slice_case_build.py:74 does today) or new code. Also, `load_context(cwd: str | None)` (metrology_quality_support.py:54) and `record_slice_ranges(repo_root: str, …)` (slice_range.py:183) take strings, but Task 10 (line 139) passes a `Path`. Say which function picks the landing and convert the paths.

Reviewer: haiku-xhigh, run 1

### [CONCERN] Task 27 places `case_judgeable` in the wrong file

Task 27 (line 299) says to delete `case_judgeable` from `diff_judge_plan.py`. The function is defined in `diff_pairs.py:80`. `diff_judge_plan.py` only imports it (:19) and calls it (:181). Correct the location, and note that the import and call go too.

Also raised in run 2: "Task 27 names the wrong file for `case_judgeable`" (src/squadron/benchmark/diff_pairs.py:80)

Reviewer: haiku-xhigh, run 1

### [CONCERN] `report` keeps its `--repo` option, which the design removes

`report_command` takes `--repo` and passes it to `_report` (benchmark_grade.py:321-328). D12 (design line 258) says `report` and `judge-check` "take none", and the API (design line 303) has no `--repo`. Neither Task 7 nor Task 32 (line 373) removes it.

Reviewer: haiku-xhigh, run 1

### [CONCERN] Task 24 bundles too many deletions into one commit

Task 24 has five bullets (lines 269-273) that delete about 25 modules and their tests, four metrology types, two store method groups, envelope fields and record constants, a config key, a pyproject entry and fixtures, all in one commit. The design's own mitigation is "Deletion goes in groups, each ending with the full benchmark and CLI tests" (design line 489). Split it: (a) the qualification modules and their tests; (b) the metrology types, store methods, envelope fields and config key; (c) the trace plugin, its pyproject entry and fixtures.

Reviewer: haiku-xhigh, run 1

### [CONCERN] Task 31 is one task covering a model, a build, a ranking, a footer and nine tests

Task 31 (lines 353-369) covers the models, the build, comparability, completeness, the ranking with intervals and Bradley–Terry, the side measures, the footer and nine tests. Each file must stay "near 300 lines". Split it into comparability and completeness; the ranking and the against-shipped and effect-of-review tables; and the side measures and footer. This also matches the design's three-file split (design line 248, D11).

Reviewer: haiku-xhigh, run 1

### [CONCERN] Thirteen task sub-lists lack the required checkboxes

The convention is a checkbox on every item and subitem. These lists have none: Task 1 (lines 50-61), Task 6 (98-104), Task 8 (119-122), Task 11 (147-157), Task 15 (189-192), Task 16 (201-203), Task 21 (242-245), Task 25 (282-285), Task 27 (301-307), Task 29 (324-330), Task 30 (340-348), Task 31 (360-368) and Task 33 (384-388). Without boxes, the task-checker cannot record those tests as done.

Also raised in run 2: "Task file items and subitems lack checkboxes" (project-documents/user/tasks/428-tasks.head-to-head-slice-comparison.md:97)

Reviewer: haiku-xhigh, run 1

### [CONCERN] Task 33 does not say what `prune-legacy` does with an unreadable record file

Task 33 reads every record file raw with `json.loads` (line 381). It does not say what happens to a file that is not JSON or is not an envelope. If the delete pass treats it as legacy, the prune deletes data it could not read. If it skips it silently, the store's "Skipping unreadable metrology record" WARNING (named in line 385) stays. The task should say: skip it, log a WARNING that names the file, and never delete it. Add a test that a corrupt file is listed, logged and kept.

Reviewer: haiku-xhigh, run 1

### [FAIL] Task 19 refuses resuming any benchmark whose replays predate the running version, contradicting the public-path criterion

Task 19 implements design D11 (design line 245): before any dispatch on a benchmark that already holds replays, `run` refuses when a stored replay's `squadron_version` differs from the running version. Each replay stores that version (`src/squadron/benchmark/replay_records.py:101`). Every public benchmark recorded before this release carries an older version, so after the upgrade `sq benchmark run` refuses to resume it. The design's Integration requirement (design line 367) says public `run` must behave as in 0.25.2, with re-qualification as the only exception. No task reconciles the two. The PM must decide which rule holds before Task 19 starts. Task 36's "rerun to resume" depends on the same decision.

Reviewer: haiku-xhigh, run 2

### [CONCERN] Task 20 says to keep public cases in a test file that has none, and deletes the helper that file imports

Task 20 (line 231) says to keep "the public cases" of this file. All six tests run against `fixture_world`, imported from `report_support.py` at line 22. Two of them (lines 97–105) check the estimate that Task 21 deletes. Task 20 also deletes `report_support.py` (line 228), so the file breaks at import. `pairwise_support.py` imports `report_support` at line 12 and loses its last live importers in Task 20, but no task deletes it. The design's Migration Plan (design line 290) says `report_support` is "rewritten for the new report", not deleted, so Task 20 and the design disagree.

Reviewer: haiku-xhigh, run 2

### [CONCERN] Task 14 gives the wrong count of requalification tests

Task 14 (line 178) says to delete "`test_public_runner`'s three requalification tests". `TestRequalify` (lines 174–237) holds six test functions, seven cases with the parametrize at line 208, all calling `requalify` or `_requalified`. Line 35 imports `_requalified`, which Task 14 removes. Deleting three leaves four failing tests. Lines 191 and 211 pin the drop behaviour that D7 reverses and need the note Task 14 asks for. The other four test removed methods and go with the removal.

Reviewer: haiku-xhigh, run 2

### [CONCERN] Task 21 leaves two dead estimate constants in `paired_stats`

Task 21 (line 240) deletes `paired_stats` from `PerCaseSamples` (line 106) to the end. `PROJECTED_SAMPLE_COUNTS` (line 25) and `MIN_SAMPLES_FOR_VARIANCE` (line 27) sit above that point, so they survive. The design's Migration Plan (design line 286) names both for deletion. Only the `z_total` import (line 18) is named in the task.

Reviewer: haiku-xhigh, run 2

### [CONCERN] An `--until` stop is lost when the run is resumed through `--item`

`item_params` drops every stored reserved key with a warning (line 283), and `resume_item` calls it (line 155). Once `RUN_UNTIL` is reserved (Task 4), an item resume of an `--until` run stops running steps after `revise-code`, so devlog, the merge (P6 has `merge: "true"`) and summary all run. Task 5 (line 91) refuses `--until` only with `--producer-only`. `check_producer_only_flags` (`src/squadron/cli/commands/run_producer_only.py:40-61`) refuses `--producer-only` with `--from`, `--item` and `--flagged` for this reason. Design D5 (line 186) says a resume keeps the stop, so Task 5 should refuse the same flags.

Reviewer: haiku-xhigh, run 2

### [CONCERN] Nothing carries `resets_at` from the replay to `bench_runner`

Task 15 (line 187) has `bench_runner` print "the replay id and `resets_at` from the checkpoint document". `resets_at` is computed by `checkpoint_document` (`src/squadron/pipeline/run_outcome.py:154`), which `replay_one` never stores. `ImplementationReplay` has no reset field, and `bench_runner` sees only the record. The task has to name a carrier, and the Task 15 test (line 192) asserts the printed line.

Reviewer: haiku-xhigh, run 2

### [CONCERN] The build takes its target from a CLI helper that can fall back silently

Task 10 (line 139) reads the target with `load_context(repo).target`. `load_context` (`src/squadron/cli/commands/metrology_quality_support.py:54`) lives in the CLI layer, and `squadron.benchmark` imports nothing from `squadron.cli` today. It takes `cwd: str | None`, but the build passes a `Path`, which fails pyright. It resolves the target through `resolve_diff_base`, which returns `DEFAULT_DIFF_BASE` when cf is unavailable or the read fails. That is a silent fallback, which the project rules forbid, and it could read a repo's slices at the wrong target without an error. The task should name a benchmark-side reader that raises.

Reviewer: haiku-xhigh, run 2

### [CONCERN] Task 22 leaves importers that survive until Tasks 23–24 and are broken by its own moves

Task 22 (line 252) deletes `copy_trace_plugin` from `python_tree_files`. `python_fairness.py:33` and `python_boundary.py:24` still import it, and both modules are deleted only in Task 24. Task 22 also moves `HarnessFailure` and `harness_failure` out of `fairness.py`, but `file_states.py:23`, `qualify_sandbox.py:37`, `qualify_stages.py:21`, `slice_qualify.py:18` and `test_first.py:23` import them from there and survive until Tasks 23–24. The Task 22 gate ("tests pass") cannot hold at its commit. Repoint those importers in Task 22, or move the deletions into the same group.

Reviewer: haiku-xhigh, run 2

### [CONCERN] Test Case on quotes marked for the PM has no test

Design Test Cases (design line 459) requires a quote not in its side's diff to be "stored as not found and marked for the PM". Task 29 test 5 (line 328) covers the storage. Task 30's `present()` (line 337) marks unfound quotes, but no judge-check test (lines 339–348) asserts the mark.

Reviewer: haiku-xhigh, run 2

### [CONCERN] Items that should be removed by the steps that make them dead are not named

After Task 14, `candidate_for` (`slice_runner.py:90`, wired at `slice_runner_wiring.py:54`) and `candidate_from_case` (`slice_runner.py:59-68`) have no callers. After Task 16, `_slice_branch` (line 191) has none. After Task 10, `_plan_lists` (`slice_task.py:114`) has none. `SliceCandidateRejection.BRANCH_CONTAINS_MERGES` and `NO_SLICE_PLAN_AT_FORK` (`metrology/slice_case_models.py:44,47`) are produced only by checks Task 10 removes. Task 24 names only "the slice rejection values only qualification used". The design requires deletion to be real (design line 280).

Reviewer: haiku-xhigh, run 2

### [NOTE] Task 21 leaves two dead constants above the lines it deletes

`PROJECTED_SAMPLE_COUNTS` (line 25) and `MIN_SAMPLES_FOR_VARIANCE` (line 27) sit above `PerCaseSamples` (line 106), so Task 21's "lines from `PerCaseSamples` to the end" (line 240) leaves them. The design's Migration Plan names both (design line 286). Add them to Task 21's list.

Reviewer: haiku-xhigh, run 1

### [NOTE] Dead code left after Tasks 10 and 24

`_plan_lists` and `_write_plans` (slice_task.py:114-129) exist only for the plan check that Task 10 removes. The slice rejection values `MULTIPLE_LANDINGS`, `BRANCH_CONTAINS_MERGES`, `NO_SLICE_PLAN_AT_FORK` and `NO_REGRESSION_SIGNAL` (slice_case_models.py:43-49) are used only by code those tasks remove. Task 24 (line 271) refers to "the slice rejection values only qualification used", which does not clearly name them. List them.

Reviewer: haiku-xhigh, run 1

### [NOTE] The archive listing in Task 10 has no archive to read and no reader for one

Task 10 (line 139) lists design files "under `project-documents/user/slices/` and its archive". No `slices/archive/` exists in this repository. The kept fork reader `_ls_tree` lists only direct children (slice_task.py:98-104). An archived design would therefore come back as `no_design_at_fork`. Drop the archive from the listing, or make the reader recurse into it.

Reviewer: haiku-xhigh, run 1

### [NOTE] `pairwise_support.py` is dead once Tasks 14 and 20 run, and it imports a module Task 20 deletes

`pairwise_support.py` imports `ReportWorld` and `config` from `report_support` (line 12). Its users, `test_bench_report_kinds.py`, `test_mixed_kinds.py`, `test_pairwise_render.py` and `test_pairwise_report.py`, are deleted by Tasks 14 and 20. Task 2 repoints its `config` import, and Task 26 (line 293) edits `over_size_record`, which no kept test calls. Delete the module in Task 20.

Reviewer: haiku-xhigh, run 1

### [NOTE] A load test pins the judge's pair counts and is not named

`test_diff_judge_load.py` asserts `judged == 200` and `judged == 10` (lines 46, 62) on today's pair plan. Task 27's pair set reverses that. The general rule covers the change, but naming the file under Task 27 makes the count change visible.

Reviewer: haiku-xhigh, run 1

### [NOTE] Task 16 does not say what the cf registration receives as its target

`_enter_slice_branch` returns the target branch, and `register(sandbox.tree, sandbox.tree.name, target, index)` receives it (slice_runner.py:121-123). Task 16 (line 197) keeps only the base-branch creation. It does not say what the registration should get in place of the returned value.

Reviewer: haiku-xhigh, run 1

### [NOTE] Task 7 describes `--repo` on `grade` and `judge` as new; both already take it, and `derive_project_id` takes a string

`grade` already declares a repeatable `--repo` (benchmark_grade.py:248-253), and so does `judge` (benchmark_judge.py:220). Task 7 (line 112) reads as if they do not. Only the shared option type changes. Separately, `derive_project_id(cwd: str)` (identity.py:135) takes a string, while Task 7 (line 110) calls it with a path.

Reviewer: haiku-xhigh, run 1

### [NOTE] Task 12's ordering key is a private helper with a different separator

Task 12 (line 161) gives the key as `sha256(f"{seed}:{case_id}")` and says to reuse `public_import.order_candidates`' key helper. The helper is the private `_order_key(seed, instance)` (public_import.py:161-162). It joins with `SEED_SEPARATOR` and takes an instance id. Make it public and state the separator, or spell out the key in the task.

Reviewer: haiku-xhigh, run 1

### [NOTE] Commit steps do not name paths, and the working tree already has unrelated edits

The git status at session start shows `DEVLOG.md` and a `cases.json` under `reference/` as modified. The commit markers name no paths, so a broad `git add` would commit them into slice work, including the Task 1 commit on the target. Name the paths for each commit.

Reviewer: haiku-xhigh, run 1

### [PASS] Most named code exists where the task file says, and the checked claims match

I checked these against the code and they match: P6's step names (P6.yaml:21-47 give `branch-0` through `summary-6`); `run_outcome` and `LOOP_EXHAUSTED` (run_outcome.py:159-174); `classify_producer_run`, `_ABSENCE` and `ProducerOutcome` (replay_outcome.py:48-59, 162); `absence_and_detail` (replay_records.py:33); `JudgePlan.harness_absent` (diff_judge_plan.py:83); `combine`, `judge_pair` and `fit`; `RequalifyCache` (replay_deps.py:43); `parse_source_ref` (slice_qualify_run.py:47); `derive_project_id` (identity.py:135); `RepoOption` and `make_sandbox_factory` (benchmark_fix_cases.py:49, 54); `run_for_harness` and `HarnessFailure` (fairness.py:77-94); the trace helpers (python_tree_files.py:94-101); `config()` (report_support.py:41) and its nine `fix_case` importers; the metrology names, config keys and `BenchmarkCase` fields; the pyproject `executionEnvironments` entry (pyproject.toml:124-127); and the model aliases (models.toml).

Reviewer: haiku-xhigh, run 1

### [PASS] Every line of the design's Test Cases section has a task test

I mapped each of the 60 lines in the design's Test Cases section (lines 417-476) to a named test. Each has a task test that asserts it, with the signal the design names.

Reviewer: haiku-xhigh, run 1

### [PASS] The tag Task 2 needs exists

`v0.25.2` exists as a loose ref, so Task 2's temporary worktree and the 0.25.2 public-case fixture step can run.

Reviewer: haiku-xhigh, run 1

### [NOTE] Task 1 commits the design on the target before creating the slice branch

The commit (line 64) comes before `git checkout -b` (line 66), so the design correction lands on the target. Recent commits on `main` include docs, so this may be intended. Confirm it.

Reviewer: haiku-xhigh, run 2

### [NOTE] Task 29 names an "edited copy" that is not in the repo, and a field the schema does not have

Line 322 says to render `slice_diff.diff` against "an edited copy", which must be created first. Test 6 (line 329) asserts `reasons_dropped`, but Task 26 (line 291) names `first_reasons_dropped` and `second_reasons_dropped`.

Reviewer: haiku-xhigh, run 2

### [NOTE] Task 30's `--count` on a rerun is ambiguous

Line 337 has `sample_pairs` skip checked pairs. Line 343 expects a rerun to continue at the sixth pair. It is unclear whether `--count` then means N new checks or N in total.

Reviewer: haiku-xhigh, run 2

### [NOTE] Two report behaviours have no test

Design D11 (design line 248) says adjacent rows whose paired interval spans zero are marked "not distinguishable". No Task 31 test checks it. Design line 464 says a leaked replay's flag is printed. Task 31 test 8 counts the flag but does not check the printed output.

Reviewer: haiku-xhigh, run 2

### [NOTE] Several steps leave a file choice open or name a private helper

Task 12 (line 161) says "`slice_case_build.py` or a new `slice_case_sample.py`"; it also reuses `public_import._order_key`, which is private. Task 19 (line 221) says "`bench_refusals.py` (or `public_run_checks.py`)". Pick one of each.

Reviewer: haiku-xhigh, run 2

### [NOTE] Task 15 has no public path to the checkpoint kind

`run_outcome` returns a dict with string kinds and takes a `WaitOutcome` argument (`src/squadron/pipeline/run_outcome.py:54-59`). `_checkpoint_kind` is private (line 159). Name `checkpoint_document(state, load_pipeline)["kind"]` or a public helper.

Reviewer: haiku-xhigh, run 2

### [NOTE] Task 17 does not name the classification and record fields it adds

The task adds `first_review_commit_sha` to the returned classification, but never names `ProducerClassification` (`replay_outcome.py:34`) or `ReplayFields` (`replay_records.py:44`), where the fields go.

Reviewer: haiku-xhigh, run 2

### [NOTE] Task 25 does not say how the removed identity fields are hashed

`_identity_id` (line 137) and `build` (line 176) read the identity fields by name. After the five fields are removed, those reads raise `AttributeError` unless they are dropped from the field list and `[]` is hashed for them. The task says only that the hash must not change.

Reviewer: haiku-xhigh, run 2

### [NOTE] Proportionality: two tasks could be merged

Task 3 is a one-test confirmation whose only consumer is Task 15, so it could fold into Task 15. Tasks 34 and 35 could also merge. The file's 36 tasks fit the slice, so no split is needed.

Reviewer: haiku-xhigh, run 2

### Run Digest

- Response length: 26564 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 197
- Tokens — prompt / cached / cache write / completion / reasoning: 19587301 / 18816582 / 770553 / 405570 / not computed
- Duration: 1688.1 s
- Cost: $2.43
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
