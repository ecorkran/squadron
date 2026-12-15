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
reviewedSha: bf5e6f3069de4b327efba64b2836db6004ace586
reviewedBlob: d5c72e7aea85408353d409034582f91498dced0b
reviewedBlobCurrent: true
parentBlob: 9934c6eae8a8d54ee456846fb3acd8280c8bffd5
parentBlobCurrent: true
revision_number: 2
injected: []
filesRead:
  - "src/squadron/review/builders/code.py"
  - "src/squadron/pipeline/actions/review.py"
  - "src/squadron/review/models.py"
  - "src/squadron/review/addressed/verification.py"
  - "src/squadron/pipeline/usage_capture.py"
  - "src/squadron/review/review_client.py"
  - "src/squadron/pipeline/actions/review_outputs.py"
  - "src/squadron/review/addressed/models.py"
  - "src/squadron/review/addressed/screens.py"
  - "src/squadron/review/git_utils.py"
  - "src/squadron/pipeline/actions/review_rounds.py"
  - "project-documents/user/reference/review-recall-results/20261122-martian/judge_sdk_proxy.py"
  - "src/squadron/pipeline/actions/findings_addressed/judge.py"
  - "src/squadron/review/parsers.py"
searches:
  - "grep diff_injection|inject_diff|def _inject|diff_text|\"diff\"\\] in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep def _folded|def _finding_dicts|def _part_result|def _save_part|def latest_review|def compute_diff_since|def screen_byte_identical|def _inner_step_configs|def changed_paths|def run_git in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep prior_outputs\\[|prior_outputs=|def _output_key|f\"\\{.*iteration.*\\}-|outputs\\[key\\]|outputs\\[.*\\] =  in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline"
  - "grep def prior_output_key in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline"
  - "grep def recipe_usage_record|partial=|unpriced in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep _one_line|_render_findings\\(|_match_key|_changed_paths|_NO_VALUE|_ESCAPED_CELL_CHARS|recipe_merge import.*merged_verdict|from squadron.recipes.recipe_merge import|_table\\(|_cell\\(|see the Recipe section in /Users/manta/source/repos/manta/squadron"
  - "grep def fold_review_parts in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep findings-addressed|JUDGE_TEMPLATE_NAME = in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep ^model:|^name:|^output:|^template: in /Users/manta/source/repos/manta/squadron/src/squadron/data/templates/judge-findings-addressed.yaml"
  - "grep \"cwd\":|inputs\\[\\\"cwd\\\"\\]|inputs = \\{|review\\.inputs|inputs: dict in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands"
  - "grep parse_review_output\\(|_extract_findings\\( in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep from squadron\\.pipeline|import squadron\\.pipeline in /Users/manta/source/repos/manta/squadron/src/squadron/review"
  - "grep ^def (_git|git|run_test_git)\\(|^    def _git\\( in /Users/manta/source/repos/manta/squadron/tests"
  - "grep _recipe_key|_GROUPINGS = |def _recipe_key in /Users/manta/source/repos/manta/squadron/src/squadron/stats/outcome_report.py"
  - "grep _resolve_rules\\(|apply_code_diff_scope|apply_gating_scope\\(|run_review_with_profile\\( in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep round_scope|template: |- review:|review:$|type: review|^\\s*- (review|implement|gate|loop|dispatch|commit): in /Users/manta/source/repos/manta/squadron/src/squadron/data/pipelines"
  - "grep def _base_inputs|\"diff\"|diff_exclude|def _validate_inputs in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/actions/review.py"
  - "grep ROUND_SCOPE_KEY|RoundScope\\.|template.*code|BuiltinReviewTemplate.CODE in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep def _not_gating_findings_section|EMPTY_ROUND_NOTE|NO_GATING_FINDINGS_LINE in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep def validate_round_scope|def _judge_model|def _without_repeats|def _earlier_end|latest_review\\(list|could not list\" in caplog|def test_a_round_range_git_cannot_list|def _drop_reviewers|reviews_dir=Path\\(cwd\\)|NO_GATING_FINDINGS_LINE = |def require_diff|if round_scope is RoundScope.CHANGES|judge_mode\u2026 in /Users/manta/source/repos/manta/squadron"
  - "grep ^ in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/actions/review.py"
  - "grep ^ in /Users/manta/source/repos/manta/squadron/src/squadron/review/persistence.py"
  - "grep location_verified\\s*=|def _verify_location|def verify_location|location_verified = in /Users/manta/source/repos/manta/squadron/src/squadron/review"
  - "list_files project-documents/user/reference/review-recall-results/20261122-martian/*.py in /Users/manta/source/repos/manta/squadron"
