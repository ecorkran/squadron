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
verdict: FAIL
verdictSource: stated
sourceDocument: project-documents/user/slices/435-slice.repeated-reviewers-and-finding-dedupe.md
aiModel: claude-haiku-5-5
aiProfile: sdk
status: complete
dateCreated: 20261129
dateUpdated: 20261129
reviewedSha: f38b27f14ec5b959262ecd658fc25c6b8b412d13
reviewedBlob: fb8b9d4140ffc17c3378e1e4418625ba331e609f
reviewedBlobCurrent: true
toolsGiven: [read_file, list_files, grep]
toolCallsMade: 72
injected:
  - key: input
    path: "project-documents/user/slices/435-slice.repeated-reviewers-and-finding-dedupe.md"
    chars: 17799
    sha256: 3b3ce947afdfbf84d6be8bf7275160b6674864614cdb9e08ab3ac9f6a5037fdd
    whole: true
  - key: against
    path: "project-documents/user/architecture/420-arch.model-benchmark.md"
    chars: 31474
    sha256: 14438c0ae92b1d7b02c021335251b804b3674dbcd002028fddb62ca56d9b3f52
    whole: true
filesRead:
  - "src/squadron/recipes/recipe.py"
  - "src/squadron/recipes/recipe_record.py"
  - "src/squadron/recipes/reviewer_options.py"
  - "src/squadron/recipes/recipe_runner.py"
  - "src/squadron/metrology/recall_run_models.py"
  - "src/squadron/metrology/recipe_review_models.py"
  - "src/squadron/recipes/recipe_outcome.py"
  - "src/squadron/recipes/recipe_merge.py"
  - "src/squadron/recipes/stage_config.py"
  - "src/squadron/recipes/model_ref.py"
  - "src/squadron/review/parsers.py"
  - "src/squadron/review/models.py"
  - "src/squadron/benchmark/recall/real_work.py"
  - "src/squadron/data/pipelines/P4.yaml"
  - "src/squadron/recipes/comb_call.py"
  - "src/squadron/data/recipes/haiku-line-pass.yaml"
  - "src/squadron/cli/commands/run.py"
  - "src/squadron/pipeline/run_spend.py"
  - "src/squadron/pipeline/executor.py"
  - "src/squadron/recipes/recipe_review.py"
  - "src/squadron/benchmark/recall/report_build.py"
  - "src/squadron/benchmark/recall/scoring_select.py"
  - "project-documents/user/reference/review-recall-results/20261129-dedupe/README.md"
  - "project-documents/user/architecture/420-slices.model-benchmark.md"
  - "tests/recipes/test_identity_pins.py"
  - "project-documents/user/reference/review-recall-results/20261129-dedupe/dedupe_spike.py"
  - "project-documents/user/reference/review-recall-results/RESULTS.md"
  - "src/squadron/pipeline/classification.py"
