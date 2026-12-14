---
docType: review
layer: project
reviewType: slice
slice: a-verifier-decides-which-code-findings-gate
projectRules: [general.md]
project: squadron
verdict: FAIL
verdictSource: derived
sourceDocument: project-documents/user/slices/953-slice.a-verifier-decides-which-code-findings-gate.md
aiModel: haiku-xhigh-x2
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20261214
dateUpdated: 20261214
reviewedSha: b1ca24b1ed08cfc53fdfb03d624725fe5ac8f4ed
reviewedBlob: df9c9f76f502511708b10b23c6b7741572664480
reviewedBlobCurrent: false
parentBlob: 1e06b023a0975984a65082d4419d17f14ed90431
parentBlobCurrent: true
injected:
  - key: input
    path: "project-documents/user/slices/953-slice.a-verifier-decides-which-code-findings-gate.md"
    chars: 26290
    sha256: ff4197b4707f3c54ec371d21b72c2ac400b0af99a36b37023667cbb23ce02670
    whole: true
  - key: against
    path: "project-documents/user/architecture/900-arch.maintenance-and-refactoring.md"
    chars: 2090
    sha256: c5b8ecf451d99b9ec36789cc49909c7e9bfc246f12e1d7b97ba9a3d605d2609c
    whole: true
filesRead:
  - "project-documents/user/slices/953-slice.a-verifier-decides-which-code-findings-gate.md"
  - "project-documents/user/architecture/900-slices.maintenance-and-refactoring.md"
  - "src/squadron/recipes/recipe.py"
  - "src/squadron/recipes/kept_findings.py"
  - "src/squadron/recipes/recipe_runner.py"
  - "src/squadron/recipes/recipe_outcome.py"
  - "src/squadron/recipes/stage_run.py"
  - "src/squadron/recipes/stage_config.py"
  - "src/squadron/recipes/comb_call.py"
  - "src/squadron/recipes/decisions.py"
  - "src/squadron/recipes/dedupe_stage.py"
  - "src/squadron/metrology/recipe_review_models.py"
  - "src/squadron/recipes/dedupe.py"
  - "src/squadron/recipes/recipe_record.py"
  - "src/squadron/recipes/model_ref.py"
  - "src/squadron/metrology/recall_run_models.py"
  - "src/squadron/data/models.toml"
  - "src/squadron/data/recipes/haiku-line-pass.yaml"
  - "src/squadron/data/templates/comb.yaml"
  - "src/squadron/recipes/recipe_merge.py"
  - "src/squadron/review/models.py"
  - "src/squadron/review/persistence.py"
  - "src/squadron/benchmark/recall/real_work.py"
  - "src/squadron/benchmark/recall/recipe_dirs.py"
  - "src/squadron/recipes/recipe_search.py"
  - "tests/recipes/test_recipe_merge.py"
  - "tests/cli/test_review_recipe.py"
  - "project-documents/user/reference/review-recall-results/20261122-martian/run_review.sh"
  - "project-documents/user/reference/review-recall-results/20261122-martian/RESULTS.md"
  - "src/squadron/cli/commands/review.py"
  - "src/squadron/benchmark/recall/report_json.py"
  - "src/squadron/providers/auth.py"
  - "project-documents/user/reference/review-recall-results/20261122-martian/e6.py"
  - "tests/pipeline/test_classification.py"
  - "tests/benchmark/recall/test_recipe.py"
  - "tests/recipes/test_import_boundary.py"
  - "src/squadron/metrology/store.py"
