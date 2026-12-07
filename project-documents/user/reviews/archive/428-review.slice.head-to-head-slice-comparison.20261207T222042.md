---
docType: review
layer: project
reviewType: slice
slice: head-to-head-slice-comparison
projectRules: [general.md]
project: squadron
verdict: FAIL
verdictSource: derived
sourceDocument: project-documents/user/slices/428-slice.head-to-head-slice-comparison.md
aiModel: haiku-xhigh-x2
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20261207
dateUpdated: 20261207
reviewedSha: 89da33d8c7996c54f4a84e35f699c99ce121cb56
reviewedBlob: eb112443e48e19656efdb0c26e8df1cf29ffd1a3
reviewedBlobCurrent: false
injected:
  - key: input
    path: "project-documents/user/slices/428-slice.head-to-head-slice-comparison.md"
    chars: 35861
    sha256: a57003c68e1cb511136eaa29804c3e4ea0dd3debdb9f49b1eba94a612be9d5fa
    whole: true
  - key: against
    path: "project-documents/user/architecture/420-arch.model-benchmark.md"
    chars: 38131
    sha256: c6379a1309470c521ef1644ade4c9da4c309c9363a319bb3f1f6feba73ca9aad
    whole: true
filesRead:
  - "src/squadron/metrology/benchmark_models.py"
  - "src/squadron/metrology/benchmark_replay_models.py"
  - "src/squadron/metrology/slice_case_models.py"
  - "src/squadron/metrology/benchmark_replay_enums.py"
  - "src/squadron/benchmark/diff_pairs.py"
  - "src/squadron/benchmark/replay_records.py"
  - "src/squadron/metrology/models.py"
  - "src/squadron/benchmark/public_grade_plan.py"
  - "src/squadron/benchmark/report_public.py"
  - "src/squadron/benchmark/grade_plan.py"
  - "src/squadron/benchmark/public_runner.py"
  - "src/squadron/benchmark/grade_result.py"
  - "src/squadron/data/pipelines/P6.yaml"
  - "src/squadron/pipeline/actions/commit.py"
  - "src/squadron/pipeline/pause_hook.py"
  - "src/squadron/pipeline/parent_conflict.py"
  - "src/squadron/pipeline/executor.py"
  - "src/squadron/benchmark/replay_outcome.py"
  - "src/squadron/benchmark/pause_answer.py"
  - "src/squadron/metrology/slice_range.py"
  - "src/squadron/cli/commands/benchmark_slice.py"
  - "src/squadron/benchmark/slice_case_build.py"
  - "src/squadron/data/benchmark/pairwise-diff-judge.md"
  - "src/squadron/cli/commands/benchmark_judge.py"
  - "src/squadron/benchmark/diff_judge_plan.py"
  - "src/squadron/replay/judge.py"
  - "src/squadron/benchmark/diff_judge.py"
  - "src/squadron/benchmark/grade_one.py"
  - "src/squadron/benchmark/grade_checks.py"
  - "src/squadron/benchmark/bench_refusals.py"
  - "src/squadron/benchmark/slice_runner.py"
  - "src/squadron/pipeline/steps/phase.py"
  - "src/squadron/cli/commands/benchmark_grade.py"
  - "src/squadron/benchmark/replay_one.py"
  - "src/squadron/pipeline/control_params.py"
  - "project-documents/user/architecture/420-slices.model-benchmark.md"
  - "src/squadron/pipeline/run_outcome.py"
  - "src/squadron/metrology/store.py"
  - "src/squadron/benchmark/paired_stats.py"
  - "src/squadron/cli/commands/benchmark_run.py"
  - "src/squadron/data/pipelines/implement.yaml"
  - "src/squadron/benchmark/slice_discovery.py"
  - "src/squadron/metrology/benchmark_store.py"
  - "src/squadron/config/keys.py"
  - "src/squadron/metrology/identity.py"
  - "src/squadron/metrology/recipe_review_models.py"
  - "src/squadron/recipes/recipe_record.py"
  - "src/squadron/benchmark/bench_plan.py"
  - "src/squadron/benchmark/replay_review_loop.py"
  - "src/squadron/benchmark/slice_task.py"
  - "src/squadron/replay/start_point.py"
