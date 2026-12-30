---
docType: review
layer: project
reviewType: slice
slice: head-to-head-slice-comparison
conventionsSource: none
projectRules: [general.md]
project: squadron
verdict: FAIL
verdictSource: stated
sourceDocument: project-documents/user/slices/428-slice.head-to-head-slice-comparison.md
aiModel: claude-haiku-5-5
aiProfile: sdk
status: complete
dateCreated: 20261207
dateUpdated: 20261207
reviewedSha: b69afdb788b1aac8cdf0aa1e79a3c579ba271353
reviewedBlob: 5f4b77fe6f0169f13bbd5f3638f79a1b0854f55c
reviewedBlobCurrent: false
revision_number: 1
toolsGiven: [read_file, list_files, grep]
toolCallsMade: 74
injected:
  - key: input
    path: "project-documents/user/slices/428-slice.head-to-head-slice-comparison.md"
    chars: 46045
    sha256: 607f72209ee48ae35e4684f0b4de887821260e6689d84a3b87136bb60bf8ebcd
    whole: true
  - key: against
    path: "project-documents/user/architecture/420-arch.model-benchmark.md"
    chars: 38557
    sha256: 2fe42100eebf4e9258471eb8a3798ba3e2de25ce50f19210bbacd5388c98ab79
    whole: true
filesRead:
  - "src/squadron/data/pipelines/P6.yaml"
  - "src/squadron/data/pipelines/implement.yaml"
  - "src/squadron/metrology/slice_range.py"
  - "src/squadron/benchmark/slice_case_build.py"
  - "src/squadron/cli/commands/benchmark_slice.py"
  - "src/squadron/metrology/benchmark_models.py"
  - "src/squadron/metrology/slice_case_models.py"
  - "src/squadron/metrology/benchmark_store.py"
  - "src/squadron/replay/judge.py"
  - "src/squadron/replay/judging.py"
  - "src/squadron/benchmark/diff_pairs.py"
  - "src/squadron/benchmark/diff_judge_plan.py"
  - "src/squadron/benchmark/diff_judge.py"
  - "src/squadron/benchmark/diff_prompt.py"
  - "/Users/manta/.claude/projects/-Users-manta-source-repos-manta-squadron/31f686d0-421e-4b1a-b7d2-fe7343068af6/tool-results/toolu_01HKnzSA3Y6LUXttrCsNGfqx.txt"
  - "src/squadron/benchmark/report_rows.py"
  - "src/squadron/metrology/models.py"
  - "src/squadron/benchmark/replay_outcome.py"
  - "src/squadron/benchmark/replay_records.py"
  - "src/squadron/metrology/benchmark_replay_enums.py"
  - "src/squadron/benchmark/bench_plan.py"
  - "src/squadron/benchmark/slice_runner.py"
  - "src/squadron/pipeline/producer_only.py"
  - "src/squadron/pipeline/actions/commit.py"
  - "src/squadron/pipeline/control_params.py"
  - "src/squadron/pipeline/steps/phase.py"
  - "src/squadron/metrology/benchmark_replay_models.py"
  - "src/squadron/benchmark/public_grade_plan.py"
  - "src/squadron/metrology/grade_models.py"
  - "src/squadron/benchmark/public_runner.py"
  - "src/squadron/cli/commands/metrology_quality.py"
