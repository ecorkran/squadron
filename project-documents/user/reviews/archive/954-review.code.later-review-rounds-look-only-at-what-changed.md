---
docType: review
layer: project
reviewType: code
slice: later-review-rounds-look-only-at-what-changed
projectRules: [general.md, python.md, sql.md, testing.md]
project: squadron
verdict: CONCERNS
verdictSource: derived
sourceDocument: project-documents/user/slices/954-slice.later-review-rounds-look-only-at-what-changed.md
aiModel: haiku-line-pass-verified
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20261215
dateUpdated: 20261215
reviewedSha: d23398efe516a8a62049ff0699c0f70dd6f0d2b0
reviewedBlob: d5c72e7aea85408353d409034582f91498dced0b
reviewedBlobCurrent: true
parentBlob: 9934c6eae8a8d54ee456846fb3acd8280c8bffd5
parentBlobCurrent: true
revision_number: 1
injected: []
filesRead:
  - "src/squadron/review/addressed/models.py"
  - "src/squadron/pipeline/actions/findings_addressed/judge.py"
  - "src/squadron/data/templates/judge-findings-addressed.yaml"
  - "src/squadron/pipeline/actions/review.py"
  - "src/squadron/review/git_utils.py"
  - "src/squadron/review/addressed/screens.py"
  - "project-documents/user/reference/review-recall-results/20261122-martian/judge_sdk_proxy.py"
  - "src/squadron/review/rounds/changed_lines.py"
searches:
  - "grep _match_key|_one_line|_changed_paths|recipe_merge import .*(_cell|_table|_NO_VALUE|merged_verdict)|_ESCAPED_CELL_CHARS in /Users/manta/source/repos/manta/squadron"
  - "grep round_scope in /Users/manta/source/repos/manta/squadron"
  - "grep earlier_findings in /Users/manta/source/repos/manta/squadron"
  - "grep def structured_findings|def not_gating|def _not_gating_findings_section|def concern_plus|def _record_from_mapping|def _render_summary|NO_GATING in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep UNVERIFIED_LOCATION|CONCERN_PLUS_SEVERITIES\\s*= in /Users/manta/source/repos/manta/squadron/src/squadron/review"
  - "grep ^def get_template|^def load_all_templates|_LOADED|def _ensure_loaded in /Users/manta/source/repos/manta/squadron/src/squadron/review"
  - "grep findings-addressed in /Users/manta/source/repos/manta/squadron/src/squadron/data/templates"
  - "grep load_all_templates|get_template\\(|^model:|^  model: in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/actions/review.py"
  - "grep ^def compute_diff_since|^def changed_paths|^def require_capture|^def run_git|^def _resolve_slice_inputs|^    def _resolve_slice_inputs in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep Sequence|_recipe_key|def _finding_dicts|def _folded|def latest_review in /Users/manta/source/repos/manta/squadron/src"
  - "grep ^ in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep merged_verdict|CONCERN_PLUS_SEVERITIES|_GATING_SEVERITIES|GATING\\s*= in /Users/manta/source/repos/manta/squadron"
  - "grep \"cwd\"\\s*[:=]|inputs\\[\\\"cwd\\\"\\]|\\\"cwd\\\": str in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/review.py"
  - "grep write-tree|#395|snapshot in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep ^\\s*(from|import) squadron\\.(pipeline|cli|recipes|metrology) in /Users/manta/source/repos/manta/squadron/src/squadron/review"
  - "grep ^def add_optional|^def add_optional_float|def plus\\(|class TokenUsage|class CostBasis in /Users/manta/source/repos/manta/squadron/src/squadron/core/usage.py"
  - "grep def record_from_review|def record_from_|self\\._records|self\\.records|def total|def _accumulate|def run_total in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/usage_capture.py"
  - "grep def _inner_step_configs|_validate_round_scope_vs_gate|def _validate_findings_addressed_gates in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/steps/loop.py"
  - "grep ^    (async )?def |^    @staticmethod|^class |^def  in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/actions/review.py"
  - "grep _snapshot_working_tree\\(|def resolve_slice_diff_range|def normalize_diff_spec|resolve_slice_diff_range\\(|normalize_diff_spec\\( in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep ^def compute_changed_lines|^def _outside|^_GATING_SEVERITIES|^def outside_reason|^_TAG_FUSION_RE|^def _without_repeats|^def open_check|if diff\\.is_empty:|^def _apply_composition|context\\.iteration - 1|assert \"could not list\" in caplog|def test_a_round_range_git_cannot_list|def _judge_model|def _revi\u2026 in /Users/manta/source/repos/manta/squadron/src"
  - "grep could not list|def test_a_round_range_git_cannot_list|def test_git_failure_is_logged_at_debug_only|def test_a_hostile_carried_title in /Users/manta/source/repos/manta/squadron/tests"
  - "list_files tests/load/**/*.py in /Users/manta/source/repos/manta/squadron"
  - "grep round_scope|later.round|run_review_with_profile|ReviewAction in /Users/manta/source/repos/manta/squadron/tests/load"
  - "grep judge_residue|findings_addressed|findings-addressed|open_check|compute_diff_since|gating in /Users/manta/source/repos/manta/squadron/tests/load"
  - "grep reviews_dir in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep ReviewOutputKey\\.REVIEW_FILE\\b|outputs\\[\\\"review_file\\\"\\]|get\\(\\\"review_file\\\"\\)|\\\"review_file\\\"\\) in /Users/manta/source/repos/manta/squadron/src/squadron"
