---
docType: reference
project: squadron
dateCreated: 20261113
dateUpdated: 20261229
status: draft
---

# Code review recall: consolidated results

Every results table and comparison from the review-recall benchmark, in one place. Method and how to run things: [review-recall-runbook.md](../review-recall-runbook.md). Cases: [review-recall-cases.md](../review-recall-cases.md). Newest batches go at the bottom of the relevant section here, not in the runbook.

## Which model each name means

**Model names.** Claude models are written as the model id and the effort they were run with, `claude-opus-5-5 (high)`, not the squadron alias: an alias moves to the next model, a result does not. In running text a bare haiku, sonnet, opus or fable means claude-haiku-5-5, claude-sonnet-5-5, claude-opus-5-5 or claude-fable-5-2. The other names in these tables are the aliases of the time and mean only what this table says, whatever the alias points at now. Default effort means none was sent. Result folders and file names keep the alias they were run under; each raw review file records its model, effort and profile.

| Name | Model | Effort | Profile |
|---|---|---|---|
| sol | `gpt-6.1-sol` | default | openai-oauth |
| sol-high | `gpt-6.1-sol` | high | openai-oauth |
| sol-r | `openai/gpt-6.1-sol` | default | openrouter |
| luna | `gpt-6-luna` | default | openai-oauth |
| luna-xhigh | `gpt-6-luna` | xhigh | openai-oauth |
| luna-r | `openai/gpt-6-luna` | default | openrouter |
| luna-r-high | `openai/gpt-6-luna` | high | openrouter |
| luna-r-xhigh | `openai/gpt-6-luna` | xhigh | openrouter |
| terra | `gpt-6.1-terra` | default | openai-oauth |
| terra-r | `openai/gpt-6.1-terra` | default | openrouter |
| deepseek4-flash | `deepseek/deepseek-v4.1-flash` | default | openrouter |
| deepseek4-flash (1214 build) | `deepseek/deepseek-v4.1-flash-1214` | default | openrouter |
| muse-ember | `meta/muse-ember-1.1` | default | openrouter |
| minimax | `minimax/minimax-m3` | default | openrouter |
| minimax31-flash | `minimax/minimax-m3.1-flash` | default | openrouter |
| kimi3 | `moonshotai/kimi-k3.1-pro` | default | openrouter |
| qwen38 | `qwen/qwen3.8-2.4t-a95b` | default | openrouter |
| qwen38-27b | `qwen/qwen3.8-27b` | default | openrouter |
| qwen38-flash | `qwen/qwen3.8-flash` | default | openrouter |
| qwen38-max | `qwen/qwen3.8-max-0902` | default | openrouter |
| hy4 | `tencent/hy4` | default | openrouter |
| hy4-flash | `tencent/hy4-flash` | default | openrouter |
| mimo | `xiaomi/mimo-v2.6-pro` | default | openrouter |
| mimo-flash | `xiaomi/mimo-v2.6-flash` | default | openrouter |
| glm52 | `z-ai/glm-5.2` | default | openrouter |
| glm53 | `z-ai/glm-5.3` | default | openrouter |
| glm-flash | `z-ai/glm-5.3-flash` | default | openrouter |

## How to read the numbers

- **Known-bug recall** (and "known kept" for combs) is graded by the fix commits, so it does not depend on agent judgment. It is the column to trust most.
- **Precision and REAL/noise columns** are agent grades (REAL, MINOR, FALSE, PREEXISTING, UNSURE), checked by a person on only two findings so far. Treat them as first-pass.
- **Run counts:** one run per config unless a section says otherwise. A difference of one or two findings is noise.
- **Comb terms:** REAL kept = REAL findings the comb kept, out of all REAL. Noise dropped = non-REAL findings the comb dropped, out of all non-REAL. Precision after = REAL kept / all kept. Known kept = known bugs kept.
- **Cost bases:** `sub` = what the SDK reports on a Claude subscription (API-equivalent, not a charge). `Codex plan` = no per-call cost. `alias_pricing` = computed from our price table on OpenRouter calls (not billed).
- **Regenerate:** `20261113-comb/comb.py score` (comb tables), `20261113-grid3/precision/score.py` (grid 3 tables), `20261112-grid2/precision/report.py` (grid 2 precision).

## 1. Recall, grid 2 (10 cases, 14 known bugs, 3 runs per config)

Source: 30 runs with 14 bugs. Hits on trading-ui-103's latent bug (found by every config) are shown with and without it.

| Config | Bug-hits of 42 | Without u103 (of 39) | Runs with a hit (of 30) | Median tool calls | Cost/run | Time/run (median) | Verdicts |
|---|---|---|---|---|---|---|---|
| claude-haiku-5-5 (xhigh, sdk) | 16 | 13 | 14 | 34 | $0.62 sub | 368 s | 16 FAIL, 14 CONCERNS |
| sol (codex) | 12 | 9 | 12 | not counted | $0.02 | 97 s | 26 FAIL, 4 CONCERNS |
| claude-sonnet-5-5 (high, sdk) | 7 | 4 | 7 | 9.5 | $0.57 sub | 68 s | 27 CONCERNS, 2 FAIL, 1 PASS |
| deepseek4-flash | 6 | 3 | 6 | 38 | $0.13 | 720 s | 24 CONCERNS, 4 FAIL, 2 PASS |
| luna (codex) | 6 | 4 | 6 | not counted | $0.001 | 37 s | 29 CONCERNS, 1 FAIL |
| claude-sonnet-5-5 (default effort, no tools, sdk) | 5 | 2 | 5 | 0 | $0.50 sub | 43 s | 30 CONCERNS |
| claude-sonnet-5-5 (default effort, sdk) | 4 | 1 | 4 | 2 | $0.52 sub | 28 s | 28 CONCERNS, 2 PASS |

Notes:
- claude-haiku-5-5 (xhigh) found both 307 bugs (the nested `phases` payload, and the `estimate_only` verdict 3 of 3) by reading the producer, the check the verification prompt asked for. It also found 921's blocking `mt-run` 3 of 3, and 921 B1 and a122 B2.
- sol was second: 921's blocking `mt-run` 3 of 3 and squadron-932's early dispatch end 3 of 3. luna found amoeba-122 B2 and the 921 seed floor once each.
- Nobody found 175's running-total cost, 188's inclusive candle window, 197's merged-slice check, or amoeba-122's `-p slice=N` argv (0 of 21 runs each).
- Sonnet with no tools found almost as much as sonnet with tools (5 vs 4).
- sol and claude-haiku-5-5 (xhigh) issue FAIL often (26 and 16 of 30). High recall with many FAILs is not yet shown to be better.

## 2. Precision, grid 2 (560 CONCERN/FAIL findings, 221 distinct issues, agent grades)

Grades: `review-recall-results/20261112-grid2/precision/BRIEF.md`. Human check file: `precision/REVIEW.md` (not yet done).

| Config | Findings | REAL | MINOR | FALSE | Precision | REAL per run | FAIL justified |
|---|---|---|---|---|---|---|---|
| claude-haiku-5-5 (xhigh) | 235 | 57 | 166 | 2 | 24% | 1.9 | 13 of 23 |
| sol | 91 | 72 | 18 | 0 | 79% | 2.4 | 30 of 50 |
| claude-sonnet-5-5 (high) | 128 | 24 | 103 | 1 | 19% | 0.8 | 2 of 3 |
| claude-sonnet-5-5 (default effort) | 106 | 13 | 87 | 4 | 12% | 0.4 | 0 of 0 |

Notes:
- Almost nothing is FALSE (7 of 560). The noise is MINOR: true but low value.
- sol has the fewest findings and the most REAL ones. It found 41 REAL issues in total, 14 of them alone.
- Spot checks by me against the code: 227-I12 (fixed later in `94beba1b`) and 175-I19. Both held.

## 3. Grid 3, original 10 cases, run 1 (14 known bugs)

Precision is agent-graded; known bugs are fix-commit graded. Cost column is per review; basis in the last column.

| Config | Findings | Precision | Distinct REAL | Known bugs hit | Cost/review | Basis |
|---|---|---|---|---|---|---|
| claude-haiku-5-5 (xhigh) | 73 | 26% | 19 | 6 | $0.53 | sub |
| sol (codex) | 31 | 81% | 25 | 5 | n/a | Codex plan |
| **sol-r** | **32** | **53%** | **17** | **3** | **$0.24** | alias_pricing |
| sol-high (codex) | 32 | 75% | 24 | 2 | n/a | Codex plan |
| hy4 | 66 | 20% | 13 | 4 | $0.35 | alias_pricing |
| luna-r-high | 31 | 42% | 13 | 3 | $0.04 | alias_pricing |
| luna-r-xhigh | 32 | 34% | 11 | 3 | $0.06 | alias_pricing |
| minimax31-flash | 56 | 14% | 7 | 2 | $0.06 | alias_pricing |
| claude-sonnet-5-5 (high) | 38 | 16% | 6 | 2 | $0.52 | sub |
| luna-xhigh (codex) | 15 | 33% | 5 | 2 | n/a | Codex plan |
| deepseek4-flash | 24 | 38% | 9 | 1 | $0.12 | alias_pricing |
| claude-sonnet-5-5 (default effort) | 39 | 10% | 4 | 1 | $0.50 | sub |
| sol-xhigh (codex) | 4 | 100% | 4 | 1 | n/a | Codex plan |

Notes:
- sol-r (OpenRouter, same model as Codex sol) came in well below Codex sol on this run: 53% vs 81% precision, 3 vs 5 known bugs. One run; provenance or effort may explain it, not checked.
- luna at xhigh is not claude-haiku-5-5 (xhigh) (3 vs 6 known bugs in grid 2). luna-r-high beats luna-r-xhigh. Effort high did not help sol (2 vs 5 known).
- sol-xhigh has one review (307, run 1). Too few to rank.
- minimax31-flash has the highest FALSE rate: 21% of its findings.
- The cost column is recomputed from saved outputs for rows marked alias_pricing, and from the earlier notes for sub rows.

## 4. Grid 3, new 7 cases, run 1 (7 known bugs)

Context-forge and trading-engine cases. sol and sol-high now cover all 7 cases (graded 2026-11-14, section 13); luna and luna-xhigh are still partial.

| Config | Cases with findings | Findings | Precision | Distinct REAL | Known bugs hit |
|---|---|---|---|---|---|
| sol (codex) | 7 | 15 | 53% | 8 | 2 |
| minimax31-flash | 7 | 24 | 29% | 7 | 2 |
| claude-haiku-5-5 (xhigh) | 7 | 31 | 19% | 6 | 2 |
| sol-high (codex) | 7 | 15 | 53% | 8 | 1 |
| hy4 | 7 | 33 | 24% | 7 | 1 |
| claude-sonnet-5-5 (high) | 7 | 16 | 12% | 2 | 1 |
| luna (codex) | 1 | 1 | 100% | 1 | 1 |
| luna-r-xhigh | 6 | 11 | 36% | 4 | 0 |
| luna-r-high | 6 | 10 | 40% | 4 | 0 |
| luna-r | 6 | 6 | 50% | 3 | 0 |
| luna-xhigh (codex) | 3 | 3 | 67% | 2 | 0 |
| qwen38-27b | 5 | 7 | 14% | 1 | 0 |
| claude-sonnet-5-5 (default effort) | 5 | 14 | 0% | 0 | 0 |

