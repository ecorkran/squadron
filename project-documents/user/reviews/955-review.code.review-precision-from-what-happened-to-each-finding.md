---
docType: review
layer: project
reviewType: code
slice: review-precision-from-what-happened-to-each-finding
projectRules: [general.md, python.md, sql.md, testing.md]
project: squadron
verdict: CONCERNS
verdictSource: derived
sourceDocument: project-documents/user/slices/955-slice.review-precision-from-what-happened-to-each-finding.md
aiModel: haiku-line-pass
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20261214
dateUpdated: 20261214
reviewedSha: 06abc21d3c3542e364ffaae69520ccd0503f91ce
reviewedBlob: 1b50c65549e2d74a788125dfd3f0468345dd9c4c
reviewedBlobCurrent: false
parentBlob: 61118b2e28e8778c66be6c715c8aa295c100afd9
parentBlobCurrent: true
revision_number: 2
injected: []
filesRead:
  - "src/squadron/pipeline/actions/review.py"
  - "src/squadron/pipeline/actions/review_fold.py"
  - "src/squadron/review/models.py"
  - "src/squadron/pipeline/executor.py"
  - "src/squadron/pipeline/actions/dispatch.py"
  - "src/squadron/review/addressed/screens.py"
  - "src/squadron/pipeline/actions/review_outcomes.py"
  - "src/squadron/review/addressed/verification.py"
  - "src/squadron/review/outcomes/answers.py"
  - "src/squadron/cli/commands/review_outcome.py"
  - "src/squadron/cli/commands/stats.py"
searches:
  - "grep merged_findings\\(|_diff_touches|RunServices\\(|recipe_sink=sink_of|recipe_sink=recipe_sink|outcome_store_of\\(services\\) in /Users/manta/source/repos/manta/squadron"
  - "list_files tests/review/outcomes/fixtures/* in /Users/manta/source/repos/manta/squadron"
  - "grep sq review outcome in /Users/manta/source/repos/manta/squadron"
  - "grep ^from squadron.*import .*RunServices|import RunServices|class RunServices|class LiveRunServices in /Users/manta/source/repos/manta/squadron"
  - "grep def (load_record|iter_records|delete_record|write_record|resolve_store_dir|__init__)|class SchemaVersionError|FileNotFoundError|raise MetrologyStoreError in /Users/manta/source/repos/manta/squadron/src/squadron/metrology/store.py"
  - "grep Attributed|finding_reviewers|outcome_store|read_head|changed_paths|def compute_diff_since|REVIEWS_DIR\\s*= in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep structured_findings|def findings|findings: list|template in /Users/manta/source/repos/manta/squadron/src/squadron/review/models.py"
  - "grep \"template\"|metadata=|def fold_review_parts|TEMPLATE_META|\"template\": in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/actions"
  - "grep def run_key|def representative|def merge_group|RunKey\\s*=|def ok_dedupe_groups in /Users/manta/source/repos/manta/squadron/src/squadron/recipes"
  - "grep class ReviewerOutcome|reviewer: |repeat: |def reviewer_name|class DedupeMember|reviewer: str in /Users/manta/source/repos/manta/squadron/src/squadron/recipes"
  - "grep ActionContext\\( in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep def _kept_outputs|\"response\"|ReviewOutputKey.RESPONSE in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/actions/dispatch.py"
  - "grep RecipeReviewInfo\\(|class Severity|SCORED_SEVERITIES\\s*=|\\brecipe=RecipeReviewInfo in /Users/manta/source/repos/manta/squadron/src"
  - "grep ^## Step|sq review outcome|reviser in /Users/manta/source/repos/manta/squadron/commands/sq/monitor.md"
  - "grep ^## Step|sq review outcome|reviser in /Users/manta/source/repos/manta/squadron/commands/agents/sq-monitor/SKILL.md"
  - "grep line-length|line_length|E501|^select|extend-select in /Users/manta/source/repos/manta/squadron"
  - "grep ^from datetime|^from pathlib|^import |^from typing|^import json in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/stats.py"
  - "grep ^.{105,}$ in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep ^.{105,}$ in /Users/manta/source/repos/manta/squadron/tests"
  - "grep ^from squadron\\.(pipeline|metrology|cli|recipes|stats)|^import squadron\\.(pipeline|metrology) in /Users/manta/source/repos/manta/squadron/src/squadron/review"
  - "grep ^\\s+from squadron\\.(pipeline|metrology)|^\\s+import squadron\\.(pipeline|metrology) in /Users/manta/source/repos/manta/squadron/src/squadron/review"
  - "grep EXISTING_PARAM|ExistingArtifactPolicy|feedback in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/steps/dispatch.py"
  - "grep [\"']feedback[\"'] in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep ^    (recipe_sink|item_rerun|outcome_store): in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/executor.py"
  - "grep def run_git|timeout in /Users/manta/source/repos/manta/squadron/src/squadron/review/git_utils.py"
