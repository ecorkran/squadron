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
reviewedSha: 893aa1daef86210581102cc5c1796a44a2702eb5
reviewedBlob: 7e3b36c6385063f868832bd2ecac40239536f354
reviewedBlobCurrent: true
parentBlob: 61118b2e28e8778c66be6c715c8aa295c100afd9
parentBlobCurrent: true
revision_number: 1
injected: []
filesRead:
  - "src/squadron/pipeline/actions/review_outcomes.py"
  - "src/squadron/cli/commands/review_outcome.py"
  - "src/squadron/review/outcomes/answers.py"
  - "src/squadron/metrology/review_outcome_store.py"
  - "src/squadron/metrology/review_outcome_models.py"
  - "src/squadron/review/models.py"
  - "src/squadron/pipeline/executor.py"
  - "src/squadron/pipeline/actions/dispatch.py"
  - "src/squadron/recipes/recipe_merge.py"
  - "src/squadron/cli/commands/stats.py"
  - "src/squadron/pipeline/actions/review.py"
  - "src/squadron/pipeline/actions/review_fold.py"
  - "src/squadron/metrology/store.py"
  - "tests/review/outcomes/fixtures/revise_reply.txt"
  - "src/squadron/review/addressed/models.py"
  - "src/squadron/review/addressed/verification.py"
searches:
  - "grep class Severity|SCORED_SEVERITIES|class ReviewFinding|structured_findings|class StructuredFinding in /Users/manta/source/repos/manta/squadron/src/squadron/review"
  - "grep def (delete_record|load_record|iter_records|write_record|__init__)|class SchemaVersionError|class MetrologyStore|def resolve_store_dir in /Users/manta/source/repos/manta/squadron/src/squadron/metrology"
  - "grep line-length|\\[tool\\.ruff in /Users/manta/source/repos/manta/squadron"
  - "grep \"response\"|RESPONSE|def _kept_outputs|outputs=\\{|outputs = \\{ in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/actions/dispatch.py"
  - "grep ReviewOutputKey\\b|RESPONSE\\s*=|INPUT_FILES\\s*=|REVIEW_FILE\\s*=|def latest_review|def review_input_files|def review_files in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/actions/review_outputs.py"
  - "grep _diff_touches|merged_findings\\(|RunServices\\(|_findings_block\\( in /Users/manta/source/repos/manta/squadron"
  - "grep from squadron\\.(metrology|pipeline|cli|stats)|import squadron\\.(metrology|pipeline) in /Users/manta/source/repos/manta/squadron/src/squadron/review"
  - "grep [\"']feedback[\"'] in /Users/manta/source/repos/manta/squadron/src"
  - "grep RunServices|outcome_store|recipe_sink= in /Users/manta/source/repos/manta/squadron"
  - "grep def (run_key|ok_dedupe_groups|representative|merge_group)|^RunKey|^RunSources|class RunKey|RunKey = in /Users/manta/source/repos/manta/squadron/src/squadron/recipes"
  - "grep def changed_paths|def compute_diff_since|def read_head|class RoundDiff|failed_command|def _run_diff|def _diff_paths in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep resolve_step\\(|_execute_step_once\\(|def _run_loop_rounds|async def _resolve|execute_stamped\\(get_action_fn\\(ActionType\\.DISPATCH|_run_resolve in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/executor.py"
  - "grep store_dir|metrology|XDG_CONFIG|HOME|monkeypatch\\.setenv\\(\"HOME\"|autouse in /Users/manta/source/repos/manta/squadron/tests"
  - "grep def _default_store_dir|def metrology_recipe_sink|outcome_store|recipe_sink= in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep ^def run_git|timeout|^REVIEWS_DIR|^TASKS_DIR in /Users/manta/source/repos/manta/squadron/src/squadron/review"
  - "grep replace\\(.*findings|findings=|RecipeReviewInfo\\(|\\.recipe = |recipe= in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/actions"
  - "grep ReviewOutputKey\\.REVIEW_FILE|REVIEW_FILE:|\"review_file\"|saved_path|def _save_review|persist_review|unsaved in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/actions/review.py"
  - "grep def _iter_records in /Users/manta/source/repos/manta/squadron/src/squadron/metrology/store.py"
  - "list_files tests/review/outcomes/**/* in /Users/manta/source/repos/manta/squadron"
  - "list_files tests/pipeline/actions/review_outcome*.py in /Users/manta/source/repos/manta/squadron"
  - "grep sq review outcome (show|set)|## Step 4|## Step 5|reviser in /Users/manta/source/repos/manta/squadron"
  - "grep def get_commands_source in /Users/manta/source/repos/manta/squadron/tests"
  - "grep RecipeReviewInfo\\(|finding_reviewers in /Users/manta/source/repos/manta/squadron/src"
  - "grep _resolve_final_notes\\(|_run_loop_rounds\\(|_loop_closing_commit\\(|commit_each_iteration in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/executor.py"
  - "grep \"template\":|\\\"template\\\"\\]|metadata\\[\\\"template\\\"\\]|TEMPLATE_METADATA|template=template_name in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/actions"
  - "grep ActionContext\\( in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep feedback|_resolve_prompt|_findings_block|DispatchAction in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/fix_prompt_run.py"
  - "grep kept no reply|changed_paths|git status|fail_status|clean=False|FileNotFoundError|porcelain in /Users/manta/source/repos/manta/squadron/tests/pipeline"
