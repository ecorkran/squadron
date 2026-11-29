---
docType: slice-design
slice: repeated-reviewers-and-finding-dedupe
project: squadron
parent: user/architecture/420-slices.model-benchmark.md
dependencies: [430, 434]
interfaces: []
dateCreated: 20261129
dateUpdated: 20261129
status: complete
---

# Slice Design: repeated-reviewers-and-finding-dedupe

## Overview

One review of a design or task file finds only some of its flaws. In the labeling of [#402](https://github.com/ecorkran/squadron/issues/402), 32 of the 36 FAIL findings raised after a document's first review were already in the first draft: the first review missed them, a later round found them, and the loop ran out of rounds. On the stored reviews, two `haiku-xhigh` runs on a document together find 68 of 78 keyed flaws, against 57 to 62 for one run (`review-recall-results/RESULTS.md`, section 23).

Running the reviewer twice on the first pass puts more of those flaws in front of the writer at once. Two runs also say many of the same things: about a third of their CONCERN and FAIL findings repeat a finding from the other run (D4).

This slice lets a recipe run one reviewer twice and merge the duplicate findings before the review is written. It ships a recipe that runs `haiku-xhigh` twice on a document.

## Value

User-facing. A design or tasks review can run its reviewer twice and give the writer one list in which each CONCERN or FAIL defect is stated once, holding the flaws either run found.

## Technical Scope

Included:

- `repeat` as a reviewer option in a recipe file, 1 or 2.
- `dedupe` as a recipe key naming the model that groups duplicate findings, and the stage that runs it.
- The merged finding, the review file's stage table, the recipe review record, and the real-work report's counts of merged findings and failed dedupes.
- A shipped recipe, `haiku-xhigh-x2`.
- A `first-review-model` parameter on `P4`, `P5`, `P45`, `P456` and `P56`, defaulting to the recipe (D11).
- `docs/PIPELINES.md` (Recipe reviews) and a CHANGELOG bullet.

Excluded:

- Running a recipe's reviewers at the same time ([#372](https://github.com/ecorkran/squadron/issues/372)). Two repeats run one after the other, so the review takes about twice as long.
- `repeat` above 2, and `repeat` together with `combs`. Each is refused when the recipe loads (D1).
- Dedupe across two different reviewers. It is not measured, so `dedupe` is refused on any recipe but one reviewer run twice (D3). The 437 plan entry pointed that merge at this slice; the plan now says it is not planned.
- Merging NOTE and PASS findings. Only CONCERN and FAIL findings go to the dedupe stage, so a NOTE both runs raised appears twice.
- The case-set benchmark with a `repeat` or `dedupe` recipe. Its commands refuse them with a message (D9).
- The vote filter and the comparison report, cut from the plan entry on 20261123.
- Carrying 438's `conflicts_with` through a merge. 438 adds the field and that rule (D6).
- A timeout on recipe stage calls (D7).

## Dependencies

### Prerequisites

- Slice 430 (recipes, stage records) and slice 434 (recipe reviews in pipelines and `sq review`), both complete.
- The dedupe check of 2026-11-29 (`project-documents/user/reference/review-recall-results/20261129-dedupe/README.md`), which chose the method (D4).

### Interfaces Required

- `Recipe`, `ReviewerOptions`, `RequiredStage` and `required_stages` (`src/squadron/recipes/recipe.py`), and `recipe_hash` (`src/squadron/recipes/recipe_record.py`).
- The stage loop and `RecipeReviewCall` (`src/squadron/recipes/recipe_runner.py`), the merge (`src/squadron/recipes/recipe_merge.py`), `RecipeStageResult` and `RecipeProgress.complete` (`src/squadron/recipes/recipe_outcome.py`), and `recipe_review_request` (`src/squadron/recipes/recipe_review.py`).
- `StageKind`, `RecipeStage` and `RecipeReview` (`src/squadron/metrology/recall_run_models.py`, `recipe_review_models.py`).
- The three places that list a recipe's member aliases: `check_recipe_members` (`src/squadron/recipes/model_ref.py`), `planned_stages` and `plan_recipe` (`src/squadron/recipes/stage_config.py`), and the review step's pre-run classification (`src/squadron/pipeline/classification.py`).
- The no-tools isolation check, `recipe_isolation_failure` (`src/squadron/pipeline/actions/review_recipe.py`).
- The real-work report (`src/squadron/benchmark/recall/real_work.py`) and the case-set scoring (`src/squadron/benchmark/recall/scoring.py`).

## Architecture

### Component Structure

Paths are under `src/squadron/`.

| Component | Change |
|---|---|
| `recipes/recipe.py` | `ReviewerOptions.repeat`; `Recipe.dedupe`, also in `Recipe.__hash__`; validation (D1, D3); `RequiredStage` gains a repeat number that defaults to 1; `required_stages` yields one review stage per repeat and one dedupe stage |
| `recipes/recipe_record.py` | `repeat` and `dedupe` enter `recipe_hash` only when set (D9); `_record_stage` copies the repeat number and the groups |
| `recipes/dedupe.py` (new) | Renders the findings for the prompt, parses the reply into groups, validates them, and merges each group into one finding. No provider code |
| `data/templates/dedupe.yaml` (new) | The system text and the instructions of the measured prompt (D5) |
| `review/review_client.py` and the template model | A `groups` output kind, for which the system prompt is the template's text alone (D5) |
| `recipes/stage_config.py` | `planned_stages` gets a dedupe branch, and `plan_recipe` resolves the dedupe alias's model before the first call (D3) |
| `recipes/model_ref.py` | `check_recipe_members` checks the dedupe alias; `repeat` and `dedupe` are accepted on any review that accepts a recipe |
| `pipeline/classification.py`, `pipeline/actions/review_recipe.py` | The recipe's member list and the no-tools isolation check include the dedupe alias |
| `recipes/recipe_runner.py`, `recipes/recipe_review.py` | `RecipeReviewCall` gains an optional `dedupe_call`, built once in `recipe_review_request`; the runner runs each repeat as its own stage, then the dedupe stage |
| `recipes/recipe_outcome.py` | `RecipeStageResult` carries the repeat number and the groups, and its label names the run; `complete` follows D7 |
| `recipes/recipe_merge.py` | The stage table shows each repeat and the dedupe stage, with a dedupe branch in `_counts`; the findings list holds the merged findings |
| `metrology/recall_run_models.py`, `recipe_review_models.py` | `StageKind.DEDUPE`; a repeat number and the groups on `RecipeStage` |
| `benchmark/recall/real_work.py` | "Merged/review" and "Dedupe failed" columns (D9) |
| `benchmark/recall` run planning and case-set report | Refuse a recipe with `repeat` or `dedupe` (D9) |
| `data/recipes/haiku-xhigh-x2.yaml` (new) | The shipped recipe (D10) |
| `data/pipelines/P4.yaml`, `P5.yaml`, `P45.yaml`, `P456.yaml`, `P56.yaml` | A `first-review-model` parameter, used by the design and tasks phase steps' own review (D11) |

### Data Flow

1. The recipe loads. A reviewer with `repeat: 2` becomes two review stages with the same configuration and repeat numbers 1 and 2.
2. Each repeat runs as a review does today: its own call, its own findings and raw output in the record, and the recipe's category filter if it has one.
3. The CONCERN and FAIL findings the two runs kept are labeled and sent to the dedupe model in one call with no tools.
4. The reply is parsed into groups. Each group becomes one finding (D6). Findings in no group pass through unchanged.
5. The review file, its frontmatter and the verdict are built from the merged findings. The record keeps every stage's own findings and the groups, so what each run said is not lost.

### State Management

No new store. The recipe review record gains fields on its stages (a repeat number, the dedupe groups), all optional, so records written before this slice load unchanged. As today, the record and its raw outputs are written when the review finishes, so a review killed part-way leaves none.

A build older than this slice cannot read a record that has a `dedupe` stage; its real-work report skips that record with a warning. Accepted, with no schema bump.

## Technical Decisions

### D1 — `repeat` is a reviewer option, 1 or 2
Status: decided

`reviewer_options: { haiku-xhigh: { repeat: 2 } }`. It defaults to 1. The field is a pydantic `StrictInt`, so `true` and `"2"` are refused, as are 0 and anything above 2. The reviewer list keeps its rule that an alias appears once; a repeated reviewer is one alias run twice, with the same options each time.

The limit is 2 because that is what was measured: the grouping prompt is written for two outputs (D5). A recipe with `repeat: 2` and `combs` is refused when it loads. The real-work report pairs a comb stage with a review by reviewer name, so two repeats with combs would each be counted against both, and document reviews already refuse combs.

Rejected: listing an alias twice in `reviewers`, because every part of a recipe is keyed by alias.

### D2 — Each repeat is its own stage, told apart by a repeat number
Status: decided

`RequiredStage` and `RecipeStage` gain a repeat number, 1 for a reviewer that is not repeated. The number is part of what identifies a stage within a recipe review and part of its label ("review haiku-xhigh, 2 of 2"). It is not part of the stage's `config_key` or `entry_key`: two repeats have the same configuration by definition, and changing those keys would orphan every stored benchmark output.

### D3 — `dedupe` is a recipe key, accepted only with one reviewer run twice
Status: decided

`dedupe: haiku` names the model that groups duplicates. It is accepted only on a recipe with one reviewer and `repeat: 2`, which is the case that was measured. Any other recipe with `dedupe` is refused when it loads. The stage runs once, after both runs and their category filter, on the CONCERN and FAIL findings they kept.

A recipe may use `repeat` with no `dedupe`; the review is then the plain union.

The dedupe alias is a member of the recipe. `check_recipe_members`, the pipeline's pre-run classification and `plan_recipe` each include it, so a misspelled or unknown alias is refused before any review call is made. It also goes through the isolation check a `tools: false` reviewer does, so an alias whose provider does not honor an empty tool list is refused the same way.

The stage has its own configuration, recorded as a `tools: false` reviewer's is: the `dedupe` template's hash as its prompt identity, the alias's `tool_use` with tools withheld, its `max_output_tokens`, and the effort it sends. In the record its `reviewer` is the dedupe alias and its `chain` is empty, so its label reads "dedupe haiku".

The stage makes no call, and is recorded as OK with no groups, when only one run succeeded (D7) or when the two runs hold fewer than two CONCERN and FAIL findings between them. A comb with no findings does the same today.

### D4 — A cheap model groups the findings
Status: decided

Measured on 2026-11-29 on stored data (`20261129-dedupe/README.md`): plain `haiku` grouped the findings of `haiku-xhigh` runs 1 and 2 on 43 documents. It merged 46 of 56 pairs that hit the same keyed flaw and 0 of 81 pairs that hit different ones, and took the findings a document from 35.0 to 23.5.

Only 137 pairs could be scored, since most findings hit no keyed flaw. D6 is written so that a wrong merge between two unlabeled findings still loses nothing.

Rejected: matching by file and nearby line (it merged 31% of true duplicates, `20261122-recut/README.md`), and sentence embeddings (no similarity dependency in the repository, and the OpenAI embeddings endpoint needs an API key this project does not use).

### D5 — The dedupe call is the measured prompt, in a template
Status: decided

The prompt is the one in `20261129-dedupe/dedupe_spike.py`, moved whole into the built-in template `dedupe.yaml`: its system text and its instructions, including "when unsure, leave them apart" and the JSON shape. The template's hash therefore covers every word of it. `recipes/dedupe.py` only renders the findings below the instructions, as the script does: the label, severity, title and location, then the description with its whitespace collapsed. Run 1's findings are labeled A1, A2 and so on, and run 2's B1, B2.

The call has no tools and is not given the document. It needs no diff, so it runs on slice and tasks reviews, where combs are refused.

The model must get the measured system text and nothing more. The review path adds text to every template's system prompt (`assemble_system_prompt` in `review/review_client.py`): the instructions for writing a review, the process-steps block and, with no tools, a notice that ends "Write the review now". The measured call had none of that. `run_review_with_profile` then adds a docs-root note for a provider that reads files, and the conventions file when `review.inject_conventions` is on. So the template has a new output kind, `groups`, and for that kind the review path adds nothing: the provider gets the template's system text and the built prompt, unchanged. The comb's prompt is unchanged. The kind also skips review recovery, as the comb's does.

The template follows `comb.yaml` where the template tests require it: `setting_sources: []`, the stated reason for having no `tool_exclude_patterns`, and an entry in the template-classification test.

A changed prompt or a different default model is measured again with the stored script before it ships.

### D6 — A group becomes one finding that still names the other
Status: decided

The merged finding is the group's member with the highest severity; on a tie, the one from the lower run number, and within one run the earlier finding. It keeps that member's title, description, location and category. Its "Reviewer:" line names its run ("Reviewer: haiku-xhigh, run 1"), as every finding of a repeated reviewer does. For each other member it appends one line:

```
Also raised in run <n>: "<title>" (<location>)
```

So a wrong merge cannot hide a finding: its title and location are still in the review the writer reads, and its full text is in the record.

No field of another member is copied onto the merged finding. Slice 438 adds `conflicts_with` and the rule for carrying it through a merge, in its own slice after this one.

### D7 — A failed dedupe passes the findings through, and one failed repeat does not make the review incomplete
Status: decided

**Complete.** A recipe review is complete when every reviewer has at least one OK review stage and every comb stage is OK. Dedupe stages are not counted. `RecipeProgress.complete` computes this, so the runner, the verdict and the record all read the one value.

**Dedupe.** The stage fails on a provider error, a reply with no JSON object, a label that names no finding, a label in two groups or twice in one, a group of fewer than two labels, or a group whose labels all come from one run. The findings then reach the review unmerged, the stage table shows the failure and its reason, the record marks the stage failed with that reason, and a WARNING is logged. Every finding is present, so a review whose findings give PASS stays PASS. Any other exception is a bug: it propagates and the review aborts, as it does for any stage.

**Repeats.** One failed repeat is recorded, shown as failed in the stage table and logged at WARNING. The review is built from the run that succeeded, which is what a single review gives today, and the dedupe stage makes no call. When both repeats fail the review is incomplete, as a failed review is today.

**Hangs.** No recipe stage has a timeout today, and this slice adds none. A repeat or a dedupe call that runs long logs the existing WARNING after `review.recipe_stage_slow_s` and is not stopped.

### D8 — Dedupe cannot change the verdict
Status: decided

The verdict is computed from the merged findings, and a merged finding has the highest severity in its group, so the verdict equals the one the unmerged findings would give. A failed dedupe does not change it either (D7). A test asserts the first for every stored reply in the check.

### D9 — The case-set benchmark refuses these recipes; the real-work report counts merges
Status: decided

`sq benchmark recall run` plans one stored output per stage configuration and collapses identical stages, so it cannot hold two repeats of one reviewer in one run. The case-set report scores a recipe from those stored single-run outputs, so it would show single-run results under the recipe's name. `sq benchmark recall label` scores through the same case-set code. One check, used by all three, refuses a recipe with `repeat: 2` or with `dedupe`, naming the key. Their cases are code bugs, and this slice is for documents.

`sq benchmark recall report --real-work` gains two columns. "Merged/review" is the findings the dedupe stage removed, counted from the stage's groups and averaged over the reviews whose dedupe stage succeeded. "Dedupe failed" is the number of reviews whose dedupe stage failed, so a failure is never shown as zero merged. For a repeat recipe the existing columns (raw, not gating, kept, dropped, undecided) add both runs together, so they are counts before merging.

`recipe_hash` gains two keys, each present only when set: `repeat` in a reviewer's block when it is 2, and `dedupe`. A recipe without them hashes as before, and recipes that differ only in `repeat` or `dedupe` hash differently.

### D10 — The shipped recipe is `haiku-xhigh-x2`
Status: decided

```yaml
name: haiku-xhigh-x2
reviewers: [haiku-xhigh]
reviewer_options:
  haiku-xhigh: { repeat: 2 }
dedupe: haiku
```

It is the configuration the measurements used. A second run costs about $0.33 a review; the grouping call is one small request on plain `haiku`.

Rejected: a second, different reviewer. On the 78 flaws `haiku-xhigh` with `sonnet-high` found 67 for $0.78, against 68 for $0.66 for `haiku-xhigh` twice (`RESULTS.md`, section 23). Section 22 found that four different cheap reviewers beat three runs of one (32 of 39 material flaws against 28). That recipe needs nothing from this slice; this slice ships the repeat the plan entry asks for, which is the cheapest of the sets section 23 measured.

### D11 — The recipe is the default for a document's first review only
Status: decided

Project Manager, 20261129. `P4`, `P5`, `P45`, `P456` and `P56` gain a `first-review-model` parameter, defaulting to `haiku-xhigh-x2`. The design and tasks phase steps' own review uses it. The revise loop's reviews stay on `review-model` (`haiku-xhigh`). This is #402's proposal ("review twice and merge on the first pass"): the first review is where a missed flaw costs a round. It costs about $0.33 more for each design and each task file.

Someone who wants one reviewer for every review sets both parameters. Unchanged: code review steps, the batch pipelines (`slices-plan`, `tasks-plan`), `P2`'s architecture review, and `sq review <doc> --max`, whose first review comes from its revise loop's review configuration. The ruling covers design and task files in the five pipelines, and #402's loop evidence is from design and task loops.

`pipeline.max_cost_usd` is checked after each action, so a review can pass the cap by up to one review's cost, as it can today. With the recipe that is about $0.66 and the grouping call, where one review is about $0.33. Accepted; the review action is not given a remaining budget.

This changes production reviews beyond what 420's 20261118 amendment listed. The architecture's Amendment (20261129) records it.

Rejected: the recipe on every round (no data that later rounds need it), and no default (the feature would change nothing until someone opted in).

## Implementation Details

### API Contracts

Recipe file keys added:

```yaml
reviewer_options:
  <alias>: { repeat: <1 or 2> }   # beside tools and rules
dedupe: <alias>
```

The dedupe model's reply. As in the measured script, the text from the first `{` to the last `}` is parsed as JSON:

```json
{"groups": [["A1", "B3"], ["A4", "A6", "B2"]]}
```

A valid group has two or more different labels, each naming a finding sent, with at least one from each run, and no label is in two groups (D7). None of the 43 stored replies breaks these rules (checked 20261129). Labels are assigned by squadron for the call and do not appear in the review file.

### Database / Storage Schema

Recipe review record (`rrev-…`): `RecipeStage` gains the repeat number and, for the dedupe stage, the groups as lists of the member findings' stage and id. `StageKind` gains `dedupe`. All default so older records load. The merged count is computed from the groups; no count is stored.

## Integration Points

### Provides to Other Slices

- A recipe with one reviewer run twice can set `dedupe`. `haiku-line-pass` is not changed.
- The real-work report shows how many findings a review's dedupe removed, and how many dedupes failed.
- 438 extends the merge in `recipes/dedupe.py` to carry `conflicts_with` (D6). This slice is implemented first.

### Consumes from Other Slices

- 434's recipe review path, unchanged for recipes that set neither key.

## Success Criteria

### Functional Requirements

- A recipe with `repeat: 2` on a reviewer runs that reviewer twice. The review file's stage table has a row for each run, and the record has a stage for each with its own findings, usage and raw output.
- A recipe with `dedupe` runs one dedupe stage after both runs. The review file's findings list has each group once, with an "Also raised in run" line for each other member, and the stage table shows the stage, its model, its cost and the count before and after.
- A recipe written before this slice loads unchanged and has the same `recipe_hash`. Recipes that differ only in `repeat` or `dedupe` have different hashes.
- Each of these is refused when the recipe loads, with a message naming the key: `repeat` of 0, 3, `true` or `"2"`; `repeat: 2` with `combs`; `dedupe` on a recipe that is not one reviewer with `repeat: 2`.
- A `dedupe` alias that is unknown, or whose provider does not honor an empty tool list, is refused before any review call, by `sq review` and by the pipeline's pre-run check.
- A dedupe stage that fails leaves the findings unmerged, shows in the stage table and the record, and logs a WARNING. One test for each failure D7 lists, and one that a review whose findings give PASS stays PASS.
- The dedupe stage makes no call and is recorded as OK when the runs hold fewer than two CONCERN and FAIL findings, and when one repeat failed.
- When one repeat fails, the review holds the other run's findings, is complete, and shows the failed run in the stage table. When both fail it is incomplete.
- The verdict of a deduped review equals the verdict of its unmerged findings.
- `sq review slice <n> --model haiku-xhigh-x2` and a pipeline review step with `review-model: haiku-xhigh-x2` run the same stages and write the same review file structure.
- `sq benchmark recall run`, `sq benchmark recall label` and the case-set report refuse a recipe with `repeat: 2` or `dedupe`.
- `sq benchmark recall report --real-work` shows "Merged/review" and "Dedupe failed" for a recipe with `dedupe`. A test runs it on a record whose dedupe stage failed.

### Technical Requirements

- `ruff format`, `ruff check` and `pyright` are clean; the recipe, review and benchmark test suites pass.
- From the stored replies in `review-recall-results/20261129-dedupe/replies/` and the reading set's findings, for a checked-in sample of the cases, the production rendering, parser and merge give the same prompt text, the same groups and the same count after merging as the check's script. The system prompt sent for the dedupe call equals the script's system text, with nothing added. No model call.
- `test_document_and_code_reviews_use_separate_params` changes with D11: a document's first review uses `first-review-model` and its loop reviews use `review-model`. That replaces #390's rule that no document review uses a recipe.
- `docs/PIPELINES.md` (Recipe reviews) describes `repeat`, `dedupe`, the merged finding and the shipped recipe. CHANGELOG has a user-facing bullet.

### Integration Requirements

- One live review of a real slice design with the shipped recipe, with the two runs' finding counts, the merged count and the cost recorded in this document.
Live review, 20261129: `sq review slice 438 --model haiku-xhigh-x2 -v`. Run 1 raised 24 findings and run 2 raised 19; their 34 CONCERN and FAIL findings merged to 23 (11 groups, every group with an "Also raised in run" line), and the dedupe call did not fail. The review cost $1.62: $0.78 and $0.84 for the two runs and $0.005 for the dedupe. That is about 2.5 times the $0.33 per run that D10 and D11 assume, so a first review with this recipe can pass `pipeline.max_cost_usd` by about $1.62, not $0.66.

- `sq run <pipeline> --validate --strict` passes for `P4`, `P5`, `P45`, `P456` and `P56`. Their design and tasks phase steps review with `first-review-model`, which defaults to `haiku-xhigh-x2`; their revise loops review with `review-model`, unchanged.

### Verification Walkthrough

Run from the repository root. Step 1 calls models (about $1.60 and 15-20 minutes on 20261129); steps 2 and 3 call none.

1. Review a design with the recipe:

   ```bash
   sq review slice 438 --model haiku-xhigh-x2 -v
   ```

   Expected: the output prints `Review via sdk (provider=sdk, model=claude-haiku-5-5)` once per run, then the findings, each ending in a `Reviewer: haiku-xhigh, run 1` or `run 2` line, and a `## Recipe` section with three rows: `review haiku-xhigh, 1 of 2`, `review haiku-xhigh, 2 of 2` and `dedupe haiku`. The dedupe row's Findings cell reads `<before> → <after> findings` (20261129: `34 → 23 findings`). The command exits 2 when the verdict is FAIL. The review file is `project-documents/user/reviews/438-review.slice.pause-a-review-loop-on-a-parent-conflict.md`, with `aiModel: haiku-xhigh-x2` in its frontmatter; `grep -c "Also raised in run"` on it gives the number merged away (20261129: 11). A review with no duplicates has no such lines and is not a failure. A failed dedupe shows `not merged` in its row and a `- Failed stage dedupe haiku: <reason>` line, and every finding is listed.

2. Read what the runs said and what was merged:

   ```bash
   sq benchmark recall report --real-work
   ```

   Expected: a `haiku-xhigh-x2 [<hash>]` row. Its "Raw findings/review" and "Kept/review" are both runs' CONCERN and FAIL findings together (20261129: 34.0), "Merged/review" is what dedupe removed (11.0), and "Dedupe failed" is 0. Recipes without a dedupe stage show `—` in both new columns.

3. Validate the pipelines that use the new parameter:

   ```bash
   for p in P4 P5 P45 P456 P56; do sq run $p --validate --strict; done
   ```

   Expected: each validates and exits 0 without starting a run.

## Risk Assessment

### Technical Risks

- Wrong merges between findings the labels cannot score. Measured wrong merges are 0 of 81, but the scored pairs are a small share of the findings (D4).
- The writer gets about a third more findings on the first pass than today (23.5 against 17.6), most of them CONCERNs. The plan's precondition was met for FAIL findings only: the share of CONCERN findings that are real is still not measured. Nothing in this slice waits on it, and whether the extra findings shorten loops is not measured either.

### Mitigation Strategies

- A merged finding still names every member (D6), so a wrong merge loses no title or location.
- The real-work report shows merged counts per review, and each run's own findings stay in the record, so a bad merge can be found afterwards.
- D11 limits the recipe to the first review, where the data says the missed flaws are.
