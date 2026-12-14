---
docType: review
layer: project
reviewType: slice
slice: a-verifier-decides-which-code-findings-gate
conventionsSource: none
projectRules: [general.md]
project: squadron
verdict: FAIL
verdictSource: stated
sourceDocument: project-documents/user/slices/953-slice.a-verifier-decides-which-code-findings-gate.md
aiModel: claude-haiku-5-5
aiProfile: sdk
status: complete
dateCreated: 20261214
dateUpdated: 20261214
reviewedSha: 040e755cb22a966d27a94e883b18ba658fbce486
reviewedBlob: 992a2cf5adc62c7c954a737812d1c4257992e20e
reviewedBlobCurrent: false
parentBlob: 66fe2c229a458aca8ba4bef31a39c44a087864ed
parentBlobCurrent: false
revision_number: 1
toolsGiven: [read_file, list_files, grep]
toolCallsMade: 91
injected:
  - key: input
    path: "project-documents/user/slices/953-slice.a-verifier-decides-which-code-findings-gate.md"
    chars: 27447
    sha256: 07d2732289f97ee32060cdbe6aad31f71daede23ff0a7106883e712a71629ecd
    whole: true
  - key: against
    path: "project-documents/user/architecture/900-arch.maintenance-and-refactoring.md"
    chars: 2090
    sha256: c5b8ecf451d99b9ec36789cc49909c7e9bfc246f12e1d7b97ba9a3d605d2609c
    whole: true
filesRead:
  - "src/squadron/recipes/recipe.py"
  - "src/squadron/metrology/recall_run_models.py"
  - "src/squadron/recipes/kept_findings.py"
  - "src/squadron/recipes/recipe_runner.py"
  - "src/squadron/recipes/stage_run.py"
  - "src/squadron/recipes/recipe_outcome.py"
  - "src/squadron/recipes/dedupe_stage.py"
  - "src/squadron/recipes/stage_config.py"
  - "src/squadron/recipes/recipe_merge.py"
  - "src/squadron/recipes/recipe_record.py"
  - "src/squadron/recipes/model_ref.py"
  - "src/squadron/recipes/comb_call.py"
  - "src/squadron/review/models.py"
  - "src/squadron/recipes/decisions.py"
  - "src/squadron/metrology/recipe_review_models.py"
  - "src/squadron/data/models.toml"
  - "src/squadron/data/recipes/haiku-line-pass.yaml"
  - "src/squadron/data/templates/comb.yaml"
  - "src/squadron/benchmark/recall/recipe_dirs.py"
  - "src/squadron/providers/auth.py"
  - "src/squadron/metrology/store.py"
  - "src/squadron/models/aliases.py"
  - "src/squadron/recipes/recipe_review.py"
  - "src/squadron/recipes/reviewer_options.py"
  - "src/squadron/benchmark/recall/real_work.py"
  - "src/squadron/review/persistence.py"
  - "tests/recipes/test_import_boundary.py"
  - "src/squadron/recipes/recipe_search.py"
  - "project-documents/user/reference/review-recall-results/20261122-martian/logs/comb-truth-sol-r.log"
  - "project-documents/user/architecture/900-slices.maintenance-and-refactoring.md"
  - "project-documents/user/slices/953-slice.a-verifier-decides-which-code-findings-gate.md"
  - "project-documents/user/reference/review-recall-runbook.md"
  - "src/squadron/review/turn_capture.py"
  - "project-documents/user/reference/review-recall-results/20261122-martian/run_review.sh"
  - "project-documents/user/reference/review-recall-results/ANSWERS.yaml"
