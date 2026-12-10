---
docType: slice-design
slice: non-sdk-models-in-plan-batch-pipelines-tool-groups-and-self-contained-revise-prompts
project: squadron
parent: user/architecture/260-slices.non-sdk-agent-tool-use-openai-compatible-agentic-loop.md
dependencies:
- 195
- 263
- 267
interfaces: []
dateCreated: 20261210
dateUpdated: 20261210
status: complete
turns: 34
promptTokens: 2754713
cachedTokens: 2592902
cacheWriteTokens: 161759
completionTokens: 40942
durationSeconds: 402.5
costUsd: 4.74519
usageRounds: 2
pricedRounds: 2
usageByModel:
  claude-fable-5-2:
    rounds: 2
    costUsd: 4.745190200000001
    completionTokens: 40942
revision_number: 1
---

# Slice Design: Non-SDK Models in Plan Batch Pipelines — Tool Groups and Self-Contained Revise Prompts

## Overview

`sq run slices-plan <plan> -p model=<non-SDK alias>` should design a plan's slices, and `tasks-plan` should break them down, with no YAML edits. The plan entry names three gaps. This slice closes (a) and (b); (c) closed before this design was written (D5), so the slice only pins it with a test and proves the whole path with one live run.

## Value

A user can run the producer of the plan batch pipelines on a non-SDK model by setting `model`; the reviewer stays on `review-model`. A pipeline author can write `allowed_tools: [read, write]` and find the vocabulary with `sq tools` instead of reading source. The live run is also the end-to-end demonstration slice 263 never ran.

## Technical Scope

Included:
- Tool groups `read`, `write`, `shell` in a pipeline step's `allowed_tools`.
- `sq tools`: lists groups and registered tools, one line each.
- `feedback: review` prompt for a one-shot dispatch on a provider that cannot read files, when the review named a file to revise: embeds that file and its parent documents.
- The review action records the parent documents of what it reviewed.
- Tests pinning that `slices-plan` and `tasks-plan` validate with a non-SDK model and declare no `allowed_tools`.
- One live acceptance run in a throwaway project.
- `docs/PIPELINES.md`, `docs/COMMANDS.md`, the `example.yaml` comment, CHANGELOG.

