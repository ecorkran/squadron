---
docType: slice-design
slice: repeated-reviewers-and-finding-dedupe
project: squadron
parent: user/architecture/420-slices.model-benchmark.md
dependencies: [430, 434]
interfaces: []
dateCreated: 20261129
dateUpdated: 20261129
status: not_started
---

# Slice Design: repeated-reviewers-and-finding-dedupe

## Overview

One review of a design or task file finds only some of its flaws. In the labeling of [#402](https://github.com/ecorkran/squadron/issues/402), 32 of the 36 FAIL findings raised after a document's first review were already in the first draft: the first review missed them, a later round found them, and the loop ran out of rounds. On the stored reviews, two `haiku-xhigh` runs on a document together find 68 of 78 keyed flaws, against 57 to 62 for one run (`review-recall-results/RESULTS.md`, sections 22 and 23).

Running the reviewer twice on the first pass puts more of those flaws in front of the writer at once. Two runs also say many of the same things: about a third of their CONCERN and FAIL findings repeat a finding from the other run (D4).

This slice lets a recipe run one reviewer twice and merge the duplicate findings before the review is written. It ships a recipe that runs `haiku-xhigh` twice on a document.

## Value

User-facing. A design or tasks review can run its reviewer twice and give the writer one list with each defect stated once, holding the flaws either run found. D4 has the counts.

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
- `repeat` above 2, `repeat` together with `combs`, and `dedupe` over more than two review outputs. Each is refused when the recipe loads (D1, D3).
- The case-set benchmark with a `repeat` or `dedupe` recipe. `sq benchmark recall run` and the case-set report refuse them with a message (D9).
- The vote filter and the comparison report, cut from the plan entry on 20261123.
- Merging NOTE and PASS findings. Only CONCERN and FAIL findings go to the dedupe stage.
- Carrying 438's `conflicts_with` through a merge. 438 adds the field and that rule (D6).

## Dependencies

### Prerequisites

- Slice 430 (recipes, stage records) and slice 434 (recipe reviews in pipelines and `sq review`), both complete.
- The dedupe check of 2026-11-29 (`project-documents/user/reference/review-recall-results/20261129-dedupe/README.md`), which chose the method (D4).

### Interfaces Required

- `Recipe`, `ReviewerOptions` and `required_stages` (`src/squadron/recipes/recipe.py`), and `recipe_hash` (`src/squadron/recipes/recipe_record.py`).
- The stage loop in `src/squadron/recipes/recipe_runner.py`, the merge in `src/squadron/recipes/recipe_merge.py`, and `RecipeProgress.complete` (`src/squadron/recipes/recipe_outcome.py`).
- `StageKind`, `RecipeStage` and `RecipeReview` (`src/squadron/metrology/recall_run_models.py`, `recipe_review_models.py`).
- The three places that list a recipe's member aliases: `check_recipe_members` (`src/squadron/recipes/model_ref.py`), `planned_stages` and `plan_recipe` (`src/squadron/recipes/stage_config.py`), and the review step's pre-run classification (`src/squadron/pipeline/classification.py`).
- The real-work report (`src/squadron/benchmark/recall/real_work.py`) and the case-set scoring (`src/squadron/benchmark/recall/scoring.py`).

## Architecture

### Component Structure

Paths are under `src/squadron/`.

| Component | Change |
|---|---|
| `recipes/recipe.py` | `ReviewerOptions.repeat`; `Recipe.dedupe`; validation (D1, D3); `required_stages` yields one review stage per repeat and one dedupe stage |
| `recipes/recipe_record.py` | `repeat` and `dedupe` enter `recipe_hash` only when set (D9) |
| `recipes/dedupe.py` (new) | Builds the grouping prompt, parses the reply into groups, validates them, and merges each group into one finding. No provider code |
| `recipes/stage_config.py` | The dedupe stage gets its own config, and `plan_recipe` resolves the dedupe alias's model before the first call (D3) |
| `recipes/model_ref.py` | `check_recipe_members` checks the dedupe alias; `repeat` and `dedupe` are accepted on any review that accepts a recipe |
| `pipeline/classification.py` | The recipe's member list includes the dedupe alias |
| `recipes/recipe_runner.py` | Runs each repeat as its own stage, then the dedupe stage over the kept findings of both outputs |
| `recipes/recipe_outcome.py` | `complete` follows D7 |
| `recipes/recipe_merge.py` | The stage table shows each repeat and the dedupe stage, with a dedupe branch in `_counts`; the findings list holds the merged findings |
| `metrology/recall_run_models.py`, `recipe_review_models.py` | `StageKind.DEDUPE`; a repeat number and the groups on `RecipeStage` |
| `benchmark/recall/real_work.py` | "Merged/review" and "Dedupe failed" columns (D9) |
| `benchmark/recall` run planning and case-set report | Refuse a recipe with `repeat` or `dedupe` (D9) |
| `data/recipes/haiku-xhigh-x2.yaml` (new) | The shipped recipe (D10) |
| `data/pipelines/P4.yaml`, `P5.yaml`, `P45.yaml`, `P456.yaml`, `P56.yaml` | A `first-review-model` parameter, used by the design and tasks phase steps' own review (D11) |

### Data Flow

1. The recipe loads. A reviewer with `repeat: 2` becomes two review stages with the same configuration and repeat numbers 1 and 2.
2. Each repeat runs as a review does today: its own call, its own stored raw output, and the recipe's category filter if it has one.
3. The CONCERN and FAIL findings the two outputs kept are labeled and sent to the dedupe model in one call with no tools.
4. The reply is parsed into groups. Each group becomes one finding (D6). Findings in no group pass through unchanged.
5. The review file, its frontmatter and the verdict are built from the merged findings. The record keeps every stage's own findings and the groups, so what each run said is not lost.

### State Management

No new store. The recipe review record gains fields on its stages (a repeat number, the dedupe groups), all optional, so records written before this slice load unchanged.

## Technical Decisions

### D1 — `repeat` is a reviewer option, 1 or 2
Status: decided

`reviewer_options: { haiku-xhigh: { repeat: 2 } }`. It defaults to 1. It is a strict integer: `true` and `"2"` are refused, as are 0 and anything above 2. The reviewer list keeps its rule that an alias appears once; a repeated reviewer is one alias run twice, with the same options each time.

The limit is 2 because that is what was measured: the grouping prompt is written for two outputs (D5). A recipe with `repeat: 2` and `combs` is refused when it loads. The real-work report pairs a comb stage with a review by reviewer name, so two repeats with combs would each be counted against both, and document reviews already refuse combs.

Rejected: listing an alias twice in `reviewers`. Every part of a recipe is keyed by alias (options, models, stage labels), and two entries for one alias would need all of them changed.

### D2 — Each repeat is its own stage, told apart by a repeat number
Status: decided

`RequiredStage` and `RecipeStage` gain a repeat number, 1 for a reviewer that is not repeated. The number is part of what identifies a stage within a recipe review and part of its label ("review haiku-xhigh, 2 of 2"). It is not part of the stage's `config_key` or `entry_key`: two repeats have the same configuration by definition, and changing those keys would orphan every stored benchmark output.

### D3 — `dedupe` is a recipe key and runs once, over exactly two review outputs
Status: decided

`dedupe: haiku` names the model that groups duplicates. The recipe must have exactly two review outputs: one reviewer with `repeat: 2`, or two reviewers. Any other count is refused when the recipe loads. The stage runs once, after both outputs and their category filter, on the CONCERN and FAIL findings they kept. Two different reviewers are allowed because the plan left that merge to this slice (437, "Not in this slice"); D4 says what is measured.

A recipe may use `repeat` with no `dedupe`; the review is then the plain union.

The dedupe alias is a member of the recipe. `check_recipe_members`, the pipeline's pre-run classification and `plan_recipe` each include it, so a misspelled or unknown alias is refused before any review call is made.

The stage has its own configuration, recorded as any stage's is: a built-in `dedupe` template whose hash is its prompt identity, `tool_use: false`, the dedupe alias's `max_output_tokens`, and the effort the alias sends. In the record its `reviewer` is the dedupe alias and its `chain` is empty, so its label reads "dedupe haiku".

When the two outputs hold fewer than two CONCERN and FAIL findings between them, the stage makes no call and is recorded as OK with no groups, as a comb with no findings is today.

### D4 — A cheap model groups the findings
Status: decided

Measured on 2026-11-29 on stored data: `haiku-xhigh` runs 1 and 2 on 43 documents, 1,505 findings, plain `haiku` asked to group findings one fix would settle.

| | Result |
|---|---|
| Pairs that hit the same keyed flaw, merged | 46 of 56 (82%) |
| Pairs that hit different keyed flaws, merged | 0 of 81 |
| Findings a document | 35.0 before, 23.5 after |

Only 137 pairs could be scored, since most findings hit no keyed flaw. D6 is written so that a wrong merge between two unlabeled findings still loses nothing.

Not measured: two different reviewers, and code reviews. No shipped recipe uses either, and D5's rule applies before one does.

Rejected: matching by file and nearby line, which merged 31% of true duplicates in documents (`20261122-recut/README.md`). Rejected: sentence embeddings. The repository has no similarity dependency, and the OpenAI embeddings endpoint needs an API key, which this project does not use.

### D5 — The dedupe call sees finding text only
Status: decided

The prompt is the one measured: each finding's label, severity, title, location and whole description, and the instruction that two findings are the same defect only when one fix settles both. Findings of the first output are labeled A1, A2 and so on, and those of the second B1, B2; the first output is the earlier in recipe order, then the lower repeat number. The call has no tools and is not given the document. It needs no diff, so it runs on slice and tasks reviews, where combs are refused.

A changed prompt, a different default model, or a recipe that dedupes across two different reviewers or on code is measured with the stored script before it ships.

### D6 — A group becomes one finding that still names the others
Status: decided

The merged finding is the group's member with the highest severity; on a tie, the earliest in recipe order and then the lowest repeat number. It keeps that member's title, description, location and category. For each other member it appends one line:

```
Also raised: <reviewer> run <n>, "<title>" (<location>)
```

So a wrong merge cannot hide a finding: its title and location are still in the review the writer reads, and its full text is in the record.

No field of another member is copied onto the merged finding. Slice 438 adds `conflicts_with` and the rule for carrying it through a merge, in its own slice after this one.

### D7 — A failed dedupe passes the findings through, and one failed repeat does not make the review incomplete
Status: decided

**Dedupe.** A provider error, a timeout, a reply with no parseable groups, a label that names no finding, or a finding named in two groups each fail the stage. The findings then reach the review unmerged, the stage table shows the failure and its reason, the record marks the stage failed with that reason, and a WARNING is logged. A failed dedupe stage does not count toward `complete`, because every finding is present: `complete` is computed over review and comb stages only. A review whose findings give PASS stays PASS.

The dedupe call has a timeout, read from config. Any exception other than a provider error or the parse and validation failures above is a bug: it propagates and the review aborts, as it does for any stage.

**Repeats.** A reviewer is complete when at least one of its repeats succeeded. One failed repeat is recorded, shown as failed in the stage table and logged at WARNING, and the review is built from the run that succeeded, which is what a single review gives today. When both repeats fail the review is incomplete, as a failed review is today. A repeat call is a review call and is unchanged otherwise: past `slow_after_s` it logs a WARNING and is not stopped.

### D8 — Dedupe cannot change the verdict
Status: decided

The verdict is computed from the merged findings, and a merged finding has the highest severity in its group, so the verdict equals the one the unmerged findings would give. A failed dedupe does not change it either (D7). A test asserts the first for every stored reply in the check.

### D9 — The case-set benchmark refuses these recipes; the real-work report counts merges
Status: decided

`sq benchmark recall run` plans one stored output per stage configuration and collapses identical stages, so it cannot hold two repeats of one reviewer in one run. The case-set report scores a recipe from those stored single-run outputs, so it would show single-run results under the recipe's name. One check, used by both, refuses a recipe with `repeat: 2` or with `dedupe`, naming the key. Their cases are code bugs, and this slice is for documents.

`sq benchmark recall report --real-work` gains two columns. "Merged/review" is the findings the dedupe stage removed, counted from the stage's groups and averaged over the reviews whose dedupe stage succeeded. "Dedupe failed" is the number of reviews whose dedupe stage failed, so a failure is never shown as zero merged.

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

Rejected: a second, different reviewer. On the same 78 flaws `haiku-xhigh` with `sonnet-high` found 67 for $0.78, against 68 for $0.66 for `haiku-xhigh` twice (`RESULTS.md`, section 23).

### D11 — The recipe is the default for a document's first review only
Status: decided

Project Manager, 20261129. `P4`, `P5`, `P45`, `P456` and `P56` gain a `first-review-model` parameter, defaulting to `haiku-xhigh-x2`. The design and tasks phase steps' own review uses it. The revise loop's reviews stay on `review-model` (`haiku-xhigh`). This is #402's proposal ("review twice and merge on the first pass"): the first review is where a missed flaw costs a round. It costs about $0.33 more for each design and each task file.

Someone who wants one reviewer for every review sets both parameters. Code review steps and the batch pipelines (`slices-plan`, `tasks-plan`) are unchanged.

`pipeline.max_cost_usd` is checked after each action, so a review can pass the cap by up to one review's cost, as it can today. With the recipe that is about $0.66 and the grouping call, where one review is about $0.33. Accepted; the review action is not given a remaining budget.

This changes production reviews beyond what 420's 20261118 amendment listed. The architecture's Amendment (20261129) records it.

Rejected: the recipe on every round (about $0.33 more on each of up to three reviews a document, with no data that later rounds need it), and no default (the feature would change nothing until someone opted in).

## Implementation Details

### API Contracts

Recipe file keys added:

```yaml
reviewer_options:
  <alias>: { repeat: <1 or 2> }   # beside tools and rules
dedupe: <alias>
```

The dedupe model's reply, parsed leniently (JSON anywhere in the reply, any whitespace):

```json
{"groups": [["A1", "B3"], ["A4", "A6", "B2"]]}
```

Labels are assigned by squadron for the call (D5) and mapped back to findings; they do not appear in the review file.

### Database / Storage Schema

Recipe review record (`rrev-…`): `RecipeStage` gains the repeat number and, for the dedupe stage, the groups as lists of the member findings' stage and id. `StageKind` gains `dedupe`. All default so older records load. The merged count is computed from the groups; no count is stored.

## Integration Points

### Provides to Other Slices

- A recipe with exactly two review outputs can set `dedupe`. Only two runs of one reviewer on documents is measured (D4). `haiku-line-pass` is not changed.
- The real-work report shows how many findings a review's dedupe removed, and how many dedupes failed.
- 438 extends the merge in `recipes/dedupe.py` to carry `conflicts_with` (D6). This slice is implemented first.

### Consumes from Other Slices

- 434's recipe review path, unchanged for recipes that set neither key.

## Success Criteria

### Functional Requirements

- A recipe with `repeat: 2` on a reviewer runs that reviewer twice. The review file's stage table has a row for each run, and the record has a stage for each with its own findings, usage and raw output.
- A recipe with `dedupe` runs one dedupe stage after both outputs. The review file's findings list has each group once, with an "Also raised:" line for each other member, and the stage table shows the stage, its model, its cost and the count before and after.
- A recipe written before this slice loads unchanged and has the same `recipe_hash`. Recipes that differ only in `repeat` or `dedupe` have different hashes.
- Each of these is refused when the recipe loads, with a message naming the key: `repeat` of 0, 3, `true` or `"2"`; `repeat: 2` with `combs`; `dedupe` on a recipe that does not have exactly two review outputs.
- An unknown `dedupe` alias is refused before any review call, by `sq review` and by the pipeline's pre-run check.
- A dedupe stage that fails (provider error, timeout, unparseable reply, unknown label, a finding in two groups) leaves the findings unmerged, shows in the stage table and the record, and logs a WARNING. One test per case, and one that a review whose findings give PASS stays PASS.
- With fewer than two CONCERN and FAIL findings, the dedupe stage makes no call and is recorded as OK.
- When one repeat fails, the review holds the other run's findings, is complete, and shows the failed run in the stage table. When both fail it is incomplete.
- The verdict of a deduped review equals the verdict of its unmerged findings.
- `sq review slice <n> --model haiku-xhigh-x2` and a pipeline review step with `review-model: haiku-xhigh-x2` run the same stages and write the same review file structure.
- `sq benchmark recall run` and the case-set report refuse a recipe with `repeat: 2` or `dedupe`.
- `sq benchmark recall report --real-work` shows "Merged/review" and "Dedupe failed" for a recipe with `dedupe`. A test runs it on a record whose dedupe stage failed.

### Technical Requirements

- `ruff format`, `ruff check` and `pyright` are clean; the recipe, review and benchmark test suites pass.
- From the stored replies in `review-recall-results/20261129-dedupe/replies/` and the reading set's findings, for a checked-in sample of the cases, the production parser and merge give the same groups and the same count after merging as the check's script. No model call.
- `docs/PIPELINES.md` (Recipe reviews) describes `repeat`, `dedupe`, the merged finding and the shipped recipe. CHANGELOG has a user-facing bullet.

### Integration Requirements

- One live review of a real slice design with the shipped recipe, with the two runs' finding counts, the merged count and the cost recorded in this document.
- `sq run <pipeline> --validate --strict` passes for `P4`, `P5`, `P45`, `P456` and `P56`. Their design and tasks phase steps review with `first-review-model`, which defaults to `haiku-xhigh-x2`; their revise loops review with `review-model`, unchanged.

### Verification Walkthrough

1. Review a design with the recipe:

   ```bash
   sq review slice 438 --model haiku-xhigh-x2 -v
   ```

   Expected: the output names three stages (two reviews, one dedupe). The review file's `## Recipe` table has those three rows, and `## Findings` has "Also raised:" lines under the merged findings.

2. Read what each run said and what was merged:

   ```bash
   sq benchmark recall report --real-work
   ```

   Expected: a row for `haiku-xhigh-x2` with raw findings a review, merged a review, dedupes failed and cost.

3. Validate a pipeline that uses the new parameter:

   ```bash
   sq run P4 --validate --strict
   ```

   Expected: it validates and exits without starting a run.

4. The failed-dedupe and failed-repeat paths have no live command. Their tests (Functional Requirements) show the review with every finding unmerged and the failed row in the stage table.

## Risk Assessment

### Technical Risks

- Wrong merges between findings the labels cannot score. Measured wrong merges are 0 of 81, but the scored pairs are a small share of the findings (D4).
- The writer gets about a third more findings on the first pass than today (23.5 against 17.6). Whether that shortens loops is not measured.

### Mitigation Strategies

- A merged finding still names every member (D6), so a wrong merge loses no title or location.
- The real-work report shows merged counts per review, and each run's own findings stay in the record, so a bad merge can be found afterwards.
- D11 limits the recipe to the first review, where the data says the missed flaws are.

## Implementation Notes

- The dedupe prompt is evidence. It is copied from the stored script, and a change to it is measured again before it ships (D5).
- A parser test uses real replies from `20261129-dedupe/replies/`, not a hand-written one.
