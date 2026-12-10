---
docType: review
layer: project
reviewType: tasks
slice: non-sdk-models-in-plan-batch-pipelines-tool-groups-and-self-contained-revise-prompts
conventionsSource: none
projectRules: [general.md]
project: squadron
verdict: CONCERNS
verdictSource: stated
sourceDocument: project-documents/user/tasks/268-tasks.non-sdk-models-in-plan-batch-pipelines-tool-groups-and-self-contained-revise-prompts.md
aiModel: claude-haiku-5-5
aiProfile: sdk
status: complete
dateCreated: 20261210
dateUpdated: 20261210
reviewedSha: 2d045d92f8814b21356ca0228c11e947e79760c2
reviewedBlob: afe033a48f5e4e5376e217f7936c062479c2f9af
reviewedBlobCurrent: false
revision_number: 1
toolsGiven: [read_file, list_files, grep]
toolCallsMade: 96
injected:
  - key: input
    path: "project-documents/user/tasks/268-tasks.non-sdk-models-in-plan-batch-pipelines-tool-groups-and-self-contained-revise-prompts.md"
    chars: 29424
    sha256: 3fb3b005c895b6e8abb139f2d7e24f0697b552c590d7b81e518234dd22ec534d
    whole: true
  - key: against
    path: "project-documents/user/slices/268-slice.non-sdk-models-in-plan-batch-pipelines-tool-groups-and-self-contained-revise-prompts.md"
    chars: 21616
    sha256: 501b640e64a06646f935323e2ca82797ffc3827c0d0014d0c7219324f32cc41c
    whole: true
filesRead:
  - "src/squadron/tools/builtin/_shared.py"
  - "src/squadron/tools/builtin/__init__.py"
  - "src/squadron/integrations/context_forge.py"
  - "src/squadron/pipeline/commit_plan.py"
  - "src/squadron/review/persistence.py"
  - "tests/integrations/test_context_forge.py"
  - "tests/pipeline/commit_fixtures.py"
  - "src/squadron/pipeline/steps/utils.py"
  - "src/squadron/pipeline/actions/tool_support.py"
  - "src/squadron/pipeline/isolation_validation.py"
  - "src/squadron/tools/__init__.py"
  - "src/squadron/pipeline/actions/dispatch.py"
  - "src/squadron/pipeline/actions/dispatch_io.py"
  - "src/squadron/pipeline/actions/review_outputs.py"
  - "src/squadron/pipeline/actions/review_fold.py"
  - "src/squadron/review/template_inputs.py"
  - "src/squadron/pipeline/actions/review.py"
  - "tests/pipeline/actions/test_dispatch_prompt_identity.py"
  - "tests/pipeline/actions/test_dispatch.py"
  - "tests/pipeline/actions/test_dispatch_outcome_wiring.py"
  - "tests/pipeline/test_executor_loop_body.py"
  - "src/squadron/cli/commands/run.py"
  - "src/squadron/pipeline/loader.py"
  - "src/squadron/pipeline/executor.py"
  - "src/squadron/data/pipelines/slices-plan.yaml"
  - "src/squadron/data/pipelines/tasks-plan.yaml"
  - "src/squadron/data/models.toml"
  - "docs/PIPELINES.md"
  - "src/squadron/providers/openai/agent.py"
  - "src/squadron/pipeline/loop_resolve.py"
  - "src/squadron/pipeline/steps/loop.py"
  - "src/squadron/data/pipelines/judge-cycle.yaml"
  - "tests/pipeline/actions/test_review_action_single_file.py"
