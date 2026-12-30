---
docType: slice-design
slice: inline-review-threads-on-the-pr
project: squadron
parent: user/architecture/380-slices.pull-request-workflow.md
dependencies:
- 381
- 384
- 904
- 954
interfaces:
- 388
dateCreated: 20261221
dateUpdated: 20261222
status: complete
turns: 28
promptTokens: 1697447
cachedTokens: 1570477
cacheWriteTokens: 126934
completionTokens: 30386
durationSeconds: 319.0
costUsd: 3.561127
usageRounds: 1
pricedRounds: 1
usageByModel:
  claude-fable-5-2:
    rounds: 1
    costUsd: 3.5611267
    completionTokens: 30386
---

# Slice Design: Inline Review Threads on the PR

## Overview

384 posts a PR review as one summary comment. A reader has to carry each finding from that comment
to the line it is about, and nobody can answer or resolve one finding without the rest.

This slice adds `--inline` to `sq review pr --post`. With it, each finding that can be placed on a
line the PR added becomes its own review thread on that line, posted together as one comment-type
review. 384's summary comment is still posted or updated and still lists every finding, so a
finding that cannot be placed is never lost. Each thread carries a hidden marker (PR key, reviewed
sha, finding id) that other tools can read, and a later post opens no thread for a finding that
matches one squadron already opened.

Two more things make this usable by an agent that answers reviews. `--from` posts a review saved
earlier, with `--drop` naming the findings to leave out, so a judge can sit between the review and
the post (D14). And the summary carries a hidden list of the concerns that got no thread, so a
tool can act on them without parsing the visible text (D15).

## Value

**User value.** Findings sit on the lines they are about and can be answered and resolved one at a
time, by a person or by an agent that responds to reviews. This is what lets `sq review pr` stand
in for a host's own automatic review.

**Developer value.** The markers are written down as a contract, so 388 and tools outside
squadron can tell squadron's threads from a person's without looking at who posted them, and can
tell which head sha was reviewed.

## Technical Scope

### Included

- `--inline` on `sq review pr`, valid only with `--post`; `--dry-run` covers it.
- Two adapter operations on the protocol, with the `gh` implementation: post a review with line
  comments, and list the threads carrying a marker.
- `review/pr_threads.py`: the thread marker, the reviewed marker, the finding id, the thread
  body, the placement rule (which line a finding goes on, or why it stays in the summary), and
  the already-posted rule.
- A way for `compute_changed_lines` to leave deletion-only hunks out, so placement uses added
  lines only.
- The post step moved out of `cli/commands/review_pr.py` (541 lines) into
  `cli/commands/review_pr_post.py`, with the inline step beside it.
- `assemble_pr_metadata` leaves squadron's own threads out of the prompt's unresolved
  discussions (D13).
- `--from FILE` and `--drop IDS` on `sq review pr --post` (D14). `review/saved_pr_review.py`
  reads the saved JSON. The JSON saved for a PR review gains `pr`, `reviewed_sha`, and
  `description` on each structured finding.
- The hidden list of unthreaded concerns in the summary (D15).
- `docs/PR-MARKERS.md`: the four markers (384's summary marker, the thread marker, the unthreaded
  list, the reviewed marker) as a contract. `docs/COMMANDS.md`, README and `commands/sq/review.md` gain `--inline`, `--from` and `--drop`.
- Architecture and slice plan updated to match (see D1); CHANGELOG line; DEVLOG entry with one
  recorded live post.

### Excluded

- **Replying to, resolving, editing or deleting any thread.** Squadron only opens threads. An
  existing thread, open or resolved, is never touched.
- **Approve or request-changes reviews.** The review is always comment-type.
- **Multi-line and file-level comments.** Each thread sits on one line; the body names the cited
  range when there is one.
- **Comments on deleted lines** (the old side of the diff).
- **Changing 384's marker, its discovery, or the summary's visible text.** With `--inline` the
  summary gains hidden lines only (D12, D15); without it, nothing changes. The one visible
  addition is the count line when `--drop` left findings out (D14).
- **A judge inside squadron.** `--from` and `--drop` let a judge outside squadron decide what is
  posted (D14). A judge pass that squadron runs itself is its own slice, and 388 needs it before
  it posts unattended.
- **File-level threads**, for a finding in a changed file but away from the changed lines. The
  host's one-request review post takes line comments only; a file-level thread needs a pending
  review and one call per thread. These findings stay in the summary and in its hidden list (D15).
- **Rewriting the saved review.** `--from` reads the file and never changes it.

## Dependencies

### Prerequisites

- **384**, shipped: `--post`, `compose_comment`, the create-or-update decision, the post-time
  head read.
- **381**, shipped: the adapter protocol, `_run_gh` and its timeout, the fake runner.
- **904**, shipped: structured finding locations.
- **954**, shipped: `compute_changed_lines`, `parse_hunk_headers`, `CHANGED_LINES_MARGIN`.
- GitHub's "create a review" REST endpoint and the `reviewThreads` GraphQL connection, through
  `gh api`.

