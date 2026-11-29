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

One review of a design or task file finds only some of its flaws. In the labeling of [#402](https://github.com/ecorkran/squadron/issues/402), 32 of the 36 FAIL findings raised after a document's first review were already in the first draft: the first review missed them, a later round found them, and the loop ran out of rounds. On the stored reviews, a second `haiku-xhigh` run on a document finds 68 of 78 keyed flaws against 57 to 62 for one run (`review-recall-results/RESULTS.md`, sections 22 and 23).

Running the reviewer twice on the first pass puts more of those flaws in front of the writer at once. Two runs also say many of the same things: two runs raise 35.0 CONCERN and FAIL findings a document, and about a third of those repeat a finding from the other run.

This slice lets a recipe run one reviewer more than once and merge the duplicate findings before the review is written. It ships a recipe that runs `haiku-xhigh` twice on a document.

## Value

User-facing. A design or tasks review can run its reviewer twice and give the writer one list with each defect stated once. On the stored data that is 23.5 findings a document in place of 35.0, with the flaws either run found.

## Technical Scope

Included:

- `repeat` as a reviewer option in a recipe file.
- `dedupe` as a recipe key naming the model that groups duplicate findings, and the stage that runs it.
- The merged finding, the review file's stage table, the recipe review record, and the real-work report's count of merged findings.
- A shipped recipe, `haiku-xhigh-x2`.
- A `first-review-model` parameter on `P4`, `P5`, `P45`, `P456` and `P56`, defaulting to the recipe (D11).
- `docs/PIPELINES.md` (Recipe reviews) and a CHANGELOG bullet.

Excluded:

- Running a recipe's reviewers at the same time ([#372](https://github.com/ecorkran/squadron/issues/372)). Two repeats run one after the other, so the review takes about twice as long.
- `sq benchmark recall run` with a `repeat` or `dedupe` recipe. It refuses them with a message (D9).
- The vote filter and the comparison report, cut from the plan entry on 20261123.
- Merging NOTE and PASS findings. Only CONCERN and FAIL findings go to the dedupe stage.

## Dependencies

### Prerequisites

- Slice 430 (recipes, stage records) and slice 434 (recipe reviews in pipelines and `sq review`), both complete.
- The dedupe check of 2026-11-29 (`project-documents/user/reference/review-recall-results/20261129-dedupe/README.md`), which chose the method (D4).

### Interfaces Required

- `Recipe`, `ReviewerOptions` and `required_stages` (`src/squadron/recipes/recipe.py`), and `recipe_hash` (`src/squadron/recipes/recipe_record.py`).
- The stage loop in `src/squadron/recipes/recipe_runner.py` and the merge in `src/squadron/recipes/recipe_merge.py`.
- `StageKind`, `RecipeStage` and `RecipeReview` (`src/squadron/metrology/recall_run_models.py`, `recipe_review_models.py`).
- `validate_recipe_review` (`src/squadron/recipes/model_ref.py`).
- The real-work report (`src/squadron/benchmark/recall/real_work.py`).

## Architecture

### Component Structure

| Component | Change |
|---|---|
| `recipes/recipe.py` | `ReviewerOptions.repeat`; `Recipe.dedupe`; validation; `required_stages` yields one review stage per repeat and one dedupe stage |
| `recipes/recipe_record.py` | `repeat` and `dedupe` enter `recipe_hash` only when set, so existing recipes hash as before |
| `recipes/dedupe.py` (new) | Builds the grouping prompt, parses the reply into groups, validates them, and merges each group into one finding. No provider code |
| `recipes/recipe_runner.py` | Runs each repeat as its own stage, then the dedupe stage over the kept findings of all reviewers |
| `recipes/recipe_merge.py` | The stage table shows each repeat and the dedupe stage; the findings list holds the merged findings |
| `metrology/recall_run_models.py`, `recipe_review_models.py` | `StageKind.DEDUPE`; a repeat number and the groups on `RecipeStage` |
| `recipes/model_ref.py` | Accepts `repeat` and `dedupe` on any review that accepts a recipe |
| `benchmark/recall/real_work.py` | A "Merged/review" column |
| `benchmark/recall` run planning | Refuses a recipe with `repeat` or `dedupe` (D9) |
| `data/recipes/haiku-xhigh-x2.yaml` (new) | The shipped recipe (D10) |
| `data/pipelines/P4.yaml`, `P5.yaml`, `P45.yaml`, `P456.yaml`, `P56.yaml` | A `first-review-model` parameter, used by the design and tasks phase steps' own review (D11) |

### Data Flow

1. The recipe loads. A reviewer with `repeat: 2` becomes two review stages with the same configuration and repeat numbers 1 and 2.
2. Each repeat runs as a review does today: its own call, its own stored raw output, its own comb chain or category filter if the recipe has one.
3. The CONCERN and FAIL findings every reviewer kept are labeled and sent to the dedupe model in one call with no tools.
4. The reply is parsed into groups. Each group becomes one finding (D6). Findings in no group pass through unchanged.
5. The review file, its frontmatter and the verdict are built from the merged findings. The record keeps every stage's own findings and the groups, so what each run said is not lost.

### State Management

No new store. The recipe review record gains fields on its stages (a repeat number, the dedupe groups), all optional, so records written before this slice load unchanged.

## Technical Decisions

### D1 — `repeat` is a reviewer option
Status: decided

`reviewer_options: { haiku-xhigh: { repeat: 2 } }`. It defaults to 1 and must be at least 1. The reviewer list keeps its rule that an alias appears once; a repeated reviewer is one alias run several times, with the same options each time.

Rejected: listing an alias twice in `reviewers`. Every part of a recipe is keyed by alias (options, models, stage labels), and two entries for one alias would need all of them changed.

### D2 — Each repeat is its own stage, told apart by a repeat number
Status: decided

`RequiredStage` and `RecipeStage` gain a repeat number, 1 for a reviewer that is not repeated. The number is part of what identifies a stage within a recipe review and part of its label ("review haiku-xhigh, 2 of 2"). It is not part of the stage's `config_key` or `entry_key`: two repeats have the same configuration by definition, and changing those keys would orphan every stored benchmark output.

### D3 — `dedupe` is a recipe key and runs once, over all reviewers
Status: decided

`dedupe: haiku` names the model that groups duplicates. The stage runs once, after every reviewer and its combs or category filter, on the CONCERN and FAIL findings they kept. It covers duplicates between different reviewers as well as between repeats, which the plan left to this slice (437, "Not in this slice").

A recipe may use `repeat` with no `dedupe`; the review is then the plain union. A recipe with `dedupe` and only one review output (one reviewer, no repeat) is refused when it loads, because there is nothing to merge.

### D4 — A cheap model groups the findings
Status: decided

Measured on 2026-11-29 on stored data: `haiku-xhigh` runs 1 and 2 on 43 documents, 1,505 findings, plain `haiku` asked to group findings one fix would settle.

| | Result |
|---|---|
| Pairs that hit the same keyed flaw, merged | 46 of 56 (82%) |
| Pairs that hit different keyed flaws, merged | 0 of 81 |
| Findings a document | 35.0 before, 23.5 after |

Rejected: matching by file and nearby line, which merged 31% of true duplicates in documents (`20261122-recut/README.md`). Rejected: sentence embeddings. The repository has no similarity dependency, and the OpenAI embeddings endpoint needs an API key, which this project does not use.

Only 137 pairs could be scored, since most findings hit no keyed flaw. D6 is written so that a wrong merge between two unlabeled findings still loses nothing.

### D5 — The dedupe call sees finding text only
Status: decided

The prompt is the one measured: each finding's label, severity, title, location and whole description, and the instruction that two findings are the same defect only when one fix settles both. The call has no tools and is not given the document. It needs no diff, so it runs on slice and tasks reviews, where combs are refused.

A changed prompt or a different default model is measured again with the stored script before it ships.

### D6 — A group becomes one finding that still names the others
Status: decided

The merged finding is the group's member with the highest severity; on a tie, the earliest in recipe order and then the lowest repeat number. It keeps that member's title, description, location and category. For each other member it appends one line: the reviewer, the repeat number, the title and the location. If any member has `conflicts_with` (slice 438), the merged finding has it.

So a wrong merge cannot hide a finding: its title and location are still in the review the writer reads, and its full text is in the record.

### D7 — A failed dedupe passes the findings through
Status: decided

A provider error, a reply with no parseable groups, a label that names no finding, or a finding named in two groups each fail the stage. The findings then reach the review unmerged, the stage table shows the failure and its reason, and the record marks the stage as it marks a failed comb. A WARNING is logged. The review is not incomplete for it: every finding is present.

### D8 — Dedupe cannot change the verdict
Status: decided

The verdict is computed from the merged findings, and a merged finding has the highest severity in its group, so the verdict equals the one the unmerged findings would give. A test asserts this for every stored reply in the check.

### D9 — The case-set benchmark refuses these recipes; the real-work report counts merges
Status: decided

`sq benchmark recall run` plans one stored output per stage configuration and collapses identical stages, so it cannot hold two repeats of one reviewer in one run. It refuses a recipe with `repeat` above 1 or with `dedupe`, naming the key. Its cases are code bugs, and this slice is for documents.

`sq benchmark recall report --real-work` gains "Merged/review": the findings the dedupe stage removed, beside the existing raw and kept counts. Because `repeat` and `dedupe` enter `recipe_hash`, a repeat recipe is its own row.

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

### D11 — The recipe is the default for a document's first review only
Status: decided

Project Manager, 20261129. `P4`, `P5`, `P45`, `P456` and `P56` gain a `first-review-model` parameter, defaulting to `haiku-xhigh-x2`. The design and tasks phase steps' own review uses it. The revise loop's reviews stay on `review-model` (`haiku-xhigh`). This is #402's proposal ("review twice and merge on the first pass"): the first review is where a missed flaw costs a round. It costs about $0.33 more for each design and each task file.

Someone who wants one reviewer for every review sets both parameters. Code review steps and the batch pipelines (`slices-plan`, `tasks-plan`) are unchanged.

Rejected: the recipe on every round (about $0.33 more on each of up to three reviews a document, with no data that later rounds need it), and no default (the feature would change nothing until someone opted in).

## Implementation Details

### API Contracts

Recipe file keys added:

```yaml
reviewer_options:
  <alias>: { repeat: <int, at least 1> }   # beside tools and rules
dedupe: <alias>
```

The dedupe model's reply, parsed leniently (JSON anywhere in the reply, any whitespace):

```json
{"groups": [["A1", "B3"], ["A4", "A6", "B2"]]}
```

Labels are assigned by squadron for the call and mapped back to findings; they do not appear in the review file.

### Database / Storage Schema

Recipe review record (`rrev-…`): `RecipeStage` gains the repeat number and, for the dedupe stage, the groups as lists of the member findings' stage and id. `StageKind` gains `dedupe`. All default so older records load.

## Integration Points

### Provides to Other Slices

- Any recipe, for documents or code, can set `dedupe`. `haiku-line-pass` is not changed.
- The real-work report shows how many findings a review's dedupe removed.

### Consumes from Other Slices

- 438: `conflicts_with` on a finding, kept through the merge (D6). If 438 is not merged first, the field does not exist yet and that clause is added with 438.
- 434's recipe review path, unchanged for recipes that set neither key.

## Success Criteria

### Functional Requirements

- A recipe with `repeat: 2` on a reviewer runs that reviewer twice. The review file's stage table has a row for each run, and the record has a stage for each with its own findings, usage and raw output.
- A recipe with `dedupe` runs one dedupe stage after all reviewers. The review file's findings list has each group once, with the other members named under it, and the stage table shows the stage, its model, its cost and the count before and after.
- A recipe written before this slice loads unchanged and has the same `recipe_hash`.
- `repeat: 0`, a non-integer `repeat`, and `dedupe` on a recipe with one review output are refused when the recipe loads, each with a message naming the key.
- A dedupe stage that fails (provider error, unparseable reply, unknown label, a finding in two groups) leaves the findings unmerged, shows in the stage table and the record, and logs a WARNING. One test per case.
- The verdict of a deduped review equals the verdict of its unmerged findings.
- `sq review slice <n> --model haiku-xhigh-x2` and a pipeline review step with `review-model: haiku-xhigh-x2` run the same stages and write the same review file structure.
- `sq benchmark recall run` refuses a recipe with `repeat` above 1 or `dedupe`.
- `sq benchmark recall report --real-work` shows "Merged/review" for a recipe with `dedupe`.

### Technical Requirements

- `ruff format`, `ruff check` and `pyright` are clean; the recipe, review and benchmark test suites pass.
- From the stored replies in `review-recall-results/20261129-dedupe/replies/` and the reading set's findings, for a checked-in sample of the cases, the production parser and merge give the same groups and the same count after merging as the check's script. No model call.
- `docs/PIPELINES.md` (Recipe reviews) describes `repeat`, `dedupe`, the merged finding and the shipped recipe. CHANGELOG has a user-facing bullet.

### Integration Requirements

- One live review of a real slice design with the shipped recipe, with the two runs' finding counts, the merged count and the cost recorded in this document.
- `P4`, `P5`, `P45`, `P456` and `P56` validate with `--strict`. Their design and tasks phase steps review with `first-review-model`, which defaults to `haiku-xhigh-x2`; their revise loops review with `review-model`, unchanged.

### Verification Walkthrough

1. Review a design with the recipe:

   ```bash
   sq review slice 438 --model haiku-xhigh-x2 -v
   ```

   Expected: the output names three stages (two reviews, one dedupe). The review file's `## Recipe` table has those three rows, and `## Findings` has findings with "also raised" lines under the merged ones.

2. Read what each run said and what was merged:

   ```bash
   sq benchmark recall report --real-work
   ```

   Expected: a row for `haiku-xhigh-x2` with raw findings a review, merged a review and cost.

3. Score the method again from the stored replies, with no model call, using the command at the end of `project-documents/user/reference/review-recall-results/20261129-dedupe/README.md`. Expected: 46 of 56 same-flaw pairs merged, 0 of 81 different-flaw pairs merged.

4. The failed-dedupe path has no live command. The tests for a failed dedupe stage (Functional Requirements) show the review with every finding unmerged and the failed row in the stage table.

## Risk Assessment

### Technical Risks

- Wrong merges between findings the labels cannot score. Measured wrong merges are 0 of 81, but 137 scored pairs is a small share of the findings.
- The writer gets about a third more findings on the first pass than today (23.5 against 17.6). Whether that shortens loops is not measured.

### Mitigation Strategies

- A merged finding still names every member (D6), so a wrong merge loses no title or location.
- The real-work report shows merged counts per review, and each run's own findings stay in the record, so a bad merge can be found afterwards.
- D11 limits the recipe to the first review, where the data says the missed flaws are.

## Implementation Notes

### Development Approach

1. Recipe schema, validation, `recipe_hash`, `required_stages`, with tests.
2. The dedupe module: prompt, lenient parser, group validation, merge. Test it from the stored replies.
3. The runner and the record: repeat stages, the dedupe stage, its failures.
4. The review file and the real-work report.
5. The benchmark refusal, the shipped recipe, docs.
6. The pipeline parameter, then the live review.

### Special Considerations

- The dedupe prompt is evidence. It is copied from the stored script, and a change to it is measured again before it ships (D5).
- A parser test uses real replies from `20261129-dedupe/replies/`, not a hand-written one.
