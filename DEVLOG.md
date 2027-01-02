---
docType: devlog
project: squadron
dateCreated: 20260218
dateUpdated: 20270102
---

# Development Log

A lightweight, append-only record of development activity. Newest entries first.

Older entries: project-documents/user/archive/devlog/ (one file per quarter).

## 20270102

### Release 0.26.19

- **Contents:** fixes to runs and resumes. A `--flagged` retry keeps to one cost cap for all its items (#488, PR 489). Batch item resume keeps the run's `--until`, `--max-cost` and `--io-dir`, and one run with a changed pipeline no longer breaks `sq runs list` (#475, PR 485). Skipped actions are not counted as real ones (#476, PR 486). Model and effort checks before a run, and the unused `step_model` key removed (#477, #481, PR 487).

## 20261231

### Release 0.26.18

- **Contents:** a review that saw too little of the diff can no longer end as PASS, and the pull request judge is sent the same diff whatever the git settings are (#478, PR 484).

### Release 0.26.17

- **Contents:** slice 365, `/sq:overview` (#247). Fixes: a paused run of another checkout is no longer offered for resume (#474, PR 483), pipeline steps that name no model (#473, PR 480), review outcomes set on a finding the file no longer has (#417, PR 472). Test fakes that match their protocols (#50, PR 479).


**p6: devlog-4**
- branch-0:branch-0: PASS
- implement-1:cf-op-0: PASS
- implement-1:cf-op-1: PASS
- implement-1:cf-op-2: PASS
- implement-1:cf-op-3: PASS
- implement-1:dispatch-4: PASS
- implement-1:review-5: PASS (verdict: PASS)
- implement-1:checkpoint-6: PASS
- implement-1:commit-7: PASS
- close-out:dispatch-0: PASS

### Slice 365: overview command, implementation complete

- **Delivered:** `/sq:overview` and `$sq-overview`, an instruction that writes a nine-section overview of a project for people who do not build it, from its initiative plan or slice plans and its concept. Gaps are marked, not filled. Also its capability entry, a README section (#247), a sentence in the onboarding `handoff` step, and a test that keeps the two command files the same. No Python under `src/` changed.
- **What the walkthrough changed:** 19 Sonnet runs over 13 projects. One document described planned delivery routes as working, because the concept is written in the present tense; Approach is now worded as intended unless the plan calls it done. One reply ended without the document's path; the Reply section now rules that out.
- **Also corrected:** initiatives 380, 400, 420 and 440 said `not_started` in the initiative plan although they had shipped.
- **Next:** code review and merge (Phase 7).

## 20261230

### Release 0.26.16

- **Contents:** slice 958, effort for one review or one pipeline step (#357), with its follow-up for steps that name no model (PR 469). Architecture reviews that walk the design as the person who runs it (#318). Fixes: `sq review pr` worktree errors (#350, #362), `sq replay` parent conflicts (#409). The printable cheat sheet (PR 251) and a test of its commands (PR 470).


**p456: devlog-11**
- design-0:cf-op-0: PASS
- design-0:cf-op-1: PASS
- design-0:cf-op-2: PASS
- design-0:dispatch-3: PASS
- design-0:review-4: PASS (verdict: FAIL)
- design-0:checkpoint-5: PASS
- design-0:commit-6: PASS
- revise-design:dispatch-0: PASS
- revise-design:review-1: PASS (verdict: CONCERNS)
- revise-design:commit-2: PASS
- revise-design:dispatch-3: PASS
- revise-design:commit-4: PASS
- tasks-2:cf-op-0: PASS
- tasks-2:cf-op-1: PASS
- tasks-2:cf-op-2: PASS
- tasks-2:dispatch-3: PASS
- tasks-2:review-4: PASS (verdict: CONCERNS)
- tasks-2:checkpoint-5: PASS
- tasks-2:commit-6: PASS
- revise-tasks:dispatch-0: PASS
- revise-tasks:commit-1: PASS
- summary-4:summary-0: PASS
- compact-5:compact-0: PASS
- summary-6:summary-0: PASS
- branch-7:branch-0: PASS
- implement-8:cf-op-0: PASS
- implement-8:cf-op-1: PASS
- implement-8:cf-op-2: PASS
- implement-8:cf-op-3: PASS
- implement-8:dispatch-4: PASS
- implement-8:review-5: PASS (verdict: CONCERNS)
- implement-8:checkpoint-6: PASS
- implement-8:commit-7: PASS
- close-out:dispatch-0: PASS
- revise-code:dispatch-0: PASS
- revise-code:review-1: PASS (verdict: PASS)
- revise-code:commit-2: PASS

### Release 0.26.15

- **Contents:** #459 (`sq review pr --post` and `sq pr create` work with a GitHub App's installation token; PR 464); #428 (`sq pipelines list` leaves out a pipeline whose file is broken; PR 465).

## 20261229

### Release 0.26.14

- **Contents:** #375 (a loop's collapse leaves a commit made by someone else alone; PR 462); #351, #361, #421, #422, #423 (split tasks reviews: old parts archived, `sq pr create` reads every part; PR 463); `cf_build_context` selects the overridden phase's prompt (PR 461).

### Release 0.26.13

- **Contents:** `sq review pr` reviews the config files of a pull request that has no source files, where it refused one (PR 460).

### Release 0.26.12

- **Contents:** #399 (a rerun `implement` step is told about uncommitted work an earlier attempt may have left; PR 458).

### Release 0.26.11

- **Contents:** slice 204 (a merge needs code that was reviewed and that passed the project's own checks), with its follow-ups in PRs 456 and 457; #328 (issue text by outsiders stays away from the fix agent); #442 (unreadable frontmatter is sent back once).

## 20261228

**p456: devlog-11**
- design-0:cf-op-0: PASS
- design-0:cf-op-1: PASS
- design-0:cf-op-2: PASS
- design-0:dispatch-3: PASS
- design-0:review-4: PASS (verdict: FAIL)
- design-0:checkpoint-5: PASS
- design-0:commit-6: PASS
- revise-design:dispatch-0: PASS
- revise-design:review-1: PASS (verdict: CONCERNS)
- revise-design:commit-2: PASS
- revise-design:dispatch-3: PASS
- revise-design:review-4: PASS (verdict: FAIL)
- revise-design:commit-5: PASS
- revise-design:commit-4: PASS
- tasks-2:cf-op-0: PASS
- tasks-2:cf-op-1: PASS
- tasks-2:cf-op-2: PASS
- tasks-2:dispatch-3: PASS
- tasks-2:review-4: PASS (verdict: CONCERNS)
- tasks-2:checkpoint-5: PASS
- tasks-2:commit-6: PASS
- revise-tasks:dispatch-0: PASS
- revise-tasks:commit-1: PASS
- summary-4:summary-0: PASS
- compact-5:compact-0: PASS
- summary-6:summary-0: PASS
- branch-7:branch-0: PASS
- implement-8:cf-op-0: PASS
- implement-8:cf-op-1: PASS
- implement-8:cf-op-2: PASS
- implement-8:cf-op-3: PASS
- implement-8:dispatch-4: PASS
- implement-8:review-5: PASS (verdict: CONCERNS)
- implement-8:checkpoint-6: PASS
- implement-8:commit-7: PASS
- close-out:dispatch-0: PASS
- revise-code:dispatch-0: PASS
- revise-code:review-1: PASS (verdict: CONCERNS)
- revise-code:commit-2: PASS
- revise-code:dispatch-3: PASS
- revise-code:review-4: PASS (verdict: CONCERNS)
- revise-code:commit-5: PASS

## 20261227

### Release 0.26.10

- **Contents:** reviews of other people's pull requests are no approval, and a fork's submodules are not fetched (PR 448); `sq review` and `sq pr` work without the configured `cwd` folder (#449, PR 450); `pipeline.on_pause_kinds` says which pauses the pause command answers, and the monitor leaves those alone (#451, PR 453). Slices 388 and 391 dropped: agent-kit's agent-review watches pull requests

### Release 0.26.9

- **Contents:** security: a reviewer reads only the checkout it reviews, and a Codex reviewer ignores the checkout's own `.codex` folder and has no MCP servers, apps or web access (PR 447)

### Release 0.26.8

- **Contents:** agents can stop only processes they started, macOS and Linux (PR 444); `/sq:monitor` leaves agent questions to the pause command (PR 445); current `typer`, no upper limit (PR 446)

### Release 0.26.7

- **Contents:** slice 390 (`sq review pr --judge` sorts findings into Block, Fix, Skip and Drop), incomplete reviews never post PASS after `--drop` (#424), opt-in recipe `sonnet-ember` (PR 441)

## 20261226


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

### Slice 390: Sort PR Findings Into Block, Fix, Skip and Drop — Implementation Complete

- **Delivered:** `sq review pr --judge` gives each `concern` and `fail` finding one of four answers. Block and Fix are posted, with threads that say whether they block; a Skip is one line in the summary; a Drop is not posted. Only a Block makes the verdict `FAIL`. It also works without `--post` and with `--from`.
- **The judge:** `sonnet` by default, `--judge-model` for another one. The config key `review.pr_judge_model` is gone, and `sq config unset` now removes keys squadron does not know.
- **Measured on the 123 pull requests:** 231 of the 248 bugs the reviews found are in Block or Fix (the bar was 230, the trial had 236), 17 in Skip, none of them high or critical, and no answer was missing. One run, $15.16 at list price. Details: `RESULTS.md` in `review-recall-results/20261122-martian/`.
- **For 388:** `check_judge_options`, `run_judge` and `apply_judgement`; the returned review's verdict says whether to hold the pull request. In the live run `haiku` answered Fix where `sonnet` answered Block, for a new function with no caller yet, so the choice of judge matters.
- **Checks:** 15,072 tests pass. The live run used draft pull request #443, now closed.

### Release 0.26.6

- **Contents:** pipelines, recipes and review templates are read with the faster YAML parser (#437). CI and tests: parallel tests (#436), test isolation (#438), tests split over two machines and the named Python versions tested (#439).

### CI runs the tests in parallel

- **Delivered:** each CI job runs the suite on all four cores (`scripts/test-parallel`, #436), in 10 to 16 minutes instead of 34 to 38. The 20 tests marked `timing` assert short time limits and run alone afterwards.
- **Split over two machines (#439):** `--shard 1/2` and `2/2` together run every test. A full pass takes 8 to 9 minutes.
- **Python versions (#439):** the job named 3.12 had been running 3.13, because `.python-version` overrode the matrix. CI now tests 3.12 and 3.13, and 3.14 with the newest libraries, which is what a new install gets.
- **For new tests:** they share the machine with other workers. Write only below `tmp_path`. A test that writes into this checkout or starts the real Context Forge server needs an `xdist_group`.
- **Red `main` after the merge:** GitHub sets `XDG_CONFIG_HOME`, so every test's `cf` shared one project registry (#438). `cf` loses changes when two commands run at once: context-forge#157.
- **Also:** pipelines, recipes and review templates are read with the faster YAML parser (#437).

### Release 0.26.5

- **Contents:** slices 483 (`sq-mcp`, the MCP server) and 484 (`--background` for reviews); `sq run --background` in a new install (`typer` pin); fix #433 (the compact step of `P56` and `P456` with a model alias, #434).
- **CI:** the new job `newest-libraries` runs the suite with the newest libraries a new install can get, and a release needs it (#435). `hermetic` has 60 minutes, because the suite had grown to its old limit of 30.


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

### Slice 484: Background Reviews and Review Tools — Implementation Complete

- **Delivered:** `--background` for `sq review slice`, `tasks`, `arch`, `code` and `pr`, with the start document of `sq run --background`. `sq runs wait` takes the id of a review, and `sq runs list` and `prune` take `--kind run|review|all`. The MCP server has a ninth tool, `start_review`, and `list_runs` and `check_run` cover reviews.
- **For Amoeba:** `sq runs wait --json` and each entry of `sq runs list --json` have a new key `review`, `null` for a run. The start document has it too. `sq runs list` without `--kind` still lists runs only, so every entry still has a pipeline. A review has `kind` `review` and `pipeline` `null`.
- **Where things are:** the records and logs are in `~/.config/squadron/background-reviews`, and nothing but `sq runs prune` removes them. A review without a slice, initiative or pull request is saved in `~/.config/squadron/reviews/unnamed`.
- **Found by the full test run:** `sq review ... --no-save` worked out where to save before it knew that it would not. It no longer does.
- **Known limit:** two reviews that save the same file at the same moment can have one save refused, as before this slice. The refused review ends as `not_saved`. A background review meets this only beside a foreground one.
- **Checks:** 14,897 tests pass, and the suite passes in the hostile environment. The posting check used draft pull request #432, now closed.

## 20261225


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

### Slice 483: MCP Server for Pipelines — Implementation Complete

- **Delivered:** `sq-mcp`, a stdio MCP server that is installed with squadron, with eight tools: `list_pipelines`, `start_pipeline`, `resume_run`, `list_runs`, `check_run`, `read_review`, `record_finding_outcome` and `report_usage`. Its `instructions` say in what order to use them and what to do when a run pauses. `docs/MCP.md` has the setup.
- **Also new:** `sq review show [--json]` and `sq review outcome set --json`. Outcome records are changed under a lock, so an outcome recorded while a pipeline writes its reviser's answers is kept.
- **Found by the walkthrough:** `sq run --background` crashed in a new install. `typer` 0.26 and later have their own copy of `click`; the lockfile held 0.24, so no test saw it. `typer` is now kept below 0.26. This is the second such case after `mcp` 2.x (#74): CI tests only the locked versions.
- **Clients:** Claude Code passes its whole environment to the server. Codex passes only a few variables, so provider keys need `env_vars`.
- **For 484:** a tool is a `ToolSpec` in the table of `mcp_server/server.py` with its sentence in `capabilities.toml`; `run_start()` runs `sq` and passes a start document on. Add `review-work` to `INTRODUCED_CAPABILITIES`.
- **Checks:** 14,379 tests pass, and the suite passes in the hostile environment.

### Release 0.26.4

- **Contents:** the Context Forge tool bridge on `mcp` 2.x (#74, #431). With the 2.x that a new install gets, every successful call came back as an error; the lockfile held 1.26.0, so CI did not see it. 1.x is no longer supported.

### Release 0.26.3

- **Contents:** slices 957 (Claude Code's `/code-review` as a reviewer), 480 (`sq overview`), 481 (how to continue a run, in JSON and at the end of `sq run`) and 482 (`sq run --background`); fix #429 (`--model` on a resume, #430).
- **CI:** 482's tests failed on GitHub because Typer colours its output there. The suite now switches that off in `tests/_hermetic.py`.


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

### Slice 482: Background Runs — Implementation Complete

- **Delivered:** `sq run ... --background` and `sq run --resume <run-id> --background` start the run in a process of its own and print one JSON object, a receipt or a failure with a kind. The run goes on when the caller's window or session ends. `--new` starts a run although one of the same work is paused.
- **New key for the report to Amoeba:** `log_path`, in the outcome document (`sq runs wait --json`) and in each entry of `sq runs list --json`. It is the absolute path of the log a background run writes, and `null` for a run that was never in the background. No existing key changed its name or meaning.
- **Also changed:** of two resumes of one run at the same moment, only one gets it. The run lock file holds the process id of its holder. `sq auth status` and `sq doctor` accept a server on localhost without a key.
- **Measured:** a receipt takes about 2 seconds. The limit of 35 seconds held in the three longest failures, at 28.1 seconds or less.
- **Found, not changed:** `sq run --resume --model X` has no effect on steps whose model is `"{model}"` (#429).
- **For 484:** `start_worker()`, the worker, `cli/background/start.py` and `StartFailure` know nothing about runs, so `sq review` can use them.
- **Reviewed and merged:** code review CONCERNS, then PASS after one fix; merged into local `main` at e0fb45ce.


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

### Slice 481: Run Outcomes for Outside Callers — Implementation Complete

- **Delivered:** the JSON of `sq runs wait` and `sq runs list` says how a run continues, and the end of `sq run` prints the same commands from the same table. A run's pipeline is looked up where the run started. `sq runs list --project DIR`, and `--json` and `--cwd` for `sq pipelines list` and `show`.
- **New keys of `sq runs wait --json`, for the report to Amoeba** (no existing key changed its name or meaning):
  - `kind`: `run`. Slice 484 adds `review`. Absent for `not_found` and `unreadable`, which keep their two keys.
  - `resume_options`: the ways to continue, in the order the terminal prints them. An empty list: paused, and should not be resumed. `null`: nothing to continue, or it cannot be determined (a warning on stderr names the cause).
    - `action`: `resume`, `answer`, `accept` or `retry_flagged`; match on this.
    - `argument`: `--instructions`, `--decision`, `--flagged` or `null`.
    - `value`: `accept` or `null`; `null` for `answer`, whose text the caller supplies.
    - `needs_terminal`: `true` when only a person at a terminal can use the command.
    - `description`: a few words for reading; the wording may change.
    - `command`: the whole command; for `answer` it holds the placeholder `<answer>`.
  - `unfinished_pause`: the `checkpoint` object of an earlier pause that a failed or orphaned run still has to answer; else `null`.
  - `untrusted_text`: a fixed list of the keys whose text can come from a model, a document or a provider.
  - `checkpoint.message`: the error text of the paused step's last failed action, such as the `BLOCKED:` line; `null` when no action failed. `reason` keeps its meaning.
  - `checkpoint.has_pause_command`: `true` when this pause starts `pipeline.on_pause_command`, `false` when it does not, `null` for older records.
- **New keys of a `sq runs list --json` entry:** `kind`, `resume_options`, `unfinished_pause` and `untrusted_text` as above (without the `failure` keys), the two under `checkpoint`, and `project_root`: the root of the checkout the run started in, `null` for older records.
- **Values that change:** `checkpoint.max_rounds` was `null` when a project's own pipeline was looked up from another directory. It now has its value.
- **Behavior to know:** a pause command configured after a run paused is not started for that pause. A default `sq runs prune` keeps finished runs of a project's own pipeline that it removed from another directory before.
- **Checked:** the listing of 99 real runs by the old and the new code has no changed value; `wait` takes 0.8 seconds and a listing of 198 runs 0.9. The walkthrough's output is in the design.
- **For later slices:** `docs/AGENT-OVERVIEW.md` is at its limit of 1,200 words.
- **Reviewed and merged:** the code review ended at CONCERNS with its three findings fixed or answered; merged into local `main` at cb7961fb. The report to Amoeba follows 482, as the slice plan says.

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

### Slice 480: Agent Overview — Implementation Complete

- **Delivered:** `sq overview` prints `docs/AGENT-OVERVIEW.md` unchanged from a wheel or a checkout, and `sq --help` points to it. `src/squadron/data/capabilities.toml` holds what each of the 11 capabilities does and when to use it. The README, the page, the `/sq:` commands and the Codex skills carry those sentences, and `tests/docs/test_capability_texts.py` names every text that differs.
- **Commits:** 7dd9baa4 bundled file lookup; 3d13dc74 shared skill parser; c28e7e12 capability file; 9414648d Claude Code commands; b5fac131 Codex skills; a3bda068 example parser; b6d1f72d the page; fba5a238 `sq overview`; e3f413c8 README; 14abeec8 command reference and changelog; ee37f865 fresh-agent check.
- **Tests:** 13611 passed, 9 skipped; ruff and pyright clean.
- **Fresh-agent check:** haiku, given only the page, answered all six tasks correctly on the first run. The answers are in the design.
- **Found:** the `fix` and `fix-reviewed` pipelines commit but do not take the lock that allows one run per checkout. The page and the design now say so.
- **For later slices:** the page has 1,197 of its 1,200 words, so a slice that adds to it has to cut something or raise the limit.
- **Reviewed and merged:** code review CONCERNS, then PASS after one fix; merged into local `main` at 43812214.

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