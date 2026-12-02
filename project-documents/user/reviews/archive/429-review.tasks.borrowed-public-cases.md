---
docType: review
layer: project
reviewType: tasks
slice: borrowed-public-cases
projectRules: [general.md]
project: squadron
verdict: FAIL
verdictSource: derived
sourceDocument: project-documents/user/tasks/429-tasks.borrowed-public-cases.md
aiModel: haiku-xhigh-x2
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20261202
dateUpdated: 20261202
reviewedSha: 341caa00a55a3fa61616ac026eb515b91d51063c
reviewedBlob: 9ded0c356b3bbff7eac999e9d1a957070d7f34c7
reviewedBlobCurrent: false
injected:
  - key: input
    path: "project-documents/user/tasks/429-tasks.borrowed-public-cases.md"
    chars: 52051
    sha256: 7377e8e257504057a8d2c4f80b9768e928379a5b506c5d111da431649e92cb50
    whole: true
  - key: against
    path: "project-documents/user/slices/429-slice.borrowed-public-cases.md"
    chars: 46936
    sha256: 2cfdd522e75d9cc3fee21ad46c0c0bbb010a2386ee0c332e44ae2303a9db9af0
    whole: true
filesRead:
  - "src/squadron/pipeline/commit_plan.py"
  - "src/squadron/pipeline/fix_commit.py"
  - "src/squadron/pipeline/actions/commit.py"
  - "src/squadron/pipeline/steps/commit.py"
  - "src/squadron/pipeline/steps/review.py"
  - "src/squadron/pipeline/actions/review.py"
  - "src/squadron/data/pipelines/review.yaml"
  - "src/squadron/data/pipelines/implement.yaml"
  - "src/squadron/data/pipelines/fix.yaml"
  - "src/squadron/pipeline/steps/fix.py"
  - "tests/pipeline/test_context_forge_need.py"
  - "src/squadron/data/templates/code.yaml"
  - "src/squadron/data/pipelines/judge-cycle.yaml"
  - "src/squadron/cli/commands/commit_run.py"
  - "src/squadron/cli/commands/run_producer_only.py"
  - "src/squadron/cli/commands/commit_run_fix.py"
  - "src/squadron/benchmark/case_runners.py"
  - "src/squadron/benchmark/bench_plan.py"
  - "src/squadron/benchmark/replay_one.py"
  - "src/squadron/metrology/benchmark_models.py"
  - "src/squadron/benchmark/production_deps.py"
  - "src/squadron/benchmark/bench_refusals.py"
  - "src/squadron/benchmark/replay_outcome.py"
  - "src/squadron/metrology/content_sidecars.py"
  - "src/squadron/metrology/grade_models.py"
  - "src/squadron/cli/commands/benchmark_run.py"
  - "src/squadron/metrology/benchmark_store.py"
  - "src/squadron/replay/history_free_sandbox.py"
  - "src/squadron/benchmark/sandbox.py"
  - "src/squadron/benchmark/replay_records.py"
  - "src/squadron/metrology/benchmark_replay_models.py"
  - "src/squadron/replay/outcome.py"
  - "tests/benchmark/test_benchmark_sandbox.py"
  - "src/squadron/pipeline/steps/dispatch.py"
  - "src/squadron/replay/sandbox.py"
  - "src/squadron/benchmark/confinement.py"
  - "src/squadron/benchmark/run_services.py"
  - "src/squadron/benchmark/leak_rule_source.py"
  - "src/squadron/metrology/benchmark_replay_enums.py"
  - "src/squadron/pipeline/executor.py"
  - "src/squadron/review/templates/__init__.py"
  - "src/squadron/review/git_utils.py"
  - "src/squadron/review/persistence.py"
  - "tests/benchmark/slice_pipeline_support.py"
  - "tests/benchmark/slice_qualify_support.py"
  - "pyproject.toml"
