---
docType: reference
project: squadron
dateCreated: 20261122
dateUpdated: 20261208
status: draft
---

# Squadron code review on a public benchmark: results (2026-11-22)

What was measured, what it showed, and what was still running when this was written. Files and scripts: [README.md](README.md). The harness is Martian's Code Review Bench (commit `23a35d0`): 50 public PRs, 173 human-written golden comments, 139 of them bug-type (the "strict" profile). Its 50 PRs are the Greptile benchmark's PRs.

## How to read the numbers

- One run per entry. One judge model (Claude Sonnet 4.5 through OpenRouter). The harness's own tools were judged by the same model in its stored results.
- Recall is golden comments found. Precision counts every issue that matches no golden comment as a false flag, including real defects the annotators did not list.
- Entries are scored from finding titles only unless marked "full text". With full text the harness's extractor split each finding about three ways (145 findings became 424 issues).
- The same entry extracted and judged twice gave 424 and 421 issues and identical recall.
- These are measurements. None of the conclusions below is a Project Manager decision unless it says so.

## Reviews run

| Reviewer | Reviews | Cost | Median time | Findings per review (FAIL / CONCERN / NOTE) |
|---|---|---|---|---|
| haiku-xhigh | 50 | $6.15 ($0.12 each, plan) | 4 min | 1.2 / 5.8 / 3.4 |
| sol-r (OpenRouter) | 50 | $6.40 ($0.13 each) | 35 s | 1.4 / 1.5 / 0 |
| sol (Codex plan) | 43 | plan | 64 s | 1.2 / 1.7 / 0.1 |
| fable-high | 50 | $1.43 each (plan) | 2 min | 0.9 / 4.9 / 2.7 |
| haiku-xhigh, second run | 50 | $6.25 (plan) | 4 min | 1.2 / 5.6 / 3.5 |
| haiku-xhigh with `rules-behavior-v2.md` | 50 | $6.24 (plan) | 4 min | 1.1 / 3.1 / 0.2 |
| plain haiku, no tools, `rules-line-pass.md` | 50 | $0.50 (plan) | 20 s | 0.5 / 2.1 / 1.0 |

Sol was stopped at 43 to keep the Codex 5-hour window: about 30 reviews had used 65% of it and 10% of the week.

## Entries scored (strict profile)

| Entry | Recall | Precision | Hits | False flags |
|---|---|---|---|---|
| haiku-xhigh | 64.7% | 25.7% | 90 | 260 |
| haiku-xhigh, behavior-lane categories only | 60.4% | 37.0% | 84 | 143 |
| haiku-xhigh, lane + truth-only opus-high comb | 53.2% | 42.5% | 74 | 100 |
| fable-high ($1.43 a review) | 64.0% | 27.5% | 89 | 235 |
| fable-high, behavior-lane categories only | 57.6% | 36.9% | 80 | 137 |
| sol-r | 43.9% | 43.0% | 61 | 81 |
| sol-r, full text | 49.6% | 19.6% | 69 | 283 |
| haiku-xhigh + sol-r | 66.2% | 21.7% | 92 | 332 |
| pair with NOTE findings | 72.7% | 17.2% | 101 | 485 |
| pair after luna-r comb | 61.2% | 29.8% | 85 | 200 |
| pair after luna-r comb, full text | 66.9% | 17.0% | 93 | 454 |
| pair after luna-r comb with the truth-only prompt (`comb-truth.yaml`) | 64.0% | 29.4% | 89 | 214 |
| pair after luna-r then opus-high (the shipped `haiku-solr-luna-opus`) | 43.9% | 36.7% | 61 | 105 |

Outside tools, same judge model, from the harness's stored results: augment 61.9% / 49.4%; copilot 61.9% / 31.4%; coderabbit 60.4% / 31.8%; cubic 59.7% / 52.9%; qodo-extended 58.3% / 53.6%; greptile 50.4% / 44.9%; bugbot 46.0% / 52.0%; devin 44.6% / 66.0%; claude-code 42.4% / 34.3%.

"Behavior-lane categories" are the reviewer's own finding categories `correctness`, `security-hygiene`, `error-handling-observability`, `consistency-rot` and `type-contract-debt`. The rest (`test-debt`, `architectural-decay`, `performance-resource`, `documentation-drift`, `dependency-config-debt`, `other`) held 120 of haiku-xhigh's 260 false flags and 5 of its 90 hits.

## By golden-comment severity

