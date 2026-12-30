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
reviewedSha: 0e4b31ffc79d377cb0c66ca2f1c67649d51a2d6b
reviewedBlob: 8182633046ae5fd46a05a54499bce927a25977b1
reviewedBlobCurrent: true
revision_number: 2
injected: []
filesRead:
  - "src/squadron/benchmark/h2h_report.py"
  - "src/squadron/benchmark/h2h_pairs.py"
  - "src/squadron/benchmark/h2h_measures.py"
  - "src/squadron/benchmark/h2h_comparable.py"
  - "src/squadron/benchmark/h2h_footer.py"
  - "src/squadron/benchmark/h2h_report_models.py"
  - "src/squadron/benchmark/h2h_ranking.py"
  - "src/squadron/benchmark/diff_pairs.py"
  - "src/squadron/benchmark/h2h_report_render.py"
  - "src/squadron/cli/commands/benchmark_report_slice.py"
  - "src/squadron/metrology/slice_case_models.py"
  - "src/squadron/metrology/snapshot_models.py"
  - "src/squadron/metrology/benchmark_replay_models.py"
  - "tests/benchmark/test_h2h_report.py"
  - "tests/benchmark/h2h_support.py"
  - "src/squadron/benchmark/diff_judge_plan.py"
  - "src/squadron/benchmark/report_public.py"
  - "tests/cli/test_benchmark_report.py"
  - "src/squadron/metrology/snapshot/lengths.py"
  - "src/squadron/benchmark/diff_judge.py"
searches:
  - "list_files src/squadron/benchmark/h2h_*.py in /Users/manta/source/repos/manta/squadron"
  - "list_files tests/benchmark/*h2h*.py in /Users/manta/source/repos/manta/squadron"
  - "list_files **/*slice_comparison* in /Users/manta/source/repos/manta/squadron/project-documents"
  - "grep build_h2h_report|H2HInputs|read_snapshot|SnapshotReader|read_diff|judge_alias= in /Users/manta/source/repos/manta/squadron/src"
  - "grep class PairOutcome|INCONSISTENT|INVALID|TIE = |class ProducerConfigRef|class PromptIdentity|class JudgeRef in /Users/manta/source/repos/manta/squadron/src/squadron/metrology"
  - "grep sample=|range\\(run\\.samples|range\\(samples|\\.samples\\)|samples \\+ 1|sample \\+ 1 in /Users/manta/source/repos/manta/squadron/src/squadron/benchmark"
  - "grep pair_state\\(|forfeit_for\\(|from squadron.benchmark.diff_pairs import|from squadron.benchmark.h2h_pairs import in /Users/manta/source/repos/manta/squadron/src"
  - "grep def (save|put|write|record|add|insert)_?\\w*|record_id|ON CONFLICT|UNIQUE|upsert|replace in /Users/manta/source/repos/manta/squadron/src/squadron/metrology/slice_case_store.py"
  - "grep ^def (fit|bootstrap_mean_interval|compare_pair|pair_seed|latest_grader|normalize)\\b|^class (Comparison|Strength|PairVerdict|Fit)\\w*|outcome.*INCONSISTENT|INCONSISTENT in /Users/manta/source/repos/manta/squadron/src"
  - "grep class BTFit|class PairComparison|strengths:|verdict:|    n: int in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep ^class (GradeResult|Suppression\\w*|ReviewSummary|ReviewFinding\\w*|SnapshotRef|GraderIdentity)\\b|^    (suppressions|reviews|severity_counts|snapshot|suite_failed|suite_errors|producer_new_passed|producer_new_failed|test_edit_count|config_edit_count|lint_total|type_total|noqa_source|noqa_test|type_ign\u2026 in /Users/manta/source/repos/manta/squadron/src/squadron/metrology"
  - "grep def get\\(|def snapshots|def diffs|class .*Sidecar\\w*Store|class \\w*Sidecar\\w* in /Users/manta/source/repos/manta/squadron/src/squadron/metrology"
  - "grep REPLAY_ID_PREFIX|def replay_id|def replay_record_id|implreplay- in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep ReplayArm|\\.arm\\b|arm= in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep slice_report_text|benchmark_report_slice|def _arms|ReplayArm\\.|replays_for|replays =  in /Users/manta/source/repos/manta/squadron/src/squadron/cli"
  - "grep is unreadable|sidecar .* is unreadable|read_snapshot|_reader\\(|slice_report_text|recorded twice|duplicate in /Users/manta/source/repos/manta/squadron/tests"
  - "grep snapshot_values|FILE_LENGTH_P90|COMPLEXITY_P90|FUNCTIONS_OVER_LIMIT|functions over limit|file length p90|snapshot=\\{|\\.snapshot\\[ in /Users/manta/source/repos/manta/squadron/tests"
  - "grep h2h_measures|is not in the store|read_diff=lambda|read_diff=\\s*None|diffs\\.get|missing.*diff|diff.*missing in /Users/manta/source/repos/manta/squadron/tests"
  - "grep snapshot in /Users/manta/source/repos/manta/squadron/tests/benchmark"
  - "grep FUNCTION_LENGTH|limit=None|max_function_lines is None|no_limit|limits_declared in /Users/manta/source/repos/manta/squadron/src/squadron/metrology/snapshot"
  - "grep _WRITTEN_STATES|PairState\\.UNCHANGED|reference_diff_for|diff_hashes|forfeit_judgment\\( in /Users/manta/source/repos/manta/squadron/src/squadron/benchmark"
  - "grep line-length|line_length|max-line in /Users/manta/source/repos/manta/squadron"
  - "grep ^.{101,}$ in /Users/manta/source/repos/manta/squadron/src/squadron/benchmark"
  - "grep ^.{105,}$ in /Users/manta/source/repos/manta/squadron/src/squadron/benchmark"
  - "grep normalized_hash|sha256\\(|hashlib|diff_hashes\\[|hashes\\[|def _hashes|put\\(normalize|normalize\\( in /Users/manta/source/repos/manta/squadron/src/squadron/benchmark"
  - "grep function_length_measurement\\(|absent=AbsenceReason|AbsenceReason\\.\\w+ in /Users/manta/source/repos/manta/squadron/src/squadron/metrology/snapshot"
