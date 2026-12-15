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
status: not_started
turns: 28
promptTokens: 2369890
cachedTokens: 2206354
cacheWriteTokens: 163488
completionTokens: 33929
durationSeconds: 354.7
costUsd: 4.415143
usageRounds: 1
pricedRounds: 1
usageByModel:
  claude-fable-5-2:
    rounds: 1
    costUsd: 4.4151432
    completionTokens: 33929
---

# Slice Design: later-review-rounds-look-only-at-what-changed

## Overview

Every round of a code review loop sends a fresh reviewer over the run's whole diff. The reviewer is not told what earlier rounds raised. A round can therefore raise a new finding in code an earlier round already reviewed, or in code the change never touched, and the loop spends its rounds on those.

This slice makes four changes to the code review loops of `P6`, `P56` and `P456`:

1. A finding located outside the lines the change added or changed is listed in the review file and does not gate.
2. From the second review on, the reviewer is sent only what the last revise changed.
3. A later review is given the earlier findings and told not to raise them again. Its verdict comes from the earlier findings that are still open plus the new ones. Whether an earlier finding is still open is decided by the screens and judge of slice 305.
4. The code template asks the reviewer to name every place a defect occurs, and to locate a finding at the changed line that causes it.

The Project Manager placed this slice in the maintenance plan (entry 47).

## Value

User-facing. A code review loop ends in fewer rounds, and a loop whose only remaining findings are about untouched code passes. The Claude Code team reports that the same four changes took the share of changes passing after one review-and-fix round from 65% to 78%, and the mean number of reviews to pass from 2.08 to 1.32. Squadron's own numbers come from `sq stats outcomes` (slice 955) on runs before and after this slice.