searches:
  - "list_files src/**/benchmark/*.py in ."
  - "list_files src/**/cli/commands/benchmark*.py in ."
  - "grep def record_slice_ranges|def resolve_store_dir|producer.only|--until|until in /Users/manta/source/repos/manta/squadron/src"
  - "grep revise-code|review-model|name: P6|id: P6|P6 in /Users/manta/source/repos/manta/squadron/src"
  - "list_files **/pipelines/**/*.yaml in /Users/manta/source/repos/manta/squadron/src"
  - "grep def record_slice_ranges|def record_slice_range in /Users/manta/source/repos/manta/squadron/src"
  - "grep def write_case_set|class RangeUnresolvedReason|NO_LANDING|no_landing|class CaseKind in /Users/manta/source/repos/manta/squadron/src"
  - "grep class PairOutcome|INCONSISTENT|INVALID|def combine|def judge_pair|def bradley|def bootstrap_mean_interval|def z_total|def is_test_side|class HarnessFailure|def harness_failure|def restore_test_files|def grader_commands_for|class RepoOption|RepoOption =|def make_sandbox_factory|def parse_source_ref|d\u2026 in /Users/manta/source/repos/manta/squadron/src"
  - "grep case_judgeable|harness_absent|OverSizeCase|judge_max_prompt_chars|class JudgeBudget|pairwise-diff-judge|def diff_pairs|def plan_diff|class DiffPair|PairKind|ORIGINAL_CONTESTANT|reference: in /Users/manta/source/repos/manta/squadron/src"
  - "list_files src/squadron/data/benchmark/*.md in /Users/manta/source/repos/manta/squadron"
  - "grep from squadron\\.benchmark\\.(fairness|python_fairness|python_boundary|python_injection|test_first|test_sets|trace_verdict|pytest_trace|qualify|qualify_sandbox|qualify_stages|qualify_survivors|qualify_types|file_states|diff_classify|fix_discovery|fix_case_candidate|fix_case_runner|case_build|issue_free\u2026 in /Users/manta/source/repos/manta/squadron"
  - "grep GradeMatrix|\\bCell\\b|ReferenceLookup|ConfigIdentity|build_matrix|Exclusion|PairwiseSection|TableSection in /Users/manta/source/repos/manta/squadron/src/squadron/benchmark"
  - "grep from squadron\\.benchmark\\.report_rows import|from squadron\\.benchmark\\.report_models import|from squadron\\.benchmark\\.grade_matrix import|from squadron\\.benchmark\\.pair_row import|from squadron\\.benchmark\\.grade_one import|from squadron\\.benchmark\\.fairness import in /Users/manta/source/repos/manta/squadron/src"
  - "grep class MetrologyRecord|record_type|RECORD_TYPE_|model_config|extra=|def iter_records|def load_record|WARNING|_logger.warning|logger.warning|skip in /Users/manta/source/repos/manta/squadron/src/squadron/metrology"
  - "grep def iter_records|def load_record|def _load_record|unreadable|except .*Validation|_logger\\.(warning|exception|error) in /Users/manta/source/repos/manta/squadron/src/squadron/metrology/store.py"
  - "grep class CheckpointKind|def run_outcome|LOOP_EXHAUSTED|loop_exhausted|AGENT_QUESTION|agent_question|awaits_human|pauses_answered|def classify|producer_failed|PRODUCER_FAILED|def refuse_changed_reviewer|def resolve_loop_reviewer|class ReviewLoopOutcome|REVIEW_LOOP|class ReplayArm|class Requalification|c\u2026 in /Users/manta/source/repos/manta/squadron/src"
  - "grep benchmark_id\\(|def key|config_key|\\.key\\b|replay_record_id\\(|record_exists|already|skip in /Users/manta/source/repos/manta/squadron/src/squadron/benchmark"
  - "grep typer\\.Option\\(|\"--max-cost|\"--run-id|\"--no-pause-hook|\"--dry-run|\"--instructions|\"--repo|\"--review-model|\"--judge-model|\"--samples|\"--max-cost-per-replay|\"--retry-harness|\"--from-step|\"--set\" in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands"
  - "grep typer\\.Option\\(|Option\\(\\s*$|\"--max-cost|\"--run-id|\"--no-pause-hook|\"--dry-run|\"--producer-only|\"--from\"|\"--param|\"-p\"|\"--model\"|\"-m\" in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/run.py"
  - "grep def producer_only_config|class ImplementStep|class ImplementStepType|review.*commit|commit.*review|PRODUCER_ONLY|producer_only|until in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline"
  - "grep commit|review|dispatch|def expand|def producer_only_config|class .*Step in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/steps/implement.py"
  - "grep name = \"implement\"|\"implement\"|class ImplementStep|producer_only_config in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/steps"
  - "grep class GradeResult|class ImplementationGrade|class ReferenceGrade|class PublicGrade|GradeResult\\b|def passed|hidden_|regression_|injection_|snapshot|review_|lint_|type_|suite_|test_edits|config_edits|suppress in /Users/manta/source/repos/manta/squadron/src/squadron/metrology"
  - "grep GradeResult|ImplementationGrade|ReferenceGrade|PublicGrade\\b|PublicGrade\\( in /Users/manta/source/repos/manta/squadron/src"
  - "grep \\.passed\\b|hidden_total|hidden_passed|hidden_failures|regression_failure_count|regression_selected|injection_clash|reviews\\b|\\.snapshot\\b|REFERENCE_FAILED|run_hidden|run_regression|baseline_node|GradeResult\\( in /Users/manta/source/repos/manta/squadron/src"
  - "grep grader_commands|hidden_tests=|superseded_tests=|excluded_tests=|hidden_fixtures=|BenchmarkCase\\.build\\( in /Users/manta/source/repos/manta/squadron/src"
  - "grep recorded|already_recorded|def plan_benchmark|recorded_ids|replays_for\\(|record_id in|in recorded in /Users/manta/source/repos/manta/squadron/src/squadron/benchmark"
  - "grep pytest_trace|qualification_repeats|QUALIFICATION_REPEATS|RepoOption|make_sandbox_factory|repo_root_for|copy_trace_plugin|def grader_commands_for|HarnessFailure|def harness_failure in /Users/manta/source/repos/manta/squadron"
  - "grep def resolve_store_dir|def open_store|def repo_root_for|merge-base|merge_base|fork_sha|def resolve_slice_landings|def _fork in /Users/manta/source/repos/manta/squadron/src"
  - "grep resolve_store|def repo_root_for|def open_store|fork_sha=|fork =|fork_sha\\b.*=|merge.base|\"merge-base\" in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep fork|merge in /Users/manta/source/repos/manta/squadron/src/squadron/metrology"
  - "grep report_support|slice_pipeline_grading|slice_qualify_support|from tests\\.benchmark|from \\.(report_support|slice_qualify_support) in /Users/manta/source/repos/manta/squadron/tests"
  - "grep largest_call_cost|observed_cost|judge_cost|JUDGE_COST_FLAG in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/benchmark_judge.py"
  - "grep ENVIRONMENT_FAILED|SandboxError|except .*SandboxError|environment_failed in /Users/manta/source/repos/manta/squadron/src/squadron/benchmark"
  - "grep ENVIRONMENT_FAILED|SandboxError|NO_RUN_STATE|def replay_one|pause|awaits_human|_requalified in /Users/manta/source/repos/manta/squadron/src/squadron/benchmark/replay_one.py"
  - "grep integration_target|read_integration_target|target_ref|def discover\\(|target:|target = in /Users/manta/source/repos/manta/squadron/src/squadron/benchmark/slice_discovery.py"
  - "grep def resolve_slice_landings|target: str|def _git\\( in /Users/manta/source/repos/manta/squadron/src/squadron/metrology/slice_range.py"
  - "grep record_slice_ranges\\(|slice_ranges_target|read_integration_target\\( in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep from squadron\\.benchmark|import squadron\\.benchmark in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline"
  - "grep from squadron\\.benchmark|import squadron\\.benchmark in /Users/manta/source/repos/manta/squadron/src/squadron/metrology"
  - "grep from squadron\\.benchmark|import squadron\\.benchmark in /Users/manta/source/repos/manta/squadron/src/squadron/metrology"
