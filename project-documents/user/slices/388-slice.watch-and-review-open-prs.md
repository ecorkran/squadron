---
docType: slice-design
slice: watch-and-review-open-prs
project: squadron
parent: user/architecture/380-slices.pull-request-workflow.md
dependencies:
- 381
- 382
- 383
- 384
- 387
- 389
- 390
- 482
- 484
interfaces: []
dateCreated: 20261227
dateUpdated: 20261228
status: deprecated
turns: 52
promptTokens: 5259663
cachedTokens: 4901808
cacheWriteTokens: 357809
completionTokens: 63499
durationSeconds: 610.4
costUsd: 6.456042
usageRounds: 2
pricedRounds: 2
usageByModel:
  claude-opus-5-6:
    rounds: 2
    costUsd: 6.4560423999999985
    completionTokens: 63499
revision_number: 1
---

# Slice Design: Watch and Review Open PRs

> **Dropped 20261228 (PM).** agent-review watches pull requests and starts the reviews (its slice 109).
> D6 and D7 shipped as a fix to `sq review pr`; the rest was not built.

## Overview

`sq pr watch` looks at the open pull requests of the current repository at an interval. It reviews
each one whose head has no reviewed marker (387) by the operator yet, one at a time, and posts the
sorted review through 387 and 390. `--once` makes a single pass.

Each review is an ordinary `sq review pr URL --post --inline --judge`, started as a background review
(484). The watcher decides which pull request is next, waits for that review, and says how it ended.

The slice also ships an example GitHub Actions workflow that runs one review on the pull request
event, for repositories that prefer an event to polling.

## Value

**User value.** Every pull request gets a review without anyone asking for one, including those from
outside contributors and small fixes that get none today.

## Technical Scope

### Included

- `sq pr watch` with `--once`, `--dry-run`, filters, daily limits and `--retry-failed`.
- One new adapter operation, `list_open_pull_requests`.
- A state file per repository: what was tried, at which head, and how it ended.
- Two config keys under `pr_watch.`.
- Wording for a posted review of someone else's pull request, for every `sq review pr --post` (D6).
- No submodules in the scratch worktree of a fork's pull request (D7).
- `docs/examples/review-pull-requests.yml` (D8).
- `docs/COMMANDS.md`, `docs/PR-MARKERS.md`, `docs/AGENT-OVERVIEW.md`, README, `commands/sq/pr.md` and its
  twin `commands/agents/sq-pr/SKILL.md`, CHANGELOG, DEVLOG.

### Excluded

- **Anything that changes code.** The watcher never merges, approves, pushes or commits, and never starts
  391. The only command it builds is `sq review pr`; a test pins that.
- **Several repositories in one process.** Run one watcher for each.
- **A checkout with several host remotes,** such as a fork with `upstream`. It is refused with the remote
  names, as `sq pr create` refuses it.
- **Reviewing pull requests from forks on an event.** The example workflow skips them (D8); the watcher
  covers them.
- **Windows.** Background reviews need macOS or Linux (484).
- **A dollar limit** (D5).
- **Posting as `github-actions[bot]`** (D8).

## Dependencies

### Prerequisites

- **484**, shipped: background reviews, `BackgroundReviewStore` and its records.
- **482**, shipped: `BackgroundStart`, the worker and its launcher.
- **390** and **389**, shipped: `--judge`, which sorts findings and sets the posted verdict, and
  `check_judge_options`.
- **387**, shipped: `--inline`, the reviewed marker and `parse_reviewed_marker`.
- **384**, shipped: `--post`, `marker_for`, `find_marked_comments` and the summary that D6 changes.
- **383**, shipped: `--reviews-dir`, `review.external_reviews_dir` and `resolve_reviews_dir`.
- **382**, shipped: `sq review pr`, the scratch worktree and its sweep.
- **381**, shipped: the adapter, `resolve_locator` and the fake runner.
- For the live run: `ecorkran/review-agent-scratch`, a private and nearly empty repository, and the Claude
  subscription. The example workflow needs two secrets there (D8).

## Architecture

### Component Structure

