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
reviewedSha: 6df7926c3e07078caf71a76b22f2a99aae737427
reviewedBlob: a802450e615aa799a75056ae4a5bc3f954160825
reviewedBlobCurrent: true
toolsGiven: [read_file, list_files, grep]
toolCallsMade: 79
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
  - "src/squadron/recipes/recipe_merge.py"
  - "src/squadron/recipes/recipe_outcome.py"
  - "src/squadron/recipes/recipe_record.py"
  - "src/squadron/metrology/recall_run_models.py"
  - "src/squadron/metrology/recipe_review_models.py"
  - "src/squadron/recipes/stage_config.py"
  - "src/squadron/recipes/model_ref.py"
  - "src/squadron/recipes/reviewer_options.py"
  - "src/squadron/pipeline/classification.py"
  - "src/squadron/benchmark/recall/real_work.py"
  - "src/squadron/benchmark/recall/scoring.py"
  - "src/squadron/benchmark/recall/refusal.py"
  - "src/squadron/benchmark/recall/run_plan.py"
  - "src/squadron/recipes/recipe_search.py"
  - "src/squadron/recipes/recipe_review.py"
  - "project-documents/user/reference/review-recall-results/20261129-dedupe/README.md"
  - "project-documents/user/reference/review-recall-results/20261129-dedupe/dedupe_spike.py"
  - "src/squadron/data/pipelines/P4.yaml"
  - "src/squadron/data/recipes/haiku-line-pass.yaml"
  - "tests/recipes/test_identity_pins.py"
  - "src/squadron/recipes/comb_call.py"
  - "project-documents/user/architecture/420-slices.model-benchmark.md"
  - "src/squadron/cli/commands/run.py"
  - "src/squadron/data/models.toml"