turns: 43
promptTokens: 4137830
cachedTokens: 3878565
cacheWriteTokens: 259209
completionTokens: 101773
durationSeconds: 460.5
costUsd: 0.558736
runId: run-20261215-p6-2c6b13ce
squadronVersion: 0.25.13
findings:
  - id: F001
    severity: concern
    category: correctness
    summary: "Cited-file check treats a same-basename root file as a match"
    location: "src/squadron/review/addressed/verification.py:39"
  - id: F002
    severity: concern
    category: correctness
    summary: "Outcome word followed by a hyphen or digit is read as an answer"
    location: "src/squadron/review/outcomes/answers.py:42"
  - id: F003
    severity: concern
    category: consistency-rot
    summary: "Store error handling and store lookup are written three ways"
    location: "src/squadron/cli/commands/stats.py#stats_outcomes"
  - id: F004
    severity: concern
    category: correctness
    summary: "`review_outcomes.py` passes `(context, review)` into `_answered_record`, which reads `store` before checking `review` is answerable, so a missing store can be mislabelled"
    location: "src/squadron/pipeline/actions/review_outcomes.py#_answered_record"
  - id: F005
    severity: concern
    category: correctness
    summary: "`_finding_dicts` zips two sequences that are not guaranteed to be the same length in its docstring intent"
    location: "src/squadron/pipeline/actions/review.py#_finding_dicts"
  - id: F006
    severity: concern
    category: error-handling-observability
    summary: "`_RECORDING_ERRORS` in `review_outcomes.py` catches `OSError` but `derive_project_id` in `_save_or_delete` is called without that catch"
    location: "src/squadron/pipeline/actions/review_outcomes.py#_save_or_delete"
  - id: F007
    severity: note
    category: error-handling-observability
    summary: "A kept revise step logs a WARNING on every resume"
    location: "src/squadron/pipeline/actions/review_outcomes.py#record_answers"
  - id: F008
    severity: note
    category: architectural-decay
    summary: "`review_outcomes.py` is 309 lines and covers three jobs"
    location: "src/squadron/pipeline/actions/review_outcomes.py"
  - id: F009
    severity: note
    category: type-contract-debt
    summary: "`RecipeReviewInfo.finding_reviewers` defaults to empty"
    location: "src/squadron/review/models.py:208"
  - id: F010
    severity: note
    category: performance-resource
    summary: "Outcome lookups scan every metrology record"
    location: "src/squadron/metrology/review_outcome_store.py#MetrologyOutcomeStore.for_project"
  - id: F011
    severity: note
    category: correctness
    summary: "Running `sq review outcome` from a subdirectory builds a different key"
    location: "src/squadron/cli/commands/review_outcome.py#_records_for"
  - id: F012
    severity: note
    category: documentation-drift
    summary: "`execute_pipeline` docstring omits `outcome_store`"
    location: "src/squadron/pipeline/executor.py#execute_pipeline"
  - id: F013
    severity: note
    category: error-handling-observability
    summary: "A missing store silently disables recording"
    location: "src/squadron/pipeline/actions/review_outcomes.py#open_outcomes"
  - id: F014
    severity: note
    category: consistency-rot
    summary: "Two near-identical module names for different layers"
    location: "src/squadron/pipeline/actions/review_outcomes.py"
  - id: F015
    severity: note
    category: consistency-rot
    summary: "Test fixtures are built in three places"
    location: "tests/pipeline/actions/review_outcome_support.py"
  - id: F016
    severity: pass
    category: error-handling-observability
    summary: "Recording never fails the step, and each failure path has a test"
    location: "src/squadron/pipeline/actions/review_outcomes.py#open_outcomes"
  - id: F017
    severity: pass
    category: correctness
    summary: "No stale callers after the renames and signature changes"
    location: "src/squadron/pipeline/executor.py#_execute_step_once"
  - id: F018
    severity: pass
    category: architectural-decay
    summary: "The new `review/outcomes` package does not import pipeline or metrology"
    location: "src/squadron/review/outcomes/__init__.py"
---

# Review: code — slice 955

**Verdict:** CONCERNS
**Model:** haiku-line-pass

## Recipe

Recipe `haiku-line-pass`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh | review | haiku-xhigh | claude-haiku-5-5 | ok | 15 findings | $0.5373 |
| review haiku | review | haiku | claude-haiku-5-5 | ok | 3 findings | $0.0203 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 6 → 6 findings | $0.0011 |

## Findings

### [CONCERN] Cited-file check treats a same-basename root file as a match