```
codehost/models.py              gains OpenPullRequest
codehost/protocol.py            gains list_open_pull_requests(locator)
codehost/github_queries.py      OPEN_PULL_REQUESTS_QUERY
codehost/github_parse.py        reads its nodes
codehost/github_cli.py          the new operation
codehost/worktree.py            ScratchWorktree is told whether to fetch submodules (D7)
pr/watch_plan.py                new, pure: which pull request is next, and why each other is not (D3)
pr/watch_state.py               new: the state file, its lock, the daily counts (D4, D5)
pr/watch_summary.py             new: reads the operator's own summary and its reviewed marker (D3)
pr/watch_lines.py               new, pure: the text of every line the watcher prints
pr/watch_outcome.py             new, pure: D4's two tables, and what the watcher asks of a review
pr/watch_pass.py                new: one pass, with the review call and the clock injected
pr/watch_loop.py                new: settles an earlier attempt, repeats the pass, gives the exit code
cli/commands/pr_watch.py        new: options, signals, printing
cli/commands/pr_watch_review.py new: starts one background review, waits, reads the result (D1)
cli/background/start.py         BackgroundStart takes the worker's arguments
cli/commands/run_background.py  passes this process's own, as today
cli/commands/review_background.py  a function that starts a review from plain values (D1)
pipeline/background_review.py   the record gains `reviewed_sha` (D4)
cli/commands/review_progress.py, review_pr.py  fill it in
cli/commands/review_pr_post.py, review_pr_inline.py   pass on whose pull request it is (D6)
cli/commands/review_pr.py, review_pr_from.py, review_pr_judge.py   pass on whether it is a fork's (D7)
review/pr_comment.py            the wording of D6
review/reviews_dir.py           its last two rules become a function (D2)
config/keys.py                  pr_watch.max_reviews_per_day, .max_outside_reviews_per_day
docs/examples/review-pull-requests.yml   new (D8)
```

`pr_watch.py` registers itself on `pr_app` and is imported by `cli/app.py`, as `review_pr.py` does with
`review_app`. The `pr/watch_*` modules import nothing from `cli`; what they need from it is passed in.

### Data Flow

```
start:  options → locator → identify operator → lock and read the state file
        → settle an attempt left `starting` or `running` (D4)

pass:   repeat until nothing is due or a stop was asked for:
          list open pull requests
          choose the next one (D3); a head the state file does not have is looked up on the host first
          record the attempt → start a background review → wait → record the outcome → print

loop:   pass → wait for the interval, or until a signal → pass …
```

The list is read again before every review. A review takes minutes, and by then a pull request may be
merged or have a new head. A pass handles each pull request once.

### State Management

`~/.config/squadron/pr-watch/<host>/<owner>/<repository>.json`, in lower case: the names come from the remote's
URL, a host ignores their case, and two clones that spell them differently must share one lock and one count. Each change writes a temporary file and
replaces the old one with it, as `background_review.py` does, so a killed write leaves the earlier file. A
watcher holds `lock_exclusive_nowait` on a `.flock` file beside it. The system drops that lock when the
process ends, however it ends. The reviewed marker on the pull request stays the source
for "has this head been reviewed"; the file holds what the host cannot say (D4).

## Technical Decisions

### D1 — Each review is a background review
Status: decided

The watcher starts `sq review pr --post --inline --judge` as 484 does for `--background`, with its own
arguments in place of the caller's command line, and waits for the record to end.

- **What it gives.** The record says why a review failed (`judge_failed`, `post_failed`, `provider_error`
  and so on), each review has its own log, a second review of the same pull request is refused, and a
  crash ends one review and not the watcher.
- **Stopping is simple.** The worker has its own session, so Ctrl-C in the terminal does not reach it. It
  finishes, posts and removes its scratch worktree even when the watcher is gone (D9).
- **Rejected: calling the review in the watcher's process.** 389 and 390 kept `run_judge` and
  `apply_judgement` free of exits for that. The rest of `sq review pr` is one long command that exits in a
  dozen places, and splitting it would change a working command to gain nothing the record does not give.

