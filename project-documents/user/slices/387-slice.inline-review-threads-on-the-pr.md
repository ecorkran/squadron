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
dateUpdated: 20261221
status: not_started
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
- `docs/PR-MARKERS.md`: the three markers (384's summary marker, the thread marker, the reviewed
  marker) as a contract. `docs/COMMANDS.md`, README and `commands/sq/review.md` gain `--inline`.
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
  summary gains one hidden trailing line (D12); without it, nothing changes.
- **Posting from a stored artifact**, as in 384.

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
  review_pr(...)                 gains --inline; calls the post step
  assemble_pr_metadata(...)      skips squadron's own threads (D13)
cli/commands/review_pr_post.py   moved here from review_pr.py, plus the inline step
  post_review(...)               384's flow, unchanged in behavior
  _post_threads(...)             list threads → plan → print or write

review/pr_threads.py             no codehost import
  THREAD_MARKER_PREFIX           the thread marker's shape, defined once
  thread_marker(pr_key, sha, finding_id) / parse_thread_marker(body)
  thread_marker_query(pr_key)    what the adapter is asked to match (D4)
  reviewed_marker(pr_key, sha)   the summary's hidden trailing line (D12)
  finding_id(path, summary)
  plan_threads(findings, added_lines, existing, pr_key, sha, model) → ThreadPlan
  ThreadPlan                     planned threads, already-posted, summary-only (with reason)
  SummaryOnlyReason              StrEnum (see D3)

review/rounds/changed_lines.py   compute_changed_lines can leave deletion-only hunks out

codehost/
  protocol.py                    post_review_threads, list_marked_threads
  models.py                      ThreadDraft, ReviewThread, PostedReview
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
| No location, the `unverified` location, or no path in it | summary only: `no-location` |
| Path matches no changed path, or more than one (`paths_match`) | summary only: `outside-diff` |
| Location names no line (bare path, `path#symbol`) | summary only: `no-line` |
| A cited line is an added line | thread on the first such line |
| An added line lies within `CHANGED_LINES_MARGIN` of the cited span | thread on the nearest one; the body names the cited location |
| Otherwise | summary only: `outside-diff` |

The thread uses the diff's path, not the path as cited. The reasons are a `StrEnum`; the printed
counts group by it.

`location_verified` is not consulted. It is checked against the review's working directory, which
for `--no-tools` is the operator's checkout, so it reads `False` for a file the PR adds. The diff
decides instead: the path must be a changed path and the line an added line or within the margin
of one.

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
output plus one last line:

```
<!-- squadron-reviewed: {pr key} sha={reviewed sha, full} -->
```

The summary is updated in place, so it names the latest reviewed sha. 384's first-line marker and
its discovery are untouched, the line renders as nothing, and without `--inline` it is not
written. 388 finds it with the existing `find_marked_comments`; no new operation. Adding the sha
to 384's own marker was rejected because it changes the string 384's discovery matches on.

### D13 — Squadron's own threads are left out of the next review's prompt
Status: decided

`assemble_pr_metadata` renders every unresolved thread into the prompt as "Unresolved
discussions". After this slice those include squadron's own threads, marker line and all. A thread
whose first comment starts with `THREAD_MARKER_PREFIX` is skipped there, any author: that input is
for what other reviewers raised, and repeats of squadron's own findings are handled by D6.

## Implementation Details

### API Contracts