`diff_touches` matches in both directions: `changed.endswith(f"/{path}")` and `path.endswith(f"/{changed}")`. The second clause is the risk. A finding citing `docs/README.md`, in a round that only changed the root `README.md`, is reported as touched. The new `check_fixed` (`src/squadron/review/outcomes/fix_check.py:41`) depends on this helper. The lenience was chosen for addressed-verification, where a false "untouched" is the costly error. For `fixed` answers, a false "touched" undercounts the "Fixed (cited file untouched)" column, which is the column meant to catch unsupported fixes. Keep the subdirectory-prefix match and tighten or drop the reverse clause.

Reviewer: haiku-xhigh

### [CONCERN] Outcome word followed by a hyphen or digit is read as an answer

`_outcome_re` ends in `(?![A-Za-z])`, so only a letter after the word blocks a match. A hyphen or digit does not. "Finding 2: wrong-headed approach" parses as WRONG with reason "headed approach". "Finding 2: fixed-point arithmetic…" parses as FIXED. Replies in this format include prose lines that start with "Finding N:" (the real-reply fixture in `tests/review/outcomes/test_answers.py` does). The last answerable line wins, so a prose line later in the reply can override the reviser's real answer. `test_unknown_keeps_the_line` only covers letter suffixes ("wrongly", "fixedness"). Use `(?![A-Za-z0-9-])` and add cases for "wrong-headed" and "fixed2" that must come back UNKNOWN.

Reviewer: haiku-xhigh

### [CONCERN] Store error handling and store lookup are written three ways

`stats_outcomes` handles `(MetrologyIdentityError, MetrologyStoreError, OSError)` inline (stats.py:281). `review_outcome.py` sends the same tuple through `_store_errors()` (review_outcome.py:47-53). `review_outcomes.py` keeps its own `_RECORDING_ERRORS` (review_outcomes.py:56). Both CLI call sites also rebuild `cwd`, the store and `derive_project_id(cwd)` (stats.py:278-280, review_outcome.py:58-60). The project rule against duplicated logic applies. Put one helper that returns `(store, project_id)` and one context manager that maps errors to exit 1 in a shared module, and have `stats.py` use them.

Reviewer: haiku-xhigh

### [CONCERN] `review_outcomes.py` passes `(context, review)` into `_answered_record`, which reads `store` before checking `review` is answerable, so a missing store can be mislabelled

In `_answered_record`, `store = context.outcome_store` is read and then checked with `if store is None or not _answerable_of(review)`. The return value is correct, so this does not misbehave, but the function's docstring promises a WARNING when "a review with answerable findings but no record" occurs. A review with a store of `None` returns silently, which matches the caller contract in `open_outcomes`. The slip is minor, so I am recording it as a NOTE-level concern rather than a bug. Confirm the docstring matches the early return.

Reviewer: haiku

### [CONCERN] `_finding_dicts` zips two sequences that are not guaranteed to be the same length in its docstring intent

`_finding_dicts` uses `zip(result.structured_findings, result.recipe.finding_reviewers, strict=True)`. `strict=True` raises `ValueError` on a length mismatch. `merged_findings` returns `finding_reviewers` built in the same traversal as `findings`, so the lengths should match. But `ReviewResult.findings` and `structured_findings` are two separate fields. If `structured_findings` ever diverges from the merged list (for example, a task-gate finding is appended to one and not the other), the review step raises rather than degrading. Verify that both lists are always built from the same source.

Reviewer: haiku

### [CONCERN] `_RECORDING_ERRORS` in `review_outcomes.py` catches `OSError` but `derive_project_id` in `_save_or_delete` is called without that catch

`_save_or_delete` catches only `MetrologyIdentityError` around `derive_project_id`. `open_outcomes` wraps the whole call in `except _RECORDING_ERRORS`, so an `OSError` from `derive_project_id` still reaches the outer handler and is logged. The behaviour is correct. The inner catch is narrower than the outer one, which is intentional, so no change is needed. I flag it only because the two layers are easy to misread.

Reviewer: haiku

### [NOTE] A kept revise step logs a WARNING on every resume

When a feedback dispatch keeps its existing artifact, `_kept_outputs` returns success with no `response` key. The executor still calls `record_answers` on any successful feedback dispatch (`executor.py`, the `FEEDBACK_KEY` check after the cost cap), so the warning "the dispatch kept no reply; not recorded" fires each time. No data is lost, since there was no reply. I did not confirm the config path that reaches this, so treat it as log noise to verify.

Reviewer: haiku-xhigh

### [NOTE] `review_outcomes.py` is 309 lines and covers three jobs