turns: 54
promptTokens: 5420795
cachedTokens: 5122274
cacheWriteTokens: 298457
completionTokens: 122031
durationSeconds: 535.7
costUsd: 0.683271
runId: run-20261215-p6-2c6b13ce
squadronVersion: 0.25.13
findings:
  - id: F001
    severity: concern
    category: error-handling-observability
    summary: "A failing `git status` silently turns every `fixed` answer into `not_checked`"
    location: "src/squadron/pipeline/actions/review_outcomes.py:205-211"
  - id: F002
    severity: concern
    category: correctness
    summary: "Unsaved diff reviews in one batch can share a record id and overwrite or delete each other"
    location: "src/squadron/pipeline/actions/review_outcomes.py:267-273"
  - id: F003
    severity: concern
    category: correctness
    summary: "The answer parser misses the bracketed severity tag that the prompt's own labels use"
    location: "src/squadron/review/outcomes/answers.py:28-30"
  - id: F004
    severity: concern
    category: correctness
    summary: "Private function renamed to public with only one call site visible"
    location: "src/squadron/review/addressed/verification.py:24"
  - id: F005
    severity: note
    category: error-handling-observability
    summary: "A kept revise step logs a misleading WARNING, and no test covers that branch"
    location: "src/squadron/pipeline/executor.py:1305-1310"
  - id: F006
    severity: note
    category: architectural-decay
    summary: "The store-error mapping is repeated in three places"
    location: "src/squadron/cli/commands/stats.py:280-283"
  - id: F007
    severity: note
    category: type-contract-debt
    summary: "`finding_reviewers` defaults to empty, so a missing tuple would fail the review rather than drop attribution"
    location: "src/squadron/review/models.py:208"
  - id: F008
    severity: note
    category: correctness
    summary: "`dispatch.py` drops the `cast` import; other uses are not visible"
    location: "src/squadron/pipeline/actions/dispatch.py:13"
  - id: F009
    severity: note
    category: correctness
    summary: "`stats_outcomes` uses `datetime` and `Path` without visible imports"
    location: "src/squadron/cli/commands/stats.py:262"
  - id: F010
    severity: note
    category: other
    summary: "Several new imports and call sites depend on code outside the diff"
    location: "unverified"
---

# Review: code — slice 955

**Verdict:** CONCERNS
**Model:** haiku-line-pass

## Recipe

Recipe `haiku-line-pass`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh | review | haiku-xhigh | claude-haiku-5-5 | ok | 6 findings | $0.6524 |
| review haiku | review | haiku | claude-haiku-5-5 | ok | 5 findings | $0.0304 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 4 → 4 findings | $0.0005 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| haiku | test-debt | CONCERN | src/squadron/metrology/review_outcome_store.py\#MetrologyOutcomeStore.delete | Production store's `delete` idempotence is asserted by the protocol but not tested against the real store |

## Findings

### [CONCERN] A failing `git status` silently turns every `fixed` answer into `not_checked`

`_fix_base` computes `clean` from `changed_paths(cwd)`. When git exits non-zero, `changed_paths` returns an error string (`guarded_commit.py:31-32`). That sets `clean=False` with no log. `_apply_answers` then passes `base_clean=False` to `check_fixed`, which returns `NOT_CHECKED` (`review/outcomes/fix_check.py:36`). The author sees "not checked" with no reason. Timeouts are already logged by `run_git`, so the silent case is specifically a non-zero exit, such as an `index.lock` collision.

The project's failure-mode rule requires each failure path to be observable. The fix-commit path handles the same error explicitly and refuses, naming the git error (`tests/pipeline/test_fix_commit.py:263`). No outcome test makes `git status` fail. Log a WARNING with the git message when `changed` is a string, and add a test that forces that case.

Reviewer: haiku-xhigh

### [CONCERN] Unsaved diff reviews in one batch can share a record id and overwrite or delete each other

`_record_id` uses `review_input_files(result) or files`. A diff review has no input file. If its save fails, `review.py` logs ERROR and returns no review file (around lines 836-848), so `files` is also empty. The id then depends only on project, run, step, and iteration, so every item in a batch gets the same id.

