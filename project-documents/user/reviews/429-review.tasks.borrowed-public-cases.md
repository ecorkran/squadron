---
docType: review
layer: project
reviewType: tasks
slice: borrowed-public-cases
conventionsSource: none
projectRules: [general.md]
project: squadron
verdict: CONCERNS
verdictSource: stated
sourceDocument: project-documents/user/tasks/429-tasks.borrowed-public-cases.md
aiModel: claude-haiku-5-5
aiProfile: sdk
status: complete
dateCreated: 20261202
dateUpdated: 20261202
reviewedSha: 16fa0efed19869bd39e7ca04b488ffaec7879f48
reviewedBlob: 926459e6509baa0269d453929fa0ddd9d5df6c94
reviewedBlobCurrent: false
revision_number: 1
toolsGiven: [read_file, list_files, grep]
toolCallsMade: 104
injected:
  - key: input
    path: "project-documents/user/tasks/429-tasks.borrowed-public-cases.md"
    chars: 59714
    sha256: 2f9e55fd8a9760c690d3dfaf403174a33680d2ebeb30a0120f5b236be40cd9f9
    whole: true
  - key: against
    path: "project-documents/user/slices/429-slice.borrowed-public-cases.md"
    chars: 46936
    sha256: 2cfdd522e75d9cc3fee21ad46c0c0bbb010a2386ee0c332e44ae2303a9db9af0
    whole: true
filesRead:
  - "src/squadron/pipeline/steps/commit.py"
  - "src/squadron/pipeline/steps/review.py"
  - "src/squadron/pipeline/steps/fix.py"
  - "src/squadron/data/templates/code.yaml"
  - "src/squadron/pipeline/actions/review.py"
  - "src/squadron/pipeline/actions/commit.py"
  - "src/squadron/pipeline/commit_plan.py"
  - "src/squadron/pipeline/commit_message.py"
  - "src/squadron/pipeline/fix_commit.py"
  - "src/squadron/data/pipelines/implement.yaml"
  - "src/squadron/data/pipelines/fix.yaml"
  - "src/squadron/data/pipelines/review.yaml"
  - "src/squadron/pipeline/steps/loop.py"
  - "src/squadron/pipeline/producer_only.py"
  - "src/squadron/metrology/benchmark_replay_enums.py"
  - "src/squadron/benchmark/replay_outcome.py"
  - "src/squadron/benchmark/case_runners.py"
  - "src/squadron/benchmark/sandbox.py"
  - "src/squadron/replay/history_free_sandbox.py"
  - "src/squadron/replay/sandbox.py"
  - "src/squadron/benchmark/bench_report.py"
  - "src/squadron/benchmark/leak_git_package.py"
  - "src/squadron/benchmark/leak_rule_source.py"
  - "src/squadron/benchmark/production_deps.py"
  - "src/squadron/benchmark/replay_one.py"
  - "tests/pipeline/test_context_forge_need.py"
  - "src/squadron/pipeline/executor.py"
  - "src/squadron/pipeline/control_params.py"
  - "src/squadron/data/pipelines/example.yaml"
  - "src/squadron/review/git_utils.py"
  - "src/squadron/benchmark/bench_plan.py"
  - "src/squadron/benchmark/bench_refusals.py"
  - "src/squadron/benchmark/run_services.py"
  - "src/squadron/benchmark/bench_runner.py"
  - "tests/pipeline/test_commit_plan.py"
  - "src/squadron/metrology/benchmark_store.py"
  - "src/squadron/metrology/slice_case_store.py"
  - "tests/benchmark/test_mixed_kinds.py"
  - "src/squadron/core/process_lock.py"
