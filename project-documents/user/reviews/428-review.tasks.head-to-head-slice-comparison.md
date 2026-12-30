---
docType: review
layer: project
reviewType: tasks
slice: head-to-head-slice-comparison
projectRules: [general.md]
project: squadron
verdict: CONCERNS
verdictSource: derived
sourceDocument: project-documents/user/tasks/428-tasks.head-to-head-slice-comparison.md
aiModel: haiku-xhigh-x2
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20261208
dateUpdated: 20261208
reviewedSha: 81b7ff4ab99010c4201d5d9384b2a72bd3269a88
reviewedBlob: 4cdffb61b1e06bcf9d3f4e430f40bdce4d4c34fd
reviewedBlobCurrent: true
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
  - "src/squadron/data/pipelines/P6.yaml"
  - "src/squadron/cli/commands/run.py"
  - "src/squadron/pipeline/control_params.py"
  - "src/squadron/cli/commands/run_producer_only.py"
  - "src/squadron/benchmark/replay_outcome.py"
  - "src/squadron/pipeline/run_outcome.py"
  - "src/squadron/benchmark/replay_one.py"
  - "src/squadron/metrology/benchmark_replay_models.py"
  - "src/squadron/benchmark/bench_runner.py"
  - "src/squadron/benchmark/public_runner.py"
  - "src/squadron/benchmark/public_run_checks.py"
  - "src/squadron/benchmark/slice_runner.py"
  - "src/squadron/benchmark/replay_review_loop.py"
  - "src/squadron/benchmark/case_runners.py"
  - "src/squadron/benchmark/diff_pairs.py"
  - "src/squadron/replay/judge.py"
  - "src/squadron/benchmark/replay_records.py"
  - "src/squadron/benchmark/paired_stats.py"
  - "src/squadron/benchmark/grade_checks.py"
  - "src/squadron/metrology/slice_range.py"
  - "src/squadron/pipeline/item_resume.py"
  - "src/squadron/pipeline/producer_only.py"
  - "src/squadron/benchmark/slice_runner_wiring.py"
  - "src/squadron/metrology/grade_models.py"
  - "src/squadron/benchmark/grade_one.py"
  - "src/squadron/benchmark/fairness.py"
  - "src/squadron/benchmark/grading_adapter.py"
  - "src/squadron/benchmark/python_fairness.py"
  - "src/squadron/benchmark/slice_task.py"
  - "src/squadron/benchmark/slice_discovery.py"
  - "src/squadron/benchmark/bench_refusals.py"
  - "src/squadron/benchmark/diff_judge_plan.py"
  - "src/squadron/metrology/slice_case_models.py"
  - "src/squadron/benchmark/public_import.py"
  - "src/squadron/metrology/benchmark_models.py"
  - "src/squadron/metrology/benchmark_store.py"
  - "src/squadron/metrology/store.py"
  - "src/squadron/benchmark/grade_plan.py"
  - "src/squadron/benchmark/pairwise_report.py"
