---
docType: slice-plan
parent: 480-arch.agent-facing-interface.md
project: squadron
dateCreated: 20261224
dateUpdated: 20261225
status: in_progress
---

# Slice Plan: Agent-Facing Interface

## Parent Document
`480-arch.agent-facing-interface.md`: Architecture: Agent-Facing Interface

## Planning Context
Architecture-level. The architecture expects four slices. This plan has five, because "Background runs in `sq`" carried two separate jobs: what an outside caller can read about a run, and starting a run that outlives its caller. They become 481 and 482. Both are useful from a shell without the MCP server.

**Before 483: `mcp` 2.x (#74).** The move of the dependency, the bridge to Context Forge and its test fixture to `mcp` 2.x is one self-contained change with an issue already open. It is done on that issue under the project's fix rules, not as a slice here. The Claude Agent SDK squadron uses accepts 2.x (`mcp>=1.23.0,<3.0.0` in 0.2.204).

---

## Foundation Work

1. [x] **(480) Agent Overview** - One page tells an agent what squadron is for, and one file holds the sentence that describes each capability.
   - `docs/AGENT-OVERVIEW.md`: what squadron does and does not do, when to reach for it, what an agent can build with it (review loops, pipelines, replays, handoffs), and its hard limits. It is linked from the top of the README, included in the package, printed by `sq overview`, and named in `sq --help`.
   - The capability file: for each capability its name, what it does, when to use it, and the commands that provide it. The slice lists the capabilities.
   - The README summary, the first line of each Claude Code command and the Codex skill descriptions carry their capability's "what it does" sentence, and a test checks them.
   - **Value:** An agent with only an installed `sq` can decide whether to use it. Every later slice takes its wording from here.
   - **Success Criteria:**
     - `sq overview` prints the page from an installed wheel, outside a checkout.
     - Every shipped Claude Code command and Codex skill belongs to one capability in the file, or is on its short list of exempt ones with a reason.
     - Changing a sentence in the capability file makes the test fail and name each text that no longer matches. Codex descriptions are compared by their parsed value, so line folding does not matter.
     - A fresh agent given only the page picks a fitting command for each of a few example tasks, and declines one task squadron is not for. The run is recorded in the slice.
   - **Dependencies:** none.
   - **Interfaces:** Provides the capability file, which 483 reads for `instructions` and tool descriptions.
   - **Risk Level:** Low
   - **Relative Effort:** 2/5

2. [x] **(481) Run Outcomes for Outside Callers** - Everything an agent needs to follow a run and act on a pause is in the JSON, not only in terminal text.
   - The outcome document gains what resumes the run: the argument that answers this kind of pause (`--instructions`, `--decision`, `--flagged`, or a plain resume) and the command. The terminal text is made from the same data. A pause for a person also says what it is waiting for, which today only the terminal does.
   - It also gains a marker that says it describes a run, so reviews can be added in 484.
   - A paused state records whether the pause starts a configured command, in the same write as the pause. A run started with `--no-pause-hook` records that it does not.
   - A run records its checkout root when it starts. `sq runs list` can be limited to one project; an older record is matched by its working directory.
   - A run's pipeline is looked up from the directory the run started in, so the JSON is the same wherever the caller is.
   - `sq pipelines list` and `show` gain a JSON form with each pipeline's purpose, parameters and source, for a directory the caller names.
   - **Value:** Amoeba, scripts and agents stop working out what to do from messages written for people.
   - **Success Criteria:**
     - For every kind of pause, a test checks that the resume guidance in the JSON and the command in the terminal agree.
     - Existing fields of `sq runs wait --json` and `sq runs list --json` keep their names and meaning. The new ones are in `docs/COMMANDS.md`.
     - A state file written before this slice still loads, and reads as "not known" for the new fields.
     - No reader can see a new pause without its pause-command flag.
     - The project filter treats a subdirectory and a symlinked path as the same project, and a separate worktree as a different one.
   - **Dependencies:** none.
   - **Interfaces:** Extends the run state and the outcome document. 482, 483 and 484 read them. Amoeba reads the outcome document, so the additions are reported to it.
   - **Risk Level:** Low
   - **Relative Effort:** 2/5

---

## Feature Slices

3. [ ] **(482) Background Runs** - `sq run` can start or resume a pipeline that keeps going after the window that started it closes.
   - A background form of starting and of resuming. The command starts a worker that belongs to nothing the caller can close. The worker checks the pipeline, parameters, directory, credentials and a paused run of the same work, takes the run lock if the pipeline needs it, and records its start. The command waits for that within a bound.
   - It prints one JSON document: a receipt (run id, directory, log, process) or a failure with a kind and a message. When the bound passes, it stops the worker and reports a failure.
   - A paused run of the same work in the same project is refused, naming that run and the ways forward: resume it, or `--new`. A plain `sq run` is unchanged.
   - Retrying batch items (`--item`, `--flagged`) stays a foreground command.
   - Each background run has a log file named in the receipt and the run record, which pruning the run removes.
   - The agent overview page (480) says how to start a run in the background.
   - **Value:** The Project Manager can start a build, close the window and pick it up later. Builds no longer have to be started from a session that stays open.
   - **Success Criteria:**
     - A run started in the background finishes after its starting terminal, and every process under the caller, is killed, unless the system itself ends all processes of the login or service. Shown live as well as in a test.
     - Each failure before the start is recorded comes back as its own kind: unknown pipeline, missing parameter, checkout locked (and by which run), a paused run of the same work, a missing credential, missing `cf` or `git`. None of them leaves a run record or a worker behind.
     - A background resume returns only when the run no longer shows the old pause.
     - A worker that is killed later reads as orphaned, not live, and resumes with the usual command.
     - `sq runs wait` follows a background run with no change to how it is called.
     - It works on macOS and Linux. On a platform where it cannot, the option refuses and says so.
   - **Dependencies:** [480, 481]
   - **Interfaces:** Provides the background option and its receipt and failure document. 483 calls it, and 484 uses the same worker start.
   - **Risk Level:** Medium. Process handling differs by platform, and a mistake shows up as a lost or doubled run.
   - **Relative Effort:** 3/5

4. [ ] **(483) MCP Server for Pipelines** - `sq-mcp` lets an agent list, start, resume and follow pipelines, read reviews and see usage.
   - A stdio server installed as its own script. Tools: list pipelines, start a pipeline, resume a run, list runs, check on a run, read a review, record a finding's outcome, and usage.
   - Start and resume call 482's background form through the `sq` the server was installed with. The others call the same code as the CLI. Every tool that depends on a project takes its directory; a resume uses the one the run recorded.
   - `sq` gains what the tools need and it lacks: `sq review show`, which gives a saved review as JSON, and `--json` for `sq review outcome set`.
   - `instructions` and the first line of each tool description come from 480's capability file, which gets a sentence for each tool. `instructions` add the order to call things in, what to do when a run pauses, and the rule for agents working inside a run.
   - Setup documentation for Claude Code, Codex and Cursor.
   - **Value:** An agent can use squadron as it uses Context Forge and Amoeba, without a shell.
   - **Success Criteria:**
     - From a Claude Code session with only the server configured, an agent starts a small pipeline, the session ends, and a second session finds the run and reads its result.
     - For each tool, a test compares its result with the matching `sq` command's JSON.
     - A failed start, an unknown run and a bad argument each come back as a tool error with the cause, and the server keeps serving.
     - A check returns within its bound while the run is still going, and other calls are answered in the meantime.
     - A paused run whose project has a pause command is reported as such, and `instructions` tell the agent to leave it.
     - The server works with a client on MCP 2026-07-28 and with one on 2025-11-25, and both receive `instructions`.
     - Nothing but the protocol is written to standard output.
   - **Dependencies:** [480, 481, 482], and `mcp` 2.x (#74).
   - **Interfaces:** Provides the `sq-mcp` script and its tool contracts. Delivers #217 (usage reports as tools), which was closed as parked.
   - **Risk Level:** Medium
   - **Relative Effort:** 3/5

5. [ ] **(484) Background Reviews and Review Tools** - A review can be started, followed and found again like a run.
   - `sq review` gains a background form for the slice, tasks, architecture, code and pull request reviews. It uses 482's worker start and prints the same kind of receipt or failure. `--max` stays a foreground command.
   - A second background review of the same target is refused while the first is running, because both write the same file.
   - A review that has no name to be saved under, such as one of a plain diff, is saved in the per-user reviews directory when it runs in the background.
   - A background review keeps a small record: id, owner, heartbeat, state, directory, log and saved file. The owner and heartbeat part is shared with the run record, so liveness means the same thing.
   - `sq runs list`, `wait` and `prune` accept both kinds. `list` and `prune` cover runs only unless `--kind` asks for reviews, because Amoeba and `/sq:monitor` read the plain listing. The outcome document for a review gives its verdict, counts and file.
   - An MCP tool starts a review. Posting to a pull request happens only when the call asks for it. The list and check tools cover reviews.
   - **Value:** An agent can ask for a review of its work and carry on, and the review is not lost when its session ends.
   - **Success Criteria:**
     - A review started in the background finishes after its caller is gone, and writes the same file a foreground review writes for the same input settings, where a foreground review writes one.
     - Listing shows runs and background reviews with their kind when asked for both. Every existing caller that asks for runs only still gets only runs.
     - Pruning removes an old review record and its log, and never the saved review.
     - The tool does not post to a pull request unless the call asks. A test checks the default, and a live check on a test pull request covers the explicit case.
     - A foreground review writes no record.
   - **Dependencies:** [482, 483]
   - **Interfaces:** Extends the listing and the outcome document with the review kind, using the marker from 481.
   - **Risk Level:** Medium. It touches `sq review`, which every pipeline and session uses.
   - **Relative Effort:** 3/5

---

## Build Order

480 and 481 do not depend on each other and can be built in either order. 482 follows both. #74 lands before 483. 484 is last.

## Notes

- **Release point.** 482 is worth releasing on its own. It removes the need to keep a session open for a build.
- **After 481 and 482:** report the outcome document's new fields to Amoeba. Changing Amoeba is its own work.
- **Not planned here:** the MCP Tasks extension, a remote server, and tools for initiative 200's task store. The architecture lists them as non-goals or later options.
