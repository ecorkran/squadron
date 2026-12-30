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
status: complete
turns: 54
promptTokens: 4855174
cachedTokens: 4577038
cacheWriteTokens: 278054
completionTokens: 76292
durationSeconds: 744.9
costUsd: 8.417364
usageRounds: 4
pricedRounds: 4
usageByModel:
  claude-fable-5-2:
    rounds: 4
    costUsd: 8.417364599999999
    completionTokens: 76292
revision_number: 3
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

## Value

**User value.** Fewer false findings reach the PR, with no person reading the saved review first.
What was dropped, and why, can be read afterwards.

**Architectural enablement.** 388 posts with nobody looking first. It needs this pass, and it
needs the measurement in D10 to decide whether the pass is on by default.

## Technical Scope

### Included

- `--judge` on `sq review pr`, valid only with `--post`, on a new review and with `--from`.
- The config key `review.pr_judge_model` (a model alias, no default), registered in
  `CONFIG_KEYS`.
- The judge call, its failure type and the judge record file (D7).
- The measurement on the 50-PR benchmark (D10), with the harness script `judge_pr.py` that runs
  the shipped judge, recorded in
  `user/reference/review-recall-results/20261122-martian/RESULTS.md` and
  `user/reference/review-recall-results/ANSWERS.yaml`.
- `docs/COMMANDS.md`, README, `commands/sq/review.md` and its agent twin
  `commands/agents/sq-review/SKILL.md` gain `--judge` and the config key;
  CHANGELOG line; DEVLOG entry with one recorded live post. The two command files also add
  `--judge` to the flags passed only when the operator typed them, and D6's retry rule; their
  sentence "Do not re-run the review to retry the post" stays.

### Excluded

- **A new judge prompt.** The `comb` template is sent unchanged (D2).
- **Judging notes.** Notes get no thread and are not judged; they stay in the summary.
- **More than one judge, or a vote.** One alias, one call. 953's verifier chain stays in recipes.
- **Changing the saved review** after it is written. Its JSON gains one key, `complete` (D5).
- **Changing what `--post`, `--inline`, `--from` and `--drop` do without `--judge`.**
- **A marker or visible text saying a judge ran.** The summary's count line is 387's (387 D14).
- **Closing a thread from an earlier post** when a later judged post drops its finding. Squadron
  never touches an existing thread (387), so "dropped" means no new thread.
- **A metrology record of the judge call.** The record file is the only store.
- **Turning the judge on by default.** 388's design decides that from D10's result.

## Dependencies

### Prerequisites

- **387**, shipped: `PostableReview`, `drop_findings`, `post_review`, `--from`, `--drop`.
- **382**, shipped: `ScratchWorktree`, and the two-root rule for convention inputs.
- **430 and 953**, shipped: `call_comb`, `parse_decisions`, the `comb` template, `stage_model`,
  `recall_findings`, and the refusal of an alias that cannot work (953 D5).
- For D10: the benchmark sandboxes and harness checkout under
  `~/.config/squadron/martian-20261122/`, `OPENROUTER_API_KEY` for `sol-r`, and the Claude
  subscription for scoring.

## Architecture

### Component Structure

```
recipes/pr_judge.py             new; no codehost import, no typer import
  judged_findings(review)       findings whose level is in SCORED_SEVERITIES (review/models.py)
                                and whose category is not COVERAGE_CATEGORY (D5)
  judge_review(...)             converts, calls call_comb, maps the answers back; → Judgement
  Judgement                     alias, model, decisions by review id, RunCost, the
                                duplicate and unknown-id counts; dropped_ids
  JudgeError                    the one failure type (D6)
  JudgeRecord                   Pydantic model of the saved file (D7)
  judge_record_path(review_file)
recipes/recipe_outcome.py
  recall_findings               gains a form taking StructuredFinding (summary as the title,
                                severity upper-case as ReviewFinding has it, the review's
                                own ids), sharing the existing field building, so the comb is sent the same text
recipes/model_ref.py
  the two checks of 953 D5 (tool use, the profile's own key variable) become one function
  that returns the reason text for a role name and an alias; the verifier refusal wraps it
  in its recipe refusal, messages unchanged
config/keys.py
  REVIEW_PR_JUDGE_MODEL_KEY = "review.pr_judge_model", with its ConfigKey entry in
  CONFIG_KEYS (a string, no default), as benchmark.judge_model has
cli/commands/review_pr_judge.py   new
  check_judge_options(...)      D6's first table; returns the judge's StageModel
  run_judge(...)                builds the review call (D4) and runs judge_review, in the
                                worktree it is given or in a scratch one it makes
  apply_judgement(...)          prints (D8), writes the record (D7), returns
                                drop_findings(review, judgement.dropped_ids) with the
                                verdict of D5
  judge_failure(...)            a JudgeError as the exit both sq review pr paths raise (D6)
cli/commands/refusal.py         new; review_pr_from.py's _refuse, shared with the judge module
review/postable_review.py       gains `complete` (D5)
review/saved_pr_review.py       reads `complete`; drop_findings carries it through, its
                                verdict rule unchanged
cli/commands/review_pr.py       gains --judge and the calls below; its save step adds
                                `complete` to the JSON keys (D5)
cli/commands/review_pr_from.py  post_saved_review calls run_judge and apply_judgement
```