Two effects follow, and neither logs anything:
- The second item's `store.save` overwrites the first item's record.
- If the second item has no answerable finding, `_save_or_delete` calls `store.delete(record_id)` (lines 243-245), which removes the first item's record.

The existing test covers only saved review files (`test_another_iteration_and_another_diff_review_keep_their_own_records`). Include something item-specific in the id, or refuse to record with a WARNING when there is no input file and no saved file. Add a test with two unsaved diff reviews.

Reviewer: haiku-xhigh

### [CONCERN] The answer parser misses the bracketed severity tag that the prompt's own labels use

The revise prompt labels each finding as `Finding 1 [concern] <summary>` (`dispatch.py`, `_findings_block`). `_ANSWER_RE` requires the number to be followed directly by `:`, `-`, or a dash. A reply such as `Finding 1 [concern]: fixed - x` or `Finding 1 (concern): fixed` therefore matches no answer line. The finding is recorded as `unanswered`.

The failure is logged, since `_apply_answers` warns with the count (lines 145-150), so it is not silent. The project's parsing rules ask for lenient handling of format variations, though, and the parser already tolerates bullets, bold, backticks, and `#`. The tests cover separators and markdown but not a bracketed or parenthesized tag. Allow an optional bracketed or parenthesized tag before the separator, and add parametrized cases for it.

Reviewer: haiku-xhigh

### [CONCERN] Private function renamed to public with only one call site visible

`_diff_touches` is renamed to `diff_touches`, and only its definition and one call in `verify_outcomes` change in the diff. Any other reference to the old name, in this module or in tests, would now raise `NameError` or `ImportError`. The diff does not show whether such references exist, so I could not confirm the rename is complete. Grep the repository for `_diff_touches` before merging.

Reviewer: haiku

### [NOTE] A kept revise step logs a misleading WARNING, and no test covers that branch

`_kept_outputs` (`dispatch.py:467-484`) returns a successful result with `paths` and no `response`. `execute` returns that result before `start_answer` runs (`dispatch.py:650-651`). The executor then calls `record_answers` for any successful feedback dispatch, and `record_answers` logs "the dispatch kept no reply; not recorded" (`review_outcomes.py:113-119`). A deliberate skip is reported as a problem. No test reaches this branch. Either skip the call for kept results or log at INFO. This only happens when a revise step is configured `existing: keep`, so it is uncommon.

Reviewer: haiku-xhigh

### [NOTE] The store-error mapping is repeated in three places

The tuple `(MetrologyIdentityError, MetrologyStoreError, OSError)` and the `Error: …` echo appear in `stats.py:280-283`, `cli/commands/review_outcome.py:47-53` (`_store_errors`), and `review_outcomes.py:56` (`_RECORDING_ERRORS`). `stats.py` cannot reuse `_store_errors` because it is private to `review_outcome.py`. Move the mapping into one shared helper that both CLI commands call.

Reviewer: haiku-xhigh

### [NOTE] `finding_reviewers` defaults to empty, so a missing tuple would fail the review rather than drop attribution

`RecipeReviewInfo.finding_reviewers` defaults to `()`. `_finding_dicts` zips it against `structured_findings` with `strict=True` (`review.py:923-938`). `merge_recipe` is the only constructor today, so the lengths match. A future constructor that omits the field would raise `ValueError` inside the review action, which fails the review even though the module contract says a measurement never should. Making the field required moves that mistake to construction time.

Reviewer: haiku-xhigh

### [NOTE] `dispatch.py` drops the `cast` import; other uses are not visible

The import changes from `TYPE_CHECKING, cast` to `TYPE_CHECKING`, and the only `cast` use removed is in `_findings_block`. If any other `cast(` call remains in the file, it raises `NameError` at runtime. The diff does not show the rest of the file.

Reviewer: haiku

### [NOTE] `stats_outcomes` uses `datetime` and `Path` without visible imports

`datetime.strptime` and `Path.cwd()` appear in the new command, but the diff does not add imports for them. They may already be imported above the shown hunk. I could not confirm that.

Reviewer: haiku

### [NOTE] Several new imports and call sites depend on code outside the diff

The following are used but their definitions are not in the diff, so I could not check them: `changed_paths` return type (the `isinstance(changed, str)` check in `_fix_base` assumes an error is returned as a string), `compute_diff_since(..., cwd=)`, `read_head`, `REVIEWS_DIR` being a `Path`, `cast` in `review_outputs.py` and `test_review_recipe.py`, and `RunServices` constructors that do not yet pass `outcome_store`, which would now fail because the field has no default.

Reviewer: haiku

### Run Digest

- Response length: 7112 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 54
- Tokens — prompt / cached / cache write / completion / reasoning: 5420795 / 5122274 / 298457 / 122031 / not computed
- Duration: 535.7 s
- Cost: $0.68
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