searches:
  - "list_files src/squadron/recipes/**/*.py in ."
  - "list_files data/recipes/**/* in ."
  - "list_files data/pipelines/P4*.yaml in ."
  - "list_files project-documents/user/reference/review-recall-results/20261129-dedupe/** in ."
  - "list_files project-documents/user/slices/43[078]-*.md in ."
  - "grep haiku-xhigh in /Users/manta/source/repos/manta/squadron"
  - "grep def verdict_from_findings|conflicts_with|class ReviewFinding|class RecipeReviewInfo|class Verdict\\b in /Users/manta/source/repos/manta/squadron/src"
  - "grep StageKind\\.|class StageKind|StageKind\\b in /Users/manta/source/repos/manta/squadron"
  - "grep max_cost_usd in /Users/manta/source/repos/manta/squadron/src"
  - "grep StageKind|\\.kind\\b|planned|RecipeReview\\b|def  in /Users/manta/source/repos/manta/squadron/src/squadron/benchmark/recall/real_work.py"
  - "grep StageKind|recipe|Recipe in /Users/manta/source/repos/manta/squadron/src/squadron/benchmark/recall/run_plan.py"
  - "grep StageKind|config_key|entry_key|required_stages in /Users/manta/source/repos/manta/squadron/src/squadron/benchmark/recall"
  - "grep review-model|review_model|first-review|revise|max_rounds|max-rounds in /Users/manta/source/repos/manta/squadron/src/squadron/data/pipelines"
  - "grep resolve_review_model_ref|classify_review_model|validate_recipe_review in /Users/manta/source/repos/manta/squadron/src"
  - "grep strict in /Users/manta/source/repos/manta/squadron/src/squadron/cli"
  - "grep def validate_pipeline|def _validate|strict in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline"
  - "grep real.work|--model|\\\"-v\\\"|\\\"--verbose\\\"|def review_slice|@review_app.command|slice in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/review.py"
  - "grep real.work|real_work in /Users/manta/source/repos/manta/squadron/src/squadron/cli"
  - "grep COST_CAP|cost_cap|pipeline_cap|known_spend|check_cap|would_exceed|max_cost in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline"
  - "grep budget|remaining in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/actions/review.py"
  - "grep def _.*recipe|run_recipe\\(|plan_recipe\\(|RecipeProgress\\(|build_recipe_record|dedupe|merge_recipe\\( in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep def recipe_outputs|for reviewer in recipe.reviewers|recipe.reviewers|recipe.name in /Users/manta/source/repos/manta/squadron/src/squadron/benchmark/recall"
  - "list_files project-documents/**/420-slices*.md in ."
  - "grep ^status:|^dependencies:|^parent: in /Users/manta/source/repos/manta/squadron/project-documents/user/slices"
  - "grep Not in this slice|vote filter|comparison report|conflicts_with|435 in /Users/manta/source/repos/manta/squadron/project-documents"
  - "grep 68 of 78|57 to 62|32 of the 36|32 of 36|\\$0\\.33|0\\.33 in /Users/manta/source/repos/manta/squadron/project-documents/user/reference"
  - "grep conflicts.with in /Users/manta/source/repos/manta/squadron/project-documents/user"
  - "grep repeat|StageKind\\)|len\\(StageKind|list\\(StageKind|model_fields|recipe_hash\\(.*\\) ==|== \"[0-9a-f]{64}\"|DEDUPE|dedupe in /Users/manta/source/repos/manta/squadron/tests"
  - "grep unknown|extra|forbid|reviewer_options in /Users/manta/source/repos/manta/squadron/tests/recipes/test_recipe.py"
  - "grep StageKind|RequiredStage\\(|required_stages\\(|planned|Recipe\\( in /Users/manta/source/repos/manta/squadron/tests"
  - "list_files project-documents/user/reference/review-recall-results/20261122-reading/grade/*/hits.json in ."
  - "list_files project-documents/user/reference/review-recall-results/20261122-reading/map.json in ."
  - "grep 22\\.|23\\.|^## |^###  in /Users/manta/source/repos/manta/squadron/project-documents/user/reference/review-recall-results/RESULTS.md"
  - "grep \\.combs|\\.reviewers|check_recipe_members|plan_recipe|models\\[ in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep COLUMNS|StageKind\\.__members__|in StageKind|list\\(StageKind|model_dump\\(\\)|\\| Stage \\| Kind|\"Answering model\"|Recipe ` in /Users/manta/source/repos/manta/squadron/tests"
  - "grep def test_.*(hash|key)|assert .*== \\(\\s*\\\"|== \\[\\\"review\\\"|== \\\"review\\\" in /Users/manta/source/repos/manta/squadron/tests/recipes"
  - "grep ^## Recipe reviews|^### Recipe reviews|Recipe reviews in /Users/manta/source/repos/manta/squadron/docs"
  - "grep ^\\[haiku\\]|^haiku\\s*=|^\\[aliases\\.haiku\\]|\\[haiku-xhigh\\] in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep StrictInt|strict=True in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep Cost/review|Raw findings/review|COLUMNS|Not gating/review in /Users/manta/source/repos/manta/squadron/tests"
  - "list_files CHANGELOG*.md in /Users/manta/source/repos/manta/squadron"
  - "grep 31%|## Dedupe|Dedupe in /Users/manta/source/repos/manta/squadron/project-documents/user/reference/review-recall-results/20261122-recut/README.md"
  - "grep \"--validate\" in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/run.py"
