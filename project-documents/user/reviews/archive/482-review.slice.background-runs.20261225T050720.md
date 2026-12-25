---
docType: review
layer: project
reviewType: slice
slice: background-runs
conventionsSource: none
projectRules: [general.md]
project: squadron
verdict: FAIL
verdictSource: stated
sourceDocument: project-documents/user/slices/482-slice.background-runs.md
aiModel: claude-haiku-5-5
aiProfile: sdk
status: complete
dateCreated: 20261224
dateUpdated: 20261224
reviewedSha: 2495c1de49a17656dd4d5b76876f4130024450e7
reviewedBlob: 45e9c1e48e91707b863447e3253d076995fc784b
reviewedBlobCurrent: false
toolsGiven: [read_file, list_files, grep]
toolCallsMade: 53
injected:
  - key: input
    path: "project-documents/user/slices/482-slice.background-runs.md"
    chars: 24087
    sha256: 780aa5276da812717ad5ebd23bb5d3c8efdde3946c2338dd75876e28f490e21e
    whole: true
  - key: against
    path: "project-documents/user/architecture/480-arch.agent-facing-interface.md"
    chars: 20006
    sha256: b80e5c5a7d231ea236ba99af039fd5e2606d1d5265a6b5940bf659b9487c0e56
    whole: true
filesRead:
  - "project-documents/user/architecture/480-slices.agent-facing-interface.md"
  - "project-documents/user/slices/481-slice.run-outcomes-for-outside-callers.md"
  - "project-documents/user/slices/480-slice.agent-overview.md"
  - "src/squadron/cli/commands/run.py"
  - "src/squadron/pipeline/run_lock.py"
  - "src/squadron/pipeline/state.py"
  - "src/squadron/cli/commands/run_directory.py"
  - "src/squadron/pipeline/run_heartbeat.py"
  - "tests/core/test_file_lock.py"
  - "tests/cli/commands/test_run_lock_cli.py"
  - "tests/cli/test_runs_command.py"
  - "src/squadron/providers/auth.py"
  - "src/squadron/cli/commands/auth.py"
  - "src/squadron/cli/commands/runs.py"
  - "src/squadron/pipeline/run_prune.py"
  - "src/squadron/pipeline/run_liveness.py"
  - "src/squadron/providers/profiles.py"
  - "src/squadron/pipeline/executor.py"
searches:
  - "list_files project-documents/user/**/*480* in ."
  - "list_files project-documents/user/slices/481* in ."
  - "list_files **/cli/commands/run.py in ."
  - "list_files **/pipeline/{state,run_lock,run_outcome,run_listing}.py in ."
  - "list_files **/providers/auth.py in ."
  - "grep ^def |^async def |Exit\\(|typer\\.Option\\(|\"--[a-z-]+\" in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/run.py"
  - "grep def enter_run_directory|def checkout_root|def find_git_root|class RunHeartbeat|def resolve_auth_strategy_for_profile|def is_live|def project_run_lock|LOCK_MODULE|def check_lock_support|def lock_exclusive_nowait|RunDirectoryUnknownError|project_root in /Users/manta/source/repos/manta/squadron/src"
  - "grep \"(liveness|orphaned|unowned|stale|live)\"|def _resume_|\"status\"|\"checkpoint\"|\"failure\"|\"resumed\"|keys|\"run_id\" in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/run_outcome.py"
  - "grep --timeout|--after|--json|Removed |def prune|def wait|def list_|def _prune|\"--yes\"|--yes in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands"
  - "grep def auth_status|def status|resolve_auth_strategy_for_profile|claude|is_signed|signed_in in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/auth.py"
  - "grep class Liveness|STALE|ORPHANED|UNOWNED|LIVE =|def is_live in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/run_liveness.py"
  - "grep project_run_lock|squadron-run.flock|\\.flock in /Users/manta/source/repos/manta/squadron"
  - "grep project_run_lock\\(|RunLockHeldError|RunLockError in /Users/manta/source/repos/manta/squadron"
  - "grep read_text\\(\\) == \"\"|st_size == 0|== b\"\"|lock.*empty|empty.*lock|flock.*read|\\.flock\"\\)\\.read|keys\\(\\) ==|set\\(.*\\) == \\{|sorted\\(.*keys|\"log_path\"|project_root in /Users/manta/source/repos/manta/squadron/tests"
  - "grep StartFailure|background|--background|typer\\.Exit\\(2\\)|exit_code == 2|exit_code == 1 in /Users/manta/source/repos/manta/squadron/tests/cli/commands/test_run_lock_cli.py"
  - "grep on_exhaust|\"until\"|review\\.pass|\"checkpoint\"|\"kind\" in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline"
  - "list_files {pyproject.toml,.github/workflows/*.yml,docs/COMMANDS.md,CHANGELOG.md,docs/PIPELINES.md} in /Users/manta/source/repos/manta/squadron"
  - "grep class InteractiveLogin|def is_valid|requires-python|runs-on|python-version|pyright|ruff in /Users/manta/source/repos/manta/squadron"
  - "grep def discover_pipelines|project-documents|def project_pipelines_dir|PIPELINES_DIR|user/pipelines in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/loader.py"
  - "grep which\\(|\"cf\"|ContextForgeNotAvailable\\( in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep def apply_prune|def plan_prune|def _remove|glob\\(|unlink|REPORT_JSON_SUFFIX|stem|with_suffix|\\.log in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline"
  - "grep is_valid|def _resolve|oauth|claude_code|class .*Login|subprocess|credentials in /Users/manta/source/repos/manta/squadron/src/squadron/providers/claude"
  - "grep class .*Auth.*Strategy|class .*Claude.*|def is_valid in /Users/manta/source/repos/manta/squadron/src/squadron/providers"
  - "grep def report_sibling_paths in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep _SessionStrategy|AuthType\\.SESSION|SESSION =|\"session\" in /Users/manta/source/repos/manta/squadron/src"
  - "grep typer\\.prompt|typer\\.confirm|input\\(|isatty\\(\\)|INTERACTIVE|interactive_checkpoint|needs_terminal in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep ^USAGE_EXIT|USAGE_EXIT\\s*= in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep REJECTED\\s*=|class ResumeExit in /Users/manta/source/repos/manta/squadron/src/squadron"
