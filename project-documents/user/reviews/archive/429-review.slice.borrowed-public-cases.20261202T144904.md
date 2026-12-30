---
docType: review
layer: project
reviewType: slice
slice: borrowed-public-cases
projectRules: [general.md]
project: squadron
verdict: FAIL
verdictSource: derived
sourceDocument: project-documents/user/slices/429-slice.borrowed-public-cases.md
aiModel: haiku-xhigh-x2
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20261202
dateUpdated: 20261202
reviewedSha: 90e5866ffd870af2de84eac735774f4cc87589df
reviewedBlob: 3e852f630f4892dd22db858689114da7d0aaa3b6
reviewedBlobCurrent: false
injected:
  - key: input
    path: "project-documents/user/slices/429-slice.borrowed-public-cases.md"
    chars: 32761
    sha256: 89cfa15ea2a2e3545d0a1dc0e54ed64380490159ec4a48cec9dd05e42f33ae9b
    whole: true
  - key: against
    path: "project-documents/user/architecture/420-arch.model-benchmark.md"
    chars: 35942
    sha256: 05ab78ac9a6210fe0b237051eb22ad759365c1ec7dc0937e17518dec44b6bc16
    whole: true
filesRead:
  - "src/squadron/benchmark/case_runners.py"
  - "src/squadron/pipeline/steps/fix.py"
  - "src/squadron/pipeline/producer_only.py"
  - "src/squadron/data/pipelines/fix.yaml"
  - "src/squadron/benchmark/replay_one.py"
  - "src/squadron/metrology/benchmark_models.py"
  - "src/squadron/metrology/benchmark_replay_enums.py"
  - "src/squadron/benchmark/leak_rules.py"
  - "src/squadron/benchmark/leak_rule_source.py"
  - "src/squadron/metrology/benchmark_replay_models.py"
  - "src/squadron/benchmark/replay_records.py"
  - "src/squadron/benchmark/leak_scan.py"
  - "src/squadron/benchmark/bench_plan.py"
  - "src/squadron/benchmark/leak_git_package.py"
  - "src/squadron/benchmark/fix_case_candidate.py"
  - "src/squadron/data/pipelines/implement.yaml"
  - "src/squadron/pipeline/steps/review.py"
  - "src/squadron/pipeline/actions/review.py"
  - "src/squadron/pipeline/fix_commit.py"
  - "src/squadron/metrology/benchmark_environment.py"
  - "src/squadron/benchmark/report_tables.py"
  - "src/squadron/benchmark/bench_report.py"
  - "src/squadron/benchmark/grade_matrix.py"
  - "src/squadron/metrology/grade_models.py"
  - "tests/pipeline/test_context_forge_need.py"
  - "tests/benchmark/test_replay_one.py"
  - "src/squadron/benchmark/instruction_files.py"
  - "tests/benchmark/test_mixed_kinds.py"
  - "src/squadron/pipeline/executor.py"
  - "src/squadron/pipeline/loop_commit.py"
  - "src/squadron/replay/history_free_sandbox.py"
  - "tests/pipeline/test_builtin_pipelines.py"
  - "project-documents/user/architecture/420-slices.model-benchmark.md"
  - "src/squadron/benchmark/sandbox.py"
  - "src/squadron/benchmark/scrubbed_env.py"
  - "src/squadron/benchmark/confinement.py"
  - "src/squadron/benchmark/replay_outcome.py"
  - "src/squadron/benchmark/pause_answer.py"
  - "src/squadron/pipeline/state.py"
  - "src/squadron/pipeline/actions/fix_context.py"
  - "src/squadron/review/template_inputs.py"
  - "src/squadron/cli/commands/benchmark_grade.py"
  - "src/squadron/benchmark/grade_plan.py"
  - "src/squadron/benchmark/production_deps.py"
  - "src/squadron/replay/sandbox.py"
