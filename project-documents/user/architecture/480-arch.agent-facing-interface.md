---
docType: architecture
archIndex: 480
component: agent-facing-interface
initiative: agent-facing-interface
project: squadron
parent: ../project-guides/001-initiative-plan.squadron.md
dependencies: [100, 140, 380]
dateCreated: 20261224
dateUpdated: 20261224
status: in_progress
---

# Architecture: Agent-Facing Interface

## Overview

An agent that has never seen squadron cannot tell what it is for, and has to read command help written for people to use it. This initiative gives agents two things: one page that says what squadron does and when to use it, and an MCP server whose tools run the operations squadron already has.

**Scope.** The overview page, the MCP server over stdio, and one maintained description of each capability that the page, the README summary, the server's `instructions` and the Claude Code and Codex command descriptions agree with.

**Motivation.** Context Forge (below squadron) and Amoeba (above it) both ship an MCP server. Squadron ships none, so an agent that uses all three has to shell out for the middle one. A pipeline also belongs to whatever terminal or session started it: when an agent starts a build that takes hours and its window closes, the build dies with it.

## Design Goals

- **An agent can decide.** From one page, or from the server's `instructions` alone, an agent knows whether squadron fits its task and which operation to start with.
- **The same result as the command line.** An MCP tool and the `sq` command it stands for run the same operation and write the same artifacts.
- **Long work outlives whoever started it.** A pipeline or review started through the server finishes when the client, its session or the server exits, unless the system itself ends every process of that login or service.
- **A small set of tools.** The server covers starting work, following it and reading results. It does not mirror every `sq` command.
- **Descriptions that cannot drift apart.** What a capability does is stated in one place, and a test names every other place that no longer says the same.

## Architectural Principles

- **The server holds no operation logic.** A tool turns its arguments into a call on code the CLI also uses, and turns the outcome into a result. If the server needs something `sq` cannot do yet, `sq` learns it and the server calls that, so a shell caller gets it too.

- **Reads run in the server, work runs in its own process.** Listing, checking, reading a review and usage reports answer in the call, and recording a finding's outcome is a small write that does too. Anything that calls a model is started by `sq` as a background process, and the tool returns once that process has recorded its start or has failed. It never waits for the work.

- **The files are the state.** Squadron already records each run's status, heartbeat and pause on disk. The server reads those records and keeps no list of its own, so a restarted server, a second client and a plain shell all see the same thing.

- **Every start returns a receipt, and one operation follows them all.** The receipt carries the id used to ask about the work, the directory it runs in and where its log is. A pipeline and a review are followed the same way.

- **The directory is always named.** One server may be used from several projects. A tool that depends on a project takes its directory and never falls back to the server's own. A resumed run uses the directory it recorded. For a record without one, a check asks for the directory, and a resume is refused with the shell command that works.

- **An agent may do what the command line may do, and publishing is asked for by name.** Starting and resuming runs and reviews needs no extra approval, and a pipeline still merges locally after a passing review when its own settings say so. Posting to a pull request happens only when the call explicitly asks, as with `--post`. The server adds no permission system of its own; the client's tool permissions apply.

- **Nothing waits for a person at a prompt.** Work started in the background has no terminal. Where `sq` would ask a question, it refuses and says which argument answers it.

## Current State

