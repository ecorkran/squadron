---
docType: devlog
project: squadron
dateCreated: 20260218
dateUpdated: 20261225
---

# Development Log

A lightweight, append-only record of development activity. Newest entries first.

Older entries: project-documents/user/archive/devlog/ (one file per quarter).

## 20261225

### Slice 484: Background Reviews and Review Tools — Task Breakdown Complete

- **Document:** `project-documents/user/tasks/484-tasks.background-reviews-and-review-tools.md`, 28 tasks and 29 commit points. No code written.
- **Found (tried live):** `gh` answers a pull request number that does not exist with a GraphQL `NOT_FOUND`, which the adapter raises as a rejected request with status 404. Mapping errors by type alone would have called it `host_failed`; it is `target_not_found`.
- **Found:** git checks an explicit range such as `nosuch..HEAD` only in the check for an empty range. The error's `case` tells an unknown ref from an empty range.
- **Found:** the model checks see a missing key of a recipe's verifier or of the judge before the credential check does. It gets its own error, so it is `missing_credential` in every case.
- **Decided:** the worker sends the review's target and directory to the launcher. The start code for the log and the receipt moves to `start.py`, shared by runs and reviews.
- **Decided:** when a review has two failures, an unsaved file counts first, then what ended the review, then a missing verdict. A review that did not reach its end is never `completed`.
- **Decided:** an `--output` that cannot work is refused before a background start. In the foreground it fails after the model has answered.
- **Tried:** a stand-in for `ssh` lets `git fetch` read a local repository behind a GitHub address, so the pull request tests need no network. The design is updated for all of these points.
- **Pending:** slices 480 to 483 and #74 have to be built first. All five slices of initiative 480 now have tasks.

### Slice 483: MCP Server for Pipelines — Task Breakdown Complete

- **Document:** `project-documents/user/tasks/483-tasks.mcp-server-for-pipelines.md`, 24 tasks and 21 commit points. No code written.
- **Found:** matching a review's findings to its outcome record by id alone gives wrong outcomes. A later review can overwrite the file while the old record still names it; in this machine's records 36 findings share an id with a different finding. The title must match too.
- **Found:** an update of an outcome record could put back a record that a new review had just replaced. Saving and deleting take the same lock as the update.
- **Tried on `mcp` 2.3.0:** calls are answered while another waits, and the server exits at once when its client leaves. A client pinned to 2026-07-28 never asks for `instructions`; one in `auto` mode gets them.
- **Decided:** a run's record and its directory are read by two functions, since a background resume refuses prompt-only and live runs in between.
- **Decided:** `list_runs` reports `git_failed` when git cannot be run. Each tool is committed together with its sentence in the capability file.
- **Decided:** the server points `sys.stdout` at stderr until its process ends. The design is updated for all of these points.
- **Pending:** #74 (`mcp` 2.x) and slices 480 to 482 have to be built first.

### Slice 482: Background Runs — Task Breakdown Complete

- **Document:** `project-documents/user/tasks/482-tasks.background-runs.md`, 21 tasks and 17 commit points. No code written.
- **Found:** the classification has no provider profile for a review recipe or a `fan_out` list, and a review can run with another profile than its alias has. The credential check as designed would have missed the reviewer it is meant for. Each classified step gets a new field with every profile it will run with.
- **Found:** `sq run --from` with a step the pipeline does not have fails only after the run is recorded. A background start refuses it first; a plain run is unchanged.
- **Decided:** the error of a new run's pipeline that does not load is reported where it is raised, because an `OSError` seen further out could come from anywhere.
- **Decided:** a pause without any resume options (a document over its size limit) is not a pause that needs a terminal.
- **Found in review:** a `cf` call has no time limit, so a worker whose launcher was killed could stay behind. The worker now watches its launcher from the start and ends itself and its children.
- **Decided:** a log that a killed launcher leaves without a record is removed by a later new run.
- **Decided:** a failed background resume leaves its log, which goes when the run is pruned. A failed new start leaves none.
- **Decided:** no option starts a worker until every check on the worker's side exists, so each commit works. The design is updated for all of these points.
- **Pending:** slices 480 and 481 have to be built first. The time to open a Claude session before a start counts as made is measured in the last task.

### Slice 481: Run Outcomes for Outside Callers — Task Breakdown Complete

- **Document:** `project-documents/user/tasks/481-tasks.run-outcomes-for-outside-callers.md`, 19 tasks and 17 commit points. No code written.
- **Found:** `load_pipeline()` looks for a file of the pipeline's name in the current directory before it searches by name. Loading a run's pipeline from the run's own directory needs the part after that check, so it becomes `load_named_pipeline()`.
- **Found:** the pipeline schema refuses an unquoted date or number as a parameter default. The design's rule for printing one as text is gone.
- **Decided:** `run_outcome()` takes a required `runs_dir`, where the batch report behind `retry_flagged` lies.
- **Decided:** an orphaned run whose pipeline does not load counts in the summary line of `sq runs list`, as a failed one does. One existing listing test pins the opposite and changes.
- **Decided:** a run whose recorded directory is gone gets no resume options, because `sq run --resume` refuses it. Its pipeline is still looked up from the shell's directory, so a default prune keeps its finished runs.
- **Decided:** the end of `sq run` loads the run's pipeline as `sq runs wait` does. A plain `sq run` can resume a run of another checkout, whose pipeline differs.
- **Decided:** the option lines at the end of a run are never wrapped, so a command can be copied from piped output. The design is updated for all of these points.
- **Pending:** nothing blocks implementation.

## 20261224

### Slice 480: Agent Overview — Task Breakdown Complete

- **Document:** `project-documents/user/tasks/480-tasks.agent-overview.md`, 13 tasks and 12 commit points. No code written.
- **Decided:** the test that compares the texts with the capability file grows with them (commands, Codex skills, page, README), so every commit passes. The design had it failing until all the texts were done.
- **Decided:** the 100-character limit covers the "use when" sentences too, and the README keeps one line on skill packs. The design is updated for these points.
- **Found:** Click accepts `sq bogus` and `sq onboard bogus` when it only parses, so the check of the page's example commands has to refuse words left over at a group.
- **Pending:** nothing blocks implementation.

### Slice 484: Background Reviews and Review Tools — Design Complete

- **Document:** `project-documents/user/slices/484-slice.background-reviews-and-review-tools.md`; `cf validate design` passes. No `pending-pm` decision. No code written.
- **Decided:** `sq review <type> --background` uses 482's launcher and worker. Each background review has a record and a log in `~/.config/squadron/background-reviews/`, apart from the runs, because every reader of the runs directory takes a JSON file there for a run.
- **Decided:** `sq runs list` and `prune` cover runs only unless `--kind` says otherwise. Amoeba requires a pipeline name in every listing entry and would reject the whole list over one review.
- **Decided:** a second background review of the same target is refused while the first runs (`review_running`). Both would write the same file.
- **Decided:** a review with no name to save under (`--diff main` without a slice) saves nothing in the foreground. In the background it goes to `~/.config/squadron/reviews/unnamed/`, or its findings would be lost.
- **Decided:** a review with a FAIL verdict is `completed`; `UNKNOWN`, an unsaved file or a failed post is `failed`. `--max` and `--from` stay in the foreground.
- **Decided:** one MCP tool, `start_review`, for all five types. Posting needs `"post": true`.
- **Tried:** a decorator around a Typer command keeps its options, usage errors and exit codes. A pull request resolves and fetches in 1.9 seconds here, but a fetch may take 300, so a pull request review counts as started before its fetch.
- **Plan entry updated** for these points. Initiative 480 now has a design for every slice.
- **Still uncommitted from earlier sessions:** changes to `480-arch.agent-facing-interface.md`, `480-slice.agent-overview.md` and `482-slice.background-runs.md`, left as they were.
- **Pending:** 482 and 483 have to be built first. Nothing blocks the task breakdown.

### Slice 483: MCP Server for Pipelines — Design Complete

- **Document:** `project-documents/user/slices/483-slice.mcp-server-for-pipelines.md`; `cf validate design` passes. No `pending-pm` decision. No code written.
- **Decided:** eight tools on the SDK's low-level server: `list_pipelines`, `start_pipeline`, `resume_run`, `list_runs`, `check_run`, `read_review`, `record_finding_outcome`, `report_usage`. `list_runs` and `check_run` keep their names when 484 adds reviews.
- **Decided:** `sq` gains `sq review show [--json]` and `sq review outcome set --json`, because it has no JSON for a saved review. Code the tools share with `sq` moves out of `cli/`.
- **Decided:** the capability file gets one sentence per tool. The capability's own sentence would have opened seven descriptions with the same words. 480's design now says so.
- **Decided:** a check waits at most 30 seconds and a start 45, inside the 60 that Codex allows. Lists return the newest 20 entries by default and count the rest.
- **Found (prototype on `mcp` 2.4.1):** clients on 2026-07-28 and 2025-11-25 both get `instructions`, and Claude Code 2.1.357 uses the tools. A stray Python `print()` reaches the client when the server exits, although the SDK redirects the file descriptor, so the server redirects `sys.stdout` too.
- **Found:** Claude Code cuts `instructions` at 4,096 characters (2,048 before 2.1.296). The draft has about 1,400.
- **Not confirmed:** Cursor's setup page redirected to another domain, so its documented configuration is checked when `docs/MCP.md` is written.
- **Plan entry updated.** #217 is already closed as parked; the slice delivers it.
- **Still uncommitted from earlier sessions:** the paragraphs of `480-arch.agent-facing-interface.md` on how long work lasts, two resumes at once, and descriptions.
- **Pending:** #74 (`mcp` 2.x) has to land before implementation. Nothing blocks the task breakdown.

### Slice 482: Background Runs — Design Complete

- **Document:** `project-documents/user/slices/482-slice.background-runs.md`; `cf validate design` passes. No `pending-pm` decision. No code written.
- **Decided:** `sq run --background`, for a new run and a resume. The worker runs the same command line and makes the checks; the launcher only starts it, waits and prints one JSON document. A run is recorded only after the launcher says go, so a caller that gives up leaves nothing behind. Bound: 20 seconds.
- **Decided:** a paused run of the same work is refused only within the same project; `--new` starts another run anyway. `--item` and `--flagged` stay in the foreground, because a run reads as finished between two items.
- **Decided:** credentials of the steps still to run are checked before a background start. The run lock file records its holder's process id, so a refusal can name the run.
- **Found:** a small pipeline records its start in 1.3 seconds. The start exchange was prototyped on macOS, including a launcher killed before the start.
- **Plan entry updated** for these points.
- **Still uncommitted from slice 480:** the paragraph of `480-arch.agent-facing-interface.md` noted under 481.
- **Pending:** nothing blocks the task breakdown.

### Slice 481: Run Outcomes for Outside Callers — Design Complete

