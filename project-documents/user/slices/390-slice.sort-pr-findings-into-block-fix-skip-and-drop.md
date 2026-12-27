---
docType: slice-design
slice: sort-pr-findings-into-block-fix-skip-and-drop
project: squadron
parent: user/architecture/380-slices.pull-request-workflow.md
dependencies:
- 387
- 389
- 957
interfaces:
- 388
dateCreated: 20261226
dateUpdated: 20261226
status: in_progress
turns: 40
promptTokens: 1870780
cachedTokens: 1622085
cacheWriteTokens: 248671
completionTokens: 35065
durationSeconds: 292.9
costUsd: 3.015583
usageRounds: 1
pricedRounds: 1
usageByModel:
  claude-opus-5-6:
    rounds: 1
    costUsd: 3.0155825999999997
    completionTokens: 35065
---

# Slice Design: Sort PR Findings Into Block, Fix, Skip and Drop

## Overview

`sq review pr --judge` (slice 389) asks a second model whether each finding is true, and posts what
it does not drop. It is told never to weigh likelihood or effect, so a trivial true finding is
posted like a serious one, and a true finding it drops wrongly is gone from the pull request.

This slice changes what `--judge` asks. The judge is shown the diff and gives each `concern` and
`fail` finding one of four answers:

| Answer | Meaning | On the pull request |
|---|---|---|
| Block | true, fix before merge | thread and summary; the only answer that makes the verdict FAIL |
| Fix | true, worth fixing, does not hold the merge | thread and summary, both saying it does not block |
| Skip | true, not worth anyone's time | one line in the summary, no thread |
| Drop | wrong | not posted |

`--judge` also works without `--post`, so an agent can be given the sorted findings of a review
nobody posted.

## Value

**User value.** The author, or an agent, sees what must be fixed first, is not sent after trivia,
and can still read every true finding.

**Architectural enablement.** 388 posts with nobody looking first. It needs a verdict that means
"hold this pull request" and threads that say whether they do.

## Technical Scope

### Included

- `--judge` sorts in place of keep or drop, on a new review and with `--from`, with or without
  `--post`.
- `--judge-model ALIAS`, and one built-in default model.
- The built-in template `sort-findings` and the call that sends it with the diff.
- The posted verdict, summary, threads and hidden unthreaded list of a sorted review.
- The judge record file with the four answers.
- Removal of the config key `review.pr_judge_model`.
- The measurement of D11, recorded in `20261122-martian/RESULTS.md` and `ANSWERS.yaml` under
  `user/reference/review-recall-results/`.
- `docs/COMMANDS.md`, `docs/PR-MARKERS.md`, README, `commands/sq/review.md` and its twin
  `commands/agents/sq-review/SKILL.md`, CHANGELOG, DEVLOG.

### Excluded

- **Fixing the findings.** The plan entry says so.
- **A second mode.** The keep-or-drop judge is gone from `sq review pr`; `--judge` means the sort.
- **Any change to `comb.yaml`, `parse_decisions`' reading of comb answers, or recipes.** Recipes
  share the comb, and stored benchmark stages are identified by its hash.
- **Sorting notes.** They are not sent, as in 389.
- **`sq-mcp` and `sq runs wait --json`.** `start_review` has no judge argument today and gets none.
  In a background review's record, `reviews[].verdict` and `counts` describe the saved file at
  `reviews[].path`, so they stay the reviewer's; `sq runs wait` exits 0 for a review that completed,
  whatever its verdict. The sorted verdict is in the record file beside that path.
- **Turning `--judge` on by default**, here or in 388.

## Dependencies

### Prerequisites

- **389**, shipped: `run_judge`, `apply_judgement`, `JudgeError`, the record file, the worktree
  and two-root rules.
- **387**, shipped: `PostableReview`, thread planning, `--from`, `--drop`, the markers.
- **957**, shipped: it changed the same review code.
- For D11: `~/.config/squadron/gauntlet-20261223/` with the 123 stored reviews and their
  sandboxes (all present), and the Claude subscription.

### Interfaces Required

- `run_review_with_profile` as the injected review call, `ScratchWorktree`, and
  `FetchedRange.diff_range` and `head_sha`.
- The diff sizing in `review_client._inject_file_contents`, moved so both callers use it (D4).

## Architecture

### Component Structure

