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
reviewedSha: 5a93b64239a3f406dcb306ae8738505145c8514e
reviewedBlob: 312b76fc23292255899dd54fe5a6eda4e8e0343b
reviewedBlobCurrent: true
injected: []
filesRead:
  - "src/squadron/pipeline/actions/dispatch.py"
  - "src/squadron/providers/loader.py"
  - "src/squadron/pipeline/actions/dispatch_io.py"
  - "src/squadron/pipeline/actions/review.py"
  - "src/squadron/pipeline/actions/review_outputs.py"
  - "src/squadron/tools/__init__.py"
  - "src/squadron/tools/registry.py"
  - "src/squadron/pipeline/steps/utils.py"
  - "src/squadron/review/tool_support.py"
  - "src/squadron/pipeline/actions/revise_context.py"
  - "src/squadron/pipeline/executor.py"
searches:
  - "list_files tests/pipeline/fixtures/review-slice-concerns.md in /Users/manta/source/repos/manta/squadron"
  - "grep allowed_tools|ALLOWED_TOOLS_KEY|resolve_allowed_tools in /Users/manta/source/repos/manta/squadron/src"
  - "grep DispatchFeedbackError|DispatchInputError|_resolve_prompt\\(|_dispatch_via_agent\\(|_dispatch_via_session\\( in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/actions/dispatch.py"
  - "grep slice_info in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/actions/review.py"
  - "grep def path_error|def _str_list|def _optional_str in /Users/manta/source/repos/manta/squadron/src"
  - "grep line-length|requires-python|reportPrivateUsage|typeCheckingMode|^\\[tool\\.ruff in /Users/manta/source/repos/manta/squadron/pyproject.toml"
  - "grep _REGISTRY in /Users/manta/source/repos/manta/squadron/tests"
  - "grep read_file, write_file|write_file, bash|read_file, list_files|DEFAULT_WRITE_STEP_TOOLS in /Users/manta/source/repos/manta/squadron"
  - "grep def inner_steps|def resolve_placeholders|def is_sdk_profile|def resolve_model_alias|def list_tools|def lookup|def compose_system_prompt|def register\\b|^def register in /Users/manta/source/repos/manta/squadron/src"
  - "grep read_file, write_file|\"write_file\", \"list_files\"|\"write_file\", \"grep\"|write_file, list_files in /Users/manta/source/repos/manta/squadron/tests"
  - "grep ^REVISE_GUIDANCE|^DISPATCH_MODULE|^def make_context|^def make_registry|^def openrouter_profile|^def sdk_profile|^def make_agent_mock|^def below_step_notice|^def _make_session|^import logging|^class ProviderCapabilities|can_read_files: bool|^class ProjectInfo|^class SliceEntry|^    slice_plan: |^    \u2026 in /Users/manta/source/repos/manta/squadron"
  - "grep ARCHITECTURE_DIR|slice_plan|_dispatch_via_session|ARCH in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/commit_plan.py"
  - "grep ^from|^import|circular in /Users/manta/source/repos/manta/squadron/src/squadron/review/persistence.py"
  - "grep ARCHITECTURE_DIR|def resolve_slice_plan_file|def resolve_arch_file|endswith\\(\"\\.md\"\\) in /Users/manta/source/repos/manta/squadron/src"
  - "grep get_profile\\(|ensure_provider_loaded\\(|_provider_capabilities\\( in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/actions/dispatch.py"
  - "grep ^from|^import|^    from in /Users/manta/source/repos/manta/squadron/src/squadron/providers/sdk/__init__.py"
  - "grep def should_inject_file_bodies|^kimi3:|^  kimi3:|kimi3:|class ActionContext|^@dataclass.*frozen in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "list_files src/squadron/data/pipelines/{slices-plan,tasks-plan}.yaml in /Users/manta/source/repos/manta/squadron"
  - "grep kimi3 in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep kimi3 in /Users/manta/source/repos/manta/squadron/tests"
  - "grep arch_file= in /Users/manta/source/repos/manta/squadron/tests"
  - "grep get_project in /Users/manta/source/repos/manta/squadron/tests"
  - "grep ^import functools|^from pathlib import Path|^import asyncio|^import time in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/actions/dispatch.py"
  - "grep from squadron\\.pipeline|import squadron\\.pipeline in /Users/manta/source/repos/manta/squadron/src/squadron/review"
  - "grep from squadron\\.pipeline|import squadron\\.pipeline|from squadron\\.review|from squadron\\.integrations in /Users/manta/source/repos/manta/squadron/src/squadron/tools"
  - "grep ^import claude_agent_sdk|^from claude_agent_sdk|^import openai|^from openai|^from claude_agent_sdk in /Users/manta/source/repos/manta/squadron/src/squadron/providers"
  - "grep async def one_shot_dispatch_with_telemetry|def _one_shot\\b|async def _one_shot in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/actions/dispatch.py"
  - "grep call_args_list == \\[call in /Users/manta/source/repos/manta/squadron/tests/pipeline/actions/test_dispatch.py"
  - "grep ^ in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/actions/dispatch.py"
  - "grep ^ in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/actions/review.py"
  - "grep DEFAULT_WRITE_STEP_TOOLS|_REPO_ROOT in /Users/manta/source/repos/manta/squadron"
