---
docType: review
layer: project
reviewType: slice
slice: repeated-reviewers-and-finding-dedupe
targetKind: slice
rulesSource: project
conventionsSource: none
projectRules: []
project: squadron
verdict: CONCERNS
verdictSource: stated
sourceDocument: project-documents/user/slices/435-slice.repeated-reviewers-and-finding-dedupe.md
aiModel: claude-haiku-5-5
aiProfile: sdk
status: complete
dateCreated: 20261129
dateUpdated: 20261129
reviewedSha: 6df7926c3e07078caf71a76b22f2a99aae737427
reviewedBlob: a802450e615aa799a75056ae4a5bc3f954160825
reviewedBlobCurrent: true
toolsGiven: [read_file, list_files, grep]
toolCallsMade: 92
injected:
  - key: input
    path: "project-documents/user/slices/435-slice.repeated-reviewers-and-finding-dedupe.md"
    chars: 22685
    sha256: d78e30fb3b9a3a82879ca252c430112ccb93a898b7a5b9c7eb76c1a58ea98b7d
    whole: true
  - key: against
    path: "project-documents/user/architecture/420-arch.model-benchmark.md"
    chars: 34667
    sha256: 7a5fff5053852426a015deb192cfe58219fe04fe653a7bf4ef5ac325b317d3d1
    whole: true
filesRead:
  - "src/squadron/recipes/recipe.py"
  - "src/squadron/recipes/recipe_runner.py"
  - "src/squadron/recipes/recipe_outcome.py"
  - "src/squadron/recipes/recipe_merge.py"
  - "src/squadron/recipes/recipe_record.py"
  - "src/squadron/recipes/stage_config.py"
  - "src/squadron/recipes/model_ref.py"
  - "src/squadron/pipeline/classification.py"
  - "src/squadron/recipes/reviewer_options.py"
  - "src/squadron/metrology/recall_run_models.py"
  - "src/squadron/recipes/comb_call.py"
  - "src/squadron/metrology/recipe_review_models.py"
  - "src/squadron/benchmark/recall/real_work.py"
  - "src/squadron/recipes/kept_findings.py"
  - "src/squadron/recipes/recipe_review.py"
  - "src/squadron/pipeline/actions/review_recipe.py"
  - "src/squadron/pipeline/review_revise.py"
  - "src/squadron/data/pipelines/P4.yaml"
  - "src/squadron/data/pipelines/P456.yaml"
  - "src/squadron/data/models.toml"
  - "src/squadron/data/recipes/haiku-line-pass.yaml"
  - "src/squadron/pipeline/actions/tool_support.py"
  - "src/squadron/review/parsers.py"
  - "src/squadron/config/keys.py"
  - "src/squadron/review/templates/__init__.py"
  - "src/squadron/pipeline/executor.py"
  - "src/squadron/pipeline/prompt_renderer.py"
  - "src/squadron/cli/commands/review.py"
  - "project-documents/user/reference/review-recall-results/20261129-dedupe/README.md"
  - "project-documents/user/reference/review-recall-results/20261129-dedupe/dedupe_spike.py"
  - "project-documents/user/reference/review-recall-results/RESULTS.md"
  - "project-documents/user/architecture/420-slices.model-benchmark.md"
  - "tests/review/test_tool_exclusions.py"
  - "tests/review/test_templates.py"
  - "tests/providers/codex/test_agent.py"
  - "project-documents/user/slices/438-slice.pause-a-review-loop-on-a-parent-conflict.md"
  - "tests/pipeline/test_builtin_pipelines.py"
  - "tests/cli/test_review_revise.py"
  - "src/squadron/metrology/store.py"
