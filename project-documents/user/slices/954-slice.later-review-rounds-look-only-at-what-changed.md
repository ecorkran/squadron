---
docType: slice-design
slice: later-review-rounds-look-only-at-what-changed
project: squadron
parent: project-documents/user/architecture/900-slices.maintenance-and-refactoring.md
dependencies:
- 305-findings-addressed-gate
- 437-line-pass-pair-as-the-code-gate
- 952-review-loops-stop-when-they-are-not-converging
- 955-review-precision-from-what-happened-to-each-finding
interfaces: []
dateCreated: 20261214
dateUpdated: 20261215
status: complete
turns: 45
promptTokens: 3952612
cachedTokens: 3650469
cacheWriteTokens: 302065
completionTokens: 80032
durationSeconds: 785.8
costUsd: 8.766098
usageRounds: 3
pricedRounds: 3
usageByModel:
  claude-fable-5-2:
    rounds: 3
    costUsd: 8.7660978
    completionTokens: 80032
revision_number: 2
---

# Slice Design: later-review-rounds-look-only-at-what-changed

## Overview

Every round of a code review loop sends a fresh reviewer over the run's whole diff. The reviewer is not told what earlier rounds raised. A round can therefore raise a new finding in code an earlier round already reviewed, or in code the change never touched, and the loop spends its rounds on those.

This slice makes four changes to the code reviews of `P6`, `P56` and `P456`:

1. A finding located outside the lines the change added or changed is listed in the review file and does not gate.
2. From the second review on, the reviewer is sent only what the last revise changed.
3. A later review is given the earlier findings and told not to raise them again. Its verdict comes from the earlier findings that are still open plus the new ones. Whether an earlier finding is still open is decided by the screens and judge of slice 305.
4. The code template asks the reviewer to name every place a defect occurs, and to locate a finding at the changed line that causes it.

The Project Manager placed this slice in the maintenance plan (entry 47). It is one unit of work, not a grouped slice: changes 2 and 3 use change 1's line ranges and cannot be kept without it. Change 1 commits alone and works without the others. Change 4 commits alone and reverts alone (D9).

## Value

User-facing. A code review loop ends in fewer rounds, and a loop whose only remaining findings are about untouched code passes. Squadron's own numbers come from `sq stats outcomes` (slice 955) on runs before and after this slice.

Each later review adds one judge call when a prior finding is not settled by a screen. Effort: 4/5.

## Technical Scope

Included:

- Changed-line ranges computed from a diff range, and the rule that decides whether a finding is inside them.
- A review-file table, "Outside the change", for findings that do not gate, and the verdict rule when findings are moved there.
- A review key `round_scope: changes` that turns on changes 1 to 3 for a pipeline review, set on the code reviews of `P6`, `P56` and `P456`.
- Change 1 in `sq review code` (D3).
- The later-round review: the round's diff range, the reviewer's round instructions, the open check, the carried findings and the "Earlier findings" table.
- The code template paragraph of change 4, and its measurement on the recall sets (D9).
- A `carried` mark on slice 955's outcome record, and a separate table for carried findings in `sq stats outcomes`.

Excluded:

