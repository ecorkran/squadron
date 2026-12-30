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
reviewedSha: 8941715f7ab0122f1daedb628c4666c4afbf4ae3
reviewedBlob: 40b2d3389bb03868a4c8b4a601ae92e7b0b69eb3
reviewedBlobCurrent: true
parentBlob: 058a01cf7821fa7ac91a68e44c8bda16d2eecea5
parentBlobCurrent: true
revision_number: 1
injected: []
filesRead:
  - "src/squadron/recipes/verify_stage.py"
  - "src/squadron/recipes/stage_run.py"
  - "src/squadron/recipes/recipe_runner.py"
  - "src/squadron/recipes/dedupe.py"
  - "src/squadron/recipes/recipe_merge.py"
  - "src/squadron/recipes/model_ref.py"
  - "src/squadron/benchmark/recall/real_work.py"
  - "src/squadron/recipes/kept_findings.py"
  - "src/squadron/recipes/decisions.py"
  - "src/squadron/recipes/recipe_outcome.py"
  - "src/squadron/providers/profiles.py"
  - "project-documents/user/reference/review-recall-results/20261122-martian/batch.py"
  - "project-documents/user/reference/review-recall-results/20261122-martian/convert.py"
  - "project-documents/user/reference/review-recall-results/20261122-martian/setup.py"
  - "project-documents/user/reference/review-recall-results/20261122-martian/recipe_sections.py"
  - "project-documents/user/reference/review-recall-results/20261122-martian/run_review.sh"
  - "src/squadron/models/aliases.py"
  - "src/squadron/data/recipes/haiku-line-pass-verified.yaml"
  - "src/squadron/data/recipes/haiku-line-pass.yaml"
  - "tests/recipes/support.py"
  - "pyproject.toml"
  - "project-documents/user/reference/review-recall-results/20261122-martian/e12.py"
  - "project-documents/user/reference/review-recall-results/20261122-martian/e11.py"
  - "src/squadron/recipes/stage_config.py"
  - "project-documents/user/slices/953-slice.a-verifier-decides-which-code-findings-gate.md"
  - "src/squadron/cli/commands/benchmark_recall_report.py"
searches:
  - "grep api_key_env|OPENAI_API_KEY|load_dotenv|dotenv|os\\.environ in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep StageKind\\.|SCORED_SEVERITIES\\s*=|def stage_label|def model_allows_tools|def resolve_model_alias|def get_profile|not found in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "list_files **/haiku-line-pass-verified.yaml in /Users/manta/source/repos/manta/squadron"
  - "list_files project-documents/user/reference/review-recall-results/20261122-martian/{ten-cases.json,ten-cases-labels.json,cases.json,evaluations.json} in /Users/manta/source/repos/manta/squadron"
  - "grep def plan_recipe|def builtin_template|def load_template|^def stage\\(|def recall_finding|def review_finding|def decisions_text|^    chain:|^    alias:|^    reason:|^    outcome:|severity: str = |category: |location: str =  in /Users/manta/source/repos/manta/squadron"
  - "grep line-length|\\[tool\\.ruff|extend-exclude|exclude\\s*=|E501|per-file-ignores in /Users/manta/source/repos/manta/squadron"
  - "grep ^.{105,}$ in /Users/manta/source/repos/manta/squadron/src"
  - "grep ^.{105,}$ in /Users/manta/source/repos/manta/squadron/tests"
  - "grep 953 in /Users/manta/source/repos/manta/squadron/project-documents/user"
  - "list_files project-documents/user/**/*953*slice*.md in /Users/manta/source/repos/manta/squadron"
  - "grep ^#+ |^\\*\\*D[0-9]|^- \\*\\*D[0-9]|^D[0-9]+[.:)]|schema|schema_version in /Users/manta/source/repos/manta/squadron/project-documents/user/slices/953-slice.a-verifier-decides-which-code-findings-gate.md"
  - "grep NOT_GATING_HEADING|NO_GATING_FINDINGS_LINE|DEDUPE_NO_CALL in /Users/manta/source/repos/manta/squadron/tests"
  - "grep required_stages|StageKind|from squadron\\.recipes\\.recipe import|recipe_hash|^from squadron\\.recipes\\.recipe_record in /Users/manta/source/repos/manta/squadron/tests/recipes"
  - "grep def recipe_aliases|recipe_aliases\\b.*fixture|@pytest\\.fixture in /Users/manta/source/repos/manta/squadron/tests/recipes"
  - "grep ^(KEEP|DROP|UNDECIDED|CORRECT|TEST_DEBT|OTHER|CONCERN)\\b|^from squadron\\.metrology\\.recall_run_models import|CombDecision, CombVerdict in /Users/manta/source/repos/manta/squadron/tests/recipes"
  - "grep MetrologyStore|ingest_reviews|IngestResult|^PROJECT|def _review_files|^from typing|^import|def _code in /Users/manta/source/repos/manta/squadron/tests/cli/test_review_recipe.py"
  - "grep ^ in /Users/manta/source/repos/manta/squadron"
  - "grep ^\\s*-?\\s*id:\\s*\\S+ in /Users/manta/source/repos/manta/squadron/project-documents/user/reference/review-recall-cases"
  - "grep ^- id:  in /Users/manta/source/repos/manta/squadron/project-documents/user/reference/review-recall-cases"
  - "grep \"name\" in /Users/manta/source/repos/manta/squadron/project-documents/user/reference/review-recall-results/20261122-martian/ten-cases.json"
  - "grep keep_categories in /Users/manta/source/repos/manta/squadron"
  - "grep keep_categories|dedupe|verifiers|combs in /Users/manta/source/repos/manta/squadron/docs/PIPELINES.md"
  - "grep keep_categories|dedupe|verifiers in /Users/manta/source/repos/manta/squadron/CHANGELOG.md"
  - "grep load_benchmark_recipes|benchmark_recipe_dirs|REPEAT_DEDUPE_REFUSAL|_refused_key in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep ^# --- Slice 953 in /Users/manta/source/repos/manta/squadron/tests/recipes/test_recipe_merge.py"
