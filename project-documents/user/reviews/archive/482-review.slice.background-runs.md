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
reviewedSha: 03755096ecbceaabc86a37d0e991ecc549642101
reviewedBlob: f41a11c41bfdfb3d6656acf4bc32c38401999834
reviewedBlobCurrent: false
revision_number: 1
toolsGiven: [read_file, list_files, grep]
toolCallsMade: 48
injected:
  - key: input
    path: "project-documents/user/slices/482-slice.background-runs.md"
    chars: 29355
    sha256: 48e3143f70b0e7e53cf6c72bf7f5f7ee09c0de3e457837095af492c0e295b192
    whole: true
  - key: against
    path: "project-documents/user/architecture/480-arch.agent-facing-interface.md"
    chars: 20006
    sha256: b80e5c5a7d231ea236ba99af039fd5e2606d1d5265a6b5940bf659b9487c0e56
    whole: true
filesRead:
  - "project-documents/user/architecture/480-slices.agent-facing-interface.md"
  - "src/squadron/pipeline/state.py"
  - "src/squadron/pipeline/run_lock.py"
  - "src/squadron/pipeline/run_heartbeat.py"
  - "src/squadron/pipeline/run_prune.py"
  - "src/squadron/cli/commands/run.py"
  - "src/squadron/providers/auth.py"
  - "src/squadron/cli/commands/run_directory.py"
  - "src/squadron/review/git_utils.py"
  - "src/squadron/cli/commands/auth.py"
  - "src/squadron/pipeline/run_outcome.py"
  - "src/squadron/pipeline/run_listing.py"
  - "src/squadron/core/process_group.py"
  - "src/squadron/pipeline/run_liveness.py"
  - "src/squadron/pipeline/pause_hook.py"
  - "src/squadron/pipeline/steps/loop.py"
  - "src/squadron/cli/commands/runs.py"
  - ".github/workflows/ci.yml"
searches:
  - "list_files src/squadron/**/{run,state,run_prune,run_lock,run_heartbeat,run_outcome,run_listing,auth,run_background}.py in ."
  - "list_files project-documents/user/slices/481*.md in ."
  - "grep ^(async )?def |typer\\.Exit|raise |--resume|--run-id|--item|--flagged|find_matching_run|init_run|_run_pipeline|RunHeartbeat|project_run_lock|--new|--background|--dry-run|--validate|--explain|--status|--prompt-only|--next|--step-done|--producer-only|--no-pause-hook|--max-cost|--io-dir in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/run.py"
  - "grep working_directory|chdir|resolve_auth_strategy_for_profile|requires-python|def run_git|RunLiveError|RunDirectoryUnknownError|checkout_root|project_root|resume_options|new_run_id\\(|def _announce_run_id|def _held_pause_text|def _finish_run|pause_hook in /Users/manta/source/repos/manta/squadron"
  - "grep --after|--timeout|def runs_wait|def runs_list|def runs_prune|\"--json\"|help= in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/runs.py"
  - "list_files {docs/COMMANDS.md,CHANGELOG.md,docs/AGENT-OVERVIEW.md,pyproject.toml,tests/cli/**/*.py,src/squadron/cli/background/**,src/squadron/cli/main.py,src/squadron/cli/__init__.py} in /Users/manta/source/repos/manta/squadron"
  - "grep working_directory|chdir|resolve_auth_strategy_for_profile|requires-python|def run_git|RunLiveError|RunDirectoryUnknownError|checkout_root|project_root|resume_options|def new_run_id|def _announce_run_id|def _held_pause_text|def _finish_run|pause_hook|has_pause_command|log_path in /Users/manta/source/repos/manta/squadron/src"
  - "grep requires-python|^version|Programming Language :: Python :: 3\\.\\d+|\\[project.scripts\\]|^sq |^sq-|squadron\\.cli in /Users/manta/source/repos/manta/squadron/pyproject.toml"
  - "grep enter_run_directory|start_new_session|set\\(.*keys\\(\\)\\)|\\.keys\\(\\) ==|== \\{\\s*$|\"working_directory\" in /Users/manta/source/repos/manta/squadron"
  - "grep init_run\\(|Removed \\{|Removed |def report_sibling_paths|timeout == 0|timeout <= 0|def is_live|def assess_liveness|def process_alive in /Users/manta/source/repos/manta/squadron/src"
  - "grep init_run\\( in /Users/manta/source/repos/manta/squadron/tests"
  - "grep user/pipelines|on_exhaust|\"review\\.pass\"|review\\.pass|def load_pipeline|PIPELINES_DIR|pipelines_dir in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline"
  - "grep timeout in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/run_wait.py"
  - "grep REVIEW_PASS|until|requires a review|no review|must contain in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/steps/loop.py"
  - "grep REVIEW_PASS|UntilKind|until_kind|def _validate_until|review_step in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline"
  - "grep def _validate_verdict_count|no verdict|has no review|verdict-bearing action to gate|needs a review|until.*requires in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/steps/loop.py"
  - "grep squadron-run\\.flock|\\.claim\\(|set\\(doc\\)|set\\(outcome\\)|== set\\(|keys\\(\\) == |RunLockHeldError|project_run_lock\\( in /Users/manta/source/repos/manta/squadron/tests"
  - "list_files .github/workflows/*.y*ml in /Users/manta/source/repos/manta/squadron"
  - "grep == \\{|set\\(doc|keys\\(\\) in /Users/manta/source/repos/manta/squadron/tests/pipeline/test_run_outcome.py"
  - "grep resume_options|needs_terminal|has_pause_command|RunDirectoryUnknownError|project_root|checkout_root|run_outcome\\(|schema|Status:|status:|log_path|RunLiveError in /Users/manta/source/repos/manta/squadron/project-documents/user/slices/481-slice.run-outcomes-for-outside-callers.md"
  - "grep typer\\.confirm\\(|[^a-z_]input\\(|Prompt\\.ask|Confirm\\.ask|sys\\.stdin in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep ctx\\.obj|\\.obj\\b|@app\\.callback|callback\\(|def main|add_typer|app = typer\\.Typer in /Users/manta/source/repos/manta/squadron/src/squadron/cli"