turns: 40
promptTokens: 6881662
cachedTokens: 6478332
cacheWriteTokens: 403266
completionTokens: 135911
durationSeconds: 558.3
costUsd: 1.185677
runId: run-20261215-p6-5a12a81a
squadronVersion: 0.25.14
findings:
  - id: F001
    severity: concern
    category: correctness
    summary: "CLI gating classes an uncommitted new file as pre-existing code"
    location: "src/squadron/review/rounds/changed_lines.py:105"
  - id: F002
    severity: concern
    category: security-hygiene
    summary: "Reference judge proxy is an unauthenticated local endpoint that spends the subscription"
    location: "project-documents/user/reference/review-recall-results/20261122-martian/judge_sdk_proxy.py:26"
  - id: F003
    severity: concern
    category: correctness
    summary: "Removed or renamed module-level names may still be referenced elsewhere"
    location: "unverified"
  - id: F004
    severity: note
    category: correctness
    summary: "The empty-round branch of `open_check` skips repeat detection"
    location: "src/squadron/pipeline/actions/review_open_check.py:116"
  - id: F005
    severity: note
    category: correctness
    summary: "The judge's model fallback reads the reviewer's parameters"
    location: "src/squadron/pipeline/actions/review.py:593"
  - id: F006
    severity: note
    category: architectural-decay
    summary: "Two helpers filter the same recipe reviewer list"
    location: "src/squadron/pipeline/actions/review_round_finish.py:90"
  - id: F007
    severity: note
    category: test-debt
    summary: "One round-scope test accepts either of two outcomes"
    location: "tests/pipeline/actions/test_review_round_later.py:201"
  - id: F008
    severity: note
    category: documentation-drift
    summary: "Pipeline review paths changed from relative to absolute, behind a test named \"unchanged\""
    location: "src/squadron/pipeline/actions/review.py:950"
  - id: F009
    severity: note
    category: documentation-drift
    summary: "Comment on the fused-tag regex is out of date"
    location: "src/squadron/review/parsers.py:573"
  - id: F010
    severity: pass
    category: architectural-decay
    summary: "`review/rounds/` has no runtime imports from `pipeline/`"
    location: "src/squadron/review/rounds/earlier.py:1"
  - id: F011
    severity: pass
    category: performance-resource
    summary: "Git and judge work for later rounds stays off the event loop"
    location: "src/squadron/pipeline/actions/review.py:350"
  - id: F012
    severity: note
    category: other
    summary: "Review is limited to the diff text; no file or test was read"
    location: "unverified"
  - id: F013
    severity: note
    category: test-debt
    summary: "Test named for \"changed only the earlier review file\" describes a round where nothing changed"
    location: "tests/pipeline/test_later_round_executor.py#test_a_round_that_changed_only_the_earlier_review_file_exits_by_the_verdict"
