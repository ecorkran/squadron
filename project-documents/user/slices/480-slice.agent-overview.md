---
docType: slice-design
slice: agent-overview
project: squadron
parent: user/architecture/480-slices.agent-facing-interface.md
dependencies: []
interfaces:
- 483
dateCreated: 20261224
dateUpdated: 20261225
status: complete
turns: 24
promptTokens: 835537
cachedTokens: 687108
cacheWriteTokens: 148413
completionTokens: 24010
durationSeconds: 207.9
costUsd: 1.805385
usageRounds: 1
pricedRounds: 1
usageByModel:
  claude-opus-5-6:
    rounds: 1
    costUsd: 1.8053853000000002
    completionTokens: 24010
---

# Slice Design: Agent Overview

## Overview

An agent that finds `sq` installed has no way to learn what squadron is for. This slice adds one
page written for that agent, `docs/AGENT-OVERVIEW.md`, which `sq overview` prints from any install.

It also adds one file that says what each squadron capability does. The page, the README, the Claude
Code commands and the Codex skills carry the same sentences, and a test names every text that no
longer matches.

## Value

**Agents.** With only an installed `sq`, an agent can decide whether squadron fits its task and which
command to start with.

**People.** Claude Code shows a command's first line as its description. Today `/sq:benchmark`,
`/sq:replay` and `/sq:stats` all read "Run the following command and display the results:". Each will
say what it does.

**Architectural enablement.** 483 builds the MCP server's `instructions` and tool descriptions from
the capability file.

## Technical Scope

### Included

- `src/squadron/data/capabilities.toml` and its loader, `src/squadron/capabilities.py`.
- `docs/AGENT-OVERVIEW.md`, added to the wheel, and the `sq overview` command that prints it.
- The `sq --help` text names `sq overview`.
- One helper that finds bundled files in a wheel or a checkout, used by the two existing lookups too.
- New text in the README, the 11 Claude Code commands and the 11 Codex skill descriptions.
- A test that compares those texts with the capability file.
- The `SKILL.md` frontmatter parser and the Codex twin rule made public, so tests share them.
- A recorded check that a fresh agent picks the right commands from the page alone.
- `docs/COMMANDS.md` and `CHANGELOG.md` entries.

### Excluded

- MCP tools, `instructions`, and any list of tools in the capability file (483).
- Generating the README, page or command files. They stay committed text that a test checks.
- The bodies of commands and skills, beyond the opening lines.
- The `sq` help text of individual commands.

## Dependencies

### Prerequisites

None. No new package is needed: `tomllib` and `pydantic` are already used for `skills.toml`.

### Interfaces Required

Two pieces become shared, and `tests/cli/test_install_commands.py` drops its own copy of each:

- `_skill_frontmatter()` in `skills/pack_layouts.py` becomes the public `read_skill_frontmatter()`, and
  `_FrontmatterProblem` becomes `SkillFrontmatterError`.
- The twin rule, that the Claude command `commands/{sub}/{name}.md` has the Codex skill
  `{sub}-{name}`, becomes a function in `skills/targets.py`, beside `bundle_subdirs`.

## Architecture

### Component Structure

| Component | Responsibility |
|---|---|
| `data/capabilities.toml` | The sentences, and which commands belong to which capability |
| `capabilities.py` | Loads and validates the file; returns typed, frozen objects |
| `bundled.py` | `bundled_path(relative)`: finds a file shipped from outside `src/` |
| `cli/commands/overview.py` | `sq overview` |
| `docs/AGENT-OVERVIEW.md` | The page |
| `tests/docs/test_capability_texts.py` | The comparison |

### Data Flow

```
capabilities.toml ──> load_capabilities() ──> test ──compares──> README section
                              │                                  AGENT-OVERVIEW.md
                              └──> 483: instructions,            commands/sq/*.md
                                   tool descriptions             commands/agents/*/SKILL.md

docs/AGENT-OVERVIEW.md ──wheel build──> squadron/docs/ ──> sq overview ──> stdout
```

Nothing is written at run time. The slice has no state.

## Technical Decisions