turns: 54
promptTokens: 4597919
cachedTokens: 4261478
cacheWriteTokens: 336397
completionTokens: 147829
durationSeconds: 637.0
costUsd: 0.740106
runId: run-20261214-p6-fa9c4b5a
squadronVersion: 0.25.12
findings:
  - id: F001
    severity: concern
    category: correctness
    summary: "Disputed-row titles are normalized inconsistently, so the report can raise KeyError"
    location: "project-documents/user/reference/review-recall-results/20261122-martian/e12.py:30"
  - id: F002
    severity: note
    category: consistency-rot
    summary: "Verify display words and the cell-escape set are written twice"
    location: "project-documents/user/reference/review-recall-results/20261122-martian/recipe_sections.py:30"
  - id: F003
    severity: note
    category: security-hygiene
    summary: "run_review.sh exports the whole repo `.env` into the review process"
    location: "project-documents/user/reference/review-recall-results/20261122-martian/run_review.sh:27"
  - id: F004
    severity: note
    category: error-handling-observability
    summary: "run_review.sh hides the provider error on a failed re-run"
    location: "project-documents/user/reference/review-recall-results/20261122-martian/run_review.sh:52"
  - id: F005
    severity: note
    category: architectural-decay
    summary: "Slice 953 tests push test_recipe_merge.py to 553 lines"
    location: "tests/recipes/test_recipe_merge.py:362"
  - id: F006
    severity: note
    category: architectural-decay
    summary: "The repeat-run enumeration is written three times"
    location: "src/squadron/recipes/recipe.py:292-295"
  - id: F007
    severity: note
    category: documentation-drift
    summary: "RecipeProgress.complete does not say that verify stages are left out"
    location: "src/squadron/recipes/recipe_outcome.py:93-94"
  - id: F008
    severity: pass
    category: correctness
    summary: "Verify rule, disputes and no-verifier output match slice 953"
    location: "src/squadron/recipes/verify_stage.py:43"
---

# Review: code — slice 953

**Verdict:** CONCERNS
**Model:** haiku-line-pass

## Recipe

Recipe `haiku-line-pass`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh | review | haiku-xhigh | claude-haiku-5-5 | ok | 8 findings | $0.7129 |
| review haiku | review | haiku | claude-haiku-5-5 | ok | 2 findings | $0.0272 |
| dedupe haiku | dedupe | haiku | — | ok | no call | — |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| haiku-xhigh | test-debt | CONCERN | project-documents/user/reference/review-recall-results/20261122-martian/recipe_sections.py:22-26 | The measurement parser returns empty on header drift and has no real-input test |
| haiku | test-debt | CONCERN | tests/recipes/test_verify_stage.py\#test_with_no_groups_every_gating_concern_is_sent | Test fixture scripts one FIRST-verifier answer, but two reviewer runs call that verifier |

## Findings

### [CONCERN] Disputed-row titles are normalized inconsistently, so the report can raise KeyError