turns: 47
promptTokens: 6417835
cachedTokens: 5993713
cacheWriteTokens: 424066
completionTokens: 139224
durationSeconds: 574.8
costUsd: 1.190745
runId: run-20261215-p6-5a12a81a
squadronVersion: 0.25.14
findings:
  - id: F001
    severity: concern
    category: correctness
    summary: "`round_scope: changes` is accepted on document templates, so the code-diff gate can move a document review's findings out"
    location: "src/squadron/pipeline/steps/utils.py:112"
  - id: F002
    severity: concern
    category: correctness
    summary: "`_judge_model()` falls back silently to the review step's model"
    location: "src/squadron/pipeline/actions/review.py:593"
  - id: F003
    severity: concern
    category: correctness
    summary: "A later round looks for the most recent review of any template, but its docstring says \"this template\""
    location: "src/squadron/pipeline/actions/review_rounds.py:172"
  - id: F004
    severity: concern
    category: correctness
    summary: "ten_case_hits.py drops disputed labels but still counts their findings, so the consistency check fails whenever any entry is disputed"
    location: "project-documents/user/reference/review-recall-results/20261122-martian/ten_case_hits.py"
  - id: F005
    severity: concern
    category: error-handling-observability
    summary: "judge_sdk_proxy request handler lets malformed requests escape as unhandled exceptions"
    location: "project-documents/user/reference/review-recall-results/20261122-martian/judge_sdk_proxy.py#Chat.do_POST"
  - id: F006
    severity: note
    category: consistency-rot
    summary: "Two different constants share the name `EMPTY_ROUND_NOTE`"
    location: "src/squadron/pipeline/actions/review_open_check.py:41"
  - id: F007
    severity: note
    category: consistency-rot
    summary: "Test git helpers are duplicated again"
    location: "tests/pipeline/actions/round_check_support.py:19"
  - id: F008
    severity: note
    category: test-debt
    summary: "The \"git could not list\" test passes on either of two messages"
    location: "tests/pipeline/actions/test_review_round_later.py:201"
  - id: F009
    severity: note
    category: architectural-decay
    summary: "`_without_repeats` duplicates `_drop_reviewers`"
    location: "src/squadron/pipeline/actions/review_round_finish.py:90"
  - id: F010
    severity: note
    category: architectural-decay
    summary: "`pipeline/actions/review.py` is 1138 lines"
    location: "src/squadron/pipeline/actions/review.py"
  - id: F011
    severity: note
    category: error-handling-observability
    summary: "The judge proxy's request handling can drop connections with no response, and has no timeout"
    location: "project-documents/user/reference/review-recall-results/20261122-martian/judge_sdk_proxy.py:29"
  - id: F012
    severity: note
    category: consistency-rot
    summary: "Reference scripts do not meet the Python rules"
    location: "project-documents/user/reference/review-recall-results/20261122-martian/ten_case_hits.py"
  - id: F013
    severity: note
    category: other
    summary: "Review is diff-only; surrounding files and callers were not read"
    location: "unverified"
  - id: F014
    severity: note
    category: consistency-rot
    summary: "Module renames may leave stale imports and references in files outside the diff"
    location: "unverified"
  - id: F015
    severity: note
    category: test-debt
    summary: "A weak OR assertion lets the round-range failure test pass on either of two different outcomes"
    location: "tests/pipeline/actions/test_review_round_later.py#test_a_round_range_git_cannot_list_fails_the_step_with_no_reviewer_call"
  - id: F016
    severity: note
    category: correctness
    summary: "e13.py divides by zero when a template has no hits and no false flags"
    location: "project-documents/user/reference/review-recall-results/20261122-martian/e13.py"