5 of 7 known bugs were found by someone. sol found context-forge-e984cea3's fence bug, and the sol family got a partial hit on cf5e840c B1, counted (see section 13). qwen38-27b finds about one finding per review and is weak as a reviewer.

## 5. Comb test (run 1 of 4 reviewers, 40 reviews, 54 REAL, 14 known bugs)

A comb reads one finished review's CONCERN/FAIL findings plus the code at head and marks each KEEP or DROP. Prompt and harness: section 9. Inputs: claude-haiku-5-5 (xhigh), sol, claude-sonnet-5-5 (high) and sonnet on all 10 original cases.

Aggregated over all four reviewers:

| Comb | Calls | REAL kept | Noise dropped | Precision after | Known kept | Cost | Mean s/call |
|---|---|---|---|---|---|---|---|
| claude-opus-5-5 (high) | 40 | 49/54 (91%) | 118/127 (93%) | 49/58 (84%) | 14/14 | $10.45 sub | 38 |
| luna-r | 40 | 54/54 (100%) | 86/127 (68%) | 54/95 (57%) | 14/14 | $0.22 | 36 |
| luna-r-high | 40 | 54/54 (100%) | 84/127 (66%) | 54/97 (56%) | 14/14 | $0.30 | 64 |
| claude-opus-5-5 (medium) | 40 | 47/54 (87%) | 116/127 (91%) | 47/58 (81%) | 13/14 | $11.72 sub | 30 |
| qwen38-27b | 40 | 51/54 (94%) | 106/127 (83%) | 51/72 (71%) | 13/14 | $5.94 | 351 |
| claude-haiku-5-5 (xhigh) | 40 | 52/54 (96%) | 100/127 (79%) | 52/79 (66%) | 12/14 | $1.01 sub | 72 |
| terra-r | 40 | 51/54 (94%) | 106/127 (83%) | 51/72 (71%) | 11/14 | $1.96 | 21 |
| sol-r | 40 | 50/54 (93%) | 109/127 (86%) | 50/68 (74%) | 11/14 | $3.01 | 20 |
| sol | 40 | 50/54 (93%) | 114/127 (90%) | 50/63 (79%) | 10/14 | Codex plan | 40 |
| sol-high | 40 | 49/54 (91%) | 110/127 (87%) | 49/66 (74%) | 10/14 | Codex plan | 49 |
| claude-sonnet-5-5 (high) | 40 | 40/54 (74%) | 120/127 (94%) | 40/47 (85%) | 8/14 | $6.74 sub | 29 |
| luna-r, then claude-opus-5-5 (high) (two-stage) | 40 | 47/54 (87%) | 121/127 (95%) | 47/53 (89%) | 12/14 | see note | 35 |

Notes:
- The two-stage row's cost ($28.96) is higher than claude-opus-5-5 (high) alone ($10.45) on fewer findings. Not explained; do not use it until checked.
- Mean s/call is the mean over calls, not the median the earlier table used.
- Codex rows have no per-call cost.
- Only claude-opus-5-5 (high) is both safe (all known bugs kept) and clean. luna is safe and nearly free but keeps a third of the noise.
- claude-sonnet-5-5 (high), the usual interactive comb, drops a quarter of the real issues and 6 of 14 known bugs.
- The sol family drops known bugs on both Codex and OpenRouter, so it is the model, not the harness.
- Effort high did not help sol or luna as a comb.

Per reviewer: each cell is kept findings, precision after, known bugs kept.

| Comb | claude-haiku-5-5 (xhigh) (raw 73, 19 REAL, 26%, 6 known) | sol (raw 31, 25 REAL, 81%, 5 known) | claude-sonnet-5-5 (high) (raw 38, 6 REAL, 16%, 2 known) | claude-sonnet-5-5 (default effort) (raw 39, 4 REAL, 10%, 1 known) |
|---|---|---|---|---|
| claude-haiku-5-5 (xhigh) | 32, 56%, 5 | 26, 92%, 4 | 12, 50%, 2 | 9, 44%, 1 |
| luna-r | 36, 53%, 6 | 29, 86%, 5 | 17, 35%, 2 | 13, 31%, 1 |
| luna-r, then claude-opus-5-5 (high) | 20, 85%, 5 | 23, 96%, 4 | 7, 71%, 2 | 3, 100%, 1 |
| luna-r-high | 37, 51%, 6 | 30, 83%, 5 | 16, 38%, 2 | 14, 29%, 1 |
| claude-opus-5-5 (high) | 21, 86%, 6 | 24, 92%, 5 | 10, 60%, 2 | 3, 100%, 1 |
| claude-opus-5-5 (medium) | 20, 80%, 6 | 23, 96%, 5 | 9, 56%, 1 | 6, 67%, 1 |
| qwen38-27b | 25, 76%, 6 | 28, 86%, 4 | 12, 42%, 2 | 7, 43%, 1 |
| sol | 22, 73%, 3 | 27, 93%, 5 | 7, 71%, 1 | 7, 57%, 1 |
| sol-high | 23, 65%, 3 | 28, 89%, 5 | 7, 71%, 1 | 8, 50%, 1 |
| sol-r | 24, 67%, 4 | 28, 89%, 5 | 7, 71%, 1 | 9, 44%, 1 |
| claude-sonnet-5-5 (high) | 19, 79%, 5 | 20, 100%, 3 | 4, 75%, 0 | 4, 50%, 0 |
| terra-r | 26, 65%, 4 | 27, 93%, 5 | 10, 50%, 1 | 9, 44%, 1 |

Best pipeline so far (both single runs): claude-haiku-5-5 (xhigh) review, then claude-opus-5-5 (high) comb: 73 findings at 26% become 21 at 86%, all 6 known bugs kept. Two-stage luna-r then claude-opus-5-5 (high): 89% precision, 12 of 14 known.

## 6. Qwen38-27b as a comb, detail

- 40 of 40 reviews. One call (188, claude-sonnet-5-5 (high)) hit an upstream idle timeout and was rerun.
- Mean seconds per call: 275 to 439 across the four reviewers, against 17 to 92 for the other combs.
- Its reviews came through the squadron review recovery path on every call (section 9); decisions come from the first reply.

## 7. Costs and time, summary

- SDK (`sub`) figures are what the SDK reports on a subscription. They are not charges.
- OpenRouter figures are from our price table. OpenRouter balance and the monthly key cap are in section 10.
- Codex figures are plan-based. A Codex ChatGPT window covered about 37 reviews before "workspace out of credits".
- Seven claude-haiku-5-5 (xhigh) reviews moved the Claude 5-hour meter about one point. The long interactive session was the largest Claude cost.
- Grading cost: batch 1 (one agent per case, 135 findings) about 840k agent tokens, about 6k per finding. Batch 2 (5 agents, about 285 findings) about 660k, about 2.3k per finding.
- OpenRouter cache hits were 81 to 89% already. Output and reasoning are about 64% of cost.
- Batch variants (about 50% off, asynchronous up to 24 hours) fit single-shot jobs only: no-tools reviews, combs with code pasted in, grading. Tool-using reviews do not fit. Squadron has no batch support.

## 8. Known limits

- Precision is agent-graded. Two findings have been checked by hand.
- One run per config for most rows. Runs 2 and 3 exist only for grid 2 precision and the grid 3 original cases in part.
- The comb test uses run 1 of each reviewer.
- Codex rows are incomplete except the sol family (runs 1 to 3, section 13); luna Codex rows are partial. Codex credits ran out.
- Squadron's review recovery misfires on comb output (section 9). The fix is uncommitted.
- Two costs do not add up and are unexplained: the two-stage comb row above, and the ~$0.03 vs $0.04 difference for luna-r-high between the earlier notes and the recomputed cost.

## 9. The comb prompt

- **File:** `review-recall-results/20261113-comb/comb.yaml`. Committed once in `9bc108a6`.
- **What it asks:** for each finding, read the code it cites and answer KEEP or DROP. KEEP only if the claim is correct and describes a defect in changed code that would cause wrong behavior, a crash, wrong data, a hang, a security hole or a silent failure path, and should be fixed before merge. DROP for everything else: wrong claims, style, naming, docs, hardening against inputs that cannot arrive, performance points with no real effect, and code the change did not touch.
- **Output:** one line per finding, `<finding-id>: KEEP|DROP — reason`. Read-only tools: read_file, list_files, grep.
- **Status:** a first version written in this session. It has one committed revision and no tuning, and it has not been compared against any other prompt.
- **Not your interactive comb prompt.** I could not find your interactive comb prompt anywhere in the repo or in your skills and commands. If it exists somewhere, the two should be diffed.
- **Uncommitted changes today:**
  - `comb.yaml` sets `output: decisions`.
  - `comb.py` gives any finding with no verdict an explicit DROP with the reason "no verdict from comb; default DROP". No existing output hit this path.
  - Squadron: a template `output` field. `decisions` skips the review recovery turn, which otherwise ran on every comb call (recovery turn used in 40 of 40 for most configs). Review templates default to `review` and are unchanged. Tests pass in `tests/review`, 1341 passed and 2 skipped. Pyright shows 16 errors in the touched test files, all on lines not written in this change.
- **Not yet verified:** that the first-verdict-wins rule means the recovery turn never changed a decision. I have not diffed turn one against turn two.

## 10. Open items

- Grid 3 original cases: runs 2 and 3 for the configs in section 3, except the sol family (graded, section 13). The grading step needs an agent, so pass several cases per agent.
- Codex runs when a window is fresh. Most of `jobs-codex.txt` is unfinished.
- Qwen as a reviewer is weak. Qwen as a comb is credible on haiku's output (6 of 6 known bugs kept) but slow.
- Check the two-stage cost row before quoting it.
- Human check of grid 2 grades: `precision/REVIEW.md`, REAL and FALSE first.
- Push decision. Nothing is pushed; `main` is about 20 commits ahead.
- Raise the monthly cap on the OpenRouter key before the expensive screen (about $54 left of $100 at last check).

## 11. Grader check, 30-item sample (2026-11-14)

**Sample:** 30 issues from the grid 2 precision pass, stratified (REAL 12, MINOR 6, FALSE 7, PREEXISTING 3, UNSURE 2). Not a random sample. Regrades were Sonnet at medium and high effort, given the finding text only, with no earlier grade.

**Agreement:**
- Sonnet high matches the original grades on 25 of 30. Sonnet medium matches on 21 of 30.
- The two regrades agree with each other on 23 of 30.
- Ten items split the graders. Of those, code settles six and four are judgement calls (225-I4, 225-I1, 175-I3, 197-I15).

**Decision errors, from checking the code:**
- Sonnet medium read the tick universe as one product (225-I1 graded MINOR). It also got four settled items wrong: 197-I19, 197-I22, 188-I13, u103-I3.
- Sonnet high matched every settled answer it covered.
- The sorting agent called 197-I15 new code, but the call already existed in base. It also framed 175-I24 as a missing-test point, when the claim is a misroute that doesn't happen.
- 175-I3 is PREEXISTING: the test predates the change and the diff doesn't touch its assertions.