searches:
  - "list_files **/recipes/{recipe.py,kept_findings.py,recipe_runner.py,recipe_outcome.py,stage_config.py,recipe_merge.py,recipe_record.py,model_ref.py,comb_call.py,decisions.py,stage_run.py} in ."
  - "list_files **/{recall_run_models.py,recipe_dirs.py,real_work.py,models.py} in ."
  - "list_files project-documents/user/architecture/900-slices.maintenance-and-refactoring.md in ."
  - "list_files {data/recipes/*.yaml,data/templates/comb.yaml,data/models.toml,data/pipelines/P6*} in ."
  - "list_files project-documents/user/reference/**/* in ."
  - "list_files **/{haiku-line-pass*.yaml,comb.yaml,models.toml,run_review.sh,judge.sh,setup.py,e6.py,ANSWERS.yaml,RESULTS.md,review-recall-cases.md} in /Users/manta/source/repos/manta/squadron"
  - "list_files project-documents/user/reference/review-recall-results/20261122-martian/* in /Users/manta/source/repos/manta/squadron"
  - "grep 953|954|955 in /Users/manta/source/repos/manta/squadron/project-documents/user/architecture/900-slices.maintenance-and-refactoring.md"
  - "grep verifier|review verification|review precision|953|954|955 in /Users/manta/source/repos/manta/squadron/project-documents/user/architecture/900-slices.maintenance-and-refactoring.md"
  - "grep class DedupeMember|class DedupeGroup|class DedupeCall|def |groups in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep StageKind\\.COMB|StageKind\\.DEDUPE|is StageKind|kind is|kind ==|kind in in /Users/manta/source/repos/manta/squadron/src"
  - "grep ^\\[(models\\.)?(sol-r|opus-high|fable-high|haiku-xhigh|haiku|luna-r|sol|luna)\\]|^\\[.*(sol-r|opus-high|fable-high|haiku-xhigh|luna-r)[^\\]]*\\]|tool_use|openrouter|OPENROUTER in /Users/manta/source/repos/manta/squadron/src/squadron/data/models.toml"
  - "grep OPENROUTER_API_KEY in /Users/manta/source/repos/manta/squadron/src"
  - "grep RecipeReviewInfo|not_gating|No gating findings|NotGating|def to_dict|JSON unchanged|stage_section|recipe_section in /Users/manta/source/repos/manta/squadron/src"
  - "grep not.gating|Not gating|not_gating|disputed|verifier|verify in /Users/manta/source/repos/manta/squadron/tests"
  - "grep Not gating|\\| Reviewer \\| Category|Reviewer \\| Category|Stage \\| Kind|recipe_hash|haiku-line-pass[\\\"']|StageKind\\)|len\\(StageKind|list\\(StageKind|for kind in StageKind in /Users/manta/source/repos/manta/squadron/tests"
  - "grep \"--no-save\"|\"--output-path\"|\"--output\"|\"--param\"|\"--diff\"|\"--no-tools\"|\"-v\"|\"--model\" in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/review.py"
  - "list_files **/{P6*.yaml,P6*.md,line-pass.rules.md,review-recall-recipes,*.md} in /Users/manta/source/repos/manta/squadron/src/squadron/data/pipelines"
  - "grep SHIPPED|def test_|haiku-xhigh-x2|refus|combs|dedupe in /Users/manta/source/repos/manta/squadron/tests/benchmark/recall/test_recipe.py"
  - "list_files project-documents/user/reference/review-recall-recipes/* in /Users/manta/source/repos/manta/squadron"
  - "grep COLUMNS|Not gating/review|_row_cells|header|\\| Recipe \\| in /Users/manta/source/repos/manta/squadron/tests/benchmark/recall/test_real_work.py"
  - "grep (?i)not.gating|Reviewer \\| Category|to_dict\\(|JSON unchanged|json.*unchanged in /Users/manta/source/repos/manta/squadron/tests"
  - "list_files project-documents/user/slices/437-*.md in /Users/manta/source/repos/manta/squadron"
  - "grep JSON|json|to_dict|D6 in /Users/manta/source/repos/manta/squadron/project-documents/user/slices/437-slice.line-pass-pair-as-the-code-gate.md"
  - "grep 267|\\b91\\b|\\b176\\b|66%|19%|\\$3\\.04|\\$9\\.49|35\\.61|\\b230\\b|moved|disputed|sol-r|opus-high|fable|one.in.eight|\\b57\\b in /Users/manta/source/repos/manta/squadron/project-documents/user/reference/review-recall-results/20261122-martian/RESULTS.md"
  - "grep moved|disputed|sol-r|opus|fable|\\bgate\\b|real|critical|high|\\$|cost|sev|json|key in /Users/manta/source/repos/manta/squadron/project-documents/user/reference/review-recall-results/20261122-martian/e6.py"
  - "grep combs_code|verifier_agreement|combs_design|^## Added|14 known|hit rule|known bug|runbook in /Users/manta/source/repos/manta/squadron/project-documents/user/reference"
  - "list_files {docs/PIPELINES.md,CHANGELOG.md,project-documents/user/reference/review-recall-results/20261122-martian/*.py} in /Users/manta/source/repos/manta/squadron"
  - "grep review.recipe_stage_slow_s|review.call_timeout_s|recipe_stage_slow|call_timeout_s in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep ^[a-z_]+:|^  [a-z_]+:|verifier|comb in /Users/manta/source/repos/manta/squadron/project-documents/user/reference/review-recall-results/ANSWERS.yaml"
  - "list_files project-documents/user/reference/review-recall-runbook.md in /Users/manta/source/repos/manta/squadron"
  - "grep is_path_ref|resolve_recipe\\(|classify_review_model\\(|resolve_review_model_ref\\( in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep REVIEW_CALL_TIMEOUT_KEY|REVIEW_RECIPE_STAGE_SLOW_KEY|call_timeout|recipe_stage_slow in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep real.work in /Users/manta/source/repos/manta/squadron/src/squadron/cli"
  - "list_files project-documents/user/reference/review-recall-results/20261122-martian/{comb/truth-*/*-haiku-xhigh-1.json,comb/*,evaluations*.json,out/*-haiku-xhigh-1.json} in /Users/manta/source/repos/manta/squadron"
  - "grep martian-20261122|config/squadron|~/.config in /Users/manta/source/repos/manta/squadron/project-documents/user/reference/review-recall-results/20261122-martian/setup.py"
  - "grep home|HOME|config|sandbox|martian|Path\\( in /Users/manta/source/repos/manta/squadron/project-documents/user/reference/review-recall-results/20261122-martian/setup.py"
  - "grep class ProviderError|class .*Error\\(|class ProviderAuth|class .*\\(ProviderError\\) in /Users/manta/source/repos/manta/squadron/src/squadron/providers/errors.py"
  - "grep def ingest_reviews|def .*findings_addressed|ReviewResult|read_text|\\.findings\\b|parse_review|## Findings in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep def ingest_reviews in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep _run_chains|_run_chain\\b|_run_comb\\b|run_comb_stage|ReviewerOutcome\\(|RecipeReviewInfo\\(|recipe_stage_slow|monkeypatch.setattr\\(recipe_runner in /Users/manta/source/repos/manta/squadron/tests"
  - "grep d95ecdc4|run-20261214-p6 in /Users/manta/source/repos/manta/squadron/project-documents"
  - "grep d95ecdc4 in /Users/manta/source/repos/manta/squadron/project-documents/user/reviews"
  - "list_files **/*d95ecdc4* in /Users/manta/.config/squadron"
  - "grep ^### \\[|Also raised|^verdict|^## Recipe|^\\| review|^\\| dedupe|^\\| verify|Reviewer:  in /Users/manta/source/repos/manta/squadron/project-documents/user/reviews/952-review.code.review-loops-stop-when-they-are-not-converging.md"
  - "list_files **/recipes/*.py in ."
  - "list_files **/{metrology/recall_run_models.py,review/models.py,benchmark/recall/real_work.py,benchmark/recall/recipe_dirs.py} in ."
  - "list_files data/{recipes/*,templates/comb.yaml,models.toml} in ."
  - "list_files project-documents/user/{slices,reference}/**/*{434,435,437,953,954,955,900}* in ."
  - "list_files project-documents/user/reference/review-recall-results/**/* in ."
  - "list_files **/{recipes/haiku-line-pass*.yaml,templates/comb.yaml,models.toml} in ."
  - "list_files project-documents/**/900-*maintenance*.md in ."
  - "list_files project-documents/user/reference/{review-recall-cases.md,review-recall-recipes,20261122-martian/*.{py,sh,md,yaml}} in ."
  - "list_files project-documents/user/slices/*.md in ."
  - "grep 953|954|955 in project-documents/user/architecture/900-slices.maintenance-and-refactoring.md"
  - "grep class RecipeReviewInfo|not_gating|NotGating|def to_dict|No gating findings|SCORED_SEVERITIES = in /Users/manta/source/repos/manta/squadron/src"
  - "grep StageKind\\.(COMB|DEDUPE|REVIEW)|kind is|kind ==|\\.kind\\b in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep [Vv]erif|953|maintenance-and-refactoring|Effort in project-documents/user/architecture/900-slices.maintenance-and-refactoring.md"
  - "grep JSON|to_dict|unchanged in project-documents/user/slices/437-slice.line-pass-pair-as-the-code-gate.md"
  - "grep ^\\[(sol-r|opus-high|fable-high|haiku-xhigh|haiku|sol|luna-r)\\]|tool_use|OPENROUTER_API_KEY|recipe_stage_slow_s|call_timeout_s in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "list_files **/line-pass.rules.md in ."
  - "list_files project-documents/user/reference/*.md in ."
  - "list_files project-documents/user/reference/review-recall-results/20261122-martian/{e6.py,ANSWERS.yaml,RESULTS.md,run_review.sh,judge.sh,setup.py} in ."
  - "grep sol-r|opus-high|fable-high|tool_use|api_key_env|profile in /Users/manta/source/repos/manta/squadron/src/squadron/data/models.toml"
  - "list_files **/ANSWERS.yaml in ."
  - "list_files project-documents/user/reference/review-recall-recipes/* in ."
  - "grep \\[aliases\\.fable-high\\]|\\[aliases\\.opus-high\\] in /Users/manta/source/repos/manta/squadron/src/squadron/data/models.toml"
  - "grep hit rule|[Hh]it\\b|14 known|known bug|ten original|10 original|original cases in project-documents/user/reference"
  - "grep is_path_ref|resolve_recipe|classify_review_model|resolve_review_model_ref in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep (?i)hit|known bug|B[0-9]+|14|ten|10 cases|case count in project-documents/user/reference/review-recall-runbook.md"
  - "grep (?i)fable-high|fable_high in /Users/manta/source/repos/manta/squadron/src"
  - "grep 267|\\b91\\b|\\b176\\b|3\\.04|9\\.49|35\\.61|0\\.13|\\b230\\b|fable-high|sol-r|opus-high in project-documents/user/reference/review-recall-results/20261122-martian/RESULTS.md"
  - "grep 66%|19%|2026-12-08|20261208|Added 2026-12-0|verifiable|FAIL, or|raised by both|raised once in project-documents/user/reference/review-recall-results/20261122-martian/RESULTS.md"
  - "grep Reviewer \\| Category \\| Severity|_NOT_GATING_COLUMNS|NOT_GATING_HEADING|COLUMNS|not_gating=|RecipeReviewInfo\\(|ReviewerOutcome\\(|StageKind\\)|list\\(StageKind|_run_chains|stage_alias|planned_stages|check_recipe_members|no diff|needs a diff in /Users/manta/source/repos/manta/squadron/tests"
  - "grep haiku-line-pass|shipped_recipes_dir|data_dir\\(\\) / \"recipes\"|iterdir|glob\\(\"\\*\\.yaml\"\\)|known_recipe_names|known: in /Users/manta/source/repos/manta/squadron/tests"
  - "grep Undecided/review|Not gating/review|Kept/review|COLUMNS|Dedupe failed|to_dict\\(\\)\\.keys|set\\(.*to_dict|payload\\.keys|== set\\(\\[|\\\"not_gating\\\"|'not_gating' in /Users/manta/source/repos/manta/squadron/tests"
  - "grep \"--model\"|\"--output-path\"|\"--output\"|\"--no-save\"|\"--no-tools\"|\"-v\"|real_work|real-work in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/review.py"
  - "grep class .*Error|raise .*AuthError|MissingCredential|missing.*key|not set in /Users/manta/source/repos/manta/squadron/src/squadron/providers"
  - "grep ^(combs_code|verifier_agreement|combs_design)\\s*:|^\\s*(combs_code|verifier_agreement|combs_design): in project-documents/user/reference/review-recall-results/ANSWERS.yaml"
  - "list_files {docs/PIPELINES.md,CHANGELOG.md} in ."
  - "grep schema_version in /Users/manta/source/repos/manta/squadron/src/squadron/metrology"
  - "grep verifier|combs_code|combs_design in project-documents/user/reference/review-recall-results/ANSWERS.yaml"
  - "grep REVIEW_CALL_TIMEOUT_KEY|REVIEW_RECIPE_STAGE_SLOW_KEY|call_timeout_s in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep parse_review|parse_findings|read_text|findings_from|ReviewResult\\.findings|\\.findings\\b in /Users/manta/source/repos/manta/squadron/src/squadron/review/addressed"
  - "grep def .*ingest|parse_findings|from_review_file|review_file.*read|read_text\\( in /Users/manta/source/repos/manta/squadron/src/squadron/review"
  - "grep \"--param\"|\"-p\"|\"--validate\"|\"--dry-run\" in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/run.py"
