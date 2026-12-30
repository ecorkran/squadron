---
docType: review
layer: project
reviewType: slice
slice: head-to-head-slice-comparison
conventionsSource: none
projectRules: [general.md]
project: squadron
verdict: CONCERNS
verdictSource: stated
sourceDocument: project-documents/user/slices/428-slice.head-to-head-slice-comparison.md
aiModel: claude-haiku-5-5
aiProfile: sdk
status: complete
dateCreated: 20261207
dateUpdated: 20261207
reviewedSha: 2d87902f7457ab2214640ede7e54f21c582ea7c5
reviewedBlob: 180f4a53a01e316e1953ab3bdb353d13c1976eef
reviewedBlobCurrent: false
revision_number: 2
toolsGiven: [read_file, list_files, grep]
toolCallsMade: 97
injected:
  - key: input
    path: "project-documents/user/slices/428-slice.head-to-head-slice-comparison.md"
    chars: 47908
    sha256: 17c72f400a461207f567089d3e506235e1972cc09e422b3d882e6fff7375530e
    whole: true
  - key: against
    path: "project-documents/user/architecture/420-arch.model-benchmark.md"
    chars: 38557
    sha256: 2fe42100eebf4e9258471eb8a3798ba3e2de25ce50f19210bbacd5388c98ab79
    whole: true
filesRead:
  - "src/squadron/benchmark/slice_case_build.py"
  - "src/squadron/metrology/slice_range.py"
  - "src/squadron/benchmark/slice_discovery.py"
  - "src/squadron/metrology/benchmark_models.py"
  - "src/squadron/pipeline/control_params.py"
  - "src/squadron/metrology/benchmark_replay_models.py"
  - "src/squadron/pipeline/run_outcome.py"
  - "src/squadron/benchmark/replay_outcome.py"
  - "src/squadron/benchmark/replay_one.py"
  - "src/squadron/benchmark/replay_review_loop.py"
  - "src/squadron/benchmark/case_runners.py"
  - "src/squadron/metrology/benchmark_replay_enums.py"
  - "src/squadron/benchmark/slice_runner.py"
  - "src/squadron/benchmark/replay_records.py"
  - "src/squadron/data/pipelines/P6.yaml"
  - "src/squadron/data/pipelines/implement.yaml"
  - "src/squadron/pipeline/steps/phase.py"
  - "src/squadron/pipeline/producer_only.py"
  - "src/squadron/pipeline/actions/commit.py"
  - "src/squadron/cli/commands/run_producer_only.py"
  - "src/squadron/benchmark/public_runner.py"
  - "src/squadron/benchmark/diff_pairs.py"
  - "src/squadron/replay/judge.py"
  - "src/squadron/benchmark/diff_judge.py"
  - "src/squadron/benchmark/diff_prompt.py"
  - "src/squadron/benchmark/diff_judge_plan.py"
  - "src/squadron/cli/commands/benchmark.py"
  - "src/squadron/cli/commands/benchmark_slice.py"
  - "src/squadron/cli/commands/benchmark_judge.py"
  - "src/squadron/cli/commands/benchmark_run.py"
  - "src/squadron/cli/commands/benchmark_grade.py"
  - "/Users/manta/.claude/projects/-Users-manta-source-repos-manta-squadron/d1306e8a-4524-41b8-beb4-e2c9b83261cf/tool-results/toolu_01YJQVBPAe5A6XYnopLBgTLE.txt"
  - "src/squadron/metrology/models.py"
  - "src/squadron/metrology/benchmark_store.py"
  - "src/squadron/metrology/store.py"
  - "src/squadron/benchmark/bench_refusals.py"
  - "src/squadron/benchmark/public_run_checks.py"
  - "src/squadron/data/pipelines/fix-reviewed.yaml"
  - "src/squadron/benchmark/production_deps.py"
  - "src/squadron/pipeline/actions/branch.py"
  - "src/squadron/benchmark/python_tree_files.py"
  - "src/squadron/cli/commands/metrology_quality.py"
  - "project-documents/user/architecture/420-slices.model-benchmark.md"
