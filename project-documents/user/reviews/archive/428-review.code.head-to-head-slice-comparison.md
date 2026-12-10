---
docType: review
layer: project
reviewType: code
slice: head-to-head-slice-comparison
projectRules: [general.md, python.md, sql.md, testing.md]
project: squadron
verdict: CONCERNS
verdictSource: derived
sourceDocument: project-documents/user/slices/428-slice.head-to-head-slice-comparison.md
aiModel: haiku-line-pass
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20261209
dateUpdated: 20261209
reviewedSha: e9b012a207248c067e0addc945e33dfc77887e1e
reviewedBlob: 8182633046ae5fd46a05a54499bce927a25977b1
reviewedBlobCurrent: true
revision_number: 1
injected: []
filesRead:
  - "src/squadron/benchmark/h2h_report.py"
  - "src/squadron/benchmark/h2h_ranking.py"
  - "src/squadron/benchmark/h2h_measures.py"
  - "src/squadron/benchmark/h2h_pairs.py"
  - "src/squadron/benchmark/h2h_comparable.py"
  - "src/squadron/benchmark/h2h_footer.py"
  - "src/squadron/benchmark/h2h_report_models.py"
  - "src/squadron/benchmark/h2h_report_render.py"
  - "tests/benchmark/test_h2h_report.py"
  - "tests/benchmark/h2h_support.py"
  - "src/squadron/benchmark/diff_pairs.py"
  - "src/squadron/benchmark/paired_stats.py"
  - "src/squadron/replay/bradley_terry.py"
  - "src/squadron/metrology/grade_models.py"
  - "src/squadron/metrology/replay_models.py"
  - "src/squadron/cli/commands/benchmark_report_slice.py"
  - "src/squadron/metrology/slice_case_models.py"
  - "src/squadron/metrology/diff_sidecars.py"
  - "src/squadron/metrology/content_sidecars.py"
  - "src/squadron/metrology/grade_records.py"
  - "src/squadron/benchmark/grade_plan.py"
  - "src/squadron/cli/commands/benchmark_grade.py"
  - "src/squadron/benchmark/grade_checks.py"
  - "src/squadron/benchmark/legacy_prune.py"
  - "src/squadron/cli/commands/benchmark_prune.py"
  - "src/squadron/metrology/store.py"
  - "tests/benchmark/test_legacy_prune.py"
  - "src/squadron/metrology/slice_case_store.py"
  - "src/squadron/metrology/benchmark_replay_models.py"
  - "src/squadron/metrology/grade_store.py"