The judge lives in `recipes/`, which already imports `review.models` and the metrology decision
types. `review/` gains no import.

### Data Flow

```
new review, tools on:   review in its worktree → save → run_judge in the same worktree →
                        worktree removed → apply_judgement → post_review
new review, --no-tools: review → save → run_judge in a scratch worktree → apply_judgement
                        → post_review
--from FILE:            load → --drop → fetch → PR and head checks → run_judge in a scratch
                        worktree → apply_judgement → post_review

judge_review(review, worktree, changed_paths, model, review_call)
  sent = judged_findings(review); empty → a Judgement with no decisions, no call
  call_comb(template=builtin_template("comb"), findings=list(recall_findings(sent)),
            changed="\n".join(changed_paths), cwd=worktree, model=model,
            review_call=review_call)
  provider error, or every finding sent is UNDECIDED or has no entry → JudgeError (D6)
  map F1..Fn back to the review's own ids → Judgement
```

The save always comes before the judge call, so a judge that fails or is interrupted cannot lose
the review. On the tools path, with `--judge`, `persist.run(result)` is called inside the worktree
block just before `run_judge`. It saves only once, so the call after the block, which stays where
it is, returns the same outcome, and without `--judge` nothing moves. `apply_judgement` gets the saved review's path from the list the save step fills, or `None` when
the review was not saved. `post_review` then runs exactly as 387 left it, on a review that has
fewer findings.

### State Management

One record file per judged review, beside the saved review (D7). Nothing else is kept.

## Technical Decisions

### D1 — The option is `--judge`
Status: decided

`--judge` is a flag with no value. It works on a new review and with `--from`, alone or with
`--inline` and `--drop`. Without it no new code runs.

The model is not named on the command line: it is set once with `sq config set` (D9).

### D2 — The judge is the shipped comb, sent unchanged
Status: decided

The call is `call_comb` with `data/templates/comb.yaml` byte for byte: the truth-only prompt
measured on the 50 PRs (953 D4). It gets the findings, the changed-file list and read-only tools
(`read_file`, `list_files`, `grep`) confined to a worktree at the reviewed commit. Its answers
are parsed by `parse_decisions`.

- The judge is not shown the diff; the plan entry says the same.
- The comb drops a finding when the claim is wrong, when it is about code the change did not
  touch, or when it is not a behavior defect (style, naming, missing tests). All three are
  findings a PR author should not have to answer.
- A new prompt was rejected: no prompt but this one has numbers.
- A recipe with `combs` or `verifiers` stays available, but cannot judge a saved review.

### D3 — One call for all findings
Status: decided

Every judged finding goes in one call. That is how the comb was measured, and it costs one prompt
and one tool-reading session, not one per finding. A finding with no decision line is
`UNDECIDED`, and D5 keeps it.

### D4 — The judge reads PR code from one worktree, and everything else from the checkout
Status: decided

- **Code.** The judge's working directory is a scratch worktree at `fetched.head_ref`, and the
  changed files are `fetched.changed_paths`. A tool-enabled new review already has that worktree,
  and the judge runs in it before it is removed, so one invocation makes one worktree. A
  `--no-tools` review and `--from` have none, so `run_judge` makes one for the call. It is a
  `ScratchWorktree` with its own run id, entered as a context manager, so every invariant the
  architecture sets for the review's worktree holds for it unchanged: the lock, the orphan
  sweep, submodules, and removal on success, failure and timeout.
- **Conventions and config.** The architecture's two-root rule holds for the judge. The review
  call is `run_review_with_profile` with `convention_root` set to the operator's checkout and
  `setting_sources_override=[]`, as a tool-enabled review's call has them.
  `review.pr_judge_model` is read from the checkout. Nothing a PR changes can pick the judge or
  add to its instructions.