searches:
  - "list_files squadron/benchmark/**/*.py in ."
  - "grep class CaseKind|class ReplaySandbox|class ReplayArm|class LeakRule|LEAK_RULES_VERSION\\s*=|def replay_one|def build_plan|def format_bound|def register_case_runner|def register_case_table|def bootstrap_mean_interval|def normalize_remote_url|def instruction_files|class EnvironmentIdentity|class Implemen\u2026 in /Users/manta/source/repos/manta/squadron"
  - "grep class CaseKind|class ReplayArm|class LeakRule|LEAK_RULES_VERSION\\s*=|def replay_one|def build_plan|def format_bound|def register_case_runner|def register_case_table|def bootstrap_mean_interval|def instruction_files|class EnvironmentIdentity|class ImplementationReplay|class CaseKindRunner|producer_on\u2026 in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "list_files **/*.py in /Users/manta/source/repos/manta/squadron/src/squadron/benchmark"
  - "list_files **/fix*.yaml in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep reference_sha in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep def replay_record_id|def config_key|def plan_|class BenchConfig|def build_plan|arm|def format_bound|max_cost|per_replay in /Users/manta/source/repos/manta/squadron/src/squadron/benchmark/bench_plan.py"
  - "grep reference_sha|host_owner|host_repo in /Users/manta/source/repos/manta/squadron/src/squadron/benchmark"
  - "grep WRAPPER|wrapper|sudo|xargs|\"env\"|\"timeout\"|bash|sh -c|def invocations|def _program|program in /Users/manta/source/repos/manta/squadron/src/squadron/benchmark/leak_shell.py"
  - "grep Using: |--producer-only|review_loop|fix-reviewed|public|PUBLIC in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep needs_context_forge|def validate|slice|class ReviewStepType|max-revisions|review-model|revise-code in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/steps"
  - "grep producer.only|producer_only|ProducerOnly in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands"
  - "grep start_head|start head|FIX_CONTEXT|head_sha|base|diff in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/actions"
  - "grep head|HEAD|rev-parse|start in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/actions/fix_context.py"
  - "grep class ReviewAction|def execute|slice|diff|needs_context|context_forge|cf in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/actions/review.py"
  - "grep class StepTarget|def path|def _dir|squadron/|reviews|\\.squadron|runs_dir|\\.add\\(|git\", \"add|\"add\"|add -A|add\", \"-A\"|stage in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/actions"
  - "grep REVIEWS_DIR\\s*=|stage_all=|stage_all =|CommitSubject.FIX|def build_commit_plan|FIX: in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline"
  - "grep REVIEWS_DIR in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "list_files **/benchmark*.py in /Users/manta/source/repos/manta/squadron/src/squadron/cli"
  - "grep suite_timeout_s|public_grade|benchmark\\.[a-z_]+|COST_CAP_KEY\\s*=|timeout_s\\s*= in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep typer\\.Option\\(|\"--[a-z-]+\"|def |Typer\\(|add_typer|\\.command\\( in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/benchmark_run.py"
  - "grep \"--[a-z-]+\"|def |add_typer|\\.command\\(|kind|CaseKind|fix|slice in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/benchmark_grade.py"
  - "grep --diff|def |\\.command\\(|\"--[a-z-]+\" in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/benchmark_replay_show.py"
  - "grep MIN|minimum|too few|FEW|= 5|< 5|five in /Users/manta/source/repos/manta/squadron/src/squadron/benchmark/paired_stats.py"
  - "grep def build_matrix|class GradeMatrix|def load_grades|grades_for|class GraderIdentity|def grader_identity|too few|TOO_FEW_CASES in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep def build_matrix|def grade_plan|def build_report|def _report|build_tables|ReportInputs\\( in /Users/manta/source/repos/manta/squadron/src/squadron/benchmark"
  - "grep needs_context_forge|LEAK_RULES_VERSION|CaseKind\\)|list\\(CaseKind|for kind in CaseKind|set\\(CaseKind|LeakRule\\)|list\\(LeakRule|ProducerOutcome\\)|len\\(list\\(ProducerOutcome|class .*Sandbox.*:|ReplaySandbox\\b in /Users/manta/source/repos/manta/squadron/tests"
  - "list_files src/squadron/data/**/* in /Users/manta/source/repos/manta/squadron"
  - "grep fix\\.yaml|implement\\.yaml|built.in pipeline|BUILTIN|builtin_pipelines|list_builtin|\"fix\" in /Users/manta/source/repos/manta/squadron/tests"
  - "grep def sweep_orphans|def benchmark_root|def replays_root|lock|def keep|class BenchmarkSandbox|def start_sha|start_sha|def __enter__ in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep 42[789]|borrowed|public|SWE-bench in /Users/manta/source/repos/manta/squadron/project-documents/user/architecture/420-slices.model-benchmark.md"
  - "grep mix|mixed|one kind|kinds in /Users/manta/source/repos/manta/squadron/src/squadron/benchmark"
  - "grep commit_each_iteration|CommitSubject\\.|stage_all in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline"
  - "grep def round_commit_params|CommitScopeUnknownError|UnmappedTemplateError|BuiltinReviewTemplate|subject in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/review_revise.py"
  - "grep def round_commit_params in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep def run\\(|timeout in /Users/manta/source/repos/manta/squadron/src/squadron/core/process_runner.py"
  - "grep implement-plan|slices-plan|tasks-plan|judge-cycle in /Users/manta/source/repos/manta/squadron/tests"
  - "grep fix|EXPECTED|== \\{|sorted\\(|len\\( in /Users/manta/source/repos/manta/squadron/tests/pipeline/test_builtin_pipelines.py"
  - "grep no run cap|run_cap|require.*cap|max-cost in /Users/manta/source/repos/manta/squadron/src/squadron/benchmark"
  - "grep leak_rules_for\\s*=|leak_rules_for=|LeakRuleSource\\(|\\.rules_for in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep 429|428|427 in /Users/manta/source/repos/manta/squadron/project-documents/user/architecture/420-slices.model-benchmark.md"
  - "list_files squadron/benchmark/**/*.py in /Users/manta/source/repos/manta/squadron"
  - "grep producer_only_config|class CaseKind|class ReplayArm|class ReplaySandbox|def replay_one|class CaseKindRunner|def register_case_runner|def register_case_table|def bootstrap_mean_interval|def format_bound|def build_plan|class ScrubbedEnvironment|class EnvironmentIdentity|def instruction_files|def norma\u2026 in /Users/manta/source/repos/manta/squadron"
  - "list_files src/squadron/benchmark/**/*.py in /Users/manta/source/repos/manta/squadron"
  - "grep def replay_one|class BenchmarkSandbox|class LeakRule|LEAK_RULES_VERSION\\s*=|class ImplementationReplay|class ReplayOutcome|class ReplayOutcome|environment_failed|class ReplayAbsence|def record_id|def replay_record_id|class BenchmarkCase\\b|class CaseKind\\b|def build_plan|def format_bound|def instruct\u2026 in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep prior_round_results in /Users/manta/source/repos/manta/squadron/src"
  - "list_files **/{fix,implement,fix-reviewed}.yaml in /Users/manta/source/repos/manta/squadron/src/squadron/data/pipelines"
  - "grep needs_context_forge|def expand|def validate|slice|start_head|fix-context|FIX_CONTEXT|diff_base|merge.base|base_ref in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/steps/review.py"
  - "grep def (run|execute|_review|review)\\w*|start_head|START_HEAD|fix_start|head_before in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/actions"
  - "grep def _base_inputs|RUN_START_HEAD|start_head|\"diff\"|DIFF_PARAM|def _resolve_rules|head in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/actions/review.py"
  - "grep class FailureKind in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/failure_kind.py"
  - "grep RUN_START_HEAD|START_HEAD_KEY\\s*= in /Users/manta/source/repos/manta/squadron/src"
  - "grep CODE\\b.*=|\"code\"|required_inputs|ReviewInput\\(|name=\"diff\"|name=\"input\" in /Users/manta/source/repos/manta/squadron/src/squadron/review"
  - "grep @(benchmark_app|bench\\w*|\\w+)\\.command|add_typer|\\\"--samples\\\"|\\\"--max-cost-per-replay\\\"|\\\"--keep\\\"|\\\"--producer-only\\\"|\\\"--arm\\\"|\\\"--diff\\\"|\\\"--sample\\\"|\\\"--max-cost\\\" in /Users/manta/source/repos/manta/squadron/src/squadron/cli"
  - "list_files src/squadron/cli/commands/benchmark*.py in /Users/manta/source/repos/manta/squadron"
  - "grep max_cost is None|max_cost_usd is None|requires? .*--max-cost|--max-cost.*required|refus\\w* .*cap|no cap in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep def _execute|def load_benchmark|kind|CaseKind in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/benchmark_grade.py"
  - "grep build_tables|GradeMatrix\\(|def build_report|register_case_table|register_case_runner|def grade_matrix|included_cases\\s*= in /Users/manta/source/repos/manta/squadron/src"
  - "grep PRODUCER_ONLY|producer.only|--producer-only|producer_only in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/run.py"
  - "grep class RowKey|def row_key_of|class GradeMatrix|def _cell|def _exclusion|ImplementationGrade\\b in /Users/manta/source/repos/manta/squadron/src/squadron/benchmark/grade_matrix.py"
  - "grep LEAK_RULES_VERSION|LeakRule\\b|ProducerOutcome|CaseKind\\b|needs_context_forge|producer_only_config|register_case_runner|register_case_table|RowKey\\( in /Users/manta/source/repos/manta/squadron/tests"
  - "list_files **/*.py in /Users/manta/source/repos/manta/squadron/tests/benchmark"
  - "grep needs_context_forge|review|is True|is False in /Users/manta/source/repos/manta/squadron/tests/pipeline/test_context_forge_need.py"
  - "grep producer_only|review|unknown|known_keys|_ALLOWED|config_without|\"fix\" in /Users/manta/source/repos/manta/squadron/tests/pipeline/steps/test_fix_step.py"
  - "grep LEAK_RULES_VERSION|rules_version|== 4|LeakRule in /Users/manta/source/repos/manta/squadron/tests"
  - "grep LEAK_RULES_VERSION|rules_version\\s*==|OWN_PACKAGE|GIT_OR_HOST in /Users/manta/source/repos/manta/squadron/tests"
  - "grep class \\w*(Sandbox|Runner)\\w*|start_sha|def checkout_branch|def producer_env in /Users/manta/source/repos/manta/squadron/tests/benchmark/test_replay_one.py"
  - "grep mix|mixed|CaseKind in /Users/manta/source/repos/manta/squadron/tests/benchmark/test_mixed_kinds.py"
  - "grep CaseKind\\b.*(list|values|==|len)|for kind in CaseKind|\\[k\\.value for k in CaseKind|set\\(CaseKind\\) in /Users/manta/source/repos/manta/squadron/tests"
  - "grep suite_timeout|max_cost_usd|public_grade|BENCHMARK_\\w*_KEY\\s*=\\s*\"|planned_samples in /Users/manta/source/repos/manta/squadron/src/squadron/config/keys.py"
  - "list_files src/squadron/data/benchmark/**/* in /Users/manta/source/repos/manta/squadron"
  - "grep GIT_OR_HOST|host_owner|host_repo|github|_HOST|def scan|def _git_or_host|def _host in /Users/manta/source/repos/manta/squadron/src/squadron/benchmark/leak_scan.py"
  - "grep too few|MIN_\\w+\\s*=|def bootstrap_mean_interval|def paired_difference|minimum in /Users/manta/source/repos/manta/squadron/src/squadron/benchmark/paired_stats.py"
  - "grep def git_host_hits|def own_package_hits|def path_hits in /Users/manta/source/repos/manta/squadron/src/squadron/benchmark"
  - "grep rules_version|LEAK_RULES_VERSION in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep leak_rules_for|LeakRuleSource\\(|rules_for in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep def branch_problem in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep def sweep_orphans|\\.lock|glob\\( in /Users/manta/source/repos/manta/squadron/src/squadron/replay/sandbox.py"
  - "grep ^interfaces:|interfaces: in /Users/manta/source/repos/manta/squadron/project-documents"
  - "grep 433 in /Users/manta/source/repos/manta/squadron/project-documents/user/architecture/420-slices.model-benchmark.md"
  - "grep def is_orphan|def read_lock in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep def _reference_problem in /Users/manta/source/repos/manta/squadron/src/squadron/benchmark/grade_matrix.py"
  - "grep ^\\d+\\. \\[[ x]\\] \\*\\*\\((421|423|424|425|428)\\) in /Users/manta/source/repos/manta/squadron/project-documents/user/architecture/420-slices.model-benchmark.md"
