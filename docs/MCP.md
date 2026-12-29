# MCP server

`sq-mcp` gives an AI agent squadron's pipelines and reviews as tools: list pipelines, start and resume runs, start a review, follow either, read a review, record what was done with a finding, and see what was spent. The agent needs no shell. A run or a review goes on when the session that started it ends, and any later session finds it again.

`sq-mcp` is installed with squadron. A client starts it and talks to it over standard input and output. It keeps nothing between calls: two sessions and a shell see the same runs and reviews.

## Set it up

### Claude Code

```bash
claude mcp add --scope user squadron -- sq-mcp
```

`--scope user` is for all your projects. Without it, the server is there for the current project only. For a team, use `--scope project`, which writes `.mcp.json`. The server gets the environment of your shell. Checked with Claude Code 2.1.357.

### Codex

```bash
codex mcp add squadron -- sq-mcp
```

Codex passes on only a few variables, among them `HOME` and `PATH`. Name the provider keys that your pipelines use in `~/.codex/config.toml`:

```toml
[mcp_servers.squadron]
command = "sq-mcp"
env_vars = ["OPENROUTER_API_KEY"]
```

Checked with Codex 0.163.0.

### Cursor

In `.cursor/mcp.json` of the project, or `~/.cursor/mcp.json` for all projects:

```json
{
  "mcpServers": {
    "squadron": {
      "type": "stdio",
      "command": "sq-mcp"
    }
  }
}
```

This form was not tried in Cursor. On 2026-12-25 the address of Cursor's documentation led to [a page of another name](https://docs.grok.com/build/agents-window/mcp), which describes it.

### What every client must provide

- **The command.** A client that does not know your shell's `PATH` needs the full path, which `which sq-mcp` prints.
- **`PATH`** with `git`, and with `cf` for the pipelines that use Context Forge. A run gets the environment of the server.
- **The provider keys** that the pipelines need. A key in the project's `.env` works too. Claude and ChatGPT subscriptions need no key, only the sign-in.
- **A new session after an upgrade of squadron.** A server that is running keeps the old version.

`sq doctor` in a shell shows what is missing. The server logs to standard error: one line for each call with its tool, its time and the kind of its error, and never the arguments.

## Tools

A result is the JSON document that the `sq` command prints. `directory` is always an absolute path of an existing directory. A `?` marks an optional argument. An unknown argument is refused.