searches:
  - "list_files src/squadron/recipes/**/*.py in ."
  - "list_files src/squadron/metrology/recall_run_models.py in ."
  - "list_files src/squadron/metrology/recipe_review_models.py in ."
  - "list_files src/squadron/benchmark/recall/**/*.py in ."
  - "list_files src/squadron/pipeline/classification.py in ."
  - "list_files data/recipes/*.yaml in ."
  - "list_files data/pipelines/P*.yaml in ."
  - "list_files **/recipes/*.yaml in ."
  - "list_files **/pipelines/P4*.yaml in ."
  - "grep StageKind\\b in /Users/manta/source/repos/manta/squadron"
  - "grep RecipeReviewCall\\(|run_recipe\\(|plan_recipe\\(|RecipeProgress\\( in /Users/manta/source/repos/manta/squadron"
  - "grep required_stages|planned_stages|RequiredStage\\b in /Users/manta/source/repos/manta/squadron"
  - "grep max_cost_usd in /Users/manta/source/repos/manta/squadron/src"
  - "grep def tool_isolation_failure|class DispatchRoute|def verdict_from_findings|SCORED_SEVERITIES\\s*=|REVIEW_RECIPE_STAGE_SLOW_KEY\\s*=|def run_review_with_profile|recipe_review_request\\(|pipeline_cap|timeout in /Users/manta/source/repos/manta/squadron/src"
  - "grep ^\\[haiku-xhigh\\]|^\\[haiku\\]|^haiku|haiku-xhigh|\"haiku\" in /Users/manta/source/repos/manta/squadron/src/squadron/data"
  - "list_files docs/PIPELINES.md in /Users/manta/source/repos/manta/squadron"
  - "list_files CHANGELOG.md in /Users/manta/source/repos/manta/squadron"
  - "grep def tool_isolation_failure|class DispatchRoute|def verdict_from_findings|^SCORED_SEVERITIES|def _no_tools|REVIEW_RECIPE_STAGE_SLOW_KEY = in /Users/manta/source/repos/manta/squadron/src"
  - "list_files src/squadron/data/templates/*.yaml in ."
  - "grep class BuiltinReviewTemplate|def list_templates|def load_all_templates|\"comb\"|'comb'|COMB in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep read_cost_cap|cost_cap|check_cap|over_cap|cap_exceeded|def _check_cost in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline"
  - "grep async def run_review_with_profile|def run_review_with_profile in /Users/manta/source/repos/manta/squadron/src/squadron/review"
  - "grep ^output:|^name:|^description: in /Users/manta/source/repos/manta/squadron/src/squadron/data/templates/comb.yaml"
  - "grep budget|remaining_budget in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/actions/review.py"
  - "grep COLUMNS|Raw findings/review|Not gating/review|list\\(StageKind|StageKind\\)|== \\(StageKind|StageKind\\.REVIEW, StageKind|\"review haiku|label == |\\.label\\b in /Users/manta/source/repos/manta/squadron/tests"
  - "grep def test_.*(complete|incomplete)|outcome\\.complete|progress\\.complete|\\.complete is|\\.complete == in /Users/manta/source/repos/manta/squadron/tests/recipes"
  - "grep Dedupe|refus|refuse in /Users/manta/source/repos/manta/squadron/src/squadron/benchmark/recall/refusal.py"
  - "grep load_recipe\\(|\\.reviewers\\b|\\.combs\\b|find_recipe\\(|known_recipe_names|resolve_review_model_ref|classify_review_model\\(|recipe_hash\\( in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "list_files project-documents/user/reference/review-recall-results/20261129-dedupe/** in ."
  - "list_files project-documents/user/reference/review-recall-results/*/RESULTS.md in ."
  - "grep ^## |^### |68 of 78|67|\\$0\\.66|\\$0\\.78|0\\.33|31% in /Users/manta/source/repos/manta/squadron/project-documents/user/reference/review-recall-results"
  - "grep StageKind|assert_never in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep Not in this slice|dedupe|Dedupe|vote filter|435 in /Users/manta/source/repos/manta/squadron/project-documents/user"
  - "list_files project-documents/user/**/420-slices*.md in ."
  - "grep timeout in /Users/manta/source/repos/manta/squadron/src/squadron/providers"
  - "grep \"--validate\"|\"--strict\"|\"--real-work\"|real_work|\"--model\" in /Users/manta/source/repos/manta/squadron/src/squadron/cli"
  - "grep ^#+ .*[Rr]ecipe|repeat|dedupe in /Users/manta/source/repos/manta/squadron/docs/PIPELINES.md"
  - "grep review:|review-model|first-review in /Users/manta/source/repos/manta/squadron/src/squadron/data/pipelines"
  - "grep phase:|template: (slice|tasks)|^name:|^description: in /Users/manta/source/repos/manta/squadron/src/squadron/data/pipelines"
  - "grep StrictInt|strict=True|conint\\(|Strict in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep honors_empty_tools|can_read_files in /Users/manta/source/repos/manta/squadron/src/squadron/providers"
  - "list_files **/site-packages/pydantic/version.py in /Users/manta/source/repos/manta/squadron"
  - "grep model_json_schema|model_fields|list_templates\\(\\)|load_all_templates\\(\\)|\"comb\"\\]|== \\{\"slice\", \"tasks\"|BuiltinReviewTemplate\\) in /Users/manta/source/repos/manta/squadron/tests"
  - "grep for .* in list_templates\\(\\)|len\\(list_templates|template_names|\\{t\\.name for t in|sorted\\(.*templates in /Users/manta/source/repos/manta/squadron/tests"
  - "grep setting_sources|tool_exclude_patterns|Deliberately NO|^output:|^allowed_tools|^model: in /Users/manta/source/repos/manta/squadron/src/squadron/data/templates/comb.yaml"
  - "list_files project-documents/user/slices/438-*.md in ."
  - "grep ^\\d+\\. \\[[ x]\\] \\*\\*\\((430|434|438)\\) in /Users/manta/source/repos/manta/squadron/project-documents/user/architecture/420-slices.model-benchmark.md"
  - "grep \\[x\\] \\*\\*\\((430|434)\\) in /Users/manta/source/repos/manta/squadron/project-documents/user/architecture/420-slices.model-benchmark.md"
  - "grep review-model|first-review|\"P4\"|P45|P456|P56 in /Users/manta/source/repos/manta/squadron/tests"
  - "grep ValidationError|def read_record|def iter_records|def query|except .*Error in /Users/manta/source/repos/manta/squadron/src/squadron/metrology/store.py"