searches:
  - "list_files src/**/benchmark/**/*.py in ."
  - "list_files src/**/cli/commands/benchmark*.py in ."
  - "list_files src/**/metrology/**/*.py in ."
  - "list_files src/**/pipeline/**/*.py in ."
  - "grep def record_slice_ranges|def resolve_store_dir|def derive_project_id|def bootstrap_mean_interval|def bradley_terry|def judge_pair|def combine in ."
  - "grep class (ImplementationReplay|DiffJudgment|GradeResult|BenchmarkRun|BenchmarkCase|CaseKind|CaseKindRunner|ReplayArm|ReviewLoopOutcome|Exclusion|OverSizeCase|SliceQualification|FixCaseRunner|CaseDrop|Requalification|RequalifyCache|JudgeBudget|OverSizePair|JudgeCheck)\\b|^(SLICE_PIPELINE|\\w+ = \\\"?P6)|def\u2026 in src/squadron"
  - "grep judge_max_prompt_chars|qualification_repeats|max_prompt_chars|judge_model|\\bhidden_tests\\b|grader_commands|superseded_tests in src/squadron"
  - "list_files src/squadron/**/{commit,until,case_repos,h2h_report,judge_check,judge_reasons,legacy_prune,benchmark_prune,benchmark_judge_check,slice_runner,grade_matrix,public_grade_plan,report_public,pairwise-diff-judge}*.{py,md} in ."
  - "list_files **/pairwise-diff-judge.md in ."
  - "grep case_judgeable|harness_absent|absence_and_detail|is_gradable|report_public import|_classify\\(|REFERENCE_FAILED|\\.passed\\b|requalify|case_drops|CaseDrop|Requalif|RequalifyCache|OverSizeCase|over_size_case|SliceQualification|slice_qualification in src"
  - "grep unreadable|WARNING|_logger\\.warning|def list_records|def _read|model_validate|record_type in src/squadron/metrology/store.py"
  - "grep producer_only|producer-only|PAUSE_KIND|pause_kind|PauseKind|class .*Pause|revise-code|revise_code in src"
  - "list_files **/{P6,implement,fix-reviewed,fix}.{yaml,yml} in ."
  - "grep pause|Pause|PAUSE in src/squadron/pipeline/state.py"
  - "grep on_exhaust|reason=|CheckpointState\\(|checkpoint\\\"|\"checkpoint\"|exhaust in src/squadron/pipeline"
  - "grep standing answer|standing_answer|pauses_answered|PAUSED|question in src/squadron/benchmark"
  - "grep exhausted|class CompletedStep|class StepRecord|question in src/squadron/pipeline/state.py"
  - "grep hidden_tests|superseded_tests|grader_commands|hidden_fixtures|excluded_tests|requalify|CaseDrop|case_drops|OverSizeCase|absence_and_detail|REFERENCE_FAILED|Exclusion\\.|case_judgeable|harness_absent|requalif in tests"
  - "grep def record_slice_ranges|^) -> |indices|repo_root|project_id in src/squadron/metrology/slice_range.py"
  - "grep judge_max_prompt_chars|qualification_repeats|judge_timeout|max_prompt in src/squadron/config/keys.py"
  - "grep requalif|def test_.*(requalif|drop|leak) in tests/benchmark"
  - "grep hidden_tests|CaseDrop|case_drops|REFERENCE_FAILED|\\.passed\\b in tests/metrology"
  - "grep def _write_case_set|def write_case_set|def get_case_set|version \\+ 1|version= in src"
  - "grep def (write_case_set|get_case_set|_write_case_set|write_benchmark_run|write_replay|write_case)\\b in src"
  - "grep WINNER|def parse_|def _parse|judge_max_prompt|over_size|OverSize|max_prompt_chars in src/squadron/benchmark"
  - "grep WINNER|def _parse_winner|def parse_pick|def parse_reply|re\\.compile in src/squadron/replay"
  - "grep INVALID|INCONSISTENT in src/squadron"
  - "grep ^def |^class  in src/squadron/benchmark/grade_checks.py"
  - "grep grade_review|take_review|review_floor|def take_snapshot in src/squadron/benchmark"
  - "grep from squadron\\.benchmark\\.(fairness|python_fairness|python_boundary|python_injection|test_first|test_sets|trace_verdict|pytest_trace|qualify|qualify_sandbox|qualify_stages|qualify_survivors|qualify_types|file_states|diff_classify|fix_discovery|fix_case_candidate|fix_case_runner|case_build|issue_free\u2026 in src"
  - "grep python_tree_files|python_failure|tree_reader|grade_review|grading_adapter in src"
  - "grep ^from squadron\\.benchmark import|squadron\\.benchmark\\.(fairness|python_fairness|python_injection|qualify|fix_case_candidate|test_sets)\" in src"
  - "grep ^from |^import |^    from squadron in src/squadron/benchmark/python_adapter.py"
  - "grep python_tree_files|python_fairness|python_injection|python_boundary|fairness import in src"
  - "grep \"--max-cost\"|\"--run-id\"|\"--no-pause-hook\"|\"--dry-run\"|\"--from-step\"|\"--until\"|\"--item\"|\"--model\"|\"--param\"|\"-m\" in src/squadron/cli/commands/run.py"
  - "grep pytest_trace|squadron/benchmark in pyproject.toml"
  - "grep pause-hook|pause_hook_flag|no_pause_hook|NO_PAUSE_HOOK in src"
  - "grep BenchmarkCase\\.build\\(|superseded_tests=|grader_commands=|hidden_tests= in src/squadron"
  - "grep \"--repo\"|RepoOption\\s*=|RepoOption =|repo_root_for\\( in src/squadron/cli/commands"
  - "grep repo|cwd|Path\\.cwd|repo_root in src/squadron/cli/commands/benchmark_run.py"
  - "grep record_slice_ranges\\(|def resolve_target|read_integration_target\\(|def discover\\(|target = |target= in src"
  - "grep record_slice_ranges in src"
  - "grep def resolve_diff_base in src"
  - "grep merge-base|merge_base|fork_sha\\s*= in src/squadron/metrology"
  - "grep outputs ==|\\.outputs == \\{|\"committed\": (True|False)\\}|== \\{\"committed\" in tests"
  - "list_files project-documents/user/**/001-initiative-plan*.md in ."
  - "list_files project-documents/user/slices/{421,424,426,429}-slice.*.md in ."
  - "grep 428|head-to-head|Head-to-head|head to head in project-documents/user/project-guides/001-initiative-plan.squadron.md"
  - "grep ^status:|^dateUpdated: in project-documents/user/slices"
  - "list_files project-documents/user/**/*model-benchmark* in ."
  - "grep 428 in project-documents/user/architecture"
  - "grep (?i)head|ranking|judge-check|slice cases|20261207|prune|sample in project-documents/user/architecture/420-slices.model-benchmark.md"
  - "list_files project-documents/user/slices/{403,438,437,429,424,421,426}*.md in ."
  - "grep ^status: in project-documents/user/slices"
  - "grep def classify_producer_run|producer_only|ProducerOutcome\\.(COMMITTED|NO_COMMIT|PRODUCER_FAILED|BLOCKED)|def _outcome|def _review_loop in src/squadron/benchmark/replay_outcome.py"
  - "grep review_loop|ReviewLoopOutcome|def classify in src/squadron/benchmark"
  - "grep _AWAITS_HUMAN|awaits_human|AWAITS_HUMAN in src"
  - "grep def pauses_run|AWAITS_ANSWER_KINDS\\s*=|AGENT_QUESTION_KEY\\s*=|def _action_metadata in src/squadron/pipeline"
  - "grep _AWAITS_HUMAN\\s*=|_PAUSING_KINDS\\s*=|_PAUSING_KINDS\\b.*= in src"
  - "grep pauses_answered|awaits_human|AGENT_QUESTION|agent_question|standing in tests/benchmark"
  - "grep FailureKind\\.AGENT_QUESTION|FailureKind\\.UNFINISHED_TASKS|awaits_human\\s*=\\s*True in src/squadron"
  - "grep is_test_side|z_total|parse_source_ref|RepoOption|make_sandbox_factory in src"
  - "grep class ProducerConfigRef|class JudgeRef|class JudgeCall|class PairOutcome in src/squadron/metrology/replay_models.py"
  - "grep judge_model|BENCHMARK_JUDGE_MODEL_KEY\\s*= in src/squadron/config/keys.py"
  - "list_files src/squadron/data/**/models*.toml in ."
  - "grep ^\\[|model\\s*=|^model_id|model_id\\s*= in src/squadron/data/models.toml"
  - "grep pytest_trace|squadron_fixcase|trace_verdict|python_boundary|def passed in src"
  - "grep from squadron\\.benchmark\\.(pairwise_report|pairwise_render|pairwise_models|diff_judge_runner|pair_row)|from squadron\\.cli\\.commands\\.benchmark_grade import|benchmark_grade in src"
  - "list_files src/**/benchmark/*.py in ."
  - "list_files src/**/cli/commands/benchmark*.py in ."
  - "list_files src/**/metrology/*.py in ."
  - "list_files project-documents/user/slices/*.md in ."
  - "grep def record_slice_ranges|def bootstrap_mean_interval|def resolve_store_dir|def derive_project_id|def judge_pair|def combine\\b|def z_total in src"
  - "grep max_cost|max-cost in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands"
  - "grep COST_CAP_KEY\\s*=|max_cost_usd|judge_max_prompt_chars|qualification_repeats|judge_model\\b|JUDGE_MODEL|judge_max in /Users/manta/source/repos/manta/squadron/src"
  - "grep def resolve_caps|def check_plan|refus|raise .*cap|no run cap|max-cost-per-replay in /Users/manta/source/repos/manta/squadron/src/squadron/benchmark/bench_refusals.py"
  - "grep def absence_and_detail|scan_unavailable|LEAK|AbsenceClass\\.HARNESS|def is_gradable|def _classify|harness_absent|case_judgeable in /Users/manta/source/repos/manta/squadron/src"
  - "grep pairwise-diff-judge|pairwise_diff_judge|def parse_verdict|WINNER in /Users/manta/source/repos/manta/squadron"
  - "grep revise-code|pause_kind|PauseKind|pauses_answered|producer-only|producer_only|--no-pause-hook|no_pause_hook|--dry-run in /Users/manta/source/repos/manta/squadron/src"
  - "list_files src/squadron/data/pipelines/*.yaml in ."
  - "list_files project-documents/user/slices/43*.md in ."
  - "grep awaits_human|on_exhaust|ON_EXHAUST|exhaust in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep def pauses_run|def _pauses|pauses_run\\(|def review_loop_outcome|def step_actions in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep COMMIT|ActionType\\.REVIEW|CHECKPOINT|checkpoint|def _phase_actions|def actions_for|commit in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/steps/phase.py"
  - "grep \"head\"|\\bhead\\b.*outputs|outputs.*\\bhead\\b|\"outputs\"|outputs ==|\\\"committed\\\": False in /Users/manta/source/repos/manta/squadron/tests"
  - "grep outputs ==|outputs\\[|\\\"sha\\\"|== \\{\\\"committed\\\"|\\\"committed\\\": (True|False) in /Users/manta/source/repos/manta/squadron/tests/pipeline/actions"
  - "grep class GradeResult|class ImplementationReplay|class Exclusion|REFERENCE_FAILED|class BenchmarkRun\\b|case_drops|class CaseDrop|class ReplayArm|class ReviewLoopOutcome|class DiffRef|class PublicGrade\\b|class GradeMatrix|def passed|regression_|hidden_|injection_ in /Users/manta/source/repos/manta/squadron/src"
  - "grep grader_commands|grade_models import|class PublicGrade|GradeResult\\(|GradeResult\\b in /Users/manta/source/repos/manta/squadron/src"
  - "grep ^class |^from |^import |def grader_commands|def trace|def classify|def fairness|Protocol in /Users/manta/source/repos/manta/squadron/src/squadron/benchmark/fairness.py"
  - "grep import .*fairness|from squadron.benchmark.fairness|from squadron.benchmark.python_fairness|from squadron.benchmark.separability|from squadron.benchmark.slice_discovery|from squadron.benchmark.benchmark_fix|benchmark_fix_cases|from squadron.benchmark.grade_matrix|from squadron.benchmark.fix_case_runn\u2026 in /Users/manta/source/repos/manta/squadron/src"
  - "grep pairwise_report|build_matrix|GradeMatrix\\b|Exclusion\\.|REFERENCE_FAILED|from squadron.benchmark.grade_matrix import|from squadron.benchmark.pairwise_report|from squadron.benchmark.bench_report import|from squadron.benchmark.report_tables|from squadron.benchmark.report_rows in /Users/manta/source/repos/manta/squadron/src"
  - "grep def requalify|class Requalification|class RequalifyCache|_requalified|class CaseDrop|case_drops|def requalify|ReplayArm\\.|class ReplayArm|LOOP|REVIEW_LOOP|review_loop\\b in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep archive|user/slices|def list_slice|def discover|def candidates|def has_code_change|def merge|multiple|no_landing|NO_LANDING|GIT_ERROR|class RangeUnresolvedReason|def resolve_slice_landings in /Users/manta/source/repos/manta/squadron/src"
  - "grep def write_case_set|def get_case_set|def write_benchmark_case|def write_case\\b in /Users/manta/source/repos/manta/squadron/src/squadron/metrology"
  - "grep WARNING|logger.warning|_logger.warning|unreadable|def iter_records|def read_record|except .*ValidationError|skip in /Users/manta/source/repos/manta/squadron/src/squadron/metrology/store.py"
  - "grep def _load\\b|def _load\\(|def load_record|def _load_raw|def _load_case_set in /Users/manta/source/repos/manta/squadron/src/squadron/metrology"
  - "grep --repo|repo_root|derive_project_id|project_id|no repo|refus in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/benchmark_judge.py"
  - "grep benchmark\\.judge_model|judge_model\\s*=|default=|\"haiku|\"opus|\"sonnet|\"fable|judge_max_prompt_chars|BENCHMARK_JUDGE_MAX|qualification_repeats|BENCHMARK_QUALIFICATION_REPEATS in /Users/manta/source/repos/manta/squadron/src/squadron/config/keys.py"
  - "grep \"--repo\"|--repo\\\"|BENCHMARK_GRADING_REVIEW_MODEL_KEY|BENCHMARK_JUDGE_MODEL_KEY|no judge|grading review model|refuse in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands"
  - "grep ^\\[(aliases|models)\\.|^\\s*\\[.*\\]\\s*$|model\\s*=\\s*\"claude-|^model_id|^model\\s*= in /Users/manta/source/repos/manta/squadron/src/squadron/data"
  - "grep repo in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/benchmark_run.py"
  - "grep reviewer is None|reviewer is not None|no grading reviewer|grading_review_model|refus.*review|def plan_grading in /Users/manta/source/repos/manta/squadron/src/squadron/benchmark"
  - "grep INCONSISTENT|PairOutcome\\.INVALID|PairOutcome\\.TIE|def score|def win_fraction|def outcome_score in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep --until|until_step|UNTIL|--producer-only.*--until|top-level step in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/run.py"
  - "grep class RecipeReview|benchmark|source|origin|class .*Record\\( in /Users/manta/source/repos/manta/squadron/src/squadron/metrology/recipe_review_models.py"
  - "grep RecipeReviewRecord\\(|write_recipe_review|record_recipe_review|recipe_review in /Users/manta/source/repos/manta/squadron/src"
  - "grep def |source|benchmark|origin|producer|project|slice in /Users/manta/source/repos/manta/squadron/src/squadron/recipes/recipe_record.py"
  - "grep recipe|RecipeReview|list_|real_work|benchmark|source|origin|filter in /Users/manta/source/repos/manta/squadron/src/squadron/benchmark/recall/real_work.py"
  - "grep remote|metrology.project_id|project_id in /Users/manta/source/repos/manta/squadron/src/squadron/benchmark"
  - "grep from squadron\\.benchmark\\.(fairness|python_fairness|python_boundary|python_injection|test_first|test_sets|trace_verdict|qualify|qualify_sandbox|qualify_stages|qualify_survivors|qualify_types|file_states|diff_classify|fix_discovery|fix_case_candidate|case_build|issue_freeze|separability|slice_qualify\u2026 in /Users/manta/source/repos/manta/squadron/src"
  - "grep case_judgeable|harness.absent|harness_absent|absence_and_detail|OverSizeCase|over_size|leak.*HARNESS|LEAKED.*absence|AbsenceClass\\.HARNESS|REFERENCE_FAILED|REVIEW_FAILED|scan_unavailable.*absence in /Users/manta/source/repos/manta/squadron/tests"
  - "grep awaits_human|exhaust|PAUSED in /Users/manta/source/repos/manta/squadron/tests/benchmark"
  - "grep harness|HARNESS|leak in /Users/manta/source/repos/manta/squadron/tests/benchmark/test_diff_judge_plan.py"
  - "grep LEAKED|leak|scan_unavailable|HARNESS in /Users/manta/source/repos/manta/squadron/tests/benchmark/test_replay_outcome.py"
  - "grep requalif|leak|scan_unavailable|LEAKED in /Users/manta/source/repos/manta/squadron/tests/benchmark/test_replay_one.py"
  - "grep \"--run-id\"|\"-m\",|\"--model\", \"-m\"|\\\"-m\\\"|typer.Option\\(\\s*$|\"--resume\"|\"--dry-run\"|\\\"--producer-only\\\" in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/run.py"
  - "grep def resolve_caps in /Users/manta/source/repos/manta/squadron/src/squadron/benchmark"
  - "grep class CheckpointState|class StepState|kind:|pause_kind|checkpoint_kind|parent_conflict:|class CheckpointKind in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline"
  - "list_files project-documents/user/slices/438*.md in ."
  - "grep class JudgeBudget|compare_pair\\(|def bootstrap_mean_interval|paired statistic|NOT_DISTINGUISHABLE in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "list_files project-documents/user/architecture/420-*.md in ."
  - "grep 428 in project-documents/user/architecture"
  - "grep head-to-head|Head-to-head|head to head|Why|^#+ |^\\s*[0-9]+\\.\\s+\\*\\*|^- \\*\\*4[23][0-9]|^\\s*\\d+\\.\\s+428|^\\s*-\\s+428|^\\s*-\\s+\\*\\*428|^\\s*[0-9]+\\.\\s+.*428 in project-documents/user/architecture/420-slices.model-benchmark.md"
  - "grep action_type|ActionType\\.|REVIEW_RECIPE|def action_type in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/actions/review_recipe.py"
  - "grep recipe in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/actions/review.py"
  - "list_files src/squadron/**/{until,case_repos,judge_check,judge_reasons,h2h_report,legacy_prune,benchmark_judge_check,benchmark_prune,benchmark_judge_check}.py in ."
  - "list_files src/squadron/benchmark/pytest_trace/*.py in ."
  - "grep superseded_tests=|excluded_tests=|hidden_tests=|grader_commands= in /Users/manta/source/repos/manta/squadron/src/squadron/benchmark/public_import.py"
  - "grep unknown (config )?key|not a known (config )?key|Unknown config|unrecognized|not a valid key|KeyError in /Users/manta/source/repos/manta/squadron/src/squadron/config"
  - "grep def is_test_side|def parse_source_ref|def make_sandbox_factory|^RepoOption|def z_total in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep merge-base|merge_base|fork_sha\\s*=|def resolve_slice_landings|fork = in /Users/manta/source/repos/manta/squadron/src/squadron/metrology/slice_range.py"
