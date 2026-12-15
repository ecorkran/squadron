---
docType: review
layer: project
reviewType: code
slice: later-review-rounds-look-only-at-what-changed
projectRules: [general.md, python.md, sql.md, testing.md]
project: squadron
verdict: FAIL
verdictSource: derived
sourceDocument: project-documents/user/slices/954-slice.later-review-rounds-look-only-at-what-changed.md
aiModel: haiku-line-pass-verified
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20261215
dateUpdated: 20261215
reviewedSha: b2f109331d008abeb42a49f1994d04e2d87791b1
reviewedBlob: d5c72e7aea85408353d409034582f91498dced0b
reviewedBlobCurrent: true
parentBlob: 9934c6eae8a8d54ee456846fb3acd8280c8bffd5
parentBlobCurrent: true
injected: []
filesRead:
  - "src/squadron/review/rounds/gating_scope.py"
  - "src/squadron/pipeline/actions/review.py"
  - "src/squadron/review/models.py"
  - "src/squadron/review/addressed/models.py"
  - "src/squadron/review/parsers.py"
  - "src/squadron/review/addressed/judge.py"
  - "src/squadron/review/addressed/verification.py"
  - "src/squadron/pipeline/actions/findings_addressed/judge.py"
  - "src/squadron/data/templates/judge-findings-addressed.yaml"
  - "src/squadron/pipeline/actions/review_round_finish.py"
  - "src/squadron/review/addressed/screens.py"
  - "src/squadron/review/rounds/sections.py"
  - "src/squadron/pipeline/actions/review_rounds.py"
  - "src/squadron/review/rounds/changed_lines.py"
  - "src/squadron/cli/commands/review.py"
  - "src/squadron/pipeline/actions/review_open_check.py"
searches:
  - "grep _changed_paths|_match_key|_NO_VALUE|_ESCAPED_CELL_CHARS|_cell\\(|_table\\(|merged_verdict|UNVERIFIED_LOCATION|from squadron.recipes.recipe_merge import|from squadron.review.parsers import .*merged_verdict in /Users/manta/source/repos/manta/squadron"
  - "grep def structured_findings|structured_findings:|def to_dict|id=f\"F|F\\{|def _record_from_mapping|finding_id=|def require_capture|def add_optional|def plus|def _resolve_model|def judge_residue|action_type: |import .*UsageRecord in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep fresh in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/actions/findings_addressed"
  - "grep findings-addressed in /Users/manta/source/repos/manta/squadron/src/squadron/data"
  - "grep def _judge_model|def _alias_model|template.model if template in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/actions/review.py"
  - "grep Sequence|_ESCAPED|NO_VALUE|table\\( in /Users/manta/source/repos/manta/squadron/src/squadron/recipes/recipe_merge.py"
  - "grep def screen_byte_identical|def compute_diff_since|def save_review|reviews_dir|def _save_part|class RoundDiff|is_empty|failed_command in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep No gating findings|see the Recipe section|NO_GATING_FINDINGS_LINE|_not_gating_findings_section in /Users/manta/source/repos/manta/squadron"
  - "grep def get_template\\b|def load_all_templates|def _load_template|load_all_templates\\(\\) in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "list_files project-documents/user/reference/**/* in /Users/manta/source/repos/manta/squadron"
  - "list_files **/claude_agent_sdk/_errors.py in /Users/manta/source/repos/manta/squadron"
  - "list_files project-documents/user/reference/{review-recall-cases,review-recall-results/20261122-martian}/*.{yaml,json,py} in /Users/manta/source/repos/manta/squadron"
  - "grep ^class \\w+\\(.*\\): in /Users/manta/source/repos/manta/squadron/.venv/lib/python3.13/site-packages/claude_agent_sdk/_errors.py"
  - "grep _recipe_key|_GROUPINGS\\s*=|carried in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep apply_gating_scope|apply_code_diff_scope|apply_scope_to_result in /Users/manta/source/repos/manta/squadron/src"
  - "grep def from_dict|def record_from_review in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep except \\(RuntimeError, OSError\\)|Content-Length in /Users/manta/source/repos/manta/squadron/project-documents/user/reference/review-recall-results/20261122-martian/judge_sdk_proxy.py"
  - "grep Severity\\.NOTE|Severity\\.PASS|_GATING_SEVERITIES|def concern_plus in /Users/manta/source/repos/manta/squadron/src/squadron/review"