searches:
  - "list_files **/recipes/*.py in /Users/manta/source/repos/manta/squadron"
  - "list_files **/data/recipes/*.yaml in /Users/manta/source/repos/manta/squadron"
  - "grep class StageKind|class RecipeStage|class RequiredStage in /Users/manta/source/repos/manta/squadron"
  - "list_files **/review/models.py in /Users/manta/source/repos/manta/squadron"
  - "grep sol-r|opus-high|^\\[|haiku-xhigh|^\\s*\\[.*\\]\\s*$ in /Users/manta/source/repos/manta/squadron/src/squadron/data/models.toml"
  - "grep recipe_stage_slow_s|call_timeout_s in /Users/manta/source/repos/manta/squadron/src"
  - "grep def is_valid|def model_allows_tools|def require_known_model|def resolve_model_alias|tool_use in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep def _iter_records|skip|WARNING|logger\\.warning|_logger\\.warning in /Users/manta/source/repos/manta/squadron/src/squadron/metrology/store.py"
  - "list_files **/line-pass.rules.md in /Users/manta/source/repos/manta/squadron"
  - "list_files **/benchmark/recall/recipe_dirs.py in /Users/manta/source/repos/manta/squadron"
  - "grep resolve_review_model_ref\\(|validate_recipe_review\\(|template=None|template: ReviewTemplate \\| None in /Users/manta/source/repos/manta/squadron/src"
  - "grep class ProviderError|class ProviderAuthError|class ProviderTimeout|class .*\\(ProviderError\\)|class .*\\(ProviderAuthError\\) in /Users/manta/source/repos/manta/squadron/src/squadron/providers"
  - "list_files src/squadron/recipes/recipe_review.py in /Users/manta/source/repos/manta/squadron"
  - "grep No gating findings|not gating|Not gating|NOT_GATING|not_gating in /Users/manta/source/repos/manta/squadron/src"
  - "grep StageKind|recipe_runner\\._run_comb|_run_comb|SHIPPED|Known recipes|to_dict\\(\\)|Not gating|not_gating|len\\(StageKind\\)|line-pass-verified in /Users/manta/source/repos/manta/squadron/tests"
  - "grep StageKind\\.|in StageKind|StageKind\\) in /Users/manta/source/repos/manta/squadron/src"
  - "grep \"--no-save\"|\"--output-path\"|\"--output\"|\"--diff\"|\"-v\"|\"--no-tools\"|\"--model\" in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/review.py"
  - "grep review-model in /Users/manta/source/repos/manta/squadron/src/squadron/data/pipelines"
  - "list_files **/P6*.yaml in /Users/manta/source/repos/manta/squadron/src/squadron/data"
  - "list_files project-documents/user/reference/review-recall-results/20261122-martian/* in /Users/manta/source/repos/manta/squadron"
  - "list_files project-documents/user/reference/review-recall-results/20261122-martian/comb/truth-* in /Users/manta/source/repos/manta/squadron"
  - "list_files project-documents/user/reference/review-recall-*.md in /Users/manta/source/repos/manta/squadron"
  - "list_files {docs/PIPELINES.md,CHANGELOG.md,project-documents/user/reference/review-recall-results/ANSWERS.yaml,project-documents/user/reference/review-recall-results/*/ANSWERS.yaml} in /Users/manta/source/repos/manta/squadron"
  - "list_files **/truth-* in /Users/manta/source/repos/manta/squadron/project-documents/user/reference"
  - "list_files **/*comb* in /Users/manta/source/repos/manta/squadron/project-documents/user/reference/review-recall-results/20261122-martian"
  - "grep 66%|19%|60 of 91|34 of 176|four of every five|of every five|91|176 in /Users/manta/source/repos/manta/squadron/project-documents/user/reference/review-recall-results/20261122-martian/RESULTS.md"
  - "grep code_review|389|avoid|recommendations in /Users/manta/source/repos/manta/squadron/project-documents/user/reference/review-recall-results/ANSWERS.yaml"
  - "grep KEEP|DROP|UNDECIDED in /Users/manta/source/repos/manta/squadron/project-documents/user/reference/review-recall-results/20261122-martian/logs/comb-truth-sol-r.log"
  - "grep hit rule|hit\\b|14 known|14 bugs|fourteen in /Users/manta/source/repos/manta/squadron/project-documents/user/reference"
  - "grep verif|keep_categories|dedupe in /Users/manta/source/repos/manta/squadron/docs/PIPELINES.md"
  - "grep (?i)hit|match|counts as|credit in /Users/manta/source/repos/manta/squadron/project-documents/user/reference/review-recall-runbook.md"
  - "grep truth-|comb-truth|truth-only in /Users/manta/source/repos/manta/squadron/project-documents/user/reference/review-recall-results/20261122-martian"
  - "grep truth in /Users/manta/source/repos/manta/squadron/project-documents/user/reference/review-recall-results/20261122-martian/RESULTS.md"
  - "list_files **/*truth* in /Users/manta/source/repos/manta/squadron/project-documents/user/reference/review-recall-results/20261122-martian"
  - "grep ^#|^\\s*(\\d+)\\.|953|954|955|verif|gate|46 in /Users/manta/source/repos/manta/squadron/project-documents/user/architecture/900-slices.maintenance-and-refactoring.md"
  - "grep ^\\d+\\. \\[.\\] \\*\\*\\(\\d+|^\\d+\\. \\[.\\] \\*\\*\\(\\d+  in /Users/manta/source/repos/manta/squadron/project-documents/user/architecture/900-slices.maintenance-and-refactoring.md"
  - "grep 95[345] in /Users/manta/source/repos/manta/squadron/project-documents/user/architecture/900-slices.maintenance-and-refactoring.md"
  - "grep monkeypatch\\.setattr\\(.*recipe_runner|patch\\(.*recipe_runner|recipe_runner\\.(call_comb|_run_comb|run_comb)|Location \\| Title|_NOT_GATING|NOT_GATING|to_dict\\(\\)\\) ==|set\\(document\\)|\"not_gating\"|not_gating= in /Users/manta/source/repos/manta/squadron/tests"
  - "grep JSON unchanged|JSON output|to_dict in /Users/manta/source/repos/manta/squadron/project-documents/user/slices"
  - "grep REVIEW_CALL_TIMEOUT_KEY|REVIEW_RECIPE_STAGE_SLOW_KEY|call_timeout_s|recipe_stage_slow_s in /Users/manta/source/repos/manta/squadron/src"
  - "grep JSON|json|D6 in /Users/manta/source/repos/manta/squadron/project-documents/user/slices/437-slice.line-pass-pair-as-the-code-gate.md"
  - "grep def run_key|def representative|class DedupeRun|class LabeledFinding|def label_findings in /Users/manta/source/repos/manta/squadron/src/squadron/recipes/dedupe.py"
  - "grep openrouter|api_key_env in /Users/manta/source/repos/manta/squadron/src/squadron/data"
  - "grep StageConfigError|ReviewModelError in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep is_valid\\(\\)|resolve_auth_strategy_for_profile|OPENAI_API_KEY in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep OPENROUTER|openrouter|api_key_env= in /Users/manta/source/repos/manta/squadron/src/squadron/providers/profiles.py"
  - "grep except|run_recipe_review\\( in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/review_recipe.py"
  - "grep except|run_recipe_review\\( in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/actions/review_recipe.py"
  - "grep class ProviderTimeoutError|class ProviderAuthError|class ProviderAPIError|class ProviderRateLimitError in /Users/manta/source/repos/manta/squadron/src/squadron/providers/errors.py"
  - "grep sq|SQ|HARNESS|harness|\\$\\{?[A-Z_]+\\}?|/Users|~/ in /Users/manta/source/repos/manta/squadron/project-documents/user/reference/review-recall-results/20261122-martian/judge.sh"
  - "grep findings|not_gating|json\\.load|def |argv in /Users/manta/source/repos/manta/squadron/project-documents/user/reference/review-recall-results/20261122-martian/convert.py"
  - "grep gating|verdict|tools_given|answering|sq |--no-save|sq review|conform|findings in /Users/manta/source/repos/manta/squadron/project-documents/user/reference/review-recall-results/20261122-martian/batch.py"
  - "grep d95ecdc4|20261208 in /Users/manta/source/repos/manta/squadron"
  - "grep len\\(|singleton|>= ?2|> ?1|def parse_groups|def _parse|def parse_dedupe|groups in /Users/manta/source/repos/manta/squadron/src/squadron/recipes/dedupe.py"