turns: 155
promptTokens: 8956010
cachedTokens: 8413202
cacheWriteTokens: 542688
completionTokens: 313816
durationSeconds: 1371.2
costUsd: 1.458658
runId: run-20261214-p4-7cac54b0
squadronVersion: 0.25.12
findings:
  - id: F001
    severity: fail
    category: sequencing
    summary: "D9 cannot run as written: a recipe cannot be named by path, and the measurement needs it shipped first"
    location: "project-documents/user/slices/953-slice.a-verifier-decides-which-code-findings-gate.md:393"
  - id: F002
    severity: concern
    category: under-specification
    summary: "The D9 fallback location cannot load the recipe, because its rules file is not there"
    location: "project-documents/user/slices/953-slice.a-verifier-decides-which-code-findings-gate.md:222"
  - id: F003
    severity: concern
    category: measurement
    summary: "The Value table does not sum, and its \"real\" is not the measure the design uses elsewhere"
    location: "project-documents/user/slices/953-slice.a-verifier-decides-which-code-findings-gate.md:44-49"
  - id: F004
    severity: concern
    category: contract
    summary: "Success criterion 295 contradicts D8: the `haiku-line-pass` review file does change"
    location: "project-documents/user/slices/953-slice.a-verifier-decides-which-code-findings-gate.md:295"
  - id: F005
    severity: concern
    category: under-specification
    summary: "The verify stage's model and template are unspecified, and the existing branches would give it the reviewer's alias"
    location: "project-documents/user/slices/953-slice.a-verifier-decides-which-code-findings-gate.md:100"
  - id: F006
    severity: concern
    category: scope
    summary: "The design puts a new capability in the maintenance initiative, which the architecture excludes"
    location: "project-documents/user/slices/953-slice.a-verifier-decides-which-code-findings-gate.md:55-62"
    conflictsWith: "project-documents/user/architecture/900-arch.maintenance-and-refactoring.md"
  - id: F007
    severity: concern
    category: proportionality
    summary: "The design is overweight for a maintenance slice; name the cuts"
    location: "project-documents/user/slices/953-slice.a-verifier-decides-which-code-findings-gate.md:309-344"
  - id: F008
    severity: concern
    category: design-decision
    summary: "The shipped recipe ends in opus-high, which the recorded code-review answer says to avoid"
    location: "project-documents/user/slices/953-slice.a-verifier-decides-which-code-findings-gate.md:190"
  - id: F009
    severity: concern
    category: measurement
    summary: "The D9 bar is probably not met by the design's own numbers, and the stored votes do not measure the shipped population"
    location: "project-documents/user/slices/953-slice.a-verifier-decides-which-code-findings-gate.md:217-220"
  - id: F010
    severity: concern
    category: tests
    summary: "Two existing tests pin the recipe JSON key set, which D8 changes, and the design names neither"
    location: "project-documents/user/slices/953-slice.a-verifier-decides-which-code-findings-gate.md:206"
  - id: F011
    severity: concern
    category: tests
    summary: "The \"Why\" column breaks the pipe-count test for the Not gating table"
    location: "project-documents/user/slices/953-slice.a-verifier-decides-which-code-findings-gate.md:204"
  - id: F012
    severity: concern
    category: tests
    summary: "The SHIPPED-set test fails once the recipe ships"
    location: "project-documents/user/slices/953-slice.a-verifier-decides-which-code-findings-gate.md:294"
  - id: F013
    severity: concern
    category: correctness
    summary: "Data flow step 7 misstates how review ingest reads findings"
    location: "project-documents/user/slices/953-slice.a-verifier-decides-which-code-findings-gate.md:118"
  - id: F014
    severity: concern
    category: error-handling
    summary: "A verifier that cannot authenticate degrades silently to the unverified gate, and the review is still \"complete\""
    location: "project-documents/user/slices/953-slice.a-verifier-decides-which-code-findings-gate.md:178-180"
  - id: F015
    severity: concern
    category: testing
    summary: "Test Cases omit a sequence that ordinary provider failures produce"
    location: "project-documents/user/slices/953-slice.a-verifier-decides-which-code-findings-gate.md:355-360"
  - id: F016
    severity: concern
    category: scope
    summary: "Making shipping conditional on the bar drops the plan's baseline (d)"
    location: "project-documents/user/slices/953-slice.a-verifier-decides-which-code-findings-gate.md:222"
    conflictsWith: "project-documents/user/architecture/900-slices.maintenance-and-refactoring.md"
  - id: F017
    severity: concern
    category: operator-walk
    summary: "D9 runs a pre-slice installed `sq` binary"
    location: "project-documents/user/reference/review-recall-results/20261122-martian/run_review.sh:25"
  - id: F018
    severity: concern
    category: integration
    summary: "The shared comb body must move out of `recipe_runner`"
    location: "project-documents/user/slices/953-slice.a-verifier-decides-which-code-findings-gate.md:98"
  - id: F019
    severity: concern
    category: consistency
    summary: "`RecipeReviewInfo.not_gating` is specified as both a count and a list"
    location: "project-documents/user/slices/953-slice.a-verifier-decides-which-code-findings-gate.md:104"
  - id: F020
    severity: concern
    category: tests
    summary: "Existing tests break in five places the design does not plan for"
    location: "project-documents/user/slices/953-slice.a-verifier-decides-which-code-findings-gate.md:384-391"
  - id: F021
    severity: concern
    category: state
    summary: "The older-reader claim is wrong, and the store is not scoped per install"
    location: "project-documents/user/slices/953-slice.a-verifier-decides-which-code-findings-gate.md:270"
  - id: F022
    severity: concern
    category: scope
    summary: "D8's JSON output and D10's real-work column go beyond the plan entry"
    location: "project-documents/user/slices/953-slice.a-verifier-decides-which-code-findings-gate.md:206-228"
  - id: F023
    severity: concern
    category: proportionality
    summary: "Keeping a `verifiers` key that no shipped recipe uses"
    location: "project-documents/user/slices/953-slice.a-verifier-decides-which-code-findings-gate.md:222"
  - id: F024
    severity: note
    category: traceability
    summary: "fable-high is not an alias in the shipped config"
    location: "project-documents/user/slices/953-slice.a-verifier-decides-which-code-findings-gate.md:49"
  - id: F025
    severity: note
    category: docs
    summary: "`complete` already ignores verify stages, by construction"
    location: "project-documents/user/slices/953-slice.a-verifier-decides-which-code-findings-gate.md:99"
  - id: F026
    severity: note
    category: docs
    summary: "A stale \"dedupe last\" docstring, and an explicit `__hash__` field list"
    location: "project-documents/user/slices/953-slice.a-verifier-decides-which-code-findings-gate.md:233"
  - id: F027
    severity: note
    category: compatibility
    summary: "Old readers fail on the new stage kind, and \"the same installed version\" is unverified"
    location: "project-documents/user/slices/953-slice.a-verifier-decides-which-code-findings-gate.md:270"
  - id: F028
    severity: note
    category: naming
    summary: "`not_gating` already names two other things"
    location: "project-documents/user/slices/953-slice.a-verifier-decides-which-code-findings-gate.md:104"
  - id: F029
    severity: note
    category: under-specification
    summary: "The real-work derivation needs the reviewer run, not only the reviewer"
    location: "project-documents/user/slices/953-slice.a-verifier-decides-which-code-findings-gate.md:228"
  - id: F030
    severity: note
    category: sequencing
    summary: "The plan's 955 ordering is the reverse of this design's dependency"
    location: "project-documents/user/slices/953-slice.a-verifier-decides-which-code-findings-gate.md:276"
  - id: F031
    severity: note
    category: operations
    summary: "The sandbox rebuild command is not given"
    location: "project-documents/user/slices/953-slice.a-verifier-decides-which-code-findings-gate.md:79"
  - id: F032
    severity: note
    category: edge-case
    summary: "Repeat combined with verifiers is not specified"
    location: "project-documents/user/slices/953-slice.a-verifier-decides-which-code-findings-gate.md:233"
  - id: F033
    severity: note
    category: dependencies
    summary: "Dependencies differ from the plan entry"
    location: "project-documents/user/slices/953-slice.a-verifier-decides-which-code-findings-gate.md:7-9"
    conflictsWith: "project-documents/user/architecture/900-slices.maintenance-and-refactoring.md"
  - id: F034
    severity: note
    category: reproducibility
    summary: "`fable-high` is not a registered alias"
    location: "project-documents/user/slices/953-slice.a-verifier-decides-which-code-findings-gate.md:49"
  - id: F035
    severity: note
    category: output
    summary: "A failed verify stage's table cell reads \"N not combed\""
    location: "project-documents/user/slices/953-slice.a-verifier-decides-which-code-findings-gate.md:203"
  - id: F036
    severity: note
    category: state
    summary: "A verify stage killed or cancelled mid-run is not named"
    location: "project-documents/user/slices/953-slice.a-verifier-decides-which-code-findings-gate.md:122"
  - id: F037
    severity: note
    category: state
    summary: "D5 lists a change the code already makes"
    location: "project-documents/user/slices/953-slice.a-verifier-decides-which-code-findings-gate.md:178"
