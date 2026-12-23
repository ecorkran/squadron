---
docType: slice-design
slice: judge-pr-findings-before-posting
project: squadron
parent: user/architecture/380-slices.pull-request-workflow.md
dependencies:
- 382
- 387
- 430
- 953
interfaces:
- 388
dateCreated: 20261222
dateUpdated: 20261223
status: not_started
turns: 26
promptTokens: 1921970
cachedTokens: 1779262
cacheWriteTokens: 142670
completionTokens: 28567
durationSeconds: 288.0
costUsd: 3.781956
usageRounds: 1
pricedRounds: 1
usageByModel:
  claude-fable-5-2:
    rounds: 1
    costUsd: 3.7819563
    completionTokens: 28567
---

# Slice Design: Judge PR Findings Before Posting

## Overview

A reviewer told to find problems reports many that are not real, and every one posted to a pull
request costs its author an answer. 387 gave an operator a place to throw findings out by hand:
save the review, read it, post it with `--from` and `--drop`.

This slice adds `--judge` to `sq review pr --post`. With it, squadron makes one more model call
between the review and the post. The judge reads each `concern` and `fail` finding against the
code at the reviewed commit and answers keep or drop with a reason. Dropped findings are left out
of everything posted, through the code `--drop` already uses. The saved review is not changed; the
judge's answers, model and cost are written to a file beside it.

The judge is the comb that slices 430 and 953 built and measured: the same template, call and
parser. This slice adds no new prompt.

## Value

**User value.** Fewer false findings reach the PR, with no person reading the saved review first.
What was dropped, and why, can be read afterwards.

**Architectural enablement.** 388 posts with nobody looking first. It needs this pass, and it
needs the measurement in D10 to decide whether the pass is on by default.

## Technical Scope

### Included

- `--judge` on `sq review pr`, valid only with `--post`, on a new review and with `--from`.
- The config key `review.pr_judge_model` (a model alias, no default).
- `review/pr_judge.py`: which findings are judged, which ids a set of decisions drops, and the
  record that is saved.
- `cli/commands/review_pr_judge.py`: the checks, the scratch worktree, the call, the printed
  verdicts and the saved record.
- The judge record file beside the saved review (D7).
- The measurement on the 50-PR benchmark (D10), recorded in
  `user/reference/review-recall-results/20261122-martian/RESULTS.md` and `ANSWERS.yaml`.
- `docs/COMMANDS.md`, README and `commands/sq/review.md` gain `--judge` and the config key;
  CHANGELOG line; DEVLOG entry with one recorded live post.

### Excluded

- **A new judge prompt.** The `comb` template is sent unchanged (D2).
- **Judging notes.** Notes get no thread and are not judged; they stay in the summary.
- **More than one judge, or a vote.** One alias, one call. 953's verifier chain stays in recipes.
- **Changing the saved review**, its JSON shape, or its verdict exit code.
- **Changing what `--post`, `--inline`, `--from` and `--drop` do without `--judge`.**
- **A marker or visible text saying a judge ran.** The summary's count line is 387's (D5).
- **A metrology record of the judge call.** The record file is the only store. Slice 955's
  precision report does not read it.
- **Turning the judge on by default.** 388's design decides that from D10's result.

## Dependencies

### Prerequisites

- **387**, shipped: `PostableReview`, `drop_findings`, `post_review`, `--from`, `--drop`, the
  saved JSON's `pr` and `reviewed_sha`.
- **382**, shipped: `ScratchWorktree`, `resolve_and_fetch_pull_request`.
- **430 and 953**, shipped: `call_comb`, `parse_decisions`, the `comb` template, `stage_model`,
  and the refusal of an alias that cannot work (953 D5).
- For D10: the benchmark sandboxes and harness checkout under
  `~/.config/squadron/martian-20261122/`, and `OPENROUTER_API_KEY` for `judge.sh`.

### Interfaces Required

- `recipes.comb_call.call_comb`, `CombCallResult`, `StageModel`; `recipes.stage_config.stage_model`
  and `builtin_template("comb")`.
- `review.review_client.run_review_with_profile` as the injected review call.
- `metrology.recall_run_models.RecallFinding`, `CombVerdict`, `CombDecision`.
- `FetchedRange.head_ref`, `head_sha`, `changed_paths`.
- `review.run_cost.RunCost` for the cost fields.

## Architecture

### Component Structure