searches:
  - "list_files src/squadron/**/*.py in ."
  - "grep def record_slice_ranges|def resolve_store_dir|class CaseKindRunner|class ReplayArm|class ReviewLoopOutcome|def bootstrap_mean_interval|def combine|class JudgeBudget|def normalize\\b|def derive_project_id|def restore_test_files|class CheckpointKind|def run_outcome|def resolve_loop_reviewer|def refuse_\u2026 in src"
  - "list_files src/squadron/benchmark/**/*.py in ."
  - "list_files src/squadron/cli/commands/benchmark*.py in ."
  - "list_files src/squadron/metrology/*benchmark*.py in ."
  - "list_files src/squadron/metrology/slice_case*.py in ."
  - "list_files project-documents/user/**/*420-slices* in ."
  - "list_files **/P6*.yaml in /Users/manta/source/repos/manta/squadron"
  - "list_files **/{implement,fix,fix-reviewed}.yaml in /Users/manta/source/repos/manta/squadron/src"
  - "grep \"sha\"|SHA_OUTPUT|OUTPUT_SHA|outputs\\[.sha.\\]|def _commit|class CommitAction|def commit in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline"
  - "grep embedded|expand_implement|def .*review.*expand|\"checkpoint\" in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline"
  - "grep producer.only|RUN_PRODUCER_ONLY|producer_only_definition in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "list_files src/squadron/data/**/*judge*.md in ."
  - "grep squadron\\.benchmark\\.(fairness|python_fairness|python_boundary|python_injection|test_first|test_sets|trace_verdict|pytest_trace|qualify|qualify_sandbox|qualify_stages|qualify_survivors|qualify_types|file_states|diff_classify|fix_discovery|fix_case_candidate|case_build|issue_freeze|yield_report|yield\u2026 in /Users/manta/source/repos/manta/squadron"
  - "grep GradeMatrix|\\bExclusion\\b|REFERENCE_FAILED|CaseDrop|requalif|Requalif|RequalifyCache|case_drops|hidden_tests|hidden_fixtures|superseded_tests|excluded_tests|grader_commands|OverSizeCase|over_size_case|SliceQualification|FixQualification|CaseKind\\.FIX|FixCaseRunner|passed_property|run_hidden|run_regr\u2026 in /Users/manta/source/repos/manta/squadron/src"
  - "grep \\.passed\\b|GradeResult|absence_and_detail|is_gradable|_classify\\(|harness_absent|case_judgeable|absent_cases|judgeable in /Users/manta/source/repos/manta/squadron/src"
  - "grep GradeMatrix|\\bExclusion\\b|REFERENCE_FAILED|CaseDrop|requalif|hidden_|superseded_tests|excluded_tests|grader_commands|regression_|\\.passed\\b|GradeResult|absence_and_detail|is_gradable|harness_absent|judgeable|CaseKind\\.FIX|FixCaseRunner|SliceQualification|OverSize in /Users/manta/source/repos/manta/squadron/src/squadron/metrology/models.py"
  - "grep GradeMatrix|\\bExclusion\\b|REFERENCE_FAILED|CaseDrop|requalif|hidden_|superseded_tests|excluded_tests|grader_commands|regression_|\\.passed\\b|GradeResult|absence_and_detail|is_gradable|harness_absent|judgeable|CaseKind\\.FIX|FixCaseRunner|SliceQualification|OverSize in /Users/manta/source/repos/manta/squadron/src/squadron/metrology/grade_records.py"
  - "grep GradeMatrix|\\bExclusion\\b|REFERENCE_FAILED|CaseDrop|requalif|hidden_|superseded_tests|excluded_tests|grader_commands|regression_|\\.passed\\b|GradeResult|absence_and_detail|is_gradable|harness_absent|judgeable|CaseKind\\.FIX|FixCaseRunner|SliceQualification|OverSize in /Users/manta/source/repos/manta/squadron/src/squadron/benchmark/recall"
  - "grep GradeMatrix|\\bExclusion\\b|REFERENCE_FAILED|CaseDrop|requalif|hidden_|superseded_tests|excluded_tests|grader_commands|regression_|\\.passed\\b|GradeResult|absence_and_detail|is_gradable|harness_absent|judgeable|CaseKind\\.FIX|FixCaseRunner|SliceQualification|OverSize in /Users/manta/source/repos/manta/squadron/src/squadron/metrology/public_case_models.py"
  - "grep class MetrologyRecord|extra=|model_config|def read_envelope|def _load|def load_record|ValidationError|WARNING|_logger\\.warning in /Users/manta/source/repos/manta/squadron/src/squadron/metrology"
  - "grep def |_logger\\.(warning|error|exception) in /Users/manta/source/repos/manta/squadron/src/squadron/metrology/store.py"
  - "grep separability|POWER|SIGNIFICANCE|bench_report|report_models|report_support|slice_pipeline_grading|yield|slice_qualif|over_size|fix_qualif|OverSizeCase|SliceQualification|FixQualification|hidden_tests|superseded_tests|grader_commands|case_drops|CaseDrop|requalif in /Users/manta/source/repos/manta/squadron/tests"
  - "grep MULTIPLE_LANDINGS|BRANCH_CONTAINS_MERGES|NO_SLICE_PLAN|NO_REGRESSION|multiple_landings|branch_contains_merges|no_slice_plan_at_fork in /Users/manta/source/repos/manta/squadron"
  - "grep resolve_loop_reviewer|refuse_changed_reviewer in /Users/manta/source/repos/manta/squadron"
  - "grep ^from squadron|^import squadron in /Users/manta/source/repos/manta/squadron/tests/benchmark/pairwise_support.py"
  - "grep review-model|def loop_reviewer|loop_reviewer=|loop_reviewer\\s*=|resolve_loop_reviewer in /Users/manta/source/repos/manta/squadron/src"
  - "grep hidden_tests|hidden_fixtures|superseded_tests|excluded_tests|grader_commands|BenchmarkCase\\.build|BenchmarkCase\\( in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep \"enter\"|op == \"enter\"|def _enter|checkout -b|checkout -B|switch -c|already on|BranchOp in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline"
  - "grep ^\\s*(sol|sonnet|opus|fable|haiku)[a-z\\-]*\\s*=|^\\[aliases|\\[aliases\\.(sol|sonnet|opus|fable|haiku) in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep def is_gradable|def _classify|absence|AbsenceClass in /Users/manta/source/repos/manta/squadron/src/squadron/benchmark/public_grade_plan.py"
  - "grep def _classify|absence|AbsenceClass|leak in /Users/manta/source/repos/manta/squadron/src/squadron/benchmark/report_public.py"
  - "grep ^def |^class |^[A-Z_]+ =  in /Users/manta/source/repos/manta/squadron/src/squadron/benchmark/paired_stats.py"
  - "grep def replay_record_id|def config_key|def benchmark_id|arm in /Users/manta/source/repos/manta/squadron/src/squadron/benchmark/bench_plan.py"
  - "grep estimate_sample_count|PROJECTED_SAMPLE_COUNTS|MIN_SAMPLES_FOR_VARIANCE|from squadron.benchmark.paired_stats import|paired_stats import in /Users/manta/source/repos/manta/squadron"
  - "grep \"--dry-run\" in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/run.py"
  - "grep z_total|POWER|SIGNIFICANCE in /Users/manta/source/repos/manta/squadron/src/squadron/benchmark"
  - "grep class ProducerConfigRef|class PromptIdentity|class JudgeRef|class PairOutcome|class JudgePick|class JudgeCall|tool_use|max_output_tokens in /Users/manta/source/repos/manta/squadron/src/squadron/metrology/replay_models.py"
  - "grep class BenchConfig|tool_use|max_output_tokens|def bench_config|def producer_config_ref in /Users/manta/source/repos/manta/squadron/src/squadron/benchmark"
  - "grep GradeMatrix|\\bExclusion\\b|ReferenceLookup|\\bCell\\b|ConfigIdentity|from squadron\\.benchmark\\.grade_matrix import|from squadron\\.benchmark\\.report_rows import in /Users/manta/source/repos/manta/squadron/src"
  - "grep slice.ranges|slice_ranges|--target|target.*default|default.*target in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands"
  - "grep def open_store|def repo_root_for|resolve_store_dir|def load_context in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep 428 in /Users/manta/source/repos/manta/squadron/project-documents/user/architecture/420-slices.model-benchmark.md"
  - "grep head-to-head|Head-to-head|head to head|ranking|Ranking in /Users/manta/source/repos/manta/squadron/project-documents/user/architecture/420-slices.model-benchmark.md"
  - "grep \\*\\*\\((421|424|426|429|403|177)\\)|\\((421|424|426|429)\\)\\*\\* in /Users/manta/source/repos/manta/squadron/project-documents/user/architecture/420-slices.model-benchmark.md"
  - "grep ^\\d+\\. \\[[ x]\\] \\*\\*\\((42[0-9]|403|177)\\)|^\\d+\\. \\[[ x]\\] \\*\\*\\(4(21|24|26|29)\\)|^\\d+\\. \\[[ x]\\] \\*\\*\\(4[0-9]{2}\\) in /Users/manta/source/repos/manta/squadron/project-documents/user/architecture/420-slices.model-benchmark.md"
  - "grep \\[[ x]\\] \\*\\*\\((426|429|427)\\) in /Users/manta/source/repos/manta/squadron/project-documents/user/architecture/420-slices.model-benchmark.md"
  - "grep \\(426\\)|\\(429\\) in /Users/manta/source/repos/manta/squadron/project-documents/user/architecture/420-slices.model-benchmark.md"
  - "grep SampleSizeEstimate|sample_size_estimate|estimate_for|write_estimate|RECORD_TYPE_SAMPLE_SIZE|from squadron\\.benchmark\\.pair_row|import pair_row in /Users/manta/source/repos/manta/squadron/src"