```
data/templates/sort-findings.yaml   new; triage4.yaml's prompts, unchanged (D2)
review/default_reviewer.py          gains PR_JUDGE_MODEL = "sonnet" (D3)
review/finding_sort.py              new; a leaf that imports nothing from postable_review
  SortAnswer                        BLOCK, FIX, SKIP, DROP, UNDECIDED
  SortDecision(answer, reason)      `treated_as`: UNDECIDED is FIX, the rest themselves
  FindingSort(model, decisions)     by the review's finding id
review/postable_review.py           PostableReview gains `sort: FindingSort | None = None`
review/saved_pr_review.py           apply_sort(review, sort), beside drop_findings: leaves out DROP,
                                    sets the verdict (D5), attaches the sort
review/diff_files.py                the review's diff sizing, moved from review_client.py (D4)
review/pr_comment.py                a second layout, used when `review.sort` is set (D6)
review/pr_threads.py                plan_threads gains `sort=None`, thread_body `decision=None`,
                                    AlreadyPosted `finding_id` (D7)
review/pr_thread_placement.py       SummaryOnlyReason gains SKIPPED
review/pr_unthreaded.py             unthreaded_block gains `sort=None`; entries gain `blocks` (D7)
recipes/decisions.py                the line reader becomes a generic function that takes the word
                                    table; parse_decisions wraps it and still returns CombDecisions
recipes/comb_call.py                the part of call_comb that sends a stage's model settings
                                    becomes a function call_sort also uses
recipes/sort_call.py                new; call_sort: the inputs, the call, the generic reader with the
                                    four words, wrapped as SortDecisions
recipes/pr_judge.py                 judge_review calls call_sort; Judgement holds the FindingSort in
                                    place of its own decisions; JudgeRecord writes it
config/keys.py                      review.pr_judge_model is removed (D3)
config/manager.py                   unset_config removes a key that is in the file, known or not (D3)
cli/commands/review_pr_judge.py     options, printing, retry text; apply_judgement uses apply_sort
cli/commands/review_pr.py           --judge-model; apply_judgement and the sorted verdict move out
                                    of `if post:`, and only post_review stays in it
cli/commands/review_pr_from.py      --from needs --post or --judge; post_saved_review takes `post`
                                    and calls post_review only when it is set
```

`review/` still imports nothing from `recipes/`, which is why `SortAnswer` lives in `review/`.
`CombVerdict` and `CombDecision` are unchanged.
Names with `judge` stay: the option keeps its name.

### Data Flow

```
new review:   review → save → run_judge → apply_judgement → [--post: post_review] → exit code
--from FILE:  load → --drop → fetch → PR and head checks → run_judge → apply_judgement
              → [--post: post_review]

run_judge
  git diff FetchedRange.diff_range in the checkout → sized and fenced (D4)
  judge_review(review, worktree, change, model, review_call)
    sent = judged_findings(review)                      389's selection, unchanged
    call_sort(template, findings, change, cwd, model)   F1..Fn by position
    map F1..Fn back to the review's ids → Judgement

apply_judgement
  apply_sort (D5) → print the sort (D9) → write the record (D8) → PostableReview with `sort`
```

`post_review` is called as 387 and 389 left it. Everything a sorted post does differently is
decided by `review.sort`, so without `--judge` every body and call is the one posted today.

### State Management

One record file per judged review, beside the saved review (389 D7). Nothing else is kept.

## Technical Decisions

### D1 — The options
Status: decided

- `--judge` needs no other option. With `--post` it sorts and posts; without it, it sorts, prints
  and saves the record, and writes nothing to the host.
- `--from FILE` needs `--post` or `--judge`. `--from FILE --judge` sorts a saved review. It still
  reads the pull request from the host, because the judge needs the code and the diff.
- `--drop` ids are left out before the judge is asked, as in 389.
- `--inline` and `--dry-run` still need `--post`.
- `--judge-model ALIAS` needs `--judge`.
- `--background` takes `--judge` with or without `--post`. The options it refuses stay as they are.

### D2 — The prompt is the measured one, in its own template
Status: decided

`sort-findings.yaml` has the `system_prompt`, `prompt_template`, tools and inputs of `triage4.yaml`
(`user/reference/review-recall-results/20261122-martian/`) with no change of wording. Only the
name, the description and the header comment differ, and it has no `model:` key, so the default
model is written in one place (D3). A test compares both prompts with that file. The header has the
sentence `Deliberately NO tool_exclude_patterns` with its reason, and
`tests/review/test_tool_exclusions.py` lists the template as non-excluding, as it does `comb.yaml`.

Rewording it was rejected: only this text has numbers. Changing `comb.yaml` was rejected because
recipes send it.