sectionsInDocument: 37
sectionsCovered: 28
sectionsNotCovered:
  - "D1 \u2014 The worker runs the ordinary command and makes the checks"
  - "D2 \u2014 A process nothing of the caller's can close"
  - "D3 \u2014 Nothing is recorded until the launcher says go"
  - "D4 \u2014 The start document"
  - "D5 \u2014 A paused run of the same work"
  - "D6 \u2014 Credentials are checked before the start"
  - "D7 \u2014 Who holds the checkout"
  - "D8 \u2014 Resuming in the background"
  - "D9 \u2014 The log"
effort: xhigh
turns: 49
promptTokens: 3401957
cachedTokens: 3187287
cacheWriteTokens: 214624
completionTokens: 159441
durationSeconds: 668.7
costUsd: 0.658846
costBasis: provider
runId: run-20261225-slices-plan-2a7f93be
squadronVersion: 0.26.2
findings:
  - id: F001
    severity: fail
    category: correctness
    summary: "The worker's argv keeps `--background`, so every worker starts another worker"
    location: "project-documents/user/slices/482-slice.background-runs.md:134-137"
  - id: F002
    severity: concern
    category: state-management
    summary: "`claim()` is not atomic, so a plain resume can race a background resume"
    location: "src/squadron/pipeline/state.py:541-553"
  - id: F003
    severity: concern
    category: state-management
    summary: "`claim()` would erase `log_path` on a plain resume; new runs' `log_path` and existing two-argument callers are not addressed"
    location: "project-documents/user/slices/482-slice.background-runs.md:323-324"
  - id: F004
    severity: concern
    category: integration
    summary: "Moving `new_run_id()` out of `init_run()` is unspecified and reaches existing callers"
    location: "project-documents/user/slices/482-slice.background-runs.md:92"
  - id: F005
    severity: concern
    category: error-handling
    summary: "`git_missing` and `git_failed` cannot be told apart from what `run_git` returns"
    location: "src/squadron/review/git_utils.py:40-47"
  - id: F006
    severity: concern
    category: error-handling
    summary: "`directory_missing` is raised outside `run()`, and the component table omits that file"
    location: "project-documents/user/slices/482-slice.background-runs.md:243-249"
  - id: F007
    severity: concern
    category: state-management
    summary: "A log left without a record can never be removed, and it blocks its run id"
    location: "project-documents/user/slices/482-slice.background-runs.md:224"
  - id: F008
    severity: concern
    category: architecture-alignment
    summary: "The known limit contradicts the success criterion and the architecture goal"
    location: "project-documents/user/slices/482-slice.background-runs.md:157-159"
    conflictsWith: "project-documents/user/architecture/480-arch.agent-facing-interface.md"
  - id: F009
    severity: concern
    category: architecture-alignment
    summary: "A background resume of a record with no directory runs in the shell's directory; the architecture refuses it"
    location: "project-documents/user/slices/482-slice.background-runs.md:138-140"
    conflictsWith: "project-documents/user/architecture/480-arch.agent-facing-interface.md"
  - id: F010
    severity: concern
    category: correctness
    summary: "A stale run is not refused by the checks the design lists; `is_live` excludes it"
    location: "project-documents/user/slices/482-slice.background-runs.md:301-302"
  - id: F011
    severity: concern
    category: nfr
    summary: "The 45-second worst case is not \"well inside\" the limit the architecture asks for, and its 60-second figure has no source"
    location: "project-documents/user/slices/482-slice.background-runs.md:178-182"
  - id: F012
    severity: concern
    category: integration
    summary: "An outcome-document key that Amoeba reads is added without the report the plan requires"
    location: "project-documents/user/slices/482-slice.background-runs.md:342"
  - id: F013
    severity: concern
    category: proportionality
    summary: "Overweight: the walkthrough and prototype prose repeat what the test cases and criteria already state"
    location: "project-documents/user/slices/482-slice.background-runs.md:381-485"
  - id: F014
    severity: note
    category: under-specification
    summary: "`start_worker(argv, settings)`, `StartReport` and the receipt's `pid` are not defined"
    location: "project-documents/user/slices/482-slice.background-runs.md:86"
  - id: F015
    severity: note
    category: dry
    summary: "The SIGTERM-then-SIGKILL group kill should extend an existing helper"
    location: "project-documents/user/slices/482-slice.background-runs.md:180-182"
  - id: F016
    severity: note
    category: nfr
    summary: "The 1.3 s measurement may not include the session start that happens before `ready()`"
    location: "project-documents/user/slices/482-slice.background-runs.md:178-179"
  - id: F017
    severity: note
    category: testability
    summary: "The tests' stub model server has no profile or base URL named"
    location: "project-documents/user/slices/482-slice.background-runs.md:371-372"
  - id: F018
    severity: note
    category: testability
    summary: "Missing Test Case lines for normal or near-normal cases"
    location: "project-documents/user/slices/482-slice.background-runs.md:487-521"
  - id: F019
    severity: note
    category: correctness
    summary: "A plain `--resume ../x` is not checked"
    location: "project-documents/user/slices/482-slice.background-runs.md:500"
  - id: F020
    severity: note
    category: scope
    summary: "D7 changes the run lock for every mutating run, plain runs included"
    location: "project-documents/user/slices/482-slice.background-runs.md:63"
  - id: F021
    severity: note
    category: testability
    summary: "The walkthrough counts the developer's real runs directory"
    location: "project-documents/user/slices/482-slice.background-runs.md:457"
  - id: F022
    severity: note
    category: error-handling
    summary: "The exit-code rule overlaps for combinations of options"
    location: "project-documents/user/slices/482-slice.background-runs.md:214-217"
  - id: F023
    severity: note
    category: error-handling
    summary: "`invalid_pipeline` cannot be mapped by the catch-all"
    location: "project-documents/user/slices/482-slice.background-runs.md:230"
  - id: F024
    severity: note
    category: dependency
    summary: "The design depends on 481 names from a 481 design that is still at round 2 with FAIL"
    location: "project-documents/user/slices/482-slice.background-runs.md:75-76"