sectionsInDocument: 45
sectionsCovered: 45
effort: xhigh
turns: 98
promptTokens: 11106590
cachedTokens: 10736407
cacheWriteTokens: 370081
completionTokens: 183200
durationSeconds: 791.9
costUsd: 1.24223
costBasis: provider
runId: run-20261207-p4-22679571
squadronVersion: 0.25.2
findings:
  - id: F001
    severity: concern
    category: integration
    summary: "Store and settings resolve from the first `--repo`, not the command's directory"
    location: "src/squadron/cli/commands/benchmark_common.py:36-39"
  - id: F002
    severity: concern
    category: correctness
    summary: "A usage-limit stop is charged to the writer"
    location: "project-documents/user/slices/428-slice.head-to-head-slice-comparison.md:189"
  - id: F003
    severity: concern
    category: state
    summary: "`--until` and the runner's own branch setup both run"
    location: "project-documents/user/slices/428-slice.head-to-head-slice-comparison.md:186"
  - id: F004
    severity: concern
    category: correctness
    summary: "A slice whose branch merged the target is rejected, but a test case calls it a case"
    location: "project-documents/user/slices/428-slice.head-to-head-slice-comparison.md:152"
  - id: F005
    severity: concern
    category: integration
    summary: "The reviewer helpers' move is incomplete, and the reviewer check reads the wrong pipeline"
    location: "project-documents/user/slices/428-slice.head-to-head-slice-comparison.md:104"
  - id: F006
    severity: concern
    category: integration
    summary: "The consumer list omits files that import names the design deletes"
    location: "project-documents/user/slices/428-slice.head-to-head-slice-comparison.md:287"
  - id: F007
    severity: concern
    category: testing
    summary: "The test lists leave tests that pin removed behavior or import deleted modules"
    location: "project-documents/user/slices/428-slice.head-to-head-slice-comparison.md:289"
  - id: F008
    severity: concern
    category: proportionality
    summary: "The deletions leave dead code the design keeps or creates, and the document carries overweight prose"
    location: "project-documents/user/slices/428-slice.head-to-head-slice-comparison.md:285"
  - id: F009
    severity: concern
    category: requirements
    summary: "The report omits turns and wall time"
    location: "project-documents/user/slices/428-slice.head-to-head-slice-comparison.md:250"
  - id: F010
    severity: concern
    category: uncategorized
    summary: "Cases are no longer identified by grader commands, which the architecture names as identity content"
    location: "project-documents/user/slices/428-slice.head-to-head-slice-comparison.md:160-163"
    conflictsWith: "project-documents/user/architecture/420-arch.model-benchmark.md"
  - id: F011
    severity: concern
    category: correctness
    summary: "Two writers absent in one pair has no defined outcome"
    location: "project-documents/user/slices/428-slice.head-to-head-slice-comparison.md:211"
  - id: F012
    severity: concern
    category: requirements
    summary: "\"Same pick\" is compared with the first call's pick, which is undefined for an inconsistent pair"
    location: "project-documents/user/slices/428-slice.head-to-head-slice-comparison.md:232-233"
  - id: F013
    severity: concern
    category: data-model
    summary: "Judge quotes are stored inline with no size bound"
    location: "project-documents/user/slices/428-slice.head-to-head-slice-comparison.md:216-217"
  - id: F014
    severity: concern
    category: integration
    summary: "The build's target ref is never named"
    location: "project-documents/user/slices/428-slice.head-to-head-slice-comparison.md:153"
  - id: F015
    severity: note
    category: integration
    summary: "Error text and a message name removed commands"
    location: "src/squadron/cli/commands/benchmark_run.py:99"
  - id: F016
    severity: note
    category: scope
    summary: "Non-Python projects are excluded in scope but accepted by the build"
    location: "project-documents/user/slices/428-slice.head-to-head-slice-comparison.md:60"
  - id: F017
    severity: note
    category: scope
    summary: "`--until`'s combinations with other run flags are undecided"
    location: "project-documents/user/slices/428-slice.head-to-head-slice-comparison.md:185"
  - id: F018
    severity: note
    category: scope
    summary: "\"The only destructive command\" is not accurate"
    location: "project-documents/user/slices/428-slice.head-to-head-slice-comparison.md:501"
  - id: F019
    severity: note
    category: integration
    summary: "The classifier needs the checkpoint kind through a private function"
    location: "project-documents/user/slices/428-slice.head-to-head-slice-comparison.md:189"