searches:
  - "list_files **/{commit_plan,commit_message,fix_commit,steps/commit,actions/commit,steps/review,actions/review,steps/fix,history_free_sandbox,confinement,sandbox,container_sandbox,bench_runner,bench_plan,bench_refusals,case_runners,replay_one,replay_records,replay_outcome,replay_review_loop,production_deps,slice\u2026 in /Users/manta/source/repos/manta/squadron"
  - "list_files **/{fix,implement,review,fix-reviewed}.yaml in /Users/manta/source/repos/manta/squadron"
  - "list_files **/{test_context_forge_need,test_fix_step,test_known_keys,test_guarded_commit,test_fix_pipeline,test_builtin_pipelines,test_config_keys,test_replay_outcome,test_bench_plan_ids,test_bench_runner_run,test_bench_refusals,test_mixed_kinds,test_replay_one,test_fix_case_runner,slice_runner_support,test_be\u2026 in /Users/manta/source/repos/manta/squadron"
  - "list_files **/{PIPELINES.md,benchmark.md,DEVLOG*,420-slices.model-benchmark.md,pyproject.toml} in /Users/manta/source/repos/manta/squadron"
  - "grep def needs_context_forge in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline"
  - "grep REVIEWS_DIR\\s*=|def resolve_rules_dir|def guide_rules_dir|class StepTarget|def reviewed_sha|def resolve_reviewed_sha|def save_review_result in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep cf_client|ContextForge|context_forge|cf\\. in /Users/manta/source/repos/manta/squadron/src/squadron/review/save_target.py"
  - "grep ^(name|description|params|steps|template|inputs|  - name|  -|diff) in /Users/manta/source/repos/manta/squadron/src/squadron/data/pipelines/fix.yaml"
  - "grep RUN_START_HEAD in /Users/manta/source/repos/manta/squadron/src"
  - "grep review|code|slice|def test_|assert in /Users/manta/source/repos/manta/squadron/tests/pipeline/test_context_forge_need.py"
  - "grep diff|required|optional in /Users/manta/source/repos/manta/squadron/src/squadron/review/templates"
  - "list_files src/squadron/review/templates/**/*code* in /Users/manta/source/repos/manta/squadron"
  - "list_files src/squadron/review/templates/* in /Users/manta/source/repos/manta/squadron"
  - "grep class BuiltinReviewTemplate|CODE\\s*=|diff in /Users/manta/source/repos/manta/squadron/src/squadron/review"
  - "grep class BuiltinReviewTemplate|CODE\\s*=\\s*\"code\"|name: code|template_dir|\\.yaml|\\.md\" in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep review:|review: \\{ in /Users/manta/source/repos/manta/squadron/src/squadron/data/pipelines"
  - "grep def test_|RUN_START_HEAD|slice in /Users/manta/source/repos/manta/squadron/tests/pipeline/test_fix_step.py"
  - "grep def test_known_keys|known_keys|_ALLOWED|def test_ in /Users/manta/source/repos/manta/squadron/tests/pipeline/steps/test_fix_step.py"
  - "grep \\b_commit\\b|--subject|--message|def _commit|commit_plan|fix_commit in /Users/manta/source/repos/manta/squadron/src/squadron/cli"
  - "grep CaseKind\\.|class CaseKind|PUBLIC|SLICE\\b|FIX\\b in /Users/manta/source/repos/manta/squadron/src/squadron/metrology/benchmark_models.py"
  - "grep CaseKind\\b in /Users/manta/source/repos/manta/squadron/src"
  - "grep SIBLING_SUFFIXES|_SIBLING_SUFFIXES|def sweep_benchmark_orphans|def sweep|swept|\\.lock|def lock|LOCK_SUFFIX|class BenchmarkSandbox|def start_sha|def _confine_producer|def producer_env|def identity|def keep|def __exit__|def __enter__|def checkout_branch in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep def checked|def run_command|SANDBOX_COMMAND_TIMEOUT_SECONDS|PRODUCER_BRANCH|def start_sha|start_sha|class HistoryFreeSandbox|class SandboxError|def __init__ in /Users/manta/source/repos/manta/squadron/src/squadron/replay/history_free_sandbox.py"
  - "grep def _confine_producer|confinement_settings|def confine_producer|def under_confinement|readable|entry_points in /Users/manta/source/repos/manta/squadron/src/squadron/benchmark"
  - "grep class ProducerOutcome|_ABSENCE\\b|class GradeAbsence|GRADE_ABSENCE_CLASS|class SidecarKind|PUBLIC|class SliceCaseRecordStore|class FixQualification|class CaseDrop|class ImplementationReplay|class ReplayFields|class ProducerClassification|class MetrologyRecord|class QualificationOutcome|def implementa\u2026 in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep def checkout_branch|def producer_env|class FakeSandbox|class SandboxDouble|class .*Sandbox.*: in /Users/manta/source/repos/manta/squadron/tests"
  - "grep def check_plan|def _check_case|def check_|issue_number|raise BenchmarkRefusal|kinds in /Users/manta/source/repos/manta/squadron/src/squadron/benchmark/bench_refusals.py"
  - "grep ReplayFunction|def run_benchmark|_replay_function_factory|def _make_plan|build_plan\\(|arms|runners\\(|RunServices|class RunServices|check_plan\\(|sweep in /Users/manta/source/repos/manta/squadron/src"
  - "grep def |register_case_runner|slice_runner|fix_runner|FixCaseRunner|SliceCaseRunner in /Users/manta/source/repos/manta/squadron/src/squadron/benchmark/production_deps.py"
  - "grep def _usage|def spent_usd|def classify_producer_run|prior_round_results|action_results|last_round|class ProducerClassification|def _result|producer_failed|PRODUCER_FAILED|cost_cap|COST_CAP|def awaits_human in /Users/manta/source/repos/manta/squadron/src/squadron/benchmark/replay_outcome.py"
  - "grep prior_round_results|class StepState|class RunState|action_results|class ActionResult\\b in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline"
  - "grep ^ in /Users/manta/source/repos/manta/squadron/src/squadron/metrology"
  - "grep ^ in /Users/manta/source/repos/manta/squadron/src/squadron/benchmark"
  - "grep ^ in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep benchmark_replay|fix_qualification|slice_qualification|implementation_grade|implementation_replay|record_type|model_validator|sidecar|Optional|: .* \\| None = None in /Users/manta/source/repos/manta/squadron/src/squadron/metrology/models.py"
  - "grep typer\\.Option\\(|\"--[a-z-]+\" in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/benchmark_grade.py"
  - "grep def row_key_of|def compare_pair|def pair_seed|too few cases|def write_case_set|def normalize_remote_url|def loop_reviewer|--keep|--retry-harness|--max-cost-per-replay|--only-cases|\\\"--case\\\"|\\\"--sample\\\"|--diff|def delete_harness_replays in /Users/manta/source/repos/manta/squadron/src"
  - "grep addopts|markers|real_history|live|\\[tool\\.pyright\\]|include|exclude|pythonpath|testpaths in /Users/manta/source/repos/manta/squadron/pyproject.toml"
  - "grep BENCHMARK_[A-Z_]*(TIMEOUT|PULL|SUITE|INSTALL)[A-Z_]*\\s*=|install_timeout|suite_timeout|public_pull|BENCHMARK_PLANNED_SAMPLES_KEY\\s*= in /Users/manta/source/repos/manta/squadron/src/squadron/config/keys.py"
  - "grep LEAK_RULES_VERSION\\s*=|def names_repository|def own_package_hits|def build_leak_rules|class LeakRules|class LeakRuleSource|def rules_for|class RunServices|def kept_sandboxes|def unpriced_aliases|def runners|def check_public|dataset_path in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep def select_producer_step|def producer_only_definition|def config_without_keys|class ProducerOnlySelection|def is_producer in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline"
  - "list_files tests/{pipeline/actions,pipeline/steps,metrology,cli,benchmark}/test_{commit*,replay_show*,benchmark_replay_show*,benchmark_public*,benchmark_slash*,report*,config*}.py in /Users/manta/source/repos/manta/squadron"
  - "grep CommitSubject\\.|case CommitSubject|match .*subject|assert_never in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/commit_message.py"
  - "grep COMMIT|commit_each_iteration|CommitSubject|subject_for_template|commit_subject in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/steps/loop.py"
  - "grep sweep_benchmark_orphans|sweep_orphans|sweep= in /Users/manta/source/repos/manta/squadron/tests"
  - "grep def resolve_rules_dir|_cf|cf_|ContextForge|get_project in /Users/manta/source/repos/manta/squadron/src/squadron/review/rules.py"
  - "grep class EnvironmentIdentity|lockfile_path|lockfile_sha256|interpreter_version|installer_version|platform in /Users/manta/source/repos/manta/squadron/src/squadron/metrology/benchmark_environment.py"
  - "grep class ProcessRunner|class SubprocessRunner|class ProcessResult|class ProcessTimedOutError|class ProcessNotFoundError|def run\\(|timeout:  in /Users/manta/source/repos/manta/squadron/src/squadron/core/process_runner.py"
  - "grep add_typer|benchmark_slice|benchmark_fix|public|group in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/benchmark.py"
  - "grep known_keys in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline"
  - "list_files {src/squadron/benchmark/{public_harness,public_import,container_sandbox,testbed_relay,public_runner,public_runner_wiring,public_grade,report_public,replay_review_loop}.py,src/squadron/metrology/{public_case_models,public_case_store}.py,src/squadron/cli/commands/benchmark_public_cases.py,src/squadron\u2026 in /Users/manta/source/repos/manta/squadron"
  - "grep fix|review|PIPELINES|\\| ` in /Users/manta/source/repos/manta/squadron/docs/PIPELINES.md"
  - "list_files src/squadron/**/*public*.py in /Users/manta/source/repos/manta/squadron"
  - "list_files src/squadron/**/{testbed,container_sandbox,replay_review_loop,fix_revision}*.py in /Users/manta/source/repos/manta/squadron"
  - "list_files tests/**/*{public,testbed,container_sandbox}* in /Users/manta/source/repos/manta/squadron"
  - "grep def prompt_identity|def action_metadata|def effort_sent_value|PROMPT_IDENTITY|prompt_sha|PROMPT_KEY|prompt_identity|PromptIdentity\\( in /Users/manta/source/repos/manta/squadron/src"
  - "grep PROMPT_METADATA_KEY|def prompt_identity|def stamp_prompt|prompt_identity|PromptIdentity in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/actions"
  - "grep PROMPT_METADATA_KEY|\\\"prompt\\\"|'prompt'|identity\\(\\)|stamp\\( in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep \\\"review\\\"|REVIEW|review_dict|\\\"slice\\\"|SLICE_PARAM|def expand in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/steps/phase.py"
  - "grep slice|params|review: in /Users/manta/source/repos/manta/squadron/src/squadron/data/pipelines/findings-addressed-cycle.yaml"
  - "grep slice|params:|review: in /Users/manta/source/repos/manta/squadron/src/squadron/data/pipelines/compose-gate-example.yaml"
  - "grep class SliceCaseRunner|class .*CaseRunner|def register_slice_runner in /Users/manta/source/repos/manta/squadron/src/squadron/benchmark"
  - "grep RECORD_TYPE_FIX_QUALIFICATION|RECORD_TYPE_SLICE_QUALIFICATION|record_type ==|_check_record|model_validator|def _exactly|RECORD_TYPE_ in /Users/manta/source/repos/manta/squadron/src/squadron/metrology/models.py"
  - "grep io-dir|producer-only|\"--run-id\" in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/run.py"
  - "grep ProducerOutcome\\.[A-Z_]+\\s*:|dict\\[ProducerOutcome|ProducerOutcome\\]|for .* in ProducerOutcome|list\\(ProducerOutcome\\)|GradeAbsence\\)|in GradeAbsence|dict\\[GradeAbsence in /Users/manta/source/repos/manta/squadron"
  - "grep prior_round|sweep_benchmark_orphans\\(|SubprocessRunner\\(\\), root in /Users/manta/source/repos/manta/squadron/tests"
  - "grep [Bb]uilt-in|built-in pipeline|\\| *`?fix`? *\\||\\| *`?implement`? *\\| in /Users/manta/source/repos/manta/squadron/docs/PIPELINES.md"
  - "list_files src/squadron/{benchmark,metrology,pipeline,replay,cli/commands,config}/**/*.py in /Users/manta/source/repos/manta/squadron"
  - "list_files data/**/*.{yaml,py} in /Users/manta/source/repos/manta/squadron"
  - "grep real_history|addopts|testpaths|\\[tool.pyright\\]|include|exclude in /Users/manta/source/repos/manta/squadron/pyproject.toml"
  - "list_files **/pipelines/{fix,implement,review}.yaml in /Users/manta/source/repos/manta/squadron"
  - "list_files src/squadron/benchmark/*.py in /Users/manta/source/repos/manta/squadron"
  - "list_files src/squadron/pipeline/{commit_plan,commit_message,fix_commit,loop_commit}.py in /Users/manta/source/repos/manta/squadron"
  - "list_files src/squadron/pipeline/{steps,actions}/{commit,fix,review}.py in /Users/manta/source/repos/manta/squadron"
  - "list_files src/squadron/replay/history_free_sandbox.py in /Users/manta/source/repos/manta/squadron"
  - "grep ^ in /Users/manta/source/repos/manta/squadron/src/squadron/benchmark/production_deps.py"
  - "grep ^ in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/benchmark_grade.py"
  - "grep ^ in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/actions/review.py"
  - "grep ^ in /Users/manta/source/repos/manta/squadron/src/squadron/metrology/benchmark_store.py"
  - "grep ^ in /Users/manta/source/repos/manta/squadron/src/squadron/metrology/grade_store.py"
  - "grep class CaseKind|PUBLIC|class CaseKind\\(|FIX = |SLICE =  in /Users/manta/source/repos/manta/squadron/src/squadron/metrology/benchmark_models.py"
  - "grep RUN_START_HEAD|normalize_diff_spec|def _inputs|def _resolve_inputs|diff_spec|\"diff\"|DIFF_PARAM|missing-input|missing input in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep needs_context_forge in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep RUN_START_HEAD in /Users/manta/source/repos/manta/squadron/src"
  - "list_files tests/{pipeline/test_context_forge_need.py,pipeline/steps/test_fix_step.py,pipeline/test_known_keys.py,pipeline/test_guarded_commit.py,pipeline/test_fix_pipeline.py,pipeline/test_builtin_pipelines.py,pipeline/test_mixed_kinds.py,benchmark/test_mixed_kinds.py,benchmark/test_bench_refusals.py,benchmar\u2026 in /Users/manta/source/repos/manta/squadron"
  - "grep ^\\s*(async )?def test_|^class |^def  in /Users/manta/source/repos/manta/squadron/tests/pipeline/test_context_forge_need.py"
  - "grep review in /Users/manta/source/repos/manta/squadron/tests/pipeline/test_context_forge_need.py"
  - "grep def test_known_keys|_KNOWN|known_keys|FIX\\b in /Users/manta/source/repos/manta/squadron/tests/pipeline/steps/test_fix_step.py"
  - "grep CommitSubject|commit_subject|SUBJECT|fix|FIX in /Users/manta/source/repos/manta/squadron/tests"
  - "grep CommitSubject|\\.FIX\\b|\"fix\" in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/commit_message.py"
  - "grep subject|CommitSubject|choices|--subject in /Users/manta/source/repos/manta/squadron/src/squadron/cli"
  - "grep ^(class |def )(ReplaySandbox|CaseKindRunner|Requalification|BenchmarkSandbox|SandboxError|replay_one|_diff_ref|_leak_result|build_plan|replay_record_id|PlannedReplay|check_plan|ReplayFunction|run_benchmark|RunServices|_usage|classify_producer_run|ProducerClassification|_result|_finish|environment_fa\u2026 in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep def |SANDBOX_COMMAND_TIMEOUT|timeout|start_sha|self\\.start|_start_sha|head in /Users/manta/source/repos/manta/squadron/src/squadron/replay/history_free_sandbox.py"
  - "grep ^(class |def |[A-Z_]+\\s*(:[^=]+)?=)|    def |_confine_producer|SIBLING_SUFFIXES|ReplaySandbox|start_sha in /Users/manta/source/repos/manta/squadron/src/squadron/benchmark/sandbox.py"
  - "grep _SIBLING_SUFFIXES|SIBLING_SUFFIXES|sweep|_swept|def  in /Users/manta/source/repos/manta/squadron/src/squadron/benchmark/bench_runner.py"
  - "grep ^(class |def )|^[A-Z_]+ *=|ReplayFunction|arms|PlannedReplay in /Users/manta/source/repos/manta/squadron/src/squadron/benchmark/bench_plan.py"
  - "grep ReplayFunction|def run_benchmark|def _make_plan|_replay_function_factory|build_plan\\(|replay_one\\( in /Users/manta/source/repos/manta/squadron/src"
  - "grep ^(class |def )|^[A-Z_]+ *(:[^=]+)?=|confinement_settings|unix|socket|deny|Docker|docker|readable|entry_points in /Users/manta/source/repos/manta/squadron/src/squadron/benchmark/confinement.py"
  - "grep confinement_settings|under_confinement|allowUnixSockets|sandbox|denyRead|allowRead|allowWrite|denyWrite in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep class (ProducerOutcome|AbsenceClass|GradeAbsence)\\b|GRADE_ABSENCE_CLASS|^[A-Z_]+ *(:[^=]+)?= *\\{|class CaseDrop|reason:|class ImplementationReplay|class SidecarKind|PUBLIC|SLICE_ROWS|_ROWS|suffix|class MetrologyRecord|slice_qualification|slice_grade|slice_case|record_type|def build|hidden_tests|hidd\u2026 in /Users/manta/source/repos/manta/squadron/src/squadron/metrology"
  - "grep list\\(CaseKind\\)|len\\(CaseKind|list\\(CommitSubject\\)|list\\(ProducerOutcome\\)|list\\(GradeAbsence\\)|GRADE_ABSENCE_CLASS|list\\(SidecarKind\\)|SIDECAR_SUFFIXES|RECORD_TYPE_|LEAK_RULES_VERSION|== 2[0-9]*\\b.*LEAK|len\\(.*KEYS|list\\(SidecarKind|ProducerOutcome\\)|_ABSENCE\\b|CASE_KIND|case_runner_for|register_\u2026 in /Users/manta/source/repos/manta/squadron/tests"
  - "grep LEAK_RULES_VERSION|benchmark\\.(install|suite|pull)|install_timeout_s|suite_timeout_s in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep ^class \\w+|def requalify\\(|def run\\(\\s*$|def run\\(self, case|def classify\\(|def producer_env\\(|def checkout_branch\\( in /Users/manta/source/repos/manta/squadron/tests"
  - "grep ^class \\w*(Sandbox|Runner|Fake|Double|Services|Deps)\\w*|def checkout_branch\\(|def producer_env\\(|def requalify\\(|def arms|def run\\(\\s*$ in /Users/manta/source/repos/manta/squadron/tests/benchmark"
  - "grep replay_one\\(|build_plan\\(|ReplayFunction|replay_record_id\\(|PlannedReplay\\(|environment_failed_record\\(|build_record\\(|ReplayFields\\(|classify_producer_run\\( in /Users/manta/source/repos/manta/squadron/tests"
  - "grep prior_round|cost_usd|turns|spent_usd|_usage in /Users/manta/source/repos/manta/squadron/tests/benchmark/test_replay_outcome.py"
  - "grep register_case_runner|_make_plan|benchmark_run|class _Runner|class FakeRunner|arms|CaseKindRunner in /Users/manta/source/repos/manta/squadron/tests"
  - "grep def test_|mine|other|class |def _runner in /Users/manta/source/repos/manta/squadron/tests/benchmark/test_slice_requalify.py"
  - "grep --samples|--keep|--case|--sample\\b|--retry-harness|--review-model|--review-cost|--max-cost|--producer-only|--io-dir|--max-cost-per-replay|\"--model\"|\"-m\"|--set|--json|def |typer.Option\\(\\s*$|\"-- in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/benchmark_grade.py"
  - "grep \"--[a-z-]+\" in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/benchmark_run.py"
  - "grep def check_plan|def \\w+|^[A-Z_]+ *=|kind|CaseKind in /Users/manta/source/repos/manta/squadron/src/squadron/benchmark/bench_refusals.py"
  - "grep def \\w+|^class \\w+|dataset|GIT_OR_HOST|OWN_PACKAGE|names_repository|own_package_hits|pip|uv run|fetch|curl|wget|reference_sha in /Users/manta/source/repos/manta/squadron/src/squadron/benchmark"
  - "grep ^class SliceCaseRecordStore|^class FixQualification|^class SliceQualification|^def normalize_remote_url|^def implementation_grade_id|^def select_producer_step|^REVIEWS_DIR|^class SidecarKind|^    [A-Z_]+ = \"[a-z_]+\"$|^def write_case_set|^def normalize_|^def _?fix_qualification_id|^def fix_qualificat\u2026 in /Users/manta/source/repos/manta/squadron/src"
  - "grep ^REVIEWS_DIR|^ARCHIVE_SUBDIR|^PIPELINE_DIR|^REVIEW.*DIR in /Users/manta/source/repos/manta/squadron/src/squadron/review/persistence.py"
  - "grep def select_producer_step|def write_case_set|class SliceCaseRecordStore|def row_key_of|def compare_pair|def pair_seed|too few cases|no resolved case|def make_grade_command|def _grade\\b|def bootstrap|RECORD_TYPE_IMPLEMENTATION_GRADE =|class ImplementationReplay|def render_text|def render_json in /Users/manta/source/repos/manta/squadron/src"
  - "grep too few cases|no resolved|row_key_of|compare_pair|pair_seed|select_producer_step|write_case_set in /Users/manta/source/repos/manta/squadron/tests"
  - "grep review in /Users/manta/source/repos/manta/squadron/src/squadron/data/pipelines"
  - "grep slice|SLICE_PARAM|\"review\"|review_dict|ReviewStepType|def expand|def _review in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/steps/phase.py"
  - "grep InputSpec\\(|required|Input\\(|name=\"diff\"|\"diff\"|class ReviewTemplate|required_inputs|optional_inputs|inputs in /Users/manta/source/repos/manta/squadron/src/squadron/review/templates"
  - "grep ^\\s*-?\\s*name:\\s*(diff|files|input|against)\\b|optional:|required: in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "list_files **/{code,arch}*.{yaml,yml,md,toml} in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep inputs:|required:|optional:|name:\\s*\\w+|^\\s*- name|description: in /Users/manta/source/repos/manta/squadron/src/squadron/data/templates/code.yaml"
  - "grep inputs:|required:|optional:|name:\\s*\\w+ in /Users/manta/source/repos/manta/squadron/src/squadron/data/templates/arch.yaml"
  - "grep def review_artifact_stems|def _stem|def artifact_stem|slice_info is None|info is None|if info is None|slice_info\\b.*None|cf_client|get_project|resolve_slice_info\\( in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep save_review_result|NOT_PERSISTABLE|persistable|_save_target|target=|SaveTarget|def _persist|def _save|feedback|review_file|REVIEWS_DIR|slice_info is None|slice_info= in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/actions/review.py"
  - "grep \"--io-dir\"|\"--producer-only\"|\"--run-id\"|\"-p\"|\"--param\" in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/run.py"
  - "list_files {docs/PIPELINES.md,commands/sq/benchmark.md,project-documents/user/architecture/420-slices.model-benchmark.md,project-documents/user/slices/429-slice.borrowed-public-cases.md,src/squadron/cli/commands/benchmark.py,src/squadron/cli/commands/benchmark_replay_show.py,src/squadron/cli/commands/benchmark\u2026 in /Users/manta/source/repos/manta/squadron"
  - "grep fix|FIX|review|StepTypeName|known_keys in /Users/manta/source/repos/manta/squadron/tests/pipeline/test_known_keys.py"
  - "grep def test_|benchmark\\.md|options|subcommand|== \\{|len\\(|sorted\\(|assert .* in  in /Users/manta/source/repos/manta/squadron/tests/cli/test_benchmark_slash_command.py"
  - "grep def test_|_KEYS|len\\(|== \\{|public|install_timeout|suite_timeout|DEFAULT|default in /Users/manta/source/repos/manta/squadron/tests/benchmark/test_config_keys.py"
  - "grep 429|420|slices in /Users/manta/source/repos/manta/squadron/project-documents/user/architecture/420-slices.model-benchmark.md"
  - "grep \\(429\\)|borrowed|public-cases|Borrowed|\\[ \\] \\*\\*\\(4 in /Users/manta/source/repos/manta/squadron/project-documents/user/architecture/420-slices.model-benchmark.md"
  - "grep ^#{1,4} |^\\s*\\d+\\. \\[[ x]\\] in /Users/manta/source/repos/manta/squadron/project-documents/user/architecture/420-slices.model-benchmark.md"
  - "grep class EnvironmentIdentity|lockfile_path|lockfile_sha256|interpreter_version|installer_version|platform|identity_digest in /Users/manta/source/repos/manta/squadron/src/squadron/metrology/benchmark_environment.py"
  - "grep class ReplayOneDeps|requalify_cache|keep:|sandbox_factory|leak_rules_for|runners:|git_timeout_s in /Users/manta/source/repos/manta/squadron/src/squadron/benchmark/replay_deps.py"
  - "grep start_sha|replay_one\\(|sandbox_factory|ReplaySandbox|class .*Sandbox in /Users/manta/source/repos/manta/squadron/tests/benchmark/slice_pipeline_support.py"
  - "grep \"--diff\"|typer.Option\\(|def \\w+\\( in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/benchmark_replay_show.py"
  - "grep sandbox_factory=|sandbox_factory:|lambda case: .*Sandbox|def _sandbox|FakeSandbox\\(|SandboxDouble\\( in /Users/manta/source/repos/manta/squadron/tests"
  - "list_files data/** in /Users/manta/source/repos/manta/squadron"
  - "grep ^def make_run_command|^def make_\\w+_command|add_typer|CommitStepType|from squadron.pipeline.steps.commit in /Users/manta/source/repos/manta/squadron"
  - "grep StepTypeName\\.COMMIT|get_step_type|\\.expand\\(|validate\\(|\"commit\"|steps import|def test_\\w+ in /Users/manta/source/repos/manta/squadron/tests/pipeline/test_guarded_commit.py"
  - "grep reference_sha|start_sha|_SHA_|40|field_validator|pattern=|\\[0-9a-f\\] in /Users/manta/source/repos/manta/squadron/src/squadron/metrology/benchmark_models.py"
  - "grep recipe in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/actions/review.py"
  - "grep def _classify_recipe|def _alias_model|allowed_tools == \\[\\]|slice|refus|raise|return None in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/actions/review.py"
  - "grep (for \\w+ in|list\\(|set\\(|len\\(|sorted\\()\\s*(CommitSubject|CaseKind|ProducerOutcome|GradeAbsence|SidecarKind|StepTypeName|ActionType)\\b|\\b(CommitSubject|CaseKind|ProducerOutcome)\\.__members__|parametrize\\(.*(CommitSubject|CaseKind|ProducerOutcome)\\) in /Users/manta/source/repos/manta/squadron/tests"