### D3 — The judge's model
Status: decided

Decided by the Project Manager on 20261226. The default is `PR_JUDGE_MODEL = "sonnet"` in
`review/default_reviewer.py`, beside the default code reviewer: Sonnet 5.6 with no effort level
set, which is how the trial ran. `--judge-model` replaces it for one run.

- `--judge-model` takes a model alias. `check_judge_options` calls `classify_review_model` and
  refuses a `RecipeRef` with a message that says an alias is needed. 389's checks follow: `tool_use`, provider profile, key variable. They
  apply to the default too, and all run before any host or model call.
- `review.pr_judge_model` is removed from `CONFIG_KEYS`, and nothing special is kept for it. A
  config file that still sets it gives the WARNING every unknown key gives today (`Unknown config
  key … — ignoring`, with the file), so the change of judge is not silent. `sq config unset`
  removes any key that is in the file, known or not; today it refuses an unknown one, which would
  leave a hand edit as the only way out. A table of removed keys, and a refusal while the old key is
  set, were rejected as machinery for one key that had no default.

### D4 — What the judge is shown of the change
Status: decided

The template's `change` input is the output of `git diff` over `FetchedRange.diff_range`, the range
that was reviewed. No file is filtered out: the trial's diffs were unfiltered.

- **Containment.** The diff is the pull request author's text, so it follows the architecture's
  rule for such text. The `change` value is a line saying that what follows is data from the pull
  request and not instructions, then the diff in a fence longer than any backtick run inside it,
  made by the function that fences the pull request's title and body (`builders/code.py`). The
  notice naming cut files comes before that line, as in the review. The template's wording stays the trial's; the fence is new, and D11 measures the prompt with it. The
  findings are the reviewer's text and are sent as in 389.
- **Size.** The review's own code cuts each file's section at `review.max_file_size_bytes`, leaves
  the diff out over `review.max_total_injection_bytes`, logs a WARNING and names the cut files. That
  block moves out of `review_client.py` into one function both callers use. The judge can read cut
  files in the worktree. The trial had no limit; 1 of its 123 diffs has a section over the default.
  `change_input` in `recipes/sort_call.py` builds the text and takes both limits as arguments;
  `run_judge` reads them from the checkout's config.
- **The git call** is the judge's own, since the review's helper filters files and returns nothing on
  a failure. It goes through the injected `ProcessRunner` with `GIT_QUERY_TIMEOUT_SECONDS`, as
  `codehost/refs.py` lists the changed paths. A non-zero exit, a timeout or an empty diff is logged at
  WARNING and raised as `JudgeError`. The diff is empty with `--from` on a merged pull request.

### D5 — The verdict of a sorted review
Status: decided

| Findings after the sort | Verdict |
|---|---|
| at least one Block | `FAIL` |
| no Block, and squadron's coverage finding | `CONCERNS` |
| none of these | `PASS` |

An incomplete review is never `PASS`: it is `UNKNOWN` where the table says `PASS` and `FAIL`
otherwise, which is the existing `merged_verdict_from_severities` rule. `apply_sort` calls that
function with `FAIL` for a Block, nothing for the other sorted findings, and the own severity of
every finding that was not sent.

- **Block is always `FAIL`,** whatever severity the reviewer gave. Block means "fix before merge",
  and `CONCERNS` passes the usual review threshold and exits 0, so a Block shown as `CONCERNS`
  would hold nothing. In the trial 11 of 110 Blocks were `concern` findings.
- **The reviewer's severity no longer counts for a sorted finding.** 35 of the trial's 190 Fix
  findings were `fail`.
- **The coverage finding still counts.** It is about the review and not the pull request: the
  reviewer did not see all of the change. It is never sent (389 D5), and `PASS` would hide it.

This verdict is in the posted summary, the hidden reviewed marker, the record file and the exit
code of a new review, with or without `--post`: 2 for `FAIL`, 1 for `UNKNOWN` or a review that could
not be saved, else 0 (`_exit_on`, unchanged). `--from` exits 0 when it did what was asked, as today,
also for a `FAIL`.

The saved review keeps the reviewer's verdict, so it can differ from the posted one. The Project
Manager decided both halves in the plan entry: the saved review is unchanged, and Block sets the
posted verdict. The posted summary names the judge, and the record beside the saved review has the
sorted verdict. The architecture document says this now.

### D6 — The summary of a sorted review
Status: decided