sectionsInDocument: 37
sectionsCovered: 27
sectionsNotCovered:
  - "D1 \u2014 A new stage kind, not a comb with a third outcome"
  - "D2 \u2014 FAIL findings and findings both reviewers raised are never sent to a verifier"
  - "D3 \u2014 A finding is disputed only when every verifier disputes it"
  - "D4 \u2014 The verifier is asked the shipped comb's question, unchanged"
  - "D5 \u2014 A verifier without credentials is refused; a call that fails leaves the review complete"
  - "D6 \u2014 A verifier must have tools"
  - "D7 \u2014 The shipped recipe is `haiku-line-pass-verified`, with sol-r then opus-high"
  - "D8 \u2014 Disputed findings are listed with their reason, in the file and in the JSON output"
  - "D9 \u2014 The recipe is measured before the slice merges, and the result is recorded"
  - "D10 \u2014 The case-set benchmark refuses `verifiers`"
effort: xhigh
turns: 92
promptTokens: 5190851
cachedTokens: 4931856
cacheWriteTokens: 258929
completionTokens: 148776
durationSeconds: 656.6
costUsd: 0.759399
costBasis: provider
runId: run-20261214-p4-7cac54b0
squadronVersion: 0.25.12
findings:
  - id: F001
    severity: fail
    category: correctness
    summary: "Pre-call credential refusal accepts OPENAI_API_KEY for an OpenRouter verifier"
    location: "src/squadron/providers/auth.py:136-138"
  - id: F002
    severity: concern
    category: traceability
    summary: "The Value table's source path does not exist"
    location: "project-documents/user/slices/953-slice.a-verifier-decides-which-code-findings-gate.md:47"
  - id: F003
    severity: concern
    category: design-accuracy
    summary: "Overview states the verifier's question as \"is the claim true?\", but the shipped comb also drops non-behavior points"
    location: "src/squadron/data/templates/comb.yaml:24-27"
  - id: F004
    severity: concern
    category: error-handling
    summary: "The tool-less verifier refusal fires at run time, not with the other recipe refusals"
    location: "project-documents/user/slices/953-slice.a-verifier-decides-which-code-findings-gate.md:189"
  - id: F005
    severity: concern
    category: proportionality
    summary: "The \"Why\" column for category-filtered rows is not required and changes every default review's output"
    location: "project-documents/user/slices/953-slice.a-verifier-decides-which-code-findings-gate.md:207"
  - id: F006
    severity: concern
    category: proportionality
    summary: "The D8 JSON contract is needed only by D9, and the copied script does not need it"
    location: "project-documents/user/slices/953-slice.a-verifier-decides-which-code-findings-gate.md:209"
  - id: F007
    severity: concern
    category: proportionality
    summary: "Overall weight exceeds a maintenance slice, against the parent's guideline"
    location: "project-documents/user/slices/953-slice.a-verifier-decides-which-code-findings-gate.md:131-226"
  - id: F008
    severity: concern
    category: integration
    summary: "`--real-work` shows disputed findings as kept, with no row marker"
    location: "project-documents/user/slices/953-slice.a-verifier-decides-which-code-findings-gate.md:76"
  - id: F009
    severity: concern
    category: alignment
    summary: "D9's ten-case rule conflicts with the runbook, and no one is assigned to judge hits"
    location: "project-documents/user/slices/953-slice.a-verifier-decides-which-code-findings-gate.md:220-221"
  - id: F010
    severity: concern
    category: operator-walk
    summary: "The second harness entry has no converter"
    location: "project-documents/user/slices/953-slice.a-verifier-decides-which-code-findings-gate.md:219"
  - id: F011
    severity: note
    category: code-structure
    summary: "`Recipe.__hash__` enumerates fields and is not mentioned"
    location: "project-documents/user/slices/953-slice.a-verifier-decides-which-code-findings-gate.md:101"
  - id: F012
    severity: note
    category: error-handling
    summary: "Non-provider exceptions in the verify stage abort the review, and the design does not say so"
    location: "project-documents/user/slices/953-slice.a-verifier-decides-which-code-findings-gate.md:178-182"
  - id: F013
    severity: note
    category: design-accuracy
    summary: "Verify chains run serially without a reason"
    location: "project-documents/user/slices/953-slice.a-verifier-decides-which-code-findings-gate.md:162"
  - id: F014
    severity: note
    category: design-accuracy
    summary: "\"The cheaper of the two on the stored votes\" is not supported by the design"
    location: "project-documents/user/slices/953-slice.a-verifier-decides-which-code-findings-gate.md:198"
  - id: F015
    severity: note
    category: alignment
    summary: "The shipped recipe ends in opus-high, against the recorded answer"
    location: "project-documents/user/slices/953-slice.a-verifier-decides-which-code-findings-gate.md:196-197"
  - id: F016
    severity: note
    category: test-coverage
    summary: "Test Cases omit two plausible cases"
    location: "project-documents/user/slices/953-slice.a-verifier-decides-which-code-findings-gate.md:331-353"
  - id: F017
    severity: note
    category: integration
    summary: "Slice 954 is listed as an interface but not described"
    location: "project-documents/user/slices/953-slice.a-verifier-decides-which-code-findings-gate.md:11"
  - id: F018
    severity: note
    category: code-structure
    summary: "Two files this design touches already exceed the file-size guideline"
    location: "project-documents/user/slices/953-slice.a-verifier-decides-which-code-findings-gate.md:108"
  - id: F019
    severity: pass
    category: alignment
    summary: "Plan entry 46 is covered: criteria (a)–(e) and each decision the plan asks for"
    location: "project-documents/user/slices/953-slice.a-verifier-decides-which-code-findings-gate.md:41"
  - id: F020
    severity: pass
    category: dependencies
    summary: "Dependency directions and the import boundary hold"
    location: "project-documents/user/slices/953-slice.a-verifier-decides-which-code-findings-gate.md:98-113"
  - id: F021
    severity: pass
    category: integration
    summary: "The VERIFY branch sites the design names are the only ones that need it"
    location: "project-documents/user/slices/953-slice.a-verifier-decides-which-code-findings-gate.md:171-176"
  - id: F022
    severity: pass
    category: error-handling
    summary: "The model-call failure modes are covered by existing types"
    location: "project-documents/user/slices/953-slice.a-verifier-decides-which-code-findings-gate.md:182-184"