turns: 218
promptTokens: 23498243
cachedTokens: 22781247
cacheWriteTokens: 716788
completionTokens: 399590
durationSeconds: 1706.9
costUsd: 2.502124
runId: run-20261202-p5-3882eda4
squadronVersion: 0.24.49
findings:
  - id: F001
    severity: fail
    category: sequencing
    summary: "Task 4 gate depends on values that Tasks 12 and 14 create later"
    location: "project-documents/user/tasks/429-tasks.borrowed-public-cases.md:97"
  - id: F002
    severity: concern
    category: spec-accuracy
    summary: "`checked` discards the stdout that `identity` needs"
    location: "src/squadron/replay/history_free_sandbox.py:125"
  - id: F003
    severity: concern
    category: spec-accuracy
    summary: "The `commit_subject` form is refused by the loader"
    location: "src/squadron/pipeline/steps/commit.py:18"
  - id: F004
    severity: concern
    category: spec-accuracy
    summary: "No source exists for the review call's prompt identity"
    location: "src/squadron/pipeline/actions/review.py:873"
  - id: F005
    severity: concern
    category: scope
    summary: "Container listing in the sweep reaches containers in other roots"
    location: "tests/benchmark/test_benchmark_sandbox.py:173"
  - id: F006
    severity: concern
    category: error-handling
    summary: "Every sweep on a host without Docker logs a WARNING"
    location: "src/squadron/benchmark/sandbox.py:53"
  - id: F007
    severity: concern
    category: design-update
    summary: "Task 1's gap list is incomplete, and the changed-files table omits files"
    location: "project-documents/user/slices/429-slice.borrowed-public-cases.md:107"
  - id: F008
    severity: concern
    category: scope
    summary: "Public row fields have no accessor outside `public_harness.py`"
    location: "project-documents/user/tasks/429-tasks.borrowed-public-cases.md:248"
  - id: F009
    severity: concern
    category: spec-accuracy
    summary: "Task 2 specifies `public_row` before any real row exists"
    location: "project-documents/user/tasks/429-tasks.borrowed-public-cases.md:78"
  - id: F010
    severity: concern
    category: test-coverage
    summary: "Several I/O failure paths have no WARNING or ERROR assertion, and the missing-docker path has no test"
    location: "project-documents/user/tasks/429-tasks.borrowed-public-cases.md:213"
  - id: F011
    severity: concern
    category: correctness
    summary: "Relay does not specify how argv is quoted"
    location: "project-documents/user/tasks/429-tasks.borrowed-public-cases.md:86"
  - id: F012
    severity: concern
    category: test-coverage
    summary: "No test shows a timed-out command is gone from the container"
    location: "project-documents/user/tasks/429-tasks.borrowed-public-cases.md:87"
  - id: F013
    severity: concern
    category: test-coverage
    summary: "The report's edited-test-file count has no test"
    location: "project-documents/user/tasks/429-tasks.borrowed-public-cases.md:375"
  - id: F014
    severity: concern
    category: error-handling
    summary: "`grade` has no Docker or uv preflight, so a stopped daemon writes absent grades"
    location: "project-documents/user/tasks/429-tasks.borrowed-public-cases.md:341"
  - id: F015
    severity: concern
    category: correctness
    summary: "Kept public sandboxes are never listed"
    location: "src/squadron/benchmark/production_deps.py:101"
  - id: F016
    severity: concern
    category: proportionality
    summary: "Task 21 is too large"
    location: "project-documents/user/tasks/429-tasks.borrowed-public-cases.md:280"
  - id: F017
    severity: concern
    category: proportionality
    summary: "Task 23 is too large"
    location: "project-documents/user/tasks/429-tasks.borrowed-public-cases.md:304"
  - id: F018
    severity: concern
    category: proportionality
    summary: "Task 15 is too large for one task"
    location: "project-documents/user/tasks/429-tasks.borrowed-public-cases.md:202"
  - id: F019
    severity: concern
    category: proportionality
    summary: "Task 26 is too large"
    location: "project-documents/user/tasks/429-tasks.borrowed-public-cases.md:341"
  - id: F020
    severity: concern
    category: sequencing
    summary: "Task 32 splits files after the gates"
    location: "project-documents/user/tasks/429-tasks.borrowed-public-cases.md:407"
  - id: F021
    severity: concern
    category: sequencing
    summary: "The gate blocks work that does not depend on the relay"
    location: "project-documents/user/tasks/429-tasks.borrowed-public-cases.md:96"
  - id: F022
    severity: concern
    category: proportionality
    summary: "The Context Summary restates the design, so there are two copies to drift"
    location: "project-documents/user/tasks/429-tasks.borrowed-public-cases.md:35"
  - id: F023
    severity: fail
    category: code-conflict
    summary: "Enter checks out `benchmark-replay`, then the runner's `checkout_branch` tries to create it again"
    location: "src/squadron/benchmark/case_runners.py:208"
  - id: F024
    severity: concern
    category: test-coverage
    summary: "The staging check as named cannot detect a content difference"
    location: "project-documents/user/tasks/429-tasks.borrowed-public-cases.md:207"
  - id: F025
    severity: concern
    category: test-coverage
    summary: "The confinement gate does not test the Docker-socket requirement"
    location: "project-documents/user/tasks/429-tasks.borrowed-public-cases.md:99"
  - id: F026
    severity: concern
    category: underspecified
    summary: "Task 4 passes the wrapper interpreter as a plain readable path, not through `toolchain_paths`"
    location: "src/squadron/benchmark/confinement.py:44"
  - id: F027
    severity: concern
    category: sequencing
    summary: "Task 23 commits the public runner before its leak rules exist"
    location: "project-documents/user/tasks/429-tasks.borrowed-public-cases.md:315"
  - id: F028
    severity: concern
    category: underspecified
    summary: "The relay's disconnect detection is not specified"
    location: "project-documents/user/tasks/429-tasks.borrowed-public-cases.md:87"
  - id: F029
    severity: concern
    category: docs-consistency
    summary: "The Context Summary says no harness output is stored, which contradicts Task 12 and the design"
    location: "project-documents/user/tasks/429-tasks.borrowed-public-cases.md:57"
  - id: F030
    severity: concern
    category: wiring
    summary: "The export script's path is wrong, and the pyright exclusion has no effect at that path"
    location: "pyproject.toml:111"
  - id: F031
    severity: concern
    category: environment
    summary: "Relay tests in `tmp_path` can exceed the macOS socket path limit"
    location: "project-documents/user/tasks/429-tasks.borrowed-public-cases.md:90"
  - id: F032
    severity: concern
    category: underspecified
    summary: "The tracked-instruction-file rejection has no reason of its own"
    location: "project-documents/user/tasks/429-tasks.borrowed-public-cases.md:258"
  - id: F033
    severity: concern
    category: error-handling
    summary: "A transient failure permanently rejects a candidate"
    location: "project-documents/user/tasks/429-tasks.borrowed-public-cases.md:256"
  - id: F034
    severity: concern
    category: wiring
    summary: "Task 24 needs a row and qualification reader that is never injected"
    location: "src/squadron/benchmark/leak_rule_source.py:77"
  - id: F035
    severity: note
    category: spec-accuracy
    summary: "Task 9's walkthrough omits the absolute-path requirement for `--io-dir`"
    location: "src/squadron/cli/commands/run.py:155"
  - id: F036
    severity: note
    category: commit-hygiene
    summary: "Fixes made in Task 9 would land in the Task 10 commit"
    location: "project-documents/user/tasks/429-tasks.borrowed-public-cases.md:147"
  - id: F037
    severity: note
    category: correctness
    summary: "`--literal-pathspecs` is not named for the revision commit"
    location: "project-documents/user/tasks/429-tasks.borrowed-public-cases.md:110"
  - id: F038
    severity: note
    category: spec-accuracy
    summary: "`PUBLIC_ISSUE_NUMBER` has no value"
    location: "project-documents/user/tasks/429-tasks.borrowed-public-cases.md:305"
  - id: F039
    severity: note
    category: proportionality
    summary: "Tasks 25, 30 and 13 are small enough to merge"
    location: "project-documents/user/tasks/429-tasks.borrowed-public-cases.md:333"
  - id: F040
    severity: note
    category: sequencing
    summary: "The kept-sandbox cleanup in Task 31 names no command"
    location: "project-documents/user/tasks/429-tasks.borrowed-public-cases.md:402"
  - id: F041
    severity: note
    category: commit-hygiene
    summary: "Task 1's commit subject duplicates an existing commit"
    location: "project-documents/user/tasks/429-tasks.borrowed-public-cases.md:66"
  - id: F042
    severity: note
    category: spec-accuracy
    summary: "Two classes are named `RunServices`"
    location: "src/squadron/benchmark/run_services.py:46"
  - id: F043
    severity: note
    category: test-coverage
    summary: "Task 18's tests skip two rejections, and its collaborator list omits the sweep"
    location: "project-documents/user/tasks/429-tasks.borrowed-public-cases.md:251"
  - id: F044
    severity: note
    category: format
    summary: "Several sub-items have no checkbox"
    location: "project-documents/user/tasks/429-tasks.borrowed-public-cases.md:174"
  - id: F045
    severity: note
    category: spec-accuracy
    summary: "Data paths are relative to `src/squadron/`"
    location: "project-documents/user/tasks/429-tasks.borrowed-public-cases.md:129"
  - id: F046
    severity: note
    category: docs-consistency
    summary: "Task 1's commit subject repeats an existing commit"
    location: "project-documents/user/tasks/429-tasks.borrowed-public-cases.md:66"
  - id: F047
    severity: note
    category: test-expectation
    summary: "Task 6's test expects `start..HEAD`, but the review path rewrites a bare SHA to `...`"
    location: "src/squadron/review/git_utils.py:485"
  - id: F048
    severity: note
    category: test-coverage
    summary: "The slash-command test does not cover `public-cases`"
    location: "tests/cli/test_benchmark_slash_command.py:45"
  - id: F049
    severity: note
    category: wiring
    summary: "Kept sandboxes for a public run are not listed"
    location: "src/squadron/benchmark/production_deps.py:101"
  - id: F050
    severity: note
    category: error-handling
    summary: "A runner exception in the relay's handler thread would leave the wrapper waiting"
    location: "project-documents/user/tasks/429-tasks.borrowed-public-cases.md:84"
  - id: F051
    severity: note
    category: test-coverage
    summary: "Enter failures reach `environment_failed` through existing code, and no test covers that chain"
    location: "src/squadron/benchmark/replay_one.py:246"
  - id: F052
    severity: note
    category: underspecified
    summary: "Task 12 names no harness package or uv pin"
    location: "project-documents/user/tasks/429-tasks.borrowed-public-cases.md:171"
  - id: F053
    severity: note
    category: error-handling
    summary: "Grading has no defined outcome when a recorded image is missing locally"
    location: "project-documents/user/tasks/429-tasks.borrowed-public-cases.md:344"