- **Documentation.** The README is written for people. `docs/` is command and pipeline reference. Each `commands/sq/*.md` says how to run one command, not when to choose it. `AGENTS.md` holds rules for agents that work on squadron, which is what that format is for, so it is not the place for this overview.
- **Structured output is most of the way there.** `sq runs list`, `sq runs wait`, the reviews, `sq review outcome show`, `sq pr show` and `sq stats` already have `--json`. `sq runs wait --json` has a documented outcome document meant for outside callers. `sq pipelines list` and `show` have no JSON form.
- **Logic in the CLI.** `run.py` and `review.py` are about 1,800 and 1,700 lines and hold parameter assembly, the resume rules and the pause messages next to the terminal output. The usage reports are already separate from the CLI (slice 175) for this purpose.
- **Runs are observable, reviews are not.** `sq run` accepts a run id chosen by its caller (`--run-id`), records a heartbeat and can be waited on. A review started with `sq review` has no id: its caller waits for the process or finds the saved file.
- **Without a terminal, `sq run` does not ask.** It looks for a paused run of the same work only when it has a terminal. Without one it starts a second run beside the paused one and says nothing.
- **Two ways to run a pipeline.** `sq run` drives the agents itself. `/sq:run` hands each step to the calling agent; those runs have no owning process, so their liveness reads `unowned`.
- **Descriptions live in several places.** The README, eleven Claude Code commands without a description field, and eleven Codex skills (`commands/agents/sq-*/SKILL.md`) with one.
- **Detaching has precedent.** Squadron starts its pause command in its own session. Amoeba's server starts `handle-pause` the same way and returns a receipt with the process id, directory and log paths.
- **MCP so far.** Squadron is an MCP client only: a bridge to Context Forge's server for agents that need its tools. The dependency allows `mcp` 1.x and 2.x, and a test fixture still needs 1.x (#74).

## Envisioned State

Installing squadron also installs an MCP server that a client starts over stdio. It is its own script, `sq-mcp`, beside `sq`, as Amoeba's is, so starting it does not load the whole CLI. The server offers a closed set of operations:

| Operation | Kind | What it gives |
|---|---|---|
| List pipelines | read | Names, purpose and parameters of the pipelines a project can run |
| Start a pipeline | starts work | A receipt with the run id. Always a run that `sq` drives itself |
| Resume a run | starts work | A receipt for the same run id, with the instructions or decision the pause asked for |
| Review a document, code or a pull request | starts work | A receipt with an id |
| List work | read | Runs, and reviews started in the background, with status and liveness, for one project or all |
| Check on work | read | The outcome document: status, liveness, the pause and what it needs, the failure, the reviews |
| Read a review | read | Verdict and findings, with what was done about each |
| Record a finding's outcome | writes a record | The same record `sq review outcome set` writes |
| Usage | read | What runs and reviews spent |

Setup, login, configuration, benchmarks, replays, metrology and skill installation stay in the CLI. An agent that needs one of them can run the command. Benchmarks run long too; they are left out because they are tools for developing squadron, and each extra tool is one more for every agent to read and choose from.

An agent typically lists the pipelines, starts one, goes on with other work, and checks on it until it has finished or paused. If the run paused, the outcome says why and which argument resumes it. If the client's window is closed in between, the run goes on, and any later session can check on it by id. If the machine restarts, the run reads as orphaned and is resumed like any other.

The overview page is `docs/AGENT-OVERVIEW.md`, plain Markdown, linked from the top of the README. It is added to the package, which today carries `commands/` but not `docs/`; `sq overview` prints it, and `sq --help` names that command, so an agent with an installed `sq` and no checkout can find it. None of the published formats fits it: `AGENTS.md` is for agents working on a repo, `llms.txt` is an index for a website, and a skill describes one command. The server's `instructions` are its short form: when to use squadron, the order to call things in, and what to do when a run pauses. They do not repeat tool descriptions.

## Technical Considerations

- **`sq` starts background work, not the server.** `sq run` and `sq review` gain a background form. It checks what it can (the pipeline, the parameters, the directory, a paused run of the same work), starts a worker that belongs to neither the caller nor the server, waits until the worker has recorded that it started, prints a receipt and exits. The server runs that command and passes on the receipt. This settles several problems at once:
  - A client that stops its server, and everything under it, does not stop the work.
  - The server has no children to clean up. A dead child it had not collected would still look alive to the liveness check.
  - No worker can touch the server's input or output, which carry the protocol.
  - There is never a receipt for work that did not start. A worker that dies before recording its start is reported as a failure by the command that started it.
  - Someone in a shell can start a build that survives closing the window.

  A pipeline that needs the run lock records its start only after it holds it, so a run that is refused never gets a receipt. A review does not take the lock: it commits nothing, and some slices need a live review while a build holds it. The wait is bounded, well inside a client's call limit. When the bound passes, the command stops the worker and reports a failure, so nothing is left half started. The worker reports an early failure back to the command that started it in the same structured form.