---

# Review: code — slice 954

**Verdict:** CONCERNS
**Model:** haiku-line-pass-verified

## Recipe

Recipe `haiku-line-pass-verified`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh | review | haiku-xhigh | claude-haiku-5-5 | ok | 10 findings | $0.9565 |
| review haiku | review | haiku | claude-haiku-5-5 | ok | 7 findings | $0.2337 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 5 → 5 findings | $0.0006 |
| verify haiku-xhigh > sol-r | verify | sol-r | — | harness_failure | 3 not verified | unpriced |
| verify haiku-xhigh > sol-r > opus-high | verify | opus-high | — | ok | confirmed 0 / disputed 0 / undecided 0 | — |
| verify haiku > sol-r | verify | sol-r | — | harness_failure | 2 not verified | unpriced |
| verify haiku > sol-r > opus-high | verify | opus-high | — | ok | confirmed 0 / disputed 0 / undecided 0 | — |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| haiku | test-debt | CONCERN | tests/pipeline/test_builtin_pipelines.py\#test_the_document_reviews_stay_without_round_scope | The "document reviews stay without round_scope" test checks only top-level steps, so loop-body reviews are never checked |

- Failed stage verify haiku-xhigh > sol-r: Error code: 402 - {'error': {'message': 'This request requires more credits, or fewer max_tokens. You requested up to 65536 tokens, but can only afford 36433. To increase, visit https://openrouter.ai/settings/credits and add more credits', 'code': 402, 'metadata': {'limit_source': 'openrouter_credits', 'remedy_hint': 'Add credits at https://openrouter.ai/settings/credits, or lower max_tokens / prompt size to fit your remaining balance.', 'provider_name': None, 'previous_errors': [{'code': 402, 'message': 'This request requires more credits, or fewer max_tokens. You requested up to 65536 tokens, but can only afford 36433. To increase, visit https://openrouter.ai/settings/credits and add more credits'}, {'code': 402, 'message': 'This request requires more credits, or fewer max_tokens. You requested up to 65536 tokens, but can only afford 36433. To increase, visit https://openrouter.ai/settings/credits and add more credits'}]}}, 'user_id': '[redacted]'}
- Failed stage verify haiku > sol-r: Error code: 402 - {'error': {'message': 'This request requires more credits, or fewer max_tokens. You requested up to 65536 tokens, but can only afford 36433. To increase, visit https://openrouter.ai/settings/credits and add more credits', 'code': 402, 'metadata': {'limit_source': 'openrouter_credits', 'remedy_hint': 'Add credits at https://openrouter.ai/settings/credits, or lower max_tokens / prompt size to fit your remaining balance.', 'provider_name': None, 'previous_errors': [{'code': 402, 'message': 'This request requires more credits, or fewer max_tokens. You requested up to 65536 tokens, but can only afford 36433. To increase, visit https://openrouter.ai/settings/credits and add more credits'}, {'code': 402, 'message': 'This request requires more credits, or fewer max_tokens. You requested up to 65536 tokens, but can only afford 36433. To increase, visit https://openrouter.ai/settings/credits and add more credits'}]}}, 'user_id': '[redacted]'}

## Findings

### [CONCERN] `round_scope: changes` is accepted on document templates, so the code-diff gate can move a document review's findings out

`validate_round_scope` checks only that the value is a `RoundScope` member. It never checks the template. `require_diff` (`src/squadron/pipeline/actions/review_rounds.py:50-56`) checks only that each part has a `diff`. `_base_inputs` (`src/squadron/pipeline/actions/review.py:544-549`) passes `diff` through for every template, and `_validate_inputs` (`review.py:571`) checks only required inputs. So `review: {template: slice, round_scope: changes}` in a run that carries a `diff` param gets the round rules.

