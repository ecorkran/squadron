---
docType: review
layer: project
reviewType: code
slice: judge-pr-findings-before-posting
projectRules: [general.md, python.md, shell.md, sql.md, testing.md]
project: squadron
verdict: CONCERNS
verdictSource: derived
sourceDocument: project-documents/user/slices/389-slice.judge-pr-findings-before-posting.md
aiModel: haiku-line-pass
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20261223
dateUpdated: 20261223
reviewedSha: ec3433408a5f923a576fb9c636ac807c3aafc0f5
reviewedBlob: f00bb7ad8da058bc01bb4d0d9950ebca973b58aa
reviewedBlobCurrent: true
injected: []
filesRead:
  - "src/squadron/cli/commands/review_pr_judge.py"
  - "src/squadron/cli/commands/review_pr.py"
  - "src/squadron/cli/commands/review_pr_from.py"
  - "src/squadron/recipes/pr_judge.py"
  - "src/squadron/cli/commands/review_recipe.py"
  - "src/squadron/review/saved_pr_review.py"
  - "src/squadron/review/postable_review.py"
  - "src/squadron/recipes/comb_call.py"
  - "src/squadron/recipes/kept_findings.py"
  - "src/squadron/models/aliases.py"
  - "src/squadron/recipes/model_ref.py"
  - "project-documents/user/slices/389-slice.judge-pr-findings-before-posting.md"
  - "src/squadron/recipes/decisions.py"
  - "src/squadron/core/file_write.py"
  - "src/squadron/review/persistence.py"
  - "src/squadron/cli/commands/benchmark_run.py"
  - "src/squadron/cli/commands/review_revise.py"
searches:
  - "grep . in /Users/manta/source/repos/manta/squadron/src/squadron/recipes/pr_judge.py"
  - "grep class CliPersist|def run\\(|def paths|self\\.paths|_saved|_done|_ran in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/review_recipe.py"
  - "grep def _exit_on|def _resolve_save_outcome in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/review.py"
  - "grep SCORED_SEVERITIES|class StructuredFinding|def level|class ReviewResult|recipe:|class RecipeReviewInfo|complete: in /Users/manta/source/repos/manta/squadron/src/squadron/review/models.py"
  - "grep def archive_existing_review|ARCHIVE_SUBDIR = in /Users/manta/source/repos/manta/squadron/src/squadron/review/persistence.py"
  - "grep complete=|\\.complete\\b|Verdict\\.UNKNOWN|UNKNOWN in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep \\.complete\\b|complete=|incomplete in /Users/manta/source/repos/manta/squadron/src/squadron/recipes"
  - "grep PostableReview\\(|_cost\\(\\)|_refuse\\b|_refuse\\(|from squadron.cli.commands.review_pr_from import|_recall_finding\\( in /Users/manta/source/repos/manta/squadron"
  - "grep D5|424|PASS in /Users/manta/source/repos/manta/squadron/project-documents/user/slices/389-slice.judge-pr-findings-before-posting.md"
  - "grep post_saved_review\\(|class _Result|recipe = None in /Users/manta/source/repos/manta/squadron/tests"
  - "grep def decisions_by_finding|def call_comb|class CallResult|class ParsedDecisions|duplicate_decisions|unknown_ids|def from_error|def json_fields|def write_new_file|def stage_model|def model_allows_tools|def verdict_from_severities|def builtin_template|COMB_TEMPLATE_NAME =|def finding_id_at in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep verdict = \"PASS\"|class _Result|class FakeResult|class _Fake in /Users/manta/source/repos/manta/squadron/tests/cli"
  - "grep line-length|\\[tool\\.ruff|exclude|extend-exclude|\\[tool\\.pyright\\]|include =|select =|project-documents in /Users/manta/source/repos/manta/squadron/pyproject.toml"
  - "grep inject|untrusted|hostile|manipulat|adversar in /Users/manta/source/repos/manta/squadron/project-documents/user/slices/389-slice.judge-pr-findings-before-posting.md"
  - "grep ^.{105,}$ in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep ^.{105,}$ in /Users/manta/source/repos/manta/squadron/tests"
  - "grep class ProviderTimeoutError|class ProviderError|class ProviderTimeout in /Users/manta/source/repos/manta/squadron/src/squadron/providers"
  - "grep nothing is saved|no model is called|No review runs in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands"
  - "grep sys\\.argv|argv\\[ in /Users/manta/source/repos/manta/squadron/project-documents/user/reference/review-recall-results/20261122-martian/convert.py"
  - "grep _rev_parse|_HybridRunner|_ok\\(|_run_git|_patch_host_with_hybrid_runner|_pr_resolve_payload|_discussions_payload|_mock_sdk_agent|GITHUB in /Users/manta/source/repos/manta/squadron/tests/cli/test_review_pr_worktree.py"
  - "grep def _imported_modules|def _is_or_is_under|^_SRC\\b in /Users/manta/source/repos/manta/squadron/tests/codehost/test_import_boundaries.py"
  - "grep class WorktreeCreationError|def __init__ in /Users/manta/source/repos/manta/squadron/src/squadron/codehost/worktree.py"
  - "grep ^(def |RECORD|HEAD_SHA|class )(fail|resolve_script|runner_of|ok|fixture|comments_page|stub_review_result|arm|RECORD|HEAD_SHA)\\b|^RECORD =|^HEAD_SHA =|def arm_from|def summary_write|def review_write|def summary_update|def read_script|def threads_page|def thread_node|def marked_body|def existing_summa\u2026 in /Users/manta/source/repos/manta/squadron/tests/cli"
  - "grep --drop|--judge|--from in /Users/manta/source/repos/manta/squadron"
  - "grep judge in /Users/manta/source/repos/manta/squadron/commands"
  - "grep --drop|--judge|--from|pr_judge in /Users/manta/source/repos/manta/squadron"
  - "grep glob\\(|rglob\\(|iterdir\\(|\\*\\.json|\\.json\" in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep _REVIEW_FILE_GLOB\\s*=|pattern = |pattern= in /Users/manta/source/repos/manta/squadron/src/squadron"