searches:
  - "grep ARCHITECTURE_DIR|endswith\\(\".md\"\\)|fileArch|slice_plan in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep READ_TOOL_NAMES|WRITE_TOOL_NAMES|DEFAULT_WRITE_STEP_TOOLS in /Users/manta/source/repos/manta/squadron"
  - "grep def test_get_project|fileArch|fileSlicePlan|slice_plan in /Users/manta/source/repos/manta/squadron/tests"
  - "grep slice_plan|candidate|\\.md in /Users/manta/source/repos/manta/squadron/tests/pipeline/test_commit_plan_builder.py"
  - "grep allowed_tools in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep ^def |^from |^import  in /Users/manta/source/repos/manta/squadron/src/squadron/tools/__init__.py"
  - "grep ^from |^import |^    from squadron|register\\( in /Users/manta/source/repos/manta/squadron/src/squadron/tools/builtin"
  - "grep ^from squadron|^import squadron in /Users/manta/source/repos/manta/squadron/src/squadron/tools"
  - "grep _read_prompt_file|DispatchInputError|DispatchFeedbackError|def _resolve_prompt|def _resolve_feedback_prompt|def _dispatch_via_agent|def _dispatch_via_session|to_thread|ensure_provider_loaded|get_profile|get_provider|REVISE_GUIDANCE|Revise|review_input_files in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/actions"
  - "grep _read_prompt_file|prompt file|cannot be read|not a regular file|BEGIN FILE|END FILE in /Users/manta/source/repos/manta/squadron/tests"
  - "grep slice_info|input_file|INPUT_FILE|def _part_result|def _review|against in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/actions/review.py"
  - "grep slice_info|SliceInfo|resolve_slice_info|arch_file|slice_plan_file in /Users/manta/source/repos/manta/squadron/src"
  - "grep resolve_slice_info in /Users/manta/source/repos/manta/squadron/tests"
  - "grep \\.outputs ==|outputs == \\{|\"input_file\"|INPUT_FILE|input_files\"\\]|\\.outputs\\[ in /Users/manta/source/repos/manta/squadron/tests"
  - "grep Revise `|in place; do not create|feedback\"|\"feedback\":|feedback: review|feedback= in /Users/manta/source/repos/manta/squadron/tests"
  - "grep budget_guard_fired|max_history_chars|finalize|requires_writes|made no tool calls|def _ in /Users/manta/source/repos/manta/squadron/src/squadron/providers/openai/agent.py"
  - "grep validate_pipeline|--validate|validate_only|def validate|validate_\\w+\\( in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/run.py"
  - "grep ALLOWED_TOOLS|allowed_tools|declares_no_tools|no_tools|\\[\\] in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/actions/classification.py"
  - "grep def validate_pipeline|def resolve_placeholders|def _model_alias_errors|\"\\{\" |'\\{'|in alias in /Users/manta/source/repos/manta/squadron/src"
  - "grep allowed_tools|ALLOWED_TOOLS|declares_no_tools in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline"
  - "grep allowed_tools|ALLOWED_TOOLS|declares_no_tools|resolve_allowed_tools|\\[\\] in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/classification.py"
  - "grep kimi3|haiku-xhigh|tool_use|^\\[ in /Users/manta/source/repos/manta/squadron/src/squadron/data"
  - "grep def main|add_typer|app\\.command\\(|add_command|from squadron.cli.commands import|command\\(\" in /Users/manta/source/repos/manta/squadron/src/squadron/cli/app.py"
  - "list_files tests/**/{test_tool_result_cap,test_allowed_tools_validation,test_review_action_parts,test_review_action_single_file,test_review_action,test_summary,test_dispatch_routing,test_dispatch_session,test_tool_isolation,test_dispatch_io,test_dispatch,test_registry,test_help,test_builtin_pipelines,test_pers\u2026 in /Users/manta/source/repos/manta/squadron"
  - "list_files {docs/PIPELINES.md,docs/COMMANDS.md,CHANGELOG.md,DEVLOG.md,src/squadron/data/pipelines/example.yaml,project-documents/user/architecture/260-arch.non-sdk-agent-tool-use-openai-compatible-agentic-loop.md,project-documents/user/architecture/260-slices.non-sdk-agent-tool-use-openai-compatible-agentic-lo\u2026 in /Users/manta/source/repos/manta/squadron"
  - "grep Allowlist|allowlist|tools-by-default|no tools by default|DEFAULT_WRITE_STEP_TOOLS|write-step|default tool in /Users/manta/source/repos/manta/squadron/project-documents/user/architecture/260-arch.non-sdk-agent-tool-use-openai-compatible-agentic-loop.md"
  - "grep allowed_tools|^## |^###  in /Users/manta/source/repos/manta/squadron/docs/PIPELINES.md"
  - "grep ^## |^###  in /Users/manta/source/repos/manta/squadron/docs/COMMANDS.md"
  - "grep Unreleased|^###  in /Users/manta/source/repos/manta/squadron/CHANGELOG.md"
  - "grep project\", \"rm\"|\"project\", \"list\"|\"--no-ide\"|\"init\", \"--name\"|project rm|project list in /Users/manta/source/repos/manta/squadron"
  - "grep def test_|probe|register\\(|unregister|_REGISTRY|finally|del |pop\\( in /Users/manta/source/repos/manta/squadron/tests/tools/test_registry.py"
  - "grep _history_chars|_append_history\\(|_entry_chars|self\\._history\\b|_history\\.append|def _initial|user\\b.*content in /Users/manta/source/repos/manta/squadron/src/squadron/providers/openai/agent.py"
  - "grep resolve in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/steps/loop.py"
  - "grep allowed_tools|not registered|Available tools|\"write\"|\"read\"|\"shell\"|DEFAULT_WRITE_STEP_TOOLS|list\\(DEFAULT in /Users/manta/source/repos/manta/squadron/tests"
  - "grep not registered|Available tools|allowed_tools.*(write|read|shell)|\"write_file\", \"bash\"|DEFAULT_WRITE_STEP_TOOLS in /Users/manta/source/repos/manta/squadron/tests/pipeline"
  - "grep commands|\"tools\"|sq --help|COMMANDS|app\\.registered in /Users/manta/source/repos/manta/squadron/tests/cli/test_help.py"
  - "grep def compose_system_prompt|for .* in |sorted\\(|join in /Users/manta/source/repos/manta/squadron/src/squadron/tools/guidance.py"
  - "grep requires-python|target-version in /Users/manta/source/repos/manta/squadron/pyproject.toml"
  - "grep read_file, list_files|write_file, bash|list_files, grep|read_file\", \"list_files\"|\"list_files\", \"grep\" in /Users/manta/source/repos/manta/squadron/tests"
  - "grep write_file, bash|\"write_file\", \"bash\"|\"write_file\", \"list_files\", \"grep\", \"bash\"|read_file, write_file, list_files, grep, bash|\"read_file\", \"write_file\", \"list_files\", \"grep\", \"bash\" in /Users/manta/source/repos/manta/squadron/tests"
  - "grep \"input_file\"|input_file:|\"review_file\"|review_file: in /Users/manta/source/repos/manta/squadron/tests"
  - "grep outputs\\.keys\\(\\)|set\\(result\\.outputs|len\\(result\\.outputs|sorted\\(result\\.outputs|outputs == in /Users/manta/source/repos/manta/squadron/tests/pipeline"
  - "grep integration_branch in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep validate design|validate\", \"design|cf validate in /Users/manta/source/repos/manta/squadron"
  - "grep feedback: review|feedback: \"review\"|feedback:\\s*review in /Users/manta/source/repos/manta/squadron/src/squadron/data/pipelines"
  - "grep template: arch|template: code|template: judge|plan: \"\\{plan\\}\"|plan: \\{plan\\} in /Users/manta/source/repos/manta/squadron/src/squadron/data/pipelines"
  - "grep ^from squadron\\.pipeline|^import squadron\\.pipeline|^    from squadron\\.pipeline in /Users/manta/source/repos/manta/squadron/src/squadron/review"
  - "grep ^from squadron\\.pipeline\\.actions|^from squadron\\.pipeline import in /Users/manta/source/repos/manta/squadron/src/squadron/review/persistence.py"
  - "grep can_read_files\\s*=|can_read_files:|runs_squadron_tools\\s*= in /Users/manta/source/repos/manta/squadron/src/squadron/providers"
  - "grep ^version = |__version__ =  in /Users/manta/source/repos/manta/squadron"
  - "grep d2de17d7 in /Users/manta/source/repos/manta/squadron/.git/logs/HEAD"
  - "grep d2de17d7 in /Users/manta/source/repos/manta/squadron"
  - "grep refus\\w* .*(target|integration)|(target|integration) branch.*refus|not on the (target|integration)|branch guard in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep \"slice_name\":\\s|slice_name= in /Users/manta/source/repos/manta/squadron/tests"
  - "grep \\[project\\.scripts\\]|^sq\\s*=|squadron\\.cli in /Users/manta/source/repos/manta/squadron/pyproject.toml"
  - "grep validate_pipeline|strict|def test_|allowed_tools|kimi|resolve_placeholders in /Users/manta/source/repos/manta/squadron/tests/pipeline/test_builtin_pipelines.py"
  - "grep __all__ in /Users/manta/source/repos/manta/squadron/tests"