- **A head that has moved.** With `--from`, the fetched head must equal the file's
  `reviewed_sha`; if it does not, the command exits 1 naming both shas and says to run a new
  review. This is 387's refusal for `--from --inline`, applied to `--judge` with or without
  `--inline`. Checking out the file's old sha was rejected: the commit may not be in the clone,
  and the changed-file list would need a second diff.

### D5 — What a decision does
Status: decided

| Judge's answer for a finding | Result |
|---|---|
| `DROP` | dropped: no new thread, not in the summary, not in the hidden list |
| `KEEP` | posted |
| no line for it (`UNDECIDED`), when at least one other finding has a decision | posted |
| `note` or `pass` finding (not sent) | posted as 387 posts it |
| Squadron's own coverage finding, category `COVERAGE_CATEGORY` (not sent) | posted |

Dropping is `drop_findings` over the dropped ids, so everything 387 D14 says about `--drop` holds:
remaining findings keep their ids, the verdict is the most-severe-wins rule over what is left, and
the summary gains `_Posted {kept} of {total} findings._`. That line is the kept and total counts
the plan asks for. With `--drop` as well, the operator's ids are removed first and are not sent to
the judge; the count line covers both.

**An incomplete judged review never becomes PASS.** A recipe review with a failed stage has the
verdict UNKNOWN or FAIL whatever its findings say (`merged_verdict`), and the most-severe-wins
rule alone would turn it into PASS once its findings are dropped. So `PostableReview` gains
`complete: bool | None`, taken from `result.recipe.complete` (true for a review that is not a
recipe). A PR review's saved JSON gains the same key: the save step in `review_pr.py` adds it to
the keys it passes as `json_fields`, and `PrTarget.json_fields()` is unchanged. `drop_findings`
carries `complete` through and keeps 387's verdict rule, so `--drop` without `--judge` behaves
as 387 left it; the same gap there is issue #424. `apply_judgement` sets the verdict of the
review it returns when `complete` is false: with `verdict_from_severities(f.level for f in
kept)`, FAIL when that is not PASS, otherwise UNKNOWN. That holds when nothing was judged or
dropped too, since `--drop` may already have made the verdict PASS. `merged_verdict` itself cannot be called,
because it takes `ReviewFinding`s. A file saved before this version has no `complete` (`None`),
and `--judge` refuses it (D6).

The PR does not say that a judge dropped anything. Adding a line was rejected: it changes 387's
summary text for one case, and the record file (D7) is where the dropped findings are read.

The coverage finding says the review itself read too little or was cut off. The judge cannot
check that against the code, and dropping it would turn an imposed CONCERNS into PASS, so it is
never sent and never dropped.

`fail` findings are judged, as the plan entry says. 953 D2 kept them from its verifiers because
they are real far more often than concerns; D10 reports dropped `fail` findings separately so
388's design can see what that costs.

### D6 — A judge that cannot answer posts nothing
Status: decided

The operator asked for a judged post. When the judge fails, nothing is written to the PR and the
command exits 1. A new review is still saved first, as without `--judge`. The message names the
saved review and the retry. One saved with `--json` is retried with `--post --from FILE --judge`,
with no second review; the message gives the whole command. A markdown review cannot be read by
`--from`, so its retry is a new review. A retry command built for a `--dry-run` call ends in
`--dry-run`, so a preview is not retried as a real post. A session runs either only when the
operator asks. Posting everything unjudged was rejected: an
outage would put every false finding on every PR 388 watches.

Refused by `check_judge_options` before any host call or model call (so a new review is not paid
for):

| Condition | Message names |
|---|---|
| `--judge` without `--post` | the requirement |
| `review.pr_judge_model` unset | the key and `sq config set` |
| The alias is unknown or has no provider profile | the alias |
| The alias has `tool_use` false | the alias: a judge that cannot read the code cannot check a claim |
| The profile's own key variable is unset or empty | the variable |

Failures later. `judge_review`, `run_judge` and `apply_judgement` raise `JudgeError`; they never
exit the process.
The two `sq review pr` paths turn it into exit 1 with no host write and one WARNING log line, and
388 can catch it and go on to the next PR.

| Failure | Also |
|---|---|
| `--from`, and the fetched head is not `reviewed_sha` (D4) | no judge call |
| `--from`, and FILE has no `complete` key (D5) | no host call, no judge call; the message says to save the review again |
| Worktree cannot be created, or `git worktree add` times out | no judge call |
| Provider error, including `review.call_timeout_s` | the cost so far is in the message |
| No decision for any finding sent: no decision line, or lines for unknown ids only | the cost is in the message |
| The review was saved, and its record cannot be archived or written (D7) | raised by `apply_judgement`, after the judge call |