turns: 211
promptTokens: 26744693
cachedTokens: 26022667
cacheWriteTokens: 721792
completionTokens: 389409
durationSeconds: 1738.9
costUsd: 2.671781
runId: run-20261207-p4-22679571
squadronVersion: 0.25.2
findings:
  - id: F001
    severity: fail
    category: uncategorized
    summary: "A writer's question is not answered by the check that D5 relies on"
    location: "src/squadron/benchmark/replay_one.py:155-156"
  - id: F002
    severity: concern
    category: uncategorized
    summary: "An exhausted revise loop is not classified as `committed`, and the pause discriminator is unnamed"
    location: "src/squadron/benchmark/replay_outcome.py:197-204"
  - id: F003
    severity: concern
    category: uncategorized
    summary: "Removing the public gold-patch requalification changes public results"
    location: "src/squadron/benchmark/public_runner.py:146-162"
  - id: F004
    severity: concern
    category: uncategorized
    summary: "`public_import.py` breaks when D2 removes the test fields"
    location: "project-documents/user/slices/428-slice.head-to-head-slice-comparison.md:259"
  - id: F005
    severity: concern
    category: uncategorized
    summary: "`python_tree_files.py` is left behind and imports deleted code"
    location: "project-documents/user/slices/428-slice.head-to-head-slice-comparison.md:257"
  - id: F006
    severity: concern
    category: uncategorized
    summary: "Component Structure and the consumers list omit modules the design changes"
    location: "project-documents/user/slices/428-slice.head-to-head-slice-comparison.md:80-104"
  - id: F007
    severity: concern
    category: uncategorized
    summary: "Existing tests that pin removed behavior are not listed, and line 261 says the public fixture test passes unchanged"
    location: "project-documents/user/slices/428-slice.head-to-head-slice-comparison.md:261"
  - id: F008
    severity: concern
    category: uncategorized
    summary: "Cases with no plan, or in non-Python projects, bias the shipped row"
    location: "project-documents/user/slices/428-slice.head-to-head-slice-comparison.md:471"
  - id: F009
    severity: concern
    category: uncategorized
    summary: "Partial runs: the design drops the architecture's \"complete under every config\" rule without saying so"
    location: "project-documents/user/slices/428-slice.head-to-head-slice-comparison.md:227"
    conflictsWith: "project-documents/user/architecture/420-arch.model-benchmark.md"
  - id: F010
    severity: concern
    category: uncategorized
    summary: "The score rule is silent on INVALID pairs and on what \"disagree\" means"
    location: "project-documents/user/slices/428-slice.head-to-head-slice-comparison.md:228"
  - id: F011
    severity: concern
    category: uncategorized
    summary: "Grading review and snapshot are recorded but never reported, and the grading review costs model calls"
    location: "project-documents/user/slices/428-slice.head-to-head-slice-comparison.md:209"
  - id: F012
    severity: concern
    category: uncategorized
    summary: "The separate new-tests signal is dropped, and test restoration is not stated"
    location: "project-documents/user/slices/428-slice.head-to-head-slice-comparison.md:209"
    conflictsWith: "project-documents/user/architecture/420-arch.model-benchmark.md"
  - id: F013
    severity: concern
    category: uncategorized
    summary: "The report has no comparability check"
    location: "project-documents/user/slices/428-slice.head-to-head-slice-comparison.md:224-233"
  - id: F014
    severity: concern
    category: uncategorized
    summary: "`prune-legacy` cannot be finished after a kill"
    location: "project-documents/user/slices/428-slice.head-to-head-slice-comparison.md:154-156"
  - id: F015
    severity: fail
    category: design-conflict
    summary: "Absent replays are charged to their writer, against \"Absent is not zero\""
    location: "project-documents/user/slices/428-slice.head-to-head-slice-comparison.md:197"
    conflictsWith: "project-documents/user/architecture/420-arch.model-benchmark.md"
  - id: F016
    severity: concern
    category: internal-consistency
    summary: "The grep success criterion contradicts D2"
    location: "project-documents/user/slices/428-slice.head-to-head-slice-comparison.md:347"
  - id: F017
    severity: concern
    category: design-conflict
    summary: "The suite runs on the producer's tree, and the report drops the counts that would show tampering"
    location: "project-documents/user/slices/428-slice.head-to-head-slice-comparison.md:209"
    conflictsWith: "project-documents/user/architecture/420-arch.model-benchmark.md"
  - id: F018
    severity: concern
    category: walkthrough
    summary: "Walkthrough step 5 refuses: no per-replay cap is supplied"
    location: "src/squadron/benchmark/bench_plan.py:132-135"
  - id: F019
    severity: concern
    category: walkthrough
    summary: "Walkthrough steps 6 and 7 refuse on a clean configuration, and the design names no judge or grading reviewer"
    location: "src/squadron/benchmark/diff_judge_plan.py:133"
  - id: F020
    severity: concern
    category: state
    summary: "A stopped build writes a partial case set"
    location: "project-documents/user/slices/428-slice.head-to-head-slice-comparison.md:140"
  - id: F021
    severity: concern
    category: state
    summary: "\"Nothing else breaks\" before prune-legacy is false for point reads"
    location: "src/squadron/metrology/benchmark_store.py:94-99"
  - id: F022
    severity: concern
    category: integration
    summary: "The consumers list misses kept modules that import deleted ones"
    location: "project-documents/user/slices/428-slice.head-to-head-slice-comparison.md:259"
  - id: F023
    severity: concern
    category: migration
    summary: "Deletion decisions are left open, and the slice report chain is not in the deletion list"
    location: "project-documents/user/slices/428-slice.head-to-head-slice-comparison.md:259"
  - id: F024
    severity: concern
    category: integration
    summary: "The P6 default reviewer is a recipe, and the review-loop record cannot hold one"
    location: "src/squadron/benchmark/replay_review_loop.py:81-95"
  - id: F025
    severity: concern
    category: failure-modes
    summary: "judge-check's keypress input has no failure handling"
    location: "project-documents/user/slices/428-slice.head-to-head-slice-comparison.md:218"
  - id: F026
    severity: concern
    category: integration
    summary: "Recipe reviews from replays can enter the real-work tables"
    location: "src/squadron/benchmark/recall/real_work.py:119-128"
  - id: F027
    severity: note
    category: uncategorized
    summary: "Removed record types load silently; only failing validation warns"
    location: "project-documents/user/slices/428-slice.head-to-head-slice-comparison.md:158"
  - id: F028
    severity: note
    category: uncategorized
    summary: "Small cuts for proportionality"
    location: "project-documents/user/slices/428-slice.head-to-head-slice-comparison.md:219"
  - id: F029
    severity: note
    category: uncategorized
    summary: "Edge case: no implement commit leaves an empty first-review diff"
    location: "project-documents/user/slices/428-slice.head-to-head-slice-comparison.md:182-183"
  - id: F030
    severity: note
    category: uncategorized
    summary: "The new `--until` value needs reserved-parameter handling, and 438 is not listed as a dependency"
    location: "project-documents/user/slices/428-slice.head-to-head-slice-comparison.md:65-68"
  - id: F031
    severity: note
    category: uncategorized
    summary: "The build is not purely git, and the store location depends on the repo"
    location: "project-documents/user/slices/428-slice.head-to-head-slice-comparison.md:47"
  - id: F032
    severity: note
    category: uncategorized
    summary: "The first ranking's judge is not named, and resolve_loop_reviewer's home is unspecified"
    location: "project-documents/user/slices/428-slice.head-to-head-slice-comparison.md:463"
  - id: F033
    severity: pass
    category: uncategorized
    summary: "D2's identity and stored-record claims hold for public cases"
    location: "project-documents/user/slices/428-slice.head-to-head-slice-comparison.md:142-149"
  - id: F034
    severity: pass
    category: uncategorized
    summary: "D6's first-review capture point and D1's merge fork rule match the code"
    location: "project-documents/user/slices/428-slice.head-to-head-slice-comparison.md:137"
  - id: F035
    severity: note
    category: proportionality
    summary: "--repo on report and judge-check adds a refusal that nothing needs"
    location: "project-documents/user/slices/428-slice.head-to-head-slice-comparison.md:271-272"
  - id: F036
    severity: note
    category: under-specification
    summary: "State Management omits two changed records"
    location: "project-documents/user/slices/428-slice.head-to-head-slice-comparison.md:129"
  - id: F037
    severity: note
    category: consistency
    summary: "JudgeReason has three fields in D8 and five in the schema"
    location: "project-documents/user/slices/428-slice.head-to-head-slice-comparison.md:202"
  - id: F038
    severity: note
    category: consistency
    summary: "Build reason names differ between the per-slice line and the count"
    location: "project-documents/user/slices/428-slice.head-to-head-slice-comparison.md:282-283"
  - id: F039
    severity: note
    category: consistency
    summary: "The example report's pair count does not follow D8's pair rules"
    location: "project-documents/user/slices/428-slice.head-to-head-slice-comparison.md:300"
  - id: F040
    severity: note
    category: test-coverage
    summary: "Sample edge cases are not covered"
    location: "project-documents/user/slices/428-slice.head-to-head-slice-comparison.md:245"
  - id: F041
    severity: note
    category: dependencies
    summary: "Dependencies frontmatter omits what the design consumes"
    location: "project-documents/user/slices/428-slice.head-to-head-slice-comparison.md:6-10"
  - id: F042
    severity: note
    category: proportionality
    summary: "Data Flow and API Contracts repeat the same command lists, and they have drifted"
    location: "project-documents/user/slices/428-slice.head-to-head-slice-comparison.md:109-125"
  - id: F043
    severity: pass
    category: alignment
    summary: "Amendment 20261207 is carried into the decisions"
    location: "project-documents/user/slices/428-slice.head-to-head-slice-comparison.md:131"