Later reviews also cost less: the reviewer reads one round's diff instead of the slice's. Each later review adds one judge call (the `judge.findings-addressed` template's model) when a prior finding is not settled by a screen. Effort: 4/5.

## Technical Scope

Included:

- Changed-line ranges computed from a diff range, and the rule that decides whether a finding is inside them.
- A review-file table, "Outside the change", for findings that do not gate, and the verdict rule when findings are moved there.
- A review step key `round_scope: changes` that turns on changes 2 and 3, set on the code loops of `P6`, `P56` and `P456`.
- The later-round review: the round's diff range, the earlier-findings block in the prompt, the open check, the carried findings and the "Earlier findings" table.
- The code template paragraph of change 4, and its measurement on the recall sets (D9).
- A `carried` mark on slice 955's outcome record, and `sq stats outcomes` counting a carried finding once.

Excluded:

- Document review loops (D10).
- The code loops of `implement`, `implement-plan` and `fix-reviewed`. They keep whole-diff rounds. Change 1 applies to them, as it does to every code review with a diff.
- Review models and recipes. No recipe file and no `review-model` default changes.
- A review of existing code outside a change (the plan's "nightly review").
- `on_not_converging` on code loops. Slice 952's rule is unchanged and no code loop gains the key here.
- A flag to turn change 1 off.

## Dependencies

### Prerequisites

- Slice 305 (complete): `review/addressed/` screens, judge transport, verification and the `judge.findings-addressed` template.
- Slice 437 (complete): the "No gating findings" line and the table-cell escaping that keeps a table row from being read as a finding.
- Slice 952 (complete): the rule that a loop with a gate in its body cannot set `on_not_converging`.
- Slice 955 (complete): the outcome record and `sq stats outcomes`.
- For D9: the 50 benchmark sandboxes and harness checkout under `~/.config/squadron/martian-20261122/`, and the ten original cases. These are on this machine only.

### Interfaces Required

- `review.git_utils`: `resolve_slice_diff_range`, `run_git`, the working-tree snapshot.
- `review.parsers`: `location_path`, `location_span`, `UNVERIFIED_LOCATION`, `location_verified`.
- `review.addressed`: `compute_diff_since`, `RoundDiff`, `screen_byte_identical`, `judge_residue_core`, `verify_outcomes`, `FindingStatus`.
- `pipeline.actions.findings_addressed.screens.screen_exact_match` and `judge.judge_residue`.
- `pipeline.actions.review_outputs.latest_review`.

## Architecture

### Component Structure

| Module | Change |
|---|---|
| `review/rounds/changed_lines.py` (new) | `ChangedLines`: per path, the new-side line ranges a diff range added or changed. `compute_changed_lines(diff_range, cwd)` reads `git diff -U0` hunk headers. |
| `review/rounds/gating_scope.py` (new) | Pure rule: `OutsideReason` enum and `outside_reason(finding, whole, round, margin)` (D1, D5). `move_outside(result, ...)` moves findings and re-derives the verdict (D2). |
| `review/rounds/earlier.py` (new) | Pure: the earlier-findings prompt block, the mapping of open-check statuses to open or closed (D6), and the later review's finding list (D7). |
| `review/table_cells.py` (new) | The cell escaping and table rendering now in `recipes/recipe_merge.py` (`_cell`, `_table`), moved so `review/` can use them. `recipe_merge` imports them. |
| `review/models.py` | `ReviewResult.outside_change` and `earlier_findings`; `ReviewFinding.carried_from`; `StructuredFinding.carried_from`. |
| `review/persistence.py` | Writes the "Earlier findings" and "Outside the change" tables and the `carried-from:` line; the "No gating findings" line counts outside-the-change findings too. |
| `review/parsers.py` | Reads the `carried-from:` tag line, as it reads `conflicts-with:`. |
| `review/builders/code.py` | Renders the optional `earlier_findings` input as a fenced, labelled block, as `_pr_block` does. |
| `data/templates/code.yaml` | The change-4 paragraph; the `earlier_findings` optional input. |
| `pipeline/actions/review_rounds.py` (new) | Decides first or later round, resolves the round range, runs the open check, assembles the result. Called by `ReviewAction` for both the single-model and recipe paths. |
| `pipeline/actions/review.py` | Stamps `review_range_end` in result metadata; calls `review_rounds`; applies `move_outside`. |
| `pipeline/actions/findings_addressed/judge.py` | `judge_residue` takes the action type for usage capture instead of naming `ActionType.GATE`. |
| `pipeline/steps/review.py`, `steps/loop.py` | `round_scope` known key and validation (D4). |
| `cli/commands/review.py`, `review_recipe.py` | Apply `move_outside` to a code review with a diff; print the table. |
| `metrology/review_outcome_models.py`, `stats` outcomes report | `OutcomeFinding.carried`; the report leaves carried findings out of its counts (D8). |
| `config/keys.py` | `review.changed_lines_margin`. |
| `data/pipelines/P6.yaml`, `P56.yaml`, `P456.yaml` | `round_scope: changes` on the code loop's review step. |

`review/rounds/` has no pipeline import, as `review/addressed/` has none.

### Data Flow

First review (no earlier review in scope, or `round_scope` unset):

1. The reviewer runs on the whole diff range, as today.
2. `compute_changed_lines` reads the same range, without the template's exclude patterns.
3. Each CONCERN or FAIL finding located outside those lines moves to `outside_change` with reason `pre-existing`. The verdict is re-derived from what remains (D2).
4. The result's metadata records `review_range_end`: the sha the range ended at.

Later review (`round_scope: changes`, loop iteration 1 or more, and the latest earlier review of the same template has a `review_range_end`):

1. The round range is `<earlier review_range_end>..<this review's range end>`.
2. The reviewer runs on the round range with the earlier review's gating findings in an `earlier_findings` block. When the round range holds no reviewable file, no reviewer is called and there are no new findings.
3. Each new CONCERN or FAIL finding is classified: outside the whole range's lines is `pre-existing`; inside them but outside the round's lines is `earlier-code`; otherwise it gates.
4. The open check decides each earlier gating finding: the byte-identical screen, the exact-match screen against the new findings, then the judge for the rest, then `verify_outcomes`.
5. The result's findings are the earlier findings still open, marked `carried_from`, followed by the new gating findings. The verdict is derived from them.
6. The review file gets the "Earlier findings" table and, when any, the "Outside the change" table.

The verdict, the reviser's feedback, the outcome record and the convergence check all read `ActionResult.findings`, so none of them sees a finding that was moved out, and all of them see a carried finding.

### State Management

No new stored state beyond two additions to existing records:

- `review_range_end` in the review `ActionResult.metadata`, which run state already stores. A resumed run reads it from there.
- `carried` on `OutcomeFinding` (D8).

`first_round` of a carried finding travels on the finding dict (`carried_from`), so a finding carried twice keeps the round that raised it.

## Technical Decisions

### D1 — Pre-existing is decided from changed-line ranges, widened by a configured margin
Status: decided

`compute_changed_lines` runs `git diff -U0 --no-ext-diff <range>` with no exclude patterns and reads each hunk header's new-side start and count. A hunk that only deletes lines counts as the two lines around the deletion point. A file the template's exclude patterns hide from the reviewer is still in the ranges, so a finding in a changed `.yaml` file is not called pre-existing.

A CONCERN or FAIL finding is **outside** when one of these holds:

- its location cites lines (`path:line`, `path:start-end`) in a changed file, and the cited span, widened by the margin on both sides, overlaps no changed range of that file;
- its location names a file (any form, including `path#symbol` and a bare path) that exists in the working tree and is not in the diff.

Every other finding **keeps gating**: location `unverified`; `location_verified` false; a path that does not exist; `path#symbol` or a bare path in a changed file; a malformed finding. Paths are compared as `review.addressed.verification.diff_touches` compares them, by suffix.

The margin is the config key `review.changed_lines_margin`, default 3, the context git shows around a hunk. A reviewer often cites the function's first line or a neighbouring line; three lines keeps those in the gate.

NOTE and PASS findings are not classified. They never gated.

Rejected: asking the reviewer to tag pre-existing findings. Plan baseline (a) forbids it, and the reviewer's own word is what the measurements distrust.

### D2 — A finding outside the change is a table row, not a severity or a tag
Status: decided

An outside finding leaves `ReviewResult.findings` and enters `ReviewResult.outside_change` with its reason. This is the pattern of 437 D6 and 953 D7: every consumer of `findings` (the verdict, the reviser's feedback, the outcome record, the convergence count, Context Forge's gate on the frontmatter) is correct with no change. A new severity or a tag would need each of those to learn to skip it.

- **Review file.** A section `## Outside the change`, placed before `## Findings`, holds one table: Reason, Severity, Category, Location, Title. Cells are escaped by `review/table_cells.py`, so no row reads as a finding when the file is parsed. It is separate from a recipe's "Not gating" tables: those are rendered by `recipes/`, and this rule also applies to a single-model review, which has no Recipe section.
- **Reasons.** `OutsideReason` is a closed enum: `pre-existing` and `earlier-code` (D5). The table shows the enum value.
- **Verdict.** When at least one finding is moved and the verdict is CONCERNS or FAIL with source STATED or DERIVED, the verdict becomes the level of the worst remaining CONCERN or FAIL finding, or PASS when none remains. `verdict_source` becomes DERIVED and `stated_verdict` keeps the reviewer's. An UNKNOWN or IMPOSED verdict is never changed.
- **Empty findings.** When every finding moved, the Findings section holds the existing "No gating findings" line, counting recipe not-gating and outside-the-change findings together.
- **JSON.** `to_dict()` gains one key, `outside_change`, a list of finding objects with a `reason`. No existing key changes.

A recipe's verify stage runs before this rule, so a verifier may be asked about a finding that then moves outside. That spend is accepted; moving the rule into `recipes/` would duplicate it for single-model reviews.

### D3 — The rule applies to every code review with a diff, in a loop or not
Status: decided

`sq review code` and every pipeline code review apply D1 and D2 whenever the review has a diff range. The verdict a person gets from `sq review code 954` is the one the pipeline would get. A review with `--files` or no scope has no diff and nothing is moved. If the changed lines cannot be computed (git fails), nothing is moved, every finding gates, and one WARNING names the git command.

Plan baseline (b) holds: the first review is sent the whole diff, its prompt differs only by the template paragraph of D9, and every finding it raises is in the review file.

### D4 — Later rounds are opted into per review step with `round_scope: changes`
Status: decided

The review step gains the key `round_scope`, with values from one enum: `whole` (the default, today's behavior) and `changes`. The code loop's review step in `P6`, `P56` and `P456` sets `changes`. `sq review code --max N` copies P6's loop body (slice 941), so it gets the same.

A review with `round_scope: changes` runs as a **later** review only when all hold: the loop iteration is 1 or more; `latest_review(prior_outputs)` exists and used the same template; that review's metadata has `review_range_end`. Otherwise it runs as a first review. A loop iteration with `changes` and no usable earlier review logs one WARNING saying so.

Load-time errors, each naming the step and the key:

- `round_scope: changes` on a review whose template takes no `diff` input;
- `round_scope: changes` on a review step outside a loop body;
- `round_scope: changes` in a loop whose body has a gate with policy `findings-addressed`. That gate asks the same question of the same two reviews; with both, the judge runs twice and the gate's exact-match screen reads every carried finding as re-found.

This is how change 3 composes with the gate policy: a loop uses one or the other. No shipped pipeline has both. A loop with `round_scope: changes` has no gate in its body, so slice 952 D4 lets it set `on_not_converging`; the convergence rule then compares carried plus new findings, which is the count that matters.

Rejected: turning later rounds on for every code review in a loop. `implement`, `implement-plan` and `fix-reviewed` review a range that does not end at a working-tree snapshot, and a user pipeline with a `findings-addressed` gate would change behavior without asking.

### D5 — The round's diff runs from the earlier review's range end to this one's
Status: decided

Every code review with a diff records `review_range_end`: the tree sha when the range ended at a working-tree snapshot (#395), else the resolved commit sha of the range's end. The round range is `<earlier end>..<this end>`, which `git diff` accepts for trees and commits alike. It holds what the reviser changed whether or not the reviser committed.

- The reviewer is sent the round range as its `diff` input, with the template's exclude patterns. It may read any file.
- A new finding inside the whole range's lines but outside the round's lines moves to "Outside the change" with reason `earlier-code`. The reviewer was told to report only on the round's changes; this enforces it by line range, as D1 does. A finding with no verifiable location keeps gating.
- A round range with no reviewable file (the reviser changed nothing, or only excluded files) makes no reviewer call. The open check still runs.

### D6 — The open check is slice 305's screens and judge, and anything undecided stays open
Status: decided

The earlier findings checked are the earlier review's CONCERN and FAIL findings in `ActionResult.findings`: its own carried findings and its new ones. Findings it moved outside are not checked again.

1. `compute_diff_since(<earlier end>)` gives the `RoundDiff`. A git failure leaves every earlier finding open, with a WARNING.
2. An empty diff: `screen_byte_identical`. Every earlier finding is open and no model is called.
3. `screen_exact_match` against the new findings. A match means the reviewer raised it again despite the instruction: the earlier finding is open and the matching new finding is dropped as a repeat.
4. The residue goes to `judge_residue`, then `verify_outcomes`. The judge's model is the `judge.findings-addressed` template's own; the review step's model is a recipe name and cannot be used.

Status to result:

| Status | Result |
|---|---|
| `addressed` | closed |
| `moved`, successor among the new gating findings | closed; the successor gates as a new finding |
| `moved`, successor not among the new gating findings | open |
| `unaddressed` | open |
| `disputed` | open |
| judge failed, or no status line for the finding | open |

Open is the fail-closed direction: an undecided finding goes back to the reviser, as plan baseline (c) and slice 305 require. The reviser's own outcome answer (slice 955) is never read here.

The judge's spend is captured under the review action, so it counts toward the run's totals and cost cap.

### D7 — A later review's file lists every earlier finding and marks the carried ones
Status: decided

- **Findings.** Carried findings come first, in the earlier review's order, with their original severity, category, location, title and description. Each has a tag line `carried-from: <round>` after `location:`, where the round is the `revision_number` of the review that first raised it and 0 is the first review. New findings follow with no tag. The location of a carried finding is the one first cited; lines may have moved since.
- **"Earlier findings" table.** A section `## Earlier findings`, before `## Findings`: one row per earlier finding checked, with its id in the earlier review, severity, location, title, result (`open` or `closed`), what decided it (the `SettlingScreen` value) and the note. Cells are escaped. A first review has no such section.
- **Summary line.** The review's summary gains one line: carried N, new M, closed K.
- **Reviser.** The feedback block labels a carried finding "(carried: still open after the last round)". It is numbered and answered like any other.

This meets plan baseline (d).

### D8 — A carried finding is recorded as carried and counted once
Status: decided

`open_outcomes` records every CONCERN and FAIL finding of each review. A carried finding would otherwise be recorded once per round and counted as several findings. `OutcomeFinding` gains `carried: bool`, default false, set from the finding's `carried_from`. `sq stats outcomes` leaves carried findings out of every count, so a finding is counted at the review that raised it, with the outcome the reviser gave it there. Findings moved outside the change are not in `findings` and are not recorded. Whether the open check contradicted an earlier `fixed` answer is not reported in this slice.

The field is optional with a default, so records written before this slice read as not carried.

### D9 — The template change is measured before it ships, and ships only if recall holds
Status: decided

`data/templates/code.yaml` gains one paragraph in its system prompt, as its own commit:

- when you find a defect, look for every other place the same defect occurs in the changed code and name each in the finding's body as `path:line`; report the class once, not once per place;
- `location:` is the changed line that causes the defect; when a change breaks code elsewhere, cite the changed line and describe the affected place in the body.

The second point supports D1: a break in an untouched caller is located at the change that caused it, so it gates.

Measurement, from the slice branch, with the scripts of `user/reference/review-recall-results/20261122-martian/` as 953 D8 left them:

- **Builds.** The old template is run from a git worktree at the commit before the template commit; the new from the slice branch. `SQ` selects each. Recipe: `haiku-line-pass`, the default code gate.
- **Public set.** Two runs of each template on the 50 PRs. Scored on every finding the reviewer raised: the JSON `findings` plus `outside_change` (`convert.py` gains an option that adds them). Recall is the mean of the two runs.
- **Ten original cases.** Three runs of each template, scored by the runbook's hit rule against the 14 known bugs.
- **Rule.** The paragraph ships when the new template's mean recall on the public set is no more than 2.5 points below the old one's (half the single-run spread RESULTS.md records) and its hits on the ten cases, summed over three runs, are not fewer. If either fails, the template commit is reverted on the branch, the result is recorded, and the rest of the slice ships.
- **Also recorded.** From the new template's public runs: how many findings D1 moved outside, and each of those that matched a golden comment. This measures the risk of change 1.

Results go in `20261122-martian/RESULTS.md` as a dated section, and `ANSWERS.yaml` gains an answer with the numbers. Labels applied by the implementing agent are stated as an agent's, as 953 D8 does.

### D10 — Document review loops get none of this
Status: decided

Changes 1 and 2 read a diff's line ranges. A document review takes no diff, and its findings cite section names. Change 3 could carry findings across document rounds, but a document revise regenerates sections, so the round has no line ranges to scope the reviewer to, and the open check alone is what `findings-addressed-cycle` already offers as a gate. `round_scope: changes` is refused on those templates (D4). The design loop that was reviewed at FAIL three times stays covered by slice 952's pause.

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

Config: `review.changed_lines_margin` (integer, 0 or more, default 3).

### Database / Storage Schema

`OutcomeFinding.carried: bool = False` in the `review_outcome` record. No other stored field. The task that adds it checks how a build older than this slice reads a record holding the field, and states the result in the CHANGELOG entry if such a build skips the record.

## Integration Points

### Provides to Other Slices

- `review/rounds/changed_lines.py` is usable by any later rule that needs a change's line ranges.
- `sq stats outcomes` rows before and after this slice are the measure of whether it works (955).

### Consumes from Other Slices

- 305's screens, judge and verification. A judge failure leaves findings open; the review still completes.
- 437's cell escaping and "No gating findings" line.
- 955's outcome record.
- 953's verify stage is untouched; a disputed finding is already out of `findings` before D1 runs.

## Success Criteria

### Functional Requirements

- [ ] A CONCERN or FAIL finding whose cited lines, widened by the margin, overlap no changed line is in the "Outside the change" table with reason `pre-existing`, is absent from `ReviewResult.findings`, and does not set the verdict.
- [ ] A finding citing a file that exists and is not in the diff is moved the same way; a finding with location `unverified`, a failed location check or a symbol-only location in a changed file keeps gating.
- [ ] The changed lines are read from the diff with no exclude patterns.
- [ ] A review whose findings all moved has verdict PASS, source DERIVED, and the "No gating findings" line; an UNKNOWN or IMPOSED verdict is unchanged.
- [ ] `sq review code` with a diff applies the same rule and its JSON has `outside_change`.
- [ ] A first review is sent the whole diff range and no `earlier_findings` block.
- [ ] With `round_scope: changes`, a loop's review is sent the range from the earlier review's `review_range_end` to its own, and the earlier gating findings in its prompt.
- [ ] A new finding inside the whole diff's lines and outside the round's lines is moved with reason `earlier-code`.
- [ ] An earlier finding is closed only by an `addressed` status that `verify_outcomes` did not downgrade, or a `moved` status whose successor is a new gating finding; every other case leaves it open.
- [ ] A later review's findings are the open earlier findings, each with `carried-from`, then the new gating findings; its verdict is derived from them.
- [ ] A later review's file has the "Earlier findings" table with one row per earlier finding checked.
- [ ] The reviser's feedback holds carried findings, labelled, and no finding that was moved outside.
- [ ] A carried finding is stored with `carried: true` and `sq stats outcomes` does not count it.
- [ ] `P6`, `P56` and `P456` set `round_scope: changes` on the code loop's review step; no other pipeline file changes.
- [ ] The three load-time refusals of D4 name the step and the key.
- [ ] RESULTS.md has D9's dated section and `ANSWERS.yaml` its numbers; the template paragraph is in `code.yaml` only if D9's rule passed.

### Technical Requirements

- [ ] `ruff format`, `ruff check` and `pyright` pass with zero errors.
- [ ] `outside_reason`, the hunk-header parser, the status mapping and the later-round finding list are tested as pure functions. The hunk parser's fixture is real `git diff -U0` output, including a pure deletion, a new file, a rename and a binary file.
- [ ] The later-round path is tested with an injected reviewer and judge, for a single-model review and a recipe review.
- [ ] A git failure in `compute_changed_lines` and a judge failure in the open check each have a test asserting the WARNING and that findings keep gating.
- [ ] `recipes/recipe_merge.py` renders the same tables as before the cell helpers moved.
- [ ] `docs/PIPELINES.md` describes `round_scope`; the review documentation describes "Outside the change"; the CHANGELOG has an entry.

### Integration Requirements

- [ ] A `P6` run whose first code review is CONCERNS completes a revise round whose review file has `revision_number: 1`, an "Earlier findings" table and a round diff range in its recorded inputs.
- [ ] A run paused in the loop and resumed runs its next review as a later review, reading `review_range_end` from run state.

### Verification Walkthrough

Run from the slice branch's checkout; `.venv/bin/sq` is the checkout's build. None of these commands' outputs exist until the slice is implemented.

1. Pre-existing findings on a real change:
   ```bash
   .venv/bin/sq review code --commit <sha> -v
   ```
   Pick a commit that changes a few lines of a large file. The output prints the verdict and, when the reviewer raised a finding away from the changed lines, an "Outside the change" table with reason `pre-existing`. Add `--json` and check the `outside_change` key. Compare each row's location with `git diff -U0 <sha>^ <sha>`: no row's lines fall within 3 lines of a hunk.
2. The margin:
   ```bash
   sq config set review.changed_lines_margin 0
   .venv/bin/sq review code --commit <sha> -v
   sq config unset review.changed_lines_margin
   ```
   A finding one or two lines from a hunk now moves outside.
3. A later round, without a pipeline run:
   ```bash
   .venv/bin/sq review code <slice> --max 2 -v
   ```
   on a slice branch with a planted defect. The first review file is unchanged in shape. The second, `revision_number: 1`, has the "Earlier findings" table, `carried-from: 0` on any finding still open, and a summary line with the carried, new and closed counts.
4. In `P6`:
   ```bash
   .venv/bin/sq run P6 <slice> --max-cost 10 -v
   ```
   After a revise round, open the round's review file under `project-documents/user/reviews/` and confirm the same sections. In the run log, the reviewer's prompt for that round names a diff range between two shas, not the slice's merge-base range.
5. The refusals:
   ```bash
   .venv/bin/sq run <a copy of findings-addressed-cycle with round_scope: changes on its loop's review> --validate
   ```
   Validation fails naming the step and `round_scope`.
6. The record:
   ```bash
   .venv/bin/sq stats outcomes --since <YYYYMMDD of the run>
   ```
   The finding counts for the run of step 4 equal the findings first raised, not that number plus the carried ones.
7. Read the dated section this slice adds to `user/reference/review-recall-results/20261122-martian/RESULTS.md`: recall of the old and new template on both sets, the rule's result, and the real findings change 1 moved outside.

### Test Cases

- Finding at `src/a.py:42`, hunk adds lines 40-44: gates.
- Finding at `src/a.py:48`, hunk adds lines 40-44, margin 3: gates; margin 0: outside.
- Finding at `src/a.py:300`, hunk adds lines 40-44: outside, `pre-existing`.
- Finding at `src/a.py:38-41` overlapping a hunk at 40-44: gates.
- Finding at `src/untouched.py:10`, file exists, not in diff: outside.
- Finding at `src/untouched.py#func`, file exists, not in diff: outside.
- Finding at `src/a.py#func`, file in diff: gates.
- Finding at `src/missing.py:10`, file does not exist: gates.
- Finding with location `unverified`: gates.
- Finding with `location_verified` false: gates.
- Finding citing `a.py:42` when the diff path is `src/a.py`: matched by suffix, gates.
- Finding in a changed `.yaml` file the template excludes from the reviewer's diff: gates.
- Hunk that only deletes lines at new-side position 50: a finding at line 50 or 51 gates.
- New file: every line is changed; any cited line gates.
- NOTE finding outside the change: stays in `findings`.
- Review with FAIL stated, one FAIL finding moved, one CONCERN left: verdict CONCERNS, source DERIVED, `stated_verdict` FAIL.
- Review with an IMPOSED FAIL and all findings moved: verdict FAIL.
- `compute_changed_lines` git failure: nothing moved, WARNING logged.
- Review with `--files` and no diff: nothing moved, no table.
- `round_scope: changes` at loop iteration 1 with no earlier review metadata: whole-diff review, WARNING logged.
- Round range with no changed file: no reviewer call, no judge call, every earlier finding open, verdict from them.
- Round range changing only excluded files: no reviewer call, the judge is asked.
- Reviewer repeats an earlier finding at the same location and category: one carried finding, no duplicate.
- Judge says `addressed` for a finding whose file the round did not touch: `disputed`, open.
- Judge says `moved` to a successor that was moved outside as `earlier-code`: open.
- Judge raises a provider error: every residue finding open, WARNING logged, review completes.
- Every earlier finding closed and no new finding: verdict PASS.
- Finding carried through two rounds: `carried-from` stays 0.
- Earlier-findings title containing `|` and `### [FAIL] `: one table row, no finding parsed from the saved file.
- Saved later-round file parsed back: `carried_from` is read from the tag line.
- Outcome report over a run with one finding carried twice: counted once.
- `round_scope: changes` on a `slice` template review: refused at load.
- `round_scope: changes` on a review step outside a loop: refused at load.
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
2. `changed_lines.py` with the hunk parser and its real-diff fixtures; the config key.
3. `gating_scope.py`: `outside_reason`, `move_outside`, the verdict rule; model fields; persistence of the "Outside the change" table; JSON key.
4. Wire D1 to D3 into the pipeline review action and both CLI review paths. Commit: change 1 is complete and usable alone.
5. `review_range_end` stamping; the `round_scope` key and its validation.
6. `earlier.py`, the `earlier_findings` template input and prompt block, `review_rounds.py` with the open check, the `carried-from` tag in the writer and parser, the "Earlier findings" table, the feedback label.
7. The outcome record's `carried` field and the report.
8. The three pipeline files; docs and CHANGELOG.
9. The template paragraph as its own commit, then D9: run, judge, apply the rule, write RESULTS.md and `ANSWERS.yaml`.

### Special Considerations

- D9 spends on the subscription (about 200 recipe reviews on the public set and 60 on the ten cases) and on OpenRouter for the harness judge. It is part of this slice's implementation.
- `compute_changed_lines`, the round-range resolution and the open check's git calls run in `asyncio.to_thread` from the review action, as its other git calls do.
- Finding text placed in the `earlier_findings` block is model-written. It is collapsed to one line per finding and fenced, as the judge's finding lines and the PR block are.