---

# Review: tasks — slice 429

**Verdict:** FAIL
**Model:** haiku-xhigh-x2

## Recipe

Recipe `haiku-xhigh-x2`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh, 1 of 2 | review | haiku-xhigh | claude-haiku-5-5 | ok | 33 findings | $1.2044 |
| review haiku-xhigh, 2 of 2 | review | haiku-xhigh | claude-haiku-5-5 | ok | 26 findings | $1.2926 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 40 → 34 findings | $0.0050 |

## Findings

### [FAIL] Task 4 gate depends on values that Tasks 12 and 14 create later

Task 4 (lines 97–101) pulls the image under `benchmark.public_pull_timeout_s`, which Task 14 creates (line 196). `TestbedRelay` needs `workdir` and `activation` (line 84), and the test asserts a path "under the container working directory" (line 98). Line 58 says those values, the dataset name and the row fields live only in `public_harness.py`, which Task 12 creates (line 173). Line 173 says to read them from the harness 5.0.2 source and the captured row, "never from memory". Task 4 also names the trial by instance id, `sympy__sympy-20590`, which is not a docker image reference; the reference is in the row, or in the PM's local `docker images`. As written, the first live gate cannot be built without guessing. Move the image reference, working directory and activation into Task 4 (with the fixture capture pulled forward), and move the timeout key into Task 4 too.

