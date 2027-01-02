---
docType: guide
title: Pipeline Authoring Guide
dateCreated: 20260410
dateUpdated: 20260714
---

# Pipeline Authoring Guide

Pipelines let you compose multi-step AI workflows and run them with a single command.

```bash
sq run P456 152           # run the built-in slice lifecycle pipeline
sq pipelines list         # list all available pipelines
```

---

## Quick Start

Three commands to verify the system works before reading further:

```bash
sq pipelines list                     # show all available pipelines, grouped by source (-v: params)
sq run P456 152                       # run the full slice lifecycle for slice 152
sq run example 152 --dry-run          # show the step plan, and the items each "each" step would select, without executing
sq run P6 152 --until revise-code     # run only the top-level steps up to and including revise-code
```

**Stopping at a step.** `sq run <pipeline> --until STEP` runs the pipeline's top-level steps in order, up to and including the step named `STEP`, then ends the run as complete. `STEP` is a top-level step's name; a name that is not one is refused before anything runs, and the error lists the choices. It works with `--dry-run`, which then lists only the steps that would run. A resume of the run stops at the same step. `--until` cannot be combined with `--producer-only`. The head-to-head benchmark uses it to run `P6` through its code-review revision loop and stop before the merge.

---

## YAML Grammar Reference

Each pipeline is a YAML file with a fixed top-level structure. The pipeline's name is its file name: `sq run my-loop` runs `my-loop.yaml` (case-insensitive), and that name is what `sq pipelines list`, commit messages, DEVLOG entries, batch reports and summary files use.

| Field | Type | Required | Description |
|---|---|---|---|
| `name` | string | no | A label for people reading the file. Ignored by squadron; the file name is the pipeline's name |
| `description` | string | yes | One-line description shown in `sq pipelines list` |
| `params` | map | no | Parameter declarations (`name: required` or `name: default-value`) |
| `model` | string | no | Pipeline-level default model alias |
| `steps` | list | yes | Ordered list of step definitions |

### Parameter placeholders

Parameters declared in `params` can be referenced anywhere inside step configs using `{param_name}` syntax.

**Required vs default params:**
- `param: required` — caller must supply the value positionally or with `--param param=value`
- `param: sonnet` — default applied automatically when caller does not override

Several params can go in one `--param`/`-p`, comma-separated: `-p review-model=sonnet,max-revisions=3`. A pair without `=` is an error. Because commas separate pairs, a `-p` value cannot contain a comma.

**YAML quoting — mandatory:**

When a placeholder is the entire field value, it must be quoted:

```yaml
# CORRECT
model: "{model}"

# WRONG — bare braces parse as a YAML flow mapping and cause a load error
model: {model}
```

This applies whenever `{...}` is the full value of a scalar field. If the placeholder is embedded in a longer string (`"Reviewing slice {slice}"`) no quoting is needed.

### Step syntax

Each step is a single-key YAML map. The key is the step type; the value is the step config:

```yaml
steps:
  - design:          # step type: design
      phase: 4       # step config
      model: opus
```

### Scalar shorthand

For steps that accept a single string config, you can use the `key: value` shorthand:

```yaml
steps:
  - devlog: auto     # equivalent to: devlog: {mode: auto}
```

### Effort of a step

`effort:` sets the reasoning effort of one step's model call, in place of the one its model's alias sets. The levels are `none`, `low`, `medium`, `high` and `xhigh`.

```yaml
params:
  slice: required
  effort: ""            # not set unless -p effort=LEVEL is given
steps:
  - implement:
      phase: 6
      model: opus
      effort: "{effort}"
      review: { template: code, effort: medium }
```

| Step | What the level applies to |
|---|---|
| `dispatch`, `summary`, `review` | The step's model call. On a [recipe](#recipe-reviews), every reviewer and no other stage |
| `design`, `tasks`, `implement`, `fix` | The dispatch. The review has its own, in the step's `review:` block |
| `loop`'s `resolve:` | The resolve dispatch |

On any other step the key is an error, because nothing would read it. An empty value is the same as no key. That is what `effort: ""` in `params` is for: the pipeline runs as it always did unless `-p effort=LEVEL` is given.

**One Claude session has one level.** The Claude steps of a run (dispatches and summaries) share one session, and its level is fixed when it opens, at the level of the first step in it. **So put the same level on every Claude step**, which one `"{effort}"` param does. These are refused before the run starts:

- a step in the session that asks for another level than the session's;
- a step without the key whose level another step's key would change;
- a Claude `dispatch` two containers deep (a `loop` in an `each`) that asks for a level when no other step opens the session. Such a step cannot open it.

`compact` takes no `effort:`. It runs in the session, at the session's level, and when a step asks for a level it is not the step that sets it. Reviews, steps on other providers, `allowed_tools: []` dispatches and the branches of a `fan_out` are not in the session, so each can have any level.

**Refused before the run starts**, and by `--dry-run`:

- a level the model does not take, or a model whose [levels are not known](#effort-levels-of-a-model). For a pool this covers every member, for a recipe every reviewer;
- a level or a model that has no value yet, such as `effort: "{item.effort}"` in an `each`;
- `-p effort=LEVEL` on a pipeline that declares no `effort` param, which is every built-in one: copy it and add the key to its steps;
- `-p effort=LEVEL` with a plain `sq run --resume`, because the run keeps the level it was started with;
- with `--prompt-only`, a level on a dispatch or summary that runs on Claude or names no model. It runs in your own Claude Code session, whose level squadron cannot set; use `/effort` there. A review and a step on another provider take the key as usual.

`sq run --validate` reports what the file alone shows: an unknown level and a key nothing reads.

---

## Step Type Catalog

### Phase steps: `design`, `tasks`, `implement`

**Purpose:** Run a Context Forge phase — build context, dispatch to the LLM, optionally review the output, and commit the result.

**Expansion sequence:**
[`cf-op(set_arch)`] → `cf-op(set_slice)` → `cf-op(set_phase)` → `cf-op(build_context)` → `dispatch` → [`review` → `checkpoint`] → `commit`

The `commit` stages only the files the step produced — see [Commits](#commits).

The cf calls follow Context Forge's switching rule: arch (which switches the initiative and sets its slice plan), then slice (which must be in that plan), then phase, then build. `set_arch` runs only when the step has a `plan:` key.

**Fields:**

| Field | Type | Required | Description |
|---|---|---|---|
| `phase` | int | yes | Context Forge phase number |
| `plan` | string | no | Architecture index of the slice plan to work in (e.g. `"900"`). Switches cf to the arch that owns that plan (read from the plan file's `parent:`) before setting the slice. Never runs `cf set plan` |
| `model` | string | no | Model alias for the dispatch action |
| `effort` | string | no | Reasoning effort of the dispatch. See [Effort of a step](#effort-of-a-step) |
| `review` | string or dict | no | Review template name, or `{template, model, effort}` dict |
| `checkpoint` | string | no | When to pause: `always`, `on-concerns`, `on-fail`, `never` (default: `never`) |
| `existing` | string | no | `create` (default) — the dispatch always writes the artifact. `keep` — skip the model call and go straight to the review (and any revise loop) when there is already something to review: for a slice's `design` or `tasks` step, its file exists; for `implement`, the slice branch has commits of its own ahead of the target (merge commits don't count, so a branch that was only caught up still gets implemented). Not valid on an initiative-scoped step. `tasks-plan` uses it to re-review existing tasks; the code pipelines use it so a rerun re-reviews a slice's work instead of reimplementing it |

**Example:**

```yaml
- design:
    phase: 4
    model: opus
    review:
      template: slice
      model: minimax31-flash
    checkpoint: on-concerns
```

---

### `compact`

**Purpose:** Reduce the current session's context. Dispatches the best available mechanism per environment — no configuration required.

| Environment | Mechanism |
|---|---|
| `sq run` (true CLI) | Session-rotate: capture summary → disconnect → new session → restore |
| IDE / Claude Code CLI (prompt-only) | Dispatches `/compact` via `claude_agent_sdk.query()`, awaits `compact_boundary` |

**Fields:**

| Field | Type | Required | Description |
|---|---|---|---|
| `model` | string | no | Model alias used for summary capture in the true-CLI rotate path. Default: the run's `model` parameter, else the session's model. The summary is a turn of the Claude session, so a model of another provider is not used: the session's model writes it, with a warning |
| `instructions` | string | no | Passed to `/compact` as prompt body (prompt-only) or summary instructions (true CLI) |

It takes no `effort:`: a compact runs at the level of the [run's session](#effort-of-a-step).

**Note:** `compact:` no longer implicitly captures a summary artifact. If you need a summary artifact around a compaction, use the explicit compose pattern:

```yaml
- summary:
    emit: [file]       # capture artifact before compacting

- compact:             # reduce context in place

- summary:
    restore: true      # re-inject the captured summary
```

**Migration:** pipelines that relied on `compact:` producing a summary (via the old `emit: [rotate]` expansion) must add an explicit `summary:` step before `compact:`.

**Example:**

```yaml
- compact:
    model: haiku
    instructions: Keep the most recent branch results verbatim; drop tool-use details.
```

---

### `summary`

**Purpose:** Generate a session summary and route it to one or more destinations; or re-inject a previously captured summary (`restore: true`).

**Fields:**

| Field | Type | Required | Description |
|---|---|---|---|
| `template` | string | no | Compaction template name (default: `default`) |
| `model` | string | no | Model alias for summary generation |
| `effort` | string | no | Reasoning effort of the summary. Not with `restore: true`. See [Effort of a step](#effort-of-a-step) |
| `emit` | list | no | Destination list — see options below |
| `restore` | bool | no | If `true`, re-inject the most recent prior summary instead of generating a new one |
| `checkpoint` | string | no | Same triggers as phase steps |

**Restore mode:** `restore: true` reads the most recent `summary` result from prior steps and seeds it back into the session via `sdk_session.seed_context()`. Use after `compact:` to preserve a summary artifact across context reduction.

```yaml
- summary:
    restore: true
```

**Emit destinations:**

| Destination | Effect |
|---|---|
| `stdout` | Print to terminal |
| `clipboard` | Copy to system clipboard |
| `clipboard-optional` | Copy to system clipboard only when `summary.clipboard` is `true` (off by default). The built-in pipelines use this. |
| `rotate` | Inject as compacted context and rotate the session |
| `{file: path}` | Write to file (relative to project root) |

A step whose only destination is `rotate` is skipped, with no model call, when the run has no SDK session (a non-SDK model, or prompt-only mode): there is no session context to reset. `rotate` combined with any other destination still requires an SDK session.

**Example:**

```yaml
- summary:
    template: minimal-sdk
    model: minimax31-flash
    emit: [stdout, clipboard]
```

---

### `dispatch`

**Purpose:** Send a prompt to an LLM as a standalone step, outside a phase build. Used as the fix leg of a loop body (see [Judge-Gated Cycles](#judge-gated-cycles)) or any time you need a one-off model call.

**Fields:**

| Field | Type | Required | Description |
|---|---|---|---|
| `prompt` | string | no | Prompt text. When absent, falls back to the most recent `build_context` output (same behavior as the dispatch action inside phase steps) |
| `model` | string | no | Model alias for the dispatch |
| `effort` | string | no | Reasoning effort of the dispatch. See [Effort of a step](#effort-of-a-step) |
| `feedback` | string | no | `review` — revise against the most recent review in scope. The prompt becomes the step's `prompt` (if any), then that review's findings, then `Revise `<file>` in place; do not create a new file.` naming the file the review read. Takes precedence over a prior `build_context` output, which inside a batch item is the original "create a design" prompt. With no review in scope the step fails: `feedback: review but no prior review in scope`. The findings are numbered (`Finding 1`, `Finding 2`, …) when the review has a CONCERN or FAIL finding, and the prompt then asks the reply to end with one outcome line for each of those (`fixed`, `wrong`, `intended` or `not-worth-fixing`, with a reason). The outcomes of a successful dispatch are recorded; see [`sq review outcome`](COMMANDS.md#review-outcome-show). `merge` — fix what kept the last round of a [merge loop](#the-merge-loop) from merging: the prompt is the step's `prompt` (if any), then the check commands that failed with the end of their output, the files the commands created, and the review's CONCERN and FAIL findings when its verdict stopped the merge. A command that could not start is left out, since no change to the code can help it. With nothing to fix, no model is called and the step succeeds |
| `artifact` | string | no | `design` or `tasks` — the artifact this dispatch rewrites. Gives the step the same post-action handling a design or tasks phase step gets: the dispatch post-condition (the file must be written this run), the `revision_number` stamp and the usage stamp. Set it on every revise step that rewrites a design or task file |
| `prompt_files` | list of strings | no | Files whose content is added to the prompt, in the order listed. See [File-in, file-out steps](#file-in-file-out-dispatch-steps) |
| `reply_from` | string | no | Name of an earlier top-level `dispatch` step whose reply is added to the prompt |
| `reply_format` | string | no | `text` (default) or `json` — with `json` the first JSON object in the reply is extracted |
| `reply_file` | string | no | File that receives the step's reply |
| `delivered_prompt_file` | string | no | File that receives the exact prompt sent to the model |

**Example:**

```yaml
- dispatch:
    prompt: "Address any findings from the prior review."
    model: sonnet
```

A revise round inside a loop:

```yaml
- dispatch: { name: revise, model: "{model}", feedback: review, artifact: design }
```

#### File-in, file-out dispatch steps

A dispatch step can be isolated: it sees only the files and earlier replies you name, and it leaves its reply in files. Two steps that answer a question from a file, where the second sees only the first's claims:

```yaml
steps:
  - dispatch:
      name: extract
      model: deepseek4-flash
      allowed_tools: []
      prompt: "Extract the claims as one JSON object."
      prompt_files: [question.md]
      reply_format: json
      reply_file: claims.json
      delivered_prompt_file: extract.prompt.md
  - dispatch:
      name: answer
      model: deepseek4-flash
      allowed_tools: []
      prompt: "Answer using only these claims."
      reply_from: extract
      reply_file: answer.md
      delivered_prompt_file: answer.prompt.md
```

- **Prompt:** the step's `prompt`, then each `prompt_files` entry, then the `reply_from` reply, joined by a blank line. With any of these keys the step uses only them: there is no `build_context` fallback. Files are read as UTF-8 and added verbatim; `{...}` text inside a file is never substituted. `feedback` cannot be combined with `prompt_files` or `reply_from`.
- **Paths** (`prompt_files`, `reply_file`, `delivered_prompt_file`) are relative to the run's working directory and must not contain `..`. `sq run --io-dir <absolute dir>` resolves them against that directory instead, so a run in someone else's checkout reads its inputs and writes its outputs elsewhere; the agent still works in the checkout. A resume keeps the run's `--io-dir`. `reply_file` and `delivered_prompt_file` must differ. A missing file, a directory, an unreadable file or invalid UTF-8 fails the step before any model call.
- **`reply_from`** names an earlier **top-level** `dispatch` step; it is not supported inside `loop`, `each` or `fan_out` bodies. The reply is that step's `reply_json` when it extracted one, else its full response. The step fails, naming the earlier step, if that step failed, never ran, or recorded no reply. After `sq run --resume` the reply comes from the saved run state.
- **JSON extraction** (`reply_format: json`): each `{` in the reply is tried in order, and the first span that parses as a JSON object is used, exactly as written (code fences and surrounding prose are skipped; `NaN` and `Infinity` are refused). A reply with no object fails the step with `reply contains no JSON object`, and no file is written.
- **Files are written only when the step succeeds**, each replaced whole, never partially. The prompt file is written first and the reply file last. If the reply write fails, the prompt file is put back as it was, so a failed step leaves both files unchanged. If even that restore fails, an ERROR names the prompt file.
- **`allowed_tools: []` means no tools.** A dispatch step with an empty list runs one-shot, never in the persistent session, and the model gets nothing but the prompt: no tools, no `CLAUDE.md`, rules, settings or auto-memory, and no Claude Code system prompt, project rules or earlier conversation. This works on the SDK (Claude aliases such as `sonnet`) and on providers that run no tools of their own (an OpenRouter alias). Every tool call is denied and logged at ERROR, and if the reply shows any tool use the step fails with `failure_kind: tool_isolation` and its reply is discarded. A provider that brings tools it cannot drop (Codex) fails the same way before any model call, naming what is missing. `sq run --validate --strict` reports that case from the pipeline file when the step names its model; a model that arrives through a placeholder, a pool or `--model` is caught at dispatch. Only dispatch steps are checked, and only `sq run` enforces it, not `--prompt-only`. After an Agent SDK upgrade, run the live probe: `SQ_LIVE_SDK=1 uv run pytest tests/providers/sdk/test_tool_less_live.py`.
- **Tool groups.** An `allowed_tools` list may name a group instead of its tools: `read` (`read_file`, `list_files`, `grep`), `write` (`write_file`) or `shell` (`bash`). Groups and tool names mix in one list (`[read, write_file, shell]`), and a tool named twice counts once. Groups are a pipeline shorthand; review templates keep concrete tool names. `sq tools` lists the groups and every registered tool.

---

### `review`

**Purpose:** Standalone review outside a phase build.

**Fields:**

| Field | Type | Required | Description |
|---|---|---|---|
| `template` | string | yes | Review template name (`arch`, `slice`, `tasks`, `code`, or a `judge.*` template such as `judge.slice-vs-arch` — see [Judge-Gated Cycles](#judge-gated-cycles)) |
| `model` | string | no | Model alias for the review. If omitted and no other cascade level (CLI/step/pipeline/config) supplies one, falls back to the template's own `model:` default (e.g. `judge.slice-vs-arch` defaults to `opus`) — but prefer setting this explicitly via a named `params` entry; see the `loop` example below |
| `effort` | string | no | Reasoning effort of the review. See [Effort of a step](#effort-of-a-step) |
| `slice` | string or int | no | The slice to review, usually `"{slice}"` from the pipeline's `params:`. Only the step's own `slice` counts: a pipeline `slice` param no longer reaches a review that does not name it. `judge.*` and other slice-aware templates auto-resolve `input`/`against` from it, and only a review with a `slice` needs Context Forge. With no `slice`, `plan`, `diff`, `files` or `input`, a `code` review covers every commit since the run's first head |
| `judge` | dict | no | Step-level threshold override for judge templates, e.g. `{pass_floor: 90}` — merges over the template's default thresholds |
| `profile` | string | no | Provider profile. Without it the step picks one the way `sq review` does: the model alias's own profile, then the template's `profile:`, then `default_review_profile`, then `sdk`. The same cascade serves both, so a review gives the same profile either way |
| `checkpoint` | string | no | Same triggers as phase steps |
| `round_scope` | string | no | `whole` (default), `changes` or `unreviewed`; a `code` review with a diff only. See [Round scope](#round-scope) |

A `template` name that is not registered fails before the first step runs, naming close matches (`unknown review template 'cod'; did you mean: code?`), not at the step that uses it.

**Example:**

```yaml
- review:
    template: code
    model: minimax31-flash
```

#### Round scope

`round_scope` (`whole`, `changes` or `unreviewed`, default `whole`) is a key of a `code` review step, or of a phase step's embedded `review:`. `P6`, `P56` and `P456` set `round_scope: changes` on the implement step's code review and on the code loop's review, and every merge loop sets `round_scope: unreviewed` on its review. Any other value is refused when the pipeline loads.

With `changes`:

1. **Findings outside the change do not gate.** A CONCERN or FAIL finding whose cited lines are further than 3 lines from every changed line of the review's diff, or that cites an existing file the diff does not list, moves to an `## Outside the change` table in the review file, placed before `## Findings`, with the columns Reason, Severity, Category, Location and Title. The reason is `pre-existing` (outside the whole diff) or `earlier-code` (inside the whole diff but outside the lines the last revise changed). Moved findings do not set the verdict, are not sent to the reviser and are not recorded as outcomes. When the move lowers the verdict, the section's first line gives the verdict before it (`Verdict before these findings were moved: FAIL.`). A finding with no verifiable location (`unverified`, cited lines that do not check out, a missing file, a bare path or `path#symbol` in a changed file) keeps gating. `sq review code` with a slice number or `--diff` applies this part too; a review with `--files` alone has no diff and moves nothing.
2. **A later round is sent only the last revise's changes.** In a loop, a review after the first runs on the diff `<earlier review's end>..<this review's end>`, the end being the sha recorded as `review_range_end` in the earlier review's file. The review file's own directory is left out of that diff. If the round changed no reviewable file, no reviewer is called: the file says `No reviewer was called: the round changed no reviewable file.` and the round's verdict comes from the earlier findings alone. A review with no usable earlier review (the first round, or an earlier review with no `review_range_end` that still resolves) runs on the whole diff, and a loop iteration that falls back logs a WARNING saying why.
3. **Earlier findings are carried, not raised again.** The reviewer is told the earlier CONCERN and FAIL findings and not to report them again. The earlier-findings check of [Requiring that findings were addressed](#requiring-that-findings-were-addressed) (its screens and judge, `judge.findings-addressed`) decides which are still open; a finding it cannot decide stays open, and a judge failure logs a WARNING. The review file lists the open ones first under `## Findings`, each with a `carried-from: <round>` line (the loop iteration that first raised it), then the new findings. An `## Earlier findings` table, before `## Findings`, gives each checked finding's id, severity, location, title, result (`open` or `closed`), what decided it and a note, and the review's summary has a line `**Earlier findings:** carried <n>, new <m>, closed <k>`. The verdict is the one the carried and new gating findings give. The reviser's feedback labels a carried finding `(carried: still open after the last round)` and keeps the finding numbers, so the answers to a revise still line up. `sq stats outcomes` counts a carried finding in its own "Carried findings" table, not again in the others.

`round_scope: changes` is refused, naming the step and the key: in a loop whose body also has a `findings-addressed` gate (use one or the other; checked when the pipeline loads), and on a review with no `diff` (checked before any model call, so a document review cannot take it). `sq review code --max N` copies `P6`'s loop review, so its standalone first review sees the whole diff and the loop's reviews are later rounds.

With `unreviewed`, the review of a [merge loop](#the-merge-loop), the reviewer is sent only the code no review has read:

- It compares the slice branch with the code the slice's saved review file read (`reviewedTree` in its frontmatter). Files under `project-documents/`, `DEVLOG.md` and files that came in with the target do not count. Every other file is shown, whatever its type.
- When nothing is left, no reviewer is called, the step succeeds without a verdict, and the saved review stands.
- Otherwise it is a later round, as under `changes`: open earlier findings are carried and checked, and the new file replaces the saved one. Findings of a review whose file carries `pmAccepted` are closed.
- When it cannot tell what is new (no review file, a failed provider call, an `UNKNOWN` verdict, no `reviewedTree`, or code git no longer has) it reviews the whole slice and logs a WARNING saying why.

A `code` review leaves some file types out of the diff it sends (`*.toml`, `*.yaml`, `*.json` and others). When a review of a whole slice replaces an earlier one and such a file changed since, the new review is sent every file except the project documents. That holds for a pipeline's review with any `round_scope` and for `sq review code <slice>`.

It needs the `code` template and a `slice`, and takes no `diff` or `files`.

#### Recipe reviews

A review step's `model`, a pipeline's `review-model`, and `sq review --model` also take a **recipe** name. A recipe runs several reviewers on the same work, then has comb models mark each reviewer's CONCERN and FAIL findings KEEP or DROP; the kept findings become one review with one verdict, one review file and the same revise loop. The review file's frontmatter has `aiModel: <recipe>` and `aiRecipe: true`, and its body has a "Recipe" table with each stage's outcome, counts and cost. Every recipe review also writes a `recipe_review` record to the metrology store; `sq benchmark recall report --real-work` summarizes them.

Squadron finds a recipe by name in `project-documents/user/recipes/<name>.yaml`, then in the shipped recipes: `sonnet-high-behavior`, `claude-code-review` (needs a Claude login; no pipeline uses it by default), `haiku-line-pass`, `haiku-line-pass-verified` (needs `OPENROUTER_API_KEY`; no pipeline uses it by default), `ember-deepseek` (needs `OPENROUTER_API_KEY`; no pipeline uses it by default), `sonnet-ember` (needs a Claude login and `OPENROUTER_API_KEY`; no pipeline uses it by default), `haiku-xhigh-x2`, `haiku-solr-luna` (needs `OPENROUTER_API_KEY`) and `haiku-sol-luna` (needs Codex credits and `OPENROUTER_API_KEY`). `sonnet-high-behavior` runs one `sonnet-high` review and has a category filter but no comb. `claude-code-review` runs [Claude Code's own `/code-review`](#claude-codes-code-review-as-a-reviewer) in place of squadron's review. `haiku-xhigh-x2` runs `haiku-xhigh` twice and has plain `haiku` merge the duplicate findings. `haiku-solr-luna` and `haiku-sol-luna` run two reviewers and one `luna-r` comb. `haiku-line-pass` needs neither `OPENROUTER_API_KEY` nor Codex credits: it runs `haiku-xhigh` with tools and a no-tools `haiku` line pass with its own rules file, has plain `haiku` merge the findings both raised, and has no comb. `haiku-line-pass-verified` is `haiku-line-pass` with two [verifiers](#recipe-verifiers), `sol-r` then `opus-high`; select it with `--model haiku-line-pass-verified`, or `--param review-model=haiku-line-pass-verified` on a pipeline run. `ember-deepseek` runs two cheap OpenRouter reviewers, `muse-ember` and `deepseek4-flash`, and has plain `haiku` merge the findings both raised. `sonnet-ember` is `sonnet-high-behavior` with `muse-ember` as a second reviewer and plain `haiku` merging the findings both raised, for large or risky changes. On 123 public PRs with 289 known bugs, joining the two reviewers' separate results gives 266 and 262 bugs, against 252 and 249 for `sonnet-high` alone; the recipe itself has not been benchmarked, and `muse-ember` alone is less precise (41% of its comments match a known bug, against 49%). Select it with `--model sonnet-ember`, or `--param review-model=sonnet-ember` (`code-review-model` on `P56` and `P456`). A project file with a shipped name overrides it, with a WARNING naming both files. To add one, write a YAML file whose `name` matches its file name:

```yaml
name: my-recipe
reviewers: [haiku-xhigh, haiku] # each reviews the work in order
reviewer_options:               # optional, per reviewer alias
  haiku:
    tools: false                # a review with no tools (default true)
    rules: my-rules.md          # a file beside this recipe, added to the step's rules
                                # or command: code-review, without tools or rules (see below)
combs: [luna-r]                 # optional list; each comb filters what the previous kept
keep_categories: [correctness]  # optional; not with combs
verifiers: [sol-r, opus-high]   # optional list; not with combs
```

A recipe can also run one reviewer twice, or two reviewers, and merge what both found:

```yaml
name: my-x2
reviewers: [haiku-xhigh]
reviewer_options:
  haiku-xhigh: { repeat: 2 }    # 1 (default) or 2; not with combs
dedupe: haiku                   # optional
```

`repeat: 2` runs the reviewer twice, one run after the other; each run is its own row in the Recipe table ("review haiku-xhigh, 2 of 2") and each finding names its run ("Reviewer: haiku-xhigh, run 1"). With no `dedupe` the review lists both runs' findings. `dedupe` works on exactly two reviewer runs, either one reviewer at `repeat: 2` or two reviewers, and not with combs. It names a model that groups the two runs' CONCERN and FAIL findings that report the same defect, in one call with no tools; NOTE and PASS findings are not merged. Each group becomes one finding: the member with the highest severity (then the earlier run, then the earlier finding), followed by `Also raised in run <n>: "<title>" (<location>)` (`Also raised by <reviewer>: ...` with two reviewers) and the whole write-up of each other member, so a wrong merge hides nothing. Merged findings come first in the review, ahead of those raised once: on 50 public PRs, 85% of the findings both `haiku-line-pass` reviewers raised matched a known bug, against 25% of those raised once. Nothing is dropped. The verdict is the one the unmerged findings give. A dedupe that fails (a provider error or a reply it cannot use) passes every finding through unmerged and shows the failure in the Recipe table; the review is still complete. One failed run of a repeated reviewer leaves the review complete on the other, and both failing makes it incomplete; with two reviewers, either one failing makes it incomplete. The dedupe alias is checked before any call like a reviewer: unknown, or on a provider that does not honor an empty tool list, it is refused. `sq benchmark recall run`, `label` and the case-set report refuse a recipe with `repeat: 2` and score a two-reviewer recipe without its `dedupe`; `report --real-work` shows the reviews of both, with "Merged/review" and "Dedupe failed" columns.

`reviewer_options` gives one reviewer `tools: false` (the `--no-tools` review) and a `rules` file, a bare file name in the recipe's own directory whose content is added after the step's rules for that reviewer only. Editing the rules file or `tools` gives the recipe and that reviewer's stage a new identity. `keep_categories` is a category filter with no model call: only a CONCERN or FAIL finding whose category is listed (or that has no category) sets the verdict and is sent to the reviser. The others stay in the review file, in a "Not gating" table in the Recipe section, and are counted in `sq benchmark recall report --real-work`. When nothing else gates, the review's "Findings" section says `No gating findings; <n> not gating (listed above).`, and `<n>` also counts the findings in the "Outside the change" table (see [Round scope](#round-scope)). A recipe with both `keep_categories` and `combs` is refused when it loads ([#392](https://github.com/ecorkran/squadron/issues/392)). `sq benchmark recall run` calls a reviewer with its options, and the report scores a reviewer that has options only from outputs that ran with the same ones, never from an imported output.

`haiku-xhigh-x2` is the first review of each design and task file in `P4`, `P5`, `P45`, `P456` and `P56`, through their `first-review-model` param; the revise loops review with `review-model` (`haiku-xhigh`). To use one reviewer for every document review, set both. `sonnet-high-behavior` is the default code review of `P6`, `implement`, `implement-plan`, `P56`, `P456` and the `review` pipeline. `P56` and `P456` name it in `code-review-model`, because their `review-model` reviews the design and tasks documents and stays `haiku-xhigh`. `sq review code` with no `--model` runs it too when the review has a diff; with `--files` alone, `--no-tools` or `--profile` it runs `haiku-xhigh`. To give a pipeline the previous code reviewer, set `review-model: haiku-line-pass` (`code-review-model: haiku-line-pass` on `P56` and `P456`).

##### Claude Code's `/code-review` as a reviewer

`command: code-review` in `reviewer_options` makes that reviewer run Claude Code's built-in `/code-review` on the review's diff. Its findings then go through everything any reviewer's do: the merge, the round rules, the review file, the records and the revise loop. The shipped recipe is:

```yaml
name: claude-code-review
reviewers: [sonnet-high]        # the alias gives the model, and the effort unless one is asked for
reviewer_options:
  sonnet-high:
    command: code-review
```

It is a choice, not a default: squadron's own reviewer stays the default everywhere. On the same model the two tie on bugs found ([RESULTS, section 25](../project-documents/user/reference/review-recall-results/RESULTS.md#25-code-reviewers-scored-on-whole-findings-2026-12-24)). Name it where any recipe can be named:

- for one run: `sq run P6 <slice> -p review-model=claude-code-review`; the param is `code-review-model` in `P56` and `P456`, and `model` in `review`;
- in a pipeline file of your own: as the `model` of a code review step, or the default of its param;
- on the command line: `sq review code --model claude-code-review`, and [`sq review pr`](COMMANDS.md#review-pr).

Sonnet and Opus are the measured models. In a recipe of your own, `opus-high` can take the place of `sonnet-high`.

**What gates.** The command's `important` and `pre_existing` findings become CONCERN and its `nit` findings NOTE. A CONCERN outside the changed lines moves to "Outside the change", as for any reviewer. This reviewer alone never gives a FAIL verdict, so a loop that runs out of rounds with a real finding open ends at CONCERNS.

**Rules.** The command reads the project's CLAUDE.md files by itself. Squadron sends it no other project rules, so the review file has `projectRules: []`. It reports a broken rule as a `nit`, which does not gate. If your project needs its rules to gate, keep squadron's reviewer.

**What it is given.** The review's diff range without the files the `code` template excludes, except that YAML, TOML and JSON files are included, and without `project-documents/` unless every reviewable file is there. It runs with no limit on the number of findings. A later round gets that round's range, the earlier findings and any ruling.

**Tool limits.** It can read the checkout and run the shell commands Claude Code classes as read-only. Writes, network commands and reads outside the checkout are refused. A step's `allowed_tools` does not change this and logs a WARNING.

**Refused before any model call:**

- `command` with `tools: false` or `rules` on the same reviewer;
- an alias that is not on a Claude SDK profile or has `tool_use = false`;
- an alias that sets no effort, unless the review asks for one with `--effort` or the step with `effort:`. The level `none` is refused;
- a review that is not a code review, or has no diff;
- rules of your own for the review: `--rules`, `--rules-dir`, the `default_rules` config key or a step's `rules_content`;
- `sq benchmark recall run`, `label` and the case-set report.

A run that did not review the diff, for example without a Claude login, is a failed review and never a PASS. The review file says what ran, with the effort, the model that answered and the Claude Code version.

##### Recipe verifiers

`verifiers` names models that check, after the dedupe stage, the findings that would fail the review. They work on one reviewer run at a time. The first verifier is sent the run's gating CONCERN findings (those `keep_categories` left) that no dedupe group holds, and answers KEEP or DROP for each, with read tools and the question a comb is asked. Each later verifier is sent only what every earlier one answered DROP. FAIL findings, and findings both runs raised, are never sent.

A finding is **disputed** only when every verifier answers DROP. A disputed finding does not set the verdict, is not sent to the reviser and is not recorded by review ingest. It stays in the review file, in a table under "Not gating" in the Recipe section, with a "Disputed by" column that gives each verifier's reason. The Recipe table has one row per verify stage with its confirmed and disputed counts. A verify stage that fails (a provider error, a timeout or an answer with no decision line) disputes nothing: every finding it was sent keeps gating, and the review is still complete.

`sq benchmark recall run`, `label` and the case-set report refuse a recipe with `verifiers`. `sq benchmark recall report --real-work` flags a row whose reviews have verify stages as `disputed counted as kept`: that row's counts do not subtract the disputed findings.

A name that is both a model alias and a recipe is an error; rename the recipe. These are refused before any model call, naming the recipe: an unknown reviewer or comb alias, `pool: true`, a judge template, combs, `keep_categories` or a `tools: false` reviewer on a review with no diff (a slice, tasks or arch review takes a recipe with none of these), and an explicit `profile` (each stage's alias picks its own). So are `verifiers` on a review with no diff, a verifier with `tool_use = false`, and a verifier whose provider's key variable is unset; `verifiers` with `combs` is refused when the recipe loads. A stage that fails is shown in the review's table; an incomplete recipe never passes: with findings kept its verdict is FAIL, with none it is UNKNOWN and the review fails. The step's usage record carries the recipe's summed cost, so `pipeline.max_cost_usd` counts it. Each reviewer run (with its combs) runs at the same time as the others, and a dedupe stage runs after them; a stage still running after `review.recipe_stage_slow_s` seconds (default 1800) logs a WARNING but is not stopped. Every review call, a stage's included, is stopped after `review.call_timeout_s` seconds (default 3600) and fails with a timeout error, so a hung provider cannot hold the step forever.

---

### `gate`

**Purpose:** Decide one verdict from named prior results, then optionally gate on it. The gate is *where* a decision happens; a judge — a model rendering judgment — is *who* a policy may consult to make it. See [Composing a judge and a review at one gate](#composing-a-judge-and-a-review-at-one-gate) and [Requiring that findings were addressed](#requiring-that-findings-were-addressed).

**Fields:**

| Field | Type | Required | Description |
|---|---|---|---|
| `policy` | string | no | How the gate decides: `most-severe` (default) or `findings-addressed` |
| `judge_from` | string | policy-dependent | Name of a prior `review` step whose result is the judge leg |
| `review_from` | string | yes | Name of a prior `review` step whose result is the review leg |
| `judge` | mapping | no | Model layer for policies that have one — `model:` only |
| `checkpoint` | string | no | Same triggers as phase/`review` steps — fires on the *reduced* verdict |

Which reference fields apply depends on the policy, and the wrong one is an error rather than an ignored key:

| Policy | Requires | Forbids | `judge:` block |
|---|---|---|---|
| `most-severe` | `judge_from`, `review_from` | — | rejected — no model layer |
| `findings-addressed` | `review_from` | `judge_from` | accepted |

Named steps must appear **earlier** than the `gate` step. At the top level the loader validates this at load time; inside a loop body the loop step type does, since the loader does not descend into bodies. Either way a misspelled or forward reference fails fast rather than degrading to a runtime `UNKNOWN`.

**Example:**

```yaml
- gate:
    judge_from: judge-slice
    review_from: review-slice
    checkpoint: on-concerns
```

---

### `loop`

**Purpose:** Repeat a body of steps until a condition passes or a bound is reached. The primary use is the [judge-gated cycle](#judge-gated-cycles): fix, then re-review, until a judge's score clears a floor.

**Fields:**

| Field | Type | Required | Description |
|---|---|---|---|
| `when` | string | no | `true` (default) or `false`, usually a param (`"{merge}"`). `false` runs no rounds: the step completes and logs it at INFO. Any other value, including an unset `{param}`, fails the step |
| `max` | int | yes | The bound — maximum number of iterations. Always explicit; there is no unbounded form. May be a `{param}` placeholder; the resolved value must be a positive integer |
| `until` | string | no | Exit condition, evaluated after each iteration completes: `review.pass`, `review.concerns_or_better`, `action.success` |
| `accept_if` | string | no | A second, lower threshold (same values as `until`, except `action.success`), applied only when `max` is reached without `until` passing. If the final round's results meet it, the step completes and is marked *accepted*; otherwise `on_exhaust` applies. Requires `until` |
| `skip_if_met` | bool | no | Before round 1, check `until` against the most recent verdict already in scope (e.g. the review a preceding phase step ran). If it passes, the loop runs zero rounds. Requires `until`. Default `false` |
| `on_exhaust` | string | no | What happens if `max` is reached without `until` (or `accept_if`) passing: `fail` (mark the step FAILED, default), `checkpoint` (pause for a human), `skip` |
| `on_parent_conflict` | string | no | `checkpoint`: pause for the Project Manager when two reviews in a row say the document contradicts the same file. Unset means no check. Accepted only on a top-level `loop:` step. See [Pausing on a parent conflict](#pausing-on-a-parent-conflict) |
| `on_not_converging` | string | no | `checkpoint`: pause when the latest review is no better than the one before it. Unset means no check. Requires a review threshold in `until` (not `action.success`, which `accept_if` may not be either), `commit_each_iteration: true`, a top-level `loop:` step and no `gate` in the body. See [Pausing a loop that is not converging](#pausing-a-loop-that-is-not-converging) |
| `commit_each_iteration` | bool | no | Commit after each iteration's body completes, before `until:` is evaluated. Default `false`. Rejected at validation time if the body already commits — see [`commit_each_iteration` and per-round history](#commit_each_iteration-and-per-round-history) |
| `resolve` | mapping | no | Dispatch keys (e.g. `{ model: "{model}" }`) for one resolve step that runs when the loop completes and its final review still has findings: it applies them and appends a `## Resolution` section to the review file, then commits. Requires `commit_each_iteration: true`; `prompt` and `feedback` are set by the loop. See [Resolving review notes](#resolving-review-notes) |
| `steps` | list | yes | Body — an ordered list of step definitions, using any registered step type except `loop` and `each` |

`max`, `until` and `accept_if` may all come from pipeline params (`"{max-revisions}"`, `"{pass-threshold}"`); load-time validation skips placeholder values and checks them once they resolve.

**Post-test semantics:** `until` is evaluated only *after* an iteration's body finishes, against that iteration's own results. The one exception is `skip_if_met`, which checks the verdict already in scope before round 1 — so a phase step's own review can settle an artifact without a wasted revise round.

**Loops that wait on `action.success`.** The loop is done when every action of a round succeeded. A failed action does not stop the round, so the next round sees every failure at once. Two failures end the loop without another round: a failed `dispatch`, as in any loop, and a failed `branch` (a conflict, unchecked tasks), unless it is a merge refused for something the next round can supply, such as a review or passing checks. When the rounds run out, the step's error names the action that failed and why: `loop exhausted: checks: checks failed: …`. `--decision accept` accepts the last review and then runs the round the loop stopped at, because its actions are still to do.

**Example:**

```yaml
params:
  model: sonnet
  review-model: minimax31-flash

steps:
  - loop:
      max: 3
      until: review.pass
      on_exhaust: checkpoint
      steps:
        - dispatch:
            prompt: "Fix findings from the prior review."
            model: "{model}"
        - review:
            template: judge.slice-vs-arch
            model: "{review-model}"
```

Give each model role its own named `params` entry (as above) rather than leaving a step's `model:` unset — every built-in pipeline follows this convention so a caller can retarget any model by overriding one param, without editing step bodies. See [Judge-Gated Cycles](#judge-gated-cycles) for why the review step needs an explicit model even though its judge template declares its own default.

**Resume semantics — a checkpoint pausing inside the body resumes *into* the loop.** A `checkpoint:` on a step inside a `loop` body (e.g. `on-fail`/`on-concerns` on the `review` step above) pauses the run mid-iteration. `sq run --resume` (explicit or implicit) re-enters that same loop at the paused round rather than skipping past it to the next top-level step — the round is not silently abandoned.

- **Rounds are counted per loop, not per invocation.** A loop paused at round 2 of `max: 3` resumes at round 2 and runs at most rounds 2–3. Resume never restarts the count at round 1, and never grants rounds beyond `max`.
- **A resumed round has no memory of the round before it.** `prior_iteration_step_outputs` — the prior round's inner-step results, used by e.g. a `dispatch` step's findings feedback — is empty on the first round after a resume. Only the persisted round number survives a pause; the in-memory results of round *N-1* do not. A pipeline author relying on round-to-round feedback should treat a resumed round the same as round 1: no prior-round context.
- **Every pause is logged.** When a loop's body pauses on an inner checkpoint, this is logged at WARNING — naming the pipeline, the step, the paused round, and how many rounds were not run — so an abandoned loop is never silent. Re-entering a loop above round 1 on resume is logged at INFO.
- **A used-up usage limit pauses the run.** When the account's session, weekly or overage limit is hit (a rejected rate limit that resets more than 5 minutes out, or an error result after a rejection), the step pauses instead of failing, with no retries. In a batch the item is flagged `paused` and later items wait. After the reset, `sq run --resume <id>` reruns the step, or the loop at its round. `sq runs wait --json` reports `checkpoint.kind: usage_limit` with `resets_at`. A short throttle still backs off and retries as before. A Codex step (`openai-oauth` profile), a review included, pauses the same way when Codex reports a used-up usage or spend limit, such as a workspace out of credits; Codex gives no reset time, so `resets_at` is empty and you resume once credit is back. Other OpenAI-compatible profiles do not pause on a limit yet.
- **Frontmatter that does not parse is sent back once.** When a phase dispatch writes its document with broken YAML frontmatter (an unquoted ` #` in a value, say), a session step gets the parser's error and one chance to correct it. If it still does not parse, or the step ran one-shot, the run fails with that error (`artifact_invalid`).
- **An agent that stops short pauses the run.** When a phase dispatch writes no artifact but the agent said something, the step pauses instead of failing, whatever the text's punctuation: the agent is waiting on you. A dispatch that wrote no artifact and no text fails, as does one whose check could not run (a Context Forge error). An implement step has no artifact to miss; it is held to its task file instead. On the SDK path, an implementer that ends its turn with task items unchecked is sent back to them, and if two continuations in a row check nothing off, the step pauses the same way. An implementer on any other provider runs one-shot, with no session to send back, so unchecked items pause the step straight away. An implement step whose items are all checked is finished, even if its last line is a question. The end of the run prints the agent's final text (its last 400 characters) and both ways on: answer it with `sq run --resume <id> --instructions "<answer>"`, or resume without instructions to send the agent back as it was. `sq runs wait --json` reports `checkpoint.kind: agent_question` with that text in `checkpoint.question`.
- **A `FAILED` step resumes the same way a `PAUSED` one does** — no checkpoint required. Resume returns to a failed step rather than treating it as done.
- **The end of a run prints every way to continue it.** One line each, as `description: command`, for a paused or failed run and for a batch with open items. `sq runs wait --json` and `sq runs list --json` give the same ones as [`resume_options`](COMMANDS.md#runs-wait). If they cannot be determined, for example because the pipeline file no longer loads, an error says so and no command is printed.
- **Resuming an exhausted loop is one more round.** A loop that ran out of rounds with `on_exhaust: checkpoint` resumes at its final round and runs it once more (`skip_if_met` does not apply). If that round meets `until` or `accept_if`, the run continues past the loop; otherwise it pauses again. Resume never accepts or skips the loop on its own, so each resume of an exhausted loop is a paid retry. Callers that launch runs rely on this. A loop with `on_not_converging` may instead pause as [`not_converging`](#pausing-a-loop-that-is-not-converging), both when it runs out of rounds and after the retry.
- **A non-interactive resume can't answer a checkpoint prompt.** When stdin is not a TTY (or `SQUADRON_NO_INTERACTIVE` is set), an interactive `checkpoint:` takes *exit* and the run pauses again. Pass the decision on the command line instead (below).
- **Deciding on resume.** `sq run --resume <id> --decision accept` takes the paused loop's last review and continues past the loop with no round run. In a loop that waits on `action.success`, such as a [merge loop](#the-merge-loop), the review is accepted and the round it stopped at still runs. It stamps `pmAccepted: YYYYMMDD` on each review file that fell short and leaves its `verdict` as written, so Context Forge reads the review as accepted rather than failed; a loop that commits its rounds commits the stamp too. It applies only to the loop the run paused at: a later loop in the same run still has to pass, and a run paused at any other kind of step refuses it (exit 2). `--decision retry` is the plain resume. `--instructions "..."` prepends text to every dispatch the resumed run makes, except on a `parent_conflict` pause, where the text is the ruling for [that loop only](#pausing-on-a-parent-conflict). With `--item N` the same flags act on one batch item.

**`each` resumes past finished items; `fan_out` restarts.** A run that resumes into an `each` step reads that step's batch report: items it records as passed or accepted keep their records and do not run again, and flagged, not-run and unreached items run. `fan_out:` records no per-branch outcome, so a resume re-runs all its branches from the start.

#### Pausing on a parent conflict

A writer usually settles a design that contradicts the file it was written from by bringing the design back in line, and gets one revise round to do it. When the next review still names the same file, the conflict needs a ruling. The built-in `slice` review template asks the reviewer to tag such a finding with a line of its own, `conflicts-with: <path>`, naming that file relative to the project root. The tag is only for a departure from the parent that would change this slice's scope or another slice's contract to undo; any other difference is an ordinary finding the writer fixes by matching the parent. It is never for something the design leaves out. A recipe review keeps it, and a finding merged from duplicates takes it only from a FAIL one. The tag comes from the template: a `slice.yaml` of your own in `~/.config/squadron/templates/` replaces the built-in one and lacks the tag text, so its reviews tag nothing unless you add it.

The design loops of `P4`, `P45` and `P456` set `on_parent_conflict: checkpoint`. Such a loop reads its latest review before each revise round, and again when it reaches `max` (before `accept_if` and `on_exhaust`). A FAIL finding whose tag names a file that exists under the project root is first handed to the writer like any other finding: the round runs. If the review after that round tags the same file again, the run pauses as `parent_conflict` before the next round, or at `max`. The first round a process runs never pauses (round 1 of a fresh loop, or the round you resumed), since there is no earlier review to compare. A tag on a lower severity, or one naming no such file, is logged as a warning and the finding is treated like any other. The run prints a question listing the document, each conflicting finding and the review file; `sq runs wait --json` reports the same in `checkpoint.question` and `checkpoint.review_file`.

Answer it one of three ways:

| Command | What happens |
|---|---|
| `sq run --resume <id> --instructions "<ruling>"` | The round runs with your ruling |
| `sq run --resume <id>` | The round runs as usual, leaving the conflict to the writer |
| `sq run --resume <id> --decision accept` | The loop completes as accepted, with no round run |

The review that paused does not pause the resumed round again, but a later review can. If a resumed run is killed during that round, resume it the same way, giving the instructions again; `unfinished_pause` in the JSON still holds the question. A plain `sq run` that matches a run paused this way does not offer to resume it: it prints the question and the three commands, and starts a new run only if you say yes.

The ruling reaches that loop's revise dispatch and reviews, and nothing after the loop. The reviews treat what it decides as not a finding. The revise prompt asks the writer to record it in the document as a decision naming the file and date. That entry is the only lasting record: squadron stores no rulings, so a review in a later run is not told and may raise the conflict again.

`sq review slice <n> --max <rounds>` never pauses on a conflict.

#### Pausing a loop that is not converging

Some documents do not improve with more revise rounds: each round fixes what the last review found and the next review finds as much again. The design loops of `P4`, `P45` and `P456` set `on_not_converging: checkpoint` to stop there.

**The rule.** The loop compares its two latest reviews of the same document. It is not converging when both fall short of the accept condition (`accept_if`, else `until`), the later one has at least as many FAIL findings, and at least as many FAIL plus CONCERN findings. A round that lowers either number is converging. NOTE and PASS findings are ignored, and findings are not matched by id or text. Reviews that fall short with no FAIL or CONCERN finding, or that have no verdict, cannot be compared: a warning is logged and the loop goes on.

**Where it runs.** Before each revise round, except the first round a process runs (round 1 of a fresh loop, or the round you resumed), and again when the loop reaches `max`. The [parent-conflict check](#pausing-on-a-parent-conflict) goes first in both places. At `max`, a final review that meets `accept_if` is accepted as usual; otherwise a loop that is not converging pauses as `not_converging` in place of its `on_exhaust` behavior.

The run prints both reviews' finding counts, the document's path and size, and the latest review file; `sq runs wait --json` reports the same in [`checkpoint.convergence`](COMMANDS.md#runs-wait).

| Command | What happens |
|---|---|
| `sq run --resume <id>` | One more round runs: the one the pause stopped before, or the last one again. The check runs again after it |
| `sq run --resume <id> --decision accept` | The loop completes as accepted, with no round run |

**Splitting the slice.** Set `pipeline.document_max_lines` to have a pause on a document over that many body lines recommend a split instead of printing the resume commands. Splitting is manual: replace the slice's entry in its slice plan with one entry per part, each with its own index, and run `sq run P4 <index>` for each. Do not resume the paused run, which would revise or accept the unsplit document.

`sq review slice <n> --max <rounds>` never pauses this way.

---

### `devlog`

**Purpose:** Write a DEVLOG entry capturing pipeline state, then commit it. The commit stages only `DEVLOG.md`, as `docs: add DEVLOG entry for slice N`.

**Fields:**

| Field | Type | Description |
|---|---|---|
| `mode` | string | `auto` — generate entry automatically |

Prefer scalar shorthand:

```yaml
- devlog: auto
```

---

### `commit`

**Purpose:** Commit only the files a run was meant to write, for a run in a checkout that is not the pipeline's to dirty (such as Amoeba writing a slice entry into a provider project).

**Fields:**

| Field | Type | Description |
|---|---|---|
| `paths` | list of strings | Repo-relative globs. Run params work inside them (`{requests-index}`). `*` also matches `/` |
| `message` | string | Commit message, used as written |

```yaml
- commit:
    paths: ["project-documents/user/architecture/{requests-index}-slices.*.md"]
    message: "docs: add slice entry"
```

It stages and commits every changed or untracked file matching `paths`. The step fails, staging nothing, when:

- any changed or untracked file matches no glob (the error lists them);
- HEAD is not the commit this `sq run` invocation started on (an agent committed or switched branches);
- the branch is not the integration target (`git.integration_branch`, or `main`).

With no changes it succeeds without a commit. `--prompt-only` refuses this step.

**Second form.** `commit: { commit_subject: fix-revision, message: "..." }` commits every changed or untracked path except files under `project-documents/user/reviews/`. It takes no `paths` (giving both is an error), needs no Context Forge and does not check HEAD or the branch; with nothing to commit it succeeds without a commit. It is what the [`fix-reviewed`](#fix) loop uses between revisions.

---

### `branch`

**Purpose:** Move the checkout onto a slice's branch, bring that branch up to date, or merge it back. Code pipelines enter the branch before `implement` and end with a [merge loop](#the-merge-loop).

```yaml
- branch: { op: enter }                       # slice defaults to "{slice}"
- branch: { op: enter, plan: "{plan}", slice: "{slice.index}" }
- branch: { op: update }                      # commit the round's work, merge the target in
- branch: { op: merge, accept: "{accept-threshold}" }
```

| Field | Type | Required | Description |
|---|---|---|---|
| `op` | string | yes | `enter`, `update` or `merge` |
| `accept` | string | on `merge` | `merge` only, and required there. The lowest code review verdict the merge takes: `review.pass` or `review.concerns_or_better`, usually a param (`"{accept-threshold}"`) |
| `slice` | string | no | Slice index (default `{slice}`; use `{slice.index}` inside an `each`) |
| `when` | string | no | `true` or `false`, usually a param (`"{merge}"`). `false` skips the op: the step succeeds without touching git and logs it at INFO. Any other value, including an unset `{param}`, fails the step |
| `plan` | string | no | `enter` only. Architecture index; cf is switched to it (`set_arch`) before entering, as phase steps do, so the slice resolves even when cf's active plan is another one. A failed `set_arch` fails the item |

Any other key is rejected.

**`enter`** puts the checkout on `{index}-slice.{name}`, creating it from the integration target (`git.integration_branch`, else `main`) or checking out the existing branch. It stops the run, naming the problem, when:

- the checkout is on a branch that is neither the target nor a slice branch;
- the working tree is not clean (it lists the paths; commit or remove them, then rerun phase 6 — the design and tasks commits from the run are kept);
- cf cannot be read, the checkout is an unregistered `cf worktree`, or the branch is checked out in another worktree.

If an earlier item ended on its own unmerged slice branch, `enter` commits that branch's leftovers (`chore: preserve uncommitted work on flagged slice N`), returns to the target with a WARNING, and carries on. A slice with no design file fails only that item.

**Catch-up.** When the slice branch already exists and the target has moved on, `enter` brings the branch up to date before any work runs (#183): a branch with no commits of its own fast-forwards; otherwise the target is merged in (`merge: main into slice N`). It never rebases, resets or forces. A conflicting catch-up is aborted, the checkout stays on the clean slice branch, and the item is flagged `branch_conflict` with the conflicted paths — resolve it on the branch and retry. The code review still diffs the branch against its merge base, so the catch-up merge isn't reviewed as slice work.

**`update`** gets the slice branch ready to be checked, reviewed and merged. It commits the code a round left uncommitted (`fix: update slice N before its merge`) and the slice's code review file (`review: re-review slice N code (VERDICT)`), then merges the target in when the target has moved on. Any other uncommitted file, a planning document included, stops the run and is named. A conflict is aborted and fails the step, with the checkout on the clean slice branch. It finishes what a killed merge of this slice left behind; a merge in progress that is not this slice's, or in which you have started to resolve a conflict, is refused and kept. Commit it or abort it, then resume.

**`merge`** merges the slice branch into the target with a merge commit (`merge: slice N — name`). The branch's own commits are kept; `git log --first-parent` shows one line per slice. A merge that fails (a conflict, or git refusing) is aborted so the target is never left mid-merge; the item is flagged and the branch stays unmerged for you. Branches are never deleted or pushed.

**What a merge needs.** `merge` refuses, names every reason and leaves the branch checked out unless all of these hold:

- every box in the slice's task files is checked. Unchecked tasks pause the run;
- the slice's code review file read the code being merged. The two are compared by content, so commits that change only `project-documents/` or `DEVLOG.md` do not count, and files that came from the target are not the slice's to review;
- that review's verdict is `accept` or better, or its file carries `pmAccepted`;
- the project's own commands ([`checks.commands`](#checks)) passed on that code. A project that configures none merges with a WARNING;
- the target has no commits the branch lacks, so the checks ran on what the target will hold.

The merge commit says what it was based on:

```
Reviewed: PASS, tree 4f2a9c1
Checks: 4 passed, tree 4f2a9c1
```

A branch that is already merged, for example because an agent merged it itself, is held to the same facts, as the code was just before that merge. The `Checks:` line of its merge commit is proof of the checks, so running them later on other code takes nothing away. With them the step succeeds and does nothing; without them it fails and says the slice was merged without proof that it was reviewed and checked. Nothing is reverted.

#### The merge loop

A merge that lacks a review or a check run should get it, not stop. The built-in code pipelines do that in a loop. To merge in a pipeline of your own, copy it, with `merge`, `merge-attempts`, `accept-threshold`, `model` and `review-model` in your `params:`:

```yaml
params:
  merge: "true"
  merge-attempts: "3"
  accept-threshold: review.concerns_or_better

steps:
  # ... branch enter, implement, revise loop, devlog ...
  - loop:
      name: merge
      when: "{merge}"
      max: "{merge-attempts}"
      until: action.success
      on_exhaust: checkpoint
      steps:
        - dispatch: { name: fix, model: "{model}", feedback: merge }
        - branch: { op: update }
        - checks:
        - review: { template: code, model: "{review-model}", slice: "{slice}", round_scope: unreviewed }
        - branch: { op: merge, accept: "{accept-threshold}" }
```

Inside an `each`, add `slice: "{slice.index}"` to both `branch` steps, use it on the review, and set `on_exhaust: fail`.

The first round usually calls no model: there is nothing to fix yet, and the review is skipped when the last one read this code. A round that fails its checks or its review hands the failure to the next round's `fix` dispatch. `merge-attempts` (default `3`) is one attempt and at most two fix rounds. When they run out, the single-slice pipelines pause and `implement-plan` flags the item; the target is unchanged either way.

**This is a deliberate break for custom pipelines that merge:** a `branch: { op: merge }` without `accept` no longer loads. Add `accept`, and put a `checks` step and a code review before the merge, or the merge is refused.

**Validation:** an `implement` step must come after a `branch: {op: enter}` step — earlier in its own step list, or earlier in an enclosing list than the `loop:` or `each:` that contains it. Otherwise loading fails with `implement step … needs a preceding branch: {op: enter}`. **This is a deliberate break for custom pipelines with an `implement` step:** add the enter before it, and a [merge loop](#the-merge-loop) after its review. There is no compatibility flag; without the enter, `implement` would run on whatever is checked out and its commit would refuse to stage.

Built-in code pipelines (`P6`, `implement`, `P456`, `P56`) run `branch enter → implement (existing: keep) → revise-code loop → devlog → merge loop`, the same steps as each item of [`implement-plan`](#implement-plan). The revise loop revises against the code review until `pass-threshold`; if its rounds run out it accepts at `accept-threshold`, and otherwise pauses at a checkpoint before the merge loop. A test keeps these four in step with `implement-plan`.

**Leaving the merge to a person.** All five take a `merge` param, `true` by default. `sq run P6 152 -p merge=false` runs everything up to the merge and leaves the slice branch unmerged and checked out for you to review and merge. In `implement-plan`, an unmerged slice isn't on the target when a later slice that depends on it starts.

---

### `checks`

**Purpose:** Run the project's own commands (format, lint, types, tests) on the slice branch, so a merge can rely on them. It takes no keys:

```yaml
- checks:
```

The commands are a setting of the project. Write them in its `.squadron.toml` and commit the file, so every clone and worktree has them:

```toml
"checks.commands" = [
  "npm run lint",
  "npm test",
]
"checks.timeout_s" = 1800
```

| Config key | Default | Meaning |
|---|---|---|
| `checks.commands` | none | The commands, run in this order in the run's directory. Each is split like a shell line and run without a shell, so `&&`, pipes and globs do not work; put those in a script. Edit the list in the file: `sq config set` cannot write it |
| `checks.timeout_s` | `1800` | Seconds each command may take. A command that runs out of time counts as failed |

A `checks.commands` that is not a list of non-empty strings, that sits in the user config, or that is in a `.squadron.toml` git ignores is an error naming the file.

All commands run even after one fails, so one fix round sees every failure. The step fails when:

- a command exits with anything but 0, times out or cannot start;
- a command changed or created a code file. No command has seen the new code, so the checks run again in the next round. Files git ignores, such as caches, do not count.

#### Setting up the checks

Do this once in each project whose slices a pipeline merges. An agent can do all of it.

1. **Find the commands.** Use what the project's CI, its contributor docs or its `package.json`, `Makefile` or `pyproject.toml` already run for format, lint, types and tests. Take the forms that only check: `ruff format --check`, not `ruff format`. A command that rewrites a tracked file fails the checks.
2. **Leave out what cannot pass on any machine that runs pipelines**, such as tests that need a live service or a secret. **Check what `.env` holds:** `sq` loads the `.env` of the directory it starts in and the commands inherit it, a production database URL included. If any test would use such a variable, do not list that test, or list a script that clears the variable first.
3. **Write them** as `"checks.commands"` in `.squadron.toml` at the project's root, with the key in quotes. The commands run in the order given and all of them run, so the order only decides what is reported first.
4. **Make sure git tracks the file.** Some projects ignore `.squadron.toml`: remove that line from `.gitignore`. A personal setting belongs in the user config (`sq config set KEY VALUE` without `--project`), because everyone gets this file.
5. **Try them** with `sq _checks` in the project. It prints how many passed, or each failure with its output. `sq doctor -v` has a `project checks` row.
6. **Commit** `.squadron.toml`.

The checks are for the merge of a slice. They do not replace CI, and `fix` pipelines and pull requests do not use them. If the project already has a slow test suite, list it anyway and raise `checks.timeout_s`: a passing result is reused while the code is the same, so a normal slice runs it once.

**The record.** The result is kept in `squadron-checks.json` in the checkout's git directory. It is never committed, and each worktree has its own. It names the code it ran on, so while the code and the commands are unchanged a passing record is used again and nothing runs. A failed one never is.

With no commands configured the step passes with a WARNING, and the merge commit says `Checks: none configured`.

---

### `fix`

**Purpose:** Fix an issue the way the project's fix rule says: a test that fails for the reported reason, the change that makes it pass, the project's gates, and one `fix:` commit. No branch or task file. A review only with the optional `review` key (below).

```yaml
- fix:
    issue: "{issue}"
    model: "{model}"
    issue-file: "{issue-file}"
    commit-to: "{commit-to}"
    outside-text: "{outside-text}"
```

| Field | Type | Required | Description |
|---|---|---|---|
| `issue` | string or int | yes | Issue number, `301` or `#301` |
| `commit-to` | string | yes | `target`: the integration target (`git.integration_branch`, else `main`), which must be checked out. `current`: the branch checked out when the step starts; Context Forge is not read |
| `issue-file` | string | no | Frozen issue text, read verbatim as UTF-8; relative to `--io-dir` when one is given, else the working directory; `..` paths are refused. Empty (the default) fetches the issue instead |
| `outside-text` | string | no | Issue text by people outside the project, meaning anyone who is not an owner, member or collaborator of the repository or the signed-in user. `refuse` (the default): an outsider's issue stops the fix, and an outsider's comment is left out of the prompt and its author named in the log and in `left_out_commenters`. `use`: the agent gets everything. An `issue-file` is not checked |
| `model` | string | no | Model alias for the dispatch |
| `effort` | string | no | Reasoning effort of the dispatch. See [Effort of a step](#effort-of-a-step) |
| `review` | string or dict | no | A review of the fix commit: a template name, or `{ template, model, effort }` as `implement`'s `review` is. Adds a fourth action, `review`, after the commit. The review has no slice (so it needs no Context Forge) and, with no `diff`, `files` or `input` of its own, reads every commit since the run's first head (`<first head>...HEAD`). `--producer-only` removes the key |

Any other key is rejected under `--strict`. `sq run fix 301 -p issue-file=PATH` binds `301` to `issue`; the built-in `fix` pipeline defaults `commit-to` to `target`.

The step expands to three actions:

1. **`fix-context`** checks the fix may start, reads the issue and assembles the prompt (`src/squadron/data/prompts/fix.md`, with the issue text between explicit markers). It records `issue_number`, `issue_source` (`file` or `github`), `issue_text_sha256`, `start_head`, `start_branch` and `commit_to` in the run state. With an empty `issue-file` it fetches the issue through the code host: the repository comes from the checkout's remotes (as for a bare `#n` pull-request target), and the text is the title, body and comments as they stand, with no cutoff, less what `outside-text` leaves out. A host error (not found, a pull request, authentication, unreachable, timeout, no or ambiguous remote) fails the step here, before any dispatch, with the host's message; there is no retry and no fallback to a file.
2. **`dispatch`** runs the agent, which writes a failing test, runs it and sees it fail, makes the change, runs the project's format, lint, typecheck and touched-area test commands, and ends its reply with a JSON report. It is told not to commit, not to push the fix branch or the target, and not to switch branches or fetch the issue.
3. **`commit`** (subject `fix`) checks the report and makes one commit: `fix: {summary}`, a blank line, `Fixes #{issue}`. It stages every changed and untracked path (ignored files excluded). A summary over 72 characters is kept as written and logged at WARNING. The committed paths are logged and recorded as `committed_paths`.

**The report.** The first JSON object found in the agent's reply (the prompt tells the agent to end with it, and to put no other JSON object before it), with these fields (others are ignored):

| Field | Meaning |
|---|---|
| `summary` | One line, imperative, without a `fix:` prefix |
| `failing_tests` | Test ids added or changed to reproduce the issue; not empty |
| `failed_before_change` | `true`: the tests were run and failed before the change |
| `gates` | One `{command, exit_code}` per gate command run after the change; not empty, every `exit_code` 0 |
| `blocked` | Present only when the fix needs one of the [five `BLOCKED` reasons](#blocked-tasks); holds the reason. The other fields are then not required |

Gates are run and reported by the agent; squadron checks the report's shape and does not re-run them.

**Refusals.** Each one stops the run with a message naming the cause, and nothing is committed:

| Where | Refusal |
|---|---|
| `fix-context`, before any dispatch | invalid issue ref or `commit-to`; a dirty working tree (the paths are listed, because the commit stages everything); a detached HEAD; under `target`, a branch that is not the target, or cf cannot be read; a missing, empty or unreadable `issue-file`, or a host error fetching the issue; an issue written by someone outside the project, without `outside-text: use`; HEAD unreadable |
| `commit` | a report defect, named by field (kind `fix_report`); a valid report with no changes in the tree (kind `fix_report`); a `blocked` report (`fix blocked: …` and the reason, kind `fix_report`); a branch different from where the step started, or not the target under `target`; HEAD not the start HEAD, because the agent committed |

A refused fix leaves the agent's changes in the tree for inspection. `blocked` does not pause the run and has no resume path: `--resume` would re-run `fix-context`, which refuses the dirty tree. Resolve the block, commit or discard the changes, and run `fix` again. Under `/sq:run`, a session whose own report has a defect it can correct truthfully (a field it left out) corrects the report and runs the commit once more; any other refusal stops it. A git state that cannot be read (for example cf failing under `commit-to: target`) ends the run with an error rather than failing one action.

**`fix-reviewed`.** The built-in `fix-reviewed` pipeline is the `fix` step with `review: { template: code, model: "{review-model}" }`, followed by a `revise-code` loop that revises the fix until the review passes or revisions run out. It is what the public-case benchmark's loop-on arm runs; `--producer-only` strips the review and skips the loop, so both arms share one prompt.

| Param | Default | Meaning |
|---|---|---|
| `issue` | required | As for `fix` |
| `model` | `sonnet` | The writer's alias |
| `issue-file` | empty | As for `fix` |
| `commit-to` | `target` | As for `fix` |
| `outside-text` | `refuse` | As for `fix` |
| `review-model` | `sonnet-high-behavior` | The reviewer's alias |
| `max-revisions` | `2` | The loop's bound |
| `pass-threshold` | `review.pass` | The loop's exit condition |
| `accept-threshold` | `review.concerns_or_better` | Exhausting at this verdict or better is accepted; otherwise the run pauses (`on_exhaust: checkpoint`) |

The loop body is `dispatch` (a revise round fed by the review's findings), a `commit` step, then a `review`. The commit step uses the second form of `commit`, `commit: { commit_subject: fix-revision, message: "fix: revise after review" }`: it commits every changed or untracked path except files under `project-documents/user/reviews/`, needs no `paths`, no Context Forge and no guard (a fix's HEAD has always moved), and makes no commit, and does not fail, when a round changed nothing. `sq _commit --subject fix-revision --message M` makes the same commit. Review files are left uncommitted, so they never enter a commit or the next review's diff. `commit_each_iteration` is not used: it takes its scope from a slice or plan, and it commits after the review, which would leave each revision out of the next review.

With `commit-to: current` and `issue-file` set, the pipeline makes no Context Forge call and no `gh` call, so it runs in any git repository. The pipeline never pushes, never posts to the issue and never closes it; `Fixes #n` closes it when the commit reaches the host's default branch. `--max-cost` and `pipeline.max_cost_usd` apply as for any dispatch (`failure_kind: cost_cap`).

---

### Commits

Phase steps, `devlog`, and loops with `commit_each_iteration` commit through one plan: only the files that step produced are staged, and the message says what they are.

**What is staged.** For a design, tasks or architecture step: the artifact, its review file, the slice plan file and `DEVLOG.md` — but only those that git shows as changed. Anything else dirty in the tree is left alone and named in a WARNING (`commit: step … left N dirty path(s) out of the commit`). The `devlog` step stages only `DEVLOG.md`. An `implement` commit stages everything, and refuses to unless the checkout is on that slice's `{index}-slice.*` branch.

**Where it commits.** Design, tasks, architecture and loop-round commits must be on the integration target; a `devlog` commit may also be on its own slice branch. Anywhere else the run stops: `planning commit for slice N on {branch}; expected {target}`.

**Messages.**

| Staged | Message |
|---|---|
| new design or tasks file (+ review) | `docs: add slice 105 design (review: CONCERNS)` |
| changed file, loop round n | `docs: revise slice 105 design, round 2 (review: PASS)` |
| review only, step's own commit | `review: add slice 105 tasks review (CONCERNS)` |
| review only, loop round n | `review: re-review slice 105 tasks, round 2 (CONCERNS)` |
| `implement` | `feat: implement slice 105 (review: PASS)` |
| architecture | `docs: revise initiative 180 architecture (review: PASS)` |
| `devlog` | `docs: add DEVLOG entry for slice 105` |
| `fix` | `fix: keep the last row when parsing`, then `Fixes #301` (stages every changed path; see [`fix`](#fix)) |

The verdict is read from the review file's frontmatter. The review clause is left out when no review file is committed. Nothing staged means no commit and a WARNING.

---

### `each`

**Purpose:** Iterate inner steps over a collection, running them once per item.

**Fields:**

| Field | Type | Required | Description |
|---|---|---|---|
| `source` | string | yes | Collection source expression |
| `as` | string | yes | Loop variable name |
| `steps` | list | yes | Inner step definitions using `{variable.field}` placeholders. Any step type except `each`; a `loop:` step runs its rounds per item |
| `on_item_failure` | string | no | `stop` (default) — a failed item fails the `each` step, as before. `continue` — a failed item is recorded as FLAGGED with its error and the next item runs; the `each` step completes |

**Source options:** each `plan` argument is an architecture index (`"900"`), passed to cf as `archIndex` so the source reads that plan without changing cf state. Anything other than digits fails the step: `plan must be an architecture index, got …`.

| Expression | Returns |
|---|---|
| `cf.unfinished_slices("{plan}")` | Slices in the plan that are not `complete`, `deferred` or `deprecated` |
| `cf.undesigned_slices("{plan}")` | Slices that are not `complete` or `deferred` and have no design file |
| `cf.slices_needing_tasks("{plan}", "<threshold>")` | Slices that are not `complete` or `deferred`, have a design file, and either have no task file or have one whose tasks review (`{index}-review.tasks.{name}.md`) is missing, has no readable verdict, or falls below the threshold. `<threshold>` is `review.pass` or `review.concerns_or_better`. A slice whose design review (`{index}-review.slice.{name}.md`) is missing, has no readable verdict, or falls below the threshold is returned *pre-flagged* |
| `cf.slices_ready_to_implement("{plan}", "<threshold>")` | Every open slice with a design file, **in dependency order** (a stable sort; ties keep plan order; a cycle fails the run before any item, naming it). Slices that aren't ready are returned pre-flagged `not_ready`, first hit wins: design review missing or below the threshold, `no task file`, tasks review missing or below the threshold, `all tasks checked but slice not marked complete`. A dependency on an open, undesigned slice in the plan pre-flags `dependency N not designed`; a dependency outside the plan is not checked (WARNING) |

Item fields are accessed as dotted references: `{slice.index}`, `{slice.name}`, `{slice.status}`, `{slice.design_file}`.

**Per-item behavior:**

- **Isolation.** Each item runs in its own scope: it sees the outputs of steps before the `each` plus its own inner steps, and nothing from other items. Item 2's revise dispatch never reads item 1's review.
- **Pre-flagged items.** An item carrying `flag_reason` (e.g. `no design review found`) is recorded as FLAGGED with that reason and its body never runs, under either policy.
- **Dependency flags.** Slice items carry `dependencies`, read from the `dependencies:` list in the slice's design frontmatter (each element's leading number, so `195` and `"195-slice.foo"` both mean slice 195; an element with no number is dropped with a WARNING). An item whose dependency was flagged earlier in the same run is flagged too (`dependency 195 flagged`) and its body never runs, under either policy — so one failure doesn't build a broken slice on top of it. This is transitive in run order. A dependency outside the run, already complete, or later in the run flags nothing, and the order is never changed.
- **Pauses.** A checkpoint pause inside an item stops the run under either policy, so `sq run --resume` can pick it up. Batch pipelines use `checkpoint: never`.
- Every flagged item is logged at WARNING with its reason.

**Batch report.** Every `each` step writes `{run_id}.{step_name}.report.md` and `{run_id}.{step_name}.report.json` next to the run state file (`~/.config/squadron/runs/` by default). Both are rewritten after every item and on every exit, each through a temp file and a rename, so a reader never sees a partial file and a batch killed outright still leaves a report of every item it finished. The Markdown frontmatter carries `docType: batch-report`, `pipeline`, `runId`, `plan` (when the source had one) and the `passed` / `accepted` / `flagged` / `not_run` counts; the body lists flagged items first, each with its flag kind, failed step, reason, last verdict, branch and review file. An item is **FLAGGED** if it was pre-flagged, failed, or paused; **ACCEPTED** if a loop in it exhausted but met `accept_if`; otherwise **PASSED**. When a git environment fault halts the batch, the item in flight is flagged `step_failed` and every item not reached is **NOT_RUN**, both with the fault as the reason. `sq run` prints the counts, the flagged items and both report paths at the end of the run. See [Batch reports and the flag handoff](#batch-reports-and-the-flag-handoff) for the JSON.

**Example:**

```yaml
- each:
    name: slices
    source: cf.undesigned_slices("{plan}")
    as: slice
    on_item_failure: continue
    steps:
      - design:
          phase: 4
          plan: "{plan}"
          slice: "{slice.index}"
          model: "{model}"
```

---

## Judge-Gated Cycles

**The convention:** a bounded `loop` whose body is `[dispatch, review]` — fix, then re-review — gated by a `judge.*` template's score-derived verdict, with `until: review.pass` and `on_exhaust: checkpoint`. When the exit condition needs more than a fresh verdict, the body becomes `[dispatch, review, gate]` — see [Requiring that findings were addressed](#requiring-that-findings-were-addressed).

| Element | Role |
|---|---|
| Loop body step 1 (`dispatch`) | The fix leg. Prompt does double duty: address prior judge findings if any exist, otherwise perform an initial improvement pass |
| Loop body step 2 (`review`) | The judge leg — a `judge.*` template (e.g. `judge.slice-vs-arch`) that scores the artifact and derives a PASS/CONCERNS/FAIL verdict from the score |
| `until: review.pass` | Exit condition — the loop stops as soon as an iteration's judge review passes |
| `max` | Always explicit — there is no unbounded pattern anywhere in this convention |
| `on_exhaust: checkpoint` | If `max` is reached without a passing review, the run PAUSES for a human — the outcome is *undecided*, not wrong, so escalation (not failure) is the default |

The built-in `judge-cycle` pipeline (see [Built-in Pipelines](#built-in-pipelines)) is the reference implementation of this convention. It declares `model` and `review-model` as named `params` (fix-leg model and judge-leg model respectively) rather than leaving either step's `model:` unset — see the [`loop`](#loop) example. A judge template does carry its own `model:` default as a last-resort fallback, but don't rely on it: an explicit param keeps the model visible and overridable in one place, consistent with every other built-in pipeline.

### Two gating modes

- **Auto-advance (default):** use the judge template's default thresholds (e.g. `judge.slice-vs-arch`'s `pass_floor: 82`). A high-confidence score clears the floor and the loop exits automatically — no human involvement needed for the common case.
- **Advisory-only / always-escalate:** when the judge's ground truth is weak (e.g. an early-stage template, or a domain the judge is known to score unreliably), force every iteration to escalate by setting a step-level override that no score can clear:

  ```yaml
  - review:
      template: judge.slice-vs-arch
      judge:
        pass_floor: 101
  ```

  **This is the entire mechanism** — there is no separate `advisory:` flag or field. `resolve_thresholds` does not clamp threshold values, so a `pass_floor` above 100 is a *sanctioned* value: no score (0–100) can ever clear it, so the loop always exhausts to `checkpoint` and a human always makes the final call. If thresholds are ever clamped to a strict 0–100 range in a future slice, that change must preserve some "never passes" sentinel or this convention breaks.

### Escalation observability

When a loop exhausts, the step's result carries the last iteration's judge review — its score and findings are present in `action_results`, reachable by whoever picks up the checkpoint. Exhaustion is never silent.

### First-iteration shape: fix-first

The recommended body is **fix-first** — `[dispatch, review]`, no pre-loop judge. The executor's loop is post-test (see [`loop`](#loop)): `until` is evaluated only after an iteration's body completes. A judge placed *before* the loop is purely informational — it cannot short-circuit iteration 1, because the loop hasn't started evaluating its exit condition yet. Don't design a judge-gated cycle expecting a pre-loop check to skip the first pass.

### `commit_each_iteration` and per-round history

`commit` is an action emitted by phase steps, not a registered step type — it cannot appear as a bare step inside a loop body. A judge-gated cycle's body is `[dispatch, review]`, or `[dispatch, review, gate]` when the decision is a gate's (see [Requiring that findings were addressed](#requiring-that-findings-were-addressed)).

- **Phase-shaped body** (`design`, `tasks`, `implement`): the phase step already commits once per iteration automatically, as the last action in its expansion. Do not also set `commit_each_iteration: true` on such a loop — validation rejects it, naming the offending step, because it would attempt to commit twice per round.
- **Non-phase body** (e.g. `[dispatch, review]`, the judge-gated-cycle convention): commits nothing by default. Set `commit_each_iteration: true` to have squadron commit once after each iteration's body completes, before the `until:` check — this gives a dispatch-bodied loop the same per-round git history a phase-bodied loop already has.

Each loop-appended commit follows the [Commits](#commits) rules, so consecutive rounds read differently in `git log` (`docs: revise slice 105 design, round 2 (review: PASS)`). What a round commits is decided by the last `review` in the loop body: its template picks the subject (`slice` → design, `tasks` → tasks, `code` → implement, `arch` → architecture) and its `slice` or `plan` picks the target. A loop with `commit_each_iteration` and no `review` in its body fails that round's commit with `commit scope unknown: no review in round N`. A round that changes nothing still no-ops at the git level (nothing to commit), with a WARNING naming the step. `--dry-run` shows `commit_each_iteration` on the loop's summary line when set.

Staging is scoped: only the files the round produced are committed. Unrelated changes in the working tree stay where they are.

### Resolving review notes

A loop with `resolve` set handles the notes its last review leaves (a PASS with findings, or a CONCERNS accepted by `accept_if`) itself. When the loop completes, one dispatch applies each finding or records why not in a `## Resolution` section of the review file, and its changes are committed like a round. That commit is collapsed with the rest, so the document still lands as one commit. It also runs when `skip_if_met` settled the loop on the phase step's review. A final review with no findings runs nothing. A loop accepted with `--decision accept` leaves the notes alone. A resolve dispatch or commit that fails fails the loop, which then does not collapse.

### `revision_number:` — per-round artifact provenance

Squadron stamps a plain integer `revision_number:` into the frontmatter of the artifact a loop-iteration dispatch produces (the design or tasks file), and onto the review file it authors itself, immediately after confirming the dispatch actually wrote that artifact this run.

| Question | Answer |
|---|---|
| What does it count? | The number of times **squadron** has stamped this file. Nothing else. |
| Who writes it? | Squadron's loop-iteration stamping path, only — never a hand-edit, never the dispatched agent. |
| Is it semver? | No. Not major/minor/patch, no ordering relationship to any release, no compatibility meaning. |
| Is it the loop's iteration index? | No. It counts revisions of the document, not position in a loop — three rounds in one run then two in a later run gives `5`, not `2`. |
| What does absent mean? | "Never stamped by squadron." Explicitly **not** round 1 — readers must treat absent as *no information*, not a default. |
| Which docTypes? | `slice-design` and `tasks` (the artifacts a phase-step dispatch produces), plus `review` (which squadron authors itself). Undefined elsewhere. |
| Can it decrease or reset? | No. Monotonic per file. A file that has lost its `revision_number:` has been hand-edited, not reset. |
| What is it for? | Naming a round so a reader can say which revision they are looking at. It is an identifier for display and diff-labeling — nothing should branch on its value. |

### Clean regeneration — what survives a round

Each loop iteration regenerates the artifact from the phase prompt. `revision_number:` is the only thing squadron carries across a round — content does not accumulate, and no round-specific scaffolding is injected into the document. Round-over-round history lives in git (via `commit_each_iteration` or a phase step's own commit), not inside the file itself.

### `each` fan-out caveat

If you fan a judge-gated cycle out over multiple slices with `each`, the registered sources are `cf.unfinished_slices`, `cf.undesigned_slices` and `cf.slices_needing_tasks` (see [`each`](#each)) — do not assume other collection sources exist. `slices-plan` and `tasks-plan` are worked examples of a loop inside `each`.

### Alternative: `on_exhaust: fail`

Use `on_exhaust: fail` instead of `checkpoint` only when an artifact that never clears the floor should abort the run outright, rather than wait for a human — e.g. a fully automated pipeline with no one to hand a checkpoint to.

---

## Composing a judge and a review at one gate

A judge-gated cycle (above) uses *one* verdict to gate — a judge's score-derived PASS/CONCERNS/FAIL, or a standard review's model-produced verdict, but never both at once. When a gate needs to reflect **both** an independent judge's opinion and a standard review's opinion of the same artifact, use a `gate` step.

### The composition shape

Two `review` steps producing two named results, followed by a `gate` step that reduces them:

```yaml
# Two independent judgments of the same artifact, reduced to one gate.
- review:
    name: judge-slice
    template: judge.slice-vs-arch
    slice: "{slice}"
- review:
    name: review-slice
    template: slice
    slice: "{slice}"
- gate:
    name: compose-gate
    judge_from: judge-slice
    review_from: review-slice
    policy: most-severe          # the only policy today — keep the key explicit
    checkpoint: on-concerns      # fires on the REDUCED verdict
```

`judge_from` / `review_from` name the two prior **steps** (not the colliding `review-0` action key both review steps would otherwise write). A `gate` step expands to `[gate, checkpoint?]` — same as a `review` step's own optional `checkpoint:` — so the reduced verdict and the checkpoint land in the same step, and the checkpoint's existing read path sees the gate's output with no changes to checkpoint code. See the built-in `compose-gate-example` pipeline for the full reference shape.

### The reduction rule: most-severe-wins

```
severity order (most severe first):  UNKNOWN  >  FAIL  >  CONCERNS  >  PASS
None verdict  →  normalized to UNKNOWN  (before comparison)
reduced verdict = the more severe of (judge_verdict, review_verdict)
```

- Two `PASS` → `PASS` — the gate advances only when *both* judgments clear.
- Any `FAIL` or `UNKNOWN` on either leg dominates — a broken judge (or review) leg never lets the other leg auto-advance the gate.
- **A verdict-less leg (`None`) is normalized to `UNKNOWN` before ranking, not skipped.** A named source step that ran a non-review action, or a review that produced no verdict, is a leg that *could not be judged* — treating it as most-severe (rather than silently dropping it, as the checkpoint's own `_find_review_verdict` does for a `None` verdict) means it can never let the other leg pass the gate unchallenged. This is logged at WARNING+ so a verdict-less source is never silent.
- Both raw verdicts are preserved on the gate result's `metadata` (`judge_verdict`, `review_verdict`) regardless of the reduced outcome, so the composition is always auditable.

### When you need 140 instead

The gate reduces **exactly two** named sources to **one** verdict, upstream of an unmodified checkpoint. That is sufficient as long as a single reduced verdict is all the checkpoint needs to see. It is **not** sufficient — and the need becomes a **140 (pipeline-foundation) concern**, not something to force through a gate — when:

- A required policy needs the checkpoint to branch on **which** leg produced the severity (e.g. "pause only if the judge leg specifically failed"). The gate's metadata preserves both raw verdicts for a human to read, but the checkpoint's trigger evaluation never reads `metadata` — only the single reduced `.verdict`. Distinguishing *which* leg failed at the checkpoint requires extending the checkpoint itself to weigh multiple verdicts (option b) — out of this slice's scope.
- You need more than two sources, or N-way composition. The gate is intentionally not generalized past two named legs.

Don't reach for a gate to solve either of these — raise it as a 140 dependency instead.

### Requiring that findings were addressed

`until: review.pass` exits on a fresh verdict alone. A reviewer that simply fails to re-notice a prior concern ends the loop — the work looks done because nobody looked. The `findings-addressed` policy closes that hole: the loop exits only when fresh eyes are satisfied **and** the prior round's CONCERN+ findings are accounted for.

**The shape** (the bundled `findings-addressed-cycle` pipeline):

```yaml
- loop:
    max: 3
    until: review.pass
    commit_each_iteration: true      # the policy's evidence source
    steps:
      - dispatch:
          name: revise               # producer
      - review:
          name: fresh-review         # assessor — blind to prior rounds
      - gate:
          name: settled              # decider — sees both rounds
          review_from: fresh-review
          policy: findings-addressed
          judge:
            model: "{judge-model}"
          checkpoint: on-concerns
```

`until:` reads the **gate's** verdict, not the review's: the gate is the last verdict-bearing action in the body, and loop validation counts only *unconsumed* verdicts — a step a gate names is an input to that decision, not a competing answer. Two reviews with no gate is still rejected, for the same reason it always was.

**How the decision is made** — deterministic layers first, a model only for what cannot be measured:

| Layer | Settles | Cost |
|---|---|---|
| Screen 0 — no prior round | First iteration: addressed leg `PASS`, annotated `noPriorRound`. A *later* iteration with no prior result is a different state — see below | free |
| Screen 1 — byte-identical round | The round changed nothing, so every prior finding is `unaddressed`; leg `FAIL` | free |
| Screen 2 — exact match | A prior finding recurring at the same `location` + `category` is `unaddressed` — the reviewer re-found it | free |
| Judge | Only the residue the screens could not settle, one status per finding | one model call |

The judge emits `addressed`, `unaddressed`, `moved` (which must name a successor finding), or `disputed`, and nothing else — the outcome is **derived** from those statuses, never taken from the model. A `moved` whose successor is not in the fresh findings, and an `addressed` over a file the round never touched, are downgraded to `disputed` with a WARNING.

**`UNKNOWN` means the check could not run, and the run stops** — it is never the disposition for a state whose right action is knowable. A `findings-addressed` gate in a loop with no per-round commit source is rejected at *validation* time with the fix named, rather than emitting `UNKNOWN` every round. At runtime four things produce `UNKNOWN`: a git failure that makes the round diff uncomputable, a judge that could not be reached or read, a `disputed` status, and a round past the first whose *prior* round produced no verdict at all (its review failed, was skipped, or emitted nothing) — there is no evidence to compare against, which is not the same as a legitimate first round. All four reach a human through the checkpoint.

**Each round sees only its own round.** Inside a loop body, a step name resolves to the steps that ran before the loop plus the steps that have run in *this* iteration — never a previous iteration's result under the same name. A round whose review fails therefore leaves nothing standing for the gate to mistake for this round's evidence, and body step names stop resolving once the loop exits.

**A gate must follow the steps it names.** Any gate inside a loop body — whatever its policy — is rejected at validation time if it names a body step that runs at or after its own position, because `until:` would then gate on that step's raw verdict and the gate's decision would be discarded. A `findings-addressed` gate is held to more: its `review_from` must name a step *in the body*, since the policy compares one round against the previous one and a step outside the body would hand it identical evidence every round.

**Cost:** round 1 never consults a judge, byte-identical rounds never consult a judge, and mechanically-settled findings never reach one. The judge's model comes from the `judge:` block, or from the standard cascade — never the dispatch model.

**Evidence artifact.** Every decision writes `{index}-gate.{policy}.{name}-r{revision}.md` into `project-documents/user/reviews/`, carrying `docType: gate-evidence`, the per-finding statuses with the screen that settled each, both leg verdicts, the prior round's SHA, and the judge model when one was consulted. It is written before the round's commit, so it lands in that round's history. The filename deliberately sits outside the `*-review.*` namespace: metrology sweeps that pattern for judge samples, and a gate decision is decider evidence, not an assessment. `ActionResult.metadata` carries the same record in-process.

The prior round's SHA is recorded; round N's own is not, and cannot be — the artifact is written before the commit that contains it. Round N's commit is the one containing the artifact.

### Gate vs. fan-in: don't confuse the two

The `fan_out` / `FanInReducer` machinery (`collect`, `first_pass`, and richer reducers) looks similar to a gate — both "reduce results to one verdict" — but they reduce along different axes:

| | **Gate** | **Fan-in** (`fan_out` + `FanInReducer`) |
|---|---|---|
| Reduces | **2 heterogeneous** judgments of one artifact | **N homogeneous** branch results from a fan-out |
| Sources differ in | *kind* — a judge verdict vs. an independent review verdict | *sample* — the same kind of review run across several models/prompts |
| Answers | "do a judge **and** a review agree this gate should open?" | "does the **consensus/median** of N samples clear the gate?" |

If you're running the *same* judge or review N times and want a consensus (e.g. median score across samples to bound variance), that's a fan-in job — reach for `fan_out` and a `FanInReducer`, not a `gate` step. A gate is for combining two *different kinds* of judgment on one artifact, not for converging repeated samples of the same kind.

---

## Action Type Catalog

Actions are the internal execution units that step types expand into. Pipeline authors don't write actions directly — they appear in `--dry-run` and `--prompt-only` output.

| Action | Emitted by | What it does |
|---|---|---|
| `cf-op` | phase steps | Runs a Context Forge CLI operation (`set_phase`, `set_slice`, `build_context`) |
| `dispatch` | phase steps | Sends assembled context to an LLM; performs the phase work |
| `review` | phase steps, standalone review step | Runs `sq review <template>` and captures verdict and findings |
| `gate` | `gate` step | Reduces a named judge result and review result to one verdict (most-severe-wins) |
| `checkpoint` | phase steps (when `checkpoint:` is set), `gate` step (when `checkpoint:` is set) | Pauses the pipeline when its trigger fires. At a terminal you decide at the prompt. `/sq:run` and `/sq:monitor` evaluate the review, fix the findings that are valid and important and continue; they stop at an `always` checkpoint, or for one of the [five `BLOCKED` reasons](#blocked-tasks) |
| `commit` | phase steps, `devlog`, loops with `commit_each_iteration` | Stages only the files the step produced and commits them — see [Commits](#commits) |
| `branch` | `branch` step | Enters, updates or merges a slice's branch |
| `checks` | `checks` step | Runs the project's `checks.commands` and records the result — see [`checks`](#checks) |
| `fix-context` | `fix` step | Checks a fix may start (clean tree, branch), reads the issue text and assembles the fix prompt — see [`fix`](#fix) |
| `compact` | compact step | Reduces context (session-rotate in true CLI; `/compact` dispatch in prompt-only) |
| `summary` | summary step | Generates summary text and routes to emit destinations |
| `devlog` | devlog step | Writes a DEVLOG entry (the step then commits it) |

---

## Project Rules

Every model that writes or reviews project artifacts gets the project's conventions and the rule files that apply to the step. SDK dispatches load them natively through the Claude CLI. For every other dispatch (OpenAI-compatible, OpenRouter, codex) and for every review, squadron reads the files itself and puts them in the prompt.

### Conventions file

Squadron uses one conventions file, the first of these that exists in the project root:

1. `AGENTS.md`
2. `CLAUDE.md`
3. `.claude/CLAUDE.md`

The others are never added on top of it. A file that exists but can't be read fails the run; squadron never falls through to the next candidate. `@path` import lines are injected as written, not resolved.

A codex dispatch already loads `AGENTS.md` on its own, so squadron skips that file there (recorded as `native: true`) and still injects the rule files.

### Rule files and the `steps` key

Rule files come from the rules directory that `sq review` resolves (`rules/`, then `.claude/rules/`, then the user directories). `review.md` and `review-*.md` stay review template rules and are never sent to dispatches.

A rule file declares where it applies with optional frontmatter:

```yaml
---
description: Python coding standards
paths:
  - "**/*.py"
steps: [implement, review]
---
```

| `steps` value | Applies to |
|---|---|
| `design`, `tasks`, `implement`, `dispatch` | the phase step of that name; `dispatch` is a bare `dispatch` step |
| `review` | language rules in reviews |
| absent, no `paths` | every step kind |
| absent, with `paths` | `implement` and `review` |

Inline (`[a, b]`), block (`- a`) and single-value forms are all accepted. An unknown value fails every dispatch and review that loads the directory, and the error names the rule file. When a rule has `paths`, implement dispatches check them against the project's tracked files (`git ls-files`) and reviews check them against the changed files. Design, tasks and dispatch skip the path check, so a path-scoped rule reaches them only if `steps` names them.

### Size budget

`project_rules.max_chars` (default `48000`) caps the conventions file plus rule files injected into a dispatch. The conventions file goes in first, then rules in filename order. A rule that doesn't fit is dropped with a warning. A conventions file that alone exceeds the budget fails the dispatch, and the error names the file, its size and the key. Rules are never truncated.

```bash
sq config set project_rules.max_chars 64000
```

Reviews keep their own `review.max_*` limits.

### What gets recorded

Each dispatch step's `ActionResult.metadata` carries a `project_rules` record, which is saved in the run state file:

```json
{"conventions": "AGENTS.md", "native": false, "skipped": ["CLAUDE.md"],
 "rules": ["bug-fixes.md", "python.md"], "dropped": [], "chars": 23140}
```

SDK dispatches record `{"conventions": "sdk-native"}`. A non-SDK dispatch that finds neither a conventions file nor a rule logs a warning and records `"conventions": "none"`.

Review artifacts carry two frontmatter keys next to `rulesSource`:

- `conventionsSource`: `AGENTS.md`, `CLAUDE.md`, `.claude/CLAUDE.md` or `none`
- `projectRules`: the language rule files the review was given, e.g. `[python.md, testing.md]`

---

## Model Resolution

Squadron resolves the active model for each action through a 4-level cascade, highest priority first:

1. **The step's model** — `model:` on the step, or `review.model` for the review inside a phase step
2. **CLI model** — `sq run P456 152 --model haiku`
3. **Pipeline-level model** — top-level `model:` in the pipeline definition
4. **Config default** — `sq config get model.default`

`--model`/`-m` also sets the `model` param, so a step whose model is `"{model}"` runs on it. A step that names a different param (`"{review-model}"`) or a literal alias keeps its own model; set that param to change it.

`sq run --resume <run-id> --model <alias>` does the same for a paused or failed run, and the run keeps that model: a later resume that names none goes on with it. Steps that already finished are not run again.

If all levels are `None`, the run fails with an explicit error. There is no hidden global fallback.

Model values are **aliases** (e.g. `opus`, `sonnet`, `minimax31-flash`, `glm5`, `haiku`), not raw model IDs. Alias resolution happens at execution time. Aliases are defined in `src/squadron/data/models.toml` (built-in) and can be extended or overridden in `~/.config/squadron/models.toml`.

A name that is neither an alias nor a known model id is rejected **before step 1**, listing close matches, unless a profile is set to justify a literal id. That check also runs under `sq run <pipeline> --dry-run`, so a typo fails the preview instead of rendering a plan that cannot run. For a `review` step, the profile that justifies a literal id is the step's own: its `profile`, its template's `profile:`, or `default_review_profile`; for other steps it is `--param profile=…`.

**Parameter-driven model example:**

```yaml
params:
  model: opus          # default; caller can override with --param model=sonnet

steps:
  - design:
      phase: 4
      model: "{model}"  # quotes required — bare {model} is a YAML parse error
```

### Effort levels of a model

An alias's `effort` is the level its model runs at when nothing else asks for one. `effort_levels` is the list of levels the model takes, which is what [`effort:`](#effort-of-a-step) and [`--effort`](COMMANDS.md#review---effort) are checked against:

```toml
[aliases.my-glm]
profile = "openrouter"
model = "z-ai/glm-5.3"
effort_levels = ["low", "high"]
```

Providers do not report a level they cannot run: they quietly use the nearest one, or none. So squadron refuses a level that is not in the list. `effort_levels = []` says that the model takes no level.

Without the key, the list of another alias with the same model id counts, yours before a built-in one, so your own alias of a built-in model needs none. With no list anywhere every level is refused:

```
squadron does not know which effort levels my-model (vendor/my-model) takes; set effort_levels on an alias of that model in ~/.config/squadron/models.toml
```

An alias's own `effort` is sent without this check.

---

## Configuration Surface

### Built-in defaults

Installed with the package at `src/squadron/data/`:

- `models.toml` — built-in model alias definitions
- `pipelines/*.yaml` — built-in pipeline definitions
- `compaction/*.yaml` — compaction templates (used by `compact` and `summary` steps)
- `review/templates/builtin/*.yaml` — review templates

### User overrides

`~/.config/squadron/`:

- `models.toml` — additional or overriding model aliases
- `pipelines/*.yaml` — additional or overriding pipeline definitions
- `compaction/*.yaml` — additional or overriding compaction templates
- `squadron.toml` — general config (`model.default`, `compact.template`, etc.)

### Project overrides

`<project-root>/project-documents/user/pipelines/`:

- `*.yaml` — project-local pipeline definitions (highest priority)

**Pipeline lookup order (first match wins):** project → user → built-in.

Built-in and user files use **identical formats** — copy any built-in file to the corresponding user or project directory to override or extend it.

---

## Built-in Pipelines

```bash
sq pipelines list    # shows all available pipelines with descriptions
```

| Name | Description | Key params |
|---|---|---|
| `P2` | Phase 2 (architecture) for an initiative, with arch review | `plan`, `model`, `review-model`, `summary-model` |
| `P4` | Phase 4 (slice design), revised until the review is CONCERNS or better; checkpoints if it never does | `slice`, `model`, `first-review-model`, `review-model`, `max-revisions`, `document-pass-threshold`, `summary-model` |
| `P5` | Phase 5 (tasks), revised until the review is CONCERNS or better; checkpoints if it never does | `slice`, `model`, `first-review-model`, `review-model`, `max-revisions`, `document-pass-threshold`, `summary-model` |
| `P45` | Design and tasks (each revised like `P4`/`P5`) → summary; stops before implementation | `slice`, `design-model`, `model`, `first-review-model`, `review-model`, `max-revisions`, `document-pass-threshold`, `summary-model` |
| `P6` | Phase 6: `branch enter` → implement with code review → `revise-code` loop → devlog → [merge loop](#the-merge-loop) → summary | `slice`, `model`, `review-model`, `max-revisions`, `pass-threshold`, `accept-threshold`, `summary-model`, `merge`, `merge-attempts` |
| `P456` | Full slice lifecycle: design and tasks (each revised like `P4`/`P5`) → compact → `branch enter` → implement → `revise-code` loop → devlog → [merge loop](#the-merge-loop) | `slice`, `design-model`, `tasks-model`, `model`, `first-review-model`, `review-model`, `code-review-model`, `max-revisions`, `document-pass-threshold`, `summary-model`, `merge`, `merge-attempts` |
| `P56` | Tasks (revised like `P5`) → compact → `branch enter` → implement → `revise-code` loop → devlog → [merge loop](#the-merge-loop) | `slice`, `tasks-model`, `model`, `first-review-model`, `review-model`, `code-review-model`, `max-revisions`, `document-pass-threshold`, `summary-model`, `merge`, `merge-attempts` |
| `slices-plan` | Design and review every undesigned slice in a plan; flags failures and writes a batch report — see [Plan batch pipelines](#plan-batch-pipelines) | `plan`, `model`, `review-model`, `max-revisions` |
| `tasks-plan` | Task breakdown for every designed slice in a plan whose design review is acceptable, and a re-review of slices whose tasks review is missing or below the threshold — see [Plan batch pipelines](#plan-batch-pipelines) | `plan`, `model`, `review-model`, `max-revisions` |
| `implement` | Implementation only (design and tasks already exist): `branch enter` → implement → `revise-code` loop → devlog → [merge loop](#the-merge-loop) | `slice`, `model`, `review-model`, `max-revisions`, `pass-threshold`, `accept-threshold`, `merge`, `merge-attempts` |
| `implement-plan` | Implement every ready slice in a plan, in dependency order; flags failures, writes a batch report — see [`implement-plan`](#implement-plan) | `plan`, `model`, `review-model`, `max-revisions`, `merge`, `merge-attempts` |
| `review` | Standalone review against existing artifacts | `slice`, `template`, `model` |
| `judge-cycle` | Judge-gated review-fix-review cycle — reference implementation of the [judge-gated cycle convention](#judge-gated-cycles) | `slice`, `model`, `review-model`, `max-revisions` |
| `compose-gate-example` | Reduces a judge result and a review result into one checkpoint gate — reference implementation of [gate composition](#composing-a-judge-and-a-review-at-one-gate) | `slice`, `model`, `review-model` |
| `findings-addressed-cycle` | Fix-review cycle that exits only when fresh eyes pass *and* the prior round's findings were accounted for — see [Requiring that findings were addressed](#requiring-that-findings-were-addressed) | `slice`, `model`, `review-model`, `judge-model`, `max-revisions` |
| `fix` | Fix an issue: failing test, change, gates, one `fix:` commit — see [`fix`](#fix) | `issue`, `model`, `issue-file`, `commit-to`, `outside-text` |
| `fix-reviewed` | `fix` plus a review of the fix and a `revise-code` loop, committing each revision — see [`fix`](#fix) | `issue`, `model`, `issue-file`, `commit-to`, `outside-text`, `review-model`, `max-revisions`, `pass-threshold`, `accept-threshold` |
| `example` | Annotated reference — all available options | `slice` |

The `example` pipeline (`src/squadron/data/pipelines/example.yaml`) is the primary authoring reference. It includes inline comments explaining every field and option. Read it before writing a custom pipeline.

In `P4`, `P5`, `P45`, `P456` and `P56`, a design or tasks loop stops revising once its review is CONCERNS or better (`document-pass-threshold`, default `review.concerns_or_better`); the loop's resolve step then applies the remaining findings once, with no further review. Code loops still revise until `pass-threshold` (`review.pass`). Set `-p document-pass-threshold=review.pass` to keep revising documents until PASS.

> **Note on naming:** Phase pipelines are named for the phases they run: `P4` is phase 4, `P456` runs phases 4 through 6. The full slice lifecycle was previously named `slice`, and tasks-through-implementation was `tasks`.

---

## Plan Batch Pipelines

`slices-plan` and `tasks-plan` walk a whole slice plan unattended, flag what they can't finish, and end with one [batch report](#each) for the PM.

```bash
sq run slices-plan 900                     # design + review every undesigned slice in plan 900
sq run tasks-plan 900                      # break down every designed slice whose design review is acceptable
sq run slices-plan 900 -p max-revisions=1 -p review-model=minimax31-flash
```

Per slice, `slices-plan`:

1. starts a fresh SDK session (`summary` with the `item-reset` template and `emit: [rotate]`), so nothing from the previous slice is in context; skipped when the model is non-SDK;
2. switches cf to plan 900's arch, then the slice, then phase 4 (see [Phase steps](#phase-steps-design-tasks-implement));
3. writes the design and reviews it, committing both;
4. stops there if that review already meets `pass-threshold` (`skip_if_met`) — **PASSED**;
5. otherwise runs up to `max-revisions` revise rounds: a `feedback: review` dispatch that revises the design in place against the findings, then a fresh review, committing each round;
6. on a passing round — **PASSED**; if the rounds run out but the last review meets `accept-threshold` — **ACCEPTED**; otherwise — **FLAGGED**, and the next slice starts.

A design step that writes no design, a provider failure, or any other step failure also flags the slice and moves on.

`tasks-plan` is the same shape over `cf.slices_needing_tasks`, with the `tasks` phase (5) and `tasks` review template. It selects slices with no tasks file, and also slices that have tasks but whose tasks review is missing, unreadable or below `accept-threshold`. For a slice that already has tasks the step is `existing: keep`: no model call, just a review, and the revise loop only if the review finds problems — a slice whose tasks pass costs one review. A slice whose design review is missing or below `accept-threshold` is flagged without running.

| Param | Default | Meaning |
|---|---|---|
| `plan` | required | Architecture index of the slice plan |
| `model` | `opus-high` | Design / tasks and revise model |
| `review-model` | `haiku-xhigh` | Review model |
| `max-revisions` | `2` | Revise rounds **after** the first design, so a slice gets at most `max-revisions + 1` reviews |
| `pass-threshold` | `review.pass` | Stops revising |
| `accept-threshold` | `review.concerns_or_better` | Accepts a slice whose rounds ran out (and gates `tasks-plan` selection) |

**Things to know before running one:**

- **Batches change cf state and don't restore it.** Afterwards cf points at the batch's arch and plan and the batch's phase. A batch that completes sets cf's slice back to the first slice it selected; a paused or failed batch leaves it on the slice it stopped at. Don't run any other cf-consuming command (`sq review slice`, another pipeline, `cf build`) in the project while a batch is running — it would resolve against whichever slice the batch set last.
- **Commits land on the integration target.** Planning commits (design, tasks, loop rounds, devlog) are refused anywhere else, so start the batch from the target branch (`main`, or `git.integration_branch`). A batch started on another branch stops at its first commit.
- **Recover with the run id, not a rerun.** See [Recovering a batch](#recovering-a-batch). A fresh rerun selects by artifact presence, so it skips any slice flagged after its design was written: `slices-plan` does not re-select it, and `tasks-plan` then flags it for "design review below threshold".
- **Cost is unattended.** Every slice can take `max-revisions + 1` design-and-review calls. Keep `max-revisions` small on a large plan.
- `--prompt-only` doesn't render `each` or `loop:` steps yet (#145).
- **One mutating run per checkout.** See [Run lock](#run-lock).

### `implement-plan`

`implement-plan` runs Phase 6 over every ready slice of a plan with no one watching:

```bash
sq run implement-plan 180 --model sonnet
sq run implement-plan 180 -p review-model=minimax31-flash -p max-revisions=1
```

Items come from `cf.slices_ready_to_implement`, in dependency order. Per slice: fresh session (`item-reset`) → `branch enter` (with `plan:`, and a catch-up if the branch exists) → implement (`existing: keep`) → code review → `revise-code` loop → devlog → [merge loop](#the-merge-loop). The run ends on the target with one `merge: slice N — …` commit per merged slice.

- A slice whose rounds run out below `accept-threshold` is flagged `review_unresolved` at `revise-code` (the loop has `on_exhaust: fail`). Its branch stays unmerged with all its work committed, its dependents are flagged `dependency`, and independent slices carry on.
- A slice the merge loop cannot merge is flagged at `merge` and the target is unchanged: `branch_conflict` when the target conflicts (after one round), `step_failed` when its checks still fail after `merge-attempts` rounds, `review_unresolved` when the review of a late change stays below `accept-threshold`.
- A rerun keeps work: an implement step whose slice branch already has commits of its own skips the model call and goes straight to the code review. The only way to start a slice over is to delete or rename its branch yourself; squadron never deletes branches.
- If you fix a flagged slice by hand on its branch and commit, a retry re-reviews it, and a passing review merges it.
- An implement dispatch that commits nothing fails its code review (no diff to review), so the item is flagged `step_failed`, not merged.
- Same params as the plan batches above, plus `merge` and `merge-attempts`, except `model` defaults to `opus-high` and `review-model` to `sonnet-high-behavior`, matching `P6`.
- Git, not cf's checkboxes, says a slice is merged. A slice whose branch is merged into the target counts as complete even when cf still reports it open (its tasks were never checked off): it is skipped, its dependents are not flagged, and a WARNING names the slice, branch and target. Fast-forwarded branches and branches with no commits of their own are not treated as merged. If git cannot be read, the batch fails before any item runs.

### Recovering a batch

The end of every run prints the command for its state. By what stopped it:

| What happened | Run status | Command |
|---|---|---|
| Usage limit used up | `paused` (`checkpoint.kind: usage_limit`) | after `resets_at`: `sq run --resume <run_id>` |
| Agent stopped short: no artifact, or task items left unchecked | `paused` (`checkpoint.kind: agent_question`) | `sq run --resume <run_id> --instructions "<answer>"` |
| A document contradicts a parent file ([how](#pausing-on-a-parent-conflict)) | `paused` (`checkpoint.kind: parent_conflict`) | `sq run --resume <run_id> --instructions "<ruling>"` |
| A loop is not converging ([how](#pausing-a-loop-that-is-not-converging)) | `paused` (`checkpoint.kind: not_converging`) | when `split_advised`, split the slice in its slice plan and run each new slice; otherwise `sq run --resume <run_id> --decision accept`, or `sq run --resume <run_id>` for one more round |
| Any other checkpoint, hand-off or interrupt (Ctrl-C) | `paused` or `failed` | `sq run --resume <run_id>` |
| Items flagged, run completed | `completed` | `sq run --resume <run_id> --flagged`, or one item with `--item N --decision retry\|accept` |

`/sq:monitor` runs these commands itself. It waits out a usage limit and resumes, answers an agent's question from the project's rules, design and task file, accepts a loop that is not converging unless a split is advised, and resumes a failed or orphaned run once after fixing a cause that a local, reversible command fixes. It leaves a run paused only for one of the [five `BLOCKED` reasons](#blocked-tasks), or at a checkpoint that has no review to judge.

A plain resume re-enters the batch where it stopped: passed and accepted items keep their records, and flagged, not-run and unreached items run. `--flagged` and `--item` act on a completed run's flagged items. Uncommitted edits an interrupted item left in its own documents on the target are committed before either one starts.

### Item resume

A flagged item is fixed by a decision, applied to that item of that run. `sq runs list` finds runs with open items (see [Finding, waiting on and pruning runs](#finding-waiting-on-and-pruning-runs)):

```bash
sq run --resume <run_id> --item 196 --decision retry --instructions "Use the existing CommitPlan."
sq run --resume <run_id> --item 196 --decision accept
sq run --resume <run_id> --flagged
```

`--flagged` retries every flagged and not-run item in report order, one item resume each. It stops at the first item that is rejected, halts or pauses (a used-up usage limit would pause the rest too) and exits with the worst code it saw. The items share one [cost cap](#cost-cap): once it is reached, the command stops, names the items it did not retry and exits 1 or worse. To accept an item, use `--item` with `--decision accept`.

- `retry` reruns the item's body once, from the top, with the run's own pipeline, params and models (`--model` and `-p` apply on top). Work already on the slice branch is kept, so a retry re-reviews it and revises it. `--instructions` is put at the head of every dispatch prompt in the item, in the "Instructions from checkpoint resolution" block.
- `accept` does the same, except the revise loop counts as met with no rounds: one code review runs (so the report shows what was accepted), then devlog and the merge loop, and the item is recorded **ACCEPTED**. The checks still have to pass. Only items flagged `review_unresolved` can be accepted. A conflict still flags the item; accept overrides the review, not git and not the checks.
- Works on `flagged` and `not_run` items (`not_run` takes `retry` only), on a completed run, and on any pipeline with exactly one `each` step — `slices-plan` and `tasks-plan` too.
- Before anything reads the tree, item resume commits a flagged slice branch's leftovers and returns to the target. On the target, uncommitted edits to the batch's own item documents (`{index}-….md`, e.g. a design an interrupted revise left half-written) are committed as `chore: preserve interrupted work on batch items`. It refuses to start on another branch, or on a target with any other dirty path.
- An item that is no longer selected (deferred, now undesigned) is refused, naming its status. A slice already merged and complete on the target — an earlier resume that died before rewriting the report — is reconciled to PASSED (`reconciled: merged before the report was updated`) without running.
- A lone item whose in-plan dependency is not complete is flagged `dependency N not complete` without running. A dependency merged into the target counts as complete even if cf still reports it open. A merged item that cf still reports open is reconciled to PASSED the same way.
- The item's record is replaced, with `decision` and `resumedAt`, and both report files are rewritten. The new record and the report path are printed.

| Exit | Meaning |
|---|---|
| 0 `RESOLVED` | the item ended passed or accepted |
| 1 `FLAGGED` | the decision was applied and the item was flagged again; the record says why |
| 2 `REJECTED` | refused, nothing ran: a bad request, the git precondition, or a busy run lock |
| 3 `HALTED` | an environment fault or an unknown git state ended it mid-item; needs someone to look at the checkout before retrying |

`override_instructions` and `accept_decision` are reserved: they're rejected as `-p` keys (`'accept_decision' is reserved; use --decision accept`) and in a pipeline's `params:`, and dropped (with a WARNING) from the stored params of the run being resumed.

### Run lock

Any `sq run` whose pipeline commits or moves cf state (a phase step, `devlog`, `branch`, or a loop with `commit_each_iteration`, at any depth) and every item resume hold an exclusive lock on `{git dir}/squadron-run.flock` for the whole run. A second one in the same checkout exits 2 at once with `another squadron run holds the project lock (…); one mutating run per project at a time`; it never waits. The file holds the process id of the holder. Separate registered worktrees have separate git dirs, so they still run in parallel. A killed run releases the lock with its process. Review-only and summary pipelines don't take it. POSIX only.

### Batch reports and the flag handoff

This is squadron's half of the contract with an unattended caller (Amoeba, amoeba#1). Squadron doesn't decide what to do with a flag; it reports it precisely and acts on a decision.

- **Event.** A batch run completes and its `{run_id}.{step}.report.json` has items with `outcome: flagged` or `not_run`. The report sits beside the run's `runs/{run_id}.json`.
- **Versioning.** Check `schemaVersion` (currently `1`) before reading the items. It goes up whenever the record shape or the `flagKind` set changes. Squadron refuses to load any other version, naming both.
- **Routing input**, per item: `flagKind`, `failedStep`, `reason` (text for humans; never route on it), `finalVerdict`, `reviewFile`, `branch`.

| `flagKind` | Meaning |
|---|---|
| `not_ready` | the source pre-flagged it (no task file, a review below the threshold, all tasks checked but not closed) |
| `dependency` | a dependency was flagged, isn't designed, or isn't complete |
| `review_unresolved` | the revise loop ran out below `accept-threshold`, or the merge loop did on a change made after it |
| `branch_conflict` | a catch-up or merge stopped on a git conflict |
| `step_failed` | any other failed step (implement dispatch, devlog, checks that still fail, a refused merge, `set_arch`, a halt) |
| `paused` | a checkpoint paused the item (not used by `implement-plan`) |

```json
{
  "docType": "batch-report",
  "schemaVersion": 1,
  "pipeline": "implement-plan",
  "runId": "3f9c2a1b7d10",
  "stepName": "slices",
  "plan": "180",
  "counts": {"passed": 3, "accepted": 1, "flagged": 2, "not_run": 0},
  "items": [
    {"index": "196", "name": "…", "outcome": "flagged",
     "flagKind": "review_unresolved", "failedStep": "revise-code",
     "reason": "loop exhausted at FAIL (accept: review.concerns_or_better)",
     "finalVerdict": "FAIL", "reviewFile": "project-documents/user/reviews/196-review.code.….md",
     "unsavedParts": [], "branch": "196-slice.…", "decision": null, "resumedAt": null}
  ]
}
```

- **Decision back.** `sq run --resume <run_id> --item <index> --decision retry|accept [--instructions TEXT]`, with non-TTY stdin. A free-text resolution maps to `--instructions`.
- **Result.** Exit 0 resolved (merged), 1 flagged again — the rewritten record says why — 2 rejected and nothing ran (bad request, git precondition, or the lock is busy: try again later), 3 halted on the environment or an unknown git state, which needs someone to look at the checkout before retrying.
- **Concurrency.** One item resume per checkout at a time.
- **Not covered by squadron:** abandoning or deferring a slice (a cf status change), and fixing `not_ready` or `dependency` flags, which are fixed upstream (design, tasks, or the dependency) before the item is retried or the batch rerun.

## Finding, waiting on and pruning runs

```bash
sq runs list                       # running runs and runs you can resume, newest first
sq runs list --all                 # also completed runs with nothing to resume
sq runs list --pipeline P4         # only runs of one pipeline (case-insensitive)
sq runs list --project .           # only runs of this checkout
sq runs list -v                    # also name each unavailable pipeline and why
sq runs wait <run-id>              # block until the run leaves "running"
sq runs wait <run-id> --timeout 600
sq runs prune                      # preview dead runs; add --yes to delete them
sq pipelines show P4               # the YAML a pipeline name runs, with its source and path
sq pipelines show P4 --path        # just the path, e.g. for $EDITOR
```

**Launching from another program.** `sq run P4 152 --background` starts the run in a process that outlives the caller and prints one JSON object: the run's id, its log and its process, or why it did not start. `sq run --resume <run-id> --background` continues one the same way. See [Commands § run --background](COMMANDS.md#run---background).

Reviews started with [`sq review --background`](COMMANDS.md#review---background) are waited on with the same command, and `--kind review` or `--kind all` lists and prunes them.

Without `--background`, every fresh run prints `run_id=<id>` on its own line to stderr before its first step. To choose the id yourself, pass `sq run P4 152 --run-id <id>`: letters, digits, `.`, `_` and `-`, starting with a letter or digit, at most 128 characters. It fails if a run with that id already exists, and can't be combined with `--resume`. Use `sq runs wait <id>` for the outcome; its exit codes are the stable contract, while the run-state file is internal.

`sq runs list` shows running runs, paused and failed runs with the step `sq run --resume <run-id>` restarts at, and completed batch runs that still have flagged or not-run items, as `N items in <each-step>` (plus `(K accept)` for items `--decision accept` can take). On a terminal the columns fit its width, cutting the widest with `…`; piped output is never cut.

A running run shows where it is (the step, and `[item P/T · index]` inside an `each` step) and its activity: how long it has run and when it last moved. Every SDK run records its process and writes a heartbeat to its state file while it runs, so the listing can tell what happened to it:

| Status | Meaning |
|---|---|
| `running` | alive: its process is there and its heartbeat is current. A run with no Activity has no owner record: it was started by an older squadron or by `--prompt-only`, so its liveness is unknown |
| `stale` | its heartbeat is more than 10 intervals overdue but its process can't be proven gone (another host, a blocked process, or a reused PID). It may still finish |
| `orphaned` | its process on this host is gone; nothing will finish it unless you resume it with `sq run --resume <run-id>`, which re-runs the step it died in |

When it cannot tell whether a run is resumable, it shows the run anyway with a marker:

| Marker | Cause |
|---|---|
| `<pipeline unavailable>` | the run's pipeline file was renamed, deleted or no longer loads |
| `<no unfinished step>` | a paused or failed run whose pipeline was edited so no step is left |
| `<item resume unsupported>` | a batch run whose pipeline no longer has exactly one `each` step |
| `<report unreadable>` | the batch report is corrupt, or the `each` step was renamed |
| `<directory unknown>` | the run did not record the directory it started in and the caller named none to look for its pipeline. `sq runs list` looks in the shell's directory for such a run, so this marker comes only from other callers |
| `<directory gone>` | the directory the run started in no longer exists, such as a removed worktree, so `sq run --resume` refuses the run |
| `<pipeline changed>` | the pipeline file no longer has the steps a `--until` or `--producer-only` run was limited to |

A run's pipeline is looked up where the run started, whatever directory you are in. Only a run that recorded no directory, or whose directory is gone, is looked up from the shell's.

Unavailable pipelines are summed up in one stderr line; `-v` names each one with the loader's message.

`sq runs wait` prints the run's status panel (as `sq run --status <run-id>` does) when it finishes, and exits with a code per outcome. An orphaned run ends the wait with exit 8. A stale run logs one WARNING and the wait goes on, so pass `--timeout` when you need a bound; there is no default.

| Exit | Meaning |
|---|---|
| 0 | completed |
| 1 | failed |
| 3 | paused (checkpoint or flag) |
| 4 | `--timeout` elapsed while still running |
| 5 | no run with that id |
| 6 | the run's state file is unreadable or invalid |
| 7 | the run has a status `wait` doesn't know |
| 8 | orphaned: the run's process is gone |

Every non-zero exit also prints one line on stderr naming the run and the outcome.

`sq runs prune` removes run-state files with their batch reports and logs. It previews unless you pass `--yes`.

| Category (`--status`) | Selects |
|---|---|
| `failed` | failed runs |
| `orphaned` | running runs whose process is gone |
| `unavailable` | runs whose pipeline no longer loads |
| `unreadable` | state files that can't be read, including older schemas |
| `completed` | completed runs |
| `paused` | paused runs |
| `stale` | running runs with an overdue heartbeat |
| `unowned` | running runs with no owner record (crash leftovers from older squadron versions, or prompt-only runs) |
| `unsupported-schema` | state files with a schema version this squadron does not read (possibly a newer version's run) |

With no `--status`, prune selects `failed`, `orphaned`, `unavailable` and `unreadable`. `--status` is repeatable and replaces that set. Run-ids select exactly those runs instead. `--pipeline` and `--older-than` (`<int><unit>`, unit `s m h d w`) narrow the selection. Paused, stale, unowned and unsupported-schema runs are pruned only when named or when their own category is given. A live run is never pruned; naming one exits 1. `sq runs prune --status unowned` clears the `running` leftovers older squadron versions could not detect.

These config keys tune this (set with `sq config set`):

| Key | Default | Meaning |
|---|---|---|
| `pipeline.foreground_idle_timeout_s` | 1800 | Longest silence on a dispatch's foreground turn. After it the turn is interrupted and the step fails with `dispatch stalled: …` |
| `pipeline.run_heartbeat_interval_s` | 30 | Seconds between heartbeat writes; a run is `stale` after 10 missed intervals |
| `pipeline.context_rotate_tokens` | 200000 | Context size past which a dispatch's session is replaced at the agent's next commit (see below) |
| `pipeline.context_ceiling_tokens` | 500000 | Context size at which the session is replaced at its next tool call, commit or not |
| `pipeline.context_warn_share` | 0.8 | Share of the model's window past which one warning is logged per connection |
| `pipeline.document_max_lines` | none | Document size, in body lines, above which a [`not_converging` pause](#pausing-a-loop-that-is-not-converging) recommends splitting the slice instead of resuming. Unset means no limit |

### Context ceiling

Nothing compacts a pipeline session, so a long implement step could fill the model's window and fail with "Prompt is too long". Every dispatch on the SDK session path now bounds its own context. It reads the size of each request as it streams, and there are two lines:

- **Rotate line** (`pipeline.context_rotate_tokens`). Once a request passes it, the session is replaced at the agent's next commit (HEAD moves after a Bash call). A task group is done at a commit, so little is in flight.
- **Ceiling** (`pipeline.context_ceiling_tokens`). Once a request reaches it, the session is replaced at the agent's next tool call, whatever it is doing. It is the backstop for a stretch with no commit.

A replacement asks the old session for a summary with the template named by `compact.template` (a user template of that name is used), plus a request to record the task item in progress, failing tests and what was ruled out, uncommitted changes and the next intended step. A fresh session is seeded with that summary and gets the step's prompt again behind a short notice. Nothing is committed or stashed: uncommitted work stays in the tree and the notice says so. The step's own model is used, and the rest of the run budget is all the fresh session gets. A rotate line above the ceiling fails the dispatch, as does a model window the CLI cannot report. Setting the two lines equal turns the rotate line off. A step fails with `failure_kind: context_ceiling` when the first request of a fresh session is already over the ceiling, or after 20 rotations.

Each dispatch step's metadata gets a `context` block:

```json
{
  "window_tokens": 1000000, "rotate_tokens": 200000, "ceiling_tokens": 500000,
  "warn_tokens": 800000, "requests": 497, "peak_tokens": 262340, "mean_tokens": 148210,
  "last_tokens": 61240, "rotations": 5, "ceiling_rotations": 0
}
```

`requests` counts main-agent requests, summary captures included. `ceiling_rotations` is how many of `rotations` the ceiling forced rather than a commit; each of those logs a WARNING. The two defaults are not measured optima.

## Unattended runs: cost cap, BLOCKED tasks, background shells, stopping processes

Three things decide how an unattended `sq run` ends: how much it may spend, whether an agent has handed work back to you, and what a dispatch does about work still running in the background.

### Cost cap

`pipeline.max_cost_usd` stops a run that has spent more than a dollar amount. Unset means no cap.

```bash
sq config set pipeline.max_cost_usd 20          # user-wide
sq config set pipeline.max_cost_usd 5 --project # this project only
```

A pipeline file can set its own cap with a top-level `max_cost_usd: 3`, and one run can set its own with `sq run <pipeline> --max-cost 2`. The flag wins over the pipeline file, which wins over the config key, and the error names whichever one applied. A run keeps its `--max-cost` through `--resume`; `sq run --resume <run-id> --max-cost <usd>` replaces it.

After every action the run adds up the cost of the LLM calls so far. The action that takes the total over the cap fails with failure kind `cost_cap`, and the run fails:

```
run spent $20.31 this invocation, over pipeline.max_cost_usd $20.00; raise the cap and resume to continue
```

Know the limits:

- **Best-effort.** The check runs after an action finishes, so a run can overshoot by the cost of the actions that were in flight: one action, or one per branch of a `fan_out` step (its branches run at the same time). The error reports the real total.
- **Per invocation.** `sq run` and each `sq run --resume` start counting at $0, so a run and its resumes can together spend up to the cap once per invocation. `--resume <run-id> --flagged` is one invocation: the cap is for all the items it retries, not for each. Raise the cap (or pass `--max-cost` on the resume) to continue.
- **Known costs only.** An action whose provider reports no cost is not counted, and logs one WARNING per model alias per run saying the total is a lower bound.
- **`each` batches stop too.** A cap failure ends the `each` step even with `on_item_failure: continue`.
- `--prompt-only` runs are not capped, and refuse `--max-cost`.

A cap that is set but is not a positive number fails the run before any step runs.

### BLOCKED tasks

An agent that cannot finish a task without you writes a line starting with `BLOCKED:` under the task, leaves the task unchecked, and stops. The reason must be one of the guide's five: spending beyond what is authorized, credentials or access the agent lacks, an unauthorized deploy, release or merge or push to `main`, an action that cannot be undone, or a change of scope or of another slice's or repo's contract. The implement prompt lists them, and squadron recognises them by meaning, wherever they appear in the line. After an `implement` dispatch, the `squadron.blocked-tasks` event action (see the [Events Guide](EVENTS.md)) reads the slice's task files. A line naming none of those reasons does not pause anything: on the SDK path the agent is sent back to do the work, and otherwise the line is logged as a warning and ignored. If it finds a line with a reason, the run **pauses** at `implement` and prints the blocker text with the command to resume; no review, close-out or later step runs. This holds even when the agent made no commits.

```
1 blocked task(s) need the Project Manager: no PyPI token for the judge-template review artifact ... PM asked. Resolve them, remove the BLOCKED lines, then resume: sq run --resume <run-id>
```

Resolve the blocker, delete the `BLOCKED:` line, and `sq run --resume <run-id>`: the `implement` step runs again, even though the agent may already have committed part of the work (a hand-off pause is the one pause `existing: keep` does not skip over). The marker is the uppercase word at the start of a line, after any quote marks, list bullet, checkbox or bold: `> BLOCKED: …`, `- [ ] BLOCKED: …`, `**BLOCKED:** …`. Lowercase "blocked by" in prose does not count. Turn the check off with `disable: [squadron.blocked-tasks]` in `events.yaml`.

### Starting a command when a run pauses

`sq config set pipeline.on_pause_command "<command>"` starts that command whenever an `sq run` (fresh or `--resume`) ends `paused`, for any checkpoint kind. Read `checkpoint.kind` from `sq runs wait --json` to tell them apart. The run id is appended as the last argument, and the command runs in the run's directory with no shell (the string is split like a shell line).

It starts after the run's state is saved and the run lock is released, so it can take the lock or resume the run at once. It is detached in its own session: it survives the terminal closing, `sq run` never waits for it, and it never changes the run's status or exit code. If it cannot start, one warning is logged. A resumed run that pauses again starts it again. Item resumes (`--item`, `--flagged`) do not start it. `sq run --no-pause-hook` skips it for one run; unset or empty means nothing starts, so a project can turn off your user-wide command with `""`.

**Which pauses the command answers.** A command that answers pauses must not collide with an agent that watches the run, such as `/sq:monitor`. `pipeline.on_pause_kinds` lists the kinds that are the command's, separated by commas:

```bash
sq config set pipeline.on_pause_kinds "agent_question,awaits_human"
```

`checkpoint.has_pause_command` is then `true` for a pause of a listed kind: the command acts, and nobody else does. For any other kind it is `false`: the command must leave the pause alone, and the monitor or your agent acts. The value is saved with the pause, so a later config change does not alter it. The command starts either way, so one that only notifies you sees every pause; give it an empty list (`""`). The default is `agent_question`. The kinds are those of `checkpoint.kind` in [COMMANDS.md](COMMANDS.md#runs-wait). An unknown one is refused; if one is in the config file anyway, no command starts and a warning says so.

### Background shells

A shell the agent leaves running past its turn (a Bash command that outlives its `timeout`, or the Monitor tool) ends later in a continuation turn that nothing reads once the dispatch has returned. So an SDK-session dispatch waits for it: it returns after the continuation turn, not when the first turn ends. Agents it started are waited for the same way.

The wait is bounded by `pipeline.background_idle_timeout_s` (default 1800), seconds of **silence**. A running shell sends no progress, so a shell that runs longer than the bound is stopped. When that happens the dispatch logs a WARNING (`dispatch ended with N background shell(s) running: …`) and records the count as `background_shells_running` in the action's metadata. Raise the bound if your commands legitimately run longer.

### Which processes an agent can stop

A Claude agent that squadron starts, for a pipeline step or a review, can stop only processes it started itself, its background processes included. A `kill` or `pkill` of anything else fails with `Operation not permitted`, whatever program sends it. The kernel enforces this, so a pattern that matches too much cannot close your editor or stop another run.

| Where | Claude agents | Codex agents |
|---|---|---|
| macOS | Enforced (Seatbelt) | Codex's own sandbox does the same |
| Linux 6.12 or later | Enforced (Landlock) | Not checked |
| Older Linux | Not enforced; one WARNING | Not checked |
| Windows | Not enforced; one WARNING. In WSL2 the Linux rows apply | Not enforced by squadron |

Where it is not enforced, tell your agents to stop processes by the PID they started, never by name (`pkill`, `killall`, `taskkill /IM`).

Know the limits:

- **It prevents accidents and is not a security boundary.** An agent can still ask another program to stop something for it.
- **Each agent session is separate.** A session cannot stop what an earlier session of the same run left running.
- **`sudo` does not work** in these agents. On macOS, neither does any other setuid program except `ps`.
- **On macOS a sandbox cannot start inside another.** A command that starts its own fails with `sandbox_apply: Operation not permitted`: `swift build` (use `--disable-sandbox`), or `codex` run by a Claude agent.
- When Claude Code's own sandbox is on in the settings the agent loads, squadron adds nothing.
- Models that use squadron's own `bash` tool are not limited.

Turn it off for a project that cannot work with it: `sq config set agent.confine_signals false --project`.

## Writing a Custom Pipeline

1. Create `<project-root>/project-documents/user/pipelines/<name>.yaml`
2. Use `example.yaml` as a template (`sq run example --validate` to see the reference pipeline, then copy `src/squadron/data/pipelines/example.yaml`)
3. Validate: `sq run <name> --validate`. Add `--strict` to also report any step key the step type does not read (a typo such as `colour: red` is otherwise ignored)
4. Dry-run: `sq run <name> <target> --dry-run`

**Minimal custom pipeline:**

```yaml
name: my-review-loop
description: Design a slice, review it, and pause for human decision

params:
  slice: required
  model: sonnet

steps:
  - design:
      phase: 4
      model: "{model}"
      review:
        template: slice
        model: minimax31-flash
      checkpoint: on-concerns

  - devlog: auto
```

---

## Prompt-Only Mode

`--prompt-only` hands each step to your interactive Claude Code session instead of dispatching it through the SDK. Squadron emits step-by-step instructions and the session carries them out:

```bash
sq run P4 152 --prompt-only                           # returns first step as JSON
sq run --prompt-only --next --resume <run-id>          # subsequent steps
sq run --step-done <run-id>                            # mark current step complete
```

The `/sq:run` slash command (installed via `sq install-commands`) wraps this loop automatically — you don't need to manage run IDs manually.

A `dispatch` step that uses `prompt_files`, `reply_from`, `reply_format`, `reply_file` or `delivered_prompt_file` is refused here, with an error naming the key: the session cannot read the files, hand a reply between steps or write the output files. Run it with `sq run`.

Branch, checks and commit steps render as the hidden `sq _branch enter|update --slice N`, `sq _branch merge --slice N --accept THRESHOLD`, `sq _checks` and `sq _commit --subject … --slice N` commands, which run the same code the in-process executor does. A `fix` step renders `sq _fix-prompt --issue N … --commit-to MODE` (the assembled prompt) and `sq _commit --subject fix …` (the session writes its final JSON report to a temp file for `--report-file`); both refuse and word things exactly as the in-process actions do. `sq run --prompt-only` refuses `--io-dir`, so a prompt-only fix reads `issue-file` relative to the working directory.

A [merge loop](#the-merge-loop) renders as one pass, because your session does the fixing: `sq _branch update`, `sq _checks`, `sq _branch merge`. `sq _checks` runs the configured commands, prints one summary and exits 1 when they fail; fix the cause and run the step's commands again. When `sq _branch merge` says that no review has read some files, run the `sq review code N` it names and merge again.

`--step-done` also runs every bound `post-action` event action (the same
ones the in-process executor fires after each action) before marking the
step complete — see [Events Guide](EVENTS.md#prompt-only-parity).

---

## User-Definable Actions on Events

A project can bind its own Python callable to a commit or run a check after
every pipeline action, without forking squadron. See the
[Events Guide](EVENTS.md) for the `EventAction` contract, the
`events.yaml` manifest format, and the authority/failure model.