```
cli/commands/review_pr.py
  review_pr(...)                gains --judge; calls check_judge_options before anything
                                runs, and judge_before_post just before post_review
cli/commands/review_pr_from.py
  post_saved_review(...)        calls judge_before_post after its own checks (D4)
cli/commands/review_pr_judge.py   new
  check_judge_options(...)      the refusals that need no host call and no model call (D6)
  judge_before_post(...)        worktree → call_comb → record → drop_findings; returns the
                                PostableReview to post, or exits 1
review/pr_judge.py              new; no codehost import, no recipes import
  JUDGED_SEVERITIES             concern and fail, defined once
  judged_findings(review)       the findings sent, in the review's order
  dropped_ids(sent, decisions)  the ids answered DROP
  JudgeRecord                   Pydantic model of the saved file (D7)
  judge_record_path(review_file)
config/keys.py
  REVIEW_PR_JUDGE_MODEL_KEY = "review.pr_judge_model"
recipes/model_ref.py
  the two checks of 953 D5 (tool use, the profile's own key variable) become one function
  that takes a role name and an alias; the verifier refusal calls it with its role
```

`review/pr_judge.py` holds the rules as pure functions, tested without a model or a host. The CLI
module does the I/O. `review/` still imports nothing from `recipes/` or `codehost/`.

### Data Flow

```
new review:   review → save (unchanged) → judge_before_post → post_review
--from FILE:  load → --drop → fetch → PR and head checks → judge_before_post → post_review

judge_before_post(review, review_file, fetched, record, dry_run)
  sent = judged_findings(review)                 concern and fail only
  sent is empty → print "nothing to judge"; return review unchanged; no call, no file
  ScratchWorktree(fetched.head_ref)              the code at the reviewed commit
  call_comb(template=comb, findings=sent as F1..Fn, changed=fetched.changed_paths,
            cwd=worktree, model=stage_model(alias), review_call=run_review_with_profile)
  failure (D6) → report, exit 1, nothing posted
  map F1..Fn back to the review's own ids
  print the verdict lines on stderr (D8)
  dry run → no file written
  else    → write the judge record (D7); a failed write is a failure (D6)
  return drop_findings(review, dropped_ids(...))
```

`post_review` then runs exactly as 387 left it, on a review that has fewer findings.

### State Management

One file per judged post, beside the saved review (D7). Nothing else is kept.

## Technical Decisions

### D1 — The option is `--judge`, and it requires `--post`
Status: decided

`--judge` is a flag with no value. Without `--post` it exits 1 naming the requirement, before any
host call, as `--inline` does. It works on a new review and with `--from`, alone or with
`--inline` and `--drop`. Without it no new code runs.

The model is not named on the command line. A `--judge-model` option was rejected: 388 and an
operator both want one judge per repository, set once, and `sq config set` already does that.

### D2 — The judge is the shipped comb, sent unchanged
Status: decided