- Document review loops (D10).
- The code reviews of `implement`, `implement-plan` and `fix-reviewed`. Plan entry 47 does not name them and nothing in them changes.
- Review models. No recipe definition and no `review-model` default changes. `recipes/recipe_merge.py` changes only by the helper move in the component table.
- A review of existing code outside a change (the plan's "nightly review").
- `on_not_converging`. No pipeline gains the key in this slice.
- A flag or config key for change 1.

## Dependencies

### Prerequisites

- Slice 305 (complete): `review/addressed/` screens, judge transport, verification and the `judge.findings-addressed` template.
- Slice 437 (complete): the "No gating findings" line and the table-cell escaping that keeps a table row from being read as a finding.
- Slice 952 (complete): the rule that a loop with a gate in its body cannot set `on_not_converging`.
- Slice 955 (complete): the outcome record and `sq stats outcomes`.
- For D9: the 50 benchmark sandboxes and harness checkout under `~/.config/squadron/martian-20261122/`, and the ten original cases. These are on this machine only.

### Interfaces Required

- `review.git_utils`: `resolve_slice_diff_range`, `run_git`.
- `review.parsers`: `location_path`, `location_span`, `UNVERIFIED_LOCATION`. `location_verified` is a field of `ReviewFinding`.
- `review.addressed`: `compute_diff_since`, `screen_byte_identical`, `verify_outcomes`.
- `pipeline.actions.findings_addressed`: `screens.screen_exact_match`, `judge.judge_residue`.
- `pipeline.actions.review_outputs.latest_review`, which takes a list of action results.

## Architecture

### Component Structure

| Module | Change |
|---|---|
| `review/rounds/changed_lines.py` (new) | `ChangedLines`: per path, the new-side line ranges a diff range added or changed. `compute_changed_lines(diff_range, cwd)` reads `git diff -U0` hunk headers. Holds the constant `CHANGED_LINES_MARGIN`. |
| `review/rounds/gating_scope.py` (new) | `OutsideReason` enum, the pure rule `outside_reason(finding, whole, round)` (D1, D5), and `apply_gating_scope`, the one entry point every caller uses (D2). |
| `review/rounds/earlier.py` (new) | Pure: the mapping of open-check statuses to open or closed (D6), and the later review's finding list with each carried finding's reviewers (D7). |
| `review/table_cells.py` (new) | The cell escaping and table rendering now in `recipes/recipe_merge.py` (`_cell`, `_table`), moved so `review/` can use them. `recipe_merge` imports them. |
| `review/models.py` | `ReviewResult.outside_change` and `earlier_findings`; `ReviewFinding.carried_from`; `StructuredFinding.carried_from` and `description` (D7). The `location_verified` comment no longer says the field is never read. |
| `review/persistence.py` | Writes the "Earlier findings" and "Outside the change" tables and the `carried-from:` line; the "No gating findings" branch and text (D2). |
| `review/parsers.py` | Reads the `carried-from:` tag line, as it reads `conflicts-with:`. |
| `review/builders/code.py` | The round instructions and the fenced `earlier_findings` block (D5). |
| `data/templates/code.yaml` | The change-4 paragraph; the `earlier_findings` optional input. |
| `pipeline/actions/review_rounds.py` (new) | Two functions `ReviewAction` calls on both the single-model and recipe paths. `resolve_round` decides first or later round and resolves the round range. `finish_later_round` runs the open check and composes the result. D5 gives the order. |
| `pipeline/actions/review.py` | Stamps `review_range_end` in result metadata; calls `resolve_round` before `_resolve_rules`, then `apply_gating_scope` and `finish_later_round` on the reviewer's result. |
| `pipeline/actions/findings_addressed/judge.py` | `judge_residue` gains two keyword-only parameters whose defaults keep the gate's behavior (D6). |
| `pipeline/actions/dispatch.py` | `_findings_block` labels a carried finding (D7). |
| `pipeline/steps/review.py`, `steps/phase.py` | `round_scope` is a known key, validated against its enum, and copied into the review action's params by `expand()`. |
| `pipeline/steps/loop.py` | The load-time refusal of D4, beside `_validate_findings_addressed_gates`. |
| `cli/commands/review.py`, `review_recipe.py` | Call `apply_gating_scope` for a code review with a diff; print the table and, in `_display_terminal`, the "No gating findings" line (D2). |
| `metrology/review_outcome_models.py`, `stats/outcome_report.py` | `OutcomeFinding.carried`; the carried table (D8). |
| `data/pipelines/P6.yaml`, `P56.yaml`, `P456.yaml` | `round_scope: changes` on the implement step's code review and on the code loop's review step. |

`review/rounds/` imports nothing from the pipeline at run time, as `review/addressed/` does not.

### Data Flow

The verdict, the reviser's feedback, the outcome record and the convergence check all read `ActionResult.findings`, so none of them sees a finding that was moved out, and all of them see a carried finding. D1 to D7 give the order of the steps.

### State Management

No new stored state beyond two additions to existing records:

- `review_range_end` in the review `ActionResult.metadata`, which run state already stores. A resumed run reads it from there.
- `carried` on `OutcomeFinding` (D8).

`first_round` of a carried finding travels on the finding dict (`carried_from`), so a finding carried twice keeps the round that raised it.

## Technical Decisions

### D1 — Pre-existing is decided from changed-line ranges, widened by a fixed margin
Status: decided

`compute_changed_lines` runs `git diff -U0 --no-ext-diff <range>` with no exclude patterns and reads each hunk header's new-side start and count. A hunk that only deletes lines counts as the two lines around the deletion point. A file the template's exclude patterns hide from the reviewer is still in the ranges, so a finding in a changed `.yaml` file is not called pre-existing.

The rule is applied in this order. A finding **keeps gating** when any of these holds: location `unverified`; a line citation whose `location_verified` is not `True` (checked and wrong, or never checked); a path that does not exist; `path#symbol` or a bare path in a changed file; a malformed finding. Only a finding that passes those checks can be **outside**, when one of these holds:

- its location cites lines (`path:line`, `path:start-end`) in a changed file, and the cited span, widened by the margin on both sides, overlaps no changed range of that file;
- its location names a file (any form, including `path#symbol` and a bare path) that exists in the working tree and is not among the paths the unfiltered diff lists (`git diff --name-only`).

Paths are compared as `review.addressed.verification.diff_touches` compares them, by suffix.

The margin is the constant `CHANGED_LINES_MARGIN = 3`, the context git shows around a hunk, defined once in `changed_lines.py`. A reviewer often cites the function's first line or a neighbouring line; three lines keeps those in the gate.

NOTE and PASS findings are not classified. They never gated.

Rejected: asking the reviewer to tag pre-existing findings. Plan baseline (a) forbids it, and the reviewer's own word is what the measurements distrust.

### D2 — A finding outside the change is a table row, not a severity or a tag
Status: decided

An outside finding leaves `ReviewResult.findings` and enters `ReviewResult.outside_change` with its reason. This is the pattern of 437 D6 and 953 D7: the verdict, the reviser's feedback, the outcome record, the convergence count and Context Forge's gate on the frontmatter read `findings` and need no change. A new severity or a tag would need each of those to learn to skip it.

- **One entry point.** `apply_gating_scope(result, whole_range, cwd, round_range=None)` in `review/rounds/gating_scope.py` computes the changed lines, moves the findings, re-derives the verdict and logs the git-failure WARNING. It classifies only the findings the reviewer raised in this review: carried findings are added after it (D5) and are never classified. Each of the four paths calls it once, on the reviewer's `ReviewResult`, before the review is saved, displayed or mapped to an `ActionResult`: the pipeline single-model path before `_enforce_verdict`, the pipeline recipe path at the start of the part's `save`, and the two CLI paths before their save.
- **Recipe reviews.** `RecipeReviewInfo.finding_reviewers` has one entry per finding. `apply_gating_scope` removes a moved finding's entry with the finding and replaces the frozen `recipe` value. The recipe's stage table and `not_gating` count say what the stages produced and are not changed.
- **Review file.** A section `## Outside the change`, placed before `## Findings`, holds one table: Reason, Severity, Category, Location, Title. Cells are escaped by `review/table_cells.py`, so no row reads as a finding when the file is parsed. It is separate from a recipe's "Not gating" tables: those are rendered by `recipes/`, and this rule also applies to a single-model review, which has no Recipe section.
- **Reasons.** `OutsideReason` is a closed enum: `pre-existing` and `earlier-code` (D5). The table shows the enum value.
- **Verdict.** When at least one finding is moved and the verdict is CONCERNS or FAIL with source STATED or DERIVED, the verdict becomes `verdict_from_findings` over what remains. `verdict_source` becomes DERIVED. `stated_verdict` is not written by this rule: it keeps its #408 meaning, the reviewer's verdict when squadron raised it. When the rule lowered the verdict, the "Outside the change" section's first line says what it was (`Verdict before these findings were moved: FAIL.`), so the reviewer's verdict is still in the file. An UNKNOWN or IMPOSED verdict is never changed.
- **Empty findings.** When `findings` is empty and the recipe's `not_gating` count plus the outside-the-change count is above zero, the writer puts the "No gating findings" line with that sum, for a single-model review as well as a recipe. `NO_GATING_FINDINGS_LINE` ends "(listed above)" in place of "(see the Recipe section)". `_display_terminal` prints the same line in the same case, where it now prints "No specific findings."
- **JSON.** `to_dict()` gains one key, `outside_change`, a list of finding objects with a `reason`. No existing key changes.

A recipe's verify stage runs before this rule, so a verifier may be asked about a finding that then moves outside. That spend is accepted; moving the rule into `recipes/` would duplicate it for single-model reviews.

### D3 — The rule applies where `round_scope: changes` is set, and in `sq review code`
Status: decided

A pipeline code review applies D1 and D2 when its config sets `round_scope: changes` (D4). That is the code reviews of `P6`, `P56` and `P456`, which are the loops plan entry 47 names. Every other pipeline review is unchanged.

`sq review code` with a diff range always applies D1 and D2. The plan leaves this to the design: the verdict a person gets from `sq review code 954` is the one `P6` would get. A review with `--files` or no scope has no diff and nothing is moved. If the changed lines cannot be computed (git fails), nothing is moved, every finding gates, and one WARNING names the git command.

Plan baseline (b) holds: the first review is sent the whole diff, its prompt differs only by the template paragraph of D9, and every finding it raises is in the review file.

### D4 — One review key, `round_scope: changes`, turns on changes 1 to 3
Status: decided

A review's config gains the key `round_scope`, with values from one enum: `whole` (the default, today's behavior) and `changes`. `ReviewStepType.expand()` and the phase step's embedded `review:` both copy it into the review action's params; a key that only passed validation would be dropped. In `P6`, `P56` and `P456` it is set on the implement step's code review, which is the first review, and on the code loop's review step.

