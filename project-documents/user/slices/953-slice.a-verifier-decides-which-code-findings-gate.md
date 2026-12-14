---
docType: slice-design
slice: a-verifier-decides-which-code-findings-gate
project: squadron
parent: project-documents/user/architecture/900-slices.maintenance-and-refactoring.md
dependencies:
- 434-recipe-reviews-in-pipelines
- 435-repeated-reviewers-and-finding-dedupe
- 437-line-pass-pair-as-the-code-gate
interfaces:
- 955-review-precision-from-what-happened-to-each-finding
dateCreated: 20261213
dateUpdated: 20261214
status: complete
turns: 45
promptTokens: 4479987
cachedTokens: 4261111
cacheWriteTokens: 218812
completionTokens: 63877
durationSeconds: 613.7
costUsd: 6.909344
usageRounds: 3
pricedRounds: 3
usageByModel:
  claude-fable-5-2:
    rounds: 3
    costUsd: 6.9093436
    completionTokens: 63877
revision_number: 2
---

# Slice Design: a-verifier-decides-which-code-findings-gate

## Overview

The default code gate (`haiku-line-pass`) treats every CONCERN and FAIL finding in the behavior categories as true. In `run-20261214-p6-d95ecdc4` the code review ended at CONCERNS three times, and neither gating finding of the last review held against the source. Each such finding costs a revise round and a re-review, or ends the loop at CONCERNS.

This slice adds a verifier stage to recipes. A verifier reads the changed code and answers the shipped comb's question for each finding: is the claim true, and is it a behavior defect in code the change added or changed? A finding every verifier disputes stops setting the verdict and stops going to the reviser. It stays in the review file under "Not gating" with each verifier's reason. Nothing is deleted. The stage ships in a new recipe, `haiku-line-pass-verified`, that a pipeline opts into by name. No default changes.

The Project Manager placed this slice in the maintenance plan (entry 46). It corrects a fault of the existing gate, a false finding setting the verdict, inside the recipe mechanism slices 434 to 437 built. It adds no command and no pipeline.

## Value

User-facing. A review loop spends fewer rounds on findings that are false, and a loop whose only remaining findings are false can pass.

What the stored votes predict, for haiku-xhigh's CONCERN findings in the behavior categories over 50 public PRs (`user/reference/review-recall-results/20261122-martian/e10.py`, its CONCERN block; the script was written for this design and counts `e6.py`'s inputs per finding and by severity). "Real" means the finding matches a golden comment of any type, the measure RESULTS.md uses for the 66% and 19% in D2:

| | Findings | Real | False | Not traced to a judge verdict | Share real |
|---|---|---|---|---|---|
| Sent to the verifier | 172 | 50 | 117 | 5 | 29% |
| Disputed by sol-r | 31 | 5 | 24 | 2 | 16% |
| Disputed by opus-high | 49 | 9 | 37 | 3 | 18% |
| Disputed by both | 26 | 3 | 21 | 2 | 12% |

About one finding in seven leaves the gate, and about one in eight of those is real. This is not the shipped population: it is one reviewer of the pair, one run, and it still holds the findings both reviewers raised, which D2 does not send. D8 measures the recipe itself. Effort: 3/5.

## Technical Scope

Included:

- A recipe key `verifiers` (an ordered list of aliases) and a stage kind `verify`.
- The verify stage: which findings it is sent, the call, the rule that makes a finding disputed, and failure handling.
- The review file: a "Disputed" table under "Not gating" with each verifier's reason, and verify rows in the stage table.
- The shipped recipe `haiku-line-pass-verified`.
- `sq benchmark recall run` refuses a recipe with `verifiers`; `--real-work` flags a row whose reviews have verify stages.
- The measurement of D8 on the public set and the ten original cases, recorded in `user/reference/review-recall-results/20261122-martian/RESULTS.md`.

Excluded:

- Any pipeline's default `review-model`. `haiku-line-pass` is unchanged.
- Document reviews. `verifiers` needs a diff, as combs do.
- A change to the `comb` template or to what a comb's DROP does.
- `verifiers` together with `combs`.
- Counting disputed findings on real runs. `sq benchmark recall report --real-work` still counts a disputed finding as kept, and says so on the row (D9); slice 955 reports on them from the `recipe_review` record.
- Any change to a review's JSON output. 437 D6's "JSON unchanged" holds.
- Pre-existing findings (slice 954).