`DecisionParse.is_empty` covers only the first half of the no-decision row. When there are lines for
unknown ids only, `parse_decisions` fills every id sent as `UNDECIDED` and `is_empty` is false, so
`judge_review` must check that at least one finding sent is `KEEP` or `DROP`.

`run_judge` turns `WorktreeError` and `ProcessTimedOutError` into `JudgeError`. Any other
exception is not caught: it ends the command as it would from the review, with the review saved
and nothing posted.

The save does not gate the post, as the architecture requires. When the review was not saved
(`--no-save`, or the save failed) there is no record: a WARNING says so, the post goes ahead,
and the verdict lines on stderr (D8) are the only account of what was dropped. When the review
was saved, the record gates the post: a record that cannot be written is the last row above.

On a new review the exit code after a judged post follows the judged verdict, the one the
summary shows, so the command and the PR say the same thing. The saved review keeps the
reviewer's verdict. A judge failure exits 1 whatever the verdict. With `--from` a judged post that
goes through exits 0, as every `--from` post does (387 D14): no review ran.

### D7 — The judge record file
Status: decided

Written by `apply_judgement` before the post, in the directory of the saved review. Its name is
the review file's whole name with `-review.` replaced by `-judge.`, and `.json` added:
`pr-42-review.code.md` gives `pr-42-judge.code.md.json`. Each review file has its own record
name, the name can never equal the review's, and the `-judge.` segment keeps it out of every
`*-review.*` glob, as the gate-evidence file does with `-gate.`.

```json
{
  "review_file": "pr-42-review.code.md",
  "review_sha256": "…",
  "reviewed_sha": "…",
  "judged_at": "2026-12-22T21:04:11Z",
  "judge": {"alias": "…", "model": "…"},
  "cost": {},
  "duplicate_decisions": 0,
  "unknown_ids": 0,
  "decisions": [{"id": "F002", "verdict": "DROP", "reason": "…"}]
}
```

- `decisions` has one entry per finding sent, in the review's order, with the review's own ids.
  `verdict` is `KEEP`, `DROP` or `UNDECIDED`. `reason` is null when the judge gave none. The
  finding's text is in the review file, by id.
- `review_sha256` is over the review file's bytes. A new review of the same PR takes the review
  file's name and archives the old file, and the old record stays until the new review is judged.
  The digest says which review a record is about; ids alone would match the wrong one.
- Before a record is written over an existing one, `apply_judgement` calls
  `archive_existing_review` on the record's path, so the earlier record goes to `archive/` as the
  earlier review did. A false return is a record that cannot be written.
- `cost` is `RunCost.json_fields()` as it is: the keys a saved review's JSON has, null when not
  reported.
- The record says what the judge decided about that review. It does not say a post went through:
  it is written before the post, so a post that fails partway still has it. A record that cannot
  be written stops the post (D6).
- The record is written with `write_new_file(..., force=True)` (`core/file_write.py`): a
  temporary file in the same directory, moved over the target, so an interrupted write leaves
  the earlier record whole.
- A dry run writes no record file. A failed judge writes no record file.

Storing the verdicts inside the saved review was rejected: the review file must stay what the
reviewer found (387 D14).

### D8 — What is printed, and the dry run
Status: decided

On stderr, from `apply_judgement`:

```
Judge (ALIAS): 5 judged, 2 dropped, 0 undecided; cost $0.04 (provider)
  F002 DROP — the reason the judge gave
  F005 DROP — the reason the judge gave
Saved judge verdicts to PATH
```

Only `DROP` and `UNDECIDED` findings get a line. The cost is
the text every review prints, with its basis; an unknown one reads `cost not reported`. The
last line is absent on a dry run and when no record was written.

A review with no finding to judge makes no worktree, no call and no record. It prints one line,
`Judge (ALIAS): nothing to judge`, and no warning about an unsaved record. A dry run does not
print that warning either, since it never writes a record.

`--dry-run` with `--judge` makes the judge call, prints the lines above and then what 387's dry
run prints. Stdout is still exactly the summary and thread bodies. It writes nothing to the host
and no record file. A real run afterwards calls the judge again and may get different answers, so
387's "dry run equals the next real run" holds only for the same judgement.

### D9 — The judge model is `review.pr_judge_model`, with no default
Status: decided

The key holds a model alias. It ships unset and reads as unset, as `benchmark.judge_model` does;
`--judge` refuses naming it (D6). No alias is written into the code. The documentation names
`sol-r`, the alias D10 measures, with the measured numbers.