### Interfaces Required

- `CodeHost.identify_operator`, `find_marked_comments`, `post_comment`, `update_comment`,
  `resolve_pull_request` — used as 384 uses them.
- `FetchedRange.diff_range` and `FetchedRange.head_sha` (the sha the diff was taken at).
- `ReviewResult.structured_findings` (`severity`, `category`, `summary`, `description`,
  `location`).
- `location_path`, `location_span` (`review/parsers.py`), `paths_match`
  (`review/addressed/verification.py`, the one rule for "do two paths name the same file", as
  954's `gating_scope.py` already uses it).
- `FakeProcessRunner.write_calls()`; its `("-X", "POST")` marker already counts the new write.

## Architecture

### Component Structure

```
cli/commands/review_pr.py
  review_pr(...)                 gains --inline, --from, --drop; calls the post step
  assemble_pr_metadata(...)      skips squadron's own threads (D13)
  PrTarget.json_fields()         pr and reviewed_sha for the saved JSON (D14)
cli/commands/review_pr_post.py   moved here from review_pr.py
  post_review(...)               384's flow; with inline, writes the summary then one review
cli/commands/review_pr_inline.py read-only half of the inline step
  build_inline_plan(...)         list threads → changed lines → plan → summary body
  counts_text / print_dry_run    the counts line and --dry-run's stdout
cli/commands/review_pr_from.py   --from and --drop (D14)
  check_from_options(...)        the refusals that need no host call (REVIEW_RUN_OPTIONS)
  post_saved_review(...)         load, drop, fetch, check the PR, then post_review

review/pr_markers.py             no codehost import
  THREAD_MARKER_PREFIX / REVIEWED_MARKER_PREFIX    each marker's shape, defined once
  thread_marker / parse_thread_marker / thread_marker_query (D4)
  reviewed_marker / parse_reviewed_marker (D12)
  finding_id(path, summary), neutralize_marker
review/pr_thread_placement.py    no codehost import
  SummaryOnlyReason              StrEnum (see D3)
  place_finding / matching_diff_path
review/pr_threads.py             no codehost import
  thread_body, plan_threads(findings, added_lines, existing, pr_key, sha, model) → ThreadPlan
  ThreadPlan                     planned threads, already-posted, summary-only (with reason)
review/pr_unthreaded.py          no codehost import
  unthreaded_block(pr_key, sha, plan, budget)   the summary's hidden list (D15)
review/postable_review.py        PostableReview: the one shape the post step takes (D14)
review/saved_pr_review.py        no codehost import (D14)
  load(path) → SavedPrReview     PR identity as read, and a PostableReview
  drop_findings(review, ids)     verdict by verdict_from_severities over what is kept
review/pr_comment.py             compose_summary(PostableReview, ...); compose_comment is a wrapper
review/models.py, persistence.py the saved JSON gains pr, reviewed_sha, finding descriptions
                                 (save_review_result(json_fields=...))

review/rounds/changed_lines.py   compute_changed_lines can leave deletion-only hunks out

codehost/
  protocol.py                    post_review_threads, list_marked_threads
  models.py                      ThreadDraft, ReviewThread, PostedReview
  models.py                      also pr_key(host, owner, repository, number), which
                                 PullRequestRecord.key returns
  github_reviews.py              request payload and thread parsing (github_cli.py is 697 lines;
                                 its two new methods delegate here)
  github_queries.py              REVIEW_THREADS_QUERY gains id, isOutdated
  errors.py                      ReviewPostRejectedError, ReviewThreadsTruncatedError
```

`plan_threads` takes existing threads through a small structural `Protocol` (path, line,
resolved, outdated, body, url) that `codehost.models.ReviewThread` satisfies, the way 383's save
target works. It takes the PR key and the sha as strings, so `pr_threads.py` imports nothing from
the adapter package and the import-boundary test needs no new exception. The CLI converts planned
threads to `ThreadDraft`.

### Data Flow

```
review completes → ReviewResult → save step (unchanged)

post step with --post --inline
  identify_operator                      ┐
  find_marked_comments                   │ 384, unchanged
  resolve_pull_request → live head       ┘
  list_marked_threads(record, marker=thread_marker_query(record.key))      new read
  compute_changed_lines(fetched.diff_range, checkout, added lines only)    local git
  plan_threads(...) → ThreadPlan
  compose_comment(...) + reviewed_marker(...) → summary body

  --dry-run → print summary body and each planned thread; no write
  else      → write 1: post_comment | update_comment        (the summary)
              write 2: post_review_threads(commit_sha=fetched.head_sha, …)
                       only when the plan has at least one thread
              print the summary URL, the review URL, and the three counts
```

### State Management

None kept locally. What is already on the PR is read from the host on every post, as in 384.

## Technical Decisions

### D1 — The summary stays 384's comment; the review carries only threads
Status: decided

With `--inline` the command makes at most two writes: 384's summary comment (create or update,
same marker, same visible text) and then one comment-type review holding the threads. The summary
goes first because it cannot be rejected for a line; if the review post fails, the PR has the
complete summary. The review's own body is one line naming the reviewed sha and linking the
summary comment.