sectionsInDocument: 45
sectionsCovered: 45
effort: xhigh
turns: 75
promptTokens: 10457728
cachedTokens: 10063990
cacheWriteTokens: 393640
completionTokens: 190925
durationSeconds: 833.4
costUsd: 1.234556
costBasis: provider
runId: run-20261207-p4-22679571
squadronVersion: 0.25.2
findings:
  - id: F001
    severity: fail
    category: migration
    summary: "Migration plan deletes types the kept public report imports"
    location: "project-documents/user/slices/428-slice.head-to-head-slice-comparison.md:283"
  - id: F002
    severity: fail
    category: state
    summary: "Resumed runs silently reuse replays made under another prompt or config"
    location: "src/squadron/benchmark/bench_plan.py:71"
  - id: F003
    severity: concern
    category: state
    summary: "Skipped pairs have no record shape"
    location: "project-documents/user/slices/428-slice.head-to-head-slice-comparison.md:270"
  - id: F004
    severity: concern
    category: terminology
    summary: "\"Forfeit\" now means two things"
    location: "project-documents/user/slices/428-slice.head-to-head-slice-comparison.md:209"
  - id: F005
    severity: concern
    category: error-handling
    summary: "An unknown before-review result leaves its pair undefined"
    location: "project-documents/user/slices/428-slice.head-to-head-slice-comparison.md:196"
  - id: F006
    severity: concern
    category: walkthrough
    summary: "Walkthrough step 6 refuses on a clean run"
    location: "project-documents/user/slices/428-slice.head-to-head-slice-comparison.md:421"
  - id: F007
    severity: concern
    category: state
    summary: "A prune killed between set deletion and run deletion cannot be finished by a rerun"
    location: "project-documents/user/slices/428-slice.head-to-head-slice-comparison.md:168"
  - id: F008
    severity: concern
    category: migration
    summary: "The deletion and consumer lists miss code that reads removed fields or holds removed records"
    location: "project-documents/user/slices/428-slice.head-to-head-slice-comparison.md:285"
  - id: F009
    severity: concern
    category: tests
    summary: "Test support modules break and are not named"
    location: "project-documents/user/slices/428-slice.head-to-head-slice-comparison.md:287"
  - id: F010
    severity: concern
    category: alignment
    summary: "Comparability keys drop the config and grader identity the parent requires"
    location: "project-documents/user/slices/428-slice.head-to-head-slice-comparison.md:243"
    conflictsWith: "project-documents/user/architecture/420-arch.model-benchmark.md"
  - id: F011
    severity: concern
    category: alignment
    summary: "Review and snapshot signals are dropped beyond what the amendment decides"
    location: "project-documents/user/slices/428-slice.head-to-head-slice-comparison.md:224"
    conflictsWith: "project-documents/user/architecture/420-arch.model-benchmark.md"
  - id: F012
    severity: concern
    category: scope
    summary: "The first ranking's success criterion can be met with slices that score nothing"
    location: "project-documents/user/slices/428-slice.head-to-head-slice-comparison.md:372"
  - id: F013
    severity: concern
    category: error-handling
    summary: "A harness absence has no retry path"
    location: "project-documents/user/slices/428-slice.head-to-head-slice-comparison.md:270"
  - id: F014
    severity: concern
    category: scope
    summary: "The head-to-head measures the superseded reviewer"
    location: "project-documents/user/slices/428-slice.head-to-head-slice-comparison.md:186"
  - id: F015
    severity: concern
    category: integration
    summary: "The runner's argv drops the reviewer, and `--until` has no reserved key"
    location: "project-documents/user/slices/428-slice.head-to-head-slice-comparison.md:184"
  - id: F016
    severity: concern
    category: proportionality
    summary: "Edge-case prose repeats the Test Cases, and the report layout is printed three times"
    location: "project-documents/user/slices/428-slice.head-to-head-slice-comparison.md:183"
  - id: F017
    severity: note
    category: accuracy
    summary: "The commit action's `head` duplicates `sha`"
    location: "project-documents/user/slices/428-slice.head-to-head-slice-comparison.md:194"
  - id: F018
    severity: note
    category: accuracy
    summary: "D14's cause names do not match the outcome table"
    location: "project-documents/user/slices/428-slice.head-to-head-slice-comparison.md:269"
  - id: F019
    severity: note
    category: accuracy
    summary: "The quote shape cannot represent a partly found quote"
    location: "project-documents/user/slices/428-slice.head-to-head-slice-comparison.md:215"
  - id: F020
    severity: note
    category: alignment
    summary: "The shipped row's suite counts reflect the slice's own test edits"
    location: "project-documents/user/slices/428-slice.head-to-head-slice-comparison.md:223"
  - id: F021
    severity: note
    category: accuracy
    summary: "A sample count below the project count contradicts the \"at least two\" rule"
    location: "project-documents/user/slices/428-slice.head-to-head-slice-comparison.md:262"
  - id: F022
    severity: note
    category: integration
    summary: "The build's target ref is unspecified"
    location: "project-documents/user/slices/428-slice.head-to-head-slice-comparison.md:151"
  - id: F023
    severity: note
    category: tests
    summary: "The public `is_gradable` predicate is unstated"
    location: "project-documents/user/slices/428-slice.head-to-head-slice-comparison.md:203"
  - id: F024
    severity: note
    category: integration
    summary: "Non-SDK writers get no per-dispatch cap"
    location: "project-documents/user/slices/428-slice.head-to-head-slice-comparison.md:349"
  - id: F025
    severity: note
    category: alignment
    summary: "Per-pair records go against the parent's coarse-record rule"
    location: "project-documents/user/slices/428-slice.head-to-head-slice-comparison.md:338"
  - id: F026
    severity: note
    category: accuracy
    summary: "The Bradley-Terry fit's inputs are unstated"
    location: "project-documents/user/slices/428-slice.head-to-head-slice-comparison.md:245"
  - id: F027
    severity: note
    category: accuracy
    summary: "Two mechanisms decide a reviewer mismatch"
    location: "project-documents/user/slices/428-slice.head-to-head-slice-comparison.md:243"
  - id: F028
    severity: note
    category: accuracy
    summary: "\"Kept\" and the reinstall fields are unspecified"
    location: "project-documents/user/slices/428-slice.head-to-head-slice-comparison.md:222"
  - id: F029
    severity: note
    category: accuracy
    summary: "`report --json` has no shape"
    location: "project-documents/user/slices/428-slice.head-to-head-slice-comparison.md:300"
  - id: F030
    severity: pass
    category: alignment
    summary: "Principal decisions follow the 20261207 amendment"
    location: "project-documents/user/slices/428-slice.head-to-head-slice-comparison.md:146"
  - id: F031
    severity: pass
    category: accuracy
    summary: "Named existing code is as described"
    location: "project-documents/user/slices/428-slice.head-to-head-slice-comparison.md:71"
  - id: F032
    severity: pass
    category: architecture boundary
    summary: "No reverse dependency found"
    location: "project-documents/user/slices/428-slice.head-to-head-slice-comparison.md:90"