turns: 40
promptTokens: 5238452
cachedTokens: 4829333
cacheWriteTokens: 409069
completionTokens: 118260
durationSeconds: 485.6
costUsd: 1.060175
runId: run-20261215-p6-5a12a81a
squadronVersion: 0.25.14
findings:
  - id: F001
    severity: concern
    category: correctness
    summary: "The hunk-header parser treats an added line that starts with `++ ` as a file header"
    location: "src/squadron/review/rounds/changed_lines.py:61"
  - id: F002
    severity: concern
    category: error-handling-observability
    summary: "`judge_sdk_proxy.py` catches only RuntimeError and OSError, so SDK errors escape"
    location: "project-documents/user/reference/review-recall-results/20261122-martian/judge_sdk_proxy.py:35"
  - id: F003
    severity: fail
    category: correctness
    summary: "NOTE and PASS findings reach the later-round open check as gating findings"
    location: "src/squadron/pipeline/actions/review_round_finish.py:136"
  - id: F004
    severity: concern
    category: correctness
    summary: "The parser reads `carried-from:` from reviewer text, and only later rounds clear it"
    location: "src/squadron/review/parsers.py:909"
  - id: F005
    severity: concern
    category: correctness
    summary: "The judge prompt gives earlier and new findings the same id namespace"
    location: "src/squadron/review/addressed/judge.py:112"
  - id: F006
    severity: concern
    category: correctness
    summary: "Test module uses `ActionResult` and `USAGE_KEY` without an import shown in the diff"
    location: "tests/pipeline/actions/test_review_recipe.py#test_a_later_recipe_round_carries_the_open_finding_and_keeps_both_reviewers"
  - id: F007
    severity: note
    category: documentation-drift
    summary: "The `gating_scope` docstring says every review path calls `apply_gating_scope`"
    location: "src/squadron/review/rounds/gating_scope.py:3"
  - id: F008
    severity: note
    category: documentation-drift
    summary: "Stale planning reference in the `review_rounds` module docstring"
    location: "src/squadron/pipeline/actions/review_rounds.py:3"
  - id: F009
    severity: note
    category: other
    summary: "Every pipeline review now saves under the step cwd, not only `round_scope` reviews"
    location: "src/squadron/pipeline/actions/review.py:950"
  - id: F010
    severity: note
    category: error-handling-observability
    summary: "`_judge_model()` returns None silently, and the judge would then resolve the reviewer's step model"
    location: "src/squadron/pipeline/actions/review.py:593"
  - id: F011
    severity: note
    category: test-debt
    summary: "Weak assertions and test gaps on the new paths"
    location: "tests/pipeline/actions/test_review_round_later.py"
  - id: F012
    severity: note
    category: other
    summary: "Reference scripts index argv without a usage message"
    location: "project-documents/user/reference/review-recall-results/20261122-martian/e13.py"
  - id: F013
    severity: pass
    category: correctness
    summary: "Derived finding ids match the moved findings, and no stale references remain"
    location: "src/squadron/review/models.py:561"
  - id: F014
    severity: note
    category: documentation-drift
    summary: "Module docstring describes the later-round path as unfinished"
    location: "src/squadron/pipeline/actions/review_rounds.py:1-4"
  - id: F015
    severity: note
    category: test-debt
    summary: "Document-review test does not recurse into loop bodies, unlike its sibling helper"
    location: "tests/pipeline/test_builtin_pipelines.py#test_the_document_reviews_stay_without_round_scope"
---

# Review: code — slice 954

**Verdict:** FAIL
**Model:** haiku-line-pass-verified

## Recipe

Recipe `haiku-line-pass-verified`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh | review | haiku-xhigh | claude-haiku-5-5 | ok | 12 findings | $0.7928 |
| review haiku | review | haiku | claude-haiku-5-5 | ok | 5 findings | $0.2665 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 8 → 6 findings | $0.0009 |
| verify haiku-xhigh > sol-r | verify | sol-r | — | harness_failure | 2 not verified | unpriced |
| verify haiku-xhigh > sol-r > opus-high | verify | opus-high | — | ok | confirmed 0 / disputed 0 / undecided 0 | — |
| verify haiku > sol-r | verify | sol-r | — | harness_failure | 1 not verified | unpriced |
| verify haiku > sol-r > opus-high | verify | opus-high | — | ok | confirmed 0 / disputed 0 / undecided 0 | — |