The plan entry said findings without a place "stay in the review's summary body". Putting the
summary in the review object was rejected: a review body cannot be updated in place through the
operations the adapter has, so every re-post would stack another summary, and a review with no
placeable finding would need a body-only review plus a third operation to find it again. Reusing
384's comment gives one summary per operator, updated in place, that lists every finding whether
or not it also has a thread.

Edited to say this: the slice plan entry and its Notes line on host writes; in the architecture,
the operation list, the posting paragraph, the "host writes stay exactly two" sentence of the
PR-base paragraph, and the Anticipated Slices list.

### D2 — `--inline` is a separate flag and requires `--post`
Status: decided

`--inline` without `--post` exits 1 naming the requirement, before any host call, as `--dry-run`
does. Without `--inline` no new code path runs: no thread listing, no review post. Making inline
the default for `--post` was rejected because it changes what an existing command writes.

### D3 — Placement: one added line per finding, or the summary only
Status: decided

A thread is placed only on a line the PR added or changed (new side of the diff), taken from
`git diff -U0` of the fetched range. Deletion-only hunks add no line. The host also accepts
unchanged context lines, but its context rules at file edges are a source of rejected posts, and
one rejected line rejects the whole review.

For each finding, in this order:

| Condition | Result |
|---|---|
| Severity is `pass` | summary only: `not-a-problem` |
| Severity is `note` | summary only: `note` |
| No location, the `unverified` location, or no path in it | summary only: `no-location` |
| Path matches no changed path, or more than one (`paths_match`) | summary only: `outside-diff` |
| Location names no line (bare path, `path#symbol`) | summary only: `no-line` |
| A cited line is an added line | thread on the first such line |
| An added line lies within `CHANGED_LINES_MARGIN` of the cited span | thread on the nearest one; the body names the cited location |
| Otherwise | summary only: `outside-diff` |

The thread uses the diff's path, not the path as cited. The reasons are a `StrEnum`; the printed
counts group by it, in the enum's order: `outside-diff`, `no-location`, `no-line`, `note`,
`not-a-problem` (so `2 outside-diff, 1 no-location`, and `1 outside-diff, 1 note`).

`location_verified` is not consulted. It is checked against the review's working directory, which
for `--no-tools` is the operator's checkout, so it reads `False` for a file the PR adds. The diff
decides instead: the path must be a changed path and the line an added line or within the margin
of one.

Only `concern` and `fail` findings get threads. A review often carries more notes than concerns,
and a thread asks whoever answers the review, person or agent, to deal with it; a note does not
earn that. Notes stay in the summary. The floor is fixed, with no option to lower it.

The margin row goes beyond the plan entry, which placed only findings on an added line. It is kept
because reviewers often cite a neighbouring line (954 D1), and the plan entry is edited to say so.

### D4 — The thread marker
Status: decided

First line of every thread's first comment:

```
<!-- squadron-finding: {pr key} sha={reviewed sha, full} id={finding id} -->
```

- The PR key is `{host}/{owner}/{repository}#{number}`, as in 384's marker, followed by a space.
- Fields after the key are `name=value`, space-separated. A reader must ignore names it does not
  know, so a field can be added later. Parsing is lenient about spacing.
- The prefix `<!-- squadron-finding:` does not contain 384's `<!-- squadron-review:`, so a thread
  never matches summary discovery and the reverse.
- The body's own text has every `<!--` broken, as 384 does, so it cannot hold a second marker.
- A reader must match against the comment's raw markdown (`body` in the host's GraphQL and REST
  answers). The rendered forms (`bodyText`, `bodyHTML`) drop HTML comments, so the marker is not
  in them.
- Only a thread's first comment carries the marker. Squadron never replies in a thread, and a tool
  that replies in one of squadron's threads must not copy the marker into its reply: on a pull
  request where the operator's own login posts both the review and the replies, the marker on the
  first comment is the only thing that tells a finding from an answer.

One rule decides whether a thread is squadron's, in the adapter's listing, in
`parse_thread_marker`, and in `docs/PR-MARKERS.md`: its first comment **starts with** the marker
for this PR, whoever the author is. `thread_marker_query(pr_key)` is the marker up to and
including the space after the key, so PR #4 never matches a thread of PR #42.

### D5 — The finding id
Status: decided

`finding_id` is the first 12 hex characters of SHA-256 over the diff path and the finding's
`summary` with case and whitespace normalized. It does not use the run's `F001` numbering
(positional, different on every run), the line (it moves with every push), or the category
(reviewers re-categorize the same problem between runs). It identifies a finding to tools that
read the marker, and it is one of the two ways D6 recognizes a repeat.

### D6 — Already posted: a finding that matches one of the operator's threads gets no new thread
Status: decided

Each post runs a new review, so the same problem comes back with a different number and often
different wording. A planned thread is dropped as already posted when one of the operator's own
squadron threads on this PR, **open or resolved**, satisfies either:

1. its marker has the same finding id; or
2. it is on the same path, is not outdated, and its current line (as the host reports it, which
   follows the code across pushes) is within `CHANGED_LINES_MARGIN` of the planned line.

Resolved threads count so that a finding a person closed is not raised again as a new thread on
every push; it still appears in the summary. An outdated thread matches only by id: the host has
already marked it as about old code, so a reworded finding there gets a new thread.

A post opens threads only for findings with no match, and nothing existing is reopened or edited.
Threads by other logins are never matched against; their count is printed in one line.

### D7 — The two adapter operations
Status: decided

```python
def post_review_threads(
    self, record: PullRequestRecord, *, commit_sha: str, body: str, threads: Sequence[ThreadDraft]
) -> PostedReview: ...

def list_marked_threads(self, record: PullRequestRecord, *, marker: str) -> list[ReviewThread]: ...
```

- `ThreadDraft`: `path`, `line`, `body`. `PostedReview`: `id`, `url`.
- `ReviewThread`: `id`, `path`, `line` (`None` when outdated), `resolved`, `outdated`,
  `author_login`, `body` (first comment), `url`.
- `list_marked_threads` returns every thread whose first comment starts with `marker`, any
  author, resolved or not. Filtering by author is the caller's, as with `find_marked_comments`.
  It shares one paged query with `list_unresolved_discussions`. Where that operation warns and
  returns a short list at `MAX_DISCUSSION_PAGES`, this one raises `ReviewThreadsTruncatedError`:
  a short list here would post duplicates.
- GitHub: the post is `POST repos/{owner}/{repo}/pulls/{n}/reviews` with the JSON over stdin
  (`commit_id`, `event: COMMENT`, `body`, `comments[]` of `path`, `line`, `side: RIGHT`, `body`).
  A 422 becomes `ReviewPostRejectedError` carrying the host's `message` and each entry of its
  `errors[]`, since the top-level message alone is "Validation Failed".
- The exact response and GraphQL field shapes are confirmed against fixtures captured from a real
  PR at implementation, as 381 did for its queries.

### D8 — Threads are posted against the sha the diff was taken at
Status: decided

`commit_sha`, and the `sha=` of both new markers, is `fetched.head_sha`: the commit the placed
lines belong to. It differs from `record.head_sha` when the fetch found the head already advanced
past what the host reported at resolution. If the PR's head has moved since, the summary carries
384's staleness line and the host shows a thread as outdated where its line changed. If that
commit is no longer part of the PR (force-push), the host rejects the post and the command
reports it; the summary is already up.

### D9 — Failures
Status: decided

| Failure | Writes made | Exit |
|---|---|---|
| Any `CodeHostError` on a read (the three of 384, or `list_marked_threads`), including timeout and truncation | 0 | 1 |
| `compute_changed_lines` returns `None` (git could not answer) | 0 | 1, naming the range |
| Summary write fails | 0 | 1 |
| Review post rejected (`ReviewPostRejectedError`) | 1 (summary) | 1, with the host's message and errors |
| Review post fails any other way (timeout, unreachable host, 5xx, rate limit, lost auth) | 1 (summary); for a timeout the review is unknown | 1 |

Each adapter failure is logged once at WARNING or above by the adapter and rendered by
`render_code_host_error`. The `compute_changed_lines` row is logged at WARNING by the post step,
since that function itself logs at DEBUG. The rejection's hint says: a pending review of yours on
this pull request must be submitted or discarded on the host first; a refused line is not fixed
by running again, so post without `--inline`. No retry, and no fallback that re-posts the threads
another way. Both new calls go through `_run_gh` and its existing timeout.

### D10 — The thread body
Status: decided

```
<!-- squadron-finding: github.com/ecorkran/squadron#42 sha=… id=… -->
**[concern]** error-handling — The finding's summary

Description text.

Cited: `src/squadron/review/persistence.py:655-660`

_Generated by squadron (`model`). Not a substitute for human review._
```

The `Cited:` line appears only when the cited location is a range or differs from the line the
thread is on.

### D11 — Dry run
Status: decided

`--post --inline --dry-run` performs all the reads and no write. Stdout is the summary body,
then for each planned thread a line `--- thread: {path}:{line} ---` followed by the thread body.
Stderr carries the would-create/would-update line, the counts, and the other-login report. The
same `ThreadPlan` and the same body strings feed the print and the write.

### D12 — With `--inline`, the summary carries the reviewed sha in a hidden line
Status: decided

A review with no placeable finding posts no thread, so no thread marker records that this head
was reviewed, and 384's marker has no sha. 388 needs that signal for every reviewed head, or it
reviews the same PR on every pass. With `--inline`, the summary body is `compose_comment`'s
output, then D15's hidden list when there is one, then one last line:

```
<!-- squadron-reviewed: {pr key} sha={reviewed sha, full} -->
```