A review with `round_scope: changes` runs as a **later** review only when all hold: the loop iteration is 1 or more; `latest_review(list(context.prior_outputs.values()))` finds a review whose `metadata["template"]` is this review's template (this is the call `record_answers` makes to find the review a revise answers, and it returns the implement step's review at iteration 1 and the previous iteration's review after that); that review's metadata has `review_range_end`; and that sha still resolves. Otherwise it runs as a first review. A loop iteration with `changes` and no usable earlier review logs one WARNING saying which condition failed.

`sq review code --max N` copies P6's loop body review into both its standalone review step and its loop (slice 941). The standalone step is outside a loop, so it runs as a first review, and the loop's reviews run as later reviews.

Refusals, each naming the step and the key:

- At load, in loop validation: `round_scope: changes` in a loop whose body has a gate with policy `findings-addressed`. That gate asks the same question of the same two reviews; with both, the judge runs twice and the gate's exact-match screen reads every carried finding as re-found.
- In the review action, before any model call: `round_scope: changes` on a review with no `diff` input.

This is how change 3 composes with the gate policy: a loop uses one or the other. No shipped pipeline has both.

Rejected: turning later rounds on for every code review in a loop. `implement`, `implement-plan` and `fix-reviewed` are outside plan entry 47, and a user pipeline with a `findings-addressed` gate would change behavior without asking.