- Failed stage verify haiku-xhigh > sol-r: Error code: 402 - {'error': {'message': 'This request requires more credits, or fewer max_tokens. You requested up to 65536 tokens, but can only afford 36433. To increase, visit https://openrouter.ai/settings/credits and add more credits', 'code': 402, 'metadata': {'limit_source': 'openrouter_credits', 'remedy_hint': 'Add credits at https://openrouter.ai/settings/credits, or lower max_tokens / prompt size to fit your remaining balance.', 'provider_name': None, 'previous_errors': [{'code': 402, 'message': 'This request requires more credits, or fewer max_tokens. You requested up to 65536 tokens, but can only afford 36433. To increase, visit https://openrouter.ai/settings/credits and add more credits'}, {'code': 402, 'message': 'This request requires more credits, or fewer max_tokens. You requested up to 65536 tokens, but can only afford 36433. To increase, visit https://openrouter.ai/settings/credits and add more credits'}]}}, 'user_id': '[redacted]'}
- Failed stage verify haiku > sol-r: Error code: 402 - {'error': {'message': 'This request requires more credits, or fewer max_tokens. You requested up to 65536 tokens, but can only afford 36433. To increase, visit https://openrouter.ai/settings/credits and add more credits', 'code': 402, 'metadata': {'limit_source': 'openrouter_credits', 'remedy_hint': 'Add credits at https://openrouter.ai/settings/credits, or lower max_tokens / prompt size to fit your remaining balance.', 'provider_name': None, 'previous_errors': [{'code': 402, 'message': 'This request requires more credits, or fewer max_tokens. You requested up to 65536 tokens, but can only afford 36433. To increase, visit https://openrouter.ai/settings/credits and add more credits'}, {'code': 402, 'message': 'This request requires more credits, or fewer max_tokens. You requested up to 65536 tokens, but can only afford 36433. To increase, visit https://openrouter.ai/settings/credits and add more credits'}]}}, 'user_id': '[redacted]'}

## Findings

### [CONCERN] The hunk-header parser treats an added line that starts with `++ ` as a file header

`parse_hunk_headers` tests `line.startswith("+++ ")` on every line of the `-U0` output. An added line whose content is `++ text` appears as `+++ text` in the hunk body. The parser takes it for a new file header and rebinds `current` to `text`. Later hunks of the real file are then recorded under a path that is not in the changed set. The real file keeps only the hunks above that line.

A finding on a line the change really added can then fall outside every recorded range. `outside_reason` (`review/rounds/gating_scope.py:73-84`) moves it to "pre-existing", which hides a gating finding. The trigger is narrow, and no test covers it (`tests/review/rounds/test_changed_lines.py`).

Fix: read each hunk's new-side count from its `@@` header and skip that many body lines, so body lines are never read as headers. Add a fixture with an added `++ ` line.

Reviewer: haiku-xhigh