---

# Review: slice — slice 428

**Verdict:** FAIL
**Model:** claude-haiku-5-5

## Findings

### [FAIL] Migration plan deletes types the kept public report imports

Line 283 keeps `report_rows` and `pair_row` for the public report and deletes `GradeMatrix` and `Exclusion`. But `src/squadron/benchmark/report_rows.py:9-11` imports `Cell`, `GradeMatrix` and `ReferenceLookup` from `grade_matrix`, and `ConfigIdentity` from `report_models`, which line 283 also deletes. The public report uses only `mean_or_none` (`report_public.py:31`) and the `NO_VALUE` and `fmt_*` helpers (`report_public_render.py:7`), which live in that same module. Step 2 of the deletion order therefore cannot import. Fix: move the public helpers to a kept module, move `ConfigIdentity` out of `report_models`, and list both moves in the Migration Plan.

### [FAIL] Resumed runs silently reuse replays made under another prompt or config

`benchmark_id` hashes the set name and version, each config's alias, model, profile and configured effort, and the sample count (`bench_plan.py:71-74`). Replay record ids derive from it (`:87-99`), and a planned replay counts as recorded when its id already exists (`:160-162`, `:172`). Neither the pipeline prompt identity nor the squadron version is in either id. After a prompt edit or an upgrade, `sq benchmark run` reports every replay as "already recorded" and writes nothing new. The ranking then holds only pre-change replays, and nothing flags them. D11's rule that a differing record is "left out and counted as not comparable" (design line 243) cannot fire, because no record with the new identity is ever written. A changed reviewer is refused for loop-on replays (`public_runner.py:94-111`, which D5 reuses at line 186), but nothing equivalent covers the prompt. Fix: put prompt identity and reviewer alias in the benchmark id, or refuse a run whose identity differs from the stored replays of the same set, and say which in D5 and D11.