searches:
  - "list_files src/squadron/benchmark/*.py in /Users/manta/source/repos/manta/squadron"
  - "list_files src/squadron/metrology/*.py in /Users/manta/source/repos/manta/squadron"
  - "list_files src/squadron/cli/commands/benchmark*.py in /Users/manta/source/repos/manta/squadron"
  - "list_files src/squadron/pipeline/*.py in /Users/manta/source/repos/manta/squadron"
  - "list_files tests/benchmark/**/*.py in /Users/manta/source/repos/manta/squadron"
  - "grep classify_producer_run|def _checkpoint_kind|LOOP_EXHAUSTED|USAGE_LIMIT|class CheckpointKind|def run_outcome|AGENT_QUESTION|AWAITS_HUMAN in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep RESERVED_PARAMS|PRODUCER_ONLY|producer_only|narrow_for_params|def producer_only_definition in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep class ProducerOutcome|class AbsenceClass|_ABSENCE\\b|def absence_and_detail|class ReplayArm|REVIEW_LOOP in /Users/manta/source/repos/manta/squadron/src"
  - "grep class RequalifyCache|Requalification|requalif|class CaseDrop|case_drops in /Users/manta/source/repos/manta/squadron/src"
  - "grep ^def |narrow_for_params\\(|apply_producer_only\\(|pipeline changed shape|changed shape in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/run.py"
  - "grep changed shape|def narrow_for_params|def check_producer_only_flags in /Users/manta/source/repos/manta/squadron/src"
  - "grep P6|pipeline_name|name: P6 in /Users/manta/source/repos/manta/squadron/src/squadron/benchmark/slice_runner.py"
  - "grep def _run_pipeline|_run_pipeline_sdk|def _.*dry|async def |def _run_|def _execute in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/run.py"
  - "grep ^(name|type|steps|  - name|- name|  name):|name: (branch|implement|close-out|revise-code|devlog|summary|merge)|^\\s*- name: |\\bname: \\S+ in /Users/manta/source/repos/manta/squadron/data/pipelines/P6.yaml"
  - "list_files **/P6* in /Users/manta/source/repos/manta/squadron"
  - "grep drops|def |case_drops|CaseDrop|retry_harness|resets_at|USAGE_LIMIT in /Users/manta/source/repos/manta/squadron/src/squadron/benchmark/bench_runner.py"
  - "grep class CaseKindRunner|class SliceCaseRunner|class PublicCaseRunner|class FixCaseRunner|def requalify|def classify|def resume|def run\\( in /Users/manta/source/repos/manta/squadron/src/squadron/benchmark"
  - "grep class BenchmarkRun|model_config|extra=|ConfigDict|class _Base|class .*BaseModel in /Users/manta/source/repos/manta/squadron/src/squadron/metrology/benchmark_replay_models.py"
  - "grep class ProducerConfigRef|tool_use|max_output_tokens|class ReviewLoopOutcome|class DiffRef in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep def check_loop_reviewer|def refuse_changed_reviewer|def resolve_loop_reviewer|class LoopReviewer|MODEL_JOIN|class ReviewModelClassifier|def classify_shipped_reviewer in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep retry_harness|retry-harness|max_cost_per_replay|max-cost-per-replay|check_loop_reviewer|def run|NoReplayCapError|no_cap in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/benchmark_run.py"
  - "grep ^from|^import|^    [A-Za-z_]+,$ in /Users/manta/source/repos/manta/squadron/src/squadron/benchmark/replay_review_loop.py"
  - "grep ^from squadron|^import squadron in /Users/manta/source/repos/manta/squadron/src/squadron/benchmark/bench_plan.py"
  - "grep def restore_test_files|def restore_tests|restore_test_files|restore_tests|def _collect_node_ids|def inject_hidden|def grader_commands|def grader_commands_for|def is_test_side|def is_test_source|def harness_failure|class HarnessFailure|PLUGIN_SUBDIR|def trace_plugin_dir|def copy_trace_plugin|REFERENC\u2026 in /Users/manta/source/repos/manta/squadron/src"
  - "grep class GradeResult|hidden_|injection_|regression_|def passed|lint_total|type_total|test_edits|producer_new|suite_|class ReferenceGrade|baseline|class GradeRecord|sample_size_estimate|SampleSizeEstimate|PairEstimate|write_estimate|estimate_for|latest_estimate in /Users/manta/source/repos/manta/squadron/src/squadron/metrology"
  - "grep target_pass_rate_difference|check_target_difference|qualification_repeats|REFERENCE_FAILED|_merges_on_branch|BRANCH_CONTAINS_MERGES|NO_SLICE_PLAN_AT_FORK|no_slice_plan_at_fork|no_regression_signal|multiple_landings|MULTIPLE_LANDINGS in /Users/manta/source/repos/manta/squadron/src"
  - "grep RECORD_TYPE_\\w+ = |def delete_record|def record_location|Skipping unreadable metrology record|reference_grade|implementation_grade|public_grade|GradeResult in /Users/manta/source/repos/manta/squadron/src/squadron/metrology"
  - "grep GradeResult|grade_store|write_grade|RECORD_TYPE|public_grade|PublicGrade|ReferenceGrade|ImplementationGrade in /Users/manta/source/repos/manta/squadron/src/squadron/benchmark/public_grade_plan.py"
  - "grep class ReferenceGrade|class ImplementationGrade|class PublicGrade|class .*Grade\\w*\\(BaseModel\\)|GradeRecord|kind|def write_\\w+|def \\w+_for\\b in /Users/manta/source/repos/manta/squadron/src/squadron/metrology/grade_records.py"
  - "grep class OverSize|class DiffJudgment|class LeakHit|def over_size|def write_over_size|def over_size_cases|class JudgeReason|MAX_JUDGE|class .*Judge\\w*\\(BaseModel\\)|def combine|class Outcome|INCONSISTENT|INVALID\\b in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep judge_max_prompt_chars|JUDGE_MAX|judge_cost|JudgeHalted|def check_size|_write_over_size|def _judge_pair|def judge_pair|def combine|def fit|harness_absent|case_judgeable|class JudgePlan|def pairs_for|def forfeit_for|def forfeit_judgment|FIRST_REVIEW|class PairState in /Users/manta/source/repos/manta/squadron/src"
  - "grep def derive_project_id|RepoOption|def make_sandbox_factory|def open_store|def resolve_store_dir|def order_candidates|def load_context|def record_slice_ranges|def build_public_case|def config\\(|def fix_case\\(|^CAPS|^CONFIG|^SQ_PATH|class FakeSandbox|class RecordingInvoker|def write_case_set|def write_\u2026 in /Users/manta/source/repos/manta/squadron/src /Users/manta/source/repos/manta/squadron/tests"
  - "grep def derive_project_id|RepoOption\\b|def make_sandbox_factory|def open_store|def resolve_store_dir|def order_candidates|def load_context|def record_slice_ranges|def build_public_case|def config\\(|def fix_case\\(|^CAPS|^CONFIG|^SQ_PATH|class FakeSandbox|class RecordingInvoker|def write_case_set|def writ\u2026 in /Users/manta/source/repos/manta/squadron/src"
  - "grep def fix_case\\(|^CAPS|^CONFIG|^SQ_PATH|class FakeSandbox|class RecordingInvoker|def config\\(|def slice_repo|def two_landings_of_one_slice|def branch_with_target_merge|def no_design_at_fork|def no_task_file_at_fork|def docs_only_slice|def no_landing|def write_repo in /Users/manta/source/repos/manta/squadron/tests"
  - "grep def compare_pair|def pair_seed|def bootstrap_mean_interval|def estimate_sample_count|PROJECTED_SAMPLE_COUNTS|MIN_SAMPLES_FOR_VARIANCE|def z_total|^from .*separability|def normalize\\b|class LeakVerdict|LEAKED = |SCAN_UNAVAILABLE|NO_LEAK|def absence_and_detail|class ReplayFields|def build_record|def e\u2026 in /Users/manta/source/repos/manta/squadron/src"
  - "grep ^class |^def |^[A-Z_]+ = |^from |^import  in /Users/manta/source/repos/manta/squadron/src/squadron/benchmark/paired_stats.py"
  - "grep AbsenceClass\\.HARNESS|\\.absence is|\\.absence ==|absence is not None|\\.absence\\b in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep PerCaseSamples|class PerCase|_pair_estimate\\b|from squadron.benchmark.paired_stats import|import paired_stats in /Users/manta/source/repos/manta/squadron"
  - "grep pytest_trace|addopts|executionEnvironments|squadron_fixcase|-p  in /Users/manta/source/repos/manta/squadron/pyproject.toml"
  - "grep pytest_trace|squadron.benchmark.pytest_trace|plugin_dir|-p squadron|PYTEST_PLUGINS|trace_plugin_dir|copy_trace_plugin in /Users/manta/source/repos/manta/squadron"
  - "list_files {CHANGELOG.md,docs/PIPELINES.md,commands/sq/benchmark.md,commands/agents/sq-benchmark/SKILL.md,data/benchmark/pairwise-diff-judge.md,tests/cli/test_benchmark_slash_command.py,tests/load/test_slice_runner_concurrency.py,tests/benchmark/bench_config_support.py,tests/benchmark/runner_support.py,tests/b\u2026 in /Users/manta/source/repos/manta/squadron"
  - "grep pairwise-diff-judge|def judge_prompt\\b|_dispatch-run|def _dispatch_run in /Users/manta/source/repos/manta/squadron/src"
  - "grep ^\\[aliases\\]|^(sol|fable|sonnet|opus|haiku|astra)\\s*=|^\\[aliases\\.(sol|fable|sonnet|opus|haiku)\\]|haiku-line-pass in /Users/manta/source/repos/manta/squadron/src/squadron/data"
  - "grep add_command|fix-cases|yield|def mount|\\.add_typer|register\\(|benchmark_judge|judge in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/benchmark.py"
  - "list_files {tests/benchmark/test_grade_one_hidden.py,tests/benchmark/test_grade_one_regression.py,tests/benchmark/test_python_grading_inject.py,tests/benchmark/test_python_grading_clashes.py,tests/benchmark/test_grade_runner_resume.py,tests/benchmark/test_slice_requalify.py,tests/benchmark/test_mixed_kinds.py,\u2026 in /Users/manta/source/repos/manta/squadron"
  - "grep exhausted\\b in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline"
  - "grep class ProducerConfigRef|    tool_use:|    max_output_tokens:|def record_slice_ranges|def _register_fix_runner|def _issue_repository|CaseKind\\.FIX|def latest_grader|make_sandbox_factory\\(|def _load_cases|fix-cases build|slice-cases build|def load_context in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep merge-base|merge_base|def _fork|fork_sha|def fork|parent|first_parent|\\^1 in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep fork_sha=|def _fork|merge-base|\"--first-parent\"|tip_sha= in /Users/manta/source/repos/manta/squadron/src/squadron/metrology/slice_range.py"
  - "grep v0\\.25\\.(2|3|4) in /Users/manta/source/repos/manta/squadron/.git/packed-refs"
  - "list_files .git/refs/tags/v0.25.* in /Users/manta/source/repos/manta/squadron"
  - "grep NO_SLICE_PLAN_AT_FORK|no_slice_plan_at_fork|MULTIPLE_LANDINGS|multiple_landings|BRANCH_CONTAINS_MERGES|branch_contains_merges|latest_grader|case_judgeable|harness_absent|write_over_size_case|over_size_cases_for|NO_REGRESSION_SIGNAL|no_regression_signal|REFERENCE_FAILED|python_test_side|is_test_side|\u2026 in /Users/manta/source/repos/manta/squadron/tests"
  - "grep \\.passed\\b|\\.hidden_(total|passed|failures|id_map)|\\.regression_(selected|failures|failure_count)|\\.injection_clash|\\.hidden_failures|QUALIFICATION_REPEATS in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep from squadron\\.benchmark\\.(bench_report|bench_report_render|report_tables|report_fix_table|report_slice_table|pairwise_report|pairwise_render)\\b|from squadron\\.benchmark import (bench_report|pairwise_report|report_tables)|benchmark\\.(bench_report|pairwise_report|report_tables) in /Users/manta/source/repos/manta/squadron/src"
  - "grep class ScriptedProducer|grader_commands: |superseded_tests: |excluded_tests: |def _canonical_identity|class SliceRepo\\b|class GraderCommand in /Users/manta/source/repos/manta/squadron/tests /Users/manta/source/repos/manta/squadron/src/squadron/metrology/benchmark_models.py"
  - "grep class ScriptedProducer|grader_commands: |superseded_tests: |excluded_tests: |def _canonical_identity|class SliceRepo\\b|class GraderCommand in /Users/manta/source/repos/manta/squadron/src/squadron/metrology/benchmark_models.py"
  - "grep class ScriptedProducer|class SliceRepo\\b in /Users/manta/source/repos/manta/squadron/tests"
  - "grep Absent is not zero|Cases are immutable and versioned in /Users/manta/source/repos/manta/squadron/project-documents/user/architecture"
  - "grep classify_producer_run|class RequalifyCache|def narrow_for_params|def producer_only_definition|RESERVED_PARAMS|def _checkpoint_kind|LOOP_EXHAUSTED|no_slice_plan_at_fork|NO_SLICE_PLAN_AT_FORK|no_regression_signal|def parse_source_ref|def absence_and_detail|harness_absent|def combine|def judge_pair|def\u2026 in /Users/manta/source/repos/manta/squadron/src"
  - "grep class GradeResult|class ImplementationReplay|class BenchmarkCase\\b|class DiffJudgment|class OverSizeCase|class CaseDrop|case_drops|class BenchmarkRun\\b|hidden_tests|superseded_tests|grader_commands in /Users/manta/source/repos/manta/squadron/src"
  - "list_files src/squadron/benchmark/*.py in /Users/manta/source/repos/manta/squadron"
  - "grep class LoopReviewer|MODEL_JOIN\\s*=|ReviewModelClassifier|def classify_shipped_reviewer|def resolve_loop_reviewer|def refuse_changed_reviewer|def check_loop_reviewer|def _collect_node_ids|class _Sandboxes|def make_deps|def repo_root_for|def latest_grader|def open_store|def resolve_store_dir|def derive\u2026 in /Users/manta/source/repos/manta/squadron/src"
  - "grep SLICE_PIPELINE|SLICE_PRODUCER_STEP|BASE_BRANCH_PREFIX|def _enter_slice_branch|class ReplayArm|REVIEW_LOOP|class ReviewLoopOutcome|MAX_PAUSES_ANSWERED|class ProducerOutcome|_ABSENCE\\b|class AbsenceClass|USAGE_LIMIT|usage_limit in /Users/manta/source/repos/manta/squadron/src"
  - "grep def order_candidates|def _key|def _sample_key|def pair_seed|def compare_pair|def bootstrap_mean_interval|def _pairs|class PerCaseSamples|class SampleSizeEstimate|class PairEstimate|def estimate_sample_count|PROJECTED_SAMPLE_COUNTS|MIN_SAMPLES_FOR_VARIANCE|def z_total|def write_estimate|def estimate_\u2026 in /Users/manta/source/repos/manta/squadron/src"
  - "grep ^def |^class |^[A-Z_]+ =  in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/run_outcome.py"
  - "grep review-model|review_model|haiku-line-pass in /Users/manta/source/repos/manta/squadron"
  - "list_files tests/**/{test_fix_case_runner,test_public_wiring,test_replay_one,test_bench_runner_run,test_production_deps,test_benchmark_run_command,test_bench_refusals,test_public_leak_facts,test_public_runner,interrupt_support,report_support,diff_judge_support,pairwise_support,test_benchmark_judge,test_run_out\u2026 in /Users/manta/source/repos/manta/squadron"
  - "list_files {tests/benchmark/fixtures/*,data/benchmark/*,tests/metrology/fixtures/*} in /Users/manta/source/repos/manta/squadron"
  - "grep over_size_case|OverSizeCase|over_size_record|fix_qualification|FixQualification|slice_qualification|SliceQualification|sample_size_estimate|SampleSizeEstimate|PairEstimate|write_estimate|estimate_for|latest_estimate|estimate_sample_count in /Users/manta/source/repos/manta/squadron/tests"
  - "grep requalify|Requalif|RequalifyCache|_requalified|case_drops|CaseDrop|hidden_tests|superseded_tests|excluded_tests|grader_commands|hidden_fixtures in /Users/manta/source/repos/manta/squadron/tests"
  - "grep harness_absent|case_judgeable|absence_and_detail|REFERENCE_FAILED|reference_failed|failed_reference_detail|GradeMatrix|Exclusion\\b|qualification_repeats|target_pass_rate|check_target_difference|CaseKind\\.FIX|FixCaseRunner|fix-cases|fix_case_runner|yield in /Users/manta/source/repos/manta/squadron/tests"
  - "grep python_fairness|from squadron\\.benchmark\\.fairness|python_boundary|python_injection|trace_verdict|test_first|test_sets|pytest_trace|trace_plugin|copy_trace_plugin|run_trace_plugin|_collect_node_ids|run_hidden|run_regression|record_baseline|load_baseline|take_baseline|inject_hidden|slice_qualify|slic\u2026 in /Users/manta/source/repos/manta/squadron/tests"
  - "grep from squadron\\.benchmark\\.(fairness|python_fairness|python_boundary|python_injection|test_first|test_sets|trace_verdict|qualify|qualify_sandbox|qualify_stages|qualify_survivors|qualify_types|file_states|diff_classify|fix_discovery|fix_case_candidate|case_build|issue_freeze|yield_report|yield_measure\u2026 in /Users/manta/source/repos/manta/squadron/src"
  - "grep SliceSandboxFactory|QualifySandbox|SliceQualifyDeps|SliceQualifyResult|FAIRNESS_RULE_VERSION|CollectedTests|CollectionFailed|SuiteRunner|excluded_unchanged|has_code_change|candidate_from_case|resolve_locator|DiscoveryRejection|issue_number in /Users/manta/source/repos/manta/squadron/src"
  - "grep pairwise-diff-judge|run_until|_dispatch-run|^\\[aliases\\]|^sol\\s*=|sol\\s*=\\s*\\{|pytest_trace|addopts|executionEnvironments|class PythonGradingAdapter|def collect_node_ids|collect_node_ids=|class RequalifyCache|RequalifyCache\\b in /Users/manta/source/repos/manta/squadron"
  - "grep executionEnvironments|pytest_trace|addopts|testpaths in /Users/manta/source/repos/manta/squadron/pyproject.toml"
  - "list_files **/{pairwise-diff-judge,pairwise-judge}.md in /Users/manta/source/repos/manta/squadron"
  - "grep run_until|RUN_UNTIL|class RequalifyCache|def collect_node_ids|collect_node_ids|class PythonGradingAdapter|def load_baseline|def take_baseline|def _collect_node_ids|def restore_tests in /Users/manta/source/repos/manta/squadron/src"
  - "grep ^\\[aliases\\.|^sol|^sonnet|^opus|^haiku|^fable|^\\[aliases\\]|^\\[profiles|^aliases in /Users/manta/source/repos/manta/squadron/data"
  - "grep class RequalifyCache|RequalifyCache|requalify_cache|class ReplayOneDeps in /Users/manta/source/repos/manta/squadron/src/squadron/benchmark"
  - "list_files **/models.toml in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep narrow_for_params|apply_producer_only|_load_run_definition|def _run_pipeline|def _run_pipeline_sdk|def _handle_prompt_only_init|dry_run|producer_only|PRODUCER_ONLY_FLAG|def _refuse|resume_step|pipeline changed shape in /Users/manta/source/repos/manta/squadron/src/squadron/cli"
  - "grep ^\\s*name:\\s*P6|^P6|\"P6\"|P6\\b.*steps|name:\\s*(branch|implement|close-out|revise-code|devlog|summary) in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep pending|def plan_benchmark|recorded|already|retry in /Users/manta/source/repos/manta/squadron/src/squadron/benchmark/bench_plan.py"
  - "grep open_store\\(|repo_root_for\\(|build_production_services\\(|build_production_grade_services\\(|judge_deps\\(|resolve_store_dir\\(|SEED_SEPARATOR\\s*=|repos\\[|repo_root\\b in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep fix-cases|fix_cases|yield|check_loop_reviewer|slice-cases build|public-cases import|make_sandbox_factory|build_deps|slice_yield|qualification_repeats|BENCHMARK_QUALIFICATION_REPEATS_KEY|BENCHMARK_TARGET_PASS|install_s|suite_s|repeats in /Users/manta/source/repos/manta/squadron/src/squadron/cli"
  - "grep exhausted in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline"
  - "grep class ProducerConfigRef|tool_use|max_output_tokens|squadron_version|class ImplementationReplay|first_review|class BenchmarkRun|extra=|ignore in /Users/manta/source/repos/manta/squadron/src/squadron/metrology"
  - "grep def record_slice_ranges|def load_context|def write_case_set|def write_case\\b|def get_slice_ranges|def latest_set|def set_version|def write_case\\(|class MetrologyRecord|def delete_record|def list_records|def scan in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep Skipping unreadable metrology record|def delete_record|def list_record|def iter_records|def _scan|unreadable in /Users/manta/source/repos/manta/squadron/src/squadron/metrology"
  - "grep from tests\\.benchmark\\.report_support import|from \\.report_support import|report_support|import report_support|from tests\\.benchmark\\.test_fix_case_runner import|from tests\\.benchmark\\.interrupt_support|test_fix_case_runner in /Users/manta/source/repos/manta/squadron/tests"
  - "grep def trace_plugin_dir|PLUGIN_SUBDIR\\s*=|def copy_trace_plugin|FIX_PIPELINE\\s*=|def _register_fix_runner|def _issue_repository|def is_gradable|def _classify|def _write_over_size|def check_size|NO_REGRESSION_SIGNAL|no_regression_signal|class FixPipelineDriver|def failed_reference_detail|REFERENCE_FAILE\u2026 in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "list_files **/{fixfair_*,pytest_trace,pytest_trace/*} in /Users/manta/source/repos/manta/squadron"
  - "grep fixfair in /Users/manta/source/repos/manta/squadron/tests"
  - "grep from squadron\\.benchmark\\.python_tree_files import|from squadron\\.benchmark\\.python_fairness import|PLUGIN_SUBDIR|from squadron\\.benchmark\\.fairness import in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep def plan_|pending|already|existing|recorded|latest_grader|def grade_plan|has_grade|get_grade|grade_for in /Users/manta/source/repos/manta/squadron/src/squadron/benchmark/grade_plan.py"
  - "grep v0\\.25\\.2|v0\\.25\\.3|v0\\.25\\.4 in /Users/manta/source/repos/manta/squadron/.git"
  - "grep ^version\\s*=|^__version__|version =  in /Users/manta/source/repos/manta/squadron"
  - "list_files .git/{refs/tags/*,packed-refs,HEAD,config} in /Users/manta/source/repos/manta/squadron"
  - "grep tag|v0\\.25 in /Users/manta/source/repos/manta/squadron/CHANGELOG.md"
  - "grep \"record_type\":\\s*\"benchmark_case\"|\"benchmark_case\"|hidden_tests in /Users/manta/source/repos/manta/squadron/tests"
  - "grep public_case|public_fixture|fixtures/public|PUBLIC_FIXTURE|public.*\\.json in /Users/manta/source/repos/manta/squadron/tests/metrology"
  - "grep def (two_landings_of_one_slice|branch_with_target_merge|no_design_at_fork|no_task_file_at_fork|docs_only_slice|over_size|over_size_record|ScriptedProducer|run_outcome)\\b|class ScriptedProducer|def over_size_record|def over_size\\( in /Users/manta/source/repos/manta/squadron/tests"
  - "grep exhaust|on_exhaust|LOOP_EXHAUSTED|AGENT_QUESTION|AWAITS_HUMAN in /Users/manta/source/repos/manta/squadron/tests/pipeline/test_run_outcome.py"
  - "list_files tests/**/{test_diff_judge_loop,test_benchmark_slash_command,test_replay_outcome,test_slice_runner,test_slice_pipeline_end_to_end,test_public_grade,test_report_public,test_public_case_store,test_grade_store,test_grade_records,SKILL}*.{py,md} in /Users/manta/source/repos/manta/squadron"
  - "grep ^## Unreleased|^## \\[?Unreleased in /Users/manta/source/repos/manta/squadron/CHANGELOG.md"
  - "list_files **/sq-benchmark/SKILL.md in /Users/manta/source/repos/manta/squadron"
  - "grep repo:\\s*(RepoOption|Annotated|Path|list|str)|RepoOption\\b|REPO_FLAG\\s*=|\"--repo\" in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands"
  - "grep ^def test_|^async def test_ in /Users/manta/source/repos/manta/squadron/tests/benchmark/test_public_runner.py"
  - "grep ^def test_|^async def test_ in /Users/manta/source/repos/manta/squadron/tests/benchmark/test_grade_one_reference.py"
  - "grep def test_\\w*(requalif|reviewer|loop|gold|drop|qualif)\\w* in /Users/manta/source/repos/manta/squadron/tests/benchmark/test_public_runner.py"
  - "grep grade-public|grade_public|benchmark_grade_public in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep ^from squadron|^import |\\.passed\\b|hidden_|regression_|latest_grader|grade_estimate|GradeResult|grader_commands|superseded|case_drops in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/benchmark_grade_public.py"
  - "grep \\.passed\\b|hidden_total|hidden_passed|regression_failure|injection_clash|latest_grader|grade_estimate|GradeMatrix|Exclusion in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep hidden_|regression_|injection_|baseline_|start_ids|passed|GradeResult\\(|producer_new|collect_node_ids|write_estimate in /Users/manta/source/repos/manta/squadron/src/squadron/benchmark"
  - "grep ^from squadron|^import squadron in /Users/manta/source/repos/manta/squadron/src/squadron/benchmark/bench_plan.py"
  - "grep ^from squadron|^    from squadron in /Users/manta/source/repos/manta/squadron/src/squadron/benchmark/replay_review_loop.py"
turns: 179
promptTokens: 19689662
cachedTokens: 19034973
cacheWriteTokens: 654501
completionTokens: 372181
durationSeconds: 1573.5
costUsd: 2.283083
runId: run-20261208-review-revise-tasks-ff3973be
squadronVersion: 0.25.4
findings:
  - id: F001
    severity: concern
    category: process
    summary: "Task 1 commits the design correction to the target before the slice branch exists"
    location: "project-documents/user/tasks/428-tasks.head-to-head-slice-comparison.md:49-68"
  - id: F002
    severity: concern
    category: existing-code
    summary: "Tasks 3 and 15 expect `run_outcome` to return a `CheckpointKind`; it returns a dict"
    location: "src/squadron/pipeline/run_outcome.py:54"
  - id: F003
    severity: concern
    category: existing-code
    summary: "Task 13 gives `check_loop_reviewer` no way to resolve a slice reviewer"
    location: "src/squadron/benchmark/public_run_checks.py:33"
  - id: F004
    severity: concern
    category: existing-code
    summary: "Task 16 builds the slice reviewer record \"as public replays do\", but no path does that"
    location: "src/squadron/benchmark/replay_review_loop.py:71"
  - id: F005
    severity: concern
    category: completeness
    summary: "Task 21 leaves callers of the removed `GradeResult` fields, so its pyright gate fails as written"
    location: "src/squadron/benchmark/grade_result.py:14"
  - id: F006
    severity: concern
    category: consistency
    summary: "Task 29 makes a live model call inside an implementation task, against the file's own rule"
    location: "project-documents/user/tasks/428-tasks.head-to-head-slice-comparison.md:323"
  - id: F007
    severity: concern
    category: proportionality
    summary: "Task 31 is one task covering a whole report"
    location: "project-documents/user/tasks/428-tasks.head-to-head-slice-comparison.md:354-370"
  - id: F008
    severity: concern
    category: error-handling
    summary: "Task 5's changed-pipeline error is not caught, and its call-site list cites the wrong helper"
    location: "src/squadron/cli/commands/run.py:258"
  - id: F009
    severity: concern
    category: completeness
    summary: "Task 14's `requalif` check cannot pass as written, and dead constructor arguments remain"
    location: "src/squadron/benchmark/public_runner.py:164"
  - id: F010
    severity: concern
    category: completeness
    summary: "Task 15 has no data path for printing the usage-limit reset time"
    location: "src/squadron/benchmark/bench_runner.py:173"
  - id: F011
    severity: concern
    category: completeness
    summary: "Task 17 does not name the data path for the first-review sha and sidecar"
    location: "src/squadron/benchmark/replay_one.py:98"
  - id: F012
    severity: concern
    category: completeness
    summary: "Task 21 leaves two constants that the design deletes"
    location: "src/squadron/benchmark/paired_stats.py:25"
  - id: F013
    severity: concern
    category: existing-code
    summary: "Task 21 describes `restore_tests` as restoring every start-commit test file; it restores only the edited ones"
    location: "src/squadron/benchmark/grade_checks.py:184"
  - id: F014
    severity: concern
    category: consistency
    summary: "Task 27's rules conflict for an absent replay's before/after pair"
    location: "project-documents/user/tasks/428-tasks.head-to-head-slice-comparison.md:299"
  - id: F015
    severity: concern
    category: existing-code
    summary: "Task 27 names the wrong file for `case_judgeable` and leaves the harness-absence guards in place"
    location: "src/squadron/benchmark/diff_pairs.py:80"
  - id: F016
    severity: concern
    category: sequencing
    summary: "Task 20 deletes `report_support.py`, but two modules that survive it still import it"
    location: "tests/benchmark/pairwise_support.py:12"
  - id: F017
    severity: concern
    category: completeness
    summary: "Task 25 removes fields that the identity code still reads"
    location: "src/squadron/metrology/benchmark_models.py:66-77"
  - id: F018
    severity: concern
    category: sequencing
    summary: "Task 21 moves the snapshot after the test restore and drops the input the producer-new split reads"
    location: "src/squadron/benchmark/grade_checks.py:184-189"
  - id: F019
    severity: concern
    category: proportionality
    summary: "Task 21 is too large for one commit"
    location: "project-documents/user/tasks/428-tasks.head-to-head-slice-comparison.md:237-249"
  - id: F020
    severity: concern
    category: sequencing
    summary: "Task 22 leaves a kept module importing a type that Task 24 deletes"
    location: "src/squadron/benchmark/slice_runner_wiring.py:11"
  - id: F021
    severity: concern
    category: completeness
    summary: "Task 27's before-review contestants collide with `pairs_for`'s keying"
    location: "src/squadron/benchmark/diff_pairs.py:137-142"
  - id: F022
    severity: concern
    category: process
    summary: "Task 1 falls back silently to `main`"
    location: "project-documents/user/tasks/428-tasks.head-to-head-slice-comparison.md:49"
  - id: F023
    severity: concern
    category: sequencing
    summary: "The usage-limit rerun instructions leave the stopped replay unrun"
    location: "project-documents/user/tasks/428-tasks.head-to-head-slice-comparison.md:416"
  - id: F024
    severity: concern
    category: completeness
    summary: "Task 7 leaves a caller of `open_store` out of the change"
    location: "src/squadron/cli/commands/benchmark_public_cases.py:74"
  - id: F025
    severity: concern
    category: completeness
    summary: "Deletions leave orphaned code that no task names"
    location: "src/squadron/benchmark/slice_discovery.py:71-107"
  - id: F026
    severity: concern
    category: accuracy
    summary: "Task 33 keeps absence-only legacy grades, contrary to the design"
    location: "project-documents/user/tasks/428-tasks.head-to-head-slice-comparison.md:382"
  - id: F027
    severity: note
    category: existing-code
    summary: "Task 16 leaves `_slice_branch` dead"
    location: "src/squadron/benchmark/slice_runner.py:191"
  - id: F028
    severity: note
    category: existing-code
    summary: "Task 10 passes a path where `record_slice_ranges` takes a string"
    location: "src/squadron/metrology/slice_range.py:181"
  - id: F029
    severity: note
    category: process
    summary: "Task 36 gives `--repo` without paths"
    location: "project-documents/user/tasks/428-tasks.head-to-head-slice-comparison.md:416-418"
  - id: F030
    severity: note
    category: process
    summary: "Task 14's commit bundles Task 13's move"
    location: "project-documents/user/tasks/428-tasks.head-to-head-slice-comparison.md:182"
  - id: F031
    severity: note
    category: sequencing
    summary: "Task 21 needs `is_test_side` before Task 22 moves it"
    location: "project-documents/user/tasks/428-tasks.head-to-head-slice-comparison.md:252"
  - id: F032
    severity: note
    category: consistency
    summary: "Frontmatter project state is stale"
    location: "project-documents/user/tasks/428-tasks.head-to-head-slice-comparison.md:11-13"
  - id: F033
    severity: pass
    category: coverage
    summary: "Every design test case maps to a task test"
    location: "project-documents/user/slices/428-slice.head-to-head-slice-comparison.md:415-476"
  - id: F034
    severity: pass
    category: existing-code
    summary: "Merge landings already use the merge-base fork, so Task 11's merged-target test needs no fork change"
    location: "src/squadron/metrology/slice_range.py:107"
  - id: F035
    severity: pass
    category: existing-code
    summary: "Most existing symbols the file names are where it says"
    location: "src/squadron/pipeline/run_outcome.py:41"
  - id: F036
    severity: note
    category: completeness
    summary: "`--until` combined with `--from`, `--item` or `--flagged` is unspecified"
    location: "src/squadron/cli/commands/run_producer_only.py:40-61"
  - id: F037
    severity: note
    category: completeness
    summary: "Item resume drops a stored `--until`, and the reserved-key message is unspecified"
    location: "src/squadron/pipeline/item_resume.py:276-289"
  - id: F038
    severity: note
    category: accuracy
    summary: "Task 5 names call sites that do not apply `narrow_for_params` today"
    location: "src/squadron/cli/commands/run.py:921-967"
  - id: F039
    severity: note
    category: proportionality
    summary: "Task 3 repeats an existing test"
    location: "tests/pipeline/test_run_outcome.py:90-100"
  - id: F040
    severity: note
    category: accuracy
    summary: "Task 14 says three requalification tests in `test_public_runner`; there are five"
    location: "tests/benchmark/test_public_runner.py:175"
  - id: F041
    severity: note
    category: accuracy
    summary: "Task 27 places `case_judgeable` in the wrong module"
    location: "src/squadron/benchmark/diff_pairs.py:80"
  - id: F042
    severity: note
    category: accuracy
    summary: "Task 7 describes `--repo` as new for `grade` and `judge`; `report` still takes one"
    location: "src/squadron/cli/commands/benchmark_grade.py:321-323"
  - id: F043
    severity: note
    category: accuracy
    summary: "The task file and its project state say version 0.25.3"
    location: "pyproject.toml:3"
  - id: F044
    severity: note
    category: accuracy
    summary: "Task 12 asks for a private helper to be reused"
    location: "src/squadron/benchmark/public_import.py:161"
  - id: F045
    severity: note
    category: completeness
    summary: "Task 10 needs a path count nothing computes, and an unsuitable `load_context` call"
    location: "src/squadron/cli/commands/metrology_quality_support.py:54"
  - id: F046
    severity: note
    category: completeness
    summary: "Task 17 omits the plumbing for the new fields"
    location: "src/squadron/benchmark/replay_records.py:44-64"
  - id: F047
    severity: note
    category: completeness
    summary: "Task 26 leaves the over-size id helper unnamed"
    location: "src/squadron/metrology/slice_case_models.py:27"
  - id: F048
    severity: note
    category: accuracy
    summary: "Task 1's design correction gives the wrong home for `no_regression_signal`"
    location: "src/squadron/metrology/slice_case_models.py:49"
  - id: F049
    severity: note
    category: process
    summary: "Two commit markers group unrelated changes under one message"
    location: "project-documents/user/tasks/428-tasks.head-to-head-slice-comparison.md:182"
  - id: F050
    severity: note
    category: completeness
    summary: "Task 25 test 4 cites \"the public fixtures,\" and none exist"
    location: "project-documents/user/tasks/428-tasks.head-to-head-slice-comparison.md:286"
  - id: F051
    severity: note
    category: completeness
    summary: "The `grade-public` requirement has no walkthrough step"
    location: "src/squadron/cli/commands/benchmark_grade_public.py:86"
  - id: F052
    severity: note
    category: proportionality
    summary: "The task file restates design decisions at length"
    location: "project-documents/user/tasks/428-tasks.head-to-head-slice-comparison.md:35-62"
  - id: F053
    severity: pass
    category: coverage
    summary: "Every Test Cases line in the design maps to a named test"
    location: "project-documents/user/slices/428-slice.head-to-head-slice-comparison.md:417-476"
  - id: F054
    severity: pass
    category: coverage
    summary: "Success criteria trace to tasks, with one exception"
    location: "project-documents/user/slices/428-slice.head-to-head-slice-comparison.md:345-368"
  - id: F055
    severity: pass
    category: accuracy
    summary: "Named code locations and P6 step names match the code"
    location: "project-documents/user/tasks/428-tasks.head-to-head-slice-comparison.md:35-62"
  - id: F056
    severity: pass
    category: process
    summary: "Test-with pattern and commit cadence are sound"
    location: "project-documents/user/tasks/428-tasks.head-to-head-slice-comparison.md:108"
---

# Review: tasks — slice 428

**Verdict:** CONCERNS
**Model:** haiku-xhigh-x2

## Recipe

Recipe `haiku-xhigh-x2`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh, 1 of 2 | review | haiku-xhigh | claude-haiku-5-5 | ok | 24 findings | $0.9196 |
| review haiku-xhigh, 2 of 2 | review | haiku-xhigh | claude-haiku-5-5 | ok | 39 findings | $1.3591 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 33 → 26 findings | $0.0044 |

## Findings

### [CONCERN] Task 1 commits the design correction to the target before the slice branch exists

L49 checks out the target and L50 edits the design there. The commit marker at L65 comes before the `git checkout -b` step at L67. The correction therefore lands on the integration branch, and the slice branch is cut after it. If that is intended, say so. Otherwise create or switch to the slice branch first, then edit and commit there.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "Task 1 commits the design correction on the target before the slice branch exists" (project-documents/user/tasks/428-tasks.head-to-head-slice-comparison.md:65-67)

The commit marker (line 65) comes before the branch-creation step (line 67). The design correction therefore lands on the target branch, which Task 1 (line 49) has just checked out. Create the slice branch first, then edit and commit on it.

### [CONCERN] Tasks 3 and 15 expect `run_outcome` to return a `CheckpointKind`; it returns a dict

`run_outcome` returns `dict[str, object]` (`:54-77`). The kind is a string at `checkpoint.kind`, built by `checkpoint_document` (`:126-142`) from the private `_checkpoint_kind` (`:159-175`). `checkpoint_document` calls `_max_rounds(..., load_definition)` for loop states (`:146-149`), so Task 3's fixture pipeline needs a loadable definition or an injected loader. L80-82 and L186 name no function that returns the kind. L187 also says `classify_producer_run` must check `LOOP_EXHAUSTED` and `USAGE_LIMIT` before the run status, but its signature (`replay_outcome.py:162-168`) takes no checkpoint kind. Name one public function that returns the kind, and say how `classify_producer_run` gets it.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "Task 15 names no API for the checkpoint kind and no record for a stopped run" (src/squadron/pipeline/run_outcome.py:54-59)

`_produce` and `classify_producer_run` both need the `CheckpointKind`. `run_outcome` returns a dict and takes a `WaitOutcome` and a loader. The helper that computes the kind, `_checkpoint_kind` (line 159), is private. `classify_producer_run` is pure over the state (`replay_outcome.py:162-168`). Task 15 line 186 names `run_outcome`, not a function. Line 188 says to stop the run and exit non-zero, but it does not say what status the stopped run records (`BenchmarkStatus.PARTIAL` or a new value) or which exit code (`bench_runner.py:232-240`).

### [CONCERN] Task 13 gives `check_loop_reviewer` no way to resolve a slice reviewer

L171 says the reviewer is resolved "through the runner registered for the kind". `check_loop_reviewer(services, benchmark_id)` (`public_run_checks.py:33-45`) takes no case kind and calls `services.loop_reviewer()`. That method exists only on `PublicCaseRunner` (`public_runner.py:143`). `CaseKindRunner` (`case_runners.py:104-156`) and `SliceCaseRunner` (`slice_runner.py:71`) have no reviewer member. The task names neither the protocol addition nor the new signature, nor the call site in `benchmark_run.py:188`.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "Task 13 names no member through which the check reaches each kind's reviewer" (src/squadron/benchmark/public_run_checks.py:45)

Task 13 line 171 says `check_loop_reviewer` resolves "through the runner registered for the kind." The check currently calls `services.loop_reviewer()` (line 45), which delegates to `PublicCaseRunner.loop_reviewer()` (`public_runner.py:143-144`). The `CaseKindRunner` protocol has no such member. Name the member to add to the protocol, and how the pipeline name reaches it.

### [CONCERN] Task 16 builds the slice reviewer record "as public replays do", but no path does that

L199 says the slice `ReviewLoopOutcome` is built the way public replays build it, with the reviewer from `resolve_loop_reviewer`. Public replays do not. `review_loop_outcome` (`replay_review_loop.py:71-102`) takes the alias from the `review-model` param and the model from the first review call's metadata (`:81-95`). `classify_producer_run` takes no reviewer (`replay_outcome.py:162-168`), and `PublicCaseRunner.classify` only delegates to it (`public_runner.py:223-231`). Test 3 (L204, a recipe's joined models) therefore needs a change to `review_loop_outcome` or an override after classification. The task names neither. The design (design L189) repeats the same premise.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "Task 16's reviewer resolution has no collaborators in the slice runner" (src/squadron/benchmark/slice_runner.py:82-97)