Every value on the command line is written as `--name=value`, then come `--` and the pull request's URL, so no
value can become an option.

`start_review` reads its options from the command that is running, prints a document and exits. The part that
starts the worker becomes a function that takes the review type, a new review id and the arguments, and returns
the `Attempt`.
`start_review` keeps its checks and its printing around it; the watcher calls the function alone.

`--judge` and `--inline` are always on, and there is no option to turn them off. The plan requires both
before anything is posted unattended, and 390's measurement supports it: 231 of 248 bugs were in Block or
Fix, and none of high or critical severity in Skip.

### D2 — Saved reviews stay out of the checkout
Status: decided

`sq review pr` saves into `project-documents/user/reviews/` when the project has it. A watcher would leave
untracked files in the operator's working tree day and night. It passes `--reviews-dir` with the
directory a repository without that folder gets: `review.external_reviews_dir` when it is set, else
`~/.config/squadron/reviews/<host>/<owner>/<repository>/`. `--reviews-dir` replaces it. The path is made
absolute. Because the review gets it as `--reviews-dir`, the file names carry the owner and the repository. The architecture asked
for the project's directory when there is one and now names this exception. The watcher prints the directory
and the rule that chose it once when it begins, and each saved file with its review.

### D3 — Which pull request is next
Status: decided

An open pull request is due when it passes the filters, the state file has no attempt that holds its current
head (D4), and the operator has no reviewed marker for that head on it.

- **Filters.** Drafts are skipped unless `--drafts`. `--author LOGIN` and `--label NAME` can be repeated;
  each takes any of its values, and both must hold when both are given. On GitHub only people with triage
  rights can set a label, so `--label` is how an operator approves each outside pull request by hand.
- **Only the operator's own marker counts.** Anyone can write a comment with a marker, so a marker from
  another login would let an author switch the review off. The price is that two operators who both watch
  one repository both review it. The documentation says to run one watcher for each repository.
- **Order.** Pull requests that are not from outside come first, then the lowest number.
- **Outside** means that the author is not the operator and the host does not name them an owner, member
  or collaborator of the repository. `OpenPullRequest.author_is_member` carries the host's answer, so
  GitHub's own terms stay in the adapter. Bots such as Renovate count as outside.

`OpenPullRequest` holds the record, `author_login`, `author_is_member`, `is_draft` and `labels`.
The listing shares the page limit of the thread listing, most recently updated first, and logs a WARNING
when more remain. A head whose marker was found is kept in the state file and not looked up again, so an idle
pass is the listing alone: one call for every 100 open pull requests.

The comments of a pull request are read only when its turn comes, and at the end of a pass for those held by a
limit, so that the number held is right. A held pull request without a marker is therefore read once in each pass.

### D4 — What is remembered, and failures
Status: decided

```json
{
  "schema_version": 1,
  "attempts": [
    {"number": 12, "head_sha": "…", "started_at": "…", "review_id": "review-…",
     "outside": false, "outcome": "posted"}
  ]
}
```

| `outcome` | Meaning | Tried again at this head | Counts for D5 |
|---|---|---|---|
| `starting` | written with a new review id before the review is started | no | yes |
| `running` | started, end not seen yet | no | yes |
| `posted` | the review is on the pull request | no | yes |
| `already_reviewed` | the operator's marker was found at this head; no review was started | no | no |
| `nothing_to_review` | the diff has no code the review looks at | no | no |
| `failed` | any other end | no | yes |
| `released` | a failure given another try by `--retry-failed` | yes | yes |

- **A failure is final for that head,** as the plan says. The line that reports it names the pull request,
  the kind, the message, the log, and the command that runs the review by hand.
- **The head is the one that was reviewed.** A pull request can move between the list and the review. The
  review's record gains an optional `reviewed_sha`, written when the review starts, and the attempt takes its
  head from there when it becomes `running`.
- **Two `provider_error` ends in a row stop the watcher** with exit 1. A missing Claude login, an outage and a
  used-up subscription all look like this, and squadron cannot check a Claude login before a review. Going on
  would fail every open pull request.
  "In a row" is within one process, over its passes, the settled review of an earlier watcher included. Any other
  end starts the count again.