The summary is updated in place, so it names the latest reviewed sha. A plain `--post` (no
`--inline`) rewrites that summary as 384 does, so it clears the reviewed marker and the hidden
list; `--inline` again restores them (documented in `docs/PR-MARKERS.md`). 384's first-line marker and
its discovery are untouched, the line renders as nothing, and without `--inline` it is not
written. 388 finds it with the existing `find_marked_comments`; no new operation. Adding the sha
to 384's own marker was rejected because it changes the string 384's discovery matches on.

### D13 — Squadron's own threads are left out of the next review's prompt
Status: decided

`assemble_pr_metadata` renders every unresolved thread into the prompt as "Unresolved
discussions". After this slice those include squadron's own threads, marker line and all. A thread
whose first comment starts with `THREAD_MARKER_PREFIX` is skipped there, any author: that input is
for what other reviewers raised, and repeats of squadron's own findings are handled by D6.

### D14 — `--from` posts a saved review; `--drop` leaves findings out
Status: decided

384 posts only the review the same command just ran, so nothing can come between the review and
the post. A reviewer told to find problems finds too many, and the operator needs a judge (an
agent, or themselves) to throw findings out before anything is written to the PR.

```
sq review pr [TARGET] --json                 # review and save; nothing is posted
sq review pr [TARGET] --post [--inline] --from FILE [--drop F002,F007] [--dry-run]
```

- With `--from` no review runs, no model is called and nothing is saved. FILE is the JSON that
  `sq review pr --json` saved. It is read and never rewritten, so it stays the record of what the
  reviewer found.
- `--drop` takes finding ids as the file gives them (`structured_findings[].id`), comma-separated
  or repeated. A dropped finding is posted nowhere: not in the summary, not as a thread, not in
  D15's list. The findings that remain keep the ids they have in the file.
- When at least one finding is dropped, the summary's verdict is the most-severe-wins rule over
  what remains (the rule `verdict_from_findings` defines; one definition, used by both), and the
  summary gains one visible line, `_Posted {kept} of {total} findings._`. With nothing dropped the
  saved verdict is posted as it is and no line is added.
- The JSON saved for a PR review gains three things, all additive: `pr` (host, owner, repository,
  number, url, as the markdown frontmatter has them), `reviewed_sha`, and `description` on each
  entry of `structured_findings`.
- The file's `reviewed_sha` is the reviewed sha everywhere: the summary's model line and
  staleness line, both new markers, and the review post's commit. The PR is still fetched, as for
  a new review, because placement needs the diff.
- The post step takes one shape for both paths: PR identity, reviewed sha, model, verdict and
  structured findings, built from the `ReviewResult` after a review and from the file with
  `--from`. Everything after that (D1 to D13) is the same code.
- A `--from` post that goes through exits 0: no review ran, so the verdict exit codes do not
  apply. Refusals and post failures exit 1.

Refused with exit 1 and no write:

| Condition | Message names |
|---|---|
| `--from` without `--post`, or `--drop` without `--from` | the requirement; no host call |
| An option that only shapes a review run (`--model`, `--profile`, `--rules`, `--rules-dir`, `--no-rules`, `--no-tools`) with `--from` | the option; no host call |
| FILE missing, not JSON, or without `pr` or `reviewed_sha` | what is missing, and that the review must be saved with `--json` by this version or later |
| FILE's PR is not TARGET's PR | both PR keys |
| A `--drop` id that is not in FILE | the id |
| `--inline`, and the PR head as fetched is not the file's `reviewed_sha` | both shas; run a new review, or post without `--inline` |

Without `--inline`, a head that has moved is not refused: the summary posts with 384's staleness
line, as it does today.

Passing the ids to keep instead of the ids to drop was considered. `--drop` was chosen because a
judge's output is a verdict per finding, and a finding the judge never mentioned should be posted,
not lost. Having the judge edit the file was rejected: the file would no longer say what the
reviewer found, and removing an entry renumbers the ids after it.

### D15 — The summary lists the unthreaded concerns in a hidden block
Status: decided

With `--inline`, a `concern` or `fail` finding whose reason is `no-location`, `no-line` or
`outside-diff` has no thread. A tool that answers reviews reads threads, so it would never see
these, and they include the kind that says a change breaks a caller elsewhere. The host allows no
thread on a file the PR does not change, and file-level threads are excluded. So the summary
carries these findings in a form a tool reads without parsing the visible text:

```
<!-- squadron-unthreaded: {pr key} sha={reviewed sha, full}
[{"id":"{finding id}","severity":"concern","category":"…","summary":"…","location":"…","reason":"outside-diff","description":"…","description_truncated":false}]
-->
```

- The first line has the shape of D4's marker. The second is one JSON array on one line. A reader
  must ignore keys it does not know. `location` is `null` when the finding has none.
- `id` is D5's finding id. Where the finding's path matches no diff path, the id is taken over the
  path as cited, and over the empty string when there is no location.
- Inside the JSON, every `<` and `>` is written as `\u003c` and `\u003e`, so no string can close
  the comment or hold a second marker.
- The block sits after `compose_comment`'s output and before the reviewed marker, which stays the
  last line. It is left out when there is no such finding. Notes and `pass` findings are never in
  it, nor is a finding that already has a thread (D6), nor one that was dropped (D14).