---

# Review: slice — slice 953

**Verdict:** FAIL
**Model:** haiku-xhigh-x2

## Recipe

Recipe `haiku-xhigh-x2`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh, 1 of 2 | review | haiku-xhigh | claude-haiku-5-5 | ok | 24 findings | $0.7412 |
| review haiku-xhigh, 2 of 2 | review | haiku-xhigh | claude-haiku-5-5 | ok | 22 findings | $0.7119 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 32 → 23 findings | $0.0056 |

## Findings

### [FAIL] D9 cannot run as written: a recipe cannot be named by path, and the measurement needs it shipped first

- Step 8 says the recipe is used "from a path until the bar is read" (line 393). `sq review code --model` resolves names only. `resolve_review_model_ref` → `classify_review_model` → `find_recipe` looks for `<name>.yaml` in the search directories, and its docstring says "Names only (classification never takes a path)" (`src/squadron/recipes/recipe_search.py:85-93`, `src/squadron/recipes/model_ref.py:72-92`, `src/squadron/cli/commands/review.py:766-774`). A path falls through to the model-alias check and fails with "unknown model alias". Walkthrough step 1 (lines 313-317, `--model ./bad.yaml`) fails the same way and never reaches the expected refusal.
- The public run uses `run_review.sh`, which passes `--model "$alias"` (`run_review.sh:25`) and builds the output filename from the alias (`:7-8`), so a path alias writes to a path containing slashes. The script also `cd`s into the sandbox (`:23`). From there the production search sees only `<sandbox>/project-documents/user/recipes` and the installed package's recipe directory (`recipe_search.py:21`, `:32-34`). The recipe resolves by name only once it is in `src/squadron/data/recipes/`, which lines 213 and 393 forbid before the bar is read.
- `run_review.sh` calls `/Users/manta/.local/bin/sq`, an installed copy. The design does not say that build must be reinstalled from this branch before D9 runs.
- Fix: make the unmeasured recipe reachable by name from the sandbox run (copy it and `line-pass.rules.md` into each sandbox's `project-documents/user/recipes/`, or install a build that ships it). Set `REVIEW_LABEL` for output naming. Use a name-resolved file for walkthrough step 1, such as `project-documents/user/recipes/bad.yaml`.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "D9 measurement cannot resolve the unshipped recipe as written" (project-documents/user/slices/953-slice.a-verifier-decides-which-code-findings-gate.md:393)

Step 8 uses the recipe "from a path until the bar is read", and lines 213-215 run it through `run_review.sh` with the recipe as the model. Production resolution does not accept paths. `classify_review_model` calls `find_recipe`, which looks for `<name>.yaml` only in the search directories (`src/squadron/recipes/model_ref.py:72-92`; `src/squadron/recipes/recipe_search.py:85-93`, whose docstring says "Names only (classification never takes a path)"). `is_path_ref` serves only the benchmark loader (`recipe_search.py:37-40, 67-82`; `src/squadron/benchmark/recall/recipe_dirs.py:32-43`).

`run_review.sh` changes into the sandbox before calling `sq review code --model "$alias"` (`project-documents/user/reference/review-recall-results/20261122-martian/run_review.sh:23-25`). The search directories are then the sandbox's `project-documents/user/recipes` and the installed shipped directory (`recipe_search.py:32-34`). An unshipped recipe is in neither. The design must state where the file lives during the run (for example, a copy in each sandbox's project recipes directory) and what happens to it if the bar fails. As written, the bar that gates shipping cannot be measured.