sectionsInDocument: 37
sectionsCovered: 37
effort: xhigh
turns: 54
promptTokens: 3788206
cachedTokens: 3525278
cacheWriteTokens: 262884
completionTokens: 158685
durationSeconds: 664.1
costUsd: 0.701886
costBasis: provider
runId: run-20261225-slices-plan-2a7f93be
squadronVersion: 0.26.2
findings:
  - id: F001
    severity: fail
    category: state
    summary: "A start that fails after `go` leaves a record and a dangling log, against the design's own criteria"
    location: "project-documents/user/slices/482-slice.background-runs.md:316-317"
  - id: F002
    severity: concern
    category: consistency
    summary: "Exit codes contradict the existing exits"
    location: "src/squadron/cli/commands/run.py:1291"
  - id: F003
    severity: concern
    category: error-handling
    summary: "`missing_parameter` is unreachable as designed, so walkthrough step 4 fails"
    location: "src/squadron/cli/commands/run.py:146"
  - id: F004
    severity: concern
    category: testability
    summary: "Walkthrough step 2 depends on indented JSON that D4 does not specify"
    location: "project-documents/user/slices/482-slice.background-runs.md:388-389"
  - id: F005
    severity: concern
    category: consistency
    summary: "The launcher's responsibilities are assigned in two incompatible ways"
    location: "project-documents/user/slices/482-slice.background-runs.md:85-88"
  - id: F006
    severity: concern
    category: integration
    summary: "The handshake's seam in `run()` is missing, and the 484 reuse is unspecified"
    location: "project-documents/user/slices/482-slice.background-runs.md:83-92"
  - id: F007
    severity: concern
    category: state
    summary: "Log removal misses the prune module that `sq runs prune` uses"
    location: "src/squadron/pipeline/run_prune.py:211"
  - id: F008
    severity: concern
    category: integration
    summary: "The launcher-to-worker channel is unspecified"
    location: "project-documents/user/slices/482-slice.background-runs.md:130-131"
  - id: F009
    severity: concern
    category: error-handling
    summary: "Socket and log failure modes are not all handled"
    location: "project-documents/user/slices/482-slice.background-runs.md:158-162"
  - id: F010
    severity: concern
    category: state
    summary: "The holder's pid is written into an append-mode lock file"
    location: "src/squadron/pipeline/run_lock.py:119"
  - id: F011
    severity: concern
    category: concurrency
    summary: "A stale run can be resumed in the background"
    location: "src/squadron/pipeline/run_liveness.py:99"
  - id: F012
    severity: concern
    category: concurrency
    summary: "Two background resumes of a non-mutating run can race, and the claim's refusal has no kind"
    location: "project-documents/user/slices/482-slice.background-runs.md:273-275"
  - id: F013
    severity: concern
    category: security
    summary: "Resume ids reach file paths without validation"
    location: "src/squadron/pipeline/state.py:445"
  - id: F014
    severity: concern
    category: error-handling
    summary: "D4's kind table has no kind for an invalid `--run-id`, and the two git kinds cannot be told apart"
    location: "project-documents/user/slices/482-slice.background-runs.md:201-219"
  - id: F015
    severity: concern
    category: alignment
    summary: "A background resume of an interactive checkpoint silently pauses again"
    location: "src/squadron/pipeline/executor.py:437"
  - id: F016
    severity: concern
    category: scope
    summary: "The options a new background run accepts are not decided"
    location: "project-documents/user/slices/482-slice.background-runs.md:279-280"
  - id: F017
    severity: concern
    category: dependencies
    summary: "Dependencies omit 480, although 482 edits 480's page, and the edit is outside the plan entry"
    location: "project-documents/user/slices/482-slice.background-runs.md:6-7"
    conflictsWith: "project-documents/user/architecture/480-slices.agent-facing-interface.md"
  - id: F018
    severity: note
    category: dependencies
    summary: "Interfaces Required omits several interfaces the design uses"
    location: "project-documents/user/slices/482-slice.background-runs.md:74-77"
  - id: F019
    severity: note
    category: testability
    summary: "The claim about the empty lock file overstates the existing tests"
    location: "tests/core/test_file_lock.py:55"
  - id: F020
    severity: note
    category: testability
    summary: "The 40-second bound leaves out the launcher's start-up, and the `started` wait has no named constant"
    location: "project-documents/user/slices/482-slice.background-runs.md:169-173"
  - id: F021
    severity: note
    category: consistency
    summary: "The Claude exemption's stated reason does not match the code"
    location: "src/squadron/providers/auth.py:221"
  - id: F022
    severity: note
    category: docs
    summary: "The Amoeba report must list `log_path`"
    location: "project-documents/user/slices/482-slice.background-runs.md:302"
  - id: F023
    severity: note
    category: alignment
    summary: "Resuming a directory-less record in the caller's directory is a deliberate departure from the architecture"
    location: "project-documents/user/slices/482-slice.background-runs.md:132-134"
  - id: F024
    severity: note
    category: proportionality
    summary: "The size is justified; the trims are small"
    location: "project-documents/user/slices/482-slice.background-runs.md"
  - id: F025
    severity: pass
    category: consistency
    summary: "Claims about existing code that check out"
    location: "project-documents/user/slices/482-slice.background-runs.md:226-239"
