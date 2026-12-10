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
reviewedSha: 17a87c2a0fe3577d4fefab6b9c28ff0d42a9b4af
reviewedBlob: 8182633046ae5fd46a05a54499bce927a25977b1
reviewedBlobCurrent: true
injected: []
filesRead:
  - "src/squadron/benchmark/h2h_ranking.py"
  - "src/squadron/benchmark/h2h_report.py"
  - "src/squadron/benchmark/h2h_report_models.py"
  - "src/squadron/benchmark/h2h_report_render.py"
  - "src/squadron/benchmark/h2h_measures.py"
  - "src/squadron/benchmark/h2h_pairs.py"
  - "src/squadron/benchmark/h2h_comparable.py"
  - "src/squadron/benchmark/h2h_footer.py"
  - "src/squadron/benchmark/diff_pairs.py"
  - "src/squadron/benchmark/paired_stats.py"
  - "src/squadron/replay/bradley_terry.py"
  - "src/squadron/metrology/slice_case_models.py"
  - "src/squadron/metrology/grade_records.py"
  - "src/squadron/cli/commands/benchmark_report_slice.py"
  - "pyproject.toml"
  - "tests/benchmark/test_h2h_report.py"
  - "tests/benchmark/h2h_support.py"
  - "src/squadron/metrology/benchmark_replay_models.py"
  - "src/squadron/benchmark/grade_plan.py"
  - "src/squadron/cli/commands/benchmark_grade.py"
  - "src/squadron/benchmark/replay_review_loop.py"
  - "src/squadron/benchmark/replay_outcome.py"
  - "tests/load/test_slice_runner_concurrency.py"
  - "src/squadron/benchmark/report_rows.py"
  - "src/squadron/benchmark/scrubbed_env.py"
  - "tests/benchmark/test_slice_pipeline_end_to_end.py"
searches:
  - "grep h2h|build_h2h_report|H2HInputs|render_text|render_json in /Users/manta/source/repos/manta/squadron/src"
  - "grep ^def |^class |^[A-Z_]+ =  in /Users/manta/source/repos/manta/squadron/src/squadron/replay/bradley_terry.py"
  - "grep class (JudgeCheck|ReasonMark|DiffJudgment|OverSizePair|JudgeRef|ReasonRecord|Reason)\\b|^    (case_id|reason_marks|same_pick|judge|created_at|record_id|first_reasons_dropped|quote_a|max_prompt_chars|max_prompt_chars)\\b in /Users/manta/source/repos/manta/squadron/src/squadron/metrology"
  - "grep class PairVerdict|NOT_DISTINGUISHABLE|TOO_FEW_CASES|A_AHEAD|B_AHEAD in /Users/manta/source/repos/manta/squadron/src/squadron/metrology/grade_models.py"
  - "grep ^\\s+(case_set|case_set_version|configs|samples|benchmark_id|review_loop|reviewer_model|effort_sent|max_revisions|revisions_run|review_cost_usd|cost_usd|turns|wall_seconds|leak_flagged|first_review_diff|prompt|absence|outcome|sample|diff|sha256|identity_text|alias|digest|grader_version|severity_count\u2026 in /Users/manta/source/repos/manta/squadron/src/squadron/metrology"
  - "grep ^(NO_VALUE|NOT_MEASURED|def fmt_usd|def latest_grader)|def latest_grader in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep line-length|\\[tool\\.ruff|select\\s*=|extend-select|\\[tool\\.pyright\\]|typeCheckingMode in /Users/manta/source/repos/manta/squadron"
  - "list_files **/*h2h* in /Users/manta/source/repos/manta/squadron"
  - "grep ^.{105,}$ in /Users/manta/source/repos/manta/squadron/src/squadron/benchmark"
  - "grep over_size|OverSize|snapshot_values|shipped_measures|reference_grades|comparable_grades|pm_check|judge_checks|build_footer|H2HInputs|slice_report_text|read_snapshot in /Users/manta/source/repos/manta/squadron/tests"
  - "grep review_cost_usd|cost_usd=|slice_report_text|report_slice in /Users/manta/source/repos/manta/squadron/src"
  - "grep slice_report_text|report_slice|h2h|head-to-head in /Users/manta/source/repos/manta/squadron/tests"
  - "grep cost|review_loop=|ReviewLoopOutcome\\( in /Users/manta/source/repos/manta/squadron/src/squadron/benchmark/replay_review_loop.py"
  - "grep cost in /Users/manta/source/repos/manta/squadron/src/squadron/benchmark/replay_one.py"
  - "grep def |judge|UNIQUE|unique|ON CONFLICT|INSERT in /Users/manta/source/repos/manta/squadron/src/squadron/metrology/slice_case_store.py"
  - "grep except(\\s+Exception|\\s*:|\\s+BaseException)|except \\(Exception in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep def fmt_usd|shell=True|os\\.environ|dotenv|env_file|DATABASE_URL|_PROD|PROD_ in /Users/manta/source/repos/manta/squadron/src/squadron/benchmark"
  - "grep over_size|OVER_SIZE|snapshot|reference_grades|A_AHEAD|B_AHEAD|NOT_DISTINGUISHABLE|versus_next|strength in /Users/manta/source/repos/manta/squadron/tests"
  - "grep \"shipped\"|SHIPPED\\b in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep reserved|RESERVED|shell=True|alias.*pattern|Field\\(pattern in /Users/manta/source/repos/manta/squadron/src/squadron"