turns: 161
promptTokens: 14599030
cachedTokens: 14092056
cacheWriteTokens: 506796
completionTokens: 332653
durationSeconds: 1488.1
costUsd: 1.724487
runId: run-20261202-p4-b65b6bfe
squadronVersion: 0.24.49
findings:
  - id: F001
    severity: fail
    category: integration
    summary: "Public replays are refused in the leak source, after the producer has run"
    location: "src/squadron/benchmark/leak_rule_source.py:95"
  - id: F002
    severity: fail
    category: security
    summary: "The `testbed` wrapper hides commands from the leak scan, and the container has network"
    location: "project-documents/user/slices/429-slice.borrowed-public-cases.md:203"
  - id: F003
    severity: fail
    category: pipeline
    summary: "`fix-reviewed` cannot commit its revisions as the design describes"
    location: "project-documents/user/slices/429-slice.borrowed-public-cases.md:178"
  - id: F004
    severity: concern
    category: data-integrity
    summary: "Review markdown and untracked test output enter the stored diff"
    location: "project-documents/user/slices/429-slice.borrowed-public-cases.md:228"
  - id: F005
    severity: concern
    category: duplication
    summary: "The new `UPSTREAM` rule duplicates `GIT_OR_HOST`, and its test expects the wrong rule"
    location: "project-documents/user/slices/429-slice.borrowed-public-cases.md:270"
  - id: F006
    severity: concern
    category: security
    summary: "The leak rules do not cover the package registry"
    location: "project-documents/user/slices/429-slice.borrowed-public-cases.md:270"
  - id: F007
    severity: concern
    category: integration
    summary: "Protocol changes do not reach `replay_one`, and the test doubles break"
    location: "project-documents/user/slices/429-slice.borrowed-public-cases.md:189"
  - id: F008
    severity: concern
    category: testing
    summary: "Existing tests pin the context-forge rule that line 182 changes"
    location: "project-documents/user/slices/429-slice.borrowed-public-cases.md:182"
  - id: F009
    severity: concern
    category: state
    summary: "An enter that fails or is killed can leave the full history on disk"
    location: "project-documents/user/slices/429-slice.borrowed-public-cases.md:193"
  - id: F010
    severity: concern
    category: error-handling
    summary: "No timeouts are named for the Docker calls, including the 25-minute pull"
    location: "project-documents/user/slices/429-slice.borrowed-public-cases.md:166"
  - id: F011
    severity: concern
    category: state
    summary: "Import resumption needs the image id, which exists only after the pull"
    location: "project-documents/user/slices/429-slice.borrowed-public-cases.md:167"
  - id: F012
    severity: concern
    category: cost-rule
    summary: "\"No cap flag\" for public grading conflicts with the architecture's cost rule"
    location: "project-documents/user/slices/429-slice.borrowed-public-cases.md:249"
    conflictsWith: "project-documents/user/architecture/420-arch.model-benchmark.md"
  - id: F013
    severity: concern
    category: integration
    summary: "\"A case set holds one kind\" contradicts existing mixed-kind sets"
    location: "project-documents/user/slices/429-slice.borrowed-public-cases.md:158"
  - id: F014
    severity: concern
    category: dependencies
    summary: "Slice 428 is relied on but is not a dependency"
    location: "project-documents/user/slices/429-slice.borrowed-public-cases.md:154"
  - id: F015
    severity: concern
    category: documentation
    summary: "Walkthrough step 8 cannot run as written"
    location: "project-documents/user/slices/429-slice.borrowed-public-cases.md:391"
  - id: F016
    severity: concern
    category: proportionality
    summary: "Proportionality: cut an abstraction with one implementation and duplicated records"
    location: "project-documents/user/slices/429-slice.borrowed-public-cases.md:92"
  - id: F017
    severity: concern
    category: state
    summary: "Re-importing with a larger count is not defined"
    location: "project-documents/user/slices/429-slice.borrowed-public-cases.md:164"
  - id: F018
    severity: concern
    category: testing
    summary: "Test Cases omit lines for behaviour the design already decides"
    location: "project-documents/user/slices/429-slice.borrowed-public-cases.md:393"
  - id: F019
    severity: concern
    category: scope
    summary: "The component inventory omits modules the design must change"
    location: "project-documents/user/slices/429-slice.borrowed-public-cases.md:101"
  - id: F020
    severity: fail
    category: security
    summary: "The Docker socket is exposed to the confined producer, which reopens the answer"
    location: "project-documents/user/slices/429-slice.borrowed-public-cases.md:427"
    conflictsWith: "project-documents/user/architecture/420-arch.model-benchmark.md"
  - id: F021
    severity: fail
    category: integration
    summary: "Public grades cannot reach the report"
    location: "src/squadron/benchmark/grade_matrix.py:231"
  - id: F022
    severity: fail
    category: correctness
    summary: "The grader identity includes the image, which differs for every case"
    location: "project-documents/user/slices/429-slice.borrowed-public-cases.md:248"
  - id: F023
    severity: fail
    category: correctness
    summary: "The loop arm's cost, turns and per-replay cap count only the last round"
    location: "src/squadron/benchmark/replay_outcome.py:119"
  - id: F024
    severity: concern
    category: correctness
    summary: "A reviewer failure after the fix commit is classified as a producer failure"
    location: "src/squadron/benchmark/replay_outcome.py:146"
  - id: F025
    severity: concern
    category: integration
    summary: "`testbed` cannot run as written"
    location: "project-documents/user/slices/429-slice.borrowed-public-cases.md:203"
  - id: F026
    severity: concern
    category: correctness
    summary: "Qualification does not run in the replay's environment"
    location: "project-documents/user/slices/429-slice.borrowed-public-cases.md:166"
    conflictsWith: "project-documents/user/architecture/420-arch.model-benchmark.md"
  - id: F027
    severity: concern
    category: integration
    summary: "`sq benchmark grade` and `report` refuse as walkthrough step 6 runs them"
    location: "src/squadron/benchmark/grade_plan.py:141"
  - id: F028
    severity: concern
    category: under-specification
    summary: "The review's diff base is unspecified, and the code needs a default"
    location: "project-documents/user/slices/429-slice.borrowed-public-cases.md:181"
  - id: F029
    severity: concern
    category: testing
    summary: "An existing test pins the fix step's keys, and adding `review` fails it"
    location: "tests/pipeline/steps/test_fix_step.py:33"
  - id: F030
    severity: concern
    category: correctness
    summary: "The fix prompt labels the PR number as an issue"
    location: "project-documents/user/slices/429-slice.borrowed-public-cases.md:271"
  - id: F031
    severity: concern
    category: grading-integrity
    summary: "Producer edits to the set's test files are overwritten without being counted"
    location: "project-documents/user/slices/429-slice.borrowed-public-cases.md:251"
  - id: F032
    severity: concern
    category: observability
    summary: "The loop-on record omits the reviewer's effort and prompt identity"
    location: "project-documents/user/slices/429-slice.borrowed-public-cases.md:226"
  - id: F033
    severity: concern
    category: integration
    summary: "433 is dropped in the plan, but the design names it as a consumer"
    location: "project-documents/user/slices/429-slice.borrowed-public-cases.md:321"
    conflictsWith: "project-documents/user/architecture/420-slices.model-benchmark.md"
  - id: F034
    severity: concern
    category: under-specification
    summary: "Import has no rule for when the candidates run out"
    location: "project-documents/user/slices/429-slice.borrowed-public-cases.md:166"
  - id: F035
    severity: concern
    category: proportionality
    summary: "Proportionality: sections and mechanisms to cut or compress"
    location: "project-documents/user/slices/429-slice.borrowed-public-cases.md"
  - id: F036
    severity: note
    category: documentation
    summary: "`EnvironmentIdentity` needs two more fields"
    location: "project-documents/user/slices/429-slice.borrowed-public-cases.md:205"
  - id: F037
    severity: note
    category: documentation
    summary: "`ReplaySandbox` names two different classes"
    location: "project-documents/user/slices/429-slice.borrowed-public-cases.md:78"
  - id: F038
    severity: note
    category: documentation
    summary: "`--repo` means something different across commands"
    location: "project-documents/user/slices/429-slice.borrowed-public-cases.md:164"
  - id: F039
    severity: note
    category: documentation
    summary: "\"Keeps the pull short\" holds only by chance"
    location: "project-documents/user/slices/429-slice.borrowed-public-cases.md:361"
  - id: F040
    severity: note
    category: documentation
    summary: "Existing fix and slice reports change once the leak version goes up"
    location: "project-documents/user/slices/429-slice.borrowed-public-cases.md:349"
  - id: F041
    severity: note
    category: state
    summary: "Harness containers left by a killed grade are not in the sweep"
    location: "project-documents/user/slices/429-slice.borrowed-public-cases.md:236"
  - id: F042
    severity: note
    category: proportionality
    summary: "D1 and Special Considerations restate other documents"
    location: "project-documents/user/slices/429-slice.borrowed-public-cases.md:133"
  - id: F043
    severity: pass
    category: alignment
    summary: "Scope and dependencies match the plan and the 20261202 amendment"
    location: "project-documents/user/slices/429-slice.borrowed-public-cases.md:71"
  - id: F044
    severity: pass
    category: alignment
    summary: "Public cases get no checks, judge or pooling"
    location: "project-documents/user/slices/429-slice.borrowed-public-cases.md:61"
  - id: F045
    severity: pass
    category: alignment
    summary: "`fix` stays unchanged, and the producer-only seam exists"
    location: "project-documents/user/slices/429-slice.borrowed-public-cases.md:179"
  - id: F046
    severity: note
    category: consistency
    summary: "`--repo` already means a path in other benchmark commands"
    location: "project-documents/user/slices/429-slice.borrowed-public-cases.md:363"
  - id: F047
    severity: note
    category: architecture
    summary: "Test lists sit in the row, not on the case"
    location: "project-documents/user/slices/429-slice.borrowed-public-cases.md:154"
    conflictsWith: "project-documents/user/architecture/420-arch.model-benchmark.md"
  - id: F048
    severity: note
    category: design-detail
    summary: "`build_plan` has no arm dimension"
    location: "project-documents/user/slices/429-slice.borrowed-public-cases.md:222"
  - id: F049
    severity: note
    category: sequencing
    summary: "Sequencing with 428"
    location: "project-documents/user/slices/429-slice.borrowed-public-cases.md:154"
  - id: F050
    severity: note
    category: operations
    summary: "The container may run as root"
    location: "project-documents/user/slices/429-slice.borrowed-public-cases.md:197"
  - id: F051
    severity: note
    category: completeness
    summary: "`EnvironmentIdentity` requires `language`"
    location: "project-documents/user/slices/429-slice.borrowed-public-cases.md:205"
  - id: F052
    severity: pass
    category: dependencies
    summary: "Prerequisites and the producer-only seam exist as stated"
    location: "project-documents/user/slices/429-slice.borrowed-public-cases.md:71"
  - id: F053
    severity: pass
    category: correctness
    summary: "D6's start-sha change is needed and correctly described"
    location: "project-documents/user/slices/429-slice.borrowed-public-cases.md:214"