searches:
  - "grep class CommitSubject|FIX_REVISION|SUBJECT_PARAM|REVIEWS_DIR|RUN_START_HEAD|def normalize_diff_spec in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep _KNOWN_KEYS|def needs_context_forge|def producer_only_config|def expand in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/steps"
  - "grep ^ in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/actions/review.py"
  - "grep ^ in /Users/manta/source/repos/manta/squadron/src/squadron/benchmark/production_deps.py"
  - "grep ^ in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/benchmark_grade.py"
  - "grep ^ in /Users/manta/source/repos/manta/squadron/src/squadron/benchmark/sandbox.py"
  - "grep normalize_diff_spec|context_forge|\"diff\"|'diff'|def _resolve|def run|slice|diff_base|inputs in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/actions/review.py"
  - "list_files **/templates/code.* in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep context_forge|cf_|ContextForge|project_config|require_cf|is_cf in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/actions/review.py"
  - "grep match |case CommitSubject|case _|raise CommitTargetError|def _candidates|def compose_message|class CommitSubject|FIX =|DEVLOG =|def _fix_commit|def fix_commit_plan in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline"
  - "grep def select_producer_step|def producer_only|producer_only_config|def config_without_keys in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep needs_context_forge in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline"
  - "grep class CaseKind|class ProducerOutcome|class GradeAbsence|GRADE_ABSENCE_CLASS|_ABSENCE\\b|class SidecarKind|class MetrologyRecord|class CaseDrop|class ImplementationReplay|class SliceCaseRecordStore|def write_case_set|class ProducerClassification|def classify_producer_run|def _usage|def spent_usd in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep ^ in /Users/manta/source/repos/manta/squadron/src/squadron/metrology/models.py"
  - "grep ^ in /Users/manta/source/repos/manta/squadron/src/squadron/benchmark/bench_plan.py"
  - "grep ^ in /Users/manta/source/repos/manta/squadron/src/squadron/benchmark/replay_outcome.py"
  - "grep Requalif|class ReplaySandbox|class CaseKindRunner|def arms|def run\\(|def classify|def requalify|class CaseKindRunner in /Users/manta/source/repos/manta/squadron/src/squadron/benchmark/case_runners.py"
  - "grep SIBLING_SUFFIXES|def sweep_benchmark_orphans|def _confine_producer|def producer_env|def checkout_branch|def instruction_files|PRODUCER_BRANCH|benchmark-replay|class BenchmarkSandbox|class _Sandbox|def __exit__|def __enter__|def kept|def start_sha|class EnvironmentIdentity|def identity|def _lock|def \u2026 in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep class ProcessTimedOutError|class ProcessNotFoundError|class ProcessCwdNotFoundError|class ProcessResult|def is_orphan|class BenchmarkRefusal|def check_plan|def build_plan|def replay_record_id|class PlannedReplay|class ReplayFunction|def run_benchmark|def replay_one|def _diff_ref|def environment_fail\u2026 in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep install_timeout_s|suite_timeout_s|public_pull|_KEYS|class .*Key|\"benchmark\\. in /Users/manta/source/repos/manta/squadron/src/squadron/config/keys.py"
  - "grep real_history|addopts|markers|tool.pyright|include|exclude|\\[tool\\.pytest|\\[tool\\.pyright|\\[tool\\.ruff|packages|package-data|package_data in /Users/manta/source/repos/manta/squadron/pyproject.toml"
  - "grep class FakeSandbox|class SandboxDouble|def checkout_branch|class .*Runner.*:|def run\\(self|def classify\\(self|def requalify\\(self|def resume\\(self in /Users/manta/source/repos/manta/squadron/tests"
  - "grep LEAK_RULES_VERSION|rules_version|= 4\\b|GRADE_ABSENCE_CLASS|CaseKind\\b|for kind in|list\\(CaseKind\\)|list\\(GradeAbsence\\)|list\\(ProducerOutcome\\)|ProducerOutcome\\)|set\\(ProducerOutcome|CONFIG_KEYS in /Users/manta/source/repos/manta/squadron/tests"
  - "grep replay_record_id\\(|build_plan\\(|replay_one\\(|ReplayFunction|PlannedReplay\\(|environment_failed_record\\(|build_record\\(|ReplayFields\\( in /Users/manta/source/repos/manta/squadron/tests"
  - "grep def requalify|lambda case, config, sample|build_plan\\(|OrphanSweep\\(|sweep_benchmark_orphans|_SIBLING_SUFFIXES|LEAK_RULES_VERSION|rules_version ==|for kind in CaseKind|in CaseKind\\)|in GradeAbsence\\)|in ProducerOutcome\\)|GRADE_ABSENCE_CLASS\\)|len\\(ProducerOutcome|len\\(GradeAbsence|len\\(CaseKind in /Users/manta/source/repos/manta/squadron"
  - "grep template: code|template: \"code\"|- review:|review: \\{|review:$ in /Users/manta/source/repos/manta/squadron/src/squadron/data/pipelines"
  - "grep def test_|review|loop in /Users/manta/source/repos/manta/squadron/tests/pipeline/test_context_forge_need.py"
  - "grep commit|fix|review in /Users/manta/source/repos/manta/squadron/tests/pipeline/test_known_keys.py"
  - "list_files tests/pipeline/**/{test_fix_step.py,test_builtin_pipelines.py,test_guarded_commit.py,test_fix_pipeline.py,test_known_keys.py,test_context_forge_need.py,test_commit_plan*.py,test_fix_commit*.py} in /Users/manta/source/repos/manta/squadron"
  - "grep cf_client|context_forge|ContextForge|read_integration|cf\\.|get_project|rules_source|def _resolve_rules in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/actions/review.py"
  - "grep def resolve_rules_dir|def resolve_rules in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep CONTROL_PARAM|control_params|ACTION_PARAMS|def _action_params|def _context_params|context_params|ActionContext\\( in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/executor.py"
  - "grep merged_action_params in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/executor.py"
  - "grep ^\\s*slice:|^params:|^  slice in /Users/manta/source/repos/manta/squadron/src/squadron/data/pipelines"
  - "grep example|data/pipelines|builtin_pipelines|BUILTIN|glob\\( in /Users/manta/source/repos/manta/squadron/tests/pipeline/test_builtin_pipelines.py"
  - "grep hidden_tests|hidden_fixtures|superseded_tests|excluded_tests|grader_commands|def build\\(|class BenchmarkCase|class CaseKind|PUBLIC|SLICE = |FIX =  in /Users/manta/source/repos/manta/squadron/src/squadron/metrology/benchmark_models.py"
  - "grep class EnvironmentIdentity|lockfile_path|lockfile_sha256|interpreter_version|installer_version|platform|identity_digest in /Users/manta/source/repos/manta/squadron/src/squadron/benchmark/adapter.py"
  - "grep reason|class CaseDrop in /Users/manta/source/repos/manta/squadron/src/squadron/metrology/benchmark_replay_models.py"
  - "grep ^ in /Users/manta/source/repos/manta/squadron/src/squadron/metrology/benchmark_store.py"
  - "grep ^ in /Users/manta/source/repos/manta/squadron/src/squadron/metrology/grade_store.py"
  - "grep class SidecarKind|= \"|SUFFIX|suffix in /Users/manta/source/repos/manta/squadron/src/squadron/metrology/content_sidecars.py"
  - "grep class EnvironmentIdentity|lockfile_path:|lockfile_sha256:|interpreter_version:|installer_version:|identity_digest in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep subject|message|CommitSubject in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/commit_run.py"
  - "grep def test_known_keys|known_keys|_KEYS|\"review\"|\"commit\" in /Users/manta/source/repos/manta/squadron/tests/pipeline/steps/test_fix_step.py"
  - "grep ReplayFunction|sweep|OrphanSweep|def begin_benchmark|replay_function\\(|planned\\.|for planned|def run_benchmark|services\\. in /Users/manta/source/repos/manta/squadron/src/squadron/benchmark/bench_runner.py"
  - "grep \"--case\"|\"--retry|\"--json\"|\"--max-cost-per-replay\"|\"--samples\"|\"--diff\"|\"--keep\"|def compare_pair|def pair_seed|def row_key_of|\"--review-model\"|\"--review-cost\"|\"--max-cost\" in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "list_files {commands/sq/benchmark.md,docs/PIPELINES.md,user/architecture/420-slices.model-benchmark.md,project-documents/user/architecture/420-slices.model-benchmark.md,project-documents/user/DEVLOG.md,project-documents/user/slices/429-slice.borrowed-public-cases.md,src/squadron/commands/sq/benchmark.md,src/sq\u2026 in /Users/manta/source/repos/manta/squadron"
  - "grep typer\\.Option|Annotated\\[|def grade|max_cost|max-cost in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/benchmark_grade.py"
  - "list_files **/DEVLOG* in /Users/manta/source/repos/manta/squadron"
  - "grep in CommitSubject|list\\(CommitSubject|CommitSubject\\)|in ProducerOutcome|list\\(ProducerOutcome|in CaseKind|list\\(CaseKind|StepTypeName\\.COMMIT.*known|commit.*known_keys|known_keys.*commit|\"paths\", \"message\"|ProducerOutcome\\)\\s*==|len\\(ProducerOutcome in /Users/manta/source/repos/manta/squadron/tests"
  - "grep def template_for_subject|def subject_for_template|_TEMPLATE|_SUBJECT_FOR|_SUBJECT_TEMPLATE|def template_maps|REVIEW_TEMPLATE_FOR|CommitSubject\\.FIX\\b in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep ^\\s*(def |class ) in /Users/manta/source/repos/manta/squadron/src/squadron/metrology/slice_case_store.py"
  - "grep def write_case|def put_case|def save_case|def _write_case|create_record|FileExistsError in /Users/manta/source/repos/manta/squadron/src/squadron/metrology/benchmark_store.py"
  - "grep def preflight|cf_client\\.|context\\.cf_client in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/actions/review.py"
  - "grep STANDING_PAUSE_ANSWER\\s*=|def resume_argv|NO_PAUSE_HOOK\\s*= in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep def make_run_command|def _make_plan|def implementation_grade_id|class FixQualification|class PlanFallback|def load_benchmark|def write_record|def record_location in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep class ContextForgeError|class SliceNotInPlanError|def resolve_slice_info in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep typer\\.Option|Annotated\\[|def replay_show|--diff|diff in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/benchmark_replay_show.py"
  - "grep reference_sha|start_sha|SHA_RE|_SHA_PATTERN|pattern=|min_length|max_length|validator in /Users/manta/source/repos/manta/squadron/src/squadron/metrology/benchmark_models.py"
sectionsInDocument: 40
sectionsCovered: 40
effort: xhigh
turns: 105
promptTokens: 10442971
cachedTokens: 10102862
cacheWriteTokens: 340011
completionTokens: 226519
durationSeconds: 964.8
costUsd: 1.261065
costBasis: provider
runId: run-20261202-p5-3882eda4
squadronVersion: 0.24.49
findings:
  - id: F001
    severity: concern
    category: sequencing
    summary: "Task 4's cf rule keys on the step config, but the action reads slice from pipeline params"
    location: "src/squadron/pipeline/steps/review.py:66"
  - id: F002
    severity: concern
    category: state
    summary: "RUN_START_HEAD is recorded on every invocation, so a resumed review diffs from the wrong base"
    location: "src/squadron/pipeline/executor.py:611"
  - id: F003
    severity: concern
    category: sequencing
    summary: "Task 27 leaves out the producer branch checkout that FixCaseRunner performs"
    location: "project-documents/user/tasks/429-tasks.borrowed-public-cases.md:329"
  - id: F004
    severity: concern
    category: sequencing
    summary: "The public-set flag for the container sweep has no path to the sweep call"
    location: "src/squadron/benchmark/bench_runner.py:32"
  - id: F005
    severity: concern
    category: state
    summary: "A stage directory has no lock during steps 2–3, so a concurrent sweep can delete it"
    location: "src/squadron/replay/history_free_sandbox.py:104"
  - id: F006
    severity: concern
    category: state
    summary: "PublicGrade has no benchmark link, so `grades_for` and `--retry-harness` cannot be exact"
    location: "project-documents/user/tasks/429-tasks.borrowed-public-cases.md:138"
  - id: F007
    severity: concern
    category: test-gap
    summary: "Task 19 has no test for the harness failure paths, and two failure tests name no log"
    location: "project-documents/user/tasks/429-tasks.borrowed-public-cases.md:260"
  - id: F008
    severity: concern
    category: error-handling
    summary: "Task 10's fixture capture has no route when the trial image or Docker is missing"
    location: "project-documents/user/tasks/429-tasks.borrowed-public-cases.md:145"
  - id: F009
    severity: concern
    category: design-conflict
    summary: "Task 14's fallback widens confinement, against the design's stop rule"
    location: "project-documents/user/tasks/429-tasks.borrowed-public-cases.md:200"
  - id: F010
    severity: concern
    category: commit-cadence
    summary: "Task 7 has no commit marker, so its defect fixes would be committed under Task 9's message"
    location: "project-documents/user/tasks/429-tasks.borrowed-public-cases.md:121"
  - id: F011
    severity: concern
    category: proportionality
    summary: "The file is overweight: some tasks should merge, and two should split"
    location: "project-documents/user/tasks/429-tasks.borrowed-public-cases.md:303"
  - id: F012
    severity: note
    category: consistency
    summary: "Bumping LEAK_RULES_VERSION marks every existing fix and slice replay stale"
    location: "src/squadron/benchmark/bench_report.py:240"
  - id: F013
    severity: note
    category: sequencing
    summary: "REVIEW_FAILED should be checked before COMMITTED, not only before producer_failed"
    location: "src/squadron/benchmark/replay_outcome.py:176"
  - id: F014
    severity: note
    category: code-structure
    summary: "metrology/models.py is already 314 lines"
    location: "src/squadron/metrology/models.py"
  - id: F015
    severity: note
    category: coverage
    summary: "ContainerSandbox must satisfy the whole ReplaySandbox protocol"
    location: "src/squadron/benchmark/case_runners.py:58"
  - id: F016
    severity: note
    category: test-with
    summary: "Tasks 15 and 16 have no tests of their own"
    location: "project-documents/user/tasks/429-tasks.borrowed-public-cases.md:204"
  - id: F017
    severity: note
    category: sequencing
    summary: "The tool-link step must come before confinement entry points are computed"
    location: "src/squadron/benchmark/sandbox.py:186"
  - id: F018
    severity: note
    category: coverage
    summary: "The package-index URL matcher is unspecified"
    location: "src/squadron/benchmark/leak_git_package.py:131"
  - id: F019
    severity: note
    category: coverage
    summary: "Pinned lists are covered by the file's rule, not by Task 8's list"
    location: "tests/metrology/test_benchmark_replay_models.py:241"
---

# Review: tasks — slice 429

**Verdict:** CONCERNS
**Model:** claude-haiku-5-5

## Findings

### [CONCERN] Task 4's cf rule keys on the step config, but the action reads slice from pipeline params

Task 4 (line 90) makes a review need cf only when its step config has `slice`. The action does not read the step config for slice. The executor gives every action `{**merged_params, **resolved_action_config}` (src/squadron/pipeline/executor.py:1179-1180), and `_review` reads `context.params.get("slice")` (src/squadron/pipeline/actions/review.py:291). So a slice-less `review` step in a pipeline that declares a `slice` param loses the up-front cf refusal but still resolves the slice through cf. A `ContextForgeError` is a plain `Exception` (src/squadron/integrations/context_forge.py:38), so it fails mid-run. A `ValueError` is caught, and the review continues without slice info (src/squadron/pipeline/actions/review.py:914-918). The built-in pipelines are unaffected once review.yaml gets `slice`: judge-cycle, findings-addressed-cycle and compose-gate-example already pass `slice` on their top-level reviews. The defect is latent for user pipelines. The rule should key on what the action reads, or Task 4 should accept the change explicitly. It also means review.yaml's new `slice:` line only restores the preflight. The action already received `slice` from the pipeline param, so the reason given at design line 203 is incomplete.

### [CONCERN] RUN_START_HEAD is recorded on every invocation, so a resumed review diffs from the wrong base

Task 4 (line 91), Task 6 test 2 (line 106) and design line 200 treat RUN_START_HEAD as the run's start. The executor sets it at each invocation, fresh or resume (src/squadron/pipeline/control_params.py:24-26; executor.py:611-612). The benchmark resumes paused producer runs (src/squadron/benchmark/case_runners.py:44-47; src/squadron/benchmark/replay_one.py:154-163). A review after a resume would therefore cover only the commits made since the resume, not the fix or earlier revisions. The stored diff is unaffected, because it comes from the sandbox start commit. Task 4 should persist the first start head in run state, or state the narrower scope as accepted.

### [CONCERN] Task 27 leaves out the producer branch checkout that FixCaseRunner performs

Line 329 says `run` writes the issue file and runs `sq run fix-reviewed`. FixCaseRunner.run also calls `sandbox.checkout_branch(PRODUCER_BRANCH)` first (src/squadron/benchmark/case_runners.py:207-208). The fix commit refuses a detached HEAD (src/squadron/benchmark/sandbox.py:122-123), and Task 15 step 6 (line 212) leaves the container tree detached. Task 1 (line 57) assigns the checkout to the runner, but Task 27 does not list it, and none of its tests would catch its absence. Without it, each public producer run is refused at its commit. Add the checkout to the `run` bullet and to the argv test.

### [CONCERN] The public-set flag for the container sweep has no path to the sweep call

Tasks 18 (line 245), 20 (line 273), 30 (line 359) and 33 (line 389) say the sweep runs with `containers=True` in their paths. The sweep reaches the code as `OrphanSweep = Callable[[ProcessRunner, Path], None]` (bench_runner.py:32). `_sweep_and_count` calls `sweep(runner, root)` (lines 55-58) from `begin_benchmark` (line 125). The same callable is injected through `RunServices.sweep` (src/squadron/benchmark/run_services.py:52) and grade_services.py:152. No task says how the public-set condition reaches those calls. Task 20's `PublicImportDeps` (line 259) has no sweep callable at all. Several tests monkeypatch the sweep with a one-argument lambda (tests/cli/test_benchmark_slice_build.py:66; tests/benchmark/test_fix_cases_cli.py:58), so fix and slice paths must keep the no-keyword call. Name the threading and that rule.

### [CONCERN] A stage directory has no lock during steps 2–3, so a concurrent sweep can delete it

Task 15 step 1 (line 207) says "Lock", but the only lock writer, `_write_lock` (history_free_sandbox.py:140-149), runs inside `HistoryFreeSandbox.__enter__`, which is step 4 (line 210). The stage is created in step 2 (line 208). `is_orphan(runner, None)` returns True (src/squadron/core/process_lock.py:126-127). `sweep_orphans` removes a sibling whose owner has neither a tree nor a lock (src/squadron/replay/sandbox.py:207-215). A sweep from another benchmark in the same root could therefore delete a stage in the middle of its copy. Task 15 must say how the lock is written before `docker create`, by calling `_write_lock` or adding a helper, and that failure cleanup removes it.

### [CONCERN] PublicGrade has no benchmark link, so `grades_for` and `--retry-harness` cannot be exact

Task 9 (line 135) builds PublicGrade from the D8 fields (design line 262). Those fields hold no benchmark id and no dataset revision. Line 138 requires `grades_for(benchmark_id)`, and Task 32 (line 383) requires `--retry-harness` to delete the benchmark's harness-absent grades. The replay id carries only a 12-character truncation of the benchmark id (src/squadron/benchmark/bench_plan.py:86-93), so a prefix match could catch another benchmark's grades. Add `benchmark_id` to PublicGrade. Task 34's grader-identity check (line 400) can use an id lookup if the grader digest is in the id, but the task should say so.

### [CONCERN] Task 19 has no test for the harness failure paths, and two failure tests name no log

The failure-mode rule (line 42) requires a test for each I/O path that asserts a WARNING or ERROR and a recorded outcome. That includes the harness timing out or failing. Task 19's tests (lines 261–268) cover gold not resolving, the pulls, the distribution checks and a sandbox enter failure. They do not cover gold timeout or a harness failure during the import's gold evaluation. Task 1 (line 54) specifies that both are non-final, logged at WARNING, counted and not stored, so the behavior is defined but untested. Test 8 names no log, and neither does Task 17 case 5 (line 231). Add a test for each path, naming its WARNING.

### [CONCERN] Task 10's fixture capture has no route when the trial image or Docker is missing

Line 145 requires live harness 5.0.2 runs on the trial image with `uv`. Line 64 forbids invented output. The project state (lines 13-14) says the image is on the PM's machine, and the risk section (design line 481) says a pull takes about 25 minutes. The task says neither whether to pull nor when to stop. Add that a missing image is pulled under `benchmark.public_pull_timeout_s`, and that missing Docker or `uv` is a BLOCKED line naming it. Also, `editable_distributions(...)` (line 153) has no signature or execution path, although Task 19 depends on it.

### [CONCERN] Task 14's fallback widens confinement, against the design's stop rule

Line 200 says that if the relay socket is refused, the task adds its path to the Claude Code Unix-socket allowance in `confinement_settings`, updates D11, and reruns. It BLOCKs only if the retry is still refused. The design's mitigation says the opposite: "If the connection is blocked, the slice stops for a design change" (design line 487; risk at line 480). A confinement change is a design change, and D11 is a PM ruling. Either make the fallback a BLOCKED stop, or record the PM's approval of this fallback in the design before the task runs. The instruction to confirm the key name in the Claude Code docs also depends on docs access the task does not mention.

### [CONCERN] Task 7 has no commit marker, so its defect fixes would be committed under Task 9's message

Task 7 runs after Task 6's commit (line 116) and before the Task 8–9 commit (line 142). Line 121 says defects found there are fixed under the task they belong to, so fixes to Tasks 3–6 code would ride in "feat: add public case records, arms and loop-on replay fields". Add a marker after Task 7, or give its fixes a separate commit.

### [CONCERN] The file is overweight: some tasks should merge, and two should split

The file has 38 tasks in 443 lines. Merge Task 24 (lines 303–306: one check, two tests) into Task 22 (lines 288–293). Merge Task 28 (lines 335–339) into Task 27 or 30. Merge Task 35 (lines 407–412) into Task 34 (lines 398–405). Split Task 10 (lines 144–160) into a fixtures-and-export task and a harness-module task: it combines a live capture, a seven-function module, an export script, a pyproject change, a fixture helper and seven test items. Split Task 29 (lines 341–355) into rule changes and source-and-wiring: it touches four leak modules, a source branch, a `RunServices` member, a version bump and seven tests.

### [NOTE] Bumping LEAK_RULES_VERSION marks every existing fix and slice replay stale

`bench_report.py` counts replays whose stored `rules_version` is below `LEAK_RULES_VERSION` as stale (lines 240-244). Task 29 (line 345) bumps the constant, so every existing fix and slice replay shows as stale until rescanned. That may be intended, but Task 29 does not say so.

### [NOTE] REVIEW_FAILED should be checked before COMMITTED, not only before producer_failed

Task 25 (line 310) puts the REVIEW_FAILED check "before producer_failed". `classify_producer_run` returns COMMITTED first when the status is COMPLETED and the head moved (lines 176-178). If a failed review does not fail the run, a loop-on producer would be counted as committed. Say "after the pause, before COMMITTED".

### [NOTE] metrology/models.py is already 314 lines

Task 9 (line 137) adds two record types to it. Task 1 (line 51) moves other stores out of the size-limit files for this reason. Put the public record types in their own module, or justify the growth.

### [NOTE] ContainerSandbox must satisfy the whole ReplaySandbox protocol

The protocol has `tree`, `home`, `output_dir`, `identity`, `keep`, `producer_env` and `checkout_branch` (lines 65-81), plus `start_sha` from Task 11. Tasks 15–16 name `identity`, `producer_env`, `checkout_branch` and `start_sha`, but not `keep`, `tree`, `home` or `output_dir`. Add them to Task 16.

### [NOTE] Tasks 15 and 16 have no tests of their own

Tasks 15 and 16 end with pyright only. Task 17 (line 225) follows immediately and carries their tests, which meets the test-with order. Say so explicitly, or move the enter-failure tests into Task 15.

### [NOTE] The tool-link step must come before confinement entry points are computed

`BenchmarkSandbox.producer_env` links the tools, then computes the entry points from `home/bin` (lines 186-193, and `_confine_producer` at lines 196-200). Task 12 (line 172) moves both into `producer_environment` and `confine_producer` without an order. Say that the caller links first, then computes the entry points.

### [NOTE] The package-index URL matcher is unspecified

`names_repository` matches only `<owner>/<repo>` segments (lines 131-137). Task 29 (line 344) requires a package-index URL naming the distribution, which needs a new matcher. The task does not describe one. `uv run --with` also needs `run` added to `_installs_or_runs` (lines 189-200), which the task does not mention.

### [NOTE] Pinned lists are covered by the file's rule, not by Task 8's list

Two existing pins will change: the full `ProducerOutcome` value list (line 241) and `len(GradeAbsence) == 11` (tests/benchmark/test_grade_identity.py:60). Task 8 does not name them, but the file's rule at line 41 covers pinned counts and sets. No change to the plan is needed; Task 8 should simply extend them.

### Run Digest

- Response length: 31714 chars
- Response is newline-free: no
- Tool calls made: 104
- Tool calls failed: 0
- Stop reason: end_turn
- Output budget: backend default
- System prompt: preset+append
- Settings sources: none
- Reasoning characters: 0
- Effort: xhigh
- Turns: 105
- Tokens — prompt / cached / cache write / completion / reasoning: 10442971 / 10102862 / 340011 / 226519 / not computed
- Duration: 964.8 s
- Cost: $1.26 (provider)
- `## Summary` located: yes
- `## Findings` located: yes
- Finding-shaped matches — whole response: 19
- Finding-shaped matches — inside fences: 0
- Finding-shaped matches — in findings section: 19
- Finding-shaped matches — surviving validation: 19

## Resolution

- [CONCERN] Task 4's cf rule keys on the step config: decided. A review's slice is now its own step config's `slice` only. The review step (and the `fix` step's review) always writes `slice`, `None` when absent, so a pipeline `slice` param no longer reaches a slice-less review and the cf rule is exact. Recorded in Task 1 (D4, Test Cases) and Tasks 4–5, with a test.
- [CONCERN] RUN_START_HEAD is recorded on every invocation: decided. A new reserved `RUN_FIRST_HEAD` is set only when the run's params lack it, so a resume keeps the fresh run's head. The review default uses it and `RUN_START_HEAD` is unchanged. Recorded in Task 1 (D4, Test Cases) and Task 4, with a resume test.
- [CONCERN] Task 27 leaves out the producer branch checkout: fixed. `run` calls `sandbox.checkout_branch(PRODUCER_BRANCH)` before writing the issue file, and the test asserts the checkout comes before dispatch.
- [CONCERN] The public-set flag has no path to the sweep call: decided. Public paths receive `partial(sweep_benchmark_orphans, containers=True)`, which keeps the two-argument `OrphanSweep` shape. `RunServices.container_sweep` is used by a run whose set holds public cases, `PublicImportDeps` gains the sweep, and grade uses the container sweep. Fix and slice paths and their patched tests are unchanged (Task 1 D5, Tasks 19–22, 30, 33).
- [CONCERN] A stage directory has no lock during steps 2–3: fixed. `_write_lock` is extracted to `write_sandbox_lock` (Task 13). Enter step 1 calls it before any docker call, and failure cleanup removes the lock last. Task 18 adds a test that the lock exists at `docker create`. Also recorded in Task 1 (D5).
- [CONCERN] PublicGrade has no benchmark link: fixed. `PublicGrade` gains `benchmark_id`, `grades_for` matches it exactly, and grades are looked up by the replay-id-plus-grader-digest id. There are tests for a shared replay-id prefix (Task 9) and for retry leaving another benchmark's grades (Task 32). Also recorded in Task 1 (D8).
- [CONCERN] Task 19 has no test for the harness failure paths: fixed. Import (now Task 20) gains a test for gold timeout and harness failure (each a WARNING, not stored). The sandbox-failure test now names its WARNING, and container-sandbox case 5 (now Task 18) names a WARNING.
- [CONCERN] Task 10's fixture capture has no route when the image or Docker is missing: fixed. A missing image is pulled first, and missing Docker or `uv` is a `BLOCKED:` line naming it. `editable_distributions` is now `editable_distributions_command()` plus `parse_editable_distributions(stdout, workdir)`, run through `ContainerSandbox.container_output`, which uses the relay's shared `exec_argv` (Tasks 11, 14, 17, 20).
- [CONCERN] Task 14's fallback widens confinement: fixed. The socket-allowance fallback is removed. A refused relay socket is now a `BLOCKED:` stop (now Task 15), as the design's stop rule requires.
- [CONCERN] Task 7 has no commit marker: fixed. Added `fix: correct defects found in walkthrough step 8` after Task 7. If nothing was fixed, the commit is skipped and the check-offs go with the next one.
- [CONCERN] The file is overweight: fixed. Merged the public-only refusal into the arms task (now Task 23), the loop reviewer into the runner task (Task 27) and the report dispatch into the report task (Task 34). Split fixtures and export (Task 10) from the harness module (Task 11), and the leak rule changes (Task 28) from the leak source and planning check (Task 29). Tasks were renumbered: 37 tasks in 442 lines.
- [NOTE] Bumping LEAK_RULES_VERSION marks existing replays stale: no change. The stale count is the intended signal that replays scanned under older rules need a rescan.
- [NOTE] REVIEW_FAILED should be checked before COMMITTED: corrected. Task 25 now says "before `committed`".
- [NOTE] metrology/models.py is already 314 lines: no change. The file was over the limit before the slice, which Task 37's size check exempts, and the two record types follow the existing pattern there.
- [NOTE] ContainerSandbox must satisfy the whole ReplaySandbox protocol: no change. Task 16 already requires that it satisfy `ReplaySandbox`, and pyright enforces the full protocol.
- [NOTE] Tasks 15 and 16 have no tests of their own: no change. Their tests are the next task (now Task 18), which meets the test-with order.
- [NOTE] The tool-link step must come before entry points are computed: no change. `BenchmarkSandbox.producer_env` keeps today's order and must write the same confinement as before (Task 13 test).
- [NOTE] The package-index URL matcher is unspecified: no change. Task 28 states the behavior and its tests; the matcher's shape is an implementation detail.
- [NOTE] Pinned lists are covered by the file's rule: no change. The Context Summary's rule covers them, and Task 8 already says to extend the existing pins.
