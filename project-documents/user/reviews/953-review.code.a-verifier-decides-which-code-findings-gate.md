---
docType: review
layer: project
reviewType: code
slice: a-verifier-decides-which-code-findings-gate
projectRules: [general.md, python.md, shell.md, sql.md, testing.md]
project: squadron
verdict: CONCERNS
verdictSource: derived
sourceDocument: project-documents/user/slices/953-slice.a-verifier-decides-which-code-findings-gate.md
aiModel: haiku-line-pass
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20261214
dateUpdated: 20261214
reviewedSha: 947511465a4310e98fd3b39998ad2ccf7b9b81f6
reviewedBlob: 40b2d3389bb03868a4c8b4a601ae92e7b0b69eb3
reviewedBlobCurrent: true
parentBlob: 058a01cf7821fa7ac91a68e44c8bda16d2eecea5
parentBlobCurrent: true
revision_number: 2
injected: []
filesRead:
  - "src/squadron/recipes/verify_stage.py"
  - "src/squadron/recipes/recipe_runner.py"
  - "src/squadron/recipes/dedupe_stage.py"
  - "src/squadron/recipes/stage_run.py"
  - "src/squadron/recipes/kept_findings.py"
  - "src/squadron/recipes/recipe_outcome.py"
  - "src/squadron/recipes/recipe_merge.py"
  - "src/squadron/recipes/decisions.py"
  - "src/squadron/documents/frontmatter.py"
  - "src/squadron/recipes/model_ref.py"
  - "src/squadron/recipes/recipe.py"
  - "src/squadron/benchmark/recall/stage_identity.py"
  - "src/squadron/recipes/stage_config.py"
  - "src/squadron/benchmark/recall/real_work.py"
  - "src/squadron/data/recipes/haiku-line-pass-verified.yaml"
  - "src/squadron/data/recipes/haiku-line-pass.yaml"
  - "src/squadron/data/models.toml"
  - "project-documents/user/slices/953-slice.a-verifier-decides-which-code-findings-gate.md"
  - "project-documents/user/reference/review-recall-results/20261122-martian/e12.py"
searches:
  - "list_files **/haiku-line-pass*.yaml in /Users/manta/source/repos/manta/squadron"
  - "grep def run_key|class DedupeMember|class RunSources|RunSources =|class DedupeRun|def label_findings in /Users/manta/source/repos/manta/squadron/src"
  - "grep StageKind\\.(COMB|DEDUPE|REVIEW|VERIFY)|kind (is|==) |\\.kind\\b in /Users/manta/source/repos/manta/squadron/src"
  - "grep STAGE_TEMPLATES|def resolve_model_alias|def get_profile|def model_allows_tools|api_key_env in /Users/manta/source/repos/manta/squadron/src"
  - "grep schema_version|SCHEMA_VERSION in /Users/manta/source/repos/manta/squadron/src/squadron/metrology"
  - "grep \"?(sol-r|opus-high)\"?\\s*:|^\\s*(sol-r|opus-high): in /Users/manta/source/repos/manta/squadron/src"
  - "grep sol-r|opus-high in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep def run_scripted|def stage\\(|def recipe_aliases|def decisions_text|def recall_finding|def provider_error|def review_result|def review_finding|def scripted_run|def aliases\\( in /Users/manta/source/repos/manta/squadron/tests"
  - "grep ^from|^import|plan_recipe|required_stages|StageKind\\b in /Users/manta/source/repos/manta/squadron/tests/recipes/test_stage_config.py"
  - "grep STAGE_TEMPLATES|stage_identity|live_stage_config in /Users/manta/source/repos/manta/squadron"
  - "grep SHIPPED\\b|SHIPPED_DIR|load_benchmark_recipes|REFUSED|refuse in /Users/manta/source/repos/manta/squadron/tests/benchmark/recall/test_recipe.py"
  - "grep REMOVED_COMB|#389|opus-high in /Users/manta/source/repos/manta/squadron/tests/benchmark/recall/test_recipe.py"
  - "grep SQ_ROOT_PLACEHOLDER_NEVER|def test_.*verif|verifiers in /Users/manta/source/repos/manta/squadron/tests/recipes/test_recipe_options.py"
  - "grep opus-high in /Users/manta/source/repos/manta/squadron/project-documents/user"
  - "grep OPENROUTER_API_KEY|needs? (a|an) key|opus-high.*verif|verif.*opus-high in /Users/manta/source/repos/manta/squadron/project-documents/user"
  - "grep ^### D\\d in /Users/manta/source/repos/manta/squadron/project-documents/user/slices/953-slice.a-verifier-decides-which-code-findings-gate.md"
  - "list_files project-documents/user/reference/review-recall-results/20261122-martian/{ten-cases.json,ten-cases-labels.json,cases.json,RESULTS.md} in /Users/manta/source/repos/manta/squadron"
  - "list_files project-documents/user/reference/review-recall-cases/*.yaml in /Users/manta/source/repos/manta/squadron"
  - "grep out|logs|\\.part|cases\\.json|sandbox in /Users/manta/source/repos/manta/squadron/.gitignore"
  - "grep verifiers run through OpenRouter|Both verifiers run through OpenRouter in /Users/manta/source/repos/manta/squadron"