---

# Review: slice — slice 428

**Verdict:** CONCERNS
**Model:** claude-haiku-5-5

## Findings

### [CONCERN] Store and settings resolve from the first `--repo`, not the command's directory

The design says the store is "resolved from the directory the command runs in" (design line 75) and that settings are "read once, from the directory the command runs in" (line 259). The code does neither when `--repo` is given. `open_store(repo_root)` calls `resolve_store_dir(cwd=str(repo_root))`. The commands pass the first repo: `benchmark_judge.py:229` calls `services_factory(repos[0])`, `benchmark_grade.py:211` does the same, and `benchmark_run.py:231` passes the single `--repo`. `production_deps.py:228` and `grade_services.py:121-123` read the store and timeouts from `repo_root` too. So `run --repo squadron --repo amoeba` and a later `judge --repo amoeba --repo squadron` resolve different stores whenever `metrology.store_dir` or a benchmark setting differs between the two checkouts. Either name one root (the cwd) and thread it through these factories, or correct both claims.

### [CONCERN] A usage-limit stop is charged to the writer

D5 says every pause kind except `agent_question` and `awaits_human` is "classified as today". A usage-limit pause (`CheckpointKind.USAGE_LIMIT`, `src/squadron/pipeline/run_outcome.py:162-163`) is not answered. `classify_producer_run` then falls through to `PRODUCER_FAILED` (`src/squadron/benchmark/replay_outcome.py:183-204`), which maps to `AbsenceClass.CONFIG` (`replay_outcome.py:56`). The writer forfeits its pairs. Line 502 says the first ranking runs for many hours, probably on one shared account. A limit reached mid-ranking would then charge whichever writer was running. The PM ruling (line 271-272) names only the config and harness lists, and neither includes a usage limit. Classify it as harness, or pause and resume after `resets_at`, and add a Test Cases line for it.