---

# Review: code — slice 954

**Verdict:** CONCERNS
**Model:** haiku-line-pass-verified

## Recipe

Recipe `haiku-line-pass-verified`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh | review | haiku-xhigh | claude-haiku-5-5 | ok | 13 findings | $0.9422 |
| review haiku | review | haiku | claude-haiku-5-5 | ok | 7 findings | $0.2430 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 3 → 3 findings | $0.0004 |
| verify haiku-xhigh > sol-r | verify | sol-r | — | harness_failure | 2 not verified | unpriced |
| verify haiku-xhigh > sol-r > opus-high | verify | opus-high | — | ok | confirmed 0 / disputed 0 / undecided 0 | — |
| verify haiku > sol-r | verify | sol-r | — | harness_failure | 1 not verified | unpriced |
| verify haiku > sol-r > opus-high | verify | opus-high | — | ok | confirmed 0 / disputed 0 / undecided 0 | — |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| haiku-xhigh | architectural-decay | CONCERN | src/squadron/pipeline/actions/review.py:315 | `ReviewAction._review` and `_run_part` are well past the function-size guideline |
| haiku-xhigh | architectural-decay | CONCERN | src/squadron/review/rounds/gating_scope.py:38 | The gating-severity set is defined twice |
| haiku-xhigh | test-debt | CONCERN | src/squadron/pipeline/actions/review_open_check.py\#open_check | No load test covers the new later-round path |
| haiku | test-debt | CONCERN | tests/review/rounds/test_gating_scope.py\#test_a_line_past_the_end_of_an_untouched_file_gates | Test named for a line past the end of an untouched file does not test that |
| haiku | test-debt | CONCERN | tests/pipeline/test_findings_addressed_judge.py\#test_usage_is_captured_under_the_given_action_type | Test named for captured usage asserts a missing-capture error |
| haiku | test-debt | CONCERN | tests/pipeline/actions/test_review_recipe.py\#test_a_later_recipe_round_with_no_reviewable_file_runs_no_stage_and_carries_reviewers | Recipe round test's comment and assertions disagree about whether the judge runs |
| haiku | test-debt | CONCERN | tests/pipeline/actions/test_review_round_later.py\#test_a_round_range_git_cannot_list_fails_the_step_with_no_reviewer_call | Weak `or` assertion lets the uncomputable-range test pass on either message |

- Failed stage verify haiku-xhigh > sol-r: Error code: 402 - {'error': {'message': 'This request requires more credits, or fewer max_tokens. You requested up to 65536 tokens, but can only afford 36433. To increase, visit https://openrouter.ai/settings/credits and add more credits', 'code': 402, 'metadata': {'limit_source': 'openrouter_credits', 'remedy_hint': 'Add credits at https://openrouter.ai/settings/credits, or lower max_tokens / prompt size to fit your remaining balance.', 'provider_name': None, 'previous_errors': [{'code': 402, 'message': 'This request requires more credits, or fewer max_tokens. You requested up to 65536 tokens, but can only afford 36433. To increase, visit https://openrouter.ai/settings/credits and add more credits'}, {'code': 402, 'message': 'This request requires more credits, or fewer max_tokens. You requested up to 65536 tokens, but can only afford 36433. To increase, visit https://openrouter.ai/settings/credits and add more credits'}]}}, 'user_id': '[redacted]'}
- Failed stage verify haiku > sol-r: Error code: 402 - {'error': {'message': 'This request requires more credits, or fewer max_tokens. You requested up to 65536 tokens, but can only afford 36433. To increase, visit https://openrouter.ai/settings/credits and add more credits', 'code': 402, 'metadata': {'limit_source': 'openrouter_credits', 'remedy_hint': 'Add credits at https://openrouter.ai/settings/credits, or lower max_tokens / prompt size to fit your remaining balance.', 'provider_name': None, 'previous_errors': [{'code': 402, 'message': 'This request requires more credits, or fewer max_tokens. You requested up to 65536 tokens, but can only afford 36433. To increase, visit https://openrouter.ai/settings/credits and add more credits'}, {'code': 402, 'message': 'This request requires more credits, or fewer max_tokens. You requested up to 65536 tokens, but can only afford 36433. To increase, visit https://openrouter.ai/settings/credits and add more credits'}]}}, 'user_id': '[redacted]'}