- **`--retry-failed`** turns every `failed` into `released` before the first pass, for use once such a cause is
  gone. An attempt that an earlier watcher left is settled first, so it gets another try too.
- **A watcher that was stopped** leaves `starting` or `running`. The next one reads that review's record first,
  waits for it if it still runs, and records its end. So there is still one review at a time, and every review
  is counted. A `starting` attempt without a record never became a review and is taken out.
- **A write of the state file that fails** ends the watcher with exit 1 and the file's path. The attempt is
  written before the start, so no review runs that the limits do not know.
- **An attempt is dropped** once it is over 24 hours old and is not at the head of an open pull request.
- **A state file that cannot be read stops the watcher.** The message has the `mv` command that sets the file
  aside, and says what that does: the limits count from zero, and heads already reviewed are found again by
  their markers.

How the wait for a review ends decides the attempt. The wait has a limit of three hours, a named constant.

| End of the wait | Outcome |
|---|---|
| `completed` | `posted` |
| `failed` with the kind `nothing_to_review` | `nothing_to_review` |
| `failed` otherwise | `failed`, with the record's kind and message |
| any other: `orphaned`, `not_found`, `unreadable`, `unknown_status`, `timed_out`, `paused` | `failed`, with this word as the kind |

A start that failed takes its attempt out again, because no model was called:

| `failure.kind` of the start | What happens |
|---|---|
| `review_running`, `target_not_found` | the pull request is left for the next pass |
| `host_failed`, `start_timeout`, `start_failed` | the pass ends; the loop goes on after the interval |
| any other, such as `missing_credential` or `classification_failed` | the watcher exits 1: waiting does not fix it |

`start_unconfirmed` has a review id and is treated as started.

A `CodeHostError` in the watcher's own calls gets its kind from `code_host_kind`, as in 484, and follows the
same table, so a `gh` that is missing or signed out ends the watcher. A `target_not_found` there ends the pass.
Before the first pass, where the repository and the operator are looked up, any such error exits 1.

Every failure in this section, a refused second watcher and an unreadable state file included, is logged at
WARNING with the pull request, when there is one, and the kind. A failure of the state file has the kind
`watcher_running`, `state_unreadable` or `state_not_written`.

### D5 — Two daily limits
Status: decided

| Config key | Option | Default | Limits, over the last 24 hours |
|---|---|---|---|
| `pr_watch.max_reviews_per_day` | `--max-per-day` | 20 | all reviews this watcher started |
| `pr_watch.max_outside_reviews_per_day` | `--max-outside-per-day` | 5 | those of outside pull requests |

The first stops a runaway watcher. The second stops a stranger who pushes twenty commits from using up the
operator's money, or the reviews the operator's own pull requests need. `0` for the second means that
outside pull requests are never reviewed: they are then not due, and not counted as held. The first must be at
least 1.

- The counts come from the state file, so restarts and `--once` from cron share them.
- At a limit, due pull requests are held and reviewed when the window allows. One line says how many are
  held and when the next can start. That is not a failure.
- A dollar limit could be passed without notice, since some providers report no cost. The defaults are chosen,
  not measured.

### D6 — A review of someone else's pull request never reads as approval
Status: decided

Text in a pull request can talk the reviewer or the judge into PASS. So when the author is not the login
that posts, the summary differs in two places:

- The heading of a PASS is `## Squadron review — no blocking findings`. The other verdicts keep theirs.
- Every verdict has this line under the model line: `> **Not an approval.** A model wrote this from text and
  code the author controls. A person decides whether to merge.` When a staleness line follows, a line with only
  `>` stands between the two, so that they are two paragraphs.

This holds for every `sq review pr --post`, watched or not, since the Project Manager's rule is about the
posted review and not about who started it. An author whose account is gone counts as someone else. Reviews of
the operator's own pull requests are posted as today.