### [CONCERN] `--until` and the runner's own branch setup both run

D5 runs `sq run P6 <index> --until revise-code`. That run includes `branch: enter`, which calls `enter_slice_branch` (`src/squadron/pipeline/actions/branch.py:114-117`) and refuses a dirty tree in preflight (`branch.py:64-76`). The runner still calls `_enter_slice_branch` before the run (`src/squadron/benchmark/slice_runner.py:121`, `165-178`), which checks out the slice branch and, when detached, a `benchmark-base-*` branch. The design does not say whether the runner's setup is removed or kept, or what `branch: enter` will see as its target. Name one owner for the branch, and delete `_enter_slice_branch` and `BASE_BRANCH_PREFIX` if `branch: enter` takes over.

### [CONCERN] A slice whose branch merged the target is rejected, but a test case calls it a case

D1 sets a merge landing's fork to `merge-base(target, tip)`, which is correct for the diff. D1 also requires the design and task files at that fork (line 151). When the branch merged the target after writing its design, the merge-base is the target commit at the time of that merge. The design file lives only on the branch, so it is absent there, and the slice is rejected `no_design_at_fork`. Test Cases line 417 expects "Slice whose branch merged the target → a case". Both cannot hold. Decide the start for such a slice (for example, the branch's original fork from the reflog), or change line 417 to the rejection.