Also raised in run 2: "Walkthrough step 1 cannot produce the refusal it expects" (project-documents/user/slices/953-slice.a-verifier-decides-which-code-findings-gate.md:313-317)

The step writes `bad.yaml` in a scratch directory and passes `--model ./bad.yaml`. For the reason in the FAIL finding above, `sq review code` classifies that as an unknown alias (`model_ref.py:88-91`), so the refusal naming `verifiers` and `combs` never runs. Use an entry point that accepts paths, such as the benchmark loader (`recipe_dirs.py:32-38` through `recipe_search.py:67-82`), or place the file in a searched directory and name it.

### [CONCERN] The D9 fallback location cannot load the recipe, because its rules file is not there

If the bar fails, the file goes to `project-documents/user/reference/review-recall-recipes/`. The recipe keeps `rules: line-pass.rules.md` (line 246). `_read_rules` reads that file from the recipe's own directory and raises "rules file … not found" when it is missing (`src/squadron/recipes/recipe.py:230-243`). That directory holds eleven other recipe files and no `line-pass.rules.md`. Step 8's `<date>-verify/` location has the same gap. The design should say the rules file is copied beside the recipe in each location.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "A bar-fail placement would not load" (project-documents/user/slices/953-slice.a-verifier-decides-which-code-findings-gate.md:222)

On a bar failure the file moves to `user/reference/review-recall-recipes/`. `load_recipe` reads `rules: line-pass.rules.md` from the recipe's own directory and raises if it is absent (`src/squadron/recipes/recipe.py:230-250`). The shipped rules file sits beside the shipped recipe (`src/squadron/data/recipes/line-pass.rules.md`, referenced at `haiku-line-pass.yaml:6`). The reference directory has no copy. A file placed there is unloadable, and the test at line 190 cannot read it from `data/recipes/`. Copy the rules file with the recipe, or state that the file is not kept loadable.

### [CONCERN] The Value table does not sum, and its "real" is not the measure the design uses elsewhere

The rows sum to 55 against 57 moved, 32 against 34, 27 against 29, and 24 against 25. The gap matches e6.py's `other_hit` bucket (`e6.py:23`, `:33`), which holds matches of non-bug golden comments and is not shown. The "Real (critical or high)" column counts strict hits only. `RESULTS.md:269` defines "real" as matching a golden comment of any type, and D2 (lines 143-147) and the bar (line 219) use that any-type measure. The Value section's "one in ten" therefore uses a different definition from the one the gate is judged on. State the definition once and make the rows sum.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "The bar does not fix which definition of "real" it uses" (project-documents/user/slices/953-slice.a-verifier-decides-which-code-findings-gate.md:44-51)

Three definitions are in use:
- Value (lines 44-51) counts "Real" as the `e6.py` strict hits, `strict_high + strict_low`, which are golden comments in the bug categories (`project-documents/user/reference/review-recall-results/20261122-martian/e6.py:23-24, 32`). "One in ten" (line 51) uses this measure.
- D2 (line 150) compares the 66% and 19% figures, which count golden matches "of any type" (`RESULTS.md:269, 276, 315`), with "one time in ten (Value)".
- Bar item 2 (line 219) says "match a golden comment" and names no key.

D2's comparison mixes the two measures. The bar is "fixed before any result is read", but it does not fix one. Name the key the bar uses. If Value stays on the strict measure, report the any-type rate of disputed findings beside it.

Also raised in run 2: "The Value table does not reproduce and describes a different population" (project-documents/user/slices/953-slice.a-verifier-decides-which-code-findings-gate.md:44-49)

- The rows do not sum. Real plus False gives 55, 32, 27 and 24, against moved counts of 57, 34, 29 and 25. `e6.py` also counts `other_hit` golden matches and `untraced` findings (lines 23 and 27), and the table omits both. The header "Real among them (critical or high)" reads as if the 10 were critical or high. The 7 in parentheses is the critical-or-high count within the 10.
- The population is not the shipped recipe's. `e6.py:16` pools every CONCERN or FAIL behavior-lane finding, including FAIL findings and findings both reviewers raised. D2 (lines 142-143) excludes both from the verifier. The table predicts results on a population the recipe never sends.
- I could not rerun `e6.py`, since it needs the harness directory. The arithmetic above can be checked from the table alone.

Show the other-hit column and the total, fix the header, and state the figures for the recipe's actual population. The "one in eight" and "one in ten" claims depend on this.

### [CONCERN] Success criterion 295 contradicts D8: the `haiku-line-pass` review file does change

Line 295 says `haiku-line-pass` produces the same review file as before. D8 (line 204) adds a "Why" column to the "Not gating" table for any recipe with a not-gating row. `haiku-line-pass` has such rows on normal runs (`tests/cli/test_review_recipe.py:290`). Walkthrough step 5 (line 333) expects "the same table as before this slice" for the same reason. Either narrow the criterion to the stage table and record hash, or state the review-file change as intended.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "Success criterion on the shipped `haiku-line-pass` contradicts the Why column" (project-documents/user/slices/953-slice.a-verifier-decides-which-code-findings-gate.md:295)

Line 295 requires that `haiku-line-pass` produce "the same ... review file as before this slice". D8 (lines 203-204) adds a "Why" column to the "Not gating" table, and says a category-filtered row shows `category`. `haiku-line-pass` filters by category (`src/squadron/data/recipes/haiku-line-pass.yaml:8-13`), so any of its reviews with a filtered finding changes. Walkthrough step 5 ("the same table as before", line 333) fails for the same reason. Either leave category rows' Why cell out, or change line 295 to "the same stages, record hash and gating findings".

### [CONCERN] The verify stage's model and template are unspecified, and the existing branches would give it the reviewer's alias

