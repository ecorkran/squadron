---
docType: reference
project: squadron
dateCreated: 20261122
dateUpdated: 20261226
status: draft
---

# Squadron code review on a public benchmark: results (2026-11-22)

What was measured, what it showed, and what was still running when this was written. Files and scripts: [README.md](README.md). The harness is Martian's Code Review Bench (commit `23a35d0`): 50 public PRs, 173 human-written golden comments, 139 of them bug-type (the "strict" profile). Its 50 PRs are the Greptile benchmark's PRs.

**Model names.** Claude models are written as the model id and the effort they were run with, `claude-opus-5-5 (high)`, not the squadron alias: an alias moves to the next model, a result does not. In running text a bare haiku, sonnet, opus or fable means claude-haiku-5-5, claude-sonnet-5-5, claude-opus-5-5 or claude-fable-5-2. Other names are listed in [../RESULTS.md](../RESULTS.md#which-model-each-name-means).

## How to read the numbers

- One run per entry. One judge model (Claude Sonnet 4.5 through OpenRouter). The harness's own tools were judged by the same model in its stored results.
- Recall is golden comments found. Precision counts every issue that matches no golden comment as a false flag, including real defects the annotators did not list.
- Entries are scored from finding titles only unless marked "full text". With full text the harness's extractor split each finding about three ways (145 findings became 424 issues).
- The same entry extracted and judged twice gave 424 and 421 issues and identical recall.
- These are measurements. None of the conclusions below is a Project Manager decision unless it says so.

## Reviews run

| Reviewer | Reviews | Cost | Median time | Findings per review (FAIL / CONCERN / NOTE) |
|---|---|---|---|---|
| claude-haiku-5-5 (xhigh) | 50 | $6.15 ($0.12 each, plan) | 4 min | 1.2 / 5.8 / 3.4 |
| sol-r (OpenRouter) | 50 | $6.40 ($0.13 each) | 35 s | 1.4 / 1.5 / 0 |
| sol (Codex plan) | 43 | plan | 64 s | 1.2 / 1.7 / 0.1 |
| claude-fable-5-2 (high) | 50 | $1.43 each (plan) | 2 min | 0.9 / 4.9 / 2.7 |
| claude-haiku-5-5 (xhigh), second run | 50 | $6.25 (plan) | 4 min | 1.2 / 5.6 / 3.5 |
| claude-haiku-5-5 (xhigh) with `rules-behavior-v2.md` | 50 | $6.24 (plan) | 4 min | 1.1 / 3.1 / 0.2 |
| plain haiku, no tools, `rules-line-pass.md` | 50 | $0.50 (plan) | 20 s | 0.5 / 2.1 / 1.0 |

Sol was stopped at 43 to keep the Codex 5-hour window: about 30 reviews had used 65% of it and 10% of the week.

## Entries scored (strict profile)

| Entry | Recall | Precision | Hits | False flags |
|---|---|---|---|---|
| claude-haiku-5-5 (xhigh) | 64.7% | 25.7% | 90 | 260 |
| claude-haiku-5-5 (xhigh), behavior-lane categories only | 60.4% | 37.0% | 84 | 143 |
| claude-haiku-5-5 (xhigh), lane + truth-only claude-opus-5-5 (high) comb | 53.2% | 42.5% | 74 | 100 |
| claude-fable-5-2 (high) ($1.43 a review) | 64.0% | 27.5% | 89 | 235 |
| claude-fable-5-2 (high), behavior-lane categories only | 57.6% | 36.9% | 80 | 137 |
| sol-r | 43.9% | 43.0% | 61 | 81 |
| sol-r, full text | 49.6% | 19.6% | 69 | 283 |
| claude-haiku-5-5 (xhigh) + sol-r | 66.2% | 21.7% | 92 | 332 |
| pair with NOTE findings | 72.7% | 17.2% | 101 | 485 |
| pair after luna-r comb | 61.2% | 29.8% | 85 | 200 |
| pair after luna-r comb, full text | 66.9% | 17.0% | 93 | 454 |
| pair after luna-r comb with the truth-only prompt (`comb-truth.yaml`) | 64.0% | 29.4% | 89 | 214 |
| pair after luna-r then claude-opus-5-5 (high) (the shipped `haiku-solr-luna-opus`) | 43.9% | 36.7% | 61 | 105 |

Outside tools, same judge model, from the harness's stored results: augment 61.9% / 49.4%; copilot 61.9% / 31.4%; coderabbit 60.4% / 31.8%; cubic 59.7% / 52.9%; qodo-extended 58.3% / 53.6%; greptile 50.4% / 44.9%; bugbot 46.0% / 52.0%; devin 44.6% / 66.0%; claude-code 42.4% / 34.3%.

"Behavior-lane categories" are the reviewer's own finding categories `correctness`, `security-hygiene`, `error-handling-observability`, `consistency-rot` and `type-contract-debt`. The rest (`test-debt`, `architectural-decay`, `performance-resource`, `documentation-drift`, `dependency-config-debt`, `other`) held 120 of claude-haiku-5-5 (xhigh)'s 260 false flags and 5 of its 90 hits.

## By golden-comment severity

| Entry | Critical | High | Critical + High | Medium | Low |
|---|---|---|---|---|---|
| claude-haiku-5-5 (xhigh) | 11/12 | 41/54 | 52/66 (79%) | 34/55 | 4/18 |
| claude-haiku-5-5 (xhigh), behavior lane | 11/12 | 38/54 | 49/66 (74%) | 31/55 | 4/18 |
| lane + truth-only opus comb | 9/12 | 33/54 | 42/66 (64%) | 28/55 | 4/18 |
| pair after luna-r | 10/12 | 41/54 | 51/66 (77%) | 30/55 | 4/18 |
| shipped recipe (luna-r then claude-opus-5-5 (high)) | 6/12 | 31/54 | 37/66 (56%) | 20/55 | 4/18 |
| sol-r | 8/12 | 32/54 | 40/66 (61%) | 20/55 | 1/18 |
| augment (best outside) | 7/12 | 39/54 | 46/66 (70%) | 33/55 | 7/18 |
| copilot | 9/12 | 35/54 | 44/66 (67%) | 35/55 | 7/18 |
| qodo-extended, cubic, coderabbit | 8-9 | 33-34 | 42/66 (64%) | 32-34 | 7-9 |

## Run-to-run spread (claude-haiku-5-5 (xhigh), two runs)

| Run | Recall | Precision | Critical | High | Critical + High | False flags |
|---|---|---|---|---|---|---|
| 1 | 64.7% | 25.7% | 11/12 | 41/54 | 52/66 (79%) | 260 |
| 2 | 59.7% | 23.8% | 7/12 | 40/54 | 47/66 (71%) | 266 |
| either run | 70.5% | | | | 55/66 (83%) | |

75 golden comments were found by both runs, 15 only by run 1 and 8 only by run 2. The 79% on critical and high in run 1 was the better of two runs; the two average 75%, against 70% for the best outside tool on its one stored run. Read every single-run row in this file with a spread of about five points of recall and four critical items.

## Reviewer prompt variants and the line pass

| Entry | $/review | Recall | Precision | Critical + High | Low | False flags |
|---|---|---|---|---|---|---|
| claude-haiku-5-5 (xhigh) run 1, all findings | $0.12 | 64.7% | 25.7% | 52/66 | 4/18 | 260 |
| claude-haiku-5-5 (xhigh) run 1, behavior-lane filter applied afterwards | $0.12 | 60.4% | 37.0% | 49/66 | 4/18 | 143 |
| claude-haiku-5-5 (xhigh) with `rules-behavior-v2.md` (told to report behavior defects only, one per finding) | $0.12 | 53.2% | 37.6% | 43/66 | 5/18 | 123 |
| plain haiku, no tools, `rules-line-pass.md` (line-by-line read of the diff) | $0.01 | 41.7% | 47.5% | 32/66 | 5/18 | 64 |

Unions of separately judged entries (strict recall of 139):

| Set | $/review | Recall | False flags (sum) |
|---|---|---|---|
| run 1 + line pass | $0.13 | 72.7% (101) | 324 |
| run 1 + run 2 | $0.24 | 70.5% (98) | 526 |
| run 1 + claude-fable-5-2 (high) | $1.55 | 72.7% (101) | 495 |
| new-rules run + line pass | $0.13 | 64.7% (90) | 187 |
| run 1 + run 2 + claude-fable-5-2 (high) | $1.67 | 74.1% (103) | |
| run 1 behavior-lane filtered + line pass | $0.13 | 71.2% (99) | 207 |

The last row judged as one entry (`sq-haiku-line-lane-t`: both reviewers' findings, behavior-lane categories only, 343 titles):

| Entry | $/review | Recall | Precision | Critical | Critical + High | Low | False flags |
|---|---|---|---|---|---|---|---|
| claude-haiku-5-5 (xhigh) run 1 + line pass, behavior-lane filter on both | $0.13 | 69.1% (96) | 33.4% | 11/12 | 55/66 | 6/18 | 191 |
| the same with run 2 of each reviewer (`sq-haiku-line-lane-2-t`, 313 titles) | $0.13 | 66.9% (93) | 34.8% | 8/12 | 52/66 | 7/18 | 174 |

- The pair repeats: 69.1% and 66.9% recall, 33.4% and 34.8% precision. claude-haiku-5-5 (xhigh) alone gave 64.7% and 59.7% on the same two runs, so the pair is ahead of its own claude-haiku-5-5 (xhigh) run both times, by 4 and 7 points of recall and 8 and 11 of precision. Critical items still swing with the claude-haiku-5-5 (xhigh) run (11 and 8 of 12). 84 golden comments are found by both pair runs, 105 (75.5%) by either.

- Judged as one entry the pair holds up: 6 more hits than claude-haiku-5-5 (xhigh) run 1 alone, 3 more critical or high, and 69 fewer false flags. The union row filters only claude-haiku-5-5 (xhigh)'s findings; the judged entry also filters the line pass's (113 of its 134 kept), so the two differ by more than the judge run.
- Telling the reviewer to leave out the rules categories gives the same precision as filtering those categories out afterwards, and ten fewer hits. One run each, so part of that gap may be run-to-run spread.
- The no-tools line pass costs a cent, takes 20 seconds, and has the best precision of any squadron entry. It adds 11 golden comments to run 1, as many as claude-fable-5-2 (high) did for $1.43. It does not close the low-severity gap (5 of 18).
- The new-rules run plus the line pass reaches run 1's recall with 187 false flags in place of 260.

## What the error analysis showed

Scripts `e1.py` to `e5.py`.

- **claude-haiku-5-5 (xhigh) leads on severe defects and trails on small ones.** Of its 49 misses, 14 were found by nine or more of the 21 tools: a wrong variable, a function returning the unmodified value, a bad CSS property, a test calling PUT on a DELETE route. It reads deeply (28 tool calls a review) and skips the line-by-line read.
- **sol-r adds little to claude-haiku-5-5 (xhigh).** In the pair it adds 2 hits and 72 false flags, and finds 3 of claude-haiku-5-5 (xhigh)'s 49 misses. Both numbers are right: 3 compares the two entries judged separately; 2 is the pair judged as one entry (92 hits against 90), which is a separate extraction and judge run and differs by one.
- **The claude-opus-5-5 (high) comb drops true findings for being unimportant.** It dropped 29 of the 85 real hits luna-r had kept, 5 of them critical. In 28 of the 29 its reason agreed the claim was true and called it unlikely or minor. The comb prompt asks which findings "should be fixed before merge".
- **A truth-only comb prompt** (`comb-truth.yaml`: keep any true behavior defect, never drop for likelihood or impact) dropped 10, all as disputes of fact with the key. Who is right in those 10 is not known without running the code.
- **A precision ceiling.** After claude-opus-5-5 (high) verified each one against the code, 100 findings remain that match no golden comment. The key has 2.8 bug-type items per PR; claude-haiku-5-5 (xhigh) raises 4.6 behavior-lane findings and claude-opus-5-5 (high) confirms 3.5.
- **NOTE findings hold real hits:** 9 more of the 139, with 153 more false flags.
- **Finding descriptions hold second defects:** full text finds 8 more than titles, with 254 more false flags.

## Three verifiers on the same findings (`e6.py`)

claude-haiku-5-5 (xhigh)'s 230 behavior-lane findings, each checked with the truth-only prompt by claude-opus-5-5 (high) ($9.49, plan), sol-r ($3.04) and claude-fable-5-2 (high) ($35.61, plan). Nothing dropped; the count of verifiers that kept a finding is a label.

| Kept by | Findings | Golden hits (strict) | of them critical or high | False flags | Share matching the key |
|---|---|---|---|---|---|
| 3 of 3 | 166 | 72 | 42 | 93 | 45% |
| 2 of 3 | 22 | 6 | 2 | 17 | 26% |
| 1 of 3 | 17 | 3 | 2 | 12 | 25% |
| 0 of 3 | 25 | 3 | 3 | 21 | 12% |

- Agreement orders the list (45% down to 12%) but does not separate it: 72% of the findings are confirmed by all three.
- 93 findings that match no golden comment were confirmed as true by three models from three families. That is the benchmark's precision ceiling for a reviewer that reads deeply.
- Dropping the 0-of-3 tier removes 21 false flags and 3 hits, all three critical or high by the key.

## Greptile's own benchmark

Greptile names one bug per PR. Matching those 50 to the judged golden comments, with hand corrections in [greptile_overrides.md](greptile_overrides.md): claude-haiku-5-5 (xhigh) 30 of 50 (60%), the shipped recipe 20. Greptile's page gives Greptile 41, Bugbot 29, Copilot 26, CodeRabbit 22, by its own rule (a person reading for a line-level comment). On the independent scoring above Greptile has 50% recall.

## Costs

- Judge: about one cent per issue judged. OpenRouter spend on judging so far about $55.
- luna-r comb: $0.50 for 143 calls. claude-opus-5-5 (high) comb: $14.81 (plan) for 100 calls after luna-r; $9.49 for the truth-only run on 230 findings.

## Decided (Project Manager, 2026-11-22)

- Stop shipping the recipes that end in an claude-opus-5-5 (high) comb. Issue #389.
- Do not drop real findings to raise a benchmark's precision.

## State at the end of the day

Every review, comb and judge run started on 2026-11-22 finished and is in this file. Not done:

- Opus 4.5 and GPT-5.2 judges on a final entry (`judge.sh` with `anthropic/claude-opus-4.5` and `openai/gpt-5.2`). Every number here is from one judge model.
Done after that list was written: the pair judged as one entry, twice (table above), and the shipped comb prompt (`src/squadron/data/templates/comb.yaml`) now carries the truth-only wording (6778d02a; the recipe fix is 32089d9d; both #389).

The harness checkout and the 50 sandboxes are in `~/.config/squadron/martian-20261122/` (copied there from the session scratch folder so a reboot does not clear them) and can be rebuilt (`setup.py`, then clone the harness, add entries with `convert.py`). The judge results are copied to `harness-results/`; copy again after each judge run.

## Related results from the same day

- Stored-data re-cut of the 1,281 design reviews: scripts in `../20261122-recut/`.
- Four cheap reviewers on amoeba slice 260's task file: `../20261122-recut/amoeba260/` (`hits.json`). 7 of 17 key items, 8 with one borderline, for $1.73; six focused reviewers had found 10 for $4.21.
- Issues filed: #388 (reading floor), #389 (recipes).

## Added 2026-12-07: claude-sonnet-5-5 (high), claude-opus-5-5 (high) and two haiku recipes

Same 50 PRs, same strict profile, same judge (Claude Sonnet 4.5 on OpenRouter), titles only. Reviews are in `out/` under the labels below; judge results are merged into `harness-results/`.

| Entry (harness name) | Recall | Precision | Hits | False flags | Critical+high found |
|---|---|---|---|---|---|
| claude-sonnet-5-5 (high), run 1 (`sq-sonnet-t`) | 63.3% | 28.6% | 88 | 220 | 50/66 |
| claude-sonnet-5-5 (high), run 2 (`sq-sonnet2-t`) | 56.8% | 27.1% | 79 | 212 | 49/66 |
| claude-opus-5-5 (high), run 1 (`sq-opus-t`) | 57.6% | 26.1% | 80 | 226 | 42/66 |
| claude-opus-5-5 (high), run 2 (`sq-opus2-t`) | 59.7% | 26.5% | 83 | 230 | 48/66 |
| recipe `haiku-line-pass` (`sq-linepass-t`) | 64.0% | 33.7% | 89 | 175 | 49/66 |
| recipe `haiku-xhigh-x2` (`sq-x2-t`) | 67.6% | 21.2% | 94 | 350 | 51/66 |
| recipe `haiku-xhigh-x2`, behavior-lane categories only (`sq-x2-lane-t`) | 62.6% | 31.3% | 87 | 191 | 50/66 |

- claude-sonnet-5-5 (high) is Claude Sonnet 5.5 and claude-opus-5-5 (high) is Claude Opus 5.5, both at high effort.
- Two runs of the same reviewer differ by 6.5 points of recall for claude-sonnet-5-5 (high) and 2.1 for claude-opus-5-5 (high). No pair of single runs in this table closer than that is separated.
- `sq-linepass-lane-t` (the lane filter on `haiku-line-pass`) sends the same 315 comments as `sq-linepass-t`, because every finding of that recipe is already in a lane category, and scores the same 64.0% / 33.7%. In `sq-linepass-t` the extract step failed on one PR (getsentry/sentry#93824, an upstream rate limit), so that entry was judged without that PR's comments; the lane entry has all 50.
- Judging the six entries scored on this date cost $22.16 on OpenRouter. The two run-1 entries were judged earlier the same day.

## Added 2026-12-08: haiku-line-pass on Greptile's 50 bugs, and what agreement is worth

No new reviews and no judge calls: everything here is from stored reviews and stored judge results, plus 41 plain-haiku dedupe calls.

### Against the outside tools

`haiku-line-pass` beside the harness's stored entries (strict profile, same judge model; `haiku-line-pass` is the `sq-linepass-lane-t` entry):

| Tool | Recall | Precision | False flags | Critical + high |
|---|---|---|---|---|
| haiku-line-pass | 64.0% | 33.7% | 175 | 50/66 |
| augment | 61.9% | 49.4% | 88 | 46/66 |
| copilot-v2 | 61.9% | 31.4% | 188 | 44/66 |
| coderabbit | 60.4% | 31.8% | 180 | 42/66 |
| cubic-v2 | 59.7% | 52.9% | 74 | 42/66 |
| qodo-extended-v2 | 58.3% | 53.6% | 70 | 42/66 |
| greptile-v4-1 | 50.4% | 44.9% | 86 | 35/66 |
| greptile-v5 | 48.2% | 34.0% | 130 | 41/66 |
| bugbot | 46.0% | 52.0% | 59 | 38/66 |
| devin | 44.6% | 66.0% | 32 | 34/66 |
| claude-code | 42.4% | 34.3% | 113 | 28/66 |

### Greptile's 50 bugs

`e5.py` for every entry, then corrected by hand on the rows where it pairs Greptile's bug with a golden comment about something else. "Greptile's page" is that page's own count, by its own rule.

| Entry | e5.py | Corrected | Greptile's page |
|---|---|---|---|
| cubic-v2 | 39 | 35 | |
| haiku-line-pass pair, November run 1 (`sq-haiku-line-lane-t`) | 32 | 32 | |
| haiku-line-pass pair, November run 2 (`sq-haiku-line-lane-2-t`) | 33 | 31 | |
| haiku-line-pass (`sq-linepass-lane-t`) | 30 | 30 | |
| qodo-extended-v2 | 29 | 30 | |
| copilot-v2 | 30 | 28 | 26 |
| augment | 32 | 27 | |
| greptile-v4-1 | 27 | 27 | 41 |
| coderabbit | 28 | 26 | 22 |
| bugbot | 24 | 24 | 29 |
| greptile-v5 | 24 | 22 | |

Corrections, read by one reader (Claude) against each entry's finding titles. An entry not named in a row kept its `e5.py` result.

| Greptile row | Bug | Now missed | Now caught |
|---|---|---|---|
| sentry 9 | Invalid queue.ShutDown handling | | cubic |
| cal.com 2 | Backup codes not invalidated | copilot, augment, qodo, greptile-v4-1 | |
| cal.com 4 | SQL injection | pair run 2, bugbot, cubic | |
| cal.com 7 | Timing attack | copilot, coderabbit, augment, cubic, greptile-v4-1, greptile-v5 | |
| cal.com 9 | Case bypass in the blacklist | | coderabbit, cubic, qodo |
| cal.com 10 | Unreliable `updatedAt` | pair run 2 | |
| grafana 3 | Undefined endpoint constants | coderabbit, augment, cubic | |
| grafana 4 | Double interpolation | cubic | all three haiku-line-pass entries, greptile-v4-1, copilot, qodo, bugbot |
| grafana 8 | Deadlock in annotation deletion | augment, cubic, greptile-v5 | |
| keycloak 10 | Missing null check | | greptile-v4-1, bugbot |
| discourse 6 | String mutation with `<<` | all three haiku-line-pass entries, copilot, coderabbit, bugbot, augment, cubic | |

One bug per PR and hand corrections: a gap of two or three is not a difference. The line pass adds little to claude-haiku-5-5 (xhigh) alone here (30 of 50 in November).

### Agreement between the two reviewers

`e7.py` sends each review's two finding lists to plain haiku with the shipped `dedupe` prompt, unchanged, and compares its groups with the judge's grouping of the same titles and with the golden comments.

| | Findings | Match a golden comment |
|---|---|---|
| Raised by both reviewers (haiku's groups) | 46 | 39 (85%) |
| Raised once | 221 | 55 (25%) |
| `haiku-xhigh-x2`: raised in both runs | 250 | 82 (33%) |
| `haiku-xhigh-x2`: raised in one run | 190 | 20 (11%) |

- By the judge's grouping of `haiku-line-pass` the split is the same: 27 of 32 raised by both reviewers (84%), 59 of 239 raised once (25%).
- Merging takes the 50 reviews from 315 findings to 267 with none dropped. The judge already merges repeats, so the scores above do not change.
- Of the 50 pairs haiku merged, the judge also merged 35. Most of the other 15 are the same defect on reading; about three are loose (cal.com 8330, sentry-greptile 2, grafana 94942). A merged finding therefore keeps both write-ups whole.
- One reply of 41 could not be used (a finding in two groups); that review stays unmerged.
- Agreement orders findings; it is not a filter. Severity is weaker: 49% of FAIL findings match and 22% of CONCERN, and keeping only FAIL would lose 50 of the 89 hits, 22 of them critical or high.

`haiku-line-pass` now has `dedupe: haiku`, and recipe reviews list merged findings first.

## Added 2026-12-08: which findings to show, and asking "how bad is it"

`haiku-line-pass`, the same stored run, its repeats merged by plain haiku (267 findings). A finding is "real" when it matches a golden comment of any type; bugs are the strict 139.

| Shown | Findings | Real | Bugs | Critical + high |
|---|---|---|---|---|
| everything | 267 | 94 (35%) | 89 | 50 |
| FAIL only | 72 | 46 (64%) | 44 | 29 |
| raised by both reviewers only | 46 | 39 (85%) | 41 | 25 |
| FAIL or both reviewers | 91 | 60 (66%) | 60 | 38 |

### FAIL is not severity

The review prompt defines FAIL as "must be fixed before proceeding" and never asks how bad a defect is. Of the real bugs each reviewer found, the share it marked FAIL:

| Reviewer | Critical + high | Medium + low |
|---|---|---|
| haiku-line-pass | 28 of 50 | 11 of 39 |
| claude-fable-5-2 (high) | 24 of 52 | 7 of 37 |
| claude-sonnet-5-5 (high), run 1 | 21 of 50 | 8 of 38 |
| claude-opus-5-5 (high), run 1 | 21 of 42 | 7 of 38 |

### The experiment (`e8.py`)

One call per PR with the diff and its findings, no tools. The model labels each finding's effect, trigger, certainty and whether the change introduced it, without seeing FAIL, CONCERN or agreement. The score and the bar were fixed before any reply was read: beat "FAIL or both reviewers" (60 bugs, 38 critical or high) with the same 91 findings.

| Ranked by | Labeler cost | AUC, real | AUC, critical + high | Top 91: bugs | Top 91: critical + high |
|---|---|---|---|---|---|
| random order | | 0.50 | 0.50 | 32 | 18 |
| FAIL, then CONCERN | | 0.67 | 0.69 | 49 | 31 |
| agreement and FAIL | | 0.76 | 0.77 | 60 | 38 |
| haiku's labels | $0.43 | 0.54 | 0.52 | 32 | 18 |
| claude-sonnet-5-5 (high)'s labels | $4.14 | 0.66 | 0.59 | 44 | 25 |
| claude-opus-5-5 (high)'s labels | $7.57 | 0.64 | 0.55 | 42 | 22 |
| claude-sonnet-5-5 (high)'s labels with agreement and FAIL | | 0.76 | 0.70 | 52 | 30 |
| claude-opus-5-5 (high)'s labels with agreement and FAIL | | 0.75 | 0.68 | 50 | 28 |

- The labels did not reach the bar. Every labeler ranks worse than FAIL alone on critical and high bugs, and adding labels to agreement and FAIL makes the top 91 worse.
- The labels line up with their findings on reading, so this is not a mix-up in the script. The key's severity does not follow them: findings labeled "rare" are critical or high more often than those labeled "normal" (27% against 11% for claude-opus-5-5 (high)).
- The clearest single label is claude-opus-5-5 (high)'s "none" (the claim is wrong, or nothing happens): 20 findings, 1 real. At about $0.15 a PR it costs more than the review.
- One rubric, one set of weights, one run of reviews. The weights were not tuned afterwards, because tuning them on the same 50 PRs would prove nothing.

### A third reviewer's vote (`e9.py`)

Per PR, plain haiku matched haiku-line-pass's merged findings against one other reviewer's stored CONCERN and FAIL findings, in the shipped `dedupe` template's words, no tools. A line-pass finding matched to any of the other reviewer's findings has its vote. The other reviewers' findings were not judged. The bar was fixed before any reply was read: of the 176 leftovers (neither FAIL nor raised by both line-pass reviewers; 34 real, 32 bugs, 14 critical or high), the ones a reviewer votes for must match a golden comment at least half the time and hold at least 10 bugs.

| Leftovers voted for by | Review cost a PR | Findings | Real | Share real | Bugs | Critical + high |
|---|---|---|---|---|---|---|
| (all leftovers) | | 176 | 34 | 19% | 32 | 14 |
| sol-r | $0.13 | 37 | 14 | 38% | 15 | 9 |
| claude-sonnet-5-5 (high) | $0.18 (plan) | 68 | 23 | 34% | 23 | 12 |
| claude-opus-5-5 (high) | $0.44 (plan) | 72 | 21 | 29% | 22 | 10 |
| claude-fable-5-2 (high) | $1.42 (plan) | 94 | 26 | 28% | 25 | 14 |
| claude-sonnet-5-5 (high) and sol-r | | 20 | 10 | 50% | 11 | 7 |
| all four | | 15 | 7 | 47% | 9 | 6 |

| Shown | Findings | Real | Share real | Bugs | Critical + high (of 50 found) |
|---|---|---|---|---|---|
| FAIL or both line-pass reviewers | 91 | 60 | 66% | 60 | 38 |
| ... or sol-r's vote | 128 | 74 | 58% | 73 | 45 |
| ... or claude-sonnet-5-5 (high)'s vote | 159 | 83 | 52% | 80 | 48 |
| ... or claude-opus-5-5 (high)'s vote | 163 | 81 | 50% | 79 | 46 |
| ... or claude-fable-5-2 (high)'s vote | 185 | 86 | 46% | 83 | 50 |
| everything | 267 | 94 | 35% | 89 | 50 |

- No reviewer reached the bar. Every one clears the 10 bugs; none reaches half real. A vote about doubles a leftover's chance of matching (19% to 28-38%), where the second line-pass reviewer's agreement took it from 25% to 85%.
- The leftovers hold 32 bugs here, not the 29 that "everything minus the bar" gives: three are also reported by a finding in the bar.
- sol-r is the most selective and the cheapest: 37 more findings for 13 more bugs and 7 more critical or high. The larger reviewers vote for more leftovers at a lower share.
- Inside the bar a vote also orders findings: voted ones match 71-75%, unvoted 41-57%.
- Matching cost $0.32 for 194 calls. One stored run per reviewer; the bar was not moved afterwards. Not measured: whether the voted leftovers that match no golden comment are true.

## Added 2026-12-14: haiku-line-pass-verified, a verifier on the CONCERN findings

The recipe is `haiku-line-pass` with `verifiers: [sol-r, claude-opus-5-5 (high)]` (slice 953). A CONCERN finding in no dedupe group is sent to sol-r; what sol-r disputes is sent to claude-opus-5-5 (high); what both dispute is listed under "Disputed" and does not gate. FAIL findings and findings both reviewers raised are never sent. Run from the slice branch's checkout: one run of the recipe on each of the 50 public PRs and three on each of the ten original cases, with every review complete and no verify stage failed or unpriced. Reviews are in `out/` under the label `haiku-line-pass-verified` (the JSON and the Recipe section). claude-opus-5-5 (high) ran on the subscription, so its dollars are API-equivalent.

"With disputed" is what the reviewers raised and "without" is what still gates. Both columns come from the same reviews, so they differ by the verifier alone and reviewer run-to-run spread does not enter. A verifier's reason is quoted as the stored review holds it; some lost a leading backtick or hyphen to a parser trim that was fixed after these runs.

### Public set (`e11.py`)

| Entry (harness name) | Recall | Precision | Hits | False flags | Critical+high found |
|---|---|---|---|---|---|
| without disputed (`sq-verified-t`) | 59.0% | 37.3% | 82 | 138 | 48/66 |
| with disputed (`sq-verified-all-t`) | 61.2% | 32.7% | 85 | 175 | 48/66 |

- 169 findings were sent to sol-r. It disputed 51, and claude-opus-5-5 (high) disputed 45 of those, which are the 45 rows of the "Disputed" tables.
- Verify stages: $4.73 over the 50 reviews (sol-r 71 calls, $2.42; claude-opus-5-5 (high) 39 calls, $2.32).
- Removing the disputed findings removes 37 false flags and 3 hits, and no critical or high hit.
- This is one run of the public set with one judge model (Claude Sonnet 4.5), and the two entries were judged in separate calls. Two of the three hits trace to the disputed findings below. The third does not, so it is judge variation between the two calls.

Disputed findings that matched a golden comment of any type (2; neither was also matched by a gating finding):

- **getsentry/sentry#77754, golden Medium, bug: `to_dict()` output contains a raw `datetime`, which is passed as a Celery task kwarg.** Disputed by sol-r: Celery is configured to use pickle, which preserves the datetime through the task boundary.; claude-opus-5-5 (high): Sentry sets `CELERY_TASK_SERIALIZER = "pickle"` and accepts only pickle (`src/sentry/conf/server.py:739-741`), so `queued` crosses the task boundary as a `datetime` and the JSON failure described can't happen.
- **discourse-graphite#5, golden Low, bug: `align-items` mixin emits a nonexistent `-ms-align-items` property.** Disputed by sol-r: The invalid declaration is ignored harmlessly; the preceding `-ms-flex-align` already supplies IE alignment.; claude-opus-5-5 (high): ms-align-items` really isn't a valid property, but browsers just ignore it. `-ms-flex-align` on the line above still gives IE its alignment, so this is harmless dead CSS, not a behavior defect.

### Ten original cases (`e12.py`)

**The labels are an agent's and were not checked by a person.** The runbook asks for a person. Every gating and disputed CONCERN and FAIL finding has one label in `ten-cases-labels.json`: a known bug of the case (a hit), `adjacent`, `real`, `style` or `wrong`. Precision counts hits, `adjacent` and `real`.

| | Bugs hit, by run (of 14) | Recall | Bugs ever hit | Precision | Findings | adjacent | real | style | wrong |
|---|---|---|---|---|---|---|---|---|---|
| without disputed | 5, 3, 5 | 31.0% | 7/14 | 93.7% | 127 | 10 | 96 | 6 | 2 |
| with disputed | 5, 3, 5 | 31.0% | 7/14 | 68.2% | 176 | 10 | 97 | 25 | 31 |

- No disputed finding was a hit or adjacent, so every known bug is hit in the same number of runs with and without them. The 49 disputed are 29 `wrong`, 19 `style` and 1 `real`.
- 147 findings were sent to sol-r. It disputed 55, and claude-opus-5-5 (high) disputed 49 of those. The other 29 of the 176 were not sent.
- Verify stages: $5.98 over the 30 reviews (sol-r 48 calls, $2.78; claude-opus-5-5 (high) 39 calls, $3.20).
- `real` is a judgment call, so the precision figures are softer than the recall figures.

### Beside the stored vote prediction

The design (slice 953, "Value") predicted the effect from stored verifier votes on one run of claude-haiku-5-5 (xhigh) alone, findings both reviewers raised included (`e10.py`). The measured population is the recipe's own.

| | Predicted | Public set | Ten cases |
|---|---|---|---|
| Sent to the first verifier | 172 | 169 | 147 |
| Disputed by sol-r | 31 (18%) | 51 (30%) | 55 (37%) |
| Disputed by both | 26 (15%) | 45 (27%) | 49 (33%) |
| Disputed that were real | 3 of 26 (12%) | 2 of 45 (4%) | 1 of 49 (2%) |

About twice as much leaves the gate as predicted, and less of it is real. "Real" is a golden comment of any type on the public set and in the prediction; on the ten cases it is an agent's label of hit, adjacent or real. The prediction's count for claude-opus-5-5 (high) alone has no measured counterpart, because claude-opus-5-5 (high) is sent only what sol-r disputes.

The ten cases' disputed findings, each with its label and the verifiers' reasons:

- **trading-data-307 run 1, `style`: Type checking does not cover the new purchase modules or their tests.** Label: true that mypy is configured for src only, in an unchanged file; a tooling gap, not a behavior defect. Disputed by sol-r: Type-checking coverage and annotation complaints do not establish a behavior defect, and the cited configuration was unchanged.; claude-opus-5-5 (high): The finding is about mypy coverage in `pyproject.toml`, a file this change didn't touch, and about missing type annotations, which are not behavior defects.
- **trading-data-307 run 1, `wrong`: `--estimate` returns BUY for a refused verdict because the early return skips the verdict check.** Label: an estimate-only run never yields refused, so no refused verdict can reach the early return. Disputed by sol-r: Estimates emit `estimate_only`, not `refused`, and intentionally bypass spend-ceiling refusals to calculate replacement ceilings.; claude-opus-5-5 (high): spend_guard.evaluate_spend` returns `refused` only on ceiling problems (ceilings unset, over the per-pass ceiling, over the 30-day cap, or unheld jobs counted toward that cap). `--estimate` runs before the ceilings are set, and its job is to print the command that sets them, so skipping the verdict there is intended and not a defect.
- **trading-data-307 run 2, `style`: A test helper's return annotation contradicts its use.** Label: a test helper annotated to return object; calls go through ModuleType, so nothing fails. Disputed by sol-r: The annotations do not cause a runtime behavior defect, and calls through ModuleType are dynamically typed.; claude-opus-5-5 (high): The annotations are as described, but this is a type-hint issue in a test helper and not a behavior defect.
- **trading-data-307 run 2, `wrong`: Per-product coverage entries are passed where a whole coverage document is expected.** Label: volume_checks is a field of each product entry, which is what over_sessions is given. Disputed by sol-r: Coverage JSON nests `volume_checks` inside each product entry, so `_family_evidence` passes the correct object.; claude-opus-5-5 (high): volume_checks` is a field of each product entry (`TickCoverage` in `tick_coverage.py:63`, and the integration tests read `body["products"][0]["volume_checks"]`), so passing each entry from `doc["products"]` to `over_sessions` is correct.
- **trading-data-307 run 3, `wrong`: The acquisition-failed label is ignored for publication buckets.** Label: D6 item 3 requires exactly this: missing, pending and edge_unknown fail unless labelled publication after want end. Disputed by sol-r: D6 explicitly requires publication buckets to have the publication-after-want-end label; an acquisition-failed label does not satisfy that rule.; claude-opus-5-5 (high): The code does what the finding says, but D6 item 3 in the slice spec (`307-slice…md:230`) and task 4.1 both say a `missing`, `pending` or `edge_unknown` session fails unless it is labelled `publication after want end`. The code follows that contract, so this is not a defect.
- **trading-data-307 run 3, `wrong`: `--estimate` reports BUY for a refused verdict because the verdict check is skipped.** Label: an estimate-only run never yields refused, so no refused verdict can reach the early return. Disputed by sol-r: The producer emits `estimate_only` for estimates, and `refused` represents ceiling breaches, which this scope-only mode intentionally ignores.; claude-opus-5-5 (high): Every `refused` verdict comes from a spending-limit (ceiling) breach: a limit not set, the per-pass limit exceeded, or the 30-day cap exceeded, including unheld jobs that count toward that cap (`spend_guard.py:243-269`); a disk-space problem adds a reason but never changes the verdict. So `--estimate` cannot report BUY for a refusal that has nothing to do with the ceilings, which is exactly the case it is designed to let through.
- **trading-data-921 run 1, `style`: Import blocks are not isort-ordered.** Label: the import block does fail ruff's ordering rule; no behavior effect. Disputed by sol-r: Import ordering is a style issue, not a runtime behavior defect.; claude-opus-5-5 (high): Import ordering is a lint/style issue, not a behavior defect.
- **trading-data-921 run 2, `style`: New signatures use bare generics and untyped provider payloads.** Label: bare dict annotations and no payload model; typing, no behavior defect shown. Disputed by sol-r: Bare generics and absent payload models are typing and structure concerns without a demonstrated behavior defect.; claude-opus-5-5 (high): The bare `dict` annotations and missing Pydantic parsing are true, but they are typing and style points; `bar_timestamp` already handles bad payloads by returning None, so no behavior defect is shown.
- **trading-data-921 run 2, `style`: New imports break the ruff `I` ordering.** Label: the import block does fail ruff's ordering rule; no behavior effect. Disputed by sol-r: Import ordering is a style violation, not a behavior defect.; claude-opus-5-5 (high): The import order really is out of isort order (`NOTES_DIR, fire_unit_until, start_log, CutoverError, fire_unit`), but lint ordering is style and does not change behavior.
- **trading-data-921 run 2, `wrong`: The cagg freshness probe may match no job row and report permanent WAIT.** Label: for a cagg refresh policy the jobs view reports the view name, as cagg_freshness relies on. Disputed by sol-r: TimescaleDB exposes the continuous aggregate’s view name for refresh-policy jobs, so the predicate targets the correct name.; claude-opus-5-5 (high): The claim is wrong. In TimescaleDB, `timescaledb_information.jobs.hypertable_name` gives the cagg's view name for refresh policies, not the `_materialized_hypertable_*` name. The repo already relies on that same predicate in several places (`cagg_freshness.py:80`, `cagg_repair.py:141`, `rechunk.py:232`, and the migration that checks `minute_4hour_ohlcv` at `minute.py:1662`), so the probe matches the job row.
- **trading-data-188 run 1, `wrong`: `Surface` is used in new integration tests without any import added in this diff.** Label: Surface is imported at the top of test_kalshi_status.py. Disputed by sol-r: The module already imports Surface at top level.; claude-opus-5-5 (high): Surface` is already imported at the top of `test/integration/test_kalshi_status.py:15` (`from manta_trading.data.kalshi.constants import MarketStatus, Surface`), so there is no NameError.
- **trading-data-188 run 1, `wrong`: Trimmed `datetime` import in bars.py may leave remaining references broken.** Label: bars.py has no remaining use of datetime, time or UTC. Disputed by sol-r: The full module has no remaining references to datetime, time, or UTC.; claude-opus-5-5 (high): bars.py` has no remaining references to `datetime`, `time` or `UTC`, so trimming the import breaks nothing.
- **trading-data-188 run 1, `style`: `psycopg.sql` is accessed as an attribute without importing the submodule.** Label: psycopg.sql is loaded by the module's other imports, so the test runs; an explicit import is tidiness. Disputed by sol-r: The imported selection module explicitly imports psycopg.sql before the test uses it.; claude-opus-5-5 (high): psycopg.sql` is already loaded at runtime when `psycopg` is imported (the file also imports `trades_filter_sql`, whose module uses `sql`), so the test runs; a possible pyright complaint is a style or tooling point, not a behavior defect.
- **trading-data-188 run 1, `style`: `_RecordingCursor` renders non-parameterised queries with `str()`, which does not produce SQL.** Label: the str() fallback in a test cursor is never reached by the current parameterised queries. Disputed by sol-r: All current trade queries supply parameters, so the fallback causes no demonstrated behavioral failure.; claude-opus-5-5 (high): every trade query passes a ticker param and goes through `mogrify`, and the repr of a `Composed` still contains the `count(*)` and `kalshi.trades` text, so the misclassification is hypothetical and not a current defect.
- **trading-data-188 run 2, `style`: Trade fields are mapped by position, so a reordering silently swaps them.** Label: from_row indexes match the SELECT order today; the concern is about a future reorder. Disputed by sol-r: The positional mapping matches the current SELECT order; corruption requires a hypothetical future code change.; claude-opus-5-5 (high): from_row` indices currently match `TRADE_COLUMNS` order exactly (created_time, trade_id, count_fp, yes/no price, sides, is_block_trade), so the claim is only a hypothetical future reordering, not a present behavior defect.
- **trading-data-188 run 2, `style`: The day-boundary convention is not single-sourced, despite the windows docstring.** Label: duplication in routes/gaps.py, which the finding concedes behaves correctly. Disputed by sol-r: The helpers implement correct bounds for different predicates, and duplication is not a behavior defect.; claude-opus-5-5 (high): routes/gaps.py` was not touched by the change, the finding itself concedes the behavior is correct, and the rest is a code-structure/duplication point.
- **trading-data-188 run 2, `wrong`: `Surface` and `HISTORICAL_TRADES_FLOOR` may be undefined in the new `TestEffectiveTapeFloor` tests.** Label: Surface and the helpers are defined or imported, so no NameError can happen. Disputed by sol-r: All cited names are defined at module scope or imported locally before use.; claude-opus-5-5 (high): Surface` is imported at module scope (line 15), `DAY` and `_seed_trade_status` are defined at lines 279/292, and `HISTORICAL_TRADES_FLOOR` is imported locally, so no `NameError` can happen.
- **trading-data-188 run 2, `wrong`: Removed `kalshi_helpers` symbols may still have importers.** Label: no file imports the removed helper names from kalshi_helpers. Disputed by sol-r: All remaining helper importers use the new module, and psycopg and Any remain in use.; claude-opus-5-5 (high): Nothing else imports `ensure_timescaledb` or `apply_kalshi_track` from `kalshi_helpers`, and `kalshi_helpers.py` still uses `psycopg` and `Any`.
- **trading-data-188 run 2, `wrong`: `models/kalshi.py` rename may have stale importers outside the diff.** Label: no code still imports the old models.kalshi module. Disputed by sol-r: No stale executable imports remain; the only old module reference is in documentation.; claude-opus-5-5 (high): No code anywhere still imports `manta_trading.api_server.models.kalshi`; only documentation prose mentions it.
- **trading-data-188 run 2, `wrong`: `bars.py` import trimming may have removed names still in use.** Label: bars.py has no remaining use of datetime, time or UTC. Disputed by sol-r: The complete file has no remaining uses of UTC, datetime, or time.; claude-opus-5-5 (high): bars.py` no longer uses `datetime`, `time` or `UTC` anywhere, so trimming the import left no undefined names.
- **trading-data-188 run 3, `style`: `tape_filtered` re-spells the membership test that its docstring says is shared.** Label: the Python membership test agrees with the SQL predicate; duplication and a docstring point. Disputed by sol-r: The Python membership test matches the SQL predicate; duplication and misleading documentation are not behavior defects.; claude-opus-5-5 (high): The Python check `(category or "") in bound` gives the same result as the SQL `COALESCE(s.category, '') = ANY(...)` for every input, so nothing behaves wrongly today; the complaint is about a misleading docstring and the risk of the two drifting later, not a defect.
- **trading-data-225 run 1, `wrong`: An unreachable calendar database escapes as an unmapped exception.** Label: PoolTimeout subclasses psycopg.OperationalError, so the existing handler maps it. Disputed by sol-r: psycopg_pool.PoolTimeout subclasses psycopg.OperationalError, so the existing handler maps it to TickCalendarError and exit 4.; claude-opus-5-5 (high): in psycopg_pool, `PoolTimeout` is a subclass of `psycopg.OperationalError` (`class PoolTimeout(e.OperationalError)`), so the existing `except psycopg.OperationalError` in `calendar_sessions` already catches it, wraps it as `TickCalendarError`, and it exits 4.
- **trading-data-225 run 1, `wrong`: `ingest_plan.py` drops `datetime`, `time` and `UTC` imports that may still be used elsewhere in the module.** Label: ingest_plan.py has no remaining use of datetime, time or UTC. Disputed by sol-r: The full module has no remaining references to `datetime`, `time`, or `UTC`; midnight construction uses imported `utc_midnight`.; claude-opus-5-5 (high): Searching `ingest_plan.py` finds no remaining code uses of `datetime`, `time` or `UTC`, so there is no `NameError`; the only hits are words in the docstring.
- **trading-data-225 run 2, `wrong`: A calendar outage escapes the exit-4 mapping.** Label: PoolTimeout subclasses psycopg.OperationalError, so the existing handler maps it. Disputed by sol-r: psycopg_pool.PoolTimeout subclasses psycopg.OperationalError, so the existing handler maps calendar pool timeouts to exit 4.; claude-opus-5-5 (high): psycopg_pool.PoolTimeout` is a subclass of `psycopg.OperationalError`, so `except psycopg.OperationalError` at `tick_status_build.py:70` already catches a pool timeout and maps it to `TickCalendarError`, which exits 4.
- **trading-data-225 run 3, `wrong`: An unreachable calendar database is probably not mapped to exit 4.** Label: PoolTimeout subclasses psycopg.OperationalError, so the existing handler maps it. Disputed by sol-r: psycopg_pool.PoolTimeout subclasses psycopg.OperationalError, which both calendar handlers already catch.; claude-opus-5-5 (high): TradingCalendar` builds a `psycopg_pool.ConnectionPool` (trading_calendar.py:154), and that library's `PoolTimeout` subclasses `psycopg.OperationalError`, so `calendar_sessions`'s `except psycopg.OperationalError` at tick_status_build.py:70 already catches the timeout and maps it to exit 4.
- **trading-data-225 run 3, `wrong`: Calendar outage may map to the preflight exit code instead of the storage exit code the READ_EPILOG promises.** Label: exit_code_for maps TickCalendarError to the storage exit code. Disputed by sol-r: exit_code_for` explicitly maps `TickCalendarError` to storage exit code 4.; claude-opus-5-5 (high): exit_code_for` in `tick_exit.py:54-57` maps `TickCalendarError` to `EXIT_STORAGE`, not to the preflight code, so a calendar outage exits with the storage code as the epilog says.
- **trading-data-225 run 3, `wrong`: Removed `datetime`, `time` and `UTC` imports may leave dangling references in ingest_plan.** Label: ingest_plan.py has no remaining use of datetime, time or UTC. Disputed by sol-r: The complete `ingest_plan.py` contains no remaining references to the removed datetime names.; claude-opus-5-5 (high): after the change, `ingest_plan.py` uses `datetime`, `time` and `UTC` nowhere; the only "time" match is the word in a docstring.
- **trading-data-225 run 3, `wrong`: `_utc_midnight` was renamed to public `utc_midnight`; any remaining private importers will break.** Label: no reference to _utc_midnight remains. Disputed by sol-r: Repository search finds no remaining importers or references to `_utc_midnight`.; claude-opus-5-5 (high): a repository-wide search finds no remaining reference to `_utc_midnight`.
- **trading-data-225 run 3, `wrong`: `_seed` now passes `provider_record_count=None` explicitly, which may override a non-None default.** Label: seed_tier_unit already defaults provider_record_count to None. Disputed by sol-r: seed_tier_unit` already defaults to `None`, computes the count identically, and all `_seed` callers use supported arguments.; claude-opus-5-5 (high): seed_tier_unit` already defaults `provider_record_count` to `None`, and every `_seed` caller passes either nothing or `provider_record_count` only.
- **trading-data-227 run 3, `wrong`: Removed variables may still be referenced in unshown code.** Label: neither script has a remaining reference to a removed variable. Disputed by sol-r: Both complete scripts use defined replacement variables; no remaining reference to a removed variable causes the alleged abort.; claude-opus-5-5 (high): Grepping both full files finds no remaining use of the removed names. `setup-backup.sh` now uses `PG_CONF_ROOT`, `WAL_DIR_MODE`, the per-cluster `WAL_DIR`, `PGDATA_OF` and `HOST_SUBDIRS`, and `provision_tick_cluster.sh` uses `CREATED_DATABASES` and `HBA_DATABASES`, so nothing trips `set -u`.
- **amoeba-122 run 1, `wrong`: Exit code 2 with no run state stops the whole process.** Label: design D8 requires the process to exit with UPSTREAM_SHAPE on a launch that exits 2 with no run state. Disputed by sol-r: Exiting the process for any launch exit 2 with no run state explicitly matches the design contract.; claude-opus-5-5 (high): The code does exactly what the finding describes, but the slice 122 design (D6/D8) and the architecture both require this: a launch that exits 2 with no run state must stop the whole process with `UPSTREAM_SHAPE`, so this is the documented contract, not a defect.
- **amoeba-122 run 1, `style`: External `cf` output is parsed with `json.loads` and `isinstance`, not Pydantic.** Label: a parsing convention point; the probe needs only the top-level shape and checks it. Disputed by sol-r: The probe intentionally checks only top-level JSON shape; not using Pydantic identifies no behavioral defect.; claude-opus-5-5 (high): The code does parse the `cf` output with `json.loads` and `isinstance` checks, but the probe only needs to confirm the top-level shape, and it does that correctly. The finding is about a coding convention and a precedent it might set, not a behavior defect.
- **amoeba-122 run 2, `style`: Test code suppresses type errors instead of typing the fixtures.** Label: type ignores and missing annotations in test code. Disputed by sol-r: The finding concerns typing practices and test structure without identifying a behavior defect.; claude-opus-5-5 (high): The `# type: ignore` comments and missing annotations do exist, but they are typing and style issues in test code, not behavior defects.
- **amoeba-122 run 3, `style`: Every `sq run` child inherits the whole environment, including the serve token.** Label: inheriting the environment is what the spec requires; narrowing it is a hardening suggestion. Disputed by sol-r: Environment inheritance is intentional for provider credentials; the cited token restriction isolates test subprocesses, not production launches.; claude-opus-5-5 (high): The slice spec says the child must get the inherited environment, because Squadron's providers read their credentials from it. The harness comment it cites is about test isolation, not a production rule, so the claim describes a hardening suggestion rather than a behavior defect or broken contract.
- **amoeba-122 run 3, `style`: PATH prepended with a literal ":" instead of os.pathsep.** Label: a literal ':' in POSIX-only test fixtures. Disputed by sol-r: The project explicitly supports only POSIX, where ":" is the correct PATH separator, so these fixtures introduce no behavioral defect.; claude-opus-5-5 (high): The literal ":" is really in test fixtures only. The stub `sq` setup already assumes POSIX, so this is a consistency and portability point, not a behavior defect in the changed code.
- **trading-ui-103 run 2, `style`: Exported `ChartRoute` has no return-type annotation.** Label: a missing return-type annotation. Disputed by sol-r: The missing return-type annotation is a style issue, not a behavior defect.; claude-opus-5-5 (high): A missing return-type annotation is a style issue, not a behavior defect.
- **trading-ui-103 run 2, `style`: Pixel comparison assumes the surface token is a `#rrggbb` hex string.** Label: the helper parses the theme's current hex token; the concern is a future format change in a test. Disputed by sol-r: The theme defines `--color-surface` as `#161a1e`, which the helper parses correctly; alternative formats are hypothetical.; claude-opus-5-5 (high): The theme defines `--color-surface` as `#161a1e` (`src/styles/theme.css:19`), so `hexToRgba` parses it correctly. The failure the finding describes only happens if the token format changes later, so it is a robustness point about a test, not a current defect.
- **trading-ui-103 run 3, `style`: Provider mock is untyped and does not implement IChartProvider.** Label: test typing: the spy does not implement IChartProvider. Disputed by sol-r: This identifies weaker test typing against hypothetical future contract changes, not an existing behavior defect.; claude-opus-5-5 (high): The claim is accurate: the mock does not implement `IChartProvider` and its spies take `unknown` parameters. But this is about test typing and how well the tests guard the interface, not a behavior defect in the shipped code.
- **squadron-932 run 1, `wrong`: `sq serve` SDK agents leave `setting_sources` unset, which contradicts the stated policy.** Label: sq serve is explicitly out of scope; the caller supplies its settings by design. Disputed by sol-r: Serve agents are explicitly outside the automated settings policy, and the new default intentionally disables memory for paths that do not opt in.; claude-opus-5-5 (high): server/routes/agents.py` was not changed, and the slice puts `sq serve` out of scope. Leaving `setting_sources` unset there is existing behavior, and the provider keeps it on purpose. Turning auto-memory off for serve agents is the intended D11 behavior, so what remains is a docstring wording gap, not a behavior defect.
- **squadron-932 run 2, `real`: Compact prompt-only query bypasses the settings policy.** Label: the prompt-only compact still builds options with no setting_sources, against D10's rule that no automated path inherits None. Disputed by sol-r: The cited compact.py path was not touched by this change.; claude-opus-5-5 (high): The code does call `query()` with bare `ClaudeAgentOptions(max_turns=1)`, but `compact.py` is not among the changed files, so this is existing behavior in code the change did not touch.
- **squadron-932 run 2, `wrong`: New test calls `get_typed_config` with no import visible in the diff.** Label: get_typed_config is imported at module level. Disputed by sol-r: get_typed_config` is imported at module level from `squadron.config.manager`.; claude-opus-5-5 (high): get_typed_config` is imported at module level in `tests/config/test_keys.py:10`, so the test won't raise a `NameError`.
- **squadron-932 run 3, `style`: The background-stop catch is blanket, logs, and continues without re-raising.** Label: the design requires this log-and-continue cleanup; a coding-rule point. Disputed by sol-r: The catch implements documented best-effort cleanup; the finding alleges a coding-rule violation rather than a separate behavior defect.; claude-opus-5-5 (high): The catch-and-log in `_stop_background` is deliberate best-effort cleanup. Following the project's exception rule is a style and compliance point, not a behavior defect.
- **squadron-932 run 3, `wrong`: `sq serve` SDK agents reach the SDK with settings unset, against the stated policy.** Label: sq serve is explicitly out of scope and the routes were not changed. Disputed by sol-r: Server agents are an explicitly preserved exception, and the cited routes were not changed.; claude-opus-5-5 (high): server/routes/agents.py` was not touched by the change. The change deliberately leaves `sq serve` as the exception (D10, noted at `core/models.py:110` and `provider.py:82`), so this is intended behavior, not a regression.
- **squadron-932 run 3, `style`: Test fixtures return `object`, which forces casts at call sites and breaks strict pyright on `with` usage.** Label: fixtures typed as object; tests are outside pyright's include and nothing fails at run time. Disputed by sol-r: Pyright includes only `src`, not `tests`, and these annotations cause no runtime behavior defect.; claude-opus-5-5 (high): scripted_session` and `failing_reconnect_patch` are annotated `-> object` (`tests/pipeline/conftest.py:196` and `:208`), but that is a static typing complaint about test helpers, not a behavior defect.
- **squadron-932 run 3, `wrong`: New config test calls `get_typed_config` without an import visible in the hunk.** Label: get_typed_config is imported at module level. Disputed by sol-r: The module explicitly imports `get_typed_config` from `squadron.config.manager`.; claude-opus-5-5 (high): get_typed_config` is already imported at module level in `tests/config/test_keys.py:10`, so the test cannot fail with `NameError`.
- **squadron-175 run 2, `wrong`: Tokens from an error result may be counted twice.** Label: the error branch folds and raises before collect, so the usage is counted once. Disputed by sol-r: The error branch raises before collect runs, so each error result’s usage is folded only once.; claude-opus-5-5 (high): in `sdk_session.py:361-366` the error branch folds the error result and raises before `turns.collect(sdk_msg)` at line 367, so that message's usage is only counted once.
- **squadron-175 run 3, `wrong`: `_collect_turns` may fold the same error result twice.** Label: the error branch folds and raises before collect, so the usage is counted once. Disputed by sol-r: The error-result branch folds and raises before turns.collect runs, so the result is counted only once.; claude-opus-5-5 (high): The `is_error` branch at `sdk_session.py:361-366` folds the result and then raises before `turns.collect(sdk_msg)` at line 367, so that message is counted only once.
- **squadron-175 run 3, `wrong`: `alias_name` is referenced in the CLI review path without a visible definition.** Label: alias_name is assigned earlier in the same function. Disputed by sol-r: alias_name is assigned in the same scope using the flag/config/template model cascade before being passed onward.; claude-opus-5-5 (high): alias_name` is assigned at `review.py:766` from `_resolve_model(...)` in `_run_review_command`, before it is used at line 789, so there is no `NameError`.
- **squadron-197 run 2, `wrong`: `_locked` may fail pyright's return check (unverified).** Label: pyright reports no return-path error for _locked, and ExitStack with the run lock suppresses nothing. Disputed by sol-r: The speculative pyright diagnostic is unverified and identifies no runtime behavior defect.; claude-opus-5-5 (high): This is a possible pyright complaint, not a behaviour defect. At runtime `ExitStack` only suppresses an exception if a context manager inside it does, and the run lock doesn't, so `_locked` always returns or raises.

## Added 2026-12-14: haiku-line-pass rerun, and its five runs side by side

The verified run's reviewers scored 61.2% with the verifier off, against 69.1% and 66.9% for the same pair in November. To see whether the default had dropped, `haiku-line-pass` was run once more on the 50 public PRs with squadron 0.25.13 (`out/` label `haiku-line-pass`, run 2; every review complete, no failed stage; stages $5.50). Entry `sq-linepass2-t`: titles only, CONCERN and FAIL, same judge.

| When | How the pair was run | Entry | Recall | Precision | Hits | False flags | Critical+high |
|---|---|---|---|---|---|---|---|
| 2026-11-22 | two separate reviews, combined by `convert.py` | `sq-haiku-line-lane-t` | 69.1% | 33.4% | 96 | 191 | 55/66 |
| 2026-11-22 | the same, run 2 of each reviewer | `sq-haiku-line-lane-2-t` | 66.9% | 34.8% | 93 | 174 | 52/66 |
| 2026-12-07 | the recipe, before `dedupe` | `sq-linepass-lane-t` | 64.0% | 33.7% | 89 | 175 | 50/66 |
| 2026-12-14 | the recipe with `dedupe`, inside `haiku-line-pass-verified`, disputed findings put back | `sq-verified-all-t` | 61.2% | 32.7% | 85 | 175 | 48/66 |
| 2026-12-14 | the recipe with `dedupe`, squadron 0.25.13 | `sq-linepass2-t` | 63.3% | 33.3% | 88 | 176 | 49/66 |

- Five runs: recall 61.2% to 69.1%, mean 64.9%; precision 32.7% to 34.8%, mean 33.6%. Precision barely moves between runs; recall moves by eight points.
- The three recipe runs average 62.8% and the two November runs 68.0%. That is five points on three runs against two, with a spread this wide, so it is not shown to be a drop. Nothing separates the runs with and without `dedupe` (64.0% against 63.3% and 61.2%).
- The verified run's baseline was the lowest of the five, not an outlier of the recipe. The verifier's own effect is measured inside one run (61.2% to 59.0% recall, 32.7% to 37.3% precision) and does not depend on which run it was.
- Quote the default as about 65% / 34%, not as its best run.
- The judge run ended with OpenRouter refusing a leftover `sq-opus-t` item for lack of credits (402). This entry was judged whole: 50 PRs, no errors.

## Added 2026-12-15: the `code` template paragraph (slice 954, D9)

Slice 954 adds one paragraph to the `code` template's system prompt (commit `9599474c`): report a defect once as a class and name every other place it occurs as `path:line` in the body, and put `location:` at the changed line that causes the defect, describing a break elsewhere in the body. The rule set before the run: it ships only if the new template's mean public-set recall is not below the old one's and its ten-case hits, summed over three runs, are not fewer.

**Setup.** Recipe `haiku-line-pass`, squadron 0.25.14 in both builds. Old template: a worktree at `a1f40df0`, the commit before the paragraph; new: the slice branch at `9599474c` and after. Both builds apply the "Outside the change" rule, so they differ by the paragraph alone. Labels `lp-old` and `lp-new` in `out/` (the JSON and, for the ten cases, the Recipe section). Public set: two runs of each template on the 50 PRs, entries `sq-lpold1-t`, `sq-lpold2-t`, `sq-lpnew1-t`, `sq-lpnew2-t` converted with `convert.py --outside` (every CONCERN and FAIL finding raised, the moved ones included; titles only) and scored by `e13.py`. Ten original cases: three runs of each template, every finding labelled by `ten_case_hits.py`'s rule. All 260 reviews were complete.

**The judge changed.** The earlier entries were judged by Claude Sonnet 4.5 on OpenRouter. Its balance ran out after run 1 of both templates and run 2 of the old one, with 49 PRs of `sq-lpnew2-t` still to judge (about $3 against $0.36). All four entries were therefore judged again, from extraction on, by Claude Sonnet 5.5 on the Claude subscription through `judge_sdk_proxy.py` (a local OpenAI-style endpoint for the harness; one tool-less turn per request). These numbers are not comparable with the Sonnet 4.5 entries above; they compare the two templates with each other. Under Sonnet 4.5, the three entries judged without errors give: old run 1 59.7% recall / 32.9% precision (83 of 139), new run 1 61.9% / 32.0% (86 of 139), old run 2 61.9% / 34.0% (86 of 139); new run 2 was not judged by it.

### Public set (`e13.py`, judge Sonnet 5.5, strict profile)

| Run | Old: recall | precision | hits | false flags | critical+high | New: recall | precision | hits | false flags | critical+high |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 65.5% | 36.3% | 91 | 160 | 48/66 | 63.3% | 33.0% | 88 | 179 | 50/66 |
| 2 | 61.9% | 33.7% | 86 | 169 | 48/66 | 66.2% | 33.9% | 92 | 179 | 49/66 |
| mean | 63.7% | 35.0% | 88.5 | | | 64.7% | 33.5% | 90 | | |

- Run-to-run spread of recall (highest minus lowest of two runs): old 3.6 points, new 2.9. The difference of means, new minus old, is +1.1 points, smaller than either spread, so the two templates are not separated on the public set; the rule needs only that the new one is not below.
- The 139 bug-type golden comments and 66 critical or high are the strict profile of `e11.py`.
- Under the earlier judge, run 1 went the same way as the mean (new 61.9% against old 59.7%); run 2 was not completed.

### Ten original cases (`ten_case_hits.py`)

**The labels are an agent's and were not checked by a person.** Ten Sonnet agents, one per case, labelled every CONCERN and FAIL finding of both templates' six runs at once, in shuffled order and without being told which template or run raised a finding (`ten-cases-labels-lp-old.json`, `ten-cases-labels-lp-new.json`; `not-a-hit` is a finding that is neither a hit nor adjacent, and precision was not scored). The 14 known bugs:

| | Hits by run (of 14) | Summed | Bugs ever hit | Adjacent | Findings | Moved outside |
|---|---|---|---|---|---|---|
| old | 6, 5, 5 | 16 | 7/14 | 22 | 189 | 24 |
| new | 6, 6, 8 | 20 | 9/14 | 24 | 187 | 13 |

### The rule

New mean public recall 64.7% is not below the old 63.7%, and the new ten-case hits (20) are not fewer than the old (16). The paragraph ships; Task 23's commit stays.

### What the rule moved outside the change (new template, public set)

Run 1: 12 findings moved outside, 2 of them matched a golden comment: grafana#106778 (High bug, "List-view menu actions gated on `rulerRule` are unreachable") and grafana#79265 (High bug, "Rejected devices are admitted on their next request for the cache lifetime"), both `pre-existing`. Run 2: 12 moved, none matched. Over the two runs, 2 of 24 moved findings matched a golden comment, both critical or high; each is a defect in code the diff did not touch, which the rule moves out of the gate by design, and each stays in the review file. On the ten cases one moved finding was labelled a hit: the new template's trading-data-307 run 3 B1 ("The estimate parser reads purchase keys from the wrong level of the pass JSON"), the only B1 hit of that run. The hit counts above include it, as the basis "every finding raised" requires; counting gating findings only, the new template has 19 hits (6, 6, 7) against the old 16, so the rule's result is the same. The old template's moved findings include one `adjacent` and no hit. The rule therefore did move one real known bug out of the gate on the ten cases, besides the two golden comments on the public set.

## Added 2026-12-16: Muse Ember 1.1 and DeepSeek V4.1 Flash 1214

Two new cheap OpenRouter models as single code reviewers on the 50 public PRs, at their default effort, with squadron 0.25.15: `muse-ember` (`meta/muse-ember-1.1`, two runs) and `deepseek-flash-1214` (`deepseek/deepseek-v4.1-flash-1214`, one run; the alias shipped afterwards is `deepseek4-flash`). All 150 reviews completed. Judge: Claude Sonnet 5.5 through `judge_sdk_proxy.py`, so compare only with the 2026-12-15 section and not with the Sonnet 4.5 entries. Entries are titles only, CONCERN and FAIL, converted with `--outside`, scored by `e14.py`. "Behavior" keeps the behavior-lane categories, as the shipped recipe does.

| Reviewer | $/review | Recall | Precision | Hits | False flags | Critical+high |
|---|---|---|---|---|---|---|
| `haiku-line-pass`, new template, runs 1 and 2 (from 2026-12-15) | about $0.13 | 63.3%, 66.2% | 33.0%, 33.9% | 88, 92 | 179, 179 | 50, 49 of 66 |
| muse-ember, behavior, runs 1 and 2 | $0.026 | 61.2%, 60.4% | 35.0%, 34.7% | 85, 84 | 158, 158 | 47, 49 of 66 |
| deepseek-flash-1214, behavior | $0.017 | 54.7% | 33.9% | 76 | 148 | 45 of 66 |
| claude-haiku-5-5 (xhigh) run 1, behavior | $0.12 | 58.3% | 35.1% | 81 | 150 | 50 of 66 |
| **muse-ember run 1 + deepseek-flash-1214, behavior, judged as one entry** | $0.043 | 75.5% | 31.2% | 105 | 231 | 55 of 66 |
| muse-ember, all categories, runs 1 and 2 | $0.026 | 67.6%, 66.2% | 28.5%, 28.6% | 94, 92 | 236, 230 | 52, 53 of 66 |
| deepseek-flash-1214, all categories | $0.017 | 63.3% | 26.6% | 88 | 243 | 49 of 66 |
| claude-haiku-5-5 (xhigh) run 1, all categories | $0.12 | 62.6% | 24.5% | 87 | 268 | 50 of 66 |

- muse-ember repeats closely: under one point of recall between its two behavior entries. On its own it is a few points below the default's recall at about a fifth of the cost, with similar precision.
- The pair has the highest recall of any entry under this judge, 9 to 12 points above the default's two runs, for a third of the cost. It also raises 52 more false flags than either.
- The pair is one run of each model, joined by `convert.py`. It has not been run as a recipe, and duplicates were merged only by the harness.
- The claude-haiku-5-5 (xhigh) reviews are from 2026-11-22 (squadron 0.24.37) and an older `code` template, so small gaps to that row mean little.
- The PRs are public, and newer models may have seen them in training. Neither model has been run on the ten original cases.
- Median review time: muse-ember 2.4 minutes, deepseek-flash-1214 3.4 minutes.

**One trial review each (cal.com-ca10600), for cost and time only, not scored:**

| Model | Cost | Time |
|---|---|---|
| deepseek-v4.1-flash (September build) | $0.10 at the old alias prices | 15 min |
| minimax-m4 | $0.20 | 6 min |
| gpt-6.2-sol | $0.25 | 1 min |
| amazon/ergo-1.0 | $0.56 | 28 min; used all 20 iterations |
| glm-5.4 | $0.82 | 7 min |
| gemini-4-hydrogen | $0.51 | failed: provider overloaded |

OpenRouter's balance fell by $5.85 over the whole batch, which matches the sum of the recorded costs.

The `sol` and `sol-r` aliases moved from GPT-6.1 Sol to GPT-6.2 Sol the same day. Every sol and sol-r number above, the `haiku-line-pass-verified` verifier's included, was measured on 6.1.

## Added 2026-12-17: the Ember and DeepSeek pair as a recipe, and on our own code

The pair was built as the opt-in recipe `ember-deepseek` (`muse-ember`, `deepseek4-flash`, duplicates merged by `haiku`, behavior categories only) and run for real: once on the 50 public PRs and three times on the ten original cases. The plain haiku line pass (no tools, `rules-line-pass.md`) was run separately on both sets and added by `convert.py`, because `dedupe` takes exactly two reviewer runs. Every review completed. Cost: $2.17 for the 50 ($0.043 each) and $2.28 for the 30 ($0.076 each), from the recorded stage costs.

**Public set** (judge Sonnet 5.5, strict profile, titles only, `--outside`):

| Entry | Recall | Precision | Hits | False flags | Critical+high |
|---|---|---|---|---|---|
| `ember-deepseek` recipe | 67.6% | 30.3% | 94 | 216 | 51/66 |
| the 2026-12-16 pair, two separate reviews joined by script | 75.5% | 31.2% | 105 | 231 | 55/66 |
| `ember-deepseek` + line pass | 77.0% | 28.5% | 107 | 268 | 55/66 |
| line pass alone, behavior categories | 46.0% | 49.6% | 64 | 65 | 34/66 |
| `haiku-line-pass` (default), two runs | 63.3%, 66.2% | 33.0%, 33.9% | 88, 92 | 179, 179 | 50, 49 of 66 |

**Ten original cases** (14 known bugs, three runs; labels by Sonnet 5.5, not checked by a person):

| Reviewer | Hits by run | Summed (of 42) | Bugs ever hit | Findings |
|---|---|---|---|---|
| `haiku-line-pass` (default) | 6, 6, 8 | 20 | 9/14 | 187 |
| `ember-deepseek` | 5, 3, 5 | 13 | 7/14 | 154 |
| line pass alone | 2, 0, 0 | 2 | 2/14 | 65 |
| `ember-deepseek` + line pass | 5, 3, 5 | 13 | 7/14 | 219 |

- **The pair does not replace the default.** It is level with or slightly ahead of the default on the public PRs and behind it on our own code (13 against 20).
- The 75.5% of 2026-12-16 was a good draw: the same two models gave 67.6% the next day.
- The line pass adds 13 golden comments and 52 false flags to the pair on the public set, and nothing on our own cases.
- The default's findings were labelled again in the same blind piles. The 20 hits came out identical to the 2026-12-15 labels; 179 of 187 labels agree in full.
- Limits: 14 bugs is a small key. DeepSeek V4.1 Flash wrote the original review of some of these cases, so bugs it misses are over-represented there. The default's three runs are from 2026-12-15.

## Added 2026-12-17: overlap between reviewers

From stored entries, `e15.py`; 139 bug-type golden comments.

| Second reviewer | Share of the first one's misses it caught |
|---|---|
| the same model again | 16% to 33% |
| the line pass after claude-haiku-5-5 (xhigh) | 22%, 25% |
| sol-r after claude-haiku-5-5 (xhigh) | 6%, 11% |
| claude-sonnet-5-5 (high) after claude-haiku-5-5 (xhigh) (first run of each) | 41% |
| deepseek-flash-1214 after muse-ember | 35% to 45% |

- Of eight single-reviewer entries under the Sonnet 4.5 judge, 23 golden comments were found by all eight and 19 by none, so the low second-run share reflects bugs that are harder as well as shared blind spots.
- Adding those eight in the best order, picked with the key in hand, gives 90, 110, 118, 119 and then 120 for the last four.
- Over every stored squadron entry and both judges, 132 of 139 were matched at least once. Many entries and two judges also give more chances of a lenient match.
- Two overlapping runs understate what is left: 96 and 93 hits sharing 84 estimate 106 bugs by capture-recapture, against 139 in the key.

## Added 2026-12-23: the PR judge on the 50 public PRs (slice 389)

`sq review pr --judge` sends a review's CONCERN and FAIL findings, the coverage finding excepted, to a judge in one call with the shipped comb prompt, and posts without the ones it drops. It was measured on the two stored `haiku-line-pass` runs of 2026-12-15 (`lp-new` 1 and 2): `judge_pr.py` ran the judge over each review through the shipped functions, `e16.py` lists what it dropped, and `e14.py` scored the entries. The judge was `openai/gpt-6.2-sol` through the `sol-r` alias. Earlier `sol-r` numbers in this file are GPT-6.1 Sol and do not carry over.

Harness judge Sonnet 5.5 through `judge_sdk_proxy.py`, strict profile, titles only, CONCERN and FAIL, without `--outside`, so the unjudged rows differ slightly from the 2026-12-15 ones, which used it. All four entries have 50 PRs, none missing and none with an error. 139 bug-type golden comments, 66 critical or high.

| Entry | PRs | Recall | Precision | Hits | False flags | Critical+high |
|---|---|---|---|---|---|---|
| `sq-lpnew1-gate-t`, unjudged | 50 | 61.9% | 33.3% | 86 | 172 | 48/66 |
| `sq-lpnew1-judged-t` | 50 | 53.2% | 37.9% | 74 | 121 | 41/66 |
| `sq-lpnew2-gate-t`, unjudged | 50 | 63.3% | 33.7% | 88 | 173 | 46/66 |
| `sq-lpnew2-judged-t` | 50 | 56.8% | 37.6% | 79 | 131 | 42/66 |

**Judge calls**

| Run | Findings sent | Dropped | Dropped FAIL | Undecided | Dropped that matched a golden comment | Judge cost |
|---|---|---|---|---|---|---|
| 1 | 264 | 64 | 5 | 0 | 12 | $4.60 |
| 2 | 263 | 57 | 5 | 0 | 14 | $4.36 |
| both | 527 | 121 | 10 | 0 | 26 | $8.97, $0.09 a review |

- No judge call failed.
- The judge raised precision by about 4 points (4.6 and 3.9) and lowered recall by 6.5 to 8.7 points. It removed 51 and 42 false flags and, net, 12 and 9 golden comments, of them 7 and 4 critical or high.
- About one dropped finding in five (26 of 121) matched a golden comment.
- In run 1 all 12 of those comments are lost in the judged entry. In run 2, 12 of the 14 are lost and 2 are still hit by another finding. The net change in run 2 is 9 and not 12 because the two entries were judged in separate harness calls, which do not match identically.
- A dropped finding is matched to a golden comment by the nearest title (`e16.py`), because the harness's extract step rewords about half the titles. The two matches under 0.6 in the whole set were read by hand and are correct.
- Whether each reason below is right was not checked against the code.
- One run of the judge per review, one judge model, one benchmark of public PRs that newer models may have seen in training. The judge was not run over `sol-r`'s own reviews or on our own code.
- No default for slice 388 follows from this section. Its design decides that.

**Every dropped finding that matched a golden comment** ("Still hit" means another finding of the judged entry still matched that comment):

| Run | PR | Finding | Golden comment | Title | Judge's reason | Still hit |
|---|---|---|---|---|---|---|
| 1 | keycloak-ke36880 | CONCERN | High, bug | V2-only realms: role and group cleanup on removal is now skipped | The guard skips those branches, but they clean up legacy role and group permission records that the V2 schema does not create. | no |
| 1 | sentry-ge80528 | CONCERN | High, bug | Occurrence context discards the computed `schedule_type` display value | The refactor moves the helper without changing its behavior: the occurrence still emits the numeric `schedule_type` that the existing test expects. | no |
| 1 | sentry-ge77754 | CONCERN | Low, style | Test name contains a typo: "inalid" | The typo in the test name does not affect test discovery or behavior. | no |
| 1 | sentry-ge77754 | CONCERN | Medium, bug | `to_dict()` returns a datetime that is passed as Celery task kwargs | The task uses the configured pickle serializer, which supports `datetime` values. | no |
| 1 | grafana-gr103633 | CONCERN | High, security | Cache-hit denials are also counted as cache misses in `Check` | `Check` records a hit only when cached permissions allow access or an explicit cached denial returns early, so no request increments both counters. | no |
| 1 | discourse-graphite-ai10 | CONCERN | High, bug | Fabricators are in the wrong files | The fabricator filenames are swapped, but that does not change how the fabricators load or behave. | no |
| 1 | discourse-graphite-ai3 | CONCERN | Medium, concurrency | Blocklist lookup mutates stats inside a validator, so one signup attempt is counted twice | Both validations run, but the failed `user.save` rolls back the second increment, leaving only one persisted count. | no |
| 1 | discourse-graphite-ai5 | CONCERN | Low, bug | `align-items` mixin emits a nonexistent `-ms-align-items` property | `-ms-align-items` is ignored, but `-ms-flex-align` already provides the IE10 fallback, so the extra declaration causes no behavior defect. | no |
| 1 | discourse-graphite-ai4 | CONCERN | Critical, security | Layout puts `request.referer` into a JavaScript string with HTML escaping | The finding shows neither a script breakout nor a broken target-origin check; `postMessage` ignores the referrer’s path and query. | no |
| 1 | cal.com-ca11059 | FAIL | High, bug | Computed schema keys from `z.string().toString()` never match real token fields | The optional computed property overwrites the numeric one, so the schema does not require the placeholder property as claimed. | no |
| 1 | cal.com-ca7232 | CONCERN | High, data | Immediate-delete email branch returns without removing or updating the reminder row | The immediate callers delete the parent workflow, step, or original booking, which cascades to the reminder rows. | no |
| 1 | cal.com-ca10600 | CONCERN | Low, style | Default export in `BackupCode.tsx` is named `TwoFactor` instead of `BackupCode` | The mismatched function name does not affect how the default-exported component is imported or rendered. | no |
| 2 | keycloak-ke33832 | CONCERN | Low, perf | `concatenatedRSToASN1DER` computes two ASN1 encodings and discards them | The discarded encodings duplicate work but do not change the result or cause an identified failure. | no |
| 2 | sentry-greptile-ai5 | CONCERN | High, bug | Mutual-exclusion check is bypassed when age or timestamp is 0 | When one field is zero and the other is nonzero, the zero-valued field’s validator still rejects the pair. | no |
| 2 | sentry-ge80528 | CONCERN | High, bug | `get_monitor_environment_context` computes a `schedule_type` display value and then returns the unmodified config | The display conversion is unused, but the event payload test explicitly expects a numeric `schedule_type`. | no |
| 2 | sentry-ge77754 | CONCERN | Medium, bug | `to_dict()` returns a raw datetime that is then passed as a Celery task kwarg | The task uses Sentry’s configured pickle serializer, which preserves `datetime` values across the round trip. | no |
| 2 | grafana-gr106778 | CONCERN | Medium, bug | FilterView's grafana branch lost its React key | The missing key triggers a React warning, but results only append and filter changes remount the list, so row state cannot migrate as claimed. | no |
| 2 | grafana-gr76186 | CONCERN | Low, bug | Trace ID field removed from the request-completed log line | The tracing service registers a contextual log provider that adds `traceID` when the request context contains a valid span. | no |
| 2 | discourse-graphite-ai10 | CONCERN | High, bug | Category fabricators are in the wrong file | The fabricator filenames are swapped, but the definitions still register by name, so the mismatch does not change behavior. | no |
| 2 | discourse-graphite-ai7 | FAIL | Medium, bug | Desktop topic-post `.username a` light lightness changed from 30% to 70% | The cited rule targets an `h5` link, but the username is rendered as a link inside a `span` with no `h5` ancestor. | yes |
| 2 | discourse-graphite-ai8 | CONCERN | Medium, bug | Offset is clamped to `user_count` instead of `user_count - limit`, which can request an empty last page | With 60 members and a limit of 50, `showingLast` is already true at offset 50, so `next` returns before changing the offset. | yes |
| 2 | discourse-graphite-ai8 | FAIL | High, bug | Member add/remove controller actions read `group_id`, but the nested routes likely supply `:id` | Routes declared directly inside `resources :groups`, outside a `member` block, supply the identifier as `group_id`. | no |
| 2 | discourse-graphite-ai5 | CONCERN | Low, bug | `align-items` mixin emits a nonexistent `-ms-align-items` property | Browsers ignore the invalid declaration, while `-ms-flex-align` already provides the intended legacy alignment. | no |
| 2 | discourse-graphite-ai4 | CONCERN | Medium, security | `X-Frame-Options` is set to a non-standard value | `ALLOWALL` is nonstandard, but browsers that ignore it still permit the intended framing, so the finding establishes no behavior defect. | no |
| 2 | cal.com-ca7232 | CONCERN | High, data | Immediate-delete branch skips the database cleanup that the other branches perform | Cron deletes expired email reminders regardless of `cancelled`, and workflow or step deletion removes their reminders by cascade. | no |
| 2 | cal.com-ca10600 | CONCERN | Low, style | New BackupCode component is named `TwoFactor`, not `BackupCode` | The default export’s internal name is misleading, but it does not change how consumers import or render the component. | no |

## Added 2026-12-23: a three-way judge, trial (not shipped)

The 389 judge answers KEEP or DROP and is told never to weigh likelihood or impact. This trial asks for FIX (true, with a believable trigger and a concrete effect), MENTION (true, not worth a fix round) or DROP (wrong), and shows the judge the diff. `triage_pr.py` with `triage.yaml`, alias `sonnet` (Claude Sonnet 5.6), run 1 of the `haiku-line-pass` reviews, the same 264 findings the 389 judge was sent. `e17.py` matches them to the golden comments already hit by `sq-lpnew1-gate-t`; no new scoring calls. Outputs in `comb/triage-sonnet56/`, a sample for reading in [triage-sample.md](triage-sample.md).

| Pile | Findings | With a known bug | Known bugs | Critical+high |
|---|---|---|---|---|
| FIX | 109 | 51 (47%) | 57 | 29 |
| MENTION | 124 | 35 (28%) | 35 | 17 |
| DROP | 31 | 3 (10%) | 3 | 2 |

- The 389 judge (`sol-r`) dropped 64 of these findings and lost 12 golden comments. Model and prompt both differ here, so the gain in DROP cannot be assigned to either.
- FIX holds 60% of the known bugs (57 of 95). The other 35 in MENTION stay visible but would not be fixed.
- The 17 critical or high ones in MENTION and the 2 in DROP had their reasons read, not checked against the code. Most are defensible (no effect today, older than the change, readability). Doubtful: unescaped SQL from an admin setting, non-atomic backup-code consumption, `request.referer` in a script, all discounted as far-fetched or hardening.
- One run, one model, public PRs that the model may have seen in training. The CLI reported $7.60 for the 50 calls, on the subscription.

Rerun the same day with one rule added to `triage.yaml`: a true security hole, or a broken use-once or limit guarantee, is always FIX however unlikely (PM). Outputs in `comb/triage-sonnet56-sec/`, $7.75.

| Pile | Findings | With a known bug | Known bugs | Critical+high |
|---|---|---|---|---|
| FIX | 126 | 56 (44%) | 62 | 32 |
| MENTION | 106 | 30 (28%) | 30 | 14 |
| DROP | 32 | 3 (9%) | 3 | 2 |

- 21 findings moved into FIX, among them the backup-code replay, the unescaped SQL, the non-atomic device limit and unlimited invitation emails. 4 moved from FIX to MENTION and 2 from MENTION to DROP, so some movement is run-to-run variation; one run cannot separate it from the rule.

Four answers the same day (PM: worth fixing and worth holding the change are separate): BLOCK, FIX, SKIP or DROP, `triage4.yaml`, keeping the security rule and adding that usage counts and that turning away a legitimate user is serious. Outputs in `comb/triage4-sonnet56/`, $8.64.

| Pile | Findings | With a known bug | Known bugs | Critical+high |
|---|---|---|---|---|
| BLOCK | 45 | 22 (49%) | 24 | 16 |
| FIX | 109 | 39 (36%) | 43 | 17 |
| SKIP | 77 | 24 (31%) | 24 | 13 |
| DROP | 33 | 4 (12%) | 4 | 2 |

- Per PR: 0.9 to block, 2.2 more to fix, 1.5 skipped, 0.7 dropped.
- Checked in the code: the sentry-greptile-ai5 "error IDs paired with the wrong payloads" finding has no effect, as this run said (SKIP). The pairing is wrong but `id` is never read after it; title, message and timestamp come from one payload. Both three-way runs had called it FIX and said wrong details reach Seer.
- The backup-code case-sensitivity finding, which the PM rates high, landed in FIX and not BLOCK although the prompt names account recovery.
- One run, so differences from the three-way runs include run-to-run variation.

## Added 2026-12-24: the four-way triage on Sonnet 5.6's findings

The triage trials above sorted `haiku-line-pass` findings. Since then the default reviewer is claude-sonnet-5-6 (high). The same prompt (`triage4.yaml`, unchanged) sorted its CONCERN and FAIL findings: both stored runs on these 50 pull requests, and the one on the 123 of `../20261223-gauntlet/`, which no prompt or reviewer was tuned on. `triage_set.py` ran it, `e18.py` scores it with the stored whole-finding judge, so these numbers do not compare with the title-matched ones above. Outputs in `triage-20261224/`. About $35 list price on the subscription, and $21.71 for the Opus check.

**The 123 pull requests** (462 findings; the 248 bugs found in them)

| Pile | Findings | A PR | Match a known bug | Bugs | High severity |
|---|---|---|---|---|---|
| BLOCK | 110 | 0.9 | 91% | 112 | 46 |
| FIX | 190 | 1.5 | 61% | 124 | 2 |
| SKIP | 162 | 1.3 | 7% | 12 | 0 |
| DROP | 0 | | | | |

**These 50, two runs** (312 and 319 findings; 108 and 105 bugs)

| Pile | Findings | A PR | Match a known bug | Bugs | Critical or high |
|---|---|---|---|---|---|
| BLOCK | 62, 68 | 1.2, 1.4 | 48%, 49% | 32, 36 | 23, 27 |
| FIX | 147, 142 | 2.9, 2.8 | 34%, 34% | 59, 53 | 26, 20 |
| SKIP | 103, 109 | 2.1, 2.2 | 17%, 15% | 17, 16 | 9, 10 |
| DROP | 0, 0 | | | | |

- On the 123, whoever works BLOCK and FIX gets 300 findings in place of 462 and 236 of the 248 bugs, all 48 high-severity ones included. 66 of the 123 pull requests have a BLOCK.
- **DROP is empty** over all 1,093 findings, where 33 of 264 `haiku-line-pass` findings were dropped. It is not the model favoring its own work: claude-opus-5-6 (high), given run 1 of the 50, dropped 1 of 312 and chose the same pile for 274 (88%). Both are Claude models.
- The nine critical or high bugs in SKIP in run 1 of the 50 were read by their reasons, not against the code. Six look right to skip (code nothing reaches, a test fake, code moved unchanged, a swapped file name) and claude-opus-5-6 skipped those six too. It put the other three in FIX: a missing null check, a null that breaks a documented contract, and a feature flag that is always off.
- Limits: one triage run per review set; the prompt was written while looking at these 50, so the 123 are the better evidence; the known bugs of the 123 were partly raised by AI reviewers.

## Added 2026-12-26: the shipped finding sort on the 123 pull requests (slice 390)

`sq review pr --judge` now sorts with the prompt of `triage4.yaml`, unchanged, as `sort-findings.yaml`. Two things differ from the trial of 2026-12-24: the diff is fenced and announced as data, and it is cut at the review's size limits. `sort_set.py` ran the shipped `judge_review` once over the same 123 stored claude-sonnet-5-6 (high) reviews, with the shipped default judge, claude-sonnet-5-6 with no effort level set. Outputs in `sort-390/sonnet56-123/`; score with `e18.py sort-390`. No failed call. $15.16 list price, on the subscription.

| Answer | Findings | A PR | Match a known bug | Bugs | Critical or high |
|---|---|---|---|---|---|
| BLOCK | 106 | 0.9 | 92% | 110 | 46 |
| FIX | 187 | 1.5 | 61% | 121 | 2 |
| SKIP | 169 | 1.4 | 9% | 17 | 0 |
| DROP | 0 | | | | |
| no answer | 0 | | | | |

- **Passed** the bar set before the run (slice design, D11: at least 230 of the 248 bugs in Block or Fix, no critical or high bug in Skip or Drop). It is 231, one over the bar and 5 under the trial's 236. There is no critical or high bug in Skip or Drop.
- 429 of the 462 findings got the trial's answer. Five bugs the trial had in Fix are in Skip here, all low severity: a mixed-version trace header, a leaked temp directory in a test, a double space in two status messages, and two on one WSL finding with no effect. No bug moved the other way. Of the 17 bugs in Skip, 15 are low and 2 medium.
- One run each, so the difference between 236 and 231 cannot be told apart from run-to-run variation or assigned to the fence.
- Size limits: 100,000 characters a file (`review.max_file_size_bytes`) and the default of `review.max_total_injection_bytes` for the whole diff. One diff had a file cut (`integration/model_arch_test.go`), none was left out.
- 63 of the 123 pull requests have a Block (66 in the trial).