## Findings

### [CONCERN] CLI gating classes an uncommitted new file as pre-existing code

`compute_changed_lines` builds both its hunks and its path list from `git diff` output (lines 105–115). `git diff` never lists untracked files. `gating_scope._outside` (gating_scope.py:73–84) treats an existing file that the diff does not list as outside the change. So a finding in a brand-new, uncommitted file is classed `pre-existing`, moved out of `findings`, and the verdict is lowered.

The CLI `--diff` path does not snapshot the working tree. `normalize_diff_spec` (git_utils.py:478, called from cli/commands/review.py:1490) does not call `_snapshot_working_tree`. Only `resolve_slice_diff_range` does (git_utils.py:752). The pipeline path is safe, because the slice snapshot runs `git add -A` on a scratch index (git_utils.py:682). The judge's round diff does include untracked files, since `compute_diff_since` reads `git status --porcelain` (screens.py:106–118). So the two measurements disagree about the same tree.

The existing CLI test uses an untracked `src/other.py` as its "pre-existing" file (`add_untouched_file`), which encodes exactly the case that conflates with a new file. No test covers a new untracked file that holds a finding.

Fix: list untracked, non-excluded files as wholly changed in `ChangedLines.paths` (for example via `git ls-files --others --exclude-standard`), and add a test with a new untracked file holding a finding. I rated this CONCERN rather than FAIL because the reviewer has to raise a finding on an untracked file for it to matter. When it does, the result is a misreported finding that lowers the verdict.

Reviewer: haiku-xhigh

### [CONCERN] Reference judge proxy is an unauthenticated local endpoint that spends the subscription

The server binds `127.0.0.1` (line 42). `do_POST` (line 26) parses any body with no token, no `Origin` or `Host` check, and no `Content-Type` check. A simple cross-origin `text/plain` POST from any page open in the same browser is accepted and runs a model turn on the user's Claude subscription. The browser cannot read the response cross-origin, but the spend still happens. DNS rebinding would allow reads as well.

Line 27 has a second problem: a missing `Content-Length` header raises `KeyError` with no HTTP response.

Fix: require a per-run random secret in a custom header, which forces a preflight the server then refuses. Reject any request carrying `Origin`, check that `Host` is `127.0.0.1:<port>`, and return 400 when `Content-Length` is missing. I rated this CONCERN because it is a dev-run script that binds loopback only.

Reviewer: haiku-xhigh

### [CONCERN] Removed or renamed module-level names may still be referenced elsewhere

The diff removes or renames several names: `recipe_merge.merged_verdict` (moved to `parsers`), `recipe_merge._cell`, `_table` and `_NO_VALUE`, `git_utils._changed_paths` (now `changed_paths`), `addressed.judge._one_line` (now `one_line`), and `findings_addressed.screens._match_key` (now `match_key`). The visible call sites were updated. Any unshown importer or in-file use of the old names would fail at import or at runtime. This needs a repository-wide search, which I could not run.

Reviewer: haiku

### [NOTE] The empty-round branch of `open_check` skips repeat detection

When `diff.is_empty`, `open_check` returns at line 116 before `repeat_ids` runs. A new finding that re-raises an earlier one is then not dropped, so it appears twice in the later round. D6 and D7 rule that out. Reachability is narrow: the reviewer must have run on reviewable files while the working tree since the earlier range end is empty, for example after the user reverted the revise.

Even if the branch is reached, `repeat_ids` only matches EXACT_MATCH-settled outcomes, and this branch produces only BYTE_IDENTICAL ones. A fix would need `screen_exact_match` in this branch too. No test covers the case.