turns: 48
promptTokens: 3649288
cachedTokens: 3346860
cacheWriteTokens: 302384
completionTokens: 84382
durationSeconds: 340.3
costUsd: 0.505687
runId: run-20261223-p6-b759cb78
squadronVersion: 0.26.1
findings:
  - id: F001
    severity: concern
    category: correctness
    summary: "`e16.py` pairs a judged finding with the wrong `matched_candidate` when the title is reworded"
    location: "project-documents/user/reference/review-recall-results/20261122-martian/e16.py"
  - id: F002
    severity: concern
    category: correctness
    summary: "`e16.py` counts `reworded` from the wrong comparison"
    location: "project-documents/user/reference/review-recall-results/20261122-martian/e16.py"
  - id: F003
    severity: concern
    category: error-handling-observability
    summary: "`judge_pr.py` does not catch errors per case, so a failure can leave a partial `.part` file behind"
    location: "project-documents/user/reference/review-recall-results/20261122-martian/judge_pr.py#judge_one"
  - id: F004
    severity: concern
    category: correctness
    summary: "`review_pr.py` runs the judge's `_judge` before checking for `--post` in the non-judge path, and `verdict` is taken from the wrong result when judging"
    location: "src/squadron/cli/commands/review_pr.py:530"
  - id: F005
    severity: concern
    category: consistency-rot
    summary: "`review_pr_judge.py` builds an `ExitStack` around a single context manager"
    location: "src/squadron/cli/commands/review_pr_judge.py#run_judge"
  - id: F006
    severity: concern
    category: consistency-rot
    summary: "`refusal.py` changes the `refuse` output by adding `soft_wrap=True` and `escape` is applied only to the message"
    location: "src/squadron/cli/commands/refusal.py:17"
  - id: F007
    severity: note
    category: documentation-drift
    summary: "`PostableReview` says an incomplete review is never posted as PASS, but `--from --drop` without `--judge` can do that"
    location: "src/squadron/review/postable_review.py:27-28"
  - id: F008
    severity: note
    category: other
    summary: "A judge DROP can change the exit code, which the design's risk section does not mention"
    location: "src/squadron/cli/commands/review_pr.py:552"
  - id: F009
    severity: note
    category: architectural-decay
    summary: "`review_pr()` keeps growing past the function and file guidelines"
    location: "src/squadron/cli/commands/review_pr.py#review_pr"
---

# Review: code — slice 389

**Verdict:** CONCERNS
**Model:** haiku-line-pass

## Recipe

Recipe `haiku-line-pass`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh | review | haiku-xhigh | claude-haiku-5-5 | ok | 4 findings | $0.4823 |
| review haiku | review | haiku | claude-haiku-5-5 | ok | 7 findings | $0.0234 |
| dedupe haiku | dedupe | haiku | — | ok | no call | — |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| haiku-xhigh | documentation-drift | CONCERN | src/squadron/cli/commands/review_pr_from.py:3 | `--from` docs say no model is called and nothing is saved, which `--judge` now contradicts |
| haiku | architectural-decay | CONCERN | src/squadron/recipes/pr_judge.py | `recipes/pr_judge.py` imports `typer` through a dependency rule that the test only partly enforces |

## Findings

### [CONCERN] `e16.py` pairs a judged finding with the wrong `matched_candidate` when the title is reworded