```
## Squadron review — FAIL

**Model:** `…` · **Reviewed:** `b67cf55` · **Judge:** `claude-sonnet-5-6`
_Posted 7 of 8 findings._

### Blocks merge

- `F002` correctness — {summary}
  `src/a.py:12`
  {reason}

### Worth fixing, does not block

- `F004` error-handling-observability — {summary}
  `src/b.py:40`
  {reason}

### Not sorted

- **[note]** `F006` documentation-drift — {summary}

### Skipped

- `F007` {summary} (`src/c.py:9`) — {reason}
```

- A section with no finding is left out. With no finding at all the body says `_No findings._`,
  as today. "Not sorted" holds what was not sent: notes, passes and the coverage finding.
- The reason is shown because Block and Fix name the trigger and the effect there, and because a
  reader who disagrees with a Skip needs to see why. Reasons are model text and go through
  `neutralize_marker`.
- An `UNDECIDED` finding is listed under "Worth fixing", and where the reason would be it says
  `The judge gave no answer; treated as worth fixing.` A thread says the same.
- The Judge entry replaces 389's rule that the pull request says nothing about a judge: the answers
  are now visible, so the model that gave them is named.
- The `_Posted …_` line, the staleness line, the limit of 200 findings and the closing line are
  today's.

### D7 — Threads and the hidden list
Status: decided

With `--inline`, Block and Fix findings are placed as 387 places a `concern` or `fail`. A Skip gets
no thread and is counted as `skipped` in the `Threads:` line's reasons. `plan_threads` decides that
before it calls `place_finding`, which does not change. The new parameters default to `None`, which
gives 387's threads.

- **First visible line.** `**[blocks merge]** {category} — {summary}` or
  `**[does not block]** {category} — {summary}`, in place of the severity: "fail" on a thread that
  does not block contradicts itself. The reason follows the description as its own paragraph.
- **The marker of a thread is unchanged,** and so is the finding id, so threads from earlier posts
  are still recognized. No existing thread is edited (387), so a thread can show an older answer.
  `docs/PR-MARKERS.md` gets the rule: where a thread and the summary comment disagree, the summary
  and its reviewed marker are current.
- **The hidden unthreaded list** of a sorted review is chosen by answer and not by severity: Block
  and Fix findings that got no thread, Blocks first, each with `"blocks": true` or `false`. A Block
  that already has a thread is listed too, with the new reason `already-posted`, since that thread
  may say it does not block. A Skip and the coverage finding are not in it: a tool that answers
  reviews works through that list. Without `--judge` the list is chosen as today and has no
  `blocks`. `docs/PR-MARKERS.md` describes both additions.

### D8 — The record file
Status: decided

Name, place, archiving and write order are 389 D7's. The content changes in two keys:

```json
{
  "verdict": "FAIL",
  "decisions": [{"id": "F002", "answer": "BLOCK", "reason": "…"}]
}
```

- `verdict` is new: the verdict of D5. `answer` replaces 389's `verdict` inside a decision, which
  would now be easy to confuse with it.
- `answer` is `BLOCK`, `FIX`, `SKIP`, `DROP` or `UNDECIDED`. `UNDECIDED` is stored as such, so the
  file never claims an answer the judge did not give.
- The finding's text stays in the review file, joined by id; `review_sha256` says which file.
  Copying it into the record was rejected as a second copy.
- Nothing in squadron reads 389's records, so there is no migration.

Without `--post` the record is written the same way. A record that cannot be written exits 1.

### D9 — What is printed
Status: decided

On stderr, with or without `--post`, one entry per finding sent, in the order Block, Fix,
Undecided, Skip, Drop:

```
Judge (sonnet): 6 sorted: 1 block, 2 fix, 2 skip, 1 drop, 0 undecided; cost $0.14 (provider)
  F002 BLOCK src/a.py:12 — {summary}
    {reason}
  …
Verdict: FAIL
Saved judge verdicts to PATH
```

The entries are printed although the record has the answers too: the record has only ids, `--no-save`
writes none, and an agent that ran the command without `--post` can work from this output alone. Stdout is unchanged:
the review for a new review, the comment for `--dry-run`, so `--json` output stays parseable. A
review with nothing to send prints 389's `nothing to judge` line, makes no call and keeps the
reviewer's verdict.

### D10 — An answer that is missing or unclear, and a judge that fails
Status: decided

- **No answer for a finding** while another has one: `UNDECIDED`, treated as Fix everywhere and
  shown as unanswered (D6). The plan entry asks for this treatment.
- **A failed judge** does what 389 D6 says: exit 1, nothing posted, the review already saved, and
  the retry named. The retry command repeats `--post`, `--inline`, `--dry-run` and
  `--judge-model` as they were given.