---

# Review: slice — slice 953

**Verdict:** FAIL
**Model:** claude-haiku-5-5

## Findings

### [FAIL] Pre-call credential refusal accepts OPENAI_API_KEY for an OpenRouter verifier

The design says `validate_recipe_review` refuses a verifier whose profile "has no valid credentials (the profile's auth strategy `is_valid()`)" (line 181; criterion at line 289; walkthrough step 3 at line 323). Existing code does not support that. `ApiKeyStrategy.from_config` sets `fallback_env_var="OPENAI_API_KEY"` for every profile (`auth.py:117-121`). `_resolve` returns that fallback when the profile's own variable is unset (`auth.py:136-138`), and `is_valid()` is `_resolve() is not None` (`auth.py:180-182`). The OpenRouter profile's own variable is `OPENROUTER_API_KEY` (`src/squadron/providers/profiles.py:52-57`).

So with `OPENAI_API_KEY` set and `OPENROUTER_API_KEY` unset, the refusal does not fire. `sol-r` receives an OpenAI key, the call fails with a provider error, and the verify stage fails with a WARNING. The recipe then runs as the unverified gate, which D5 (line 181) says must not happen. For SDK profiles, `_SessionStrategy.is_valid()` is always True (`auth.py:221-222`), so the check is vacuous there, which the design should also state.