turns: 50
promptTokens: 3908421
cachedTokens: 3708596
cacheWriteTokens: 199763
completionTokens: 97377
durationSeconds: 423.7
costUsd: 0.523658
runId: run-20261209-p6-465828e8
squadronVersion: 0.25.4
findings:
  - id: F001
    severity: concern
    category: correctness
    summary: "Snapshot column reports \"functions over limit 0\" for projects with no declared limit"
    location: "src/squadron/benchmark/h2h_measures.py:40-43"
  - id: F002
    severity: concern
    category: correctness
    summary: "Replays sharing a case, config and sample are silently collapsed on the h2h path"
    location: "src/squadron/benchmark/diff_pairs.py:174"
  - id: F003
    severity: concern
    category: correctness
    summary: "Side-measure cost total is a partial sum with no count"
    location: "src/squadron/benchmark/h2h_measures.py:94-99"
  - id: F004
    severity: concern
    category: correctness
    summary: "A case where every writer matches the shipped code can never be ranked"
    location: "src/squadron/benchmark/h2h_pairs.py:75-82"
  - id: F005
    severity: concern
    category: consistency-rot
    summary: "Outcome buckets are scattered string literals, so a rename silently zeroes a column"
    location: "src/squadron/benchmark/h2h_ranking.py:194-242"
  - id: F006
    severity: concern
    category: error-handling-observability
    summary: "`_effect_kind` falls back silently where `_credit` raises"
    location: "src/squadron/benchmark/h2h_ranking.py:235-242"
  - id: F007
    severity: note
    category: performance-resource
    summary: "Diff hashes are re-read and re-normalized for every pair"
    location: "src/squadron/benchmark/h2h_pairs.py:115-125"
  - id: F008
    severity: note
    category: type-contract-debt
    summary: "`_keep_judge` erases types, then `isinstance` recovers them"
    location: "src/squadron/benchmark/h2h_comparable.py:207-249"
  - id: F009
    severity: note
    category: correctness
    summary: "Footer limit label can name a stale limit"
    location: "src/squadron/benchmark/h2h_footer.py:88-89"
  - id: F010
    severity: note
    category: error-handling-observability
    summary: "Unreadable-sidecar warnings drop the cause"
    location: "src/squadron/cli/commands/benchmark_report_slice.py:56-61"
  - id: F011
    severity: note
    category: documentation-drift
    summary: "\"File length p90\" is a max of per-language p90s"
    location: "src/squadron/benchmark/h2h_measures.py:44-47"
  - id: F012
    severity: note
    category: error-handling-observability
    summary: "Judge checks are dropped silently when no judgments exist"
    location: "src/squadron/benchmark/h2h_comparable.py:239-241"
  - id: F013
    severity: pass
    category: error-handling-observability
    summary: "Snapshot reader's schema guard is specific, commented and tested"
    location: "src/squadron/cli/commands/benchmark_report_slice.py:56-61"
  - id: F014
    severity: pass
    category: correctness
    summary: "Sidecar hash contract agrees between judge and report"
    location: "src/squadron/benchmark/h2h_pairs.py:70-72"
  - id: F015
    severity: pass
    category: correctness
    summary: "A committed replay with no diff raises rather than going pending, and is tested"
    location: "src/squadron/benchmark/diff_pairs.py:128-129"
  - id: F016
    severity: pass
    category: correctness
    summary: "Sample numbering matches between judge, report and planner"
    location: "src/squadron/benchmark/h2h_pairs.py:168"
  - id: F017
    severity: note
    category: other
    summary: "Scope of the project-wide rules that could not be checked"
    location: "unverified"