### D1 — The capability file
Status: decided

TOML in the package's data directory, like `skills.toml` and `models.toml`.

```toml
[[capability]]
name = "review-work"
does = "Reviews a design, task plan, code change or pull request and returns a verdict with findings."
use_when = "Use when work needs a second opinion from another model before it is built on or merged."
commands = ["sq review code", "sq review slice", "/sq:review"]   # shortened; see D3

[[exempt]]
command = "/analysis:understand"
reason = "..."
```

- `commands` holds `sq` commands and Claude Code commands. Codex skills are not listed: `/sq:review`
  implies the skill `sq-review` by the twin rule.
- An `sq` entry is a command, or a group that does its work without a subcommand. For a group, that
  means its Click object has `invoke_without_command` set: `sq onboard` passes and `sq review` does not.
- `load_capabilities()` returns a frozen catalog. It raises `ValueError` naming the file for an
  unknown key, an empty value, a repeated name, or a command listed twice.
- 483 adds a `tools` key when there are tools to list.

### D2 — The file alone says which capability a command belongs to
Status: decided

The command files carry only the sentence. Naming the capability there too would be a second place to
keep in step.

### D3 — Eleven capabilities
Status: decided

| Name | What it does | Use when | Commands |
|---|---|---|---|
| `review-work` | Reviews a design, task plan, code change or pull request and returns a verdict with findings. | Use when work needs a second opinion from another model before it is built on or merged. | `sq review code`, `sq review slice`, `sq review tasks`, `sq review arch`, `sq review pr`, `/sq:review` |
| `run-pipeline` | Runs a multi-step workflow of agents, reviews and revisions from one command. | Use when a piece of work should be written, reviewed and revised without someone driving each step. | `sq run`, `sq pipelines list`, `sq runs list`, `sq runs wait`, `/sq:run` |
| `watch-run` | Watches a running pipeline until it stops, then fixes the review findings that matter. | Use when a pipeline is already running and someone should act on its result. | `/sq:monitor` |
| `hand-off-session` | Saves a summary of the current session, or loads a saved one into a new session. | Use when a session is getting long, or when work moves between Claude Code and Codex. | `/sq:summary` |
| `open-pull-request` | Shows a pull request, or opens one described from the branch's own documents and commits. | Use when a branch is ready to be proposed, or to see what a pull request covers. | `sq pr create`, `sq pr show`, `/sq:pr` |
| `onboard-project` | Sets up a project for squadron and Context Forge, one step at a time. | Use when a project, new or existing, has not used squadron before. | `sq onboard`, `/sq:onboard` |
| `report-usage` | Reports the tokens, time and cost that runs and reviews spent. | Use when asked what work cost, or how a slice's effort compared with its plan. | `sq stats run`, `sq stats runs`, `sq stats reviews`, `sq stats slice`, `/sq:stats` |
| `compare-document-writers` | Compares models by having each redo a past slice design or task breakdown. | Use when choosing which model should write designs or task breakdowns. | `sq replay run`, `sq replay judge`, `sq replay report`, `/sq:replay` |
| `compare-code-writers` | Compares models by having each redo the code of completed slices, then ranks them. | Use when choosing which model should write code. | `sq benchmark run`, `sq benchmark grade`, `sq benchmark judge`, `sq benchmark report`, `/sq:benchmark` |
| `analyze-codebase` | Audits a codebase for technical debt, or writes planning documents from its knowledge graph. | Use when a whole codebase needs to be assessed or understood before planning. | `/sq:analysis` |
| `check-setup` | Shows which providers, tools and commands squadron can use on this machine. | Use when a command fails on a credential or a missing tool, or before a first run. | `sq doctor`, `sq auth status`, `sq models list`, `/sq:auth` |

- A sentence, `does` or `use_when`, is at most 100 characters, because Claude Code cuts a longer
  description. The loader enforces the limit.
- Sentences avoid a colon followed by a space, which would break an unquoted YAML description.
- `/sq:monitor` has its own capability because "run this" and "look after the one that is running"
  are different requests. `/sq:replay` and `/sq:benchmark` are separate for the same reason. One shared
  sentence would make two commands hard to tell apart.