Nothing downstream stops it. `apply_gating_scope` (`src/squadron/review/rounds/gating_scope.py:149`) has no template check. `location_verified` is set for any template that has a cwd (`src/squadron/review/parsers.py:483-519`). A line-cited finding on the design document, which the diff does not touch, therefore moves to "Outside the change" as pre-existing. The verdict is then re-derived, possibly to PASS. Only the CLI path checks the template (`gating_scope.py:195-202`). No builtin pipeline sets `round_scope` on a document review, so this needs explicit user config.

Fix: reject `round_scope` in validation unless the template is `code`, and check the same thing in `require_diff`.

Reviewer: haiku-xhigh

### [CONCERN] `_judge_model()` falls back silently to the review step's model

`_judge_model()` returns `None` when the judge template is not registered. `judge_residue` treats `None` as "no model given" and takes the resolver cascade (`src/squadron/pipeline/actions/findings_addressed/judge.py:101-107`, then `_resolve_model` at lines 45-72). That cascade reads the review step's `step_model` and `profile` params. D6 forbids both from reaching the judge, and the `_resolve_given_model` docstring in the same file says so.

This is unreachable today. `src/squadron/data/templates/judge-findings-addressed.yaml:54` sets `model: sonnet`. When the fallback does happen, it is silent.

Fix: raise when the judge template is missing or has no model, instead of returning `None`.

Reviewer: haiku-xhigh

### [CONCERN] A later round looks for the most recent review of any template, but its docstring says "this template"

`resolve_round` takes `latest_review(...)`, which is the last REVIEW of any template. `_earlier_end` (lines 143-148) then requires that review's `template` to match. The docstrings for D4 say "an earlier review of this template". If a review of another template sits between two code reviews, the later code review logs a WARNING and runs as a first round. Its message, "no earlier 'code' review in this run", is wrong, because an earlier code review exists.

The builtins (P6, P56, P456) do not interleave reviews, so this is latent.

Fix: scan the prior outputs for the last REVIEW whose `metadata["template"]` matches.

Reviewer: haiku-xhigh

### [CONCERN] ten_case_hits.py drops disputed labels but still counts their findings, so the consistency check fails whenever any entry is disputed

`found` is built from every CONCERN/FAIL finding in `out/*.json`, with no disputed filter. `labelled` is built from `labels`, which excludes entries with `disputed: true`. Any disputed finding therefore lands in `found - labelled` and triggers `sys.exit("unlabelled: ...")`. The docstring says disputed entries are "ignored", which implies they should be dropped from both sides of the check. As written, the "without disputed" view cannot run on any labels file that contains a disputed entry.

Reviewer: haiku

### [CONCERN] judge_sdk_proxy request handler lets malformed requests escape as unhandled exceptions

Three inputs are not handled inside `do_POST`:
- `int(self.headers["Content-Length"])` raises `KeyError` or `TypeError` when the header is absent.
- `json.loads(...)` raises on a malformed body.
- `hmac.compare_digest` raises `TypeError` when the presented `Authorization` value contains non-ASCII characters, so an unauthenticated request gets a dropped connection instead of a 401.

The `try` only covers the SDK call. Malformed or unauthenticated requests should get a 400 or 401, not an uncaught handler exception.

Reviewer: haiku

### [NOTE] Two different constants share the name `EMPTY_ROUND_NOTE`

`review_open_check.py:41` defines `EMPTY_ROUND_NOTE = "the round changed no reviewable file"`. `src/squadron/review/addressed/screens.py:154` defines the same name as "round produced no changes", and `review/addressed/__init__.py` re-exports it. Rename one of them.

Reviewer: haiku-xhigh

### [NOTE] Test git helpers are duplicated again

This diff adds `git` in `round_check_support.py:19` and `tests/review/rounds/git_repo.py:38`, and `_git` in `test_review_round_scope.py:115`, `test_review_round_resolve.py:23` and `tests/pipeline/test_later_round_executor.py:46`. `tests/conftest.py:177` already provides `run_test_git`. Use the shared helper.