| Entry | Critical | High | Critical + High | Medium | Low |
|---|---|---|---|---|---|
| haiku-xhigh | 11/12 | 41/54 | 52/66 (79%) | 34/55 | 4/18 |
| haiku-xhigh, behavior lane | 11/12 | 38/54 | 49/66 (74%) | 31/55 | 4/18 |
| lane + truth-only opus comb | 9/12 | 33/54 | 42/66 (64%) | 28/55 | 4/18 |
| pair after luna-r | 10/12 | 41/54 | 51/66 (77%) | 30/55 | 4/18 |
| shipped recipe (luna-r then opus-high) | 6/12 | 31/54 | 37/66 (56%) | 20/55 | 4/18 |
| sol-r | 8/12 | 32/54 | 40/66 (61%) | 20/55 | 1/18 |
| augment (best outside) | 7/12 | 39/54 | 46/66 (70%) | 33/55 | 7/18 |
| copilot | 9/12 | 35/54 | 44/66 (67%) | 35/55 | 7/18 |
| qodo-extended, cubic, coderabbit | 8-9 | 33-34 | 42/66 (64%) | 32-34 | 7-9 |

## Run-to-run spread (haiku-xhigh, two runs)

| Run | Recall | Precision | Critical | High | Critical + High | False flags |
|---|---|---|---|---|---|---|
| 1 | 64.7% | 25.7% | 11/12 | 41/54 | 52/66 (79%) | 260 |
| 2 | 59.7% | 23.8% | 7/12 | 40/54 | 47/66 (71%) | 266 |
| either run | 70.5% | | | | 55/66 (83%) | |

75 golden comments were found by both runs, 15 only by run 1 and 8 only by run 2. The 79% on critical and high in run 1 was the better of two runs; the two average 75%, against 70% for the best outside tool on its one stored run. Read every single-run row in this file with a spread of about five points of recall and four critical items.

## Reviewer prompt variants and the line pass

| Entry | $/review | Recall | Precision | Critical + High | Low | False flags |
|---|---|---|---|---|---|---|
| haiku-xhigh run 1, all findings | $0.12 | 64.7% | 25.7% | 52/66 | 4/18 | 260 |
| haiku-xhigh run 1, behavior-lane filter applied afterwards | $0.12 | 60.4% | 37.0% | 49/66 | 4/18 | 143 |
| haiku-xhigh with `rules-behavior-v2.md` (told to report behavior defects only, one per finding) | $0.12 | 53.2% | 37.6% | 43/66 | 5/18 | 123 |
| plain haiku, no tools, `rules-line-pass.md` (line-by-line read of the diff) | $0.01 | 41.7% | 47.5% | 32/66 | 5/18 | 64 |

Unions of separately judged entries (strict recall of 139):

| Set | $/review | Recall | False flags (sum) |
|---|---|---|---|
| run 1 + line pass | $0.13 | 72.7% (101) | 324 |
| run 1 + run 2 | $0.24 | 70.5% (98) | 526 |
| run 1 + fable-high | $1.55 | 72.7% (101) | 495 |
| new-rules run + line pass | $0.13 | 64.7% (90) | 187 |
| run 1 + run 2 + fable-high | $1.67 | 74.1% (103) | |
| run 1 behavior-lane filtered + line pass | $0.13 | 71.2% (99) | 207 |