turns: 45
promptTokens: 4426498
cachedTokens: 4121909
cacheWriteTokens: 304539
completionTokens: 119287
durationSeconds: 525.5
costUsd: 0.620391
runId: run-20261214-p6-fa9c4b5a
squadronVersion: 0.25.12
findings:
  - id: F001
    severity: concern
    category: consistency-rot
    summary: "Duplicate `plan_recipe` import in test_stage_config.py"
    location: "tests/recipes/test_stage_config.py:114"
  - id: F002
    severity: concern
    category: correctness
    summary: "e12.py keys reasons by the raw title but looks them up whitespace-normalized"
    location: "project-documents/user/reference/review-recall-results/20261122-martian/e12.py#reasons"
  - id: F003
    severity: note
    category: documentation-drift
    summary: "The opus-high guard test does not match the verified recipe's docstring"
    location: "tests/benchmark/recall/test_recipe.py:146"
  - id: F004
    severity: note
    category: consistency-rot
    summary: "STAGE_TEMPLATES has no VERIFY entry"
    location: "src/squadron/benchmark/recall/stage_identity.py:30"
  - id: F005
    severity: note
    category: other
    summary: "run_verify_stages tests membership by value"
    location: "src/squadron/recipes/verify_stage.py:34"
  - id: F006
    severity: note
    category: other
    summary: "StageKind.VERIFY is added without a schema bump"
    location: "src/squadron/metrology/recall_run_models.py#StageKind"
  - id: F007
    severity: note
    category: correctness
    summary: "e12.py: disputed-finding keys skip title normalization"
    location: "project-documents/user/reference/review-recall-results/20261122-martian/e12.py:29"
  - id: F008
    severity: note
    category: architectural-decay
    summary: "recipe.py and recipe_merge.py are near the 300-line guideline"
    location: "src/squadron/recipes/recipe_merge.py:186"
  - id: F009
    severity: pass
    category: correctness
    summary: "Verify stages follow design D2, D3 and D5"
    location: "src/squadron/recipes/verify_stage.py:43"
  - id: F010
    severity: pass
    category: correctness
    summary: "Reason-trim regex and closing-fence parser"
    location: "src/squadron/recipes/decisions.py:41"
  - id: F011
    severity: note
    category: correctness
    summary: "e11.py divides by zero when no strict golden comment was judged"
    location: "project-documents/user/reference/review-recall-results/20261122-martian/e11.py#print"
  - id: F012
    severity: note
    category: architectural-decay
    summary: "recipe_runner.py may keep imports that the removed comb body used"
    location: "src/squadron/recipes/recipe_runner.py"
  - id: F013
    severity: note
    category: correctness
    summary: "setup.py holds_base assumes the run helper accepts check=False"
    location: "unverified"
  - id: F014
    severity: note
    category: other
    summary: "Review verdict rests on diff text only"
    location: "unverified"