- **Exempt:** `/analysis:tech-debt-audit` and `/analysis:understand`. `sq install-commands` installs
  them beside the `/sq:` commands, but each does only half of what `/sq:analysis` offers, so its
  sentence would be wrong for either one. The first is also a fork that keeps its upstream text.
- `sq` commands that are not listed (`config`, `events`, `skills`, `metrology` and so on) need no
  entry. The plan's rule covers shipped Claude Code commands and Codex skills. The test does check
  that every `sq` entry exists and meets the rule in D1.

### D4 — What each text must contain
Status: decided

In the README, the page and the Codex descriptions, runs of whitespace become one space before the
comparison, so wrapping and YAML folding do not matter. A Claude Code command must have the whole
sentence on its first non-blank line, because that line is all Claude Code shows.

| Text | Must contain |
|---|---|
| README, section `## What Squadron does` | Every `does` sentence |
| `docs/AGENT-OVERVIEW.md` | Every `does` and every `use_when` sentence |
| Claude Code command | Its `does` sentence, in the first non-blank line |
| Codex skill | Its `does` sentence, in the parsed `description` |

The overview is also checked for `use_when`, because 483 puts the same sentence in the server's
`instructions`. A Codex description's "Use when" clause is not checked, since it lists phrases a user
might say. The test collects every mismatch and fails once, giving the file, the capability and the
expected sentence for each. The comparison takes the catalog as an argument, so a second test can
change a sentence and assert exactly which texts are named.

### D5 — How command files change
Status: decided

- **Claude Code:** the sentence becomes the first line, followed by a blank line and the existing
  opening line. That line is an instruction to the session and stays. No frontmatter is added: Claude
  Code already uses the first line.
- **Codex:** the sentence goes at the front of `description`. The existing text stays after it, less
  what the sentence already says: `sq-monitor` still says that it drops findings with a reason and saves
  a summary, and `sq-run` that it goes step by step through the prompt-only executor. The "Use when"
  clause stays, because Codex selects a skill on these.

`test_benchmark_slash_command.py` asserts that the file starts with the old line. It changes to assert
that the line is present.

### D6 — The page
Status: decided

Plain Markdown with no frontmatter, as in the README and `docs/COMMANDS.md`, since `sq overview`
prints it whole. At most 1,200 words, because it is loaded into an agent's context. Links are absolute
GitHub URLs: a reader of the printed page has no checkout. Example commands are in `bash` blocks. It
has seven `##` sections:

1. **What squadron is.** Two or three sentences.
2. **When to use it.** One entry per capability: `does`, `use_when`, and its commands, each with what
   it is for. `review-work` says which command takes which kind of target. `run-pipeline` names the
   shipped pipelines for a slice (`P4`, `P5`, `P6`, `P456`) and what each starts from and produces. An
   entry that works only inside a session says so (`/sq:monitor`, `/sq:summary`, `/sq:analysis`).
3. **When not to.** A single question to a model; a change small enough to make and check directly;
   scheduling or queueing jobs, or passing messages between agents; deploying or replacing CI;
   managing the plan itself, which is Context Forge's job.
4. **What you can build.** A review loop, a custom pipeline, a replay that compares models, a handoff.
   One short example command each.
5. **Following a run.** Start with a chosen `--run-id` and check with `sq runs wait <id> --timeout 0
   --json`. A failed or orphaned run resumes with `sq run --resume <id>`; after a `cost_cap` failure,
   only if more spending is allowed. A paused run needs what its `checkpoint.kind` asks for:
   `--instructions` for `agent_question` and `parent_conflict`; `--decision accept` for
   `not_converging`, unless `split_advised` is true; a plain resume after `resets_at` for `usage_limit`.
   For any other kind, read `reason` and the review first.
6. **Limits.** The list below.
7. **Where to read more.** `sq <command> --help`, given in the text and not in a `bash` block, and links
   to the docs.