### [CONCERN] The reviewer helpers' move is incomplete, and the reviewer check reads the wrong pipeline

Two problems. First, `LoopReviewer`, `MODEL_JOIN` and the classifier type stay in `public_runner.py` (lines 50-58), and that module imports `replay_review_loop` (line 28). Moving `resolve_loop_reviewer` and `refuse_changed_reviewer` alone creates an import cycle, and the design does not say these types move. Second, `check_loop_reviewer` (`src/squadron/benchmark/public_run_checks.py:33-45`) compares every loop replay against `services.loop_reviewer()`, which resolves `fix-reviewed`'s default (`public_runner.py:143-144`), not P6's. Both default to `haiku-line-pass` today, so nothing fails now. If P6's default changes, the check does not notice. D11's comparability list (line 243) also omits the review-loop reviewer, so records from two reviewers mix silently in the report. Resolve the reviewer per pipeline the case uses, move `LoopReviewer` with the functions, and add the reviewer identity to D11's comparability fields.

### [CONCERN] The consumer list omits files that import names the design deletes

Files that import deleted names and are not listed:
- `src/squadron/metrology/models.py:40,307,313,315`: the envelope imports `SliceQualification` and `OverSizeCase` and has the fields `fix_qualification`, `slice_qualification` and `over_size_case`.
- `src/squadron/benchmark/public_run_checks.py:11`: imports `refuse_changed_reviewer`, which D5 moves.
- `src/squadron/benchmark/bench_refusals.py:14,57`: imports `issue_number` from the deleted `fix_case_candidate`.
- `src/squadron/cli/commands/benchmark_grade.py:18`: imports `latest_grader` from the deleted `bench_report`. The head-to-head report needs it, so the design must say where it goes.
- `src/squadron/metrology/grade_store.py:195-219` and `grade_records.py:120`: the estimate record and its methods (see the dead-code finding below).

`benchmark_models.py` holds `FixQualification`, `CandidateRejection`, `TestRejection`, `HiddenTestVerdict` and `fix_qualification_record_id`. Only `QualificationOutcome` is still used, by the public path. The design names only `FixQualification`-style deletions implicitly. List each one.

### [CONCERN] The test lists leave tests that pin removed behavior or import deleted modules

These files are in neither the delete list nor the rewrite list:
- `tests/benchmark/test_slice_discovery.py:90-109` pins `MULTIPLE_LANDINGS` and `BRANCH_CONTAINS_MERGES`, which D1 removes.
- `tests/benchmark/test_paired_stats_estimate.py:9-15` imports `POWER` and `SIGNIFICANCE` from `separability`, and `estimate_sample_count` from `paired_stats`.
- `tests/cli/test_benchmark_report.py:15,17` imports the deleted `bench_report_render` and `report_models`.
- `tests/cli/test_benchmark_slice_build.py:18` imports the deleted `python_fairness`.
- `tests/benchmark/test_public_runner.py:32-33,245,253` calls `resolve_loop_reviewer` and `refuse_changed_reviewer` with signatures D5 changes.
- `tests/benchmark/report_support.py:12-13` and `slice_pipeline_grading.py:16,28` import the deleted `bench_report`. The design's rule ("updated where they build a removed field") does not cover a deleted import.

Name each file as deleted or rewritten.

### [CONCERN] The deletions leave dead code the design keeps or creates, and the document carries overweight prose

- `paired_stats.estimate_sample_count`, `PROJECTED_SAMPLE_COUNTS` and `MIN_SAMPLES_FOR_VARIANCE` (`src/squadron/benchmark/paired_stats.py:22-27,161-190`) have one production caller, `grade_estimate`, which the design deletes. `z_total` has one use, inside the estimator (`paired_stats.py:175`). Moving `z_total` into `paired_stats` (line 285) keeps dead code alive. Delete the estimator, `z_total`, `SampleSizeEstimate`, `grade_store.write_estimate`/`estimate_for`/`latest_estimate`, the envelope field `sample_size_estimate` (`metrology/models.py:312`) and its record type. "Deletion is real" (line 278) requires it.
- D3's "Until it runs" paragraph (line 173) restates Test Cases lines 421, 422 and 442. Cut the paragraph and keep the lines.