---

# Review: code — slice 953

**Verdict:** CONCERNS
**Model:** haiku-line-pass

## Recipe

Recipe `haiku-line-pass`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh | review | haiku-xhigh | claude-haiku-5-5 | ok | 10 findings | $0.5907 |
| review haiku | review | haiku | claude-haiku-5-5 | ok | 5 findings | $0.0294 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 2 → 2 findings | $0.0003 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| haiku-xhigh | documentation-drift | CONCERN | src/squadron/data/recipes/haiku-line-pass-verified.yaml:3 | Shipped recipe says both verifiers need OPENROUTER_API_KEY; opus-high does not |

## Findings

### [CONCERN] Duplicate `plan_recipe` import in test_stage_config.py

This diff adds `plan_recipe` to the module-level import (line 18). Two test functions still import it locally, at lines 114 and 135. The local imports are now redundant and may trigger pyflakes F811 (redefinition of an unused name). I could not run ruff to confirm. Remove the two local imports.

Reviewer: haiku-xhigh

### [CONCERN] e12.py keys reasons by the raw title but looks them up whitespace-normalized

`findings` and `labelled` key titles with `" ".join(title.split())`, but `reasons[(name, run, row["Title"])]` stores the raw title. The final print loop looks it up with `' '.join(e['title'].split())`. If a disputed title contains irregular whitespace (a double space, a newline, or a tab), the lookup raises `KeyError` after all the scoring has already printed. The fix is to normalize the title the same way when the reasons dict is written.

Reviewer: haiku

### [NOTE] The opus-high guard test does not match the verified recipe's docstring

`test_shipped_recipes_have_no_opus_high_comb` checks only `recipe.combs`. Its docstring says "no shipped recipe ends in it", and the comment at lines 48-49 says "The comb no shipped recipe may use". The shipped `haiku-line-pass-verified.yaml:18` ends its verifier list in `opus-high`. That is allowed by design D6, which argues a verifier differs from a comb because opus-high can only add back a finding that sol-r disputed. The guard's wording does not say verifiers are exempt. Add "as a comb" and a pointer to D6 so the next reader does not take it for a violation.

Reviewer: haiku-xhigh

### [NOTE] STAGE_TEMPLATES has no VERIFY entry

`STAGE_TEMPLATES` maps stage kinds to built-in templates and omits `VERIFY`. `stage_config._CHAINED_KINDS` now sends the comb template for VERIFY, so the two maps disagree. This is unreachable today because `load_benchmark_recipes` refuses `verifiers` (`src/squadron/benchmark/recall/recipe_dirs.py`, `_refused_key`). If the benchmark ever accepts verifiers, `STAGE_TEMPLATES[stage_kind]` at `stage_identity.py:48` raises KeyError. Derive the map from `_CHAINED_KINDS`, or add `StageKind.VERIFY: COMB_TEMPLATE_NAME`.

Reviewer: haiku-xhigh

### [NOTE] run_verify_stages tests membership by value

`if outcome not in reviewed` compares `ReviewerOutcome` values, including the `source` dict, instead of the run key. No wrong result follows, because `(reviewer, repeat)` is unique within a run. `ok_runs` already returns keys, so use a set of `(reviewer, repeat)` here to match.

Reviewer: haiku-xhigh

### [NOTE] StageKind.VERIFY is added without a schema bump

A squadron build from before this slice cannot validate a stored verify stage, because `RecipeStage.kind` has no `"verify"` value. `test_a_verify_stage_round_trips_at_the_same_schema_version` pins `schema_version` at 1 on purpose, which fits the convention in `metrology/models.py` for optional sibling fields. A new enum value is not an optional sibling, though. The enum comment or the design should say that mixed-version stores are unsupported.