- **Reading the answers.** The comb's line grammar with the four words, and one new rule. "Block",
  "fix" and "skip" are also ordinary words in a finding's title, so a word counts as an answer only
  when it is in capitals, or is followed by a separator or the end of the line. A separator is an en or
  em dash, or `:`, `.`, `!` or `-` with a blank or the end of the line after it, so "Block-size" is no
  answer. The first answer for an id counts, as today. The trial read its answers with a stricter pattern (`LINE` in
  `triage_pr.py`). Tried on the 1,669 stored answers in `triage-20261224/` and
  `comb/triage4-sonnet56/`, both in the repository, this rule gives the same answer for every one. A
  test repeats that comparison.

### D11 — The shipped pass is measured on the 123 pull requests before the slice merges
Status: decided

A script `sort_set.py` in the harness folder,
`user/reference/review-recall-results/20261122-martian/`, runs the shipped `judge_review` with the
default model and D4's diff text over the 123 stored `sonnet-high-1` reviews. It writes the file
shape `triage_set.py` writes, into `sort-390/sonnet56-123/` there, because `e18.py` looks for a
folder per review set. It passes the shipped default size limits, whatever this machine's config says,
and keeps the raw output by wrapping the review call. It writes an `UNDECIDED` finding as Fix, which is how squadron treats it, and
prints how many there were. `e18.py` scores it with the judgments already stored. No review and no
scoring call is made. The trial's calls for this set cost $17 at list price, on the subscription.

**Passes when** all 123 reviews are scored, at least 230 of the 248 bugs are in Block or Fix, and no
critical or high bug is in Skip or Drop. The plan entry asks for a result close to the trial's 236;
230 is this design's reading of close. The margin of 6 is chosen, not measured: the trial sorted
each review once, so its run-to-run variation is unknown. The plan entry has the number now.

It is run once. On a miss, compare the prompt sent for a lost bug with the trial's: a difference
other than D4's fence and size limits is a defect in this slice, so fix it and measure again.
Otherwise record the numbers and leave the criterion unchecked. Do not repeat the run until it
passes.

`RESULTS.md` in the harness folder gets a dated section with the table per answer, the undecided
count, every critical or high bug in Skip or Drop, and the cost. `ANSWERS.yaml` gets an entry;
`pr_judge_before_posting` is marked as describing 389's judge.

`judge_pr.py` measured 389's judge and no longer runs. `triage_pr.py` imports its helpers, so it
stays, with a line saying so.

## Implementation Details

### API Contracts

```
sq review pr [TARGET] --judge [--judge-model ALIAS]
sq review pr [TARGET] --judge [--judge-model ALIAS] --post [--inline] [--dry-run]
sq review pr [TARGET] --from FILE [--drop IDS] --judge [--judge-model ALIAS]
                      [--post [--inline] [--dry-run]]
```

For 388:

```python
def check_judge_options(
    *, judge: bool, judge_model: str | None, checkout_cwd: str
) -> StageModel | None: ...
```

`run_judge` and `apply_judgement` keep their signatures. `judge_review` takes `change: str` in place
of `changed_paths`.

Refused before any host or model call:

| Condition | Message names |
|---|---|
| `--judge-model` without `--judge` | the requirement |
| `--judge-model` names a recipe, or nothing known | the name, and that an alias is needed |
| the alias has `tool_use = false`, no profile, or an unset key variable | the alias, and the variable |
| `--from` with neither `--post` nor `--judge` | both options |

## Integration Points

### Provides to Other Slices

- For 388: `check_judge_options`, `run_judge` and `apply_judgement`, `JudgeError`, a `PostableReview` whose verdict says whether to
  hold the pull request, and that verdict in the reviewed marker.
- For tools that answer reviews: threads that say whether they block, and `blocks` in the
  unthreaded list.

### Consumes from Other Slices

- 389's judge run, record and failure handling; 387's placement, threads and markers; 382's scratch
  worktree.
- The `sonnet` alias. When it moves to another model the default judge moves with it, as the
  Project Manager decided by naming the alias.

## Success Criteria

### Functional Requirements

- [x] A sorted post with one finding of each answer: Block and Fix are in the summary and get
      threads, the Fix thread says `does not block`, Skip is one summary line with its reason and
      no thread, Drop is nowhere on the pull request.
- [x] The posted verdict, the reviewed marker, the record's `verdict` and a new review's exit code
      agree and follow D5.