## Dependencies

### Prerequisites

- Slices 434, 435 and 437 (complete): recipe reviews, the dedupe stage, the category filter and the "Not gating" table.
- The `sol-r` alias needs `OPENROUTER_API_KEY`; `opus-high` runs on the Claude subscription. Both exist in `data/models.toml`.
- For D8: the 50 benchmark sandboxes and the harness checkout that `judge.sh` drives, both under `~/.config/squadron/martian-20261122/`, and the ten original cases of `user/reference/review-recall-cases.md`. `20261122-martian/cases.json` names another copy of the sandboxes, whose directories are still there but empty, so it is repointed first (D8).

### Interfaces Required

The comb's call, template and parser, the shared stage context and the dedupe stage's groups, each named in the Component Structure table and in D1 to D4.

## Architecture

### Component Structure

| Module | Change |
|---|---|
| `metrology/recall_run_models.py` | `StageKind.VERIFY = "verify"`. |
| `recipes/recipe.py` | `Recipe.verifiers`; validation; `required_stages` adds verify stages; `member_aliases` includes them. |
| `recipes/kept_findings.py` | Pure rules: `verifiable(...)` (which findings a verifier is sent, D2) and `apply_verifier(...)` (D3). |
| `recipes/stage_run.py` | Gains `run_decision_stage`, moved from `recipe_runner._run_comb` (D3). |
| `recipes/verify_stage.py` (new) | Runs each reviewer run's verify chain after the dedupe stage; returns the reviewer outcomes with disputed findings moved out of `kept`. |
| `recipes/recipe_runner.py` | `_run_comb` calls `run_decision_stage`; `run_recipe` calls the verify stage after dedupe. |
| `recipes/recipe_outcome.py` | `ReviewerOutcome.disputed`. `RecipeProgress.complete` needs no change: it reads review and comb stages only. |
| `recipes/stage_config.py` | `stage_alias` and `planned_stages` get a VERIFY branch (D4). |
| `recipes/recipe_merge.py` | `_counts` gets a VERIFY branch; the "Disputed" table (D7). |
| `recipes/recipe_record.py` | `recipe_hash` includes `verifiers` only when set. |
| `recipes/model_ref.py` | `check_recipe_members` checks verifier aliases under the role "verifier"; `validate_recipe_review` refuses `verifiers` with no diff, in the comb refusal's words, and a verifier without tools or without its key (D5). |
| `benchmark/recall/recipe_dirs.py`, `real_work.py` | Refusal in the case-set benchmark; the real-work row flag (D9). |
| `data/recipes/haiku-line-pass-verified.yaml` (new) | The shipped recipe (D6). |

### Data Flow

1. The reviewer runs finish; each has its gating findings (CONCERN and FAIL, after the category filter).
2. The dedupe stage groups the findings both runs raised.
3. For each reviewer run, `verifiable` picks its CONCERN findings that are in no dedupe group (D2).
4. The first verifier is sent those findings, the changed-file list and the working directory, through `call_comb`. It answers KEEP or DROP per finding.
5. Each later verifier is sent only the findings every earlier verifier answered DROP (D3).
6. The findings the last verifier answered DROP are disputed. They leave `ReviewerOutcome.kept` and enter `ReviewerOutcome.disputed` with each verifier's reason.
7. `merge_recipe` builds the verdict and `ReviewResult.findings` from `kept`, as today. Disputed findings go to the "Disputed" table, and `RecipeReviewInfo.not_gating` counts them.

The verdict and the reviser read `ReviewResult.findings`, so neither sees a disputed finding. Review ingest parses the saved file. There a disputed finding is a table row, kept from reading as a finding by the `## Findings` heading and the cell escaping of 437 D6. The "Disputed" table's reason cell holds a verifier's own words, so it is escaped the same way.

### State Management

No new stored state. The `recipe_review` record already stores each stage's kind, the findings it was sent and its decisions; a verify stage is stored the same way, keyed by the reviewer's own finding ids. Which findings were disputed is derived from the record: the DROP decisions of a reviewer run's last verify stage. No per-finding mark is stored.

## Technical Decisions

### D1 — A new stage kind, not a comb with a third outcome
Status: decided

`verifiers` is a new recipe key and `verify` a new stage kind. The existing comb cannot serve:

- A comb runs inside a reviewer's chain, before dedupe. The verifier must run after dedupe to know which findings both reviewers raised (D2).
- A recipe with `combs` may not have `keep_categories` (#392) or `dedupe`. The default gate has both.
- A comb's DROP deletes the finding ("Dropped findings appear nowhere"). Changing that would change the shipped `haiku-sol-luna` recipes and every stored comb result's meaning.
- A comb chain passes KEEP forward; a verify chain passes DROP forward (D3).

The verify stage reuses the comb's call, template and parser. It answers in the comb's words, KEEP and DROP, stored as `CombVerdict`. The review file shows them as "confirmed" and "disputed"; those two display words are defined once, beside the stage-table code.

`verifiers` with `combs` is refused when the recipe loads. An empty `verifiers` list and a repeated alias are refused too.

### D2 — FAIL findings and findings both reviewers raised are never sent to a verifier
Status: decided

A verifier is sent a finding only when it is a gating CONCERN and is not in an OK dedupe group. On the stored `haiku-line-pass` run, findings that are FAIL or raised by both reviewers match a golden comment 66% of the time (60 of 91); the rest match 19% (34 of 176) and hold four of every five false findings (RESULTS.md of 20261122-martian, added 20261208). A disputed finding is real about one time in eight (Value), so moving findings out of a group that is 66% real would lose more than it saves.

Rejected: sending FAIL findings and letting a dispute lower them to CONCERN. It adds a second outcome for one severity, and the stored votes are too few to decide it: of 58 FAIL findings both verifiers disputed 3 (`e10.py`, FAIL block).

### D3 — A finding is disputed only when every verifier disputes it
Status: decided

Verifiers run in the order listed. The first is sent every verifiable finding; each later one is sent only what all earlier ones answered DROP. A finding is disputed when the last verifier answers DROP. Anything else keeps it gating: a KEEP, no decision, or a failed stage.

The rule is unanimity, with no threshold to configure. One verifier in the list is the single-verifier case. Agreement between verifiers ranks findings and does not separate them (answer `verifier_agreement`), so no count short of all is used.

- **Shared stage body.** The part of `recipe_runner._run_comb` that makes the call, handles a provider error or an unparseable answer, and records the stage moves to `stage_run.py` as `run_decision_stage(run, required, findings)`. It returns the decisions by finding id, or `None` when the stage failed. `_run_comb` applies `apply_comb` or `pass_through` to that result, as today. `verify_stage.py` applies `apply_verifier`, which returns the findings answered DROP; a failed stage gives none.
- The verify chains of the reviewer runs run one after another. `_run_chains` is unchanged.

Rejected: verifiers in parallel with a vote count. It costs every verifier on every finding and gives the same result under unanimity.

### D4 — The verifier is asked the shipped comb's question, unchanged
Status: decided

The verify call sends the `comb` template (`data/templates/comb.yaml`) byte for byte: the truth-only prompt the measurements used. Its DROP covers a wrong claim, code the change did not touch, and a point that is not a behavior defect. Plan baseline (a) names this prompt ("as the shipped comb is"), and it is the only verifier prompt that was measured, so it is sent as it is and not narrowed to the first of the three. The gate's category filter has already removed findings outside the behavior categories before a verifier is asked.

A verify stage's `RequiredStage` is `(VERIFY, reviewer, verifiers[:depth], repeat)`, the comb's shape, listed by `required_stages` after the dedupe stage. Its decisions are keyed by the reviewer's own finding ids. Two functions that branch on the stage kind must treat VERIFY as COMB, or the stage silently gets its reviewer's alias and the review template's hash:

- `stage_alias` returns `chain[-1]` for a VERIFY stage.
- `planned_stages` gives a VERIFY stage `alias_stage_config(verifier, comb_hash)`.

The verifier is not shown the diff or the reviewer's verdict. It gets the findings, the changed-file list and read-only tools in the working directory, as a comb does.

### D5 — A verifier that cannot work is refused; a call that fails leaves the review complete
Status: decided

- **Before any call.** `validate_recipe_review` refuses the recipe with a `ReviewModelError` naming the verifier, beside its other refusals, so the pipeline's pre-run check catches both of these:
  - the alias has `tool_use` false. A verifier that cannot read the code cannot check a claim;
  - the alias's profile names a key variable (`api_key_env`) and that variable is unset or empty. The check reads that variable only. It does not use the auth strategy's `is_valid()`, which accepts `OPENAI_API_KEY` as a fallback for any profile. A profile with no key variable (the SDK profiles) has nothing to check here.
- **During the run.** A provider error, a timeout or an answer with no decision line fails the verify stage. Every finding it was sent keeps gating. The review is still complete: no finding was lost and the verdict is the one the reviewers gave.

A failed stage is visible in three places: a WARNING log from `StageRun.record`, the stage's outcome in the stage table, and the "Failed stage" line under it. A stage still running after `review.recipe_stage_slow_s` logs the existing WARNING; `review.call_timeout_s` stops a hung call.

### D6 — The shipped recipe is `haiku-line-pass-verified`, with sol-r then opus-high
Status: decided

`data/recipes/haiku-line-pass-verified.yaml` is `haiku-line-pass` plus `verifiers: [sol-r, opus-high]`. A test asserts the two recipes differ only in `name` and `verifiers`. The recipe ships with the slice, whatever D8 measures: it is opt-in and no default names it (plan baseline (d)).

- sol-r alone disputes 31 findings, 5 of them real; sol-r and opus-high together dispute 26, 3 of them real (Value).
- The recorded answer says to avoid recipes ending in an opus-high comb (#389). That comb could remove a finding on its own word. Here opus-high is only asked about findings sol-r already disputed, and its KEEP puts a finding back in the gate. It can lower the number of findings moved and never raise it.
- sol-r runs first because it disputes fewer findings (31 against 49), so the second verifier is sent fewer.
- The recipe needs `OPENROUTER_API_KEY`; without it the review is refused (D5).

No pipeline's `review-model` changes. A user opts in with `review-model: haiku-line-pass-verified` or `sq review code --model haiku-line-pass-verified`.

### D7 — Disputed findings are listed with their reasons in the review file
Status: decided

- **Stage table.** A verify row's Findings cell reads `confirmed N / disputed M / undecided K`, and `N not verified` when the stage failed. Its label is `verify <reviewer> > <verifier>[ > <verifier>]`, the comb label's form. `recipe_merge._counts` gets a VERIFY branch for this; without one a verify row falls through to the comb's wording.
- **"Disputed" table.** Under the "Not gating" heading, after the category table, a second table lists each disputed finding: reviewer, category, severity, location, title, and each verifier's alias and reason. Cells are escaped as the category table's are, so no row reads as a finding. The category table is unchanged, so a recipe with no `verifiers` writes the review file it writes today.
- **Count.** `RecipeReviewInfo.not_gating` stays an int and counts both kinds, so "No gating findings; N not gating" still holds when every gating finding was disputed.

A review whose gating findings are all disputed has verdict PASS. That is the capability: the disputed findings are in the file for a person and do not hold the loop.

### D8 — The recipe is measured before the slice merges, and the result is recorded
Status: decided

The recipe is run on the 50 public PRs and on the ten original cases, from the slice branch. Results are added to `user/reference/review-recall-results/20261122-martian/RESULTS.md` as a dated section, as the 20261207 and 20261208 results were, and `ANSWERS.yaml` gains an answer holding the numbers. Whether the recipe is recommended or avoided in `recommendations.code_review` is the Project Manager's to write.

- **Which build.** The runs use the slice branch's checkout (`<checkout>/.venv/bin/sq`, an editable install), where the recipe is in `data/recipes/` and resolves by name from any directory. The installed `sq` predates the `verifiers` key and cannot load the recipe.
- **Scripts.** No script is copied. `20261122-martian/run_review.sh` gains three variables: `SQ`, the `sq` to run (unset, it is the installed path the script has today); `REVIEW_SAVE`, which writes the review's Recipe section to `out/<case>-<label>-<n>.md`; and `REVIEW_CASES`, the cases file to read (unset, `cases.json`), which `batch.py` reads too, so the ten original cases run through the same scripts. A review with no slice number is never saved as a review file, so the section is taken from what `-v` prints, at a width that wraps no row. `convert.py` gains an option that adds to an entry the rows of that file's "Disputed" table, with the cell escaping undone. Outputs go in the existing `out/` and `logs/` under a `REVIEW_LABEL`.
- **Sandboxes.** `cases.json` is repointed at the copy under `~/.config/squadron/martian-20261122/martian-work/sandbox/`, with each sandbox's own base commit. `setup.py` skips a case whose sandbox directory exists, even an empty one; it is changed to skip only a sandbox that holds the case's base commit, so that it rebuilds the rest.
- **Public set.** One run of the recipe on each sandbox. From the same 50 reviews, two harness entries are judged: the gating findings (the JSON `findings`), and those plus the disputed findings. The two differ only by the verifier, so reviewer run-to-run spread does not enter. RESULTS.md records recall and precision of both, the verify stages' cost, how many findings were sent and disputed, and every disputed finding that matched a golden comment of any type, with its severity and the verifiers' reasons.
- **Ten original cases.** The runbook's hand-run method with the same build, three runs per case. The implementing agent applies the runbook's rules to every gating and disputed finding: the hit rule against the 14 known bugs, and the `real`, `style` or `wrong` label for the rest. RESULTS.md records recall and precision with and without the disputed findings, and lists every disputed finding with the verifiers' reasons and its label. The section says the labels are an agent's and were not checked by a person, as `ANSWERS.yaml` says of the earlier grading. The runbook asks for a person; this departs from it so that the slice records what baseline (e) requires.

### D9 — The case-set benchmark refuses `verifiers`; the real-work report flags them
Status: decided

- `sq benchmark recall run` scores stored single-reviewer stages and strips `dedupe`. Without the dedupe groups, D2 cannot be applied, so the recipe it would score is not the one that ships. `load_benchmark_recipes` refuses a recipe with `verifiers`, in the existing refusal's form.
- `sq benchmark recall report --real-work` reads comb stages only, so a disputed finding counts as kept. A row whose records hold a verify stage gets the row flag `disputed counted as kept`, through the existing `RealWorkRow.flags`.

## Implementation Details

### API Contracts

Recipe file:

```yaml
name: haiku-line-pass-verified
reviewers: [haiku-xhigh, haiku]
reviewer_options:
  haiku: { tools: false, rules: line-pass.rules.md }
dedupe: haiku
keep_categories: [correctness, security-hygiene, error-handling-observability, consistency-rot, type-contract-debt]
verifiers: [sol-r, opus-high]   # optional; in order; not with combs
```

Review file, Recipe section (shape):

```
| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
| review haiku-xhigh | review | haiku-xhigh | … | ok | 6 findings | … |
| review haiku | review | haiku | … | ok | 3 findings | … |
| dedupe haiku | dedupe | haiku | … | ok | 7 → 6 findings | … |
| verify haiku-xhigh > sol-r | verify | sol-r | … | ok | confirmed 2 / disputed 1 / undecided 0 | … |
| verify haiku-xhigh > sol-r > opus-high | verify | opus-high | … | ok | confirmed 0 / disputed 1 / undecided 0 | … |

### Not gating

| Reviewer | Category | Severity | Location | Title |
| haiku | test-debt | CONCERN | tests/t.py:9 | … |

| Reviewer | Category | Severity | Location | Title | Disputed by |
| haiku-xhigh | correctness | CONCERN | src/x.py:40 | … | sol-r: …; opus-high: … |
```

### Database / Storage Schema

`RecipeStage.kind` accepts `verify`. No other field is added to the `recipe_review` record and the schema version does not change. The store is shared by every build on the machine. A build older than this slice skips a record that holds a verify stage, with one WARNING per file (`MetrologyStore._iter_records`), so its `--real-work` table leaves those reviews out.

## Integration Points

### Provides to Other Slices

- **955** can tell which findings were disputed from the `recipe_review` record's verify stages.

### Consumes from Other Slices

- 434's runner, record and merge; 435's dedupe groups; 437's category filter and "Not gating" table.

## Success Criteria

### Functional Requirements

- [x] A recipe with `verifiers` runs its verify stages after dedupe, and a finding every verifier answers DROP is absent from `ReviewResult.findings` and from the verdict.
- [x] A verifier is sent only gating CONCERN findings that are in no OK dedupe group; a FAIL finding is never sent.
- [x] The verify call sends the shipped `comb` template unchanged; a verify stage's config equals `alias_stage_config(verifier, comb_hash)`.
- [x] Each disputed finding has a row in the "Disputed" table with every verifier's reason, and the stage table has one row per verify stage with confirmed, disputed and undecided counts.
- [x] A finding a verifier did not decide, and every finding sent to a verifier whose stage failed, keeps gating.
- [x] A failed verify stage leaves the review complete, logs a WARNING and is listed under the stage table.
- [x] A recipe whose verifier has no tools, or whose profile's own key variable is unset, is refused by `validate_recipe_review` before any model call.
- [x] A recipe review's `to_dict()` keys are unchanged.
- [x] A `--real-work` row whose reviews have verify stages carries the flag `disputed counted as kept`.
- [x] `haiku-line-pass-verified` is in `data/recipes/`; no file under `data/pipelines/` changes.
- [x] `haiku-line-pass` produces the same stages, record hash and review file as before this slice.
- [x] RESULTS.md has D8's dated section: for the public set and for the ten original cases, recall and precision with and without the disputed findings, the verify cost, and each real finding moved out of the gate; `ANSWERS.yaml` has the numbers.

### Technical Requirements

- [x] `ruff format`, `ruff check` and `pyright` pass with zero errors.
- [x] The rules of D2 and D3 are tested as pure functions; the stage, merge and record paths are tested with an injected comb call.
- [x] `tests/benchmark/recall/test_recipe.py` (`SHIPPED`) and `tests/pipeline/test_classification.py` ("Known recipes:") are updated in the task that adds the recipe file: the shipped recipes include `haiku-line-pass-verified`.
- [x] `docs/PIPELINES.md` describes `verifiers` beside `keep_categories` and `dedupe`, and the CHANGELOG has an entry.

### Integration Requirements

- [x] A pipeline run with `--param review-model=haiku-line-pass-verified` completes a code review loop, and the reviser's feedback holds no disputed finding.
  - The live run passed its first review, so it had no revise round; the reviser's feedback is covered by the end-to-end tests of Task 17.

### Verification Walkthrough

Run from the slice branch's checkout with `OPENROUTER_API_KEY` set (the checkout's `.env` is enough). `uv run sq` or `.venv/bin/sq` runs the checkout's build; a bare `sq` is the installed one, which cannot load the recipe until a release carries it. Run 2026-12-14.

1. A verified review on a real change:
   ```bash
   .venv/bin/sq review code --commit a16d35cf --model haiku-line-pass-verified -v
   ```
   `--diff HEAD~1` works too when `HEAD~1` changes code. With no slice number nothing is saved (the command says `Review not saved: no slice identifier.`); `-v` prints the Recipe section, wrapped to the terminal's width. It exited 0 with verdict CONCERNS and this stage table:

   | Stage | Outcome | Findings | Cost |
   |---|---|---|---|
   | review haiku-xhigh | ok | 3 findings | $0.0289 |
   | review haiku | ok | 1 findings | $0.0051 |
   | dedupe haiku | ok | 3 → 3 findings | $0.0007 |
   | verify haiku-xhigh > sol-r | ok | confirmed 2 / disputed 0 / undecided 0 | $0.0074 |
   | verify haiku-xhigh > sol-r > opus-high | ok | confirmed 0 / disputed 0 / undecided 0 | — |
   | verify haiku > sol-r | ok | confirmed 1 / disputed 0 / undecided 0 | $0.0066 |
   | verify haiku > sol-r > opus-high | ok | confirmed 0 / disputed 0 / undecided 0 | — |

   A second verifier row reads all zeros with no cost when the first disputed nothing. A "Disputed" table appears only when a finding is disputed, so this run has none. The `dedupe` and `comb` stages log `No '## Findings' heading located` and `produced no usable '## Summary' verdict` warnings. They answer in their own line format, so the warnings are expected.
2. In a pipeline, in a scratch git repository that holds a planted bug and a committed issue text file:
   ```bash
   cd <scratch> && set -a && . <checkout>/.env && set +a
   <checkout>/.venv/bin/sq run fix-reviewed 1 --param issue-file=issue.md \
     --param commit-to=current --param review-model=haiku-line-pass-verified --max-cost 5
   ```
   The issue number is the target argument: `--param issue=1` is refused with `requires a 'issue' argument`. Output (run `run-20261214-fix-reviewed-ab9d99da`):
   ```
   Pipeline 'fix-reviewed' — completed
     Steps: 2
       fix-0: completed (PASS)
       revise-code: completed
   ```
   The review file `project-documents/user/reviews/0-review.code.fix-0.md` has the four verify rows. No finding was CONCERN, so no verifier was called, and the first review passed, so there was no revise round and no revise prompt to read. `tests/pipeline/actions/test_dispatch.py` and `test_review_recipe.py` cover what the reviser is sent. A repository with no git remote also logs `recipe review record ... not written: No stable project identity`; set `metrology.project_id` to keep the record.
3. Read "Added 2026-12-14" in `user/reference/review-recall-results/20261122-martian/RESULTS.md`, and reprint its numbers from that directory:
   ```bash
   python3 -I e11.py ~/.config/squadron/martian-20261122/martian-dl/harness/offline/results/anthropic_claude-sonnet-4.5
   python3 -I e12.py
   ```
   `e11.py` needs the harness checkout, which is on this machine only. `e12.py` reads only committed files. They print recall and precision with and without the disputed findings (public 59.0% / 37.3% without, 61.2% / 32.7% with; ten cases 31.0% recall both, 93.7% and 68.2% precision), the counts sent and disputed (169 and 45; 147 and 49), and each disputed finding that matched a golden comment or carries a label. The labels on the ten cases are an agent's and were not checked by a person.

### Test Cases

- Recipe with `verifiers: []`: refused, "omit it".
- Recipe with a repeated verifier alias: refused.
- Recipe with `verifiers` and `combs`: refused.
- Verifier alias with `tool_use` false: `ReviewModelError` from `validate_recipe_review`, naming the alias.
- `verifiers` on a review with no diff: refused before any call.
- Verifier profile's own key variable unset, `OPENAI_API_KEY` set: refused before any call, naming the alias.
- Verifier on a profile with no key variable: not refused by the key check.
- No dedupe key, or dedupe failed or made no call: every gating CONCERN is sent.
- Finding in a dedupe group whose shown severity is CONCERN: not sent.
- First verifier KEEP, second never asked: finding gates; second stage records no call when nothing was disputed.
- First verifier DROP, second KEEP: finding gates.
- First verifier DROP, second DROP: finding is disputed, both reasons in the row.
- First verifier DROP, second raises `ProviderError`: finding gates, nothing is disputed, WARNING logged.
- Verifier answer omits a finding: UNDECIDED, finding gates.
- Verifier answer has no decision line: stage is `config_failure`, all its findings gate, review complete.
- First verifier raises `ProviderError`: all findings gate, second verifier makes no call, WARNING logged, the row reads `N not verified`.
- Reviewer has no verifiable finding: verify stage OK with no call and no cost.
- Every gating finding disputed: verdict PASS, Findings section holds the "No gating findings" line.
- Disputed title or verifier reason containing `|` and `- [CONCERN] `: one table row, no finding parsed from the saved file.
- One reviewer run failed: the other run's findings are still verified.
- `recipe_hash` of `haiku-line-pass`: unchanged from the stored value.
- `sq benchmark recall run --recipe haiku-line-pass-verified`: refused, naming `verifiers`.
- Recipe with no `verifiers` and a not-gating finding: the saved review file has no "Disputed" table.
- Real-work row with one record holding a verify stage: flagged; a row with none: not flagged.

## Implementation Notes

### Development Approach

1. `StageKind.VERIFY`, the recipe key, validation, `required_stages`, `recipe_hash`; tests that `haiku-line-pass` is unchanged.
2. The pure rules `verifiable` and `apply_verifier`, with tests.
3. Move the shared stage body to `stage_run.run_decision_stage`; the comb tests pass unchanged.
4. `verify_stage.py`, the runner call, `ReviewerOutcome.disputed`; tests with an injected comb call.
5. Stage planning (`stage_alias`, `planned_stages`) and the tools, no-diff and key refusals.
6. Merge: stage-table counts and the "Disputed" table.
7. The recipe file, the case-set refusal and the real-work flag.
8. Docs and CHANGELOG.
9. D8: run, judge, write RESULTS.md and the `ANSWERS.yaml` numbers.

### Special Considerations

- D8 spends on OpenRouter (sol-r, and the judge at about one cent per issue judged) and on the subscription (reviews, opus-high). It is part of this slice's implementation.
- The harness checkout and sandboxes are on this machine only.
