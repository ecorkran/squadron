---
name: sq-monitor
description: Watches a running squadron pipeline until it stops, evaluates its reviews, fixes the findings that are valid and important, drops the rest with a reason, and saves a session summary. Use when the user says a pipeline is running and asks to monitor it, wait for it, or evaluate and respond to its findings.
---

# sq monitor

Monitor a running pipeline until it stops, evaluate its reviews, act on the findings that are both valid and important, then save a session summary.

## Input parsing

Everything the user typed after `$sq-monitor` is this skill's argument text. It is an optional run id; nothing else is accepted.

**Usage:**
```
$sq-monitor [run-id]  — watch a pipeline run, then evaluate and respond to its reviews
```

---

## Step 1: Pick the run

If a run id was given, use it and go to Step 2.

Otherwise run:
```bash
sq runs list --json
```

Keep the entries whose `liveness` is `live` and whose `working_directory` is the current repository's root (`git rev-parse --show-toplevel`). A run that only says `running` (`stale`, `orphaned` or `unowned`) is not being driven by a live process, and a paused run is waiting on someone; neither is picked up here. Pass a run id to monitor one of those explicitly.

- Exactly one: use its `run_id`.
- None: say there is no running run in this repository, show the full listing's run ids with their `status`, and stop.
- More than one: list each with `run_id`, `pipeline`, `params`, and `active_step`, ask which one to monitor, and stop.

Tell the user in one line which run you are monitoring: its run id, pipeline, and `params.slice` when present.

## Step 2: Wait for it

Run:
```bash
sq runs wait <run-id> --json --timeout 3000
```

Exit 4 (`timed_out`) means the run is still going: run the same wait again, without reporting anything. Every other exit code goes to Step 3. A pipeline step can run for hours; each wait ends within 50 minutes, under the session's one-hour prompt-cache lifetime, so the next wait reads the cached conversation instead of writing it all again.

If your shell limits how long a command may run, start the wait in the background and wait for it to finish. Do not poll the run or read run-state files between waits.

## Step 3: Act on how it ended

The exit code says how the run ended. The JSON on stdout carries `checkpoint` (paused runs), `failure` (failed runs), and `reviews`.

- **0, completed:** go to Step 4.
- **3, paused:** read `checkpoint`.
  - `resets_at` is set: a usage limit stopped the run. Report the reset time in local time and the resume command (`sq run --resume <run-id>`), then go to Step 7.
  - `kind` is `awaits_human`: the implementing agent wrote one or more `BLOCKED:` lines in the slice's task file (the slice index is in the run's `params`). Do not trust the label: agents mark many things BLOCKED that do not need the Project Manager. Check each against the hold list below. If none is on it, make the fix you would recommend, replace the `BLOCKED:` line with one line saying what was decided and why, commit any code change to the slice branch, run `sq run --resume <run-id>` and go back to Step 2. If one is on the list, state the decision, your recommendation and which list item it hit, then go to Step 7 without resuming.
  - `kind` is `parent_conflict`: the design contradicts a file it was written from (the `question` names both). Check both documents against the source and decide which one is right.
    - The design should change to agree with the parent: the parent already asked for it, so nothing about scope or contract changes. Run `sq run --resume <run-id> --instructions "<ruling>"`, go back to Step 2, and say in the report what you ruled.
    - The parent should change to agree with the design, or you cannot tell which document is right: that is a scope or contract change, so it waits. State the conflict and your recommended ruling, give the resume command (`sq run --resume <run-id> --instructions "<ruling>"`), then go to Step 7.
  - `kind` is `not_converging`: the last revision did not reduce the findings, so another round is not worth running unasked. Do not resume the run and do not edit the document. Report the two reviews' verdicts and counts (`convergence.compared_reviews`, earlier first), the document's size (`convergence.document.lines`) and the limit (`convergence.max_lines`, null when none is set). If `convergence.split_advised` is true, recommend splitting the slice. Otherwise evaluate the latest review (`review_file`) as in Step 4, say which findings are valid and important, and give both commands, `sq run --resume <run-id>` and `sq run --resume <run-id> --decision accept`. Go to Step 7.
  - `review_file` is set (any other kind): a review held the run. Evaluate that review as in Step 4 and respond as in Step 5. If no finding you acted on, and no change you made, is on the hold list, run `sq run --resume <run-id>` and go back to Step 2. Otherwise report which list item it hit, then go to Step 7 without resuming.
- **1, failed:** read `failure`. Get the actual error before saying anything about the cause; never guess one. Report it and go to Step 7.
- **Any other exit code:** report the line `sq runs wait` printed on stderr and stop.

**Hold list.** Only these wait for the Project Manager (the guide's five `BLOCKED` reasons, plus one):
- spending money beyond what is already authorized
- credentials or access you do not have
- a deploy, a release, or a merge or push to `main` that nobody has authorized
- an action that cannot be undone
- a change of scope, or of another slice's or repo's contract
- anything else that reaches outside this machine (a remote, a registry, another service)

Anything else, including a correction to the slice's own design that its own tests or text call for, is yours to fix: do it, record it in the design or task file in one line, and say so in the report.

## Step 4: Evaluate the reviews

From `reviews`, take the last round of each step (the entry with the highest `round` for that `step`, or the only entry when `round` is null). Read each review file named in `path` (or every file in `paths` for a multi-part review).

For each finding, decide:
- **Valid:** it is true of the current code or document. Check it against the source; do not take the reviewer's word for it.
- **Important:** a real bug, wrong behavior, lost or corrupted data, a security hole, a broken contract with another component, or something a user will hit.

A finding that is not both valid and important is dropped. Give each dropped finding one line saying why.

A pipeline keeps an outcome record for a review with CONCERN or FAIL findings. For each review file, run:
```bash
sq review outcome show <review-file> --json
```

Match the newest record's findings to the review's by title and location. NOTE and PASS findings are not in the record and get no outcome. The command exits 1 when the file has no record; go on without one.

## Step 5: Respond to valid and important findings

Read the target first: `cf config get git.integration_branch`, or `main` when it is empty. Never infer it from the current branch.

The review's `template` decides what kind of work the response is:
- **Code reviews:** follow the project's fix rule. Write a test that fails for the reason the finding gives, make the change, and run the project's format, lint, typecheck and touched-area tests. If the run merged its slice branch, commit to the target as `fix: {summary}`. If it did not, commit to the slice branch.
- **Document reviews (design, tasks, architecture, slice plan):** edit the document, then commit to the target as `docs: {summary}`.

If a finding is too large to fix now, or it matches an open issue, file a GitHub issue or comment on the existing one, and say which. Never push.

Then record what you did, for each finding in the record whose `outcome` is `unanswered` or `unknown`, or whose `source` is `after_run`. A reviser's answer is left as it is.
```bash
sq review outcome set <review-file> <number> <outcome> --reason "<one line>"
```

| Your decision | Outcome |
|---|---|
| Fixed it here | `fixed` |
| Dropped: not valid | `wrong` |
| Dropped: valid, but what the design or requirement calls for | `intended` |
| Dropped: valid but not important | `not-worth-fixing` |
| Filed or commented on an issue, no change made | `not-worth-fixing`, with the issue number in the reason |

## Step 6: Save a summary

Only after a completed run. A paused or failed run skips this step: it is not finished, and a summary of it spends tokens for nothing.

Run `$sq-summary`.

## Step 7: Report

Keep it short:
- How the run ended.
- Each pause you cleared and resumed: what was decided and why.
- Each finding acted on, with its commit or issue.
- Each dropped finding, one line each.
- What needs the Project Manager, if anything.