---

# Review: slice — slice 428

**Verdict:** FAIL
**Model:** haiku-xhigh-x2

## Recipe

Recipe `haiku-xhigh-x2`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh, 1 of 2 | review | haiku-xhigh | claude-haiku-5-5 | ok | 23 findings | $1.3309 |
| review haiku-xhigh, 2 of 2 | review | haiku-xhigh | claude-haiku-5-5 | ok | 28 findings | $1.3354 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 34 → 26 findings | $0.0055 |

## Findings

### [FAIL] A writer's question is not answered by the check that D5 relies on

Description: D5 says "A writer's question still gets the standing answer" (design line 174), and Test Case line 415 expects `pauses_answered` 1. The answer loop in `_produce` runs only while `awaits_human(state)` (`replay_one.py:156`). That function reads only the action key `awaits_human` (`replay_outcome.py:30`, `:107-110`). The key is set only by `blocked_tasks.py:95` and `cf_op.py:189`. A writer's question pauses differently. `dispatch_artifact.py:179` (`FailureKind.AGENT_QUESTION`) and `dispatch.py:895` (`UNFINISHED_TASKS`) write failure metadata, and `executor.py:1307-1313` pauses on `pauses_run(result.metadata)` (`failure_kind.py:52-58`) with `awaits_human` False. So the loop never answers a writer's question. `classify_producer_run` then falls through to `PRODUCER_FAILED` (`replay_outcome.py:203-204`), a config absence. The existing standing-answer tests (`tests/benchmark/test_replay_one.py:375`, `:430`) use an `awaits_human` fixture and never exercise a real writer question. The design needs to name the kinds the loop must test (`run_outcome.CheckpointKind.AGENT_QUESTION` already names them), list the change in `replay_one.py`, and add a test that uses a real agent-question state.