Fix: check the profile's own variable (`profile.api_key_env`, non-empty) with no fallback, and add the test line "verifier profile's key unset, OPENAI_API_KEY set: refused, naming the alias" to Test Cases.

### [CONCERN] The Value table's source path does not exist

Line 47 says the counts are "recounted per finding" from `user/reference/review-recall-results/20261122-martian/comb/truth-*`. No `comb/` directory or `truth-*` file exists under that folder. The nearest files, `logs/comb-truth-{sol-r,opus-high,luna-r,fable-high}.log`, contain per-PR "kept N of M" summaries and no per-finding KEEP/DROP lines. RESULTS.md line 129 describes these verdicts as labels. The table's sums and shares recompute (172 = 50 + 117 + 5; 50/172 = 29%; 5/31 = 16%; 9/49 = 18%; 3/26 = 12%). The per-finding source, however, cannot be traced. The 60/91 and 34/176 figures in D2 (line 150) do match RESULTS.md lines 276 and 315.

Fix: name the file or script that holds the votes and re-run the count against it.

### [CONCERN] Overview states the verifier's question as "is the claim true?", but the shipped comb also drops non-behavior points

Line 39 says the verifier "answers one question per finding: is the claim true?". The comb's DROP (`comb.yaml:24-27`) covers a wrong claim, code the change did not touch, and points that are not behavior defects, such as style, naming, docs, missing tests, structure, or performance without a failure. D4 (line 169) lists the same three reasons. A true missing-test or structure finding will therefore be "disputed", and its "Not gating" reason will read as a falsity judgment.