**Human labels so far** (judgement items plus a few settled ones): 175-I17 MINOR, 175-I24 FALSE, 197-I19 REAL, 225-I1 REAL, 225-I4 REAL. 175-I17 is contested: the sorting agent called it REAL because a hand-edited file can reach it.

**Not an accuracy measure.** The ten disputed items were chosen for disagreement, so they can't give overall grader accuracy. Scoring them would show how graders handle contested cases.

**Next, for an accuracy comparison:** a random sample across all graded items, with code-settled answers where the code decides. Compare Sonnet high against Opus and others. Opus needs your go-ahead.

## 12. Random batches of graded issues (2026-11-13)

**Method:** four seeded random batches of ten issues, drawn from the 221 grid 2 graded issues without replacement. Each batch went to one Sonnet high agent with the finding text only, no earlier grade. The agent settled an item from the code and the base-to-head diff, or escalated it. Each batch used about 130k to 150k subagent tokens, roughly 1% of the session meter.

**Settled items:** 33 of 40. Of those, 30 match the original pass.
- Batch 1: 8 of 10 agree. 175-I17 and 921-I9 differ.
- Batch 2: 6 of 6 agree.
- Batch 3: 8 of 9 agree. 197-I15 differs.
- Batch 4: 8 of 8 agree.

**Escalations resolved:** 197-I1 agrees with the original (REAL). 227-I5 agrees (MINOR). a122-I13 differs: the sorter says MINOR, because `journal_issue` refuses an entry without a `run_id`, so the claimed crash can't happen; the original said REAL.

**Still open, with the grades that depend on them:**
- **197-I15, ruled REAL:** a changed line with a pre-existing defect is REAL, because the change touched it. The original PREEXISTING grade is wrong under this rule.
- **307-I1, ruled REAL:** a defect in a new mode is REAL, even when it repeats an existing mismatch. PREEXISTING applies only to code the change neither added nor touched.
- **197-I14, decided:** plain `sq run --resume` after a halted batch is not a supported recovery. Item resume is the recovery. Graded MINOR: the state problem is real, but it only shows on a path nobody should use.
- **921-I5, decided:** the cutover runs unattended. The repair runs as `manta-trading` via `sudo -u`, not root. Graded REAL. Needs a narrow sudoers alias on the host and in trading-data before the cutover.
- **225-I11:** the config says mypy, and CI runs no type checker. Whether the original FALSE holds still needs a mypy run.
- **921-I9, decided:** REAL. The freshness probe compares the refresh's finish time with the newest bar's `created_at`, so a bar written during a refresh can read as fresh when the refresh never saw it. Every mass check read is a minimum, so the result is a wrong FAIL, not a false PASS. Fix: compare against the refresh's start time (`last_run_started_at`). Original MINOR grade left in the data; this adjudication overrides it.

**Batches 5 and 6 (added 2026-11-13):** two more seeded batches of ten, same method (Sonnet high, finding text only, no earlier grade). All 20 settled, none escalated. 19 agree with the original pass. The one disagreement is 307-I4: the original says REAL, the sorter says MINOR (loose attribution in a failure message; the failure itself fires correctly). Decided REAL: the over-session listing is wrong data, not a message. Subagent cost: batch 5 115,688 tokens, batch 6 122,632. Across all six batches: 53 settled, 49 agree (92%). **Opus, same 60 items** (batches 1–6, same brief, no earlier grades): 60 of 60 settled. Opus agrees with the original on 56 of 60 (93%). Opus and Sonnet high agree on 49 of 53 items both settled. Opus disagrees with the original on 921-I9 (Opus REAL), a122-I13 (Opus MINOR), a122-I15 (Opus REAL), and 197-I14 (Opus REAL, against the decision above).

**Decided since:** 197-I14 (plain resume after a halt is not a supported recovery; graded MINOR, `197-graded.json` updated). 225-I11 checked: `mypy` passes on `status_reads.py` at head, and the project has no pyright config, so the original FALSE holds.

## 13. Sol family, all runs (2026-11-14)

**Method:** 160 CONCERN/FAIL findings from `sol`, `sol-high` and `sol-xhigh` reviews that no earlier grading covered (runs 2 and 3 of the original cases, plus all runs of the 7 new cases). Six Sonnet agents (about 540k subagent tokens in all), finding text only, each matching findings to existing issues or grading new ones. Brief: `20261113-grid3/precision/BRIEF-SOL.md`. Output: `precision/{case}-graded-sol.json`. Table: `20261113-grid3/precision/score.py`. Agent grades, not hand-checked.

**Result:** 136 of 160 findings matched issues already graded. 24 findings fell into 11 new issues: 3 REAL, 6 MINOR, 1 PREEXISTING, 1 FALSE. Repeat runs found almost nothing new.

All runs, per config:

| Config | Case set | Reviews | Findings | REAL | MINOR | FALSE | PREEXISTING | Precision | Distinct REAL | Known bugs hit |
|---|---|---|---|---|---|---|---|---|---|---|
| sol | original (14 known) | 30 | 91 | 72 | 18 | 0 | 1 | 79% | 31 | 5 |
| sol-high | original (14 known) | 30 | 100 | 73 | 25 | 2 | 0 | 73% | 33 | 4 |
| sol-xhigh | original (14 known) | 1 | 4 | 4 | 0 | 0 | 0 | 100% | 4 | 1 |
| sol | new (7 known) | 21 | 46 | 25 | 17 | 0 | 4 | 54% | 10 | 3 |
| sol-high | new (7 known) | 21 | 50 | 27 | 19 | 0 | 4 | 54% | 11 | 3 |

Notes:
- sol finds the same 5 known bugs on the original cases in run 1 and across all 3 runs. sol-high goes from 2 (run 1) to 4 across 3 runs, so repeats help sol-high and not sol.
- Precision on the new cases (54%) is well below the original cases (73 to 79%). Four PREEXISTING findings per config on the new cases, at most one on the original.
- Known bugs on the new cases: both configs hit 3 of 7 (cf5e840c B1 partial, below), including context-forge-e984cea3 (fence detection; sol 3 of 3 runs, sol-high 2 of 3) and cfe9597a B1. Both miss cfafd8f7 B1 (`gateByReadiness` throw) and teccae5e B1.
- cf5e840c B1 (state persisted `in_progress` before `renderFacts` throws): partial hit, **counted** (PM decision 2026-11-14, may be tightened later). sol runs 2 and 3 and sol-high run 1 point at the exact lines and say the failure comes after state was persisted, but propose only wrapping the error in `AdoptionError`, which leaves `in_progress` on disk. Graded as `cf5e840c-S2` (REAL, low confidence, known B1). The other N2 findings from other configs are about malformed TOML or guide reads and are not hits.
- New REAL issues: cfe984ce-S1 (the fence bug, known), cf5e840c-S2 (the counted partial B1 hit) and 307-S1 (stale stored dataset edge refuses the cutover with a misleading message; low confidence, not verified).
- sol-xhigh is one review. Not ranked.

## 14. Design review, first pass (2026-11-15)

**Method:** 9 cases from `../design-review-recall-cases.md` (8 slice designs and the 426 task breakdown), 25 known flaws. Each case was exported at its reviewed commit into a scratch repo with no history and no saved reviews. `sq review slice` (or `tasks`) ran with read tools against the parent document, once per model. Outputs, scripts and the graded hits: `20261115-design/` (`hits.json`). Hits were graded by reading each finding against the flaw list, by the same person who knew which model wrote it.

| Model | Flaws found (of 25) | Needing code (of 11) | Document alone (of 12) | Concern and fail findings | Cost for 9 reviews | Median time |
|---|---|---|---|---|---|---|
| claude-haiku-5-5 (xhigh) | 6 | 4 | 2 | 79 | $3.09 sub | 273 s |
| claude-opus-5-5 (high) | 5 | 3 | 2 | 30 | $10.20 sub | 96 s |
| claude-sonnet-5-5 (high) | 2 | 0 | 2 | 43 | $5.23 sub | 69 s |
| sol | 2 | 0 | 2 | 31 | $0.21 | 56 s |