The call is `call_comb` with `data/templates/comb.yaml` byte for byte: the truth-only prompt
measured on the 50 PRs (#389's measurement, 953 D4). It gets the findings, the changed-file list
and read-only tools (`read_file`, `list_files`, `grep`) confined to a scratch worktree at the
reviewed commit. Its answers are parsed by `parse_decisions`.

- The judge is not shown the diff. The plan entry said "against the diff and the code"; it is
  edited to say the changed files and the code, which is what the measured prompt gets.
- The comb drops a finding when the claim is wrong, when it is about code the change did not
  touch, or when it is not a behavior defect (style, naming, missing tests). All three are
  findings a PR author should not have to answer.
- A new prompt was rejected: no prompt but this one has numbers, and D10 measures it again on the
  reviewer 388 will use.
- Running the review with a recipe that has `combs` or `verifiers` already filters findings, and
  stays available. It does not cover this slice: it cannot judge a saved review, a recipe with
  `combs` cannot use the default gate's dedupe and category filter, and a verifier never judges
  a `fail`.

### D3 — One call for all findings
Status: decided

Every judged finding goes in one call. That is how the comb was measured, and it costs one prompt
and one tool-reading session, not one per finding. The parser already handles a partial answer:
a finding with no decision line is `UNDECIDED`, and D5 keeps it. One call per finding was
rejected for cost and because nothing measured says it judges better.

### D4 — The judge reads the fetched head, and refuses a head that has moved
Status: decided

The worktree is created from `fetched.head_ref`, as the review's own worktree is, and the changed
files are `fetched.changed_paths`. On a new review these are what was reviewed. With `--from`,
the fetched head must equal the file's `reviewed_sha`; if it does not, the command exits 1 naming
both shas and says to run a new review. This is 387's refusal for `--from --inline`, applied to
`--judge` with or without `--inline`.

Checking out the file's old sha was rejected. The commit may not be in the clone, the changed-file
list would need a second diff, and a judged post of a review of old code is not worth either.

The worktree is new for the judge call and removed after it, on success and failure. On a new
review the reviewer's worktree is already gone by then, and a `--no-tools` review never had one.

### D5 — What a decision does
Status: decided

| Judge's answer for a finding | Result |
|---|---|
| `DROP` | dropped: in no thread, not in the summary, not in the hidden list |
| `KEEP` | posted |
| no line for it (`UNDECIDED`) | posted |
| `note` or `pass` finding (not sent) | posted as 387 posts it |

Dropping is `drop_findings` over the dropped ids, so everything 387 D14 says about `--drop` holds:
kept findings keep their ids, the verdict is the most-severe-wins rule over what is left, and the
summary gains `_Posted {kept} of {total} findings._`. That line is the kept and total counts the
plan asks for. With `--drop` as well, the operator's ids are removed first and are not sent to the
judge; the count line covers both.

The PR does not say that a judge dropped anything. Adding a line was rejected: it changes 387's
summary text for one case, and the record file (D7) is where the dropped findings are read.

`fail` findings are judged, as the plan entry says. 953 D2 kept them from its verifiers because
they are real far more often than concerns; D10 reports dropped `fail` findings separately so
388's design can see what that costs.

### D6 — A judge that cannot answer posts nothing
Status: decided

The operator asked for a judged post. When the judge fails, nothing is written to the PR and the
command exits 1. The saved review is untouched, and the message names it, so the operator can
post it with `--from` (with or without `--judge`) without paying for the review again.

Posting everything unjudged was rejected: 388 runs unattended, and a judge outage would then put
every false finding on every PR. Posting only the summary was rejected as a third behavior nobody
asked for.

Refused before any host call or model call (so a new review is not paid for):

| Condition | Message names |
|---|---|
| `--judge` without `--post` | the requirement |
| `--judge` with `--no-save` | both options: the verdicts are saved beside the review |
| `review.pr_judge_model` unset | the key and `sq config set` |
| The alias is unknown or has no provider profile | the alias |
| The alias has `tool_use` false | the alias: a judge that cannot read the code cannot check a claim |
| The profile's own key variable is unset or empty | the variable |

Failures later, each with exit 1, no host write and one WARNING log line:

| Failure | Also |
|---|---|
| New review, and its save failed or was skipped | no judge call |
| `--from`, and the fetched head is not `reviewed_sha` (D4) | no judge call |
| Worktree cannot be created | rendered by `render_code_host_error` |
| Provider error, including `review.call_timeout_s` | the cost so far is printed |
| The answer has no parseable decision line | the cost is printed |
| The judge record cannot be written | the path is named |

Duplicate decision lines and unknown ids are not failures: the first line for an id wins, the
counts are logged at WARNING and stored in the record.

On a new review the exit code after a successful judged post is the review's own verdict code, as
today: the review's result did not change. A judge failure exits 1 whatever the verdict.

### D7 — The judge record file
Status: decided

Written before any host write, in the directory of the saved review. Its name is the review
file's name with `-review.` replaced by `-judge.` and the extension `.json`:
`pr-42-review.code.md` gives `pr-42-judge.code.json`. The `-judge.` segment keeps it out of every
`*-review.*` glob (metrology discovery, `sq pr create`'s review lookup), as the gate-evidence file
does with `-gate.`.

```json
{
  "schema_version": 1,
  "pr": {"host": "…", "owner": "…", "repository": "…", "number": 42, "url": "…"},
  "reviewed_sha": "…",
  "review_file": "pr-42-review.code.md",
  "judged_at": "2026-12-22T21:04:11Z",
  "judge": {"alias": "…", "model": "…", "profile": "…", "template": "comb", "template_hash": "…"},
  "cost": {"cost_usd": null, "cost_basis": null, "prompt_tokens": 0, "completion_tokens": 0,
           "turns": 0, "duration_seconds": 0.0},
  "counts": {"total": 7, "judged": 5, "kept": 3, "dropped": 2, "undecided": 0,
             "duplicate_decisions": 0, "unknown_ids": 0},
  "dropped_by_operator": ["F007"],
  "decisions": [
    {"id": "F002", "severity": "concern", "category": "…", "summary": "…", "location": "…",
     "verdict": "DROP", "reason": "…"}
  ]
}
```

- `decisions` has one entry per finding sent, in the review's order, with the review's own ids.
  `verdict` is `KEEP`, `DROP` or `UNDECIDED`.
- `cost_usd` is `null` when the provider reported none and the alias has no price. It is never
  written as 0.
- A later judged post of the same review overwrites the file. The summary on the PR is updated in
  place too, so the file always describes what is posted now.
- A dry run writes no file, so it cannot replace the record of a real post.
- A failed judge writes no file. An earlier record stays as it was.

Storing the verdicts inside the saved review was rejected: the review file must stay what the
reviewer found (387 D14), and a markdown review has no place for them.

### D8 — What is printed, and the dry run
Status: decided

On stderr, after the judge call:

```
Judge (ALIAS): 5 judged, 3 kept, 2 dropped, 0 undecided; cost $0.04
  F002 DROP — the reason the judge gave
  F005 DROP — the reason the judge gave
Saved judge verdicts to PATH
```

Only `DROP` and `UNDECIDED` findings get a line. The cost reads `not reported` when unknown. The
last line is absent on a dry run.

`--dry-run` with `--judge` makes the judge call, prints the lines above and then what 387's dry
run prints. Stdout is still exactly the summary and thread bodies. It writes nothing to the host
and no record file.

A real run after a dry run calls the judge again, and the judge may answer differently, so 387's
"dry run equals the next real run" does not hold across a judge call. With `--from`, the dry run
therefore ends with one more stderr line giving the `--drop` list that reproduces it
(`To post exactly this: --from FILE --drop F002,F005`), which posts with no model call.

### D9 — The judge model is `review.pr_judge_model`, with no default
Status: decided

The key holds a model alias. It ships unset and reads as unset, as `benchmark.judge_model` does;
`--judge` refuses naming it (D6). No alias is written into the code. The documentation names the
alias D10 measured best.

The alias is resolved by `stage_model`, so its effort, output limit and `tool_use` come from the
alias registry as for a comb.

### D10 — The judge is measured on the 50-PR benchmark before the slice merges
Status: decided

The harness's `comb.py` already does what this judge does: one call per review, over its
`CONCERN` and `FAIL` findings, with the sandbox at head as the working directory. So the
measurement uses it, with `COMB_TEMPLATE` set to the shipped `src/squadron/data/templates/comb.yaml`.

- **Reviews.** One run of the default code review model on each of the 50 sandboxes. Run 1 of
  954's stored reviews for the current template is used if its 50 JSON files are in `out/`;
  otherwise `run_review.sh` makes one run from the slice branch's build.
- **Judges.** `sol-r` and `opus-high`, each alone: the two aliases with stored truth-comb votes
  (953 D6). Each is a separate `comb/` folder.
- **Scoring.** Three harness entries from the same 50 reviews: no judge, judged by `sol-r`,
  judged by `opus-high`. `convert.py` and `judge.sh` with the judge model of the earlier entries,
  scored by the script 954 used. The entries differ only by the judge, so reviewer run-to-run
  spread does not enter.
- **Recorded** in RESULTS.md as a dated section and in `ANSWERS.yaml`: recall and precision of
  each entry; findings sent, dropped and undecided; the judge calls' cost; every dropped finding
  that matched a golden comment, with its severity and the judge's reason; and dropped `fail`
  findings counted separately.
- The section ends with the numbers 388's design needs: precision gained and real findings lost
  per judge. Whether 388 turns the judge on is written in 388's design, not here.

A test asserts that the judge sends the template `builtin_template("comb")` returns, so the
measured prompt and the shipped call cannot drift apart unnoticed.

## Implementation Details

### API Contracts

```
sq config set review.pr_judge_model ALIAS
sq review pr [TARGET] --post [--inline] --judge [--dry-run]
sq review pr [TARGET] --post [--inline] --from FILE [--drop IDS] --judge [--dry-run]
```

For 388, one function:

```python
def judge_before_post(
    host: CodeHost, record: PullRequestRecord, review: PostableReview, fetched: FetchedRange,
    *, review_file: Path, dry_run: bool, cwd: str,
    dropped_by_operator: Sequence[str] = (),
) -> PostableReview: ...
```

It returns the review to hand to `post_review`, or raises `typer.Exit(1)` after reporting.
`check_judge_options` is called first, once, before a watch pass starts reviewing.

## Integration Points

### Provides to Other Slices

- `--judge` and `judge_before_post`, the pass 388 runs before it posts.
- The judge record file, for anyone asking what was dropped from a PR and why.
- D10's result, which 388's design uses to decide its default.

### Consumes from Other Slices

- 387's `PostableReview`, `drop_findings` and `post_review`, unchanged.
- 382's scratch worktree. A worktree failure is a judge failure (D6).
- 430's comb call and parser, 953's alias checks. A change to the `comb` template changes this
  judge; the test in D10 makes that visible.

## Success Criteria

### Functional Requirements

- [ ] With `--judge`, a finding answered `DROP` is in no thread, not in the summary body and not
      in the hidden unthreaded list; the summary carries `_Posted {kept} of {total} findings._`
      and the verdict the remaining severities give.
- [ ] A finding answered `KEEP`, and one the judge's answer does not mention, are posted.
- [ ] Notes are not sent to the judge and are posted as before.
- [ ] After a judged post the record file exists beside the review with every sent finding's id,
      verdict and reason, the alias, model and cost; the saved review is byte-identical.
- [ ] `--from FILE --judge` posts with one model call (the judge) and leaves FILE byte-identical.
- [ ] `--from FILE --drop F007 --judge`: F007 is not sent to the judge, is in
      `dropped_by_operator`, and the count line covers both kinds of drop.
- [ ] Each row of D6's two tables: exit 1, zero host writes, the WARNING log line, and zero
      model calls where the table says so. For the first table, on a new review, the review
      model is not called either.
- [ ] `--dry-run --judge` records zero host writes and writes no record file; stderr has the
      verdict lines; stdout equals what 387's dry run prints for the same review after
      `--drop` of the same ids.
- [ ] Without `--judge`, the calls recorded and the bodies posted by `--post`, `--inline`,
      `--from` and `--drop` are what 387's tests assert; those test files pass unchanged.
- [ ] The judge's worktree is removed after success, after a provider error and after an
      unparseable answer.
- [ ] D10's section is in RESULTS.md and `ANSWERS.yaml`, with all 50 PRs judged per entry.
- [ ] One recorded live `--post --inline --judge` on a real PR.

### Technical Requirements

- [ ] `ruff format`, `ruff check`, `pyright` clean.
- [ ] `review/pr_judge.py` imports nothing from `codehost` or `recipes`;
      `tests/codehost/test_import_boundaries.py` passes unchanged.
- [ ] No test calls a model, `gh` or the network: the review call is injected and faked.
- [ ] 953's verifier refusal tests pass unchanged after the alias check is shared.
- [ ] The record file is read back by a test through `JudgeRecord` from the exact bytes written.

### Integration Requirements

- [ ] 388 can call `check_judge_options` and `judge_before_post` without another change here.

### Verification Walkthrough

Run in a clone with `gh` authenticated, against an open PR you can comment on that changes at
least one `.py` file. The steps write only to that PR. A review run is not deterministic, so ids
and counts differ between runs.

1. The refusal with no model configured:
   ```
   sq config unset review.pr_judge_model
   sq review pr <n> --post --judge
   ```
   Exits 1 naming `review.pr_judge_model`; no review runs and nothing is posted.
2. Configure the judge with the alias D10 recommends:
   ```
   sq config set review.pr_judge_model <alias>
   ```
3. Review and save, posting nothing:
   ```
   sq review pr <n> --json
   ```
   Stderr names the saved file, `…/pr-<n>-review.code.json`.
4. Preview a judged post:
   ```
   shasum <saved file>
   sq review pr <n> --post --inline --from <saved file> --judge --dry-run
   ```
   Exits 0. Stderr shows `Judge (<alias>): N judged, K kept, D dropped, U undecided; cost …`,
   one line per dropped finding with its reason, the `Threads:` counts, and
   `To post exactly this: --from … --drop …` when D > 0. Stdout is the summary and thread bodies
   without the dropped findings. `ls` shows no `pr-<n>-judge.code.json`, and
   `gh pr view <n> --json comments,reviews` shows nothing new.
5. Post it:
   ```
   sq review pr <n> --post --inline --from <saved file> --judge
   ```
   Exits 0. Stderr ends with `Saved judge verdicts to …/pr-<n>-judge.code.json`, the summary URL
   and the `Threads:` counts. When D > 0 the summary on the PR reads
   `_Posted K' of T findings._`.
6. Read the record and check the review is untouched:
   ```
   jq '.counts, [.decisions[] | select(.verdict == "DROP") | {id, reason}]' <judge file>
   shasum <saved file>
   ```
   The counts match step 5's line, every dropped finding has a reason, and the checksum equals
   step 4's.
7. Check a dropped finding is nowhere on the PR, when D > 0. Take one dropped `summary` from the
   record:
   ```
   gh api repos/<owner>/<repo>/issues/<n>/comments --jq '.[].body' | grep -c -F "<summary>"
   gh api repos/<owner>/<repo>/pulls/<n>/comments --jq '.[].body' | grep -c -F "<summary>"
   ```
   Both print 0.
8. Review, judge and post in one command:
   ```
   sq review pr <n> --post --inline --judge
   ```
   Exits with the review's verdict code. The record file is `pr-<n>-judge.code.json` beside the
   markdown review, and it is the one from this run (`judged_at`).
9. A failing judge posts nothing:
   ```
   sq config set review.pr_judge_model no-such-alias
   sq review pr <n> --post --from <saved file> --judge
   ```
   Exits 1 naming the alias. The summary comment's `updated_at` is unchanged. Set the key back.
10. The benchmark result: the dated section of
    `project-documents/user/reference/review-recall-results/20261122-martian/RESULTS.md` shows
    three entries with 50 PRs each and the lost real findings listed.

### Test Cases

- Review with no `concern` or `fail` finding and `--judge` → no model call, no record file, the
  post is 387's.
- Judge answers `DROP` for every sent finding, notes remain → verdict `PASS`, no review post, the
  summary lists the notes.
- Judge answers for F1 and F3 of three → F2 is `UNDECIDED` in the record and is posted.
- Judge output is prose with no decision line → exit 1, nothing posted, no record file.
- Judge answers `F9: DROP` when three findings were sent → nothing dropped for it,
  `unknown_ids` is 1.
- Two lines for one finding, `KEEP` then `DROP` → kept, `duplicate_decisions` is 1.
- Review ids `F001`, `F004`, `F009` sent as F1..F3, judge drops F2 → `F004` is dropped.
- `--from` a file named `saved.json` (no `-review.` in the name) → record is `saved.judge.json`
  beside it.
- Qualified review name `pr-42-review.code.owner-repo.md` → `pr-42-judge.code.owner-repo.json`.
- Provider reports no cost and the alias has no price → `cost_usd` is `null`, the line reads
  `cost not reported`.
- `--judge` with `--from` after a push, without `--inline` → exit 1 naming both shas; the same
  without `--judge` still posts with the staleness line.
- Record directory is read-only → exit 1 naming the path, nothing posted.
- Judge reason containing `<!-- squadron-finding:` → stored as given in the record; nothing of it
  reaches the PR.
- Worktree creation fails → exit 1, zero model calls, zero host writes.

## Risk Assessment

### Technical Risks

- **The judge drops real findings, and the PR does not show it.** In the stored votes a single
  truth comb's drops were real about one time in six (953's table: `sol-r` 5 of 31, `opus-high`
  9 of 49), on concerns only. `fail` findings are judged here too.
- **The stored measurement is of another reviewer.** Those votes are over `haiku-xhigh` alone.

### Mitigation Strategies

- D10 measures both judges on the reviewer 388 will use and lists every lost real finding and
  every dropped `fail`, before the slice merges. The judge is opt-in, and 388's default waits on
  that section.
- Every drop is in the record file with its reason, and the saved review holds all findings.

## Implementation Notes

### Development Approach

1. `review/pr_judge.py`: selection, id mapping, dropped ids, `JudgeRecord`, the record path. Pure,
   tested without a model.
2. The config key; the shared alias check in `recipes/model_ref.py` with 953's tests unchanged.
3. `cli/commands/review_pr_judge.py`: `check_judge_options` and `judge_before_post` with a faked
   review call and the fake process runner; D6's tables.
4. Wire `--judge` into `review_pr` and `post_saved_review`; dry run; 387's tests unchanged.
5. D10's measurement; RESULTS.md and `ANSWERS.yaml`.
6. `docs/COMMANDS.md`, README, slash-command text, CHANGELOG.
7. Live post; DEVLOG entry.

### Special Considerations

- `cli/commands/review_pr.py` is 509 lines. This slice adds one option and two calls to it and
  nothing else; the judge's code lives in its own module.
- The judge runs with squadron's confined read tools in a scratch worktree of PR code, with
  `setting_sources: []` from the template, as a tool-enabled PR review does. A finding's text is
  model output about untrusted code and goes into the judge prompt as data.
- Release is a patch: a new option and config key on an existing command.