Fix: state the Overview question as the comb's: true, and a behavior defect the change introduced. Keep D4 as it is.

### [CONCERN] The tool-less verifier refusal fires at run time, not with the other recipe refusals

D6 raises `StageConfigError` from `plan_recipe`. Existing refusals are `ReviewModelError` from `validate_recipe_review` (`src/squadron/recipes/model_ref.py:131-166`), which the pipeline's pre-run check calls (`src/squadron/pipeline/classification.py:466`). That check would pass a tool-less verifier, so the failure lands mid-pipeline after earlier steps have run. At run time, `src/squadron/cli/commands/review_recipe.py:110` catches it as a generic `Exception`. `StageConfigError` is not among the typed refusals the CLI and pipeline handle (`review.py:775`, `classification.py:475`). The design also refuses a tool-less verifier but not a tool-less comb, and does not say why.

Fix: add the tools check to `validate_recipe_review` as a `ReviewModelError`, next to the credentials check, and add a test line for it.

### [CONCERN] The "Why" column for category-filtered rows is not required and changes every default review's output

Plan entry 46 criterion (b) requires a disputed finding to be listed with the verifier's reason. It does not require a column on rows the category filter removed. D8 (line 207) adds the column to every "Not gating" table, `haiku-line-pass` included, and the criterion at line 292 makes the default recipe's table change. Every P6 code review's saved file changes shape with no new behavior.

Cut: keep the category table at five columns and list disputed findings in their own table with their reasons.

### [CONCERN] The D8 JSON contract is needed only by D9, and the copied script does not need it

D8 adds `RecipeReviewInfo.not_gating_findings`, `NotGatingFinding`, a two-value `cause` enum, a `to_dict()` change, and a reversal of 437 D6's "JSON unchanged" (`project-documents/user/slices/437-slice.line-pass-pair-as-the-code-gate.md:219`). `to_dict()` has no recipe branch today (`src/squadron/review/models.py:362-363, 399-520`). The stated reason is that D9's runs use `--no-save`, but that flag is in the script being copied (`run_review.sh:25`), and the copy can drop it. Slice 955 reads the `recipe_review` record, not JSON (line 273).

Cut: drop the JSON contract and read the saved review file's "Not gating" table in D9. If the JSON is kept, name its consumer (see the converter finding below).

### [CONCERN] Overall weight exceeds a maintenance slice, against the parent's guideline