---

# Review: slice — slice 482

**Verdict:** FAIL
**Model:** claude-haiku-5-5

## Findings

### [FAIL] A start that fails after `go` leaves a record and a dangling log, against the design's own criteria

Success criteria 316-317 require "no run record, no log and no worker process" after a failed new start, and "the record unchanged" after a failed resume. Test case 451-452 says that when `go` was sent and `started` does not arrive, the worker is stopped "and the message names the run if a record exists". D3 (158-159) records the run on `go`, and D8 (273-275) claims it on `go`, so a record exists in that window. D9 (289) then removes the log "when a new run does not start", which leaves the surviving record with a `log_path` to a deleted file. The architecture (line 91) says nothing is left "half started" once the bound passes. Choose one behaviour. Either keep the record and log, report the run id in the failure document, and mark the run as orphaned and resumable (481 already supports that), then reword 316-317 to "before `go`". Or undo the record. For a resume, say what the record shows after the claim.

### [CONCERN] Exit codes contradict the existing exits

D4 says "Exit code 0 for a receipt and 1 for a failure" (198-199). The "How a kind gets there" paragraph says a converted exit keeps "the same code, so a plain `sq run` ... exits as it does now" (221-223). Today the checkout lock exits 2 (run.py:1291), and `test_run_lock_cli.py:112, 123, 133, 157` assert it. `--decision accept` on a non-loop step exits `USAGE_EXIT` = 2 (run.py:342; `run_item.py:34` = `ResumeExit.REJECTED`), which D4 maps to `invalid_parameter` (211) and so would become exit 1. "All steps already completed" exits 0 (run.py:1671-1673), but D4 maps it to failure `nothing_to_resume` (208). State the exit for each kind, and where it differs from the plain command.

### [CONCERN] `missing_parameter` is unreachable as designed, so walkthrough step 4 fails