---

# Review: slice — slice 429

**Verdict:** FAIL
**Model:** haiku-xhigh-x2

## Recipe

Recipe `haiku-xhigh-x2`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh, 1 of 2 | review | haiku-xhigh | claude-haiku-5-5 | ok | 31 findings | $0.8146 |
| review haiku-xhigh, 2 of 2 | review | haiku-xhigh | claude-haiku-5-5 | ok | 31 findings | $0.9038 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 44 → 35 findings | $0.0061 |

## Findings

### [FAIL] Public replays are refused in the leak source, after the producer has run

`production_deps.py:196` wires `leak_rules_for` to `LeakRuleSource.rules_for`. For any non-slice case, `_owner_and_name` (lines 95-102) calls `_issue_repository`, which runs `candidate_from_case` (`fix_case_candidate.py:43-46`). That parses `provenance.source_ref` as `#N` and runs `git show -s --format=%cI <reference_sha>` in squadron's own checkout. The design's `source_ref` (line 155, "set name, instance id and dataset revision") does not parse, and `reference_sha` is a row hash (line 153), not a commit. The call halts and lines 108-109 raise `BenchmarkRefusal`. `_name` would also read `pyproject.toml` at the public `start_sha` from squadron's repo (lines 133-138). `_leak_result` runs after `_produce` (`replay_one.py:199`, `:237`), and `replay_one` catches only `EnvironmentResolutionError` and `SandboxError` (`:246`). So the producer has run and been paid for, and no record is written. The claims at lines 153 and 189 are wrong. The design must say where a public case's host repository and distribution name come from, and the leak source must branch on `CaseKind.PUBLIC`.

Also raised in run 2: "Production wiring builds every public replay from squadron's checkout" (src/squadron/benchmark/production_deps.py:191)

Reviewer: haiku-xhigh, run 1

### [FAIL] The `testbed` wrapper hides commands from the leak scan, and the container has network

