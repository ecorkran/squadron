---
docType: slice-plan
parent: 380-arch.pull-request-workflow.md
project: squadron
dateCreated: 20260912
dateUpdated: 20261227
status: in_progress
---

# Slice Plan: Pull Request Workflow

## Parent Document
`380-arch.pull-request-workflow.md` — Architecture: Pull Request Workflow

## Planning Context

Architecture-level. The parent describes three capabilities on one new boundary:

- **Review a PR** — `sq review pr <target>` as the existing code review with adapter-resolved inputs.
- **Post findings back** — an opt-in, attributed, idempotent write of the saved review to the PR.
- **Create a PR** — `sq pr create` composing a title and body from commits, slice artifacts, and
  the latest review, with squadron-written sections the model fills.

The one genuine foundation is the code-host adapter: a protocol whose operation list the parent
fixes, a GitHub implementation over the operator's `gh`, a typed PR record, and the enumerated
failure modes. Everything else consumes it. The review command and the PR-creation command are
independent of each other once the adapter exists; posting depends on persistence, because it
posts a saved artifact; persistence is sequenced behind the 900-band slices 916 and 917 that are
changing the seams it attaches to.

Two constraints from the parent shape the order. First, existing flows do not change and no PR is
ever required, so every slice adds a path beside the current ones and each leaves `sq review code`,
slice persistence, and the pipeline action behaving as today. Second, the review command can ship
before persistence: an unsaveable PR review displays its result and warns that it was not
persisted, through the existing not-persistable path, until the persistence slice lands. That is
stated, not silent, and it lets the two `main`-side dependencies land on their own schedule.

Slice indices follow the initiative base, 381 onward. Work forks from and merges into
`squadron-pr`, the configured integration branch for this initiative.

---

## Foundation Work

1. [x] **(381) Code-Host Adapter and PR Target Resolution** — The adapter protocol with exactly the
   operation list the parent fixes (resolve a PR, report its base and the host default branch,
   check a branch exists on the host, fetch base and head, list unresolved review discussions,
   find and update the operator's own prior comment, post a review comment, open a PR, identify
   the operator); its GitHub implementation over `gh`, reached through one injected process-runner
   seam with a timeout constant; the typed PR record (host, owner, repository, number, base ref,
   head ref, head sha, URL) produced once at the boundary and living in the adapter package; the
   target grammar (number, URL, `owner/repo#n`, branch, absent) with explicit forms resolving
   against any matching local remote and bare forms requiring exactly one host remote, foreign
   repositories refused by name; base and head fetched into namespaced local refs with the
   merge-base range computed between them; every failure mode named in the parent as a distinct
   error with a WARNING-or-higher log line and a non-zero exit, each tested against a fake runner;
   and `sq doctor` presence checks (`gh` on PATH, hosts file readable) within 905's pure-check
   contract. Read-only against the host. The proving consumer is `sq pr show <target>`, a
   read-only command in the new `sq pr` group that prints the resolved record, the fetched refs,
   and the range that a review would examine.
   - **Value:** Architectural enablement — every other slice consumes this boundary, and the
     failure modes are implemented and tested once. Operator value from `sq pr show`: "what would
     be reviewed" is answerable before any model runs.
   - **Success Criteria:**
     - Each of the five target forms resolves to the same PR record for the same PR; the
       fork-with-`upstream` layout resolves explicit forms and refuses bare forms with the remote
       names listed.
     - After resolution, `git merge-base` between the two namespaced refs succeeds without the
       operator's clone having fetched either branch beforehand, and no operator branch or the
       working tree has changed.
     - Every named failure mode has a unit test using the fake runner that asserts the error type,
       the log line, and the exit code; a wedged `gh` produces the timeout error within the bound.
     - `sq doctor` reports `gh` presence and hosts-file readability and makes no subprocess or
       network call; a missing `gh` is reported, not installed.
     - `sq pr show` on a real PR prints the record, refs, and range, and one such run is recorded.
     - No import from the adapter package into the review package's call graph; the review
       package imports only the record type.
   - **Dependencies:** [100] (CLI command registration), 905 (doctor contract).
   - **Interfaces:** Provides the adapter protocol, the GitHub implementation, the PR record, and
     the process-runner seam consumed by 382, 384, and 385.
   - **Risk:** Medium — `gh`'s JSON shapes and the fetchable-ref conventions are observed, not
     guaranteed, and enterprise host configurations vary.
   - **Relative Effort:** 4/5