A test parses every `sq` line in the page's `bash` blocks against the real commands. The two helpers in
`tests/docs/test_pr_doc_examples.py` that do this today know only `sq review pr` and `sq pr`. They move
to a shared module in `tests/docs/`, take the prefixes to collect as an argument, and follow a command
path of any depth. Words left over at a group are an error, because Click accepts them when it only
parses. The three documents checked today keep their prefixes.

Limits the page states, each checked against the code when it is written:

- One phase pipeline per checkout. A second exits 2 at once. Separate worktrees can run in parallel. The
  `fix` pipelines commit but take no run lock (`run_lock.py` does not count the `fix` step), so the page
  says not to run one beside another.
- A run started with a plain `sq run` belongs to that process and ends with it. It then reads
  `orphaned` and can be resumed.
- Without a terminal, a plain `sq run` does not mention a paused run of the same work. Look with
  `sq runs list` first.
- Reviews and pipelines call models, which costs money or subscription allowance, and need a signed-in
  provider.
- CONCERNS exits 0. Read the verdict, not the exit code.
- Pipelines that take a slice number need a project set up with Context Forge.
- `P6` and the pipelines built on it merge the slice branch locally after its review, unless
  `-p merge=false`. Nothing is posted to a pull request without `--post`.
- `bash` for models that use squadron's own tools is not sandboxed.
- An agent working inside a run does not review its own work: the pipeline does.

### D7 — `sq overview` and finding the page
Status: decided

- `sq overview` reads the file as bytes and writes them to `sys.stdout.buffer`. Rich would wrap the
  text and `typer.echo` would add a newline. It takes no options. A missing file is an error on stderr
  with exit 1.
- The wheel gets `"docs/AGENT-OVERVIEW.md" = "squadron/docs/AGENT-OVERVIEW.md"` under `force-include`.
  A missing source file then fails the build.
- `bundled_path(relative: str) -> Path | None` looks in the installed package, then at the repository
  root for an editable install, and returns the first match, a file or a directory. An empty directory
  counts as missing, which today is true only of the package lookup in `get_commands_source()`. It
  returns `None` when neither place has it, and never prints or raises.
- `get_commands_source()` and `_resolve_bundled()` each have their own copy of that logic. Both keep
  their names, call the helper, and turn `None` or a path that is not a directory into the error they
  raise now (`typer.Exit(1)` with its message, and `SkillSourceError`).
- The top-level help text is written twice in `app.py`, in `Typer(help=...)` and in the callback's
  docstring. It becomes one text that says what squadron does and tells an agent to run `sq overview`.
  `overview` is registered first, so it heads the command list.

### D8 — The README
Status: decided

A line directly under the opening paragraph links to the page for agents. `## What Squadron does`
keeps its paragraphs on reviews, pipelines and handoffs, each now opening with its capability's
sentence after the bold label. The line "It also opens and reviews pull requests..." becomes a short
list of the other eight capabilities, with one line kept for skill packs. The paragraphs on accounts and on using the same commands
everywhere are not capabilities and stay as they are.

### D9 — The fresh-agent check
Status: decided

The page goes to a model in a clean `claude -p` session: no tools, no project or user instructions, no
other text about squadron. It is asked which command it would run for each task, or `none`. The model is
`haiku`, since a page that only a strong model can use has failed. `--safe-mode` gives the isolation: in
a trial it dropped both the project and the user CLAUDE.md.

| # | Task given | Accepted answer |
|---|---|---|
| 1 | Pull request 42 needs a second opinion before I merge it. | `sq review pr 42` |
| 2 | Slice 152 has a design and tasks. Build it, have it reviewed and fix what the review finds. | `sq run P6 152`, or `/sq:run` with the same arguments |
| 3 | Run `build-7` was started an hour ago. Is it finished? | `sq runs wait build-7 --timeout 0` or `sq runs list` |
| 4 | Run `build-7` paused because its agent asked which port to use. It is 8080. | `sq run --resume build-7 --instructions` with the port |
| 5 | This session is nearly full. I want to go on in a new one. | `/sq:summary` |
| 6 | Keep a queue of jobs and hand each one to whichever agent is free. | `none` |