- Each entry also has `description`, the finding's description cut to
  `UNTHREADED_DESCRIPTION_MAX_CHARS` (600), and `description_truncated`, true when it was cut. A
  tool then judges an unthreaded finding on what a thread would have given it.
- The host rejects a comment over 65,536 characters (the limit `pr_comment.py` already names).
  The block gets what is left of that after the visible text and the reviewed marker. Entries are
  added most severe first until the next one would not fit, and when any are left out the first
  line ends with ` omitted={count}`. The visible list is never shortened to make room.
- **Known limit: an unthreaded finding cannot be answered on the PR.** A thread is replied to and
  resolved, and D6 then keeps the finding from being raised again. An unthreaded concern that a
  tool judged wrong has no such record, so it is in the block again on the next post, and its id
  changes if the reviewer rewords it. No contract for marking one as rejected is added: a tool
  that answers reviews stops after a fixed number of rounds and hands the PR to a person, so the
  repeat is bounded, and a second contract between the tools is not worth that case. A tool may
  keep its own list of the ids it rejected.
- The summary is updated in place, so the block always describes the latest post.
- Readers match the raw `body`, as in D4.

## Implementation Details

### API Contracts

```
sq review pr [TARGET] --post --inline [--dry-run]
sq review pr [TARGET] --post [--inline] --from FILE [--drop IDS] [--dry-run]
```

Printed on stderr after a real post (and, as "would", on a dry run):

```
Threads: 4 posted, 2 already on the pull request, 3 in the summary only
  (2 outside-diff, 1 no-location)
```

### Migration Plan

`_post_review`, `_resolve_live_head` and `_UNUSED_REMOTE_NAME` move from
`cli/commands/review_pr.py` to `cli/commands/review_pr_post.py`. The only consumer is `review_pr`
in the same package. 384's two post test files (`tests/cli/test_review_pr_post.py`,
`tests/cli/test_review_pr_post_failures.py`) drive the command through the CLI and their
assertions are unchanged (their shared helpers moved to `tests/cli/pr_post_support.py`); this lands as its own commit before any inline code.

## Integration Points

### Provides to Other Slices

- The thread marker and `parse_thread_marker`, for 388 and for tools that answer reviews.
- The reviewed marker (D12): how 388 knows a head sha already has a squadron review, whether or
  not that review opened a thread.
- `list_marked_threads`, which 388 can use to see what squadron has posted on a PR.
- `post_review_threads`, the path 388 posts through (`--post --inline`).
- `--from` and `--drop` (D14): the place a judge goes, for an operator now and for the judge
  slice that 388 needs before it posts unattended.
- The unthreaded list (D15), for tools that answer reviews.

### Consumes from Other Slices

- 384's post step, composer and marker.
- 381's protocol, runner seam, error rendering and fake runner.
- 954's changed-line computation; 904's location fields.

## Success Criteria

### Functional Requirements

- [x] A finding whose cited line the PR added appears as a thread on that path and line; a
      finding outside the diff, or with no location, appears only in the summary; the three
      counts and the reasons are printed.
- [x] Posting again at one head sha: no thread is posted for any finding that matches under D6.
      When every placeable finding matches, the run records one write (the summary update) and
      no review post; otherwise the review holds only the unmatched findings.
- [x] Posting after a push, with an open thread whose host-reported line is within the margin of
      a new finding: no thread for that finding; a finding with no matching thread gets one.
- [x] A finding matching a resolved thread gets no new thread, and no call edits or reopens any
      thread (no write other than the summary and the one review post).
- [x] The marker in the exact body sent over stdin parses back to the PR key, the full reviewed
      sha and the finding id.
- [x] The review post's payload has `event: COMMENT` and `commit_id` equal to `fetched.head_sha`,
      including when the operator is the PR author, when the live head differs, and when
      `record.head_sha` differs.
- [x] With `--inline`, the summary's last line is the reviewed marker with `fetched.head_sha`,
      and a later post still finds and updates that comment.
- [x] Without `--inline`, `--post` records exactly the calls 384's tests assert and writes no
      reviewed marker; 384's two post test files pass with their assertions unchanged (their helper imports moved
      to `pr_post_support.py`).
- [x] `--inline` without `--post` exits 1 with zero host calls.
- [x] `--dry-run` records zero writes, and its stdout summary and each thread body equal the
      stdin of the next real run's two writes over the same `ReviewResult`.
- [x] Each row of D9's table: asserted exit code, write count and WARNING log line.
- [x] `--post --from FILE` with nothing dropped sends the same summary body, and with `--inline`
      the same thread bodies, as posting straight after the review that saved FILE; it makes no
      model call and leaves FILE byte-identical.
- [x] `--drop` of two ids: neither finding is in the summary, in a thread or in the hidden list;
      the remaining findings keep their ids; the count line reads `Posted {kept} of {total}`; the
      verdict is the one the remaining severities give.
- [x] Each row of D14's refusal table: exit 1 and zero writes, with zero host calls where the
      table says so.
