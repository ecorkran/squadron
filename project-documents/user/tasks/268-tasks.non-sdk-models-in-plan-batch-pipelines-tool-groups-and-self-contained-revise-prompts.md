---
docType: tasks
slice: non-sdk-models-in-plan-batch-pipelines-tool-groups-and-self-contained-revise-prompts
project: squadron
lld: user/slices/268-slice.non-sdk-models-in-plan-batch-pipelines-tool-groups-and-self-contained-revise-prompts.md
dependencies:
- 195
- 263
- 267
projectState: Slices 195, 263, 266 and 267 are implemented (step allowed_tools with
  load-time validation, the capability gate, SDK name translation). Write steps get
  DEFAULT_WRITE_STEP_TOOLS on squadron-tools providers (commit d2de17d7). Slice 268
  design written and reviewed (CONCERNS, resolved). Version 0.25.5. main is the target
  unless cf config get git.integration_branch says otherwise.
dateCreated: 20261210
dateUpdated: 20261210
status: in_progress
turns: 67
promptTokens: 6807915
cachedTokens: 6652281
cacheWriteTokens: 155502
completionTokens: 46155
durationSeconds: 484.4
costUsd: 3.498472
usageRounds: 2
pricedRounds: 2
usageByModel:
  claude-opus-5-5:
    rounds: 2
    costUsd: 3.4984715000000004
    completionTokens: 46155
revision_number: 1
---

## Context Summary
- Working on slice 268: a non-SDK model can produce in `slices-plan` and `tasks-plan` with no YAML edit. Design: `user/slices/268-slice.non-sdk-models-in-plan-batch-pipelines-tool-groups-and-self-contained-revise-prompts.md`; its D-numbers (D1–D7) are cited and not repeated here.
- Delivers: tool groups `read`/`write`/`shell` in a step's `allowed_tools` (D1, D2); `sq tools` (D3); the review action records `context_files` (D6); a one-shot revise on a provider that cannot read files embeds the file under revision and its parent documents (D4); tests pinning that both plan pipelines declare no `allowed_tools` and validate with a non-SDK model (D5); one live run (D7).
- Order: design corrections and branch (Task 1); groups (Tasks 2–5); `sq tools` (Tasks 6–7); stem-to-path helper (Tasks 8–9); `slice_plan_file` and `context_files` (Tasks 10–13); revise embedding (Tasks 14–17); pipeline pins (Task 18); docs (Task 19); validation (Task 20); live run (Task 21).
- Paths: source paths are relative to `src/squadron/`. Test, doc and data paths are relative to the repository root.
- Shared names, each defined once and imported, never compared as literals: `ToolGroup` and `TOOL_GROUPS` (`tools/builtin/_shared.py`); `ReviewOutputKey.CONTEXT_FILES` (`pipeline/actions/review_outputs.py`); the stem-to-path helper (`integrations/context_forge.py`); the `--- BEGIN FILE: ` / `--- END FILE: ` markers (`pipeline/actions/revise_context.py`).
- Existing tests follow one rule. Mechanical updates (a changed signature, a moved name, a pinned set, count, order or text) are made in the task that makes the change. A test may change what it asserts only where a named decision reverses the behavior it pins; the implementer notes each such test under its task. Known examples are named in tasks; they are not complete lists. The design expects only tests that pin a review's exact outputs (D6) to change what they assert.
- Failure modes (review rule): each new I/O path has a test asserting an observable signal: a missing or unreadable embedded document fails the step with an error naming the path, logged at WARNING by dispatch's existing handler; a review with no `context_files` key logs a WARNING.
- Staging: at each commit marker, stage only the files the task names (`git add <path>`), never `git add -A` or `git add .`. The working tree may hold unrelated uncommitted edits, for example in `260-arch.non-sdk-agent-tool-use-openai-compatible-agentic-loop.md` (Task 19 edits it) and `DEVLOG.md` (Task 21 edits it). Stage only this slice's hunks of such a file without prompting: write them to a patch (`git diff -U0 -- <file>`, keeping only this slice's hunks) and run `git apply --cached --unidiff-zero <patch>`; leave the rest unstaged.
- Gates before every commit: `ruff format`, `ruff check`, `pyright` (zero errors) and the touched area's tests. No unit test calls a model. Task 21 makes one pre-authorized live run on `kimi3` (small spend). Nothing here pushes or merges. Effort 3/5. Next planned slice: none depends on this one.