searches:
  - "list_files src/squadron/benchmark/h2h_*.py in /Users/manta/source/repos/manta/squadron"
  - "list_files tests/benchmark/*h2h*.py in /Users/manta/source/repos/manta/squadron"
  - "grep h2h|head.to.head|head_to_head in /Users/manta/source/repos/manta/squadron/src"
  - "grep ^def (bootstrap_mean_interval|compare_pair|pair_seed)\\b|^class (PairVerdict|PairOutcome)\\b|^def (fit|latest_grader|normalize|pairs_for|contestants_for|fmt_usd)\\b|^(NO_VALUE|NOT_MEASURED|FIRST_REVIEW_SUFFIX|REFERENCE_PREFIX)\\b|^class (Comparison|ContestantKind|Contestant|Pair)\\b in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep ^class (PairComparison|BTFit|Strength|BTStrength|CodeSnapshot|SnapshotMetric|SnapshotMeasurement|LanguageSnapshot|GradeResult|ReviewRecord|ImplementationGrade|ReferenceGrade|GraderIdentity|DiffJudgment|JudgeCheck|OverSizePair|ReasonMark|JudgeIdentity|JudgeRef|ImplementationReplay|ReviewLoopOutcome|B\u2026 in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep build_h2h_report|H2HInputs\\(|render_text|render_json|pair_state\\(|_state\\(|case_pair_views|build_footer\\( in /Users/manta/source/repos/manta/squadron"
  - "grep pair_state\\(|PairState\\.|build_h2h_report|H2HInputs\\(|case_pair_views|forfeit_for\\( in /Users/manta/source/repos/manta/squadron/src"
  - "grep def (get|diff_judgments_for|over_size_pairs_for|judge_checks_for|grades_for|reference_grades_for|slice_report_text)\\b|slice_report_text\\( in /Users/manta/source/repos/manta/squadron/src"
  - "grep snapshots\\s*[:=]|class .*Sidecar|diffs\\s*[:=] in /Users/manta/source/repos/manta/squadron/src/squadron/metrology"
  - "grep ^\\s+(absence|absence_class|outcome|review_loop|first_review_diff|reviewer_model|effort_sent|max_revisions|revisions_run|review_cost_usd|case_set|case_set_version|samples|configs|benchmark_id|leak_flagged|turns|wall_seconds|cost_usd|prompt|replay_id|grader|result|suite_failed|suite_errors|producer_ne\u2026 in /Users/manta/source/repos/manta/squadron/src/squadron/metrology"
  - "grep def _fail|raise MetrologyStoreError in /Users/manta/source/repos/manta/squadron/src/squadron/metrology/content_sidecars.py"
  - "grep leak_flagged|^\\s+(case_id|sample|config|diff|replay_id|case_id)\\s*:|def leak_flagged|class (ImplementationGrade|ReferenceGrade|ImplementationReplay|ReviewLoopOutcome)\\b in /Users/manta/source/repos/manta/squadron/src/squadron/metrology"
  - "grep normalize\\(|normalized_hash|diff_hashes|sha256\\( in /Users/manta/source/repos/manta/squadron/src/squadron/benchmark/diff_judge.py"
  - "grep hashes\\s*=|hashlib|\\.text\\.encode|_hash_map|def .*hash in /Users/manta/source/repos/manta/squadron/src/squadron/benchmark"
  - "grep sample\\s*=\\s*|range\\(1,\\s*.*samples|range\\(samples|for sample in range|sample=(index|i|s|n|number|sample_index)\\b in /Users/manta/source/repos/manta/squadron/src/squadron/benchmark"
  - "grep h2h|head.to.head|H2H in /Users/manta/source/repos/manta/squadron/src"
  - "grep RECORD_TYPE_BENCHMARK_CASE|RECORD_TYPE_BENCHMARK_RUN|RECORD_TYPE_CASE_SET|def delete_record|def record_location|def split_public in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep def test_|^class Test|public|PublicCase|BenchmarkCase in /Users/manta/source/repos/manta/squadron/tests/benchmark/test_legacy_prune.py"
  - "grep RECORD_TYPE_\\w+|record_type= in /Users/manta/source/repos/manta/squadron/src/squadron/metrology/public_case_store.py"
  - "grep line-length|line_length|select\\s*=|extend-select|E501 in /Users/manta/source/repos/manta/squadron"
  - "grep .{101,} in /Users/manta/source/repos/manta/squadron/src/squadron/benchmark"
  - "grep .{105,} in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep _REFUSED_ERRORS\\s*=|^from .* import .*Refusal|class .*Refusal in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/benchmark_grade.py"
  - "grep over_size|OVER_SIZE|oversize|snapshot|read_snapshot|review_findings|strength|reasons_dropped|over_size_limit|\\.low|\\.high|versus_next in /Users/manta/source/repos/manta/squadron/tests"
  - "grep h2h_measures|snapshot_values|h2h_ranking|build_ranking|h2h_render|render_text|h2h_report_render|h2h_footer in /Users/manta/source/repos/manta/squadron/tests"
  - "grep head-to-head|render_text|render_json|slice_report_text|sq benchmark report|\"report\" in /Users/manta/source/repos/manta/squadron/tests"
  - "grep def open_store|RepoOption|def _resolve|cwd|resolve\\(|parents in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/benchmark_common.py"