The alias is resolved by `stage_model`, so its effort, output limit and `tool_use` come from the
alias registry as for a comb.

### D10 — The judge is measured on the 50-PR benchmark before the slice merges
Status: decided

The measurement runs the shipped judge, not the harness's `comb.py`, which has its own call and
its own decision parser. A script `judge_pr.py` is added to the harness folder. For each stored
review JSON it calls `judge_review`, with D4's review call, the sandbox at head as the worktree
and the sandbox's changed files. It writes the file shape `comb.py` writes, so `convert.py` reads
it as it reads a comb's.

- **Reviews.** No new reviews. The two stored runs of the default reviewer, `haiku-line-pass`,
  are judged: `out/{name}-lp-new-1.json` and `-2.json` for the 50 cases in `cases.json`, by each
  case's `name`. The glob `out/*-lp-new-1.json` is not the input: it also matches ten earlier
  cases that are not in `cases.json`. These files have no `pr`, `reviewed_sha`, `complete` or
  finding descriptions in `structured_findings`, so `judge_pr.py` builds each `PostableReview`
  itself: descriptions come from `findings`, which is in the same order, the sha is the
  sandbox's head, and `complete` is true, since the harness scores findings and not the verdict.
- **Roots.** The worktree and `convention_root` are both the case's sandbox, the directory the
  stored reviews ran in.
- **What counts as kept.** `convert.py` posts only the indexes in `kept`. `kept` is therefore every
  finding D5 posts: `KEEP`, `UNDECIDED`, and those not sent. Findings in `outside_change` are not
  posted on a PR and are in neither entry.
- **Judge.** `sol-r`, the first verifier of the shipped verified recipe (953 D6). It now resolves
  to `openai/gpt-6.2-sol`; the earlier sol-r numbers in RESULTS.md and `ANSWERS.yaml` are GPT-6.1
  Sol. The new entries therefore name the model id, not only the alias.
- **Scoring.** Four harness entries, unjudged and judged for each run, through `convert.py` and the
  harness's judge step with `claude-sonnet-5-5` through `judge_sdk_proxy.py`, as every entry since
  2026-12-15 was scored. A run's two entries differ only by the judge, so reviewer run-to-run
  spread does not enter.
- **Recorded** in RESULTS.md as a dated section and in `ANSWERS.yaml`: recall and precision of
  each entry; findings sent, dropped and undecided; the judge calls' cost; every dropped
  finding that matched a golden comment, with its severity and the judge's reason; and dropped
  `fail` findings counted separately. Whether 388 turns the judge on is written in 388's design.

## Implementation Details

### API Contracts

```
sq config set review.pr_judge_model ALIAS
sq review pr [TARGET] --post [--inline] --judge [--dry-run]
sq review pr [TARGET] --post [--inline] --from FILE [--drop IDS] --judge [--dry-run]
```

Called by `run_judge` and by `judge_pr.py`:

```python
async def judge_review(
    review: PostableReview, *, worktree: Path, changed_paths: Sequence[str],
    model: StageModel, review_call: ReviewCall,
) -> Judgement: ...          # raises JudgeError
```

For 388, which calls these three and not `judge_review`:

```python
def check_judge_options(*, judge: bool, post: bool, checkout_cwd: str) -> StageModel | None: ...
    # None without --judge. A row of D6's first table is logged at WARNING, printed, and
    # raised as typer.Exit(1).

def run_judge(
    review: PostableReview, *, model: StageModel, runner: ProcessRunner,
    record: PullRequestRecord, fetched: FetchedRange, checkout_cwd: str,
    worktree: Path | None = None,
) -> Judgement: ...          # raises JudgeError

def apply_judgement(
    review: PostableReview, judgement: Judgement, *, review_file: Path | None, dry_run: bool,
) -> PostableReview: ...     # prints, writes the record, drops; raises JudgeError
```

`run_judge` passes `fetched.changed_paths`, and as the review call `run_review_with_profile`
with `convention_root=checkout_cwd` and `setting_sources_override=[]` bound; `call_comb` passes
neither. With `worktree=None` it makes the `ScratchWorktree` of D4 from `runner`, `record`,
`fetched.head_ref`, `checkout_cwd` and a run id it makes as `review_pr` makes its own.

`run_judge` is synchronous: it runs `judge_review` with `asyncio.run`, as the review commands
run their calls. A caller that already has a running event loop calls it through
`asyncio.to_thread`.

## Integration Points

### Provides to Other Slices

- `--judge`, and `check_judge_options`, `run_judge` and `apply_judgement`, the pass 388 runs
  before it posts. A judge failure reaches 388 as `JudgeError`.