The file is over the ~300-line guideline. It mixes record lifecycle (`open_outcomes`, `_save_or_delete`), git fix-base capture (`_fix_base`, `_round_diff`), and answer application (`_apply_answers`, `_set_answer`). The git capture does not depend on the record and could move beside `guarded_commit` and `head_stamp`.

Reviewer: haiku-xhigh

### [NOTE] `RecipeReviewInfo.finding_reviewers` defaults to empty

The default `()` breaks the invariant that the tuple matches `findings` one-for-one. `ReviewAction._finding_dicts` zips the two with `strict=True` (`review.py`, the zip near line 932). Any future constructor that omits the field while producing findings will raise `ValueError` in the middle of a review. The only current constructor (`recipe_merge.py:302`) passes it, so nothing fails today. Make the field required, or raise a clear error at the zip.

Reviewer: haiku-xhigh

### [NOTE] Outcome lookups scan every metrology record

`for_project` iterates `iter_records()`, which reads and validates every record file in the store, not just outcomes. `for_review_file` filters after that full scan. Every `sq review outcome show` or `set` and `sq stats outcomes` pays this cost. The pipeline path uses `load` by id and is not affected. This is fine at today's size, but it grows with all record types.

Reviewer: haiku-xhigh

### [NOTE] Running `sq review outcome` from a subdirectory builds a different key

`_records_for` keys the file relative to `Path.cwd()`. Records store keys relative to the pipeline's `context.cwd` (`review_outcomes.py`, the `review_file_key` call in `_save_or_delete`). From the repo root both agree. From a subdirectory, a path like `../project-documents/...` yields an absolute key that matches nothing, and the command reports "no outcome record". Resolve both to the git root, or document that the command must run from the pipeline's directory.

Reviewer: haiku-xhigh

### [NOTE] `execute_pipeline` docstring omits `outcome_store`

The Parameters section documents `item_rerun` but not `recipe_sink`, which predates this change, nor the new `outcome_store`. Add both.

Reviewer: haiku-xhigh

### [NOTE] A missing store silently disables recording

`ActionContext.outcome_store` defaults to `None` (`pipeline/models.py:144`), and `open_outcomes`, `start_answer` and `record_answers` return silently when it is `None`. This mirrors `recipe_sink`. The executor always sets it, so the default is reachable only from direct constructors. A review context built without a store would record nothing and say nothing. This conflicts with the "never silent fallback" rule. Log one WARNING when a review with answerable findings has no store, or make the field required for review contexts.

Reviewer: haiku-xhigh

### [NOTE] Two near-identical module names for different layers

The CLI module `cli/commands/review_outcome.py` and the pipeline module `pipeline/actions/review_outcomes.py` differ by one letter, while the metrology modules use the singular `review_outcome_*`. Pick one form, and rename whichever is the outlier.

Reviewer: haiku-xhigh

### [NOTE] Test fixtures are built in three places

Finding builders exist in `review_outcome_support.py::finding`, `tests/stats/outcome_support.py::outcome_finding` and `tests/cli/test_review_outcome.py::_finding`. `_warnings` and `_only` are redefined in `test_review_outcomes_answer.py` and `test_review_outcomes_open.py`. Move the shared helpers into the existing support module.

Reviewer: haiku-xhigh

### [PASS] Recording never fails the step, and each failure path has a test

`open_outcomes`, `start_answer` and `record_answers` catch only `_RECORDING_ERRORS` and log one WARNING. Other errors propagate, which the module docstring justifies. Tests cover store save and load failures, a missing identity, a corrupt git index, and a missing record. Git diffs go through `compute_diff_since`, which uses `run_git`, bounded by a timeout (`review/git_utils.py:33-68`). The new store and git calls run inside `asyncio.to_thread`.

Reviewer: haiku-xhigh

### [PASS] No stale callers after the renames and signature changes

`_diff_touches` has no references outside `verification.py`. `merged_findings` has one caller (`recipe_merge.py`, the `merge_recipe` call). The pipeline's only `RunServices(` construction (`executor.py:688`) passes `outcome_store`. Every `ActionContext` that passes `recipe_sink=sink_of(services)` (`executor.py:1245`, `1998`, `2316`) also passes `outcome_store`. The benchmark `RunServices` is a different class.

Reviewer: haiku-xhigh

### [PASS] The new `review/outcomes` package does not import pipeline or metrology

I grepped top-level and indented imports under `src/squadron/review/`. The only match outside the new code is an indented import in `review/addressed/models.py:21`, which predates this diff. The layering rule in the package docstring holds.

Reviewer: haiku-xhigh

### Run Digest

- Response length: 10283 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 43
- Tokens — prompt / cached / cache write / completion / reasoning: 4137830 / 3878565 / 259209 / 101773 / not computed
- Duration: 460.5 s
- Cost: $0.56
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