### [CONCERN] Skipped pairs have no record shape

D14 says a harness-absent replay's pairs "are recorded as skipped", and D11 counts skipped pairs apart from pending. No record holds that. `DiffJudgment` allows a forfeit only with outcome A, B or TIE and no calls (`src/squadron/metrology/slice_case_models.py:119-125`), and the Database section (lines 336-342) adds no skipped field or record. A skipped pair therefore looks pending, its case never becomes complete, and it drops out of every table without a count. Fix: give the pair record a skipped state with its cause, or derive skipped at report time from the replays' absence class, and say which.

### [CONCERN] "Forfeit" now means two things

Line 209 records an identical before/after pair as "a forfeit with outcome TIE". In the code a forfeit is a pair with no judge call because a side is absent, and a TIE forfeit means both sides are absent (`src/squadron/benchmark/diff_pairs.py:155-169`; `slice_case_models.py:36-37`). Line 210 says a forfeit "against a present side is a loss", and line 245 counts forfeits as a writer's row column, while line 249 lists "unchanged" separately. Identical-diff pairs would land in the forfeit column and under the loss rule. Fix: make "unchanged" its own state, and keep "forfeit" for absence.

### [CONCERN] An unknown before-review result leaves its pair undefined

D6 leaves `first_review_diff` as None and counts the replay as "unknown" (line 196). D8 still makes a before-review contestant for every replay (line 208), and D11 ranks a case only when no pair is pending (line 244). The design never says what the pair becomes. `src/squadron/benchmark/diff_pairs.py:115-116` raises `ValueError` for a committed replay with no diff, so an implementation that follows D8 halts the judge. One that skips the pair leaves it pending, and the case goes unranked. Fix: define the pair's state (skipped or unknown), count it, and make it non-pending.

### [CONCERN] Walkthrough step 6 refuses on a clean run

The first `judge --judge-model sol` has no stored judgments by `sol`, so the per-call figure can come only from `--judge-cost`. `_per_call_figure` refuses without it (`src/squadron/benchmark/diff_judge_plan.py:113-123`; the observed figure is read per alias at `src/squadron/cli/commands/benchmark_judge.py:155-157`). The command at line 421 does not pass `--judge-cost`. Fix: add `--judge-cost USD` to step 6, and say that the first judge of an alias needs it.

### [CONCERN] A prune killed between set deletion and run deletion cannot be finished by a rerun