sectionsInDocument: 23
sectionsCovered: 23
effort: xhigh
turns: 97
promptTokens: 8382184
cachedTokens: 8094418
cacheWriteTokens: 287674
completionTokens: 143434
durationSeconds: 626.8
costUsd: 0.928464
costBasis: provider
runId: run-20261210-p5-419503bf
squadronVersion: 0.25.5
findings:
  - id: F001
    severity: concern
    category: correctness
    summary: "Judge reviews write `context_files`, which D6 says they should not"
    location: "src/squadron/pipeline/actions/review.py:864"
  - id: F002
    severity: concern
    category: correctness
    summary: "The `DEFAULT_WRITE_STEP_TOOLS` reorder changes the OpenAI write-step system prompt, and nothing names or tests it"
    location: "src/squadron/tools/builtin/_shared.py:32"
  - id: F003
    severity: concern
    category: dry
    summary: "Task 16 adds a second copy of the profile → provider → capabilities lookup in one file"
    location: "src/squadron/pipeline/actions/dispatch.py:236"
  - id: F004
    severity: concern
    category: completability
    summary: "The acceptance run does not say which `sq` it runs"
    location: "pyproject.toml:48"
  - id: F005
    severity: concern
    category: completability
    summary: "The scratch-project `cf init` form differs from the repo's own"
    location: "src/squadron/replay/cf_registration.py:59"
  - id: F006
    severity: concern
    category: completability
    summary: "`git add -p` is interactive, and it is the only split method given for the 260-arch edits"
    location: "project-documents/user/architecture/260-arch.non-sdk-agent-tool-use-openai-compatible-agentic-loop.md"
  - id: F007
    severity: concern
    category: commits
    summary: "Task 20 has no commit marker, so any fix it makes lands under Task 21's message"
    location: "project-documents/user/tasks/268-tasks.non-sdk-models-in-plan-batch-pipelines-tool-groups-and-self-contained-revise-prompts.md"
  - id: F008
    severity: note
    category: correctness
    summary: "Task 1's list of changed path forms omits a third form"
    location: "src/squadron/integrations/context_forge.py:322"
  - id: F009
    severity: note
    category: correctness
    summary: "Task 2 names the wrong users of `READ_TOOL_NAMES`"
    location: "src/squadron/providers/codex/agent.py:67"
  - id: F010
    severity: note
    category: completability
    summary: "Task 8 leaves an import that ruff will flag"
    location: "src/squadron/pipeline/commit_plan.py:18"
  - id: F011
    severity: note
    category: commits
    summary: "Task 9's commit is labelled `refactor:` but includes behaviour changes"
    location: "project-documents/user/tasks/268-tasks.non-sdk-models-in-plan-batch-pipelines-tool-groups-and-self-contained-revise-prompts.md"
  - id: F012
    severity: note
    category: correctness
    summary: "Context summary says Tasks 19 and 21 both edit DEVLOG.md"
    location: "project-documents/user/tasks/268-tasks.non-sdk-models-in-plan-batch-pipelines-tool-groups-and-self-contained-revise-prompts.md"
  - id: F013
    severity: note
    category: correctness
    summary: "Task 7 describes the probe pattern imprecisely"
    location: "tests/tools/test_registry.py:23"
  - id: F014
    severity: note
    category: error-handling
    summary: "A review with no `context_files` logs a WARNING even when absence is by design"
    location: "src/squadron/pipeline/actions/dispatch.py:1037"
  - id: F015
    severity: note
    category: error-handling
    summary: "A run resumed across this change has review outputs without the key"
    location: "src/squadron/pipeline/actions/review_outputs.py"
  - id: F016
    severity: note
    category: proportionality
    summary: "Proportionality: Task 15 repeats Task 17's split case, and Task 13 adds reader tests the design does not list"
    location: "project-documents/user/tasks/268-tasks.non-sdk-models-in-plan-batch-pipelines-tool-groups-and-self-contained-revise-prompts.md"
  - id: F017
    severity: pass
    category: uncategorized
    summary: "Every design Test Case has a covering task"
    location: "project-documents/user/slices/268-slice.non-sdk-models-in-plan-batch-pipelines-tool-groups-and-self-contained-revise-prompts.md"
  - id: F018
    severity: pass
    category: uncategorized
    summary: "Existing tests are covered by the file's rules"
    location: "tests/pipeline/actions/test_review_action_single_file.py:111"
  - id: F019
    severity: pass
    category: uncategorized
    summary: "Code claims in the task file hold"
    location: "src/squadron/pipeline/loader.py:389"