The parent says maintenance slices should be "lighter-weight given the maintenance nature" (`900-arch.maintenance-and-refactoring.md:41`). The plan gives this entry Effort 3/5, and the design carries ten decisions, thirteen module changes, a new stage kind, a new recipe key, a shipped recipe, a public JSON contract, a benchmark refusal, a paid measurement campaign, and a rule that writes a recommendation into `ANSWERS.yaml`. The verifier stage and the recipe are required by plan entry 46. The following can be cut or narrowed without losing a plan criterion:
- the JSON contract (finding above);
- the category-row "Why" column (finding above);
- the `ANSWERS.yaml` branch rule in D9 (line 221): write the numbers to RESULTS.md and leave the recommendation to the Project Manager, who owns `recommendations.code_review` (`ANSWERS.yaml:30-34`);
- the separate tools refusal in D6 (finding above), which becomes one check in `validate_recipe_review`.

Keep the benchmark refusal (D10): without it, `load_benchmark_recipes` strips `dedupe` and scores a recipe without its verifiers (`src/squadron/benchmark/recall/recipe_dirs.py:43`), a silent wrong result.

### [CONCERN] `--real-work` shows disputed findings as kept, with no row marker

The design says `--real-work` is unchanged and counts a disputed finding as kept. Code confirms it: `_reviewer_counts` takes only COMB stages (`src/squadron/benchmark/recall/real_work.py:90`), so a verified row's "Kept/review" includes every disputed finding and "Dropped/review" omits them. The row carries no marker. `build_rows` already has a row-flag mechanism (`real_work.py:180-181`).

Fix: when a row's records hold VERIFY stages, add a flag such as "verify not counted". Counting disputed findings properly can wait for 955.

### [CONCERN] D9's ten-case rule conflicts with the runbook, and no one is assigned to judge hits

D9 says the ten cases use "the runbook's hand-run method … one run per case", and that a single disputed-finding hit on a known bug moves the recipe under `avoid`. The runbook says:
- run each config "at least 3 times per case" (`review-recall-runbook.md:85`);
- "a difference of one hit is not a result" (line 107);
- hits are decided "per run, by a person" and "No model grades hits" (lines 91, 93).

The design runs once per case, lets one hit decide the recommendation, and names no person for the hit judgment. The "as high as the findings sent" threshold on line 221 is also unquantified.

Fix: run three times per case (30 reviews), or state the deviation. Name the person who labels hits, and give a numeric threshold for the recommendation.

### [CONCERN] The second harness entry has no converter

D9 says two harness entries are judged from the same 50 outputs, the second being "the gating findings plus the disputed ones (`not_gating_findings` with cause `disputed`)". The existing converter reads only the `findings` key (`project-documents/user/reference/review-recall-results/20261122-martian/convert.py:25`), with an optional comb `kept` list (line 26). Nothing in the design or the file list produces the second entry.

Fix: name the converter change, or drop the JSON contract (previous finding) and parse the review file.

### [NOTE] `Recipe.__hash__` enumerates fields and is not mentioned

`Recipe.__hash__` lists its fields explicitly (`src/squadron/recipes/recipe.py:106-118`). Adding `verifiers` without updating it keeps hash and equality consistent, but weakens hashing. Name the change.

### [NOTE] Non-provider exceptions in the verify stage abort the review, and the design does not say so

D5's heading says "a call that fails leaves the review complete", and the bullet lists provider errors, timeouts and missing decisions. An unexpected exception, such as one from `apply_verifier`, propagates and aborts the review through `run_recipe_review`'s aborted-record path (`src/squadron/recipes/recipe_review.py:210-213`). That matches comb behavior, but the design should state it.

### [NOTE] Verify chains run serially without a reason

The reviewer chains run concurrently (`recipe_runner.py:110-128`). The design runs verify chains one after another, which adds wall-clock time to every two-reviewer recipe, and gives no reason. State the reason or run them concurrently.

### [NOTE] "The cheaper of the two on the stored votes" is not supported by the design

The stored votes measure accuracy, not cost. The ordering choice is really about how many findings the second verifier sees (31 versus 49, line 52-53). Say that, and cite the price basis if cost is the point.

### [NOTE] The shipped recipe ends in opus-high, against the recorded answer