- The judge record file, for anyone asking what was dropped from a PR and why.
- D10's result, which 388's design uses to decide its default.

### Consumes from Other Slices

- 387's `PostableReview`, `drop_findings` and `post_review`, unchanged.
- 382's scratch worktree.
- 430's comb call and parser, 953's alias checks. A change to the `comb` template changes this
  judge.

## Success Criteria

### Functional Requirements

- [x] With `--judge`, a finding answered `DROP` gets no new thread and is not in the summary
      body or the hidden unthreaded list; the summary carries `_Posted {kept} of {total} findings._`
      and the verdict the remaining severities give.
- [x] Notes and squadron's coverage finding are not sent to the judge and are posted as before.
- [x] After a judged post the record file exists beside the review with every sent finding's id,
      verdict and reason, the alias, model and cost; the saved review is byte-identical.
- [x] `--from FILE --judge` posts with one model call (the judge) and leaves FILE byte-identical.
- [x] `--from FILE --drop F007 --judge`: F007 is not sent to the judge, and the count line covers
      both kinds of drop.
- [x] A judged post of an incomplete review never shows PASS.
- [x] Each row of D6's first table: exit 1, zero host calls, zero model calls (on a new review
      the review model is not called either).
- [x] Each row of D6's second table: `JudgeError` from the judge functions (the two `--from` file
      checks are refused by the command itself, with no judge call); from the command,
      exit 1, zero host writes and the WARNING log line. On a new review, tools on or off, the
      review file exists before the judge's review call is made.
- [x] On a new review the exit code is the judged verdict's, equal to the verdict in the posted
      summary.
- [x] The judge's review call carries `convention_root` equal to the checkout and
      `setting_sources_override=[]`, and its `cwd` input is the worktree.
- [x] A tool-enabled new review with `--judge` creates one scratch worktree; the worktree the
      judge used is removed after success, after a provider error and after an unparseable
      answer.
- [x] `--dry-run --judge` records zero host writes and writes no record file; stderr has the
      verdict lines; stdout equals what 387's dry run prints for the same review after
      `--drop` of the same ids.
- [x] Without `--judge`, the calls recorded and the bodies posted by `--post`, `--inline`,
      `--from` and `--drop` are what 387's tests assert; those test files pass unchanged.
- [x] `sq config set`, `get` and `unset` accept `review.pr_judge_model`.
- [x] D10's section is in RESULTS.md and `ANSWERS.yaml`, with all 50 PRs in each of the four
      entries, the judged entries produced by `judge_review` through `judge_pr.py`.
- [x] One recorded live `--post --inline --judge` on the scratch draft PR of the walkthrough.

### Technical Requirements

- [x] `ruff format`, `ruff check`, `pyright` clean.
- [x] `tests/codehost/test_import_boundaries.py` gains one case asserting that
      `recipes/pr_judge.py` imports nothing from `squadron.codehost` or `squadron.cli`; its
      existing cases pass unchanged.
- [x] No test calls a model, `gh` or the network: the review call is passed in and faked.
- [x] 953's verifier refusal tests pass unchanged after the alias check is shared.
- [x] The record file is read back by a test through `JudgeRecord` from the exact bytes written.

### Integration Requirements

- [x] 388 can call `check_judge_options`, `run_judge` and `apply_judgement`, and catch
      `JudgeError`, without another change here.

### Verification Walkthrough

Run on 2026-12-23 against a scratch draft PR on this repository, #426 (closed afterwards, branch
deleted): a branch from `origin/main` that added two faulty functions, `append_lines` and
`last_lines`, to `src/squadron/core/file_write.py`. `<n>` is the PR's number, and `sq` is this
slice's build (`uv run sq`). `OPENROUTER_API_KEY` must be set for `sol-r`. A review run is not
deterministic, so ids and counts differ between runs; the outputs quoted are that run's. Put
`review.pr_judge_model` back to what it was when done.

1. The refusal with no model configured:
   ```
   sq config unset review.pr_judge_model
   sq review pr <n> --post --judge
   ```
   Exits 1; no review runs and nothing is posted. The message appears twice, once as the WARNING
   log line and once in red:
   ```
   --judge needs a model: review.pr_judge_model is unset. Set it with `sq config set review.pr_judge_model ALIAS`.
   ```
2. Configure the judge:
   ```
   sq config set review.pr_judge_model sol-r
   ```