Also raised by haiku: "Added lines that start with `++ ` are parsed as a file header" (src/squadron/review/rounds/changed_lines.py#parse_hunk_headers)

`parse_hunk_headers` treats any line starting with `+++ ` as a new-file header, but an added line whose content begins with `++ ` also appears in `git diff -U0` output as `+++ ...`. The parser then switches `current` to that text (or to a bogus path after stripping `b/`), and later `@@` hunks for the real file are recorded under the wrong path. The changed-line ranges feed `outside_reason`, so a finding could be wrongly moved out of the gate or wrongly kept in it. Fix by reading file headers only before a file's first `@@`, or by tracking hunk body line counts.

### [CONCERN] `judge_sdk_proxy.py` catches only RuntimeError and OSError, so SDK errors escape

The comment says failures are "reported to the harness as an API error, which it retries or records". The SDK's errors derive from `ClaudeSDKError(Exception)` (`.venv/lib/python3.13/site-packages/claude_agent_sdk/_errors.py:6`), not from RuntimeError or OSError. So `CLIConnectionError`, `ProcessError`, `CLIJSONDecodeError` and `MessageParseError` escape `do_POST`. The handler then drops the connection, and the harness sees a transport failure rather than an error it can record.

Line 27 also reads `self.headers["Content-Length"]` outside the try, so a request without that header raises KeyError. The server binds 127.0.0.1 with no authentication, so any local process can spend the subscription through it.

Fix: catch `ClaudeSDKError` as well, return a 500 JSON body for any exception from `ask`, and document the unauthenticated local binding.

Reviewer: haiku-xhigh

Also raised by haiku: "The judge proxy answers only RuntimeError and OSError, so other SDK failures drop the connection" (judge_sdk_proxy.py#Chat.do_POST)

The `except (RuntimeError, OSError)` clause covers only two exception types. Any other exception raised by `ask()` (the SDK's own error types, for example) escapes the handler thread before a response is written. The harness then sees a dropped connection with no logged reason and no structured API error. Catch `Exception` at this process boundary, log it with `logger.exception`, and return the 500 body, or narrow the handled types to the SDK's error classes.

### [FAIL] NOTE and PASS findings reach the later-round open check as gating findings

`finish_later_round` builds `new_records` from every entry of `result.structured_findings`, with no severity filter. The parser keeps NOTE and PASS findings in `result.findings` (`review/parsers.py:880-882` drops only unknown severities). `open_check` documents its argument as "the findings this round's reviewer raised that still gate" (`pipeline/actions/review_open_check.py:99`), so the code breaks its own contract.

The NOTE records then reach three places. `fresh` and `new_ids` in `open_check` use them. The judge's fresh-findings list renders them (`review/addressed/judge.py:114`). `verify_outcomes` accepts them as successors (`review/addressed/verification.py:63`). If the judge answers `F001: moved successor=F001` and the fresh F001 is a NOTE, the check passes. `is_open` in `review/rounds/earlier.py` (MOVED branch) then closes the earlier CONCERN. This is a fail-open on a path the design says must fail closed, and the judge prompt invites naming any fresh finding. Exact-match repeats also drop NOTE findings from the result.

No test covers a NOTE successor or a NOTE repeat (`tests/pipeline/actions/test_review_round_finish.py`, `test_review_open_check.py`). Fix: pass only CONCERN, FAIL and malformed records (what `concern_plus` keeps) into `open_check`. Add a test where the judge names a NOTE successor and the earlier finding must stay open.

Reviewer: haiku-xhigh

### [CONCERN] The parser reads `carried-from:` from reviewer text, and only later rounds clear it

`_extract_findings` sets `ReviewFinding.carried_from` from any `carried-from:` line in a finding body (`parsers.py:909-914`). The model comment says the field is "Never read from a reviewer's own text" (`review/models.py:126-127`). The only clear is in `finish_later_round` (`review_round_finish.py:133-134`), and that runs only for `round_scope: changes` later rounds.

A first review, or any review without `round_scope`, keeps a reviewer-written tag. Such a finding is then saved with a `carried-from:` line. It is flagged `carried` in the outcome record (`pipeline/actions/review_outcomes.py:309`). It also gets the dispatch label "(carried: still open after the last round)" (`pipeline/actions/dispatch.py:1043`).

Fix: clear `carried_from` on the reviewer's result where it is received, before any round logic, for every review path. Keep the parser's read only for saved files.

Reviewer: haiku-xhigh

### [CONCERN] The judge prompt gives earlier and new findings the same id namespace

`judge_residue_core` renders `prior_findings` (the earlier residue) and `fresh_findings` (this round's findings) with the same `_render_findings`. Both lists number from F001: the earlier review's ids come from `parsers.py:928`, and the new ones from `ReviewResult.structured_findings` (`review/models.py:567`). The template asks the judge to name a "fresh-finding-id" as a successor, with no way to tell the two F001s apart.

`verify_outcomes` checks a successor only for membership in the fresh ids (`verification.py:63`), so a colliding id always passes. `is_open` then closes the earlier finding. The gate has this shape already. The round path makes it routine, because two reviews of one template always share the numbering.

Fix: give one side a distinct prefix in the judge input and in the template's output shape, and map outcomes back by that prefix.

Reviewer: haiku-xhigh

### [CONCERN] Test module uses `ActionResult` and `USAGE_KEY` without an import shown in the diff

The new later-round tests construct `ActionResult(...)` and read `USAGE_KEY`. The added import lines in this file do not include either name, and the hunks shown do not reach the import block where they might already be imported. If they are not imported elsewhere in the file, the module fails at collection with a `NameError`. I could not confirm this without reading the file.

Reviewer: haiku

### [NOTE] The `gating_scope` docstring says every review path calls `apply_gating_scope`

The docstring calls it "the one entry point every review path calls". The actual callers are the CLI single code review (`cli/commands/review.py:986`), the CLI recipe save (`cli/commands/review_recipe.py:98`), and pipeline reviews only when `round_scope: changes` is set. `_finish_scoped` returns early when `round_plan` is None. `review_pr` and pipeline reviews without `round_scope` do not gate. Reword the docstring, or state the opt-in.

Reviewer: haiku-xhigh

### [NOTE] Stale planning reference in the `review_rounds` module docstring

The docstring says the later-round path "joins it in Part C". That path (`resolve_round`, `RoundPlan`, `later_round_inputs`) is already in this file. Delete the sentence, or describe what the module holds now.

Reviewer: haiku-xhigh

### [NOTE] Every pipeline review now saves under the step cwd, not only `round_scope` reviews

`_save_part` now passes `reviews_dir=Path(cwd) / REVIEWS_DIR` (also at line 970). Before, `save_review_result` defaulted to the relative `REVIEWS_DIR`, resolved against the process cwd. The change is needed for the round exclusion, but it changes the `review_file` output of every pipeline review. The updated expectations in `test_review_action_parts.py` and `test_review_action_single_file.py` now assert absolute paths. Confirm that nothing reads `review_file` as a relative path, and say so in the commit message.

Reviewer: haiku-xhigh

### [NOTE] `_judge_model()` returns None silently, and the judge would then resolve the reviewer's step model

When the judge template is missing, `_judge_model` returns `None`. `judge_residue` then runs `_resolve_model`, whose cascade reads the reviewer's `step_model` and `profile` params. The design says those must not reach the judge (`findings_addressed/judge.py:34-42`, `:45-72`). The path is latent: `judge_residue_core` fails closed on a missing template (`review/addressed/judge.py:103-108`), and `_load_template` loads templates first. Even so, the rule is to fail explicitly rather than fall back silently. Raise when the judge template is missing.

Reviewer: haiku-xhigh

### [NOTE] Weak assertions and test gaps on the new paths

`test_a_round_range_git_cannot_list_fails_the_step_with_no_reviewer_call` asserts `"could not list" in caplog.text or "could not compute" in (result.error or "")`. Either branch passes, so the test does not show which failure path ran. `test_review_round_finish.py` calls the private `ReviewAction._finding_dicts` behind pyright-ignores.

Missing coverage: a NOTE successor or NOTE repeat (see the FAIL finding), added lines that begin with `++ ` (`tests/review/rounds/test_changed_lines.py`), and a reviewer-written `carried-from:` on a first review.

Reviewer: haiku-xhigh

### [NOTE] Reference scripts index argv without a usage message

`e13.py` reads `sys.argv[2]`, `[3]` and `[4]` with no check, so a short call raises IndexError. `score` divides by zero if a template has no strict golden findings. `ten_case_hits.py` indexes `bugs[e["case"]]` before it checks that the label's case exists, so a bad case key raises KeyError rather than "bad label". One usage check in each script would fix these.

Reviewer: haiku-xhigh

### [PASS] Derived finding ids match the moved findings, and no stale references remain

`structured_findings` is a property derived from `findings` (`models.py:561-579`). So the positional ids `_without_repeats` relies on (`F{n:03d}`) stay aligned after `apply_gating_scope` removes findings. The `UNVERIFIED_LOCATION` import removed from `findings_addressed/screens.py` has no remaining use there. `_changed_paths`, `_cell`, `_table`, `_NO_VALUE`, `_ESCAPED_CELL_CHARS` and `Sequence` have no stale references in the files that held them. `round_scope_of` and `resolve_round` run inside `ReviewAction.execute`'s try, which catches `RoundScopeError` and `EmptyScopeError`.

Reviewer: haiku-xhigh

### [NOTE] Module docstring describes the later-round path as unfinished

The docstring says the later-round path "joins it in Part C", but this same diff adds that path (`resolve_round`, `later_round_inputs`, `stamp_range_end`) to the module. Update the docstring to describe what the module now contains.

Reviewer: haiku

### [NOTE] Document-review test does not recurse into loop bodies, unlike its sibling helper

`_expanded_code_review_params` unpacks loop bodies with `unpack_inner_steps`, but `test_the_document_reviews_stay_without_round_scope` iterates only top-level steps. A `slice` or `tasks` review inside a loop body would not be checked, so the assertion could pass vacuously for those steps. Reuse the same recursion here.

Reviewer: haiku

### Run Digest

- Response length: 14908 chars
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
- Tokens — prompt / cached / cache write / completion / reasoning: 5238452 / 4829333 / 409069 / 118260 / not computed
- Duration: 485.6 s
- Cost: $1.06
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