- **Document:** `project-documents/user/slices/481-slice.run-outcomes-for-outside-callers.md`; `cf validate design` passes. No `pending-pm` decision. No code written.
- **Decided:** `resume_options` at the top level of the outcome document and of each `sq runs list --json` entry: every documented way to continue the run, with its command. An empty list means do not resume; `null` means nothing to continue or not known. The end-of-run text is built from the same list.
- **Decided:** `checkpoint.has_pause_command` means the command will start, so `--no-pause-hook` and item resumes record `false`. `sq runs list --project DIR` compares checkout roots. The default scope stays all projects (#343 is separate).
- **Found:** a run of a project's own pipeline, checked from another directory, reports `max_rounds: null` and `<pipeline unavailable>`, because the pipeline is looked up from the caller's directory. Reproduced on 0.26.2; the slice fixes it (D8).
- **Found:** an `awaits_human` pause has only the word `checkpoint` as its JSON `reason`; the blocker text is printed in the terminal alone. New key `checkpoint.message`.
- **Plan entry updated** for these points. Amoeba ignores unknown keys, so the additions do not break it.
- **Uncommitted from slice 480:** one paragraph of `480-arch.agent-facing-interface.md` ("One source for descriptions"), changed before this session and left as it was.
- **Pending:** nothing blocks the task breakdown.

### Slice 480: Agent Overview — Design Complete

- **Document:** `project-documents/user/slices/480-slice.agent-overview.md`; `cf validate design` passes. No `pending-pm` decision. No code written.
- **Decided:** eleven capabilities in `src/squadron/data/capabilities.toml`, each with a "what it does" and a "use when" sentence and its commands. That file alone holds the mapping, so command files carry only the sentence; the architecture and plan entry now say so. The two analysis pack skills are exempt.
- **Decided:** `sq overview` prints `docs/AGENT-OVERVIEW.md` unchanged. One helper finds bundled files and replaces two copies of that lookup.
- **Found:** Claude Code shows a command's first line, cut at 100 characters, as its description. `/sq:benchmark`, `/sq:replay` and `/sq:stats` all show "Run the following command and display the results:" today. Capability sentences are limited to 100 characters.
- **Fresh-agent check:** six tasks, one of them not for squadron, on haiku through `claude -p` with no tools and no other instructions. The isolated call was tried and works.
- **Pending:** nothing blocks the task breakdown.

### Initiative 480 (Agent-Facing Interface): architecture written

- **Phase 2 done:** `480-arch.agent-facing-interface.md`. Reviewed three times with `sq review arch` (claude-fable-5-2, CONCERNS each time, no FAIL). The findings after the last one were answered in the document and not reviewed again.
- **Main decision:** `sq run` and `sq review` gain a background form, and the MCP server calls it. Work then outlives the window that started it, from a shell too.
- **Left out of the server:** setup, login, config, benchmarks, replays, metrology.
- **Phase 3 done:** `480-slices.agent-facing-interface.md`, five slices: 480 agent overview, 481 run outcomes for outside callers, 482 background runs, 483 MCP server for pipelines, 484 background reviews. #74 (`mcp` 2.x) is a separate fix before 483.
- **Next:** Phase 4, starting with 480.


**p6: devlog-4**
- branch-0:branch-0: PASS
- implement-1:cf-op-0: PASS
- implement-1:cf-op-1: PASS
- implement-1:cf-op-2: PASS
- implement-1:cf-op-3: PASS
- implement-1:dispatch-4: PASS
- implement-1:review-5: PASS (verdict: CONCERNS)
- implement-1:checkpoint-6: PASS
- implement-1:commit-7: PASS
- close-out:dispatch-0: PASS
- revise-code:dispatch-0: PASS
- revise-code:review-1: PASS (verdict: PASS)
- revise-code:commit-2: PASS

### Slice 957: Claude Code's Built-In Review as a Code Reviewer — Implementation Complete

- **Delivered:** a recipe reviewer option `command: code-review` that runs Claude Code's `/code-review` through the SDK on the review's diff, and the shipped recipe `claude-code-review` (`sonnet-high`). It works in `sq review code`, `sq review pr` and any pipeline's code review step when named. No default changed. New code is in `review/command_review/`, `review/agent_call.py`, `review/cited_paths.py` and `providers/sdk/command_answer.py`.
- **Commits:** 723ad87e request, schema, SDK options; 3885920f recorded streams; 9945e6de answer from the subagent; c703d774 shared call lifecycle and cited-path check; 7741d467 the command review; 71175832 recipe option and refusals; 655bf9d2 the recipe; 42b62c1b pipelines and later rounds; e3009de4 live checks and docs.
- **Tests:** 13519 passed, 9 skipped; ruff and pyright clean.
- **Live checks** (Claude Code 2.1.357, claude-sonnet-5-6 high, on slice 955): `sq review code` gave CONCERNS, 11 findings, 228 s, $1.19; the `review` pipeline gave CONCERNS, 7 findings, 218 s, $1.18. With no login: UNKNOWN, exit 1. The live limits test passes: a network command, a write and a read outside the checkout were each refused.
- **Deviations:** the walkthrough's no-login step sets the login variables to nothing, because `sq` loads `.env` and gives back a removed one. `run_command_review` checks the range against the template's full exclusion list itself (D5), since a pipeline does not.
- **Found:** three settings-policy tests had failed since 655bf9d2, because a shared test helper did not fake that check; fixed. All three live reviews raised #417, which was already filed.
- **On an Agent SDK bump:** `test_command_stream_version.py` fails until the streams are recorded again and walkthrough steps 1 to 5 are repeated.
- **Pending:** code review and merge (Phase 7).

### Slice 957: changes no default

- **Decided (PM):** Claude Code's built-in review ships as the recipe `claude-code-review`, chosen by name on the command line or in a pipeline. Squadron's reviewer stays the default. Whether config should be able to set a default is left for later.
- **Dropped with it:** the measurement on the 123 pull requests, the `P6` run of slice 946 and the default switch. In their place, one live pipeline run. 17 tasks in place of 20; design, tasks and plan entry 50 updated. No code written.

### Release 0.26.2

- **Contents:** slice 389 (`sq review pr --post --judge`, merged at 70aed072); #427 (`sq pr create` on non-slice branches); one default reviewer for code and pull request reviews, Sonnet 5.6 at high effort, with the `default_model_code` config key removed; Opus 5.6 as the pipelines' code writer; the fix step treats the plan as binding; benchmark grading fixes.

## 20261223

### Slice 957: Claude Code's Built-In Review as a Code Reviewer — Task Breakdown Complete

- **Document:** `project-documents/user/tasks/957-tasks.claude-code-s-built-in-review-as-a-code-reviewer.md`, 20 tasks in one file. Tasks 1-9 build the command review, 10-14 the recipe, 15-16 the live checks and docs, 17-18 the measurement and the `P6` run, 19-20 the defaults and validation.
- **Checked with a two-command SDK session** (claude-sonnet-5-6, Claude Code 2.1.357): `model_usage` is a running total per connection, `num_turns` is 0 for a command, and `StructuredOutput` arrives as an ordinary tool call. The design's D3 says how each is handled.
- **Found:** the local branch of slice 946 still exists, so the planned `P6` run would have entered it and skipped the implementation. It is renamed for the run and put back; the design has the commands and the cleanup.
- **Found:** a failed recipe review still writes its JSON (verdict UNKNOWN), so the trial's `review.py` would have counted it as a review. A task fixes that before the measurement.
- **Decided, with the design updated to match:** an alias with `tool_use = false` and `--rules-dir` are refused too; a step's `allowed_tools` does not reach the command and logs a WARNING; backticks in added text become single quotes.
- **Pending:** nothing blocks implementation. No code was written. The new default will make a slice benchmark recorded with `haiku-line-pass` refuse new replays.

### Slice 957: Claude Code's Built-In Review as a Code Reviewer — Design Complete

- **Document:** `project-documents/user/slices/957-slice.claude-code-s-built-in-review-as-a-code-reviewer.md`; `cf validate design` passes. No `pending-pm` decision. Plan entry 50 now also names `sq review code` as getting the new default.
- **Checked by running `/code-review` through the SDK** (2.1.357, bundled): the answer arrives in the message stream from a subagent; severity, category and "was the diff read" work as schema fields; `--max-findings all` lifts the 10-finding limit; text after the range reaches the reviewer and a system prompt does not; a `--fix` anywhere in that text is obeyed, so flags in added text are broken up; `dontAsk` with Bash not pre-approved refused writes, `git add` and `git fetch`.
- **Decided:** the command is a recipe reviewer option (`command: code-review`), shipped as the recipe `claude-code-review` on `sonnet-high`. `important` and `pre_existing` become CONCERN, `nit` becomes NOTE, so this reviewer alone never gives FAIL. Project rules beyond CLAUDE.md are not sent. Config files are reviewed, `.md` files and the docs root are not. No shipped two-reviewer recipe.
- **Default changes last**, and only if two runs on the 123 pull requests hold the trial's 254 bugs within the resampled range and slice 946 runs through `P6` with it.
- **Found:** the trial README says every summary began with its severity; 315 of 637 did not. The correction is in the slice's docs work.
- **Pending:** nothing blocks the task breakdown. No code was written.

**p6: devlog-4**
- branch-0:branch-0: PASS
- implement-1:cf-op-0: PASS
- implement-1:cf-op-1: PASS
- implement-1:cf-op-2: PASS
- implement-1:cf-op-3: PASS
- implement-1:dispatch-4: PASS
- implement-1:review-5: PASS (verdict: CONCERNS)
- implement-1:checkpoint-6: PASS
- implement-1:commit-7: PASS
- close-out:dispatch-0: PASS
- revise-code:dispatch-0: PASS
- revise-code:review-1: PASS (verdict: CONCERNS)
- revise-code:commit-2: PASS
- revise-code:dispatch-3: PASS
- revise-code:review-4: PASS (verdict: CONCERNS)
- revise-code:commit-5: PASS

### Slice 389: Judge PR Findings Before Posting — Complete

- **Delivered:** `sq review pr --post --judge`, on a new review or `--from`, and the config key `review.pr_judge_model` (no default). Docs, CHANGELOG `[Unreleased]`. On `389-slice.judge-pr-findings-before-posting`, not merged.
- **Commits:** `7ac867e3` test helpers; `c0823b48` saved review records completeness; `7d25297d` config key and shared pieces; `bb7ef484` judge call; `38dd7d1f` option checks; `61b64534` run and record; `4310d545` `--judge` on both paths; `7a0f161c`, `406feaec`, `89093c28` benchmark; `50a69c01` result and docs; then the live-run and closing commits.
- **Benchmark:** `sol-r` (`openai/gpt-6.2-sol`) over two `haiku-line-pass` runs on 50 PRs raised precision 33.3%→37.9% and 33.7%→37.6% and lowered recall 61.9%→53.2% and 63.3%→56.8%; 26 of 121 dropped findings matched a golden comment; $8.97. No default for 388 is stated.
- **Live run:** draft PR #426 (closed, branch deleted). Posted https://github.com/ecorkran/squadron/pull/426#issuecomment-8001471311 and https://github.com/ecorkran/squadron/pull/426#pullrequestreview-6483587835: 6 judged, 0 dropped, 6 threads; the one-command run judged 4, dropped 0. One false finding added to a copy of the saved review was dropped (`_Posted 7 of 8 findings._`).
- **Deviations:** `new_review_retry` takes `dry_run`, so a preview is not retried as a real post (LLD D6 updated); `e16.py` matches dropped findings to golden comments by nearest title, not exact title, because the harness rewords about half.
- **Tests:** format, lint and pyright clean; 13,303 passed, 8 skipped. Two timing tests in `tests/benchmark/test_testbed_relay.py` (untouched here) failed once on a loaded machine and passed on rerun.
- **Seen:** every comb-template call, the judge included, logs a parser WARNING that the output has no `## Summary` verdict. It predates this slice.

### Slice 389: Judge PR Findings Before Posting — task breakdown complete

- **Document:** `project-documents/user/tasks/389-tasks.judge-pr-findings-before-posting.md`, 20 tasks in one file. Tasks 1-8 are shared pieces and the judge call, 9-13 the CLI, 14-17 the benchmark measurement, 18-20 docs, validation and the live run.
- **Decided, with the design updated to match:** with `--judge` the review is saved just before the judge call through the run-once save step, and nothing moves without the flag; a review with nothing to judge makes no worktree, call or record and prints one line; an incomplete review never shows PASS even when nothing was judged; `_refuse` moves to a shared module; the Codex skill twin gets the same text as `commands/sq/review.md`.
- **Checked:** all 100 stored benchmark reviews and the 50 sandboxes are on this machine (527 findings to judge). The stored `sq-lpnew*-t` scores include findings outside the change, so the unjudged entries are scored again. `sol-r` is now GPT-6.2 Sol; the earlier sol-r numbers are 6.1.
- **Pending:** nothing blocks implementation. No code was written.

### Release 0.26.1

- **Contents:** the reviewed marker is written after the threads and records the verdict, and marked comments match in any letter case (#425); `opus-high` writes slice designs by default; GLM price refresh; replay and stats count a first-review acceptance correctly.

## 20261222

### Slice 389: Judge PR Findings Before Posting — design complete

- **Document:** `project-documents/user/slices/389-slice.judge-pr-findings-before-posting.md`; `cf validate design` passes. No `pending-pm` decision.
- **Decided:** the option is `--judge` on `sq review pr --post` (new review or `--from`); the judge is the shipped `comb` template and call, unchanged, in one call over the `concern` and `fail` findings, reading a scratch worktree at the reviewed commit; the model is the config key `review.pr_judge_model`, with no default; a judge that fails posts nothing and exits 1; verdicts, model and cost go to a `-judge.` record file beside the review (`pr-<n>-judge.code.md.json`), which does not gate the post; conventions and config come from the operator's checkout, never the PR worktree; the judge is measured on the 50-PR benchmark with `sol-r` before the slice merges.
- **Also edited:** the slice plan entry (the judge reads the changed-file list, not the diff) and the architecture's Anticipated Slices list.
- **Next:** Phase 5, task breakdown for 389. The order stays 387 → 389 → 388.

### Release 0.26.0

- **Contents:** slice 387 (inline review threads on the PR), Opus and Sonnet aliases on 5.6 with 5.5 kept as `opus5` and `sonnet5`, `claude-agent-sdk` 0.2.204 minimum, benchmark reports that match and print model and effort.


**p6: devlog-4**
- branch-0:branch-0: PASS
- implement-1:cf-op-0: PASS
- implement-1:cf-op-1: PASS
- implement-1:cf-op-2: PASS
- implement-1:cf-op-3: PASS
- implement-1:dispatch-4: PASS
- implement-1:review-5: PASS (verdict: CONCERNS)
- implement-1:checkpoint-6: PASS
- implement-1:commit-7: PASS
- close-out:dispatch-0: PASS
- revise-code:dispatch-0: PASS
- revise-code:review-1: PASS (verdict: CONCERNS)
- revise-code:commit-2: PASS
- revise-code:dispatch-3: PASS
- revise-code:review-4: PASS (verdict: CONCERNS)
- revise-code:commit-5: PASS

### Release 0.25.20

- **Contents:** the 2026-12-22 gate audit (standing fixes 990, audit group). Pauses narrowed to the guide's five `BLOCKED` reasons in the `BLOCKED:` classifier, the step notice, the merge gate and the reviewer rule; review templates raise a hand-off to the Project Manager as a finding; `/sq:monitor` and `/sq:run` clear pauses themselves; a parent conflict pauses only when it repeats after a revise round; `sq pr create` pushes the head branch; `sq runs wait --after` and `liveness`. Guide updated to v0.22.31 and rule files regenerated.

### Release 0.25.19

- **Contents:** Windows file locking for the run and worktree locks (#270) and npm `.cmd` shim resolution for `cf` and `npm` (#269); worktree creation errors wrapped (#363, #418); tech-debt fixes: provider import errors reported, audit git calls bounded, `gather_cf_params` no longer changes the process directory, shared `is_ancestor` helper (#312, #313); `/sq:onboard` documented as the one setup entry point. No slice. Planning docs for slice 387 (design, tasks) and the 388 plan entry ride along.

### Slice 387: Inline Review Threads on the PR — Complete

- **Commits** (branch `387-slice.inline-review-threads-on-the-pr`, 16 since `main`, `9adbdbdd`..`3ff5e869` plus the closing commit): post step moved to `review_pr_post`; `compute_changed_lines` drops deletion-only hunks; `pr_markers`, `pr_thread_placement`, `pr_threads`, `pr_unthreaded`; one postable shape for the summary; `list_marked_threads` and `post_review` over gh with captured fixtures; `--inline` and its `--dry-run` preview; squadron's own threads left out of the review prompt; saved JSON carries `pr`, `reviewed_sha`, finding descriptions; `saved_pr_review` with `--from`/`--drop`; `docs/PR-MARKERS.md`.
- **Validation:** `ruff format`, `ruff check`, `pyright` clean; full `pytest` 13183 passed, 8 skipped. `tests/codehost/test_import_boundaries.py` passes unedited; the five review-side modules import neither `codehost` nor `pr_comment`. 384's post tests keep their assertions (helpers moved to `pr_post_support.py`).
- **Live run** on scratch draft PR `ecorkran/squadron#420` (now closed, branch deleted, never merged), head `063e5f0c`:
  - Dry run: 4 threads planned, nothing new on the PR. Post: summary `#issuecomment-7979779702`, review `#pullrequestreview-6473374789`, `Threads: 5 posted, 0 already on the pull request, 0 in the summary only`; two threads on line 83, one each on 81, 46 and 43.
  - Second post: same summary URL, no review created, `Threads: 0 posted, 5 already on the pull request, 1 in the summary only (1 note)`.
  - No finding was outside the diff, so the hidden list was empty; the summary carried only the reviewed marker. Plain `--post` rewrote the summary without it and created no review. `--inline` alone exited 1 with `--inline requires --post`.
  - `--json` then `--from … --inline --drop F002,F003`: dry run and post carry the same summary (`Posted 3 of 5 findings.`), exit 0, `Threads: 0 posted, 2 already on the pull request, 1 in the summary only`; the saved file's checksum was unchanged.
  - Deviations from the draft walkthrough, now fixed in the design: `--json` prints the JSON on stdout (the path is on stderr); `--drop` takes the `F00n` ids; review commands exit with the verdict code (2 for FAIL) even after a successful post; step 8 ran on the same PR. The live review run also logs `dedupe review … produced no usable '## Summary' verdict` on stderr; pre-existing, not from this slice.
- **Not run live:** the post-after-push step (needs a push); Task 13's CLI test and Task 5's unit test cover it.
- **Decisions:** `--from` exits 0 after a successful post; `--inline` writes the summary first, then one review post, and a failed review post leaves the summary and exits 1; a plain `--post` clears the reviewed marker and hidden list (D12, `docs/PR-MARKERS.md`).
- **Pending:** Phase 7 merge. 388 builds on `list_marked_threads`, `parse_thread_marker` and the reviewed marker.

### Slice 387: Inline Review Threads on the PR — Task Breakdown Complete

- Tasks written in two files (601 lines in one would have been 151 over the target): `387-tasks.inline-review-threads-on-the-pr-1.md` (Tasks 1-12: post-step move, added-lines diff, `pr_threads.py`, postable shape, adapter operations and fixtures) and `-2.md` (Tasks 13-20: `--inline`, prompt filter, saved JSON, `--from`/`--drop`, docs, validation, live run). `cf validate frontmatter` passes. Not committed by this step.
- Checked against the code: `fetched.head_sha` always equals `record.head_sha`, because head resolution reviews only the API head. D8's "differs" case cannot occur today, so the JSON's `reviewed_sha` (the target's) and the markers' sha agree.
- Adding an option to `sq review pr` breaks `tests/cli/test_command_surface.py` until `commands/sq/review.md` lists it, so each option task updates that file.
- Decided in the tasks: `--from` exits 0 after a successful post. A targeted JSON save carries the target's frontmatter fields and `reviewed_sha`. The `--from` flow is in `review_pr_from.py` so `review_pr.py` (541 lines) stops growing.
- Precondition: a scratch draft PR that the PM pushes, needed for the review-post fixture capture (Task 12) and the live run (Task 20). Walkthrough step 5 (post after a push) is covered by CLI tests, not run live.

## 20261221

### Slice 387: Inline Review Threads on the PR — Design Complete

- Design written: `project-documents/user/slices/387-slice.inline-review-threads-on-the-pr.md`; `cf validate design` passes. Not committed by this step.
- Eleven decisions, none pending. `sq review pr --post --inline` posts each finding that sits on a line the PR added as its own thread, in one comment-type review. 384's summary comment is still posted or updated, unchanged, and lists every finding.
- Differs from the plan entry: the summary is not moved into the review object (D1). Slice plan entry, its host-writes note, and the 380 architecture are edited to match.
- Thread marker: `<!-- squadron-finding: {key} sha={sha} id={id} -->`, documented in `docs/PR-MARKERS.md`. The id is a digest of path and summary, not the run's `F001` number.
- A finding gets no new thread when one of the operator's own squadron threads, open or resolved, has the same id or sits within 3 lines on the same path. Squadron never edits, resolves or replies to a thread.
- Two new adapter operations: `post_review_threads`, `list_marked_threads`. The post step moves to `cli/commands/review_pr_post.py`.
- After review (13 decisions): with `--inline` the summary ends with a hidden `<!-- squadron-reviewed: {key} sha={sha} -->` line, which is how 388 knows a head is reviewed; squadron's own threads are left out of the next review's prompt; the sha used is the fetched head's.

### Release 0.25.18

- **Contents:** `sq review` exits 1 on an UNKNOWN verdict (#360, `d460452b`). `compact.instructions` is read by `/sq:summary` and session rotation (#403, `461bf2ce`). `sq run --validate` checks model aliases and review templates inside `each` and `loop` bodies (#414, `58238bae`). A Codex step that fails on a used-up usage or spend limit pauses the run, reviews included (#370, `1c1d5e51`).

### Release 0.25.17

- **Contents:** account ids removed from every provider's error text, Codex and the Claude SDK included (`881161f0`). A plan pipeline that selects nothing says which plan it read and what it holds (`0531aded`). `sq onboard` registers a planned but unregistered project before handing off to `cf next` (`97c815ec`). Opt-in `ember-deepseek` code review recipe (`3d72d513`) with its benchmark results (`0fd9758b`).

## 20261217

### Release 0.25.16

- **Contents:** raw provider responses no longer reach error text or review files (`f8f9091c`), including when the error field is null (`2e60effe`). Model aliases and prices updated, `muse-ember`, `minimax4`, `glm54` and `gemini4-hydrogen` added, `grok-code` and `trinity` removed, Codex minimum raised to 0.178 (`b0d868f2`). Public-benchmark results for Muse Ember and DeepSeek Flash 1214 (`c098fd71`).

## 20261215

### Release 0.25.15

- **Contents:** slice 954 (later review rounds look only at what changed), including its post-review fixes to `round_scope` and the judge model check.


**p6: devlog-4**
- branch-0:branch-0: PASS
- implement-1:cf-op-0: PASS
- implement-1:cf-op-1: PASS
- implement-1:cf-op-2: PASS
- implement-1:cf-op-3: PASS
- implement-1:dispatch-4: PASS
- implement-1:review-5: PASS (verdict: FAIL)
- implement-1:checkpoint-6: PASS
- implement-1:commit-7: PASS
- close-out:dispatch-0: PASS
- revise-code:dispatch-0: PASS
- revise-code:review-1: PASS (verdict: CONCERNS)
- revise-code:commit-2: PASS
- revise-code:dispatch-3: PASS
- revise-code:review-4: PASS (verdict: CONCERNS)
- revise-code:commit-5: PASS

### Slice 954: Later Review Rounds Look Only at What Changed — Implementation Complete

- All 27 tasks done on branch `954-slice.later-review-rounds-look-only-at-what-changed` (commits `b52a5e88` to `c8018f67` plus the closing commit). Not merged or pushed; target is `main`.
- Built: changed-line ranges and the "Outside the change" table (findings away from the change no longer gate), `round_scope: changes` on the code loops of `P6`/`P56`/`P456`, `review_range_end` stamping, later rounds that send only the last revise's diff with the earlier findings (slice 305's screens and judge decide which stay open; carried ones tagged `carried-from:`), and a "Carried findings" table in `sq stats outcomes`.
- The walkthrough found a bug: the `judge.findings-addressed` template had the default `output: review`, so every judge call made an extra turn and logged a WARNING. It now sets `output: decisions`.
- D9 (the `code` template paragraph): public-set mean recall 63.7% old, 64.7% new; ten-case hits 16 old, 20 new. The paragraph ships. The harness judge was Claude Sonnet 5.5 through `judge_sdk_proxy.py` because OpenRouter credits ran out; ten-case labels were made by blinded Sonnet agents, not a person. Record: `review-recall-results/20261122-martian/RESULTS.md` and `ANSWERS.yaml` (`code_template_paragraph`).
- Verified: full suite, `ruff` and `pyright` clean. The walkthrough ran for real (steps 1-3 in a scratch clone, since removed); `carried-from:` showed in no live run because every earlier finding closed, and is covered by tests.
- Next: Phase 6 code review of the slice, then Phase 7 merge. Slice 956 (one whole-slice review after the loop) depends on 954 and 955.

### Slice 954: Later Review Rounds Look Only at What Changed — Tasks Complete

- Task breakdown written: `project-documents/user/tasks/954-tasks.later-review-rounds-look-only-at-what-changed.md`, 27 tasks in five parts, 14 commit markers (revised after the tasks review). Not committed by this step.
- Order: the cell-helper move, changed-line ranges, change 1 with `round_scope` and the three pipeline files (committed on its own), `review_range_end`, the pieces of the later round, the later round wired into both review paths, the carried outcomes table, docs, then the template paragraph, the walkthrough and the D9 recall measurement that decides whether the paragraph stays.
- Decisions made while checking the plan against the code: the writer emits no `location:` line, so `carried-from:` is the first line of the finding body; a reviewer's own `carried-from:` text is cleared before composing; a carried finding's round is `context.iteration - 1`, so no new metadata key is needed; section rendering goes in `review/rounds/sections.py` because `persistence.py` is over 1200 lines; `git_utils._changed_paths`, `_one_line` and `_match_key` become public for reuse.

## 20261214

### Slice 954: Later Review Rounds Look Only at What Changed — Design Complete

- Design written: `project-documents/user/slices/954-slice.later-review-rounds-look-only-at-what-changed.md`; `cf validate design` passes. Not committed by this step.
- Ten decisions, none pending. A finding outside the change's lines (from `git diff -U0` ranges, margin `review.changed_lines_margin`, default 3) moves to an "Outside the change" table and out of `findings`, for every code review with a diff, including `sq review code`.
- Later rounds are opt-in per review step with `round_scope: changes`, set on the code loops of P6, P56 and P456 only. The round's diff runs between two reviews' `review_range_end`. Earlier findings stay open unless slice 305's screens and judge close them; carried findings get a `carried-from:` line.
- `round_scope: changes` is refused beside a `findings-addressed` gate, outside a loop, and on templates with no diff. Document loops get none of this.
- The template paragraph (name every place; locate at the changed line) ships only if recall holds: public-set mean within 2.5 points over two runs each, ten-case hits not fewer over three runs each. Otherwise it is reverted and the rest ships.
- Slice 955's outcome record gains `carried`, and `sq stats outcomes` counts a carried finding once.

### Release 0.25.14

- **Contents:** slice 955 (Review Precision from What Happened to Each Finding), merged to main in `b9af25e6`: outcome records for pipeline review findings, `sq review outcome show|set`, `sq stats outcomes`.

**p6: devlog-4**
- branch-0:branch-0: PASS
- implement-1:cf-op-0: PASS
- implement-1:cf-op-1: PASS
- implement-1:cf-op-2: PASS
- implement-1:cf-op-3: PASS
- implement-1:dispatch-4: PASS
- implement-1:review-5: PASS (verdict: CONCERNS)
- implement-1:checkpoint-6: PASS
- implement-1:commit-7: PASS
- close-out:dispatch-0: PASS
- revise-code:dispatch-0: PASS
- revise-code:review-1: PASS (verdict: CONCERNS)
- revise-code:commit-2: PASS
- revise-code:dispatch-3: PASS
- revise-code:review-4: PASS (verdict: CONCERNS)
- revise-code:commit-5: PASS

### Slice 955: Review Precision from What Happened to Each Finding — Complete

- **Delivered:** pipeline reviews record an outcome for each CONCERN and FAIL finding (`fixed`, `wrong`, `intended`, `not-worth-fixing`, else `unknown` or `unanswered`), from the reviser's reply lines or `sq review outcome set`; `sq review outcome show|set`, `sq stats outcomes`, `/sq:monitor` instructions and docs. On branch `955-slice.review-precision-from-what-happened-to-each-finding`, not merged.
- **Commits:** `2c741b2f` vocabulary and parser, `380c2cd4` fixed check, `08657363` record and store, `36f4f8ac` recipe reviewers, `7860b55a` open records, `ffe10ae3` revise start point, `1d3e3dff` labelled findings and recording, `7462303b` real reply fixture, `852d0adf` CLI and monitor, `2e5b0f62` stats, `15d95817` docs, plus the close-out commit.
- **Checks:** ruff and pyright clean; 12566 tests passed, 8 skipped. Walkthrough run live: `fix-reviewed` (`run-20261215-fix-reviewed-1b06f558`) and `P4 954` in a throwaway clone (`run-20261215-p4-a8cfcbc5`, $9.85); nothing from the 954 run is in this repository.
- **Worth knowing when reading the report:** in document reviews, a finding located in source code and fixed by editing the document counts as "Fixed (cited file untouched)" (D4 as designed). The live design review had 7 of 24 `fixed` answers there, all of this kind.
- **Walkthrough step 5 changed:** `P4` cannot run inside the pipeline that holds this checkout's run lock, nor commit from a slice branch; the design now describes the clone procedure.

### Slice 955: Review Precision from What Happened to Each Finding — Task Breakdown Complete

- **Document:** `project-documents/user/tasks/955-tasks.review-precision-from-what-happened-to-each-finding.md`, 25 tasks in eight parts after two task reviews (FAIL then CONCERNS, resolved: stored review paths made relative, answers recorded by the executor after POST_ACTION checks, `fix_base` cleared after recording, saved review files ignored by the clean check, monitor skips reviser answers; a stale-record case deferred to #417). Not committed in this step; no implementation started.
- **Order:** vocabulary, parser and `fixed` check; the `review_outcomes` record and store; reviewer attribution; opening the record in the review action; the labelled prompt and recording in one commit, so no commit asks for answers and ignores them; a real-reply fixture; `sq review outcome` and the monitor; `sq stats outcomes`; docs and walkthrough.
- **Decided against the code:** the outcome instruction goes right after `REVISE_GUIDANCE` inside the findings block, so the "Revise ... in place" line still ends the prompt and the embed tests' `endswith` pins hold; only the two tests the design names change. `_findings_block` gains a `labelled` keyword so the fallback path is unchanged.
- **Design claim corrected:** the real-work table has no label function (the label is inline in `real_work._row_cells`); Task 21 extracts `recipe_label` to `recipes/recipe_record.py`.
- **Reuse:** the scratch run that captures the parser fixture (Task 17) also serves the walkthrough (Task 25).

### Slice 955: Review Precision from What Happened to Each Finding — Design Complete

- **Document:** `project-documents/user/slices/955-slice.review-precision-from-what-happened-to-each-finding.md`; `cf validate design` passes. Not committed in this step; no pending-pm decisions.
- **Key decisions:** outcomes are a new metrology record, `review_outcomes`, one per pipeline review that has a CONCERN or FAIL finding (not the review file, which the next round overwrites). The `feedback: review` prompt numbers its findings and asks for one `Finding <n>: <outcome> - <reason>` line each; the dispatch parses the reply. An outcome outside the four is `unknown`, a missing line `unanswered`. A `fixed` answer is checked against the files changed since the HEAD the dispatch started at. Design and task reviews and the loop's resolve step are included from the start.
- **After the run:** `sq review outcome show|set` records an outcome for a finding no reviser answered; `/sq:monitor` uses it. It cannot replace a reviser's answer.
- **Report:** `sq stats outcomes`, three tables (recipe, reviewer, category), each row keyed by review template too. Recipe findings gain reviewer attribution from the merge.
- **Plan edit:** entry 48 baseline (b) now says an unsupported `fixed` is reported as "cited file untouched", not "disputed", which 953 and 305 already use.

### Release 0.25.13

- **Contents:** slice 953 (a verifier decides which code findings gate: the `verifiers` recipe key and the opt-in `haiku-line-pass-verified` recipe, with its measured results); fix for review frontmatter that held `---` inside a value being refused by the commit gate.

**p6: devlog-4**
- branch-0:branch-0: PASS
- implement-1:cf-op-0: PASS
- implement-1:cf-op-1: PASS
- implement-1:cf-op-2: PASS
- implement-1:cf-op-3: PASS
- implement-1:dispatch-4: PASS
- implement-1:review-5: PASS (verdict: CONCERNS)
- implement-1:checkpoint-6: PASS
- implement-1:commit-7: PASS
- close-out:dispatch-0: PASS
- revise-code:dispatch-0: PASS
- revise-code:review-1: PASS (verdict: CONCERNS)
- revise-code:commit-2: PASS
- revise-code:dispatch-3: PASS
- revise-code:review-4: PASS (verdict: CONCERNS)
- revise-code:commit-5: PASS

### Slice 953: A Verifier Decides Which Code Findings Gate — Complete

- **Delivered:** recipe key `verifiers` and stage kind `verify`, the "Disputed" table, the shipped recipe `haiku-line-pass-verified` (`sol-r`, then `opus-high`), docs and CHANGELOG. No pipeline default changed. `ruff format --check`, `ruff check` and `pyright` clean; tests 5191 passed (`tests/pipeline`, `tests/cli`) and 7276 passed (the rest).
- **Commits** (branch `953-slice.a-verifier-decides-which-code-findings-gate`, not merged or pushed): `730c0cde` to `fd416ed0` implementation, `e21617dc` docs, `e6aaf77b` to `0090197f` measurement, `a16d35cf` and `242095ec` reason-trim fixes, `4f878e78` results, `210fa45a` close-out, then the closing commit.
- **Measured** (`review-recall-results/20261122-martian/RESULTS.md`, "Added 2026-12-14"): public set, without / with disputed: recall 59.0% / 61.2%, precision 37.3% / 32.7%; 45 of 169 sent findings disputed, 2 matching a golden comment (Medium and Low). Ten cases: recall 31.0% both, precision 93.7% / 68.2%; 49 of 147 disputed, 1 labelled real, no known bug. About twice as much leaves the gate as the stored votes predicted, with less of it real.
- **Caveats:** one public run, one judge model; the ten cases' labels are an agent's and were not checked by a person.
- **Surprise:** `parse_decisions` (slice 430) stripped a reason's leading backtick or hyphen, seen once reasons reached a review file. Fixed; the stored measurement reviews keep the clipped text. The walkthrough's own review found the gap in the first fix.
- **Walkthrough:** `sq run fix-reviewed` takes the issue as its target argument, not `--param issue=1`. The live run (`run-20261214-fix-reviewed-ab9d99da`) passed its first review, so no revise round ran; the reviser's input is covered by tests.
- **For the Project Manager:** whether `recommendations.code_review` in `ANSWERS.yaml` recommends or avoids the recipe (design D8).
- **Noticed, not in this slice:** the stored `sq-opus-t` entry (opus-high run 1, 57.6% / 26.1%) has OpenRouter 402 judge errors on 4 PRs, so that older number may be understated.

### Slice 953: A Verifier Decides Which Code Findings Gate — Task Breakdown Complete

- **Document:** `project-documents/user/tasks/953-tasks.a-verifier-decides-which-code-findings-gate.md`, 27 tasks in six parts. Not committed in this step; no implementation started.
- **Order:** pure rules, shared code moved, the readers of a verify stage (review file, real-work report), then the `verifiers` key with its planning, refusals and runner in one commit, the shipped recipe, docs, and last D8's measurement. No commit accepts `verifiers` and ignores it.
- **Design corrected against the code (D8 and walkthrough step 1):** a review with no slice number never saves a review file, so the measurement takes the Recipe section from what `-v` prints. The sandbox directories `20261122-martian/cases.json` names under `/private/tmp` exist but are empty, and `setup.py` skips any that exist; the working copy of the 50 sandboxes and the harness is under `~/.config/squadron/martian-20261122/`, with other base commit hashes, so `cases.json` is repointed.
- **Pinned before any change:** the `recipe_hash` and stage keys of `haiku-line-pass` with its `dedupe`, which the existing pins leave out.
- **Live pipeline check:** `fix-reviewed` in a scratch repository instead of the walkthrough's `P6 <slice>`, which needs another slice to implement.

## 20261213

### Slice 953: A Verifier Decides Which Code Findings Gate — Design Complete

- **Document:** `project-documents/user/slices/953-slice.a-verifier-decides-which-code-findings-gate.md`; `cf validate design` passes. Not committed in this step; no pending-pm decisions.
- **Key decisions:** new recipe key `verifiers` and stage kind `verify` (not a comb outcome), run per reviewer run after dedupe, sending the shipped `comb` template unchanged. Only gating CONCERN findings outside a dedupe group are sent; FAIL and agreed findings always gate. A finding is disputed only when every verifier answers DROP; verifiers run in order and each sees only what the earlier ones disputed. A verifier without tools, or whose profile's own key variable is unset, is refused before any call; a verifier call that fails leaves findings gating and the review complete. Disputed findings go to a "Disputed" table under "Not gating" with each verifier's reason; the JSON output and the category table are unchanged.
- **Shipped recipe:** `haiku-line-pass-verified` = `haiku-line-pass` plus `verifiers: [sol-r, opus-high]` (needs `OPENROUTER_API_KEY`). No pipeline default changes.
- **Evidence:** stored truth-only votes recounted (`20261122-martian/e10.py`, new) for haiku-xhigh's 172 CONCERN behavior findings: sol-r and opus-high together dispute 26, 3 of them real; sol-r alone 31 and 5.
- **Measurement (D8):** the recipe ships with the slice (opt-in). Before the merge it is run from the slice branch's build on the 50 public PRs (once) and the ten original cases (three runs each, agent-labelled by the runbook's rules); a dated section of `20261122-martian/RESULTS.md` and `ANSWERS.yaml` record the numbers. The recommendation is the Project Manager's.

### Release 0.25.12

- **Contents:** slice 952 (review loops stop when they are not converging: the `not_converging` pause on the P4, P45 and P456 design loops, and the `pipeline.document_max_lines` config key), with its fix to producer stats for a loop accepted by `--decision accept` after a pause.


**p6: devlog-4**
- branch-0:branch-0: PASS
- implement-1:cf-op-0: PASS
- implement-1:cf-op-1: PASS
- implement-1:cf-op-2: PASS
- implement-1:cf-op-3: PASS
- implement-1:dispatch-4: PASS
- implement-1:review-5: PASS (verdict: CONCERNS)
- implement-1:checkpoint-6: PASS
- implement-1:commit-7: PASS
- close-out:dispatch-0: PASS
- revise-code:dispatch-0: PASS
- revise-code:review-1: PASS (verdict: CONCERNS)
- revise-code:commit-2: PASS
- revise-code:dispatch-3: PASS
- revise-code:review-4: PASS (verdict: CONCERNS)
- revise-code:commit-5: PASS

### Slice 952: Review Loops Stop When They Are Not Converging — Complete

- **Commits** on `952-slice.review-loops-stop-when-they-are-not-converging`, not merged or pushed: `d0e2db70` convergence rule; `828472f6` config key; `23cd57c6` pause record and reporting; `651cadbb` replay readers; `1a9ba694` `sq run` text; `819d2b4b` executor pause; `ac7dba39` `P4`/`P45`/`P456` design loops; `e761eef3` `/sq:monitor` branch; `27a29fd8` docs and CHANGELOG; plus the closing walkthrough commit.
- **Delivered:** loop key `on_not_converging: checkpoint`, checkpoint kind `not_converging` with `checkpoint.convergence`, `counts` on each run-JSON review, config key `pipeline.document_max_lines`.
- **Checks:** `ruff format`, `ruff check` and `pyright` clean; full suite 12390 passed, 8 skipped, 4 deselected, run as two halves to stay inside the shell time limit. Walkthrough step 1 passed. `cf check --slice 952` marked the slice complete.
- **Unverified:** walkthrough step 2 (a live pause on a real design loop), and so `/sq:monitor` on a live pause.

### Slice 952: Review Loops Stop When They Are Not Converging — Task Breakdown Complete

- **Document:** `project-documents/user/tasks/952-tasks.review-loops-stop-when-they-are-not-converging.md`, 23 tasks in four parts. Not committed in this step; no implementation started.
- **Order:** the pause record, its readers and the `sq run` text come before the executor check, and `P4`, `P45` and `P456` get the key last, so every commit marker leaves a working tree.
- **Settled against the code:** a bad `pipeline.document_max_lines` raises at loop entry instead of returning a failed step, because a failed record would replace the pause record and lose the resume round. The body `split_document` returns starts with the newline ending the closing fence, so that newline is dropped before counting lines. A review with no verdict is checked before the input files are compared, so a failed review (which records no input file) still logs its warning.
- **Not a task:** the live pause in the design's walkthrough step 2 needs a real loop that stops converging; loop tests with fake reviews cover the pause, and `/sq:monitor` on a live pause stays unverified.

### Slice 952: Review Loops Stop When They Are Not Converging — Design Complete

- **Document:** `project-documents/user/slices/952-slice.review-loops-stop-when-they-are-not-converging.md`; `cf validate design` passes. Not committed in this step; no pending-pm decisions.
- **Key decisions:** loop key `on_not_converging: checkpoint` (top-level `loop:` only, needs a review threshold in `until`), set on the design loops of `P4`, `P45` and `P456` only. The rule is the slice plan's baseline over the two latest reviews of the same input files; no findings-addressed judge and no three-review rule. The check runs after the parent-conflict check, before each round except the first one a process runs, and at exhaustion after `accept_if`. New kind `not_converging` with a `checkpoint.convergence` object; size limit is `pipeline.document_max_lines` (no default).
- **Resume:** no new flag. Plain resume runs one more round, `--decision accept` accepts. `/sq:monitor` never resumes it plainly: it holds when a split is advised, otherwise handles the review itself and resumes with `--decision accept`.
- **Not confirmable here:** the state file of `run-20261212-p4-6ed8e585` is not on this machine; what Amoeba does with an unknown `checkpoint.kind` is checked in that repository.

### Release 0.25.11

- **Contents:** fix: an unreadable metrology record is warned about once per command, not once per store scan (`sq benchmark report` repeated each warning eight times). Docs: slice 179 deferred and moved to Future Work, initiative 140 marked complete.

## 20261212

### Release 0.25.10

- **Contents:** `/sq:monitor` rules on a parent-conflict pause itself when the design is the document that should change (fix f07cd8d3). Slice 950 was removed from the 900 plan with its design and reviews.

## 20261211

### Slice 950: Usage-Limit Handling Across Providers — Design Complete

- **Document:** `project-documents/user/slices/950-slice.usage-limit-handling-across-providers-resume-limit-types-early-pause-codex-openai-compatible.md`; `cf validate design` passes. Not committed in this step; no pending-pm decisions.
- **Design-step finding:** the one-shot SDK path (`SDKAgent`) never raises `UsageLimitReached`. It backs off through the whole retry budget and raises `ProviderRateLimitError`, and the pipeline review action does not stamp a usage limit, so a review that hits one fails the run. D3 gives both SDK paths one rule.
- **Key decisions:** `UsageLimitReached` moves to `providers/errors.py` with a `LimitWindow` (session, weekly, overage, credits, unknown); only `session` is auto-resumed, by `sq runs wait --resume-on-limit` starting `sq run --resume` as a child. Early pause is `pipeline.usage_pause_share` (no default), session windows only. Codex collects its own turn stream to keep the typed error and reads windows with `account/rateLimits/read`. OpenAI-compatible classifiers are chosen by a new profile field `limit_classifier`.
- **Slice plan edited:** Codex `rateLimitExceeded` with no used-up window is a throttle, not a usage limit.
- **Out of scope by decision:** OpenRouter budget polling (`GET /api/v1/key`), any provider or model switch.
- **Not confirmable here:** Kimi and MiniMax have no profile on this machine; their classifiers rest on documentation until a real limit response is seen.

### Release 0.25.9

- **Contents:** fix #354: every review provider call is bounded by `review.call_timeout_s` (default 3600) and fails as `ProviderTimeoutError`; Codex turn timeouts raise the same error.

### Release 0.25.8

- **Contents:** removes the agent daemon and its commands (`sq serve`, `spawn`, `task`, `message`, `history`, `agents list`, `shutdown`), their skills, and the fastapi/uvicorn dependencies (#118). Slices 165 and 907 marked deprecated; #415 filed for the `/sq:run` checkpoint gap.

## 20261210

### Release 0.25.7

- **Contents:** fixes #381 (separate timeout for pipeline commits and merges) and #413 (head-to-head replay confinement, devlog-free judged diff, `sample --exclude`). ruff 0.17.7 and pyright 1.1.414.

### Release 0.25.6

- **Contents:** slice 268 (tool groups, `sq tools`, self-contained revise prompts for non-SDK models). Initiative 260 closed.


**p6: devlog-4**
- branch-0:branch-0: PASS
- implement-1:cf-op-0: PASS
- implement-1:cf-op-1: PASS
- implement-1:cf-op-2: PASS
- implement-1:cf-op-3: PASS
- implement-1:dispatch-4: PASS
- implement-1:review-5: PASS (verdict: CONCERNS)
- implement-1:checkpoint-6: PASS
- implement-1:commit-7: PASS
- close-out:dispatch-0: PASS
- revise-code:dispatch-0: PASS
- revise-code:review-1: PASS (verdict: CONCERNS)
- revise-code:commit-2: PASS
- revise-code:dispatch-3: PASS
- revise-code:review-4: PASS (verdict: CONCERNS)
- revise-code:commit-5: PASS

### Slice 268: Non-SDK Models in Plan Batch Pipelines — Implementation Complete

- **Delivered:** tool groups `read`/`write`/`shell` for `allowed_tools`; `sq tools`; the review action records `context_files`; a revise on an OpenAI-compatible model gets the file and its parent documents in its prompt; `slices-plan`/`tasks-plan` pinned to no `allowed_tools`; docs and CHANGELOG. ruff and pyright clean.
- **Commits:** `2ec58cc8` design corrections, `8a6de152` tool groups, `a2c96573` `sq tools`, `d0b41fa4` shared document path rule, `42f708b8` parent documents, `56ba58e9` revise embedding, `f5572266` pipeline pins, `47724592` docs, `eaa562b5` validation fixes.
- **Tests:** full `pytest -q` had 12354 passed, 16 failed; the failures were incomplete `get_project()` fakes in `tests/events`, fixed, and that directory then passed. Also fixed a collection error already on `main` (`test_loop_accept.py` globbed a deleted review file).
- **Live acceptance run (passed):** `sq run slices-plan 900 -p model=kimi3 -v` (`moonshotai/kimi-k3.1-pro`, reviewer `haiku-xhigh`) in a scratch project with one small slice. Run id `run-20261210-slices-plan-0ca2c6f9`. 1 item: 0 passed, **1 accepted** (CONCERNS), 0 flagged, 0 not run. The design was written; revise commit `docs: revise slice 901 design, round 1 (review: CONCERNS)` changed it (151 insertions, 292 deletions). The loop squashed its commits at the end into `docs: add slice 901 design (review: CONCERNS)` (295 lines). The scratch repository, and so these commits, no longer exist. The run state records `context_files` with the scratch architecture and slice plan; the delivered revise prompt itself is not recorded.
- **Observed in the run:** about 35 minutes, mostly the four reviews. The design dispatch reached the 20-iteration cap and was told to finalize. The review never reached PASS in the rounds allowed. The run state records about $1.25 across five model calls.
- **Issues filed:** #414, `sq run --validate` skips model alias and review template checks inside an `each` body.

### Slice 268: Task Breakdown Complete

- **Delivered:** `user/tasks/268-tasks.non-sdk-models-in-plan-batch-pipelines-tool-groups-and-self-contained-revise-prompts.md`, 21 tasks, 10 commit markers. Not yet reviewed.
- **Found against the code (Task 1 writes these into the design):** the two stem-to-path copies differ (`get_project` keeps a `.md` value as given; `commit_plan` prefixes it), so the shared helper treats a value with `/` as a path; `sq run --validate` ignores `-p`, so the non-SDK validation proof is a unit test using `resolve_placeholders`; embedded files are read with `dispatch_io`'s regular-file check, moved into one shared helper; the history guard fires after the first tool round, not before the first turn.
- **Pending:** tasks review, then Phase 6. Task 21 is one live run on `kimi3` in a scratch project.

### Slice 268: Non-SDK Models in Plan Batch Pipelines — Design Complete

- **Delivered:** `user/slices/268-slice.non-sdk-models-in-plan-batch-pipelines-tool-groups-and-self-contained-revise-prompts.md` (`cf validate design` passes). Slice plan entry 268 part (c) revised to match D5. Not yet reviewed.
- **Key decisions:** tool groups `read`/`write`/`shell` are expanded by the two readers of a step's `allowed_tools`, `validate_allowed_tools` and `resolve_allowed_tools`; review templates keep concrete names (D1). `sq tools` is one read-only command (D3). The revise prompt embeds the file and its parent documents for a one-shot provider that cannot read files; every other prompt is unchanged (D4). The review action records the parent documents as `context_files` (D6). Acceptance is one live run made by hand in a scratch project (D7). Architecture 260 amended for groups and for the write-step default tools.
- **Changed from the plan entry:** `slices-plan` and `tasks-plan` get no `allowed_tools` (D5). Commit `d2de17d7` already gives write steps default tools on non-SDK models, and a step that declares tools fails on the SDK session path.
- **Pending:** design review, task breakdown. No `pending-pm` decisions.

## 20261209

### Release 0.25.5

- **Contents:** slice 428 (head-to-head slice comparison: `sq benchmark slice-cases`, `judge`, `judge-check`, the head-to-head `report`, `prune-legacy`, and `sq run --until`); `checkpoint.reply` in `sq runs wait --json` (amoeba#49); guide v0.22.30; slash-command wording fixes. Follow-up for a real ranking: #413.


**p6: devlog-4**
- branch-0:branch-0: PASS
- implement-1:cf-op-0: PASS
- implement-1:cf-op-1: PASS
- implement-1:cf-op-2: PASS
- implement-1:cf-op-3: PASS
- implement-1:dispatch-4: PASS
- implement-1:review-5: PASS (verdict: CONCERNS)
- implement-1:checkpoint-6: PASS
- implement-1:commit-7: PASS
- close-out:dispatch-0: PASS
- revise-code:dispatch-0: PASS
- revise-code:review-1: PASS (verdict: CONCERNS)
- revise-code:commit-2: PASS
- revise-code:dispatch-3: PASS
- revise-code:review-4: PASS (verdict: CONCERNS)
- revise-code:commit-5: PASS

### Slice 428: Head-to-Head Slice Comparison — Implementation Complete

- **Delivered:** all 36 tasks, committed per task-file marker. `sq run --until`; `slice-cases build` (from git, several projects) and `sample`; slice replays run `P6` through its review loop and keep the first-review diff; pairwise `judge` with per-pair forfeits, over-size and the writer refusal; `judge-check`; the head-to-head `report`; `prune-legacy`. Removed: fix cases, qualification, the fairness rule, hidden-test grading, the old report chain and the trace plugin.
- **Pilot (Task 36):** benchmark `bench-fe61c88717e8c9c1`, saved in `user/reference/head-to-head/20261209-pilot-ranking.md`. Of 10 replays 5 committed, 3 blocked on a resource a sandbox lacks (a test database), 2 stopped at the $20 cap. `report` ranked 0 of 5 cases. Cause: each sandbox was registered with cf under a random directory name, which cf writes into the context prompt, so a case's two replays never shared a prompt hash. Fixed with a test; those records cannot be ranked. The PM accepted the pilot as it stands.
- **Harness bugs found by real replays, fixed with tests:** `cf init` dirtying the sandbox's tracked `.gitignore`; a guide submodule absent at the fork (`no_guide_at_fork`: 74 cases, not 154); `git branch --list` `+` marker in `parse_slice_branch`; first-review commit lookup matched `implement` and P6 records `implement-1`.
- **Left for the PM:** a ranked run (the pilot's replays need rerunning on the fixed code, in a session with no command time limit: a replay takes 12 to 55 minutes), then `judge-check` on a sample. The 15-slice, four-writer ranking is the PM's call after that.
- **Upgrade note:** `sq benchmark prune-legacy` (see CHANGELOG). Release not cut.

## 20261208

### Release 0.25.4

- **Contents:** `haiku-line-pass` merges the findings both reviewers raised and lists them first (`dedupe` now takes two reviewers; merged findings keep both write-ups), and the fix that blocks timer tools in pipeline sessions. No issue numbers.
- **Found by:** P5 run `run-20261208-p5-372af785` on slice 428. Its "revise round 1" commit (665cd888) changed only frontmatter: the dispatch took an old wake-up's answer as the revision.

### Slice 428: Head-to-Head Slice Comparison — Task Breakdown Complete

- **Delivered:** `user/tasks/428-tasks.head-to-head-slice-comparison.md` (36 tasks, 409 lines, one file), checked against the code.
- **Order changed from the design's suggestion:** the grade path still runs the trace plugin and hidden-test injection, and the kept slice runner and build import `slice_qualify*`, so the slice path is rewritten and grading reduced before those modules are deleted. Task 1 writes this order and the other corrections into the design (`classify_producer_run`, `RequalifyCache` in `replay_deps`, `P6` step names, the `python_test_side` home, the suite split, the 0.25.2 public case fixture, which does not exist yet).
- **Interim:** between Task 20 and Task 32, `sq benchmark report` on a slice benchmark refuses with a named error.
- **For the PM to check before Phase 6:** Task 36's caps were set in the breakdown: `--max-cost-per-replay 20 --max-cost 1200` for the run, grade `--max-cost 30`, judge `--judge-cost 0.50 --max-cost 250`. Task 29 makes one recorded `sol` call for the reply fixture. Task 36 backs up the store before `prune-legacy --yes`.
- **Next:** task review, then Phase 6.

## 20261207

### Release 0.25.3

- **Contents:** the pipeline step notice (every pipeline dispatch tells the agent it is one step of a pipeline; file-input and set-format steps excepted), and the fix that stops `sq benchmark public-cases import` when Docker's disk is full. No issue numbers.

### Slice 428: Head-to-Head Slice Comparison — Design Complete

- **Delivered:** `user/slices/428-slice.head-to-head-slice-comparison.md` (passes `cf validate design`), committed with the PM's 20261207 replacement of entry 428 and the architecture's Amendment (20261207), which gained a "From slice 428's design" list.
- **Key decisions:** the case id formula is unchanged (removed fields hash as empty lists), so stored public cases and results still load, and `sq benchmark prune-legacy` removes what does not (D2, D3). Fix cases are removed as a case kind (D4). Slice replays run `P6` with a new `sq run --until revise-code`; the commit action gains a `head` output so the tree the first review read is stored (D5, D6). Over-size is per pair; an absent replay forfeits only its own pairs; the judge may not be a writer's model; the judge prompt is revised to give up to five quoted reasons, and each quote is looked up in its diff (D8). `sq benchmark judge-check` has the PM mark each reason true and mattering, then same pick (D10). `grade` only measures counts (D9). The report bypasses `GradeMatrix` (D11).
- **Pending:** design review and task breakdown. No `pending-pm` decisions. D4 goes further than the plan entry's deletion list states outright; the PM should read it.
- **To confirm in implementation:** the run-state field that tells a loop-exhaustion pause from a writer's question (first task of group 4).

## 20261203

### Release 0.25.2

- **Contents:** Codex threads start ephemeral, so calls stop filling the Codex and ChatGPT desktop sidebars; `codex.persist_threads` keeps them (benchmark sandboxes set it).

### Release 0.25.1

- **Contents:** `/sq:monitor` waits in 50-minute chunks under the prompt-cache TTL (#412).

## 20261202

### Release 0.25.0

- **Contents:** slice 427 (Defect Attribution, `sq stats defects`); slice 429 (Borrowed Public Cases: SWE-bench Verified import, container sandbox and testbed relay, two-arm replay, harness grading, per-config/arm report); the `fix-reviewed` pipeline; tasks commits stage the slice design; fix limiting `--retry-harness` deletions to the selected cases.


**p6: devlog-4**
- branch-0:branch-0: PASS
- implement-1:cf-op-0: PASS
- implement-1:cf-op-1: PASS
- implement-1:cf-op-2: PASS
- implement-1:cf-op-3: PASS
- implement-1:dispatch-4: PASS
- implement-1:review-5: PASS (verdict: FAIL)
- implement-1:checkpoint-6: PASS
- implement-1:commit-7: PASS
- close-out:dispatch-0: PASS
- revise-code:dispatch-0: PASS
- revise-code:review-1: PASS (verdict: FAIL)
- revise-code:commit-2: PASS
- revise-code:dispatch-3: PASS
- revise-code:review-4: PASS (verdict: CONCERNS)
- revise-code:commit-5: PASS

### Slice 429: Borrowed Public Cases — Complete

- **Commits (slice branch `429-slice.borrowed-public-cases`, not merged):** `c423aa37` design corrections; `c6a61ec8` Docker and harness doubles; `d4867bd0`, `9dea7ccb` the `fix` step's `review` key, the fix-revision commit and `fix-reviewed`; `a8e3221c` records, arms and loop-on fields; `5fde0988` harness module; `210a61a1`, `2c01ded8` sandbox diff base, command output, producer setup; `ac7483db`, `caca56cd` the testbed relay and its live test; `1e5f0bb0`, `4f79296a` container sandbox and sweep; `2e2186a5` import and show; `bc22cd71` arms in plan, record id and replay; `da6dfae1` public runner and leak rules; `73d20865` grading; `a6ca084b` report; `320c44cf` docs; `51ada520` walkthrough; plus the closing commit.
- **Delivered:** a `public` case kind (SWE-bench Verified, harness 5.0.2) with `sq benchmark public-cases import|show`, a container sandbox with a host-side `testbed` relay (the producer never sees the Docker socket), two arms per replay (producer only; producer plus the `fix-reviewed` loop), grading by the set's own harness at a `$0.00` bound, and a per-config, per-arm report with no composite. Default suite: 12812 passed after one mechanical fix (a load test calling `run` without `arm`); ruff and pyright clean.
- **Task 15 (confinement gate):** 3 passed in 18.7 s (Docker 28.1.1, amd64 image under arm64 emulation, bundled Claude Code 2.1.325). Without `allowUnixSockets` for the relay's socket the confined call failed with `Operation not permitted`; with it the producer reaches `testbed`.
- **Costs:** Task 7 live check, producer $0.0738 with review, review $0.0056, producer-only $0.0739. Task 36 walkthrough (2 sympy cases × haiku, sonnet × 2 arms, 1 sample): $0.8936 of a $20 cap, about 20 minutes; 6 committed, 2 `no_commit`; 6 evaluations (committed replays only), 5 resolved. Each image is about 3.9 GB on disk; the import qualified two cases in 47 s and 26 s.
- **Defects the live runs found, fixed with tests:** the numstat of a binary mode-only change is `-  -`, so the sandbox's HEAD check moved to `git diff --raw` (Task 19); `docker pull` named no platform, so every amd64 image failed on an arm64 host, now `PUBLIC_IMAGE_PLATFORM` (Task 36); the grade's log directory sat below the benchmark root, where a `run` sweep would delete it as an orphan, now the system temp directory (Task 36); a harness stderr tail longer than a grade's 1000-character detail cap broke grade creation (Task 31).
- **Surprises:** `review-model`'s default `haiku-line-pass` is a recipe, not an alias, so it is classified, not looked up. Bash job control prints status lines into stderr (`set +m` in the relay script). `git commit -a` commits the deletion of case-clash files. SWE-bench problem statements carry CRLF line ends. On macOS the Claude login is in the Keychain, so a scrubbed home cannot authenticate; the live confined test borrows the real `HOME`, `USER` and `SECURITYSESSIONID`. `grade`'s orphan sweep also removes kept replay sandboxes.
- **Decisions made in implementation (written into the design):** `arms_for` is a callable; the loop reviewer's alias alone decides the refusal; the public grade is split into plan, run, verdict and docker modules and holds the benchmark's `.grade` lock; the grade's `image_id` is the local image's id; the report plans every config under both arms, and every public grade absence is harness class today, so config absences come from replays. Deviations: `qualify_candidate` takes `dataset_revision`; the case's `source_ref` is `<dataset>@<revision> <instance id>`; the Task 14 spec still says `exec_argv` has four arguments (its notes explain why not); six files exceed ~300 lines, with reasons in the design.
- **Left for Phase 7:** merge to `main`. Two 3.9 GB sympy images remain in local Docker; kept sandboxes were removed.

### Slice 429: Borrowed Public Cases — Tasks Complete

- **Delivered:** `user/tasks/429-tasks.borrowed-public-cases.md` (32 tasks, 21 commit markers, 399 lines). Order: design corrections → test doubles and `live_docker` marker → testbed relay → confinement check (gate) → `fix-revision` commit, review cf rule and diff base, `fix` step `review`, `fix-reviewed` → records → pinned harness with real fixtures → sandbox start commit, `ContainerSandbox`, sweep → import and commands → arms, loop-on usage, `PublicCaseRunner`, leak rules → grading → report → docs, walkthrough, validation.
- **Design gaps found against the code (Task 1 writes them into the design):** the `commit` step is the guarded named-paths commit (needs cf, refuses a moved HEAD), so it gains a `commit_subject: fix-revision` form; the `code` template requires no input, so the design's "missing-input error" for a slice-less review is wrong and the start-head default is narrowed; `HistoryFreeSandbox.checked` has a fixed timeout; `GradeAbsence` has no `grader_infra_failure`; `build_plan` has no per-case arms; leak rules are built after the producer, so public facts get a planning check; no harness fixtures or `live` marker exist; `benchmark_store.py`, `grade_store.py` and `production_deps.py` are at the size limit, so new store and wiring modules are added.
- **Open risk carried to Task 4:** whether a confined producer may connect to the relay's Unix socket. If not, one allowance naming only `testbed.sock` is tried before `BLOCKED:`.

### Slice 429: Borrowed Public Cases — Design Complete

- **Delivered:** `user/slices/429-slice.borrowed-public-cases.md` (`cf validate design` passes). The slice plan entry records the trial result and the two settled open questions; the architecture has a 20261202 amendment. Not yet committed or reviewed.
- **Precondition trial (run this session, arm64 Mac, harness 5.0.2, `sympy__sympy-20590`):** passed. The gold patch resolved in 26 s under x86 emulation. The image is 4 GB on disk and took 25 minutes to pull, which was the network link. Only a pure-Python repository was tried.
- **Decisions:** a `public` case kind on the existing case record, sampled by seed and qualified by the gold patch. The fix pipeline had no review to leave on, so the `fix` step gains an optional `review` and a new `fix-reviewed` pipeline carries `implement`'s revise loop; both arms run it, one with `--producer-only`. The producer stays on the host and works on a one-commit copy of the image's `/testbed`, running tests in the container through a `testbed` wrapper. Grading is the pinned harness run through `uv`; squadron takes no new dependency.
- **Surprises:** the image's `HEAD` is a harness commit on top of `base_commit` (file modes only), so the diff is taken from the sandbox's start commit, not the case's. The image's repository holds 58 later commits and 75 tags, so the one-commit rebuild is required. Harness 5 reads the image name and evaluation script from the dataset rows.
- **Open risks for implementation:** whether the producer's confinement lets the wrapper reach the Docker socket (first task), and disk and pull time for 50 images.
- **Left on the machine:** the trial's Docker image (4 GB). The scratch directory is removed.

## 20261201

### Slice 427: Defect Attribution from Git History — Tasks Complete

- **Delivered:** `user/tasks/427-tasks.defect-attribution-from-git-history.md` (9 tasks, 9 commit markers, 209 lines): rules → `git_history` refactor → `DefectGit` (guard and commit pass, then fix changes and blame) → attribution core → report → view and command → docs → validation and walkthrough.
- **Design amended** (details settled during breakdown): `check()` also returns `HEAD`'s author date, because the commit pass skips merges and `HEAD` is often a merge; a project with no fix commit adds nothing to the pooled rate or floor; the core reports the fix count through a callback for the stderr progress line; the git options add no color and no signature lines.
- **Surprise (checked on git 2.50):** an empty `-c blame.ignoreRevsFile=` does not clear a repository's ignore file, but `--ignore-revs-file=` does. A repository's `color.diff=always` outranks `-c color.ui=never`, so `log` and `diff` also need `--no-color`. Both are in the design and in Task 3.
- **Docs surface:** `commands/sq/stats.md` and the `sq-stats` skill list the subcommands; Task 8 adds `defects` to both.

### Release 0.24.49

- **Contents:** the commits a pipeline makes itself end with `Co-Authored-By: <model id> (<effort>)` for each model dispatched since the run's previous commit, and a loop collapse keeps the trailers of the commits it replaces. Slice 427's design is updated to read both trailer forms as one writer. Planning only: slice 427 (defect attribution from git history) designed.

### Slice 427: Defect Attribution from Git History — Design Complete

- **Delivered:** `user/slices/427-slice.defect-attribution-from-git-history.md` (`cf validate design` passes); the slice plan entry records the three settled open questions.
- **Decisions:** the command is `sq stats defects <repo>...`, in `stats/`, with no store records. The writer is the commit's `Co-Authored-By` name with the e-mail and any trailing parenthetical such as `(1M context)` removed. A fix commit is a subject starting with a fix word. Source files outside tests count. The age correction is a fixed window (`--window-days`, default 30): fixes within H days per 1,000 lines from commits at least H days old, with `metrology.min_evidence_n` as the floor on matured commits.
- **Measured in design:** blame costs 0.05 s a call (about a minute for squadron). In 101 sampled squadron fixes, half the changed lines were fixed within 7.4 days and a quarter only after 112.
- **Surprise:** the pipeline commit action writes no trailer. 12 of 13 `feat: implement slice N` commits are untagged and hold 58,228 Python lines, so `(no trailer)` is squadron's largest writer group. Attributing them is outside the slice (plan: "writers whose commits carry no trailer").

### Release 0.24.48

- **Contents:** a slice's merge commit lists the issues its design closes, so GitHub closes them on push (#411); `sq run --resume` and `--step-done` run in the run's recorded working directory (#398).

### Release 0.24.47

- **Contents:** summaries no longer copied to the clipboard by default (#380); `--decision accept` records `pmAccepted` on the review file and commits it (#404); a Context Forge refusal shows as text with its error code kept, for the cf 0.19.30 review gate (#405). Planning only: slice 952 (design approval gate, #407) designed and deferred.

## 20261130

### Release 0.24.46

- **Contents:** #406 (pause or fail is no longer decided by a question mark: a phase step with no artifact but some agent text pauses, and an implement step pauses on unchecked task items, on the SDK path after its continuations and at once on one-shot providers); #408 (a review's recorded verdict is never milder than its worst finding; the reviewer's own verdict is kept as `statedVerdict`).

### Release 0.24.45

- **Contents:** `sq review pr` runs recipe reviews (e.g. `--model haiku-line-pass`), saving the review like `sq review code`.

### Release 0.24.44

- **Contents:** slice 438 (pause a review loop on a parent conflict; design loops in P4/P45/P456 pause on a FAIL tagged `conflicts-with:` and resume with the PM's ruling); `BLOCKED:` pauses a run only for one of the guide's five PM reasons, and the implement prompt says what BLOCKED is for (asked for on deleted #410); `/sq:monitor` clears and resumes pauses outside its hold list and never resumes a parent-conflict pause.

**p6: devlog-4**
- branch-0:branch-0: PASS
- implement-1:cf-op-0: PASS
- implement-1:cf-op-1: PASS
- implement-1:cf-op-2: PASS
- implement-1:cf-op-3: PASS
- implement-1:dispatch-4: PASS
- implement-1:review-5: PASS (verdict: CONCERNS)
- implement-1:checkpoint-6: PASS
- implement-1:commit-7: PASS
- close-out:dispatch-0: PASS
- revise-code:dispatch-0: PASS
- revise-code:review-1: PASS (verdict: PASS)
- revise-code:commit-2: PASS

### Slice 438: Pause a Review Loop on a Parent Conflict — Implementation Complete

- **Delivered (branch `438-slice.pause-a-review-loop-on-a-parent-conflict`, `0c46a312`..`a61710b9`):** the `conflicts-with:` tag in the slice template, parser, frontmatter and dedupe merge; the `on_parent_conflict: checkpoint` loop key and `pipeline/parent_conflict.py`; the `parent_conflict` pause kind; resume with `--instructions` as a ruling that reaches only that loop's revise and reviews; the key on the design loops of `P4`, `P45` and `P456`; docs and CHANGELOG. `ruff` and `pyright` clean; pipeline, review, recipes, cli and docs tests: 6568 passed, 6 skipped.
- **D6 amended:** a merged CONCERN now keeps a member's tag. The first live check lost the 434 conflict because both replies graded it CONCERN. When a run pauses is unchanged.
- **Four-design check:** both known conflicts are tagged. The 434 one is graded CONCERN, so it would not pause. 434 also has a doubtful FAIL tag (recipe names matching aliases) that would pause, and some CONCERN replies tag files that are not parents.
- **Found in implementation:** resume seeding needed two fixes so the revise reads the paused review. The key is also rejected on loops inside `each` and `fan_out`. The param key is `parent_conflict_ruling`.
- **Limit:** with `max: 1`, if the ruled round of an exhaustion pause stops for another reason (usage limit), the next resume reads the pre-loop review.
- **Pending:** Phase 7 (code review, merge). `main` gained `a670cc24` after the branch point: `/sq:monitor` resumes a pause with a `review_file` unless it hits its hold list, and a `parent_conflict` pause has one. The design expects that pause to wait for the Project Manager; this needs a decision.

### Release 0.24.43

- **0.24.42 never published:** its tag CI failed on Python 3.13 in `test_a_later_comment_does_not_change_the_case_id`, a test whose two issue snapshots read the clock separately and differed when a minute boundary fell between them. The fixture now reads the clock once. 0.24.43 carries 0.24.42's contents.
- **Contents:** review-loop changes: revise resolves findings by decide, test case or cut; NOTEs never add material; unlikely edge cases graded NOTE in slice and task reviews; design and tasks loops stop at CONCERNS (`document-pass-threshold`); guide v0.22.23 (Test Cases section); slice 438 design and tasks (not implemented).

## 20261129

### Slice 438: Pause a Review Loop on a Parent Conflict — Tasks Complete

- **Delivered:** `user/tasks/438-tasks.pause-a-review-loop-on-a-parent-conflict.md`, 18 tasks with 14 commit markers. Order: finding field (parse, carry, frontmatter), dedupe tag (D6), template text, shared `latest_review`, loop key and load rules, `pipeline/parent_conflict.py`, pause record and kind, the loop pause, resume, ruling in revise and reviews, `sq review --max` strip, pipelines with the end-to-end fixture, docs, the four-design live check.
- **Settled in the tasks file (left open by the design):** `ParentConflictPause` on `StepResult`; `CheckpointState.parent_conflict` keyed on `question`; a pause before round N records `iteration=N` with round N-1's results, so the existing resume round and seeding apply; resume detection is a sibling of `_paused_unfinished` (which would also set `RESUMED_FROM_HANDOFF`) and sets the ruling param to empty when absent, covering the implicit resume; the param is popped before `_resolve_final_notes`; at exhaustion the check runs before `accept_if`.
- **Found in code:** sub-field loop keys are never validated at load today, so the rejection is a new walk in `validate_pipeline`. `loop_resolve.py` has a second copy of `_latest_review`; both are folded into the shared helper. The implicit paused-run resume never calls `_resume_params`. The design's Architecture table cites D8 for the ruling in reviews; the decision is D7.
- **Pending:** PM approval of the task breakdown; then Phase 6 on branch `438-slice.pause-a-review-loop-on-a-parent-conflict`.

### Release 0.24.41

- **Contents:** slice 435 (repeated reviewers and finding dedupe; `haiku-xhigh-x2` as `first-review-model`), reviewer chains run concurrently (#372).

### Slice 435: Repeated Reviewers and Finding Dedupe — Implementation Complete

- **Delivered (branch `435-slice.repeated-reviewers-and-finding-dedupe`, 10 commits):** `repeat` (1 or 2) as a reviewer option and `dedupe: <alias>` as a recipe key; `StageKind.DEDUPE`, `DedupeMember` and the stage's repeat number and groups in the `recipe_review` record; the `dedupe` template (the measured prompt, unchanged) with a `groups` output kind that gets nothing added by the review path; `recipes/dedupe.py` (label, render, parse, merge) and `recipes/dedupe_stage.py`; `recipes/stage_run.py` split out of the runner; "Merged/review" and "Dedupe failed" in the real-work report; the case-set benchmark refuses these recipes; `haiku-xhigh-x2` ships and is `first-review-model` in `P4`, `P5`, `P45`, `P456` and `P56`.
- **Parity:** `tests/recipes/test_dedupe_parity.py` matches `dedupe_spike.py`'s prompt, groups and merged count on four cases, and checks the verdict is unchanged on all 43 stored replies.
- **Found in implementation:** stage logs keep the runner's logger name, which tests filter on. The pre-run check now also runs the no-tools isolation check, which covers `haiku-line-pass`'s `tools: false` reviewer too. A slice review saves under the process's working directory, so a test that runs one must change into its own repo.
- **Live review (438):** runs of 24 and 19 findings, 34 CONCERN/FAIL merged to 23, verdict FAIL, $1.62. Each run cost about $0.80, not the $0.33 the design assumed; recorded in the design.
- **Pending:** Phase 7 (code review, merge). The 438 review file is that slice's first design review.

### Slice 435: Repeated Reviewers and Finding Dedupe — Tasks Complete

- **Delivered:** `user/tasks/435-tasks.repeated-reviewers-and-finding-dedupe.md`, 16 tasks with 14 commit markers. Order: record fields, recipe keys and hash, `dedupe` template and `groups` output kind, `recipes/dedupe.py`, which includes a parity test against `dedupe_spike.py` on the checked-in reading set, member checks and isolation, stage results and completeness, runner, merge, real-work columns, benchmark refusal, `haiku-xhigh-x2`, `first-review-model` on five pipelines, docs, and a live review of 438.
- **Settled in the tasks file (left open by the design):** `RequiredStage.repeat`; `DedupeMember(repeat, finding_id)` as the group member; the dedupe stage records the findings it was sent under their `A`/`B` labels; one `Recipe.member_aliases` replaces the three hand-built member lists.
- **Found in code:** `dedupe.yaml`'s prompt goes through `str.format`, so the instructions' JSON braces must be doubled to match the measured prompt. `haiku-line-pass` has `reviewer_options` but no identity pin, so Task 4 pins it before `recipe_hash` changes. The real-work row-string pins move with the new columns.
- **Pending:** PM approval of the task breakdown; then Phase 6 on branch `435-slice.repeated-reviewers-and-finding-dedupe`.

### Release 0.24.40

- **Contents:** `sq review resolve` and the resolution files it wrote are removed (b53a653d); ai-project-guide v0.22.22, which gives the task writer the tasks reviewer's checks (#402); planning documents for slices 438 (pause a review loop on a parent conflict) and 435 (repeated reviewers and finding dedupe), with the dedupe check on stored reviews.

### Removed: `sq review resolve` and resolution files

- **Why:** the PM asked for it. Slice 306's resolution files had no reader: `cf` gates on the review's verdict and never learned to read them, and three existed across all repositories.
- **Removed:** the command, `review/resolution.py`, `resolution_artifact.py` and `resolution_evidence.py`, their tests, the `review-resolution` doc type, `records_from_frontmatter`, and the sections in README, `docs/COMMANDS.md`, the `/sq:review` command and the `sq-review` Codex skill.
- **Kept:** the `reviewedSha` stamp (metrology ingest and PR bodies read it), the overwrite guard, and the findings-addressed gate in pipelines with its shared code in `review/addressed`.
- **Still open:** a stale FAIL verdict after an accepted loop is #404.

### Release 0.24.39

- **Contents:** slice 951 (dispatch context ceiling: session rotation at commits and a hard ceiling, #394); `sq review code` with no `--model` reviews a diff with `haiku-line-pass`; `sq benchmark recall run` runs reviewers that have recipe options (#393); `sq benchmark run --sample`; fixes: tasks reviews accept a stated test rule in place of a named test list (#402), `branch: merge` no longer squashes the slice branch, benchmark leak counting ignores code-host calls that cannot read the answer (#376).
- **Plans:** the 200 plan is parked; slices 139, 154 and 183-190 are dropped (6075e3a4).

## 20261125

### Slice 951: Implement Dispatch Context Ceiling — Implemented, Measured and Merged

- **Merged:** `951-slice.implement-dispatch-context-ceiling-rotate-the-session-before-the-window-fills` into `main` (merge 8d8b4bd8). Not pushed, not released.
- **Delivered:** a gauge that counts each main-agent request's context and writes a `context` block to step metadata; one WARNING per connection past `pipeline.context_warn_share` of the model's window; a rotation at the first commit after a request passes `pipeline.context_rotate_tokens` (200,000), and at the next tool call once one reaches `pipeline.context_ceiling_tokens` (500,000). The fresh session is seeded with the old one's summary and gets a notice and the step prompt again. A rotated session is granted what is left of the run's budget, not the whole cap again.
- **Measured** on amoeba slice 263 (`run-20261125-p6-fbf201a3`, `sonnet`, defaults), posted at https://github.com/ecorkran/squadron/issues/394#issuecomment-7163865240: all 207 items checked in 578 requests, peak context 354,232, mean 171,407, four rotations, all at commits, $19.19. The baseline, slice 261, failed at 170 of 312 items with a peak of 976,721 and $35.23.
- **Quality after a rotation:** no redone work found in the five session transcripts. Each fresh session started at about 35,000 tokens and made its first edit 11,000 to 38,000 tokens later; the step's first session took 27,000.
- **Not known:** how a rotation forced by the ceiling, in the middle of a task, behaves on a real slice. The run had none; its longest stretch with no commit ended 146,000 tokens under the ceiling. The two defaults are unchanged.
- **Found by the run and fixed:** a continuation rotated mid-dispatch resent its count of unchecked items and next item, stale after the first rotation (three sessions were told `first: 4.1` with sections 4 to 8 done); the hook's stop reason was a bare cause that one summary recorded as unexplained; the gauge counted the CLI's API-error reply as a request of 0 tokens.
- **Code review:** `haiku-line-pass` on 8f9afb59, CONCERNS. Each finding is answered in the review file's Resolution; the fixes are 4e319bce. The fixed code was not reviewed again.
- **Also:** `[tool.pyright]` names the project venv (dc0688e8), so a bare `.venv/bin/pyright` no longer reports every dependency missing.
- **The measurement run's failure:** its implement step is recorded `failed` because the Claude login reached its time limit after the last commit. `sq run --resume` after signing in again completed it.

## 20261124

### Slice 951: Task Breakdown Complete

- **Document:** `project-documents/user/tasks/951-tasks.implement-dispatch-context-ceiling-rotate-the-session-before-the-window-fills.md`, 27 tasks in four parts (pure pieces, session wiring, rotation loop, dispatch integration and verification), 306 lines.
- **Notes:** Task 1 adds the untracked `scripts/probes/context_ceiling.py` to the slice branch. Task 27, the long amoeba measurement run, needs an amoeba slice ready for Phase 6. That is recorded as a precondition, not a task.
- **Next:** Phase 6 implementation.

### Slice 951: Implement Dispatch Context Ceiling — Design Complete

- **Document:** `project-documents/user/slices/951-slice.implement-dispatch-context-ceiling-rotate-the-session-before-the-window-fills.md`; `cf validate design` passes. Not reviewed yet.
- **Why automatic compaction did not run (#394):** `autoCompactEnabled` is `false` in the operator's `~/.claude.json`, which the CLI reads whatever `setting_sources` says. A session built with the pipeline's options reports `isAutoCompactEnabled: False`. The transcript of the failed dispatch (`d5635c0c`, amoeba) has no compact boundary.
- **Shape:** a `ContextGauge` fed by each main-agent `AssistantMessage.usage`; the window read from `get_context_usage()`; a `PostToolUse` hook that stops the loop at the next tool call once the ceiling is reached; `session.compact` on the step's own model; the step's prompt re-sent behind a rotation notice; a `context` block in dispatch metadata.
- **Decided in the design:**
  - Automatic compaction is left as the operator set it: it is the operator's own machine-wide setting, and it compacts in place without re-sending the step prompt.
  - The trigger is a token ceiling only, not `**Commit**:` markers.
  - Uncommitted work stays in the tree; nothing is committed or stashed at a rotation.
  - Keys: `pipeline.context_ceiling_tokens` (200000), `pipeline.context_warn_share` (0.8). Rotations per step are bounded by a constant (20). The ceiling default may change after the measurement run.
  - A fresh session already over the ceiling, or a step past the rotation bound, fails with `FailureKind.CONTEXT_CEILING`.
- **Probed live (SDK 0.2.179):** the window is readable before any query; per-request usage is on the stream; a hook stop gives a non-error result with `stop_reason=tool_use` and leaves the session usable. With three parallel tool calls at the stop, all three ran and the result was the same.
- **Revised after review (FAIL, 24 findings):** summary capture bypasses the ceiling pre-check and a blank summary fails the step; the context report is a step-local accumulator; `ContextCeilingError` and replay classification named; SDK floor raised to 0.2.179. Deferred: #399 (rerun notice about uncommitted work), #400 (one-shot SDK dispatch).
- **Revised after a second review (FAIL, 15 findings):** a fresh connection gets what is left of the run's budget (every rotation re-granted the full cap); the gauge is one required object that also holds the stop flags; an unreadable window fails the dispatch; fixed summary instructions replace the `minimal-sdk` template; `compact()` refuses a blank summary. The probe is `scripts/probes/context_ceiling.py`.
- **Next:** Phase 5 task breakdown.

## 20261123

### Release 0.24.38

- **Contents:** slice 437 (line-pass pair as the code gate: `haiku-line-pass` is the default code review, recipes take `reviewer_options` and `keep_categories`); #389 (recipes ending in an opus-high comb no longer shipped, truth-only comb); #390 (`code-review-model` on P56 and P456); #395 (a revise round's code review sees that round's fix); `neon` and `neon-medium` aliases.

**p6: devlog-4**
- branch-0:branch-0: PASS
- implement-1:cf-op-0: PASS
- implement-1:cf-op-1: PASS
- implement-1:cf-op-2: PASS
- implement-1:cf-op-3: PASS
- implement-1:dispatch-4: PASS
- implement-1:review-5: PASS (verdict: CONCERNS)
- implement-1:checkpoint-6: PASS
- implement-1:commit-7: PASS
- close-out:dispatch-0: PASS
- revise-code:dispatch-0: PASS
- revise-code:review-1: PASS (verdict: CONCERNS)
- revise-code:commit-2: PASS
- revise-code:dispatch-3: PASS
- revise-code:review-4: PASS (verdict: CONCERNS)
- revise-code:commit-5: PASS

### Slice 437: Line-Pass Pair as the Code Gate — Implementation Complete (Phase 6)

- **Branch** `437-slice.line-pass-pair-as-the-code-gate`, 13 commits on `main`'s head (`3ebe886c` pins, `93638f99` recipe options, `7d6ae2cc` stage identity, `6b27bc97` split and call options, `e8ade825` runner, `aef62ca8` Not gating table, `530f6d3c` record and refusals, `f835affc` benchmark refusal, `007a7be7` scoring and real-work, `b1ad97d1` shipped recipe, `f37820a3` hand-run test, `e24ca8b9` pipeline defaults, `585a837c` end-to-end tests, `9d597937` docs) plus the closing commit. Not merged, not pushed.
- **Delivered:** `reviewer_options` (`tools`, `rules`) and `keep_categories` on recipes; both in `recipe_hash`/`config_key` only when set (13 recipes pinned before the change, pins unchanged); `split_by_category`; the "Not gating" table and `RecipeReview.keep_categories`; report before/after-filter columns, `not_gating` in the JSON report and "Not gating/review" in the real-work table; `#393` refusals in `sq benchmark recall run` and the report; shipped `haiku-line-pass` and `line-pass.rules.md` (wheel carries both); `P6`, `implement`, `implement-plan`, `review` default to it.
- **Verified:** `ruff`, `pyright` 0 errors; full pytest 11854 passed, 1 failed: `tests/models/test_aliases.py::test_only_fixed_effort_builtins_set_effort`, because the `neon-medium` alias (commit `1f85c8cf`, before this branch) sets an effort the pinned list lacks; nothing in this slice touches it. Live walkthrough steps 1-6 run (outputs in the slice design); step 7, the 50-PR benchmark run, is the PM's.
- **Surprise (step 5):** in a revise loop the reviser's fix is uncommitted when the round's review runs, and the diff both reviewers get is the committed one. The tool-using `haiku-xhigh` read the working tree and still filed the committed defect; the no-tools line pass cannot see the working tree at all. With `--max 1` the fixture ended FAIL after the round although the reviser had fixed the sign. Not changed here; later rounds were not run.
- **Pending:** Phase 7 code review and merge; PM's full benchmark run of `haiku-line-pass`.

### Slice 437: Line-Pass Pair as the Code Gate — Task Breakdown Complete

- **Document:** `project-documents/user/tasks/437-tasks.line-pass-pair-as-the-code-gate.md` (24 tasks, 252 lines); frontmatter validates. Built from the design as revised after its review (CONCERNS; resolution in the review file).
- **Order:** pin today's `recipe_hash` and stage `config_key`s for the 2 shipped and 11 reference recipes first; then recipe options, stage identity, `split_by_category` and `reviewer_call_options`, runner, merge table, record, refusals, benchmark (#393 refusals, filter scoring, real-work column), shipped recipe, D11 fixture, pipeline defaults, end-to-end tests, docs, live walkthrough.
- **Decided in the breakdown:** the wheel check for `line-pass.rules.md` is a one-time `uv build` check, not a unit test (the project has no slow-test marker). Per-reviewer call options go in new `recipes/reviewer_options.py` because `recipe_runner.py` is already 322 lines.
- **Next:** Phase 6 on branch `437-slice.line-pass-pair-as-the-code-gate` from `main`.

### Slice 437: Line-Pass Pair as the Code Gate — Design Complete

- **Document:** `project-documents/user/slices/437-slice.line-pass-pair-as-the-code-gate.md`; `cf validate design` passes. Not reviewed yet.
- **Shape:** recipe `haiku-line-pass` (haiku-xhigh with tools, plain haiku with `tools: false` and `line-pass.rules.md`), a `keep_categories` filter with no model call, reviewer options in the stage identity, the filter scored in `sq benchmark recall report`, defaults switched in `P6`, `implement`, `implement-plan` and `review`.
- **Decided in the design:**
  - Findings outside the five behavior categories stay in the review file ("Not gating" table) and the record, out of the findings list, so they set no verdict and reach neither the reviser nor review ingest. The reviser is sent NOTE findings, so downgrading them to NOTE was rejected.
  - A finding with no category is gating.
  - The filter is a field on the review stage, not a stage kind (the plan calls it a stage).
  - `config_key` and `recipe_hash` stay unchanged for recipes that set no reviewer option.
  - The recipe is refused on reviews with no diff.
- **Checked against the stored outputs:** the convert.py rule gives 343 findings (run 1) and 313 (run 2), the hand-run entries' counts; no CONCERN or FAIL finding lacks a category.
- **Not in the slice:** `P56` and `P456` keep `haiku-xhigh`, since their one `review-model` also reviews documents (#390). The `code` template's default model is unchanged because it is part of the template hash.
- **Issues filed:** #390 (P56 and P456 need a separate code-review model parameter).

## 20261121

### Slice 432: Document Review Recall from Real Corrections — Design Complete

- **Document:** `project-documents/user/slices/432-slice.document-review-recall-from-real-corrections.md`; `cf validate design` passes. Not reviewed yet.
- **Shape:** three case kinds (arch, slice, tasks) behind 430's kind seam, one case set per kind; the 43 mined cases as YAML; import of `20261116-mined/` (1,281 outputs, five grading passes); a new `sq benchmark recall match` command that matches findings to flaws with a model, blind and capped; more arch cases mined by hand for #373.
- **Found in the data while designing:**
  - 161 of 1,074 flaw hits rest only on NOTE findings, so document kinds score NOTE (430 scores CONCERN and FAIL only).
  - Section 16 reproduces when the first pass to grade a review wins (38/29/35 arch, 42/48/41 slice, 59/54/52 tasks bug-hits for fable-medium, haiku-xhigh, opus-high); regrades disagree on 11 of 574 flaw decisions.
  - 70 outputs are task-gate FAILs with no model call (squadron-197-tasks, squadron-917-tasks); they import as `gate_only`.
  - Every case tree holds saved reviews at its commit, so the sandbox rebuilds the repo without them. Three case commits are on no ref.
- **Left to the PM:** the matcher alias, the matcher check (walkthrough step 5) and the #373 arch comparison (step 6).

### Release 0.24.37

- **Contents:** a dispatch that leaves its design or tasks artifact without readable frontmatter fails the step (#385); #382 task group closed out.

### Release 0.24.36

- **Contents:** reviews get the guide's review-marked rule files (`general.md`) as well as the project's; `review.inject_conventions` defaults to false; guide rule files carry `steps`.

### Release 0.24.35

- **Contents:** slice 434 (recipe reviews in pipelines); document reviews get the whole document, a read record, code-impact checks and section coverage (#382); review blob stamps and slice, tasks and arch ingest (#374); ingest category and path fixes (#338); standalone review defaults (#378); benchmark sandbox, confinement, leak-scan and pause-answer fixes; Claude reviewers no longer load connector tools or project settings; review-marked rule files and `review.inject_conventions`.

## 20261119


**p6: devlog-4**
- branch-0:branch-0: PASS
- implement-1:cf-op-0: PASS
- implement-1:cf-op-1: PASS
- implement-1:cf-op-2: PASS
- implement-1:cf-op-3: PASS
- implement-1:dispatch-4: PASS
- implement-1:review-5: PASS (verdict: CONCERNS)
- implement-1:checkpoint-6: PASS
- implement-1:commit-7: PASS
- close-out:dispatch-0: PASS
- revise-code:dispatch-0: PASS
- revise-code:review-1: PASS (verdict: CONCERNS)
- revise-code:commit-2: PASS
- revise-code:dispatch-3: PASS
- revise-code:review-4: PASS (verdict: CONCERNS)
- revise-code:commit-5: PASS

### Slice 434: Recipe Reviews in Pipelines — Implementation Complete (Phase 6)

- Branch `434-slice.recipe-reviews-in-pipelines`, 11 commits; not merged or pushed. Gates: ruff, pyright 0 errors, full pytest pass (run by directory).
- Built: `recipes/` package (search, classification, runner, merge, record, shared flow); recipe reviews from the review action and `sq review code|slice|tasks|arch`; review frontmatter `aiRecipe`/`recipeComplete` and a "Recipe" stage table; `recipe_review` metrology records; `sq benchmark recall report --real-work`. Three recipes ship in `data/recipes/`.
- Walkthrough verified live on a temp fixture (steps 4, 5, 7 with OpenRouter): 6-stage recipe review FAIL on a seeded bug, revise loop to PASS, real-work row, failed-stage UNKNOWN exit 1.
- Decisions beyond the design (noted in the task file): a project with no stable metrology identity is a record-write failure, not a review failure; `sq review pr` refuses recipes (it hands over no save step); the executor threads a `recipe_sink` beside `usage_capture`; `run_comb_stage` split into typed `call_comb` plus the benchmark's document wrapper.
- Open: each comb call logs a parser WARNING ("no usable '## Summary' verdict") because comb output is decision lines; `sq runs` does not list `sq review --max` runs (941 scratch runs dir). Fixed on the way: `test_recipe.py`'s `COMMITTED` set was already failing on main (two recipe files added without updating it).
- Next: Phase 7 code review of the branch, then merge.

### Slice 434: Recipe Reviews in Pipelines — Tasks Complete (Phase 5)

- Tasks: `project-documents/user/tasks/434-tasks.recipe-reviews-in-pipelines.md` (23 tasks, 256 lines, effort 5/5). Not committed; no review run.
- Design gaps found against the code, written into the design by Task 1: eight benchmark recipe files stay (not six); `RECIPES_DIR` moves to `benchmark/recall/recipe_dirs.py`; the moved stage-config function takes the template hash (today's `live_stage_config` hardcodes `code`); `ReviewResult.recipe: RecipeReviewInfo` carries the recipe name, completeness and stage section to persistence; reviewer and "not combed" marks are a line in each finding's description; the save→record→abort flow lives once in `recipes/recipe_review.py`; `report --set` becomes optional with `--real-work`.
- The package is `recipes/` (design), not `review/recipe/` as the 20261118 entry said; recipes are searched project → built-in only.
- Task 23 runs live walkthrough steps 4, 5, 7; it needs `OPENROUTER_API_KEY` and Codex credentials.

## 20261118

### Slice 434: Recipe Reviews in Pipelines — Design Complete (Phase 4)

- Design: `project-documents/user/slices/434-slice.recipe-reviews-in-pipelines.md`; `cf validate design` passes. Not committed; no review run.
- A review model name is classified once as alias or recipe (`sq review`, pipeline pre-run check, review action). Recipes are searched project → user → built-in; the recipe model, comb call and decisions parser move from `benchmark/recall/` to `review/recipe/`.
- Stages run one at a time (concurrency is #372). Combs run in process on the real tree and need a diff. Pool recipes, judge templates and an explicit profile are refused.
- Verdict is `verdict_from_findings` over kept findings. An incomplete recipe (a failed reviewer or comb) cannot pass: nothing kept gives UNKNOWN and the review fails; kept CONCERN/FAIL findings give their verdict and the loop goes on.
- One `recipe_review` metrology record per review, from the CLI and the pipeline; `sq benchmark recall report --real-work` reads them.
- Shipped `review-model` defaults do not change; that stays with #369.
- Next: Phase 5 task breakdown.

### Release 0.24.34

- **Contents:** slice 430 `sq benchmark recall` (real-bug code-review recall: case files, hand-run import, recipe runs with cost bound and caps, labels, report), plus the gate-review fixes on it (non-finite cost limits refused, empty combs neither capped nor charged, UNKNOWN-verdict reviews recorded as config failures); `sol-r` alias (sol through OpenRouter); `/sq:monitor` no longer saves a session summary for paused or failed runs. Issues filed: #370, #371.


**p6: devlog-4**
- branch-0:branch-0: PASS
- implement-1:cf-op-0: PASS
- implement-1:cf-op-1: PASS
- implement-1:cf-op-2: PASS
- implement-1:cf-op-3: PASS
- implement-1:dispatch-4: PASS
- implement-1:review-5: PASS (verdict: FAIL)
- implement-1:checkpoint-6: PASS
- implement-1:commit-7: PASS
- close-out:dispatch-0: PASS
- revise-code:dispatch-0: PASS
- revise-code:review-1: FAIL
- revise-code:commit-2: PASS
- revise-code:dispatch-3: PASS
- revise-code:review-4: FAIL
- revise-code:commit-5: PASS

### Slice 430: Real-Bug Review Recall — Complete

- **Commits:** 04f4cff8 import; 30b05fc2 hit rule, scoring, report; 7af17ed2 comb template and `_stage`; 7c12f30e stage identity, runner, leak scan; 13f4932e run plan and loop; c5531b7a `run`; d3308861 `label`; 6ae85bbf docs; plus the closing commit (walkthrough, `--cwd` fix, status).
- **Delivered:** `sq benchmark recall` with `cases add/list`, `import`, `run`, `label`, `report` and the hidden `_stage`. The import loads 696 reviews, 480 combs and 51 run records, and the four passes plus overrides as 56 label records. On those records the report reproduces RESULTS.md section 1 (16/12/7/4 of 42; 13 of 39 without u103) and section 5 known kept (opus-high 14, luna-r 14, sol 10, sonnet-high 8). All 86 imported HIT labels pass the location gate, so no case needed `extra_locations`. Tests: 1,635 pass in `tests/benchmark/recall tests/benchmark/test_config_keys.py tests/cli`; ruff and pyright clean.
- **Walkthrough on the real store (steps 1–6):** four case sets at v1, import done, sections 1 and 4 reproduced, live `luna` and `luna-r` runs on the fixture (`no_leak_detected` and `confined`), plan-cap stop with exit 2, resume, `--retry-harness`, labelling. Real store now holds the 17 cases, the import and the `fixture` set's live entries, with a `person:claude-walkthrough` label on two fixture findings.
- **Decisions and surprises (all in the design):**
  - Only CONCERN/FAIL findings are scored. The design example's 7.8 findings/run is that count.
  - A live `effort_sent` is read from the output's `effort` field.
  - Codex `tools_given: null` imports as `unknown`.
  - `_stage` takes `--model` and `--diff`.
  - Plan-billed means the `openai-oauth` provider.
  - Found in step 5: the user's `config.toml` `cwd` key, seeded into the scrubbed home, sent `sq review code` outside the sandbox. The code kind now passes `--cwd .`.
- **For step 7 (PM):** it needs `--call-cost` (no live cost observed yet) as well as `--max-plan-calls 14`. Until a release ships the recall group, run it via `uv run sq` from the checkout.

## 20261117

### Release 0.24.33

- **Contents:** the 0.24.32 changes. 0.24.32's CI failed on 8 setup errors in `test_slice_pipeline_end_to_end.py`: its module-scoped `world` fixture ran before the function-scoped hermetic git config and had no git identity on the runner. The fixture now pins `GIT_CONFIG_GLOBAL` itself.

### Release 0.24.32

- **Contents:** benchmark slice cases (`sq benchmark slice-cases build`, slice-case `run`, pairwise `judge`, report tables); pipeline defaults from the review benchmark (haiku-xhigh review, fable-medium designs, opus-high architecture/tasks); alias set trimmed to a default plus one effort variant, with hy4, hy4-flash, minimax31-flash and terra added; review recall RESULTS sections 16–20; fixes #335 (grade review sees toml/yaml edits) and #330 (Codex fix step can write).

## 20261116

### Slice 430: Real-Bug Review Recall — Tasks Complete

- **Delivered:** `project-documents/user/tasks/430-tasks.real-bug-review-recall.md` (31 tasks, 245 lines, 16 commit markers). Order: records and store, case files and `cases add`, decisions parser, recipes, import, hit rule/scoring/report with the section 1 and 5 reproduction tests, then `_stage`, stage runner, `run`, `label`, docs.
- **Design gaps for Task 1 to write into the design:** recall payload models go in `metrology/recall_*_models.py` (`MetrologyRecord` never imports `benchmark/`); the lock is `BenchmarkLock.acquire(..., "recall", ...)`, not `bench_lock`; timeout refusal uses `check_review_timeout`; a recipe matches imported entries by alias and live entries by `entry_key`; overrides live in `user/reference/review-recall-overrides.yaml`; `commands/sq/benchmark.md` gets the recall subcommands; stale "PM to confirm" text removed.
- **Next:** PM approval, then Phase 6 on branch `430-slice.real-bug-review-recall`.

## 20261115

### Slice 430: Real-Bug Review Recall — Design Complete

- **Delivered:** `project-documents/user/slices/430-slice.real-bug-review-recall.md` (`cf validate design` PASS). `sq benchmark recall` group: `cases add/list`, `import`, `run`, `grade`, `label`, `report`. Four new store record types (`recall_case`, `recall_case_set`, `recall_stage`, `recall_label`).
- **Key decisions:** cases are committed YAML files, with bug files defaulting to the proof commit's non-test files. Combs run on each reviewer's output, never on a union, so comb records are reused across recipes. Fan-out is scored as a union and a pool as the member mean. Hit rule is a file-level location gate plus stored labels (person > import > agent); an unlabeled candidate is listed and not counted, and no model grades hits. Agent grading of real share is a separate `grade` command. The code-review input assembly moves out of the CLI so recall reviews use the `sq review code` path with tools. `HistoryFreeSandbox` gains `history_from` (head plus ancestry back to base). Bound/cap/exit 2/resume reuse 425's `ReviewBudget`; `--jobs` adds bounded concurrency. The first live recipe runs on the 14 non-squadron cases.
- **Checked while designing:** the committed grade files reproduce RESULTS.md section 1 exactly (bug-hits 16/12/7/4 of 42, 13/9/4/1 without u103, runs with a hit 14/12/7/4) and section 5 known-kept (opus-high 14, luna-r 14, sol 10, sonnet-high 8). 307 B1's graded hits cite `cutover_304_first_purchase.py`, which the case text does not list. That is why bug files default to the fix commit's files.
- **PM decisions (20261116):** D7 approved (recall sandbox holds head plus ancestry back to base; architecture amended). D11 approved (first live recipe is committed with the slice and run by the PM after it; plan criterion rewritten). D13 approved (`git show --name-only` on four squadron commits is outside the no-squadron-history rule). The plan's wrong "sections 10–13" citation was corrected to RESULTS.md section 5.



**p6: devlog-4**
- branch-0:branch-0: PASS
- implement-1:cf-op-0: PASS
- implement-1:cf-op-1: PASS
- implement-1:cf-op-2: PASS
- implement-1:cf-op-3: PASS
- implement-1:dispatch-4: PASS
- implement-1:review-5: PASS (verdict: CONCERNS)
- implement-1:checkpoint-6: PASS
- implement-1:commit-7: PASS
- close-out:dispatch-0: PASS
- revise-code:dispatch-0: PASS
- revise-code:review-1: PASS (verdict: CONCERNS)
- revise-code:commit-2: PASS
- revise-code:dispatch-3: PASS
- revise-code:review-4: PASS (verdict: CONCERNS)
- revise-code:commit-5: PASS

### Slice 426: Slice Cases — complete

- **Delivered:** `sq benchmark slice-cases build` (discovery over 403's `slice_ranges`, fork task text, two-sandbox qualification, case set, yield rows), `SliceCaseRunner` on 424's seam (cf registration in the scrubbed home, producer-only `P6`), `sq benchmark judge` (normalized diffs, sample-matched pairs, forfeits, over-size rule, bound, per-call cap, lock, resume) and the report's per-kind tables with a pairwise section (Bradley-Terry strengths, paired interval per config pair, counts). Extractions: `judge_pair`, `CfRegistration`, public artifact patterns; two config keys (`benchmark.judge_model`, `benchmark.judge_max_prompt_chars`); `/sq:benchmark` mirrors.
- **PM decision 20261115:** no task runs against squadron's history or calls a model. One suite run at slice 400's fork exceeded 400 s, a candidate needs three at its tip and 9 of the record's 15 slices pass the pre-sandbox checks, so the live build and replay were deleted and replaced by fixture end-to-end tests (Tasks 23, 26, 41). Task 23's earlier probe wrote real records to the user's store (`multiple_landings` for 172 and 305, `harness_error` for 400; a rerun overwrites it). Discovery over squadron's 15 recorded slices sorted them: 3 `multiple_landings` (172, 305, 940), 1 `branch_contains_merges` (422), 1 `no_tasks_at_fork` (402), 9 reach the sandboxes (400, 401, 403, 420, 421, 423, 424, 425, 946, 947); their case counts are not known.
- **End-to-end tests, fixture project `tests/benchmark/fixtures/slice_project/`** (uv project, 3 tests; history built by `slice_project_history`: a code slice 511 and a docs-only slice 512, both merge-landed). Real sandboxes, git, uv, pytest and, for replays, cf registration under the scrubbed home; no model is called.
  - Task 23, `test_slice_build_end_to_end.py` (5 tests): slice 511 qualifies (3 regression nodes, `start_sha` the fork, `reference_sha` the tip, task text = design then task file as of the fork), 512 is `no_code_change`, case set v1, a second build runs no suite and keeps v1, the yield row counts 2 candidates / 1 qualified / 1 `no_code_change`.
  - Task 26, `test_slice_pipeline_end_to_end.py` (replays): three configs through the real `SliceCaseRunner`; only the `sq run P6 511 --producer-only` call is scripted. Two commit (one the reference change, one breaking `test_sub`) with diffs against the fork, one commits nothing (`no_commit`, config absence); `cf project list` names are identical before and after. The fixture needed a `500-arch.*` file because `cf set arch 500` resolves against it; the registry check compares names only because other sessions move the slice column while the test runs. The leak scan reports a transcript with no tool calls as unavailable (harness absence), so the scripted transcript holds one harmless command.
  - Task 41, same file (grade, judge, report): reference `pass`, good replay pass, breaking replay fail (1 regression, `tests/test_calc.py::test_sub`); 6 pairs, the 3 with the silent replay are forfeits with no dispatcher call, the other 3 are judged (6 calls); the report has the `slice cases` table, the pairwise section, the reference line marked not ranked, `opus vs sol d +1.00 too few cases (1)` and the count line. Only the grading review and the judge's model are scripted.
  - Observation, not changed: a config with no graded replay has no table label, so the pairwise section labels it with its model name (`m-astra`) beside the other configs' aliases.
- **Task 10 spike:** a `BenchmarkSandbox` at slice 403's fork, the scrubbed home with `cf` and `node` linked, `CfRegistration(...).register(...)`, then under that environment: `cf set slice 403`, `cf set phase 6`, `cf build --json`, `sq run P6 403 --producer-only --dry-run`, `cf project list`. Every command exit 0 with `HOME` redirected; `cf init` wrote its registry to `<home>/.config/context-forge/projects.json`; the dry run listed `implement-1`. Corrections found: `CF_TOOLS` is `("cf", "node")` (cf is a node script), and `--producer-only` refuses a branch that does not parse as `{index}-slice.{name}`, so a detached tree gets `{index}-slice.` + `SLICE_BRANCH_SUFFIX` + the sandbox id; the extra tools are linked into an existing home. Leak-scan coverage: 424's protected roots (real home, checkout, installed package, uv cache) cover every real path of `cf`, `node` and the cf registry directory (all under the real home), and the scan over all five commands' output was clean. A `cf` installed outside the user's home would not be covered.
- **Defects and gaps found by implementing** (details in the design's last section): cf needs `node`; `--producer-only` needs a slice-named branch; `P6` has no frozen text to classify against; a slice case needs its leak-rule owner from the checkout's remote; the judge's cap is per call. The real 424 seam differs from the task text in names (`run`, not `invoke`; `requalify` returns a union; `AbsenceClass` is `harness`/`config`).
- **Gates:** `uv run ruff format --check .`, `ruff check .`, `pyright` clean. Full suite by directory: all pass except the two tests that fail on main before this slice (#336: the report golden's grader digest, `test_grade_ids [bumped grader version]`) and `tests/cli/test_review_pr.py::test_pr_review_no_longer_reports_persistence_unavailable`, which failed in one chunk and passes alone. Files over 300 lines added or changed by the slice: none new (`yield_report.py` was split into `yield_measured.py`; `keys.py`, `planning_docs.py` and `benchmark_grade.py` were over before; `tests/benchmark/slice_repos.py` is a test helper at 369).
- **Next:** 427.

### Release 0.24.31

- **Contents:** (0.24.29 and 0.24.30 were tagged but never published: CI's repo-wide `ruff check` failed on the archived review-recall scripts, now excluded, then two benchmark help tests failed under CI's forced colour, now read from the command.) slice 425 (grading and paired report) with its round-4 review fixes; slice 424; #325 (SDK API-error replies), #142 (review slice/tasks save by file name), #192 and its liveness follow-up (`sq runs list --json`), #320 (`/sq:monitor`).


**p6: devlog-4**
- branch-0:branch-0: PASS
- implement-1:cf-op-0: PASS
- implement-1:cf-op-1: PASS
- implement-1:cf-op-2: PASS
- implement-1:cf-op-3: PASS
- implement-1:dispatch-4: PASS
- implement-1:review-5: PASS (verdict: CONCERNS)
- implement-1:checkpoint-6: PASS
- implement-1:commit-7: PASS
- close-out:dispatch-0: PASS
- revise-code:dispatch-0: PASS
- revise-code:review-1: PASS (verdict: FAIL)
- revise-code:commit-2: PASS
- revise-code:dispatch-3: PASS
- revise-code:review-4: PASS (verdict: FAIL)
- revise-code:commit-5: PASS

### Slice 425: Grading and Paired Report — Complete

- **Delivered:** `sq benchmark grade` (planned bound, run cap with exit 2, lock, resume, `--retry-harness`, `--keep`, `--review-model`), `sq benchmark report [--json]` and the `/sq:benchmark` grade and report mirrors; `PythonGradingAdapter` (hidden-test injection as sibling modules, tool-config restoration by section, dependency-change reinstall, test-edit and suppression counts); the fixed grading review with its noise floor; the paired bootstrap and measured sample-count estimate (`paired_stats.py`); the measured line in `sq benchmark yield`. Branch `425-slice.grading-and-paired-report`; `ContentSidecars`, `measure_snapshot` and `is_within_floor(float)` were generalized on the way (D11–D13).
- **Task 31 live result:** reference of `2101361510f4` (`case-85c975f100d51ec1`) passed: hidden 1/1, regressions 0, `reinstalled` false, injected `tests/providers/test_sqhidden_test_capabilities.py`. Two live failures were fixed with tests (the failed-reference detail did not name ids; the baseline node ids must keep collection order, not sorted).
- **Walkthrough (one case; squadron qualified 1 of 95):** 10 replay records over two benchmarks (opus/sol k=3; opus-high/opus-medium k=2, three of its replays rerun after leaks). Reference `pass`; every committed, non-leaked opus replay `pass`; `sol` made no commit (#330). The report printed all sections with n and k, the unmeasured-reviewer flag and `too few cases (1)`; the cap stopped after one review with exit 2 and resumed over the stored grades; the kept tree held the hidden test beside the producer's and no `pyproject.toml` change. Full steps in the slice design.
- **Measured estimate:** not producible: five included cases are needed and one exists. Its live check is #333; yield shows no measured line until then.
- **Defects found by the walkthrough, fixed with tests:** (1) the SDK sent the Claude Code preset even with `no_tools`, so models wrote tool calls as text and the grading review returned nothing (`review_failed`, most reviews); (2) the `code` template's "confirm the working directory" still led haiku and sonnet to write tool markup; a `NO_TOOLS_NOTICE` is appended to no-tools reviews, after which 4 of 4 haiku-xhigh reviews succeeded (about half before). Both also change `sq review --no-tools` (CHANGELOG); (3) a failed grading review logged no cause: it now logs the first 1500 characters of the model's output; (4) `yield_report._needed_at` fell back silently to the largest projected k; it raises now.
- **Surprises:** `ruff format` run on the whole repository rewrites ten unrelated scripts under `project-documents/user/reference/review-recall-results/`; format `src` and `tests` only. The first 600 s foreground limit moves long grades to the background; a grade is minutes per subject (sandbox build and install). Squadron's own history is a poor case source: opus replays leaked the checkout in 4 of 10 runs (harness absence, rerun with `sq benchmark run --retry-harness`). `.venv is out of sync with uv.lock` in a sandbox's snapshot environment check leaves the type total "not measured" (400's check).
- **Gates:** `uv run ruff format --check src tests`, `ruff check`, `pyright` clean; full suite 10835 passed, 6 skipped. `grade_models.py` (308), `python_injection.py` (302) and `benchmark_grade.py` (313) are slightly over ~300 lines.
- **Code review (CONCERNS) answered:** a failed grading review is charged to the run cap (its reported cost, else the per-review figure); a git timeout reading a tree is `reference_unreadable`; the review's rules come from the start commit, not the producer's edit; regression and producer-new counts treat an unreported id as `not_run`; the three "minimum 2" constants collapsed onto `REVIEW_FLOOR_RUNS_MINIMUM`, `MIN_SAMPLES_FOR_VARIANCE` and a new `MIN_COMPARED_CONFIGS` (one was compared against the wrong quantity); the no-tools notice is built inside `assemble_system_prompt`; a producer-deleted `pyproject.toml` stays deleted instead of becoming a partial file. LF endings of restored files deferred to #334.
- **Code review round 2 (CONCERNS) answered:** the report reads this benchmark's own estimate (`estimate_for`), not the newest one for the case set; a sample recorded twice for one config is an error, not an overwrite; a failed review's spend is on the grade record as well as the budget; non-UTF-8 bytes in a producer's `pyproject.toml` are `producer_env_unresolvable` and in a producer's test file or conftest record no clash; the `type: ignore[no-untyped-def]` comments on this slice's test helpers are replaced by annotations; `read_review_floor_runs` (unused) removed; one `_profile_and_effort` formats a config name for the report and the yield line; estimate pairs with no report row are named readably; `GRADER_VERSION` moved to `grade_models` so the planner no longer imports the executor; `BenchmarkSandbox.reinstall()` returns nothing (nothing used the identity; the grade records `reinstalled`).
- **Next:** 426 (slice cases), which registers its case-kind table in `report_tables.py`; 427 changes `review_flag` alone.

## 20261114


**p6: devlog-4**
- branch-0:branch-0: PASS
- implement-1:cf-op-0: PASS
- implement-1:cf-op-1: PASS
- implement-1:cf-op-2: PASS
- implement-1:cf-op-3: PASS
- implement-1:dispatch-4: PASS
- implement-1:review-5: PASS (verdict: FAIL)
- implement-1:checkpoint-6: PASS
- implement-1:commit-7: PASS
- close-out:dispatch-0: PASS
- revise-code:dispatch-0: PASS
- revise-code:review-1: PASS (verdict: CONCERNS)
- revise-code:commit-2: PASS
- revise-code:dispatch-3: PASS
- revise-code:review-4: PASS (verdict: CONCERNS)
- revise-code:commit-5: PASS

### Slice 424: Producer-Only Replay Runner — Complete

- **Delivered:** `sq run <pipeline> <slice> --producer-only` (also `--prompt-only`, and `/sq:run`); the `ProducerStep` capability on the phase and fix steps; SDK in-dispatch cost enforcement (`max_budget_usd`, `error_max_budget_usd` → `cost_cap`); `BenchmarkRun` / `ImplementationReplay` records with content-addressed diff sidecars; per-profile `TranscriptSource`s (Claude Code, Codex) and the leak scan; `FixCaseRunner`, `replay_one`, the benchmark runner (lock, bound, caps, resume, interruption sweep, `--retry-harness`); `sq benchmark run` and `sq benchmark replay-show`, mirrored in `/sq:benchmark`. Nothing here grades (425).
- **Branch** `424-slice.producer-only-replay-runner`, commits `c53814c5` … `f70d0d4c`, closing commit after them.
- **Issues:** #329 (in-dispatch cost enforcement for Codex and OpenAI-compatible runs, filed in Task 2); #330 (the `fix` step's dispatch is not write-required, so a Codex `fix` run is read-only); #331 (`--keep` sandboxes are swept by the next benchmark command).
- **Transcript spike answers:** see the Task 13 entry below: both runtimes write their transcript into the scrubbed home; layouts and entry types are recorded there and in `tests/benchmark/fixtures/transcripts/`. The scan does not use `turns`; zero extracted tool calls is `scan_unavailable`.
- **Verification (real runs, squadron's own `fix-squadron` set):** producer-only on a scratch slice: one implementation commit, run state `cf-op ×4, dispatch, commit`, no review, no merge; the three refusals; both cap refusals; `opus` replay `committed` ($0.50, 4-file diff, `no_leak_detected`); run cap `partial` exit 2 then resume to `complete`; a SIGKILLed run reported `interrupted`, swept its orphaned sandbox and resumed; the kept transcript's distinct `tool_use` count equals the record's `tool calls seen`. Gates: pyright 0 errors, 10351+ tests pass; `ruff format --check` and `ruff check` fail only in `project-documents/user/reference/review-recall-results/` (already on `main`).
- **Surprises:**
  - The sandbox tree is a detached HEAD and `fix` refuses one, so every real replay ended `frozen_text_mismatch` until `BenchmarkSandbox.checkout_branch` put the tree on a branch at the start commit (the tree stays history-free). The unit tests with doubles could not see it.
  - The harness runs the `sq` on `PATH`; a released `sq` without `--producer-only` makes every replay `no_run_state`. The record's detail names the missing option.
  - `unpriced_replays` was carried across invocations, so `--retry-harness` left deleted records counted; it is now counted from the stored records.
  - The global `ruff` on PATH (0.17) formats differently from the project's pinned 0.15; use `uv run ruff`.
  - `sol` (Codex) ends `no_commit` until #330 is fixed, so a benchmark that includes it measures that bug.
- **Design changes:** the producer environment is `sandbox.producer_env(profile)` passed to an invoker that replaces the child's environment; `scan(source, home, rules)`; the replay enums live in `metrology/benchmark_replay_enums.py`; `bench_caps.py` was not needed (the caps are in `bench_plan.py`). The slice design lists the final modules.
- **Review fixes (verdict FAIL answered):** spend persisted after each replay; lock written before it is linked; leak scan sees `timeout`/`nice`/`xargs`/`eval`/backtick commands; `--keep` warning says copies; auth reminder at each profile's first `no_run_state`; load test takes the cap from the built options; `ReplaySandbox` protocol; instruction-file symlinks that dangle or leave the tree are skipped with a WARNING. `max_budget_usd` exists in the SDK at the declared minimum, so that finding changed nothing. Deferred: #332 (benchmark tests' type ignores), #297 (no bound before dispatch).
- **Review fixes, round 2 (CONCERNS answered):** JSONL split on `\n` only; flock guard around lock take-over; no silent SDK profile; the case-kind seam now owns classification and the record's pipeline and step names (`ReplayFields`); instruction files that cannot be hashed carry a marker; `build_production_services` split; one copy of the action helpers; typed test doubles; `MetrologyStore.delete_record`; only the `squadron` package directory is protected. The producer timeout stays deferred to #297.
- **Next:** 425 (grader and paired report). Before a Codex benchmark: #330.

### Slice 424 Task 13: transcript spike

One-step `dispatch` runs per profile in a scrubbed home (`ScrubbedEnvironment` with the profile's credential grant), home kept. Both runtimes wrote their transcript into the redirected home, so the D6 gate holds. Fixtures: `tests/benchmark/fixtures/transcripts/<profile>/`, layout kept, message text replaced by `scrubbed`, tool names and path/command inputs kept, home rewritten to `/home/user`.

- **`sdk`** (alias `haiku`; Claude Code 2.1.319, claude-agent-sdk 0.2.179, `entrypoint: sdk-py`)
  - Files: `<home>/.claude/projects/<cwd with / as ->/<session>.jsonl`; a subagent run adds `<session>/subagents/agent-<id>.jsonl` (entries `isSidechain: true`). Paths in tool inputs are realpaths (`/private/tmp/...` on macOS).
  - Entry types: `queue-operation`, `user`, `attachment`, `atis-latch`, `api-request-shape`, `api-request-blob`, `api-request`, `last-prompt`, `ai-title`, `tools-used`, `assistant`, `cost-state`.
  - Tool call: `type: assistant`, `message.content[]` block `{type: "tool_use", id, name, input, caller}`. `Read` input `{file_path}`; `Bash` input `{command, description}`; `Agent` input `{description, prompt, subagent_type}`. The subagent file's `Read` call is a `tool_use` block in an `assistant` entry like any other.
  - `turns` in the run state's usage record: 3 for a `Read` + `Bash` run, 3 for the subagent run (informational).
- **`openai-oauth`** (alias `luna`; Codex `cli_version` 0.160.0; the `codex` on PATH reports 0.163.0)
  - File: `<home>/.codex/sessions/YYYY/MM/DD/rollout-<timestamp>-<uuid>.jsonl`; entries `{timestamp, ordinal, type, payload}`.
  - Entry types (`type` / `payload.type`): `session_meta`, `turn_context`, `world_state`, `event_msg` (`task_started`, `item_completed`, `token_count`, `task_complete`), `response_item` (`message`, `custom_tool_call`, `custom_tool_call_output`), `token_usage_record`.
  - Tool call: `type: response_item`, `payload.type: custom_tool_call`, `payload.name: exec`, `payload.input` a JavaScript snippet such as `const r = await tools.exec_command({cmd:"ls", max_output_tokens:2000});`. There is no `command` field: the command is the `cmd:"…"` string inside that source text, so the parser must read it from there. This run issued two `custom_tool_call` items (`cat hello.txt`, `ls`) and no file tool.
  - `turns` in the run state's usage record: 1 although the transcript holds two tool calls, so `turns` cannot corroborate extraction (PM decision: the scan does not use it).
- Scratch homes under `/tmp/sq424/spike-root` hold copied credentials and are deleted after capture; scripts are in `/tmp/sq424/`.

## 20261113


**p6: devlog-4**
- branch-0:branch-0: PASS
- implement-1:cf-op-0: PASS
- implement-1:cf-op-1: PASS
- implement-1:cf-op-2: PASS
- implement-1:cf-op-3: PASS
- implement-1:dispatch-4: PASS
- implement-1:review-5: PASS (verdict: CONCERNS)
- implement-1:checkpoint-6: PASS
- implement-1:commit-7: PASS
- close-out:dispatch-0: PASS
- revise-code:dispatch-0: PASS
- revise-code:review-1: PASS (verdict: CONCERNS)
- revise-code:commit-2: PASS
- revise-code:dispatch-3: PASS
- revise-code:review-4: PASS (verdict: CONCERNS)
- revise-code:commit-5: PASS

### Slice 423: Fix Pipeline — Complete

- **Commits** (branch `423-slice.fix-pipeline`): e80c22bb issue ref and frozen-file source; dd4a065c fix report checks; 5968ba6e fix commit plan and `CommitAction` for `fix`; fbb10293 dispatch prompt fallback accepts any `build_context` result; 400851dd fix prompt; 40468fab `fix-context` action and load test; da620cc7 `fix` step and `fix.yaml`, executor-level tests; 71b28ccf hidden `sq _fix-prompt` and `sq _commit --subject fix`; 6b65a83b prompt-only rendering, `run.md`, parity tests; 839adf57 docs and CHANGELOG; 64a2ef03 fetched issue source; then the verification fix and closing commit.
- **Delivered:** `sq run fix <issue>`: `fix-context → dispatch → commit`; issue from the code host (every comment, no cutoff) or a frozen `issue-file`; `commit-to: target|current`; the agent's JSON report is checked before anything is staged; refusals are `fix_report` failures or run-ending git errors. Full suite, pyright (0 errors) and ruff on `src`/`tests` pass.
- **Walkthrough (real runs, issue #316 in scratch clones):** frozen text, `commit-to: current`, `gh`/`cf` stand-ins on `PATH`: one `fix:` commit, state shows `issue_source: file` and the file's sha256. Cost cap: `failure_kind: cost_cap`, no commit. Fetched, target mode, cf-registered clone: one `fix:` commit with `Fixes #316`, `issue_source: github`; the new test fails at the parent and passes at the commit; the reported gates pass. The clones and the cf project are removed.
- **Surprises:**
  - The walkthrough caught squadron calling `cf get --json` at the start of every run (`execute_pipeline` read the project name even with no cf-using step), so the fix pipeline was not cf-free. Fixed: it reads it only when a step needs cf. The first tripwire test missed it because it passed `_project` itself.
  - A step's earlier results are keyed `{action_type}-{index}` while it runs and `{step}:{action_type}-{index}` after it completes; `results_for_step` only sees the second form. New `results_in_current_step` reads the first (`fix_commit`).
  - The design said `fix-context` outputs `context` for the dispatch; the dispatch fallback needs `operation: build_context` and `stdout`, from any action type (`_resolve_prompt` no longer requires `cf-op`).
  - `StepTypeName.FIX` was added with `FixStepType` (Task 10), not in Task 2: the registry-drift test fails while a name has no step type.
  - `sq run --dry-run` prints `fix-0 (fix)` only, as for every non-container step; the three actions show under `--prompt-only`. The design and tasks also named `sq runs show`, which does not exist (`sq runs list`, `sq run --status`, the state file).
  - The #316 fix's new test fails at the parent through a `TypeError` on a new keyword argument rather than through the symptom, so the pipeline's "failed before the change" check proves the test fails, not why.
  - `ruff check`/`ruff format --check` with no path flag 32 lint errors and 122 unformatted files in `project-documents/.../review-recall-results/` scripts, which are on `main`; `src` and `tests` are clean.
  - `.github/workflows/ci.yml` runs plain `uv run pytest` on push and PR to `main` with no exclusion, so `tests/load` is gated.
- **Pending:** manual check for the Project Manager: `/sq:run fix <n>` in an interactive Claude Code session on a clean target (expects the step 2 refusals under the same conditions, and on success a commit through `sq _commit --subject fix`). Running `fix` under 421's `ScrubbedEnvironment` waits on slice 421 (issue #296). `blocked` has no resume path by design.
- **Issues filed:** none.

## 20261112

### Release 0.24.28

- **Contents:** resuming a planning-plan item no longer flags an unimplemented dependency (#298); a planning pipeline started off the target stops before it spends (#277); the findings-addressed judge's spend is counted and `sq review resolve` prints it (#294); `allowed_tools: []` guarded on review and summary steps (#306). The 42-minute `real_history` tests are out of the default run (nightly job tracked in #319).

## 20261111

### Release 0.24.27

- **Contents:** slice 422 (fix-case qualification and yield report; squadron's yield was too low to separate configurations, 423–427 not recommended); `branch: merge` squashes a slice branch to one commit before merging; patch-recorder exception comments (#315, #316, #317 filed from the 422 review).

**p6: devlog-4**
- branch-0:branch-0: PASS
- implement-1:cf-op-0: PASS
- implement-1:cf-op-1: PASS
- implement-1:cf-op-2: PASS
- implement-1:cf-op-3: PASS
- implement-1:dispatch-4: PASS
- implement-1:review-5: PASS (verdict: CONCERNS)
- implement-1:checkpoint-6: PASS
- implement-1:commit-7: PASS
- close-out:dispatch-0: PASS
- revise-code:dispatch-0: PASS
- revise-code:review-1: PASS (verdict: CONCERNS)
- revise-code:commit-2: PASS
- revise-code:dispatch-3: PASS
- revise-code:review-4: PASS (verdict: CONCERNS)
- revise-code:commit-5: PASS

## 20261110

### Release 0.24.26

- **Contents:** code-review PASS capped when most of the diff went unseen (#309) or a large diff got too few tool calls (#311, ask 2 still open); `Evidence:` line in review artifacts; benchmark sandbox copies carried logins instead of symlinking (#301).

## 20261109

### Release 0.24.25

- **Contents:** `read_file` accepts `path` restated as single-entry `paths` (#310); Claude subscription token passed into sdk benchmark sandboxes; claude-agent-sdk 0.2.179.

## 20261108

### Slice 422: Correction and outcome

- **Correction:** the D7 exemption covered only `_load_env_file`. `tests/conftest.py` has two more autouse fixtures that patch project code in every test (`DispatchBranchWorkAction._count_work` and `BlockedTasksAction._read_markers`, standing in for git and the task files). Most of the 546 `patches_project_code` verdicts, and the deciding targets in the Task 29 pins, come from those, not from the tests' own patches.
- **Re-measurement (uncommitted experiment, not kept):** exempting all three fixtures and re-judging the 10 most recent `no_qualifying_hidden_test` candidates under rule version 3 qualified 0 of 10 (35m48s). Project-wide `patches_project_code` fell 546 → 456 and `reaches_past_boundary` rose 2 → 92: squadron's tests call internals, which the fairness design rejects.
- **Outcome:** fix-case yield on squadron is not enough to separate configs (PM kill rule: fewer than 3 of 10). The exemption edits were not committed because the Task 29 pins would then fail under rule version 3. Slices 423–427 as planned are not started and not recommended. Existing `sq replay` (design and tasks) and `sq stats producers` answer the model-comparison questions for those phases.
- **Order decision above** (pool across projects, or 426 earlier) is superseded by this outcome.

### Slice 422: Real-commit verdicts (Task 29)

- **Full run (once):** `sq benchmark fix-cases build --set fix-squadron` over all 94 closing commits: 1 qualified (21013615, `case-85c975f100d51ec1`), 70 rejected, 23 `harness_error` (20 of them `submodule replay is not supported`, 1 trace timeout). Hidden verdicts: 553 `patches_project_code`, 3 `reaches_past_boundary`, 1 qualified. Squadron alone reads n=1, MDD 1.14, "not enough (need >= 33 cases)".
- **D7 exemption:** squadron's autouse `tests/conftest.py` fixture patches `squadron.cli.app._load_env_file` (since 3ea67555); it is exempted as environment isolation (`ENVIRONMENT_ISOLATION_PATCH_TARGETS`, rule version 2).
- **Pins:** ebd45f3f, 9fc4fc1c and d6535d62 are rejected for patching project code (deciding targets `BlockedTasksAction._read_markers`, `run._apply_param_overrides`, `run.load_pipeline`); 21013615 qualifies with its hidden test failing by assertion at the parent; c45d28e9 is rejected `reaches_past_boundary` at `one_shot_dispatch_with_telemetry`.
- **No instance in the 94 records:** (a) crash fix (`project_exception`), (b) `uses_symbol_added_by_fix`, (d) qualified CLI test (`CliRunner`). Fixture projects cover them.
- **Measured:** the three-commit patch pins took 9m32s; the two example pins took 33m16s (same machine, later in the session).
- **Scope change:** Tasks 29 (steps 3–4) and 30 no longer rerun the whole history; the design walkthrough follows.

### Slice 422: Verification walkthrough (Task 30)

- **Step 1:** the design's grep finds 96 closing lines; the store holds 94 records (3 are `multiple_issues_closed`, so the counts agree within the design's tolerance).
- **Steps 2 and 3:** `show` on 13e8381a (every hidden test `patches_project_code`) and on `case-85c975f100d51ec1`. The frozen text of the case contains issue #171's body; the issue has no comments, so the committer-date cutoff excluded nothing.
- **Step 4:** reran three commits, not all 94 (5.8 s): 21013615 and 13e8381a print `reused`, d4850abc repeats `merge_commit`; the case set stayed `fix-squadron` v1. The design's "every line says `reused`" is not met (Context Summary gap 5): candidates rejected before the sandbox stage repeat their reason.
- **Step 5:** the first other uv project with a `uv.lock` and a GitHub remote in `cf project list` order is context-visualizer. It has 1 closing commit and was built whole (3.5 s): 1 candidate, 0 qualified, `harness_error` (its start commit declares submodules, which the sandbox does not replay). Squadron n=1 of 94 (MDD 1.14), context-visualizer none, pooled n=1 of 95: all "not enough (need >= 33 cases)".
- **Order decision implied (design line 28):** the qualified count cannot separate two configs, so 423 → 424 → 425 does not stand as is; fix cases are pooled across cf projects, or 426's case building moves ahead of 424. The data do not choose between the two. Where the yield goes is corrected in "Correction and outcome" below; the `patches_project_code` count here is mostly squadron's autouse conftest fixtures. 21 of the 24 `harness_error` records across both projects are the submodule limitation of the history-free sandbox.
- **Step 6:** `yield --json` lists `fix-squadron` v1; the step 4 rerun created no new version.

### Slice 422: Final validation (Task 31)

- **Validation:** ruff format and check clean, pyright 0 errors, full suite 9547 passed, 6 skipped (11m40s; the real-commit pins file was excluded from that run and passed separately: 4 passed in 9m32s, 2 passed in 33m16s).
- **File size:** `metrology/benchmark_models.py` grew from 215 to 339 lines. It is 39 imports wide, so it stays unsplit; `github_cli.py` and `keys.py` were already over ~300 before this slice.
- **Deviations from the approved Success Criteria and Walkthrough (gaps 4 and 5):** the Project Manager bounded the walkthrough. The full history is built once; step 4 reruns three commits and prints `reused` only for those that reached the sandbox; step 5 reads context-visualizer whole (1 commit). The design's Verification Walkthrough and implementation-order line were edited to match at the Project Manager's direction.
- **Next:** 423. The order decision above (pool across projects, or 426 earlier) needs the Project Manager before 424.

## 20261107

### Release 0.24.24

- **Contents:** slice 421 (benchmark sandbox and case record), `sq runs list --json` and run working directory (#303), `pipeline.on_pause_command` (#302), tool-less `allowed_tools: []` dispatch on SDK models (#299).

## 20261106


**p6: devlog-4**
- branch-0:branch-0: PASS
- implement-1:cf-op-0: PASS
- implement-1:cf-op-1: PASS
- implement-1:cf-op-2: PASS
- implement-1:cf-op-3: PASS
- implement-1:dispatch-4: PASS
- implement-1:review-5: PASS (verdict: CONCERNS)
- implement-1:checkpoint-6: PASS
- implement-1:commit-7: PASS
- close-out:dispatch-0: PASS
- revise-code:dispatch-0: PASS
- revise-code:review-1: PASS (verdict: CONCERNS)
- revise-code:commit-2: PASS
- revise-code:dispatch-3: PASS
- revise-code:review-4: PASS (verdict: PASS)
- revise-code:commit-5: PASS

### Slice 421: Benchmark Sandbox and Case Record — Implementation Complete

- **Auth check (Task 9), run with this branch's `sq` (`.venv/bin/sq`):** `openai-oauth` (alias `luna`): **yes**. `sdk` (alias `sonnet`): **no**, `Not logged in · Please run /login`. No carried symlink was replaced. Aliases `haiku` and `luna` were used instead of the first listed alias per profile (`fable`, `astra`) to keep probe cost low; the answer is per profile.
- **Why `sdk` is a no:** `~/.claude/.credentials.json` does not exist on this machine (macOS); Claude Code keeps its login in the Keychain, so the carryover file in `auth_carryover.py` has nothing to link. The same probe unscrubbed answers `ok`. **PM decision needed before 422 starts:** how `sdk` producers get auth in a scrubbed home (Keychain access, an API-key profile, or openai-oauth only).
- **Replay baseline (Task 10):** `tests/replay tests/cli/test_replay_run.py` = 191 passed before the `HistoryFreeSandbox` extraction; 197 after (6 new tests, no existing test modified).
- **Design addition (Task 22):** `run_suite` passes `--continue-on-collection-errors`; without it one broken module makes pytest stop before running any test, and `all_tests()` would return only the collection error. Exit codes other than 0, 1, 4, 5 raise `SuiteRunError`.
- **Walkthrough (Task 28), `REV=69550e3e` (`v0.20.0`):** step 2 `lockfile_sha256` `3e75a85f…` matches `git show ${REV}:uv.lock | shasum -a 256` and the kept tree/home/out paths existed (write `${REV}:uv.lock`: zsh reads `$REV:u` as an uppercase modifier). Step 3 passes (9). Step 4 `--suite`: `failed=6, passed=5748, skipped=8`, all six `assertion_failure` (cf-schema and PR-fixture tests that need `cf`, which is not on the scrubbed PATH); `--node` with one printed id: exactly one result. Step 5 `test_stale_lock_fails` and the no-lockfile case pass. Step 6 passes (12). Step 7: a plain run leaves nothing under `~/.config/squadron/benchmark/`; a run killed 1 s in left a tree and lock, and the next run swept them with a WARNING; a `--keep` sandbox was swept the same way.
- **`sq replay run` manual check (Task 28):** `sq replay run --phase tasks --slice 400 --config luna --reviewer luna --max-revisions 1 --yes` ran to completion (`luna: accepted rounds 2 $0.0033`, exit 0, 1 record written, no sandbox left under `~/.config/squadron/replays/`), so the extraction and the unchanged `sweep_orphans` call behave as before.
- **Final validation (Task 29):** full suite 9029 passed, 5 skipped; ruff check and pyright (zero errors) clean; every new source file under 300 lines. `sq benchmark sandbox` and `sq benchmark auth-check` are CLI-only (no slash command until 422).
- **Resolved (PM decision, 2026-11-07):** `sdk` producers authenticate in the scrub with a Claude subscription token, not an API key. `claude setup-token` makes it; put `CLAUDE_CODE_OAUTH_TOKEN` in `.env` (or the harness environment). The `sdk` profile grants that variable into the sandbox when it is set (`AUTH_OPTIONAL_VARIABLES`). `sq benchmark auth-check --model haiku --model luna`: both **yes**. Without the token, `sdk` on macOS still answers no.
- **Next:** slice 422 (fix-case qualification).
- **Note:** `ProcessRunner.run` gained `replace_env` (Task 3): `env=` alone merged over `os.environ`.

### Slice 427: Task Breakdown Complete

- **Delivered:** `427-tasks.reviewer-recall.md`: 40 tasks, test-with ordering, 22 commit markers, 308 lines.
- **Order:** design corrections; config keys, operator table, edit engine and the Python adapter (need nothing from 421–425); the precondition gate (`BLOCKED:` while 421–425 are unimplemented); records and store; fixtures, verification, planting and build; the shared case materializer and `build`/`show`; a live build; matcher and statistics; runner and `run`; report, `latest_recall_for` and `review_flag`; slash commands; walkthrough; final validation.
- **Design gaps found (Task 1 writes them into the design):** `ReviewerRef` has no `rules_hash` after 425; `review_tree_diff` raises `ReviewFailed`; `RecallAdapter` needs `is_source_path`; `edit_span` columns are UTF-8 byte offsets; "diff lines" is added plus removed from `--numstat`; `run` and `show` need one shared materializer; recall models and store go in new modules; `review_flag` gets a `records` parameter because it has no store today (one call-site change in 425's report); interval seeds use sha256.
- **Noted:** 421–425 are not implemented, so Task 10 stops with `BLOCKED:` there; Tasks 2–9 do not wait. A live build that keeps no case files an issue and does not block the pure matcher and statistics tasks.
- **Next:** Project Manager approval, then Phase 6 implementation after 425.

### Slice 426: Task Breakdown Complete

- **Delivered:** `426-tasks.slice-cases.md`: 40 tasks, test-with ordering, 21 commit markers, 343 lines.
- **Order:** design corrections; `judge_pair`, `CfRegistration`, public artifact patterns and two config keys (need nothing from 421–425); the precondition gate (`BLOCKED:` while 421–425 are unimplemented); `with_tools` and the cf spike (`BLOCKED:` on a no); records and store; fixtures, `normalize`, discovery, fork task text, no-code check; qualification in three steps, build, `slice-cases build`, yield rows, live build; `SliceCaseRunner`, requalify routing, live replay; pairing, forfeits, prompt, over-size, judge loop, plan, bound and cap, `judge` command; per-kind report, pairwise reduction and rendering, mixed-kind test; slash commands; walkthrough; final validation.
- **Design gaps found (Task 1 writes them into the design):** `judge_pair` needs an `on_call` counter to keep `JudgeSummary.calls`; `plan_file_for` reads a working tree, so the fork's slice plans are written to a temp dir (D3); task files sort by numeric suffix, not name; `CfRegistration` needs a `registered` flag and its own error so `ReplaySandbox` cleanup is unchanged.
- **Noted:** 421–425 are not implemented, so Task 6 stops with `BLOCKED:` there; Tasks 2–5 do not wait.
- **Next:** Project Manager approval, then Phase 6 implementation after 425.

### Slice 425: Task Breakdown Complete

- **Delivered:** `425-tasks.grading-and-paired-report.md`: 47 tasks, test-with ordering, 25 commit markers.
- **Order:** `is_within_floor(float)` and `measure_snapshot` (need nothing from 421–424); the precondition gate (420, 421, 422, 424 implemented, else `BLOCKED:`); `ContentSidecars`, config keys, models, records, ids, store; `GradingAdapter` and real-commit fixture trees, then restoration, deps-changed, test edits, suppressions, injection and clashes; the grading review and its floor; `grade_one` in four steps plus the reference path and a per-`GradeAbsence` test; a live reference grade; `paired_stats` and the sample-count estimate; plan, bound, runner, resume and a killed-process test; report model and sections; `sq benchmark grade` and `report`; the yield line; `/sq:benchmark`; walkthrough; final validation.
- **Design gaps found (handled in the Context Summary, design not edited until Task 47):** `measure_snapshot` needs a `files` parameter (`take_snapshot_at` passes `exported.files`; the grader uses `resolve_files`); `audit_variance._stat` is private, so Task 22 makes it public instead of copying it; `benchmark.review_timeout_s` has no stated default, so it is declared with none and `grade` refuses naming it; new records and store methods may need `grade_models.py` / `grade_store.py` to keep the shared modules under ~300 lines.
- **Noted:** 421–424 are not implemented, so Task 4 stops with `BLOCKED:` there; Tasks 2–3 do not wait. Task 31 (live reference grade) and the walkthrough carry `BLOCKED:` conditions for a missing case or reviewer alias.
- **Next:** Project Manager approval, then Phase 6 implementation after 424.

### Slice 424: Task Breakdown Complete

- **Delivered:** `424-tasks.producer-only-replay-runner.md`: 37 tasks, test-with ordering, commit markers after each group.
- **Order:** the D9 follow-up issue; producer-only (protocol, phase config, definition transform, run state and flag, fresh and dry runs, prompt-only, executor check on `P6`) and the SDK `max_budget_usd` cap with its load test, none of which need 421–423; then the precondition gate (421–423 implemented, else `BLOCKED:`); the `fix` step's producer config; the transcript spike (a runtime that writes no transcript into the scrubbed home is `BLOCKED:`); records and sidecars; transcript sources and leak rules; identity, caps, bound and planning refusals; `FixCaseRunner`, outcome classification, `replay_one`; the runner with a killed-process test; `sq benchmark run` and `replay-show`; `/sq:benchmark`; walkthrough; final validation.
- **Design gaps found (handled in the Context Summary, design not edited):** `run.py` is ~1560 lines, so producer-only CLI logic goes in `run_producer_only.py`; the resume transform is applied once in `_load_run_definition`; `--producer-only` is also refused with `--explain`, `--validate`, `--status`, `--step-done`, `--next`; `branch: enter` is not run, so a preflight refuses a code-committing producer off its slice branch before any dispatch; the design's `sq run slice` is not a built-in, so `P456` is the multi-producer case; `RunState.producer_only` follows the `replay` field's plumbing.
- **Noted:** Task 11 stops with `BLOCKED:` until 421–423 are implemented; Tasks 1–10 do not wait. Task 2 files one GitHub issue (Codex/OpenAI-compatible in-dispatch cost enforcement), as D9 requires.
- **Next:** Project Manager approval, then Phase 6 implementation.

### Slice 423: Task Breakdown Complete

- **Delivered:** `423-tasks.fix-pipeline.md`: 16 tasks, test-with ordering, commit markers after each group.
- **Order:** shared names and enum entries; issue ref and frozen-file source; fix report; fix commit plan and `CommitAction` FIX subject; dispatch prompt fallback; prompt file; `FixContextAction` with a load test; `FixStepType` and `fix.yaml`; executor-level test; hidden commands (`sq _fix-prompt`, `sq _commit --subject fix`); prompt-only rendering, `run.md` and parity test; docs and CHANGELOG for file mode; fetched source (needs 422 `get_issue` and `render_issue`, not implemented yet, so it stops with `BLOCKED:` until 422 Tasks 5–6 land); walkthrough including a cf-registered target-mode run.
- **Design gaps found (corrected in the task file's Context Summary, design not edited):** the dispatch prompt fallback only accepts a `cf-op` result and reads `stdout`, so D2's "DispatchAction does not change" is wrong (Task 7 widens one condition); the commit action adds no attribution lines (D6); `IssueSource` names both an enum and a class; `sq run --prompt-only` refuses `--io-dir`, so `sq _fix-prompt --io-dir` is unreachable from `/sq:run`.
- **Noted:** Task 11 stops with `BLOCKED:` if 422's `get_issue` or `render_issue` is absent; Tasks 1–10 and 12–13 need nothing from 422. Walkthrough step 6 (`/sq:run`) is covered by the parity test plus rendered-JSON inspection.
- **Next:** Project Manager approval, then Phase 6 implementation.

### Slice 422: Task Breakdown Complete

- **Delivered:** `422-tasks.fix-case-qualification-and-yield-report-keystone.md`: 31 tasks, test-with ordering, commit markers after each group.
- **Order:** config keys; qualification record models and store; `get_issue` and frozen issue text; closing-commit discovery; fairness types and diff classification; test sets; fixture project and history helper; trace plugin (collect, static references, crossings, patches); Python fix-case adapter (collection, then file states and overlay); test-first; boundary resolver; trace verdict and registry; qualification pipeline in three stages; fixture end-to-end scenarios; `case_build` and separability; yield report; CLI and `/sq:benchmark`; real-commit pins; walkthrough; final validation.
- **Design gaps found (interface gaps 1–3 corrected in Task 31; the two success-criteria gaps are left for the Project Manager):** `trace` needs the `AllowedBoundary`; `FixCaseAdapter` needs `lockfile_names`, `is_test_source` and a `pyproject_text` argument on `is_test_side`, because diff classification runs before any sandbox; `TraceVerdict` and `FairnessVerdict` are one type; 9fc4fc1c and d6535d62 both close #291 (`multiple_closing_commits`) and ebd45f3f has no closing keyword, so the design's real examples cannot reach the fairness checks through `build`; walkthrough step 4 cannot show `reused` on pre-sandbox rejections.
- **Noted:** 421 is not implemented, so Task 1 stops if it is not. Tasks 29 and 30 carry `BLOCKED:` conditions (no real example for a fairness check; no second uv project).
- **Next:** Project Manager approval, then Phase 6 implementation after 421.

### Slice 421: Task Breakdown Complete

- **Delivered:** `421-tasks.benchmark-sandbox-and-case-record.md`: 26 tasks, test-with ordering, commit markers after each group.
- **Order:** config keys; auth spike (`ScrubbedEnvironment`, `CredentialGrant`, `_auth-probe`, `sq benchmark auth-check`, live run recorded in DEVLOG); `HistoryFreeSandbox` extraction with replay tests as baseline; case and case-set records with `BenchmarkRecordStore`; adapter seam and uv environment resolution; fixture project, reporter plugin, classification and `run_suite`; `BenchmarkSandbox`; real-process scrub test; `sq benchmark sandbox`; walkthrough and final validation.
- **Noted:** a `no` from the auth check is recorded as a result for the PM before 422; it does not block the rest of 421. The probe goes through `one_shot_dispatch`. `registry.py` lands with `run_suite` (Task 21) so the adapter satisfies the protocol first.
- **Next:** Project Manager approval, then Phase 6 implementation.

## 20261105

### Release 0.24.23

- **Contents:** slice 420 (effort audit across dispatch paths); #293 (implement step continues while task items are unchecked, and a partial branch no longer skips implement); SDK buffer-size fix for files over 1 MiB.

### Slice 420: Effort Audit Across Dispatch Paths: Implemented

- **Done:** every dispatch path now sends the alias's effort or records that none was sent. `stamp_effort_sent` writes the effort on dispatch, summary, review and compaction results (also on failures that have no usage record); `action_effort_sent` is the one reader. Compaction records the session's effort. The replay judge and the findings-addressed judge (pipeline gate and `sq review resolve`) send their alias's effort. `_dispatch-run` takes `--effort` and prompt-only rendering passes it. Replay outcomes and `sq stats producers` read the stamp first.
- **Replay identity (D6):** report rows and contestants are keyed by model, profile, effort sent, `tool_use` and `max_output_tokens`; the alias is display. `ProducerConfigRef` and `JudgeRef` gained optional fields, so old records load. `report.py` was over budget, so `replay/config_label.py` and `replay/pair_tally.py` were split out.
- **Guard:** `tests/providers/test_effort_inventory.py` walks the AST for `AgentConfig(...)` and `open_pipeline_session(...)`, requires each site classified, and maps inventory paths 1–12 to named tests (an executable map, not a comment).
- **Verified:** full suite 8839 passed, ruff and pyright clean. Walkthrough run live: compaction record reads `high` (was `null`); a `set_model` failure keeps `effort_sent: "xhigh"` with no usage record; `glm-flash` vs `glm-flash-low` replays are two report rows; judge at `low` records `low`.
- **Noted:** the installed Claude Code (2.1.311) does not know `claude-haiku-5-5`, so `haiku` and `haiku-xhigh` SDK aliases fail at `set_model` locally. Findings-addressed judge spend is still unrecorded: #294. `sq replay run` skips start commits with submodules (slice 167).
- **Next:** slice 421.

### Slice 420: Task Breakdown Complete

- **Delivered:** `420-tasks.effort-audit-across-dispatch-paths.md`: 15 tasks, 186 lines, test-with ordering, commit markers after each fix group.
- **Order:** `stamp_effort_sent`/`action_effort_sent`, then stamping in dispatch, summary and review, compaction, replay judge, findings-addressed judge, `_dispatch-run --effort` with the renderer, reader wiring, D6 identity in the replay report, enumeration test, CHANGELOG.
- **Noted:** the findings-addressed judge's missing `UsageRecord` becomes a GitHub issue in Task 15, per the design.
- **Next:** Project Manager approval, then Phase 6 implementation.

### Initiative 420: Slice Designs 420–427 Reviewed

- **Run:** `slices-plan` for plan 420 wrote all eight designs and DEVLOG entries, but every item failed at design-1: DEVLOG.md is over 1 MiB, and the Edit tool result carrying it went past the SDK's 1 MiB message buffer. Fixed in ef6d51a9. The review loop never ran.
- **Reviews:** `sq review slice` with sonnet-high on each: 420–426 CONCERNS, 427 FAIL (the matcher could match one finding to two defects; fixed). Responses are in each review file. Fixes favoured cuts.
- **Cross-slice changes:**
  - 423 depends on 422 for issue fetching.
  - 427 depends on 425 and imports its `ReviewerRef`, review call and `bootstrap_mean_interval`.
  - 424 owns `CaseKindRunner.requalify`.
  - 422 creates `/sq:benchmark`.
  - Config identity adds `tool_use` and `max_output_tokens` (420 D6).
  - Grading runs with its own cap in a sandbox rebuilt from start commit plus diff.
  - The slice-case reference is `tip_sha`.
  - The architecture and slice plan are updated to match.
- **Next:** Phase 5 task breakdown, starting with 420.

## 20261104

### Slice 427: Reviewer Recall — Design Complete

- **Delivered:** `427-slice.reviewer-recall.md`. It covers `sq benchmark recall build/run/report/show`, `RecallCase`, `RecallBuild`, `RecallRun` and `RecallReview` records, the `RecallAdapter` seam, the matcher, and 425's recall lookup.
- **Decided:**
  - Source diffs are single commits from history, bounded by diff size. No dependency on 422, 424 or 426 (D1).
  - Defects are planted by a fixed table of nine mutation operators on added source lines, applied as segment-exact text edits. No model plants or matches, so ground truth has no planter bias and building costs no LLM spend. Only correctness and error-handling defects are measured, and the report says so (D2, D3).
  - A defect is kept only if a test passing on the clean commit fails with that defect alone in every verification run, with an assertion or project exception. Import-only failures are rejected. Defects are spaced so one finding cannot match two (D4).
  - Matcher: same file, and line span within ±3 or a `path#symbol` anchor on an enclosing def/class. Category is not required and is reported as agreement. `PASS` findings are ignored. Matches are recomputed at report time under `MATCHER_VERSION` (D6).
  - Recall is the mean per-case found fraction with a case bootstrap interval. Pairs get 425's paired verdicts (D7).
  - `reviewer_key` is model, profile, effort sent and template hash. Alias and per-tree rules hash are excluded (D8). `ReviewerRef`, the no-tools review call and the bootstrap are shared with 425, written by whichever slice lands first (D9).
  - 425's `review_flag` shows the grading reviewer's recall when `latest_recall_for` returns a summary (D11).
- **Open risk:** yield of verifiable defects in squadron, where many lines are reached only through tests that patch internals.
- **Next:** slice review, then Phase 5 task breakdown for 427.

### Slice 426: Slice Cases — Design Complete

- **Delivered:** `426-slice.slice-cases.md`. It covers `sq benchmark slice-cases build/show`, `sq benchmark judge`, `SliceQualification` and `DiffJudgment` records, the slice-case runner on producer-only `P6`, diff normalization, and slice-case tables in the report.
- **Decided:**
  - Candidates come only from 403's `slice_ranges` record. The start is `fork_sha` and the reference is `tip_sha`, not the landing, so on a merge landing the reference holds only the slice's own work. Multiple landings and branches that merged the target are rejected and counted (D1, D2).
  - Task text is the design plus the task file at the fork, using 177's path patterns. Docs-only slices and cases with an empty regression selection are rejected (D3–D5).
  - The superseded set and exclusions reuse 422's closure digests and repeats. `SliceCaseAdapter` is structural, so 422's Python adapter satisfies it unchanged (D5, D7).
  - cf registration runs inside the scrubbed home, so the user's cf registry is never touched. `cf` reaches the producer's `PATH` through `with_tools` without changing `EnvironmentIdentity` (D9).
  - The judge gets normalized diffs: DEVLOG, CHANGELOG, task, review and slice docs, plus `uv.lock`, are dropped, and binaries become marker lines (D11). Pairs are sample-matched across configs plus each replay against the reference (D13).
  - Over-size rule: if the longest pair prompt exceeds `benchmark.judge_max_prompt_chars`, the whole case is skipped and counted. Nothing is truncated (D14). A config-absent replay forfeits its pairs (D15).
  - Pair verdicts come from 425's paired bootstrap over per-case win shares. Bradley-Terry strength is shown but does not decide rank (D17).
- **Open risk:** whether cf works under a redirected `HOME`. That is implementation step 1 (spike).
- **Next:** slice review, then Phase 5 task breakdown for 426.

### Slice 425: Grading and Paired Report — Design Complete

- **Delivered:** `425-slice.grading-and-paired-report.md`. It covers `sq benchmark grade` and `sq benchmark report`, `ReferenceGrade`, `ImplementationGrade` and `SampleSizeEstimate` records, the `GradingAdapter` seam, the paired bootstrap, and the measured sample-count estimate.
- **Decided:**
  - One fixed grade order per sandbox: review the producer's commit as written, restore tool config, run producer-new tests, snapshot, restore edited test files, run the regression suite, inject and run the hidden set (D1).
  - Hidden tests go into a sibling `test_sqhidden_<stem>.py` with the reference file, added conftest imports and hidden fixtures. Nothing the producer wrote is overwritten, and clashes are recorded (D3).
  - All `[tool.*]` tables are restored from the start commit except packaging tables (`uv`, `hatch`, `setuptools`, …), which follow the producer with `[project]` (D4).
  - The grading review runs with no tools, so it cannot read the user's checkout. Its noise floor is measured per case from repeated reference reviews, because 320's stored floors measure the audit prompt, not this reviewer (D7, D8).
  - Grading is a separate command with its own run cap and a bound built from the largest observed review cost (D9). Snapshots are measured in the sandbox without writing `code_snapshot` records, and they are stored as sidecars (D11, D12).
  - Percentile bootstrap over cases, 10,000 resamples, seeded from the benchmark id. Fewer than five cases gives no interval (D14). `sq benchmark yield` shows the measured estimate beside 422's analytic bound (D15).
- **Next:** slice review, then Phase 5 task breakdown for 425.

### Slice 424: Producer-Only Replay Runner — Design Complete

- **Delivered:** `424-slice.producer-only-replay-runner.md`. It covers `sq run --producer-only`, `sq benchmark run/status/replay-show`, `BenchmarkRun` and `ImplementationReplay` records, diff sidecars, and the leak scan.
- **Decided:**
  - Producer-only is a transform of the pipeline definition. It keeps the single top-level step whose type implements `ProducerStep`, and `implement` drops `review` and `checkpoint`. The executor and prompt-only mode stay unchanged (D1–D3).
  - Leak scans read the runtime's own transcripts in the scrubbed home (Claude Code JSONL, Codex rollouts). OpenAI-compatible profiles have no transcript, so they are refused (D6, D7).
  - The run cap is set by flag only and applies per invocation. The per-replay cap comes from the flag or `pipeline.max_cost_usd`. The stated bound includes one replay of overshoot (D8).
  - The 947 cap was checked only after each action, so a one-dispatch replay was unbounded. SDK dispatches now get `max_budget_usd` (affects every capped SDK run). Codex is checked after each dispatch, and an issue is to be filed (D9).
  - Hidden-test injection moves to 425 and cf sandbox registration to 426. The 421 and 422 lines are corrected.
- **Open risk:** whether the runtimes write transcripts into a redirected `HOME`. That is implementation step 1 (spike).
- **Next:** slice review, then Phase 5 task breakdown for 424.

### Slice 423: Fix Pipeline — Design Complete

- **Delivered:** `423-slice.fix-pipeline.md`. `sq run fix <issue>` is one `fix` step that expands to `fix-context → dispatch → commit` (new `fix` commit subject). It has no branch, task file or review.
- **Decided:**
  - The issue comes from `CodeHost.get_issue` (from 422, rendered with no cutoff) or from a frozen `issue-file` resolved against `--io-dir`. The commit goes to the target or, with `commit-to=current`, the checked-out branch, with no cf call (D2, D3, D5).
  - The agent runs the gates and ends its reply with a JSON fix report. The pipeline checks its shape before staging, and `blocked` pauses the run (D4).
  - The commit is `fix: {summary}` plus `Fixes #n`. It needs a clean tree at the start and an unchanged HEAD (D5, D6).
  - The `sq run` cf check uses step configs with params substituted, so a sandbox run needs no cf (D7).
  - Prompt-only parity comes from the hidden `sq _fix-prompt` and `sq _commit --subject fix`, which call the same code. Squadron has no MCP run surface, so MCP parity is out of scope (D9).
- **Effort:** 3/5 (plan said 2/5).
- **Next:** slice review, then Phase 5 task breakdown for 423.

### Slice 422: Fix Case Qualification and Yield Report — Design Complete

- **Delivered:** `422-slice.fix-case-qualification-and-yield-report-keystone.md`. It covers discovery from closing commits, frozen issue text through a new `CodeHost.get_issue`, per-node hidden and superseded sets, the Python fairness checks, `FixQualification` records, and the yield report.
- **Decided:**
  - Every closing commit is a candidate, including those without tests. Multi-commit and merge fixes are rejected with a counted reason (D1).
  - Issue text is cut off at the fix commit's committer date. Content edited after that rejects the candidate (D2).
  - Test sets come from per-node closure digests. Support changes other than added `conftest.py` fixtures reject the candidate (D3).
  - The boundary check combines a static reference closure with `sys.setprofile` crossings against the parent's script targets and top-level `__all__`. Method calls are allowed. The gaps are stated (D6).
  - Any patch owned by a project module, class or instance disqualifies the test (D7).
  - Verdicts are per test, and a case needs one surviving hidden test (D8). Checks run cheapest first (D9).
  - Records are keyed on the parent's environment digest and `FAIRNESS_RULE_VERSION` (D10).
  - Separability uses an analytic worst-case MDD until 425 measures real variance, with new config keys `planned_samples` and `target_pass_rate_difference` (D12).
- **Next:** slice review, then Phase 5 task breakdown for 422.

### Slice 421: Benchmark Sandbox and Case Record — Design Complete

- **Delivered:** `421-slice.benchmark-sandbox-and-case-record.md`. It covers content-addressed case and case-set records, `HistoryFreeSandbox` extracted from `ReplaySandbox`, uv environment resolution, the scrubbed producer environment, the auth check, and the benchmark adapter seam with a pytest suite runner.
- **Decided:**
  - `reference_sha` is part of case identity (D1). Case sets are versioned by content and keyed by name (D2). Benchmark record I/O goes in its own module over two new store primitives (D3).
  - Only `uv.lock` is supported: no lockfile fails with `no_lockfile`, and there is no unpinned fallback (D5).
  - The scrubbed environment is built from an allowlist with `HOME` redirected, because squadron's config directory has no override variable (D7). Auth files are symlinked, not copied, and the auth check is an empirical probe per profile (D8).
  - The suite runner uses an injected pytest reporter plugin, not junitxml (D10). Failures get a fifth kind, `other_exception` (D11).
- **Open risk:** whether Claude auth from the macOS Keychain survives a redirected `HOME`. That is implementation step 1.
- **Next:** slice review, then Phase 5 task breakdown for 421.

### Slice 420: Effort Audit Across Dispatch Paths — Design Complete

- **Delivered:** `420-slice.effort-audit-across-dispatch-paths.md`, with an inventory of 17 dispatch paths. All three providers apply effort.
- **Defects found:** compaction records `null` for a turn that ran at the session's effort; the replay judge and the findings-addressed judge drop the alias's effort; `_dispatch-run` has no `--effort`; replay and `sq stats producers` read a failed run with no telemetry as "not sent".
- **Decided:** `null` stays "not sent" (D1). `effort_sent` is stamped on action metadata on every path that reaches a provider, with one reader that falls back to the legacy record (D5). Replay config identity is (model, profile, effort sent), and the alias is display only (D6). An AST enumeration test keeps the inventory current (D7).
- **Out of scope:** the findings-addressed judge writes no `UsageRecord` (its spend is unrecorded), so it needs an issue.
- **Next:** Phase 5 task breakdown for 420.

### Initiative 420: Model Benchmark — Slice Plan Complete

- **Delivered:** `420-slices.model-benchmark.md`, eight slices: 420 effort audit, 421 benchmark sandbox and case record, 422 fix-case qualification and yield report (keystone), 423 `sq run fix` pipeline, 424 producer-only replay runner, 425 grading and paired report, 426 slice cases, 427 reviewer recall.
- **Decided:** the arch's fix-cases slice and its replay-and-grading slice are each split in two (each had more than six concerns). The agent-auth check sits in 421. 423 has no dependencies in the initiative. 427 needs only 421.
- **Ordering by measurement:** 422's yield report decides whether fix cases are pooled across projects or slice-case building moves ahead of 424.
- **Next:** Phase 4 slice design for 420 (effort audit).

### Release 0.24.22

- **Contents:** the 0.24.21 changes. 0.24.21's tag CI failed on `test_max_cost_cannot_be_set_through_a_param`: CI's forced colour and width split `--max-cost` inside Rich's error box, so the substring check missed it. The test now checks the exit code and `reserved_param_error`. Nothing was published for 0.24.21.

### Release 0.24.21

- **Contents:** per-run cost cap, `sq run --max-cost` and pipeline `max_cost_usd` (#241); `sq run --io-dir` and the guarded `commit` step (#292). Unblocks amoeba slices 180 and 184–186.

### Initiative 420: Model Benchmark — Architecture Complete

- **Delivered:** `420-arch.model-benchmark.md`, registered as the active arch. Benchmarks implementation and code review per config (model, effort) on the project's own history: fix cases first (parent + frozen issue text + hidden fix test), slice cases second (400 slice ranges), graded in 177's history-free sandbox by a step separate from the producer, with repeated samples compared on paired per-case differences. Reviewer recall via planted defects.
- **Dependencies:** 140, 320 and 400 complete; 300 in progress (307 open, not needed). #216 fixed in 0.24.19.
- **Decided:** hidden fix tests qualify mechanically (test-first failure at the parent, reach code only through packaging-declared entry points and exports, no patching of project code); no per-case human review, no per-project boundary file. Replays run the producer step of production pipelines (`implement` from P6; a new `sq run fix <issue>` pipeline) with no review loop, close-out, DEVLOG or merge; review happens once in grading.
- **Arch review (CONCERNS, 13 findings, 12 fixed, F011 partly):** grader pins the start commit's suite and tool config; cases carry hidden and superseded test sets; crash fixes qualify; the implement step's embedded review is stripped in replays; scrubbed producer env plus transcript leak scan; diff normalization and pairwise judging for slice cases only; paired bootstrap statistic; run-level dollar cap; environment-keyed qualification; diff sidecar files. Reviewer recall and `sq run fix` kept.
- **Arch re-review (CONCERNS, 12 findings, 11 fixed or moved to slice scope, F012 declined):** tool config restored by section; new `sq run` producer-only mode (no pipeline step reuse exists today); `PATH` and leak-path rules, "no leak detected" wording; config-caused vs harness-caused absences; per-test hidden/superseded sets; both cost caps required. Slice scope now in the arch's Anticipated Slices: repeated qualification with flaky-test exclusion, yield report power check, auth check in fix-cases slice, replay resume.
- **Open for slice design:** fix-case yield (the fix-cases slice ends at a yield report; pooling across projects if low); the producer-only mode's interface; environment resolution in the sandbox; defect planting and finding-to-defect matching; diff size limits for the judge.
- **Next:** PM decides whether the architecture is ready for slice planning.

### Release 0.24.20

- **Contents:** a space after the comma in `-p a=1, b=2` is accepted on `sq run` and `sq review` (#291); the summary step resolves a slice from an `each` loop record instead of warning.

### Release 0.24.19

- **Contents:** an alias's `effort` now applies to steps in the shared SDK session; the session opens at its first step's effort and a later mismatch warns once per alias (#216). Also filed #290 (two slow tests).

## 20261103

### Release 0.24.18

- **Contents:** planning loops resolve their final review's notes inside the loop and collapse the resolution into the document's one commit (#287). Also closed #257 (shipped in slice 202) and filed #289 (split executor.py).

### Release 0.24.17

- **Contents:** an implement step pauses while the slice design has pending PM decisions (#240); `sq stats producers` leaves replay runs out (#229); a citation range ending one line past EOF is no longer marked unverified (#196, numbering dropped); `sq pipelines list` keeps a shadowed built-in in its group (#283). Also the metrology audit CLI tests no longer wait out the run cooldown, about 6 minutes off the full suite (#180). #224 closed as already fixed. All as standing-fixes task groups on `main`.

### Release 0.24.16

- **Contents:** everything 0.24.15 was to carry, plus `sq run` skipping the Context Forge pre-flight for pipelines whose steps don't use it (#288). 0.24.15 was tagged but its CI run failed (a `--help` text assertion in the #286 tests broke under CI's forced colour), so nothing published; its changelog entries moved here and its tag stays dead.
- **Carried from 0.24.15:** review tool-coverage line and read-before-PASS prompt (#279), per-file review diff cap with a per-file record of cut files (#278), `-p review-model=` on `sq review` (#286). All three as standing-fixes task groups on `main`.

## 20261102

### Release 0.24.14

- **Contents:** slice 949, isolated file-in, file-out dispatch steps, `--validate --strict` and the no-tools guard (#284). Code review verdict CONCERNS; F002 and F003 deliberately not fixed.

### Slice 949: Isolated File-In, File-Out Dispatch Steps — Implementation Complete, Review Pending

- **Branch:** `949-slice.isolated-file-in-file-out-dispatch-steps`, seven task commits (A known keys and `--validate --strict`, B no-tools guard, C new keys, D `dispatch_io` and the dispatch call sites, E prompt-only refusal and docs); not merged, nothing pushed.
- **Delivered:** `prompt_files`, `reply_from`, `reply_format`, `reply_file`, `delivered_prompt_file` on `dispatch`; `known_keys` on every step type and `sq run --validate --strict`; `allowed_tools: []` fails with `failure_kind: tool_isolation` on the SDK session or a file-reading provider; prompt-only refuses the new keys.
- **Departures from the tasks:** key names and the path check live in `pipeline/dispatch_keys.py` (import cycle, review F005); the dispatch paths keep their signatures and each resolve the prompt through `asyncio.to_thread` (the routing tests pin them), the session path now before `set_model`; `body_steps` added to loop, each and fan_out because fan_out's `inner_steps` is a synthetic classification step.
- **Surprise:** strict validation over the built-ins found a dead `slice:` key on the `close-out` dispatch step of P6, P56, P456, implement and implement-plan. Removed from the YAMLs.
- **Caught late:** `Path.is_file()` raises `PermissionError` when a parent directory cannot be searched, which escaped as a raw error instead of `DispatchInputError`; fixed, with a test.
- **Walkthrough:** all seven steps run with the real `sq` and match, with `glm-flash` (an openrouter alias) instead of `deepseek4-flash`. `sq run` needs a cf-registered project, so the scratch files lived in `.sq949/` under the repo root, since removed. Step 7 first showed a raw `ValueError` traceback; it now raises `PromptOnlyUnsupportedError`, which the CLI turns into a one-paragraph error and exit 1. The walkthrough text records the real commands and outputs.
- **Pending:** code review not run.

### Slice 949: Isolated File-In, File-Out Dispatch Steps — Task Breakdown Complete

- **Output:** `949-tasks.isolated-file-in-file-out-dispatch-steps.md`, 19 tasks in five parts (A strict validation, B no-tools guard, C new keys and reply lookup, D `dispatch_io` and `_dispatch` restructure, E prompt-only, docs, verification), with five commit markers. Tests follow their implementation. Not yet reviewed or implemented.
- **Note:** the design body (Component Structure, D8) uses `inner_steps` with a `getattr` test for recursion; the tasks follow that. The earlier DEVLOG line naming `ContainsSteps`/`walk_steps` does not match the design body.
- **Walkthrough:** T19 runs walkthrough steps 1–3 and 7 directly; steps 4–6 need a live `deepseek4-flash` route and are run only if one is configured.

### Slice 949: Isolated File-In, File-Out Dispatch Steps — Design Complete

- **Output:** `949-slice.isolated-file-in-file-out-dispatch-steps.md` (rewritten from the template after the first draft was deleted); `cf validate design` passes. Fixes #284. Phase 5 not started.
- **Decisions:** dispatch keys `prompt_files` (list), `reply_from`, `reply_format` (`text`|`json`), `reply_file`, `delivered_prompt_file`. `reply_from` is limited to top-level steps naming an earlier top-level dispatch step. A failed, skipped or reply-less named result fails the reading step. JSON rule: the first `{` that `raw_decode` accepts (NaN/Infinity rejected), kept byte for byte as `outputs["reply_json"]`. Both output files are staged together and written only on success. `allowed_tools: []` fails before dispatch with `failure_kind: tool_isolation` on the session path or a `can_read_files` provider. Required `StepType.known_keys` plus `ContainsSteps`/`walk_steps` drive `--validate --strict`. Plain `--validate` is unchanged (no warnings). `--prompt-only` rejects the new keys.
- **Behavior change to note at release:** `allowed_tools: []` on SDK or Codex dispatch steps now fails. No built-in pipeline or template uses it.

### Release 0.24.13

- **Contents:** slice 202, one commit per planning document (#257); fix #282 (summary steps read the slice's files; `/sq:summary --restore` prefers `interactive`).

## 20261101

### Slice 202: One Commit Per Planning Document — Implementation Complete, Review Pending

- **Branch:** `202-slice.one-commit-per-planning-document-loops-collapse-their-own-round-commits`, task commits plus a rework commit; not merged, nothing pushed. Full suite, ruff and pyright clean. All tasks checked; the Verification Walkthrough passed live on a scratch clone (`## Verification Walkthrough` in the slice design).
- **Delivered:** a `commit_each_iteration` planning loop collapses its phase commit and round commits (and the dispatch agents' commits among them) into one commit when it completes: `commit-tree` with the same tree, a `refs/squadron/pre-collapse/<sha>` backup ref, a compare-and-swap `update-ref`. It refuses with one WARNING when it cannot prove the commits are its own, unpublished and the tip of the target. Code loops never collapse.
- **Decision (D1 revised):** the ledger claims commits by HEAD stamps (`head_stamp.py`, on every dispatch and commit result), not by listing shas. The first design listed the commit action's shas, and the first live run refused: the SDK dispatch agents commit their own work, so those commits sat between the pipeline's. A commit made between two of the loop's actions (an operator's during a pause) breaks the chain and the loop will not collapse.
- **Surprises:** the live runs found two bugs the scripted tests had not: the agent commits above, and a double claim of the last round when a loop paused at its exhaustion checkpoint. Both now have tests. A commit landing while an agent is mid-action cannot be told from the agent's own; only a person committing in the same checkout during a run can cause it.
- **Pending:** code review not run. The scratch clone directory under the session scratchpad was left for the PM to delete (the removal was blocked by a safety check). `main` still carries the seven task-planning commits unsquashed; backup tag `backup/pre-squash-202` is local.

### Slice 202: One Commit Per Planning Document — Design Complete

- **Output:** `202-slice.one-commit-per-planning-document-loops-collapse-their-own-round-commits.md`; `cf validate design` passes. Fixes #257. Phase 5 not started.
- **Decisions:** a cumulative `LoopCommitLedger` in `StepState` (carried across resume) records the phase commit and each round sha; collapse via `commit-tree` + compare-and-swap `update-ref` (index and working tree untouched); five proof checks, each with its own `CollapseOutcome` and WARNING line; message from `compose_message` over the collapsed range; backup ref `refs/squadron/pre-collapse/<sha>` keeps `reviewedSha` stamps resolvable; collapse only on COMPLETED and never changes loop status; code loops excluded; no opt-out key.
- **Deferred:** prompt-only parity rides on #145 (loops are not rendered in prompt-only yet).

### Slice 202: One Commit Per Planning Document — Task Breakdown Complete

- **Output:** `202-tasks.one-commit-per-planning-document-loops-collapse-their-own-round-commits.md` (9 tasks, 250 lines, test-with, a `**Commit**:` marker per task). Order: commit action outputs, ledger model/state, open, record/carry, collapse proofs and message, collapse writes, executor call sites with the scripted-loop and item-rerun tests, resolve/CHANGELOG, live walkthrough.
- **Open point recorded in task 8.1:** whether `sq review resolve` follows `refs/squadron/pre-collapse/<sha>` is untested; if not, it becomes an issue rather than silent scope.

### Release 0.24.12

- **Contents:** removed `sq squash` and the `squash` pipeline step (closes #258, #272, #274, #280; #257 stays open for collapsing each review loop's commits into one). A pipeline file that still has a `squash:` step fails to load with a message to delete it. Guide v0.22.15 and the refreshed CLAUDE.md/AGENTS.md (marker-based commit cadence).

## 20261031

### Release 0.24.11

- **Contents:** slice 403 (slice ranges, `snapshot --commit`, rollup reports), slice 404 (`sq metrology baseline`), completing initiative 400; `sq squash` fixes (tasks runs survive design edits, clearer no-run reason) and `sq squash --drop-backups`.

## 20261030

### Slice 404: Adoption Baseline Command — Implementation Complete, Review Pending

- **Branch:** `404-slice.adoption-baseline-command`, 6 code commits plus docs; not merged. All 8 tasks checked; the walkthrough passed live on a scratch repository (`## Verification` in the task file).
- **Delivered:** `sq metrology baseline [PATH] [--profile] [--model]`. `prepare_baseline` runs every check and the scope plan before anything is written; `run_audit_series` is the loop `audit variance` now shares; printers moved to `metrology_audit_output.py` (`SeriesPrinter`, `print_floor`). Exits 0 with a floor, 1 without one or on a failed check, 130 on interrupt.
- **Decisions:** a model must be pinned (`BaselinePreflightError`); no floor means exit 1 plus `sq metrology audit variance PATH`, since no command reduces stored runs. `audit variance --help` is byte-identical to `main`'s and `test_audit_cli.py` is unedited.
- **Surprises:** each audit run writes its own analysis file, so a three-run baseline leaves three untracked files. The end-of-run line names only the newest; the next refusal lists all. The dirty-tree text is 400's and still says "re-run `sq metrology snapshot`". The profile is checked before the model, so a bare `baseline .` with no profile names the profile first.
- **Pending:** the live walkthrough wrote a `github.com/manta/baseline-demo` snapshot, three runs and a floor into the user store. Code review not run.

### Slice 404: Adoption Baseline Command — Task Breakdown Complete

- **Output:** `404-tasks.adoption-baseline-command.md`, 14 tasks, test-with ordering, commits after Tasks 2, 6, 8, 11, 12. Phase 6 not started.
- **Decisions at breakdown:** D7 (probe flip) dropped — 440 deleted `sq probe` and `BaselineReport`; walkthrough step 7 void. `prepare_baseline` takes the adapter registry so scope and snapshot share one exclusion set. `run_audit_series` takes an injectable `sleep`.
- **Found:** existing `audit variance` CLI tests sleep the real 60s cooldown (~120s per test); left as is.

## 20261029

### Slice 403: Slice Ranges and Rollup Reports — Complete

- **Branch:** `403-slice.slice-ranges-and-rollup-reports`, 19 commits from `d694cd2a` to `d6a724a1`; not merged. Full suite 8387 passed, 5 skipped; ruff and pyright clean. All 45 tasks checked; the walkthrough passed live (`## Verification` in the task file).
- **Delivered:** `sq metrology slice-ranges`, `snapshot --commit REV`, `report slice|project|history`. Durable slice-range record (`slice_ranges`, one per project, landings append-only); commit export via `git archive` into a temp tree measured with the live checkout's tools (`AdapterContext.environment_root`); lockfile gate for type errors at an export; comparison with named breaks; review counts per category.
- **Decision:** the resolver calls `run_git` itself rather than reusing `_find_slice_branch` and friends; `git_utils` gained only `slice_merge_grep_pattern`, `parse_slice_branch` and `parse_fork_point`. The design wording was aligned with this (f0c537df).
- **Surprises:** a clone of a checkout that is not on `main` has no local `main`, so slice resolution there returns `git_error` (loud, by design); the walkthrough uses `git clone -b main`. The "no stored snapshot" notice was an INFO log the CLI never showed; it is now a stderr line. A metric absent at both commits is not a history break. `git status` rewrites `.git/index` on racy timestamps, so the export test uses `--no-optional-locks`.
- **Pending:** the TypeScript conformance case is skipped locally (no live `node_modules/.bin/eslint`). `report slice` for the walkthrough wrote slice ranges and two snapshots into the user store. Review file for the code review does not exist yet. Optional review findings left: F005 (merging Effort-1 tasks) was not done.
- **Also this session:** ai-project-guide updated to v0.22.11 (`36a33b91`, on `main`); cf #138 closed as not planned at squadron's request.

### Release 0.24.10

- **Contents:** `sq onboard register-comprehension` registers the codebase comprehension doc with cf (`cf set comprehension`, cf 0.19.22+); the comprehension analysis flow runs it after writing or refreshing the doc. Requested by cf slice 274.

## 20261028

### Release 0.24.9

- **Contents:** an implement step whose agent ends on a question pauses the run (`agent_question`); `failure.agent_text` in `sq runs wait --json` for steps that wrote no artifact. Both requested by Amoeba.

### Release 0.24.8

- **Contents:** (0.24.7 was tagged but never published: two new loader tests read `p5.yaml` where the built-in is `P5.yaml`, which fails on case-sensitive CI.) #276 (`sq squash` finds runs past one-commit stretches, explains no-ops, warns on pipeline overrides that lack built-in steps), #275 (onboard graph build excludes cf-installed tooling), slice 403 task breakdown and review fixes.

## 20261027

### Slice 403: Slice Ranges and Rollup Reports — Task Breakdown Complete (Phase 5)

- `user/tasks/403-tasks.slice-ranges-and-rollup-reports.md`: 45 tasks, 307 lines, test-with ordering, commit per checkpoint.
- Decision at breakdown (refines D2): the existing `_find_slice_branch` / `_resolve_fork_point` collapse a failed git call into "not found", and `_search_merge_commit` returns only the newest merge. The resolver therefore calls `run_git` itself (needs every landing and the `GIT_ERROR` distinction). `git_utils` gains only `slice_merge_grep_pattern`, `parse_slice_branch` and `parse_fork_point`; no helper renames, no `first_parent` argument.
- Coverage at an export is absent and never reaches its `git ls-files` call; squadron sets no `metrology.coverage_report`, so in-place-equals-export holds.
- Slice plan still marks 403 parked behind 404 (deferred 20261025); nothing needs it before 420.

### Release 0.24.6

- **Contents:** slice 440 `sq onboard` (replaces `sq probe`; live adoption run on a tank-game clone passed, #273), slice 402 code-review category normalization and `sq metrology ingest-reviews`. Follow-ups: #275, #276.

## 20261026

### Slice 440: sq onboard — Implementation Complete (Phase 6)

- Branch `440-slice.sq-onboard`, all 26 tasks. `sq onboard` (report, `register`, `decline`, `prompt`), `CfAdoptionClient` + report parsers in `integrations/cf_adoption.py`, `ContextForgeClient(cwd, timeout_s)` + `run_report`, `onboard/` package (`decide_step`, graph, surfaces, comprehension finder), `/sq:onboard` and `sq-onboard` command files, `sq probe` deleted. `SliceEntry.retroactive` is required and `set_slice` refuses a retroactive entry.
- Not done: the live walkthrough. Installed cf is 0.19.19 and has no `cf detect`, so the fixtures are still copied from the cf 271 design, not recorded from real cf. Tracked as #273; the slice stays incomplete until it passes.
- Surprises:
  - The strict `retroactive` key broke 45 `test_sources.py` tests that mock raw cf JSON, and ~47 `SliceEntry(` constructors across the tests needed the new field. Nothing in `src` constructed one.
  - `ContextForgeClient` had only private `_run`/`_run_json`, so `CfAdoptionClient` needed public `run`/`run_json` delegates (the pipeline reaches the private ones with `pyright: ignore`).
  - A full `pytest` takes about 14 minutes.

### Slice 440: sq onboard — Task Breakdown Complete (Phase 5)

- `440-tasks.sq-onboard.md`: 26 tasks in seven parts (fixtures, cf client + retroactive guard, `CfAdoptionClient`, probe move then delete, onboard core, CLI, agent surfaces, docs/validation), test-with throughout.
- Recorded fixtures come from cf 271 design D3/D5/D8 at context-forge `93ee3511`.
- The live walkthrough (needs cf 271, 272, guide #47) is a slice precondition tracked as #273, not a task; the slice stays incomplete until it passes.

## 20261025

### Slice 440: sq onboard — Design Complete (Phase 4)

- `440-slice.sq-onboard.md`, `cf validate design` passes. Read-only `sq onboard` report with a closed step table (`decide_step`, D1), `register`/`decline`/`prompt` subcommands over a new `CfAdoptionClient`, `ContextForgeClient(cwd=…)` + `run_report` for cf's stdout error envelope, probe package folded into `onboard/` and `sq probe` deleted, retroactive entries refused at the pipeline's `set_slice` (covers P4–P6).
- Findings from cf source: cwd resolution prefix-matches (a monorepo subdir resolves to its parent project), so "registered" comes from `cf project list --json` by exact path and `decline` passes `--project <root>` (cf config treats an unknown value as a directory). Adoption from a cf-registered worktree is excluded.
- The stale-graph question can't be remembered without state, so the graph only gates until a comprehension doc exists (D2).
- Next: Phase 5 task breakdown. Live run waits on cf 271/272 and guide #47.

### Slice 402: Code-Review Normalization and Ingest — Implementation Complete (Phase 6)

- Branch `402-slice.code-review-normalization-and-ingest`. `sq review code` findings now carry a category from `ReviewCategory` (the ten audit values plus `correctness`), normalized in the review client for templates that set `normalize_categories` (only `code.yaml`). New `sq metrology ingest-reviews` writes one `code_review` record per code-review file; historical reviews are mapped through a fixed 16-string table and marked `read_side_mapped`. `AuditCategory` moved to `core/finding_categories.py`; the arch, slice and tasks review output is unchanged.
- Live check: ingest over squadron's own reviews gave 89 records (591 findings: 102 `other`, 113 missing, 55 `correctness`), re-run replaces all 89. A live `sq review code 402 --model sonnet` wrote `categoriesNormalized: true` with every category canonical.
- Surprises:
  - The corpus drifted since the design: `103-review.code.cli-foundation.md`, `0-review.code.review-1.md` and the PR review are all `UNKNOWN` now, so they are skipped. Fixtures use 156 and a synthetic PR review instead.
  - A tasks review with verdict `RESOLVED` failed the first real ingest, because the verdict was validated before the review type. Non-code reviews are now skipped whatever their verdict.
  - `resolve_reviews_dir` needs host, owner and repository, not just `cwd`; ingest takes them from the project id.
  - `review-verdict-gate` refuses to commit a `docType: review` file without a verdict, so the missing-verdict fixture has no `docType`.
  - The pipeline's structured `findings` output gained a null `raw_category` key; one golden test was updated.
- Code review (sonnet) found one real gap, dropped findings with an unrecognized severity were silent. Fixed with a WARNING and a `Dropped:` summary line.

### Release 0.24.5

- **Contents:** fix #271: `sq squash` finds a run buried under later commits (anywhere in unpushed first-parent history) and recreates the commits above it byte for byte with new parents, merges included (`pipeline/squash_rewrite.py`, `run_git_bytes`). Squash path sets now include parent documents (arch doc for slice/tasks, slice plan for arch) so review responses that amend them stay in the run; trailing parent-only commits are trimmed. Verified on a rebuild of context-forge's pre-squash 268 history: tasks 268, slice 268 and arch 260 each collapse to one commit under the merge.

### Release 0.24.4

- **Contents:** certifi floor `>=2026.10.19` (lock moved to 2026.10.23) so installs drop the emSign root removed from Mozilla, Apple and Microsoft trust stores.

### Release 0.24.3

- **Contents:** first publish of 0.24.2 (slice 948, `sq metr`); 0.24.2's tag CI failed on `test_root_help_shows_metrology_and_hides_metr`, which parsed `--help` text that CI renders with ANSI colour. The test now reads the Click registration's `hidden` flag. Also ai-project-guide 0.22.7 guide updates.

### Release 0.24.2

- **Contents:** slice 948 (`sq squash slice|tasks|arch|plan`, squash step in the planning pipelines; fixes #257, #258) and `sq metr` shorthand.

### Slice 948: Squash Planning Commit Sets — Implementation Complete (Phase 6)

- Branch `948-slice.squash-planning-commit-sets-command-and-pipeline-action`. New: `pipeline/squash.py` (`plan_squash`, `apply_squash`, `check_squash_scope`), `sq squash`, `squash` step/action/renderer, step after every planning loop in P4, P5, P45, P456, P56, `slices-plan`, `tasks-plan`. Part B: `sq metr` hidden mount, own commit.
- `commit_plan.subject_paths` returns a `SubjectPaths` (candidates + archive prefix rule); `build_commit_plan` uses it, so commit and squash share one path set. Shared cf mock moved to `tests/pipeline/commit_fixtures.py`.
- Commit split deviates: T2–T5 code landed in one commit (refusals with run detection), since `squash.py` was written whole.
- Live check passed in a temp clone. It needs the clone registered with cf (`cf init --lite` + `cf set plan`), else `PROJECT_NOT_FOUND`; walkthrough in the slice design records this.
- PM syntax change after Phase 6: `sq squash <kind> <index>`, kind `slice|tasks|arch|plan` (`SquashKind`, `SquashTarget`); step YAML is `squash: { kind: slice }`, `index` defaults to `{slice}`. New `plan` kind: slice plan file + DEVLOG (`commit_plan.slice_plan_paths`, `persistence.resolve_slice_plan_file`); no review template targets a slice plan, so no reviews in that set. `arch` stays architecture-only for now.
- Live check found plan-only commits folded under a slice squash (the slice plan is in the design's path set) with a plan commit as survivor. Fix: the run starts at the oldest commit that touches the artifact itself (`SubjectPaths.is_artifact`), replacing the DEVLOG-only trim.
- A squash only takes the run ending at HEAD: `sq squash plan 900` under newer design commits is "nothing to squash".
- Not done: code review (Phase 7), merge.

### Slice 948: Squash Planning Commit Sets — Task Breakdown Complete (Phase 5)

- Tasks: `project-documents/user/tasks/948-tasks.squash-planning-commit-sets-command-and-pipeline-action.md`, 16 tasks, test-with ordering, all git tests on real temp repos.
- Order: path-set extraction from `commit_plan.py` → `plan_squash` (run + refusals) → `apply_squash` (backup tag, restore on failure) → `sq squash` → step/action/renderer → built-in pipeline placement → docs → Part B `sq metr` (own commit).
- Settled here: `architecture` takes `--plan N`; step goes after planning loops in P4, P5, P45, P456, P56, `slices-plan`, `tasks-plan` (none after code loops); pushed check tests only the run's oldest commit; existing backup tag at HEAD is reused.
- Design D5 is off: `git commit -C` keeps the first commit's author date. No code for it; tests assert message and author only.

## 20261024

### Slice 402: Code-Review Normalization and Ingest — Task Breakdown Complete (Phase 5)

- Tasks: `project-documents/user/tasks/402-tasks.code-review-normalization-and-ingest.md`, 29 tasks, test-with ordering, one commit per implementation and test pair.
- Order: `AuditCategory` move to `core/finding_categories.py` → template flag → `code.yaml` vocabulary and sync test → `normalize_category` → model fields, client hook, frontmatter → findings-addressed mixed-round test → record models and store → read-side alias table → fixtures, ingest module, CLI → walkthrough 1–3, CHANGELOG, live step 4.
- Ingest fixtures copy real frontmatter from `103-review.code.cli-foundation.md` (no `reviewedSha`), the 947 code review, the PR #116 review and `0-review.code.review-1.md`.
- `review_path` is relative to `--cwd` when inside it, else absolute; identity's `_relative_review_path` falls back to the bare filename, so ingest doesn't reuse it.

### Release 0.24.1

- **Contents:** slice 401 (complexity, duplication and coverage metrics); fixes #256, #265, #266, #267, and the non-interactive checkpoint warning text.

### Slice 401: Complexity, Duplication and Coverage — Implementation Complete (Phase 6)

- Branch `401-slice.complexity-duplication-and-coverage`, one commit per task pair. Four metrics added to both adapters through the unchanged 400 contract: `cyclomatic_complexity`, `duplicated_lines`, `covered_lines`, `coverable_lines`. The only diff to `snapshot_models.py` is enum members; `take.py`, `contract.py`, `files.py`, `store.py` and `registry.py` are untouched.
- Walkthrough passed on squadron, a clean clone of context-forge and a scratch vitest project. 400's `file_length` and `function_length` are identical on the same commit before and after (checked with a worktree of `main`).
- Surprises:
  - Istanbul writes a function's first line twice: once under `<method>`, once under the class. Only class-level `<line>` entries sum to the root `lines-valid`, so the reader counts those. Found by capturing a real report, not from the spec.
  - Success Criterion 3's Python fixture said 6; D2 (a comprehension's `for` and its `if` both count) gives 7. The criterion now says 7.
  - `tokenize` and `ast.parse` fail on the same files, so "function length unaffected" cannot hold for an untokenizable Python file. The test asserts file length is still counted.
  - The duplication tokenizer takes `(path, text)`, not `text`: `.tsx` needs the TSX grammar.
  - `coverage.py` would have passed 300 lines with the measurements, so `coverage_measurements.py` is separate.
- Not done: the old-commit 400 snapshot records in the dev store are still skipped with a warning; snapshots only measure HEAD, so they can't be re-taken. Delete them by hand if the warning bothers you.