The labels are matched with `" ".join(title.split())`, but the disputed-row lookup table is keyed by the raw title. Line ~30 stores `reasons[(name, run, row["Title"])]` and the findings counter also uses the raw `row["Title"]`. Line ~64 then reads `reasons[(e['case'], e['run'], ' '.join(e['title'].split()))]`. A disputed title with irregular internal whitespace (double spaces, for example) will not match the stored key and the script will fail with KeyError. The same raw-versus-normalized mismatch can also make the "unlabelled" and "no such finding" checks report false mismatches. The fix is to normalize `row["Title"]` the same way at both the storage and lookup sites.

Reviewer: haiku

### [NOTE] Verify display words and the cell-escape set are written twice

The parser hard-codes "confirmed / disputed / undecided" (line 30) and " not verified" (line 34). Its unescape set mirrors `_ESCAPED_CELL_CHARS` (`recipe_sections.py:8` and `src/squadron/recipes/recipe_merge.py:67`). In `recipe_merge.py`, only "confirmed" and "disputed" are constants (lines 58-59). "undecided" and "not verified" are literals in `_counts` (lines 143, 147). D1 asks for the display words to be defined once. A wording change fails loudly (the `int()` at line 34 raises), so this is not silent, but it is two sources of truth.

Reviewer: haiku-xhigh

### [NOTE] run_review.sh exports the whole repo `.env` into the review process

`set -a; . .env; set +a` puts every variable from the repo's `.env` into the environment of `sq review code`. That process runs tool-using models over untrusted PR checkouts. The project rules say to pass named variables, not a whole `.env`. This line predates the diff. `sq` reads provider keys from `.env` in its working directory (`cli/app.py:87`), and the sandbox has none, so the script could export only the key variables the profiles in use need.

Reviewer: haiku-xhigh

### [NOTE] run_review.sh hides the provider error on a failed re-run

In REVIEW_SAVE mode, a re-run that fails but leaves the previous JSON takes the branch at line 52 and prints "no Recipe section in the log". The `grep -i error` fallback that would show the provider error appears only in the final branch (line 53). batch.py still stops correctly, because it searches the log itself.

Separately, `read -r box base < <(python3 ...)` at line 18 runs under `set -e`. For an unknown case name the script exits with status 1 and no message, so the "UNKNOWN CASE" line at line 25 never prints. This predates the diff.

Reviewer: haiku-xhigh

### [NOTE] Slice 953 tests push test_recipe_merge.py to 553 lines

Lines 362 to the end are slice 953 tests: the pinned shipped section and the verify-table tests. The project's file guideline is about 300 lines. `tests/recipes/test_verify_stage.py` already exists for the stage. Moving the verify-table tests (from line 404) to a sibling module would keep both files readable.

Reviewer: haiku-xhigh

### [NOTE] The repeat-run enumeration is written three times

`for reviewer in recipe.reviewers: for repeat in range(1, recipe.repeats(reviewer) + 1)` appears in the new verify loop (recipe.py:292-295), in the existing review loop of `required_stages`, and in `recipe_runner.run_recipe` (recipe_runner.py:95-98). These loops change together, so this is real duplication. A small helper that yields `(reviewer, repeat)` would keep them in step.

Reviewer: haiku-xhigh

### [NOTE] RecipeProgress.complete does not say that verify stages are left out

The docstring says complete means every reviewer has an OK review and "every comb stage is OK". That is accurate. The decision that a failed verifier leaves the review complete (953 D5) appears only in `verify_stage.py`'s docstring and in tests. A line saying "verify stages are not counted (953 D5)" would stop a reader assuming the opposite.

Reviewer: haiku-xhigh

### [PASS] Verify rule, disputes and no-verifier output match slice 953

Checked by reading; I did not run the tests.

- `verifiable` (kept_findings.py:118) sends only gating CONCERNs outside OK dedupe groups (D2).
- `_verify_run` sends each later verifier only the survivors of earlier ones. A finding is disputed only when the last verifier answers DROP (D3).
- A failed or unparseable stage yields `{}`, so nothing is disputed and the review stays complete (D5). `recipe_outcome.py:104` leaves verify stages out of `complete`.
- The `decisions[...]` lookup at line 61 cannot raise KeyError, because `parse_decisions` fills UNDECIDED for every id it was given (decisions.py:79-80).
- `stage_alias` and `planned_stages` treat VERIFY like COMB (stage_config.py:114, 124), so the comb template and verifier config apply.
- `_not_gating_tables` (recipe_merge.py:210-216) emits the same lines as the old table when there are no disputed findings. The pinned shipped-section test covers this.

Reviewer: haiku-xhigh

### Run Digest

- Response length: 5908 chars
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
- Tokens — prompt / cached / cache write / completion / reasoning: 4597919 / 4261478 / 336397 / 147829 / not computed
- Duration: 637.0 s
- Cost: $0.74
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