Task 16 line 199 says `ReviewLoopOutcome` is "built as public replays do, with the reviewer from `resolve_loop_reviewer(SLICE_PIPELINE, …)`." Public replays do not do that. Their outcome comes from `review_loop_outcome(state)` (`replay_review_loop.py:71-95`), which reads the alias from run-state params and the model from the first review call's metadata. `resolve_loop_reviewer` needs a pipeline loader, a reviewer classifier and a config resolver. `PublicCaseRunner` receives those as constructor arguments (`public_runner.py:121-141`). `SliceCaseRunner` (`slice_runner.py:82-97`) has none of them. Name the new constructor arguments and their wiring in `slice_runner_wiring`. Say also whether `review_loop_outcome` changes for public replays, since that would change their records.

### [CONCERN] Task 21 leaves callers of the removed `GradeResult` fields, so its pyright gate fails as written

`build_result` (`grade_result.py:14-26`) constructs `GradeResult` with the `hidden_*`, `injection_*` and `regression_*` fields that L238 removes, and `:94-103` reads them. `grade_matrix.py:183` and `:191` read `GradeResult.passed`. That module is kept until Task 24 (L271), so Task 21 cannot be pyright-clean. `grade_runner.py:74-80` and `:95-96` also read `passed` and the removed counts. None of these files is in Task 21's list (L237-249). Name them, and say what the kept `grade_matrix.py` does with `passed` until Task 24.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "Task 21's own acceptance grep covers files the task never names" (src/squadron/benchmark/grade_result.py:14-28)