---

# Review: tasks — slice 268

**Verdict:** CONCERNS
**Model:** claude-haiku-5-5

## Findings

### [CONCERN] Judge reviews write `context_files`, which D6 says they should not

Task 12 (task file lines 147–149) writes `CONTEXT_FILES` whenever `settings.slice_info` is set and `input` is present. The `judge.slice-vs-arch` and `judge.tasks-vs-slice` templates resolve from a slice with an `input` (`src/squadron/review/template_inputs.py:72–79`), so they write the key. Design D6 (design line 144) says "Any other review does not write the key", and Task 13 has no judge case. `src/squadron/data/pipelines/judge-cycle.yaml:22–29` revises on a `judge.slice-vs-arch` review with `feedback: review`, so the gap reaches a shipped pipeline. Decide which way it goes. I would have judge reviews write the key, since a judge revise needs the same parent documents, and then correct D6's last sentence and add a Task 13 case.

### [CONCERN] The `DEFAULT_WRITE_STEP_TOOLS` reorder changes the OpenAI write-step system prompt, and nothing names or tests it

Task 2 (line 63) reorders the tuple to `read_file, list_files, grep, write_file, bash`. `dispatch.py:248` passes that tuple to one-shot write steps as `allowed_tools`, and `tools/guidance.py:53` renders the list with `', '.join(tools)` in order. So the system prompt of every non-SDK write step changes bytes. Task 16 (line 188) claims byte-identity only for the session, SDK and Codex routes. A grep found no test that pins the old order, so the change would pass silently. Either name the change in D1 and pin the new order in a test, or keep the old order.