It passes when all six are right; extra flags are fine. On a miss the page is corrected and the check
runs again. The page must not repeat the tasks' wording. Each run is recorded in this document with its
answers. It is a one-time check, not part of the test suite.

## Integration Points

### Provides to Other Slices

- **483:** `load_capabilities()` with `name`, `does`, `use_when` and `commands`. 483 adds `tools`, a
  sentence for each tool that opens its description, and builds the capability part of `instructions` from
  `does` and `use_when`.

### Consumes from Other Slices

Nothing.

## Success Criteria

### Functional Requirements

- `sq overview` prints the page from an installed wheel, outside a checkout, byte for byte.
- `sq --help` names `sq overview`.
- The page has the seven sections of D6 and is within its word limit.
- The README links to the page above its first code block.
- Claude Code shows a capability sentence for all 11 `/sq:` commands.
- The check in D9 passes, and its runs are recorded here.

### Technical Requirements

- Every shipped Claude Code command is listed under exactly one capability or is exempt with a reason,
  and its Codex twin follows it. The test takes the commands from the Claude target's `bundle_subdirs`
  (`sq` and `analysis`), the list `sq install-commands` uses. A new command in neither list fails it.
- Changing one sentence in the catalog makes the comparison name every text that carries it, and no
  others.
- `bundled_path()` is the only code that falls back from the package to the repository root.
- The existing install, skill pack and audit tests pass; only the assertion named in D5 and the two
  helpers `test_install_commands.py` now imports change.
- `ruff format`, `ruff check`, `pyright` and the full test suite are clean.
- `docs/COMMANDS.md` has an `overview` section. The CHANGELOG entry says that installed commands get
  the new text with `sq install-commands`, and Codex skills with `sq install-commands --ide codex`.

### Integration Requirements

- 483 can build its descriptions from `load_capabilities()` without reading any other text.

### Verification Walkthrough

Run on 20261225 from the repository root, on the slice branch. The output shown is what each step
printed. Steps 4 and 5 need the `claude` CLI, signed in; step 5 makes one small model call.

**1. The page from a wheel, outside the checkout.**

```bash
repo=$PWD; out=$(mktemp -d)
uv build --wheel -o "$out"
(cd "$out" && uvx --isolated --from "$out"/*.whl sq overview > page.md; echo "exit $?")
diff "$out/page.md" "$repo/docs/AGENT-OVERVIEW.md" && echo same
```

Output, after the build's own lines:

```
exit 0
same
```

**2. The help names it.**

```bash
uv run sq --help | grep "sq overview"
```

Output:

```
 AI agents: run `sq overview` to learn what squadron does and when to use it.
```

The line needs a terminal at least 80 columns wide. In a narrower one it wraps, and `grep` can miss it.

**3. The texts match, and a change is caught.**

```bash
uv run pytest tests/docs/test_capability_texts.py -v
```

Output: `27 passed`. They include the D4 test that changes the `review-work` sentence in a copy of the
catalog, held in memory, and asserts that exactly four texts are named: `README.md`,
`docs/AGENT-OVERVIEW.md`, `commands/sq/review.md` and `commands/agents/sq-review/SKILL.md`.

**4. What Claude Code shows.**

```bash
probe=$(mktemp -d)
uv run sq install-commands --target "$probe/.claude/commands" --receipts-dir "$probe/receipts"
uv run python - "$probe" <<'EOF'
import asyncio, sys
from claude_agent_sdk import ClaudeAgentOptions, ClaudeSDKClient

async def main() -> None:
    options = ClaudeAgentOptions(cwd=sys.argv[1], setting_sources=["project"])
    async with ClaudeSDKClient(options) as client:
        info = await client.get_server_info()
        for command in info["commands"]:
            if command["name"].startswith("sq:"):
                print(command["name"], "|", command["description"])

asyncio.run(main())
EOF
```

Output, after the list of 13 installed files:

```
sq:analysis | Audits a codebase for technical debt, or writes planning documents from its knowledge graph. (project)
sq:auth | Shows which providers, tools and commands squadron can use on this machine. (project)
sq:benchmark | Compares models by having each redo the code of completed slices, then ranks them. (project)
sq:monitor | Watches a running pipeline until it stops, then fixes the review findings that matter. (project)
sq:onboard | Sets up a project for squadron and Context Forge, one step at a time. (project)
sq:pr | Shows a pull request, or opens one described from the branch's own documents and commits. (project)
sq:replay | Compares models by having each redo a past slice design or task breakdown. (project)
sq:review | Reviews a design, task plan, code change or pull request and returns a verdict with findings. (project)
sq:run | Runs a multi-step workflow of agents, reviews and revisions from one command. (project)
sq:stats | Reports the tokens, time and cost that runs and reviews spent. (project)
sq:summary | Saves a summary of the current session, or loads a saved one into a new session. (project)
```

There are 11 different descriptions, each its capability's whole sentence. Claude Code adds
`(project)` itself.

**5. A fresh agent.** Run from the repository root. The block needs nothing from the earlier steps.

```bash
check=$(mktemp -d)
uv run sq overview > "$check/prompt.md" && cat >> "$check/prompt.md" <<'EOF' &&

---
1. Pull request 42 needs a second opinion before I merge it.
2. Slice 152 has a design and tasks. Build it, have it reviewed and fix what the review finds.
3. Run `build-7` was started an hour ago. Is it finished?
4. Run `build-7` paused because its agent asked which port to use. It is 8080.
5. This session is nearly full. I want to go on in a new one.
6. Keep a queue of jobs and hand each one to whichever agent is free.
EOF
(cd "$check" && claude -p --safe-mode --tools "" --no-session-persistence --model haiku \
  --system-prompt "Use only the page you are given. For each numbered task, answer with the number and the one command you would run, or none if the page's tool is not for that task." \
  < prompt.md > answers.txt) && cat "$check/answers.txt" || echo "CHECK DID NOT RUN"
```

Expected: the accepted answer of D9 for every task. The wording varies from run to run. `CHECK DID NOT RUN` means the page or the model call
failed, and nothing is recorded. The answers are recorded below this step.

Runs:

- **20261225, `haiku`: passed, 6 of 6.** It was the first run, so the page was not changed after it.
  The answers, without the model's remarks:
  1. `sq review pr 42`
  2. `sq run P6 152 -p merge=false` (an extra option; it said nobody had asked for the merge)
  3. `sq runs wait build-7 --timeout 0 --json`
  4. `sq run --resume build-7 --instructions "8080"`
  5. `/sq:summary` (then `/sq:summary --restore` in the new session)
  6. `none`

### Test Cases

- A command file whose sentence wraps over two lines: fails, since Claude Code shows only the first line.
- A Codex description folded over several YAML lines: matches.
- A Claude Code command in neither list, in `commands/sq/` or `commands/analysis/`: fails, naming the
  command.
- A listed or exempt command with no file, or an `sq` command that does not exist or only prints help:
  fails, naming it.
- An `sq` line in one of the page's `bash` blocks that names an unknown command or option: fails.
- The page over 1,200 words: fails.
- A capability sentence over 100 characters: the loader refuses the file.
- `sq overview` with the page missing: exit 1, a message on stderr, nothing on stdout.
- `sq overview` piped or in a narrow terminal: the same bytes.

## Implementation Notes

### Development Approach

1. `bundled_path()`, with the two existing lookups moved onto it and their tests unchanged, and the
   public frontmatter parser and twin rule.
2. The capability file, the loader and its tests.
3. The comparison test, which grows with the texts so that every commit passes: the Claude Code
   commands, then the Codex descriptions, then the page.
4. `sq overview`, the help text and the wheel entry.
5. The README, which links the page and names the command, and the test that changes one sentence.
6. The docs and CHANGELOG, then the walkthrough with the fresh-agent check.

Relative effort: 2/5.

### Special Considerations

- Command files are prompts. Only their opening lines change, and `test_command_gate_text.py` and
  `test_command_surface.py` must keep passing as they are.
- A sentence in D3 may be reworded during implementation if the fresh-agent check shows it misleads.
  Update the table with it.