turns: 50
promptTokens: 2428349
cachedTokens: 2233527
cacheWriteTokens: 194778
completionTokens: 70528
durationSeconds: 304.7
costUsd: 0.336831
runId: run-20261209-p6-465828e8
squadronVersion: 0.25.4
findings:
  - id: F001
    severity: concern
    category: correctness
    summary: "Footer's PM check counts every judge check, not only the ranked cases"
    location: "src/squadron/benchmark/h2h_footer.py:103"
  - id: F002
    severity: concern
    category: error-handling-observability
    summary: "Reference grades are dropped without a left-out record when no implementation grade exists"
    location: "src/squadron/benchmark/h2h_comparable.py:177-179"
  - id: F003
    severity: concern
    category: correctness
    summary: "`cost_total` reads $0.00 when no replay was priced"
    location: "src/squadron/benchmark/h2h_measures.py:94-99"
  - id: F004
    severity: concern
    category: error-handling-observability
    summary: "A committed replay with no diff defeats the guard and becomes a silently pending pair"
    location: "src/squadron/benchmark/h2h_pairs.py:85-94"
  - id: F005
    severity: note
    category: type-contract-debt
    summary: "Helpers are loosely typed: `_keep_judge` returns `list[object]`, and `_reader` has no return annotation"
    location: "src/squadron/benchmark/h2h_comparable.py:203-245"
  - id: F006
    severity: note
    category: performance-resource
    summary: "Each pair re-reads and re-normalizes both diffs"
    location: "src/squadron/benchmark/h2h_pairs.py:113-123"
  - id: F007
    severity: note
    category: correctness
    summary: "A writer whose alias is `shipped` would merge with the reference"
    location: "src/squadron/benchmark/h2h_ranking.py:41"
  - id: F008
    severity: note
    category: other
    summary: "The reason for a missing Bradley-Terry strength is dropped"
    location: "src/squadron/benchmark/h2h_ranking.py:113"
  - id: F009
    severity: pass
    category: security-hygiene
    summary: "The scrubbed producer environment passes only named variables"
    location: "src/squadron/benchmark/scrubbed_env.py:189-211"
  - id: F010
    severity: pass
    category: correctness
    summary: "The render maps every verdict to text"
    location: "src/squadron/benchmark/h2h_report_render.py:18-23"
  - id: F011
    severity: note
    category: other
    summary: "Scope of the omitted diff"
    location: "unverified"
---

# Review: code — slice 428

**Verdict:** CONCERNS
**Model:** haiku-line-pass

## Recipe

Recipe `haiku-line-pass`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh | review | haiku-xhigh | claude-haiku-5-5 | ok | 13 findings | $0.3309 |
| review haiku | review | haiku | claude-haiku-5-5 | ok | 2 findings | $0.0060 |
| dedupe haiku | dedupe | haiku | — | ok | no call | — |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| haiku-xhigh | architectural-decay | CONCERN | src/squadron/benchmark/h2h_pairs.py:126-146 | Pair-state rules are written twice, and a third time in the test helper |
| haiku-xhigh | test-debt | CONCERN | tests/benchmark/test_h2h_report.py:159-171 | A test name claims skipped and over-size coverage that the test does not exercise |
| haiku-xhigh | test-debt | CONCERN | tests/benchmark/h2h_support.py:95 | Over-size, snapshot measures and most ranking verdicts have no assertions in the H2H suite |
| haiku | other | CONCERN | unverified | Review could not inspect the changed code |

## Findings

### [CONCERN] Footer's PM check counts every judge check, not only the ranked cases

`build_footer` passes `comparable.checks` to `pm_check`, which includes checks on cases that were left out as incomplete. The module docstring (line 4) says the footer is "counted over the ranked (complete) cases, so the footer describes what the tables show". Pair counts, quotes and reason drops are restricted to the complete cases; the PM check is not. The PM-check line can describe pairs that no table uses. The test at `tests/benchmark/test_h2h_report.py:313` uses a fully complete world, so it cannot catch this. Either restrict the checks to the complete cases or correct the docstring.

Reviewer: haiku-xhigh

### [CONCERN] Reference grades are dropped without a left-out record when no implementation grade exists