D3 says a rerun finds dependent runs by "the missing case" (line 168). The test at line 455 covers a kill after the cases are deleted. It does not cover a kill after the case-set records are gone but before the runs and replays are. Those runs name a set that no longer exists, and a missing-case test cannot see them. The deletion order is never stated. Fix: state the order (cases, sets, runs, replays, judgments), treat a run whose case-set record is absent as a dependent, and add a test for that kill point.

### [CONCERN] The deletion and consumer lists miss code that reads removed fields or holds removed records

These are in neither the deleted list (line 283) nor the consumer list (line 285):
- `src/squadron/benchmark/grade_result.py:14-39` and `:94` build `GradeResult` from every removed field and read `passed`.
- `src/squadron/benchmark/grade_run.py:51-72` holds the hidden and regression state.
- `grade_budget.py:38` (the review budget), `grade_deps.py:125` (the reviews sidecar), and `src/squadron/metrology/benchmark_store.py:48-50` (the snapshot and review sidecars) serve the removed review and snapshot.
- `src/squadron/metrology/slice_case_store.py:115-128` (`write_over_size_case` and the slice-qualification listing) needs the new pair records.
- `src/squadron/metrology/grade_store.py:200-213` (`SampleSizeEstimate`) loses its writer when `grade_estimate` is deleted.
- `src/squadron/metrology/models.py:69,81,83,307,313,315` hold the legacy constants and envelope fields. D3 says the legacy names live only in `legacy_prune.py` (line 169), which these contradict.

Fix: list each, or state that it is removed with its record type.

### [CONCERN] Test support modules break and are not named

`tests/benchmark/report_support.py:12-13` imports `bench_report` and `report_models`. Two support modules for tests the design rewrites import it: `diff_judge_support.py:12` (behind `test_diff_judge_*`) and `pairwise_support.py:12`. `tests/benchmark/slice_pipeline_grading.py:16,26` imports `bench_report` and `grade_snapshot`. `tests/benchmark/test_paired_stats_estimate.py:15` imports the `separability` constants. Line 287 names none of these. Fix: name each, and say whether it is rewritten or deleted.

### [CONCERN] Comparability keys drop the config and grader identity the parent requires

The parent's "Results stay comparable over time" (line 99) requires each result to name the config (model, profile, effort sent, `tool_use`, `max_output_tokens`) and the grader identity, so a report compares only matching results. Line 243 compares only the case set version, reviewer alias, prompt identity and judge. `BenchConfig` carries configured effort, not effort sent, and no `tool_use` or `max_output_tokens` (`src/squadron/benchmark/bench_plan.py:47-55`). `GradeResult` stores no grader identity (`src/squadron/metrology/grade_models.py:257-297`). Fix: add these keys to line 243, or record in the design why the parent's list is narrowed.

### [CONCERN] Review and snapshot signals are dropped beyond what the amendment decides

Lines 224-225 remove the grading review and the 400 snapshot from grading, from `GradeResult` and from the report. The parent still lists both as reported signals: line 25 ("400 snapshot deltas", "then normalized code-review findings") and line 128 ("review findings"). The 20261207 amendment (lines 77-79) narrows only the report's objective signals to suite, lint and type counts, and names neither the snapshot nor the review. The design gives only "nothing reports them" as its reason. Fix: cite the amendment as the ratifying decision, or keep both measured and printed beside the ranking.

### [CONCERN] The first ranking's success criterion can be met with slices that score nothing

Line 372 requires "15 slices from at least two projects." The build takes any project (lines 48 and 122-125), and the sample draws round-robin with no language filter (line 262). Lines 355 and 517 say a non-Python case scores nothing in any writer's replay, and line 60 excludes non-Python projects from scope. A sample of 15 can therefore hold slices that score nothing, and the criterion passes without 15 scored slices. Fix: have the build or the sample draw only scorable projects, or define the criterion as 15 scored slices and state how it is checked.

### [CONCERN] A harness absence has no retry path

D14 makes a harness-caused absence permanent for its replay's pairs. The current `benchmark run` and `grade` take `--retry-harness` (`src/squadron/cli/commands/benchmark_run.py:291`, `benchmark_grade.py:259`), and `bench_runner.py:249-251` uses it to replan harness-absent replays. The design does not say whether the flag survives, and the API contract (lines 294-303) and the Test Cases omit it. Environment failures (install, network, registration) are routine, so without a retry one failure removes a replay's pairs for good. Fix: keep `--retry-harness` on `run`, and say so in D14 and the API contract.

### [CONCERN] The head-to-head measures the superseded reviewer