`_resolve_target` raises `typer.BadParameter` when a required target is missing. Click turns that into a usage message with exit 2, not a `StartFailure`. D4 converts only places "that print an error and exit" (221-223). The worker would end without `ready`, and the launcher would report `start_failed` with the usage text. Walkthrough line 418 expects `[null,"missing_parameter"]` (line 423). The same applies to `BadParameter` from `_check_max_cost` (run.py:156), `_check_io_dir` (165, 167) and `_apply_param_overrides` (187), which D4 meant to be `invalid_parameter` (211). Convert these before `ready` into the matching kinds, and say so in the "How a kind gets there" paragraph.

### [CONCERN] Walkthrough step 2 depends on indented JSON that D4 does not specify

The pty script reads until `b"\n}"`. That sentinel appears only if the receipt is printed indented, and the example at 180-192 is indented. D4 (178) says only "One JSON object on stdout". With compact output the loop never matches, blocks until the `sleep 60` ends, then fails on EIO. State in D4 that the document is indented, or change the read to one line.

### [CONCERN] The launcher's responsibilities are assigned in two incompatible ways

The table says the launcher "Knows nothing about runs, so 484 can use it" (85), and gives the run id, log and option checks to `run_background.py` (88). D1 (128-129) gives the launcher option checks, the run id and "reading the record of a run to be resumed". D9 (287) has it create the log. These cannot all hold, and 484 is told to reuse the launcher on the first reading. Split the generic part (process start, socket, bound, kill) from the run part (record read, run id, log, option checks), and name the call between them.

### [CONCERN] The handshake's seam in `run()` is missing, and the 484 reuse is unspecified

D3 (163-165) sends `ready` "just before `init_run()` or the claim" and `started` "inside the heartbeat". In the code those points are inside `_run_pipeline` (run.py:356-450): `_check_cf` at 409, `init_run` at 420, `RunHeartbeat` at 445-450. `claim()` runs in `RunHeartbeat.__aenter__` (run_heartbeat.py:42-49; state.py:541-561), which also needs a `log_path` argument for D8. None of `run_heartbeat.py`, `_run_pipeline`, or the claim change is in the table. Special Considerations (497-498) says `run.py` "gets only the options and the converted exits", which this contradicts. The 484 integration (300-301) says the launcher and worker "take any sq command line", but the handshake calls are run-specific. Name a small hook that a command can call (`ready()`, `started(record)`, and the kind mapping), and list the files it touches.

### [CONCERN] Log removal misses the prune module that `sq runs prune` uses

The table (90) says `state.py`'s "both prunes remove the log". `sq runs prune` goes through `plan_prune` and `apply_prune` in `run_prune.py` (211-227). That deletes the state file and `report_sibling_paths()` (`batch_report.py:72-83`), which matches only the report suffixes, so `<run id>.log` is never removed. The automatic prune is `StateManager.prune` (`state.py:926-950`), which unlinks only the state file. Name `run_prune.py` and `batch_report.py`, and say how each builds the log path.

### [CONCERN] The launcher-to-worker channel is unspecified

D1 gives the worker `sys.argv[1:]` unchanged, so the command line cannot carry the socket fd, the run id or the log path. D2 (147-148) says launcher and worker share a socket pair. Nothing says how the fd, run id and log path reach the worker. If an environment variable is used, the pipeline's agents inherit it, so the worker must remove it. Name the channel.

### [CONCERN] Socket and log failure modes are not all handled

Handled: launcher killed before `go`, Ctrl-C, bound passed, `go` without `started`, and worker raising before `ready` (224 gives `start_failed`). Not handled: the worker is killed (SIGKILL, OOM) after `ready` and before `go`, so the launcher's write of `go` fails with EPIPE; read or write errors on the socket generally; and creating or appending the log (permissions, full disk). The rule for new I/O paths requires an explicit handling for each, with the kind it gives and the cleanup.

### [CONCERN] The holder's pid is written into an append-mode lock file

`project_run_lock` opens the lock with `lock_path.open("a")`. A pid written after acquiring is appended after whatever the file already holds. D7 says "An old id left in the file means nothing" (262-263), but the refused worker reads the first line, which is the old id. `holder.pid` would then name a process that is gone, and `run_id` would be looked up against the wrong owner. Say that the holder truncates and rewrites after acquiring (`seek(0)`, `truncate()`, write, flush), and that the reader takes the last complete line. The warning path (264-265) already covers a failed write.

### [CONCERN] A stale run can be resumed in the background

