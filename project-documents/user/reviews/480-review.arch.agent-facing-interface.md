---
docType: review
layer: project
reviewType: arch
slice: agent-facing-interface
targetKind: arch
rulesSource: project
conventionsSource: none
projectRules: []
project: squadron
verdict: CONCERNS
verdictSource: stated
sourceDocument: project-documents/user/architecture/480-arch.agent-facing-interface.md
aiModel: claude-fable-5-2
aiProfile: sdk
status: complete
dateCreated: 20261224
dateUpdated: 20261224
reviewedSha: 996f3bd7fe6ac87cf50a24fa1a980be8806ef12e
reviewedBlob: e68851e04d35f04576b37955b297f63549493ce0
reviewedBlobCurrent: false
toolsGiven: [read_file, list_files, grep]
toolCallsMade: 23
injected:
  - key: input
    path: "project-documents/user/architecture/480-arch.agent-facing-interface.md"
    chars: 18274
    sha256: 49c365e8b30ef96f80b06fece2b2335d97640ae3e7c978eaaf7253fc9f106ef0
    whole: true
filesRead:
  - "project-documents/user/project-guides/001-initiative-plan.squadron.md"
  - "src/squadron/pipeline/run_liveness.py"
  - "src/squadron/pipeline/pause_hook.py"
  - "src/squadron/pipeline/run_prune.py"
  - "src/squadron/pipeline/run_outcome.py"
  - "src/squadron/cli/commands/run_directory.py"
  - "src/squadron/providers/sdk/provider.py"
  - "src/squadron/pipeline/run_lock.py"
  - "src/squadron/cli/commands/run.py"
searches:
  - "grep agent-facing|Agent-Facing|^\\s*17\\.|\\b480\\b in /Users/manta/source/repos/manta/squadron/project-documents/user/project-guides/001-initiative-plan.squadron.md"
  - "grep mcp|\\[project.scripts\\]|^sq|force-include|commands|requires-python|packages in /Users/manta/source/repos/manta/squadron/pyproject.toml"
  - "list_files commands/**/*.md in ."
  - "grep isatty|start_new_session|setsid|heartbeat|pause_command|on_pause|checkout_root|project_root|run_id in /Users/manta/source/repos/manta/squadron/src"
  - "list_files src/squadron/cli/commands/*.py in ."
  - "grep isatty|run_id|def _find_paused|paused|RunLock|run_lock|acquire in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/run.py"
  - "grep mcp in /Users/manta/source/repos/manta/squadron/src"
  - "grep runs_dir|def default_runs|project_dir|cwd|class RunOwner|class RunState|schema_version|SCHEMA in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/state.py"
  - "grep isatty|getcwd|json in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands"
  - "list_files src/squadron/pipeline/run_lock.py in ."
  - "grep mcp|Interface parity|interface-parity|parity|Windows|win32 in /Users/manta/source/repos/manta/squadron"
  - "grep ^name = \"mcp\"|^version =  in /Users/manta/source/repos/manta/squadron/uv.lock"
sectionsInDocument: 9
sectionsCovered: 9
effort: medium
turns: 24
promptTokens: 182134
cachedTokens: 130856
cacheWriteTokens: 51268
completionTokens: 14232
durationSeconds: 143.4
costUsd: 1.416598
costBasis: provider
squadronVersion: 0.26.2
findings:
  - id: F001
    severity: concern
    category: completeness
    summary: "The background-start handshake is the core mechanism and is not specified"
    location: "project-documents/user/architecture/480-arch.agent-facing-interface.md:84-91"
  - id: F002
    severity: concern
    category: abstraction
    summary: "\"Which argument resumes it\" exists only as terminal text in run.py, and no slice extracts it"
    location: "project-documents/user/architecture/480-arch.agent-facing-interface.md:78"
  - id: F003
    severity: concern
    category: consistency
    summary: "A background review cannot be followed from `sq`, and the reuse of run machinery is asserted rather than designed"
    location: "project-documents/user/architecture/480-arch.agent-facing-interface.md:99"
  - id: F004
    severity: concern
    category: completeness
    summary: "Only the pause has an owner; orphaned, stale and failed work do not"
    location: "project-documents/user/architecture/480-arch.agent-facing-interface.md:97"
  - id: F005
    severity: concern
    category: completeness
    summary: "The unit of \"capability\" in the single source is undefined, so the drift test cannot be written from this document"
    location: "project-documents/user/architecture/480-arch.agent-facing-interface.md:121"
  - id: F006
    severity: note
    category: consistency
    summary: "Two recorded directories, and old records in per-project listings"
    location: "project-documents/user/architecture/480-arch.agent-facing-interface.md:103"
  - id: F007
    severity: note
    category: technology
    summary: "The server must locate `sq` in an environment the document says is unreliable"
    location: "project-documents/user/architecture/480-arch.agent-facing-interface.md:113"
  - id: F008
    severity: note
    category: feasibility
    summary: "Slice 3 bundles a dependency migration with the server"
    location: "project-documents/user/architecture/480-arch.agent-facing-interface.md:129"
  - id: F009
    severity: note
    category: completeness
    summary: "The overview's required content is thinner than the plan's"
    location: "project-documents/user/architecture/480-arch.agent-facing-interface.md:80"