turns: 62
promptTokens: 3413228
cachedTokens: 3236234
cacheWriteTokens: 176938
completionTokens: 94175
durationSeconds: 417.5
costUsd: 0.449685
runId: run-20261209-p6-465828e8
squadronVersion: 0.25.4
findings:
  - id: F001
    severity: concern
    category: correctness
    summary: "Review-effect table silently drops before/after pairs that are over size or invalid"
    location: "src/squadron/benchmark/h2h_ranking.py:221-235"
  - id: F002
    severity: concern
    category: correctness
    summary: "A case whose writers all reproduce the shipped diff is dropped as incomplete with no reason"
    location: "src/squadron/benchmark/h2h_pairs.py:75-82"
  - id: F003
    severity: concern
    category: error-handling-observability
    summary: "Snapshot read is unguarded for schema errors, unlike the diff read beside it"
    location: "src/squadron/cli/commands/benchmark_report_slice.py:51-56"
  - id: F004
    severity: note
    category: test-debt
    summary: "Side-measure paths and ranking statistics have no assertions"
    location: "tests/benchmark/h2h_support.py:233"
  - id: F005
    severity: note
    category: documentation-drift
    summary: "Ranking header overstates the basis of the mean"
    location: "src/squadron/benchmark/h2h_report_render.py:53"
  - id: F006
    severity: note
    category: error-handling-observability
    summary: "Prune says \"Removed N of M\" with exit 0 when a planned record had already gone"
    location: "src/squadron/benchmark/legacy_prune.py:232-235"
  - id: F007
    severity: note
    category: type-contract-debt
    summary: "`_reader` has no return annotation"
    location: "src/squadron/cli/commands/benchmark_report_slice.py:42"
  - id: F008
    severity: pass
    category: correctness
    summary: "Judge and report agree on the diff sidecar key"
    location: "src/squadron/benchmark/h2h_pairs.py:70-72"
  - id: F009
    severity: pass
    category: correctness
    summary: "The three fixes in commit e9b012a2 are in place and tested"
    location: "src/squadron/benchmark/h2h_footer.py:103"
  - id: F010
    severity: pass
    category: correctness
    summary: "Prune cannot touch public benchmark records"
    location: "src/squadron/benchmark/legacy_prune.py:166-213"
---

# Review: code — slice 428

**Verdict:** CONCERNS
**Model:** haiku-line-pass

## Recipe

Recipe `haiku-line-pass`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh | review | haiku-xhigh | claude-haiku-5-5 | ok | 12 findings | $0.4479 |
| review haiku | review | haiku | claude-haiku-5-5 | ok | 1 findings | $0.0018 |
| dedupe haiku | dedupe | haiku | — | ok | no call | — |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| haiku-xhigh | test-debt | CONCERN | tests/benchmark/test_h2h_report.py:161-173 | The over-size path has no test, and a test name claims it does |
| haiku-xhigh | architectural-decay | CONCERN | src/squadron/benchmark/h2h_pairs.py:128-148 | Pair-state rules are restated in three places instead of one |
| haiku | test-debt | CONCERN | unverified | Most changed files were not available to review |

## Findings

### [CONCERN] Review-effect table silently drops before/after pairs that are over size or invalid

`review_effect` (h2h_ranking.py:194-218) counts a before/after pair only through `_effect_kind`, which returns `"ignored"` for every state except UNCHANGED, UNKNOWN and JUDGED. Before/after pairs can be OVER_SIZE, since `_state` (h2h_pairs.py:142-143) applies to them too. A judged before/after pair with an INVALID pick also falls through to `"ignored"` via `.get(..., "ignored")` at line 233. Neither case has a column, and the table has no note about them. The footer counts the same pairs in `pairs.over_size` and `pairs.invalid` (h2h_footer.py:26-36), so the review-effect row does not reconcile with the footer. Give over-size and invalid their own columns or a visible note, and remove the `"ignored"` fallback so an unexpected state fails loudly.

Reviewer: haiku-xhigh

### [CONCERN] A case whose writers all reproduce the shipped diff is dropped as incomplete with no reason

The reference hash comes only from judgments that have the shipped code as a side (`reference_hash`, lines 75-82). `_Hashes.of` returns that hash for the reference (lines 116-117), and `_state` marks a pair PENDING when either hash is None (lines 144-148). The judge writes no record for an unchanged pair (`pair_state`, diff_pairs.py:206-207). So if every writer's final is normalized-identical to the shipped code, and no writer forfeited the case, no judgment carries the reference hash. The reference pairs then read PENDING, `case_complete` fails (h2h_pairs.py:178), and the case appears only in `cases_incomplete` (h2h_footer.py:97). The docstring promises pending is "visibly, never silently" (h2h_pairs.py:9-10), but the footer names no pending pair for an incomplete case. Small slices where every writer reproduces the shipped change would hit this. No test covers it. Fix by recording the shipped normalized hash where the judge always writes it (the judge already computes it at diff_judge.py:119), or by listing the pending pairs of incomplete cases in the footer.