---

# Review: slice — slice 482

**Verdict:** FAIL
**Model:** claude-haiku-5-5

## Findings

### [FAIL] The worker's argv keeps `--background`, so every worker starts another worker

The worker runs `sys.argv[1:]` "unchanged" (L134-137), and that includes `--background`. L128-133 makes `run_background.py` the first thing `run()` calls, and that module calls `start_worker()`. The design never says `run()` skips that branch when a StartHook is in the Click context. So the worker starts a worker, which starts another, and the pipeline never runs. `run()` is at `src/squadron/cli/commands/run.py:1307`. Fix: the launcher drops `--background` from the argv it passes, or `run()` checks for the hook before it reaches `run_background.py`. Add a Test Case: "the worker does not start a worker."

### [CONCERN] `claim()` is not atomic, so a plain resume can race a background resume

D8 says a plain resume "that gets in between is caught by the claim" (L305-306). The claim loads the state, checks the owner, then saves. Its docstring says "The check and the write are not atomic: two simultaneous resumes of one run can both succeed" (state.py:545-546). The log flock (L303-304) excludes only other background resumes. A non-mutating pipeline takes no project lock (`pipeline_mutates`, `run_lock.py:51-65`), so a plain and a background resume can both claim. Fix: make check and write one locked step that both paths use. Add a Test Case for the plain-plus-background race.