Reviewer: haiku-xhigh

### [NOTE] The judge's model fallback reads the reviewer's parameters

`_judge_model()` calls `get_template` without `load_all_templates()`. A `None` return sends `judge_residue` through `_resolve_model`. That reads `profile`, `judge` and `step_model` from the review step (findings_addressed/judge.py:52–71), which `_resolve_given_model` exists to keep out of the judge.

This is unreachable today. `_review` loads templates through `_load_template` (review.py:317, 467) before the judge lookup, and the judge template declares `model: sonnet` (judge-findings-addressed.yaml:54). Load the templates inside `_judge_model`, or raise when the judge template is missing, rather than returning `None`.

Reviewer: haiku-xhigh

### [NOTE] Two helpers filter the same recipe reviewer list

`_without_repeats` (lines 90–98) and `gating_scope._drop_reviewers` (gating_scope.py:140–146) each reindex `recipe.finding_reviewers` by the positions of the findings kept, then call `dataclasses.replace`. Move one function into a shared module and call it from both.

Reviewer: haiku-xhigh

### [NOTE] One round-scope test accepts either of two outcomes

`assert "could not list" in caplog.text or "could not compute" in (result.error or "")` passes whichever message appears. A regression that drops one of them still passes. Assert on the message `resolve_round` guarantees, the `EmptyScopeError` text.

Reviewer: haiku-xhigh

### [NOTE] Pipeline review paths changed from relative to absolute, behind a test named "unchanged"

`_save_part` now passes `reviews_dir=Path(cwd) / REVIEWS_DIR` (lines 950 and 970). Pipeline reviews are therefore written under the step's `cwd`, and `outputs["review_file"]` is absolute, where it used to be relative to the process cwd. The change looks intended, since `round_exclusions` is relative to the cwd git runs in (rounds/changed_lines.py). The consumers I checked (`run_outcome`, `summary_artifacts`, `review_revise`) take the path as given.

But `tests/pipeline/actions/test_review_action_single_file.py` still calls its case `test_single_task_file_review_is_unchanged` while its expected output changed. Rename the test, and note the path change in the DEVLOG.

Reviewer: haiku-xhigh

### [NOTE] Comment on the fused-tag regex is out of date

The comment above `_TAG_FUSION_RE` (lines 573–575) lists `category:`, `location:` and `conflicts-with:`. The regex at line 576 now also matches `carried-from:`. Update the comment.

Reviewer: haiku-xhigh

### [PASS] `review/rounds/` has no runtime imports from `pipeline/`

I searched `src/squadron/review` for `pipeline`, `cli`, `recipes` and `metrology` imports. The only hit is a `TYPE_CHECKING` import of `ActionResult` in `review/addressed/models.py:22`. The layering claim in the module docstrings holds.

Reviewer: haiku-xhigh

### [PASS] Git and judge work for later rounds stays off the event loop

`resolve_round` (line 350), `apply_scope_to_result`, `stamp_range_end_off_thread`, the `apply_gating_scope` call in `finish_later_round`, `_round_diff` in `open_check`, and the review_recipe save all run under `asyncio.to_thread`. The new synchronous work on the loop is dict and list handling. The later-round path also skips the pre-existing `assert_reviewable_scope` call, which still runs on the loop for first rounds.

Reviewer: haiku-xhigh

### [NOTE] Review is limited to the diff text; no file or test was read

No tools were available, so no file was opened and no test was run. Claims about code outside the hunks, and any PASS, would need a read of the underlying files to be verified.

Reviewer: haiku

### [NOTE] Test named for "changed only the earlier review file" describes a round where nothing changed

The docstring says the revise changed nothing, and the fake revise step never commits. The name says the round changed only the earlier review file. The behavior tested is "no change at all", so the name should match it.

Reviewer: haiku

### Run Digest

- Response length: 12246 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 40
- Tokens — prompt / cached / cache write / completion / reasoning: 6881662 / 6478332 / 403266 / 135911 / not computed
- Duration: 558.3 s
- Cost: $1.19
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
