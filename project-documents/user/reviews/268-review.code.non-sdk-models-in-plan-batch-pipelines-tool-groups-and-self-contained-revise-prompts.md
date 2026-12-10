---
docType: review
layer: project
reviewType: code
slice: non-sdk-models-in-plan-batch-pipelines-tool-groups-and-self-contained-revise-prompts
projectRules: [general.md, python.md, sql.md, testing.md]
project: squadron
verdict: CONCERNS
verdictSource: derived
sourceDocument: project-documents/user/slices/268-slice.non-sdk-models-in-plan-batch-pipelines-tool-groups-and-self-contained-revise-prompts.md
aiModel: haiku-line-pass
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20261210
dateUpdated: 20261210
reviewedSha: d8ea95fc2df44ddd28d0e632dc7e23f7f451b17f
reviewedBlob: 29595e04a80999500b94c3bbb0fa21084dcfccbc
reviewedBlobCurrent: true
revision_number: 2
injected: []
filesRead:
  - "src/squadron/pipeline/actions/dispatch_io.py"
  - "src/squadron/tools/__init__.py"
  - "src/squadron/pipeline/actions/dispatch.py"
  - "src/squadron/pipeline/actions/tool_support.py"
  - "src/squadron/providers/loader.py"
  - "src/squadron/pipeline/actions/review.py"
  - "src/squadron/pipeline/actions/review_fold.py"
  - "src/squadron/pipeline/steps/utils.py"
  - "src/squadron/tools/guidance.py"
  - "pyproject.toml"
  - "tests/cli/commands/test_run.py"
  - "src/squadron/providers/sdk/provider.py"
  - "src/squadron/review/persistence.py"
  - "src/squadron/providers/openai/agent.py"
  - "src/squadron/config/keys.py"
searches:
  - "grep async def execute|profile_name|DispatchFeedbackError|functools|^from pathlib|^import functools|_logger = in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/actions/dispatch.py"
  - "list_files tests/pipeline/fixtures/review-slice-concerns.md in /Users/manta/source/repos/manta/squadron"
  - "grep _resolve_prompt\\(|_dispatch_via_agent\\(|_dispatch_via_session|DispatchRoute\\.SESSION|def _dispatch\\b|async def _dispatch\\b in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/actions/dispatch.py"
  - "grep def ensure_provider_loaded|import_module|def get_profile|raise  in /Users/manta/source/repos/manta/squadron/src/squadron/providers"
  - "grep _resolve_prompt|_one_shot\\(|one_shot_dispatch_with_telemetry\\( in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep def path_error|must be relative|must not|PROMPT_FILES_KEY|prompt_files'|'prompt_files in /Users/manta/source/repos/manta/squadron"
  - "grep def path_error|must be relative|PROMPT_FILES_KEY|prompt_files' in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/dispatch_keys.py"
  - "grep prompt_files'|'prompt_files|must be relative|cannot be read|is not a regular file in /Users/manta/source/repos/manta/squadron/tests"
  - "grep slice_info|\"against\"|inputs\\[|inputs = |inputs:  in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/actions/review.py"
  - "grep slice_info in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/actions/review_resolve.py"
  - "grep ^from squadron|^import squadron in /Users/manta/source/repos/manta/squadron/src/squadron/review/persistence.py"
  - "grep ^from squadron|^import squadron|^    from squadron in /Users/manta/source/repos/manta/squadron/src/squadron/tools/builtin"
  - "grep from squadron\\.pipeline|import squadron\\.pipeline in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep ^from squadron\\.tools|^from squadron import tools|^import squadron\\.tools in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep tool_support|from squadron.pipeline.actions.dispatch import|from squadron.pipeline.actions.review import in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/actions/__init__.py"
  - "grep class ProjectInfo|slice_plan|arch_file|fileArch|fileSlice|ARCHITECTURE_DIR|def get_project in /Users/manta/source/repos/manta/squadron/src/squadron/integrations/context_forge.py"
  - "grep ARCHITECTURE_DIR|architecture_doc_path|slice_plan in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/commit_plan.py"
  - "grep ARCHITECTURE_DIR|architecture_doc_path|slice_plan in /Users/manta/source/repos/manta/squadron/src/squadron/review/persistence.py"
  - "grep allowed_tools|ALLOWED_TOOLS_KEY in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep ^def resolve_placeholders|^def resolve_model_alias|^def is_sdk_profile|^def bootstrap_step_types|^def get_step_type|^class ValidationError|^class PipelineDefinition|^class ActionResult|^def compose_system_prompt|^def registry|^def register\\b|^def lookup|^def list_tools|^class ProviderCapabilities|^c\u2026 in /Users/manta/source/repos/manta/squadron"
  - "grep ^REVISE_GUIDANCE|^def below_step_notice|^def make_agent_mock|^def resolve_step|^_REGISTRY|can_read_files: bool|honors_empty_tools|runs_squadron_tools: bool|\"Glob\"|\"Grep\"|\"Bash\"|\"Read\"|ClaudeAgentOptions\\(|def translate_tool_names|class SliceEntry|class ProjectInfo|    name: str$|class ToolResult|ret\u2026 in /Users/manta/source/repos/manta/squadron"
  - "grep line-length|line_length|\\[tool\\.ruff|extend-select|select = |typeCheckingMode in /Users/manta/source/repos/manta/squadron"
  - "grep can_read_files=|can_read_files: in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep read_file, write_file|read_file, list_files, grep, write_file|DEFAULT_WRITE_STEP_TOOLS|\\(READ_FILE_NAME, WRITE_FILE_NAME in /Users/manta/source/repos/manta/squadron"
  - "grep allowed_tools|sq tools|install-commands|uninstall-commands in /Users/manta/source/repos/manta/squadron/docs"
  - "grep doctor in /Users/manta/source/repos/manta/squadron"
  - "grep _REGISTRY|reportPrivateUsage in /Users/manta/source/repos/manta/squadron/tests"
  - "grep fileArch|arch_file=|arch_file ==|\"arch_file\" in /Users/manta/source/repos/manta/squadron/tests"
  - "grep resolve_slice_info\\( in /Users/manta/source/repos/manta/squadron"
  - "grep get_project\\.return_value|get_project=|SimpleNamespace\\(arch_file|ProjectInfo\\( in /Users/manta/source/repos/manta/squadron/tests"
  - "grep def should_inject_file_bodies|def requires_read_file_injection|^def |READ_FILE_NAME not in in /Users/manta/source/repos/manta/squadron/src/squadron/review/tool_support.py"
  - "grep resolve|def validate in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/steps/loop.py"
  - "grep prompt_files.*(error|match|in )|path is empty|PROMPT_FILES_KEY in /Users/manta/source/repos/manta/squadron/tests"
  - "grep history budget has been exceeded|max_history_chars in /Users/manta/source/repos/manta/squadron/src/squadron/providers/openai"
  - "grep ^import logging|^import json|^from pathlib|^import pytest in /Users/manta/source/repos/manta/squadron/tests/providers/openai/test_tool_result_cap.py"
  - "grep max_history_chars|max_tool_iterations in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep def _provider_capabilities|capabilities = _provider_capabilities|profile = get_profile\\(profile_name\\)|capabilities = _provider_capabilities\\(get_profile in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/actions/dispatch.py"
  - "grep call_args_list == \\[call in /Users/manta/source/repos/manta/squadron/tests/pipeline/actions/test_dispatch.py"
  - "grep DEFAULT_WRITE_STEP_TOOLS = \\(|READ_TOOL_NAMES = |WRITE_TOOL_NAMES =  in /Users/manta/source/repos/manta/squadron/src/squadron/tools/builtin/_shared.py"