sectionsInDocument: 37
sectionsCovered: 37
effort: xhigh
turns: 93
promptTokens: 6758711
cachedTokens: 6485938
cacheWriteTokens: 272699
completionTokens: 161418
durationSeconds: 712.5
costUsd: 0.883516
costBasis: provider
squadronVersion: 0.24.38
findings:
  - id: F001
    severity: concern
    category: reporting
    summary: "Real-work columns change meaning for repeat recipes; only two columns are specified"
    location: "project-documents/user/slices/435-slice.repeated-reviewers-and-finding-dedupe.md:182"
  - id: F002
    severity: concern
    category: error-handling
    summary: "A failed repeat leaves the dedupe input undefined"
    location: "project-documents/user/slices/435-slice.repeated-reviewers-and-finding-dedupe.md:170"
  - id: F003
    severity: concern
    category: scope
    summary: "Two-reviewer dedupe is allowed in D3 but must be measured before it ships in D5"
    location: "project-documents/user/slices/435-slice.repeated-reviewers-and-finding-dedupe.md:148"
  - id: F004
    severity: concern
    category: architecture
    summary: "\"Each defect stated once\" is not what the design delivers"
    location: "project-documents/user/slices/435-slice.repeated-reviewers-and-finding-dedupe.md:25"
  - id: F005
    severity: concern
    category: under-specification
    summary: "The dedupe prompt's identity does not cover the instruction text the design says is measured"
    location: "project-documents/user/slices/435-slice.repeated-reviewers-and-finding-dedupe.md:122"
  - id: F006
    severity: concern
    category: error-handling
    summary: "\"No tools\" is recorded for the dedupe stage without the isolation check the design relies on"
    location: "project-documents/user/slices/435-slice.repeated-reviewers-and-finding-dedupe.md:122"
  - id: F007
    severity: concern
    category: integration
    summary: "The dedupe call has no injection point, and the callers that construct it are not in the design"
    location: "project-documents/user/slices/435-slice.repeated-reviewers-and-finding-dedupe.md:72"
  - id: F008
    severity: concern
    category: architecture
    summary: "The component table omits files the design's changes touch"
    location: "project-documents/user/slices/435-slice.repeated-reviewers-and-finding-dedupe.md:68"
  - id: F009
    severity: concern
    category: testing
    summary: "The dedupe template breaks two existing invariant tests the design does not mention"
    location: "tests/review/test_tool_exclusions.py:60-69"
  - id: F010
    severity: concern
    category: config
    summary: "The dedupe timeout has no config key, no default, and no failure mapping"
    location: "project-documents/user/slices/435-slice.repeated-reviewers-and-finding-dedupe.md:168"
  - id: F011
    severity: concern
    category: scope
    summary: "`sq review <doc> --max` and the phase-2 architecture pipeline are not covered by D11, and the design does not say so"
    location: "project-documents/user/slices/435-slice.repeated-reviewers-and-finding-dedupe.md:204"
  - id: F012
    severity: concern
    category: testing
    summary: "An existing test encodes the policy that D11 reverses"
    location: "tests/pipeline/test_builtin_pipelines.py:97-105"
  - id: F013
    severity: concern
    category: under-specification
    summary: "`repeat` as a \"strict integer\" needs a named type"
    location: "project-documents/user/slices/435-slice.repeated-reviewers-and-finding-dedupe.md:102"
  - id: F014
    severity: concern
    category: architecture
    summary: "The plan's precondition for this slice is not carried into the design"
    location: "project-documents/user/slices/435-slice.repeated-reviewers-and-finding-dedupe.md:308"
  - id: F015
    severity: concern
    category: proportionality
    summary: "Scope is heavier than the plan's 2/5 effort; restated numbers and a config knob can go"
    location: "project-documents/user/slices/435-slice.repeated-reviewers-and-finding-dedupe.md:131"
  - id: F016
    severity: concern
    category: correctness
    summary: "The grouping rules differ from the measured script, so the parity requirement cannot hold as written"
    location: "project-documents/user/slices/435-slice.repeated-reviewers-and-finding-dedupe.md:226"
  - id: F017
    severity: concern
    category: correctness
    summary: "`complete` is defined two ways, and the literal reading gives the wrong answer"
    location: "project-documents/user/slices/435-slice.repeated-reviewers-and-finding-dedupe.md:166"
  - id: F018
    severity: note
    category: state
    summary: "A kill during the repeats leaves no partial state, but \"stored raw output\" is misleading"
    location: "project-documents/user/slices/435-slice.repeated-reviewers-and-finding-dedupe.md:88"
  - id: F019
    severity: note
    category: state
    summary: "Older builds will skip records that contain a `dedupe` stage, with only a warning"
    location: "project-documents/user/slices/435-slice.repeated-reviewers-and-finding-dedupe.md:95"
  - id: F020
    severity: note
    category: under-specification
    summary: "Code traps the design should name"
    location: "project-documents/user/slices/435-slice.repeated-reviewers-and-finding-dedupe.md:73"
  - id: F021
    severity: note
    category: evidence
    summary: "D10 cites §23 but not §22's counter-finding"
    location: "project-documents/user/slices/435-slice.repeated-reviewers-and-finding-dedupe.md:199"
  - id: F022
    severity: note
    category: architecture
    summary: "The benchmark-side changes are not in the 20261129 amendment's list"
    location: "project-documents/user/slices/435-slice.repeated-reviewers-and-finding-dedupe.md:80"
  - id: F023
    severity: note
    category: reporting
    summary: "The merged finding does not name the run that produced it"
    location: "project-documents/user/slices/435-slice.repeated-reviewers-and-finding-dedupe.md:153"
  - id: F024
    severity: pass
    category: correctness
    summary: "D8: a merge does not change the verdict"
    location: "project-documents/user/slices/435-slice.repeated-reviewers-and-finding-dedupe.md:172"
  - id: F025
    severity: pass
    category: correctness
    summary: "D2: repeat is outside `config_key` and `entry_key`"
    location: "project-documents/user/slices/435-slice.repeated-reviewers-and-finding-dedupe.md:111"
  - id: F026
    severity: pass
    category: correctness
    summary: "D9: `recipe_hash` for existing recipes is unchanged"
    location: "project-documents/user/slices/435-slice.repeated-reviewers-and-finding-dedupe.md:184"
  - id: F027
    severity: pass
    category: cost
    summary: "D11: the cost statement matches the executor"
    location: "project-documents/user/slices/435-slice.repeated-reviewers-and-finding-dedupe.md:208"
  - id: F028
    severity: pass
    category: evidence
    summary: "The measured figures match the stored data"
    location: "project-documents/user/slices/435-slice.repeated-reviewers-and-finding-dedupe.md:17"
  - id: F029
    severity: pass
    category: architecture
    summary: "Dependency direction and the code boundary"
    location: "project-documents/user/slices/435-slice.repeated-reviewers-and-finding-dedupe.md:72"
  - id: F030
    severity: pass
    category: scope
    summary: "The five pipelines and their review steps"
    location: "project-documents/user/slices/435-slice.repeated-reviewers-and-finding-dedupe.md:83"
  - id: F031
    severity: pass
    category: scope
    summary: "Plan scope, the 438 dependency, and the walkthrough commands"
    location: "project-documents/user/slices/435-slice.repeated-reviewers-and-finding-dedupe.md:43"