D4 (207) says `run_live` means "already being worked on", but the check the design inherits, `is_live()`, is true only for `LIVE` (`run_liveness.py:99-112`). So `_refuse_live_run` (run.py:302-314) and `claim()` (state.py:552) both allow a stale run to be taken over. The architecture (line 101) says a run that reads `stale` may still be working and is not resumed. A background resume of a stale run would therefore start a second worker on it. Either refuse stale in the background path with `run_live` and its holder, or state explicitly that the caller decides, and say which.

### [CONCERN] Two background resumes of a non-mutating run can race, and the claim's refusal has no kind

Only mutating pipelines take the run lock (`run.py:1285-1286`). For a non-mutating pipeline, the only guard is `claim()`'s owner check, and its own docstring says the check and write are not atomic (`state.py:544-545`). The pre-check (before `ready`) and the claim (after `go`) are separated by the whole handshake, so two resumes can both pass the pre-check. The second claim then raises `RuntimeError` after `go`. D4 does not map that to `run_live`, so it becomes `start_failed` with a traceback in the log. Architecture line 101 requires the run lock and the liveness check to stop two resumes at once. Map the claim's refusal to `run_live`, decide whether background resumes need a per-run lock, and add a test for two simultaneous background resumes. Test Cases (458-459) has none.

### [CONCERN] Resume ids reach file paths without validation

`check_run_id` is applied only on the new-run path (run.py:1447-1452; `init_run` at state.py:506). `_state_path` joins the id to the runs directory (445-446), and `load` does not validate (801-810). The launcher's log path (`<runs>/<id>.log`, D9 287) is built the same way. The test at 455 passes only because no `../x.json` exists. If one exists, the record is read and claimed. Validate every id with `check_run_id` before any path is built, in the launcher, and add the test with an existing `../x.json`.

### [CONCERN] D4's kind table has no kind for an invalid `--run-id`, and the two git kinds cannot be told apart

An invalid `--run-id` raises `ValueError` (run.py:1447-1452), and no row of the table covers it, so it would fall into `start_failed`. Row 216 gives `git_missing` and `git_failed` one shared condition. `project_run_lock` raises one `GitEnvironmentError` for both cases (`run_lock.py:99-106`), and `run_git` returns None for "timed out or could not run" (101-103). The current error does not tell the two apart. Architecture line 117 requires the failure to say which one is missing. Add a kind for the invalid id, or map it to `invalid_parameter`, and say how each git kind is decided.

### [CONCERN] A background resume of an interactive checkpoint silently pauses again

The worker's stdin is `/dev/null` (D2). A pause that needs a terminal (`interactive_checkpoint`, which 481 D1 marks `needs_terminal: true`) reaches `_prompt_checkpoint_interactive`, which is not interactive and so exits at the checkpoint with a warning (437-445). D8 (271-272) says `--instructions`, `--decision` and the rest "work as in a plain resume" and refuses only by flag. The background resume would therefore do no work and pause again, with no refusal. Architecture line 46 requires refusing where `sq` would ask, and naming the argument that answers it. Refuse a background resume whose `resume_options` entry has `needs_terminal` true, with a kind, and add it to D4.

### [CONCERN] The options a new background run accepts are not decided

D8 refuses `--item`, `--flagged`, `--dry-run`, `--validate`, `--explain`, `--status`, `--prompt-only`, `--next` and `--step-done`. It is silent on `--from`, `--until`, `--producer-only`, `--strict`, `--replay` (hidden), `--pause-hook`, `--verbose`, `--param`, `--model` and `--max-cost` for a new run. `--producer-only` and `--until` change which steps run and what the record stores (run.py:1727-1733), and their checks run before `ready`. The success criteria cover only the refused list. For each option, say whether the background form accepts it, and where in the start sequence it is checked, or refuses it with a usage error.

### [CONCERN] Dependencies omit 480, although 482 edits 480's page, and the edit is outside the plan entry

Included (56) and Consumes (307-308) say 482 changes `docs/AGENT-OVERVIEW.md`, which 480 creates. Frontmatter (6-7) and Prerequisites (70) list only 481. The plan (`480-slices.agent-facing-interface.md:76` and the build order at 121) gives 482 `Dependencies: [481]` and lets 480 and 481 be built in either order, so 482 could land before the page exists. The plan entry for 482 does not list the page edit either. Either add 480 to the dependencies and to the plan entry, or move the page change to 480 or 483. The 480 page test also parses every `sq` line in the page (`480-slice.agent-overview.md:238-241`), so the new `--background` lines must land together with the option.