The component row says verify stages use the comb template's hash, but the code branches on `StageKind.COMB` in several places. `stage_alias` returns `chain[-1]` only for COMB and otherwise the reviewer (`src/squadron/recipes/stage_config.py:107-110`). `planned_stages` sends any non-COMB, non-DEDUPE stage through the review branch, with the reviewer's alias and the review template's hash (`:120-127`). A VERIFY stage added without changing those branches would be configured with the reviewer's model and the review template. `recipe_merge._counts` (`recipe_merge.py:131-148`) falls through to the comb tally, and `real_work._reviewer_counts` (`src/squadron/benchmark/recall/real_work.py:90`) needs the same treatment. The design should name each branch.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "Verify stages would take the reviewer's stage identity" (project-documents/user/slices/953-slice.a-verifier-decides-which-code-findings-gate.md:100)

Line 100 says verify stages use the comb template hash. The code picks the alias and config by stage kind in two places the design does not name. `stage_alias` returns the last comb only for `StageKind.COMB` and otherwise returns the reviewer (`src/squadron/recipes/stage_config.py:107-110`). `planned_stages` handles COMB and DEDUPE in their own branches, and everything else, including a VERIFY stage, falls into the review branch (`stage_config.py:118-128`). That branch hashes with the step's review template and applies the reviewer's options. A verify stage would therefore be planned with its reviewer's model, the review template hash and the reviewer's `rules_hash`, with no error. The existing stage tests compare against `stage_alias` itself (`tests/recipes/test_stage_config.py:65-66`), so they would not catch it. Name both functions as changing with the new kind, and add a test that a VERIFY stage's config equals `alias_stage_config(verifier, comb_hash)`.

### [CONCERN] The design puts a new capability in the maintenance initiative, which the architecture excludes

The architecture lists "New feature areas (use the appropriate feature initiative)" as not belonging here (line 33). This slice adds a recipe key, a stage kind, a JSON field and a shipped recipe to the review-recipe feature built in slices 430–437. The slice plan places 953 under this initiative (`900-slices.maintenance-and-refactoring.md:520`), so the placement is the PM's decision. The design should state why it is maintenance work, for example correcting a defect in the existing gate, or the PM should move it.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "Placing a new capability under maintenance conflicts with the architecture's scope" (project-documents/user/slices/953-slice.a-verifier-decides-which-code-findings-gate.md:38)

The architecture excludes "New feature areas (use the appropriate feature initiative)" (`900-arch.maintenance-and-refactoring.md:33`). This design adds a recipe key, a stage kind, a shipped recipe and a new output field (lines 57-62, 106). The plan entry places it under maintenance (`900-slices...md:520`). A plan entry does not override the architecture's exclusion. Either the design states why this is maintenance work under the architecture's terms, or it names the feature initiative that should own it.

### [CONCERN] The design is overweight for a maintenance slice; name the cuts

The architecture asks for a lighter process for maintenance work and for sizing by process cost (lines 38 and 41). The design has ten decisions, eighteen test cases, fifteen success criteria and an eight-step walkthrough, and the walkthrough restates the criteria and tests. Cuts that remove no plan requirement:
- The "Disputed/review" real-work column (line 228; criterion 307; walkthrough step 7, lines 339-343). The plan gives reporting to 955 (`900-slices.maintenance-and-refactoring.md:524`) and does not list this column in 953's baseline. Keep the refusal in D10's first bullet.
- The fable-high row (line 49) and the fable-high sentence in D7 (line 194). The alias is not in `src/squadron/data/models.toml` (lines 43-117), and the recipe does not use it.
- Walkthrough steps 1, 5 and 7, which duplicate Test Cases and criteria. Steps 2, 4, 6 and 8 need a live provider or pipeline. Keep step 3, the JSON check, because the D9 harness reads that output.
- Risk Assessment (lines 367-378), which repeats the Value and D9 risks.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "The design is overweight for a maintenance slice" (project-documents/user/slices/953-slice.a-verifier-decides-which-code-findings-gate.md)

The architecture asks for "lighter-weight given the maintenance nature" (`project-documents/user/architecture/900-arch.maintenance-and-refactoring.md:41`). The design runs 398 lines, with ten decisions, a 15-row component table, 25 success checkboxes, 18 test-case lines, an 8-step walkthrough and a 9-step plan. Cuts that need no design change:
- The Value table (44-51), the D2 table (145-148) and the D7 cost figures (193-196) restate `RESULTS.md`. Cite the file and keep one sentence each.
- D3's three bullets (160-162) repeat Test Cases lines 355, 356, 358 and 360. D2's first bullet (152) repeats line 353. D5 (175-180) partly repeats lines 359-360. Remove the prose and keep the test lines.
- The 954 paragraph (277) plans for a different slice. Drop it.
- The D8 and D10 scope in the finding above (206-228).

### [CONCERN] The shipped recipe ends in opus-high, which the recorded code-review answer says to avoid

`verifiers: [sol-r, opus-high]` ends in opus-high. The recorded code-review answer lists `"recipes ending in an opus-high comb"` under `avoid` (`project-documents/user/reference/review-recall-results/ANSWERS.yaml:33-34`). The 20261122 RESULTS say "Stop shipping the recipes that end in an opus-high comb. Issue #389" (`project-documents/user/reference/review-recall-results/20261122-martian/RESULTS.md:153`). D7 cites #389 as its reason for the stricter rule. But #389 concerned dropping real findings, and a verifier's DROP removes a finding from the gate just as a comb's DROP removes it from the review. The design should say why the recorded recommendation does not apply, or ship sol-r alone, which is also in the measured table (34 moved, 5 real).

Reviewer: haiku-xhigh, run 1

### [CONCERN] The D9 bar is probably not met by the design's own numbers, and the stored votes do not measure the shipped population

Bar 2 caps the disputed findings' golden-match rate at half the sent-set rate. The sent-set rate is 19% (34 of 176, `RESULTS.md:315`), so the cap is about 9.7%. The two-verifier row of the Value table is 3 real of 29 moved, or 10.3%, which is already above the cap. Under the any-type definition the sent-set rate uses (`RESULTS.md:269`), the row could reach 17% (5 of 29), because the table leaves out e6.py's `other_hit` bucket. The 29 also come from all of haiku-xhigh's 230 findings, including the FAIL and grouped findings that D2 never sends (lines 143-150). The bar is to be fixed before any result is read, but the stored votes already exist (`comb/truth-*/`). The D2-eligible subset can be computed now, before the bar is fixed. Without that, the design's text implies a shipped recipe, while its own numbers point to a likely bar failure.

Reviewer: haiku-xhigh, run 1

### [CONCERN] Two existing tests pin the recipe JSON key set, which D8 changes, and the design names neither

D8 adds `not_gating` to `to_dict()` for recipe reviews and reverses 437 D6's "JSON unchanged" line (`project-documents/user/slices/437-slice.line-pass-pair-as-the-code-gate.md:219`). Two tests assert that a recipe review's `to_dict()` keys equal a single review's: `tests/recipes/test_recipe_merge.py:126-129` and `tests/cli/test_review_recipe.py:228-234`. Both fail on this change. The design should name them as tests to update and state the new contract. The key itself stays, because the D9 harness reads `--output file` JSON (`run_review.sh:25`). The change is a test update, not a cut.

Reviewer: haiku-xhigh, run 1