`index = max(posted, key=lambda i: ratio(posted[i], matched))` picks the closest title among all posted findings, with no threshold. The result is then used for `reasons` lookups and for `state`. Any golden comment whose candidate has no close match is still attributed to whichever finding scores highest, and it is reported as "dropped" if that finding happens to be dropped. The `CHECK_BELOW` list only prints these matches, it does not exclude them from `lines`. The harness output could therefore list an unrelated dropped finding as a lost golden match.

Reviewer: haiku

### [CONCERN] `e16.py` counts `reworded` from the wrong comparison

`reworded += score < 1` counts every golden match whose best score is below 1.0. That includes matches that are unrelated, not just reworded titles. The printed "titles were reworded" count is therefore an overcount, and the label misreports what it measures.

Reviewer: haiku

### [CONCERN] `judge_pr.py` does not catch errors per case, so a failure can leave a partial `.part` file behind

`judge_one` writes `target.with_name(target.name + ".part")` and then calls `os.replace`. If `write_text` fails after creating the `.part` file, that file stays on disk. Nothing removes it, and the next run skips the case only when the final file exists, so a stale `.part` is never read. This is minor, but it is a leftover on a failure path. The `gather(..., return_exceptions=True)` collection is correct.

Reviewer: haiku

### [CONCERN] `review_pr.py` runs the judge's `_judge` before checking for `--post` in the non-judge path, and `verdict` is taken from the wrong result when judging

`verdict = result.verdict` is assigned before the `if post:` block. When `--judge` changes the verdict, the new value is assigned inside the block only. This is correct only if `judgement` is set exactly when `post` is set. `check_judge_options` enforces `--judge` requires `--post`, so the code is consistent, but the invariant lives in another module and nothing here asserts it. If the two checks drift apart, the exit verdict silently falls back to the unjudged result.

Reviewer: haiku

### [CONCERN] `review_pr_judge.py` builds an `ExitStack` around a single context manager

`run_judge` wraps `scratch` in an `ExitStack` only to call `enter_context` once. The comment explains that the `try` covers entry only. A plain `with scratch as entered:` containing the `try` would be simpler and does the same thing. The extra abstraction is unneeded complexity under the project's "resist adding complexity" rule.

Reviewer: haiku

### [CONCERN] `refusal.py` changes the `refuse` output by adding `soft_wrap=True` and `escape` is applied only to the message

The `refuse` helper now sets `soft_wrap=True`, which the previous `_refuse` did not. This changes how long refusal messages print for every existing caller, including `--from` refusals. The change is not explained in the diff and no test in the shown diff covers it.

Reviewer: haiku

### [NOTE] `PostableReview` says an incomplete review is never posted as PASS, but `--from --drop` without `--judge` can do that

The docstring says an incomplete review "must never be posted as PASS (389 D5)". On the `--from --drop` path without `--judge`, `drop_findings` recomputes the verdict from what is left (`src/squadron/review/saved_pr_review.py:158-160`). It keeps `complete` but does not consult it, so PASS can be posted. The slice design accepts this as a gap tracked in #424, and `tests/review/test_saved_pr_review.py#test_dropping_findings_keeps_complete_and_387s_verdict` asserts PASS as the expected result. No code change is needed for this slice. The docstring should say the guarantee holds only on the judged path, so a later reader does not take it as enforced.

Reviewer: haiku-xhigh

### [NOTE] A judge DROP can change the exit code, which the design's risk section does not mention

Under `--judge`, `verdict` is the post-judge verdict (`review_pr.py:551-552`), and `_exit_on` uses it (`review_pr.py:563`). A FAIL that the judge drops exits 0, as `docs/COMMANDS.md:193` describes. The slice's technical-risks section says PR text that steers the judge "can do nothing else" (slice doc, around lines 705-711). That understates it: a PR author who can steer the judge can also turn a gating FAIL into exit 0 for a CI job that reads the exit code. The design already accepts this for unattended use and defers it to 388. The risk bullet should name the exit-code effect so the deferral covers it.

Reviewer: haiku-xhigh

### [NOTE] `review_pr()` keeps growing past the function and file guidelines

`review_pr` now spans about 330 lines (`review_pr.py:232-563`), and the file is 563 lines. The project guideline is about 50 lines per function and 300 per file, and the file header already records this debt. The diff adds the `_saved_path`, `_judge_failed` and `_judge` closures and two more branches (`review_pr.py:483-528`, `546-552`). The judge logic itself is well placed in `review_pr_judge.py`, so the growth is wiring. Moving the post block into a helper would stop the next change to this command from adding to it.

Reviewer: haiku-xhigh

### Run Digest

- Response length: 6134 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 48
- Tokens — prompt / cached / cache write / completion / reasoning: 3649288 / 3346860 / 302384 / 84382 / not computed
- Duration: 340.3 s
- Cost: $0.51
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