`_resolve_live_head` reads the pull request again before a post and today returns only its head. It returns
the whole answer instead. `post_review` compares the author with the operator's login and passes the result
through `_post_inline` and `build_inline_plan` to `compose_summary`, as a required argument. Its wrapper
`compose_comment` takes it too.

The hidden reviewed marker keeps `verdict=PASS`, because tools read it by contract. `docs/PR-MARKERS.md`
gains the rule that a tool must not merge or approve on it. The posted review stays a comment-type review.

### D7 — A fork's pull request gets no submodules
Status: decided

The scratch worktree runs `git submodule update --init --recursive` with the operator's git credentials. So a
fork's pull request can bring a private repository into the worktree in three ways: a changed `.gitmodules`, a
submodule moved to a commit with a `.gitmodules` of its own, or simply a private submodule that the repository
already has. A reviewer reads the whole checkout, and could quote it in a public comment.

So no submodule is fetched when the pull request comes from a fork, whatever it changed. The review runs, the
submodule directories are empty, and one line on stderr says so when the checkout has a `.gitmodules`: a WARNING of
`ScratchWorktree`, which every caller already shows. `ScratchWorktree` and `run_judge` take this as
a required argument from `ResolvedPullRequest.is_cross_repository`, so no caller can forget it. Pull requests
from branches of the repository itself are reviewed as today.

The price is that a reviewer may report something in a submodule as missing. Refusing the review was
rejected: it would leave every fork's pull request in a repository with submodules without one. The
architecture asked for a complete worktree and now names this exception.

### D8 — The example workflow
Status: decided

`docs/examples/review-pull-requests.yml`. It is not in `.github/workflows/`, so it does not run on squadron
itself. Its parts, and what each one is for:

| Part | Why |
|---|---|
| `on: pull_request`, never `pull_request_target` | GitHub gives a fork's run no secrets and a read-only token |
| `if:` the head repository is this one, not a draft, not Dependabot | those runs could not post, so they are skipped and not failed |
| `actions/checkout` with `ref` set to the base sha | the project's rules and config come from the base and not from the pull request |
| no step runs anything from the pull request | the review makes its own worktree, and the reviewer can only read it |
| `astral-sh/setup-uv`, then `uv tool install 'squadron-ai>=0.26.9'` | installs the released squadron and a Python for it; before 0.26.9 a reviewer could read files outside the checkout |
| `permissions: contents: read` | the job's own token can only fetch |
| `GH_TOKEN` from the secret `SQUADRON_GH_TOKEN`, `ANTHROPIC_API_KEY` from a secret of that name, both on the review step only | the two credentials to add, named in the file's header |
| `concurrency` by pull request number, cancelling the older run | a new push replaces the review of the old head |
| the command's exit code is the check | red when a finding blocks the merge or there is no whole review; the header says that green is not an approval |

The command is `sq review pr "$PR_NUMBER" --post --inline --judge`. A person who can push a branch to the
repository can also change this file on it and so reach the secret. The header says that, and that pull
requests from forks need `sq pr watch`. `pull_request_target` was rejected: it would hand the credential to
runs that a stranger starts.

`SQUADRON_GH_TOKEN` is a fine-grained personal token for the one repository, which can read contents and issues
and write pull requests. The review is then posted under the login of the operator who made the token, as the
architecture requires. The job's own token was rejected: it posts as `github-actions[bot]`, the adapter cannot
read that login the way it reads a person's, and GitHub spells it differently in its two APIs, so a second post
would repeat every thread.

A test reads the file and checks the trigger, the `if`, the base ref, the permissions, that the secrets are
on one step, and that its `sq` command parses.

### D9 — Stopping
Status: decided

`SIGINT` and `SIGTERM` do the same: the watcher exits at once with 0. A review that is running is a process of
its own. It finishes, posts and removes its worktree, and the next watcher settles it (D4). The last line
names it, or says only `Stopped.` when none runs.

One handler for both signals raises `SystemExit(0)`. During a start, 482's launcher stops the worker on any
exception and passes it on, so that ends with 0 too, and the next watcher settles the `starting` attempt.

