---
docType: reference
project: squadron
dateCreated: 20261224
dateUpdated: 20261224
status: complete
---

# Who should write the code in P6 (2026-12-24)

Ten finished slices (six of squadron, four of amoeba) were written again from their design and task files by three models, through the whole of P6 with its review rounds. The results were judged in pairs against each other and against the code that shipped.

**Outcome:** claude-opus-5-6 (high) is the best writer and became the default of `P6`, `P56`, `P456`, `implement` and `implement-plan`. claude-sonnet-5-6 (high) is second at 57% of the price.

## Head to head

Wins, losses and unclear results over the seven slices the judge could compare: 124, 141, 142, 366, 929, 946 and 948. A result is unclear when the judge changed its pick after the two versions swapped places.

| | Against claude-opus-5-6 (high) | Against claude-sonnet-5-6 (high) | Against claude-sonnet-5-5 (high) | Against the shipped code |
|---|---|---|---|---|
| claude-opus-5-6 (high) | | 5-1-1 | 5-0-1 | 6-0-1 |
| claude-sonnet-5-6 (high) | 1-5-1 | | 7-0-0 | 5-1-1 |
| claude-sonnet-5-5 (high) | 0-5-1 | 0-7-0 | | 4-3-0 |

claude-opus-5-6 and claude-sonnet-5-5 have six comparisons: their pair on 141 was over the judge's size limit. claude-opus-5-6's loss is on 929.

## Price and time

Means over the nine slices all three finished (all but 947), list price, review rounds included.

| Writer | A slice | Time |
|---|---|---|
| claude-opus-5-6 (high) | $9.35 | 87 min |
| claude-sonnet-5-6 (high) | $5.36 | 84 min |
| claude-sonnet-5-5 (high) | $6.18 | 76 min |

## Test suites

Failed tests with the grader's suite, which uses the tests that shipped. The sandbox itself causes failures, so read each row against its first column.

| Slice | Shipped | claude-opus-5-6 (high) | claude-sonnet-5-6 (high) | claude-sonnet-5-5 (high) |
|---|---|---|---|---|
| 124 | 54 | 54 | 54 | 54 |
| 141 | 7 | 7 | 7 | 8 |
| 142 | 35 | 35 | 35 | 34 |
| 143 | 20 | 20 | 20 | 20 |
| 366 | 11 | 7 | 7 | 7 |
| 929 | 9 | 6 | 6 | 6 |
| 940 | 7 | 8 | 7 | 17 |
| 946 | 15 | 21 | 47 | 21 |
| 948 | 21 | 21 | 21 | 21 |

On 946 claude-sonnet-5-6 changed what an existing internal function returns and updated its tests; the grader ran the old ones. With its own test edits the affected files pass (749 tests). The differences on 940 were not looked into.

## When review rounds help

The first draft against the final code, for each writer on the seven slices: 21 comparisons, all reviews by `haiku-line-pass`.

| Writer | Final better | First draft better | Unclear |
|---|---|---|---|
| claude-opus-5-6 (high) | 4 | 1 | 2 |
| claude-sonnet-5-6 (high) | 4 | 2 | 1 |
| claude-sonnet-5-5 (high) | 3 | 3 | 1 |

- Reviews helped when they found missed failure cases, such as a crash on an unreadable file or a failed cleanup that lost finished work.
- In all six cases where the first draft was better, a fix had overridden something the design or task file states. On 141 two writers replaced a required error with a quieter outcome; on 929 one left a folder the plan says to delete.
- The fix step of the implement pipelines now treats the plan as binding (commit 0fb32b8f). These runs are from before that.

## What was left out

- **940 and 143** were over the judge's limit of 400,000 characters. They count for tests, price and time.
- **947** blocked for all three writers: its tasks need a live Claude login and GitHub, which the sandbox does not have.
- **143** is a second run for all three. In the first, the sandbox refused local ports and claude-sonnet-5-6 stopped.

## Limits

- One attempt a writer a slice, and one judge, claude-fable-5-2 (high), which is a Claude model like the writers. Nobody checked its picks by hand.
- The reviewer was `haiku-line-pass`, no longer the default.
- The leak check flagged ten runs. Those looked at were writers using git in scratch folders of their own, or trying to reach GitHub and failing. One is not settled: on 929 claude-opus-5-6 ran `git ls-remote` against the public repository, and that run's transcript was not kept. It lost that slice to claude-sonnet-5-6; without 929 it is 5-0-1 against it.

## Reproduce

`code56.sh` beside this file. Benchmarks: `bench-4fa26319b85d9541` (141, 929, 940, 947), `bench-a9700350bd873785` (142, 946, 948), `bench-2468ef16b4c69ef6` (124, 143, 366), `bench-c0358b3b1ccb0b73` (143 again), in the metrology store. Squadron 0.26.1.