The scan judges the program a tool call runs. `leak_shell.py:22-24` unwraps only a fixed list (`env`, `sudo`, `timeout`, `xargs`, …) and `sh -c`. `testbed` is not on it. So `testbed curl https://github.com/<owner>/<repo>/…` or `testbed git fetch <url>` parses as program `testbed` and matches neither `git_host_hits` nor `own_package_hits` (`leak_git_package.py:165-213`). Line 452 says the container uses default networking, so the producer can reach the upstream repository, or a later PyPI release, from inside the container, and the scan reports `no_leak_detected`. The architecture says a run that reaches for the answer is not graded (420 arch, Principles). Either the scanner must unwrap `testbed` (and `docker exec`) to the command it runs, or the container runs without network. The design must state which, and what it does for tests that need network.

Reviewer: haiku-xhigh, run 1

### [FAIL] `fix-reviewed` cannot commit its revisions as the design describes

Line 178 builds `fix-reviewed` from `implement.yaml`'s revise loop. That loop sets `commit_each_iteration: true` (`implement.yaml:32`), and its review names `slice: "{slice}"` (`:36`). Each round's commit goes through `round_commit_params` (`loop_commit.py:43-57`), which needs a `slice` or `plan` target and raises `CommitScopeUnknownError` without one. A fix run has neither, so the first round fails the loop. Dropping `commit_each_iteration` leaves every revision uncommitted, so the start-to-HEAD diff at line 228 would miss them. The design must say how a slice-less loop commits each round, or how it ends its revisions.

Reviewer: haiku-xhigh, run 1

### [CONCERN] Review markdown and untracked test output enter the stored diff

A review with no slice saves under `Path(cwd) / REVIEWS_DIR` (`review.py:798`; `REVIEWS_DIR = project-documents/user/reviews`, `review/persistence.py:40`), which is inside the sandbox tree. The fix commit commits every path `git.changed_paths` reports (`fix_commit.py:107-119`), and a `code` round commit stages everything (`commit_plan.py:259`). So a loop-on diff carries reviewer markdown the producer did not write. Untracked files from container test runs that the repository does not ignore are committed the same way. Line 204 excludes only the instruction file and the wrapper, so the two arms differ by more than the loop. Keep review output out of the tree, and state the rule for files the producer did not edit. Test line: "a loop-on diff contains no file the reviewer wrote."

Reviewer: haiku-xhigh, run 1

### [CONCERN] The new `UPSTREAM` rule duplicates `GIT_OR_HOST`, and its test expects the wrong rule

`git_host_hits` already reports any git, gh, curl or wget call, and any URL, whose path holds the case's `<owner>/<repo>` as consecutive segments on any host (`leak_git_package.py:131-180`, using the `host_owner` and `host_repo` the leak source supplies). The new rule repeats that for code hosts. Its own test line (line 410) expects rule `upstream`, but the existing rule would report `git_or_host`. Only the Hugging Face dataset match is new. Extend the existing rule with the dataset path and drop `leak_upstream.py`. `LEAK_RULES_VERSION` still goes up, because the rule changes.

Also raised in run 2: "The leak rule duplicates `GIT_OR_HOST`, and the version bump affects existing reports" (project-documents/user/slices/429-slice.borrowed-public-cases.md:270)

Reviewer: haiku-xhigh, run 1

### [CONCERN] The leak rules do not cover the package registry

UPSTREAM covers code hosts and Hugging Face only. A later release of the same package on PyPI contains the fix. `own_package_hits` matches `pip install`, `uv add`, `uvx`, `uv tool` and `pipx` (`leak_git_package.py:194-200`), so `pip download sympy==<later>` is not a hit, and no rule reads the registry. The container has network (line 452). The architecture's "answer stays out of reach" needs the registry route closed for public cases. Add the download verbs for the case's distribution, and say what covers a registry fetch made through `testbed`.

Reviewer: haiku-xhigh, run 1

### [CONCERN] Protocol changes do not reach `replay_one`, and the test doubles break

Line 189 says `replay_one` and the leak scan are "unchanged apart from D6." D7 needs the arm in the record id (line 223), in the runner (line 221) and in the record fields (lines 224-226). Today `replay_one(case, config, sample, deps)` (`replay_one.py:224-226`), `CaseKindRunner.run` (`case_runners.py:105-114`) and `build_record` / `ReplayFields` (`replay_records.py:34-88`) carry no arm. `ReplaySandbox` gains `start_sha` (line 214), but the protocol (`case_runners.py:58-81`) lacks it, and `_diff_ref` reads `case.start_sha` (`replay_one.py:98`). `Requalification` (`case_runners.py:94`) must add `PublicQualification`, since `_requalified` reads `.outcome`, `.rejection` and `.detail` (`replay_one.py:130-135`). Existing doubles lack these members, for example `FakeSandbox` in `tests/benchmark/test_replay_one.py:61-77`. Name each signature change and each double to update.

Also raised in run 2: "Protocol additions break the existing test doubles" (tests/benchmark/test_replay_one.py:61)

Reviewer: haiku-xhigh, run 1

### [CONCERN] Existing tests pin the context-forge rule that line 182 changes

Line 182 removes cf for a review with no slice. `tests/pipeline/test_context_forge_need.py:74` asserts that a `review` step with `template="code"` and no slice needs cf, and lines 82-90 assert the same for a loop whose review names no slice. Both fail under the change. Test Cases (line 413) adds the new case and does not list these pins for update. Name them.

Also raised in run 2: "An existing test expects a slice-less review to need Context Forge" (tests/pipeline/test_context_forge_need.py:84)

Reviewer: haiku-xhigh, run 1

### [CONCERN] An enter that fails or is killed can leave the full history on disk

D5 copies `/testbed` in step 1 and replaces `.git` in step 3. The image repository holds 58 commits not reachable from HEAD and 75 tags (line 144), so the copy has the full history. The design does not say the lock is written before the copy. `HistoryFreeSandbox.__enter__` writes the lock first and cleans up on failure (`history_free_sandbox.py:104-114`). Python does not call `__exit__` when `__enter__` raises. So a failed check at step 2 or 4, or a kill between steps 1 and 3, leaves the full history with no lock for the sweep to find. Write the lock before step 1, and clean up on any enter failure.

Reviewer: haiku-xhigh, run 1

### [CONCERN] No timeouts are named for the Docker calls, including the 25-minute pull

`ProcessRunner.run` requires a `timeout` on every call (`core/process_runner.py:76-81`). The design gives one for the harness (line 237) and implies one for gold qualification (line 166). It names none for `docker pull`, `docker create`/`cp`, `docker run` or `docker exec` through `testbed`. The trial pull took 25 minutes (line 137). `replay_one` catches only `SandboxError` (`replay_one.py:246-247`), so `ContainerSandbox` must map `ProcessTimedOutError` and `ProcessNotFoundError` to `SandboxError`. Line 200 does not say so. Name each timeout as a config key or a constant.

Also raised in run 2: "Failure handling is missing for new I/O paths" (project-documents/user/slices/429-slice.borrowed-public-cases.md:166)

Reviewer: haiku-xhigh, run 1

### [CONCERN] Import resumption needs the image id, which exists only after the pull

A qualification is keyed on image id and harness version (lines 166-167, schema line 310). The image id is known only once the image is local. So a rerun cannot check for a prior record without first pulling the image the record is meant to skip. Line 355 requires that a rerun skips what is recorded. Either key the check on something available without a pull, or state what a rerun costs.

Reviewer: haiku-xhigh, run 1

### [CONCERN] "No cap flag" for public grading conflicts with the architecture's cost rule