### [CONCERN] `claim()` would erase `log_path` on a plain resume; new runs' `log_path` and existing two-argument callers are not addressed

D9 says a plain resume "leaves `log_path` as it is" (L323-324). D8 says the claim writes "the status, the new owner and `log_path` in one write" (L298-299), and RunHeartbeat passes `log_path` to it (L91). A plain resume has no path to pass, so as written the claim writes null, and `sq runs wait --json` loses the path to a log that exists. The design must say `claim()` writes `log_path` only when one is given. It must also say `init_run()` writes it for a new background run in the same write as the owner (`state.py:510-525`). `claim(run_id, owner)` is called with two arguments at `tests/pipeline/test_state.py:246, 1418, 1430, 1438`, and a required new parameter breaks all four. Test line: "plain `sq run --resume` of a background run keeps `log_path` in `sq runs wait --json`."

### [CONCERN] Moving `new_run_id()` out of `init_run()` is unspecified and reaches existing callers

L92 says `new_run_id()` is "taken out of `init_run()`" but not whether `init_run()` still generates an id when none is given. Today it does (`state.py:501-504`). `src/squadron/cli/commands/review_revise.py:254` calls `init_run(definition.name, params)` with no id, and 48 test files call `init_run`. If the default goes, those break, and the success criterion at L367-368 ("existing tests change only where they assert the exact keys of a listing entry") is false. Fix: keep `run_id=None` generating through `new_run_id()`, and let the worker pass its own id.

### [CONCERN] `git_missing` and `git_failed` cannot be told apart from what `run_git` returns

D4 gives `git_missing` for "no git on PATH" and `git_failed` for "git there and failed or timed out" (L236-237). `run_git` returns None for both a binary that cannot be run and a timeout (`git_utils.py:44-47`). `_git_dir` turns both into one `GitEnvironmentError` (`src/squadron/pipeline/run_lock.py:99-106`). The design needs its own check, for example `shutil.which("git")` before the lock, with `git_failed` for every other git fault. Each kind needs a Test Case, and the `git_missing` case needs PATH control.

### [CONCERN] `directory_missing` is raised outside `run()`, and the component table omits that file

L243-249 converts exits "in `run()`". The missing-directory exit is in `enter_run_directory()` (`src/squadron/cli/commands/run_directory.py:37-42`), which `run.py:1517` calls. The component table (L84-95) does not list that file. Unconverted, the worker reports `start_failed`, and `directory_missing` (L229) never comes back. Fix: add `cli/commands/run_directory.py` to the table and state that it raises StartFailure.

### [CONCERN] A log left without a record can never be removed, and it blocks its run id