### [CONCERN] Task 16 adds a second copy of the profile → provider → capabilities lookup in one file

`_one_shot` already calls `get_profile(profile_name)`, `ensure_provider_loaded(profile.provider)` and `get_provider(profile.provider).capabilities` (lines 236–246). Task 16 (line 185) has `_dispatch_via_agent` repeat the same three calls for `can_read_files`. `tool_isolation_failure` (`pipeline/actions/tool_support.py:91–98`) is a third copy. The project rule forbids duplicated logic. Extract a helper in `dispatch.py` and use it for both `runs_squadron_tools` and `can_read_files`. Task 16 already requires the lookup to go through `dispatch.py`'s imports, so the test patches still hold.

### [CONCERN] The acceptance run does not say which `sq` it runs

`sq` is the console entry point `squadron.cli.app:app`. Task 21 (lines 231–236) and design step 4 (design line 244) run a bare `sq run slices-plan 900 ...` from a scratch directory. The shell's `sq` decides what runs. If that is an install from before this slice, it has no groups and no revise embedding, and the run proves nothing about the change. Name the invocation, and make `sq tools` the first check against the same binary. The check must print the three groups before the run starts.

### [CONCERN] The scratch-project `cf init` form differs from the repo's own

Design step 4 (design line 240) and Task 21 use `cf init --name sq-268-scratch --no-ide`. The repo's scratch-project registration runs `cf init --lite --no-ide --name <name>` (`replay/cf_registration.py:59`; `tests/replay/test_sandbox.py:91`). The plan does not say why the full init is right. Either use the repo's form or state the reason and check it in Task 21's pre-run checks.

### [CONCERN] `git add -p` is interactive, and it is the only split method given for the 260-arch edits

Task file line 43 and Task 19 (line 218) require the slice's hunks of this file to be staged with `git add -p`. The file is modified in the working tree now (the session-start git status lists it). `git add -p` prompts per hunk, which an agent shell cannot answer reliably. Name a non-interactive route, such as writing the slice's hunks to a patch and running `git apply --cached`. Or say the task writes a `BLOCKED:` line if unrelated edits share a hunk with the slice's.

### [CONCERN] Task 20 has no commit marker, so any fix it makes lands under Task 21's message