turns: 51
promptTokens: 2406833
cachedTokens: 2187623
cacheWriteTokens: 219170
completionTokens: 88115
durationSeconds: 383.7
costUsd: 0.365813
runId: run-20261210-p6-34d054f8
squadronVersion: 0.25.5
findings:
  - id: F001
    severity: concern
    category: security-hygiene
    summary: "Embedded revise documents skip the path check that prompt files get"
    location: "src/squadron/pipeline/actions/dispatch_io.py:79"
  - id: F002
    severity: note
    category: performance-resource
    summary: "Embedded documents have no size bound"
    location: "src/squadron/pipeline/actions/revise_context.py#embedded_documents_block"
  - id: F003
    severity: note
    category: documentation-drift
    summary: "`read_regular_text` docstring says the joined path is never named; the OSError branch names it"
    location: "src/squadron/pipeline/actions/dispatch_io.py:83"
  - id: F004
    severity: note
    category: architectural-decay
    summary: "`dispatch.py` is far past the file-length guideline, and this diff adds to it"
    location: "src/squadron/pipeline/actions/dispatch.py"
  - id: F005
    severity: note
    category: other
    summary: "Default write-step tool order changed"
    location: "src/squadron/tools/builtin/_shared.py"
  - id: F006
    severity: note
    category: consistency-rot
    summary: "Test modules import private helpers from sibling test modules"
    location: "tests/pipeline/actions/test_dispatch_revise_embed.py"
  - id: F007
    severity: note
    category: correctness
    summary: "`dispatch.py` uses `functools`, `Path` and `_logger` without an import in the diff"
    location: "src/squadron/pipeline/actions/dispatch.py"
  - id: F008
    severity: note
    category: test-debt
    summary: "`sq tools` test hard-codes the group column width"
    location: "tests/cli/test_tools_command.py#test_lists_groups_with_members_and_every_registered_tool"
---

# Review: code — slice 268

**Verdict:** CONCERNS
**Model:** haiku-line-pass

## Recipe

Recipe `haiku-line-pass`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh | review | haiku-xhigh | claude-haiku-5-5 | ok | 8 findings | $0.3473 |
| review haiku | review | haiku | claude-haiku-5-5 | ok | 4 findings | $0.0185 |
| dedupe haiku | dedupe | haiku | — | ok | no call | — |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| haiku-xhigh | performance-resource | CONCERN | src/squadron/pipeline/actions/dispatch.py:1213 | Synchronous provider import runs on the event loop in an async method |
| haiku-xhigh | architectural-decay | CONCERN | src/squadron/pipeline/actions/dispatch.py:1213 | Each one-shot dispatch resolves its profile and provider twice; tests were relaxed to match |
| haiku | test-debt | CONCERN | tests/pipeline/actions/test_dispatch_revise_embed.py\#test_a_missing_document_fails_the_step_naming_it | Failure-case tests expect a WARNING log that the production code does not emit for a missing context file |
| haiku | test-debt | CONCERN | tests/pipeline/test_loop_accept.py | Test reads a fixture file that is not in the diff |

## Findings

### [CONCERN] Embedded revise documents skip the path check that prompt files get