`ANSWERS.yaml:33` records "comb: none ending in opus-high" as a PM ruling (20261122, #389). D7 ships the recipe anyway and argues the verifier differs (opus-high's DROP alone cannot remove a finding, and the result never adds disputes). That reasoning holds. The design should say it departs from the recorded answer, so the PM sees the decision.

### [NOTE] Test Cases omit two plausible cases

- An unknown verifier alias, a typo in a user recipe, which `check_recipe_members` refuses under the role "verifier" (design line 110). Add: "unknown verifier alias: refused, naming the role and alias."
- Cancellation during a verify stage, which writes the aborted record through `recipe_review.py:206-209`. Add: "cancelled in a verify stage: aborted record holds the finished stages, complete false."

### [NOTE] Slice 954 is listed as an interface but not described

Frontmatter lists 954 under `interfaces`, but "Integration Points" (lines 269-277) names only 955. Plan entry 47 expects a pre-existing mark that either becomes a "Not gating" row or a tag (`900-slices...md:522`). Under the design's closed two-value `cause` enum, 954 must extend it. Say where that extension happens.

### [NOTE] Two files this design touches already exceed the file-size guideline

`recipes/recipe_merge.py` is 280 lines, and the design adds a VERIFY branch, the "Why" column and the not-gating row builder. `review/models.py` is 550 lines. The 437 slice split `reviewer_options` out of `recipe_runner` for the same reason (`recipe_runner.py` docstring line 3 of `reviewer_options.py`). Consider a separate module for the not-gating rows.

### [PASS] Plan entry 46 is covered: criteria (a)–(e) and each decision the plan asks for

Entry 46 (`900-slices.maintenance-and-refactoring.md:520`) asks the design to decide the verifier model, whether one verifier or a vote decides, whether FAIL can move, and whether the stage is a comb outcome or a new kind. D1 (new kind), D2 (FAIL never sent), D3 (unanimity) and D7 (models) each answer one of these. Criteria (a)–(e) map to D4, D5, D8 and D9, and the exclusions of document reviews and default changes match.

### [PASS] Dependency directions and the import boundary hold

The new modules import only downward. `recipes/` imports nothing from `pipeline/`, `cli/` or `benchmark/`, and `review/` and `metrology/` do not import `recipes/`. `tests/recipes/test_import_boundary.py` enforces this. `StageKind.VERIFY` belongs in `metrology/`, and `NotGatingFinding` in `review/`, as the design places them.

### [PASS] The VERIFY branch sites the design names are the only ones that need it

`stage_alias` and `planned_stages` branch on `COMB` (`src/squadron/recipes/stage_config.py:110, 120`), so a VERIFY stage would fall into the review branch, as the design says. The benchmark builds only REVIEW and COMB stages (`benchmark/recall/run_plan.py`, `stage_runner.py`), so it never reaches a VERIFY stage's branches.

### [PASS] The model-call failure modes are covered by existing types

`ProviderAuthError`, `ProviderAPIError` and `ProviderTimeoutError` all subclass `ProviderError` (`src/squadron/providers/errors.py:61, 65, 100`), and the existing comb path catches `ProviderError` (`recipe_runner.py:234`). A timeout raises `ProviderTimeoutError` (`src/squadron/review/turn_capture.py:203-207`). A no-decision answer is `config_failure` (`recipes/decisions.py:74-78`), and missing ids become UNDECIDED (`decisions.py:76-77`). All of these match D5.

### Run Digest

- Response length: 30727 chars
- Response is newline-free: no
- Tool calls made: 91
- Tool calls failed: 0
- Stop reason: end_turn
- Output budget: backend default
- System prompt: preset+append
- Settings sources: none
- Reasoning characters: 0
- Effort: xhigh
- Turns: 92
- Tokens — prompt / cached / cache write / completion / reasoning: 5190851 / 4931856 / 258929 / 148776 / not computed
- Duration: 656.6 s
- Cost: $0.76 (provider)
- `## Summary` located: yes
- `## Findings` located: yes
- Finding-shaped matches — whole response: 22
- Finding-shaped matches — inside fences: 0
- Finding-shaped matches — in findings section: 22
- Finding-shaped matches — surviving validation: 22