---

## Feature Slices

2. [x] **(382) Review a PR** — `sq review pr <target>` on top of 381: the adapter-resolved range and
   PR record handed to the existing code review; the scratch worktree for tool-enabled reviews
   with its full lifecycle (created under squadron's data directory, named by PR key plus run id,
   registered with git, lock file carrying pid and process start time, orphan sweep on every
   invocation, submodules initialized, removed on success, failure, and timeout, unremovable
   worktree reported by path); the two-root rule, with every convention input (rules directory,
   project instructions file) loaded from the operator's checkout and only reviewed code from the
   worktree, both roots recorded; PR metadata (title, body, linked issues, unresolved discussions)
   rendered by the code prompt builder as one labeled fenced block whose outer fence is longer
   than any inner fence run and whose label is neutralized inside the content, truncated by the
   file-injection size discipline, as one optional input on the existing code template that the
   pipeline action tolerates and ignores; the no-tools path reviewing from the fetched ref alone;
   and full parity with the existing review flags (`--model`, `--profile`, `--no-tools`, `--rules`,
   `--rules-dir`, `--no-rules`, `--files`, `-v`, `--output`, `--json`). Until 383 lands, the result
   is displayed and the existing not-persistable warning names the reason.
   - **Value:** User value — the initiative's headline capability. A PR is reviewed with one
     command, against the range the host shows, by a reviewer reading the PR's own files.
   - **Success Criteria:**
     - `sq review pr` on a PR whose base has moved produces the same changed-file set the host's
       PR view shows; `sq review code --diff` behavior is unchanged by the slice.
     - With tools enabled, findings cite paths that exist in the PR head; the operator's checkout
       is byte-identical before and after, including after a forced failure mid-review.
     - Two concurrent tool-enabled reviews of the same PR both complete; a worktree orphaned by a
       killed process is pruned by the next invocation and does not block it.
     - A PR that edits the rules directory or the project instructions file is reviewed against
       the checkout's versions, and the artifact's recorded roots show it.
     - A PR body containing a triple-backtick fence and a copy of the block label does not escape
       the data block; a test asserts the rendered prompt keeps the block intact.
     - A repository with submodules yields a worktree in which submodule paths exist; an
       unfetchable submodule fails the review naming it.
     - Every existing review flag behaves on `sq review pr` as on `sq review code`; running without
       383 prints the not-persistable warning with the reason.
   - **Dependencies:** 381; [100] (code review builder, `run_review_with_profile`); 916 (merge-base
     `--diff` semantics, jail-root handling) and 904 (diff-membership location check) as they exist
     on `main`.
   - **Interfaces:** Consumes the adapter protocol and PR record. Provides the PR review path that
     383 persists and 384 posts. Adds one optional input to the code template.
   - **Risk:** Medium — worktree lifecycle under concurrency and abnormal exit, and submodule
     handling in enterprise repositories.
   - **Relative Effort:** 4/5