---

# Review: arch — initiative 480

**Verdict:** CONCERNS
**Model:** claude-fable-5-2

## Findings

### [CONCERN] The background-start handshake is the core mechanism and is not specified

Lines 84–88 say the launcher "waits until the worker has recorded that it started" and that a worker that dies first "is reported as a failure by the command that started it". Three things this depends on are missing:

- **Failure channel.** Line 91 lists "checkout locked and by whom" as a structured failure. The run lock is a `flock` held by the process that runs (`src/squadron/pipeline/run_lock.py:5-10`), so the worker must take it, not the launcher. Line 84's list of launcher checks omits the lock accordingly. The refusal therefore happens in the detached worker, and nothing says how its kind and message reach the launcher. The same applies to any failure after detach, such as a missing credential found at provider start.
- **Ordering.** "Recorded its start" is not placed relative to taking the lock. If the record is written first, a receipt can be issued for a run that is then refused, which contradicts line 88.
- **Timeout.** No bound is given for the wait. Line 107 bounds the check tool for client call limits, but the start tool has the same limit. If a worker hangs before recording, the MCP call times out and the work may still start with no receipt. The document should state the bound and what happens to the worker when it expires.

A smaller gap in the same place: the paused-run check (line 93) is in the launcher and the lock is in the worker. Two simultaneous starts of a non-mutating pipeline pass both, since `pipeline_mutates` gates the lock.

### [CONCERN] "Which argument resumes it" exists only as terminal text in run.py, and no slice extracts it

Line 78 promises "the outcome says why and which argument resumes it", and line 71 says the check tool returns the outcome document. The existing document (`src/squadron/pipeline/run_outcome.py:193-210`) carries `kind`, `question`, `reason` and `convergence`, but no resume guidance. The mapping from pause kind to `--instructions`, `--decision accept` or `--flagged` lives in formatted strings in `src/squadron/cli/commands/run.py:785-851`.

Line 52 names this mixing as current state, but Anticipated Slices (127–130) assigns the extraction to nobody. Without it, the server either re-derives the mapping, which breaks line 34's "holds no operation logic", or the agent guesses. The document should name the slice that adds resume guidance to the outcome document. It should also say whether that changes the `sq runs wait --json` contract that Amoeba reads.

### [CONCERN] A background review cannot be followed from `sq`, and the reuse of run machinery is asserted rather than designed

- **Parity.** Line 34 requires anything the server needs to be an `sq` capability. Line 40 says one operation follows both kinds, and line 89 says a shell user can start background work. Line 99 only says "the listing tool shows both kinds". No `sq` command is named that lists or checks a review record. It is not stated whether `sq runs list` and `sq runs wait` accept a review id.
- **Reuse.** "The same owner and liveness rules" and "`sq runs prune` cleans it up" are stated for a record that "is not a run record". `assess_liveness` and `plan_prune` are typed on `RunState` (`src/squadron/pipeline/run_liveness.py:69-96`, `src/squadron/pipeline/run_prune.py:104-188`). Prune also classifies by pipeline definition, marking a run `UNAVAILABLE` when none loads, which a review never has. This is either a shared owner/heartbeat abstraction or a second code path; the document should say which.
- **Outcome shape.** The "run or review" marker (line 99) is not placed. It could go on the tool result only, or on the `sq runs wait --json` document as well. The fields of a review's outcome are not given either.

### [CONCERN] Only the pause has an owner; orphaned, stale and failed work do not

Line 97 settles who answers a pause. Lines 78 and 141 say an orphaned run "is resumed by whoever checks on it". Line 80 limits `instructions` to "what to do when a run pauses". That leaves three gaps:

- **Orphans under a pause command.** Where Amoeba's pause command is configured, it is unclear whether the calling agent may resume an orphaned or failed run. If not, nobody is named. An agent and Amoeba both resuming is the double-answer problem line 95 works to prevent.
- **Reboot does not reliably read as orphaned.** `ORPHANED` requires the recorded pid to be dead (`run_liveness.py:90`). After a restart the pid can be reused, and the run then reads `LIVE` until the heartbeat is overdue, then `STALE`, which the code calls "suspect, never terminal". The document gives the agent no rule for `stale`.
- **"Checks later" has no bound.** The paused state records that a command is configured, not that it started. `start_pause_command` returns `False` and only logs when it cannot start (`src/squadron/pipeline/pause_hook.py:40-45`). The pause start time is recorded (line 97), but no threshold says when "still there" means "tell the Project Manager".

### [CONCERN] The unit of "capability" in the single source is undefined, so the drift test cannot be written from this document

Line 121 gives each capability one sentence and a list of "the commands and tools that provide it", and requires each command's first line to contain "the source's sentence".

- **Mapping is many-to-many.** `commands/sq/review.md` covers document, code and pull request review. `run.md` covers start and resume. It is not stated which sentence a multi-capability command must carry, or whether it carries all of them.
- **Capability set is not listed.** The table has nine operations. `commands/sq/` has eleven commands, and eight of them (auth, replay, benchmark, analysis, onboard, monitor, summary, stats) are mostly outside the server. `commands/analysis/` adds two commands and two skills that line 56's count of eleven omits. It is not stated whether these are capabilities with entries or exempt from the test.
- **Which sentence.** Each entry has two sentences, "what it does" and "when to use it"; the test names one "sentence".
- **Matching.** Codex descriptions sit in YAML frontmatter where long values fold. "Word for word" needs to be defined on the parsed value, not the file text.

### [NOTE] Two recorded directories, and old records in per-project listings

Runs already record `working_directory`, and resume changes into it (`src/squadron/cli/commands/run_directory.py:22-46`). Line 103 adds a checkout root as a second field without relating the two, for example for a run started in a subdirectory. Existing records have no root; the document does not say whether a per-project listing hides them or falls back to `working_directory`. Line 42's refusal of a record with no directory also reverses today's behaviour ("resumes where the shell is") and should say whether it applies to plain `sq run --resume` too.

### [NOTE] The server must locate `sq` in an environment the document says is unreliable

Line 113 says the client's `PATH` may differ from the user's shell, and lines 84–91 have the server run `sq`. The document should say the server invokes the CLI through its own interpreter (`sys.executable -m …` or the sibling entry point), not by name on `PATH`. It should also say the call is non-blocking inside the server's event loop.

### [NOTE] Slice 3 bundles a dependency migration with the server

`uv.lock` pins `mcp` 1.26.0 today, so the move to 2.x (line 123) is a real migration of `tools/mcp_bridge.py`, `cf_tools.py` and the test fixture. It sits in the same slice as a new entry point, nine tools and a new JSON form for `sq pipelines list`. The bump could land first as its own change, so that a bridge regression is not confused with server work. Line 123's requirement to serve both protocol revisions is an assumption about the 2.x SDK that needs validating before the slice is sized.

### [NOTE] The overview's required content is thinner than the plan's

Plan entry 17(a) asks the overview to state what squadron does not do, what an agent can build with it (review loops, pipelines, replays, handoffs) and its hard limits. The document specifies the page's location, packaging and format, but its content only as "what squadron does and when to use it" (line 18). The slice design will need the fuller list from the plan.

### Run Digest

- Response length: 10745 chars
- Response is newline-free: no
- Tool calls made: 23
- Tool calls failed: 0
- Stop reason: end_turn
- Output budget: backend default
- System prompt: preset+append
- Settings sources: none
- Reasoning characters: 0
- Effort: medium
- Turns: 24
- Tokens — prompt / cached / cache write / completion / reasoning: 182134 / 130856 / 51268 / 14232 / not computed
- Duration: 143.4 s
- Cost: $1.42 (provider)
- `## Summary` located: yes
- `## Findings` located: yes
- Finding-shaped matches — whole response: 9
- Finding-shaped matches — inside fences: 0
- Finding-shaped matches — in findings section: 9
- Finding-shaped matches — surviving validation: 9