Reviewer: haiku-xhigh, run 1

### [CONCERN] An exhausted revise loop is not classified as `committed`, and the pause discriminator is unnamed

Description: D5 says a revise loop that runs out of rounds ends the replay with outcome `committed` (design line 174). P6's `revise-code` loop has `on_exhaust: checkpoint` (`P6.yaml:39`), so the run ends PAUSED. `classify_producer_run` returns `COMMITTED` only for a COMPLETED run with a moved HEAD (`:197-198`). A PAUSED exhausted run with commits falls through to `PRODUCER_FAILED`. The design does not list `replay_outcome.py` in Component Structure, and it says the discriminator is "the pause kind in the run state" (line 174). Implementation Notes step 4 (line 459) defers finding it to implementation. The field exists: `run_outcome.CheckpointKind` (`run_outcome.py:41-51`, `:159-175`) has `LOOP_EXHAUSTED` and `AGENT_QUESTION`. Name it in D5 and state the outcome rule for an exhausted loop.

Also raised in run 2: "D5's exhausted-loop outcome is not what the classifier returns, and the "pause kind in the run state" does not exist" (src/squadron/benchmark/replay_outcome.py:188-204)

Reviewer: haiku-xhigh, run 1

### [CONCERN] Removing the public gold-patch requalification changes public results

Description: D7 removes the public runner's gold-patch requalification and says "a public case whose image no longer builds already ends as `environment_failed`" (line 188). The code does more. `requalify` re-runs the gold patch when the environment digest changes (`_requalified_again`, `:164-197`). It then drops the case with its reason when gold fails (`replay_one.py:124-136`). A case whose image builds but whose gold patch fails in the new environment would now be replayed and graded. Line 190 says public results "do not change", and the success criteria (line 354) require the public set to behave as in 0.25.2. Keep the check, or state the change and the test change. `tests/benchmark/test_public_runner.py:176-237` pins the current behavior.

Reviewer: haiku-xhigh, run 1

### [CONCERN] `public_import.py` breaks when D2 removes the test fields

Description: D2 (line 145) removes `hidden_tests`, `hidden_fixtures`, `superseded_tests`, `excluded_tests` and `grader_commands` from `BenchmarkCase`. `src/squadron/benchmark/public_import.py:379-389` calls `BenchmarkCase.build(...)` with all five. `build()` takes them as required keywords (`benchmark_models.py:146-161`), so public import raises `TypeError`. The consumers list at line 259 omits `public_import.py`. Implementation Notes step 1 (line 456) would therefore leave the public path red, not green. Add it to consumers and state the new `build()` signature.

Reviewer: haiku-xhigh, run 1

### [CONCERN] `python_tree_files.py` is left behind and imports deleted code

Description: `src/squadron/benchmark/python_tree_files.py:16` imports `fairness.HarnessFailure` and `harness_failure`, and `:96` points into `pytest_trace/`. Its only importers are `python_boundary.py:24` and `python_fairness.py:31`, both on the deletion list. After the deletions it is dead code whose import fails, so the pyright criterion (line 349) cannot pass. Add it to the deletion list. Also, line 259 says `grade_matrix` is deleted "if it still reads it", but `diff_pairs.py:18` (kept, used by the slice judge) imports `RowKey` and `row_key_of` from it. Name where those move.

Reviewer: haiku-xhigh, run 1

### [CONCERN] Component Structure and the consumers list omit modules the design changes

Description: These touched modules are not named anywhere in the design:
- `pairwise_report.py`, `pairwise_render.py`, `pairwise_models.py`: the 426 slice report. `bench_report.py:25` and `report_models.py:16` import them. The design never says whether they are deleted or changed.
- `diff_judge_runner.py`: writes `OverSizeCase` (`:130-143`) and counts `harness_absent` (`:57`). It is not listed.
- `slice_case_store.py`, and the envelope in `metrology/models.py:307-315` with the `RECORD_TYPE_*` constants at `:81-83`.
- `benchmark_grade.py`: the `grade` and `report` commands (`:249-251`, `:308`, `:321-324`).
- `replay_one.py`, `replay_outcome.py`, `replay_records.py`, `case_runners.py`, `replay_deps.py` (`RequalifyCache`, `:43`).
- `grade_one.py:122-125` (reference-failed check), `grade_plan.py:95-102`, `grade_runner.py:74-96`, `grade_result.py:94` (`result.passed`).
- `GradeAbsence.REFERENCE_FAILED_GRADE` (`grade_models.py:50`) survives D9's removal of `Exclusion.REFERENCE_FAILED`.
Under the design's "no dead branch" rule these need to be named.

Reviewer: haiku-xhigh, run 1

### [CONCERN] Existing tests that pin removed behavior are not listed, and line 261 says the public fixture test passes unchanged

Description: Kept tests that break under the design:
- `tests/benchmark/test_public_runner.py:35` imports `_requalified`, and `:176-237` test requalification.
- `tests/benchmark/test_replay_one.py:130-143` and `:486-529` (CaseDrop and requalify), and `:459` (a leaked committed run recorded as a harness absence).
- `tests/metrology/test_benchmark_models.py:46`, `:65`, `:89` (`hidden_tests` in build and identity).
- `tests/metrology/test_benchmark_replay_models.py:132-205` (`case_drops`).
- `tests/metrology/test_benchmark_store.py:36`.
- `tests/benchmark/test_grade_one_hidden.py` and `test_grade_one_regression.py`.
- `tests/pipeline/actions/test_commit_fix_revision.py:78` and `:89`, which assert exact `{"committed": False}` outputs. D6's `head` key breaks them.
The public fixture test cannot pass unchanged while requalification is removed (see the public-requalification finding above). Name these tests as changed or deleted.