Excluded:
- Context carried across batch items. Each item starts clean on purpose (confirmed 20260927).
- Groups in review templates. Templates keep concrete tool names; nothing validates a template's names at load, so a group there could not be checked.
- Groups for the `cf_*` tools. They stay addressable by name only.
- Enforcing the architecture's read-only rule for reviews. A `review` step accepts `write_file` and `bash` by name today; `write` and `shell` reach the same tools and are accepted the same way.
- Revises with no file under revision (a code review's fix step in `P6`, `implement` and the like). Their prompt is unchanged.
- Any change to the feedback prompt on the session route or on a one-shot provider that reads files itself (SDK, Codex).
- Any change to `cf build --embed` or to the default write-step tool set.
- A way for a model with no tools to return a revised file as its reply. A write step with no write tool already fails with a clear error (`providers/openai/agent.py`, the `requires_writes` check).

## Dependencies

### Prerequisites
- Slice 195: `slices-plan`, `tasks-plan`, `feedback: review` (D8).
- Slice 263: `allowed_tools` on steps and its load-time validation (`pipeline/steps/utils.py::validate_allowed_tools`).
- Slice 267 and `providers/sdk/tool_names.py::translate_tool_names`: SDK profiles translate canonical names at the config edge, so groups need no per-provider expansion.
- Commit `d2de17d7`: default tools for write steps (`DEFAULT_WRITE_STEP_TOOLS`, `dispatch_requires_writes`).
- #148: the `item-reset` summary step is skipped when there is no SDK session.

## Architecture

### Component Structure

| Component | Change |
|---|---|
| `tools/builtin/_shared.py` | `ToolGroup` enum and `TOOL_GROUPS`; `READ_TOOL_NAMES` and `DEFAULT_WRITE_STEP_TOOLS` are built from it. |
| `squadron/tools/groups.py` (new) | `expand_tool_names()`. |
| `pipeline/steps/utils.py::validate_allowed_tools` | Expands groups before checking names; the "not registered" message also lists group names. |
| `pipeline/actions/tool_support.py::resolve_allowed_tools` | Expands groups before returning the list. |
| `cli/commands/tools.py` (new), `cli/app.py` | `sq tools`. |
| `integrations/context_forge.py` | One helper, beside `ARCHITECTURE_DIR`, that turns a Context Forge document stem into a path. `get_project()` (for `fileArch`) and `pipeline/commit_plan.py` (lines 362–365) call it instead of their inline copies. |
| `review/persistence.py` | `SliceInfo` gains an optional `slice_plan_file`; `resolve_slice_info` fills it. |
| `pipeline/actions/review_outputs.py`, `actions/review.py`, `actions/review_fold.py` | New `ReviewOutputKey.CONTEXT_FILES`, reader `review_context_files()`; the fold writes the key. |
| `pipeline/actions/revise_context.py` (new) | Builds the embedded block for a one-shot revise prompt. Kept out of `dispatch.py`, which is far past the file-size guideline. |
| `pipeline/actions/dispatch.py` | `_dispatch_via_agent` tells `_resolve_prompt` whether to embed; `_resolve_feedback_prompt` appends the block. |

### Data Flow

Groups: YAML → `validate_allowed_tools` at load → `resolve_allowed_tools` in the action → concrete names into the capability gate, `AgentConfig`, SDK translation and telemetry, all unchanged.

Revise: the review action's outputs carry `input_file` and `context_files`; the revise dispatch on the one-shot route reads both and embeds them (D4). On the session route, and for a one-shot provider that reads files, the prompt is byte-identical to today's.

### State Management

No new stored state. `context_files` is one more key in the review action's outputs, which the run state already persists.

## Technical Decisions

### D1 — Groups are a fixed mapping expanded by the two readers of `allowed_tools`
Status: decided

- `ToolGroup` is a `StrEnum`: `read`, `write`, `shell`. `TOOL_GROUPS` maps `read` to `read_file`, `list_files`, `grep`; `write` to `write_file`; `shell` to `bash`. It lives in `tools/builtin/_shared.py` beside the name constants and is the one definition of these sets: `READ_TOOL_NAMES` becomes `frozenset(TOOL_GROUPS[ToolGroup.READ])` and `DEFAULT_WRITE_STEP_TOOLS` becomes the three groups joined. The default set's members are unchanged; its order becomes `read_file, list_files, grep, write_file, bash`. The non-SDK write-step system prompt lists its tools in `DEFAULT_WRITE_STEP_TOOLS` order (`tools/guidance.py`), so its tool line changes to the new order; a test pins it.
- `expand_tool_names(declared)` replaces each group name with its members, keeps other entries as they are, removes duplicates and keeps first-seen order. An entry that is neither a group nor a tool is left for `validate_allowed_tools` to reject with the existing error.
- Expansion runs in exactly two functions: `validate_allowed_tools` (every step type's load-time check, including the dispatch validation `loop.resolve` runs) and `resolve_allowed_tools` (the one runtime reader dispatch, review and summary share). The stored step config keeps what the author wrote.
- The other readers of the raw config (`isolation_validation.py`, `classification.py`) only compare against `[]`, and a group never expands to an empty list, so they need no change.
- A group name is shorthand for canonical names, not a second vocabulary: no provider, template, telemetry record or `AgentConfig` ever holds one. The architecture's Allowlist principle is amended to say so.
- Rejected: expanding where YAML becomes a `StepConfig`. `loop.resolve` builds its dispatch config outside that path.
- Rejected: user-defined groups in config. Nothing needs them.

### D2 — Group names and tool names share one namespace
Status: decided

A group name must not equal a registered tool name. A test asserts the two sets are disjoint. No runtime check: both sets are fixed in source.

### D3 — `sq tools` is one read-only command
Status: decided

`sq tools` prints two tables: groups with their members, then every registered tool with its group (blank for `cf_*` tools) and the first line of its descriptor's description. No subcommands and no `--json`; nothing consumes it. Registered as `app.command("tools")`. Tested in a new `tests/cli/test_tools_command.py`; documented in `docs/COMMANDS.md`.

### D4 — The revise prompt embeds its documents for a one-shot provider that cannot read files
Status: decided

- A persistent session still holds the design conversation; a one-shot agent holds nothing. `_dispatch_via_agent` resolves the provider the way `tool_isolation_failure` does (`get_profile(profile_name).provider`, `ensure_provider_loaded`, then `get_provider(...).capabilities`) and passes `embed_files=not capabilities.can_read_files` to `_resolve_prompt`, which passes it to `_resolve_feedback_prompt`. The session route passes nothing.
- When `embed_files` is true and the review named at least one file to revise, the prompt gains the full text of each such file, then each context file from the review (D6) that is not itself a file under revision. A review with no input file (a code review) leaves the prompt unchanged.
- This is deliberately not the review path's rule. `review/tool_support.py::should_inject_file_bodies` injects only when the model has no `read_file` tool. A revise always needs these documents, reading them costs loop turns, and the plan entry asks for the prompt to be self-contained with or without tools.
- The documents are the ones `cf build --embed` gives the design step: the artifact's architecture and slice plan, plus the file itself. `cf build` is not called, because in a batch item its output is the "create the design" prompt (195 D8).
- Each embedded file is read the way `dispatch_io._read_prompt_file` reads a prompt file: anything that is not a regular file (missing, a directory, a FIFO) is refused, the bytes are decoded as UTF-8, and an `OSError` or `UnicodeDecodeError` becomes the step's error naming the path. The shared check lives in one helper in `pipeline/actions/dispatch_io.py`.
- Embedded files are wrapped in `--- BEGIN FILE: <path> ---` / `--- END FILE: <path> ---` lines. Markdown fences are not used because the documents contain fences.
- No size cap on the embedded text. Document reviews already inject `input` and `against` in full (#382); these are the same documents.
- History budget. The architecture bounds the agentic loop's accumulated history at `agent.max_history_chars` (default 1,000,000 characters). The embedded prompt is the first message of that history and counts against it. Past the limit the loop tells the model to finalize and offers no more tools (architecture, Token-budget (b)); the check runs after a tool round, so an over-budget first message still gets one round; the step's result is then whatever the existing outcome check gives. This slice does not change the guard or that check.

### D5 — The pipelines declare no `allowed_tools`
Status: decided

The plan entry, as written on 20260927, had (c) declare tool groups on the dispatching steps of `slices-plan` and `tasks-plan`. The entry was revised on 20261210 with this design, because two later changes make that wrong:
- `_dispatch_via_session` fails any step that declares a non-empty `allowed_tools`, because a session's tools are fixed at connect time. Declaring tools on these steps would break both pipelines on their default SDK models.
- Commit `d2de17d7` gives a phase step and a revise step `DEFAULT_WRITE_STEP_TOOLS` on any provider with `runs_squadron_tools` when the step declares none.

So the YAML stays as it is, and a test pins it: neither pipeline declares `allowed_tools` on any step. The architecture said there is no tools-by-default path; it is amended to record the write-step default that `d2de17d7` shipped. This slice relies on that default and does not change it.

### D6 — The review action records its context files
Status: decided

- For a review that was resolved from a slice and has an `input` file, the review action writes `ReviewOutputKey.CONTEXT_FILES`: project-relative paths, in order, without duplicates or empty entries: the review's `against` input, `slice_info["arch_file"]`, then `slice_info["slice_plan_file"]` when present. For a slice review that is the architecture and the slice plan; for a tasks review, the slice design, the architecture and the slice plan. A judge review resolved from a slice with an `input` (`judge.slice-vs-arch`, `judge.tasks-vs-slice`) writes the key too, since `judge-cycle` revises on it and needs the same parent documents. Reviews with an explicit `input`, code reviews and `plan`-scoped reviews do not.
- `SliceInfo` gains `slice_plan_file: NotRequired[str]`. `resolve_slice_info` sets it from the `get_project()` result it already holds, through the stem-to-path helper, and omits it when the stem is empty. The review action makes no extra Context Forge call, and code that builds a `SliceInfo` by hand (`cli/commands/review.py::_arch_slice_info`, tests that patch `resolve_slice_info`) needs no change.
- Context Forge reports the slice plan as a bare stem. That rule is written twice today (`get_project()` for `fileArch`, `commit_plan.py` for the slice plan), and the two copies differ; they become one helper in `integrations/context_forge.py` that all three uses call. Its rule: a value containing `/` is a project-relative path and is returned unchanged; any other non-empty value becomes `ARCHITECTURE_DIR/<value>`, with `.md` appended when missing; an empty value returns empty. For bare stems (what Context Forge reports) and for a full path such as `custom/path/arch.md`, both sites keep today's results. Three forms change, and tests pin the new results: a bare `X.md` `fileArch` gains the architecture directory; a slice plan value containing `/` is no longer prefixed; a `fileArch` or slice plan value containing `/` without `.md` (`a/b`) is returned unchanged instead of `ARCHITECTURE_DIR/a/b.md`.
- A split tasks review: `review_fold._outputs` writes the key once, from the first part's list.
- Tests that pin a review's exact outputs gain the key, starting with `tests/pipeline/actions/test_review_action_single_file.py`.
- Rejected: having dispatch ask Context Forge at revise time. The revise step carries no `slice` parameter, and the review has already resolved these paths.

### D7 — Acceptance is one live run made by hand
Status: decided

The plan asks for one small live run, not a suite test. It is the last step of the Verification Walkthrough, run from a normal shell so it uses the user's own model aliases and credentials. It creates a scratch git repository and registers it as a project in the user's Context Forge project registry (`cf init`), and an exit trap removes that entry with `cf project rm <name> --yes`, the form `replay/sandbox.py` uses, and deletes the directory. The run passes when the design file is written, a revise round edits it in place, and the batch report shows passed/accepted/flagged counts. If the first review passes there is no revise round and the run proves nothing about (b): it is repeated, not counted. The output goes in the DEVLOG.

## Implementation Details

### API Contracts

One-shot revise prompt when embedding, in order: explicit prompt if any; findings block with `REVISE_GUIDANCE`; the "Revise ... in place" line; then

```
The content to revise and the documents it was written from follow.

--- BEGIN FILE: <input path> ---
...
--- END FILE: <input path> ---
--- BEGIN FILE: <context path> ---
...
```

`sq tools` output shape:

```
Groups
  read    read_file, list_files, grep
  write   write_file
  shell   bash

Tools
  read_file    read    <first line of description>
  ...
  cf_set_phase         <first line of description>
```

## Integration Points

### Provides to Other Slices
Nothing planned depends on this slice.

### Consumes from Other Slices
- 195: `feedback: review` and the batch report. 263/266/267: step tools, the capability gate, name translation. All used as they are.
- A model whose alias sets `tool_use = false` fails a write-required step before any request is sent. That is the existing behavior and stays.

## Success Criteria

### Functional Requirements
- `allowed_tools: [read, write]` on a dispatch, phase, review or summary step, and in a loop's `resolve` block, behaves exactly as the four concrete names do.
- An unknown name fails validation with a message listing registered tools and groups.
- `sq tools` lists the three groups with members and every registered tool with a one-line description.
- A one-shot `feedback: review` dispatch on a provider that cannot read files sends a prompt containing the full text of the file under revision, the architecture document and the slice plan.
- The same dispatch on the session route sends today's prompt unchanged.
- `slices-plan` and `tasks-plan` validate with `{model}` resolved to a non-SDK alias. `sq run <pipeline> --validate` ignores `-p` (`cli/commands/run.py` calls `validate_pipeline(definition)` with no params) and validation skips a model value containing `{`, and `validate_pipeline` does not read the steps inside an `each` body, so the proof is a unit test that flattens the pipeline through each container's `inner_steps()`, resolves `{model}` with `pipeline/executor.py::resolve_placeholders` on every step config, and runs `validate_pipeline(..., strict=True)` on the result. A bad alias is the control: it must be reported by all three producer steps.
- The live run (D7) passes once and its output is recorded in the DEVLOG.

### Technical Requirements
- `ruff format`, `ruff check`, `pyright` with zero errors.
- Unit tests for each line under Test Cases.
- `docs/PIPELINES.md` documents groups; `docs/COMMANDS.md` documents `sq tools`; the `example.yaml` comment mentions groups; CHANGELOG has an entry.

### Integration Requirements
- The full suite passes. Mechanical updates to existing tests (a changed signature, a moved name, a pinned set, count, order or text) are made where the change is made; only tests that pin a review's exact outputs (D6) change what they assert.
- `slices-plan` and `tasks-plan` run unchanged on their default SDK models.

### Verification Walkthrough

Run on 20261210 from the squadron checkout, with `uv run sq` so the checkout's code is what runs.

1. List the vocabulary:
   ```bash
   uv run sq tools
   ```
   Output starts as below. Every registered tool follows, each with its group (blank for the `cf_*` tools) and the first line of its description.
   ```
   Groups
     read   read_file, list_files, grep
     write  write_file
     shell  bash

   Tools
     bash                shell  Run a shell command in the working directory. ...
     read_file           read   Read a UTF-8 text file from the working directory. ...
   ```

2. Groups load and expand:
   ```bash
   D="$(mktemp -d)"
   cat > "$D/scratch.yaml" <<'YAML'
   name: s268-scratch
   description: scratch
   params:
     model: kimi3
   steps:
     - dispatch:
         name: work
         model: "{model}"
         prompt: hello
         allowed_tools: [read, write]
   YAML
   uv run sq run "$D/scratch.yaml" --validate          # Pipeline 'scratch' is valid.  (exit 0)
   sed 's/\[read, write\]/[reed, write]/' "$D/scratch.yaml" > "$D/bad.yaml"
   uv run sq run "$D/bad.yaml" --validate              # exit 1
   rm -rf "$D"
   ```
   The second command prints `allowed_tools: Tool 'reed' is not registered.`, then the registered tools and `groups: ['read', 'shell', 'write']`.

3. Smoke check that both plan pipelines still load and validate:
   ```bash
   uv run sq run slices-plan 260 -p model=kimi3 --validate   # Pipeline 'slices-plan' is valid.
   uv run sq run tasks-plan 260 -p model=kimi3 --validate    # Pipeline 'tasks-plan' is valid.
   ```
   Both also pass without `-p`. Caveat: `--validate` ignores `-p` and does not check model aliases or review templates inside an `each` body (#414), so this does not test the model. The proof is the unit tests:
   ```bash
   uv run pytest tests/pipeline/test_builtin_pipelines.py -q -k plan_pipeline
   ```

4. Live acceptance (D7). Spends on OpenRouter (`kimi3`) and Claude (`review-model` defaults to `haiku-xhigh`, an SDK alias). Run it from the checkout as one `bash` script:
   ```bash
   set -eo pipefail
   REPO="$(pwd)"                      # this squadron checkout
   SQ="uv run --project $REPO sq"
   LOG="$(mktemp /tmp/s268-live-log.XXXXXX)"; echo "LOG=$LOG"
   SCRATCH="$(mktemp -d)"
   trap 'cf project rm sq-268-scratch --yes; rm -rf "$SCRATCH"' EXIT
   cd "$SCRATCH"
   git init -q -b main

   echo "== sq tools" | tee -a "$LOG"
   tools_out="$($SQ tools)"
   echo "$tools_out" | tee -a "$LOG"
   for group in read write shell; do
     grep -qE "^  $group +" <<<"$tools_out" || { echo "missing group $group"; exit 1; }
   done

   cf init --name sq-268-scratch --no-ide
   test -d project-documents/ai-project-guide/ || { echo "guide missing"; exit 1; }

   ARCH=project-documents/user/architecture
   mkdir -p "$ARCH"
   cat > "$ARCH/900-arch.scratch.md" <<'EOF'
   ---
   docType: architecture
   archIndex: 900
   component: text-stats
   project: sq-268-scratch
   dateCreated: 20261210
   dateUpdated: 20261210
   status: in_progress
   ---

   # Architecture: Text Statistics CLI

   ## Overview
   A small command-line tool, `textstats`, that reports statistics about one UTF-8 text file.
   Python 3.12, standard library only.

   ## Design Goals
   - Counting is a pure function over a string; file reading and printing stay in the CLI layer.
   - Failures are explicit: a missing file, a directory, or invalid UTF-8 exits non-zero with a
     message naming the path. No partial output.
   - Large inputs must not be a surprise: the tool states its maximum input size and refuses more.

   ## Components
   - `textstats.counting`: the pure counting function and its result type.
   - `textstats.cli`: argument parsing, file reading, output, exit codes.
   EOF

   cat > "$ARCH/900-slices.scratch.md" <<'EOF'
   ---
   docType: slice-plan
   parent: 900-arch.scratch.md
   project: sq-268-scratch
   dateCreated: 20261210
   dateUpdated: 20261210
   status: in_progress
   ---

   # Slice Plan: Text Statistics CLI

   ## Parent Document
   `900-arch.scratch.md` — Architecture: Text Statistics CLI

   ## Feature Slices (in implementation order)

   1. [ ] **(901) Line, word and character counts** — `textstats FILE` prints the number of lines, words and characters in the file, as aligned text or, with `--json`, as one JSON object. Dependencies: none. Risk: Low. Effort: 1/5
   EOF

   git add -A
   git commit -qm "chore: scratch project"

   echo "== cf list slices 900" | tee -a "$LOG"
   cf list slices 900 --json | tee -a "$LOG"

   echo "== sq run slices-plan 900 -p model=kimi3 -v" | tee -a "$LOG"
   status=0
   $SQ run slices-plan 900 -p model=kimi3 -v 2>&1 | tee -a "$LOG" || status=$?
   echo "== sq run exit $status" | tee -a "$LOG"

   echo "== git log (slices)" | tee -a "$LOG"
   git -C "$SCRATCH" log --all --oneline --stat -- project-documents/user/slices | tee -a "$LOG"
   ```
   Expect the design written under `project-documents/user/slices/`, a revise commit that changes it, and a batch line `slices-plan slices: 1 items — ...` with passed/accepted/flagged counts. The 20261210 run (`run-20261210-slices-plan-0ca2c6f9`) gave `0 passed, 1 accepted, 0 flagged, 0 not_run`.

   Caveats:
   - It took about 35 minutes; each `haiku-xhigh` review took several. Give the shell that long.
   - The loop squashes its commits when it ends. `git log --all` also walks `refs/squadron/pre-collapse/`, which keeps the revise commits. (The 20261210 run logged without `--all`; its revise commit was read from the scratch repository mid-run.)
   - If the first review passes there is no revise round; run again.
   - `git init -b main` is required: planning commits are refused off the target, which is `main` when `git.integration_branch` is unset.
   - The full `cf init` is needed, not `--lite`, which skips the guides that phase 4's `cf build` prompt reads.
   - A WARNING `... is not a file; its blob will not be stamped` can appear when the model writes `parent:` without the `project-documents/` prefix. It affects only that metadata stamp.
   - The trap removes the project entry and the directory when the script ends or is interrupted. If the shell is killed outright, run `cf project rm sq-268-scratch --yes` and delete the directory by hand.

### Test Cases
- `[read, read_file]` → `read_file, list_files, grep`, no duplicate.
- `[shell, read]` → `bash, read_file, list_files, grep`, declared order kept.
- `allowed_tools: []` → stays `[]`; the no-tools isolation checks still fire.
- `allowed_tools: read` (not a list) → the existing "must be a list" error.
- A group in a loop's `resolve` block → validates, and the resolve dispatch receives the concrete names.
- An unknown name in a loop's `resolve` block → validation error naming it.
- A group on a step that resolves to the SDK session → the existing "declares 'allowed_tools'" failure.
- A group on a one-shot SDK dispatch step → translated to Claude tool names.
- Group names and registered tool names → disjoint.
- `DEFAULT_WRITE_STEP_TOOLS` → the same five tools as before this slice.
- `sq tools` → output names each group with its members and every name in `list_tools()`.
- `sq tools`, a tool whose description spans several lines → only the first line is shown.
- One-shot revise, `can_read_files` true → prompt identical to the session route's.
- One-shot revise, review has no `context_files` key → file under revision embedded, no parent documents, WARNING logged.
- One-shot revise, the file under revision is missing → step fails with a `DispatchFeedbackError` message naming the path.
- One-shot revise, a context file is missing → same failure, naming that path.
- One-shot revise, an embedded path is absolute or contains `..` → the step fails naming the path, before any model call (the `path_error` check prompt files get).
- One-shot revise on a provider not yet loaded in this process → capabilities are read without a `KeyError`.
- Split tasks review, two part files → folded result carries `context_files`; both parts embedded, context files embedded once.
- `against` equals the architecture file → listed once in `context_files`.
- Slice plan stem from Context Forge with and without `.md` → one path under the architecture directory, existing on disk.
- Empty slice plan stem or empty architecture path → no such entry in `context_files`.
- `SliceInfo` built without `slice_plan_file` → `context_files` is `against` and the architecture.
- Review with an explicit `input` → no `context_files` key.
- One-shot revise after a code review (no input file) → prompt identical to today's, nothing embedded.
- Embedded prompt longer than `agent.max_history_chars` → the loop checks the budget after a tool round, not before the first turn (`providers/openai/agent.py`, the `budget_guard_fired` check), so the model gets one tool round, then the loop logs its budget WARNING and takes a final turn with no tools; the step result comes from the existing outcome check.
- Loop `resolve` step on the one-shot route → explicit prompt first, then findings, then the embedded block.
- An embedded document containing a line that looks like `--- END FILE: ... ---` → embedded verbatim; the prompt is still built.
- `slices-plan.yaml` and `tasks-plan.yaml` → no step at any depth (`each`, `loop`, `resolve`, a phase step's `review`) declares `allowed_tools`.

## Risk Assessment

### Technical Risks
- Live model quality. A non-SDK model may write a weak design or fail to revise in place; only the live run shows it.
- Prompt size. Embedding three documents into a revise prompt can exceed a small context window.

### Mitigation Strategies
- The live run is the acceptance test. A flagged item is a result to report with the run's log, not a reason to change the design.
- A context-length error from the provider already fails the step with the provider's message; the user picks a larger model.

## Implementation Notes

### Development Approach
1. `TOOL_GROUPS`, `tools/groups.py`, expansion in the two readers, validation message, tests.
2. `sq tools`, its test, docs.
3. Stem-to-path helper, `SliceInfo.slice_plan_file`, `CONTEXT_FILES`, fold, reader, tests.
4. `revise_context.py`, `embed_files` parameter, feedback prompt, tests.
5. Pipeline pin tests and `--validate` tests for both pipelines.
6. Live run; record the result.

Relative effort: 3/5.

### Special Considerations
- The live run needs an OpenRouter credential and Claude credentials (the default reviewer is an SDK alias) and spends a small amount.
- Embedded documents are project files the model could already read with its tools; embedding exposes nothing new.