### [CONCERN] The report omits turns and wall time

The architecture's Breakdown principle (`420-arch.model-benchmark.md` line 128) requires pass rate, regressions, check deltas, review findings, pairwise strength, cost, turns and time side by side, with n and paired intervals. The Overview (line 25) says the same. D11 lists cost per slice only. The replay records already hold `turns` and `wall_seconds` (`src/squadron/metrology/benchmark_replay_models.py`, `ImplementationReplay`). Add turns and wall time, mean with n, to the beside section.

### [CONCERN] Cases are no longer identified by grader commands, which the architecture names as identity content

The architecture says "A case is identified by its content (start commit, task text, hidden and superseded test sets, grader commands)" (line 122). D2 removes all five test-set and grader fields from the model and says grader commands move to the adapter (line 163). The 20261207 amendment removes only the hidden set (line 76). D2 gives its reasons, but it does not say line 122 is amended for grader commands and superseded tests. Either state that amendment in the design and propose the edit, or keep grader commands in the identity.

### [CONCERN] Two writers absent in one pair has no defined outcome

`forfeit_for` returns `TIE` when both sides are absent (`src/squadron/benchmark/diff_pairs.py:155-169`). D8 says a writer-caused absence "forfeits its pairs as a loss" and that a present side wins, and it says nothing about two absent writers. Two writers hitting `cost_cap` or `no_commit` on the same slice is a normal event at a per-replay cap. Under D8's wording each absent writer loses to the other, which the stored `TIE` contradicts. Pick one outcome and add a Test Cases line.

### [CONCERN] "Same pick" is compared with the first call's pick, which is undefined for an inconsistent pair

D10 draws pairs "the judge decided with two calls", which includes `INCONSISTENT` and `TIE` pairs (line 232, and the combine rule at line 213). It then shows "the first call's pick" and asks whether the PM "would make the same pick" (line 233). An inconsistent pair has no pick (`src/squadron/replay/judge.py:44-58`). The report's headline figure, "how often the PM agreed with the pick" (line 237), therefore has an undefined comparator. Draw only pairs with a pick, or compare against the pair outcome and state how a tie counts.

### [CONCERN] Judge quotes are stored inline with no size bound

Each `JudgeReason` stores `quote_a` and `quote_b` as full lines on every `DiffJudgment`, for two calls and up to five reasons (also schema line 322). Nothing bounds them. The architecture says records stay coarse because the store reads every file on every query (`420-arch.model-benchmark.md` line 124), and that inline text stays short (line 188). The codebase has a precedent: `LeakHit.excerpt` is capped and raises when over the limit (`src/squadron/metrology/benchmark_replay_models.py:34-35,45-52`). Set per-quote and per-reason bounds, and refuse or count an over-bound quote rather than shortening it.

### [CONCERN] The build's target ref is never named

D1 calls `record_slice_ranges(indices, repo_root, target, ...)` (line 71) and "the repo's target ref" (line 153). The API has no `--target` (line 296), and the design does not say where the value comes from. The existing `sq metrology slice-ranges` takes it from `load_context(cwd).target` (`src/squadron/cli/commands/metrology_quality.py:63-65`). Walkthrough step 2 (lines 380-382) runs the build with no target. Name the source the build uses.

### [NOTE] Error text and a message name removed commands

The "no case set" error says "build one with `sq benchmark fix-cases build`", and D4 removes that command. `benchmark_grade.py:171-175` says the kept sandbox "holds the reference's hidden tests". Both messages change in the consumer pass.

### [NOTE] Non-Python projects are excluded in scope but accepted by the build

Line 60 excludes projects that are not Python, as the plan does (`420-slices.model-benchmark.md` line 265). The build (D1) checks only git, so a non-Python repo produces cases that always end `environment_failed`, and D13's round-robin then spends sample slots on them (line 338 accepts this). Refuse or skip such projects in the build, with a printed reason.

### [NOTE] `--until`'s combinations with other run flags are undecided

`--producer-only` refuses `--from`, `--item` and `--flagged` (`src/squadron/cli/commands/run_producer_only.py:40-61`). D5 refuses only `--until` with `--producer-only`. State whether `--until` refuses or accepts the same flags.