Reviewer: haiku-xhigh

### [NOTE] e12.py: disputed-finding keys skip title normalization

Lines 29-30 key disputed findings by the raw `row["Title"]`. Line 33 and line 65 normalize titles with `" ".join(title.split())`. A disputed title with an internal run of spaces is reported as "unlabelled" and exits, or raises KeyError at line 65. Both failures are loud, so no wrong numbers are printed. Normalize at lines 29-30 as well.

Reviewer: haiku-xhigh

### [NOTE] recipe.py and recipe_merge.py are near the 300-line guideline

`recipe.py` is 296 lines and `recipe_merge.py` is 295. This diff put the disputed-table rendering (`_finding_cells`, `_disputed_by`, `_table`, `_not_gating_tables`, lines 186-216) into the second file. Move the table rendering to its own module before the next change to this file.

Reviewer: haiku-xhigh

### [PASS] Verify stages follow design D2, D3 and D5

I traced `_verify_run`. A failed stage yields `{}`, so `apply_verifier` empties `sent` and nothing is disputed. A missing decision keeps the finding gating. `decisions[finding.finding_id]` at line 61 cannot raise KeyError, because after `apply_verifier` `sent` holds only ids the verifier answered DROP. Each verify stage's `RequiredStage` equals the one `required_stages` produces, so the `StageRun.configs` lookup holds. The stage body is shared with the comb path through `run_decision_stage`.

Reviewer: haiku-xhigh

### [PASS] Reason-trim regex and closing-fence parser

I traced the new `test_decisions.py` cases against `_REASON_TRIM`. Leading dashes, dots and backticks survive unless they stand alone before a separator, and a dash run alone trims to None. The lookahead leaves only one way to split a dash run, so there is no exponential backtracking. In `src/squadron/documents/frontmatter.py:22`, the closing fence must be a line of its own. A closing line such as `----` or `---x` no longer closes the block, which matches the intent stated in commit 94ee4b07.

Reviewer: haiku-xhigh

### [NOTE] e11.py divides by zero when no strict golden comment was judged

`total = len(hits) + len(missed)` is used as a divisor for recall, and `len(hits) + false` for precision. If an entry has no judged reviews or no strict golden comments, the script raises `ZeroDivisionError` instead of printing a dash or zero. This is a reporting script, so the impact is limited.

Reviewer: haiku

### [NOTE] recipe_runner.py may keep imports that the removed comb body used

The diff removes the `_run_comb` body, `_warn_counts`, and the `decisions_by_finding` import. The file still imports `ProviderError`, `stage_result`, and `_logger`-related names, which may now be unused. I could not confirm this without reading the file. Please run `ruff check` (F401) on this file to confirm.

Reviewer: haiku

### [NOTE] setup.py holds_base assumes the run helper accepts check=False

`holds_base` calls `run(..., check=False)` and reads `.returncode`. This is only correct if the local `run` helper accepts a `check` keyword and returns a `CompletedProcess`-like object. The helper's definition is not in the diff. The `base_local` and `sandbox` keys on `cases[url]` are also unverified.

Reviewer: haiku

### [NOTE] Review verdict rests on diff text only

Because no tools were available, I did not read the changed files, the surrounding code, or the test fixtures (`tests/recipes/support.py`, `line_pass_support.py`). The PASS-required checks in the review scope were not run. A follow-up review with file access should confirm the `StageKind.VERIFY` handling in `stage_label` and the record reader, and the test expectations about call counts.

Reviewer: haiku

### Run Digest

- Response length: 7451 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 45
- Tokens — prompt / cached / cache write / completion / reasoning: 4426498 / 4121909 / 304539 / 119287 / not computed
- Duration: 525.5 s
- Cost: $0.62
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