Also raised in run 2: "`head` on the commit action breaks two existing exact-output tests" (tests/pipeline/actions/test_commit_fix_revision.py:78)
Also raised in run 2: "Existing tests that pin the reversed rules are not named" (tests/benchmark/test_replay_one.py:459)

Reviewer: haiku-xhigh, run 1

### [CONCERN] Cases with no plan, or in non-Python projects, bias the shipped row

Description: Line 471 says a non-Python project's cases "do not bias the ranking." Line 326 and D1 (line 137) keep cases that no plan lists at the fork, which fail registration and show as absent for every writer. Under D8, an absent writer loses to the present shipped code (`diff_pairs.py:155-169`), and two absent writers tie. Shipped is always present, so in each such case shipped wins every pair and each writer loses its pair with shipped. Writers are not reordered among themselves, but the shipped row and every "against shipped" win rate (line 229) are inflated, and the report counts those cases as losses. Report these cases separately, or exclude them from the shipped comparison, and print their count beside the ranking.

Also raised in run 2: "Non-Python cases enter the set, and the claim that they do not bias the ranking is false" (project-documents/user/slices/428-slice.head-to-head-slice-comparison.md:471)

Reviewer: haiku-xhigh, run 1

### [CONCERN] Partial runs: the design drops the architecture's "complete under every config" rule without saying so

Description: Line 227 says "no exclusion removes a case or a result." The architecture (line 177) requires that a run stopped by its cap "reports only cases that completed under every config." The footer shows "pairs pending" (line 232), but the score (line 228) does not say whether a pending pair counts in a contestant's mean. A ranking over a partial run can then compare writers on different case sets. State the partial-run rule, or keep the architecture's rule.

Reviewer: haiku-xhigh, run 1

### [CONCERN] The score rule is silent on INVALID pairs and on what "disagree" means

Description: The row is "the mean over its pairs (win 1, tie or disagreement 0.5, loss 0)". A judge reply with no `WINNER:` line gives `PairOutcome.INVALID` (`replay/judge.py:35-41`, `:51-52`). The existing Bradley-Terry fit excludes INVALID (`replay/bradley_terry.py:96-98`), and the design gives INVALID no value. Line 199 says "a pair whose two orders disagree counts as a tie", but `combine` returns `INCONSISTENT` for an order disagreement (`replay/judge.py:58`) and `TIE` for a win in one order and a tie in the other (`:56-57`). Say which of these make up the noise share, and how INVALID pairs enter the mean, the footer and the pending count.

Also raised in run 2: "Judge replies with no verdict, and what the noise share counts, are undefined" (project-documents/user/slices/428-slice.head-to-head-slice-comparison.md:199)

Reviewer: haiku-xhigh, run 1

### [CONCERN] Grading review and snapshot are recorded but never reported, and the grading review costs model calls