A service manager that stops all processes of a service, as systemd does by default, also kills the review.
Its worktree is then removed by the sweep of the next review. `docs/COMMANDS.md` names `KillMode=process` for
systemd, which stops only the watcher.

### D10 — Reviewers the pull request could steer or read through are refused
Status: decided

Before the first pass `sq pr watch` works out the reviewer as `sq review pr` does, and exits 1 when

- a recipe has a reviewer that runs a Claude Code command, such as `claude-code-review`. It reads CLAUDE.md from
  the pull request's checkout, so its author can steer it;
- a profile of the reviewer or the judge sets `sandbox` to anything but `read-only`. That reviewer can read
  more than the checkout.

Both are checked by the property and not by a name. `--judge-model` also has 390's checks. `sq review pr` still
takes both, with the warnings it has, because a person chooses them for one pull request. The architecture now
names `claude-code-review` as the exception to its rule on convention inputs.

## Implementation Details

### API Contracts

```
sq pr watch [--once] [--dry-run] [--interval SECONDS]
            [--author LOGIN]... [--label NAME]... [--drafts]
            [--max-per-day N] [--max-outside-per-day N] [--retry-failed]
            [--model NAME] [--judge-model ALIAS] [--reviews-dir DIR] [--cwd DIR]
```

- `--interval` is 300 by default, a named constant. Less than 60 is refused.
- `--dry-run` makes one pass that only reads. It prints every open pull request with `would review`, or why not,
  without the time in front.
  The comment itself takes a review to know: `sq review pr URL --post --inline --judge --dry-run` prints it.
- **Exit codes.** `--once`: 0 when every due pull request was reviewed or held by a limit, also when there
  was none; 1 when a review failed, a due pull request was left for the next pass (D4) or the pass could not
  finish. A review of an earlier watcher that is settled as `failed` counts as failed. A FAIL verdict is a review that worked. The
  loop: 0 when stopped by a signal, 1 when it ended by itself.

```python
def list_open_pull_requests(self, locator: RepositoryLocator) -> list[OpenPullRequest]: ...
```

### UI Specifications

One line for each event on stdout, each with the time in front. Refusals and errors go to stderr.

```
Watching github.com/acme/widgets as octocat: every 300 s, at most 20 reviews a day, 5 of them outside
Reviews are saved in ~/.config/squadron/reviews/github.com/acme/widgets (built-in default)
#12 reviewing b67cf55 by mallory (outside), review-20261227-pr-1a2b3c4d
#12 posted FAIL https://github.com/acme/widgets/pull/12#issuecomment-1
    saved: {path}
#14 failed: judge_failed: {message}
    log: {path}
    not tried again until its head moves; by hand: sq review pr {url} --post --inline --judge
#15 nothing to review
2 due and held: 20 of 20 reviews used in 24 hours, next at 09:14
Stopped. The review of #12 goes on: review-20261227-pr-1a2b3c4d
```

The two paths are printed in full. The command to run by hand repeats `--model` and `--judge-model` when they were
given. A review held by the second limit reads `1 due and held: 5 of 5 outside reviews used in 24 hours, next at …`.

After a review the watcher reads its own summary comment once, for the URL and the posted verdict. The
record's verdict is the reviewer's, from before the sort. When that read fails the line says `posted` alone.
The `held` line is printed again only when it changes.

## Integration Points

### Provides to Other Slices

- `list_open_pull_requests` on the adapter.
- For 391: nothing that starts it, and the test that pins the one command the watcher builds.

### Consumes from Other Slices

- 482's `BackgroundStart`, which takes the worker's arguments from its caller from now on.
- 484's record and wait. The record gains `reviewed_sha`. A new failure kind there is a `failed` attempt here.
- 383's choice of the reviews directory, whose last two rules become a function.
- 384's summary, whose wording D6 changes, and its marker lookup.
- 382's worktree, which D7 changes for forks.
- 387's reviewed marker. Without it a head would be reviewed again by a watcher with a new state file.
- 390's sort. A judge that fails posts nothing, and the attempt is `failed`.

## Success Criteria

### Functional Requirements