sectionsInDocument: 39
sectionsCovered: 28
sectionsNotCovered:
  - "D1 \u2014 `repeat` is a reviewer option"
  - "D2 \u2014 Each repeat is its own stage, told apart by a repeat number"
  - "D3 \u2014 `dedupe` is a recipe key and runs once, over all reviewers"
  - "D4 \u2014 A cheap model groups the findings"
  - "D5 \u2014 The dedupe call sees finding text only"
  - "D6 \u2014 A group becomes one finding that still names the others"
  - "D7 \u2014 A failed dedupe passes the findings through"
  - "D8 \u2014 Dedupe cannot change the verdict"
  - "D9 \u2014 The case-set benchmark refuses these recipes; the real-work report counts merges"
  - "D10 \u2014 The shipped recipe is `haiku-xhigh-x2`"
  - "D11 \u2014 The recipe is the default for a document's first review only"
effort: xhigh
turns: 73
promptTokens: 4466140
cachedTokens: 4221652
cacheWriteTokens: 244424
completionTokens: 132048
durationSeconds: 577.1
costUsd: 0.640001
costBasis: provider
squadronVersion: 0.24.38
findings:
  - id: F001
    severity: fail
    category: error-handling
    summary: "A failed dedupe makes the review incomplete, which changes the verdict that D7 and D8 say it cannot change"
    location: "project-documents/user/slices/435-slice.repeated-reviewers-and-finding-dedupe.md:143"
  - id: F002
    severity: fail
    category: integration
    summary: "The dedupe alias is missing from the three places that enumerate a recipe's members, so the shipped recipe aborts after its reviews have run"
    location: "project-documents/user/slices/435-slice.repeated-reviewers-and-finding-dedupe.md:64-76"
  - id: F003
    severity: concern
    category: state
    summary: "The dedupe stage's identity, prompt identity and effort are not specified"
    location: "project-documents/user/slices/435-slice.repeated-reviewers-and-finding-dedupe.md:126-131"
  - id: F004
    severity: concern
    category: error-handling
    summary: "Hangs, timeouts and unexpected errors are not handled for the new calls, and a failed repeat has no stated effect"
    location: "project-documents/user/slices/435-slice.repeated-reviewers-and-finding-dedupe.md:140-143"
  - id: F005
    severity: concern
    category: accuracy
    summary: "`recipe_hash` does not carry `repeat` or `dedupe` as D1 and D9 say"
    location: "project-documents/user/slices/435-slice.repeated-reviewers-and-finding-dedupe.md:67"
  - id: F006
    severity: concern
    category: accuracy
    summary: "The real-work report pairs comb stages with reviews by alias, so repeats with combs are double counted"
    location: "project-documents/user/slices/435-slice.repeated-reviewers-and-finding-dedupe.md:81"
  - id: F007
    severity: concern
    category: error-handling
    summary: "A failed dedupe shows as zero merged findings, which the architecture forbids"
    location: "project-documents/user/slices/435-slice.repeated-reviewers-and-finding-dedupe.md:155"
  - id: F008
    severity: concern
    category: integration
    summary: "The case-set report scores refused recipes from single-run entries"
    location: "project-documents/user/slices/435-slice.repeated-reviewers-and-finding-dedupe.md:153"
  - id: F009
    severity: concern
    category: integration
    summary: "A recipe review's extra calls are not bounded within the pipeline's cost cap"
    location: "project-documents/user/slices/435-slice.repeated-reviewers-and-finding-dedupe.md:173"
  - id: F010
    severity: concern
    category: alignment
    summary: "The production change exceeds the 20261118 amendment's enumerated limit"
    location: "project-documents/user/slices/435-slice.repeated-reviewers-and-finding-dedupe.md:84"
  - id: F011
    severity: concern
    category: verifiability
    summary: "Cross-reviewer and code-review dedupe are not measured"
    location: "project-documents/user/slices/435-slice.repeated-reviewers-and-finding-dedupe.md:107"
  - id: F012
    severity: concern
    category: verifiability
    summary: "The measured prompt is fixed to two runs, and `repeat` above 2 is accepted but unmeasured"
    location: "project-documents/user/slices/435-slice.repeated-reviewers-and-finding-dedupe.md:95"
  - id: F013
    severity: concern
    category: accuracy
    summary: "The 68-of-78 figure is misstated as one second run"
    location: "project-documents/user/slices/435-slice.repeated-reviewers-and-finding-dedupe.md:17"
  - id: F014
    severity: concern
    category: dependencies
    summary: "The dependency on 438 is hidden, and the merged `conflicts_with` rule is ambiguous"
    location: "project-documents/user/slices/435-slice.repeated-reviewers-and-finding-dedupe.md:212"
  - id: F015
    severity: concern
    category: under-specification
    summary: "Edge cases and stage-table rendering are unspecified for dedupe"
    location: "project-documents/user/slices/435-slice.repeated-reviewers-and-finding-dedupe.md:220"
  - id: F016
    severity: concern
    category: operator
    summary: "The pipeline validation step in the walkthrough is not a runnable command"
    location: "project-documents/user/slices/435-slice.repeated-reviewers-and-finding-dedupe.md:238"
  - id: F017
    severity: note
    category: verifiability
    summary: "`repeat` needs strict integer validation"
    location: "project-documents/user/slices/435-slice.repeated-reviewers-and-finding-dedupe.md:222"
  - id: F018
    severity: note
    category: alignment
    summary: "The design does not say why repeats were chosen over a second reviewer"
    location: "project-documents/user/slices/435-slice.repeated-reviewers-and-finding-dedupe.md:21"
  - id: F019
    severity: note
    category: accuracy
    summary: "Package paths are shorthand"
    location: "project-documents/user/slices/435-slice.repeated-reviewers-and-finding-dedupe.md:75"
  - id: F020
    severity: note
    category: verifiability
    summary: "The \"also raised\" line has no defined wording"
    location: "project-documents/user/slices/435-slice.repeated-reviewers-and-finding-dedupe.md:136"
  - id: F021
    severity: note
    category: proportionality
    summary: "Proportionality: restated figures and process sections"
    location: "project-documents/user/slices/435-slice.repeated-reviewers-and-finding-dedupe.md:19"