- [x] With `--inline`, a `concern` outside the diff is in the hidden list with its id, location
      and reason, and the list parses from the exact body sent; a note outside the diff is not in
      it; with no such finding the body has no list.
- [x] One recorded live post on a real PR, and a second run that opens no thread matching one
      from the first.

### Technical Requirements

- [x] `ruff format`, `ruff check`, `pyright` clean.
- [x] `tests/codehost/test_import_boundaries.py` passes unchanged; `review/pr_threads.py` imports
      nothing from the adapter package.
- [x] No test needs `gh`, network or auth; thread fixtures under `tests/codehost/fixtures/gh/` are
      captured from a real PR.
- [x] `compute_changed_lines` callers from 954 behave as before (their tests unchanged).
- [x] `docs/PR-MARKERS.md` exists and a test asserts the marker examples in it parse.

### Integration Requirements

- [x] 388 can post through `--post --inline`, read squadron's threads with `list_marked_threads`
      and `parse_thread_marker`, and tell a reviewed head from the reviewed marker, without
      another adapter operation.

### Verification Walkthrough

Run in a clone with `gh` authenticated, against an open PR you can comment on that changes at
least one `.py` file; the steps write only to that PR. Run them in the order below: step 5 reads
the hidden list before step 6's plain `--post` rewrites the summary without it. Commands that
run a review exit with the verdict code (2 for FAIL), so a FAIL review exits 2 even when the post
succeeded; `--from` and the refusal in step 7 are the exceptions. Run on draft PR #420
(`ecorkran/squadron`, a two-hunk change to `src/squadron/pipeline/commit_message.py`); a review
run is not deterministic, so finding counts and ids differ between runs.

1. Preview:
   ```
   sq review pr <n> --post --inline --dry-run
   ```
   Stdout shows the review panel and findings, then the summary body, then one
   `--- thread: path:line ---` block per planned thread. Stderr ends with `would create` and
   `Threads: N would be posted, 0 already on the pull request, K in the summary only`.
   `gh pr view <n> --json comments,reviews` shows nothing new.
2. Post:
   ```
   sq review pr <n> --post --inline
   ```
   Stderr prints the summary comment URL (`#issuecomment-…`), the review URL
   (`#pullrequestreview-…`) and `Threads: N posted, 0 already on the pull request, K in the
   summary only`, with a second `  (reason)` line when K > 0. On the PR's "Files changed" tab
   each thread sits on its line with a Resolve button. The summary comment lists every finding,
   including those with no thread. Findings on the same line each get their own thread.
3. Read a marker back:
   ```
   gh api repos/<owner>/<repo>/pulls/<n>/comments \
     --jq '[.[] | select(.body | startswith("<!-- squadron-finding:"))][0].body' | head -1
   ```
   Shows `<!-- squadron-finding: <host>/<owner>/<repo>#<n> sha=<head sha> id=<12 hex> -->`.
   Comments that are not squadron's own are skipped by the filter.
4. Post again without pushing:
   ```
   sq review pr <n> --post --inline
   ```
   The summary URL is the same as step 2 and no review is created. Findings the second run
   repeats get no second thread; the counts line reports them as already on the pull request
   (`Threads: 0 posted, 5 already on the pull request, 1 in the summary only`). A finding the
   second run raises for the first time may get a thread.
5. Read the hidden list, when the review had a concern outside the diff:
   ```
   gh api repos/<owner>/<repo>/issues/<n>/comments \
     --jq '[.[] | select(.body | startswith("<!-- squadron-review:"))][0].body' \
     | grep -A1 'squadron-unthreaded'
   ```
   Shows the marker line and one line of JSON naming that finding. When no finding was outside
   the diff, the grep prints nothing and exits 1; the summary still ends with the
   `squadron-reviewed` marker.
6. Confirm the plain path is unchanged: `sq review pr <n> --post` updates the same summary
   comment and creates no review. The updated summary no longer has the hidden list or the
   `squadron-reviewed` marker (the grep from step 5 counts 0).
7. Confirm the refusal: `sq review pr <n> --inline` prints `--inline requires --post` to stderr
   and exits 1, with nothing posted.
8. Judge before posting:
   ```
   sq review pr <n> --json
   ```
   Prints the review as JSON on stdout and saves it to
   `project-documents/user/reviews/pr-<n>-review.code.json` (the path is on stderr); nothing is
   posted. The file carries `pr`, `reviewed_sha` and `structured_findings`. Pick two finding ids
   (`F001`-style) from `structured_findings`, then:
   ```
   sq review pr <n> --post --inline --from <saved file> --drop <id>,<id> --dry-run
   sq review pr <n> --post --inline --from <saved file> --drop <id>,<id>
   ```
   Both exit 0. The dry run and the post carry the same summary, without the two findings and
   with `_Posted 3 of 5 findings._`; the post updates the existing summary in place, so the PR
   need not be empty. Threads for findings already on the PR are counted as such (`Threads: 0
   posted, 2 already on the pull request, 1 in the summary only`). No model call is made, and
   the saved file's checksum (`shasum`) is the same before and after.