Notes:
- Found by any model: 8 of 25. claude-haiku-5-5 (xhigh) with sol, or claude-haiku-5-5 (xhigh) with claude-opus-5-5 (high), reach 7. Nobody found the two uncompletable tasks in the 426 breakdown.
- Only claude-haiku-5-5 (xhigh) and claude-opus-5-5 (high) found flaws that need the code. They also made the most tool calls.
- sol found one flaw nobody else did (425's rules hash inside a one-per-benchmark identity).
- **Selection bias:** sonnet was the original reviewer of the six 42x designs, and haiku of the 426 task file. Those documents were committed after their review findings were addressed, so the flaws left in them are ones the original reviewer did not get fixed. On the two cases neither model first reviewed (915 and 302, 3 flaws): claude-haiku-5-5 (xhigh) 3, claude-opus-5-5 (high) 2, claude-sonnet-5-5 (high) 0, sol 0.
- One run per model, 9 cases, six of them from one initiative. Precision is not graded.

## 15. Design review, 3 runs, six Claude configs (2026-11-16)

**Method:** the same 9 cases and 25 flaws as section 14, `sq review` with read tools, 6 configs × 3 runs = 162 reviews (run 1 of claude-haiku-5-5 (xhigh), claude-opus-5-5 (high) and claude-sonnet-5-5 (high) reused from section 14; the other 135 new). Scripts, outputs and logs: `20261115-design/` (`run.sh`, `jobs.txt`, `out/`). Grading: nine Sonnet agents, one per case, blind (model names stripped, order shuffled, seed 20261116); each matched findings against that case's VALID flaws. Blind inputs, per-case `hits.json`, `map.json` (review id to config) and `score.py`: `20261115-design/grade/`. Agent grades, not hand-checked.

| Config | Flaws found per run (of 25) | Found in any of 3 runs | Cost/run | Median time |
|---|---|---|---|---|
| claude-haiku-5-5 (xhigh) | 5.3 (6, 4, 6) | 11 | $0.34 sub | 314 s |
| claude-opus-5-5 (high) | 5.3 (6, 4, 6) | 9 | $0.96 sub | 108 s |
| claude-fable-5-2 (medium) | 4.3 (5, 5, 3) | 7 | $2.10 sub | 104 s |
| claude-opus-5-5 (medium) | 4.0 (4, 3, 5) | 6 | $0.79 sub | 76 s |
| claude-sonnet-5-5 (high) | 2.7 (2, 3, 3) | 4 | $0.48 sub | 74 s |
| claude-sonnet-5-5 (medium) | 2.3 (2, 3, 2) | 3 | $0.39 sub | 50 s |

Notes:
- 16 of 25 flaws were found by at least one run; 9 by none, including both uncompletable tasks in 426-tasks (0 of 18 reviews).
- Pairs, run 1 each / 3 runs each: claude-haiku-5-5 (xhigh) + claude-opus-5-5 (high) 8 / 14; claude-haiku-5-5 (xhigh) + claude-fable-5-2 (medium) 8 / 11; claude-opus-5-5 (high) + claude-fable-5-2 (medium) 9 / 10. All six configs: 11 / 16.
- Flaws found by exactly one config: claude-haiku-5-5 (xhigh) 4, claude-opus-5-5 (high) 3, claude-opus-5-5 (medium) 1. Fable found none alone.
- Effort matters for opus (high 5.3 against medium 4.0 per run) and not for sonnet.
- Two flaws were found by almost every review (425 F3 by 17 of 18, 426 F5 by 18 of 18). Without them the table would separate less.
- Selection bias from section 14 still applies: sonnet-5-5 originally reviewed the six 42x designs, so it is measured on flaws it did not get fixed.
- Slice designs and one task breakdown only. No architecture documents.
- claude-haiku-5-5 (xhigh) and claude-opus-5-5 (high) differ within noise; both are clearly above sonnet.

## 16. Design review on mined cases, 6 configs (2026-11-17)

**Method:** 43 cases with 82 VALID flaws mined from squadron, context-forge and migratory review history (19 arch, 32 slice, 31 tasks). Case sources: `design-review-recall-cases-2.md`, `-3.md`, `-context-forge.md`, `-migratory.md` in `reference/`; each case is the document at the commit that held it, exported to `wt/<case>` (scratch, not committed). `sq review` with read tools. Run 1: 6 configs × 43 = 258 reviews. Runs 2 and 3: claude-haiku-5-5 (xhigh), claude-opus-5-5 (high), claude-opus-5-5 (medium), claude-fable-5-2 (medium) × 43 × 2 = 344 reviews (sonnet dropped after run 1). Scripts, outputs, logs: `20261116-mined/` (`run.sh`, `jobs.txt`, `jobs2.txt`, `out/`, `logs/`). Grading: 86 Sonnet agents, one per case per set, blind (names stripped, order shuffled, seeds 20261116 and 20261117). Inputs, `hits.json`, `map.json`: `20261116-mined/grade/` (run 1) and `grade2/` (runs 2 and 3). Combined table: `score_all.py`. Agent grades, not hand-checked.

| Config | Per run (of 82) | Recall/run | Any of 3 runs | Arch (19) | Slice (32) | Tasks (31) |
|---|---|---|---|---|---|---|
| claude-fable-5-2 (medium) | 46.3 (43, 49, 47) | 57% | 55 | 12.7 | 14.0 | 19.7 |
| claude-haiku-5-5 (xhigh) | 43.7 (42-45) | 53% | **58** | 9.7 | **16.0** | 18.0 |
| claude-opus-5-5 (high) | 42.7 (39-45) | 52% | 53 | 11.7 | 13.7 | 17.3 |
| claude-opus-5-5 (medium) | 38.7 (37-42) | 47% | 49 | 10.7 | 10.3 | 17.7 |
| claude-sonnet-5-5 (high) (1 run) | 33 | 40% | 33 | 11 | 13 | 9 |
| claude-sonnet-5-5 (medium) (1 run) | 32 | 39% | 32 | 9 | 13 | 10 |

Per-kind columns are mean flaws found per run. Costs per review are in section 15 (claude-haiku-5-5 (xhigh) $0.34, claude-opus-5-5 (medium) $0.79, claude-opus-5-5 (high) $0.96, claude-fable-5-2 (medium) $2.10, sub).

Notes:
- 68 of 82 flaws found by at least one run; 14 by none. By kind: arch 18 of 19, slice 25 of 32, tasks 25 of 31.
- Union across all runs: claude-fable-5-2 (medium) + claude-haiku-5-5 (xhigh) 66; claude-haiku-5-5 (xhigh) + claude-opus-5-5 (high) 66; claude-fable-5-2 (medium) + claude-opus-5-5 (high) 62; the four repeated configs 68; all six 68. Adding claude-opus-5-5 (medium) or sonnet to fable + haiku adds nothing.
- Sonnet is far behind on tasks (9-10 per run against 17-20), level on slice, slightly behind on arch.
- Spread between runs of one config is 3-6 flaws, so claude-fable-5-2 (medium) against claude-haiku-5-5 (xhigh) per run (46.3 against 43.7) is within noise. Both sit above claude-opus-5-5 (medium).
- Disagrees with section 15 on claude-fable-5-2 (medium) (mid-pack there) and claude-opus-5-5 (high) (tied first there). Section 15 had 25 flaws on 9 cases and sonnet-5-5 had reviewed six of the designs; this set has 43 cases from three repos.
- 4 of the 43 cases come from response-edit pairs where the original review raised the flaws; the other 39 are flaws the original reviewer did not raise.
- Slice designs are the weakest case for every config (best union 66%).
- Recommendation from this data: claude-haiku-5-5 (xhigh) as the cheap default review, claude-fable-5-2 (medium) as a heavier second pass. Opus did not earn a place here.

## 17. Writers, and claude-fable-5-2 (high) as reviewer (2026-11-17)

### Writers (design and tasks, `sq replay`)

**Method:** `sq replay run` regenerates a slice's design or task breakdown in a sandbox under each producer config; reviewer fixed at claude-haiku-5-5 (xhigh), `--max-revisions 1`; `sq replay judge` with claude-opus-5-5 (high) judges each pair of first drafts and the original in both orders. Scripts, logs, jobs and the saved report: `20261117-writers/` (`run.sh`, `stagger.sh`, `report-2026-11-17.txt`). The replay records themselves are in `~/.config/squadron/runs/replay-*.json`. Design: slices 924, 926, 929, 930, 931. Tasks: slices 924, 929, 930, 934. Slices were chosen from finished slices outside the review cases. Cost is API-equivalent on subscription.

Design (19 pairs per config):

| Writer | W-L-T | Strength | Cost/draft | Time |
|---|---|---|---|---|
| claude-fable-5-2 (medium) | 14-2-3 | 4.57 | $4.88 | 16 min |
| claude-opus-5-5 (high) | 12-4-3 | 2.77 | $3.47 | 19 min |
| original | 9-7-3 | 1.38 | | |
| claude-sonnet-5-5 (high) | 2-14-3 | 0.25 | $1.99 | 17 min |
| claude-haiku-5-5 (xhigh) | 2-12-2 | 0.23 | $0.95 | 21 min |

Tasks (11 pairs for claude-opus-5-5 (high) and original; fewer for the rest):

| Writer | W-L-T | Notes |
|---|---|---|
| claude-opus-5-5 (high) | 8-1-2 | 4 of 4 accepted |
| claude-fable-5-2 (medium) | 5-0-2 | only 2 drafts finished |
| claude-haiku-5-5 (xhigh) | 4-3-2 | 1 of 3 accepted |
| claude-sonnet-5-5 (high) | 1-5-0 | 1 of 3 failed outright |
| original | 1-10-0 | |

Notes:
- Position consistency 84% on design (39 of 46) and 86% on tasks (19 of 22).
- The judge model (claude-opus-5-5 (high)) is also a contestant, so its own wins may be inflated; claude-fable-5-2 (medium) still wins design.
- Tasks: the strength fit did not converge (several configs won nearly every pair); use the W-L-T column.
- Design: claude-haiku-5-5 (xhigh) and claude-sonnet-5-5 (high) lose to nearly everything and to the original. Haiku-xhigh is a good cheap reviewer (section 16) and a poor writer.
- Tasks: every Claude writer except claude-sonnet-5-5 (high) beat the original.
- Parallel `sq replay run` calls collide in context-forge's project registry (`cf init` ENOENT on rename); starting jobs 20 s apart avoids it. Replay refuses slices whose start commit has a non-empty `.gitmodules` (slices before 2026-09-24).
- A writer that ends its single revision round at FAIL is recorded as paused and counts against it.
- Small sample: 5 design slices and 4 task slices, one judge.

### claude-fable-5-2 (high) as reviewer

**Method:** the 43 mined cases of section 16, `sq review` with read tools, claude-fable-5-2 (high), 1 run. Graded blind with claude-fable-5-2 (medium) and claude-opus-5-5 (high) run 1 in the same batches as anchors (`20261116-mined/grade3/`, `score_fable_high.py`); 15 Sonnet agents, 3 cases each.

| Config | Flaws found (of 82) | Arch (19) | Slice (32) | Tasks (31) |
|---|---|---|---|---|
| claude-fable-5-2 (high) | 52 | 13 | 18 | 21 |
| claude-fable-5-2 (medium) | 49 | 14 | 14 | 21 |
| claude-opus-5-5 (high) | 43 | 12 | 14 | 17 |

- Anchor check: grading the same claude-fable-5-2 (medium) run again gave 49 (identical hits); claude-opus-5-5 (high) 43 against 44 earlier.
- claude-fable-5-2 (high) found 3 more than claude-fable-5-2 (medium) on one run, all of them slice flaws (18 against 14). The per-run spread of claude-fable-5-2 (medium) over 3 runs was 43-49, so this is inside run-to-run noise.
- One run only.

## 18. Comb on design review, claude-haiku-5-5 (xhigh) reviews (2026-11-17)

**Method:** a comb marks each CONCERN/FAIL finding of one finished review KEEP or DROP after reading the document and its parent in `wt/<case>` (prompt `20261116-mined/comb/design_comb.yaml`, adapted from section 9's code comb: KEEP means a contradiction with the document itself, its parent or the code, an omitted success criterion, or an uncompletable or unsafe task). claude-opus-5-5 (high) combed all 129 claude-haiku-5-5 (xhigh) reviews (43 cases × 3 runs). Harness, outputs and scoring: `20261116-mined/comb/` (`design_comb.py run|score`). A finding is real if it hit one of the 82 graded flaws; valid findings outside the 82 count as noise, so precision is a lower bound.

| Output | Findings | Real | Precision | Flaw hits (summed over runs) | Distinct flaws, any of 3 runs |
|---|---|---|---|---|---|
| claude-haiku-5-5 (xhigh) raw | 1393 | 125 | 9% | 127 | 58 |
| after claude-opus-5-5 (high) comb | 531 | 97 | 18% | 99 | 51 |

Notes:
- The comb drops 62% of findings, keeps 78% of the real ones, and loses 7 of the 58 distinct flaws (3 arch, 2 slice, 2 tasks).
- Per run, claude-haiku-5-5 (xhigh) finds 42.3 flaws raw and 33.0 after the comb.
- Cost $130 API-equivalent for 129 calls (about $1 each, 56 s mean), three times a claude-haiku-5-5 (xhigh) review ($0.34). The section 5 code comb cost $0.26 per call; design combs read whole documents.
- Section 5's claude-opus-5-5 (high) comb on code reviews kept 91% of real findings; on design reviews it keeps 78%.
- Decision (PM, 2026-11-17): no comb on design reviews; the claude-fable-5-2 (medium) and pooled combs were skipped as the haiku result gave no reason to expect a different answer. A cheaper comb model was not tried.
- Recommended design-review recipe from sections 16-18: claude-haiku-5-5 (xhigh) as the cheap default, claude-fable-5-2 (medium) as a heavier second pass, no comb.

## 19. Cheap OpenRouter models as design reviewers (2026-11-17)

**Method:** the 43 mined cases of section 16, `sq review` with read tools, run 1, for glm52, glm-flash, deepseek4-flash and minimax (172 reviews). claude-haiku-5-5 (xhigh) and claude-fable-5-2 (medium) run 1 were graded in the same batches as anchors. Blind grading as in section 16: 15 Sonnet agents, 3 cases each, names stripped, order shuffled (seed 20261119); brief `20261116-mined/grade4/BRIEF.md`, inputs, `hits.json`, `map.json` in `grade4/`, table `score_cheap.py`, runs `jobs4.txt`, `batch4.log`. Agent grades, not hand-checked. Costs are alias pricing for the OpenRouter models and provider-reported for the Claude anchors.

| Config | Flaws of 82 | Arch (of 19) | Slice (of 32) | Tasks (of 31) | Findings per review | Cost per review | Median time |
|---|---|---|---|---|---|---|---|
| claude-fable-5-2 (medium) (anchor) | 47 | 14 | 12 | 21 | 7.5 | $2.27 | 80 s |
| claude-haiku-5-5 (xhigh) (anchor) | 43 | 12 | 15 | 16 | 13.9 | $0.24 | 267 s |
| glm-flash | 37 | 8 | 19 | 10 | 5.3 | $0.06 | 323 s |
| deepseek4-flash | 33 | 7 | 13 | 13 | 7.3 | $0.06 | 340 s |
| glm52 | 19 | 7 | 10 | 2 | 3.0 | $0.08 | 57 s |
| minimax | 13 | 2 | 5 | 6 | 4.8 | $0.05 | 107 s |

Notes:
- The anchors reproduce section 16 (claude-fable-5-2 (medium) 47 against 46.3 per run, claude-haiku-5-5 (xhigh) 43 against 43.7), so the grading is steady.
- glm-flash finds 37 for a quarter of claude-haiku-5-5 (xhigh)'s cost. It is the best of all six on slice designs (19), and weak on tasks (10 against 16 and 21) and arch (8 against 12 and 14).
- Pairs, run 1 each: glm-flash plus claude-fable-5-2 (medium) 61, glm-flash plus claude-haiku-5-5 (xhigh) 55, claude-fable-5-2 (medium) plus claude-haiku-5-5 (xhigh) 55, claude-fable-5-2 (medium) plus deepseek4-flash 56. glm-flash as a second reviewer matches claude-fable-5-2 (medium)'s contribution to claude-haiku-5-5 (xhigh) for $0.06 against $2.27. All six configs together 68, the same union as section 16's six Claude configs.
- minimax (13) and glm52 (19) are not worth a reviewer slot; four of 43 reviews from each returned no findings.
- Precision is not measured; glm-flash raises fewer findings per review than claude-haiku-5-5 (xhigh) (5.3 against 13.9).
- One run per config; the run-to-run spread for one config is 3-6 flaws. glm-flash against deepseek4-flash (37 against 33) is inside it; both against minimax and glm52 are not.
- Two cases (squadron-197-tasks, squadron-917-tasks) return a rule-based FAIL in 1-2 s for every model without calling it, and no model found their flaws.
- Haiku-xhigh's cost here ($0.24) is below section 16's $0.34; the anchor batch ran on different days.

## 20. More cheap and mid-price design reviewers (2026-11-18)

**Method:** the 43 mined cases, `sq review` with read tools, run 1. All 43 cases: mimo, mimo-flash, hy4, hy4-flash, minimax31-flash, qwen38-flash, qwen38-27b, luna-r-high (344 reviews). A 15-case subset (every third case in `cases.tsv`; 3 arch, 9 slice and 10 task flaws, 22 in all): glm53, kimi3, qwen38, qwen38-max, terra-r through OpenRouter, and sol, luna, terra through the ChatGPT plan (120 reviews). claude-haiku-5-5 (xhigh), claude-fable-5-2 (medium) and glm-flash run 1 are in the same grading batches as anchors. Blind grading as in section 16: 43 Sonnet agents, one per case, names stripped, order shuffled (seed 20261120); brief, inputs, `hits.json` and `map.json` in `20261116-mined/grade5/`, table `score_design5.py`, runs `jobs5.txt`, `jobs6.txt`, `jobs7.txt`. Agent grades, not hand-checked. Costs are alias pricing, per review; the Codex rows are API-equivalent where the saved output has a cost and `n/a` where it has none. The batch stopped once on a key spending limit and was rerun; finished reviews were kept.

All 43 cases:

| Config | Flaws of 82 | Arch (of 19) | Slice (of 32) | Tasks (of 31) | Findings per review | Cost per review |
|---|---|---|---|---|---|---|
| claude-fable-5-2 (medium) (anchor) | 50 | 14 | 15 | 21 | | $2.27 |
| hy4 | 45 | 13 | 14 | 18 | 7.4 | $0.19 |
| claude-haiku-5-5 (xhigh) (anchor) | 44 | 13 | 15 | 16 | 13.9 | $0.24 |
| minimax31-flash | 43 | 10 | 20 | 13 | 9.2 | $0.04 |
| mimo | 38 | 12 | 14 | 12 | 5.3 | $0.07 |
| qwen38-flash | 38 | 11 | 15 | 12 | 8.2 | $0.06 |
| glm-flash (anchor) | 37 | 8 | 19 | 10 | | $0.06 |
| hy4-flash | 32 | 9 | 13 | 10 | 4.0 | $0.01 |
| mimo-flash | 31 | 9 | 14 | 8 | 5.3 | $0.01 |
| qwen38-27b | 27 | 10 | 9 | 8 | 4.2 | $0.15 |
| luna-r-high | 16 | 2 | 6 | 8 | 3.9 | $0.01 |

15-case subset (22 flaws, anchors scored on the same cases):

| Config | Flaws of 22 | Arch (of 3) | Slice (of 9) | Tasks (of 10) | Cost per review |
|---|---|---|---|---|---|
| hy4 | 14 | 3 | 5 | 6 | $0.19 |
| qwen38-max | 13 | 2 | 7 | 4 | $0.74 |
| mimo | 13 | 3 | 6 | 4 | $0.07 |
| minimax31-flash | 13 | 3 | 6 | 4 | $0.04 |
| claude-fable-5-2 (medium) (anchor) | 12 | 2 | 5 | 5 | $2.27 |
| claude-haiku-5-5 (xhigh) (anchor) | 12 | 2 | 5 | 5 | $0.24 |
| kimi3 | 12 | 3 | 5 | 4 | $0.32 |
| glm-flash (anchor) | 11 | 1 | 6 | 4 | $0.06 |
| qwen38-flash | 11 | 1 | 5 | 5 | $0.06 |
| hy4-flash | 11 | 2 | 5 | 4 | $0.01 |
| qwen38 | 10 | 2 | 4 | 4 | $0.45 |
| terra-r | 10 | 2 | 4 | 4 | $0.05 |
| terra (ChatGPT plan) | 9 | 1 | 3 | 5 | n/a |
| sol (ChatGPT plan) | 9 | 1 | 4 | 4 | $0.02 |
| mimo-flash | 9 | 2 | 4 | 3 | $0.01 |
| qwen38-27b | 7 | 2 | 3 | 2 | $0.15 |
| glm53 | 6 | 1 | 2 | 3 | $0.40 |
| luna-r-high | 5 | 0 | 3 | 2 | $0.01 |
| luna (ChatGPT plan) | 2 | 1 | 0 | 1 | $0.00 |

Notes:
- The anchors reproduce earlier sections (claude-fable-5-2 (medium) 50 against 47, claude-haiku-5-5 (xhigh) 44 against 43, glm-flash 37 against 37 in section 19), so the grading is steady to within 3.
- hy4 (45) and minimax31-flash (43) match claude-haiku-5-5 (xhigh) (44). minimax31-flash does it for $0.04 against $0.24 and is the best of any config on slice designs (20 of 32). hy4 costs about as much as claude-haiku-5-5 (xhigh).
- Pairs, run 1 each: claude-haiku-5-5 (xhigh) plus minimax31-flash 58, plus hy4 55, plus glm-flash 55; claude-fable-5-2 (medium) plus minimax31-flash 63 (claude-fable-5-2 (medium) plus claude-haiku-5-5 (xhigh) 58). claude-haiku-5-5 (xhigh), claude-fable-5-2 (medium) and minimax31-flash together 67; all reviewers together 73 of 82. Nine flaws were found by no config.
- mimo (38) and qwen38-flash (38) are close to glm-flash (37). hy4-flash (32, $0.008) and mimo-flash (31, $0.013) are the cheapest reviewers that still find about 40% of the flaws.
- glm53 found 6 of 22 at $0.40 a review, below glm-flash (11) at $0.06 and about the level of the old glm52 (section 19). kimi3 12, qwen38 10 and qwen38-max 13 are no better than the cheap models for 5 to 20 times the cost.
- The OpenAI models are weak on design review: sol 9 and terra 9 of 22 (terra-r 10), luna 2. terra and sol on the ChatGPT plan cost nothing extra; terra-r through OpenRouter is $0.05 a review.
- luna-r-high (16) and qwen38-27b (27 and three reviews with no findings) are not worth a slot.
- The subset table is 22 flaws from one run each. Differences of one or two flaws are noise; only the large gaps (hy4, mimo, minimax31-flash and qwen38-max against glm53, luna and qwen38-27b) carry weight.
- Precision is not measured. hy4 and minimax31-flash raise 7.4 and 9.2 findings per review against claude-haiku-5-5 (xhigh)'s 13.9.
- Two cases (squadron-197-tasks, squadron-917-tasks) return a rule-based FAIL in 1-2 s for every model without calling it, and no model found their flaws.

## 21. Code review on a public benchmark (2026-11-22)

Full tables, error analysis and scripts: [20261122-martian/RESULTS.md](20261122-martian/RESULTS.md). This section is the short form.

**Method:** Martian's Code Review Bench (commit `23a35d0`): 50 public PRs, 139 bug-type golden comments (the "strict" profile). `sq review code` at each PR's head in a sandbox, findings converted to harness entries, judged by Claude Sonnet 4.5 through OpenRouter, from finding titles. One run per entry unless two are shown. Recall is golden comments found. Precision counts every finding that matches no golden comment as a false flag, including real defects the annotators did not list.

| Entry | $/review | Recall | Precision | Critical + high (of 66) | False flags |
|---|---|---|---|---|---|
| claude-haiku-5-5 (xhigh), run 1 | $0.12 | 64.7% | 25.7% | 52 | 260 |
| claude-haiku-5-5 (xhigh), run 2 | $0.12 | 59.7% | 23.8% | 47 | 266 |
| claude-haiku-5-5 (xhigh) run 1, behavior categories only (filtered afterwards) | $0.12 | 60.4% | 37.0% | 49 | 143 |
| claude-haiku-5-5 (xhigh) told to report behavior defects only | $0.12 | 53.2% | 37.6% | 43 | 123 |
| claude-fable-5-2 (high) | $1.43 | 64.0% | 27.5% | 52 | 235 |
| sol-r | $0.13 | 43.9% | 43.0% | 40 | 81 |
| plain haiku, no tools, line pass (`rules-line-pass.md`) | $0.01 | 41.7% | 47.5% | 32 | 64 |
| **claude-haiku-5-5 (xhigh) + line pass, behavior filter on both, run 1** | $0.13 | 69.1% | 33.4% | 55 | 191 |
| **the same pair, run 2 of each reviewer** | $0.13 | 66.9% | 34.8% | 52 | 174 |
| claude-haiku-5-5 (xhigh) + sol-r | $0.25 | 66.2% | 21.7% | | 332 |
| claude-haiku-5-5 (xhigh) + sol-r after luna-r comb, shipped prompt | | 61.2% | 29.8% | 51 | 200 |
| the same with the truth-only comb prompt | | 64.0% | 29.4% | 52 | 214 |
| claude-haiku-5-5 (xhigh) + sol-r after luna-r then claude-opus-5-5 (high) (the recipe shipped until #389) | | 43.9% | 36.7% | 37 | 105 |

Outside tools on the same judge, from the harness's stored results: augment 61.9% / 49.4%, copilot 61.9% / 31.4%, coderabbit 60.4% / 31.8%, cubic 59.7% / 52.9%, qodo-extended 58.3% / 53.6%, greptile 50.4% / 44.9%, bugbot 46.0% / 52.0%, devin 44.6% / 66.0%, claude-code 42.4% / 34.3%.

- **The pair is the best squadron entry and it repeats.** It beat its own claude-haiku-5-5 (xhigh) run both times, by 4 and 7 points of recall and 8 and 11 of precision. Its two runs differ by 2 points of recall; claude-haiku-5-5 (xhigh)'s by 5. Critical items still swing with the claude-haiku-5-5 (xhigh) half (11 and 8 of 12). Either pair run finds 105 of 139 (75.5%). It is not built as a recipe: slice 437.
- **Run-to-run spread for one reviewer is about five points of recall and four critical items.** Read every single-run row with that.
- **claude-fable-5-2 (high) ties claude-haiku-5-5 (xhigh) at twelve times the cost.**
- **Filter categories afterwards; do not tell the reviewer to leave them out.** Same precision, ten fewer hits when told.
- **The claude-opus-5-5 (high) comb drops true findings for being unimportant:** 29 of the 85 real hits luna-r had kept, 5 of them critical; in 28 of the 29 its reason agreed the claim was true. The comb prompt asked which findings "should be fixed before merge". The truth-only prompt (now the shipped `comb.yaml`, 6778d02a) dropped 10, all as disputes of fact.
- **The benchmark's precision understates true precision.** Three truth-only verifiers from three families (claude-opus-5-5 (high), sol-r, claude-fable-5-2 (high)) checked claude-haiku-5-5 (xhigh)'s 230 behavior findings. All three kept 166: 72 hits and 93 that match no golden comment. Agreement orders the findings (45% matching the key at 3 of 3, 12% at 0 of 3) but does not separate them. Nobody has checked the 93 by hand.
- **Greptile's own one-bug-per-PR list:** claude-haiku-5-5 (xhigh) finds 30 of 50.
- **Decided (PM, 2026-11-22):** stop shipping recipes that end in an claude-opus-5-5 (high) comb (#389, done in 32089d9d and 6778d02a); do not drop real findings to raise a benchmark's precision.
- **Not done:** Opus 4.5 and GPT-5.2 as judges on a final entry. Every number here is from one judge model.

## 22. Re-cut of the stored review data (2026-11-22)

Detail and scripts: [20261122-recut/README.md](20261122-recut/README.md). No new model calls: the 1,281 graded design reviews of sections 16-20 and the grid 2 code grades, joined with each review's recorded tool calls, tokens and time. Agent grades.

- **Reading decides the flaws that need the code.** Each of the 82 flaws is tagged by what finding it needs: 35 the code, 29 the document alone, 18 the document and its parent. On document-alone flaws every Claude config hits 61-79%. On code-needing flaws: sonnet 17%, claude-opus-5-5 (high) 26%, claude-haiku-5-5 (xhigh) 33%, claude-fable-5-2 (high) 46%. By tool calls in the review: 0-3 calls 8%, 4-7 18%, 8-15 37%, 16-30 47%.
- **Severity labels do not sort document findings:** 74-100% of real hits are labelled CONCERN or NOTE, so keeping FAIL only loses most of them. On code (grid 2) FAIL is 87% REAL for claude-haiku-5-5 (xhigh) and CONCERN 17%.
- **Different reviewers beat repeats of one:** four cheap reviewers (claude-haiku-5-5 (xhigh), minimax31-flash, hy4, mimo) find 32 of 39 material flaws for $0.53, 71% when the set is picked on half the cases and scored on the other half; claude-haiku-5-5 (xhigh) three times finds 28.
- **Votes rank, they do not filter,** and an claude-opus-5-5 (high) comb on document reviews costs $1 a call.

## 23. Document reviews on the current templates (2026-11-22)

Detail and scripts: [20261122-reading/README.md](20261122-reading/README.md).

**Method:** the 43 mined cases of section 16 reviewed again on squadron 0.24.37, whose slice, tasks and arch templates changed on 2026-11-21 (#382: the whole document in the prompt, criteria that say to open the code, a per-section list of what was checked). 258 reviews. Compared with the stored 0.24.31 reviews of the same four reviewers. 18 Opus agents graded old and new reviews blind in the same piles; the stored reviews' new grades match their 2026-11-16 grades on 169 hits, with 2 dropped and 7 added.

| Reviewer | Need code (35): stored to new | All (82) | Material (39) | Median tool calls | $/review |
|---|---|---|---|---|---|
| claude-haiku-5-5 (xhigh) | 13 to 27 and 24 | 42 to 62 and 57 | 20 to 30 and 23 | 11 to 42 | $0.23 to $0.33 |
| claude-sonnet-5-5 (high) | 7 to 26 and 24 | 36 to 57 and 54 | 18 to 27 and 24 | 5 to 26 | $0.47 to $0.45 |
| claude-opus-5-5 (high) | 9 to 26 | 43 to 64 | 19 to 29 | 8 to 30 | $0.94 to $1.25 |
| claude-fable-5-2 (high) | 19 to 32 | 55 to 67 | 26 to 30 | 16 to 40 | $2.86 to $3.06 |

By document kind, all flaws found, stored to new:

| Reviewer | Arch (19) | Slice design (32) | Tasks (31) |
|---|---|---|---|
| claude-haiku-5-5 (xhigh) | 11 to 12 and 12 | 15 to 29 and 25 | 16 to 21 and 20 |
| claude-sonnet-5-5 (high) | 12 to 11 and 10 | 14 to 26 and 26 | 10 to 20 and 18 |
| claude-opus-5-5 (high) | 13 to 14 | 13 to 30 | 17 to 20 |
| claude-fable-5-2 (high) | 15 to 15 | 18 to 30 | 22 to 22 |

- **The earlier document-review numbers (sections 14-20) are from the old templates and are stale for the four reviewers above.** The other configs in those sections have not been rerun.
- **The gain is the reading:** flaws that need the code doubled or tripled; flaws findable from the document alone did not move.
- **The reviewers are now close.** claude-sonnet-5-5 (high) was the weakest and is within a few flaws of claude-haiku-5-5 (xhigh). claude-haiku-5-5 (xhigh) on the current templates finds more than claude-fable-5-2 (high) did on the old ones at a ninth of the cost.
- **The gain is in slice designs and task files. Architecture reviews did not move.** They also read less (claude-sonnet-5-5 (high) 5 to 6 tool calls there), and against this key reading little cost them nothing: 13 of the 19 architecture flaws are in the document or its parent. The architecture key is too small to say more.
- **Two documents were never reviewed by a model** (`squadron-197-tasks`, `squadron-917-tasks`: the task gate returns its own FAIL), so the scores are in effect out of 78 flaws in both versions.
- **Sets, over those 78:** claude-haiku-5-5 (xhigh) twice 68 ($0.66); claude-haiku-5-5 (xhigh) + claude-sonnet-5-5 (high) 67 ($0.78); claude-haiku-5-5 (xhigh) + claude-fable-5-2 (high) 72 ($3.39); claude-fable-5-2 (high) alone 67 ($3.06).
- **Precision is not measured.** Findings raised rose about 60% (claude-haiku-5-5 (xhigh) 14 to 22 a review, claude-sonnet-5-5 (high) 7 to 12). How many of the added findings are real is the open question.
- **Limits:** one stored run against one or two new ones; two squadron versions, so it does not say which template change did the work; agent grades.

## 24. Claude Opus 5.6 and Sonnet 5.6 (2026-12-22)

Scripts, outputs, grades and the writer report: `20261222-models56/` (README there). All of it ran on the Claude plan with squadron 0.25.20; dollars are list-price equivalents.

### Code review, 50 public PRs

> **Corrected 2026-12-24, see section 25.** This table was scored from finding titles only, which undersold some models more than others. Do not use its order or its conclusions.

Method as section 21, titles only, judged by claude-sonnet-5-5 for every row, so the figures do not compare with section 21's (judge Claude Sonnet 4.5). The 5.5 reviews are the stored ones of 2026-12-07 and `haiku-line-pass` those of 2026-12-15.

| Reviewer | Run | Recall | Precision | Critical + high (of 66) | False flags | $/review |
|---|---|---|---|---|---|---|
| claude-opus-5-6 (high) | 1 | 65.5% | 29.6% | 53 | 216 | $0.78 |
| claude-opus-5-6 (high) | 2 | 63.3% | 28.4% | 53 | 222 | $0.67 |
| claude-sonnet-5-6 (high) | 1 | 55.4% | 24.7% | 46 | 235 | $0.37 |
| claude-sonnet-5-6 (high) | 2 | 58.3% | 25.6% | 47 | 236 | $0.31 |
| claude-opus-5-5 (high) | 1 | 59.7% | 27.4% | 45 | 220 | $0.44 |
| claude-opus-5-5 (high) | 2 | 59.7% | 27.3% | 46 | 221 | $0.31 |
| claude-sonnet-5-5 (high) | 1 | 61.2% | 27.8% | 45 | 221 | $0.18 |
| claude-sonnet-5-5 (high) | 2 | 57.6% | 27.2% | 50 | 214 | $0.13 |
| `haiku-line-pass` | 1 | 63.3% | 33.0% | 50 | 179 | $0.13 |
| `haiku-line-pass` | 2 | 66.2% | 33.9% | 49 | 179 | $0.13 |

- claude-opus-5-6 (high) ties the shipped recipe on recall at about five times the cost and lower precision. It found 53 critical or high bugs in both runs against 50 and 49.
- claude-opus-5-6 (high) is above claude-opus-5-5 (high) in both runs. claude-sonnet-5-6 (high) is not above claude-sonnet-5-5 (high).

### Document review, 43 mined documents

Method as section 23, on the current templates; the slice and tasks templates changed after section 23, so 5.5 was run again. Graded blind by claude-opus-5-5 (high), one call per document, all reviews of a document together.

| Reviewer | Run | Flaws (of 82) | Need code (35) | Arch (19) | Slice (32) | Tasks (31) | Findings/review | $/review | Seconds |
|---|---|---|---|---|---|---|---|---|---|
| claude-sonnet-5-6 (high) | 1 | 68 | 31 | 13 | 32 | 23 | 11.4 | $0.75 | 128 |
| claude-sonnet-5-6 (high) | 2 | 67 | 30 | 14 | 30 | 23 | 11.8 | $0.76 | 131 |
| claude-opus-5-6 (high) | 1 | 64 | 30 | 13 | 32 | 19 | 12.8 | $1.45 | 125 |
| claude-opus-5-6 (high) | 2 | 67 | 30 | 15 | 31 | 21 | 12.5 | $1.49 | 131 |
| claude-haiku-5-5 (xhigh) | 1 | 65 | 28 | 15 | 29 | 21 | 16.3 | $0.36 | 468 |
| claude-haiku-5-5 (xhigh) | 2 | 60 | 27 | 12 | 25 | 23 | 16.1 | $0.35 | 441 |
| claude-opus-5-5 (high) | 1 | 64 | 28 | 15 | 28 | 21 | 11.0 | $1.34 | 211 |
| claude-sonnet-5-5 (high) | 1 | 52 | 26 | 12 | 25 | 15 | 9.4 | $0.45 | 107 |

- claude-sonnet-5-6 (high) gains 15 to 16 flaws on claude-sonnet-5-5 (high), far outside the run-to-run spread (1 to 5 here). It is level with claude-opus-5-6 (high) at half the cost, and with claude-haiku-5-5 (xhigh) at twice the cost, in under a third of the time and with about 30% fewer findings.
- Pairs: claude-haiku-5-5 (xhigh) twice 70; claude-haiku-5-5 (xhigh) with claude-sonnet-5-6 (high) 71 to 74 over the four combinations; claude-sonnet-5-6 (high) twice 71. The gain over the shipped two claude-haiku-5-5 (xhigh) runs is 1 to 4 flaws for $1.11 against $0.71 a document.
- claude-haiku-5-5 (xhigh) run 2 was graded in a second pile with claude-haiku-5-5 (xhigh) run 1 and claude-sonnet-5-6 (high) run 1 as anchors. The anchors got the same hits both times.
- Four of the 82 flaws are in the two documents the task gate rejects before any model reads them (section 23).

### Writers

Method as section 17: `sq replay`, reviewer claude-haiku-5-5 (xhigh), one revision round, first drafts judged in both orders, the same slices as section 17. All drafts are new, because the pipelines' prompts changed. Two judges, both from a contestant's family.

Designs (924, 926, 929, 930, 931), 20 pairs per writer:

| Writer | W-L-T, judge claude-opus-5-5 (high) | W-L-T, judge claude-fable-5-2 (high) | Accepted | $/draft |
|---|---|---|---|---|
| **claude-opus-5-6 (high)** | **14-0-6** | **19-0-1** | 5 of 5 | $4.29 |
| claude-fable-5-2 (medium) | 7-6-7 | 9-10-1 | 5 of 5 | $5.57 |
| claude-opus-5-5 (high) | 7-7-6 | 10-8-2 | 5 of 5 | $3.12 |
| claude-sonnet-5-6 (high) | 6-12-2 | 8-11-1 | 5 of 5 | $2.53 |
| original | 3-12-5 | 1-18-1 | | |

Task files (924, 929, 930, 934), 16 pairs per writer:

| Writer | W-L-T, judge claude-opus-5-5 (high) | W-L-T, judge claude-fable-5-2 (high) | Accepted | $/draft |
|---|---|---|---|---|
| **claude-opus-5-6 (high)** | **15-0-1** | **13-2-1** | 4 of 4 | $4.07 |
| claude-sonnet-5-6 (high) | 10-6-0 | 11-5-0 | 3 of 4 | $2.33 |
| claude-fable-5-2 (medium) | 9-7-0 | 9-5-2 | 3 of 4 | $4.49 |
| claude-opus-5-5 (high) | 4-10-2 | 4-10-2 | 1 of 4 | $1.97 |
| original | 0-15-1 | 0-15-1 | | |

- claude-opus-5-6 (high) is first under both judges for both kinds, and claude-fable-5-2 (high) prefers it to claude-fable-5-2 (medium)'s own drafts.
- In section 17 claude-fable-5-2 (medium) led the designs. That was against 5.5 and on older prompts.
- Position consistency: designs 74% (claude-opus-5-5 (high)) and 94% (claude-fable-5-2 (high)); tasks 95% and 92%.
- 22 records were first stored as failed: `phase_accepted` read a design accepted on its first review, whose writer then answered the concerns, as not accepted. Their outcomes were corrected to accepted with one round.
- Small sample: 5 designs and 4 task files, Claude judges only.

## 25. Code reviewers scored on whole findings (2026-12-24)

### What was wrong

Sections 21 to 24 gave the judge each finding's title and nothing else. A finding whose title is vague and whose text names the bug scored as a miss. claude-sonnet-5-6 (high) was hit hardest because it groups related bugs under one short title. Its run 1, of 139 bugs: 77 found with titles and the usual judge, 81 with titles and openai/gpt-6.2-sol, 99 with whole findings and openai/gpt-6.2-sol. `haiku-line-pass` went 88, 90, 94. So the titles cost claude-sonnet-5-6 (high) 18 bugs (13 points) and `haiku-line-pass` 4. From now on code reviews are scored on the whole finding.

### Our 50 public PRs, 139 bugs, whole findings

Stored reviews of sections 21 to 24, plus new built-in runs. One judge for every row: claude-sonnet-5-5, one call per PR (`20261223-gauntlet/judge_batch.py`).

| Reviewer | Bugs found, by run |
|---|---|
| claude-fable-5-2 (high) | 117 |
| meta/muse-ember-1.1 | 113, 114 |
| Claude Code's built-in review, claude-sonnet-5-6 (high), no finding limit | 111 |
| `ember-deepseek` | 111 |
| claude-sonnet-5-5 (high) | 118, 104 |
| deepseek/deepseek-v4.1-flash-1214 | 108 |
| claude-sonnet-5-6 (high) | 108, 106 |
| Claude Code's built-in review, claude-opus-5-6 (high), limit of 10 | 106 |
| claude-opus-5-5 (high) | 105, 106 |
| claude-opus-5-6 (high) | 104, 103 |
| `haiku-line-pass` | 99, 102 |
| claude-haiku-5-5 (xhigh) | 100, 93 |
| openai/gpt-6.2-sol | 67 |

- Section 24 had `haiku-line-pass` above claude-sonnet-5-6 (high) and level with claude-opus-5-6 (high). On whole findings it is below both.
- Two runs of claude-sonnet-5-5 (high) differ by 14 bugs, so gaps of a few bugs here mean nothing.

### 123 other public PRs, 289 bugs

A larger set that no squadron reviewer was chosen on: `20261223-gauntlet/README.md`. claude-sonnet-5-6 (high) found 252 and 249 in two runs, `haiku-line-pass` 185, meta/muse-ember-1.1 217. claude-fable-5-2 (high) and claude-opus-5-6 (high) tie with claude-sonnet-5-6 (high) at four times and twice its price.

### Decision

Code review moved from `haiku-line-pass` to claude-sonnet-5-6 (high) on 2026-12-23, as the `sonnet-high-behavior` recipe: the same model and instructions with the category filter kept. The gain is large on the 123 (67 bugs) and small on our 50 (about 6). Not measured: the recipe's own gate, meaning how many P6 fix rounds it starts compared with `haiku-line-pass`.

**What the decision covers** (2026-12-24, PM: one answer). One default for `sq review code` and `sq review pr`: claude-sonnet-5-6 (high) with squadron's instructions, unless `--model` or a pipeline file names another. The PR review had been left on claude-haiku-5-5 (xhigh). Design, task and architecture reviews keep their own defaults: section 24 found claude-sonnet-5-6 gains 1 to 4 of 82 flaws there for more money.

### Squadron's reviewer against the built-in review, counted the same way (2026-12-24)

Both on claude-sonnet-5-6 (high), one judge (claude-sonnet-5-5, whole findings). Earlier rows left out squadron's NOTE findings but scored the built-in's nits; the "with notes" rows score everything each reviewer wrote. The first comparison used stored reviews only; squadron's second run on the 123 was added the same day.

| Reviewer | 123 PRs, 289 bugs | Match a known bug | Comments a PR | Our 50 PRs, 139 bugs | Match a known bug | Price, 123 PRs |
|---|---|---|---|---|---|---|
| Squadron, all it wrote | 263, 262 | 35%, 36% | 5.5 | 115, 114 | 27%, 27% | $0.31 |
| Squadron, CONCERN and FAIL only | 252, 249 | 49%, 49% | 3.9, 3.8 | 108, 106 | 31%, 30% | $0.31 |
| Built-in, limit of 10 | 256 | 41% | 5.2 | 97 | 29% | $0.28 |
| Built-in, no limit | 271 | 41% | 5.6 | 111 | 28% | $0.29 |

- Squadron with notes minus the built-in with no limit: -2.8 and -3.1 points by run (95% ranges -5.9 to +0.4 and -6.6 to +0.3) on the 123, +2.9 and +2.2 (-2.3 to +8.2) on our 50. A tie: each leads on one set and every range includes zero.
- Squadron with notes minus the built-in with its limit, on the 123: +2.4 and +2.1 by run (-3.5 to +8.1).
- The no-limit rows are joined: the reviews that never reached the limit (112 of the 123, 35 of the 50) with the others rerun without it.
- Decision: squadron's reviewer stays. It finds as much, its CONCERN and FAIL findings are the least noisy, and it already runs in `sq review` and the pipelines.
- Scripts: `20261223-gauntlet/equal_prep.py`, `equal_table.py`.

**What the limit of 10 does.** It is `/code-review`'s own default (`--max-findings all` lifts it), not a choice of this benchmark. Squadron's reviewer has no limit. All of the loss is on the pull requests that reach it:

| Bugs found | Limit of 10 | No limit | Squadron, all it wrote (run 1) |
|---|---|---|---|
| 123 PRs: the 11 that reached the limit | 65 | 80 | 75 |
| 123 PRs: the other 112 | 191 | 191 | 188 |
| Our 50 PRs: the 15 that reached the limit | 44 | 57 | 58 |
| Our 50 PRs: the other 35 | 53 | 54 | 57 |

Without it those pull requests get about 14 comments each instead of 10. The 53 and 54 are the same reviews judged twice.

### The second run on the 123 (2026-12-24)

The same reviewer (claude-sonnet-5-6 (high), squadron's instructions, squadron 0.26.2) over the same 123 pull requests again, with the same judge. Script: `20261223-gauntlet/second_run.py`.

| | Run 1 | Run 2 | In both | In either |
|---|---|---|---|---|
| Bugs, CONCERN and FAIL only | 252 | 249 | 242 | 259 |
| Bugs, with notes | 263 | 262 | 255 | 270 |
| High severity, of 50 | 49 | 49 | | |
| Match a known bug | 231 of 474 (49%) | 232 of 471 (49%) | | |
| Reviews that gave FAIL, CONCERNS, PASS | 71, 42, 10 | 72, 42, 9 | | |
| Price, median time | $0.31, 0.9 min | $0.31, 0.8 min | | |

- Run 2 minus run 1: -1.0 points (95% range -4.0 to +2.0), and -0.3 (-2.9 to +2.3) with notes. The result repeats.
- Running it twice and joining the findings gives 7 more bugs than run 1 alone (259, 90%) for twice the price.
- claude-fable-5-2, claude-opus-5-6 and the built-in review still have one run each on this set.

## 26. Discussion: what the code review results mean (2026-12-24)

Written to be read without the sections before it. Unless a line says otherwise, a bug counts as found when an AI judge matched it to a whole finding, and models ran at high effort.

Two sets of public pull requests were used. **Our 50** have 139 known bugs and are the set squadron's reviewers were tuned on. **The 123** have 289 known bugs, come from Code Gauntlet, and had no part in choosing a reviewer.

### We picked the wrong reviewer, because of how we scored

In November squadron's default became `haiku-line-pass`: claude-haiku-5-5 with a second, line-by-line pass. On the numbers we had, it matched claude-fable-5-2 at about a tenth of the price ($0.13 against $1.43 a review). Scored properly a month later, it was well behind.

| Our 50 pull requests | Titles only (how we scored then) | Whole findings (now) |
|---|---|---|
| `haiku-line-pass` | 63%, 66% | 71%, 73% |
| claude-fable-5-2 | 64% | 84% |
| claude-opus-5-5 | 60%, 60% | 76%, 76% |
| claude-sonnet-5-6 | 55%, 58% | 78%, 76% |

Two numbers are two runs. claude-opus-5-5 and claude-sonnet-5-6 were first run on this set in December, so they were not in the November choice.

1. **We scored titles.** The judge saw each finding's title and not its text. A reviewer that writes one short title over several related bugs scored as if it had missed them. With the judge held fixed, reading whole findings added 18 bugs for claude-sonnet-5-6 (81 to 99) and 4 for `haiku-line-pass` (90 to 94). The table's two columns also used different judges, so not every point between them comes from the titles.
2. **We tuned on the test.** `haiku-line-pass` was put together on the same 50 pull requests it was scored on.
3. **A set we had not tuned on showed it.** On the 123, `haiku-line-pass` found 64% and claude-sonnet-5-6 87%. On our 50 the same two are a few points apart.

### The new default

On the 123, claude-sonnet-5-6 (252 and 249 bugs in two runs), claude-fable-5-2 (249) and claude-opus-5-6 (248) tie. claude-sonnet-5-6 costs $0.31 a review against $1.33 and $0.64, so it is the default. A dearer model bought nothing measurable here.

### Squadron's reviewer against Claude Code's `/code-review`

Both on claude-sonnet-5-6, everything each one wrote counted. `/code-review` returns at most 10 findings unless it is given `--max-findings all`. That default is Claude Code's, not a choice of this test; squadron's reviewer has no limit. Bugs found, both sets together:

| Pull requests | `/code-review`, limit of 10 | `/code-review`, no limit | Squadron |
|---|---|---|---|
| The 26 that reached the limit | 109 | 137 | 133 |
| The other 147 | 244 | 245 | 245 |

- **On ordinary pull requests there is nothing between them.**
- **The limit costs about one bug in five on the pull requests that reach it.** Those got about 14 comments each without it, and the share matching a known bug stayed about the same (41% on the 123, 29% and 28% on our 50).
- **With no limit it is a tie:** 271 against squadron's 263 and 262 on the 123, 111 against 115 and 114 on our 50. Each leads on one set, within noise on both.
- **With the limit, squadron is clearly ahead on our 50** (115 and 114 against 97) and level on the 123 (263 and 262 against 256). Without squadron's notes neither set separates them.

A fixed limit is a poor way to cut noise: it drops by count, not by whether a finding matters. Sorting findings by whether they should block, be fixed, be skipped or be dropped is the alternative being tried (`20261122-martian/RESULTS.md`, triage trials).

### What an article can say, and what it cannot

Supported:

- Scoring titles instead of whole findings changed which reviewer looked best.
- A reviewer tuned on a set looks better on that set than on a new one.
- `/code-review`'s default limit loses real bugs on pull requests with many findings, and only there.
- On this data claude-sonnet-5-6 matches the two dearer models as a reviewer, and its own score repeats: 252 and 249 of 289 in two runs.

Not supported:

- That squadron's reviewer beats `/code-review`. It ties when the limit is off.
- That any reviewer finds 87% of all bugs. It found 87% of the bugs somebody had already listed; a comment that matches none of them may still be right.
- That gaps of a few bugs mean anything. claude-sonnet-5-5 scored 118 and 104 in two runs on our 50.

Say so in the article: every row on the 123 except claude-sonnet-5-6 and `haiku-line-pass` is one run; AI judges decided every match and nobody checked the 289 bugs by hand; the main judge is claude-sonnet-5-5, a relative of the models it scored (gpt-6.2-sol agreed with it on 98 to 99% of pairs); the pull requests are public, so a model may have seen the fixes; the no-limit rows join two runs; prices are list prices; squadron is our own tool.

## 27. Our own bugs, which no model has seen (2026-12-28)

Public pull requests may be in a model's training data, fixes included. This set cannot be: 67 bugs in 61 diffs from five of our private repositories, each a defect that a later `fix` commit corrected. 55 of the 67 are in code committed from November 2026 on, after the training data of all four models ends (June 2026 for the 5.5 models, October 2026 for the 5.6 models). Each review saw two commits, before and after, with no history, planning document or saved review. The cases were locked before the first review. The code and the bug texts are private and stay outside this repository.

Reviewer: squadron 0.26.10, its default instructions, high effort, CONCERN and FAIL findings. Judge: claude-sonnet-5-5 on whole findings, one call per review. Two numbers are two runs.

| Reviewer | Bugs of 67 | In both runs | In either | From November, of 55 | High severity, of 11 | With notes, of 67 | Match a known bug | Comments a review | Price | Median time |
|---|---|---|---|---|---|---|---|---|---|---|
| claude-opus-5-6 | 52, 54 (78%, 81%) | 51 | 55 | 42, 44 | 10, 11 | 55, 58 | 22%, 20% | 4.1, 4.4 | $1.06, $0.85 | 1.3 min |
| claude-sonnet-5-6 | 51, 46 (76%, 69%) | 43 | 54 | 41, 36 | 11, 10 | 52, 52 | 21%, 19% | 4.0, 3.9 | $0.50, $0.40 | 1.3 min |
| claude-opus-5-5 | 22, 31 (33%, 46%) | 19 | 34 | 15, 23 | 4, 4 | 26, 36 | 15%, 20% | 2.5, 2.6 | $0.64, $0.45 | 1.4 min |
| claude-sonnet-5-5 | 24, 20 (36%, 30%) | 17 | 27 | 16, 16 | 3, 1 | 29, 23 | 18%, 15% | 2.2, 2.2 | $0.24, $0.14 | 0.6 min |

Differences in points, mean of the two runs, 95% range from resampling diffs:

| | All 67 | From November | With notes |
|---|---|---|---|
| claude-sonnet-5-6 minus claude-sonnet-5-5 | +39.6 (+29.4 to +50.0) | +40.9 (+29.2 to +52.7) | +38.8 (+28.6 to +49.2) |
| claude-opus-5-6 minus claude-opus-5-5 | +39.6 (+27.9 to +51.4) | +43.6 (+30.6 to +56.4) | +38.1 (+26.5 to +50.0) |
| claude-opus-5-6 minus claude-sonnet-5-6 | +6.7 (+0.0 to +13.8) | +8.2 (+0.9 to +16.4) | +6.7 (-0.8 to +14.7) |

- **The 5.6 models' lead is not memory of the answers.** On the 123 public PRs Sonnet gained 23 points and Opus 9 from 5.5 to 5.6. Here, where nothing can have been seen, each gained about 40.
- **They look further.** In run 1 the 5.6 models made 25 and 30 tool calls a review, the 5.5 models 10 and 13.
- **claude-opus-5-6 may be slightly better than claude-sonnet-5-6,** at twice the price. The range touches zero, so it is not settled. The default stays claude-sonnet-5-6 (high).
- Seven bugs were missed by all eight runs.

**What this does not show.**

- The size of the gap in general. At least 52 of the 67 bugs are in code whose commits name claude-sonnet-5-5 (32) or claude-opus-5-5 (20) as co-author. A model may be blind to the mistakes it makes, which would lower the 5.5 rows here.
- How many bugs a reviewer finds of all there are. 51 of the 67 had been reported by an earlier squadron review, by several models, so the set leans towards bugs a review can find. On the 16 others the order is the same: claude-opus-5-6 12 and 13, claude-sonnet-5-6 11 and 10, claude-opus-5-5 3 and 4, claude-sonnet-5-5 4 and 2.
- Precision. A comment that matches no known bug may be right.
- An AI judge made every match. 24 matches of run 1, six a model, were read by hand: 23 name the same bug, one (claude-opus-5-6) names the same line with another effect.

## 28. An outside set of 18 known bugs, with Gemini 4 Neon (2026-12-29)

The benchmark of [multi-review](https://github.com/metavert-io/multi-review) (commit `994bd72`): 18 real bugs that a later commit fixed, in curl, Django, Go, HAProxy, sudo-rs and the author's own projects. Each reviewer saw a blind copy, with history up to the bug's parent and the change as one commit, and ran `sq review code --diff HEAD~1` once per case on squadron 0.26.14.

Two judges, claude-opus-5-6 and Codex, scored every case blind with the benchmark's own rubric. Every finding that is not a PASS counts, notes included, so these numbers do not compare with sections 25 to 27.

| Reviewer | Caught | Partly | Missed | Findings | Mean time | Price a review |
|---|---|---|---|---|---|---|
| claude-sonnet-5-6 (high), the default | 12 | 3 | 3 | 76 | 67 s | $0.37 |
| google/gemini-4-neon (default effort, OpenRouter) | 13 | 3 | 2 | 74 | 289 s | $1.51 |
| Either of the two | 15 | 2 | 1 | | | |

Prices are list prices for finished reviews; Neon's is computed from its tokens. Sonnet ran on the subscription.

The benchmark's own published results, with its own prompts and tools: Gemini 15 caught, Claude Code's built-in review 10, Codex 8.

- **One bug apart on one run each is a tie.** The default stays claude-sonnet-5-6 (high), Project Manager 2026-12-29: Neon takes over 4 times as long and costs 4 times as much.
- **They miss different bugs.** Neon caught c03, c04 and c15, which Sonnet missed or got partly. Sonnet caught c10 and c13, where Neon flagged the right code for another reason. Neither caught c07 (Sonnet partly), c05 (both partly) or c12 (both missed).
- **The judges differed on five scores,** all settled as partly by the session that ran the benchmark: Sonnet on c15, Neon on c10 and c13, and both reviewers on c05. On c05 and c15 the finding named only a secondary defect. Counting Codex's yes instead gives Sonnet 14 and Neon 14.

**What this does not show.**

- Which reviewer is better: 18 bugs, one run.
- Precision. Nobody graded the findings that match no known bug.
- Bugs no model has seen. Some cases are from public repositories, so the fix may be in a model's training data.

Seven Neon cases (c05, c10, c13, c15 to c18) ran later than the rest, after the OpenRouter credit ran out, on the same code and settings. Raw reviews, judgments and scripts are kept outside the repository, in `~/.config/squadron/multi-review-20261229`; `names.json` there maps c01 to c18 to the benchmark's case ids.
