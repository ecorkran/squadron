# Squadron: an overview for agents

## What squadron is

Squadron is a command-line tool, `sq`, that has AI models review work and run multi-step workflows over a git repository. It runs on Claude and ChatGPT subscriptions or API models. Commands starting with `/sq:` work inside a Claude Code session; in Codex, `/sq:review` is `$sq-review`.

## When to use it

A *slice* is one numbered unit of planned work. It has a design document, then a task file, then code.

**Review work.** Reviews a design, task plan, code change or pull request and returns a verdict with findings. Use when work needs a second opinion from another model before it is built on or merged.

- `sq review code`: a slice's code by number, or any change with `--diff <ref>`, `--commit <sha>` or `--files <glob>`
- `sq review slice`: a slice design, by number, or by path with `--against <architecture file>`
- `sq review tasks`: a task file, by number, or by path with `--against <design file>`
- `sq review arch`: an architecture document, by initiative number or path
- `sq review pr`: a pull request, by number, URL or branch
- `/sq:review`: any of these

**Run a pipeline.** Runs a multi-step workflow of agents, reviews and revisions from one command. Use when a piece of work should be written, reviewed and revised without someone driving each step.

- `sq run <pipeline> <target>`: start one. For a slice number:
  - `P4`: from its slice plan entry to a reviewed design
  - `P5`: from the design to a reviewed task file
  - `P6`: from the design and task file to reviewed, revised and merged code
  - `P456`: all three
- `sq pipelines list`: every pipeline
- `sq runs list`: running, paused and failed runs
- `sq runs wait`: how one run ended, or its status now
- `/sq:run`: the same pipelines, driven by your own session

**Watch a run.** Watches a running pipeline until it stops, then fixes the review findings that matter. Use when a pipeline is already running and someone should act on its result.

- `/sq:monitor`: only inside a session

**Hand off a session.** Saves a summary of the current session, or loads a saved one into a new session. Use when a session is getting long, or when work moves between Claude Code and Codex.

- `/sq:summary`: save; with `--restore`, load. Only inside a session

**Open a pull request.** Shows a pull request, or opens one described from the branch's own documents and commits. Use when a branch is ready to be proposed, or to see what a pull request covers.

- `sq pr create`: push the branch if needed and open it; `--dry-run` only prints it
- `sq pr show`: its base, head and range
- `/sq:pr`: either

**Set up a project.** Sets up a project for squadron and Context Forge, one step at a time. Use when a project, new or existing, has not used squadron before.

- `/sq:onboard`: do the setup
- `sq onboard`: report the next step; changes nothing

**Describe a project.** Writes an overview of a project for clients, managers and colleagues from its planning documents. Use when the user asks for a document that tells an outsider what a project is and how it stands.

- `/sq:overview`: only inside a session

**Report usage.** Reports the tokens, time and cost that runs and reviews spent. Use when asked what work cost, or how a slice's effort compared with its plan.

- `sq stats run`: one run, step by step
- `sq stats runs`: one row per run
- `sq stats reviews`: reviews made outside a run
- `sq stats slice`: planned against actual effort
- `/sq:stats`: any of these

**Compare document writers.** Compares models by having each redo a past slice design or task breakdown. Use when choosing which model should write designs or task breakdowns.

- `sq replay run`, then `sq replay judge`, then `sq replay report`; or `/sq:replay`

**Compare code writers.** Compares models by having each redo the code of completed slices, then ranks them. Use when choosing which model should write code.

- `sq benchmark run`, `sq benchmark grade`, `sq benchmark judge`, then `sq benchmark report`; or `/sq:benchmark`

**Analyze a codebase.** Audits a codebase for technical debt, or writes planning documents from its knowledge graph. Use when a whole codebase needs to be assessed or understood before planning.

- `/sq:analysis`: only inside a session

**Check the setup.** Shows which providers, tools and commands squadron can use on this machine. Use when a command fails on a credential or a missing tool, or before a first run.