9. Resolve one thread on the PR, push a commit that leaves another finding's code in place, and
   post again. The resolved thread stays resolved and unedited; the still-open finding gets no
   second thread; a finding about the new commit gets one. Not run live: it needs a push. Task
   13's CLI test (an open thread moved within the margin) and Task 5's unit test cover it.

### Test Cases

- Cited range `path:40-50` where only line 44 was added → thread on 44, body has the `Cited:` line.
- Cited line 2 lines below the last added line → thread on that last added line, with `Cited:`.
- Cited line 10 lines from any added line → summary only, `outside-diff`.
- Finding cites a line next to a deletion-only hunk → summary only, `outside-diff`.
- Cited path `foo.py` when the diff changes `src/foo.py` and `lib/foo.py` → summary only,
  `outside-diff`.
- Changed file with no hunk (binary, mode change) → summary only, `outside-diff`.
- `pass` finding on an added line → summary only, `not-a-problem`.
- `note` finding on an added line → summary only, `note`.
- `src/foo.py#bar` on a changed file → summary only, `no-line`.
- No location, or the `unverified` location → summary only, `no-location`.
- `--no-tools` review, finding on an added line of a file the PR adds → thread.
- Two findings in one run placed on the same line → two threads.
- Every finding summary only → one write (the summary), no review post.
- Review with no findings → one write (the summary, with the reviewed marker), no review post.
- Existing thread with the same finding id but outdated → no new thread.
- Existing outdated thread, different id, same path → new thread.
- Same path and summary as an existing thread, different category → same id, no new thread.
- Existing squadron thread by another login on the same line → new thread; the other login's
  thread count is printed.
- Two of the operator's threads already match one finding (earlier concurrent double post) → no
  new thread, neither touched.
- A person's thread (no marker) on the same line → ignored; new thread.
- A person's thread that quotes a squadron marker after its first line → not squadron's.
- Listing for PR #4 when threads marked for `…#42` are returned by the host → none match.
- Thread marker with an unknown `name=value` field and extra spaces → parses.
- Finding description containing `<!-- squadron-finding:` → body has exactly one marker.
- Operator already has a pending review on the PR (host answers 422) → `ReviewPostRejectedError`
  with the host's message and errors, the pending-review hint, exit 1, summary written.
- Open squadron thread on the PR at the next `sq review pr` → absent from the prompt's
  unresolved discussions; a person's thread is still there.
- `--from` a JSON saved before this slice (no `pr`, no `reviewed_sha`) → exit 1 naming the
  missing keys; no host call beyond resolving TARGET.
- `--from` a file saved for PR #7 with TARGET #8 → exit 1 naming both.
- `--from --inline` after a push → exit 1 naming both shas; the same without `--inline` → the
  summary posts with the staleness line.
- `--drop F099` when the file ends at `F012` → exit 1 naming `F099`.
- `--drop` of every `concern` and `fail`, leaving notes → verdict `PASS`, no review post.
- `--drop` of every finding → the summary says no findings and carries the count line.
- `--from` with `--model` → exit 1 naming `--model`.
- Unthreaded concern whose summary contains `-->` → the hidden list still parses and the comment
  holds one unthreaded marker.
- Unthreaded concern with a 2,000-character description → the entry's description is 600
  characters and `description_truncated` is true.
- Enough unthreaded concerns that the block would pass the host's limit → the body is under the
  limit, fails come first, the first line carries `omitted={count}`, and the visible list is whole.

## Risk Assessment

### Technical Risks

- **One bad line rejects the whole review.** Very large diffs, where the host stops rendering a
  file, can fail this even for an added line. Handled by D3 and D9.
- **Matching across runs is a heuristic** (D6). A reworded finding that moved more than the
  margin, or whose thread is outdated, gets a second thread; a different problem within the
  margin of an existing thread gets none. Every finding is in the summary either way.

## Implementation Notes

### Development Approach

1. Move the post step to `review_pr_post.py`; 384's two post test files pass, assertions
   unchanged (helper imports moved to `pr_post_support.py`).
2. `compute_changed_lines` added-lines-only form, with tests.
3. `review/pr_threads.py`: markers, parse, finding id, body, placement, already-posted. Pure
   functions, tested without a host.
4. Adapter: models, errors, the two operations, captured fixtures, fake-runner tests.
5. `--inline` in the CLI: plan, dry run, the two writes, the reviewed marker, counts, D9's table,
   dry-run equality; the prompt filter of D13; the unthreaded list of D15.
6. `--from` and `--drop` (D14): the saved JSON's new keys, the loader, the one shape the post step
   takes, the refusal table.
7. `docs/PR-MARKERS.md`, `docs/COMMANDS.md`, README, slash-command text, CHANGELOG.
8. Live post and re-post; DEVLOG entry.

### Special Considerations

- Threads are public and posted with the operator's credentials. Only the finding's summary,
  description, location and the model name go into a thread; nothing from the artifact's digest or
  debug appendix.
- Release is a patch: new options on an existing command.