## Tasks

### Task 1: Branch and design corrections
- [x] Read the target with `cf config get git.integration_branch` (its value, or `main` when empty). Check out `268-slice.non-sdk-models-in-plan-batch-pipelines-tool-groups-and-self-contained-revise-prompts`, creating it from the target if it does not exist
- [x] Edit the slice design so it states each correction below (found while checking this plan against the code). These bullets are the spec; afterwards the design holds them
  - **D6, stem-to-path rule.** The two existing copies differ. `get_project()` keeps a `fileArch` value ending in `.md` exactly as given (`tests/integrations/test_context_forge.py::test_get_project_arch_already_has_md` pins `custom/path/arch.md`); `commit_plan.py` puts a slice plan value ending in `.md` under `ARCHITECTURE_DIR`. The one helper's rule: a value containing `/` is a project-relative path and is returned unchanged; any other non-empty value becomes `ARCHITECTURE_DIR/<value>`, with `.md` appended when missing; an empty value returns empty. Replace D6's "a value already ending in `.md` kept as given" with this rule. Context Forge reports bare stems (every fixture uses one, e.g. `tests/pipeline/commit_fixtures.py`), and for bare stems and the pinned `custom/path/arch.md` both sites keep today's results. Three forms change, and Task 9 pins the new results: a bare `X.md` `fileArch` gains the architecture directory; a slice plan value containing `/` is no longer prefixed; a `fileArch` or slice plan value containing `/` without `.md` (`a/b`) is returned unchanged instead of `ARCHITECTURE_DIR/a/b.md`
  - **Integration Requirements.** Replace "The only existing tests edited are those that pin a review's exact outputs (D6)" with the task file's rule: mechanical updates (signature, moved name, pinned set, count, order or text) are made where the change is made; only tests that pin a review's exact outputs (D6) change what they assert
  - **Verification step 4 and Special Considerations.** The script uses `git init -q -b main`, because planning commits are refused off the target, which is `main` when `git.integration_branch` is unset. The run needs Claude credentials as well as OpenRouter: `review-model` defaults to `haiku-xhigh`, an SDK alias. The script runs this checkout's `sq` as `uv run --project "$REPO" sq` (`$REPO` set before the `cd`), and its first command, `$SQ tools`, must list the three groups, so the run tests this slice's code and not an older install. It keeps the full `cf init --name sq-268-scratch --no-ide`, not the replay harness's `--lite`, because `--lite` skips the guides that phase 4's `cf build` prompt reads; the replay sandbox registers a clone that already has them
  - **D6, judge reviews.** Replace "Any other review does not write the key" with: a judge review resolved from a slice with an `input` (`judge.slice-vs-arch`, `judge.tasks-vs-slice`) writes the key too, since `judge-cycle` revises on it and needs the same parent documents; reviews with an explicit `input`, code reviews and `plan`-scoped reviews do not
  - **D1, default order.** Add that the non-SDK write-step system prompt lists its tools in `DEFAULT_WRITE_STEP_TOOLS` order (`tools/guidance.py`), so its tool line changes to the new order; a test pins it (Task 3)
  - **Success Criteria and Verification step 3.** `sq run <pipeline> --validate` ignores `-p` (`cli/commands/run.py`, the `--validate` branch calls `validate_pipeline(definition)` with no params), and validation skips any model value containing `{`. So the CLI command passes without testing the model. The proof is a unit test that resolves `{model}` to a non-SDK alias with `pipeline/executor.py::resolve_placeholders` on every step config and runs `validate_pipeline(..., strict=True)` (Task 18). Walkthrough step 3 stays as a smoke check and says so
  - **D4, reading embedded files.** Each embedded file is read the way `dispatch_io._read_prompt_file` reads a prompt file: refuse anything that is not a regular file (missing, directory, FIFO), read bytes, decode UTF-8, and turn `OSError` or `UnicodeDecodeError` into the step's error naming the path. The shared check moves into one helper in `pipeline/actions/dispatch_io.py`
  - **Test Cases, history budget.** The loop checks the budget after a tool round, not before the first turn (`providers/openai/agent.py`, the `budget_guard_fired` check). An over-budget embedded prompt therefore gets one tool round, then the WARNING and a final turn with no tools