Task 21 (lines 237-247) names `GradeResult`, `ReferenceGrade`, `_grade_steps`, `grade_store`, `grade_estimate` and `failed_reference_detail`. It does not name these, which still hold the removed fields:
- `grade_result.py:14-28` builds `GradeResult(...)` with `hidden_*`, `injection_*` and `regression_*`. Lines 73-76 pass `baseline_*`, and line 94 reads `result.passed`.
- `grade_run.py:49-72` holds the same fields on `GradeRun`.
- `grade_runner.py:74-96` counts `passed` and reads `hidden_*` and `regression_*` for the summary.

Task 21's acceptance grep (line 247, `grade_*`) cannot pass until these are rewritten.

### [CONCERN] Task 29 makes a live model call inside an implementation task, against the file's own rule

L323 has the implementer send the rendered prompt to `sol` through `sq _dispatch-run`. The Context Summary (L37) says Task 36, the first ranking, is "the only task that calls models". Either move the recording into Task 36, which leaves Task 29's test 1 without its fixture until then, or change L37 and state that this one call is pre-authorized and outside the tests.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "Task 29 makes a live model call that the plan elsewhere reserves for Task 36" (project-documents/user/tasks/428-tasks.head-to-head-slice-comparison.md:323)

Context Summary line 37 says Task 36 is "the only task that calls models." Task 29 line 323 sends a real prompt to `sol` through `sq _dispatch-run` to record a fixture. The two statements conflict. Either state the single call as an exception, with its cost bound, or record the reply during Task 36.