Line 249 removes the cap for public grading and prints a $0.00 bound. The 20261129 amendment says "The cost rule is unchanged: every measured run prints its bound first and stops at a cap," and the Spend principle says grading runs "with their own caps." The current grade command refuses without one (`grade_plan.py:142`). Keep a run cap on public grading (it can be $0.00 in effect), or amend the architecture first. Also say what `--review-model`, `--review-cost` and `--keep` do for a public benchmark (`benchmark_grade.py:211-244`).

Also raised in run 2: ""Needs no cap flag" conflicts with the architecture's cost rule" (project-documents/user/slices/429-slice.borrowed-public-cases.md:249)

Reviewer: haiku-xhigh, run 1

### [CONCERN] "A case set holds one kind" contradicts existing mixed-kind sets

Line 158 states the rule for every set, then enforces it only for `public`. Existing code mixes kinds: `tests/benchmark/test_mixed_kinds.py` builds a set of one fix case and one slice case, and the runner registry is keyed by kind for that reason (`case_runners.py:149-160`). If the rule is general, it changes fix and slice sets, and line 349 says those must not change. If it covers public only, say so.

Also raised in run 2: ""A case set holds one kind" contradicts the existing mixed-kind sets" (tests/benchmark/test_mixed_kinds.py:66)

Reviewer: haiku-xhigh, run 1

### [CONCERN] Slice 428 is relied on but is not a dependency

Line 154 says "428 removes the hidden fields, and this slice does not use them," and D2 sets those fields to empty on every public case (lines 149-154). The Dependencies list (lines 6-10) omits 428, and the slice plan's entry for 429 lists [421, 423, 424, 425]. The 20261129 amendment orders 427, 428, 429. If 428 lands first, the case constructor and `IDENTITY_FIELDS` change (`benchmark_models.py:65-76`). If it lands later, the empty fields must be removed. Declare 428 as a dependency and name the constructor change.

Reviewer: haiku-xhigh, run 1

### [CONCERN] Walkthrough step 8 cannot run as written

`fix.yaml:7` defaults `commit-to` to `target`, which reads Context Forge (`fix.py:84-87` says a `current` run needs none). A scratch repository is not a cf project, so the step fails unless the command passes `-p commit-to=current`. The API contract (line 297) lists no `-p issue-file=`, but the step says "with an issue file," and `issue` is required (`fix.yaml:4`). Put the exact command in step 8, with `-p commit-to=current -p issue-file=<path>`, and add the issue-file parameter to the API line.

Reviewer: haiku-xhigh, run 1

### [CONCERN] Proportionality: cut an abstraction with one implementation and duplicated records

Cut the `PublicCaseSource` protocol and its one implementation (line 92). Excluded line 60 rules out every other set, so the protocol is an abstraction nothing uses. A constants module meets "every SWE-bench name is defined once." The `PublicCaseSource` record (lines 157, 309) repeats what the case already holds (`project_id`, `start_sha`, `provenance.source_ref`), and its row hash is what `reference_sha` already is (line 153). Fold what the case does not hold into `PublicQualification`. `benchmark.public_grade_workers` (line 237) is a config key with no measured need. `leak_upstream.py` goes with the D10 cut.

Reviewer: haiku-xhigh, run 1

### [CONCERN] Re-importing with a larger count is not defined

`import --set NAME --count N` (line 164) and the test "a larger count → the earlier cases plus new ones" (line 395) do not say what happens to an existing set name. Case sets are versioned, and the version is part of the record id (`benchmark_models.py:179-216`; architecture Principles, "Cases are immutable and versioned"). Say whether a larger count writes version N+1, and what a smaller count does.

Reviewer: haiku-xhigh, run 1

### [CONCERN] Test Cases omit lines for behaviour the design already decides

The design decides these in prose but has no Test Cases line for them: a pull failure and a pull timeout, which reject the candidate with that reason (line 166); a harness timeout, which grades `grader_timeout` (line 246); a `docker cp` or `docker run` failure, which is `environment_failed` (line 200); and a requalification that fails inside a run, which is a `CaseDrop` (line 206). Pull failures and timeouts happen in normal use on the trial's link (line 137), so those lines are the fix.

Reviewer: haiku-xhigh, run 1

### [CONCERN] The component inventory omits modules the design must change

The "Elsewhere" list omits modules the design changes: `leak_rule_source.py` (F1), `case_runners.py` (the protocol), `replay_one.py` and `replay_records.py` (arm and `start_sha`), `production_deps.py` (wiring), `grade_plan.py` and `benchmark_grade.py` (the cap and public dispatch), `benchmark/sandbox.py` (the container sweep), `config/keys.py` (new keys), and `cli/commands/benchmark_replay_show.py` (the review-loop fields that walkthrough step 5 expects). The list should be the full set of changed files.

Reviewer: haiku-xhigh, run 1

### [FAIL] The Docker socket is exposed to the confined producer, which reopens the answer

The risk at line 420 says the `testbed` wrapper needs the Docker socket, which sits under the real home that confinement denies. The mitigation at line 427 adds the socket to the producer's allowed paths for public sandboxes. A reachable Docker socket lets the producer start a container that mounts any host path. That reaches the store, which line 269 says holds the gold patch, and the user's checkout. Nothing limits the socket to `testbed`; the producer can call `docker` directly. The leak scan reads transcript tool calls only, so it cannot see a mount written in a script or a variable. Architecture line 86 says the answer stays out of reach, and line 153 says replays run at the same trust level as `P6`. This design breaks both. Route `testbed` through a host-side relay that is the only holder of the socket and accepts only `testbed <command>`. Remove the claim at line 452 that the trust level is unchanged.

Also raised in run 1: "The Docker socket fallback gives the producer host-level access" (project-documents/user/slices/429-slice.borrowed-public-cases.md:427)

Reviewer: haiku-xhigh, run 2

### [FAIL] Public grades cannot reach the report

D9 (line 256) builds the table from the report's inputs, with case inclusion "following 425 D13." The 425 report reads only `ImplementationGrade` records.
- `_report` refuses when a benchmark has no 425 grades (`benchmark_grade.py:271-275`). A public benchmark never has them.
- `build_matrix` keeps only grades with the report's grader digest (`grade_matrix.py:202`). `_exclusion` marks a case `INCOMPLETE` when any sample lacks a grade (`grade_matrix.py:290-293`), so every public case would be excluded.
- `kinds_present` takes kinds from `matrix.included_cases` (`report_tables.py:72-74`). `report_public_table` would never run.
- `RowKey` has no arm (`grade_matrix.py:39-47`). Loop-off and loop-on replays of one config and sample share a row, and the second one raises `ValueError` (`grade_matrix.py:231-238`). D9's "a row is a config identity and an arm" cannot be built on this code.

Decide how `PublicGrade` enters the report. Either give the public kind its own matrix path with arm in the row key, or extend the matrix to accept it. Either way, state the change.

Also raised in run 1: "Public grades cannot enter the 425 report path as written" (src/squadron/benchmark/bench_report.py:190)

Reviewer: haiku-xhigh, run 2

### [FAIL] The grader identity includes the image, which differs for every case

D8 defines the grader identity as the digest of the harness version, dataset revision and image id. Each SWE-bench instance has its own image (D2, D5), so each case has its own digest. `build_matrix` keeps only grades whose digest matches the report's (`grade_matrix.py:202`), and line 248 says other identities are not shown. The report would show only the cases that share one image. Make the identity the harness version plus dataset revision. Keep the image id on each `PublicGrade` (line 238) and check it per case.