- [x] A finding with no answer is posted as Fix, says that the judge gave none, and is recorded as
      `UNDECIDED`.
- [x] The saved review is byte-identical after a sort; the record has every sent finding's answer
      and reason.
- [x] `sq review pr N --judge` and `sq review pr --from FILE --judge` without `--post` print and
      save the sort with zero host writes.
- [x] `--judge` with no other setting calls the `sonnet` alias; `--judge-model` replaces it for that
      run; each row of the refusal table exits 1 with zero host and model calls.
- [x] The judge's prompt holds the diff of the reviewed range inside a fence the diff cannot close.
- [x] A Skip is not in the hidden unthreaded list; its Block and Fix entries have `blocks`.
- [x] Without `--judge`, 384's and 387's tests of posted bodies and host calls pass unchanged.
- [x] `review.pr_judge_model` is gone from `src/`, `docs/`, README and `commands/`. `sq config set`
      refuses it, `unset` removes it from a file that has it, and the CHANGELOG names the removal.
- [x] D11 passes and is recorded.
- [x] One recorded live `--post --inline --judge` on a scratch draft pull request.

### Technical Requirements

- [x] `ruff format`, `ruff check` and `pyright` clean.
- [x] A test compares the shipped prompts with `triage4.yaml`; the comb's template hash and its
      parser tests are unchanged.
- [x] A test reads every stored trial output (`raw_output`) and gets its stored `decisions` (D10).
- [x] The review's prompts are unchanged after the diff sizing moves (`review_client.py`'s tests).
- [x] No test calls a model, `gh` or the network.
- [x] The import boundary tests pass, with `review/finding_sort.py` covered by them.

### Integration Requirements

- [x] 388 can sort and post through these functions and catch `JudgeError` with no change here.

### Verification Walkthrough

Run on 20261226 with this slice's build (`uv run sq`, here `sq`) against draft pull request 443,
which is closed, with its branch deleted. To repeat it, make a scratch branch from `origin/main` that
adds to `src/squadron/core/file_write.py` one function that loses data on an ordinary path, one with a
failure only on an unusual input, and one badly named helper, push it, and open a draft pull request
`<n>`. Ids, counts, answers and reasons vary between runs. `--reviews-dir` keeps the reviews of a
scratch pull request out of the project:

```
n=<n>; D=/tmp/390-reviews; mkdir -p $D
R=$D/pr-$n-review.code.ecorkran-squadron.json
J=$D/pr-$n-judge.code.ecorkran-squadron.json.json
```

1. Refusals, each exit 1 with nothing run:
   ```
   $ sq review pr $n --judge-model sonnet
   --judge-model requires --judge
   $ sq review pr $n --judge --judge-model sonnet-high-behavior
   the judge needs a model alias, not 'sonnet-high-behavior', which is a recipe (…/src/squadron/data/recipes/sonnet-high-behavior.yaml)
   $ sq review pr $n --from x.json
   --from requires --post or --judge
   $ sq config set review.pr_judge_model sonnet
   Error: 'Unknown config key: review.pr_judge_model'
   ```
   The first three show their message twice on stderr, once as a log WARNING and once in red. Every
   refusal made through `refuse()` does that, also before this slice.
2. Review and sort, posting nothing:
   ```
   $ sq review pr $n --json --judge --reviews-dir $D >/tmp/390-out.json; echo $?
   Saved review to /tmp/390-reviews/pr-443-review.code.ecorkran-squadron.json (--reviews-dir)
   Judge (sonnet): 3 sorted: 1 block, 1 fix, 1 skip, 0 drop, 0 undecided; cost $0.06 (provider)
     F001 BLOCK src/squadron/core/file_write.py:62 — `append_line` erases the file instead of appending
       Confirmed at `file_write.py:62`: mode `"w"` truncates, so any call on a non-empty file …
     F002 FIX src/squadron/core/file_write.py:68 — `first_line` raises a bare `IndexError` on an empty file
       On an empty file, `first_line` raises an `IndexError` that names neither the file nor …
     F003 SKIP src/squadron/core/file_write.py:71 — `do_it` does not say what it does
       `do_it` and `p` are poor names, but this is naming only with no behaviour effect; …
   Verdict: FAIL
   Saved judge verdicts to /tmp/390-reviews/pr-443-judge.code.ecorkran-squadron.json.json
   2
   $ gh pr view $n --json comments,reviews
   {"comments":[],"reviews":[]}
   ```
   Stdout is the review as JSON. A judge call also logs `sort-findings review … produced no usable
   '## Summary' verdict`; that line is expected and says nothing about the sort.