`P6`'s default review is the recipe `haiku-line-pass`, and its comment calls `haiku-xhigh` the previous gate (`src/squadron/data/pipelines/P6.yaml:8-14`). The design refuses recipes for slice sets (line 186). So every "effect of review" figure (line 247) and every review column measures the single-reviewer loop, which production no longer runs. The design says this nowhere in the report or its footer. Fix: state the limit in D5 and in the report, or extend `ReviewLoopOutcome` to a recipe.

### [CONCERN] The runner's argv drops the reviewer, and `--until` has no reserved key

Line 184 gives the runner's command without a reviewer, but line 186 says the reviewer is passed as `P6`'s `review-model` parameter. Without it the run uses `P6`'s default recipe, which the design refuses. The current argv (`src/squadron/benchmark/slice_runner.py:130-137`) passes `--producer-only`, which must be replaced. `--until` also needs a control key in `RESERVED_PARAMS` (`src/squadron/pipeline/control_params.py:40-50`), as `RUN_PRODUCER_ONLY` has (`:33`), so a user's `-p` cannot set it. Fix: add `-p review-model=R` to the argv and name the reserved key.

### [CONCERN] Edge-case prose repeats the Test Cases, and the report layout is printed three times

Cut these to their Test Cases lines:
- Line 183 (non-top-level step refusal) repeats line 441.
- Line 196 (missing head) repeats line 446.
- Lines 215-216 (lenient reply parsing, one-side quotes, whitespace) repeat lines 468-472.
- Line 212 (INVALID handling) repeats line 450.

Also cut the general repo rules restated in Patterns (line 276), the mitigation text that repeats lines 287 and 498 (lines 492-494), and the report layout, which is printed at lines 318-331 and restated at 300 and 427-429. Keep one copy. D10's "matters" key (line 233) is not in the parent, which asks only that the PM check picks and reasons (line 79). Cut it unless the PM asks for it.

### [NOTE] The commit action's `head` duplicates `sha`

The commit action already returns `sha` on a commit (`src/squadron/pipeline/actions/commit.py:233`). Its no-change returns (`:132-136`, `:163-167`) return no sha at all. Line 194 asks for a new `head` on every path, which needs a `rev-parse` on the early returns and duplicates `sha` on a commit. Fix: say that `sha` carries HEAD on every path.

### [NOTE] D14's cause names do not match the outcome table

D14 lists "crash" as writer-caused, but a run with no readable state is `NO_RUN_STATE`, which the table marks HARNESS (`src/squadron/benchmark/replay_outcome.py:48-50`). It lists "registration failed" as a harness class, but no such outcome exists. `replay_one.py:253` maps the registration `SandboxError` to `environment_failed`. D14 says the table decides, so correct the parenthetical lists.

### [NOTE] The quote shape cannot represent a partly found quote

Line 216 looks up each quoted line, but `JudgeReason` stores one `quote_a` and one `quote_a_found` flag (line 215; schema at line 339). A multi-line quote with some lines found has no value. "quotes found 96% of 1240" (line 330) does not say whether the unit is a line or a quote. Fix: store found per line, or define a quote as one line.

### [NOTE] The shipped row's suite counts reflect the slice's own test edits

The shipped code is measured with the start commit's test files restored (line 223). The slice's own test updates are therefore reverted, and the shipped row shows failures from them, which the design calls its "baseline." Line 248 prints "suite fail" beside the ranking, so the shipped and writer rows are not comparable on that column without a label. Fix: label the shipped suite counts as measured against the start tests, or measure shipped against its own tests.

### [NOTE] A sample count below the project count contradicts the "at least two" rule

With `--count 1` and two projects, line 262 cannot hold. No test or refusal covers it. Fix: refuse a `--count` below the project count.

### [NOTE] The build's target ref is unspecified

Line 151 reads slice indexes "at the repo's target ref," and `record_slice_ranges` takes a `target` (`src/squadron/metrology/slice_range.py:181-187`). The existing caller takes it from `load_context(cwd)` (`src/squadron/cli/commands/metrology_quality.py:63-65`). The design does not name the source, or the refusal when a `--repo` lacks one.

### [NOTE] The public `is_gradable` predicate is unstated

Today `is_gradable` tests only the absence class (`src/squadron/benchmark/public_grade_plan.py:99-105`), and `absence_and_detail` made any non-clean leak verdict harness, including `scan_unavailable` (`src/squadron/benchmark/replay_records.py:33-41`). After D7, a public `scan_unavailable` replay becomes gradable unless the predicate requires `NO_LEAK_DETECTED`. Line 476 tests only `leaked`. Fix: state the predicate, and add a public `scan_unavailable` test.