### D5 — The round's diff runs from the earlier review's range end to this one's
Status: decided

A review with `round_scope: changes` records `review_range_end`: the right-hand end of its diff range, resolved to a sha with `git rev-parse`. For a range that ends at a working-tree snapshot (#395) that is a tree sha, otherwise a commit sha. If `git rev-parse` fails, nothing is stamped and one WARNING is logged; the next review then runs as a first review (D4). The round range is `<earlier end>..<this end>`, which `git diff` accepts for trees and commits alike. It holds what the reviser changed whether or not the reviser committed.

The run's reviews directory, when it is inside the checkout, is left out of every round measurement. The earlier review's own file is written after that review's range end was taken, so it is in every round range, and without this rule no round would ever read as unchanged.

A later review runs in this order:

1. `resolve_round`, in `ReviewAction._review` before `_resolve_rules`, lists the round's reviewable files: `git diff --name-only <round range>` with the reviews directory and the template's exclude patterns as exclusions. The existing empty-scope guards never see a round range. First reviews keep those guards. If git cannot list the round range, the step fails as a first review of an uncomputable range does (`EmptyScopeCase.UNCOMPUTABLE`), with a WARNING; a git failure is never read as a round with no reviewable file.
2. With no reviewable file, no reviewer is called and there are no new findings. Otherwise the reviewer is sent the round range as its `diff` input, with the same exclusions.
3. `apply_gating_scope` classifies the new findings. One outside the whole range's lines is `pre-existing` (D1). One inside them but outside the round's lines is `earlier-code`. This enforces the round instructions by line range. A finding with no verifiable location keeps gating.
4. `finish_later_round` runs the open check (D6) against the new findings that still gate.
5. It composes the findings: the open earlier findings, then the new gating findings (D7). The verdict is `verdict_from_findings` over that list.
6. The review is saved. A round with no reviewer call is saved too: its file has the "Earlier findings" table, the carried findings, the verdict and, in place of a model response, the line "No reviewer was called: the round changed no reviewable file." It has no reviewer usage record. Its `ActionResult` is built as any review's is: the same `metadata` keys (`template`, the model keys and `review_range_end`), the verdict, the findings and the review file path. It goes through `ReviewAction._folded`, so `open_outcomes` records it and the next round finds it as its earlier review.

**Recipe path.** `run_recipe_review` saves the review through the step's `save` callback and writes the recipe record before it returns. So on the recipe path steps 3 to 5 run inside that callback, before the file is written, and change the result in place: the saved file and the recipe record's verdict are the composed ones. Steps 1 and 2 (`resolve_round`) run before the recipe is started.

**Round instructions.** They are built in `review/builders/code.py` and used when the `earlier_findings` input is present, which a later review always passes. They replace the sentence that tells the reviewer to review the changed files:

> The diff in this prompt is what the last revision changed. Report only defects in the lines it adds or changes. You may read any file.
>
> The findings below were raised by an earlier review of this change and are tracked separately. Do not report any of them again, in the same or different words.

The earlier findings follow, one line each (severity, location, title), inside a labelled fence.

### D6 — The open check is slice 305's screens and judge, and anything undecided stays open
Status: decided

The earlier findings checked are the earlier review's CONCERN and FAIL findings in `ActionResult.findings`: its own carried findings and its new ones. Findings it moved outside are not checked again.

1. `compute_diff_since(<earlier end>, paths=...)` gives the `RoundDiff`. `paths` is an include list, so it is passed the tree with the reviews directory excluded: `.` and a `:!<reviews dir>` pathspec, the form `git_utils._changed_paths` builds. A git failure leaves every earlier finding open, with a WARNING.
2. An empty diff: `screen_byte_identical`. Every earlier finding is open and no model is called.
3. `screen_exact_match` against the new gating findings. A match means the reviewer raised it again despite the instruction: the earlier finding is open and the matching new finding is dropped as a repeat.
4. The residue goes to `judge_residue`, then `verify_outcomes`.

`judge_residue` gains two keyword-only parameters. Their defaults keep the gate's behavior, so no existing call changes:

- `model` (default `None`, today's resolver cascade). The review path passes the `judge.findings-addressed` template's model, and it is used ahead of the cascade. The review step's own model is a recipe name and cannot be used, and `sq run -m` or a config default must not pick the judge.
- `action_type` (default `ActionType.GATE`). The review path passes the review action's type, so the judge's spend is captured under the review action and counts toward the run's totals and cost cap. A review result holds one usage record and `stamp` overwrites it, and the executor adds that one record to the run's spend. So the judge's record is added to the reviewer's or the recipe's, and the sum is what is stamped; a round with no reviewer call stamps the judge's alone. Adding two usage records is one pure function in `pipeline/usage_capture.py`, as `recipe_usage_record` combines a recipe's stages.

Status to result:

| Status | Result |
|---|---|
| `addressed` | closed |
| `moved`, successor among the new gating findings | closed; the successor gates as a new finding |
| `moved`, successor not among the new gating findings | open |
| `unaddressed` | open |
| `disputed` | open |
| judge failed, or no status line for the finding | open |

The judge call and the later-round reviewer call go through `run_review_with_profile`, which bounds each by `review.call_timeout_s`. A judge call that times out is a judge failure: the residue stays open and a WARNING is logged. A reviewer call that times out fails the step, as it does for a first review.

Open is the fail-closed direction: an undecided finding goes back to the reviser, as plan baseline (c) and slice 305 require. The reviser's own outcome answer (slice 955) is never read here.

### D7 — A later review's file lists every earlier finding and marks the carried ones
Status: decided

- **Findings.** Carried findings come first, in the earlier review's order, with their original severity, category, location, title and description. A carried finding is rebuilt from the earlier result's finding dict, which run state stores: `StructuredFinding` gains `description` beside `carried_from`, so every finding dict has both keys (`carried_from` is null on a finding that is not carried). The dict's lowercase severity becomes the `Severity` enum and its `summary` the title. `to_dict()` and the frontmatter `findings:` block list their fields one by one and do not gain `description`. The exact-dict assertion in `tests/pipeline/actions/test_review_action_single_file.py` gains the two keys. Each has a tag line `carried-from: <round>` after `location:`, where the round is the `context.iteration` of the review that first raised it: 0 for a review outside a loop, and otherwise the number that review's file records as `revision_number` (`review.py`, `_save_part`). New findings follow with no tag. The location of a carried finding is the one first cited; lines may have moved since, and it is not classified or verified again. In a recipe review each carried finding brings its reviewers from the earlier result's finding dict into `finding_reviewers`, in the same order as `findings`.
- **"Earlier findings" table.** A section `## Earlier findings`, before `## Findings`: one row per earlier finding checked, with its id in the earlier review, severity, location, title, result (`open` or `closed`), what decided it (the `SettlingScreen` value) and the note. Cells are escaped. A first review has no such section.
- **Summary line.** The review's summary gains one line: carried N, new M, closed K.
- **Reviser.** `dispatch.py::_findings_block` labels a carried finding "(carried: still open after the last round)". The label is added to the finding's text only: carried findings are numbered with the others, so the feedback numbers and the outcome answer numbers stay the same list.

This meets plan baseline (d).

### D8 — A carried finding is recorded as carried and reported in its own table
Status: decided

`open_outcomes` records every CONCERN and FAIL finding of each review, and the reviser's answer is recorded on the review it answered. A carried finding is therefore recorded once per round. `OutcomeFinding` gains `carried: bool`, default false, set from the finding's `carried_from`.

`sq stats outcomes` leaves carried findings out of its existing tables, so each finding is counted once there, at the review that raised it and with the first answer. It adds one table, "Carried findings", by recipe, with the same outcome columns, counting the carried records. A finding the reviser fixed in a later round shows there as `fixed`. Findings moved outside the change are not in `findings` and are not recorded. Whether the open check contradicted an earlier `fixed` answer is not reported in this slice.

The field is optional with a default, so records written before this slice read as not carried.

### D9 — The template change is measured before it ships, and ships only if recall does not drop
Status: decided

**Ruling (the monitoring agent at the run's parent-conflict pause, 20261215; not a Project Manager decision).** An earlier draft's 2.5-point recall tolerance conflicted with `project-documents/user/architecture/900-slices.maintenance-and-refactoring.md`, plan entry 47 criterion (e). The design changes to agree with the plan: no tolerance, the same run counts, and both means and the run-to-run spread recorded.

`data/templates/code.yaml` gains one paragraph in its system prompt, as its own commit:

- when you find a defect, look for every other place the same defect occurs in the changed code and name each in the finding's body as `path:line`; report the class once, not once per place;
- `location:` is the changed line that causes the defect; when a change breaks code elsewhere, cite the changed line and describe the affected place in the body.

The second point supports D1: a break in an untouched caller is located at the change that caused it, so it gates.

Measurement, from the slice branch, with the scripts of `user/reference/review-recall-results/20261122-martian/` as 953 D8 left them:

- **Builds.** The old template is run from a git worktree at the commit before the template commit; the new from the slice branch. `SQ` selects each. Recipe: `haiku-line-pass`, the default code gate.
- **Labels.** `run_review.sh` skips a case whose output file exists, and `out/` already holds `haiku-line-pass` outputs under the default label. Each template gets its own `REVIEW_LABEL`, and a template's runs start only after checking that `out/` and `logs/` hold no file under that label. Without this the new template would be scored on the old template's stored outputs.
- **Public set.** Two runs of each template on the 50 PRs. Scored on every finding the reviewer raised: the JSON `findings` plus `outside_change` (`convert.py` gains an option that adds them). Recall is the mean of the two runs.
- **Ten original cases.** Three runs of each template, scored by the runbook's hit rule against the 14 known bugs.
- **Rule.** The paragraph ships only when both hold: the new template's mean recall on the public set is not below the old template's, and its hits on the ten cases, summed over three runs, are not fewer. If either fails, the template commit is reverted on the branch, the result is recorded, and the rest of the slice ships.
- **Recorded.** A dated section in `20261122-martian/RESULTS.md` with: both templates' mean recall on the public set; each single run's recall and the run-to-run spread of each template; both templates' hits on the ten cases per run; the rule's result; and, from the new template's public runs, how many findings D1 moved outside and each of those that matched a golden comment. `user/reference/review-recall-results/ANSWERS.yaml` gains an answer with the numbers. Labels applied by the implementing agent are stated as an agent's, as 953 D8 does.

### D10 — Document review loops get none of this
Status: decided

A document review takes no diff and its findings cite section names, so there are no line ranges for changes 1 and 2, and the open check alone is what `findings-addressed-cycle` already offers as a gate. `round_scope: changes` is refused on a review with no diff (D4).

## Implementation Details

### API Contracts

Pipeline review step:

```yaml
- review: { template: code, model: "{review-model}", slice: "{slice}", round_scope: changes }
```

Review file of a later round (shape):

```
## Earlier findings

| Id | Severity | Location | Title | Result | Decided by | Note |
| F001 | CONCERN | src/a.py:40 | … | closed | judge | … |
| F002 | FAIL | src/b.py:12 | … | open | exact_match | re-found at src/b.py:12 (correctness) |

## Outside the change

| Reason | Severity | Category | Location | Title |
| pre-existing | CONCERN | correctness | src/old.py:210 | … |
| earlier-code | CONCERN | error-handling-observability | src/a.py:88 | … |

## Findings

### [FAIL] …
category: correctness
location: src/b.py:12
carried-from: 0
```

### Database / Storage Schema

`OutcomeFinding.carried: bool = False` in the `review_outcome` record. No other stored field. A build older than this slice reads such a record and ignores the field: the model does not forbid extra fields.

## Integration Points

### Provides to Other Slices

- `sq stats outcomes` rows before and after this slice are the measure of whether it works (955).

### Consumes from Other Slices

- 305's screens, judge and verification. A judge failure leaves findings open; the review still completes.
- 437's cell escaping and "No gating findings" line.
- 955's outcome record.
- 953's verify stage is untouched; a disputed finding is already out of `findings` before D1 runs.

## Success Criteria

### Functional Requirements

- [x] Every line of Test Cases below passes as an automated test.
- [x] `P6`, `P56` and `P456` set `round_scope: changes` on the implement step's code review and the code loop's review step; no other pipeline file changes.
- [x] RESULTS.md has D9's dated section and `ANSWERS.yaml` its numbers; the template paragraph is in `code.yaml` only if D9's rule passed.

### Technical Requirements

- [x] `ruff format`, `ruff check` and `pyright` pass with zero errors.
- [x] `outside_reason`, the hunk-header parser, the status mapping and the later-round finding list are tested as pure functions. The hunk parser's fixture is real `git diff -U0` output, including a pure deletion, a new file, a rename and a binary file.
- [x] The later-round path is tested with an injected reviewer and judge, for a single-model review and a recipe review.
- [x] A git failure in `compute_changed_lines` and a judge failure in the open check each have a test asserting the WARNING and that findings keep gating.
- [x] `recipes/recipe_merge.py` renders the same tables as before the cell helpers moved, and the existing `judge_residue` tests pass unchanged.
- [x] `docs/PIPELINES.md` describes `round_scope`; the review documentation describes "Outside the change"; the CHANGELOG has an entry.

### Integration Requirements

- [x] A `P6` run whose first code review is CONCERNS completes a revise round whose review file has `revision_number: 1`, an "Earlier findings" table and a round diff range in its recorded inputs.
- [x] A run paused in the loop and resumed runs its next review as a later review, reading `review_range_end` from run state.

### Verification Walkthrough

Run from the slice branch's checkout; `.venv/bin/sq` is the checkout's build. Steps 2 and 3 need a registered cf project, a clean tree and a branch named like the slice. Run them in a scratch clone, as below. Findings come from a live model, so counts vary from run to run; the shapes and sections below do not.

1. Pre-existing findings on a real change (run 2026-12-15):
   ```bash
   .venv/bin/sq review code --commit 85834d57 --json --no-save
   ```
   The `outside_change` key held 2 rows, both with reason `pre-existing`, at `parsers.py:1123` and `parsers.py:1131`. `git diff -U0 85834d57^ 85834d57` has hunks at lines 22, 155-156, 1082-1098 and 1151, so both rows are more than 3 lines from every hunk. Without `--json`, `-v` prints the verdict and the "Outside the change" table.
2. A later round, without a pipeline run, in a scratch clone of `main`:
   ```bash
   cf init --lite --name <scratch>
   cf set plan 900-slices.maintenance-and-refactoring
   git checkout -b 954-slice.later-review-rounds-look-only-at-what-changed   # any slice branch name; commit the planted defect first
   .venv/bin/sq review code 954 --max 2 -v
   ```
   Result: the first review was FAIL, and round 1 was PASS. Round 1's review file had `revision_number: 1`, the summary line `carried 0, new 2, closed 2`, an "Earlier findings" table and a `Round diff:` line holding two shas. A `carried-from:` tag appears under a finding only when an earlier finding stays open; here both earlier findings closed, so none appeared (the tag is covered by `tests/review/rounds/test_review_round_finish.py` and `test_later_round_executor.py`).
3. In `P6`, in the same scratch clone:
   ```bash
   .venv/bin/sq run P6 954 --max-cost 10 -p merge=false -v
   ```
   After a revise round the run state held two different `review_range_end` values (`521e286f`, then `21f4f8a3`), and neither is the slice's merge-base range. The round's review file under `project-documents/user/reviews/` had `Round diff: 521e286f..21f4f8a3`. The later review's prompt holds the round instructions and no `git diff` command (D5; pinned by the prompt tests).
4. Read the section "Added 2026-12-15: the `code` template paragraph (slice 954, D9)" in `user/reference/review-recall-results/20261122-martian/RESULTS.md`: mean recall 63.7% (old) against 64.7% (new), ten-case hits 16 against 20. The paragraph ships.

Caveats found in implementation:
- `--max` refuses a dirty tree and needs the project registered in cf.
- The D9 harness judge ran on Claude Sonnet 5.5 through `judge_sdk_proxy.py` (OpenRouter credits ran out part-way), so the recall figures are comparable only to each other.
- The `judge.findings-addressed` template now sets `output: decisions`; before, every judge call triggered an extra "ask for the review" turn.

### Test Cases

- Finding at `src/a.py:42`, hunk adds lines 40-44: gates.
- Finding at `src/a.py:47`, hunk adds lines 40-44: gates (within the margin of 3).
- Finding at `src/a.py:48`, hunk adds lines 40-44: outside, `pre-existing`.
- Finding at `src/a.py:38-41` overlapping a hunk at 40-44: gates.
- Finding at `src/untouched.py:10`, file exists, not in diff: outside.
- Finding at `src/untouched.py#func`, file exists, not in diff: outside.
- Finding citing a line past the end of an existing file that is not in the diff (`location_verified` false): gates.
- Finding at `src/a.py#func`, file in diff: gates.
- Finding at `src/missing.py:10`, file does not exist: gates.
- Finding with location `unverified`: gates.
- Line citation whose line count could not be taken (`location_verified` is `None`), outside the changed lines: gates.
- Finding citing `a.py:42` when the diff path is `src/a.py`: matched by suffix, gates.
- Finding in a changed `.yaml` file the template excludes from the reviewer's diff: gates.
- Hunk that only deletes lines at new-side position 50: a finding at line 50 or 51 gates.
- New file: every line is changed; any cited line gates.
- NOTE finding outside the change: stays in `findings`.
- Review with FAIL stated, one FAIL finding moved, one CONCERN left: verdict CONCERNS, source DERIVED, `stated_verdict` still `None`, and the section's first line says the verdict was FAIL.
- Review whose `stated_verdict` was set by #408 before the move: the value is unchanged after it.
- Review with an IMPOSED FAIL and all findings moved: verdict FAIL.
- Recipe review with one of three findings moved: `finding_reviewers` has two entries, the step succeeds, the saved file shows the lowered verdict.
- Single-model review with every finding moved: the file has the "No gating findings" line with the count, not "No specific findings."; the terminal output prints the same line.
- `compute_changed_lines` git failure: nothing moved, WARNING logged.
- Review with `--files` and no diff: nothing moved, no table.
- Pipeline code review without `round_scope`: nothing moved, no `review_range_end`.
- `round_scope: changes` on a review step and on a phase step's `review:`: the expanded review action's params hold the key.
- Prompt built with `earlier_findings`: holds both round-instruction sentences and the fenced findings, and no `git diff` command; built without it: unchanged from today.
- `round_scope: changes` at loop iteration 1 with no earlier review metadata: whole-diff review, WARNING logged.
- Earlier review's `review_range_end` no longer resolves: whole-diff review, WARNING logged, step succeeds.
- Round range with no changed file, through `ReviewAction`: step succeeds, no reviewer call, no judge call, every earlier finding open, verdict from them.
- Round range changing only files the template excludes: no reviewer call, the judge is asked.
- Loop round whose only changed path is the earlier review's file: no reviewer call, no judge call, every earlier finding carried, a review file is saved and `sq review code --max` exits by the verdict.
- Later round where a carried finding's first-cited line is outside the round's lines, and one where it is outside the whole range's lines: the finding stays in `findings` and gates.
- Recipe later round with one carried and one new finding: `finding_reviewers` has two entries, the carried one's from the earlier result, and the step succeeds.
- Judge call that exceeds `review.call_timeout_s`: every residue finding open, WARNING logged, review completes.
- `git rev-parse` fails when stamping `review_range_end`: WARNING logged, the review completes, the next review runs as a first review.
- A first review of an empty range: refused as today.
- Reviewer repeats an earlier finding at the same location and category: one carried finding, no duplicate.
- Judge says `addressed` for a finding whose file the round did not touch: `disputed`, open.
- Judge says `moved` to a successor that was moved outside as `earlier-code`: open.
- Judge raises a provider error: every residue finding open, WARNING logged, review completes.
- Open check with `sq run -m` set to another model: the judge is called with the `judge.findings-addressed` template's model, and its usage is recorded under the review action.
- Later round with a reviewer call and a judge call: the step's one usage record is the sum of both, and the run's spend counts both.
- Later round's `git diff --name-only` fails: the step fails, WARNING logged, no reviewer call.
- Every earlier finding closed and no new finding: verdict PASS.
- Finding carried through two rounds: `carried-from` stays 0.
- Earlier-findings title containing `|` and `### [FAIL] `: one table row, no finding parsed from the saved file.
- Saved later-round file parsed back: `carried_from` is read from the tag line.
- Reviser feedback with one carried and one new finding: numbered 1 and 2, the carried one labelled, and the outcome answer block uses the same numbers.
- Outcome report over a run with one finding raised in round 0, carried, and answered `fixed` in round 1: one count in the existing tables with round 0's answer, one `fixed` in "Carried findings".
- The `--max` definition built from `P6`: loads, its standalone review runs as a first review with change 1 applied, and the loop's review runs as a later review.
- `round_scope: changes` on a review with no `diff` input: refused before any model call.
- `round_scope: changes` beside a `findings-addressed` gate: refused at load.

## Risk Assessment

### Technical Risks

- **A real defect the change causes in untouched code stops gating.** A finding located at an unchanged caller that the change broke is moved outside.
- **A defect the first review missed in first-round code is not looked for again.** This is the plan's stated risk and the purpose of change 2.
- **The open check closes a finding that is not fixed.** The judge can be wrong in the `addressed` direction.

### Mitigation Strategies

- The template tells the reviewer to locate a finding at the changed line that causes it (D9), the margin keeps near-misses in the gate, and every moved finding is in the review file. D9 records how many real findings the rule moved on the public set.
- A missed first-round defect is still raised if the last revise touched its lines, and `round_scope: whole` restores full rounds per step.
- `verify_outcomes` downgrades an `addressed` claim over an untouched file, and everything short of a verified `addressed` stays open (D6). The "Earlier findings" table shows each decision.

## Implementation Notes

### Development Approach

1. Move the cell and table helpers to `review/table_cells.py`; recipe tests pass unchanged.
2. `changed_lines.py` with the hunk parser and its real-diff fixtures.
3. `gating_scope.py`: `outside_reason`, `apply_gating_scope`, the verdict rule; model fields; persistence of the "Outside the change" table; JSON key.
4. The `round_scope` key, its forwarding and its refusals; wire D1 to D3 into the pipeline review action and both CLI review paths; `round_scope: changes` on the implement step's code review and the code loop's review step in the three pipeline files. Commit: change 1 is complete and usable alone; until step 6 every round is a whole-diff round.
5. `review_range_end` stamping.
6. `earlier.py`, the `earlier_findings` template input and round instructions, `review_rounds.py` with the round order of D5, the `judge_residue` parameters, the `carried-from` tag in the writer and parser, the "Earlier findings" table, the feedback label.
7. The outcome record's `carried` field and the report's table.
8. Docs and CHANGELOG.
9. The template paragraph as its own commit, then D9: run, judge, apply the rule, write RESULTS.md and `ANSWERS.yaml`.

### Special Considerations

- D9 spends on the subscription (about 200 recipe reviews on the public set and 60 on the ten cases) and on OpenRouter for the harness judge. It is part of this slice's implementation.
- Finding text placed in the `earlier_findings` block is model-written. It is collapsed to one line per finding and fenced, as the judge's finding lines are.