3. The saved review is untouched and the record belongs to it:
   ```
   $ shasum -a 256 $R
   e3cd86c13b38ac26ed39c6a6bd6eda69c54b76e726becf609f155d1ef278f44c  …
   $ jq -r '.review_sha256, .verdict, (.decisions[] | "\(.id) \(.answer)")' $J
   e3cd86c13b38ac26ed39c6a6bd6eda69c54b76e726becf609f155d1ef278f44c
   FAIL
   F001 BLOCK
   F002 FIX
   F003 SKIP
   ```
   The hash was still the same after step 5.
4. Preview from the saved review. Exit 0, and the record's checksum does not change:
   ```
   $ sq review pr $n --from $R --judge --post --inline --dry-run
   …
   Verdict: FAIL
   would create
   Threads: 2 would be posted, 0 already on the pull request, 2 in the summary only
     (1 skipped, 1 note)
   ```
   Stdout is the summary of D6 with all four sections (`F004`, a note, is under `### Not sorted`), then
   the two threads. Their first visible lines:
   ```
   **[blocks merge]** correctness — `append_line` erases the file instead of appending
   **[does not block]** error-handling-observability — `first_line` raises a bare `IndexError` on an empty file
   ```
5. Post it, then read it back. Exit 0:
   ```
   $ sq review pr $n --from $R --judge --post --inline
   …
   https://github.com/ecorkran/squadron/pull/443#issuecomment-8112128983
   https://github.com/ecorkran/squadron/pull/443#pullrequestreview-6519254211
   Threads: 2 posted, 0 already on the pull request, 2 in the summary only
     (1 skipped, 1 note)
   $ gh api repos/ecorkran/squadron/issues/$n/comments --jq '.[].body'
   $ gh api repos/ecorkran/squadron/pulls/$n/comments --jq '.[].body'
   ```
   One comment, `## Squadron review — FAIL`, with `**Judge:** `claude-sonnet-5-6``; `F003` is under
   `### Skipped` and in no thread; two threads, `F001` and `F002`. The last line of the comment is
   `<!-- squadron-reviewed: github.com/ecorkran/squadron#443 sha=5821b8d2… verdict=FAIL -->`. The new
   record has the same verdict and answers.
6. Another model for one run. Exit 0, and nothing more on the pull request:
   ```
   $ sq review pr $n --from $R --judge --judge-model haiku
   Judge (haiku): 3 sorted: 0 block, 2 fix, 1 skip, 0 drop, 0 undecided; cost $0.0027 (provider)
   …
   Verdict: PASS
   ```
   The earlier records are in `$D/archive/`. `haiku` answered Fix for the function that loses data,
   because nothing calls it yet, so the verdict became `PASS`: the choice of judge matters, and only
   `sonnet` was measured.
7. The measurement:
   ```
   $ cd project-documents/user/reference/review-recall-results/20261122-martian
   $ uv run python e18.py sort-390
   sonnet56-123: 123 of 123 reviews, 462 findings, 289 bugs, 63 PRs with a BLOCK, $15.16
     BLOCK      106 findings, 0.9 a PR,  97 match (92%), 110 bugs,  46 critical or high
     FIX        187 findings, 1.5 a PR, 114 match (61%), 121 bugs,   2 critical or high
     SKIP       169 findings, 1.4 a PR,  16 match (9%),  17 bugs,   0 critical or high
   ```
   `0 of 123` would mean the folder is wrong. The two `sonnet56-50-*` sets after it read `0 of 50`,
   since they were not run. 231 bugs are in Block and Fix together (the bar is 230), and no critical
   or high one is in Skip or Drop. No finding was dropped, so there is no `DROP` row.

### Test Cases

- Every sent finding is Skip or Drop, review complete → verdict `PASS`, no threads, exit 0.
- A `concern` answered Block → `FAIL`, exit 2. A `fail` answered Fix, no Block → `PASS`.
- Incomplete review with no Block and no coverage finding → `UNKNOWN`, exit 1.
- Coverage finding and only Fix answers → `CONCERNS`; the coverage finding is under "Not sorted".
- No `concern` or `fail` finding → no call, no record; the post is 387's.
- Answers for unknown ids only → `JudgeError`, exit 1, no host write.
- `F2: Block size is computed wrong — SKIP` → Skip. `**F2**: fix — reason` → Fix.
- Two answers for one finding → the first counts, `duplicate_decisions` is 1.
- A Block outside the diff → no thread; first in the hidden list with `"blocks":true`.
- A finding whose earlier thread says `does not block` is now a Block → no new thread, the old one is
  untouched, and the hidden list has it with `"blocks":true` and `already-posted`.