Task 20 (lines 224–228) says "record any fix under this task", but it has no `**Commit**:` marker. The next marker is Task 21's (line 243), "docs: record slice 268 live acceptance run". A code fix from Task 20 would be committed under that docs message. Add a marker after Task 20, or say which marker a Task 20 fix goes under.

### [NOTE] Task 1's list of changed path forms omits a third form

Task 1 (line 51) says two forms change. Today a `fileArch` or slice plan value that contains `/` but does not end in `.md` gets `ARCHITECTURE_DIR/<value>.md`. The new rule returns it unchanged, so `a/b` loses both the prefix and the suffix. Context Forge reports bare stems, so this is not normal use. Add it to Task 1's list and pin it in Task 9 if the change is intended.

### [NOTE] Task 2 names the wrong users of `READ_TOOL_NAMES`

Task 2 (line 63) names `providers/openai/agent.py` and `dispatch_outcome.py` as users. Those are the users of `WRITE_TOOL_NAMES` (`providers/openai/agent.py:232`, `dispatch_outcome.py:53`). `READ_TOOL_NAMES` is also used by `providers/codex/agent.py:20, 67, 71` for its refusal list. Membership does not change, so nothing breaks. The sentence should name both.

### [NOTE] Task 8 leaves an import that ruff will flag

`ARCHITECTURE_DIR` is used only at line 366, which Task 8 (line 121) replaces. The import at line 18 then goes unused, and the ruff gate (line 44) fails. Say to remove it.

### [NOTE] Task 9's commit is labelled `refactor:` but includes behaviour changes

Task 9 (lines 125 and 129) pins two changed results, and the commit at line 129 is `refactor:`. Keep the helper as a refactor and label the behaviour change as `fix:` or `feat:`, or split the commit.

### [NOTE] Context summary says Tasks 19 and 21 both edit DEVLOG.md

Line 43 says Tasks 19 and 21 both edit DEVLOG.md and the 260-arch file. Only Task 21 (line 238) edits DEVLOG.md. Task 19 edits the 260-arch file. DEVLOG.md is not in the session-start git status.

### [NOTE] Task 7 describes the probe pattern imprecisely

Task 7 (line 113) says `test_registry.py` registers a probe and removes it. The file snapshots `registry._REGISTRY` and restores it in a `finally` (lines 23–28). Say "snapshot and restore, as `test_registry.py:23–28` does", so a failure mid-test still cleans up.

### [NOTE] A review with no `context_files` logs a WARNING even when absence is by design

Task 16 (line 186) logs at WARNING whenever `review_context_files` returns `None`. That includes an explicit-`input` review and a `plan`-scope architecture review, which never write the key by design (Task 12, line 149). No shipped pipeline revises an architecture review, so this is not noise today. A user pipeline that does would log a WARNING every round for a correct case. Consider logging at INFO when there is no slice, and WARNING only when a slice-derived review lacks the key.

### [NOTE] A run resumed across this change has review outputs without the key

Design line 96 says run state persists review outputs. A run started before this change and resumed after it has review results without `context_files`. Its revise then embeds only the input file and logs the WARNING. The run continues, so this is a degradation, not a stall. Name it in the Task 17 tests or the design, and no code change is needed.

### [NOTE] Proportionality: Task 15 repeats Task 17's split case, and Task 13 adds reader tests the design does not list

Task 15's "Two input files (split tasks review)" (line 177) repeats Task 17's split case (line 200), which the design lists. Task 13's reader tests (line 160) cover `review_context_files`, which the design does not name. Both are small. Drop Task 15's split case and keep the reader tests.

### [PASS] Every design Test Case has a covering task

I checked design lines 249–276 one by one against Tasks 2–18. Each line maps to a bullet. The history-budget case is in `tests/providers/openai/test_tool_result_cap.py`, which exists.

### [PASS] Existing tests are covered by the file's rules

The only existing test that pins exact review outputs is line 111, which Task 13 covers. Existing feedback-prompt tests call `_resolve_prompt(ctx)` directly, so the new `embed_files=False` default keeps them unchanged. The `execute` path with feedback and no input (`tests/pipeline/test_executor_loop_body.py:2195–2263`) produces no embedding. No existing test uses `read`, `write` or `shell` as an unknown name, so D1 reverses no pinned behaviour.