3. [x] **(383) PR-Keyed Review Persistence** — The structural save-target contract on the persistence
   side (filename stem, target-specific frontmatter fields, reviews directory) that a slice target
   and a PR target both satisfy, with the arch review migrated off its minimal-`SliceInfo`
   fabrication and the pipeline action's step-keyed save migrated onto the same contract, so one
   shape replaces three; the PR review's frontmatter (`docType: review`, `reviewType`, `aiModel`,
   `sourceDocument` as the PR URL, a `pr` field carrying the record, reviewed sha taken from the
   record, no slice fields) verified against `cf validate frontmatter` and the schema-drift test,
   with any required context-forge schema change landed first as a named dependency; the
   non-numeric PR filename prefix, with `{index}-review.*` consumers (resolution, metrology
   capture) shown never to match and `*-review.*` consumers taught to read the target kind from
   the prefix; the `review.external_reviews_dir` config key with its default under squadron's
   per-user data directory keyed by host, owner, and repository, the new `--reviews-dir` override,
   and the chosen location and its source printed; the rules-source provenance field as one
   additive optional frontmatter key; and the naming-conventions guide updated with the PR form.
   The conversion from PR record to save target lives in the CLI layer.
   - **Value:** User value — PR reviews are kept, archived, and digested like every other review,
     in repositories squadron did or did not plan. Developer value — persistence stops fabricating
     slice records for non-slice reviews.
   - **Success Criteria:**
     - A PR review in a planned repository saves under `project-documents/user/reviews/` with the
       PR-keyed name, passes `cf validate frontmatter` and the commit gate, and its `reviewedSha`
       equals the PR record's head sha, not the operator's HEAD.
     - In a repository with no `project-documents/`, the review saves under the configured external
       directory, the location and its source are printed, and nothing is written inside the
       repository.
     - `sq review resolve <n>` and metrology capture for slice `n` never pick up a PR review of
       PR `n`; `*-review.*` discovery classifies PR reviews by target kind.
     - Arch reviews and pipeline step-keyed reviews save exactly as before, byte-for-byte on their
       existing fixtures, through the new contract.
     - Archiving, digest, and 917's integrity checks run on a PR review artifact unchanged.
     - The rules-source field reads `project`, `user`, or `template` and matches the directory the
       loader actually used; existing artifacts without the field still parse.
   - **Dependencies:** 382; 916 and 917 merged to `main` and present on `squadron-pr`; context-forge
     schema change if `cf validate frontmatter` rejects the PR shape.
   - **Interfaces:** Provides the save-target contract consumed by 384 and 385, and the PR review
     artifact 384 posts. Changes `persistence.py` shape for all three existing callers.
   - **Risk:** Medium — the `cf` schema is not squadron's to change, and three callers migrate at
     once.
   - **Relative Effort:** 3/5

4. [x] **(384) Post Findings to the PR** — The opt-in `--post` on `sq review pr`: the saved review
   rendered as one summary comment carrying verdict, findings, model, reviewed head sha, a
   generated-by-squadron statement, and a hidden marker with the PR key; idempotency per
   authenticated login (update the marked comment authored by the current login, report marked
   comments from other operators, never edit them; after a concurrent double-post by one operator,
   update the earliest and report the rest); identity refusal (no login from the adapter, no
   post, with the reason); `--dry-run` printing the exact comment; and the staleness statement
   when the PR head has moved since the reviewed sha.
   - **Value:** User value — the review reaches the people reading the PR, attributed to the
     operator who asked for it, without a copy-paste step.
   - **Success Criteria:**
     - `--post` is off by default; without it no host write occurs, verified by the fake runner
       recording zero write calls.
     - Two consecutive posts by the same login leave one squadron comment, updated; a post by a
       second login leaves two, one per login, and reports the other.
     - With the adapter unable to identify the operator, the command exits non-zero, names the
       reason, and makes no write.
     - Posting against a PR whose head sha differs from the artifact's `reviewedSha` includes the
       staleness line naming both shas.
     - `--dry-run` output equals the body actually posted on the next real run.
     - One recorded live post on a real PR.
   - **Dependencies:** 383 (posts the saved artifact), 381 (comment operations).
   - **Interfaces:** Consumes the adapter's comment operations and the persisted PR review. Adds
     `--post` and `--dry-run` to `sq review pr` only.
   - **Risk:** Low — the operations are small and the fake runner covers the branches.
   - **Relative Effort:** 2/5