- [ ] A pass over three open pull requests, one already reviewed at its head, reviews exactly the other two.
- [ ] A push to a reviewed pull request causes one new review on the next pass and no other.
- [ ] A review that fails is reported with its pull request and error, and the pass goes on with the next.
- [ ] `SIGINT` and `SIGTERM` stop the watcher as D9 says, and no scratch worktree is left.
- [ ] Neither daily limit is passed, also over a restart and with `--once`.
- [ ] Every case under Test Cases has a test.
- [ ] The example workflow runs as written on a real repository; one live pass of it and one of
      `sq pr watch` are recorded.

### Technical Requirements

- [ ] `ruff format`, `ruff check` and `pyright` clean, and no test calls a model, `gh` or the network.
- [ ] One test runs a pass through the real worker with 484's stand-in for `gh` and no model. The stand-in
      learns to answer the new listing.
- [ ] A test holds every command line the watcher can build to `review pr`.

### Verification Walkthrough

This is a draft; the commands do not exist yet. Run it from a clone of `ecorkran/review-agent-scratch`, with
`sq` from this slice's build. Pull requests `<a>`, `<b>` and `<c>` each add one small function with a bug.

1. Refusals, each exit 1 with no host write:
   ```
   $ sq pr watch --interval 5
   --interval must be at least 60 seconds
   $ sq pr watch --model claude-code-review
   sq pr watch cannot use claude-code-review: it takes instructions from the pull request's checkout
   ```
2. Review one by hand, then look at what a pass would do:
   ```
   $ sq review pr <a> --post --inline --judge
   $ sq pr watch --dry-run
   #<a> already reviewed at …
   #<b> would review
   #<c> would review
   ```
3. One pass. Exit 0:
   ```
   $ sq pr watch --once; echo $?
   #<b> reviewing …
   #<b> posted … https://github.com/ecorkran/review-agent-scratch/pull/<b>#issuecomment-…
   #<c> reviewing …
   #<c> posted …
   0
   $ gh pr view <b> --json comments --jq '.comments | length'
   1
   $ git status --porcelain
   ```
   The last command prints nothing: no review was saved into the checkout.
4. Push one commit to `<b>`, then `sq pr watch --once`. Only `#<b>` is reviewed. A second run prints no review.
5. Stop during a review. Push a commit to `<c>`, then:
   ```
   $ sq pr watch & sleep 60; kill -TERM $!; wait $!; echo $?
   Stopped. The review of #<c> goes on: <review-id>
   0
   $ sq runs wait <review-id>; echo $?
   0
   $ git worktree list | grep -c 'squadron/worktrees'
   0
   ```
6. The limit. Push a commit to `<a>`, then `sq pr watch --once --max-per-day 1` prints `1 due and held` and exits 0.
7. The example workflow as written. It needs the secrets `SQUADRON_GH_TOKEN` and `ANTHROPIC_API_KEY` in the
   scratch repository, credentials the implementing agent does not have. Until they are there, this step alone
   is `BLOCKED:`. With them: open a pull request, wait for the run to end (red when a finding blocks), push a commit, and see one
   comment with the operator's login and no repeated thread.
8. Remove the scratch pull requests, branches and workflow.

### Test Cases

- The head moves between the list and the review, and that review fails → the attempt has the new head, and the
  next pass does not review it again.
- No state file → the counts start at zero, and the first attempt makes the file.
- The watcher is killed while it writes the state file → the earlier file is intact, and its lock does not stop
  the next start.
- The worker of a review is gone, or its record was pruned → `failed` with `orphaned` or `not_found`, and the
  pass goes on.
- Each row of D4's two tables of failures, a second watcher and a bad state file → one WARNING each, with the kind.
- Two reviews in a row end with `provider_error` → exit 1, and the third pull request is not started. A review
  that is posted between them → the watcher goes on.
- `--dry-run` while a review runs → `being reviewed` at once, with no lock taken and no file changed. With
  `--retry-failed` → refused.