`run_exists` covers "a run, or a log" (L224). If the launcher and worker both die after the log is created (L325-327), the log stays. The worker removes it only if the launcher is gone, and the launcher only while it is alive. `sq runs prune` scans state files only (`src/squadron/pipeline/state.py:880-888`), and `apply_prune()` (`run_prune.py:211-227`) works from records. So no command removes the log, and a later `--run-id` with that id fails with `run_exists`. Fix: prune also deletes a `<run id>.log` that has no record, and `run_exists` checks the record, not the log. Add a Test Case.

### [CONCERN] The known limit contradicts the success criterion and the architecture goal

The success criterion says a background run "finishes after its terminal is closed and every process under the caller is killed" (L354-355). D2's known limit (L157-159) says systemd's `KillUserProcesses=yes`, or a stopped container, also ends the worker. The architecture's goal is that long work "finishes when the client, its session or the server exits" (arch L28). Either the criterion must name this exclusion, or the mechanism must move the worker out of that scope (for example a separate systemd scope on Linux). That is a scope change, so the two documents have to agree on one of them.

### [CONCERN] A background resume of a record with no directory runs in the shell's directory; the architecture refuses it

L138-140 keep today's behavior, "a record without one resumes where sq was called," and leave the refusal to 483. The architecture says "a record without one is refused, with a request to name it" (arch L42), and the principle is written for the whole initiative, not only the server. The CLI background form is the one this slice adds, so it should refuse too. That needs a new kind (for example `directory_unknown`) in the table at L219-241. The foreground path (`run_directory.py:33-35`) keeps its current behavior, and the design can say so.

### [CONCERN] A stale run is not refused by the checks the design lists; `is_live` excludes it

D8 says a stale run "is refused with `run_live`" (L301-302). The checks listed at L128-133 include no liveness check. The existing checks use `is_live`: `_refuse_live_run` (`src/squadron/cli/commands/run.py:302-314`) and `claim()` (`state.py:552`). `is_live` is True only for LIVE (`src/squadron/pipeline/run_liveness.py:99-112`), so a stale run passes both, and the background claim takes it over. Fix: add an `assess_liveness` check (LIVE or STALE) to the checks at L128-133. The Test Case at L508 already expects this behavior.

### [CONCERN] The 45-second worst case is not "well inside" the limit the architecture asks for, and its 60-second figure has no source

The architecture asks for a wait "well inside a client's call limit" (arch L91, L111). The design's 45 s (L180-182, and L370) is measured against a 60 s figure it does not source. Its own timers add up to 30 s (bound) + 5 s (`started`) + 5 s (SIGKILL after the stop) = 40 s before launcher start-up, on the path where `started` never arrives. Fix: name the source of the 60 s, or lower the bound, and show the arithmetic so L370 holds.

### [CONCERN] An outcome-document key that Amoeba reads is added without the report the plan requires

482 adds `log_path` to `sq runs wait --json` and `sq runs list --json` (L54-55; `run_outcome.py` and `run_listing.py` at L95). The plan says new outcome-document fields are reported to Amoeba (`project-documents/user/architecture/480-slices.agent-facing-interface.md`, Notes, L127). The design asserts Amoeba "ignores unknown keys" (L342). Amoeba is not in this repository, so the claim cannot be checked here. Fix: either make the report a named step and state the basis for the claim, or keep `log_path` in the receipt and the record only, which is what the architecture says (arch L105).

### [CONCERN] Overweight: the walkthrough and prototype prose repeat what the test cases and criteria already state

Cuts: (1) the walkthrough (L381-485, about 105 lines, marked a draft) restates the test cases in shell form. Keep the terminal-close and `kill -9` checks and the pause/refuse/resume sequence, and cut steps 4-6 to one line each that point at the tests. (2) The prototype evidence (L175-176) is measurement prose; keep one sentence. (3) The seven no-run forms refused at L313-315 each need a test; state them as one rule with one test. (4) Fold `run_unreadable` into `run_not_found` (L222). Do not drop any kind the plan names.

### [NOTE] `start_worker(argv, settings)`, `StartReport` and the receipt's `pid` are not defined

`settings` is never described. `StartReport` is not defined. `pid` (L204) is not said to be the worker's pid, which is what the walkthrough's `kill -9` (L470) relies on.