### [CONCERN] Task 31 is one task covering a whole report

Task 31 covers the models, comparability, completeness, ranking (mean, bootstrap interval, Bradley-Terry, adjacency marks), the side measures, the footer and nine tests. Split it into: (a) models, comparability, completeness and pair states; (b) ranking and statistics; (c) side measures and footer. Each can then end with its own tests. Task 32 keeps the render.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "Task 31 bundles five report concerns in one task" (project-documents/user/tasks/428-tasks.head-to-head-slice-comparison.md:354-370)

Task 31 covers the models and build, comparability, completeness, pair scoring, ranking, the side measures and the footer, with nine tests. Split the build (comparability and completeness) from the scoring and measures. Task 32 already holds the render.

### [CONCERN] Task 5's changed-pipeline error is not caught, and its call-site list cites the wrong helper

`_load_run_definition` catches only `ProducerOnlyError` for the "pipeline changed shape" message (`run.py:258-264`). An `UntilError` raised on resume would escape uncaught, although L94 requires the same message. The task names neither the catch nor a shared base class. L93 says "where `narrow_for_params` is applied today" and then lists the dry-run, prompt-only and standard paths. `narrow_for_params` is called only at `run.py:258`, `:390` (inside `_run_pipeline`, `:349`) and `:510` (inside `_run_pipeline_sdk`, `:471`). The other three paths call `apply_producer_only` (`:955`, `:1512`, `:1628`). Say which helper each site uses, and have the resume path catch the new error.

Reviewer: haiku-xhigh, run 1

### [CONCERN] Task 14's `requalif` check cannot pass as written, and dead constructor arguments remain

L176-180 remove the `requalify` methods but not what they leave behind. In `public_runner.py`, `_requalified_again` (`:164-197`) and the docstring at `:115` still match `requalif`. The constructor arguments `gold`, `clock`, `timer` and `store` (`:121-141`) are used only by the requalification path, so they go dead. In `slice_runner.py`, `candidate_for` (`:90`) is used only by `requalify` (`:105`). L180's success check requires `requalif` to appear only in modules deleted in Tasks 23–24, and `public_runner.py` is not one of them. Name these removals.