Reviewer: haiku-xhigh

### [NOTE] The "git could not list" test passes on either of two messages

The test asserts `not result.success` and that no reviewer or judge ran, and those hold. The message check, `"could not list" in caplog.text or "could not compute" in (result.error or "")`, passes whichever failure path ran. Assert on the `EmptyScopeError` text that `resolve_round` raises. An earlier review already flagged this, and it is still in the code.

Reviewer: haiku-xhigh

### [NOTE] `_without_repeats` duplicates `_drop_reviewers`

`_without_repeats` (lines 90-97) rebuilds `finding_reviewers` by kept index. `_drop_reviewers` in `src/squadron/review/rounds/gating_scope.py:140-146` does the same thing. Make the gating helper public and call it from both places.

Reviewer: haiku-xhigh

### [NOTE] `pipeline/actions/review.py` is 1138 lines

The project guideline is about 300 lines per file, and this file was already over it before this diff. The diff adds `_unreviewed_round`, `_finish_scoped`, `_stamp_range_end` and `_judge_model`. The split into `review_rounds.py` and `review_round_finish.py` is the right direction. `_unreviewed_round` and `_finish_scoped` could move there too.

Reviewer: haiku-xhigh

### [NOTE] The judge proxy's request handling can drop connections with no response, and has no timeout

`do_POST` parses the body (lines 33-35) outside the `try` at line 36. A missing `Content-Length`, bad JSON, or a missing `messages` key drops the connection with no response, and only a traceback reaches stderr. `ask()` (lines 16-26) has no timeout, so a hung SDK session holds the HTTP request open. There is no body size cap. The 401 check runs first, so these paths are reachable only with the token. This is reference tooling, so fix it only if the harness depends on it.

Reviewer: haiku-xhigh

### [NOTE] Reference scripts do not meet the Python rules

The Python rules govern every `**/*.py` file. `judge_sdk_proxy.py` has no type hints on `ask` or `do_POST`, lines over 88 characters (3, 12, 14, 38, 41, 44), and semicolon-joined statements (31, 44). `ten_case_hits.py` assigns a lambda (`key = lambda`), and `e13.py` assigns one too (`squash = lambda`). Both `e13.py` and `ten_case_hits.py` call `open()` without `with`, for example `json.load(open(...))`.

Reviewer: haiku-xhigh

### [NOTE] Review is diff-only; surrounding files and callers were not read

No file reads or searches were possible here. Claims about behavior outside the shown hunks, such as whether every caller of a renamed symbol was updated, remain unverified and need a tool-enabled review.

Reviewer: haiku

### [NOTE] Module renames may leave stale imports and references in files outside the diff

The diff renames or moves `_one_line` to `one_line` (addressed/judge.py), `_match_key` to `match_key` (addressed/screens.py), `_changed_paths` to `changed_paths` (git_utils.py), `merged_verdict` from recipes/recipe_merge.py to review/parsers.py, and drops `Sequence` from recipe_merge.py's imports. Any remaining caller of the old names, or any remaining use of `Sequence` in recipe_merge.py, would fail at import or lint time. Whether such references exist cannot be checked from the diff.

Reviewer: haiku

### [NOTE] A weak OR assertion lets the round-range failure test pass on either of two different outcomes

The assertion `"could not list" in caplog.text or "could not compute" in (result.error or "")` accepts either the log or the error text, so it does not pin the behavior the test name describes. Asserting on one specific signal would make the test diagnostic.

Reviewer: haiku

### [NOTE] e13.py divides by zero when a template has no hits and no false flags

`score()` computes `precision = len(hits) / (len(hits) + false)`. A run with no hits and no false positives raises `ZeroDivisionError` instead of reporting an empty result. The recall division has the same shape, guarded only by the (also possibly zero) count of golden findings.

Reviewer: haiku

### Run Digest

- Response length: 12204 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 47
- Tokens — prompt / cached / cache write / completion / reasoning: 6417835 / 5993713 / 424066 / 139224 / not computed
- Duration: 574.8 s
- Cost: $1.19
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