---

# Review: slice — slice 435

**Verdict:** CONCERNS
**Model:** claude-haiku-5-5

## Findings

### [CONCERN] Real-work columns change meaning for repeat recipes; only two columns are specified

`chain_counts` sums every OK review stage in a record (src/squadron/benchmark/recall/real_work.py:78-93). The existing "Raw findings/review", "Not gating/review", "Kept/review", "Dropped/review" and "Undecided/review" columns divide those sums by record count (real_work.py:155-159). With `repeat: 2` each record has two review stages, so those columns report both runs together. "Kept/review" would read about 35, the D4 "before" figure, while "Merged/review" reads about 11.5. The design adds two columns and says nothing about the existing five. The walkthrough at line 294 ("raw findings a review") cannot be checked until it says whether each column counts per run, before merge, or after merge.

### [CONCERN] A failed repeat leaves the dedupe input undefined

D3 (line 116) runs dedupe "after both outputs." D7 (line 170) says one failed repeat leaves the review built from the other run. Nothing says whether the dedupe stage runs when only one output exists. `run_recipe` (src/squadron/recipes/recipe_runner.py:139-145) has no notion of a missing output. The "fewer than two findings" rule at line 124 counts findings, not outputs. If it runs, it merges findings within one run, which the measured check never did (README line 38: no group held one run's findings only). The design should say the stage is skipped with a recorded reason, or say why it runs.

### [CONCERN] Two-reviewer dedupe is allowed in D3 but must be measured before it ships in D5

D3 (line 116) allows dedupe across two different reviewers. D4 (line 139) says that case is not measured. D5 (line 148) says it "is measured with the stored script before it ships." As written, the code ships it and no functional requirement or test covers it. The design should either measure it (RESULTS §22 has other reviewers' data) or refuse it until measured. Refusing it outright would drop scope the plan assigns here (the 437 entry, plan line 214). Separately, the D6 line format (line 156) gives a non-repeated reviewer `run <n>` with n = 1 (line 111), so a cross-reviewer merge reads "haiku run 1" and says nothing about which run.

### [CONCERN] "Each defect stated once" is not what the design delivers

The Value section (line 25) promises "one list with each defect stated once." Line 44 excludes NOTE and PASS findings from dedupe, so a NOTE both runs raised appears twice. The plan entry says "a duplicate reaches the review once" (420-slices plan, line 190). Either NOTE and PASS are merged (not measured; D4 covers CONCERN and FAIL only) or the Value narrows to CONCERN and FAIL. The second is the honest choice, and the plan's criterion should be recorded as changed.

### [CONCERN] The dedupe prompt's identity does not cover the instruction text the design says is measured

Line 72 says `recipes/dedupe.py` "Builds the grouping prompt." Line 122 says the built-in template's "hash is its prompt identity." Where the instruction text lives decides whether that holds. If it is in Python, the template hash does not change when it does, and a stored result cannot say which prompt produced it. The architecture requires prompt identity (arch line 71). Line 146 describes the measured prompt only partly. The script's prompt also has "Findings about the same section ... leave them apart" and the JSON shape (dedupe_spike.py:32-40), collapses whitespace in descriptions (line 71), and uses a system prompt (lines 25-28). The measured calls went through `sq _dispatch-run --system-prompt` (lines 87-98), not a review template. The design should put the full text in the YAML template so its hash covers it, and name the system prompt.

### [CONCERN] "No tools" is recorded for the dedupe stage without the isolation check the design relies on

Line 122 records the dedupe stage with a literal `tool_use: false`, and line 89 says the call "has no tools." The only check in the code is `recipe_isolation_failure` (src/squadron/pipeline/actions/review_recipe.py:45-65), which covers `tools: false` reviewers and is called from `sq review` (src/squadron/cli/commands/review.py:781) and the pipeline action. Nothing checks the dedupe alias. `tool_isolation_error` refuses a no-tools step on a provider that reads files without honoring an empty tool list (src/squadron/pipeline/actions/tool_support.py:54-74; Codex is one, per lines 58-59 and src/squadron/providers/codex/provider.py:25). `haiku` is fine: the SDK sets `honors_empty_tools` (src/squadron/providers/sdk/provider.py:68), and haiku-line-pass already runs haiku tool-less (src/squadron/data/recipes/haiku-line-pass.yaml:4-5). But `dedupe: sol` would run with tools and be recorded as `tool_use: false`. The design should apply the same check to the dedupe alias, add the refusal to D7's failure list, and derive the recorded `tool_use` from the alias as `stage_config` does (src/squadron/recipes/stage_config.py:74).

### [CONCERN] The dedupe call has no injection point, and the callers that construct it are not in the design

Line 72 says `recipes/dedupe.py` has "No provider code," so the grouping call must be injected. The runner gets its calls through `RecipeReviewCall` (src/squadron/recipes/recipe_runner.py:58-68: template, inputs, options, review_call, comb_call). That object is built once, in `recipe_review_request` (src/squadron/recipes/recipe_review.py:80-86), which the CLI and the pipeline action both use. The design lists neither `RecipeReviewCall` nor `recipe_review.py` in its table (lines 68-83). A new required field on `RecipeReviewCall` breaks three test sites that build it directly (tests/recipes/support.py:208, tests/recipes/test_recipe_review.py:71, tests/recipes/test_recipe_runner.py:66). The design should name the field and give it a default.

### [CONCERN] The component table omits files the design's changes touch

The table (lines 68–83) leaves out:
- `RecipeStageResult` (src/squadron/recipes/recipe_outcome.py:29-54), which carries each stage from the runner to the record and needs the repeat number and groups.
- `_record_stage` (src/squadron/recipes/recipe_record.py:130-145), which copies those fields into `RecipeStage`.
- The new built-in template `data/templates/dedupe.yaml` (line 122).
- The new timeout key in `src/squadron/config/keys.py` (line 168).
- `RecipeStageResult.label` (recipe_outcome.py:62-65), which needs the "2 of 2" suffix from line 111.
- `src/squadron/pipeline/review_revise.py`, if the `sq review --max` path is in scope (see its finding).

A table is the contract the implementer follows, so these should be listed.

### [CONCERN] The dedupe template breaks two existing invariant tests the design does not mention

Adding `data/templates/dedupe.yaml` fails existing tests as written. `test_every_builtin_template_is_classified` requires every on-disk template to be in `EXCLUDING_TEMPLATES` or `NON_EXCLUDING_TEMPLATES` (lines 34-42), so the new file needs an entry with a reason. `test_each_omission_carries_its_reason_in_the_yaml` (lines 88-92) then requires the phrase "Deliberately NO tool_exclude_patterns" in the file, as src/squadron/data/templates/comb.yaml:5 has it. `test_no_builtin_template_loads_claude_settings` (tests/review/test_templates.py:589-591) requires `setting_sources: []`, which comb.yaml:48 sets. The design should also say which `output` the template uses. comb.yaml uses `output: decisions` (line 47), which skips review recovery, and a dedupe reply is not a review.

### [CONCERN] The dedupe timeout has no config key, no default, and no failure mapping

Line 168 says the dedupe call "has a timeout, read from config." It names no key and no default. The existing key `review.recipe_stage_slow_s` (src/squadron/config/keys.py:25-27) only warns and does not stop a call, so it is not a timeout. Nothing under src/squadron/providers/sdk sets a call timeout. The repo's precedent for a timeout is `benchmark.review_timeout_s`, where "unset is `None`, never a made-up number" (src/squadron/benchmark/grading_config.py:27-28). The design should name the key and default, or make the timeout a named constant. It should also say which exception the timeout raises, so D7 maps it to a failed stage and not a propagating error. The asymmetry with repeats, which are never stopped (line 170), should be stated as a decision.

### [CONCERN] `sq review <doc> --max` and the phase-2 architecture pipeline are not covered by D11, and the design does not say so

D11 (line 204) makes the recipe the default for "a document's first review" and names the design and tasks steps. `sq review slice N --max` builds its first review from the revise loop's review config (src/squadron/pipeline/review_revise.py:46 and 81-105), which uses `{review-model}`, so it stays on haiku-xhigh. The architecture amendment (arch line 60) lists the five pipelines, so `--max` is not required by it. D11's own rationale, that the first review is where a missed flaw costs a round, applies to `--max` too. P2, the architecture phase pipeline, also has a first review (src/squadron/data/pipelines/P2.yaml:15-17) and is not mentioned. The design should say which of these are in and out, and why.

### [CONCERN] An existing test encodes the policy that D11 reverses

`test_document_and_code_reviews_use_separate_params` (P56, P456) asserts that every non-code review uses `{review-model}` (lines 102-105). Its comment says "the recipe default reaches the code reviews and no document review" (line 99, #390). D11 changes the design and tasks steps of both pipelines to `{first-review-model}` (P456.yaml:24 and 42; P56.yaml:23), so `document_models` gains a second value and the assertion fails. The design should list this test as changing, and say the change is the policy D11 states.

### [CONCERN] `repeat` as a "strict integer" needs a named type

Line 102 says `repeat` is "a strict integer: `true` and `"2"` are refused." The field would be a plain `int` on `ReviewerOptions` (src/squadron/recipes/recipe.py:49-62), a pydantic v2 model. As I understand pydantic v2's lax mode, a plain `int` coerces `True` and the string `"2"`. I did not run this. The repo has no strict-int precedent: `src` has no `StrictInt` or `strict=True` field. The design should name `StrictInt` (or `Field(strict=True)`) and keep the refusal tests for `true` and `"2"` (line 257).

### [CONCERN] The plan's precondition for this slice is not carried into the design

The plan entry (420-slices plan, line 187) records the precondition "the share of document-review findings that are real," marked met on 20261129, with a caveat: the labels cover FAIL findings only, and "the real share of CONCERN findings is still not measured." Plan line 303 says the design "waits on the measured share of document findings that are real." The design's Overview and Value (lines 17, 25) and its Technical Risks (lines 308-311) do not mention the caveat. D11 makes the recipe the default for every design and task first review. The added findings it produces (23.5 against 17.6, line 311) are the population the caveat is about. The risk section should state the unmeasured CONCERN share and say what it gates.

### [CONCERN] Scope is heavier than the plan's 2/5 effort; restated numbers and a config knob can go

The plan rates 435 at Relative Effort 2/5 (plan line 197). The design has eleven decisions, a 17-row component table, three record and schema changes, two refusal sites, five pipeline files, a new template, a new recipe, two report columns, and docs. Most of that is required by the plan and the amendment, so none of it is out of scope. These parts can go without losing a requirement:
- The D4 table (lines 131-135) and the Overview figures (lines 17-19) restate `20261129-dedupe/README.md` (lines 30-36). Keep one sentence and the link.
- Implementation Notes (lines 321-322) repeat D5 and Technical Requirements line 270.
- Verification Walkthrough step 4 (line 304) restates Functional Requirements (lines 259 and 261).
- The D10 and D4 "Rejected" paragraphs can each be one line.
- The configurable dedupe timeout (line 168) can be a named constant in `dedupe.py`, unless the operator needs to change it.

### [CONCERN] The grouping rules differ from the measured script, so the parity requirement cannot hold as written

Line 226 says the reply is parsed "leniently (JSON anywhere in the reply, any whitespace)." The script takes the span from the first `{` to the last `}` and runs `json.loads` on it (dedupe_spike.py:109). D7 (line 166) makes "a finding named in two groups" a stage failure. The script does not fail that case: `group_of` is a dict comprehension, so the last group silently wins (dedupe_spike.py:117), and the "after" count still subtracts both groups (line 132). The parity requirement at line 270 ("the same groups and the same count after merging as the check's script") therefore fails on any stored reply with that case, and the design does not say whether any exists. Also undefined: a group with one label, a group with two labels from one output (the script counts that as a merge), and a label repeated within a group. The prompt builder's whitespace collapse (script line 71) and `location` rendering (line 76) must match too.

### [CONCERN] `complete` is defined two ways, and the literal reading gives the wrong answer

Line 166 says `complete` is "computed over review and comb stages only." Line 170 says a reviewer is complete when one of its repeats succeeded. Read literally, a review with one failed repeat has a failed review stage, so `complete` is false, which line 170 rules out. The code computes `complete` as `all(stage.outcome is OK)` over every stage (src/squadron/recipes/recipe_outcome.py:74-76), and `run_recipe` returns that value (src/squadron/recipes/recipe_runner.py:143). The design should state the rule as a per-reviewer predicate and say where it is evaluated.

### [NOTE] A kill during the repeats leaves no partial state, but "stored raw output" is misleading

Line 88 says each repeat has "its own stored raw output." Raw outputs are written only by the record sink at the end (src/squadron/recipes/recipe_review.py:211-215; the abort paths at 205-209; src/squadron/recipes/recipe_record.py:49-63). A process killed during repeat 2 leaves no record, no raw output and no review file, which is clean. Repeat 1's spend is stamped on the step's usage record only when the action returns, and the cap is checked after each action (src/squadron/pipeline/run_spend.py:4), so the cap cannot count it. That is true of any review today. The design should say so.

### [NOTE] Older builds will skip records that contain a `dedupe` stage, with only a warning

State Management says older records load unchanged. It does not say what an older build does with a record whose stage kind is `dedupe`. `iter_records` warns and skips corrupt records (src/squadron/metrology/store.py:491-493), so an older `sq benchmark recall report --real-work` would drop those reviews' counts, with a warning as the only trace. The design should say this, or bump the schema version.

### [NOTE] Code traps the design should name

- `planned_stages` sends every non-COMB stage to the review template hash and the reviewer's options (src/squadron/recipes/stage_config.py:108-118). A DEDUPE stage gets the review hash unless a third branch is added.
- `Recipe.__hash__` lists its fields by hand (src/squadron/recipes/recipe.py:92-103). It will not include `dedupe` unless added. Equality still holds, so this only causes hash collisions.
- `RequiredStage` gains a repeat field. Existing code and tests construct it with three positional arguments (tests/benchmark/recall/test_recipe.py:71), which works only if the field defaults to 1. Line 111 says 1 but not that it is the default.

### [NOTE] D10 cites §23 but not §22's counter-finding

RESULTS.md §22 (line 526) says "Different reviewers beat repeats of one": four cheap reviewers find 32 of 39 material flaws for $0.53, and haiku-xhigh three times finds 28. The rejection at line 199 uses only §23's 78-flaw sets. The decision can stand, but the design should cite §22 and say why it does not change D10. The Overview cites §22 for the repeat result (line 17) without that caveat.

### [NOTE] The benchmark-side changes are not in the 20261129 amendment's list

The amendment says 435's change "stays on the review path" and lists the review-path changes (arch line 60). The real-work columns and benchmark refusals (lines 80-81) are benchmark-side. They are reporting and refusal changes, not production behavior, so the cost and records rules (arch lines 43-44) still hold. The amendment should list them so the boundary is explicit.

### [NOTE] The merged finding does not name the run that produced it

`_marked` appends "Reviewer: <alias>" to each kept finding (src/squadron/recipes/recipe_merge.py:56-60), so both repeats read "Reviewer: haiku-xhigh" and the merged finding's own run is not named. Line 156 names only the other members. Naming the primary's run would make the merged finding read like the others.

### [PASS] D8: a merge does not change the verdict

`verdict_from_findings` is most-severe-wins (src/squadron/review/parsers.py:146-163). A merged finding keeps the group's maximum severity (line 153), and `merged_verdict` only adds the incomplete rule (src/squadron/recipes/recipe_merge.py:76-81). The severities that decide FAIL or CONCERNS are unchanged by a merge, so the claim holds.

### [PASS] D2: repeat is outside `config_key` and `entry_key`

`config_key` covers model, profile, template hash, tool_use, max_output_tokens and rules hash (src/squadron/metrology/recall_run_models.py:93-102). `entry_key` adds only the configured effort (lines 188-191). A repeat number enters neither, so stored keys and identity pins (tests/recipes/test_identity_pins.py) keep their values.

### [PASS] D9: `recipe_hash` for existing recipes is unchanged

`recipe_hash` builds its content from explicit keys and adds the reviewer-options block only when set (src/squadron/recipes/recipe_record.py:107-121). Adding `repeat` and `dedupe` under the same rule leaves existing hashes unchanged.

### [PASS] D11: the cost statement matches the executor

The cap is checked after each action, per src/squadron/pipeline/run_spend.py:4. The review action takes no remaining budget (no budget parameter in src/squadron/pipeline/actions/review.py). So "a review can pass the cap by up to one review's cost" is accurate, and with the recipe the review costs more.

### [PASS] The measured figures match the stored data

68 of 78 against 57–62, and $0.33 a review, match RESULTS.md §23 (lines 537 and 556). 46 of 56 same-flaw pairs, 0 of 81 different-flaw pairs, 35.0 falling to 23.5 findings, and 1,505 findings all match the dedupe README (lines 15 and 32–36). The 31% for line matching matches the recut README (line 24). The one-third claim in line 19 is 11.5 of 35.0.

### [PASS] Dependency direction and the code boundary

`dedupe.py` stays under `recipes/`. The design does not make `recipes/` import `benchmark/`, which is the code boundary of the 20261118 amendment (arch line 42). `pipeline/classification.py` already imports `recipes/` (src/squadron/pipeline/classification.py:40-46), which that boundary allows.

### [PASS] The five pipelines and their review steps

P4 (src/squadron/data/pipelines/P4.yaml:17, 29), P45 (P45.yaml:18, 36), P456 (P456.yaml:24, 42), P5 (P5.yaml:17) and P56 (P56.yaml:23) each have a design or tasks review step on `{review-model}`, which is what D11 changes. Their revise loops keep the same parameter. `slices-plan` and `tasks-plan` are unchanged, as line 206 says.

### [PASS] Plan scope, the 438 dependency, and the walkthrough commands

The vote filter and comparison report are cut (line 43; plan line 193). The 438 slice has `dependencies: [435]`, which matches line 244 and plan lines 232–233. The 437 entry's "not in this slice" (plan line 214) matches D3's two-reviewer scope. The walkthrough's commands exist: `sq run --validate --strict` (src/squadron/cli/commands/run.py:1194, 1227), `sq benchmark recall report --real-work` (src/squadron/cli/commands/benchmark_recall_report.py:67), and the "Recipe reviews" section of docs/PIPELINES.md (line 301).

### Run Digest

- Response length: 35761 chars
- Response is newline-free: no
- Tool calls made: 92
- Tool calls failed: 0
- Stop reason: end_turn
- Output budget: backend default
- System prompt: preset+append
- Settings sources: none
- Reasoning characters: 0
- Effort: xhigh
- Turns: 93
- Tokens — prompt / cached / cache write / completion / reasoning: 6758711 / 6485938 / 272699 / 161418 / not computed
- Duration: 712.5 s
- Cost: $0.88 (provider)
- `## Summary` located: yes
- `## Findings` located: yes
- Finding-shaped matches — whole response: 31
- Finding-shaped matches — inside fences: 0
- Finding-shaped matches — in findings section: 31
- Finding-shaped matches — surviving validation: 31

## Response (20261129)

Second review, verdict CONCERNS. Design edited in place. All 23 findings are answered; four are answered by cutting scope, so the design did not grow. Findings are numbered in the order above.

- **F001 (real-work columns for repeat recipes):** D9 now says the existing columns add both runs together and are counts before merging; walkthrough step 2 says what to expect.
- **F002 (failed repeat and the dedupe input):** D3 and D7: with one run only, the dedupe stage makes no call and is recorded OK.
- **F003 (two-reviewer dedupe allowed but unmeasured):** cut. D3 accepts `dedupe` only on one reviewer run twice. The 437 plan entry's pointer to this slice is corrected in the plan.
- **F004 ("each defect stated once"):** Value narrowed to CONCERN and FAIL; Excluded says a NOTE both runs raised appears twice.
- **F005 (prompt identity):** D5: the measured system text and instructions move whole into `dedupe.yaml`, so the template hash covers them; `dedupe.py` only renders the findings.
- **F006 (no-tools not checked for the dedupe alias):** D3: the alias goes through the isolation check a `tools: false` reviewer does, and its `tool_use` is recorded the same way.
- **F007 (no injection point):** the component table names an optional `dedupe_call` on `RecipeReviewCall`, built in `recipe_review_request`.
- **F008 (component table omissions):** added: `RecipeStageResult` and its label, `_record_stage`, `dedupe.yaml`, `recipe_review.py`. No config key is added (F010) and `review_revise.py` is out (F011).
- **F009 (template invariant tests):** D5 says the template follows `comb.yaml` where those tests require it, and names the four points.
- **F010 (dedupe timeout):** cut. D7: no recipe stage has a timeout today and this slice adds none; a long call logs the existing `review.recipe_stage_slow_s` WARNING. This reverses the first response's F004 answer.
- **F011 (`--max` and P2):** D11 lists both as unchanged, with the reason.
- **F012 (test that encodes the old policy):** Technical Requirements names `test_document_and_code_reviews_use_separate_params` as changing with D11.
- **F013 (strict integer):** D1 names `StrictInt`.
- **F014 (the plan's precondition caveat):** the risk section states that the CONCERN share is unmeasured and that nothing in the slice waits on it.
- **F015 (weight):** the D4 table is now two sentences and the link, the Rejected paragraphs are one line each, and Implementation Notes and walkthrough step 4 are removed. The timeout is gone.
- **F016 (grouping rules against the script):** API Contracts gives the script's parse rule and the rules for a valid group; D7 lists the failures. All 43 stored replies were checked on 20261129: none has a label in two groups, a one-label group, a repeated label, or a group from one run only, so the parity requirement holds on every one. It now also covers the prompt text.
- **F017 (`complete` defined two ways):** D7 states one rule and says `RecipeProgress.complete` computes it.
- **F018 (raw output and a kill mid-review):** State Management says the record and raw outputs are written when the review finishes.
- **F019 (older builds and `dedupe` records):** State Management says an older build skips such a record with a warning; accepted, no schema bump.
- **F020 (code traps):** the component table names the `planned_stages` branch, `Recipe.__hash__`, and the `RequiredStage` default of 1.
- **F021 (section 22):** D10 cites it and says why the decision stands.
- **F022 (benchmark-side changes not in the amendment):** the architecture's Amendment (20261129) now lists them.
- **F023 (the merged finding's own run):** D6: a repeated reviewer's "Reviewer:" line names the run.