turns: 64
promptTokens: 4896338
cachedTokens: 4683077
cacheWriteTokens: 213185
completionTokens: 95868
durationSeconds: 423.4
costUsd: 0.500444
runId: run-20261210-p6-34d054f8
squadronVersion: 0.25.5
findings:
  - id: F001
    severity: concern
    category: correctness
    summary: "`functools` and `Path` may be used in `dispatch.py` without an import"
    location: "src/squadron/pipeline/actions/dispatch.py#DispatchAction.execute"
  - id: F002
    severity: note
    category: documentation-drift
    summary: "Comment on the lazy `squadron.tools` import is stale"
    location: "src/squadron/pipeline/steps/utils.py:82"
  - id: F003
    severity: note
    category: other
    summary: "Default write-step tool order changed, so the system prompt text changes"
    location: "src/squadron/tools/builtin/_shared.py:49"
  - id: F004
    severity: note
    category: consistency-rot
    summary: "Test reads a private registry without the pragma the suite uses elsewhere"
    location: "tests/cli/test_tools_command.py:27"
  - id: F005
    severity: pass
    category: correctness
    summary: "Every reader of `allowed_tools` expands groups or compares only against `[]`"
    location: "src/squadron/pipeline/actions/tool_support.py:118"
  - id: F006
    severity: pass
    category: security-hygiene
    summary: "Embedded revise documents go through the same path check as prompt files"
    location: "src/squadron/pipeline/actions/dispatch_io.py:79"
  - id: F007
    severity: note
    category: correctness
    summary: "Default write-step tool order changed"
    location: "src/squadron/tools/builtin/_shared.py#DEFAULT_WRITE_STEP_TOOLS"
  - id: F008
    severity: note
    category: error-handling-observability
    summary: "`assert` used as a runtime guard in the CLI command"
    location: "src/squadron/cli/commands/tools.py#tools"
---

# Review: code — slice 268

**Verdict:** CONCERNS
**Model:** haiku-line-pass