---

# Review: slice — slice 435

**Verdict:** FAIL
**Model:** claude-haiku-5-5

## Findings

### [FAIL] A failed dedupe makes the review incomplete, which changes the verdict that D7 and D8 say it cannot change

D7 says a failed dedupe leaves the review "not incomplete: every finding is present," and D8 says dedupe cannot change the verdict. The code does not behave that way. `RecipeProgress.complete` is true only when every stage is OK (`src/squadron/recipes/recipe_outcome.py:74-76`). `merged_verdict` turns an incomplete recipe into UNKNOWN when the findings say PASS, and into FAIL otherwise (`src/squadron/recipes/recipe_merge.py:76-81`). The saved review and the record both take `complete` from that value (`src/squadron/recipes/recipe_review.py:212-215`). So a dedupe stage that fails on a PASS review produces an UNKNOWN review and a record with `complete: false`. The real-work report counts that as Incomplete (`src/squadron/benchmark/recall/real_work.py:141`). The design's comparison, "the record marks the stage as it marks a failed comb," is also wrong, because a failed comb already makes the review incomplete. Decide whether a dedupe failure should count toward `complete`. If not, the verdict and record need a separate path, with a test that a PASS review stays PASS when dedupe fails.

### [FAIL] The dedupe alias is missing from the three places that enumerate a recipe's members, so the shipped recipe aborts after its reviews have run