`_read_prompt_file` runs `path_error(relative)` (dispatch_io.py:101) before reading, so absolute and `..` paths are refused. The new embed path does not. `_embedded_documents` (dispatch.py:1090) calls `embedded_documents_block`, which calls `_wrapped` (revise_context.py:28-29), which calls `read_regular_text` (dispatch_io.py:79-96). That function only does `cwd / relative`. `input` and `against` are step params, and cf reports the arch and plan paths. `Path(cwd) / "/abs/file"` yields the absolute path, and `..` climbs out of the run directory. The contents then go into a provider prompt. Pipeline authors are trusted, so the impact is limited. But the `path_error` docstring (`dispatch_keys.py:41-48`) says one check runs at load and run time "so the two cannot disagree", and this path breaks that. Fix: run `path_error` on each embedded path and raise `UnreadableFileError` on failure. Add a test that an absolute or `..` `against` fails the step.

Reviewer: haiku-xhigh

### [NOTE] Embedded documents have no size bound

Every file under revision and every parent document is embedded whole, with no cap and no size log. A large architecture document or slice plan lands in one prompt. The test added in `tests/providers/openai/test_tool_result_cap.py` acknowledges that an embedded prompt can exceed `max_history_chars` by itself. Whether an overflow surfaces clearly depends on the provider's error mapping, which this diff does not touch. Consider logging the byte count at INFO so an overflowing revise is traceable.

Reviewer: haiku-xhigh

### [NOTE] `read_regular_text` docstring says the joined path is never named; the OSError branch names it

The docstring says the error names `relative` "never the joined path". Line 96 formats `{exc}`, and for an `OSError` such as `PermissionError` from `read_bytes()`, that text contains the absolute path. The tests in `tests/pipeline/actions/test_revise_context.py` cover missing, directory, and non-UTF-8 files but not the OSError branch. Fix the docstring or wrap the message, and add a test for the OSError branch.

Reviewer: haiku-xhigh

### [NOTE] `dispatch.py` is far past the file-length guideline, and this diff adds to it

The file is 1405 lines against the ~300-line guideline. That predates this diff, but the new `_provider_capabilities`, the embed wiring, and `_embedded_documents` add to it. Putting the new block in `revise_context.py` was the right direction. The feedback-prompt builders (`_resolve_feedback_prompt`, `_embedded_documents`, `_findings_block`) are the next candidates to move.

Reviewer: haiku-xhigh

### [NOTE] Default write-step tool order changed

`DEFAULT_WRITE_STEP_TOOLS` is now `read_file, list_files, grep, write_file, bash`. It was `read_file, write_file, list_files, grep, bash`. That order is what the system prompt lists for every stock write step. `tests/tools/test_groups.py:31` pins the new order, and no test pins the old one, so the change looks intentional. It still alters prompt text for every default write step, so confirm it is wanted.

Reviewer: haiku-xhigh

### [NOTE] Test modules import private helpers from sibling test modules

The new test imports `_make_session` from `test_dispatch_session` (with a pyright ignore) and `context`, `review_result` from `test_review_action_parts`. `tests/pipeline/actions/test_review_context_files.py` imports the same helpers from the same place. `dispatch_helpers.py` is the shared-helper module for this package, so these belong there.

Reviewer: haiku-xhigh

### [NOTE] `dispatch.py` uses `functools`, `Path` and `_logger` without an import in the diff

The new code calls `functools.partial`, `Path(context.cwd)` and `_logger.warning`. The diff adds no `import functools` or `from pathlib import Path`, and the shown hunks don't include the import block. These are probably already imported, but confirm them, since a missing import would fail at runtime.

Reviewer: haiku

### [NOTE] `sq tools` test hard-codes the group column width

The assertion `f"{group:<5}  ..."` assumes the widest group name is 5 characters. That matches the current `TOOL_GROUPS` (`shell`), but it will break if a longer group name is added, even though the command output is still correct. Computing the width from `TOOL_GROUPS` in the test would remove the coupling.

Reviewer: haiku

### Run Digest

- Response length: 5645 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 51
- Tokens — prompt / cached / cache write / completion / reasoning: 2406833 / 2187623 / 219170 / 88115 / not computed
- Duration: 383.7 s
- Cost: $0.37
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
