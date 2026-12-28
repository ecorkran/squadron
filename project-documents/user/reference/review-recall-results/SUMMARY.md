---
docType: reference
project: squadron
dateCreated: 20261117
dateUpdated: 20261228
status: draft
---

# Model benchmark: what we measured and what it says

The short version of [RESULTS.md](RESULTS.md) (27 sections of tables) for a person. The same answers in a form an agent can look up: [ANSWERS.yaml](ANSWERS.yaml). Where the two disagree, RESULTS.md and the data files are the source.

**Model names.** Claude models are written as the model id and the effort they were run with, `claude-opus-5-5 (high)`, not the squadron alias: an alias moves to the next model, a result does not. In running text a bare haiku, sonnet, opus or fable means claude-haiku-5-5, claude-sonnet-5-5, claude-opus-5-5 or claude-fable-5-2. Other names are listed in [RESULTS.md](RESULTS.md#which-model-each-name-means).

## Who does what today

The standing answer, as of 2026-11-29. The dearer models write, `haiku-xhigh` reviews, and the Project Manager rules on what neither can settle. A slice that changes a model default says which row it changes and updates this table.

The "Shipped default" column names live aliases. On 2026-12-22 `opus`, `opus-high`, `sonnet` and `sonnet-high` moved to Opus 5.6 and Sonnet 5.6. The next section has their results; the evidence columns below are from before them, about 5.5. `opus5`, `opus5-high`, `sonnet5` and `sonnet5-high` are the measured models.

| Job | Shipped default | Is that the measured best? | Evidence |
|---|---|---|---|
| Write slice designs | `opus-high` since 2026-12-23, before that `fable-medium` (`P4`, `P45`, `P456`, `slices-plan`) | Yes, see Claude 5.6 below. On 5.5: claude-fable-5-2 (medium) 14 wins, 2 losses, 3 ties in pairwise judging; claude-opus-5-5 (high) second | Medium |
| Write task files | `opus-high` (`P5`, `P45`, `P456`, `P56`, `tasks-plan`) | Probably: claude-opus-5-5 (high) or claude-fable-5-2 (medium) | Low (4 slices) |
| Review slice designs and task files | `haiku-xhigh`, one run | Best for the money. Of 82 flaws: claude-haiku-5-5 (xhigh) 62 and 57 for $0.33, claude-opus-5-5 (high) 64 for $1.25, claude-fable-5-2 (high) 67 for $3.06. Two claude-haiku-5-5 (xhigh) runs find 68 of 78 for $0.66 | High on value; medium on who is top (runs differ by 3 to 6 flaws) |
| Write code | `opus-high` since 2026-12-24, before that `sonnet` (`P6`, `P56`, `P456`, `implement`, `implement-plan`) | Yes, see Claude 5.6 below | Medium |
| Review code and pull requests | `sonnet-high-behavior` since 2026-12-23 (one `sonnet-high` review, behavior findings gate), before that `haiku-line-pass` | Yes, see Claude 5.6 below | Medium-high (two public sets, Claude and GPT judges) |
| Architecture documents | `opus-high` writes, `fable-medium` reviews (`P2`, the `arch` template) | Not settled: 19 flaws, the current templates changed nothing here, and writers were never compared | Low |

Planned: slice 435 changes the third row to two `haiku-xhigh` runs with duplicates merged, on a document's first review only.

## Results at a glance (2026-12-24)

High effort unless named otherwise. List prices. AI judges scored everything, so gaps of a few points mean nothing.

What the code review results mean, why the earlier default was wrong and what can be claimed from them: RESULTS 26.

### Reviewing code and pull requests: claude-sonnet-5-6 is the default

| Reviewer | 123 PRs: bugs of 289 | High severity, of 50 | Comments that match a known bug | Our 50 PRs: bugs of 139, by run | Price | Time |
|---|---|---|---|---|---|---|
| **claude-sonnet-5-6** | **252, 249 (87%, 86%)** | 49, 49 | 49%, 49% | 108, 106 | $0.31 | 0.9 min |
| claude-fable-5-2 | 249 (86%) | 50 | 50% | 117 | $1.33 | 1.7 min |
| claude-opus-5-6 | 248 (86%) | 49 | 51% | 104, 103 | $0.64 | 0.8 min |
| claude-opus-5-5 | 221 (76%) | 47 | 48% | 105, 106 | $0.38 | 0.9 min |
| meta/muse-ember-1.1 | 217 (75%) | 44 | 41% | 113, 114 | $0.03 | 2.1 min |
| `haiku-line-pass` (the default before) | 185, 186 (64%) | 43 | 46% | 99, 102 | $0.10 | 2.8 min |
| claude-sonnet-5-5 | 184 (64%) | 42 | 38% | 118, 104 | $0.15 | 0.5 min |
| deepseek/deepseek-v4.1-flash-1214 | 184 (64%) | 42 | 35% | 108 | $0.02 | 3.2 min |

Squadron's instructions, CONCERN and FAIL findings only. Price and time are from the 123. Two numbers are two runs.

### On our own bugs, which no model can have seen (2026-12-28, RESULTS 27)

| Reviewer | Bugs of 67, by run | From November 2026 on, of 55 | High severity, of 11 | Price |
|---|---|---|---|---|
| claude-opus-5-6 | 52, 54 | 42, 44 | 10, 11 | $1.06, $0.85 |
| **claude-sonnet-5-6** | **51, 46** | 41, 36 | 11, 10 | $0.50, $0.40 |
| claude-opus-5-5 | 22, 31 | 15, 23 | 4, 4 | $0.64, $0.45 |
| claude-sonnet-5-5 | 24, 20 | 16, 16 | 3, 1 | $0.24, $0.14 |

The 5.6 models' lead over 5.5 is larger here than on public PRs, so it does not come from having seen the fixes. Most of this code was written by the 5.5 models, which may make them look worse than they are. claude-opus-5-6 may be slightly ahead of claude-sonnet-5-6, for twice the price: not settled, and the default stays.

### Squadron's reviewer against Claude Code's `/code-review`, both on claude-sonnet-5-6

| Reviewer | 123 PRs: bugs of 289 | Match | Our 50 PRs: bugs of 139 | Match | Price |
|---|---|---|---|---|---|
| Squadron, all it wrote | 263, 262 | 35%, 36% | 115, 114 | 27%, 27% | $0.31 |
| Squadron, without notes | 252, 249 | 49%, 49% | 108, 106 | 31%, 30% | $0.31 |
| Built-in, its default limit of 10 | 256 | 41% | 97 | 29% | $0.28 |
| Built-in, no limit | 271 | 41% | 111 | 28% | $0.29 |

A tie once the limit is off and both are counted the same way. What the limit does: RESULTS 25.

### Reviewing designs and task files: two claude-haiku-5-5 (xhigh) runs on the first draft

| Reviewer | Flaws, of 82 | Price a document |
|---|---|---|
| **claude-haiku-5-5 (xhigh), two runs** | 70 | $0.71 |
| claude-haiku-5-5 (xhigh) with claude-sonnet-5-6 | 71 to 74 | $1.11 |
| claude-sonnet-5-6, one run | 68, 67 | $0.75 |
| claude-opus-5-6, one run | 64, 67 | $1.47 |
| claude-haiku-5-5 (xhigh), one run | 65, 60 | $0.36 |

### Writing code: claude-opus-5-6

Wins, losses, unclear over seven slices, one try each.

| Writer | Against claude-opus-5-6 | Against claude-sonnet-5-6 | Against the shipped code | Price a slice |
|---|---|---|---|---|
| **claude-opus-5-6** | | 5-1-1 | 6-0-1 | $9.35 |
| claude-sonnet-5-6 | 1-5-1 | | 5-1-1 | $5.36 |
| claude-sonnet-5-5 | 0-5-1 | 0-7-0 | 4-3-0 | $6.18 |

## Claude 5.6 (2026-12-22, RESULTS 24)

| Job | Result | What it says about the default | Confidence |
|---|---|---|---|
| Write slice designs | claude-opus-5-6 (high) never lost under either judge (14-0-6, 19-0-1), at $4.29 a draft against $5.57 for claude-fable-5-2 (medium) | `opus-high` replaced `fable-medium` as the default on 2026-12-23 | Medium (5 slices, Claude judges) |
| Write task files | claude-opus-5-6 (high) first under both judges (15-0-1, 13-2-1), 4 of 4 accepted; claude-sonnet-5-6 (high) second at $2.33 | Keep `opus-high`, now 5.6 | Medium-low (4 slices) |
| Review designs and task files | claude-sonnet-5-6 (high) 68 and 67 of 82 flaws, up from 52 for claude-sonnet-5-5 (high); claude-haiku-5-5 (xhigh) 65 and 60 at half the cost. claude-haiku-5-5 (xhigh) twice 70, claude-haiku-5-5 (xhigh) with claude-sonnet-5-6 (high) 71 to 74 | Keep two claude-haiku-5-5 (xhigh) runs; claude-sonnet-5-6 (high) is the choice when time matters (2 minutes against 8) | Medium |
| Review code | Scored on whole findings (RESULTS 25): on 123 public PRs claude-sonnet-5-6 (high) 252 and 249 of 289 bugs in two runs at $0.31, claude-opus-5-6 (high) 248 at $0.64, `haiku-line-pass` 185 at $0.10; on our 50 PRs 108 and 106, 104 and 103, 99 and 102 of 139 | `sonnet-high-behavior` replaced `haiku-line-pass` as the default on 2026-12-23. The earlier advice to keep `haiku-line-pass` came from title-only scoring. Claude Code's built-in review on the same model ties it when both are counted the same way (RESULTS 25) | Medium-high |
| Write code | Seven finished slices, pairs judged by claude-fable-5-2 (high): claude-opus-5-6 (high) 5-1-1 against claude-sonnet-5-6 (high) and 5-0-1 against claude-sonnet-5-5 (high), at $9.35 a slice against $5.36 and $6.18 ([details](../head-to-head/20261224-code-writers.md)) | `opus-high` replaced `sonnet` on 2026-12-24; `sonnet-high` is the cheaper choice | Medium (7 slices, one judge) |

## What was measured

| Experiment | Cases | Reviews or drafts | Where |
|---|---|---|---|
| Code review recall and precision | 10 real merged diffs, 14 known bugs (7 more cases, 7 known bugs, run 1) | 13 configs, mostly one run each; 3 runs for grid 2 | RESULTS 1-4, 13 |
| Combs on code reviews | the same 10 cases, 4 reviewers | 480 comb calls, 12 comb models | RESULTS 5-6 |
| Design review, first pass | 9 cases (slice designs and one task breakdown), 25 flaws | 36 reviews | RESULTS 14 |
| Design review, 3 runs | the same 9 cases | 162 reviews, 6 configs | RESULTS 15 |
| Design review on mined cases | 43 cases (19 arch, 32 slice, 31 task flaws; 82 flaws in all) from squadron, context-forge and migratory history | 258 + 344 + 43 reviews, up to 7 configs | RESULTS 16-17 |
| Writers | 5 design slices, 4 task slices | 4 writers per slice, claude-opus-5-5 (high) judging both orders | RESULTS 17 |
| Comb on design reviews | the 43 mined cases, claude-haiku-5-5 (xhigh) reviews | 129 comb calls | RESULTS 18 |
| Cheap OpenRouter design reviewers | the 43 mined cases | glm52, glm-flash, deepseek4-flash, minimax, one run each | RESULTS 19 |
| More cheap and mid-price design reviewers | the 43 mined cases; a 15-case subset for the dearer models | mimo, hy4, minimax31-flash, qwen38 family, luna-r-high on 43; glm53, kimi3, terra and sol on 15 | RESULTS 20 |
| Code review on a public benchmark (2026-11-22) | Martian Code Review Bench: 50 public PRs, 139 bug-type golden comments | 7 reviewer runs of 50 (claude-haiku-5-5 (xhigh) twice, claude-fable-5-2 (high), sol-r, line pass twice, a rules variant), combs, three verifiers; one outside judge model | RESULTS 21 |
| Re-cut of the stored data (2026-11-22) | the 1,281 graded design reviews and the grid 2 code grades | no new reviews | RESULTS 22 |
| Document reviews on the current templates (2026-11-22) | the 43 mined cases | 258 new reviews (claude-haiku-5-5 (xhigh) and claude-sonnet-5-5 (high) twice, claude-opus-5-5 (high), claude-fable-5-2 (high)) against the stored ones | RESULTS 23 |

A design flaw counts only if the document contradicts itself, its parent or the code, omits a success criterion, or has a task that cannot be done as written. Later decisions and scope changes never count. Flaws were mined from review history and checked against the text at that commit.

## Answers

Confidence is about the evidence, not the model.

| Question | Answer | Confidence |
|---|---|---|
| Best code review setup (2026-11-22) | claude-haiku-5-5 (xhigh) plus a no-tools line pass, with only the behavior categories counted: 69.1% and 66.9% recall at 33.4% and 34.8% precision on the public benchmark, $0.13 a review. claude-haiku-5-5 (xhigh) alone: 64.7% and 59.7% at 25.7% and 23.8%. claude-fable-5-2 (high) alone: 64.0% at 27.5% for $1.43. Shipped as the `haiku-line-pass` recipe (slice 437), the default code reviewer since 0.24.38. | Medium-high (two runs, one judge model, one benchmark) |
| Cheap code reviewers (2026-12-16) | Muse Ember 1.1 alone: 61.2% and 60.4% recall at 35% precision for $0.026 a review, against 63.3% and 66.2% at 33-34% for the default under the same judge. Muse Ember plus DeepSeek V4.1 Flash 1214 (the opt-in `ember-deepseek` recipe): 75.5% and 67.6% at 31.2% and 30.3% for $0.043. On our own ten cases the pair hit 13 of 42 against the default's 20, so the default stays. | Medium (two public runs of each; three runs on ten cases with 14 known bugs, labelled by a model) |
| Do the 2026-11-21 review templates matter | Yes, for slice designs and task files. Flaws that need the code found went from 13 to 27 and 24 of 35 (claude-haiku-5-5 (xhigh)), 7 to 26 and 24 (claude-sonnet-5-5 (high)), 9 to 26 (claude-opus-5-5 (high)), 19 to 32 (claude-fable-5-2 (high)). Document-only flaws did not move. Architecture reviews did not move. The document-review numbers below this row that predate 2026-11-22 are from the old templates. | High on the direction; the size rests on one stored run |
| Worst reviewer | On the old templates, Sonnet at any effort: about 40% recall against 47-57% for the other Claude configs, and last in the code grid. On the current templates claude-sonnet-5-5 (high) is within a few flaws of claude-haiku-5-5 (xhigh) on documents (57 and 54 of 82 against 62 and 57), because it now reads. It still barely reads architecture documents. Not rerun on code. | High for the old templates; medium for the new |
| Best design reviewer for the money | claude-haiku-5-5 (xhigh). Current templates: 62 and 57 of 82 flaws for $0.33 a review; claude-fable-5-2 (high) 67 for $3.06, claude-opus-5-5 (high) 64 for $1.25, claude-sonnet-5-5 (high) 57 and 54 for $0.45. Old templates: $0.34 a review and a tie with the dearer configs (43.7 flaws per run, claude-fable-5-2 (medium) 46.3, claude-opus-5-5 (high) 42.7). | High on value; medium on who is top, because the run-to-run spread is 3-6 flaws |
| Cheap reviewers (OpenRouter) | minimax31-flash finds 43 of 82 for $0.04 a review (claude-haiku-5-5 (xhigh) 44 for $0.24) and is best on slice designs (20 of 32). hy4 45 at $0.19; mimo 38, qwen38-flash 38 and glm-flash 37 at $0.06-0.07; hy4-flash 32 and mimo-flash 31 at about a cent. Not worth a slot: glm52, minimax (M3), qwen38-27b, luna-r-high. claude-haiku-5-5 (xhigh) plus minimax31-flash find 58 of 82, as many as claude-haiku-5-5 (xhigh) plus claude-fable-5-2 (medium). | Medium (one run; precision not measured) |
| Dearer and OpenAI reviewers | glm53 (6 of 22 on a 15-case subset, $0.40 a review), kimi3 (12), qwen38 (10), qwen38-max (13, $0.74), sol and terra (9 each), luna (2) do not beat the cheap models. | Low (22 flaws) |
| Design review against code review | claude-haiku-5-5 (xhigh) leads both. The rest differs: sol (Codex) found 12 of 42 known bugs at 79% precision on code, and 2 of 25 flaws on design. | Medium (sol design: 9 cases, one run) |
| Combs | Code: on our own 10 cases the claude-opus-5-5 (high) comb kept 91% of real findings and all known bugs. On the public benchmark it dropped 29 of 85 real hits, 5 of them critical, nearly all for being unlikely or minor, not for being false. Recipes that end in an claude-opus-5-5 (high) comb are no longer shipped (PM, 2026-11-22, #389), and the shipped comb prompt now asks only whether a finding is true. Design: the claude-opus-5-5 (high) comb keeps 78% of real findings, loses 7 of 58 distinct flaws, and costs three times the review. | Medium |
| Two reviewers | Code: claude-haiku-5-5 (xhigh) plus the line pass is the pair that pays (row 1); sol-r adds 2 hits and 72 false flags to claude-haiku-5-5 (xhigh). Documents, current templates, of the 78 flaws a model saw: claude-haiku-5-5 (xhigh) twice 68 ($0.66), claude-haiku-5-5 (xhigh) plus claude-sonnet-5-5 (high) 67 ($0.78), claude-haiku-5-5 (xhigh) plus claude-fable-5-2 (high) 72 ($3.39), claude-fable-5-2 (high) alone 67 ($3.06). Old templates: claude-fable-5-2 (medium) plus claude-haiku-5-5 (xhigh) 66 of 82. | Medium |
| Best writer | Designs: claude-fable-5-2 (medium) (14 wins, 2 losses, 3 ties), then claude-opus-5-5 (high). Tasks: claude-opus-5-5 (high) or claude-fable-5-2 (medium). claude-haiku-5-5 (xhigh) and claude-sonnet-5-5 (high) write poor designs and lose to the original. | Medium for design; low for tasks (4 slices, thin fable sample) |
| Effort | Opus: high beats medium (42.7 against 38.7). Sonnet: no effect. Fable: high 52, medium 49 on one run, inside noise. | Medium for opus, low for fable |
| Hardest case kind | On the old templates, slice designs: 25 of 32 flaws found by anyone (arch 18 of 19, tasks 25 of 31). On the current templates slice designs are the best covered: one reviewer finds 25 to 30 of 32. Architecture is where the new templates changed nothing (10 to 15 of 19, as before). 4 of 78 flaws were found by none of the new reviews. | Medium |
| Does severity sort findings | No, on documents: 74-100% of real hits are labelled CONCERN or NOTE. On code, FAIL is 87% real for claude-haiku-5-5 (xhigh) and CONCERN 17%. | Medium (stored data, agent grades) |
| Does agreement between verifiers filter findings | No. Three verifiers from three model families all kept 166 of claude-haiku-5-5 (xhigh)'s 230 behavior findings, 93 of which match no golden comment. Agreement ranks findings; it does not separate real from false. | Medium |

## Recipes worth keeping

Ideas that came out of the data, so they are not lost:

- **Code review: claude-haiku-5-5 (xhigh) plus a no-tools line pass, behavior categories only (2026-11-22).** The line pass is plain haiku reading the changed lines of the diff for slips (`20261122-martian/rules-line-pass.md`): a cent and 20 seconds a review, and the best precision of any squadron entry (47.5%). It finds the small slips claude-haiku-5-5 (xhigh) skips while reading deeply. The pair is slice 437.
- **Filter finding categories after the review; never tell the reviewer to leave categories out.** The categories outside behavior held 120 of claude-haiku-5-5 (xhigh)'s 260 false flags and 5 of its 90 hits. Telling the reviewer to omit them cost ten more hits for the same precision.
- **A comb should ask only whether a finding is true.** Asking what "should be fixed before merge" made claude-opus-5-5 (high) drop true findings as minor.
- **Review templates that make the reviewer read:** the whole document in the prompt, criteria that say to open the code, and a per-section list of what was checked (#382). On documents this did more than any change of model.
- **Code review: claude-haiku-5-5 (xhigh) and sol in parallel, then an claude-opus-5-5 (high) comb. Withdrawn 2026-11-22 (#389).** On the 10 original cases (one run) the comb cut 57% of the findings and lost 3 of 33 real issues. On the public benchmark the same recipe fell to 43.9% recall, below claude-haiku-5-5 (xhigh) alone.
- **Two-stage comb on code (luna-r, then claude-opus-5-5 (high)):** 89% precision, 12 of 14 known bugs kept on the original cases. Ends in the claude-opus-5-5 (high) comb, so the same withdrawal applies.
- **Design review: claude-haiku-5-5 (xhigh) by default, no comb.** A second claude-haiku-5-5 (xhigh) run is the cheapest step up on the current templates (68 of 78 for $0.66). On the old templates claude-fable-5-2 (medium) as a second pass found 66 of 82.
- **Writers: let claude-fable-5-2 (medium) write designs.** Its drafts also beat the original design in the pairwise judging (strength 4.57 against 1.38).
- **Repeat runs help only some models.** claude-haiku-5-5 (xhigh) finds 58 flaws over three runs against 42 in one; sol finds the same bugs every run, and sol-high gains from repeats.
- **Cheap judges are not enough:** the writer judge was claude-opus-5-5 (high) and was consistent 84-86% of the time in both orders; it also judged its own drafts, which may flatter claude-opus-5-5 (high).
- **Batch variants** (about half price, asynchronous) fit single-shot jobs only: no-tool reviews, combs with the text pasted in, grading. Squadron has no batch support.

## Costs

API-equivalent dollars on a subscription, not charges. Design review per review: hy4-flash $0.01, minimax31-flash $0.04, glm-flash $0.06, mimo $0.07, hy4 $0.19, claude-haiku-5-5 (xhigh) $0.24-0.34, claude-opus-5-5 (medium) $0.79, claude-opus-5-5 (high) $0.96, claude-fable-5-2 (medium) $2.10. Code review per review: claude-haiku-5-5 (xhigh) $0.53-0.62, claude-sonnet-5-5 (high) $0.52-0.57. Design writing per draft (two rounds with a haiku reviewer): claude-haiku-5-5 (xhigh) $0.95, claude-sonnet-5-5 (high) $1.99, claude-opus-5-5 (high) $3.47, claude-fable-5-2 (medium) $4.88. Comb per call: code $0.26 (claude-opus-5-5 (high)), design about $1.00. Grading is about 60k tokens per case with one Sonnet agent.

From 2026-11-22. Code review per review on the public benchmark: line pass $0.01, claude-haiku-5-5 (xhigh) $0.12, sol-r $0.13, the pair $0.13, claude-fable-5-2 (high) $1.43. Document review per review on the current templates: claude-haiku-5-5 (xhigh) $0.33, claude-sonnet-5-5 (high) $0.45, claude-opus-5-5 (high) $1.25, claude-fable-5-2 (high) $3.06. Judging a benchmark entry costs about a cent per issue ($3.60 for the pair). Verifying 230 findings: sol-r $3.04, claude-opus-5-5 (high) $9.49, claude-fable-5-2 (high) $35.61.

## What we cannot say

- Who writes the best architecture document: `sq replay` has no arch phase (issue #368).
- How opus reviews code: it has only been run as a comb and a verifier. claude-fable-5-2 (high) was measured on the public benchmark (RESULTS 21).
- Precision of document reviews: only recall is measured. On the current templates reviewers raise about 60% more findings, and how many of the added ones are real is not known. This is the largest open question.
- Whether an architecture review that reads little is a worse review: the key has 19 architecture flaws, 6 needing the code.
- Whether the 93 code findings that three verifiers confirmed and no golden comment matches are real: nobody has checked them by hand or against later fixes.
- How the pair scores under another judge model, or on our own code (RESULTS 27 ran four Claude models there, not the pair).
- Which of the 2026-11-21 template changes did the work.
- Defaults for the P4, P5 and P6 pipelines (#339): set from this data on 2026-11-17 (claude-haiku-5-5 (xhigh) reviewers, claude-fable-5-2 (medium) and claude-opus-5-5 (high) writers); no run has compared the new defaults against the old.
- Combs on claude-fable-5-2 (medium) or pooled design reviews: skipped by decision, since the haiku result gave no reason to expect a different answer.

## Limits

- Every design number rests on Sonnet-agent grades that nobody has checked by hand. A re-grade of the same reviews matched exactly (claude-fable-5-2 (medium) 49 and 49; claude-opus-5-5 (high) 44 and 43), so the grading is consistent; it may still be consistently wrong.
- 4 of the 43 mined cases come from response edits where the original review raised the flaws.
- One run per config for the code grids beyond grid 2, and for sonnet in design grid 2.
- The code-review comb uses run 1 of each reviewer.
- Writers: 5 and 4 slices, one judge, one fixed reviewer. Ranking fit does not converge when several writers win almost every pair; read wins and losses.
- The judge model is also a contestant, so judge self-preference may help claude-opus-5-5 (high).

## Where the data is

`review-recall-results/` holds RESULTS.md, one folder per grid (`20261112-grid2`, `20261113-grid3`, `20261113-comb`, `20261115-design`, `20261116-mined` including `grade`, `grade2`, `grade3` and `comb`, `20261117-writers`, `20261122-martian` with its own RESULTS.md, `20261122-recut`, `20261122-reading`), and the mined case files `reference/design-review-recall-cases-*.md`. Replay records are in `~/.config/squadron/runs/replay-*.json` and are not in the repository; `20261117-writers/report-2026-11-17.txt` keeps their report.