```
sq review pr [TARGET] --post --inline [--dry-run]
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
`tests/cli/test_review_pr_post_failures.py`) drive the command through the CLI and pass
unchanged; this lands as its own commit before any inline code.

## Integration Points

### Provides to Other Slices

- The thread marker and `parse_thread_marker`, for 388 and for tools that answer reviews.
- The reviewed marker (D12): how 388 knows a head sha already has a squadron review, whether or
  not that review opened a thread.
- `list_marked_threads`, which 388 can use to see what squadron has posted on a PR.
- `post_review_threads`, the path 388 posts through (`--post --inline`).

### Consumes from Other Slices

- 384's post step, composer and marker.
- 381's protocol, runner seam, error rendering and fake runner.
- 954's changed-line computation; 904's location fields.

## Success Criteria

### Functional Requirements

- [ ] A finding whose cited line the PR added appears as a thread on that path and line; a
      finding outside the diff, or with no location, appears only in the summary; the three
      counts and the reasons are printed.
- [ ] Posting again at one head sha: no thread is posted for any finding that matches under D6.
      When every placeable finding matches, the run records one write (the summary update) and
      no review post; otherwise the review holds only the unmatched findings.
- [ ] Posting after a push, with an open thread whose host-reported line is within the margin of
      a new finding: no thread for that finding; a finding with no matching thread gets one.
- [ ] A finding matching a resolved thread gets no new thread, and no call edits or reopens any
      thread (no write other than the summary and the one review post).
- [ ] The marker in the exact body sent over stdin parses back to the PR key, the full reviewed
      sha and the finding id.
- [ ] The review post's payload has `event: COMMENT` and `commit_id` equal to `fetched.head_sha`,
      including when the operator is the PR author, when the live head differs, and when
      `record.head_sha` differs.
- [ ] With `--inline`, the summary's last line is the reviewed marker with `fetched.head_sha`,
      and a later post still finds and updates that comment.
- [ ] Without `--inline`, `--post` records exactly the calls 384's tests assert and writes no
      reviewed marker; 384's two post test files pass unchanged.
- [ ] `--inline` without `--post` exits 1 with zero host calls.
- [ ] `--dry-run` records zero writes, and its stdout summary and each thread body equal the
      stdin of the next real run's two writes over the same `ReviewResult`.
- [ ] Each row of D9's table: asserted exit code, write count and WARNING log line.
- [ ] One recorded live post on a real PR, and a second run that opens no thread matching one
      from the first.

### Technical Requirements

- [ ] `ruff format`, `ruff check`, `pyright` clean.
- [ ] `tests/codehost/test_import_boundaries.py` passes unchanged; `review/pr_threads.py` imports
      nothing from the adapter package.
- [ ] No test needs `gh`, network or auth; thread fixtures under `tests/codehost/fixtures/gh/` are
      captured from a real PR.
- [ ] `compute_changed_lines` callers from 954 behave as before (their tests unchanged).
- [ ] `docs/PR-MARKERS.md` exists and a test asserts the marker examples in it parse.

### Integration Requirements

- [ ] 388 can post through `--post --inline`, read squadron's threads with `list_marked_threads`
      and `parse_thread_marker`, and tell a reviewed head from the reviewed marker, without
      another adapter operation.

### Verification Walkthrough

Draft; refined at the end of implementation. Run in a clone with `gh` authenticated, against an
open PR you can comment on that changes at least one `.py` file. `--inline` does not exist until
this slice is implemented.

1. Preview:
   ```
   sq review pr <n> --post --inline --dry-run
   ```
   Stdout shows the summary body, then one `--- thread: path:line ---` block per planned thread.
   Stderr shows `would create` and the `Threads:` counts. `gh pr view <n> --json comments,reviews`
   shows nothing new.
2. Post:
   ```
   sq review pr <n> --post --inline
   ```
   Prints the summary comment URL, the review URL and the counts. On the PR's "Files changed"
   tab each thread sits on its line with a Resolve button. The summary comment lists every
   finding, including those with no thread.
3. Read a marker back:
   ```
   gh api repos/<owner>/<repo>/pulls/<n>/comments \
     --jq '[.[] | select(.body | startswith("<!-- squadron-finding:"))][0].body' | head -1
   ```
   Shows `<!-- squadron-finding: <host>/<owner>/<repo>#<n> sha=<head sha> id=<12 hex> -->`.
4. Post again without pushing:
   ```
   sq review pr <n> --post --inline
   ```
   The summary URL is the same as step 2. Findings the second run repeats get no second thread;
   the counts line reports them as already on the pull request. A finding the second run raises
   for the first time may get a thread.
5. Resolve one thread on the PR, push a commit that leaves another finding's code in place, and
   post again. The resolved thread stays resolved and unedited; the still-open finding gets no
   second thread; a finding about the new commit gets one.
6. Confirm the plain path is unchanged: `sq review pr <n> --post` updates the summary and creates
   no review.
7. Confirm the refusal: `sq review pr <n> --inline` prints that `--inline` requires `--post` and
   exits 1.

### Test Cases

- Cited range `path:40-50` where only line 44 was added → thread on 44, body has the `Cited:` line.
- Cited line 2 lines below the last added line → thread on that last added line, with `Cited:`.
- Cited line 10 lines from any added line → summary only, `outside-diff`.
- Finding cites a line next to a deletion-only hunk → summary only, `outside-diff`.
- Cited path `foo.py` when the diff changes `src/foo.py` and `lib/foo.py` → summary only,
  `outside-diff`.
- Changed file with no hunk (binary, mode change) → summary only, `outside-diff`.
- `pass` finding on an added line → summary only, `not-a-problem`.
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

## Risk Assessment

### Technical Risks

- **One bad line rejects the whole review.** Very large diffs, where the host stops rendering a
  file, can fail this even for an added line. Handled by D3 and D9.
- **Matching across runs is a heuristic** (D6). A reworded finding that moved more than the
  margin, or whose thread is outdated, gets a second thread; a different problem within the
  margin of an existing thread gets none. Every finding is in the summary either way.

## Implementation Notes

### Development Approach

1. Move the post step to `review_pr_post.py`; 384's two post test files pass unchanged.
2. `compute_changed_lines` added-lines-only form, with tests.
3. `review/pr_threads.py`: markers, parse, finding id, body, placement, already-posted. Pure
   functions, tested without a host.
4. Adapter: models, errors, the two operations, captured fixtures, fake-runner tests.
5. `--inline` in the CLI: plan, dry run, the two writes, the reviewed marker, counts, D9's table,
   dry-run equality; the prompt filter of D13.
6. `docs/PR-MARKERS.md`, `docs/COMMANDS.md`, README, slash-command text, CHANGELOG.
7. Live post and re-post; DEVLOG entry.

### Special Considerations

- Threads are public and posted with the operator's credentials. Only the finding's summary,
  description, location and the model name go into a thread; nothing from the artifact's digest or
  debug appendix.
- Release is a patch: a new option on an existing command.