Reviewer: haiku-xhigh, run 1

### [CONCERN] Task 15 has no data path for printing the usage-limit reset time

L188 says `run_benchmark` prints the replay id and `resets_at` "from the checkpoint document". `run_benchmark` receives only the `ImplementationReplay` that `replay` returns (`bench_runner.py:173-202`). `ImplementationReplay` has no reset-time field (`metrology/benchmark_replay_models.py:101-135`), and the run state the time comes from is in the sandbox home, which is gone by then. Name where the value is kept: a new field carried through `ProducerClassification`, `ReplayFields` and the record, or a fixed form in `failure_detail`.

Reviewer: haiku-xhigh, run 1

### [CONCERN] Task 17 does not name the data path for the first-review sha and sidecar

L209 has the sha travel from the slice runner's classification into `replay_one`, which stores `start..sha`. `_diff_ref` (`replay_one.py:98-108`) takes only `(deps, sandbox, case)` and always diffs `sandbox.start_sha` to `HEAD`, so "as `_diff_ref` does" is not enough. The sha also has to pass through `ProducerClassification` (`replay_outcome.py:34-45`), `ReplayFields` (`replay_records.py:45-64`) and `build_record` (`:67`). None of these is named.

Reviewer: haiku-xhigh, run 1

### [CONCERN] Task 21 leaves two constants that the design deletes

L241 deletes `paired_stats` lines from `PerCaseSamples` to the end. `PerCaseSamples` is at `paired_stats.py:106`, so the anchor is correct: `compare_pair`, `pair_seed` and `bootstrap_mean_interval` (`:62-102`) survive, as Task 31 needs. But `PROJECTED_SAMPLE_COUNTS` (`:25`) and `MIN_SAMPLES_FOR_VARIANCE` (`:27`) sit above the anchor and survive. The design's Migration Plan deletes both (design L286). The `CasesNeeded` and `PairEstimate` import from `grade_records` (`:20`) also survives. Name them.

Reviewer: haiku-xhigh, run 1

### [CONCERN] Task 21 describes `restore_tests` as restoring every start-commit test file; it restores only the edited ones

L240 says `restore_tests` restores "every test file present at the start commit". The existing function (`grade_checks.py:184-193`) restores only the files `run.adapter.test_side_edits` reports, and counts them as `test_edits`. The design's guarantee that "a result cannot change the tests it is measured by" (design L224) needs every start-commit test file restored. Say that the function changes, and how deleted test files are handled. I did not check what `test_side_edits` reports for deletions.

Reviewer: haiku-xhigh, run 1

### [CONCERN] Task 27's rules conflict for an absent replay's before/after pair

L299 says a config-absent side forfeits, and also that "a before/after pair of an absent replay, or one with no `first_review_diff` → `unknown`". A before/after pair of a config-absent replay cannot be both. The design says a writer-caused absence forfeits its pairs (design L212, L272-273), and reserves "unknown" for a missing before-review result (design L212, L248). For a harness-absent replay, "skipped whatever the other side" conflicts with "unknown" in the same way. State one precedence.

Reviewer: haiku-xhigh, run 1

### [CONCERN] Task 27 names the wrong file for `case_judgeable` and leaves the harness-absence guards in place

L300 says to delete `case_judgeable` from `diff_judge_plan.py`. The function is defined at `diff_pairs.py:80-85` and imported at `diff_judge_plan.py:19`. `_replay_contestant` (`diff_pairs.py:112-113`) raises `ValueError` on a harness-absent replay, and `contestants_for` (`:88-95`) does the same through its docstring. Once planning skips such replays, these guards would turn a harness absence into a crash. Task 27 names neither. Name them, and name the `Judgeability` type that goes with `case_judgeable`.

Reviewer: haiku-xhigh, run 1

### [CONCERN] Task 20 deletes `report_support.py`, but two modules that survive it still import it

Task 20 (line 229) deletes `tests/benchmark/report_support.py`. `pairwise_support.py:12` imports `ReportWorld` and `config` from it. Task 26 (line 294) keeps `pairwise_support` and updates its `over_size_record`, so it outlives Task 20. `tests/cli/test_benchmark_report.py:22` imports `ReportWorld, fixture_world`, and Task 20 (line 232) keeps that file's public cases. Task 2 repoints only `config()`. The design says the module is "rewritten for the new report" (design line 290), not deleted. As written, the Task 20 commit fails on import, and the plan names no home for `ReportWorld` or `fixture_world`.

Reviewer: haiku-xhigh, run 2

### [CONCERN] Task 25 removes fields that the identity code still reads

`IDENTITY_FIELDS` lists the five fields Task 25 removes (line 280). `_identity_id` (lines 136-137) calls `getattr` on every name, and `_id_matches_content` (139-144) runs on every load. Once the attributes are gone, every case load raises AttributeError, public cases included. Task 25 says only that `_canonical_identity` "still hashes those five keys, each as an empty list." It does not say that `IDENTITY_FIELDS` and `_identity_id` must stop reading attributes for them.

Reviewer: haiku-xhigh, run 2

### [CONCERN] Task 21 moves the snapshot after the test restore and drops the input the producer-new split reads

Task 21 line 239 orders the steps: prepare, restore test files, run the suite, split counts, snapshot, suppressions. The code runs the snapshot before `restore_tests`, and the comment at lines 186-188 says so on purpose: the snapshot "measures the producer's tree, test code included." The plan's order makes the lint and type totals and the snapshot measure the restored start tests instead. The split also needs the start commit's test-file list, but only `record_baseline` sets `run.start_ids` (`grade_checks.py:141-142`), and `run_producer_new` reads it (line 73). Task 21 deletes `record_baseline` and names no replacement source.

Reviewer: haiku-xhigh, run 2

### [CONCERN] Task 21 is too large for one commit

One task changes the `GradeResult` shape, rewrites the grade steps, removes the reference-failure drop, and deletes the estimate chain: `paired_stats`, `grade_store`, `grade_estimate`, `grade_runner`, config keys and the CLI. It also needs four new tests and updates to about fifteen modules. Split it into the shape and steps, and the estimate and reference removal.

Reviewer: haiku-xhigh, run 2

### [CONCERN] Task 22 leaves a kept module importing a type that Task 24 deletes

`slice_runner_wiring.py:11` imports `SliceSandboxFactory` from `slice_qualify_types`, and line 29 types `sandbox_at` with it. Task 24 (line 270) deletes `slice_qualify_types`. Task 22 moves other helpers but not this type, and Task 14 (line 178) says only that the wiring stops passing qualification deps. Name the replacement type for the replay sandbox factory, or the module that will hold it.

Reviewer: haiku-xhigh, run 2

### [CONCERN] Task 27's before-review contestants collide with `pairs_for`'s keying

`pairs_for` files each contestant under `by_config[identity][sample]`. A replay's before-review contestant has the same config identity and sample number as its final result, so putting both in one list silently overwrites one. Separately, `_replay_contestant` raises ValueError for a harness-absent replay (lines 110-113), and the per-pair skip must avoid that. Task 27 line 298 does not say how the before-review contestants are keyed or kept out of the cross-config grouping. Its test 1 (line 302) would catch the overwrite, but the keying should be specified.

Reviewer: haiku-xhigh, run 2

### [CONCERN] Task 1 falls back silently to `main`

"Read the target with `cf config get git.integration_branch` (its value, or `main` when empty)" is a silent fallback, which the project rules forbid. It also puts a literal next to a lookup that may return empty. The task should fail with an error when the key is empty.

Reviewer: haiku-xhigh, run 2

### [CONCERN] The usage-limit rerun instructions leave the stopped replay unrun

Task 36 (line 416) says to rerun the same command after a usage-limit stop. A rerun skips every recorded replay (`bench_plan.py:210`), and the usage-limit replay is recorded. Only `--retry-harness` deletes it (`bench_runner.py:243-256`), and Task 36 never mentions that flag. Task 15 line 188 says "`run` reruns it later," which is ambiguous for the same reason. As written, the replay stays harness-absent, its pairs are skipped (design D14), and the writer's ranking rests on fewer pairs.

Reviewer: haiku-xhigh, run 2

### [CONCERN] Task 7 leaves a caller of `open_store` out of the change

Task 7 line 112 changes `open_store` to take the command's directory. The callers Task 7 names are `benchmark_run`, `benchmark_grade`, `benchmark_judge` and `benchmark_slice`. `benchmark_public_cases.py:74` calls `open_store(repo_root)` and is not on the list.

Reviewer: haiku-xhigh, run 2

### [CONCERN] Deletions leave orphaned code that no task names

Design line 280 says no dead code remains. These become unused and no task removes them:
- `slice_discovery.discover`, with `SliceRejection`, `SliceHarnessFailure` and `DiscoveryResult`, unless the rewritten build uses them. Task 10 keeps the module but does not say.
- `slice_runner.candidate_from_case` (`slice_runner.py:59-68`) and its `candidate_for` wiring (`slice_runner_wiring.py:54`), which only requalify uses.
- `paired_stats.PROJECTED_SAMPLE_COUNTS` and `MIN_SAMPLES_FOR_VARIANCE` (`paired_stats.py:25,27`). Task 21's "from `PerCaseSamples` to the end" leaves them, though the design names them as deleted.
- `grading_adapter.InjectionResult` (`grading_adapter.py:37-47`), used only by `inject_hidden`.
- `slice_task._plan_lists` (`slice_task.py:68`), once the rejection is removed.
- `PublicCaseRunner._requalified_again` and the `_gold`, `_timer` and `_clock` attributes only it uses (`public_runner.py:136-197`).

Reviewer: haiku-xhigh, run 2

### [CONCERN] Task 33 keeps absence-only legacy grades, contrary to the design

Design D3 (line 171) makes every `reference_grade` and `implementation_grade` from `grade_one` legacy. Task 33 prunes only grades that fail validation. A legacy absence grade has `result=None`, validates under the new `GradeResult`, and survives. `grade_plan._replay_state` (`grade_plan.py:110-115`) then treats the replay as graded, and `grade` will not replace it unless it is a harness absence under `--retry-harness`. Match D3, or state the kept set.