searches:
  - "list_files src/squadron/recipes/**/*.py in ."
  - "list_files src/squadron/metrology/*recall*.py in ."
  - "list_files src/squadron/metrology/recipe*.py in ."
  - "list_files src/squadron/benchmark/recall/**/*.py in ."
  - "list_files data/recipes/*.yaml in ."
  - "list_files data/pipelines/P*.yaml in ."
  - "grep def verdict_from_findings|SCORED_SEVERITIES\\s*=|class RecipeReviewInfo|class ReviewFinding\\b|class ReviewResult\\b in /Users/manta/source/repos/manta/squadron/src/squadron/review"
  - "grep review-model|review_model|first-review in /Users/manta/source/repos/manta/squadron/data"
  - "list_files data/**/*.yaml in ."
  - "list_files data/recipes/** in ."
  - "list_files project-documents/user/reference/review-recall-results/** in ."
  - "list_files src/squadron/data/**/*.yaml in ."
  - "list_files project-documents/user/reference/review-recall-results/20261129*/** in ."
  - "list_files project-documents/user/reference/review-recall-results/20261122-recut/** in ."
  - "list_files project-documents/user/reference/review-recall-results/RESULTS.md in ."
  - "list_files project-documents/user/slices/435* in ."
  - "grep 68 of 78|57 to 62|67 for|\\$0\\.66|\\$0\\.78|\\$0\\.33|## 22|## 23|section 22|section 23|keyed flaws in /Users/manta/source/repos/manta/squadron/project-documents/user/reference/review-recall-results/RESULTS.md"
  - "grep 32 of the 36|32 of 36|36 FAIL|first draft in /Users/manta/source/repos/manta/squadron/project-documents"
  - "grep review-model|review_model|first-review|review-model in /Users/manta/source/repos/manta/squadron/src/squadron/data"
  - "grep max_cost_usd in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep StageKind|required_stages|RequiredStage\\(|RecipeProgress|recipe_hash\\(|COLUMNS|RecipeStage\\(|keep_categories= in /Users/manta/source/repos/manta/squadron/tests"
  - "grep Recipe reviews|## Recipe|haiku-line-pass|reviewer_options in /Users/manta/source/repos/manta/squadron/docs"
  - "list_files CHANGELOG* in ."
  - "grep StageKind\\)|list\\(StageKind|StageKind\\)\\s*==|COLUMNS\\s*==|== COLUMNS|len\\(COLUMNS\\)|\\.complete\\b.*assert|RecipeProgress\\( in /Users/manta/source/repos/manta/squadron/tests"
  - "grep remaining_budget|def read_cost_cap|after each action|check.*cap|cap_reached|over_cap in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline"
  - "grep repeat|dedupe|\\bdedup\\b in /Users/manta/source/repos/manta/squadron/tests"
  - "grep \\.complete|complete is|complete ==|complete is False|assert .*complete in /Users/manta/source/repos/manta/squadron/tests/recipes"
  - "grep def finding_id_at|def chain_result|def apply_comb|def comb_input|def pass_through|def split_by_category|class StageModel|class ReviewCall|ReviewCall = |CombCall =  in /Users/manta/source/repos/manta/squadron/src/squadron/recipes"
  - "grep class .*Error|class .*Timeout|timeout in /Users/manta/source/repos/manta/squadron/src/squadron/providers/errors.py"
  - "grep timeout|TimeoutError|wait_for in /Users/manta/source/repos/manta/squadron/src/squadron/review"
  - "grep StageKind\\.|assert_never|case StageKind in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep 435|437|438|dedup|Not in this slice|vote filter|comparison report in /Users/manta/source/repos/manta/squadron/project-documents/user/architecture/420-slices.model-benchmark.md"
  - "grep hits\\.json|430|label|agent|grade in /Users/manta/source/repos/manta/squadron/project-documents/user/reference/review-recall-results/20261122-reading/README.md"
  - "list_files project-documents/user/slices/438* in ."
  - "grep \"use strict\"|class Recipe|def test_recipe_hash|from squadron.recipes.recipe import|ReviewerOptions\\( in /Users/manta/source/repos/manta/squadron/tests/recipes/test_recipe_options.py"
  - "grep validate|required in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/run.py"
  - "grep ^\\s*\\[?\"?haiku\"?\\]?|\\[aliases\\.haiku|haiku\\s*=|\"haiku\":|name\\s*=\\s*\"haiku\" in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep Raw findings|COLUMNS|model_fields|model_json_schema|\\| Stage \\||Recipe \\| Reviews|Incomplete \\(aborted\\) in /Users/manta/source/repos/manta/squadron/tests"
  - "grep def test_|StageKind|kind= in /Users/manta/source/repos/manta/squadron/tests/metrology/test_recipe_review_models.py"
  - "grep real_work|RealWork|render_real_work|EXPECTED_TOP\\s*= in /Users/manta/source/repos/manta/squadron/src"
  - "grep def real_work_rows|real_work|Real work|real-work in /Users/manta/source/repos/manta/squadron/tests"
  - "grep 435|dedupe|merge|Also raised|conflicts_with|conflicts-with in /Users/manta/source/repos/manta/squadron/project-documents/user/slices/438-slice.pause-a-review-loop-on-a-parent-conflict.md"
  - "grep budget|max_budget|remaining|cost_cap|run_spend in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/actions/review.py"
  - "grep recipe|Recipe in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/actions/review.py"
  - "grep class ReviewerOptions|StrictInt|strict=True|from pydantic import in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "list_files project-documents/user/reference/review-recall-results/20261122-reading/{map.json,grade/*/hits.json} in ."
  - "list_files project-documents/user/reference/review-recall-results/20261122-reading/* in ."
  - "list_files project-documents/user/reference/review-recall-results/20261122-reading/grade/squadron-928-design/* in ."
  - "grep RecipeReviewCall\\(|comb_call=|review_call=|def run_recipe_for_test|def run_recipe\\( in /Users/manta/source/repos/manta/squadron/tests"
  - "grep ReviewerOutcome\\(|RecipeOutcome\\(|RecipeStageResult\\(|RecipeStage\\( in /Users/manta/source/repos/manta/squadron/tests"
  - "grep skip_if_met|accept_if in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline"
  - "grep \\.reviewers\\b|\\.combs\\b in /Users/manta/source/repos/manta/squadron/src/squadron"
sectionsInDocument: 37
sectionsCovered: 26
sectionsNotCovered:
  - "D1 \u2014 `repeat` is a reviewer option, 1 or 2"
  - "D2 \u2014 Each repeat is its own stage, told apart by a repeat number"
  - "D3 \u2014 `dedupe` is a recipe key and runs once, over exactly two review outputs"
  - "D4 \u2014 A cheap model groups the findings"
  - "D5 \u2014 The dedupe call sees finding text only"
  - "D6 \u2014 A group becomes one finding that still names the others"
  - "D7 \u2014 A failed dedupe passes the findings through, and one failed repeat does not make the review incomplete"
  - "D8 \u2014 Dedupe cannot change the verdict"
  - "D9 \u2014 The case-set benchmark refuses these recipes; the real-work report counts merges"
  - "D10 \u2014 The shipped recipe is `haiku-xhigh-x2`"
  - "D11 \u2014 The recipe is the default for a document's first review only"
effort: xhigh
turns: 80
promptTokens: 5563260
cachedTokens: 5296279
cacheWriteTokens: 266915
completionTokens: 133010
durationSeconds: 586.8
costUsd: 0.776183
costBasis: provider
squadronVersion: 0.24.38
findings:
  - id: F001
    severity: fail
    category: design-gap
    summary: "Two repeats of one reviewer share finding ids and one per-reviewer outcome, so a finding from one run can be rendered with the other run's text"
    location: "project-documents/user/slices/435-slice.repeated-reviewers-and-finding-dedupe.md:111"
  - id: F002
    severity: concern
    category: integration
    summary: "The components table omits files and seams the design needs"
    location: "project-documents/user/slices/435-slice.repeated-reviewers-and-finding-dedupe.md:68-83"
  - id: F003
    severity: concern
    category: error-handling
    summary: "The dedupe timeout is not tied to the error path D7 depends on"
    location: "project-documents/user/slices/435-slice.repeated-reviewers-and-finding-dedupe.md:166-168"
  - id: F004
    severity: concern
    category: validation
    summary: "\"Strict integer\" for `repeat` is not enforced by the type the design implies"
    location: "project-documents/user/slices/435-slice.repeated-reviewers-and-finding-dedupe.md:102"
  - id: F005
    severity: concern
    category: design-gap
    summary: "The design does not say whether dedupe runs when one repeat fails"
    location: "project-documents/user/slices/435-slice.repeated-reviewers-and-finding-dedupe.md:170"
  - id: F006
    severity: concern
    category: scope-behavior
    summary: "D11's cost figure and the first review's verdict change are not analysed"
    location: "project-documents/user/slices/435-slice.repeated-reviewers-and-finding-dedupe.md:204-210"
  - id: F007
    severity: concern
    category: observability
    summary: "A failed dedupe reply is not stored, so a failed or wrong merge cannot be inspected from the record"
    location: "project-documents/user/slices/435-slice.repeated-reviewers-and-finding-dedupe.md:236"
  - id: F008
    severity: concern
    category: validation
    summary: "The parity check cannot show that the production prompt matches the measured one, and the production parser is stricter than the measured one"
    location: "project-documents/user/slices/435-slice.repeated-reviewers-and-finding-dedupe.md:270"
  - id: F009
    severity: concern
    category: scope
    summary: "`repeat` and `dedupe` are accepted on code reviews, which the plan and D5 leave unmeasured"
    location: "project-documents/user/slices/435-slice.repeated-reviewers-and-finding-dedupe.md:74"
  - id: F010
    severity: concern
    category: integration
    summary: "The 438 seam conflicts: this design forbids copying other members' fields, and 438 requires the tag to survive a merge"
    location: "project-documents/user/slices/435-slice.repeated-reviewers-and-finding-dedupe.md:161"
  - id: F011
    severity: concern
    category: proportionality
    summary: "The design restates the same behaviour and the same measurements in several places"
    location: "project-documents/user/slices/435-slice.repeated-reviewers-and-finding-dedupe.md:17-21"
  - id: F012
    severity: note
    category: evidence
    summary: "The dedupe method's evidence is agent-graded, and D4 does not say so"
    location: "project-documents/user/slices/435-slice.repeated-reviewers-and-finding-dedupe.md:129-139"
  - id: F013
    severity: note
    category: tests
    summary: "Existing tests pin structures the design changes, and the real-work row pins its column order"
    location: "project-documents/user/slices/435-slice.repeated-reviewers-and-finding-dedupe.md:236"
  - id: F014
    severity: note
    category: spec
    summary: "\"Merged/review\" has no definition, and whether \"Kept/review\" changes after a merge is unstated"
    location: "project-documents/user/slices/435-slice.repeated-reviewers-and-finding-dedupe.md:182"
  - id: F015
    severity: note
    category: design-gap
    summary: "`StageKind.DEDUPE` reaches code written for review and comb only"
    location: "project-documents/user/slices/435-slice.repeated-reviewers-and-finding-dedupe.md:78"
  - id: F016
    severity: note
    category: documentation
    summary: "Pipeline comments describe `review-model` as the document reviewer, and D11 makes that stale"
    location: "project-documents/user/slices/435-slice.repeated-reviewers-and-finding-dedupe.md:83"
  - id: F017
    severity: pass
    category: architecture
    summary: "Dependency direction and the code boundary hold"
    location: "project-documents/user/slices/435-slice.repeated-reviewers-and-finding-dedupe.md:72"
  - id: F018
    severity: pass
    category: compatibility
    summary: "Identity stays stable for recipes that set neither key"
    location: "project-documents/user/slices/435-slice.repeated-reviewers-and-finding-dedupe.md:184"
  - id: F019
    severity: pass
    category: architecture
    summary: "The cost-cap wording matches the architecture rule, and existing installs need no new provider"
    location: "project-documents/user/slices/435-slice.repeated-reviewers-and-finding-dedupe.md:208"
---

# Review: slice — slice 435

**Verdict:** FAIL
**Model:** claude-haiku-5-5

## Findings

### [FAIL] Two repeats of one reviewer share finding ids and one per-reviewer outcome, so a finding from one run can be rendered with the other run's text

D2 gives each repeat a number in `RequiredStage` and `RecipeStage`, but nothing says how the findings of the two runs are told apart. `finding_id_at` numbers each review's findings F1..Fn from zero (`src/squadron/recipes/comb_call.py:29-31`), so both repeats emit F1. `ReviewerOutcome.source` is one dict keyed by finding id (`src/squadron/recipes/recipe_outcome.py:87`), and `_run_reviewer` returns one `ReviewerOutcome` per reviewer (`src/squadron/recipes/recipe_runner.py:139,191`). `_from` looks each kept finding up in that dict (`src/squadron/recipes/recipe_merge.py:65`), so run 2's F1 would silently take run 1's title and description.

Related gaps: `RecipeStageResult` has no repeat field (`recipe_outcome.py:28-54`); `_stage()` takes the reviewer alone as the stage's identity (`recipe_runner.py:157`); `RecipeProgress.complete` is `all(stage.outcome is OK)` (`recipe_outcome.py:75-76`) and cannot express D7's "at least one repeat of this reviewer succeeded"; the "Not gating" table names reviewers with no run number (`recipe_merge.py:124-146`); and the Database section's "stage and id" for group members (line 236) is ambiguous for the same reason.

Fix: state the id scheme (repeat-scoped ids, or keys of (repeat, id)), add the repeat number to `RecipeStageResult`, define the per-reviewer outcome and the `complete` rule over reviewer and repeat, and carry the run number into the "Also raised" line and the not-gating rows.

### [CONCERN] The components table omits files and seams the design needs

- `data/templates/dedupe.yaml`, the built-in template D3 makes the stage's prompt identity, is not listed.
- The dedupe call has no seam. `RecipeReviewCall` carries only `review_call` and `comb_call` (`src/squadron/recipes/recipe_runner.py:59-68`), and three test harnesses build it with those five fields (`tests/recipes/support.py:208-214`, `tests/recipes/test_recipe_review.py:71-77`, `tests/recipes/test_recipe_runner.py:66-72`). The design should either route the dedupe call through `review_call` with the dedupe template, or add a defaulted field. A new required field would break all three harnesses.
- `planned_stages` branches on `COMB` and sends every other stage with the review template hash and the reviewer's options (`src/squadron/recipes/stage_config.py:108-118`). A DEDUPE stage would fall into that branch, so the table should name a third branch.
- `RecipeStageResult` and `RecipeProgress` (`recipe_outcome.py`) must carry the repeat and the groups, and are not in the table.

### [CONCERN] The dedupe timeout is not tied to the error path D7 depends on

D7 says a timeout fails the dedupe stage, and that any exception other than a provider error propagates and aborts the review. `ProviderTimeoutError` is a `ProviderError` (`src/squadron/providers/errors.py:100`), but the design does not say how the dedupe call's timeout is enforced. A timeout enforced with `asyncio.wait_for` raises `TimeoutError`, which is not a `ProviderError`, so it would abort the whole review. Line 168 also names no config key. State that the timeout surfaces as `ProviderTimeoutError`, name the key, and add a test that a timeout leaves the findings unmerged.

### [CONCERN] "Strict integer" for `repeat` is not enforced by the type the design implies

Success criteria (line 257) require `true` and `"2"` to be refused at load. A plain pydantic `int` accepts `"2"` in its default lax mode, and accepts `true` too. `ReviewerOptions` is `ConfigDict(extra="forbid", frozen=True)` with no strict types (`src/squadron/recipes/recipe.py:49-57`). Name `StrictInt` for `repeat` and say which test asserts each refusal.

### [CONCERN] The design does not say whether dedupe runs when one repeat fails

D3 says the dedupe stage "runs once, after both outputs" (line 116) and is skipped only when the outputs hold fewer than two CONCERN/FAIL findings (line 124). D7 says a failed repeat leaves the review built from the other run (line 170). Nothing says what happens when one output is missing. Dedupe could run on one run's findings, which would merge findings within a single run; the measured groups never held one run's findings only (`20261129-dedupe/README.md:38`). Or it could be skipped and recorded. Add the rule and a test for it.

### [CONCERN] D11's cost figure and the first review's verdict change are not analysed

D8 says the merged verdict equals the verdict of the unmerged union. That union is not the single-run verdict the recipe replaces. `verdict_from_findings` is severity-only: any FAIL gives FAIL, any CONCERN gives CONCERNS (`src/squadron/review/parsers.py:146-163`). A union of two runs is at least as severe as either run alone. In P4 the design step's review drives `skip_if_met` and `until: review.pass` (`src/squadron/data/pipelines/P4.yaml:8-17`; `src/squadron/pipeline/executor.py:1313-1318`). A design that one run passed can now get a CONCERN, which starts the revise loop, up to two rounds. Each extra round costs a revise dispatch plus a single-run `haiku-xhigh` review. So "about $0.33 more for each design and each task file" (line 204) understates the cost. The first review is also stricter than the revise reviews, which stay on single-run `haiku-xhigh` (line 204), so the stringency changes between rounds. The plan's precondition says the real share of CONCERN findings is unmeasured (`420-slices.model-benchmark.md:187`). State the verdict change, cost it with loop rounds, and say whether the round-1 mismatch is intended.

### [CONCERN] A failed dedupe reply is not stored, so a failed or wrong merge cannot be inspected from the record

`build_recipe_record` stores a stage's raw output only when `stage.result` is set (`src/squadron/recipes/recipe_record.py:124-127`). The design does not say the dedupe reply goes to the `REVIEWS` sidecar through a `raw_ref`, and it does not name the dedupe call's result type. For a failed dedupe (unparseable reply, unknown label, a finding in two groups) the reply is the only evidence of what went wrong. The Mitigation section (line 316) relies on the record to find bad merges. State that the dedupe reply is stored like every other call's, and that the failed stage's `raw_ref` names it.

### [CONCERN] The parity check cannot show that the production prompt matches the measured one, and the production parser is stricter than the measured one

The measured numbers come from `dedupe_spike.py`, which:
- sends through `sq _dispatch-run` with its own system prompt (`project-documents/user/reference/review-recall-results/20261129-dedupe/dedupe_spike.py:81-107`);
- collapses whitespace in each description (line 71);
- parses with a greedy regex and no validation (line 109);
- keeps the last group when a label appears in two groups (`group_of`, line 117).

D7 rejects both a finding named in two groups and a reply with no parseable groups. So the production parser can refuse replies that the measurement counted. The Technical Requirement (line 270) checks only groups and counts, with no model call, so it cannot show that the production prompt, system prompt and whitespace handling match the measured ones. Add a no-call test that renders the production prompt for the 43 documents and compares it with the script's, and report how many stored replies fail D7's validation. Otherwise the measured counts hold only for a different parser.

### [CONCERN] `repeat` and `dedupe` are accepted on code reviews, which the plan and D5 leave unmeasured

The component row says `repeat` and `dedupe` are accepted "on any review that accepts a recipe". `validate_recipe_review` refuses nothing for a template that takes a diff (`src/squadron/recipes/model_ref.py:127-153`), so `sq review code --model haiku-xhigh-x2` would run unmeasured. The plan scopes 435 to "the document review gate" (`420-slices.model-benchmark.md:185-186`). D5 (line 148) says a dedupe on code is measured before it ships, but nothing enforces that. Either refuse `dedupe` and `repeat` when the template has a diff input, as `combs` are refused without one, or state that the code path is accepted and unmeasured.

### [CONCERN] The 438 seam conflicts: this design forbids copying other members' fields, and 438 requires the tag to survive a merge

D6 says no field of another member is copied onto the merged finding, and that 438 adds the carry rule later. 438 says a merged finding "keeps the tag if either had it" (`project-documents/user/slices/438-slice.pause-a-review-loop-on-a-parent-conflict.md:213`) and places that rule in `recipes/recipe_merge.py` (its component table, line 72). This design puts the merge in `recipes/dedupe.py` (line 72, and line 244). The plan's 438 entry says "the conflicts-with field must survive 435's dedupe" (`420-slices.model-benchmark.md:233`). The slices agree that 438 extends the merge; they disagree on the file and on whether 435 keeps the field. Name the file, and state what 435 leaves for 438, so that 438's `interfaces: [435]` holds.

### [CONCERN] The design restates the same behaviour and the same measurements in several places

Cut candidates:
- The Overview's second paragraph (lines 17-19) and the D4 table (lines 131-135) repeat the figures in `RESULTS.md` (sections 22 and 23) and in the dedupe README. Keep one statement and a link.
- D10's rejected alternative (line 199) and the Technical Risks (lines 310-311) restate the same numbers.
- "One repeat, one stage" appears at lines 31, 87, 110 and 254. The dedupe-stage rule appears at lines 116, 120, 122, 254 and 255. Say each once.
- D7's six failure cases (line 259) each need a test. That is fine, but a single table-driven test should be named.

### [NOTE] The dedupe method's evidence is agent-graded, and D4 does not say so

The reading-set README says its labels are "agent grades (blind, one Opus grader per pile), not hand-checked" (`project-documents/user/reference/review-recall-results/20261122-reading/README.md:84`). The dedupe README's Limits section does not say so either, and D4 says "Measured on stored data" without it. The plan's criterion names "430's stored labels" (`420-slices.model-benchmark.md:191`) and cites the README as the check, so the substitution is the plan's own. It still belongs in D4.

### [NOTE] Existing tests pin structures the design changes, and the real-work row pins its column order

- `tests/review/test_persistence.py:1879-1887` builds `ReviewerOutcome` and `RecipeOutcome` directly. The "all optional" note covers only `RecipeStage`. Any new field on those two types needs a default.
- `tests/benchmark/recall/test_real_work.py:200` pins the first five cells of a rendered row as a substring. "Merged/review" and "Dedupe failed" must go after "Cost/review" or that test changes. The design should say where the columns go.

### [NOTE] "Merged/review" has no definition, and whether "Kept/review" changes after a merge is unstated

"The findings the dedupe stage removed, counted from the stage's groups" should read Σ(len(group) − 1), which is what the spike's "after" subtracts (`dedupe_spike.py:132`). The real-work counts sum kept findings across both runs before any merge (`src/squadron/benchmark/recall/real_work.py:79-93`), so the "Raw" and "Kept" columns stay pre-merge. The plan asks for findings "before and after dedupe" (`420-slices.model-benchmark.md:190`), so state the after-figure or how to derive it.

### [NOTE] `StageKind.DEDUPE` reaches code written for review and comb only

`_counts` falls through to the comb tally for any stage that is not a review and has no `not_combed` (`src/squadron/recipes/recipe_merge.py:84-93`). The design's dedupe branch must replace that. `STAGE_TEMPLATES` in `src/squadron/benchmark/recall/stage_identity.py:30` is keyed by `StageKind` with two entries, so a dedupe kind would raise `KeyError` if it reached that path. The case-set paths refuse these recipes (D9), so the risk is contained. Say so, or add the entry.

### [NOTE] Pipeline comments describe `review-model` as the document reviewer, and D11 makes that stale

`src/squadron/data/pipelines/P456.yaml:10-13` and `P56.yaml:9-12` say `review-model` reviews the design and tasks documents. After D11 the design and tasks steps use `first-review-model`. The file list should cover those comments.

### [PASS] Dependency direction and the code boundary hold

`recipes/dedupe.py` carries no provider code and sits in `recipes/`, which the 20261118 amendment lets import `review/` and `metrology/` only. Production and the benchmark both use it, and nothing here imports `benchmark/`. The call seam is still open (see the components finding).

### [PASS] Identity stays stable for recipes that set neither key

`recipe_hash` uses explicit keys (`src/squadron/recipes/recipe_record.py:107-119`), and `tests/recipes/test_identity_pins.py` pins existing hashes and config keys. Adding `repeat` and `dedupe` only when set keeps those pins. `repeat` stays out of `config_key`, so stored outputs still match (D2).

### [PASS] The cost-cap wording matches the architecture rule, and existing installs need no new provider

The executor checks spend after each action (`src/squadron/pipeline/run_spend.py:3-4`), and the review action gets no remaining budget (`src/squadron/pipeline/actions/review.py`). The 20261118 amendment says a pipeline's recipe review is bounded "as any review action is", so D11's wording is accurate. `haiku` and `haiku-xhigh` both use the `sdk` profile (`src/squadron/data/models.toml:78-93`), so the new default adds no provider requirement.

### Run Digest

- Response length: 26881 chars
- Response is newline-free: no
- Tool calls made: 79
- Tool calls failed: 1
- Stop reason: end_turn
- Output budget: backend default
- System prompt: preset+append
- Settings sources: none
- Reasoning characters: 0
- Effort: xhigh
- Turns: 80
- Tokens — prompt / cached / cache write / completion / reasoning: 5563260 / 5296279 / 266915 / 133010 / not computed
- Duration: 586.8 s
- Cost: $0.78 (provider)
- `## Summary` located: yes
- `## Findings` located: yes
- Finding-shaped matches — whole response: 19
- Finding-shaped matches — inside fences: 0
- Finding-shaped matches — in findings section: 19
- Finding-shaped matches — surviving validation: 19
