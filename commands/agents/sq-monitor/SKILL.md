---
name: sq-monitor
description: Watches a running pipeline until it stops, then fixes the review findings that matter. Drops the other findings with a reason and saves a session summary. Use when the user says a pipeline is running and asks to monitor it, wait for it, or evaluate and respond to its findings.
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

Keep the entries whose `working_directory` is the current repository's root (`git rev-parse --show-toplevel`). Among them, a run whose `liveness` is `live` is being driven by a live process.

- Exactly one live run: use its `run_id`.
- No live run, and exactly one run whose `status` is `paused`: use its `run_id`. Step 2's wait returns at once with exit 3, and Step 3 clears the pause.
- No live run and no paused run: say there is no run to monitor in this repository, show the full listing's run ids with their `status`, and stop.
- More than one live run, or no live run and more than one paused run: list each with `run_id`, `pipeline`, `params`, and `active_step`, ask which one to monitor, and stop.

A run whose `liveness` is `stale`, `orphaned` or `unowned` is not picked up here: it may be left over from an earlier session. When its run id is given, monitor it like any other run: Step 2 waits on a stale or unowned run, which may still finish, for two waits at most, and Step 3 resumes an orphaned one.

Tell the user in one line which run you are monitoring: its run id, pipeline, and `params.slice` when present.

## Step 2: Wait for it

Run:
```bash
sq runs wait <run-id> --json --timeout 3000
```

Exit 4 (`timed_out`) means the run has not finished. Read `liveness` and `updated_at` in the JSON:

- `live`: a process is driving the run. Run the same wait again, without reporting anything.
- `stale` or `unowned`: nothing proves a process is driving it. Run the same wait once more. If that wait also exits 4 with the same `updated_at`, the run has not moved in two waits and nothing will finish it: report the run id, its `liveness` and `updated_at`, and the resume command (`sq run --resume <run-id>`), then go to Step 7. Do not resume it yourself: a process that is only slow may still hold the run. If `updated_at` changed, the run is moving: keep waiting.

Every other exit code goes to Step 3. A pipeline step can run for hours; each wait ends within 50 minutes, under the session's one-hour prompt-cache lifetime, so the next wait reads the cached conversation instead of writing it all again.

If your shell limits how long a command may run, start the wait in the background and wait for it to finish. Do not poll the run or read run-state files between waits.

## Step 3: Act on how it ended

The exit code says how the run ended. The JSON on stdout carries `checkpoint` (paused runs), `failure` (failed runs), `reviews`, and `updated_at`.

**Resuming.** Wherever this step says to run `sq run --resume ...` and go back to Step 2: the resume is the pipeline itself and runs until the run ends or pauses again, so start it in the background. Then run Step 2's wait with `--after <updated_at>`, giving the `updated_at` from the JSON that reported the pause or failure you are clearing:

```bash
sq runs wait <run-id> --json --timeout 3000 --after <updated_at>
```

Without `--after`, a wait that starts before the resumed process has claimed the run returns the old pause again. Keep the same `--after` value on each repeat of that wait.