Reviewer: haiku-xhigh, run 2

### [NOTE] Task 16 leaves `_slice_branch` dead

Once `_enter_slice_branch` stops checking out the slice branch, `_slice_branch` (`:191-198`) and its imports (`slice_branch_name`, `artifact_files`, `artifact_pattern`) are unused. The design says no dead code remains (design L280). Name the removal.

Reviewer: haiku-xhigh, run 1

### [NOTE] Task 10 passes a path where `record_slice_ranges` takes a string

`record_slice_ranges(indices, repo_root: str, target, store, project_id)` takes `repo_root` as a `str` (`slice_range.py:181-187`). L140 says `repo`. Say `str(repo)`.

Reviewer: haiku-xhigh, run 1

### [NOTE] Task 36 gives `--repo` without paths

L416 says "with the four checkouts", and L417-418 end in `--repo …`. The commands cannot be run as written. Give the four paths, or say where they come from.

Reviewer: haiku-xhigh, run 1

### [NOTE] Task 14's commit bundles Task 13's move

The commit at L182 covers Tasks 13 and 14 under "remove re-qualification and case drops". The reviewer-helper move is not in that message. Move the marker, or name both in the message.

Reviewer: haiku-xhigh, run 1

### [NOTE] Task 21 needs `is_test_side` before Task 22 moves it

The grade split classifies files with `is_test_side` (design L224). Task 22 moves it (L252) and only then repoints "the grade split (Task 21)". Task 21 names no import, so say that it imports from `python_fairness` until Task 22.

Reviewer: haiku-xhigh, run 1

### [NOTE] Frontmatter project state is stale

`projectState` says version 0.25.3. HEAD is `81b7ff4a`, "package: bump version to 0.25.4". Update it.

Reviewer: haiku-xhigh, run 1

### [PASS] Every design test case maps to a task test

I checked each of the 60 Test Cases lines against the task tests. The merged-target and double-landing cases are in Task 11, `-p run_until` in Task 6, the judge-check keys in Task 30, and the over-size pair in Task 28. None is uncovered.

Reviewer: haiku-xhigh, run 1

### [PASS] Merge landings already use the merge-base fork, so Task 11's merged-target test needs no fork change

`_merge_landing` sets `fork_sha = merge-base(M^1, M^2)` (`:107-116`), which is D1's rule.

Reviewer: haiku-xhigh, run 1

### [PASS] Most existing symbols the file names are where it says

I checked the existing code the tasks cite: `CheckpointKind.USAGE_LIMIT`, `StepState.exhausted`, `RESERVED_PARAMS`, `producer_only_definition`, `narrow_for_params`, `classify_producer_run`, `_ABSENCE`, `RequalifyCache`, `CaseDrop`, `LoopReviewer`, `MODEL_JOIN`, `absence_and_detail`, `OverSizeCase`, `DiffJudgment`, `combine`, the `paired_stats` helpers, the helpers in `test_fix_case_runner.py`, the P6 step names, `public_import.order_candidates`, and the `v0.25.2` tag. The exceptions are in the findings above.

Reviewer: haiku-xhigh, run 1

### [NOTE] `--until` combined with `--from`, `--item` or `--flagged` is unspecified

`check_producer_only_flags` refuses `--from`, `--item` and `--flagged` beside `--producer-only`, because they address steps the transform removed. Task 5 line 92 refuses only `--producer-only` for `--until`. The same reasoning applies to a stop, so name the same refusals or say why they are safe.

Reviewer: haiku-xhigh, run 2

### [NOTE] Item resume drops a stored `--until`, and the reserved-key message is unspecified

`item_params` pops every reserved key from stored params, with a WARNING. Adding `RUN_UNTIL` to `RESERVED_PARAMS` (Task 4, lines 85-86) means an item resume of an `--until` run would run past its stop. `--producer-only` has the same gap today, and P6 has no `each` step, so this is a NOTE. Task 4 should also give `RUN_UNTIL`'s flag text, since `RESERVED_PARAMS` maps each key to one (`control_params.py:40-50`).

Reviewer: haiku-xhigh, run 2

### [NOTE] Task 5 names call sites that do not apply `narrow_for_params` today

Task 5 line 93 says to apply `narrow_until_for_params` "at every definition load where `narrow_for_params` is applied today," and names `_handle_prompt_only_init` and the `--dry-run` path. `narrow_for_params` is called only at `run.py:258`, `390` and `510`. `_handle_prompt_only_init` (line 955) and the dry-run path (lines 1511-1512) use `apply_producer_only`. The intent (apply `--until` on those paths) is right; the claim about today's call sites is wrong.

Reviewer: haiku-xhigh, run 2

### [NOTE] Task 3 repeats an existing test

An exhausted `on_exhaust: checkpoint` loop already has a test asserting `loop_exhausted`. Task 3 (lines 80-82) repeats it and adds the two other kinds. The check can be a step inside Task 4 or Task 6.

Reviewer: haiku-xhigh, run 2

### [NOTE] Task 14 says three requalification tests in `test_public_runner`; there are five

Task 14 line 179 says to delete "`test_public_runner`'s three requalification tests." Tests pinned to requalify are at lines 175, 180, 191, 211 and 232. The rule covers removed behavior, so all five go; the count is wrong.

Reviewer: haiku-xhigh, run 2

### [NOTE] Task 27 places `case_judgeable` in the wrong module

Task 27 line 300 says to delete `case_judgeable` from `diff_judge_plan.py`. It is defined at `diff_pairs.py:80` and called from `diff_judge_plan.py:181`.

Reviewer: haiku-xhigh, run 2

### [NOTE] Task 7 describes `--repo` as new for `grade` and `judge`; `report` still takes one

`grade` (`benchmark_grade.py:248-251`) and `judge` (`benchmark_judge.py:217-220`) already take `--repo` repeatably, defined inline rather than through `RepoOption`. The inline definitions should become the shared option. `report` (`benchmark_grade.py:321-323`) takes a single `--repo`. D12 says `report` takes none, and no task removes it. Task 32 should.

Reviewer: haiku-xhigh, run 2

### [NOTE] The task file and its project state say version 0.25.3

Task file line 13 says "Version 0.25.3." `pyproject.toml:3` says 0.25.4, and the tags `v0.25.3` and `v0.25.4` both exist.

Reviewer: haiku-xhigh, run 2

### [NOTE] Task 12 asks for a private helper to be reused

Task 12 line 162 says to reuse the key helper of `order_candidates`. The helper is `_order_key`, which is private to the module. Make it public in the same commit, or say the formula is copied.

Reviewer: haiku-xhigh, run 2

### [NOTE] Task 10 needs a path count nothing computes, and an unsuitable `load_context` call

Task 10 line 140 prints the design's "(fork …, N code paths)" line. `has_code_change` (`slice_discovery.py:124-133`) returns a bool, so nothing yields N. Task 10 also reads the target with `load_context(repo)`. `load_context` takes `cwd: str | None` (line 54) and lives in the CLI, so the benchmark build would import from the CLI and pass a `Path` where a `str` is expected. Name a counting function and a non-CLI source for the target.

Reviewer: haiku-xhigh, run 2

### [NOTE] Task 17 omits the plumbing for the new fields

`ReplayFields` has no first-review fields, and `ProducerClassification` (`replay_outcome.py:33-45`) has none for the sha. `_diff_ref` (`replay_one.py:98-108`) diffs from HEAD only. Task 17 line 209 says "writes both fields" without naming these changes.

Reviewer: haiku-xhigh, run 2

### [NOTE] Task 26 leaves the over-size id helper unnamed

`OVER_SIZE_CASE_ID_PREFIX` (line 27) and `over_size_case_id` (used at line 153) go with `OverSizeCase`. Task 26 line 293 names the methods and the envelope field only.

Reviewer: haiku-xhigh, run 2

### [NOTE] Task 1's design correction gives the wrong home for `no_regression_signal`

Task 1 line 52 says the value "lives in `slice_qualify_run`." The enum value is defined at `slice_case_models.py:49`, and `slice_qualify_run.py:153` only uses it. The value is deleted either way, but the corrected design should say where it is defined.

Reviewer: haiku-xhigh, run 2

### [NOTE] Two commit markers group unrelated changes under one message

The commit at line 182 ("remove re-qualification and case drops") also carries Task 13's reviewer-helper move. The commit at line 213 ("replay slice cases through P6 ... first-review diff") carries Tasks 15 and 16, the pause and exhausted-loop changes. Each of those points is tested, so each could have its own marker.

Reviewer: haiku-xhigh, run 2

### [NOTE] Task 25 test 4 cites "the public fixtures," and none exist

No public record JSON exists under `tests/` apart from what Task 2 writes. The design checks public records against the 0.25.2 case JSON only (design line 361). Name what the sets, replays and grades test uses, or drop the claim.

Reviewer: haiku-xhigh, run 2

### [NOTE] The `grade-public` requirement has no walkthrough step

Design line 367 requires `grade-public` to behave as in 0.25.2. Task 35's walkthrough (line 409) checks only `report`. `tests/benchmark/test_public_grade.py` runs in the gates, so the behavior is tested. A walkthrough step would make the check visible.

Reviewer: haiku-xhigh, run 2

### [NOTE] The task file restates design decisions at length

At 424 lines, the context summary (lines 35-45) and Task 1's bullets (lines 50-62) restate decisions that Task 1 then moves into the design. Tasks 4-6 and 15-16 repeat D5 at length. Once Task 1 has run, later tasks can cite the D-numbers. The count of 36 tasks fits the scope.

Reviewer: haiku-xhigh, run 2

### [PASS] Every Test Cases line in the design maps to a named test

I checked each of the 60 lines against Tasks 1–36. Each names a test or task that exercises it. For example, line 425 is Task 6 test 3, line 430 is Task 17 test 2 and Task 27 test 3, and line 464 is Task 18 and Task 31 test 8.

Reviewer: haiku-xhigh, run 2

### [PASS] Success criteria trace to tasks, with one exception

Each functional and technical criterion maps to a task. The exception is the `grade-public` requirement (line 367), noted above.

Reviewer: haiku-xhigh, run 2