- Two passes over a pull request that was reviewed by hand → its comments are read once.
- A reviewed marker from another login → the head is reviewed.
- A pull request is merged while an earlier one is reviewed → it is not reviewed.
- A start is refused with `review_running` → the pull request is left for the next pass, its attempt is gone, and
  `--once` exits 1.
- Two clones spell the owner in different letter case → one state file, and the second watcher is refused.
- A pull request with documentation only → `nothing to review`, once for each head, exit 0, no use of a limit.
- The operator's marker is from 0.26.0, without a verdict → the head counts as reviewed.
- A summary posted without `--inline` has no reviewed marker → the head is reviewed.
- The judge fails for the first of two → one `failed` line, the second is reviewed, exit 1 with `--once`.
- Five outside pull requests used the outside limit and a member's is due → the member's is reviewed.
- An outside pull request with a lower number than a member's → the member's comes first.
- The watcher is killed during a review and started again → it waits for that review and starts no second one.
- A second watcher of the same repository → exit 1, and the first is not disturbed.
- The state file is not valid JSON → exit 1 with its path and the `mv` command, and the file is unchanged.
- The state file cannot be written → exit 1 with its path, and no review is started.
- `SIGINT` or `SIGTERM` during a start → exit 0 and no worker is left. The next watcher takes the attempt out when
  the review has no record.
- The watcher is killed right after the worker's receipt → the next one finds the review by its id and counts it.
- The worker dies before its receipt → one WARNING, the attempt is gone, and the loop makes the next pass.
- `gh` is signed out between two passes → exit 1. It is signed out at the start → exit 1 before the first pass.
- A review with a Block is posted → `posted FAIL` with the URL, outcome `posted`, exit 0 with `--once`.
- The summary cannot be read after a review → `posted` alone, outcome `posted`.
- The host does not answer during a pass → one error, and the loop makes the next pass after the interval.
- `--retry-failed` with 20 of 20 used → the failed one is held, not reviewed.
- An author whose account is deleted → outside, and the line of D6 is posted.
- A PASS on someone else's pull request → D6's heading and line, no `PASS` in the heading, and `verdict=PASS` in
  the marker. On the operator's own → the body of today.
- A fork's pull request that leaves submodules alone, in a repository that has one → reviewed, with no
  `git submodule` call, also for `--from FILE --judge`. From a branch of the repository → the submodule is fetched.
- `--model` with a Claude Code command, or a profile with `sandbox = "workspace-write"` → exit 1 before any host call.

## Risk Assessment

### Technical Risks

- **The review itself can still be talked into missing something.** D6 changes how a PASS reads, not whether it
  is right.

### Mitigation Strategies

- Skipped findings and their reasons are on the pull request (390), and every answer is saved beside the review.

## Implementation Notes

### Development Approach

Existing tests that change:

| Tests | Change |
|---|---|
| `tests/cli/test_review_pr_judge_new.py`, `test_review_pr_from.py`, `test_review_pr_judge_from.py`, `test_review_pr_sorted_post.py` | their fixture's author is not the operator, so the asserted PASS heading becomes D6's |
| `tests/review/test_pr_comment.py`, `test_pr_sorted_summary.py` | pass whose pull request it is; bodies stay those of the operator's own |
| `tests/cli/test_review_pr_inline.py` | its expected body is composed as that of someone else's, since its fixture's author is not the operator |
| `tests/codehost/test_worktree.py`, `tests/load/test_worktree_concurrency.py`, `tests/cli/test_review_pr_judge_run.py` | pass the argument of D7 |
| `tests/cli/pr_judge_support.py` | `JudgeHarness.worktree`, which `tests/cli/conftest.py` puts in place of `ScratchWorktree`, accepts the argument of D7 |
| `tests/cli/background/test_start.py` | passes the worker's arguments, and what `check_platform` names in its message |

### Special Considerations

- `commands/sq/pr.md` and its twin tell an agent to use `watch` only with `--once` or `--dry-run`. The loop
  belongs in a terminal or a service.
- `cli/commands/review_pr.py` has 642 lines. It only passes values on.
- The release is a minor version: a new user-facing feature.
- Relative effort: 3/5.