5. [x] **(385) Create a PR with a Good Message** — Designed: `385-slice.create-a-pr-with-a-good-message.md`. `sq pr create`: base selection in the parent's
   order (`--base`, then the configured integration branch when the adapter confirms it exists on
   the host, else the host default branch, with the chosen base and its source printed and no
   fall-through to `main`); the pushed-branch precondition (head on the host and matching the
   local branch; since 2026-12-22 `sq pr create` pushes a missing or behind head itself, never
   `main`, the base or the integration branch, and never by force); input gathering (commits in the
   base-to-head range, the slice design and tasks when the branch name matches
   `{index}-slice.{name}` and `cf` resolves it, and the latest review whose reviewed sha lies in
   that range, else none); deterministic assembly of the exact parts (commit list, linked slice,
   review provenance, reviewed sha); one-shot prose composition with the review model and profile
   flags (385 design resolved the `sdk`-through-one-shot question: `summary_oneshot` does not
   refuse `sdk` — its caller `pipeline/actions/summary.py` gates on SDK-session reuse, a pipeline
   concern the CLI does not have — so the composer performs the one-shot sequence directly, as
   `run_review_with_profile` already does, and the correction owed is to `summary_oneshot`'s
   docstring, not its routing); squadron-written section headings (what changed, why,
   how it was verified, known gaps, review provenance) with the model filling prose, sections
   without an input carrying an explicit no-input line, and a presence-and-filled check before
   creation; `--dry-run` printing title and body; and creation through the adapter.
   - **Value:** User value — a PR description built from what squadron already knows, readable by
     humans and parseable by AI reviewers including `sq review pr` itself.
   - **Success Criteria:**
     - On a slice branch in a planned repository, the body cites the slice design, lists checked
       tasks under "how it was verified" and unchecked under "known gaps", and names the review
       artifact and reviewed sha under "review provenance".
     - On a non-slice branch in an unplanned repository, the body has all five sections, three of
       them carrying the explicit no-input line, and creation succeeds.
     - A branch reviewed only by a merged ancestor's review yields the no-input provenance line,
       not that review.
     - With `git.integration_branch` set to a branch absent from the host, creation fails naming
       the branch and does not target the default branch.
     - An unpushed or behind branch is pushed before the PR is created (changed 2026-12-22; originally it failed and printed the push command). A head that has diverged from the host, or is `main` or the base, is refused before any host write.
     - A model response missing a section fails the check and creates nothing.
     - `--dry-run` title and body equal what the next real run creates; one recorded live creation.
   - **Dependencies:** 381 (base, branch-exists, open-PR operations); 383 for the review input
     (without it the provenance section carries the no-input line, which is the supported
     degraded path).
   - **Interfaces:** Consumes the adapter, `cf` slice resolution, and the one-shot summary path.
     Adds `create` to the `sq pr` group.
   - **Risk:** Medium — model composition quality and the `sdk` profile through the one-shot path
     are unverified until tried.
   - **Relative Effort:** 3/5