### [NOTE] The SIGTERM-then-SIGKILL group kill should extend an existing helper

`core/process_group.py:19-27` already kills a process group, with SIGKILL only, for asyncio processes. The launcher's SIGTERM and delayed SIGKILL should extend it, not add a second routine (CLAUDE.md's DRY rule).

### [NOTE] The 1.3 s measurement may not include the session start that happens before `ready()`

`_run_pipeline_sdk` opens `pipeline_session(...)` (`src/squadron/cli/commands/run.py:560`) before `_run_pipeline` runs `ready()`. If the session connects eagerly for Claude-required pipelines, that time counts against the 30 s bound. The design should say what the 1.3 s covers and the test machine.

### [NOTE] The tests' stub model server has no profile or base URL named

"A local stub model server whose answer can be held back" needs a profile whose base URL points at it. The walkthrough's `haiku` is a Claude profile, which a local stub does not serve. Name the profile and the config key.

### [NOTE] Missing Test Case lines for normal or near-normal cases

Add one line each for: two starts with the same `--run-id` at the same moment; a launcher that hangs so the worker waits on `go` with no bound (L163-168); a log write that fails during the run; and a resume whose record has no log yet (L323-325 needs it to create one).

### [NOTE] A plain `--resume ../x` is not checked

`run.py:1659` calls `state_mgr.load(resume)`, and `enter_run_directory()` loads the same path first (`run_directory.py:28-29`). `StateManager.load()` joins the id onto the runs directory (`state.py:807`) with no `check_run_id`. The design's invalid-id line covers the background form only. State that, or check the plain form too.

### [NOTE] D7 changes the run lock for every mutating run, plain runs included

L63 excludes "any change to a plain `sq run`." D7 changes `project_run_lock()` (`src/squadron/pipeline/run_lock.py:76-96`), which plain runs and `sq review --max` both use, so every holder writes its pid. No output changes, but the exclusion should say the lock file's content changes.

### [NOTE] The walkthrough counts the developer's real runs directory

Step 4 counts `~/.config/squadron/runs`, while the tests use a temporary HOME (L371). Any other run started meanwhile breaks "nothing added." The design notes this for runs (L464-465), but the walkthrough would be safer if it set a temporary HOME as well.

### [NOTE] The exit-code rule overlaps for combinations of options

`invalid_parameter` covers "a combination of options" (L231; Test Case L520 for `--producer-only` with `--until`). Refused combinations exit 2 (L214-217; `--resume` with `--run-id` at L315; Test Case L519 for `--new` without `--background`). State which combinations exit 2 and which return `invalid_parameter`.

### [NOTE] `invalid_pipeline` cannot be mapped by the catch-all

`run.py:1805-1807` catches every `ValueError` in `run()`, which includes validation errors, `check_run_id`, and others. The design needs to map `invalid_pipeline` by where the error came from, not by the catch.

### [NOTE] The design depends on 481 names from a 481 design that is still at round 2 with FAIL

The names used here (`resume_options`, `checkpoint.has_pause_command`, `project_root`, `checkout_root()`, `RunDirectoryUnknownError`) are all defined in the 481 design (`project-documents/user/slices/481-slice.run-outcomes-for-outside-callers.md`, D1, D6, D7, L298). That design's latest commit is `2495c1de` (round 2, FAIL). If 481 changes those names, 482 changes with them.

### Run Digest

- Response length: 24930 chars
- Response is newline-free: no
- Tool calls made: 48
- Tool calls failed: 0
- Stop reason: end_turn
- Output budget: backend default
- System prompt: preset+append
- Settings sources: none
- Reasoning characters: 0
- Effort: xhigh
- Turns: 49
- Tokens — prompt / cached / cache write / completion / reasoning: 3401957 / 3187287 / 214624 / 159441 / not computed
- Duration: 668.7 s
- Cost: $0.66 (provider)
- `## Summary` located: yes
- `## Findings` located: yes
- Finding-shaped matches — whole response: 24
- Finding-shaped matches — inside fences: 0
- Finding-shaped matches — in findings section: 24
- Finding-shaped matches — surviving validation: 24
