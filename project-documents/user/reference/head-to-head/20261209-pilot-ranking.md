---
docType: reference
project: squadron
dateCreated: 20261209
dateUpdated: 20261210
status: complete
---

# Head-to-head pilot ranking (2026-12-09)

The first run of slice 428's benchmark on real slices: five finished slices, replayed through P6 by sonnet and opus, graded and judged against each other and against the shipped code.

**Result: the pilot ranked nothing.** The replay, grade and judge steps all ran on real slices, but the report left out every case, because of a harness bug found by this run and fixed in the same commit. No conclusion about sonnet against opus can be drawn from this run.

Benchmark `bench-fe61c88717e8c9c1`, case set `pilot5` version 2 (amoeba 2, squadron 2, trading-data 1), squadron 0.25.4, judge and grading reviewer `sol-r`, loop reviewer `haiku-line-pass`.

The writers `sonnet` and `opus` were claude-sonnet-5-5 and claude-opus-5-5 at default effort; the judge `sol-r` was openai/gpt-6.1-sol.

## What happened to each replay

| Case | sonnet | opus |
|---|---|---|
| `case-00ca63126a4fd68d` | committed, $10.64, final review FAIL | stopped at the $20 cap, in the review loop |
| `case-0c2f1b9854b1964b` | committed, $2.70, CONCERNS | committed, $5.46, FAIL |
| `case-2d3a17a34a51a5ce` | blocked, $9.69 | stopped at the $20 cap |
| `case-7caa9a4a4acbfae5` | blocked, $2.22 | blocked, $6.09 |
| `case-ea82cb80eeb10f67` | committed, $3.22, CONCERNS | committed, $6.15, CONCERNS, leak flag |

Costs are list-price equivalents of plan usage: $98.13 in total. Grading cost $0.57 and judging $0.71 on OpenRouter.

- **Blocked (3).** The slices need things a sandbox does not have. `case-7caa9a4a4acbfae5` (trading-data) needs a TimescaleDB test cluster and data files on the data host. `case-2d3a17a34a51a5ce` (amoeba) needs question tails captured from live paused runs, which needs `sq` and provider credentials. Each writer wrote a `BLOCKED:` line for missing access, as the project rules tell it to.
- **Cost cap (2).** Opus passed $20 on the two largest slices.
- **Leak flag (1).** The opus replay of `case-ea82cb80eeb10f67` ran `gh issue create --repo ecorkran/squadron` for a bug it found in review. No issue was created.

## Grading

Suite results in a fresh sandbox. Every suite has failures, the shipped code included; which tests fail was not examined.

| Case | shipped | sonnet | opus |
|---|---|---|---|
| `case-00ca63126a4fd68d` | 1077 passed, 12 failed | 1075 passed, 12 failed | not graded |
| `case-0c2f1b9854b1964b` | 7445 passed, 10 failed | 7448 passed, 7 failed | 7448 passed, 7 failed |
| `case-ea82cb80eeb10f67` | 4759 passed, 9 failed | 4762 passed, 6 failed | 4762 passed, 6 failed |

## Judging

12 pairs: 4 judged, 8 forfeits (a side with no committed result). 7 pairs were over the 400,000-character limit and 6 before-review pairs were unknown.

| Pair | Result |
|---|---|
| `case-0c2f1b9854b1964b` sonnet against shipped | the two orders disagreed |
| `case-0c2f1b9854b1964b` sonnet before review against after | after review better |
| `case-ea82cb80eeb10f67` sonnet against shipped | shipped better |
| `case-ea82cb80eeb10f67` sonnet before review against after | before review better |

No pair with opus on either side was judged. Both committed opus diffs were over the size limit: the opus replay of `case-ea82cb80eeb10f67` is 1.77 MB, of which 1.59 MB is `DEVLOG.md` and the archived devlogs.

## Why the report is empty

`sq benchmark report` printed `cases: 0 ranked of 5; 5 left out as incomplete` and `records not comparable: 5`, each naming a different prompt hash for the two replays of a case.

The slice runner registered each sandbox with Context Forge under the sandbox's own directory name, which is random. Context Forge writes the project name into the context prompt, so no two replays of a case ever had the same prompt hash, and the report compares replays of a case only when their prompts match. The runner now registers every replay of a case under the case's project name (`slice_runner._project_name`). The records of this benchmark keep their differing hashes, so this benchmark cannot be ranked; a ranking needs new replays.

## What a real ranking needs

1. New replays, made after the project-name fix.
2. Case selection that rejects slices whose tasks need a live database, external data or provider credentials.
3. A per-replay cap for opus above $20 on large slices.
4. Devlog files kept out of the judged diff, or out of the size count.
5. The replay sandbox denied the real GitHub repository.

## Commands and bounds

```
sq benchmark slice-cases sample --from all --set pilot5 --count 5 --seed 1
sq benchmark run --set pilot5 --model sonnet --model opus --samples 1 --max-cost-per-replay 20 --max-cost 200 --repo <four checkouts>
sq benchmark grade bench-fe61c88717e8c9c1 --review-model sol-r --review-cost 0.40 --max-cost 5 --repo <four checkouts>
sq benchmark judge bench-fe61c88717e8c9c1 --judge-model sol-r --judge-cost 0.50 --max-cost 30 --repo <four checkouts>
sq benchmark report bench-fe61c88717e8c9c1
```

The first replay (sonnet, `case-00ca63126a4fd68d`) was recorded before the first-review commit lookup was fixed, so its before-review diff is unknown. `grade` needs `--review-cost` for a reviewer with no stored grade.

## Next run (#413)

Sample again without the two cases that cannot be replayed, with a higher cap for large opus slices:

```
sq benchmark slice-cases sample --from all --set pilot5 --count 5 --seed 1 --exclude case-7caa9a4a4acbfae5 --exclude case-2d3a17a34a51a5ce
sq benchmark run --set pilot5 --model sonnet --model opus --samples 1 --max-cost-per-replay 40 --max-cost 300 --repo <four checkouts>
```

The newly sampled cases have not been replayed. One that needs access a sandbox lacks ends `BLOCKED:`; add it to the `--exclude` list. `grade`, `judge` and `report` run as above.

### Suite failures

Rerun of `case-0c2f1b9854b1964b`'s shipped diff in a sandbox, built as grading builds it: 7 failures, all caused by the sandbox and the same for every contestant, so they add no bias and are left.

- 5 in `tests/documents`: `cf` is not on the suite sandbox's `PATH`.
- `test_real_history_resolves_slice_176_to_the_spike_start_sha`: the sandbox has no history.
- `TestScopedDiff.test_explicit_diff_overrides_resolution`: exits 1 in the history-free tree (cause inferred).

The pilot recorded 10 for the shipped code. The other 3 did not reproduce, and grading stores counts without test names, so what they were is unknown. The other two cases were not rerun.