- [x] Success: the design states every correction above; `cf validate design` still passes on the file

**Commit**: `docs: correct slice 268 design against the code`

### Task 2: Tool group definitions and expansion (D1, D2)
- [x] In `tools/builtin/_shared.py`, beside the name constants, add `ToolGroup(StrEnum)` with `READ = "read"`, `WRITE = "write"`, `SHELL = "shell"`, and `TOOL_GROUPS: Mapping[ToolGroup, tuple[str, ...]]`: `READ` → `READ_FILE_NAME, LIST_FILES_NAME, GREP_NAME`; `WRITE` → `WRITE_FILE_NAME`; `SHELL` → `BASH_NAME`
  - [x] Rebuild `READ_TOOL_NAMES` as `frozenset(TOOL_GROUPS[ToolGroup.READ])`, `WRITE_TOOL_NAMES` as the members of `WRITE` and `SHELL` in one frozenset (its users, `providers/openai/agent.py` and `pipeline/actions/dispatch_outcome.py`, are unchanged, as is `READ_TOOL_NAMES`'s user `providers/codex/agent.py`), and `DEFAULT_WRITE_STEP_TOOLS` as the members of `READ`, `WRITE`, `SHELL` joined in that order (a tuple). Its order becomes `read_file, list_files, grep, write_file, bash`; members unchanged. Keep the existing comments' meaning
  - [x] Export `ToolGroup` and `TOOL_GROUPS` from `tools/builtin/__init__.py` (import list and `__all__`)
- [x] Create `tools/groups.py` with:
  - [x] `expand_tool_names(declared: Sequence[str]) -> list[str]`: each entry that is a `ToolGroup` value is replaced by its members; any other entry is kept as is (validation rejects unknown names later); duplicates removed, first-seen order kept
  - [x] `group_of(tool_name: str) -> ToolGroup | None`, the reverse lookup `sq tools` needs
  - [x] Module docstring: a group is shorthand for canonical names and never reaches a provider, template, telemetry record or `AgentConfig`
- [x] Success: `pyright` clean; `from squadron.tools.groups import expand_tool_names` works without a circular import (`groups.py` imports from `tools.builtin`, never the reverse)

### Task 3: Tests for group definitions
- [x] New `tests/tools/test_groups.py`:
  - [x] `[read, read_file]` → `read_file, list_files, grep`, no duplicate
  - [x] `[shell, read]` → `bash, read_file, list_files, grep`, declared order kept
  - [x] `[]` → `[]`; an unknown entry passes through unchanged
  - [x] Group names and `tools.list_tools()` are disjoint (D2)
  - [x] `set(DEFAULT_WRITE_STEP_TOOLS)` equals the five tools `read_file, write_file, list_files, grep, bash`, length 5; the tuple's order is `read_file, list_files, grep, write_file, bash`, and the guidance prompt `compose_system_prompt` builds for it lists the tools in that order
  - [x] `group_of` returns the group for each member and `None` for a `cf_*` tool
- [x] Mechanical updates in this task: any test pinning the old order of `DEFAULT_WRITE_STEP_TOOLS` (`tests/pipeline/actions/test_dispatch_outcome_wiring.py` compares with `list(DEFAULT_WRITE_STEP_TOOLS)` and needs no change)
- [x] Success: `pytest tests/tools -q` passes

### Task 4: Expand groups in the two readers of `allowed_tools` (D1)
- [x] `pipeline/steps/utils.py::validate_allowed_tools`: after collecting string entries and importing `squadron.tools`, check `expand_tool_names(names)` against `tools.list_tools()`. The "not registered" message lists registered tools and the group names (`sorted(ToolGroup)` values). Non-list and non-string errors unchanged
- [x] `pipeline/actions/tool_support.py::resolve_allowed_tools`: after the existing type check, return `expand_tool_names(raw)`. `None` stays `None`; `[]` stays `[]`. Update its docstring: names are expanded, not re-validated
- [x] Do not touch `isolation_validation.py` or `classification.py`: they compare the raw value with `[]`, and a group never expands to empty (D1)
- [x] Success: `pyright` clean; a step with `allowed_tools: [read, write]` passes `sq run <file> --validate`

### Task 5: Tests for groups in validation and at runtime
- [x] In `tests/pipeline/steps/test_allowed_tools_validation.py`:
  - [x] `[read, write]` validates on a dispatch, phase, review and summary step
  - [x] `allowed_tools: read` (not a list) → the existing "must be a list" error
  - [x] `allowed_tools: []` validates; the no-tools isolation check (`isolation_validation.py`) still fires on a dispatch step whose named model cannot be isolated
  - [x] Unknown name `reed` → one error naming `reed`, listing registered tools and `read`, `write`, `shell`
  - [x] Loop `resolve` block: a group validates; an unknown name fails naming it (validated through the dispatch validator, `pipeline/steps/loop.py`)
- [x] Runtime, in the existing dispatch tests (`tests/pipeline/actions/test_dispatch_routing.py`, `test_dispatch_session.py`, `test_tool_isolation.py` as fits):
  - [x] `resolve_allowed_tools` returns concrete names for `[read, write]`, in expansion order
  - [x] A review step with `allowed_tools: [read]` passes `read_file, list_files, grep` to its review provider (`tests/pipeline/actions/test_review_action.py`; `review.py` reads it through `resolve_allowed_tools`); a summary step with `[read]` does the same (`tests/pipeline/actions/test_summary.py`). A phase step copies the raw value into its dispatch config (`pipeline/steps/phase.py`), so the dispatch cases cover it
  - [x] A loop `resolve` dispatch with a group receives the concrete names in its `AgentConfig.allowed_tools` (`pipeline/loop_resolve.py` copies the block)
  - [x] A group on a step that resolves to the SDK session → the existing "declares 'allowed_tools'" failure
  - [x] A group on a one-shot SDK dispatch → translated to Claude tool names (`providers/sdk/tool_names.py::translate_tool_names`)
- [x] Success: `pytest tests/pipeline tests/tools -q` passes

**Commit**: `feat: add read, write and shell tool groups for allowed_tools`

### Task 6: `sq tools` command (D3)
- [x] New `cli/commands/tools.py` with `tools()`. Import the registry functions by name (`from squadron.tools import list_tools, lookup`): a module-level `squadron.tools` bound as `tools` would be shadowed by `def tools()`. The command prints a `Groups` table (each `ToolGroup` value and its members, comma-joined) and a `Tools` table (every name in `list_tools()`, its `group_of` value or blank, and the first line of `lookup(name).description`). Shape as in the design's API Contracts. No options beyond `--help`
- [x] Register in `cli/app.py` as `app.command("tools")(tools)`, beside the other single commands
- [x] Success: `sq tools` prints both tables; `sq --help` lists `tools`

### Task 7: Tests for `sq tools`
- [x] New `tests/cli/test_tools_command.py` (CliRunner on `squadron.cli.app.app`):
  - [x] Exit 0; output names each group with its members and every name in `list_tools()`
  - [x] A tool whose description spans several lines shows only the first line (register a probe descriptor, snapshotting the registry and restoring it in a `finally`, as `tests/tools/test_registry.py` does)
- [x] Success: `pytest tests/cli/test_tools_command.py tests/cli/test_help.py -q` passes

**Commit**: `feat: add sq tools to list tool groups and registered tools`

### Task 8: One stem-to-path helper for Context Forge documents (D6)
- [x] In `integrations/context_forge.py`, beside `ARCHITECTURE_DIR`, add `architecture_doc_path(value: str) -> str` with the rule written into the design in Task 1 (`/` → unchanged; bare value → `ARCHITECTURE_DIR/<value>`, `.md` appended when missing; empty → empty)
- [x] `ContextForgeClient.get_project()` uses it for `fileArch` instead of its inline branch
- [x] `pipeline/commit_plan.py` (the slice plan block in the design/tasks candidate builder) uses it instead of its inline suffix logic; keep the empty-value guard and remove the `ARCHITECTURE_DIR` import that becomes unused
- [x] Success: no other copy of the rule remains (`grep -n 'endswith(".md")' integrations/context_forge.py pipeline/commit_plan.py` shows none for this purpose)

### Task 9: Tests for the helper
- [x] In `tests/integrations/test_context_forge.py`: bare stem → path under the architecture directory with `.md`; bare stem already ending in `.md` → same path, no doubled suffix; a value with `/` → unchanged; empty → empty. Pin the two forms whose result changes (Task 1): `get_project()` with a bare `fileArch` of `100-arch.x.md` → `ARCHITECTURE_DIR/100-arch.x.md`; the `commit_plan.py` slice plan candidate for a value `a/b.md` → `a/b.md` (in `tests/pipeline/test_commit_plan.py`); the helper on `a/b` → `a/b`. Existing `test_get_project_arch_path_resolution` and `test_get_project_arch_already_has_md` pass unchanged
- [x] `tests/pipeline/test_commit_plan.py` and `test_commit_plan_builder.py` pass unchanged (fixtures use `100-slices.plan-name`)
- [x] Success: `pytest tests/integrations tests/pipeline/test_commit_plan.py tests/pipeline/test_commit_plan_builder.py -q` passes

**Commit**: `refactor: share the Context Forge document path rule`

### Task 10: `SliceInfo.slice_plan_file` (D6)
- [x] In `review/persistence.py`, add `slice_plan_file: NotRequired[str]` to `SliceInfo`
- [x] `resolve_slice_info` sets it from `architecture_doc_path(str(project.slice_plan))` when that is non-empty, and omits the key otherwise. No extra Context Forge call: it uses the `get_project()` result already fetched
- [x] Hand-built `SliceInfo` values (`cli/commands/review.py::_arch_slice_info`, tests that patch `resolve_slice_info`) need no change
- [x] Success: `pyright` clean

### Task 11: Tests for `slice_plan_file`
- [x] In `tests/review/test_persistence.py` (stub cf client returning a `ProjectInfo`):
  - [x] `slice_plan` stem with and without `.md` → one path under the architecture directory; with a `tmp_path` project holding that file, the path exists on disk
  - [x] Empty `slice_plan` → no `slice_plan_file` key
- [x] Harness check: a test that reaches the real `resolve_slice_info` with a `MagicMock` cf client gets a `MagicMock` `slice_plan`, whose `str()` is a bogus non-empty stem. Find them with `grep -rln resolve_slice_info tests` and drop those that patch `resolve_slice_info` itself (`tests/pipeline/actions/test_review_action_single_file.py` patches it, so its outputs change only in Task 13). Where a remaining test asserts exact outputs or file paths, set `get_project().slice_plan` explicitly. This is a mechanical update
- [x] Success: `pytest tests/review tests/pipeline/actions -q` passes

### Task 12: Record `context_files` in the review action (D6)
- [x] `pipeline/actions/review_outputs.py`:
  - [x] Add `ReviewOutputKey.CONTEXT_FILES = "context_files"`
  - [x] Add `build_context_files(against: str | None, slice_info: SliceInfo) -> list[str]`: `against`, `slice_info["arch_file"]`, then `slice_info.get("slice_plan_file")`, empty and `None` entries dropped, duplicates removed, order kept
  - [x] Add reader `review_context_files(result: ActionResult) -> list[str] | None`: `None` when the key is absent, else the list via `_str_list`
- [x] `pipeline/actions/review.py::_part_result`: when `settings.slice_info` is not `None` and `"input" in inputs`, write `outputs[CONTEXT_FILES] = build_context_files(inputs.get("against"), settings.slice_info)`. A review with an explicit `input` has no `slice_info` (see `_review`), so it writes no key; nor does a code review or a `plan`-scoped review
- [x] `pipeline/actions/review_fold.py::_outputs`: when the first part has the key, write it once from `review_context_files(parts[0])`
- [x] Success: `pyright` clean; `review.py` gains only the call site

### Task 13: Tests for `context_files`
- [x] Review action tests (`tests/pipeline/actions/test_review_action_single_file.py`, `test_review_action.py`):
  - [x] Slice review → `context_files` is the architecture and the slice plan; tasks review → slice design, architecture, slice plan
  - [x] `against` equals the architecture file → listed once
  - [x] Empty architecture path or no `slice_plan_file` → that entry absent; `SliceInfo` without `slice_plan_file` → `against` and the architecture
  - [x] Explicit `input` → no `context_files` key; code review → no key
  - [x] Judge review resolved from a slice (`judge.slice-vs-arch`) → `context_files` written as for a slice review
- [x] Fold (`tests/pipeline/actions/test_review_action_parts.py`): two part files → folded result carries `context_files` once, from the first part
- [x] Reader: absent key → `None`; non-list value → `TypeError`
- [x] Tests that pin a review's exact outputs gain the key (D6 names this change); note each under this task
- [x] Success: `pytest tests/pipeline tests/review -q` passes
- Note: the only exact-output test whose assertion changed is `test_review_action_single_file.py` (D6)

**Commit**: `feat: record the parent documents of a reviewed file`

### Task 14: Shared regular-file reader and `revise_context.py` (D4)
- [x] In `pipeline/actions/dispatch_io.py`, extract the check-and-read body of `_read_prompt_file` into `read_regular_text(cwd: Path, relative: str, label: str) -> str`, which reads `cwd / relative` and names `relative` in its messages (never the joined path), raising a new `UnreadableFileError(ValueError)` whose message is `"<label> '<relative>' is not a regular file (missing, a directory or a pipe)"` or `"<label> '<relative>' cannot be read: <exc>"`. `_read_prompt_file` keeps its path check and turns `UnreadableFileError` into `DispatchInputError` with the same message text it produces today
- [x] New `pipeline/actions/revise_context.py`:
  - [x] Constants for the begin and end marker prefixes and the lead-in line `The file to revise and the documents it was written from follow.`
  - [x] `embedded_documents_block(input_files: Sequence[str], context_files: Sequence[str], cwd: Path) -> str`: each input file, then each context file not already an input file, each read with `read_regular_text(cwd, path, ...)` and wrapped in `--- BEGIN FILE: <path> ---` / `--- END FILE: <path> ---` lines, content verbatim. Lets `UnreadableFileError` propagate
  - [x] Module docstring: why this is not the review path's injection rule (D4) and why fences are not used
- [x] Success: `pyright` clean; existing `tests/pipeline/actions/test_dispatch_io.py` passes with no change to its message assertions

### Task 15: Tests for `revise_context.py`
- [x] New `tests/pipeline/actions/test_revise_context.py` (`tmp_path` project):
  - [x] Input file then context files, in order, each wrapped; a context file equal to an input file appears once
  - [x] A document containing a line like `--- END FILE: x ---` → embedded verbatim, block still built
  - [x] Missing input file, missing context file, a directory, and a non-UTF-8 file → `UnreadableFileError` naming the path
- [x] Success: `pytest tests/pipeline/actions/test_revise_context.py tests/pipeline/actions/test_dispatch_io.py -q` passes

### Task 16: Embed on the one-shot route (D4)
- [x] `pipeline/actions/dispatch.py`:
  - [x] Add a module-level `_provider_capabilities(provider_name: str) -> ProviderCapabilities` (`ensure_provider_loaded`, then `get_provider(...).capabilities`, through the names `dispatch.py` imports). `_one_shot` uses it for its `runs_squadron_tools` check and its later `capabilities` read, so the lookup is written once in this file
  - [x] `_resolve_prompt(context, *, embed_files: bool = False)` passes `embed_files` to `_resolve_feedback_prompt(context, explicit, *, embed_files: bool = False)`. The session route's call is unchanged
  - [x] `_dispatch_via_agent` computes `embed_files = not _provider_capabilities(get_profile(profile_name).provider).can_read_files`. Existing tests patch these on the dispatch module (`tests/pipeline/test_executor_loop_body.py::test_d3_failed_revise_dispatch_ends_the_loop_with_on_exhaust` patches `get_profile` and `ensure_provider_loaded` there), so they keep passing unchanged; a lookup through `tool_support.py`'s own imports would bypass those patches and fail that test with `KeyError`. Pass `embed_files` on (through `asyncio.to_thread` with a `functools.partial` or lambda)
  - [x] `_resolve_feedback_prompt`: when `embed_files` and `review_input_files(review)` is non-empty, append the lead-in line and `embedded_documents_block(input_files, context_files, Path(context.cwd))` after the "Revise ... in place" line. `context_files` is `review_context_files(review)`; when it is `None`, log a WARNING naming the step and embed the input files alone. Convert `UnreadableFileError` to `DispatchFeedbackError` with the same message, so `execute` fails the step as it does today
  - [x] No input file (a code review): prompt unchanged, nothing read
- [x] Success: `pyright` clean; on the session route and on SDK/Codex one-shot providers the prompt is byte-identical to today's

### Task 17: Tests for the embedded revise prompt
- [x] In `tests/pipeline/actions/test_dispatch.py` (existing `feedback: review` tests near the `_resolve_prompt` cases are the model) or a new `tests/pipeline/actions/test_dispatch_revise_embed.py`:
  - [x] One-shot, `can_read_files` false → explicit prompt, findings with `REVISE_GUIDANCE`, the "Revise ... in place" line, then the block containing the file, architecture and slice plan
  - [x] One-shot, `can_read_files` true → prompt identical to the session route's
  - [x] Session route → today's prompt
  - [x] Review with no `context_files` key → input file embedded, no parent documents, WARNING logged (`caplog`)
  - [x] Missing file under revision; missing context file → step result `success=False`, error names the path, and dispatch's handler logs it at WARNING (`caplog`)
  - [x] Provider not yet loaded in this process → capabilities read through `ensure_provider_loaded`, no `KeyError`
  - [x] Code-review revise (no input file) → prompt identical to today's
  - [x] Loop `resolve` dispatch on the one-shot route → explicit prompt first, then findings, then the block
  - [x] Split tasks review → both parts embedded, context files once
- [x] History budget, in `tests/providers/openai/test_tool_result_cap.py`: a first user message longer than `max_history_chars`, a model that makes one tool call → the budget WARNING is logged, the finalize notice is added, and the next request offers no tools; the result is what the existing outcome check gives
- [x] Success: `pytest tests/pipeline/actions tests/providers/openai -q` passes
- Mechanical update: three `test_dispatch.py` profile tests pinned `get_profile` to one call; it is now two (the capability read, then the dispatch).

**Commit**: `feat: embed revise documents for providers that cannot read files`

### Task 18: Plan pipeline pins (D5)
- [x] In `tests/pipeline/test_builtin_pipelines.py`:
  - [x] For `slices-plan` and `tasks-plan`, walk every step at every depth (an `each` body, a `loop` body, a loop's `resolve` block, a phase step's `review` dict) and assert none declares `allowed_tools`. The walker must recurse; a top-level check alone is not enough
  - [x] For both, resolve `{model}` to a shipped non-SDK alias (`kimi3`) on every step config with `pipeline/executor.py::resolve_placeholders`, and assert `validate_pipeline(definition, strict=True, cwd=".") == []`
- [x] Success: `pytest tests/pipeline/test_builtin_pipelines.py -q` passes; no YAML changed
- Decided: `validate_pipeline` does not read an `each` body (it accepts any alias there), so the producer test validates the flattened steps from each container's `inner_steps()`, with a bad-alias control; the design's Test Cases and walkthrough step 3 say so

**Commit**: `test: pin plan pipelines to no allowed_tools and a non-SDK producer`

### Task 19: Documentation and CHANGELOG
- [x] `docs/PIPELINES.md`, next to the `allowed_tools: []` bullet: the three groups and their members, that groups and names mix in one list, that review templates keep concrete names, and a pointer to `sq tools`
- [x] `docs/COMMANDS.md`: a `## tools` section with usage and the output shape
- [x] `src/squadron/data/pipelines/example.yaml`: the `allowed_tools` comment mentions `read`, `write`, `shell` and `sq tools`
- [x] `user/architecture/260-arch.non-sdk-agent-tool-use-openai-compatible-agentic-loop.md`: confirm the amendments named in D1 and D5 are present (Allowlist principle; write-step default tools); add them if not
- [x] `CHANGELOG.md` under `[Unreleased]`, `### Added`: tool groups and `sq tools`; one-shot revises on providers that cannot read files get the file and its parent documents in the prompt
- [x] Success: the example pipeline still validates (`tests/pipeline/test_builtin_pipelines.py`)

**Commit**: `docs: document tool groups, sq tools and self-contained revise prompts`

### Task 20: Full validation
- [x] `ruff format`, `ruff check`, `pyright` (zero errors), full `pytest -q`
- [x] Walkthrough steps 1–3 from the design: `sq tools`; a scratch pipeline with `allowed_tools: [read, write]` validates and `reed` fails naming it and listing groups; `sq run slices-plan 260 -p model=kimi3 --validate` and the `tasks-plan` equivalent pass (smoke check only, per Task 1)
- [x] `slices-plan` and `tasks-plan` load and validate on their default SDK models
- [x] Success: every check above passes; record any fix under this task
- Fixed: 16 `tests/events/builtin` tests failed because their `get_project()` fakes lacked `slice_plan`, which slice info now reads; the fakes gained the field (mechanical update, no assertion changed)
- Fixed: `tests/pipeline/test_loop_accept.py` already failed to collect on `main` (commit `18688388` deleted the review file it globbed); that file is now a fixture under `tests/pipeline/fixtures/`
- Result: full `pytest -q` had 12354 passed, 16 failed (the fakes above); `tests/events` then passed (142). The full suite was not rerun after that test-only change

**Commit**: `fix: resolve slice 268 validation failures` (only when Task 20 changed files)

### Task 21: Live acceptance run (D7)
- [x] The implementing agent runs walkthrough step 4 (as corrected in Task 1, with `git init -q -b main`) as one script from its shell, invoking `sq` as `$SQ` (`uv run --project "$REPO" sq`) and checking that `$SQ tools` lists `read`, `write` and `shell` before `$SQ run`; after `cf init`, check that `project-documents/ai-project-guide/` exists in the scratch project. It needs an OpenRouter credential for `kimi3` and Claude credentials for the `haiku-xhigh` reviewer; check both before the script (`sq auth status`, `sq doctor`)
  - [x] Before the script's `cd`, note the repository path and copy frontmatter and entry format from an existing plan such as `project-documents/user/architecture/260-slices.*.md`. In the scratch project write a short architecture `900-arch.scratch.md` and a slice plan `900-slices.scratch.md` with one small slice; confirm the listing `ContextForgeClient.list_slices` uses shows one slice with no design file
  - [x] Keep the evidence outside `$SCRATCH`, which the trap deletes: `tee` the `sq run` output to a log made with `mktemp` outside it, and before the script ends append `git -C "$SCRATCH" log --oneline --stat -- project-documents/user/slices` to that log
  - [x] Passes when the design file is written under `project-documents/user/slices/`, a revise round's commit changes that file, and the batch report shows passed/accepted/flagged counts
  - [x] If the first review passes (no revise round), run again; that run is not counted
- [x] Cleanup: the script's `EXIT` trap runs `cf project rm sq-268-scratch --yes` and deletes the directory. After the script, confirm `cf project list` has no `sq-268-scratch` entry and the directory is gone. If the shell was killed outright, run those two commands by hand before retrying
- [x] A flagged item or weak design is a result to report with the run log, not a reason to change code (design, Mitigation)
- [x] Add a DEVLOG entry from the saved log: the command, model, outcome counts, the revise commit's subject and file stat, and the run id. Note that the scratch repository, and so the commit SHA, no longer exists
- [x] Success: one counted run passed and is recorded in the DEVLOG
- Decided: the loop squashes its commits when it ends, so the log's closing `git log` shows only the squashed commit; the revise commit's subject and stat were read from the scratch repository while the run was still going. The first review was CONCERNS, so no rerun was needed

If either credential is missing from the agent's shell, write a `BLOCKED:` line under this task naming the missing credential, leave it unchecked, and stop.

**Commit**: `docs: record slice 268 live acceptance run`