Recipe members are listed in three places, and the component table names none of them:
- `src/squadron/pipeline/classification.py:480` sets `members = [*recipe.reviewers, *recipe.combs]`. Pre-run classification of the step's aliases would not see the dedupe model's profile.
- `src/squadron/recipes/model_ref.py:104-111`: `check_recipe_members` checks reviewers and combs only. D3 refuses only the one-output case, so a misspelled `dedupe:` passes the pre-run check and is found only after the reviews have spent money.
- `src/squadron/recipes/stage_config.py:132-138`: `plan_recipe` resolves `models` for reviewers and combs only. Nothing resolves the dedupe alias before the first call. If the dedupe stage then raises anything other than a `ProviderError`, it propagates (`src/squadron/recipes/recipe_runner.py:3-8`), and the review aborts with no review file (`src/squadron/recipes/recipe_review.py:207-210`).

As written, `haiku-xhigh-x2` runs both reviews and then aborts. Add the dedupe alias to all three, check it before the first call, and list these files in the component table.

### [CONCERN] The dedupe stage's identity, prompt identity and effort are not specified

The design never gives the dedupe stage a `StageConfig`. `planned_stages` (`src/squadron/recipes/stage_config.py:108-118`) gives every non-COMB stage the review's template hash and the reviewer's options, so the dedupe stage would inherit the review's identity. The architecture requires a result to name its prompt identity, `tool_use` and `max_output_tokens` (`project-documents/user/architecture/420-arch.model-benchmark.md:59`), and every run to record the effort it sent (line 22). Specify the built-in template and its hash for the grouping prompt, `tool_use: false` and how the no-tools call is made, the alias's `max_output_tokens`, and the effort recorded. Also say what fills `RecipeStage.reviewer`, `alias` and `chain` for the dedupe row. `reviewer` is a required string (`src/squadron/metrology/recipe_review_models.py:39-41`).

### [CONCERN] Hangs, timeouts and unexpected errors are not handled for the new calls, and a failed repeat has no stated effect

D7 lists four failure kinds and leaves these out:
- **Hang or timeout.** `_Run.timed` only logs a WARNING after `slow_after_s` and never stops the call (`src/squadron/recipes/recipe_runner.py:83-103`). Repeat and dedupe calls inherit this. Give each new call a timeout, and say what it produces when it fires.
- **Exceptions other than a provider error.** Decide whether the dedupe stage catches them or the review aborts.
- **A failed repeat.** An incomplete recipe already gives UNKNOWN or FAIL (`recipe_merge.py:76-81`). Two review calls roughly double the chance that one fails, so first reviews will often come back UNKNOWN. State whether a failed repeat should make the review incomplete.

### [CONCERN] `recipe_hash` does not carry `repeat` or `dedupe` as D1 and D9 say

The design says `repeat` and `dedupe` "enter recipe_hash only when set," and D9 says that is why a repeat recipe is its own row. The hash lists explicit keys (`src/squadron/recipes/recipe_record.py:107-116`). The per-alias block holds only `tools`, `rules` and `rules_sha256`. So `repeat: 2` and `repeat: 3` hash the same, and `dedupe` has no key at all. The real-work table still separates the rows by planned config keys (`real_work.py:119`), so the row claim holds. The record's `recipe_hash`, which the architecture counts as part of comparable identity (`420-arch.model-benchmark.md:59`), would collide. Name the keys that enter the hash, add `repeat` to the per-alias block and a `dedupe` key, and test that the variants hash differently.

### [CONCERN] The real-work report pairs comb stages with reviews by alias, so repeats with combs are double counted

`real_work.py:84` attaches a comb stage to every review with the same reviewer name: `s.reviewer == review.reviewer`. With two repeats, each repeat's comb decisions would count against both repeats, and the F1..Fn decision keys would collide. The design gives every repeat its own comb chain (line 81) and does not say how the report pairs them. Carry the repeat number on comb stages and pair on (reviewer, repeat), or refuse `repeat` with `combs`.