3. Review and save, posting nothing:
   ```
   sq review pr <n> --json
   ```
   Stderr names the saved file, `…/pr-<n>-review.code.json` (with an owner and repository
   segment when the reviews directory is shared between repositories). The exit code is the
   review's verdict: 2 in the run, a FAIL with 7 findings (4 `fail`, 2 `concern`, 1 note).
4. Preview a judged post:
   ```
   shasum <saved file>
   sq review pr <n> --post --inline --from <saved file> --judge --dry-run
   ```
   Exits 0. Stderr:
   ```
   Judge (sol-r): 6 judged, 0 dropped, 0 undecided; cost $0.0096 (alias_pricing)
   would create
   Threads: 6 would be posted, 0 already on the pull request, 1 in the summary only
     (1 note)
   ```
   with one line per dropped or undecided finding when there is one. Stdout is the summary and
   thread bodies. `ls` shows no `pr-<n>-judge.code.json.json`, and
   `gh pr view <n> --json comments,reviews` shows nothing new.
5. Post it:
   ```
   sq review pr <n> --post --inline --from <saved file> --judge
   ```
   Exits 0. Stderr shows the judge line, then `Saved judge verdicts to
   …/pr-<n>-judge.code.json.json`, then the summary URL, the review URL when a thread was posted,
   and the `Threads:` counts (6 posted). When a finding was dropped the summary on the PR has the
   `_Posted … of … findings._` line.
6. Read the record and check the review is untouched:
   ```
   jq '[.decisions[] | select(.verdict == "DROP")]' <judge file>
   jq -r .review_sha256 <judge file>
   shasum -a 256 <saved file>
   shasum <saved file>
   ```
   Every dropped finding has a reason and their number is step 5's D. The two SHA-256 values are
   equal, and the last checksum equals step 4's.
7. Check a dropped finding is nowhere on the PR, when D > 0. Take one dropped id from the record
   and its `summary` from the saved review:
   ```
   gh api repos/<owner>/<repo>/issues/<n>/comments --jq '.[].body' | grep -c -F "<summary>"
   gh api repos/<owner>/<repo>/pulls/<n>/comments --jq '.[].body' | grep -c -F "<summary>"
   ```
   Both print 0. In the run D was 0, since the planted faults are real. To give the judge
   something to drop, copy the saved file into an empty directory, append one false finding to
   both its `findings` and `structured_findings` (a new id, severity `concern`), and post the
   copy with `--post --from <copy> --judge`. The run's false claim, that `write_new_file` ignores
   `force`, was dropped with
   `F008 DROP — `force=False` uses exclusive creation mode and raises `FileExistsError` rather than overwriting the target.`;
   the summary then read `_Posted 7 of 8 findings._`, both `grep` counts were 0, and the record
   was written beside the copy.
8. Review, judge and post in one command:
   ```
   sq review pr <n> --post --inline --judge
   ```
   Exits with the code of the verdict the posted summary shows (2, FAIL, in the run). The record
   is `pr-<n>-judge.code.md.json` beside the markdown review. After step 5 the threads are
   already on the PR, so the run printed `0 posted, 4 already on the pull request`.
9. A judge that cannot run posts nothing:
   ```
   sq config set review.pr_judge_model no-such-alias
   sq review pr <n> --post --from <saved file> --judge
   ```
   Exits 1 with `judge 'no-such-alias' has no provider profile`. The summary comment's
   `updated_at` is unchanged. Set the key back to `sol-r`.
10. The benchmark result: the section "Added 2026-12-23: the PR judge on the 50 public PRs" of
    `project-documents/user/reference/review-recall-results/20261122-martian/RESULTS.md` shows
    the four entries with 50 PRs each and the lost real findings listed.

**Caveats found in the run**

- A judge call also prints `comb review (model=…) produced no usable '## Summary' verdict and no
  parseable findings; verdict left UNKNOWN` on stderr. The comb template has no verdict section,
  so every caller of it gets this parser WARNING; the judge's KEEP and DROP lines are read
  normally.
- The default review recipe prints the same kind of WARNING for its `dedupe` stage, and the
  Claude Agent SDK prints a `CanUseToolShadowedWarning`. Neither comes from this slice.

### Test Cases

- Review with no `concern` or `fail` finding and `--judge` → no model call, no record file, the
  post is 387's.
- Judge answers `DROP` for every sent finding, notes remain → verdict `PASS`, no inline threads;
  the summary is posted and lists the notes.
- Incomplete recipe review, the judge drops every concern and fail → verdict `UNKNOWN`; the same
  ids through `--drop` without `--judge` → 387's verdict.