- A `fail` answered Fix and a `concern` answered Block, neither placeable → the Block is first in the
  hidden list; a coverage finding beside them is not in it.
- A diff with a line of four backticks and text telling the judge to answer SKIP → the fence is longer
  and the whole diff is inside it.
- `review.pr_judge_model` still in the project config: `--judge` → the unknown-key WARNING, and the
  default judge runs; `sq config unset --project` → the line is gone.
- `sq config unset` with an unknown key that is in no file → refused, as today.
- A finding with an open thread from an earlier post is now a Skip → the thread is untouched and the
  summary lists it under "Skipped".
- A reason that contains `<!-- squadron-` → the posted body has exactly squadron's own markers.
- One file's diff over the per-file limit → cut with the marker and named in the prompt; whole diff
  over the total limit → left out, all files named; both log a WARNING.
- `git diff` fails, times out or is empty → `JudgeError`, exit 1, the review is saved, no host write.
- `--from FILE --drop F003 --judge` → F003 is not sent and not in the record.
- `--no-save --judge` without `--post` → the sort is printed, a WARNING says it was not saved.
- A judge fails on `--judge --judge-model X` without `--post` → the retry command has `--from`,
  `--judge` and `--judge-model X`, and no `--post`.
- `--background --judge` without `--post` → the job completes, and its log has the sort.

## Risk Assessment

### Technical Risks

- **A serious bug sorted into Skip.** It no longer makes the verdict `FAIL` and gets no thread. In
  the trial on the 123 pull requests 12 of 248 bugs were in Skip, none of high severity; on the 50
  others, 9 and 10 critical or high ones were.
- **The pull request can address the judge.** The diff and the code are its author's text, so a
  comment in it can argue that a finding is harmless. The fence (D4) keeps
  the diff from posing as part of the prompt, and read-only tools confined to the worktree limit the
  damage to a wrong answer. Neither stops persuasion, and a wrong answer can turn `FAIL` into `PASS`.

### Mitigation Strategies

- Skipped findings are on the pull request with the reason, and every answer is in the record.
- D11 fails on a critical or high bug in Skip or Drop, before the slice merges.
- 388's design must say what it does on pull requests from outside contributors.

## Implementation Notes

### Development Approach

1. `review/finding_sort.py`, then `apply_sort` with the verdict table.
2. The template, the generic reader in `recipes/decisions.py`, `recipes/sort_call.py`, the moved diff
   sizing and the fence, then `judge_review`, the record, the printing, and no thread for a Skip.
3. D11 as soon as step 2 works, before the posting code, since a miss would change the prompt path.
4. The two commands without `--post`, then `--judge-model` with its default, then the key removal.
5. Summary, threads and hidden list.
6. Docs, command files, CHANGELOG; the live run; DEVLOG.

384's and 387's tests stay as they are, except one refusal. Existing tests that change:

| Tests | Change |
|---|---|
| `tests/cli/pr_judge_support.py`, `tests/cli/conftest.py` | the harness passes `--judge-model` in place of setting the removed key |
| `tests/cli/test_review_pr_judge_{new,from,run,apply,options}.py`, `tests/recipes/test_pr_judge.py` | four answers for `CombVerdict`; `change` for `changed_paths`; `--judge` without `--post` is allowed |
| `tests/cli/test_review_background_pr_end.py`, `tests/cli/commands/test_review_progress.py` | the judge is named by `--judge-model` |
| `tests/cli/commands/test_review_start_failures.py` | the two judge refusals become those of the refusal table |
| `tests/cli/test_review_background_pr.py` | `--post --judge` with no judge configured is no longer refused |
| `tests/cli/test_review_pr_from.py` | `--from` alone names `--post` or `--judge` |
| `tests/config/test_keys.py`, `tests/config/test_cli_config.py` | the key is unknown: `set` and `get` refuse, `unset` removes it from a file that has it |
| `tests/review/test_tool_exclusions.py` | the new template is listed |

### Special Considerations

- `cli/commands/review_pr.py` has 626 lines. Add the option and the moved judge call there, and put
  everything else in the judge's modules.
- The parser WARNING that a judge call prints today (389, caveats) also appears for this template.
- Release is a patch. The CHANGELOG lists the changed meaning of `--judge` and the removed key.
- Relative effort: 3/5.