- **Failures the server can pass on.** The background form reports its result, success or failure, as one JSON document with a kind and a message: unknown pipeline, missing parameter, checkout locked and by whom, a paused run of the same work, or a missing `cf`, `git` or credential. Today these are formatted text and an exit code. The server runs the `sq` it was installed with, not whichever one is on the client's `PATH`.

- **A paused run of the same work.** The background form refuses when one exists, names it, and says how to resume it or start a new run anyway. A plain `sq run` without a terminal keeps starting a second run as it does today, because other tools start runs that way.

- **What resumes a pause.** Which argument answers which kind of pause exists only as terminal text in `run.py`. It becomes a field added to the outcome document, so `sq runs wait --json`, the terminal and the server give the same answer. Existing fields do not change, because Amoeba reads that document.

- **Checking after a resume.** Until the resumed worker claims the run, its record still shows the old pause, and an agent that checked too early would answer it twice. The background resume returns only after the claim, so the receipt never comes before the state it describes.

- **Who answers a pause.** A project may configure a command that starts on every pause; Amoeba uses it. It stays in charge where it is configured. The paused state itself says that such a command is configured and when the pause began, saved in the same write as the pause, so no check can see one without the other. The agent then leaves the pause alone and checks later. If the pause is still there, the agent tells the Project Manager and does not answer it. Without such a command, the pause is the calling agent's to answer or take to the Project Manager. The command covers pauses only: a failed or orphaned run is the calling agent's to resume. Two resumes at once are stopped when a run is claimed: the claim checks and writes the record under a lock. A run that reads `stale` may still be working, so the agent waits and does not resume it.

- **An id for a review.** A review started in the background gets a small record of its own: id, process, heartbeat, state, directory, log and the saved file. It is not a run record, so the search for paused runs and run usage are unaffected. The owner and heartbeat part of the run record becomes a shared piece that both records use, so liveness means the same for both. `sq runs list`, `wait` and `prune` accept both kinds, and the server's tools call the same code, so a session that lost its receipt can find its review. The outcome document says whether it describes a run or a review from the first version of the server, so adding reviews later does not change what a client already reads. A review in the foreground works as it does now.

- **Logs.** Each background start has a log file, named in the receipt and in the record. Pruning the record removes it.

- **Reads take the directory too.** Some of the code under the read tools uses the current directory when it is given none; loading a pipeline by name is one. The server passes the directory every time. To list work for one project, a run records its checkout root when it starts, beside the working directory it resumes in, and the filter compares roots. An older record without a root is matched by its working directory. A separate worktree is a separate checkout.

- **One mutating run per checkout.** The run lock already refuses a second one at once. The tool passes the refusal on and does not queue.

- **How long a check may take.** MCP clients limit how long a call can last, and `sq runs wait` is built to block for up to an hour. The check answers with the current state, or waits for a short bounded time that is well inside a client's limit.

- **MCP Tasks.** MCP has a tasks extension for long work. It is opt-in on both sides, and squadron cannot assume a client has it. Receipts and run records work with every client, so they are the design. The extension could later be offered over the same records.

- **Agents that a pipeline starts.** A pipeline's own agent can have this server available where its step does not limit its tools. There is no guard against it starting work: the run lock already refuses a second mutating run in the checkout, an agent could run `sq` in a shell anyway, and some slices need to run a live review as part of their own checks. The `instructions` say that an agent working inside a run does not start reviews of its own work.

- **Environment.** The server gets the client's environment, which may differ from the user's shell in `PATH` and provider keys. A start that fails because `cf`, `git` or a credential is missing should say which one.

- **Text from outside.** Run and review results contain text written by models, and pull request reviews carry text from the pull request. The results mark it as content to judge, not instructions, as Amoeba's do.

- **Naming.** Context Forge and Amoeba name tools for the operation without a server prefix, and MCP leaves telling servers apart to the client. Squadron does the same. The `squadron_` prefix proposed in slice 224 is dropped.