### [CONCERN] A failed dedupe shows as zero merged findings, which the architecture forbids

The "Merged/review" column counts the findings the dedupe stage removed. For a failed dedupe that count is 0, which reads as "nothing to merge." The architecture says absent is not zero: a failure must be counted as a failure, and reports count both kinds (`420-arch.model-benchmark.md:86`). The design does not say how a failed or absent dedupe is shown, and the criteria at line 227 do not test it. Show a failed dedupe in its own column or as a distinct value, and test the report on a failed-dedupe record.

### [CONCERN] The case-set report scores refused recipes from single-run entries

D9 refuses `sq benchmark recall run` only. The case-set report's `recipe_outputs` iterates `recipe.reviewers` and `recipe.combs` (`src/squadron/benchmark/recall/scoring.py:155-159`). So `sq benchmark recall report --set <set> --recipe haiku-xhigh-x2` would show stored single-run haiku-xhigh results under the x2 name. The architecture requires that a report compare only matching results and flag the rest (`420-arch.model-benchmark.md:59`). Refuse these recipes in the report too, or flag their rows as unmatched.

### [CONCERN] A recipe review's extra calls are not bounded within the pipeline's cost cap

The architecture says a recipe review in a pipeline is bounded by `pipeline.max_cost_usd` (`420-arch.model-benchmark.md:43`), and the design says nothing about the cap. The executor checks the cap after each action (`src/squadron/pipeline/run_spend.py:4, 100-115`), and the review action receives no remaining budget (there is no budget reference in `src/squadron/pipeline/actions/review.py`). So one recipe review can overshoot the cap by a full recipe review, about $0.33 on the design's own figure (line 168). D11 puts that on every design and task review. State the overshoot and accept it, or pass the remaining budget into the recipe review.

### [CONCERN] The production change exceeds the 20261118 amendment's enumerated limit

The amendment makes the review path the one place the component changes production behavior, and it names the review action and its pre-run check, `sq review`, and the review file's frontmatter (`420-arch.model-benchmark.md:40`). The design also changes the review file's findings list and stage table (line 84), the findings the reviser receives (`recipe_merge.py` builds them into `ReviewResult.findings`), a new model call on every first review, and the default model in five pipelines (line 173). Either amend 420 to cover these or narrow the design.

### [CONCERN] Cross-reviewer and code-review dedupe are not measured

D4 measures two runs of one reviewer on documents (`project-documents/user/reference/review-recall-results/20261129-dedupe/README.md`, "Data" and "Method"). D3 extends dedupe to findings from different reviewers, and the provides section (line 207) extends it to code. Neither is measured, and D5 says a changed prompt or model is measured again before it ships. The plan does assign cross-reviewer merging to this slice (437, "Not in this slice"), so keep it, but measure one reviewer pair and one code recipe, or state in D4 that these are unmeasured and narrow the claim at line 207.

### [CONCERN] The measured prompt is fixed to two runs, and `repeat` above 2 is accepted but unmeasured

The measured prompt says "Two reviewers read the same document" and labels run 1 as A and run 2 as B (`project-documents/user/reference/review-recall-results/20261129-dedupe/dedupe_spike.py:29-30, 50`). D1 accepts any `repeat` of 1 or more. The design says labels are "assigned by squadron" but never defines them for more than two stages. Cap `repeat` at 2 for now, or define the label scheme and measure a third run.

### [CONCERN] The 68-of-78 figure is misstated as one second run

The design says "a second `haiku-xhigh` run ... finds 68 of 78 keyed flaws against 57 to 62 for one run." RESULTS.md section 23 gives 68 for two runs together: "haiku-xhigh twice 68 ($0.66)" (`project-documents/user/reference/review-recall-results/RESULTS.md:556`). The 57 to 62 figures are single runs. Reword the motivation to say two runs together.

### [CONCERN] The dependency on 438 is hidden, and the merged `conflicts_with` rule is ambiguous