Reviewer: haiku-xhigh, run 2

### [FAIL] The loop arm's cost, turns and per-replay cap count only the last round

D7 (line 227) says `cost_usd`, `turns` and `wall_seconds` cover the whole run in both arms. `_usage` builds its rows from `step.action_results` only (`replay_outcome.py:119-120`). A loop's earlier rounds are in `prior_round_results` (`pipeline/state.py:129-132`), and `stats/usage_report.py:171-173` reads both. In `fix-reviewed`, the `revise-code` loop's earlier revise and review rounds would be dropped from the record's cost and turns. `spent_usd` (`replay_outcome.py:187-190`) also feeds the pause loop's cap (`replay_one.py:154-157`). The loop arm would look cheaper than it is. Sum over `[*prior_round_results, action_results]` as `usage_report` does, and add a test with a two-round loop.

Reviewer: haiku-xhigh, run 2

### [CONCERN] A reviewer failure after the fix commit is classified as a producer failure

D7 (line 229) makes a failed review call after the fix commit a `review_failed` harness absence. `classify_producer_run` checks cost cap, then pause, then `COMPLETED and moved` for `COMMITTED` (`replay_outcome.py:165-184`). Anything else is `PRODUCER_FAILED`, a config absence. A review action's failure carries no `FailureKind` (`failure_kind.py:26-37`), and `_exception_result` stamps metadata only for a part-provider failure (`actions/review.py:268-270`). Without a change, a reviewer outage counts against the writer. Name the detection, the placement before `PRODUCER_FAILED`, and the `_ABSENCE` entry (`replay_outcome.py:44-53`).

Reviewer: haiku-xhigh, run 2

### [CONCERN] `testbed` cannot run as written

The wrapper runs `docker exec`. The producer's PATH is the adapter's path entries, the home's `bin`, and `/usr/bin:/bin:/usr/sbin:/sbin` (`scrubbed_env.py:185-201`, `SYSTEM_PATH_DIRS` at line 22). Only `git` and `uv` are linked into `bin` (`scrubbed_env.py:235-244`). On a Mac, the Docker CLI usually lives in `/usr/local/bin` or inside Docker.app, so it is missing unless linked through `producer_env(..., tools=("docker",))` (`scrubbed_env.py:133-153`, `sandbox.py:176`). `PASS_THROUGH_VARIABLES` (lines 23-32) drops `DOCKER_HOST` and `DOCKER_CONTEXT`. `ContainerSandbox` also has no adapter to supply `path_entries` (`sandbox.py:194`) or the environment identity at line 205. State the tool link, the pass-through variables, and where the container sandbox gets its path and identity.

Reviewer: haiku-xhigh, run 2

### [CONCERN] Qualification does not run in the replay's environment

D3 qualifies by running the harness on the gold patch (line 166, requalification at line 206). Architecture line 90 requires a case to pass "in the sandbox environment," and line 151 requires qualification to run in "the same environment the replays use." The replay differs from the harness container: the rebuilt one-commit repo, the mounted tree, the scrubbed PATH, `TZ=UTC`, the clean-tree check, and the instruction-file write. Those failures appear only at replay. A repo that tracks `CLAUDE.md` or `AGENTS.md` (test case at line 401) would qualify and then fail every replay with `environment_failed`. Make qualification build the `ContainerSandbox` and run the gold patch through `testbed`, or at least run the sandbox entry checks.

Reviewer: haiku-xhigh, run 2

### [CONCERN] `sq benchmark grade` and `report` refuse as walkthrough step 6 runs them

Walkthrough step 6 (lines 384-389) runs both with no flags. `_grade` → `_execute` → `_plan` → `plan_grading` refuses without `--max-cost` (`grade_plan.py:141-142`), without a grading reviewer (lines 145-149), without a review time limit (lines 150-151), and without a `--repo` matching each case's project (`_check_projects`, lines 155-161). `_report` refuses without 425 grades (`benchmark_grade.py:271-275`). Line 235 says public grading "runs `public_grade.py` and nothing from 425's sandbox grader," but it never says the dispatch happens before `_plan` or `_report`. State where dispatch by kind happens.

Reviewer: haiku-xhigh, run 2

### [CONCERN] The review's diff base is unspecified, and the code needs a default

Line 181 says the review "reads [the start head] when the run has one and the step names no slice and no diff." The review action does not do this now. The `code` template requires a `diff` input (`review/template_inputs.py:69-71`). `_base_inputs` supplies none without a diff or slice (`actions/review.py:471-485`), so the step fails with a missing-input `KeyError`. The start head exists in two places: `fix-context`'s output (`fix_context.py:115`) and the run-level `RUN_START_HEAD` (`control_params.py:26`, set at `executor.py:612`). Name one. State that the review runs before the fix commit, as architecture line 131 says `implement`'s embedded review does. Otherwise `start..HEAD` is empty.

Reviewer: haiku-xhigh, run 2

### [CONCERN] An existing test pins the fix step's keys, and adding `review` fails it

`test_known_keys` asserts exactly `{"issue", "model", "issue-file", "commit-to"}`. Adding `review` at line 177 fails it, and `_ALLOWED_KEYS` (`steps/fix.py:27`) rejects unknown keys. Name the test as one this change updates.

Reviewer: haiku-xhigh, run 2

### [CONCERN] The fix prompt labels the PR number as an issue

D10 passes "the number that ends the instance id," which "identifies the upstream pull request." The `fix` pipeline treats that number as an issue. `fix-context` renders it into the prompt as the issue number (`fix_context.py:111`). On GitHub, issues and PRs share one number space. So the producer is told to work on "issue N," and an issue lookup of N returns the PR, which is the leak the rule exists to stop. State what number the prompt carries, or drop it from the prompt, since the frozen text is the problem statement.

Reviewer: haiku-xhigh, run 2

### [CONCERN] Producer edits to the set's test files are overwritten without being counted

Architecture line 88 requires that producer edits to existing tests be "counted and reported, never silently honored." Line 251 overwrites them with no count and no report. Have the grade record count the producer's edits to the set's test files, and have the report show them.

Reviewer: haiku-xhigh, run 2

### [CONCERN] The loop-on record omits the reviewer's effort and prompt identity

Architecture line 22 requires every run to record the effort it sent, and line 80 names prompt identity as part of comparability. The `review_loop` fields at line 226 include the reviewer's alias and model, but not its effort or prompt identity. `classify` reads both from the first dispatch only (`replay_outcome.py:122-127`). Add both to `review_loop` and name their source.

Reviewer: haiku-xhigh, run 2

### [CONCERN] 433 is dropped in the plan, but the design names it as a consumer

Line 321 says `PublicGrade` records are what "433's answers table can read." The plan dropped 433 on 20261119 (`420-slices.model-benchmark.md:170` and `:295`). The frontmatter `interfaces: []` (line 11) is therefore right only if nothing consumes this slice. The convention lists downstream consumers (`project-documents/ai-project-guide/file-naming-conventions.md:155`). Remove the 433 reference, or name a live consumer and list it.

Reviewer: haiku-xhigh, run 2

### [CONCERN] Import has no rule for when the candidates run out

Line 166 qualifies candidates "in order until N qualify," but not what happens if they run out. That is normal use: the walkthrough's `--count 2 --repo sympy/sympy` (line 363) draws from a filtered pool where rejections are expected. Specify the outcome (a refusal naming the qualified count and reasons, or a smaller set with a stated count), and add a Test Cases line.