### [CONCERN] The "Why" column breaks the pipe-count test for the Not gating table

`tests/recipes/test_recipe_merge.py:197-206` asserts exactly six unescaped `|` for a five-column row (line 203). A sixth column makes seven, so the test fails. The Test Case at line 363 (a title containing `|`) depends on the same count. The design should say the test is updated for six columns.

Reviewer: haiku-xhigh, run 1

### [CONCERN] The SHIPPED-set test fails once the recipe ships

`tests/benchmark/recall/test_recipe.py:140-143` asserts `set(shipped) == SHIPPED`, and `SHIPPED` is fixed at four names (line 37). Adding `haiku-line-pass-verified.yaml` to `data/recipes/` (criterion 294) fails it. The set must be updated in the same change, and the design should name it.

Reviewer: haiku-xhigh, run 1

### [CONCERN] Data flow step 7 misstates how review ingest reads findings

The design says review ingest reads `ReviewResult.findings`. `ingest_reviews` takes review file paths (`src/squadron/metrology/review_ingest.py:214-220`), and its test feeds the saved file (`tests/cli/test_review_recipe.py:308-318`). A disputed row is therefore protected only by the file parser, which depends on the Findings heading and the cell escaping (`recipe_merge.py:59-61`). The "Why" column adds verifier free text to a table that ingest parses, which is the new risk. The design should say so and keep the escaping test (line 363) as the guard.

Reviewer: haiku-xhigh, run 1

### [CONCERN] A verifier that cannot authenticate degrades silently to the unverified gate, and the review is still "complete"

With `OPENROUTER_API_KEY` unset (line 195), every verified review completes with `complete: yes` and the verdict of the unverified gate. A pipeline loop proceeds as if verification ran, and the only signals are one WARNING and a stage row. The general rules say not to fall back silently. D6 already refuses a verifier at plan time for a configuration problem (line 185), and the auth layer exposes `is_valid()` (`src/squadron/providers/auth.py:180-182`). Refuse at plan time when a verifier's key does not resolve, and keep D5 for call-time failures only.

Reviewer: haiku-xhigh, run 1

### [CONCERN] Test Cases omit a sequence that ordinary provider failures produce

The list covers a first verifier that raises (line 360), but not a first verifier that DROPs a finding followed by a second that raises. D3 and D5 imply the finding gates, because the second verifier was sent it and did not decide, but no test pins that. Add: "First verifier DROP, second raises ProviderError: the finding gates, the disputed set is empty, a WARNING is logged."

Reviewer: haiku-xhigh, run 1

### [CONCERN] Making shipping conditional on the bar drops the plan's baseline (d)

The plan's baseline for 953 says the recipe ships as a recipe a pipeline opts into by name (`900-slices.maintenance-and-refactoring.md:520`, criterion (d)). It also says the design "may add to them, not weaken them." Line 222 makes shipping depend on a bar the design sets, and a failed bar means the recipe does not ship, which weakens (d). Either keep (d) and report the bar result alongside the shipped recipe, or state that (d) is not met if the bar fails and leave that choice to the PM.

Reviewer: haiku-xhigh, run 1

### [CONCERN] D9 runs a pre-slice installed `sq` binary

`run_review.sh` hard-codes `/Users/manta/.local/bin/sq`. A build without this slice rejects the new key: `Recipe` is `extra="forbid"` (`src/squadron/recipes/recipe.py:95`), so a recipe with `verifiers:` will not load, and every case prints "NO OUTPUT" (`run_review.sh:27`). The design's special considerations (lines 397-398) say the harness is on this machine but never say which build runs or how it is refreshed. Name the build (for example, `uv run sq` from the checkout, with the script taking the binary from an environment variable) before step 8.

Reviewer: haiku-xhigh, run 2

### [CONCERN] The shared comb body must move out of `recipe_runner`

`verify_stage.py` has to send findings through the comb call and parse the answer, passing DROP forward (D3). The only existing code that does this, `_run_comb` (`src/squadron/recipes/recipe_runner.py:215-273`), is private to `recipe_runner`. It returns `apply_comb`'s KEEP-forward `CombStep` (`src/squadron/recipes/kept_findings.py:80-95`) and records through `StageRun`. Line 98 has `recipe_runner` call `verify_stage`, so `verify_stage` importing `recipe_runner` would be a cycle. The design does not say where the shared body lives. The repo has a precedent: `stage_run.py:1-5` records that `timed`, `record` and `stage_result` moved there so the dedupe stage could use them without the runner growing. The design should make the same move and define the DROP-forward variant of `apply_comb`. Without that, the second verifier's input has no defined implementation.

Reviewer: haiku-xhigh, run 2

### [CONCERN] `RecipeReviewInfo.not_gating` is specified as both a count and a list

Line 104 says `RecipeReviewInfo` "carries the list". Line 205 says `RecipeReviewInfo.not_gating` "counts both kinds". Today it is an `int` (`src/squadron/review/models.py:192-204`). It is read in `recipe_merge.py:175-177, 277`, in `src/squadron/review/persistence.py:798` (`recipe.not_gating > 0`, which raises `TypeError` on a list), and asserted as `== 2` in `tests/recipes/test_recipe_merge.py:194`. Give the list its own field, keep `not_gating` an int, and say so in D8.

Reviewer: haiku-xhigh, run 2

### [CONCERN] Existing tests break in five places the design does not plan for

The development approach does not mention updating tests. Under the design as written these break:
- `tests/pipeline/test_classification.py:1244` asserts the exact "Known recipes:" list of shipped recipes. Adding `haiku-line-pass-verified.yaml` to `data/recipes/` changes it.
- `tests/benchmark/recall/test_recipe.py:143` asserts `set(shipped) == SHIPPED`, and `SHIPPED` (line 37) would need the new name.
- `tests/benchmark/recall/test_recipe.py:135` asserts the reference directory equals `COMMITTED` (lines 23-36). It fails if the bar-fail branch moves the file there.
- `tests/recipes/test_recipe_merge.py:203` asserts six cell separators on a not-gating row. A Why column makes it eight.
- `tests/benchmark/recall/test_real_work.py:194` and `:241` assert exact row text, and `:240` pins a header pair. A Disputed column breaks them unless it is appended after "Dedupe failed".

Add each to the plan with the change that breaks it.

Reviewer: haiku-xhigh, run 2

### [CONCERN] The older-reader claim is wrong, and the store is not scoped per install

Line 270 says a reader older than this slice "fails" on a verify record, and that records "are read by the same installed version that writes them". `MetrologyStore._iter_records` skips any record that fails to load, with one WARNING per file (`src/squadron/metrology/store.py:216-232`). `ValueError` covers the pydantic error from an unknown `StageKind`, so an older `sq benchmark recall report --real-work` silently omits the verify-stage records. Only a targeted `load_record` raises (`store.py:205-214`). The store is keyed by project directory (`resolve_store_dir(cwd)`, `recipe_record.py:66-68`), not by install, and this project already runs two builds (`run_review.sh` uses the installed `sq`; the walkthrough uses the checkout). Correct the sentence to the actual behavior, and make the omission visible in the real-work table rather than silent. Not bumping `_SCHEMA_VERSION` is acceptable once the omission is visible.