---

# Review: code — slice 428

**Verdict:** CONCERNS
**Model:** haiku-line-pass

## Recipe

Recipe `haiku-line-pass`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh | review | haiku-xhigh | claude-haiku-5-5 | ok | 18 findings | $0.5218 |
| review haiku | review | haiku | claude-haiku-5-5 | ok | 2 findings | $0.0018 |
| dedupe haiku | dedupe | haiku | — | ok | no call | — |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| haiku-xhigh | architectural-decay | CONCERN | src/squadron/benchmark/h2h_pairs.py:128-148 | Pair-state rules are implemented three times |
| haiku-xhigh | test-debt | CONCERN | tests/benchmark/h2h_support.py:233 | The h2h tests never check snapshot measures or the missing-sidecar path |
| haiku | other | CONCERN | unverified | Diff content not available; review is unverified |

## Findings

### [CONCERN] Snapshot column reports "functions over limit 0" for projects with no declared limit

`snapshot_values` adds `len(measurement.over_limit)` for every present `FUNCTION_LENGTH` measurement. `function_length_measurement` (src/squadron/metrology/snapshot/lengths.py:128-141, called unconditionally at lengths.py:229) emits a present measurement with `over_limit=[]` when `limit` is None. Squadron has no default limit, so any project without `max_function_lines` shows `functions over limit 0.00 (n=k)`. That is the fabricated zero the module's own docstring forbids ("not measured is not zero"). Record the count only when `measurement.limit is not None`. Nothing in the test suite reads a snapshot value through the report (see the test-debt finding), so nothing catches this.

Reviewer: haiku-xhigh

### [CONCERN] Replays sharing a case, config and sample are silently collapsed on the h2h path

`pairs_for` does `by_config[...][contestant.sample] = contestant`, so a second replay with the same config identity and sample silently replaces the first. The h2h comparability step has no arm or duplicate check (src/squadron/benchmark/h2h_comparable.py:154-161). `case_complete` counts `(alias, sample)` as a set, so duplicates pass. Side measures still count both records (`_measures`, src/squadron/benchmark/h2h_report.py:140), so pairs and measures disagree. `report_public._index_samples` (src/squadron/benchmark/report_public.py:84-89) raises for this same condition, and the h2h path has no equivalent. Record ids carry the arm (bench_plan.py:87-99), but the benchmark id is derived from set, version, configs and samples only (benchmark_run.py:174). So one benchmark id can hold two arms' replays for the same case, config and sample. I have not reproduced this. The judge plan calls the same `pairs_for` (diff_judge_plan.py:201), so the guard belongs there.

Reviewer: haiku-xhigh

### [CONCERN] Side-measure cost total is a partial sum with no count

`cost_total` is the sum over priced replays only. The render (src/squadron/benchmark/h2h_report_render.py:90) prints `total $X` next to the replay count but no priced count. When some replays are unpriced, the total understates and reads as complete. The commit's stated purpose was to "surface unmeasured costs". The test at tests/benchmark/test_h2h_report.py:324-333 covers only the all-unpriced case. Return None when any replay is unpriced, or carry the priced count with the total.

Reviewer: haiku-xhigh

### [CONCERN] A case where every writer matches the shipped code can never be ranked

`reference_hash` reads the shipped hash only from a judgment or forfeit that has the shipped code as a side. The judge writes no record for `UNCHANGED` pairs (`_WRITTEN_STATES = {JUDGE, FORFEIT}`, diff_judge_plan.py:39). If every present writer's final diff normalizes identically to the shipped code, and no writer forfeited in that case, no record carries the shipped hash. Every writer-vs-shipped pair then stays PENDING (h2h_pairs.py:144-148) and the case is never ranked. The judge already has this hash (`judge_case` hashes every contestant including the reference, diff_judge.py:119). Persisting it would close the gap. The docstring documents the limit and the footer and log make it visible, so this is a design gap rather than a silent error.

Reviewer: haiku-xhigh

### [CONCERN] Outcome buckets are scattered string literals, so a rename silently zeroes a column

`_effect_kind` returns bucket names as literals (`"before"`, `"after"`, `"tie"`, `"unchanged"`, `"unknown"`, `"over_size"`, `"skipped"`, `"invalid"`), and `review_effect` looks them up again by the same literals in a `defaultdict(int)` (lines 209-219). A rename on one side makes the column read 0 with no error. The project rule is to define such values once, and lookups are included. Use a StrEnum for the buckets.