The last row judged as one entry (`sq-haiku-line-lane-t`: both reviewers' findings, behavior-lane categories only, 343 titles):

| Entry | $/review | Recall | Precision | Critical | Critical + High | Low | False flags |
|---|---|---|---|---|---|---|---|
| haiku-xhigh run 1 + line pass, behavior-lane filter on both | $0.13 | 69.1% (96) | 33.4% | 11/12 | 55/66 | 6/18 | 191 |
| the same with run 2 of each reviewer (`sq-haiku-line-lane-2-t`, 313 titles) | $0.13 | 66.9% (93) | 34.8% | 8/12 | 52/66 | 7/18 | 174 |

- The pair repeats: 69.1% and 66.9% recall, 33.4% and 34.8% precision. haiku-xhigh alone gave 64.7% and 59.7% on the same two runs, so the pair is ahead of its own haiku-xhigh run both times, by 4 and 7 points of recall and 8 and 11 of precision. Critical items still swing with the haiku-xhigh run (11 and 8 of 12). 84 golden comments are found by both pair runs, 105 (75.5%) by either.

- Judged as one entry the pair holds up: 6 more hits than haiku-xhigh run 1 alone, 3 more critical or high, and 69 fewer false flags. The union row filters only haiku-xhigh's findings; the judged entry also filters the line pass's (113 of its 134 kept), so the two differ by more than the judge run.
- Telling the reviewer to leave out the rules categories gives the same precision as filtering those categories out afterwards, and ten fewer hits. One run each, so part of that gap may be run-to-run spread.
- The no-tools line pass costs a cent, takes 20 seconds, and has the best precision of any squadron entry. It adds 11 golden comments to run 1, as many as fable-high did for $1.43. It does not close the low-severity gap (5 of 18).
- The new-rules run plus the line pass reaches run 1's recall with 187 false flags in place of 260.

## What the error analysis showed

Scripts `e1.py` to `e5.py`.

- **haiku-xhigh leads on severe defects and trails on small ones.** Of its 49 misses, 14 were found by nine or more of the 21 tools: a wrong variable, a function returning the unmodified value, a bad CSS property, a test calling PUT on a DELETE route. It reads deeply (28 tool calls a review) and skips the line-by-line read.
- **sol-r adds little to haiku-xhigh.** In the pair it adds 2 hits and 72 false flags, and finds 3 of haiku-xhigh's 49 misses. Both numbers are right: 3 compares the two entries judged separately; 2 is the pair judged as one entry (92 hits against 90), which is a separate extraction and judge run and differs by one.
- **The opus-high comb drops true findings for being unimportant.** It dropped 29 of the 85 real hits luna-r had kept, 5 of them critical. In 28 of the 29 its reason agreed the claim was true and called it unlikely or minor. The comb prompt asks which findings "should be fixed before merge".
- **A truth-only comb prompt** (`comb-truth.yaml`: keep any true behavior defect, never drop for likelihood or impact) dropped 10, all as disputes of fact with the key. Who is right in those 10 is not known without running the code.
- **A precision ceiling.** After opus-high verified each one against the code, 100 findings remain that match no golden comment. The key has 2.8 bug-type items per PR; haiku-xhigh raises 4.6 behavior-lane findings and opus-high confirms 3.5.
- **NOTE findings hold real hits:** 9 more of the 139, with 153 more false flags.
- **Finding descriptions hold second defects:** full text finds 8 more than titles, with 254 more false flags.

## Three verifiers on the same findings (`e6.py`)

haiku-xhigh's 230 behavior-lane findings, each checked with the truth-only prompt by opus-high ($9.49, plan), sol-r ($3.04) and fable-high ($35.61, plan). Nothing dropped; the count of verifiers that kept a finding is a label.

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

Greptile names one bug per PR. Matching those 50 to the judged golden comments, with hand corrections in [greptile_overrides.md](greptile_overrides.md): haiku-xhigh 30 of 50 (60%), the shipped recipe 20. Greptile's page gives Greptile 41, Bugbot 29, Copilot 26, CodeRabbit 22, by its own rule (a person reading for a line-level comment). On the independent scoring above Greptile has 50% recall.

## Costs

- Judge: about one cent per issue judged. OpenRouter spend on judging so far about $55.
- luna-r comb: $0.50 for 143 calls. opus-high comb: $14.81 (plan) for 100 calls after luna-r; $9.49 for the truth-only run on 230 findings.

## Decided (Project Manager, 2026-11-22)

- Stop shipping the recipes that end in an opus-high comb. Issue #389.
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

## Added 2026-12-07: sonnet-high, opus-high and two haiku recipes

Same 50 PRs, same strict profile, same judge (Claude Sonnet 4.5 on OpenRouter), titles only. Reviews are in `out/` under the labels below; judge results are merged into `harness-results/`.

| Entry (harness name) | Recall | Precision | Hits | False flags | Critical+high found |
|---|---|---|---|---|---|
| sonnet-high, run 1 (`sq-sonnet-t`) | 63.3% | 28.6% | 88 | 220 | 50/66 |
| sonnet-high, run 2 (`sq-sonnet2-t`) | 56.8% | 27.1% | 79 | 212 | 49/66 |
| opus-high, run 1 (`sq-opus-t`) | 57.6% | 26.1% | 80 | 226 | 42/66 |
| opus-high, run 2 (`sq-opus2-t`) | 59.7% | 26.5% | 83 | 230 | 48/66 |
| recipe `haiku-line-pass` (`sq-linepass-t`) | 64.0% | 33.7% | 89 | 175 | 49/66 |
| recipe `haiku-xhigh-x2` (`sq-x2-t`) | 67.6% | 21.2% | 94 | 350 | 51/66 |
| recipe `haiku-xhigh-x2`, behavior-lane categories only (`sq-x2-lane-t`) | 62.6% | 31.3% | 87 | 191 | 50/66 |

- sonnet-high is Claude Sonnet 5.5 and opus-high is Claude Opus 5.5, both at high effort.
- Two runs of the same reviewer differ by 6.5 points of recall for sonnet-high and 2.1 for opus-high. No pair of single runs in this table closer than that is separated.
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

One bug per PR and hand corrections: a gap of two or three is not a difference. The line pass adds little to haiku-xhigh alone here (30 of 50 in November).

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
| fable-high | 24 of 52 | 7 of 37 |
| sonnet-high, run 1 | 21 of 50 | 8 of 38 |
| opus-high, run 1 | 21 of 42 | 7 of 38 |

### The experiment (`e8.py`)

One call per PR with the diff and its findings, no tools. The model labels each finding's effect, trigger, certainty and whether the change introduced it, without seeing FAIL, CONCERN or agreement. The score and the bar were fixed before any reply was read: beat "FAIL or both reviewers" (60 bugs, 38 critical or high) with the same 91 findings.

| Ranked by | Labeler cost | AUC, real | AUC, critical + high | Top 91: bugs | Top 91: critical + high |
|---|---|---|---|---|---|
| random order | | 0.50 | 0.50 | 32 | 18 |
| FAIL, then CONCERN | | 0.67 | 0.69 | 49 | 31 |
| agreement and FAIL | | 0.76 | 0.77 | 60 | 38 |
| haiku's labels | $0.43 | 0.54 | 0.52 | 32 | 18 |
| sonnet-high's labels | $4.14 | 0.66 | 0.59 | 44 | 25 |
| opus-high's labels | $7.57 | 0.64 | 0.55 | 42 | 22 |
| sonnet-high's labels with agreement and FAIL | | 0.76 | 0.70 | 52 | 30 |
| opus-high's labels with agreement and FAIL | | 0.75 | 0.68 | 50 | 28 |

- The labels did not reach the bar. Every labeler ranks worse than FAIL alone on critical and high bugs, and adding labels to agreement and FAIL makes the top 91 worse.
- The labels line up with their findings on reading, so this is not a mix-up in the script. The key's severity does not follow them: findings labeled "rare" are critical or high more often than those labeled "normal" (27% against 11% for opus-high).
- The clearest single label is opus-high's "none" (the claim is wrong, or nothing happens): 20 findings, 1 real. At about $0.15 a PR it costs more than the review.
- One rubric, one set of weights, one run of reviews. The weights were not tuned afterwards, because tuning them on the same 50 PRs would prove nothing.

### A third reviewer's vote (`e9.py`)

Per PR, plain haiku matched haiku-line-pass's merged findings against one other reviewer's stored CONCERN and FAIL findings, in the shipped `dedupe` template's words, no tools. A line-pass finding matched to any of the other reviewer's findings has its vote. The other reviewers' findings were not judged. The bar was fixed before any reply was read: of the 176 leftovers (neither FAIL nor raised by both line-pass reviewers; 34 real, 32 bugs, 14 critical or high), the ones a reviewer votes for must match a golden comment at least half the time and hold at least 10 bugs.

| Leftovers voted for by | Review cost a PR | Findings | Real | Share real | Bugs | Critical + high |
|---|---|---|---|---|---|---|
| (all leftovers) | | 176 | 34 | 19% | 32 | 14 |
| sol-r | $0.13 | 37 | 14 | 38% | 15 | 9 |
| sonnet-high | $0.18 (plan) | 68 | 23 | 34% | 23 | 12 |
| opus-high | $0.44 (plan) | 72 | 21 | 29% | 22 | 10 |
| fable-high | $1.42 (plan) | 94 | 26 | 28% | 25 | 14 |
| sonnet-high and sol-r | | 20 | 10 | 50% | 11 | 7 |
| all four | | 15 | 7 | 47% | 9 | 6 |

| Shown | Findings | Real | Share real | Bugs | Critical + high (of 50 found) |
|---|---|---|---|---|---|
| FAIL or both line-pass reviewers | 91 | 60 | 66% | 60 | 38 |
| ... or sol-r's vote | 128 | 74 | 58% | 73 | 45 |
| ... or sonnet-high's vote | 159 | 83 | 52% | 80 | 48 |
| ... or opus-high's vote | 163 | 81 | 50% | 79 | 46 |
| ... or fable-high's vote | 185 | 86 | 46% | 83 | 50 |
| everything | 267 | 94 | 35% | 89 | 50 |

- No reviewer reached the bar. Every one clears the 10 bugs; none reaches half real. A vote about doubles a leftover's chance of matching (19% to 28-38%), where the second line-pass reviewer's agreement took it from 25% to 85%.
- The leftovers hold 32 bugs here, not the 29 that "everything minus the bar" gives: three are also reported by a finding in the bar.
- sol-r is the most selective and the cheapest: 37 more findings for 13 more bugs and 7 more critical or high. The larger reviewers vote for more leftovers at a lower share.
- Inside the bar a vote also orders findings: voted ones match 71-75%, unvoted 41-57%.
- Matching cost $0.32 for 194 calls. One stored run per reviewer; the bar was not moved afterwards. Not measured: whether the voted leftovers that match no golden comment are true.