Reviewer: haiku-xhigh, run 2

### [CONCERN] D8's JSON output and D10's real-work column go beyond the plan entry

The plan's baseline (b) asks that a disputed finding be "listed in the review file ... and counted in the recipe's stage table" (`project-documents/user/architecture/900-slices.maintenance-and-refactoring.md:520`). It does not ask for a public JSON contract or a real-work column. The design's reason for JSON, that D9 and slice 955 need disputed findings "without parsing a markdown table", is met by the `recipe_review` record. Each verify stage stores the findings it was sent, its decisions and their reasons (`src/squadron/recipes/recipe_record.py:139-155`). D9 can read that. The JSON change also reverses a completed decision (`project-documents/user/slices/437-slice.line-pass-pair-as-the-code-gate.md:219`). The real-work column can come from the same record, and line 228 already says slice 955 judges real runs from it. Move both to 955 and keep D9 on the record. If either stays, say why the record is not enough.

Reviewer: haiku-xhigh, run 2

### [CONCERN] Keeping a `verifiers` key that no shipped recipe uses

On a bar failure the design still ships the `verifiers` key and refusal paths (lines 222, 187-190), with no recipe that uses them. That is code with no caller, plus validation in three places (`check_recipe_members`, D6, D10). The architecture's rule against abstractions nothing uses applies. Decide now, before the bar is read, whether a bar failure ships nothing or ships the key with a named user. Do not leave it to the measurement.

Reviewer: haiku-xhigh, run 2

### [NOTE] fable-high is not an alias in the shipped config

The third-verifier row of the Value table and D7 (line 194) use `fable-high`. `src/squadron/data/models.toml` defines `fable` and `fable-medium` only. The measurement therefore used an alias the repo does not define, so the row cannot be reproduced from the shipped config. Name the config that defines it, or drop the row.

Reviewer: haiku-xhigh, run 1

### [NOTE] `complete` already ignores verify stages, by construction

`RecipeProgress.complete` looks only at REVIEW and COMB stages (`src/squadron/recipes/recipe_outcome.py:91-105`), so verify stages are already ignored. The component row can say "no change" instead of listing the property as a change.

Reviewer: haiku-xhigh, run 1

### [NOTE] A stale "dedupe last" docstring, and an explicit `__hash__` field list

`src/squadron/recipes/recipe.py:14-15` says the dedupe stage comes last in `required_stages`. Verify stages come after it (line 233), so that docstring needs updating. `Recipe.__hash__` (`recipe.py:106-118`) lists every field explicitly, so `verifiers` belongs there as well. The component row (line 95) does not mention it.

Reviewer: haiku-xhigh, run 1

### [NOTE] Old readers fail on the new stage kind, and "the same installed version" is unverified

A `RecipeStage.kind` of `verify` fails validation in older builds (`src/squadron/metrology/recipe_review_models.py:51`). The design says records "are read by the same installed version that writes them" without showing it. Confirm the store is per install, or state the downgrade behavior.

Reviewer: haiku-xhigh, run 1

### [NOTE] `not_gating` already names two other things

`RecipeReviewInfo.not_gating` is an int (`src/squadron/review/models.py:204`). `ReviewerOutcome.not_gating` is a tuple. The benchmark report JSON has `not_gating: list[str]` (`src/squadron/benchmark/recall/report_json.py:62`). The new `to_dict()` key would be a list of objects. `review/models.py:362` also says recipe info is "not in to_dict()", which will need changing. Pick names that say which is which.

Reviewer: haiku-xhigh, run 1

### [NOTE] The real-work derivation needs the reviewer run, not only the reviewer

`real_work.py:90` matches comb stages by `s.reviewer` alone. Verify stages of a repeated reviewer share the reviewer name and differ by `repeat`. Only combs are refused with `repeat`, so `repeat` with `verifiers` would mix runs in the disputed count. Key by (reviewer, repeat), or refuse the combination.

Reviewer: haiku-xhigh, run 1

### [NOTE] The plan's 955 ordering is the reverse of this design's dependency

The plan says 955 is "worth doing first" because 953 and 954 are judged on its record (`900-slices.maintenance-and-refactoring.md:524`). This design says 955 reads 953's disputed findings (line 276). Either order works, but the design should say which it assumes.

Reviewer: haiku-xhigh, run 1

### [NOTE] The sandbox rebuild command is not given

`setup.py` takes its work directory as its first argument (`project-documents/user/reference/review-recall-results/20261122-martian/setup.py:8`), and the design gives no command. `cases.json` stores absolute sandbox paths, so a rebuild in another location needs the file regenerated. Give the exact command.

Reviewer: haiku-xhigh, run 1

### [NOTE] Repeat combined with verifiers is not specified

`RequiredStage` carries `repeat`, so the shape allows `verifiers` on a repeated reviewer. Combs refuse `repeat` (`src/squadron/recipes/recipe.py:176-178`). `chain_counts` matches comb stages by reviewer name only (`src/squadron/benchmark/recall/real_work.py:90`), so verify decisions from two runs would pool. Refuse `verifiers` with `repeat`, as combs are refused, and add the case to Test Cases.

Reviewer: haiku-xhigh, run 2

### [NOTE] Dependencies differ from the plan entry

The design lists 434, 435 and 437. The plan entry (line 520) lists [434, 437]. The design is right to include 435, since D2 uses its dedupe groups. Update the plan entry.

Reviewer: haiku-xhigh, run 2

### [NOTE] `fable-high` is not a registered alias

Value's fourth row and the rejected option at line 194 use `fable-high`. `src/squadron/data/models.toml` has `fable` and `fable-medium` but no `fable-high`, and nothing in `src/` mentions it. The row is a stored vote, not a runnable alias. Say so, so a rerun does not look for it.

Reviewer: haiku-xhigh, run 2

### [NOTE] A failed verify stage's table cell reads "N not combed"

A failed verify stage passes its findings through with `not_combed` set (`src/squadron/recipes/recipe_runner.py:235-244`). `recipe_merge._counts` shows that as "N not combed" before it reaches any tally (`recipe_merge.py:142-143`). The verify branch of `_counts` should show the failure, as walkthrough step 4 implies.

Reviewer: haiku-xhigh, run 2

### [NOTE] A verify stage killed or cancelled mid-run is not named

The verify stage adds no stored state beyond the existing `recipe_review` record. The cancellation path writes that record directly (`src/squadron/recipes/recipe_record.py:1-6`), and `RecipeRecordFacts.aborted` exists (`recipe_record.py:99`). The design should say so in one line, since a killed verify stage is a sequence it creates.

Reviewer: haiku-xhigh, run 2

### [NOTE] D5 lists a change the code already makes

`RecipeProgress.complete` already counts only REVIEW and COMB stages (`src/squadron/recipes/recipe_outcome.py:98-105`), so verify stages are ignored without any change. The sentence is correct, but the change it implies is not needed.

Reviewer: haiku-xhigh, run 2

### Run Digest

- Response length: 32801 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 155
- Tokens — prompt / cached / cache write / completion / reasoning: 8956010 / 8413202 / 542688 / 313816 / not computed
- Duration: 1371.2 s
- Cost: $1.46
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