6. [x] **(387) Inline Review Threads on the PR** — Designed: `387-slice.inline-review-threads-on-the-pr.md`. Posting a PR review's findings as line-anchored,
   resolvable review threads beside the one summary comment of 384 (`--post --inline`): each
   finding whose location lies on a line the PR added, or within the changed-lines margin of one
   (placed on the nearest added line, with the cited location in the body; 387 D3), becomes one
   thread in a single comment-type review; with `--inline` the summary also carries a hidden
   line naming the reviewed sha, which is what 388 reads (387 D12), and 384's summary comment, still posted or updated in place, lists every finding so
   none is dropped (387 D1: the summary is not moved into the review object);
   every thread carries a hidden squadron marker with the PR key, the reviewed head sha and a
   stable finding id, so another tool can tell squadron's threads from a person's without relying
   on the login that posted them (the operator may review their own PR); idempotency per login at
   the thread level (a second post at the same head sha adds no duplicate thread, a post at a new
   head sha adds threads only for findings not already open, and a resolved thread is never
   reopened or edited); the adapter protocol gaining the operations this needs (post a review with
   line comments, list the marked threads) with the GitHub implementation over `gh`; `--dry-run`
   printing the exact threads and summary; and the marker format written down as a contract,
   since tools outside squadron read it. Only `concern` and `fail` findings get threads; notes
   stay in the summary (387 D3). `--from FILE` posts a review saved earlier with `--json`, and
   `--drop` leaves named findings out of everything posted, so a judge can sit between the review
   and the post (387 D14). With `--inline` the summary also carries a hidden list of the concerns
   that got no thread, for tools that answer reviews (387 D15).
   - **Value:** User value — findings sit on the lines they are about and can be answered and
     resolved one by one, by a person or by an agent that responds to reviews. This is what lets
     `sq review pr` stand in for a host's own automatic review.
   - **Success Criteria:**
     - A finding located in the diff appears as a thread on that file and line; a finding located
       outside the diff, or with no location, appears in the summary body, and the counts of both
       are printed.
     - Posting twice at one head sha leaves the same threads; posting after a push adds no thread
       for a finding that is still open and reopens nothing that was resolved.
     - Every thread's marker parses back to the PR key, sha and finding id; a test reads the marker
       from the exact body that is posted.
     - With the operator as PR author, the post succeeds as a comment-type review.
     - Without the inline option, `--post` behaves exactly as 384 left it.
     - `--dry-run` output equals what the next real run posts; one recorded live post on a real PR.
   - **Dependencies:** 384 (posting and the marker it introduced), 381 (adapter), 904
     (diff-membership location check), 954 (changed-line ranges).
   - **Interfaces:** Extends the adapter protocol with review-thread operations. Provides the
     thread marker format consumed by tools that answer reviews, and by 388.
   - **Risk:** Medium — the host's rules for which lines accept a comment, and locations from the
     reviewer that are slightly off the diff.
   - **Relative Effort:** 3/5

7. [ ] **(388) Watch and Review Open PRs** — Designed:
   `388-slice.watch-and-review-open-prs.md`. `sq pr watch`: a polling loop that lists the open PRs of
   the current repository, reviews each one whose head sha has no squadron review yet, and posts
   the result through 387; `--once` for a single pass; filters for which PRs to take (author,
   label, drafts skipped by default); one review at a time; a PR whose review failed is reported
   and retried only when its head moves, or once more with `--retry-failed`; never merges, pushes or approves. With it, a documented
   example workflow file that runs one review on the host's pull-request event, for repositories
   that prefer an event trigger to polling, naming the credential it needs.
   **Pull requests from strangers.** Decided by the Project Manager on 20261227: a stranger's pull
   request must never lead to automated changes in a repository unless someone very intentionally
   set that up. The watcher's only effect is a posted review; it starts nothing that changes code,
   and 391 is never started by it. Since 0.26.9 a reviewer reads only the checkout and loads no
   configuration from it. Two risks are left for the design: text in a pull request can persuade
   the reviewer or the judge to return PASS, so the posted review of someone else's pull request
   must not read as approval to merge; and anyone who can open pull requests can spend the
   operator's money, so an unattended run needs a bound. The example workflow must not give a
   pull request from a fork a way to read its credential or run its own code with it.
   The design decided: each review is a background review (484) of `sq review pr --post --inline
   --judge`, always sorted (388 D1); a rolling day has two limits, one for all reviews and a lower one
   for authors outside the project (D5); a PASS on someone else's pull request is posted as "no blocking
   findings" with a line that it is not an approval, by every `--post` (D6); a fork's pull request
   is reviewed without any submodule (D7); two provider failures in a row stop the watcher (D4); and the example workflow runs only for branches of the
   repository itself and posts with the operator's own token, so forks are left to the watcher (D8).
   - **Value:** User value — every PR in a repository gets a review without anyone asking for one,
     including PRs from outside contributors and small fixes that today get none.
   - **Success Criteria:**
     - A pass over a repository with three open PRs, one already reviewed at its head, reviews
       exactly the other two.
     - A push to a reviewed PR causes one new review on the next pass and no other.
     - A review that fails is reported with its PR and error, and the pass continues with the next.
     - `SIGINT` and `SIGTERM` stop the loop, let a running review finish by itself and leave no
       scratch worktree behind.
     - The example workflow runs as written on a real repository; one recorded live pass.
   - **Dependencies:** 387; 382 (review a PR); 389 (the judge pass) and 390 (the sorting), which must
     exist before this posts unattended; 383, 384; 482 and 484 (background reviews).
   - **Interfaces:** Adds `watch` to the `sq pr` group. Consumes 387's markers to know what is
     already reviewed.
   - **Risk:** Medium — unattended model spend, and host rate limits when polling.
   - **Relative Effort:** 3/5