- **0, completed:** go to Step 4.
- **3, paused:** read `checkpoint`. Take the first item that fits.
  - `has_pause_command` is true, whatever the `kind`: the user's own pause command (`pipeline.on_pause_command`) handles this pause, and two answers would collide. Do not answer it and do not resume. Run `sq runs wait <run-id> --json --timeout 300 --after <updated_at>`, giving the `updated_at` of this pause.
    - Any exit but 4: the run went on. Act on the new result as this step says.
    - Exit 4 and the JSON's `status` is `running`: the pause was cleared. Go back to Step 2, with the same `--after`.
    - Exit 4 and `status` is still `paused`: the command left the pause to the user, or did not start. Tell the user once: what the run waits for, what you recommend, and that you are still watching. Then repeat Step 2's wait with the same `--after` for as long as `status` is `paused`; Step 2's limit of two waits does not apply to that. If the user decides, clear the pause with their decision as the item for its `kind` says.
  - `kind` is `usage_limit`: a usage limit stopped the run. The resume is part of the run already started, so it is yours to make.
    - `resets_at` is set: wait until that time has passed, then run `sq run --resume <run-id>` and go back to Step 2. Wait with `sleep`, at most 3000 seconds per call (the bound Step 2 uses), and read the time with `date -u` between calls; `resets_at` is UTC. Do not resume before it: the limit rejects the run again.
    - `resets_at` is null (Codex gives no reset time): run `sq run --resume <run-id>` once and go back to Step 2. If the run pauses as `usage_limit` with a null `resets_at` again, the account is still out of credit, which is spending or access you do not have: report it with the resume command and go to Step 7.
  - `kind` is `awaits_human`: the implementing agent wrote one or more `BLOCKED:` lines in the slice's task file (the slice index is in the run's `params`). Do not trust the label: agents mark many things BLOCKED that do not need the Project Manager. Check each against the hold list below. If none is on it, make the fix you would recommend, replace the `BLOCKED:` line with one line saying what was decided and why, commit any code change to the slice branch, run `sq run --resume <run-id>` and go back to Step 2. If one is on the list, state the decision, your recommendation and which list item it hit, then go to Step 7 without resuming.
  - `kind` is `parent_conflict`: the design departs from a file it was written from in a way that changes scope or another slice's contract (the `question` names both). Check both documents against the source and decide which one is right.
    - The design should change to agree with the parent: the parent already asked for it, so nothing about scope or contract changes. Run `sq run --resume <run-id> --instructions "<ruling>"`, go back to Step 2, and say in the report what you ruled.
    - The parent should change to agree with the design, or you cannot tell which document is right: that is a scope or contract change, so it waits. State the conflict and your recommended ruling, give the resume command (`sq run --resume <run-id> --instructions "<ruling>"`), then go to Step 7.
  - `kind` is `not_converging`: the last revision did not reduce the findings, so another round is not worth paying for. Never resume this pause without `--decision accept`: a resume without it runs one more round. If `convergence.split_advised` is true, splitting the slice is a change of scope: report the two reviews' verdicts and counts (`convergence.compared_reviews`, earlier first), the document's size (`convergence.document.lines`) and the limit (`convergence.max_lines`, null when none is set), recommend the split, and go to Step 7 without resuming. Otherwise evaluate the latest review (`review_file`) as in Step 4 and respond as in Step 5. If no finding you acted on, and no change you made, is on the hold list, run `sq run --resume <run-id> --decision accept` and go back to Step 2. Otherwise report which list item it hit, then go to Step 7 without resuming.
  - `kind` is `agent_question`: the agent stopped before it finished: it wrote no artifact, or left task items unchecked. Read `reply`, its whole final text (`question` is the end of it). If it asks something, answer it yourself unless the answer is on the hold list: take the answer from the project's rules, the slice design or the task file, and where they are silent decide it and record the decision in the design or task file in one line. Run `sq run --resume <run-id> --instructions "<answer>"` and go back to Step 2. If it asks nothing, run `sq run --resume <run-id>` to send the agent back to the work, and go back to Step 2. If the answer is on the hold list, or the same step pauses as `agent_question` again after your resume, report the question, your recommended answer and the resume command, then go to Step 7.
  - `checks.status` is `failed` or `not_run`: the project's own checks hold the merge. Read `checks.error` and each failed entry of `checks.commands`. `not_run`, or a command that could not start, is a mistake in `checks.commands` or a missing tool: correct that. Otherwise fix the code on the slice branch. Never drop or weaken a command, or a test, to get past it. Commit the fix to the slice branch, run `sq run --resume <run-id>` and go back to Step 2. `--decision accept` does not cover checks. If the same check fails again after that, report its output and the resume command, then go to Step 7.
  - `review_file` is set (any other kind): a review held the run. Evaluate that review as in Step 4 and respond as in Step 5. If no finding you acted on, and no change you made, is on the hold list, run `sq run --resume <run-id>` and go back to Step 2. Otherwise report which list item it hit, then go to Step 7 without resuming. If the same step pauses again after your resume and its review has no finding left for you to act on, do not resume again: report it with the resume command and go to Step 7.
  - `kind` is `interactive_checkpoint` and `review_file` is null: the pipeline has a checkpoint that pauses with no review to judge. A resume from this session has no terminal to answer it and pauses at it again, so do not resume: report `step`, `reason` and the resume command (`sq run --resume <run-id>`), then go to Step 7.
  - Any other pause: run `sq run --resume <run-id>` once and go back to Step 2. If the same step pauses the same way again, report `kind`, `step` and `reason`, then go to Step 7.
- **1, failed:** read `failure` (`kind`, `step`, `message`, `agent_text`) and get the actual error before deciding anything about the cause; never guess one. A `kind` of `cost_cap` is spending beyond what is authorized: report it and go to Step 7. If you have established the cause, and it needs no fix (a provider error that has passed) or a local, reversible command that is not on the hold list fixes it, make the fix, run `sq run --resume <run-id>` and go back to Step 2. If the same step fails again after that resume, or you cannot establish the cause, report the error and go to Step 7.
- **8, orphaned:** the run's process is gone and nothing will finish it. Run `sq run --resume <run-id>` once and go back to Step 2. If the wait exits 8 again, report the line `sq runs wait` printed on stderr and go to Step 7.
- **5, 6 or 7 (no such run, unreadable state, unknown status):** the run's state is not known, so do not resume it. Report the line `sq runs wait` printed on stderr and stop.
- **Any other exit code:** report the line `sq runs wait` printed on stderr and stop.

**Hold list.** Only these wait for the Project Manager (the guide's five `BLOCKED` reasons):
- spending money beyond what is already authorized
- credentials or access you do not have
- a deploy, a release, or a merge or push to `main` that nobody has authorized
- an action that cannot be undone
- a change of scope, or of another slice's or repo's contract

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

If a finding is too large to fix now, or it matches an open issue, file a GitHub issue or comment on the existing one, and say which. Do not push the target or `main`.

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