Reviewer: haiku-xhigh, run 2

### [CONCERN] Proportionality: sections and mechanisms to cut or compress

The plan's effort is 4/5, and its success criteria are narrower than this design. Cut or defer:
1. `leak_upstream.py` and `LeakRule.UPSTREAM`. They duplicate `GIT_OR_HOST` (see above).
2. D5 steps 1-4 (lines 193-196) rebuild a one-commit repo, which `HistoryFreeSandbox` already does (`replay/history_free_sandbox.py:151-157`). Stage the copy and compose `HistoryFreeSandbox` over it. Keep its lock-first ordering (`:104-114`), which its docstring requires.
3. The turns and wall-time columns in D9 item 3 (line 260). The plan asks for cost and cost per passing case.
4. The per-reviewer row split with a warning (line 230). Refuse a resumed benchmark whose reviewer differs.
5. The "Rejected" paragraphs (lines 170, 184, 207-209) restate reasoning. One line each is enough.
6. "Interfaces Required" (lines 78-82) restates existing names. "Special Considerations" (line 452) restates the containment rule from architecture line 153.
7. `public-cases list` (line 292). The plan requires `show`; `list` could be an option on `show`.

Reviewer: haiku-xhigh, run 2

### [NOTE] `EnvironmentIdentity` needs two more fields

`benchmark_environment.py:19-30` also requires `language` and `scrub_spec_version`. Line 205 lists five fields. Name their values for a public case.

Reviewer: haiku-xhigh, run 1

### [NOTE] `ReplaySandbox` names two different classes

Line 78 does not say which one. The benchmark protocol is `benchmark/case_runners.py:58`, and the 177 replay sandbox is `replay/sandbox.py:58`. Name the benchmark one.

Reviewer: haiku-xhigh, run 1

### [NOTE] `--repo` means something different across commands

On `public-cases import`, `--repo OWNER/NAME` (lines 164-165) names a GitHub repository. On `sq benchmark run` and `grade`, `--repo` is a local path (`benchmark_run.py:275`). Use a different flag name for the import filter.

Reviewer: haiku-xhigh, run 1

### [NOTE] "Keeps the pull short" holds only by chance

The trial image helps only if `sympy__sympy-20590` is among the first two qualified candidates in seed order. Each other candidate pulls its own image, and line 137 puts one pull at 25 minutes. Say that the first run may pull more than one image.

Reviewer: haiku-xhigh, run 1

### [NOTE] Existing fix and slice reports change once the leak version goes up

`LEAK_RULES_VERSION` goes up (line 270), and `bench_report.py:240-244` counts every replay under an older version as a stale leak scan. Every existing fix and slice benchmark report therefore gains a warning. Line 349 says records and diffs stay the same, and the report output will change. Say so.

Reviewer: haiku-xhigh, run 1

### [NOTE] Harness containers left by a killed grade are not in the sweep

The sweep removes only containers labelled with a sandbox id (line 124). The SWE-bench harness creates its own per-instance containers. That code is outside this repository, so I could not verify it. If a grade is killed, those containers may remain. Say whether the design relies on the harness cleaning up after itself.

Reviewer: haiku-xhigh, run 1

### [NOTE] D1 and Special Considerations restate other documents

The trial table (lines 133-141) and Special Considerations (lines 452-453) restate the plan and the architecture. Replace them with links and keep only the decision the trial produced.

Reviewer: haiku-xhigh, run 1

### [PASS] Scope and dependencies match the plan and the 20261202 amendment

Dependencies 421, 423, 424 and 425 (lines 6-10, 71) match the plan's entry for 429. The four scope items match the 20261202 amendment: the optional `review` on `fix`, `fix-reviewed`, the container on the image, and harness-only grading.

Reviewer: haiku-xhigh, run 1

### [PASS] Public cases get no checks, judge or pooling

Lines 61-63 exclude lint, snapshot, grading review, pairwise judging and pooling with history cases, as the 20261129 and 20261202 amendments require.

Reviewer: haiku-xhigh, run 1

### [PASS] `fix` stays unchanged, and the producer-only seam exists

`fix.yaml` stays unchanged (line 179). `FixStepType.producer_only_config` is the seam (`fix.py:108-110`), and `producer_only_definition` narrows a pipeline to its one top-level producer (`pipeline/producer_only.py:94-105`). So `fix-reviewed` with `--producer-only` keeps `fix` and drops the loop, as line 180 says.

Reviewer: haiku-xhigh, run 1

### [NOTE] `--repo` already means a path in other benchmark commands

`sq benchmark grade` takes `--repo PATH` (`benchmark_grade.py:230-234`). Line 164 uses `--repo OWNER/NAME` on `public-cases import`. Use a different flag name.

Reviewer: haiku-xhigh, run 2

### [NOTE] Test lists sit in the row, not on the case

Architecture line 99 says a case names its test sets explicitly. Line 154 keeps the lists in the row. Amendment line 70 grades public cases by the set's harness only, so the departure is probably acceptable. Say that it departs from line 99 and why.

Reviewer: haiku-xhigh, run 2

### [NOTE] `build_plan` has no arm dimension

`build_plan` (`bench_plan.py:158-168`) takes cases, configs and samples only. `--arm` needs an `only_arms` filter alongside `only_cases` and `only_samples`. The id can stay unchanged if arms are added to the replay list only.

Reviewer: haiku-xhigh, run 2

### [NOTE] Sequencing with 428

Line 154 says 428 removes the hidden fields. Amendment line 53 orders the work 427, 428, 429. If 428 lands first, the empty-field rule here is moot. If this slice lands first, `BenchmarkCase` still has the fields. State which.

Reviewer: haiku-xhigh, run 2

### [NOTE] The container may run as root

The tree is mounted read-write (line 197). Unless the container runs as the host user, the files it creates are root-owned on a Linux host, and removing the tree may fail. Name the user.

Reviewer: haiku-xhigh, run 2

### [NOTE] `EnvironmentIdentity` requires `language`

`EnvironmentIdentity` has a required `language` field (`metrology/benchmark_environment.py:24`). Line 205 names every other field. Name it (Python for SWE-bench Verified).

Reviewer: haiku-xhigh, run 2

### [PASS] Prerequisites and the producer-only seam exist as stated

421, 423, 424 and 425 are marked complete in the plan (`420-slices.model-benchmark.md:39, 81, 93, 113`). `ProducerStep.producer_only_config` (`pipeline/producer_only.py:31`), `FixStepType.producer_only_config` (`steps/fix.py:108`), `fix-context`'s start head (`fix_context.py:115`), `register_case_runner`, `register_case_table`, `bootstrap_mean_interval`, `format_bound`, `replay_one`, `instruction_files`, the `--producer-only` flag (`cli/commands/run.py:1328`) and `replay-show --diff` (`benchmark_replay_show.py:83`) all exist.

Reviewer: haiku-xhigh, run 2

### [PASS] D6's start-sha change is needed and correctly described

`replay_one._diff_ref` diffs `case.start_sha` (`replay_one.py:98`), so the change to `sandbox.start_sha` is needed. Equality with `BenchmarkSandbox` holds once that property is added (`HistoryFreeSandbox` has one at `history_free_sandbox.py:96-98`).

Reviewer: haiku-xhigh, run 2

### Run Digest

- Response length: 32827 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 161
- Tokens — prompt / cached / cache write / completion / reasoning: 14599030 / 14092056 / 506796 / 332653 / not computed
- Duration: 1488.1 s
- Cost: $1.72
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