### [PASS] Named code locations and P6 step names match the code

`src/squadron/data/pipelines/P6.yaml` yields `branch-0`, `implement-1`, `close-out`, `revise-code`, `devlog-4`, `branch-5` and `summary-6`, as the plan says. These exist where the plan places them: `classify_producer_run`, `RequalifyCache` (`replay_deps.py:43`), `absence_and_detail`, `parse_source_ref`, `JudgePlan.harness_absent`, `combine`, `judge_pair`, `fit`, `derive_project_id`, `RepoOption`, `make_sandbox_factory`, `StepState.exhausted`, `ProducerConfigRef.tool_use` and `max_output_tokens`, and `pairwise_report._pairs` (2·share − 1 with `compare_pair` and `pair_seed`).

Reviewer: haiku-xhigh, run 2

### [PASS] Test-with pattern and commit cadence are sound

Each implementation task is followed by its tests or carries them. Markers sit at group-ending points, and each commit has explicit gates.

Reviewer: haiku-xhigh, run 2

### Run Digest

- Response length: 31612 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 179
- Tokens — prompt / cached / cache write / completion / reasoning: 19689662 / 19034973 / 654501 / 372181 / not computed
- Duration: 1573.5 s
- Cost: $2.28
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed

## Resolution

- F001 (concern, Task 1 commits before the branch): Kept the order on purpose; Task 1 now says the design correction is planning work that commits on the target per the git rules, and the slice branch is cut after it so it starts from the corrected design.
- F002 (concern, `run_outcome` returns a dict): Task 3 now adds public `run_outcome.checkpoint_kind(state)` and `usage_limit_resets_at(state)`; Task 15 uses them in `_produce`, and `classify_producer_run` calls them itself. Task 1's D5 correction records this.
- F003 (concern, `check_loop_reviewer` cannot resolve a slice reviewer): Task 13 now gives `SliceCaseRunner` the loader, classifier and config resolver plus `loop_reviewer()`, makes `RunServices.loop_reviewer` take the case kind, and has `check_loop_reviewer(services, benchmark_id, cases)` check loop replays grouped by kind; `benchmark_run._execute` passes its `cases`.
- F004 (concern, "as public replays do" is false): Decided that `classify_producer_run` and `review_loop_outcome` take an optional `LoopReviewer` (which gains `recipe`), the slice runner passes its resolved reviewer, and public replays record as today. Task 16 and Task 1's D5 correction say so.
- F005 (concern, callers of removed `GradeResult` fields): Task 21b names `grade_result.build_result`, `grade_run.GradeRun`, `grade_one`'s baseline arguments and `grade_runner`'s summary. Task 21a reduces `grade_matrix.py` (the `.passed` readers) before the shape changes.
- F006 (concern, Task 29's live call): The Context Summary now states that Task 29 makes one pre-authorized recording call (well under $1) and that Task 36 runs the benchmark; Task 29's bullet says the implementer makes the call once and no test does.
- F007 (concern, Task 31 too large): Split into Task 31a (models, comparability, completeness), 31b (ranking, noise share) and 31c (side measures, footer), each with its own tests.
- F008 (concern, `UntilError` not caught, wrong helper cited): Task 5 now names `narrow_for_params` at the resume, `_run_pipeline` and `_run_pipeline_sdk` sites and `apply_producer_only` at the dry-run, prompt-only and standard sites. `_load_run_definition` catches `UntilError` beside `ProducerOnlyError`, and Task 6 gains test 8 for it.
- F009 (concern, requalification leftovers): Task 14 now removes `_requalified_again`, the public runner's `store`/`gold`/`clock`/`timer` arguments and the docstring clause, plus the slice runner's `qualify_deps`/`candidate_for` and `candidate_from_case`.
- F010 (concern, no data path for the reset time): Decided that the usage-limit replay's `failure_detail` holds the reset time (from `usage_limit_resets_at`), the run is stored `partial` with exit `EXIT_PARTIAL`, and `benchmark_run` prints the replay id and detail. These are in Task 15 and its test 4.
- F011 (concern, first-review data path): Task 17 now names `ProducerClassification.first_review_sha` (set in `SliceCaseRunner.classify`), `_diff_ref`'s new end-commit argument, `ReplayFields`' two fields and `build_record`.
- F012 (concern, two estimate constants survive): Task 21a now deletes `PROJECTED_SAMPLE_COUNTS`, `MIN_SAMPLES_FOR_VARIANCE` and the `CasesNeeded`/`PairEstimate` import.
- F013 (concern, `restore_tests` description): Corrected. `restore_tests` is unchanged: restoring each modified or deleted start test file leaves every start test file as at the start commit. Task 21b gains test 4 (a deleted test file is recreated and run), and Task 1's D9 correction states it.
- F014 (concern, conflicting pair-state rules): Task 27 and Task 1's D8 correction now give one first-match-wins order: harness → skipped, then a before/after pair with an absent replay or no diff → unknown, then config absence → forfeit, then identical → unchanged. Task 27 gains test 8.
- F015 (concern, `case_judgeable` file, harness guards): Task 27 now deletes `case_judgeable` and `Judgeability` from `diff_pairs.py` with their import in `diff_judge_plan.py`, and removes `_replay_contestant`'s raise and `contestants_for`'s caller-bug clause.
- F016 (concern, `report_support.py` still imported): Task 20 keeps `report_support.py` reduced to `ReportWorld`/`fixture_world` for `test_benchmark_report.py` and deletes `pairwise_support.py`, whose importers all go in Tasks 14 and 20. Task 32 rewrites `report_support.py`, and Task 26 no longer names `pairwise_support`.
- F017 (concern, identity code reads removed fields): Task 25 now says `IDENTITY_FIELDS` drops the five names, so `_identity_id` stops reading them, while `_canonical_identity` hashes them as empty lists.
- F018 (concern, snapshot order and split input): Task 21b keeps the snapshot before the restore, and splits by whether a test's file is in `run.start.list_paths()`, replacing `start_ids`. Task 1's D9 correction states both.
- F019 (concern, Task 21 too large): Split into Task 21a (estimate, reference drop, report-module reduction) and Task 21b (result shape and grade steps), each with its own commit.
- F020 (concern, `SliceSandboxFactory` import survives): Task 14 now drops every `register_slice_runner` parameter only `qualify_deps` used (including `sandbox_at`) and its `slice_qualify_types` and `registry` imports, so no kept module imports the type.
- F021 (concern, before-review keying collision): Task 27 now gives before-review results `ContestantKind.FIRST_REVIEW`, which is kept out of the by-config grouping and paired with its own replay by ref.
- F022 (concern, silent fallback to `main`): Rejected. The project git rules define the target as the key's value or `main` when it is unset, so this is the documented default, not a silent fallback.
- F023 (concern, usage-limit rerun leaves the replay unrun): Task 15 and Task 36 now say to rerun with `--retry-harness`, which deletes and reruns the replay; a plain rerun skips it.
- F024 (concern, missed `open_store` caller): Task 7 now updates every caller, found with grep and naming `benchmark_public_cases.py` and `benchmark_replay_show.py`.
- F025 (concern, orphaned code): Task 10 deletes `discover` and its result types and `slice_task._plan_lists`; Task 14 deletes `candidate_from_case` and `_requalified_again`; Task 21a deletes the `paired_stats` constants; Task 24 deletes `InjectionResult` (with `python_injection`, its last user) and `SliceCandidate`/`SliceRangeSource` if unused.
- F026 (concern, absence-only legacy grades survive): Decided that Task 21b raises `GRADER_VERSION` to 3 and Task 33 treats every reference or implementation grade below it as legacy, absence-only included (Task 33 test 2). Task 1 adds a D3 correction.
- F027 (note, `_slice_branch` dead): No change. This is a NOTE, and the design's no-dead-code rule already covers it during Task 16.
- F028 (note, `record_slice_ranges` takes a string): Corrected to `str(repo)` in Task 10.
- F029 (note, `--repo` without paths): No change (NOTE; Task 36 already points to the four checkouts used in Task 35).
- F030 (note, Task 14's commit bundles Task 13): No change (NOTE).
- F031 (note, `is_test_side` before Task 22): Resolved by F018. The split no longer uses `is_test_side`, so "the grade split (Task 21)" was removed from Task 22's repoint list.
- F032 (note, stale project state): Corrected to 0.25.4.
- F033 (pass): No change.
- F034 (pass): No change.
- F035 (pass): No change.
- F036 (note, `--until` with `--from`/`--item`/`--flagged`): No change (NOTE).
- F037 (note, item resume drops `--until`, flag text): No change (NOTE; P6 has no `each` step).
- F038 (note, wrong call-site claim): Corrected with F008.
- F039 (note, Task 3 repeats a test): Task 3 now reuses the existing exhausted-loop state rather than building a new one.
- F040 (note, five requalification tests, not three): Corrected to five in Task 14.
- F041 (note, `case_judgeable` module): Corrected with F015.
- F042 (note, `--repo` already on `grade`/`judge`): Task 7 now says they replace their inline repeatable option with `RepoOption`. Removing `report`'s `--repo` is not added (NOTE).
- F043 (note, version 0.25.3): Corrected with F032.
- F044 (note, private helper reused): Task 12 now makes `public_import._order_key` public and reuses it.
- F045 (note, path count and `load_context`): No change (NOTE). Task 10's implementer picks a non-CLI target source and a path count.
- F046 (note, plumbing for the new fields): Resolved with F011.
- F047 (note, over-size id helper unnamed): No change (NOTE).
- F048 (note, home of `no_regression_signal`): Corrected in Task 1's D1 bullet: defined in `metrology/slice_case_models.py` and used only by `slice_qualify_run`.
- F049 (note, two commit markers group changes): No change (NOTE).
- F050 (note, no public fixtures): Removed Task 25 test 4.
- F051 (note, no `grade-public` walkthrough step): No change (NOTE; `test_public_grade.py` covers it in the gates).
- F052 (note, the file restates the design): No change (NOTE).
- F053 (pass): No change.
- F054 (pass): No change.
- F055 (pass): No change.
- F056 (pass): No change.