- **Tool results.** Each tool declares its output shape, returns the document as structured content and as text, and reports a failed operation as a tool error with the cause. Tools carry the read-only and destructive hints. Clients treat these as hints, so nothing relies on them for safety.

- **One source for descriptions.** One file in the package holds an entry for each capability: its name, one sentence on what it does, one on when to use it, and the commands and tools that provide it. The capability part of `instructions` and the opening line of each tool description are built from it. A capability is something a user would ask for (review work, run a pipeline, hand off a session), not a command or a tool; the slice lists them. The overview, the README summary, the first line of each Claude Code command and the Codex skill descriptions are committed text that people and clients read as it is. The file lists each command under one capability, or as exempt with a reason; the command files do not repeat the mapping. A test requires a command's text to contain its capability's "what it does" sentence and names the file that does not. How to call something (arguments, flags) is not in the source and stays with each command and tool.

- **Library version.** The server needs `mcp` 2.x, the version Amoeba's server uses, so squadron's lower bound moves up. That finishes #74 and drops the 1.x path from the existing bridge to Context Forge. It is done first, as its own change, so a problem in the bridge is not mistaken for one in the server. The server must work with clients on the current protocol revision and on the earlier ones, which receive `instructions` in a different reply.

## Anticipated Slices

- **Agent overview.** The page (what squadron does and does not do, when to reach for it, what an agent can build with it, its hard limits), `sq overview`, its place in the README and the package, the one source for capability descriptions, and the test that keeps the other texts in step with it.
- **Background runs in `sq`.** Starting and resuming a pipeline in the background, receipts and failures as JSON, logs and their cleanup, the refusal over a paused run, the checkout root in the run record, the pause command noted in the paused state, and what resumes a pause in the outcome document. Useful from a shell on its own.
- **MCP server for pipelines.** `sq-mcp`, `instructions`, listing pipelines (which needs a structured form of that list), starting, resuming, listing and checking runs, reading reviews, recording outcomes and usage. The move to `mcp` 2.x (#74) comes before it as a separate change.
- **Reviews.** Background reviews and their record in `sq`, the review tool, and posting to a pull request only when asked.

The order is the build order. Each one is useful without those after it.

## Non-Goals

- **New kinds of work.** This exposes and explains what squadron does. Running that work in the background is the one thing it adds.
- **The task store, daemon socket and multi-agent bus** (initiative 200). If 200 is revived, its tools join this server.
- **A REST, WebSocket or remote MCP endpoint.** The server is local and uses stdio.
- **An agent loop inside the server.** The server never calls a model.
- **Answering pauses.** Squadron reports what a pause needs and never decides it.
- **Surviving a restart unaided.** A run stopped by a reboot is resumed by whoever checks on it, not restarted by squadron.

## Related Work

- [100-arch.orchestration-v2.md](100-arch.orchestration-v2.md): the CLI, review engine and provider registry this exposes.
- [140-arch.pipeline-foundation.md](140-arch.pipeline-foundation.md): pipelines, run state and `sq runs wait`.
- [380-arch.pull-request-workflow.md](380-arch.pull-request-workflow.md): pull request reviews and posting.
- [200-slices.multi-agent-communication.md](200-slices.multi-agent-communication.md): slice 224 (MCP tools for a task store) is superseded by this initiative.
- [440-arch.brownfield-adoption.md](440-arch.brownfield-adoption.md): the same split of deterministic Python and an agent that acts on its answer.
- Issues: #217 (usage reports as MCP tools, parked until squadron has a server) and #74 (`mcp` 2.x).
- Amoeba's `src/amoeba/mcp/` and Context Forge's `packages/mcp-server/`: conventions for tools, receipts and `instructions`.
- Specifications read for this document: [MCP 2026-07-28](https://modelcontextprotocol.io/specification/2026-07-28/server/tools), [MCP Tasks extension](https://modelcontextprotocol.io/extensions/tasks/overview.md), [AGENTS.md](https://agents.md), [llms.txt](https://llmstxt.org), [Agent Skills](https://agentskills.io/specification).
- Initiative plan: [001-initiative-plan.squadron.md](../project-guides/001-initiative-plan.squadron.md), entry 17.