`comparable_grades` takes its grader from the implementation grades of the kept replays. If there are none, `latest_grader` returns `None` and the function returns `{}, {}`. Every reference grade then disappears without an entry in `left_out`. The module docstring says a differing record is "left out and listed with what differed, never repaired". Here the shipped row shows `graded 0` with no reason. Add a `NotComparable` entry for each dropped reference grade.

Reviewer: haiku-xhigh

### [CONCERN] `cost_total` reads $0.00 when no replay was priced

`total = math.fsum(costs)` is `0.0` when no replay has a `cost_usd`, and `cost_total` is typed `float`, never optional. `fmt_usd(0.0)` renders `$0.00` (`src/squadron/benchmark/report_rows.py:24-25`). The module docstring says an untaken measure is "not measured … never zero", and the per-slice cost beside it does show "not measured". The total also sums only the priced replays and gives no count, so a partly priced writer's total reads as its full spend. Make `cost_total` optional, `None` when nothing was priced, and show the priced count.

Reviewer: haiku-xhigh

### [CONCERN] A committed replay with no diff defeats the guard and becomes a silently pending pair

`_inputs` passes the placeholder `b""` for every replay with `absence is None`, whatever `replay.diff` holds. So `contestants_for` never reaches its guard that raises `ValueError` for a committed replay with no diff (`src/squadron/benchmark/diff_pairs.py:128-129`). Nothing else stops this: `ImplementationReplay.diff` is `DiffRef | None` with no validator tying it to `absence` (`src/squadron/metrology/benchmark_replay_models.py:115`). The pairs then go to `PENDING` in `_Hashes.of` (`h2h_pairs.py:113-123`), and the case is counted as incomplete with no record saying why. Pass `None` when `replay.diff is None` so the guard fires.

Reviewer: haiku-xhigh

### [NOTE] Helpers are loosely typed: `_keep_judge` returns `list[object]`, and `_reader` has no return annotation

`_keep_judge` takes a union of three sequence types and returns `list[object]`. Its callers filter with `isinstance`, which hides the element type from pyright. A bounded generic or a Protocol with a `judge` attribute would keep it. Separately, `_reader` in `src/squadron/cli/commands/benchmark_report_slice.py:42` has no return annotation, against the project rule to type-hint every signature.

Reviewer: haiku-xhigh

### [NOTE] Each pair re-reads and re-normalizes both diffs

`_Hashes.of` reads the store and runs `normalize` on every call, with no cache. `_state` calls it for both sides of each pair that has no record and two present sides, so each diff is read once per such pair it appears in. The cost grows with pairs times diff size. The class docstring makes this a deliberate choice; a per-record cache would be cheap if the report grows.

Reviewer: haiku-xhigh

### [NOTE] A writer whose alias is `shipped` would merge with the reference

`contestant_name` maps the reference to `SHIPPED = "shipped"` (`h2h_report_models.py:17`), and every table is keyed by that name. A writer whose config alias is `shipped` would have its results summed into the shipped row. I did not find a check that rejects that alias; rejecting it where configs are parsed would close the gap.

Reviewer: haiku-xhigh

### [NOTE] The reason for a missing Bradley-Terry strength is dropped

`_strengths` keeps only `strength.value`. A contestant with no wins, or one that never lost, gets `None`, which the render shows as "–" (`h2h_report_render.py:39-48`). `bradley_terry` supplies a reason (`NO_WINS`, `NEVER_LOST`, `src/squadron/replay/bradley_terry.py:29-30`), and the report throws it away. Keep the reason on `RankingRow`.

Reviewer: haiku-xhigh

### [PASS] The scrubbed producer environment passes only named variables

`ScrubbedEnvironment.variables()` builds the child environment from `PASS_THROUGH_VARIABLES`, the grant's named credential variables, and fixed values. The whole-environment dicts passed as `harness_env` (`production_deps.py:126`, `grade_services.py:99`) are lookup sources only, so they do not widen what the child receives. Checked by reading, not by running.

Reviewer: haiku-xhigh

### [PASS] The render maps every verdict to text

`_VERDICT_TEXT` names all four `PairVerdict` members, so `_ranking_line` cannot raise `KeyError` on a `versus_next` value. The Bradley-Terry fit takes `PairOutcome` directly and excludes `INVALID` (`bradley_terry.py:90-99`), which matches the report's contract.

Reviewer: haiku-xhigh

### [NOTE] Scope of the omitted diff

The omitted list spans the benchmark pipeline, metrology models and stores, pipeline `until` logic, the review git utilities, and the matching test suites. The list also includes `project-documents/ai-project-guide/.context-forge-guide-version`, which is a version marker. Its content was not provided, so I cannot confirm it matches the guide version the project expects.

Reviewer: haiku

### Run Digest

- Response length: 6880 chars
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
- Tokens — prompt / cached / cache write / completion / reasoning: 2428349 / 2233527 / 194778 / 70528 / not computed
- Duration: 304.7 s
- Cost: $0.34
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