- `sq doctor`: everything, with a fix for what is missing
- `sq auth status`, or `/sq:auth`: sign-in per provider
- `sq models list`: the model names `--model` accepts

## When not to

- A single question to a model.
- A change small enough to make and check directly.
- Scheduling, job queues, or messages between agents.
- Deploying, or replacing CI.
- Managing the plan itself: that is Context Forge (`cf`).

## What you can build

```bash
# Review and revise, up to three rounds
sq review slice 31 --max 3 --revise-model sonnet

# Your own pipeline: write project-documents/user/pipelines/my-pipeline.yaml, then check it
sq run my-pipeline --validate

# Two models compared on a past design
sq replay run --phase design --slice 31 --config sonnet --config haiku --reviewer opus --max-revisions 1 --yes
```

## Following a run

With `--background` a run or review outlives your session:

```bash
sq run P4 31 --run-id design-31 --background
sq review code 31 --background
sq runs wait design-31 --timeout 0 --json
```

The first two return JSON with `run_id`; if `started` is false, `failure` says why. In the last, `outcome` `timed_out` means still running; without `--timeout` it waits.

**A review.** Wait for it by its `run_id`; `reviews` then has verdict and file. If it failed, start it again. `sq runs list --kind all` shows both.

**Failed or orphaned.** `sq run --resume <id> --background` continues at the step that stopped. If `failure.kind` is `cost_cap`, resume only if more spending is allowed.

**Paused.** `resume_options` lists the commands that continue it (empty: do not resume); they take `--background` too. If `checkpoint.has_pause_command` is true, leave the run alone. Otherwise, by `checkpoint.kind`:

- `agent_question`, `parent_conflict`: read `question`, then answer it
- `not_converging`: accept; if `split_advised` is true, split the slice instead
- `usage_limit`: resume after `resets_at`
- `loop_exhausted` with `checks.status` `failed`: fix the code that `checks.commands` reports, commit it, resume. Accepting does not cover failed checks
- Any other: read `reason`, `message`, `review_file` first

## Limits

- One phase pipeline (`P4`, `P6` and so on) per checkout; a second is refused. Separate git worktrees can run in parallel. `fix` pipelines skip that check: never run two together.
- Without `--background`, a run or review ends with its session.
- `--background` refuses a new run while the same work is paused; `--new` overrides.
- Reviews and pipelines cost money or subscription allowance, and need a signed-in provider.
- A CONCERNS review exits 0. Read the verdict, not the exit code.
- Slice numbers need a project set up with Context Forge.
- Implementing pipelines (`P6`, `P456`) merge the slice branch locally once its code is reviewed and the project's own checks pass, unless `-p merge=false`.
- Those checks are the commands under `checks.commands` in the project's committed `.squadron.toml`. With none, unchecked code merges with a warning: offer to [set them up](https://github.com/ecorkran/squadron/blob/main/docs/PIPELINES.md#setting-up-the-checks).
- `sq review pr` posts nothing without `--post`.
- On macOS and Linux 6.12 or later, a Claude agent that squadron starts can stop only processes it started. `sudo` fails too, and on macOS so does a command that starts a sandbox (`swift build`). If a build needs those, ask the user, then `sq config set agent.confine_signals false --project`. Windows does not enforce this: stop only PIDs you started.
- `bash`, for models that use squadron's own tools, is not sandboxed.
- Inside a run, do not review your own work: the pipeline does.

## Where to read more

`sq <command> --help` describes every option.

- [README](https://github.com/ecorkran/squadron/blob/main/README.md)
- [Quickstart](https://github.com/ecorkran/squadron/blob/main/docs/QUICKSTART.md)
- [Command reference](https://github.com/ecorkran/squadron/blob/main/docs/COMMANDS.md)
- [Pipelines](https://github.com/ecorkran/squadron/blob/main/docs/PIPELINES.md)
- [`sq-mcp`, pipelines as MCP tools](https://github.com/ecorkran/squadron/blob/main/docs/MCP.md)