### [NOTE] Interfaces Required omits several interfaces the design uses

D5 uses `checkpoint.has_pause_command` (236), D8 uses the pause hook under 481's rules (272), D1 uses `RunDirectoryUnknownError` (134), and `directory_missing` comes from `enter_run_directory` (`cli/commands/run_directory.py:37-42`). None of these is listed. Add them.

### [NOTE] The claim about the empty lock file overstates the existing tests

The only existing assertion that a lock file is empty is on the generic primitive (`test_the_lock_leaves_the_file_empty`). No test checks the run lock's contents. The statement that existing tests change "where they assert an empty lock file" (326-327) is therefore inaccurate. The exact-key listing assertion (`tests/cli/test_runs_command.py:128`) is correctly identified.

### [NOTE] The 40-second bound leaves out the launcher's start-up, and the `started` wait has no named constant

The sum 30 (ready) + 5 (SIGTERM to SIGKILL) + 5 (the post-`go` wait) comes to 40. It does not include the launcher's own start-up, which 481 measured at about 0.8 s (481 Technical Requirements, lines 379-381). The post-`go` wait is also not named as its own constant. Name it, and either add the start-up to the budget or state 45 seconds. Either figure is still well inside the 60-second client limit.

### [NOTE] The Claude exemption's stated reason does not match the code

The Claude profile uses `AuthType.SESSION` (`providers/profiles.py:84`), and its `is_valid()` returns True with no call (`auth.py:221-222`). `sq auth status` therefore also reports it as signed in without a call. The reason "squadron cannot tell without a call" (250-251) is wrong. The behaviour is right; the reason should be that a session profile has no credential to check.

### [NOTE] The Amoeba report must list `log_path`

The plan (`480-slices.agent-facing-interface.md:126`) says the new outcome-document keys go to Amoeba after 481. 482 adds `log_path` to `runs wait --json` and `runs list --json` and says only that Amoeba ignores unknown keys. Add it to the same report.

### [NOTE] Resuming a directory-less record in the caller's directory is a deliberate departure from the architecture

Architecture line 42 says "a record without one is refused, with a request to name it." D1 keeps `sq`'s fallback to the caller's directory and puts the refusal in 483. That follows 481 D8, so it is a deliberate choice and not a conflict with the plan. But a shell user running `sq run --resume <id> --background` in the wrong directory gets an unattended run there with no warning. State in D1 whether the background form refuses, or warns in the log.

### [NOTE] The size is justified; the trims are small

Nine decisions cover what the architecture lists: receipt, JSON failures, log and cleanup, refusal over a paused run, and the bound. The three-message handshake is the smallest mechanism that meets "nothing left half started" and "no receipt for work that did not start". The trims available are: the `"kind": "run"` key is already decided in 481 D5 and can be referenced; the Included list repeats the Excluded and Success items; and the Known-limit paragraph could be one sentence in `docs/COMMANDS.md`. No cut is needed.

### [PASS] Claims about existing code that check out

Verified against the code: `find_matching_run` has no project filter (`state.py:912-924`), as D5 says. `init_run` raises `FileExistsError` for an existing given id (`state.py:507-508`), and no separate `new_run_id()` exists yet. A plain `sq run --resume` refuses a live run (run.py:1667) and a missing directory (`run_directory.py:37-42`). The lock file is opened empty (`run_lock.py:119`). `sq review --max` takes the same lock (`review_revise.py:203`). `sq runs prune` prints `Removed N run(s).` (`runs.py:199`). CI runs `uv run pytest` on `ubuntu-latest` (`.github/workflows/ci.yml:12, 38`). Python is `>=3.12` (`pyproject.toml:7`), so `-P` is available.

### Run Digest

- Response length: 27574 chars
- Response is newline-free: no
- Tool calls made: 53
- Tool calls failed: 2
- Stop reason: end_turn
- Output budget: backend default
- System prompt: preset+append
- Settings sources: none
- Reasoning characters: 0
- Effort: xhigh
- Turns: 54
- Tokens — prompt / cached / cache write / completion / reasoning: 3788206 / 3525278 / 262884 / 158685 / not computed
- Duration: 664.1 s
- Cost: $0.70 (provider)
- `## Summary` located: yes
- `## Findings` located: yes
- Finding-shaped matches — whole response: 25
- Finding-shaped matches — inside fences: 0
- Finding-shaped matches — in findings section: 25
- Finding-shaped matches — surviving validation: 25