The frontmatter lists `[430, 434]` (line 6), but the design consumes 438's `conflicts_with` (line 212). 438 is not started, and `conflicts_with` does not exist in `src/` yet. Line 212 says the clause "is added with 438," and 438 says its tag must survive 435's merge (`project-documents/user/slices/438-slice.pause-a-review-loop-on-a-parent-conflict.md:213`). Each slice assumes the other owns the merge rule. D6 (line 136) does not say which value wins when members name different files. 438 pauses only on a FAIL that carries the tag (`438-slice...md:121`), and D6 copies a tag from a CONCERN onto a merged FAIL, which can make the loop pause when the CONCERN alone would not. Name the owner, add 438 to `dependencies` or state the order, and state the tag rule and its severity.

### [CONCERN] Edge cases and stage-table rendering are unspecified for dedupe

- **Zero or one kept finding.** The design doesn't say whether the stage calls the model. A comb with no findings records an OK stage and makes no call (`src/squadron/recipes/recipe_runner.py:260-262`). Dedupe needs the same rule.
- **Stage table.** `_counts` (`src/squadron/recipes/recipe_merge.py:84-93`) sends every non-REVIEW stage to the comb branch, so a DEDUPE row would read "kept 0 / dropped 0 / undecided 0." The "count before and after" at line 220 needs a new branch.
- **Merged count.** "Merged/review" needs the dedupe stage's input count, and the design does not say where it is stored.

### [CONCERN] The pipeline validation step in the walkthrough is not a runnable command

"Validate with `--strict`" does not run as written. On `sq run`, `--strict` changes validation only together with `--validate` (`src/squadron/cli/commands/run.py:1194`, `:1225-1232`, and the validation path at `:1430`). `sq run P4 --strict` would start the pipeline. Write the command: `sq run P4 --validate --strict`.

### [NOTE] `repeat` needs strict integer validation

The design requires a non-integer `repeat` to be refused. `ReviewerOptions` (`src/squadron/recipes/recipe.py:49-62`) has no strict field. I did not run pydantic here, but its default int coercion usually accepts `true` and `"2"`. The repo already refuses bools as numbers (`src/squadron/pipeline/run_spend.py:61-62`). Use a strict int and test `true` and `"2"`.

### [NOTE] The design does not say why repeats were chosen over a second reviewer

`RESULTS.md:526` says different reviewers beat repeats of one, and the plan entry records the same point (`project-documents/user/architecture/420-slices.model-benchmark.md:191`). The design doesn't say why repeats win. On the same 78 flaws, haiku-xhigh with sonnet-high scored 67 for $0.78, against 68 for $0.66 with haiku-xhigh twice (`RESULTS.md:556`). Add that as a rejected alternative.

### [NOTE] Package paths are shorthand

Lines 75-76 give `data/recipes/...` and `data/pipelines/...`. The files are under `src/squadron/data/`. Write the full paths.

### [NOTE] The "also raised" line has no defined wording

D6 defines the line's content but not its wording, and walkthrough step 1 (line 248) checks for "also raised." The existing marker is "Reviewer: …" (`recipe_merge.py:56-60`). Fix the wording in D6.

### [NOTE] Proportionality: restated figures and process sections

The 35.0 and 23.5 figures appear at lines 19, 25 and 120, and in the Risk section (line 267). Keep them in D4 and cite from there. The Development Approach section (277-284) repeats the scope, and walkthrough step 3 (line 258) re-runs a spike that the parser test already covers. Cutting these loses no requirement. The design is not overweight overall: the plan rates the slice 2/5 (`420-slices.model-benchmark.md:203`), and most mechanisms map to plan criteria.

### Run Digest