8. [x] **(389) Judge PR Findings Before Posting** — Designed: `389-slice.judge-pr-findings-before-posting.md`. Built before 388. A judge pass squadron runs itself
   between a PR review and its post: a second model call reads each `concern` and `fail` finding
   against the changed-file list and the code at the reviewed sha (the shipped `comb` template,
   unchanged, which is not shown the diff; 389 D2), and returns keep or drop with a reason for
   each. Dropped findings are left out of everything posted, through the same path as 387's
   `--drop` (387 D14), so an operator no longer has to judge the saved file by hand. A finding the
   judge does not mention is kept. The saved review is never rewritten; the judge's verdicts,
   reasons, model and cost are saved beside it, so what was dropped and why can be read later.
   Opt-in on `sq review pr --post`, and it also works on a saved review with `--from`. The judge
   model is configured, not hard-coded. The design decided: the option is `--judge` and the model
   is the config key `review.pr_judge_model` (389 D1, D9); all findings are judged in one call
   (389 D3); and a judge that fails posts nothing and exits 1 (389 D6).
   - **Value:** User value — a reviewer told to find problems reports many that are not real, and
     each one posted costs the author an answer. This is what makes it reasonable for 388 to post
     with nobody looking first.
   - **Success Criteria:**
     - With the judge on, a finding it drops appears in no thread, not in the summary and not in the
       hidden list of unthreaded concerns; the summary gives the kept and total counts.
     - Every dropped finding can be read afterwards with the judge's reason, and the saved review
       still holds all of them.
     - A judge that fails, times out or returns an unreadable answer is reported and never drops a
       finding silently.
     - Without the option, `--post`, `--inline`, `--from` and `--drop` behave exactly as 387 left
       them.
     - `--dry-run` prints the verdicts and what would be posted, and writes nothing to the host.
     - Recall and precision with and without the judge are measured on the 50-PR code review
       benchmark, and the result decides whether 388 turns the judge on by default.
   - **Dependencies:** 387 (the saved review, `--from` and `--drop`), 382.
   - **Interfaces:** Provides the judge pass 388 runs before it posts. Consumes 387's saved-review
     and post steps.
   - **Risk:** Medium — a judge that drops real findings is worse than none, and those losses are
     not visible on the PR.
   - **Relative Effort:** 3/5