### [NOTE] Non-SDK writers get no per-dispatch cap

Line 349 says a later slice adds non-Claude writers "without new code." Non-SDK profiles are capped after each dispatch and report no cost (`src/squadron/benchmark/bench_plan.py:32-35`). A non-Claude writer's replay can therefore overshoot `--max-cost-per-replay`. Fix: state the bound for non-SDK profiles, or narrow the claim.

### [NOTE] Per-pair records go against the parent's coarse-record rule

The parent says records stay coarse, one per case run, because the store reads every file on every query (`project-documents/user/architecture/420-arch.model-benchmark.md:124`). `OverSizePair` and `JudgeCheck` are one record per pair (lines 211 and 236). `DiffJudgment` already is, from 426. Fix: state the record count at the first ranking's size, or make the over-size record per case.

### [NOTE] The Bradley-Terry fit's inputs are unstated

Line 245 gives a Bradley-Terry strength without saying which pairs enter the fit. `src/squadron/replay/bradley_terry.py:96-98` treats TIE and INCONSISTENT as ties and drops INVALID. The treatment of forfeits, skipped pairs and unknown pairs is not stated. Fix: list the inputs.

### [NOTE] Two mechanisms decide a reviewer mismatch

`refuse_changed_reviewer` refuses a changed reviewer at run time (`src/squadron/benchmark/public_runner.py:94-111`), and D5 reuses it. D11 also leaves out replays made under another reviewer as "not comparable," and Test Case line 457 covers that. The second path can only be reached by editing the store by hand. Fix: say which mechanism is authoritative.

### [NOTE] "Kept" and the reinstall fields are unspecified

Line 222 lists `producer_new_passed`, `producer_new_failed` and "kept" without defining "kept." `GradeResult` also stores `reinstalled` and `lockfile_sha256` (`src/squadron/metrology/grade_models.py:285-287`), which the parent requires the grader to record (`project-documents/user/architecture/420-arch.model-benchmark.md:107`). D9 neither keeps nor removes them. Fix: define "kept," and state whether the two fields stay.

### [NOTE] `report --json` has no shape

The API contract lists `report --json`, but D11 defines only the text form (lines 315-332). Fix: define the JSON fields, or drop the flag.

### [PASS] Principal decisions follow the 20261207 amendment

D1 (no filtering), D4 (fix cases removed), D7 (no re-qualification or leak removal), D8 (over-size per pair, shipped as a contestant), D10 (PM check) and D14 (harness absence drops pairs) match the parent's amendment (`project-documents/user/architecture/420-arch.model-benchmark.md:76-89`). The only conflicts are the two tagged above.

### [PASS] Named existing code is as described

Checked and correct: the `record_slice_ranges` signature (`src/squadron/metrology/slice_range.py:181-187`); `CaseKindRunner` and `ReplayArm.REVIEW_LOOP` (`benchmark_replay_enums.py:23-27`); `ReviewLoopOutcome` (`benchmark_replay_models.py:83-98`); `combine` and its INCONSISTENT and TIE rules (`replay/judge.py:44-58`); `bootstrap_mean_interval(values, seed)` (`paired_stats.py:72`); `JudgeBudget` (`diff_judge_budget.py:25`); `resolve_store_dir` (`metrology/store.py`); the five identity fields empty in every public case (`public_import.py:385-389`, so D2 holds); `revise-code` as a top-level loop in P6 (`P6.yaml:32-42`); the implement expansion of dispatch, review, checkpoint, commit (`steps/phase.py:273-312`, so D6's ordering holds); and the merge-landing fork rule (`slice_range.py:106-119`, so D1 holds).

### [PASS] No reverse dependency found

No module under `pipeline/` imports `benchmark/`, and the two `metrology/` hits are docstrings. The new modules the design places in `pipeline/` and `metrology/` therefore keep the dependency direction the parent sets.

### Run Digest

- Response length: 37339 chars
- Response is newline-free: no
- Tool calls made: 74
- Tool calls failed: 1
- Stop reason: end_turn
- Output budget: backend default
- System prompt: preset+append
- Settings sources: none
- Reasoning characters: 0
- Effort: xhigh
- Turns: 75
- Tokens — prompt / cached / cache write / completion / reasoning: 10457728 / 10063990 / 393640 / 190925 / not computed
- Duration: 833.4 s
- Cost: $1.23 (provider)
- `## Summary` located: yes
- `## Findings` located: yes
- Finding-shaped matches — whole response: 32
- Finding-shaped matches — inside fences: 0
- Finding-shaped matches — in findings section: 32
- Finding-shaped matches — surviving validation: 32