Reviewer: haiku-xhigh

### [CONCERN] Snapshot read is unguarded for schema errors, unlike the diff read beside it

`read_diff` (lines 43-49) turns a store error into a logged warning, and the report goes on. `read_snapshot` catches only `MetrologyStoreError`. `CodeSnapshot.model_validate_json` raises `pydantic.ValidationError` for a sidecar that no longer matches the model. That error propagates and aborts the whole report over a side measure. Catch `ValidationError` as well, log at WARNING with the sha, and return None, which the caller already renders as "not measured". Or document why this one must fail.

Reviewer: haiku-xhigh

### [NOTE] Side-measure paths and ranking statistics have no assertions

`read_snapshot` is stubbed to return None, so `snapshot_values` and the snapshot means in `_grade_columns` (h2h_measures.py:32-54, 62-84) never run under test. No test asserts the Bradley-Terry `strength`, the bootstrap interval `low`/`high`, `review_findings`, or `reasons_dropped`. The ranking tests check only order and means.

Reviewer: haiku-xhigh

### [NOTE] Ranking header overstates the basis of the mean

The header reads "mean score over ranked cases", but `RankingRow.mean` averages only the cases where that contestant has a scored pair (h2h_ranking.py:145-151; `RankingRow.cases` in h2h_report_models.py:55). A row whose `cases` count is below the ranked count is correct, but the header says otherwise. Reword it to "over the cases each contestant has a scored pair in".

Reviewer: haiku-xhigh

### [NOTE] Prune says "Removed N of M" with exit 0 when a planned record had already gone

`delete_record` returns False when the file is already gone (store.py:477-489). `apply_plan` then counts it as neither removed nor failed, so `_report` (src/squadron/cli/commands/benchmark_prune.py:56) prints a short count and exits 0 with no message. The end state is right, but the count is unexplained. Track "already gone" separately in `PruneOutcome` and report it.

Reviewer: haiku-xhigh

### [NOTE] `_reader` has no return annotation

The project rule is "Type hint all function signatures." Annotate it as `-> tuple[Callable[[str], bytes | None], Callable[[str], CodeSnapshot | None]]`.

Reviewer: haiku-xhigh

### [PASS] Judge and report agree on the diff sidecar key

The judge stores each normalized diff with `sidecars.put(diff.text.encode("utf-8"))` (diff_judge.py:119). The sidecar key is the sha256 of those bytes (`ContentSidecars.put`, content_sidecars.py:56-64). The report's `normalized_hash` hashes the same bytes, so `_Hashes.of` and `reference_hash` compare like with like.

Reviewer: haiku-xhigh

### [PASS] The three fixes in commit e9b012a2 are in place and tested

PM checks are filtered to ranked cases (h2h_footer.py:103; `test_a_check_of_a_case_that_is_not_ranked_is_not_counted`). The cost total is None when nothing was priced (h2h_measures.py:94-99; `test_cost_total_is_not_measured_when_no_replay_was_priced`). Reference grades with a different grader are listed as not comparable (h2h_comparable.py:191-199; `test_reference_grades_are_left_out_when_no_implementation_is_graded`).

Reviewer: haiku-xhigh

### [PASS] Prune cannot touch public benchmark records

`plan_prune` inspects only the legacy types, benchmark cases, case sets, runs, and the reference and implementation grade types. Public qualifications and grades use `RECORD_TYPE_PUBLIC_QUALIFICATION` and `RECORD_TYPE_PUBLIC_GRADE` (public_case_store.py:68, 108), which the plan never reads. `test_legacy_prune.py:129-130` seeds a public qualification as a record that must survive.

Reviewer: haiku-xhigh

### Run Digest

- Response length: 6590 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 62
- Tokens — prompt / cached / cache write / completion / reasoning: 3413228 / 3236234 / 176938 / 94175 / not computed
- Duration: 417.5 s
- Cost: $0.45
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