### [PASS] Code claims in the task file hold

I checked the claims the plan leans on: the `get_project` and `commit_plan` path forms, `validate_pipeline(definition, *, strict, cwd)`, `resolve_placeholders`, the `--validate` branch ignoring `-p`, the budget check after a tool round (`providers/openai/agent.py:651`), `kimi3` as an OpenRouter alias, `haiku-xhigh` as an SDK alias, `resolve_slice_info` already holding `arch_file`, and the `d2de17d7` reference in DEVLOG.

### Run Digest

- Response length: 24832 chars
- Response is newline-free: no
- Tool calls made: 96
- Tool calls failed: 1
- Stop reason: end_turn
- Output budget: backend default
- System prompt: preset+append
- Settings sources: none
- Reasoning characters: 0
- Effort: xhigh
- Turns: 97
- Tokens — prompt / cached / cache write / completion / reasoning: 8382184 / 8094418 / 287674 / 143434 / not computed
- Duration: 626.8 s
- Cost: $0.93 (provider)
- `## Summary` located: yes
- `## Findings` located: yes
- Finding-shaped matches — whole response: 19
- Finding-shaped matches — inside fences: 0
- Finding-shaped matches — in findings section: 19
- Finding-shaped matches — surviving validation: 19

## Resolution

- [CONCERN] Judge reviews write `context_files`: decided that they should. A `judge-cycle` revise needs the same parent documents. Task 1 adds a design correction replacing D6's "Any other review does not write the key"; Task 13 adds a `judge.slice-vs-arch` case. No change to Task 12's condition.
- [CONCERN] Default-order change alters the non-SDK write-step system prompt: the new order stays. Task 1 adds a D1 correction naming the prompt change, and Task 3 pins the tuple order and the order in the rendered guidance prompt.
- [CONCERN] Second copy of the capability lookup in `dispatch.py`: fixed. Task 16 adds a module-level `_provider_capabilities(provider_name)` in `dispatch.py`. `_one_shot` and `_dispatch_via_agent` both use it, through dispatch's own imports, so existing patches still apply.
- [CONCERN] The acceptance run does not say which `sq`: fixed. Task 21 and the Task 1 walkthrough correction run `uv run --project "$REPO" sq` as `$SQ`. Its first check, `$SQ tools`, must list the three groups.
- [CONCERN] `cf init` form differs from the replay harness: kept the full init and stated why. `--lite` skips the guides that phase 4's `cf build` reads, while the replay sandbox registers a clone that already has them. Task 21 checks that `project-documents/ai-project-guide/` exists after `cf init`.
- [CONCERN] `git add -p` is interactive: fixed. The staging rule now writes the slice's hunks to a patch and runs `git apply --cached --unidiff-zero`.
- [CONCERN] Task 20 has no commit marker: fixed. Added a marker, `fix: resolve slice 268 validation failures`, used only when Task 20 changed files.
- [NOTE] Third changed path form (`a/b`): corrected Task 1 from "two forms" to three, and Task 9 pins `a/b` → `a/b`.
- [NOTE] Task 2 named the wrong users of `READ_TOOL_NAMES`: corrected. Task 2 now also names `providers/codex/agent.py`.
- [NOTE] Unused `ARCHITECTURE_DIR` import after Task 8: Task 8 now says to remove it.
- [NOTE] Task 9's `refactor:` label: no change. The forms whose result changes never appear in Context Forge output, so the commit is a refactor in practice.
- [NOTE] DEVLOG fact in the Context Summary: corrected. Task 19 edits the 260-arch file and Task 21 edits `DEVLOG.md`.
- [NOTE] Task 7's probe pattern: corrected to snapshot and restore the registry in a `finally`.
- [NOTE] WARNING when absence is by design: no change. No shipped pipeline revises such a review on a one-shot provider; the design keeps the WARNING.
- [NOTE] A run resumed across the change lacks the key: no change. That path embeds the input file and logs the WARNING, which Task 17's no-key case already tests.
- [NOTE] Proportionality: removed Task 15's split-review case, which repeated Task 17's. Kept Task 13's reader tests.
- [PASS] Every design Test Case has a covering task: no change.
- [PASS] Existing tests are covered by the file's rules: no change.
- [PASS] Code claims in the task file hold: no change.