Reviewer: haiku-xhigh

### [CONCERN] `_effect_kind` falls back silently where `_credit` raises

`.get(view.outcome or PairOutcome.INVALID, "invalid")` turns a `None` outcome on a JUDGED view into `"invalid"`. The `case _: return "ignored"` branch returns a bucket that `review_effect` never reads, so such a pair vanishes from the table. `_credit`, a few lines above (lines 58-62), raises for the same `None` case. The current state machine makes these branches unreachable for complete cases, so this is a bug waiting to happen, not a live bug. Make it raise, as `_credit` does.

Reviewer: haiku-xhigh

### [NOTE] Diff hashes are re-read and re-normalized for every pair

`_Hashes.of` reads and normalizes both diffs on each call, with no cache. Each contestant appears in several pairs of its case (cross-writer, reference, before/after), so the same diff is hashed several times per case. Acceptable for a one-shot report, but a per-case dict would make it linear.

Reviewer: haiku-xhigh

### [NOTE] `_keep_judge` erases types, then `isinstance` recovers them

`_keep_judge` returns `list[object]`, and `comparable_judging` filters with `isinstance` that is always true. A TypeVar bound to the union would keep the types without the runtime checks.

Reviewer: haiku-xhigh

### [NOTE] Footer limit label can name a stale limit

`build_footer` takes the newest over-size record's `max_prompt_chars` from all of `comparable.over_size`. Once a pair is judged, its old over-size record stays, and `pair_counts` correctly counts the pair as judged. But if no pair is over size under the current limit, the footer still prints the old limit beside `over size 0`. The footer docstring says it counts over ranked cases, and this field does not.

Reviewer: haiku-xhigh

### [NOTE] Unreadable-sidecar warnings drop the cause

The `except` clauses are specific and commented, so they satisfy the rule. But the warning says only "snapshot sidecar %s is unreadable". The `ValidationError` or `MetrologyStoreError` text, which is what an operator needs to diagnose a schema mismatch, is discarded. Include the exception in the log line.

Reviewer: haiku-xhigh

### [NOTE] "File length p90" is a max of per-language p90s

The code takes `max` over languages of each language's p90. That is a defensible choice, but neither the label nor the module docstring says so. For a multi-language project it is not the p90 of the project's files.

Reviewer: haiku-xhigh

### [NOTE] Judge checks are dropped silently when no judgments exist

When there are no judgments and no over-size records, `comparable_judging` returns `[], [], []`. Any judge checks are discarded with no `left_out` entry. This needs checks to outlive their judgments, so it is an edge case.

Reviewer: haiku-xhigh

### [PASS] Snapshot reader's schema guard is specific, commented and tested

It catches `MetrologyStoreError` and `ValidationError`, each with a comment, and returns None rather than failing. `tests/cli/test_benchmark_report.py:157-173` asserts the schema-mismatch case returns None and logs "unreadable".

Reviewer: haiku-xhigh

### [PASS] Sidecar hash contract agrees between judge and report

`normalized_hash` is the sha256 of the normalized text. `judge_case` stores each normalized diff via `sidecars.put` (diff_judge.py:119), and `put` keys by the sha256 of the stored bytes. The reference and writer hashes therefore agree. The test fixture computes the same value, so this is checked by reading the code, not by a test against real judge output.

Reviewer: haiku-xhigh

### [PASS] A committed replay with no diff raises rather than going pending, and is tested

The guard is reached from `_inputs` (h2h_pairs.py:85-96). `test_a_committed_replay_with_no_diff_raises_instead_of_pending` (tests/benchmark/test_h2h_report.py:400-406) covers it.

Reviewer: haiku-xhigh

### [PASS] Sample numbering matches between judge, report and planner

`expected_replays` uses `range(samples)`, which matches the planner's `sample_indexes = range(samples)` (bench_plan.py:190). The expected-replay check is therefore consistent with what gets recorded.

Reviewer: haiku-xhigh

### [NOTE] Scope of the project-wide rules that could not be checked

The changed files would need checking against the project rules, including the ruff baseline and the `BLE` and `ASYNC` rules, the rule that tests never read the production DB URL variable, the rule against `os.environ` reads beside a pydantic settings object, the `try/except` handling rules, and the requirement for a load test on simulation, network, or concurrency paths. These are most relevant to `benchmark/` runners, `public_runner.py`, and `slice_runner.py`, and to the `tests/load/` file. None of this could be verified.

Reviewer: haiku

### Run Digest

- Response length: 9511 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 50
- Tokens — prompt / cached / cache write / completion / reasoning: 3908421 / 3708596 / 199763 / 97377 / not computed
- Duration: 423.7 s
- Cost: $0.52
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