## Recipe

Recipe `haiku-line-pass`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh | review | haiku-xhigh | claude-haiku-5-5 | ok | 7 findings | $0.4857 |
| review haiku | review | haiku | claude-haiku-5-5 | ok | 4 findings | $0.0147 |
| dedupe haiku | dedupe | haiku | — | ok | no call | — |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| haiku-xhigh | performance-resource | CONCERN | src/squadron/pipeline/actions/dispatch.py:1213 | Synchronous provider import runs on the event loop in the agent dispatch path |
| haiku-xhigh | architectural-decay | CONCERN | src/squadron/pipeline/actions/dispatch.py:1213 | Profile resolved twice per agent dispatch, and the tests were loosened to match |
| haiku | test-debt | CONCERN | tests/pipeline/test_loop_accept.py | The fixture that `test_loop_accept.py` now reads is not in the diff |

## Findings

### [CONCERN] `functools` and `Path` may be used in `dispatch.py` without an import

The diff adds `functools.partial(...)` in `DispatchAction.execute` and `Path(context.cwd)` in `_embedded_documents`. Neither addition comes with an import for `functools` or `Path` in the hunks shown. If the module does not already import them, every one-shot dispatch raises `NameError`. The affected paths are the revise prompt and the one-shot dispatch path. I could not check the file header, so please confirm that both names are imported at module level.

Reviewer: haiku

### [NOTE] Comment on the lazy `squadron.tools` import is stale

The comment says built-in registration is reached "only through the lazily loaded openai provider" and that a module-scope import "would change import ordering for every step type." That no longer holds. `pipeline/actions/dispatch.py:123` already imports `squadron.tools` at module scope. The diff also adds a module-scope import in `pipeline/actions/tool_support.py:23` (`squadron.tools.groups`), which loads the `squadron.tools` package and its registration side effects. Update the comment to give the real reason for the local import, or remove it.

Reviewer: haiku-xhigh

### [NOTE] Default write-step tool order changed, so the system prompt text changes

`DEFAULT_WRITE_STEP_TOOLS` moved from `(read_file, write_file, list_files, grep, bash)` to `(read_file, list_files, grep, write_file, bash)`. `compose_system_prompt` renders tools in the order given (`src/squadron/tools/guidance.py:53`), so the system prompt changes for every default write step on a squadron-tools provider (`dispatch.py:254`). No test pins the old order, and `tests/tools/test_groups.py:31-44` pins the new one. This may be intended, since the order now follows the groups. It is still a prompt-byte change, so call it out in the commit if prompt identity or caching matters.

Reviewer: haiku-xhigh

### [NOTE] Test reads a private registry without the pragma the suite uses elsewhere

Lines 27, 39 and 40 access `registry._REGISTRY` without `# pyright: ignore[reportPrivateUsage]`. Neighbouring tests use that pragma consistently, for example `tests/core/test_agent_registry.py:19`. Pyright only covers `src` in this project (`pyproject.toml:109`), so this is convention drift, not a checker failure.

Reviewer: haiku-xhigh

### [PASS] Every reader of `allowed_tools` expands groups or compares only against `[]`

Readers that consume the value (`dispatch.py:1207`, `review.py:320`, `summary.py:318`) get expanded names. Readers that compare against `[]` (`classification.py:473`, `isolation_validation.py:29`) are unaffected by expansion. `expand_tool_names` is applied before provider handoff, and the SDK translation (`providers/sdk/provider.py:101`) receives concrete names.

Reviewer: haiku-xhigh

### [PASS] Embedded revise documents go through the same path check as prompt files

`read_regular_text` runs `path_error` before it joins the path. Both `prompt_files` and the revise-embedded documents use it, so absolute paths and `..` segments are refused (`pipeline/dispatch_keys.py:41-56`). `tests/pipeline/actions/test_dispatch_io.py:28-34` asserts that the reader refuses an absolute path on its own.

Reviewer: haiku-xhigh

### [NOTE] Default write-step tool order changed

`DEFAULT_WRITE_STEP_TOOLS` now lists `list_files` and `grep` before `write_file`, where it previously listed `write_file` second. This changes the order in which tool names appear in the system prompt for every default write step. `tests/tools/test_groups.py` asserts the new order, so the change looks intentional. It is worth confirming that the prompt order change is acceptable.

Reviewer: haiku

### [NOTE] `assert` used as a runtime guard in the CLI command

`assert descriptor is not None` is stripped under `python -O`. If that invariant ever fails, the command reports a confusing error. An explicit check that raises, or a `continue`, would be more robust. This is minor because `list_tools()` is documented to return only registered names.

Reviewer: haiku

### Run Digest

- Response length: 5073 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 64
- Tokens — prompt / cached / cache write / completion / reasoning: 4896338 / 4683077 / 213185 / 95868 / not computed
- Duration: 423.4 s
- Cost: $0.50
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