9. [x] **(390) Sort PR Findings Into Block, Fix, Skip and Drop** — Designed:
   `390-slice.sort-pr-findings-into-block-fix-skip-and-drop.md`. Built before 388. Replaces the
   keep-or-drop answer of 389's judge. That judge is told never to weigh likelihood or effect, so
   every true finding is posted alike and a wrong drop is lost. The new pass is shown the diff and
   answers two questions for each `concern` and `fail` finding: is it worth fixing, and should it
   hold up the pull request. **Block:** fix before merge; only these set the verdict that is
   posted. **Fix:** worth fixing, gets a thread marked as not blocking. **Skip:** true but not worth
   anyone's time, one line in the summary and no thread. **Drop:** wrong, not posted. Each answer
   has its reason, and Block and Fix name the trigger and the effect. It also runs without
   `--post`, so an agent can be given the sorted findings of a review nobody posted. The prompt
   starts from the measured `triage4.yaml` and is its own template, since recipes share `comb`.
   Decided by the Project Manager on 20261226: `--judge` keeps its name and does this sort in place
   of keep or drop, with no second mode. The sorter's model has one built-in default, defined
   where the default code reviewer is: Sonnet 5.6 at the effort the trial ran with (alias
   `sonnet`). `--judge-model` overrides it for one run and takes a model alias, not a recipe. The
   config key `review.pr_judge_model` is removed. Fixing the findings is not in scope.
   The design decided: any Block makes the posted verdict FAIL, and without one it is PASS, except
   that an incomplete review is never PASS and squadron's own coverage finding still gives CONCERNS
   (390 D5).
   - **Value:** User value — the author, or an agent, works on what matters and is not sent after
     trivia, and nothing true is hidden.
   - **Success Criteria:**
     - Of the sorted findings only Block sets the posted verdict; the saved review is unchanged, and
       every answer with its reason is saved beside it.
     - A Fix thread says it does not block. Skipped findings can be read in the summary.
     - A finding the pass does not mention is treated as Fix, never as Skip or Drop.
     - Without the option, posting behaves as 387 left it.
     - The shipped pass is scored on the 123 pull requests and comes close to the trial's 236 of
       248 bugs in Block or Fix: at least 230 (390 D11), and no critical or high bug in Skip or Drop
       (`user/reference/review-recall-results/20261122-martian/RESULTS.md`, 20261224).
   - **Dependencies:** 389, 387. After 957 (maintenance plan), which changes the same review code.
   - **Interfaces:** Provides the sorting 388 runs before it posts.
   - **Risk:** Medium — it decides what blocks a pull request, and a bug sorted into Skip is easy to
     miss.
   - **Relative Effort:** 3/5

10. [ ] **(391) Fix PR Findings Automatically** *(added 20261227)* — A built-in pipeline that a person
   starts on one of their own pull requests. It reviews the PR, sorts the findings (390), has a
   model fix every Block and Fix finding on the PR's branch, runs the project's checks, commits,
   pushes the branch and reviews again. It ends when nothing is in Block or Fix, or after a set
   number of rounds, and then says what is left. It never merges, approves or closes a pull request.
   It is the pipeline form of what the fix process asks an agent to do by hand after
   `sq review pr`. It uses the revise loop `fix-reviewed` has and the check step of 204, so there
   is no second loop and no second way to run checks. For the design: whether it needs a pull
   request as pipeline input in general (Future Work 2) or only here, how the threads of fixed
   findings are answered, and whether a finding the model declines is reported or stops the run.
   **Who can cause a change.** Decided by the Project Manager on 20261227: a stranger's pull request
   must never lead to automated changes in a repository unless someone very intentionally set that
   up. So only a person's own command starts this; `sq pr watch` (388), its example workflow and
   text in a pull request cannot. It refuses a pull request whose author is not the signed-in
   operator or whose branch is in a fork, before any model reads it. No option or config key lifts
   the refusal in this slice.
   - **Value:** User value — the operator's own pull requests reach a clean review without someone
     carrying each finding from the review to an editor.
   - **Success Criteria:**
     - On an own PR with a known Block and a known Fix finding, both are fixed, the checks pass, the
       branch is pushed and the next review has neither.
     - A PR by another author, and one from a fork, are each refused with the reason, with no model
       call, commit or push.
     - 388 has no path that starts it; a test pins that.
     - Text in the PR that asks for a change no finding names causes none, in a recorded live run.
     - Failing checks are never pushed. The round limit ends the run with the open findings listed.
     - It never force-pushes, never pushes to the PR's base, and stops when the branch moved on the
       host during the run.
   - **Dependencies:** 390, 382, 387, 204 (pipeline intelligence plan: the check step). After 388.
   - **Interfaces:** Consumes 390's sorted findings and 387's thread markers. Adds the initiative's
     first push to a pull request that is already open.
   - **Risk:** High — a model changes and publishes code from text a review produced.
   - **Relative Effort:** 4/5

---

## Integration Work