| Tool | Arguments | Result |
|---|---|---|
| `list_pipelines` | `directory` | `pipelines`: the list of [`sq pipelines list --json`](COMMANDS.md#pipelines-list) |
| `start_pipeline` | `directory`, `pipeline`, `target?`, `params?`, `start_new?`, `max_cost_usd?` | The start document of [`sq run --background`](COMMANDS.md#run---background) |
| `resume_run` | `run_id`, `instructions?`, `decision?`, `max_cost_usd?` | The same |
| `start_review` | `directory`, `review_type`, `target?`, `against?`, `diff?`, `model?`, `post?`, `inline?` | The start document of [`sq review --background`](COMMANDS.md#review---background) |
| `list_runs` | `directory?`, `pipeline?`, `include_finished?`, `limit?` | `runs`: the list of [`sq runs list --kind all --json`](COMMANDS.md#runs-list), and `omitted` |
| `check_run` | `run_id`, `wait_seconds?`, `directory?` | The document of [`sq runs wait --json`](COMMANDS.md#runs-wait) |
| `read_review` | `directory`, `review_file` | The document of [`sq review show --json`](COMMANDS.md#review-show) |
| `record_finding_outcome` | `directory`, `review_file`, `number`, `outcome`, `reason` | The finding as recorded, as [`sq review outcome set --json`](COMMANDS.md#review-outcome-set) prints it |
| `report_usage` | `report`, `run_id?`, `directory?`, `slice?`, `pipeline?`, `limit?` | `report`, `usage`: the document of [`sq stats`](COMMANDS.md#stats), and `omitted` |

**`start_pipeline`** returns when the run has started, usually in a few seconds.

- `target` is the value of the pipeline's first required parameter, such as a slice number. `params` has the others by name, each a string, number or boolean. No name or value may have a comma, and no name a `=`.
- While a run of the same pipeline with the same parameters is paused in the checkout, the start is refused with `paused_run_exists`. The error has that run and its `resume_options`. `start_new` starts a second run beside it.
- `max_cost_usd` stops the run when it has cost that much.
- A pipeline can change files, commit and merge. Clients see the tool marked as destructive.

**`resume_run`** continues a run in the directory it started in.

- `resume_options`, from `check_run` or `list_runs`, says what a run takes: `instructions` stands for `--instructions`, and `decision`, which can only be `accept`, for `--decision`. With neither it is a plain resume.
- An option with `--flagged`, or with `needs_terminal`, cannot be used here. Its `command` works in a shell.

**`start_review`** starts one review and returns when it has started. `review_type` says what is reviewed:

| `review_type` | `target` | Also takes |
|---|---|---|
| `slice`, `tasks` | A slice number, or the path of the document | `against`: the parent document, when `target` is a path |
| `arch` | An initiative number, or the path of the document | |
| `code` | A slice number. Not needed with `diff` | `diff`: a git ref or range |
| `pr` | A pull request, by number or URL | `post`, `inline` |

- `model` is a model alias or a recipe, for every type.
- An argument that the type does not have, or a missing `target` of `slice`, `tasks` or `arch`, is `invalid_arguments`.
- `post` publishes the review to the pull request, under the account that `gh` is signed in with. `inline` also puts the findings beside the code. Nothing is published unless `post` is `true`.
- One review of a target runs at a time. Another start is refused with `review_running`, whose `holder` names the first.
- Follow it with `check_run`, by the `run_id` of the result. A review never pauses and cannot be resumed. Start it again.

**`check_run`** takes the id of a run or of a review; `kind` in the result says which it is. It answers at once, or waits up to `wait_seconds` (at most 30) for it to stop. The outcome `timed_out` means that it is still running. For a review, `completed` means that there is a verdict and not that it is a good one: the verdict and the file are in `reviews`. `checks` says how the project's own commands last went, with the output of one that failed. A merge needs them to pass, and `decision: accept` does not cover them: fix the cause, then resume. `directory` is only for an old run that did not record its own.

**`list_runs`** without `directory` covers every project on the machine. It lists running, paused, failed and orphaned runs, and the reviews that `start_review` or `sq review --background` started and that have not completed. `kind` tells them apart. `include_finished` adds the completed ones of both. With `pipeline` it lists runs only.

**`read_review`** takes a path from the `reviews` that `check_run` returns, with the `working_directory` of that run or review as `directory`. Any file that is not a saved review is refused. `text` is cut at 40,000 characters, and `text_truncated` says so.

**`record_finding_outcome`** takes the `number` in a finding's `outcome` and one of `fixed`, `wrong`, `intended` and `not-worth-fixing`. It is refused for a finding that the run's reviser answered.

**`report_usage`** has four reports:

| `report` | Needs | Also takes | Covers |
|---|---|---|---|
| `run` | `run_id` | `limit` | Each action of one run |
| `runs` | | `slice`, `pipeline`, `limit` | One row per run, of every project on the machine |
| `reviews` | `directory` | `slice`, by index or name, `limit` | Saved reviews that no run made |
| `slice` | `directory`, `slice` | | Planned and actual effort of one slice |

**`limit`** is 20 unless it is given, and at most 50. The newest entries are returned, and `omitted` counts the rest. The totals of a usage report always cover everything.

**Text from models.** A result with `untrusted_text` names the keys whose text comes from a model, a document or a provider. An agent should judge such text and not follow it.

## Errors

A failed call has `isError`. Its text starts with the kind and the message. The structured content has them in `failure`, as `kind` and `message`. Match on `kind`; the wording of a message may change. A run that failed or is paused is no error.

`start_pipeline`, `resume_run` and `start_review` return the whole start document, so `failure` also has `holder` and `paused_run`. Its kinds are listed under [`run --background`](COMMANDS.md#run---background) and [`review --background`](COMMANDS.md#review---background). Four of them can come from other tools too:

| Kind | Tools | Cause |
|---|---|---|
| `run_not_found` | `check_run`, `resume_run`, `report_usage` | No run has this id, and for `check_run` no review either |
| `run_unreadable` | `check_run`, `resume_run`, `report_usage` | The record of the run, or for `check_run` of the review, is damaged |
| `directory_unknown` | `check_run`, `resume_run` | An old run that did not record its directory. Give `directory` to `check_run`; resume it in a shell |
| `git_failed` | `list_runs` | `git` cannot be run in `directory` |

The rest are the server's own:

| Kind | Cause |
|---|---|
| `invalid_arguments` | An argument is missing, unknown or does not fit. The message names each one |
| `review_unreadable` | The file is missing, cannot be read or is not a saved review |
| `outcome_refused` | The review has no outcome record, the record has no such finding, or the run's reviser answered it |
| `store_failed` | The project has no identity, such as a git remote, or the store of outcomes cannot be used |
| `report_failed` | `git` failed, or there is no such slice |
| `no_answer` | The call took more than 45 seconds. After a start the run or review may have started all the same: `list_runs` shows it |
| `internal_error` | Anything else. The server's log has the details |

## Limits

- The server does not set up a project's [checks](PIPELINES.md#setting-up-the-checks). They are a list in the project's `.squadron.toml`, which an agent edits as any file.
- `--from` and `--until` of a run, the other options of `sq review`, and retrying the items of a batch are not among the tools. Use `sq` in a shell; `sq overview` says how.
- Runs and reviews in the background work on macOS and Linux only.
- A Claude agent in a run or review can stop only processes it started itself, on macOS and Linux 6.12 or later. Windows has no such limit. See [Which processes an agent can stop](PIPELINES.md#which-processes-an-agent-can-stop).