- Response length: 27618 chars
- Response is newline-free: no
- Tool calls made: 72
- Tool calls failed: 1
- Stop reason: end_turn
- Output budget: backend default
- System prompt: preset+append
- Settings sources: none
- Reasoning characters: 0
- Effort: xhigh
- Turns: 73
- Tokens — prompt / cached / cache write / completion / reasoning: 4466140 / 4221652 / 244424 / 132048 / not computed
- Duration: 577.1 s
- Cost: $0.64 (provider)
- `## Summary` located: yes
- `## Findings` located: yes
- Finding-shaped matches — whole response: 21
- Finding-shaped matches — inside fences: 0
- Finding-shaped matches — in findings section: 21
- Finding-shaped matches — surviving validation: 21

## Response (20261129)

Design edited in place. All 21 findings accepted; the cited code was read for F001, F002, F004, F005, F006, F015 and F017 and matches. Where a finding offered "measure more or narrow", the design narrows.

- **F001 (failed dedupe makes the review incomplete):** fixed. D7: a failed dedupe stage does not count toward `complete`, which is computed over review and comb stages. A test asserts a PASS review stays PASS. The wrong "as it marks a failed comb" comparison is gone.
- **F002 (dedupe alias missing from the member lists):** fixed. D3 puts the alias in `check_recipe_members`, the pre-run classification and `plan_recipe`; the three files are in the component table, and a criterion says an unknown alias is refused before any review call.
- **F003 (dedupe stage identity):** fixed in D3: a built-in `dedupe` template whose hash is the prompt identity, `tool_use: false`, the alias's `max_output_tokens` and effort; `reviewer` is the dedupe alias and `chain` is empty.
- **F004 (hangs, other errors, failed repeat):** fixed in D7. The dedupe call has a timeout and fails to pass-through. Other exceptions propagate. One failed repeat leaves the review complete on the run that succeeded; both failing is incomplete. Review calls keep today's slow-stage WARNING and no timeout.
- **F005 (`recipe_hash`):** fixed in D9: `repeat` enters the reviewer's block when it is 2 and `dedupe` is its own key, each only when set, with a test that variants hash differently.
- **F006 (repeats with combs double counted):** narrowed. D1 refuses `repeat: 2` with `combs`.
- **F007 (failed dedupe shown as zero):** fixed in D9: a "Dedupe failed" column, and "Merged/review" averages only reviews whose dedupe succeeded. A test runs the report on a failed-dedupe record.
- **F008 (case-set report):** fixed in D9: one check refuses these recipes in both `recall run` and the case-set report.
- **F009 (cost cap):** stated and accepted in D11: a review can pass the cap by up to one review's cost, about $0.66 with the recipe.
- **F010 (exceeds the 20261118 amendment):** the architecture's Amendment (20261129) now lists what 435 changes in production reviews. The plan entry and the PM's D11 ruling had already decided the change.
- **F011 (cross-reviewer and code dedupe unmeasured):** narrowed. D3 allows `dedupe` only over exactly two review outputs; D4 states what is unmeasured, D5 requires measuring before such a recipe ships, and the Provides line is cut down to match.
- **F012 (`repeat` above 2):** narrowed. D1 caps `repeat` at 2, and D5 defines the A and B labels.
- **F013 (68 of 78):** reworded to two runs together.
- **F014 (438 and `conflicts_with`):** 435 no longer touches the field. D6 copies no field from other members; 438 adds the field and its merge rule after 435, and is named in Provides. 438's design still has to state which file wins and whether a tag on a CONCERN may reach a merged FAIL.
- **F015 (edge cases and stage table):** fixed. D3: no call below two findings, stage OK. The component table names the `_counts` dedupe branch. The merged count is computed from the groups (Storage).
- **F016 (validation command):** fixed: `sq run <pipeline> --validate --strict`, and a walkthrough step runs it.
- **F017 (strict integer):** fixed in D1, with `true` and `"2"` in the refusal criterion.
- **F018 (why repeats):** D10 records the rejected second reviewer with its figures.
- **F019 (paths):** the component table says its paths are under `src/squadron/`.
- **F020 ("also raised" wording):** D6 fixes the line's wording and the criteria and walkthrough use it.
- **F021 (proportionality):** the repeated figures are cut to D4, and the Development Approach section and the walkthrough's re-run of the spike are removed.