Reviewer: haiku-xhigh, run 1

### [CONCERN] `checked` discards the stdout that `identity` needs

`HistoryFreeSandbox.checked` returns `None` and drops stdout (lines 125–133). Task 15 (line 214) builds `identity` from `docker image inspect`, `docker version` and the container's Python, and Task 14 (line 194) adds only a `timeout_s` keyword. Every docker call must go through `checked` (line 213), so the plan forces an implementer either to bypass the `SandboxError` mapping or to add an output-returning helper the plan never names. Specify the helper.

Reviewer: haiku-xhigh, run 1

### [CONCERN] The `commit_subject` form is refused by the loader

`CommitStepType._KNOWN_KEYS` is `{paths, message}` (line 18), and `pipeline/loader.py:325` rejects any step key outside `known_keys`. Task 5 (line 111) says to "accept `commit_subject`" but never says to add it to `known_keys`. Without that, `fix-reviewed.yaml` (Task 8) fails to load. Name the change.

Reviewer: haiku-xhigh, run 1

### [CONCERN] No source exists for the review call's prompt identity

Task 22 (line 293) reads the first review call's "prompt identity" with "the producer-dispatch helpers". `prompt_identity(metadata)` (`src/squadron/replay/outcome.py:210`) reads `metadata["prompt"]`, which only dispatch stamps (`pipeline/actions/dispatch.py:586`). The review action's metadata (`_part_result`, lines 873–891) never sets it. Task 6 (line 117) forbids adding anything to `actions/review.py`. As written, `ReviewLoopOutcome.prompt` is always absent. Either name the review-side stamp (and lift Task 6's restriction for it) or drop the field and update D7.

Reviewer: haiku-xhigh, run 1

### [CONCERN] Container listing in the sweep reaches containers in other roots

Task 17 (lines 237–239) lists labelled containers and removes any "whose sandbox has no live lock", but it checks locks only under the swept root. The existing tests call `sweep_benchmark_orphans(SubprocessRunner(), root)` with a tmp root (lines 173, 186, 196), and so does `tests/load/test_benchmark_sandbox_concurrency.py:48`. Once the listing exists, on a machine with Docker those tests will remove labelled containers belonging to a live `sq benchmark run --keep` in the real root. Task 17 names no change to these tests and no root scoping. Scope the listing to the root (in the label value or a root filter), or stub the runner in these tests.

Reviewer: haiku-xhigh, run 1

### [CONCERN] Every sweep on a host without Docker logs a WARNING

`sweep_benchmark_orphans` runs for the existing `fix-cases` (`src/squadron/cli/commands/benchmark_fix_cases.py:112`), `slice-cases` (`benchmark_slice.py:81`), `grade` (`src/squadron/benchmark/grade_services.py:152`) and `run` (`bench_runner.py:125`). Task 17 (line 237) says to log a WARNING when `docker` is missing, so users who never use Docker get a new WARNING on every existing run. The design (line 143) accepts the WARNING without noting that consequence. Log at DEBUG for non-public sweeps, or list containers only when the run holds public cases.

Reviewer: haiku-xhigh, run 1

### [CONCERN] Task 1's gap list is incomplete, and the changed-files table omits files

The Context Summary lists design gaps (lines 39–57). Task 1 (line 67) covers Component Structure, D2–D5, D7–D10 and Test Cases. It omits the wrapper-interpreter gap (D11, Context line 50), the store-home gap (Storage Schema, line 47) and the live-marker and fixture gaps (Technical Requirements, lines 52 and 57). Task 4's fallback (line 103) then says to update D11, which Task 1 never touches. The design's changed-files table (lines 107–124) also omits `metrology/models.py`, `metrology/content_sidecars.py`, `metrology/grade_models.py`, `benchmark/run_services.py`, `cli/commands/benchmark_run.py`, `cli/commands/benchmark.py`, `pyproject.toml`, `commands/sq/benchmark.md` and `docs/PIPELINES.md`. Task 1's success check (line 68) names six files.

Also raised in run 2: "Task 1 leaves out the D11, Storage Schema and Technical Requirements corrections" (project-documents/user/tasks/429-tasks.borrowed-public-cases.md:67)

Reviewer: haiku-xhigh, run 1

### [CONCERN] Public row fields have no accessor outside `public_harness.py`

Line 58 keeps the row field names in `public_harness.py`, and Task 12 (lines 173–178) lists that module's functions. Several tasks still need row fields. Task 18's `--repo` filter and `project_id` (lines 248, 250) need the repository and `base_commit`. Task 24 (line 319) takes owner and name from the row's repository. Task 26 (line 345) counts "the set's test files each diff edits", which means reading the row's test patch. No accessor exists, so `public_import`, `leak_rule_source` and `public_grade` would each have to name SWE-bench fields. Add accessors (repository, base commit, test-file list) to Task 12's list.

Reviewer: haiku-xhigh, run 1

### [CONCERN] Task 2 specifies `public_row` before any real row exists

Task 2 asks for `public_row(**overrides)` "shaped like the real one" before Task 12 captures the row. That invites invented field names, which line 58 and Task 12 (line 173) forbid. Task 2 should provide the factory with no field names, and Task 12 should fill them in from the fixture.

Reviewer: haiku-xhigh, run 1

### [CONCERN] Several I/O failure paths have no WARNING or ERROR assertion, and the missing-docker path has no test

Line 60 requires each new I/O path to assert a WARNING or ERROR log plus a recorded outcome. Covered: the relay timeout, disconnect and silent connection (line 90) and the store write (line 164). Not covered: `ContainerSandbox` docker failure or timeout (lines 213, 223), and docker missing (no test). Export failure and timeout (lines 180, 269), pull failure and timeout (line 255), missing harness report (lines 180, 349), harness timeout (line 350) and the failed-run tail log (line 345, untested), and changed image id (line 351). Each needs a log assertion.

Also raised in run 2: "Five I/O failure paths have no WARNING or ERROR assertion" (project-documents/user/tasks/429-tasks.borrowed-public-cases.md:60)

Reviewer: haiku-xhigh, run 1

### [CONCERN] Relay does not specify how argv is quoted

Task 3 step 2 builds `bash -c '<activation>; <command ...>'` from the request's argv and never says how each argument is quoted. A call such as `testbed pytest -k "a or b"` would split into separate words. No test passes an argument with spaces or quotes. Specify `shlex.join` (or `shlex.quote` per argument) and add the test.

Reviewer: haiku-xhigh, run 1

### [CONCERN] No test shows a timed-out command is gone from the container

The design (line 447 of the slice design) requires that no process of the command remains in the container. Task 3's test (line 90) only checks that a kill `docker exec` naming the pid file was issued. The live test in Task 17 (line 241) runs `print(1)` and a network check, with no timeout. Add a live case: a sleep past the timeout, followed by a check that no matching process is left in the container.

Also raised in run 2: "No live test shows a timed-out command leaves no process in the container" (project-documents/user/tasks/429-tasks.borrowed-public-cases.md:90)

Reviewer: haiku-xhigh, run 1

### [CONCERN] The report's edited-test-file count has no test

The design's Test Cases (slice design line 467) require the report row to show the count of set test files a replay's diff edits. Task 28's tests (line 375) do not include this. Task 26 test 5 (line 352) checks only the grade's count. Add a Task 28 test.

Also raised in run 2: "No test shows the report row displays the edited test-file count" (project-documents/user/tasks/429-tasks.borrowed-public-cases.md:375)

Reviewer: haiku-xhigh, run 1

### [CONCERN] `grade` has no Docker or uv preflight, so a stopped daemon writes absent grades

The design's Integration Points (slice design line 359) say a missing Docker daemon or uv is refused before any pull or dispatch. Task 23 adds the check to `run` (line 311) and Task 20 to `import`, but Task 27 (lines 359–367) adds none to `grade`. With the daemon down, each harness run gives no reports, so D8's table (slice design line 269) stores every replay as `grader_infra_failure`. Only `--retry-harness` clears them. Add the preflight to the public `grade` path, before any `PublicGrade` is written.

Reviewer: haiku-xhigh, run 1

### [CONCERN] Kept public sandboxes are never listed

`_Sandboxes.kept()` (lines 125–130) returns only the `BenchmarkSandbox` instances that `at()` created, and `_created` is typed to them (line 109). Task 23 (line 311) builds a `ContainerSandbox` for public cases but does not say to track it. `sq benchmark run --keep` then prints no kept line for public sandboxes (`src/squadron/cli/commands/benchmark_run.py:202`), and Task 31 step 4 (line 397) cannot find them.

Reviewer: haiku-xhigh, run 1

### [CONCERN] Task 21 is too large

Task 21 touches eight modules (`case_runners.py`, `bench_plan.py`, `bench_runner.py`, `benchmark_run.py`, `production_deps.py`, `replay_one.py`, `replay_records.py`, `bench_refusals.py`), a protocol change, a refusal rule, unnamed mechanical test updates, and five tests. Split it into (a) runner arms and record ids with their plan and replay tests, (b) the `ReplayFunction` and `run_benchmark` plumbing in `production_deps`, and (c) the public-only refusal.

Reviewer: haiku-xhigh, run 1

### [CONCERN] Task 23 is too large

Task 23 covers the runner (issue file and argv), requalification with a gold rerun and a store write, the loop reviewer lookup, the reviewer-change refusal in `sq benchmark run`, `public_runner_wiring.py`, sandbox selection in `production_deps`, and the Docker/uv preflight, with five test groups. Split it into runner and requalify, loop reviewer and refusal, and wiring with sandbox selection and preflight.

Reviewer: haiku-xhigh, run 1

### [CONCERN] Task 15 is too large for one task

Task 15 covers the constructor, eight enter steps, identity, `producer_env`, exit with its `docker rm` handling, cleanup on every failure path, and the tracked-file refusal. `producer_env` would copy most of `BenchmarkSandbox.producer_env` (`src/squadron/benchmark/sandbox.py:176-194`) without saying which parts to share, which breaks the no-duplication rule. Split enter from identity, `producer_env` and exit, and name the shared helpers.

Also raised in run 2: "Tasks 15 and 23 each bundle several separate concerns" (project-documents/user/tasks/429-tasks.borrowed-public-cases.md:202)

Reviewer: haiku-xhigh, run 1

### [CONCERN] Task 26 is too large

Task 26 covers grouping, the deterministic run id and leftover cleanup, predictions, the image-id check, the D8 mapping, test-file counting, the bound and kill, the log tail and `--retry-harness`, with nine tests. Split the harness run (grouping, predictions, bound, mapping) from identity checks, leftovers and retry.

Reviewer: haiku-xhigh, run 1

### [CONCERN] Task 32 splits files after the gates

Task 32 runs `ruff`, `pyright` and the full suite (line 407), then the file-size check and split (line 409). A split after the final run is unvalidated. Put the size check and split before the gates.

Reviewer: haiku-xhigh, run 1

### [CONCERN] The gate blocks work that does not depend on the relay

Task 4 says "Nothing after this task is built until it passes" (line 96). That blocks Tasks 5–9. The design says the fix-pipeline work "stands alone" (slice design line 499), and the risk mitigation ties the relay gate to the producer's confinement only (line 487). If the confinement check fails, the fix pipeline and its walkthrough stall with no dependency. Narrow the gate to tasks that use the relay, or move Tasks 5–9 ahead of 3–4.

Reviewer: haiku-xhigh, run 1

### [CONCERN] The Context Summary restates the design, so there are two copies to drift

The Context Summary (lines 35–62) restates the design's decisions and the gap bullets that Task 1 copies into the design. Keep the summary to pointers and the ordering, and leave the gap bullets (lines 39–57) to Task 1.

Also raised in run 2: "The Context Summary repeats the design and Task 1, which overweights the file" (project-documents/user/tasks/429-tasks.borrowed-public-cases.md:35)

Reviewer: haiku-xhigh, run 1

### [FAIL] Enter checks out `benchmark-replay`, then the runner's `checkout_branch` tries to create it again

Task 15 step 6 (project-documents/user/tasks/429-tasks.borrowed-public-cases.md:210) and design D5 step 6 (design line 219) have `ContainerSandbox.__enter__` check out `benchmark-replay`. `FixCaseRunner.run` then calls `sandbox.checkout_branch(PRODUCER_BRANCH)` (case_runners.py:208). For the existing `BenchmarkSandbox`, `checkout_branch` runs `git checkout -q -b <name>` (sandbox.py:126), which fails when the branch already exists. `HistoryFreeSandbox.checked` raises `SandboxError` on a non-zero exit (history_free_sandbox.py:132–133), and `replay_one` records that as `environment_failed` (replay_one.py:246–247). The fix pipeline needs a branch (sandbox.py:122–123), so Task 23's `PublicCaseRunner.run`, which mirrors `FixCaseRunner`'s flags (task file:306), hits the same conflict. Fix: enter leaves HEAD detached, as `HistoryFreeSandbox` already does (history_free_sandbox.py:157), and `checkout_branch` owns creating the branch. Correct task file line 210 and design line 219, and add a Task 16 test that `checkout_branch(PRODUCER_BRANCH)` succeeds after enter.

Reviewer: haiku-xhigh, run 2

### [CONCERN] The staging check as named cannot detect a content difference

Step 3 names `git diff --summary` "or an equivalent" to show only mode changes. `--summary` lists creates, deletes, renames and mode changes, and prints nothing for a content change. A content difference from `base_commit` would pass the check. Test 2 (task file line 222) would not fail under the named command, and the Task 16 fixture adds only a mode change (line 220). Name a check that sees content, such as `git diff --numstat` requiring zero additions and deletions on every entry, and give the fixture a content change.

Reviewer: haiku-xhigh, run 2

### [CONCERN] The confinement gate does not test the Docker-socket requirement

The design's success criterion says a confined producer "cannot reach the Docker socket" (design line 370), and D11 says no confinement setting names it (design lines 306–307). Task 4 asserts only the printed path and a relay log line (task file line 99). Nothing asserts the socket is unreachable. `confinement_settings` denies reads under the real home and grants no socket (confinement.py:83–102), so reachability depends on where the socket resolves on the PM's Docker Desktop. Add a confined check that `docker` by absolute path and a direct connect to the Docker socket both fail.

Reviewer: haiku-xhigh, run 2

### [CONCERN] Task 4 passes the wrapper interpreter as a plain readable path, not through `toolchain_paths`

Task 4 (task file line 99) says to pass "the wrapper interpreter as readable". D11 says it goes into the readable toolchain paths (Context Summary line 50). `BenchmarkSandbox._confine_producer` passes its entry points through `toolchain_paths`, which adds each symlink hop and the install root (sandbox.py:196–207; confinement.py:44–60). An interpreter whose stdlib sits under the real home, such as a uv-managed Python, would be denied without that. Name `toolchain_paths` in Task 4.

Reviewer: haiku-xhigh, run 2

### [CONCERN] Task 23 commits the public runner before its leak rules exist

Task 23's commit (line 315) wires public sandboxes and the runner into `production_deps`. The public leak branch, `check_public_facts`, and the planning refusal come in Task 24 (lines 317–331), committed at line 338. At the Task 23 commit, `LeakRuleSource.rules_for` sends any non-slice case through `_issue_repository` (leak_rule_source.py:95–102), which runs git on the case and looks up squadron's own remotes. Move the Task 23 commit marker to after Task 24, or merge the two tasks.

Reviewer: haiku-xhigh, run 2

### [CONCERN] The relay's disconnect detection is not specified

Step 3 says the relay kills the command when the wrapper disconnects. But the relay thread is blocked inside the `docker exec` call for that same command, and nothing says how a disconnect is seen while that call blocks (for example, running the exec in a worker and polling the client socket). Without a mechanism, the disconnect is noticed only when the command ends, which is the case the design exists to prevent (design line 315). Name the mechanism.

Reviewer: haiku-xhigh, run 2

### [CONCERN] The Context Summary says no harness output is stored, which contradicts Task 12 and the design

Line 57 says "No harness output is stored in the repository." Task 12 (line 171) copies the reports, run summaries and dataset row into `tests/benchmark/fixtures/public_harness/`, and design line 377 requires those fixtures. An implementer who follows line 57 may skip the copy, and then Task 12's success check fails. Reword it to say the captured fixtures are committed and no output is invented.

Reviewer: haiku-xhigh, run 2

### [CONCERN] The export script's path is wrong, and the pyright exclusion has no effect at that path

Task 12 (task file line 179) places `export_public_rows.py` at `data/benchmark/`. The repo has no root `data/` directory. Package data lives under `src/squadron/data/` (for example `pipelines/` and `templates/`), and the wheel packages `src/squadron` (pyproject.toml:72). Pyright includes only `src` (pyproject.toml:111), so a root-level file is never checked, and the exclusion Task 12 asks for does nothing. Under `src/squadron/data/benchmark/` the file would ship and pyright would scan it, so the exclusion would then be needed. Name the path under `src/squadron/data/` and say how the script is found at run time.

Reviewer: haiku-xhigh, run 2

### [CONCERN] Relay tests in `tmp_path` can exceed the macOS socket path limit

Task 3's tests use "real sockets in `tmp_path` (short paths)" without saying how to get short paths. On the PM's darwin host, pytest's `tmp_path` lies under `/private/var/folders/...`, which can exceed the 104-byte `sun_path` limit. `bind` would then fail with the same `OSError` the over-long-path test expects, and the relay tests would fail for the wrong reason. Name a short base directory, such as `tempfile.mkdtemp(dir="/tmp")`.

Reviewer: haiku-xhigh, run 2

### [CONCERN] The tracked-instruction-file rejection has no reason of its own

`PublicRejection` has "instruction file tracked" (line 159). A tracked `CLAUDE.md` raises `SandboxError` from enter (line 216), and Task 18 maps every enter failure to `sandbox_failed` (line 260). Nothing maps the tracked-file case to its own reason, so the value is unreachable. Design test case 442 requires that candidate's rejection at import (design line 442). Name the mapping, for example a dedicated error that qualification turns into `instruction file tracked`, or drop the value.

Reviewer: haiku-xhigh, run 2

### [CONCERN] A transient failure permanently rejects a candidate

Import skips any candidate whose qualification record matches (line 256), and rejections are stored as records. A pull that times out on a slow link, a dropped connection during a 25-minute pull (design line 481), or a harness run that timed out under load then excludes that instance with no retry. Nothing in the file re-tries a rejection. Make only the deterministic rejections final (gold not resolved, editable-distribution count, tracked instruction file), or add a retry option to `public-cases import`.

Reviewer: haiku-xhigh, run 2

### [CONCERN] Task 24 needs a row and qualification reader that is never injected

Task 24 (task file line 319) says the public branch takes the owner and repository from the stored row and the distribution from the case's `PublicQualification`. `LeakRuleSource.__init__` (leak_rule_source.py:77–93) takes only a runner, host and paths, and `build_production_services` builds it without any store (production_deps.py:218–226). The plan never adds a reader to the constructor or to the wiring. Add it to Task 24.

Reviewer: haiku-xhigh, run 2

### [NOTE] Task 9's walkthrough omits the absolute-path requirement for `--io-dir`

`sq run` requires `--io-dir` to be an absolute path (run.py:155). Task 9 (line 145) shows `--io-dir <dir>`. Write "an absolute path".

Reviewer: haiku-xhigh, run 1

### [NOTE] Fixes made in Task 9 would land in the Task 10 commit

Task 9 may fix code from Tasks 5–8 after the Task 8 commit marker (line 142). The next marker (line 168) would then mix those fixes into "feat: add public case records". Say where those fixes are committed.

Reviewer: haiku-xhigh, run 1

### [NOTE] `--literal-pathspecs` is not named for the revision commit

The fix commit passes `literal_paths=True` (`src/squadron/pipeline/actions/commit.py:141-143`) because agent-created names can look like pathspec magic. Task 5 says only "stages the literal paths". Name the flag so the revision commit does the same.

Reviewer: haiku-xhigh, run 1

### [NOTE] `PUBLIC_ISSUE_NUMBER` has no value

Task 23 names the constant but not its value. It appears in every fix commit's "Fixes #N" and in the prompt. Give a value, and say it names no real issue.

Reviewer: haiku-xhigh, run 1

### [NOTE] Tasks 25, 30 and 13 are small enough to merge

Task 25 is one CLI print change with three tests, Task 30 is one docs file, and Task 13 is one attribute plus double updates. Merge Task 25 into Task 22 or 24, Task 30 into 29 or 32, and Task 13 into 14, or keep them if separate commits are wanted.

Reviewer: haiku-xhigh, run 1

### [NOTE] The kept-sandbox cleanup in Task 31 names no command

"rerun `sq benchmark run` once or use the sweep" has no concrete command. `sq benchmark run` does sweep at start (`src/squadron/benchmark/bench_runner.py:125`), so a rerun does clean up. Say that.

Reviewer: haiku-xhigh, run 1

### [NOTE] Task 1's commit subject duplicates an existing commit

`341caa00 docs: add slice 429 tasks` is already on main. The task-file edit in Task 1 would reuse that subject. Use a subject that names the edit.

Reviewer: haiku-xhigh, run 1

### [NOTE] Two classes are named `RunServices`

`src/squadron/pipeline/run_services.py:13` defines a second `RunServices`. Task 24 (line 322) says "a new `RunServices` member" without a path. Name `squadron.benchmark.run_services`.

Reviewer: haiku-xhigh, run 1

### [NOTE] Task 18's tests skip two rejections, and its collaborator list omits the sweep

`PublicRejection` has "gold timeout" and "harness failed" (line 159), and no Task 18 test covers either. Task 19 runs the orphan sweep (line 265), but `PublicImportDeps` (line 251) lists no sweep collaborator, which Task 18's injection rule would expect.

Reviewer: haiku-xhigh, run 1

### [NOTE] Several sub-items have no checkbox

Under the checklist convention each item and subitem needs `[ ]`. Task 12's harness-module functions (lines 174–178), Task 3's step list (lines 85–89), Task 15's enter steps (lines 205–212) and Task 18's numbered items (lines 248–250) have none, so the task-checker cannot tick them. Add checkboxes or mark them as spec text.

Reviewer: haiku-xhigh, run 1

### [NOTE] Data paths are relative to `src/squadron/`

Paths such as `data/pipelines/fix-reviewed.yaml` (line 129) and `data/benchmark/export_public_rows.py` (line 179) are written relative to `src/squadron/`, where the existing files are (for example `src/squadron/data/pipelines/fix.yaml`). Say so once, or write the full paths. Task 12's pyright exclude (line 179) only applies because the script sits under `src`.

Reviewer: haiku-xhigh, run 1

### [NOTE] Task 1's commit subject repeats an existing commit

`341caa00 docs: add slice 429 tasks` is already on main, and the task file is modified in the working tree. Task 1 would commit it again under the same subject. Use `docs: revise slice 429 tasks`.

Reviewer: haiku-xhigh, run 2

### [NOTE] Task 6's test expects `start..HEAD`, but the review path rewrites a bare SHA to `...`

A bare SHA in `diff` goes through `normalize_diff_spec` (git_utils.py:467–486), which returns `<sha>...HEAD`. An explicit `..` range passes through unchanged. Task 6 (line 118) says the review "reviews `start..HEAD`" and asserts the diff input passed on. Decide which form the helper writes, and assert that form.

Reviewer: haiku-xhigh, run 2

### [NOTE] The slash-command test does not cover `public-cases`

The parametrized test covers `grade`, `report`, `judge` and `slice-cases build` only. Task 30's check, that every `public-cases import` option appears in the file (task file line 387), is manual. Add `public-cases import` and `public-cases show` to the parametrized list.

Reviewer: haiku-xhigh, run 2

### [NOTE] Kept sandboxes for a public run are not listed

`_Sandboxes` holds `BenchmarkSandbox` objects only (line 109), and `kept()` (line 125) lists only those. Task 23 does not extend it, so `--keep` on a public set reports no tree. Task 31 step 4 depends on inspecting kept sandboxes (task file line 397). Type `_Sandboxes` over both sandbox classes.

Reviewer: haiku-xhigh, run 2

### [NOTE] A runner exception in the relay's handler thread would leave the wrapper waiting

Task 3 names the timeout, disconnect and silent-connection cases, but not a `ProcessNotFoundError` from `docker exec` (for example, Docker quits mid-run). An uncaught exception ends the handler thread with no reply, and the wrapper waits. Name a non-zero reply for that case, as for a timeout.

Reviewer: haiku-xhigh, run 2

### [NOTE] Enter failures reach `environment_failed` through existing code, and no test covers that chain

Design test cases 437–439 require `environment_failed` with the run continuing. `replay_one` already maps `SandboxError` to `environment_failed_record` (replay_one.py:246–247). Task 16 checks only that `SandboxError` is raised and cleaned up. A replay-level test would confirm the chain.

Reviewer: haiku-xhigh, run 2

### [NOTE] Task 12 names no harness package or uv pin

Task 12 says to run "harness 5.0.2 through `uv`" and to read the dataset name from its source, but it never names the package or the `uv` invocation that pins it. Name both in the module-docstring step.

Reviewer: haiku-xhigh, run 2

### [NOTE] Grading has no defined outcome when a recorded image is missing locally

Task 26 item 3 runs `docker image inspect` on each replay's image. If the image was removed, the command has no defined result: it could be recorded as `grader_infra_failure`, like a changed image, or abort the grade. Name it.

Reviewer: haiku-xhigh, run 2

### Run Digest

- Response length: 28045 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 218
- Tokens — prompt / cached / cache write / completion / reasoning: 23498243 / 22781247 / 716788 / 399590 / not computed
- Duration: 1706.9 s
- Cost: $2.50
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