Description: D9 records "the existing edit and suppression counts, snapshot and grading review" for each result and the shipped code. The grading review is an LLM review (`grade_services.py:24` imports `review_tree_diff`; the reference's review floor runs `review_floor_runs` reviews, `grade_prepare.py:120-127`). D11 (lines 229-233) prints suite, lint, type, leak and absences only. It never prints the snapshot, the review, or the edit and suppression counts. The architecture requires edits and inline suppressions to be "counted and reported" (arch line 106), and 20261207 (arch line 77) asks only for suite, lint and type counts. The design therefore pays for a review no report reads and omits counts the architecture requires. Cut the grading review and the snapshot, or print them. This is the largest unreported cost in grading.

Also raised in run 2: "The grading review and snapshot cost model calls that no report shows" (project-documents/user/slices/428-slice.head-to-head-slice-comparison.md:209)

Reviewer: haiku-xhigh, run 1

### [CONCERN] The separate new-tests signal is dropped, and test restoration is not stated

Description: The architecture requires that "the producer's own new tests run as a separate, reported signal" and that edits to existing tests be counted and reported (arch line 106). D9 runs "one run of the tree's whole suite" and does not say whether `grade_checks.restore_tests` (`grade_checks.py:184-193`, which puts the start commit's test files back) still runs. If it runs, the producer's new tests are mixed into one count. If it does not, edited tests count toward `suite_passed`. The slice plan sanctions dropping the start-commit suite rule (`420-slices.model-benchmark.md:267`) but says nothing about the separate new-tests signal. Name which tests the suite runs and report the new-test count separately.

Reviewer: haiku-xhigh, run 1

### [CONCERN] The report has no comparability check

Description: The architecture requires that "a report compares only results that match, and flags the rest" on case-set version, config (effort sent, `tool_use`, `max_output_tokens`), grader identity and prompt identity (arch line 98). The rerun behavior at line 387 ("recorded replays are skipped") can mix replays made under an earlier P6 prompt, environment or squadron version. D11 has no identity check and no flag. Name the fields the head-to-head report compares (`ImplementationReplay.prompt`, `environment`, `squadron_version`, `config.effort_sent`) and what it prints when they differ.

Reviewer: haiku-xhigh, run 1

### [CONCERN] `prune-legacy` cannot be finished after a kill

Description: D3 deletes case-set versions, runs, replays and judgments that point at removed cases. It says nothing about the order of deletion. If `--yes` is killed after the removed cases are deleted, a rerun has no list of removed case ids to match against, because the dependents are found by the cases they point at. Specify the order (dependents first), or the rule a rerun uses (for example, a listed case id that is not stored). This command deletes the user's store records, so the rule must be stated.

Also raised in run 2: "prune-legacy has no deletion order, so a kill partway leaves records nothing can find again" (project-documents/user/slices/428-slice.head-to-head-slice-comparison.md:156)

Reviewer: haiku-xhigh, run 1

### [FAIL] Absent replays are charged to their writer, against "Absent is not zero"

D8 says "an absent replay, whatever the cause, forfeits its own pairs", and a forfeit against a present side is a loss. `forfeit_for` gives the present side the win (`src/squadron/benchmark/diff_pairs.py:155-169`). The architecture says a failure the harness caused (environment did not resolve, grader timed out, leak detected) "drops that case from every config's comparison, so no config is charged or credited" (420-arch line 125). The 20261207 amendment withdraws the over-size exclusion and the leak rule for slice cases, but not this one. Current code follows the architecture: `case_judgeable` drops a case with a harness absence (`diff_pairs.py:80-85`). The design follows slice plan entry 428 ("An absent replay loses its own pairs, as a forfeit does today", `420-slices.model-benchmark.md:257`), which does not split by cause.

Harness-caused absences include `environment_failed`, `review_failed` (which `replay_outcome.py:57-58` says "says nothing about the writer" under 429 D7), and a slice no plan lists, which fails registration and is recorded as a harness absence (`src/squadron/benchmark/slice_runner.py:124-129`). The test lines at 417-418 and the non-Python claim at 326 and 471 all depend on this rule.

The PM must decide: amend the architecture to allow it, or split D8 by cause (forfeit for config causes, drop the case for harness causes) and add a test line for each cause.

Also raised in run 1: "Harness-caused absences are charged to the writer as losses" (project-documents/user/slices/428-slice.head-to-head-slice-comparison.md:197)

Reviewer: haiku-xhigh, run 2

### [CONCERN] The grep success criterion contradicts D2

Line 347 requires that `grep hidden_tests src/` finds nothing. D2 (line 145) keeps the canonical identity hashing `hidden_tests` as an empty list, and the identity code names it in `IDENTITY_FIELDS` (`src/squadron/metrology/benchmark_models.py:72-76`). The literal will stay. Rewrite the criterion to name the reader to remove.

Reviewer: haiku-xhigh, run 2

### [CONCERN] The suite runs on the producer's tree, and the report drops the counts that would show tampering

D9 runs "the tree's whole suite" (start commit plus the producer's diff). Plan entry 428 sanctions dropping the start-commit suite rule (`420-slices.model-benchmark.md:267`), so that departure is intended. But the architecture says edits the producer makes to existing tests or tool config, and inline suppressions, "are counted and reported, never silently honored" (420-arch line 106). D9 records those counts (line 209), and the beside-table in D11 (line 231) prints suite, lint, type, leak and absence, but not edit or suppression counts. A producer that deletes a failing test lowers `suite_failed` with nothing in the report to show why. Print the edit and suppression counts beside the suite counts (they are already recorded), or amend the architecture.

Reviewer: haiku-xhigh, run 2

### [CONCERN] Walkthrough step 5 refuses: no per-replay cap is supplied

Step 5 (design line 385) passes only `--max-cost <USD>`, which is the run cap. `resolve_caps` refuses unless a per-replay cap is set with `--max-cost-per-replay` or the config key `pipeline.max_cost_usd`, and that key has no default (`src/squadron/config/keys.py:217`). The API contract (line 268) omits `--max-cost-per-replay` too, though D5 (line 171) passes the same cap to `sq run`. Add the flag to the API and the walkthrough, or add the config step, and say which the first ranking uses.

Reviewer: haiku-xhigh, run 2

### [CONCERN] Walkthrough steps 6 and 7 refuse on a clean configuration, and the design names no judge or grading reviewer

`benchmark.judge_model` has no default (`src/squadron/config/keys.py:747-755`), and `judge` without `--judge-model` refuses (`diff_judge_plan.py:133`). Step 6 (line 391) passes no alias. The judge must resolve to a model id outside the four writers: sonnet is `claude-sonnet-5-5`, opus `claude-opus-5-5`, fable `claude-fable-5-2` and haiku `claude-haiku-5-5` (`src/squadron/data/models.toml`). The design's own example uses sonnet (line 394). Name the first ranking's judge alias (`opus4` and `sonnet4` resolve to other ids) and add it to step 6.

Step 6's `grade` (line 390) also refuses. D9 keeps the grading review (line 209), and `src/squadron/benchmark/grade_plan.py:145-149` refuses without a reviewer when `benchmark.grading_review_model` is unset. Either the walkthrough sets it, or D9 drops the review (see the cost finding below).

Reviewer: haiku-xhigh, run 2

### [CONCERN] A stopped build writes a partial case set

D1 says a git call that does not answer stops that repo's build, "as today. Cases already written stay." Today `build_slice_cases` still writes the set after a harness stop, with the cases so far (`src/squadron/benchmark/slice_case_build.py:84-97`, `_write_case_set` at `:149-160`). With `--set all` and two repos, a git failure in the second repo leaves `all` v1 holding only the first repo's cases, with a non-zero exit. `benchmark run --set all` then takes it without warning. The design does not say whether a stopped build writes a set. Decide: write nothing on a stop, or write it marked partial and have `run` refuse it. Add a test line.

Reviewer: haiku-xhigh, run 2

### [CONCERN] "Nothing else breaks" before prune-legacy is false for point reads

Line 158 says that until prune runs, a list scan skips the bad record and "nothing else breaks." The list scan does skip (`src/squadron/metrology/store.py:218-226`). Point reads raise: `_load` wraps the validation failure in `MetrologyStoreError` (`benchmark_store.py:280-289`), and `write_case_set` calls `get_case` for every member (`:97`). A build that merges into a set listing a stale 426 case therefore stops with BuildHalted (`slice_case_build.py:149-160`). `benchmark grade` loads cases the same way (`src/squadron/cli/commands/benchmark_grade.py:114`). The walkthrough runs prune first, so the practical risk is small, but the sentence is wrong. Say that such sets fail loudly until pruned, or require prune first.

Reviewer: haiku-xhigh, run 2

### [CONCERN] The consumers list misses kept modules that import deleted ones

"Consumers updated in the same slice" (line 259) omits three kept modules:
- `src/squadron/benchmark/slice_runner.py:28-30`, the kept review-loop runner, imports `qualify_slice_candidate`, `slice_qualification_for`, `parse_source_ref` and `SliceQualifyDeps` from deleted `slice_qualify*` modules.
- `src/squadron/benchmark/python_tree_files.py:16` imports `HarnessFailure` and `harness_failure` from `fairness`. It also defines `grader_commands_for` (`:82`), which D2 (line 148) and D9 depend on to resolve grader commands.
- `src/squadron/benchmark/fix_case_runner.py:26-29` keeps `FixPipelineDriver` but imports `issue_number`, `FixCandidate` and `qualify_candidate` from deleted modules.

D2 says the adapter resolves grader commands, but that method is `FixCaseAdapter.grader_commands` (`src/squadron/benchmark/fairness.py:141`), which is deleted with `fairness`. Name the surviving home for grader-command resolution, and add these three modules to the list.

Reviewer: haiku-xhigh, run 2

### [CONCERN] Deletion decisions are left open, and the slice report chain is not in the deletion list

- `grade_matrix` is "public report only, if it still reads it; else deleted" (line 259). Public modules import `RowKey` and `row_key_of` from it (`src/squadron/benchmark/report_public.py:20`, `public_grade_plan.py:16`), so it stays. Decide it.
- The slice path runs `bench_report` → `pairwise_report` → `GradeMatrix` (`bench_report.py:25`, `pairwise_report.py:25`). D11 replaces the slice report, but `pairwise_report.py`, `pairwise_render.py`, `pair_row.py` and `pairwise_models.py` appear in neither list. `sq benchmark grade` also imports `build_report` from `bench_report` (`benchmark_grade.py:18`), and the design does not say what grade prints after D9.
- Metrology models that D3 leaves dead are not listed: `FixQualification`, `CandidateRejection`, `TestRejection`, `HiddenTestVerdict` and `QualificationOutcome` (`src/squadron/metrology/benchmark_models.py`), and `SliceQualification` and `SliceCandidateRejection` (`src/squadron/metrology/slice_case_models.py:40-70`). The component list shows only `BenchmarkCase` and `OverSizePair`.

"Deletion is real" (line 251), so each needs a decision.

Reviewer: haiku-xhigh, run 2

### [CONCERN] The P6 default reviewer is a recipe, and the review-loop record cannot hold one

D5 (line 173) makes the reviewer P6's `review-model` default. That default is `haiku-line-pass`, a recipe (`src/squadron/data/pipelines/P6.yaml:14`). `review_loop_outcome` sets `reviewer_alias` to the recipe name and reads `reviewer_model` and `effort_sent` from the first review action (lines 81-96). When that action has no model, `_model` logs a WARNING and returns the alias (`:56-63`), so the recipe name lands in `reviewer_model`. Effort comes from one action, though a recipe runs several stages. D11's review-share and effort columns depend on this record. Decide how a recipe reviewer is recorded, or name a single-model reviewer for the benchmark.

Reviewer: haiku-xhigh, run 2

### [CONCERN] judge-check's keypress input has no failure handling

D10 (lines 217-221) defines the keys `y`, `n`, `s` and `q`. It does not say what happens to another key (re-prompt, or skip), to end of input, or to Ctrl-C mid-pair. It also does not say whether `s` records a skip. If it does not, a skipped pair is drawn again on rerun and counts against `--count` (line 217). Test line 427 covers quit only. Add the cases to Test Cases and state each handling.

Reviewer: haiku-xhigh, run 2

### [CONCERN] Recipe reviews from replays can enter the real-work tables

The 20261118 amendment says each recipe review writes a record that 430's report, 431 and 433 read (420-arch line 44). Each P6 replay uses the recipe reviewer (the finding above), so each review round writes one. `build_rows` groups every `RecipeReview` by recipe with no benchmark filter (`real_work.py:119-128`). Replay sandboxes have no git remote (`src/squadron/benchmark/leak_git_package.py:12`), so `project_id` either fails, and the record is skipped (`src/squadron/recipes/recipe_record.py:75-77`), or it comes from a recorded `metrology.project_id` copied into the sandbox. In that case the replay reviews land in the project's real-work table. The design addresses neither. State which holds, and if the second, exclude records whose `run_id` is a replay id.

Reviewer: haiku-xhigh, run 2

### [NOTE] Removed record types load silently; only failing validation warns

Description: `_iter_records` warns only when loading raises (`metrology/store.py:223-227`). `MetrologyRecord` forbids no extra fields (`models.py:275-322`), so a `slice_qualification` envelope loads with its payload `None`, and the list methods skip it without a log line. Stored 426 cases fail the id validator and do warn. The sentence is right for the second kind and wrong for the first.

Reviewer: haiku-xhigh, run 1

### [NOTE] Small cuts for proportionality

Description: Several items can be removed or deferred without losing a required output:
- `judge-check` prints `A.diff`, `B.diff` and `task.md` paths (line 219), while the same paragraph says the PM does not read diffs. Cut the paths and the scratch directory.
- `--repo` on `report` (line 272) and `judge-check` (line 271) has no reader: `report` and `judge-check` read sidecars, not checkouts.
- `head` on the commit action (line 181) duplicates `sha` (`pipeline/actions/commit.py:232-236`). Set `sha` on the no-change path instead.
- The `prune-legacy` cascade (lines 154-155) can be deferred, because the new report reads only the new set.

Reviewer: haiku-xhigh, run 1

### [NOTE] Edge case: no implement commit leaves an empty first-review diff

Description: If the implement step commits nothing, HEAD equals the start, so the first-review sidecar is an empty diff. D6 does not say whether that before-review contestant is absent or present-and-empty. Add a Test Case line and state which.

Reviewer: haiku-xhigh, run 1

### [NOTE] The new `--until` value needs reserved-parameter handling, and 438 is not listed as a dependency

Description: D5 keeps the stop in control params (line 170), but `control_params.py:40-50` lists every reserved key with its flag. Add `RUN_UNTIL` there so `--param` cannot set it. D5 also relies on the 438 pause structure (`CheckpointState.question`, `parent_conflict`), which 438 added and which is complete (`slices/438-slice…`). It is not in the Dependencies list.

Reviewer: haiku-xhigh, run 1

### [NOTE] The build is not purely git, and the store location depends on the repo

Description: Line 47 says the build is "git only", but `record_slice_ranges` needs a target ref, and `metrology_quality.py:63-66` takes it from the cf-backed context (`review/git_utils.py:405-416`). Name the source. Separately, line 74 says the store is one user-level directory, but `resolve_store_dir` reads `metrology.store_dir` from the cwd (`metrology/store.py:74-83`). With several `--repo` paths, that holds only when the key is unset.

Reviewer: haiku-xhigh, run 1

### [NOTE] The first ranking's judge is not named, and resolve_loop_reviewer's home is unspecified

Description: All four writers are Claude models, so the judge must be an alias whose model differs from every writer's. `models.toml` has non-writer aliases (for example `opus4`, `sonnet4`), so this is possible, but the design does not name one for the first ranking, and the judge is the central risk (line 446). Separately, D5 says `resolve_loop_reviewer` and `refuse_changed_reviewer` "take the pipeline name", but they live in `public_runner.py:74` and `:94`. Say where they go, since the slice runner should not import from the public runner.

Reviewer: haiku-xhigh, run 1

### [PASS] D2's identity and stored-record claims hold for public cases

Description: Public cases pass all five test fields as empty (`public_import.py:385-389`), so keeping the empty lists in the identity keeps their ids. `BenchmarkCase` and `BenchmarkRun` forbid no extra fields (`benchmark_models.py:121`, `benchmark_replay_models.py:148`), so stored records carrying removed keys load with those keys ignored, as D7 says (line 188).

Reviewer: haiku-xhigh, run 1

### [PASS] D6's first-review capture point and D1's merge fork rule match the code

Description: The implement step expands to dispatch, review, checkpoint and commit (`pipeline/steps/phase.py:273-312`), so HEAD after its commit holds what the first review read (line 180). A merge landing's fork is `merge-base(M^1, M^2)` (`metrology/slice_range.py:107-116`), and `record_slice_ranges(indices, repo_root, target, store, project_id)` matches the signature at line 70 (`slice_range.py:181-187`). The `--until`, `--run-id`, `--max-cost` and `--pause-hook/--no-pause-hook` flags exist (`cli/commands/run.py`), and `revise-code` is a top-level loop step in `P6.yaml:32-39`.

Reviewer: haiku-xhigh, run 1

### [NOTE] --repo on report and judge-check adds a refusal that nothing needs

The report builds from replays, judgments, checks and grades (line 227), and judge-check shows diffs from sidecars (line 219). Neither reads a checkout, yet both take `--repo` (lines 271-272), and D12 (line 238) would refuse a report whose case's project matches no `--repo`. Cut `--repo` from both, or say what they read from it. D12 also says `grade` and `judge` take `--repo` more than once, which they already do (`src/squadron/cli/commands/benchmark_grade.py:251`, `benchmark_judge.py:220`). Only `run` (`benchmark_run.py:294-297`) and `report` change.

Reviewer: haiku-xhigh, run 2

### [NOTE] State Management omits two changed records

The list names BenchmarkCase, ImplementationReplay, OverSizePair, JudgeCheck and GradeResult. It omits `DiffJudgment` (gains `first_reasons` and `second_reasons`, line 310) and `BenchmarkRun` (loses `case_drops`, line 188).

Reviewer: haiku-xhigh, run 2

### [NOTE] JudgeReason has three fields in D8 and five in the schema

D8 defines `JudgeReason(text, quote_a, quote_b)`. The schema (line 310) adds `quote_a_found` and `quote_b_found`. Pick one definition.

Reviewer: haiku-xhigh, run 2

### [NOTE] Build reason names differ between the per-slice line and the count

Line 282 prints `no_landing` and line 283 prints `no landing`. The enum value is `RangeUnresolvedReason.NO_LANDING = "no_landing"` (`src/squadron/metrology/slice_range_models.py:29`). Use the enum value in both.

Reviewer: haiku-xhigh, run 2

### [NOTE] The example report's pair count does not follow D8's pair rules

With four writers, one sample and the shipped code, D8 gives 6 writer-against-writer pairs, 4 against shipped and 4 before-against-after pairs per case: 14 per case, 210 for 15 cases. The example footer (line 300) shows 150, which matches only if before/after pairs are excluded. Say which pairs the footer counts.

Reviewer: haiku-xhigh, run 2

### [NOTE] Sample edge cases are not covered

Line 245 requires at least two projects when the source has two or more, which cannot hold for `--count 1`. Name that case. Also say what `sample` does when `--set` names an existing set. `write_case_set` writes the next version (`src/squadron/metrology/benchmark_store.py:94-118`), which the walkthrough does not expect.

Reviewer: haiku-xhigh, run 2

### [NOTE] Dependencies frontmatter omits what the design consumes

Interfaces Required uses 403 (`record_slice_ranges`), 177 (`judge_pair`, `combine`, Bradley-Terry) and 425 (`bootstrap_mean_interval`, `compare_pair`) (lines 66-73). None appears in the frontmatter list (lines 7-10). All are complete, so this is bookkeeping.

Reviewer: haiku-xhigh, run 2

### [NOTE] Data Flow and API Contracts repeat the same command lists, and they have drifted

Data Flow restates the commands in API Contracts (lines 266-274). The two already differ: Data Flow's `grade` and `judge` lines (121-122) drop `--max-cost`, and `judge` drops `--judge-model`. Keep one.

Reviewer: haiku-xhigh, run 2

### [PASS] Amendment 20261207 is carried into the decisions

Fix cases are removed as a kind (D4). Slice replays run `P6` through the revise loop and stop before DEVLOG, merge and summary (D5). The shipped code is a ranked contestant (D8). Over-size is per pair (D8). The leak scan is a flag (D7), and re-qualification is removed for every kind (D7). Public cases keep their leak and grading rule (D7). The findings above are about how these are implemented.

Reviewer: haiku-xhigh, run 2

### Run Digest

- Response length: 32464 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 211
- Tokens — prompt / cached / cache write / completion / reasoning: 26744693 / 26022667 / 721792 / 389409 / not computed
- Duration: 1738.9 s
- Cost: $2.67
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