11. [x] **(386) Slash-Command Parity, Documentation, and Live Evidence** — Designed: `386-slice.slash-command-parity-documentation-and-live-evidence.md`. `/sq:review pr` and
   `/sq:pr` transports producing the same artifacts as the CLI; README and quickstart coverage for
   review, post, and create, including the unplanned-repository path and the `--reviews-dir`
   and `review.external_reviews_dir` surface; `sq doctor` output documented; and a recorded
   end-to-end run on a real PR of this initiative's own branch (review, post, and a PR created by
   `sq pr create`), kept as evidence in the initiative's DEVLOG entry.
   - **Value:** User value — the capabilities are discoverable and the transports agree. Evidence
     that the whole path works on a real host, not only against the fake runner.
   - **Success Criteria:**
     - `/sq:review pr <target>` and `sq review pr <target>` produce identical artifacts for the
       same PR and model.
     - Documentation examples run as written.
     - The recorded live run shows one squadron comment on the PR and a PR body with all five
       sections.
   - **Dependencies:** 382, 384, 385.
   - **Interfaces:** None new.
   - **Risk:** Low.
   - **Relative Effort:** 2/5

---

## Implementation Order

381 → 382 → 383 → 384 → 385 → 386, with 385 buildable any time after 381.

381 is first because it owns the only external contract (`gh` and the host's fetchable refs) and
every other slice consumes it; `sq pr show` proves it without a model in the loop.

382 follows because it is the headline capability and needs nothing from persistence to be useful;
its not-persistable warning is the stated bridge until 383.

383 waits for 916 and 917 to reach `main`, since it changes the persistence seams those slices are
changing, and possibly for a context-forge schema change. Nothing in 382 blocks on it.

384 follows 383 because it posts a saved artifact and the artifact's reviewed sha is what the
staleness statement compares against.

385 depends only on 381 and is placed after 384 for coherence, not sequence. It can be pulled
forward if PR creation is wanted before posting; without 383 its provenance section carries the
no-input line, which is a supported outcome.

386 is last because it documents and advertises what exists, and its live run needs all three
capabilities.

387 and 388 were added on 20261221, after 386 shipped. 387 comes first because 388 posts through
it and reads its markers to know which PRs are already reviewed.

389 was added on 20261222 and is built before 388, despite its index: 388 posts with nobody
looking first, so the judge has to exist by then. The order is 387 → 389 → 388.

390 was added on 20261224 and is built before 388 too: 388 should post sorted findings from its
first day. The order is 387 → 389 → 390 → 388.

391 was added on 20261227 and comes after 388. Neither needs the other to work; 388 comes first
because it only writes comments.

---

## Future Work

1. [ ] **(1) Direct GitHub API Implementation** — The second adapter implementation, for CI and
   hosted runs without `gh`, authenticated by a token from the environment. Designed for by the
   protocol; scheduled when a CI consumer exists.
2. [ ] **(2) Pipeline PR Input** — A pipeline `review` step accepting a PR target, once the CLI has
   proven the shape. The code template's optional PR input already tolerates it.
4. [ ] **(4) Other Hosts** — GitLab or Gitea implementations of the adapter protocol.
5. [ ] **(5) Cross-Repository Targets** — Reviewing a PR in a repository that is not the current
   one, which needs a clone-or-fetch strategy the parent explicitly excludes.

---

## Notes

- Every slice adds beside existing paths. `sq review code`, slice-keyed persistence, and the
  pipeline action must pass their existing tests unchanged after each slice; 383 is the one slice
  that changes their internals and does so behind the same interfaces.
- Host writes in this initiative are exactly three: a comment (384), a PR (385), and a
  comment-type review holding line threads (387, only with `--inline`). `sq pr create` pushes the
  PR's own branch when the host lacks it, and 391 will push fixes to it. No slice merges, approves,
  or edits another operator's comment.
- The fake process runner from 381 is the test seam for every later slice's host interaction;
  live runs are evidence, not the test suite.
- 383's context-forge dependency is discovered by running `cf validate frontmatter` on a sample PR
  review artifact early in its design, not at implementation time.