### [NOTE] "The only destructive command" is not accurate

`run --retry-harness` deletes replay records (line 245, `delete_harness_replays`). Correct the sentence.

### [NOTE] The classifier needs the checkpoint kind through a private function

`_checkpoint_kind` is private (`src/squadron/pipeline/run_outcome.py:159`). The public `checkpoint_document` returns the kind as a string inside a dict (line 126). D5 says the kind is used "never by text", so name the public accessor that returns `CheckpointKind`. `classify_producer_run` has no path from state to kind today.

### Run Digest

- Response length: 31070 chars
- Response is newline-free: no
- Tool calls made: 97
- Tool calls failed: 0
- Stop reason: end_turn
- Output budget: backend default
- System prompt: preset+append
- Settings sources: none
- Reasoning characters: 0
- Effort: xhigh
- Turns: 98
- Tokens — prompt / cached / cache write / completion / reasoning: 11106590 / 10736407 / 370081 / 183200 / not computed
- Duration: 791.9 s
- Cost: $1.24 (provider)
- `## Summary` located: yes
- `## Findings` located: yes
- Finding-shaped matches — whole response: 19
- Finding-shaped matches — inside fences: 0
- Finding-shaped matches — in findings section: 19
- Finding-shaped matches — surviving validation: 19

## Resolution

- Store and settings resolve from the first `--repo`: changed. D12 now makes the command's directory the one root for the store and settings; `open_store` and the service factories stop taking the first `--repo`. Test case added.
- A usage-limit stop is charged to the writer: changed. D5 adds the outcome `usage_limit`, a harness absence (D14); the run stops and prints the reset time, and `--retry-harness` reruns it. Test case added.
- `--until` and the runner's own branch setup both run: changed. D5 names `branch: enter` as owner of the slice branch; the runner keeps only the base branch for a detached sandbox. Test case added.
- A slice whose branch merged the target: changed the Test Cases. The case holds when the design and task file were on the target before the merge; a design written on the branch is `no_design_at_fork`.
- The reviewer helpers' move is incomplete: changed. `LoopReviewer`, `MODEL_JOIN` and the classifier type move with the functions; `check_loop_reviewer` resolves per the case kind's pipeline; D11's comparability names the reviewer. Test case added.
- The consumer list omits files: changed. Added `metrology/models`, `grade_store`, `grade_records`, `public_run_checks`, `benchmark_common`; `latest_grader` moves to `grade_plan`; the `benchmark_models` deletions are listed by name.
- The test lists leave tests: changed. `test_paired_stats_estimate` is deleted; `test_slice_discovery`, `test_public_runner`'s reviewer tests, `tests/cli/test_benchmark_report`, `tests/cli/test_benchmark_slice_build`, `report_support` and `slice_pipeline_grading` are rewritten.
- Dead code and overweight prose: changed. The estimator, `z_total`, `SampleSizeEstimate`, the estimate store methods, record and envelope field are deleted, and `sample_size_estimate` joins D3's legacy types; D3's "Until it runs" paragraph is cut.
- The report omits turns and wall time: changed. Both are in D11's beside section, mean with n.
- Cases are no longer identified by grader commands: changed. D2 states the departure from the architecture and proposes the edit for the Project Manager. The architecture file is not edited.
- Two writers absent in one pair: changed. D8 keeps today's `TIE` forfeit for two writer-caused absences; a harness-absent side skips the pair. Test case added.
- "Same pick" on an inconsistent pair: changed. D10 draws only pairs whose two orders chose the same result.
- Judge quotes stored with no size bound: changed. D8 bounds reason text and each quote; an over-bound reason is not stored and is counted in `reasons_dropped`. Test case added.
- The build's target ref is never named: changed. D1 names each repo's `load_context(repo).target`. Test case added.
- [note] Error text names removed commands: no change. The messages change in the consumer pass; nothing in the design is wrong.
- [note] Non-Python projects accepted by the build: no change. Their cases are harness absences and score nothing (D14).
- [note] `--until` with other run flags: no change. A note; no wrong fact in the design.
- [note] "The only destructive command": changed. The claim is removed.
- [note] The checkpoint kind is behind a private function: no change. The task breakdown names the accessor.