- Incomplete recipe review, the judge drops one of two concerns → verdict `FAIL`.
- `--from` a file with no `complete` key: with `--judge` → exit 1, no judge call; without it →
  posted as 387 posts it.
- `--from FILE --judge` where the fetched head is not the file's `reviewed_sha` → exit 1 naming
  both shas, no judge call, no host write.
- Only `F9: KEEP` answered for three sent findings → `JudgeError`, no host write.
- A PR reviewed and judged, then reviewed again without the judge → the old record's
  `review_sha256` does not match the new review file.
- Judge answers for F1 and F3 of three → F2 is `UNDECIDED` in the record and is posted.
- Judge answers `F1: KEEP` and `F9: DROP` when three were sent → posted, `unknown_ids` is 1.
- Two lines for one finding, `KEEP` then `DROP` → kept, `duplicate_decisions` is 1.
- Review ids `F001`, `F004`, `F009` sent as F1..F3, judge drops F2 → `F004` is dropped.
- `--from` a file named `saved.json` → record is `saved.json.json`; `saved.json` is unchanged.
- `pr-42-review.code.md` and `pr-42-review.code.json` in one directory, each judged → two record
  files, neither overwritten by the other.
- Provider reports no cost and the alias has no price → `cost_usd` is `null`, the line reads
  `cost not reported`.
- New review with `--no-save --judge` → judged and posted, no record file, a WARNING says the
  verdicts were not saved.
- Review saved, record cannot be written → exit 1 naming the path, no host write.
- A review file judged twice → the first record is in `archive/`, the second beside the review.
- `git worktree add` times out on `--from --judge` → exit 1, no judge call, no host write.
- Record write fails after the temporary file is written, an earlier record present → the
  earlier record's bytes are unchanged and no temporary file is left.
- Judged post whose summary write fails → exit 1; the record file exists and holds the decisions.
- Review whose only gating finding is the coverage finding, `--judge` → no model call; it is
  posted and the verdict stays `CONCERNS`.
- Coverage finding beside two concerns the judge drops → it is posted; verdict `CONCERNS`.
- A finding with an open thread from an earlier post is dropped by a later judged post → the
  thread is untouched; the finding is not in the new summary.
- Judge raises an error that is not a provider error on a tool-enabled new review → the review
  file is on disk.

## Risk Assessment

### Technical Risks

- **The judge drops real findings, and the PR does not show it.** The nearest measurement is the
  verifier chain in RESULTS.md (added 2026-12-14). This judge is `sol-r` alone, and it also
  judges `fail` findings and findings both reviewers raised, which that run never sent.
- **The PR's own code can address the judge.** The judge reads the changed files, so a comment
  written for it can argue that a finding is false, and the PR shows only the count line. The
  reason is in the record file. 388's design must take this into account before it judges PRs from
  outside contributors unattended.
- **A finding's text is model output about untrusted code**, sent to the judge in the comb's
  measured format with no fence around it, as recipe reviews of a PR already send it. Text that
  steers the judge can make it answer DROP for a real finding, which then is not on the PR and
  leaves no sign there. It can do nothing else: the judge's tools are read-only and confined to
  the worktree, and only its KEEP and DROP lines are used. Fencing the findings was not added:
  a fence does not stop prose aimed at the judge, and the architecture's fence rule covers the
  PR's title, body, issues and comments, which the judge is not sent.

### Mitigation Strategies

- D10 measures this judge on those findings and lists every lost real finding and every dropped
  `fail`, before the slice merges. The judge is opt-in, and 388's default waits on that section.
- Every drop is printed with its reason and stored in the record file, and the saved review holds
  all findings.

## Implementation Notes

### Development Approach

1. `recipes/pr_judge.py` and the `StructuredFinding` form of `recall_findings`: selection, the
   call with a faked review call, id mapping, `JudgeError`, `JudgeRecord`, the record path.
2. The config key and its registry entry; the shared alias check in `recipes/model_ref.py` with
   953's tests unchanged.
3. `cli/commands/review_pr_judge.py`: `check_judge_options`, `run_judge`, `apply_judgement`;
   D6's tables.
4. Wire `--judge` into `review_pr` and `post_saved_review`; dry run; 387's tests unchanged.
5. D10's measurement; RESULTS.md and `ANSWERS.yaml`.
6. `docs/COMMANDS.md`, README, slash-command text, CHANGELOG.
7. Live post on the scratch draft PR; DEVLOG entry.

### Special Considerations

- `cli/commands/review_pr.py` is 509 lines. This slice adds one option and the judge calls to it
  and nothing else; the judge's code lives in its own modules.
- Release is a patch: a new option and config key on an existing command.
