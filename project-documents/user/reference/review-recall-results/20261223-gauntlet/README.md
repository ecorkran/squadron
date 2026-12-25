---
docType: reference
project: squadron
dateCreated: 20261223
dateUpdated: 20261224
status: in_progress
---

# Claude Code's built-in review against squadron's code review (2026-12-23)

Claude Code's `/code-review` and squadron's code reviewers on the 123 held-out pull requests of [Code Gauntlet's bug set](https://github.com/liatrio-labs/claude-code-gauntlet/tree/main/bench) (Apache-2.0): 289 known bugs, ten languages, none of them in the 50 pull requests squadron's reviewers were chosen on. Liatrio published every comment and score of the built-in review on claude-opus-5-6 (high), so that row is theirs.

Outcome: on 2026-12-23 the default code reviewer moved from `haiku-line-pass` to claude-sonnet-5-6 (high) with squadron's instructions (the `sonnet-high-behavior` recipe), for `sq review code` and `sq review pr`. Counted the same way it ties the built-in review with no limit on the same model: 263 and 271 of 289 here, 115 and 111 of 139 on our 50. Full table: RESULTS.md section 25.

## Results

| Reviewer | Bugs found | High | Medium | Low | Comments that match a known bug | List price a review | Median time |
|---|---|---|---|---|---|---|---|
| Built-in, claude-opus-5-6 (high), published | 263 (91.0%) | 50 of 50 | 96 of 98 | 117 of 141 | 33% | $0.56 | 1.1 min |
| Built-in, claude-sonnet-5-6 (high) | 254 (87.9%) | 50 of 50 | 91 of 98 | 113 of 141 | 42% | $0.28 | 1.0 min |
| `haiku-line-pass`, run 1 | 182 (63.0%) | 43 of 50 | 59 of 98 | 80 of 141 | 45% | $0.10 | 2.8 min |

- claude-sonnet-5-6 minus the published run: -3.1 points, 95% range -6.1 to -0.3. `haiku-line-pass` minus the published run: -28.0, range -35.2 to -21.0.
- claude-sonnet-5-6 and `haiku-line-pass` together: 268 (92.7%). Haiku found 14 bugs Sonnet missed; Sonnet found 86 Haiku missed.
- With its NOTE findings counted too, `haiku-line-pass` found 188.
- On the 203 bugs that were also found without an AI reviewer the order is the same: 192, 188 and 141.

## Every reviewer, one judge

All rows below except the published one use the second judge (claude-sonnet-5-5, one call a pull request, see Checks). It credits 2 to 5 bugs more than the judge above on the three runs both scored in full, so compare rows within a table only. Except for the built-in rows, each is `sq review code` with squadron's instructions.

| Reviewer | Bugs found (of 289) | High (of 50) | Comments that match a known bug | List price a review | Median time |
|---|---|---|---|---|---|
| Built-in, claude-opus-5-6 (high), published | 263 (91.0%) * | 50 | 33% * | $0.56 | 1.1 min |
| Built-in, claude-sonnet-5-6 (high), limit of 10 | 256 (88.6%) | 50 | 41% | $0.28 | 1.0 min |
| **claude-sonnet-5-6 (high)**, run 1 (run 2: 249) | **252 (87.2%)** | 49 | 49% | $0.31 | 0.9 min |
| claude-fable-5-2 (high) | 249 (86.2%) | 50 | 50% | $1.33 | 1.7 min |
| claude-opus-5-6 (high) | 248 (85.8%) | 49 | 51% | $0.64 | 0.8 min |
| claude-opus-5-5 (high) | 221 (76.5%) | 47 | 48% | $0.38 | 0.9 min |
| meta/muse-ember-1.1 | 217 (75.1%) | 44 | 41% | $0.03 | 2.1 min |
| `haiku-line-pass`, run 1 (run 2: 186) | 185 (64.0%) | 43 | 46% | $0.10 | 2.8 min |
| claude-sonnet-5-5 (high) | 184 (63.7%) | 42 | 38% | $0.15 | 0.5 min |
| deepseek/deepseek-v4.1-flash-1214 | 184 (63.7%) | 42 | 35% | $0.02 | 3.2 min |

\* Liatrio's own judge.

- Against claude-sonnet-5-6 (high), 95% ranges in points: built-in on the same model -4.9 to +7.5, claude-fable-5-2 -5.2 to +3.3, claude-opus-5-6 -5.0 to +2.4 (ties); claude-opus-5-5 -16.2 to -4.9, meta/muse-ember-1.1 -18.0 to -5.9, `haiku-line-pass` -28.6 to -17.9.
- The built-in review and squadron's instructions on claude-sonnet-5-6 share 233 bugs; 23 are the built-in's alone and 19 squadron's. Together 275.
- With the first judge, squadron's instructions on claude-sonnet-5-6 found 247, against 254 for the built-in with its limit and about 268 without. Part of that gap is counting: the built-in's nits are scored and squadron's NOTE findings are not.

## The 10-finding limit

The command returns at most 10 findings unless it is given `--max-findings all`. claude-sonnet-5-6 hit the limit on 11 of the 123 pull requests, and 19 of its 35 misses were there. The published claude-opus-5-6 run hit it on 25, with 22 of its 26 misses.

| The 11 pull requests, 84 bugs | Bugs found | Comments a review | Comments that match a known bug |
|---|---|---|---|
| claude-sonnet-5-6 (high), limit of 10 | 65 | 10 | |
| claude-sonnet-5-6 (high), no limit | 79 | 14.4 | 49% |
| claude-opus-5-6 (high), limit of 10, published | 64 | 10 | 55% |
| `haiku-line-pass` | 53 | | |

The rerun found all 65 again and 14 more. With the other 112 reviews unchanged that is 268 of 289 (92.7%). It is put together from two runs, not one full run without the limit. `haiku-line-pass` then adds 6 bugs.

## Checks

- **Judge:** gpt-6.2-sol at medium effort with Code Gauntlet's prompt, over OpenRouter. On 20 of their stored reviews it gave their verdict on 390 of 402 pairs, and credited 40 bugs where they had 41.
- **Second judge:** claude-sonnet-5-5, one call for all of a pull request's comments (`judge_batch.py`), on the Claude login. It agrees with the first on 98 to 99% of pairs.
- **Setup:** the built-in review on claude-opus-5-6 (high), run here on 15 pull requests, found 34 of 38 bugs at $0.54 and 1.1 minutes. The published run found 35 at $0.56 and 1.1 minutes.
- Claude Code 2.1.357 here, 2.1.354 there. The sandboxes here have no git history.

## Limits

One run per row. AI judges decided every match, and nobody checked the 289 bugs by hand; some were first raised by AI reviewers. The pull requests are public, so a model may have seen their fixes.

## What the built-in review does

Read from the transcripts of these runs. It is one agent in one pass, not several: it reads the diff itself, then the code around it (27 tool calls a review on claude-sonnet-5-6). It looks for bugs in three separate ways (line by line, what each removed line used to guarantee, callers and callees of what changed), then checks CLAUDE.md rules. It is told to pass on doubtful findings, it does not verify them, and it returns at most 10.

## What running it takes

- The review runs in a subagent. With `claude -p --json-schema`, the structured answer is in the subagent's transcript and not in the result envelope.
- Each finding has a file, a line, a summary and a failure scenario. In these runs about half the summaries began with a severity: `[important]`, `[nit]` or `[pre_existing]`. With `severity` in the schema every finding has one (slice 957's design).
- When it cannot read the diff it still answers with one finding that says the review was not performed. `builtin.py` treats that as no review.
- One of 65 reviews on claude-opus-5-6 wrote its findings as text and not as the structured answer. `builtin.py` reads both.
- git stops at a global config the sandbox may not read, so `builtin.py` sets `GIT_CONFIG_GLOBAL=/dev/null`.
- The model is the session's model.

## Files

- `setup.py`: one two-commit sandbox per pull request. `builtin.py`: the built-in review over the sandboxes. `review.py`: a squadron reviewer over them.
- `judge.py`: matches comments to bugs, one pair a call. `judge_batch.py`: the second judge. `to_martian.py`: the built-in's reviews of our 50 pull requests in that benchmark's format. `score.py`: the table, beside the published reviewers.
- Outside git, in `~/.config/squadron/gauntlet-20261223/`: the clone of their repository, the sandboxes, every review and every judge reply.
