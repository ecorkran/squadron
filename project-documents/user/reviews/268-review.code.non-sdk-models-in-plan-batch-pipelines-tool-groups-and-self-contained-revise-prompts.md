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
reviewedSha: 2f5ad003eb02b2bad7de1902bf34cb2d4a55f264
reviewedBlob: af1ee896563875823ccb930c997b432d4a501647
reviewedBlobCurrent: true
revision_number: 1
injected: []
filesRead:
  - "src/squadron/pipeline/actions/dispatch.py"
  - "src/squadron/pipeline/actions/review.py"
  - "src/squadron/tools/__init__.py"
  - "src/squadron/pipeline/actions/tool_support.py"
  - "src/squadron/providers/loader.py"
  - "src/squadron/providers/profiles.py"
  - "src/squadron/providers/openai/agent.py"
  - "src/squadron/pipeline/dispatch_keys.py"
  - "src/squadron/pipeline/actions/dispatch_io.py"
  - "src/squadron/pipeline/steps/utils.py"
  - "src/squadron/review/persistence.py"
  - "src/squadron/review/tool_support.py"
  - "src/squadron/pipeline/actions/revise_context.py"
searches:
  - "list_files tests/pipeline/fixtures/review-slice-concerns.md in /Users/manta/source/repos/manta/squadron"
  - "grep allowed_tools|ALLOWED_TOOLS_KEY in /Users/manta/source/repos/manta/squadron/src"
  - "grep can_read_files|should_inject_file_bodies|path_error|DispatchFeedbackError|REVISE_GUIDANCE|^import functools|^from pathlib import Path|^import time|^import asyncio|^_logger in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep DispatchFeedbackError|DispatchFeedback\\b|def execute|_dispatch_via_agent\\(|class DispatchAction|_logger\\.warning\\(|except DispatchInputError|except OutputWriteError in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/actions/dispatch.py"
  - "grep slice_info|slice_info=|ReviewSettings|class _Settings|settings =  in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/actions/review.py"
  - "grep ^from|^import|SliceInfo|resolve_slice_info in /Users/manta/source/repos/manta/squadron/src/squadron/review/persistence.py"
  - "grep from squadron\\.pipeline|import squadron\\.pipeline in /Users/manta/source/repos/manta/squadron/src/squadron/review"
  - "grep can_read_files|runs_squadron_tools:|class ProviderCapabilities in /Users/manta/source/repos/manta/squadron/src/squadron/providers/base.py"
  - "grep inner_steps in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/steps"
  - "grep ^from squadron|^import squadron|^    from squadron in /Users/manta/source/repos/manta/squadron/src/squadron/tools"
  - "grep DEFAULT_WRITE_STEP_TOOLS|read_file, write_file, list_files|read_file, list_files, grep, write_file in /Users/manta/source/repos/manta/squadron"
  - "list_files **/{ruff.toml,pyproject.toml} in /Users/manta/source/repos/manta/squadron"
  - "grep line-length|select|ignore|E501|typeCheckingMode|reportPrivateUsage|exclude|\\[tool\\.(ruff|pyright) in /Users/manta/source/repos/manta/squadron/pyproject.toml"
  - "grep _resolve_prompt\\(|_one_shot\\(|one_shot_dispatch_with_telemetry\\(|def ensure_provider_loaded|raise ProviderError|def get_profile|lru_cache|functools\\.cache in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep def load_user_profiles|def _load|read_text|open\\(|yaml\\.safe_load|@cache|lru_cache in /Users/manta/source/repos/manta/squadron/src/squadron/providers/profiles.py"
  - "grep OPENAI_TOOL_LIMIT|history budget has been exceeded|max_history_chars in /Users/manta/source/repos/manta/squadron/src/squadron/providers/openai/agent.py"
  - "grep budget has been exceeded|has been exceeded in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep ^from squadron\\.pipeline\\.dispatch_keys|def path_error|REVISE_GUIDANCE =|^def should_inject_file_bodies|def should_inject_file_bodies in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep budget in /Users/manta/source/repos/manta/squadron/src/squadron/providers/openai"
  - "grep class StepType|def validate|def inner_steps|def expand|Protocol in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/steps/__init__.py"
  - "grep ^class StepType\\b|^StepType\\b|def bootstrap_step_types|^def resolve_placeholders|^def resolve_model_alias|^kimi3|^\\s+kimi3:|^  kimi3|StepType,|\"StepType\"|def get_step_type in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "list_files src/squadron/data/pipelines/{slices-plan,tasks-plan}.yaml in /Users/manta/source/repos/manta/squadron"
  - "grep ^import|^from|^_REAL|REVISE|LEAD in /Users/manta/source/repos/manta/squadron/tests/providers/openai/test_tool_result_cap.py"
  - "grep kimi3 in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep def |class |inner_steps in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/steps/protocol.py"
  - "grep _REGISTRY|^def register|^def list_tools|^def lookup in /Users/manta/source/repos/manta/squadron/src/squadron/tools/registry.py"
  - "grep class ProjectInfo|class SliceEntry|slice_plan|arch_file|description: str in /Users/manta/source/repos/manta/squadron/src/squadron/integrations/context_forge.py"
  - "grep get_project\\.return_value|arch_file=|ProjectInfo\\( in /Users/manta/source/repos/manta/squadron/tests"
  - "grep \\.arch_file\\b|ARCHITECTURE_DIR\\}/|f\"\\{ARCHITECTURE_DIR in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep endswith\\(\"\\.md\"\\)|ARCHITECTURE_DIR in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep ^\\s+cwd: |^\\s+step_name: |^\\s+prior_outputs: |^\\s+params:  in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/models.py"
  - "grep group:<5|len\\(fields\\) == 3|def _steps_at_every_depth|getattr\\(get_step_type|assert_called_once_with\\(\\\"openrouter\\\"\\)|call\\(\\\"openrouter\\\"\\)\\] \\* 2 in /Users/manta/source/repos/manta/squadron/tests"
  - "grep _REPO_ROOT|_REAL_REVIEW in /Users/manta/source/repos/manta/squadron/tests/pipeline/test_loop_accept.py"
turns: 56
promptTokens: 3841815
cachedTokens: 3619197
cacheWriteTokens: 222558
completionTokens: 101097
durationSeconds: 437.0
costUsd: 0.475563
runId: run-20261210-p6-34d054f8
squadronVersion: 0.25.5
findings:
  - id: F001
    severity: concern
    category: security-hygiene
    summary: "`read_regular_text` joins `cwd / relative` with no path check; its callers do the check"
    location: "src/squadron/pipeline/actions/dispatch_io.py:79"
  - id: F002
    severity: concern
    category: correctness
    summary: "`functools` and `Path` may be used in dispatch.py without a visible import"
    location: "src/squadron/pipeline/actions/dispatch.py#DispatchAction.execute"
  - id: F003
    severity: note
    category: correctness
    summary: "A missing slice plan fails the later revise, not the review that recorded it"
    location: "src/squadron/review/persistence.py:192"
  - id: F004
    severity: note
    category: documentation-drift
    summary: "`LEAD_IN` is singular, but a split revise carries several files"
    location: "src/squadron/pipeline/actions/revise_context.py:26"
  - id: F005
    severity: note
    category: documentation-drift
    summary: "The module docstring describes the review rule as narrower than it is"
    location: "src/squadron/pipeline/actions/revise_context.py:5-8"
  - id: F006
    severity: note
    category: architectural-decay
    summary: "`dispatch.py` grows again, to about 1,400 lines"
    location: "src/squadron/pipeline/actions/dispatch.py"
  - id: F007
    severity: note
    category: test-debt
    summary: "The nested-step walk in a test silently skips any container without `inner_steps`"
    location: "tests/pipeline/test_builtin_pipelines.py:331"
  - id: F008
    severity: note
    category: test-debt
    summary: "Two tests hard-code values that track the data"
    location: "tests/cli/test_tools_command.py:49"
  - id: F009
    severity: pass
    category: correctness
    summary: "Every runtime read of `allowed_tools` expands groups"
    location: "src/squadron/pipeline/actions/tool_support.py:118"
  - id: F010
    severity: pass
    category: error-handling-observability
    summary: "Embedded-document failures fail the step and are logged at WARNING"
    location: "src/squadron/pipeline/actions/dispatch.py:1078"
  - id: F011
    severity: note
    category: architectural-decay
    summary: "`ARCHITECTURE_DIR` import removed from commit_plan.py but kept in persistence.py"
    location: "src/squadron/pipeline/commit_plan.py"
  - id: F012
    severity: note
    category: error-handling-observability
    summary: "Test expects a WARNING naming the missing document that the changed code does not visibly emit"
    location: "src/squadron/pipeline/actions/dispatch.py#DispatchAction._embedded_documents"
---

# Review: code — slice 268

**Verdict:** CONCERNS
**Model:** haiku-line-pass

## Recipe

Recipe `haiku-line-pass`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh | review | haiku-xhigh | claude-haiku-5-5 | ok | 10 findings | $0.4579 |
| review haiku | review | haiku | claude-haiku-5-5 | ok | 5 findings | $0.0174 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 2 → 2 findings | $0.0003 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| haiku-xhigh | performance-resource | CONCERN | src/squadron/pipeline/actions/dispatch.py:1213 | A second synchronous `get_profile()` runs on the event loop for every one-shot dispatch |
| haiku | test-debt | CONCERN | tests/pipeline/test_loop_accept.py:23 | Test loads a fixture file that is not in the diff |
| haiku | test-debt | CONCERN | tests/pipeline/actions/test_dispatch.py:120 | Dispatch test assertions are weakened to match a duplicate `get_profile` call |

## Findings

### [CONCERN] `read_regular_text` joins `cwd / relative` with no path check; its callers do the check

`read_regular_text` is a new public helper. It builds `cwd / relative` (line 86) and reads the result without calling `path_error`. For an absolute `relative`, `Path` discards `cwd`, so the helper on its own reads any absolute path. Both current callers validate first: `_read_prompt_file` (lines 100-107) and `revise_context._wrapped`. The docstring (lines 80-85) does not state that precondition, so a future caller can skip it without noticing. Fix: call `path_error` inside `read_regular_text` and raise `UnreadableFileError` on a problem, so the rule lives in one place. Add a test that passes an absolute path directly to the helper.

Reviewer: haiku-xhigh

### [CONCERN] `functools` and `Path` may be used in dispatch.py without a visible import

The new call `asyncio.to_thread(functools.partial(self._resolve_prompt, ...))` uses `functools`, and `_embedded_documents` uses `Path(context.cwd)`. The import hunks for dispatch.py add `UnreadableFileError`, `review_context_files`, `LEAD_IN`, `embedded_documents_block` and `ProviderCapabilities`, but no `import functools`. If `functools` is not imported elsewhere in the file, every one-shot dispatch raises `NameError`. The same applies to `Path` if it was not already imported. I could not confirm either import, so please check the file's import block.

Reviewer: haiku

### [NOTE] A missing slice plan fails the later revise, not the review that recorded it

`resolve_slice_info` sets `slice_plan_file` whenever cf reports a plan name, without checking that the file exists (lines 192-193). `build_context_files` copies it into the review's `context_files`. Only the revise dispatch reads it, so a missing plan makes a review that succeeded fail the later revise on a model that cannot read files. The failure is explicit and logged (`dispatch.py:1090` → `dispatch_io.py:92`), so this is deferred, not silent. Consider checking existence at review time, or recording the key only when the file is present.

Reviewer: haiku-xhigh

### [NOTE] `LEAD_IN` is singular, but a split revise carries several files

`LEAD_IN` reads "The file to revise and the documents it was written from follow." `_resolve_feedback_prompt` (`dispatch.py:1068-1074`) can list several files under "Revise each of these files in place", then emit the same `LEAD_IN` before the blocks. Reword it to cover both cases, for example "The files to revise and the documents they were written from follow."

Reviewer: haiku-xhigh

### [NOTE] The module docstring describes the review rule as narrower than it is

The docstring says the review rule "injects only when the model has no `read_file` tool". `should_inject_file_bodies` (`src/squadron/review/tool_support.py:34-44`) first returns False whenever `can_read_files` is true, and only then checks for `read_file`. The revise path keys on `can_read_files` alone (`dispatch.py:1211-1216`). The contrast the docstring draws is right, but the review rule should name both conditions.

Reviewer: haiku-xhigh

### [NOTE] `dispatch.py` grows again, to about 1,400 lines

The file is about 1,405 lines against the guide's ~300-line target, and this diff adds roughly 50 more. The revise logic was split out well into `revise_context.py` and `dispatch_io.py`. The remaining additions (`_provider_capabilities`, `_embedded_documents`, the embed flag) could move as well. This is not a blocker, but the next change here should start an extraction.

Reviewer: haiku-xhigh

### [NOTE] The nested-step walk in a test silently skips any container without `inner_steps`

`inner_steps` is not on the `StepType` protocol (`src/squadron/pipeline/steps/protocol.py:16-48`), so `_steps_at_every_depth` reads it with `getattr(..., None)`. A container type that names its body differently would get no recursion, and the test would pass without checking its nested steps. The control test (`test_plan_pipeline_producer_check_reaches_nested_steps`) shows the walk works for today's types, so this is latent. Fix: declare `inner_steps` on the protocol, or assert that every step type with a body key exposes it.

Reviewer: haiku-xhigh

### [NOTE] Two tests hard-code values that track the data

The assertion formats each group with a literal `<5`. That matches only because `shell` is the longest group name, while the CLI computes the width from `TOOL_GROUPS`. `tests/pipeline/test_builtin_pipelines.py:366` asserts `len(fields) == 3`, a count that changes whenever the plan YAML changes. Derive the width from `TOOL_GROUPS`, and assert on the named fields instead of their count.

Reviewer: haiku-xhigh

### [PASS] Every runtime read of `allowed_tools` expands groups

Dispatch (`dispatch.py:726, 1207`), review (`review.py:320`), and summary (`summary.py:318, 369`) all read through `resolve_allowed_tools`, which now expands groups. The two raw reads, `classification.py:473` and `isolation_validation.py:29`, compare against `[]`, which a group cannot produce. Load-time validation expands the same way (`steps/utils.py:82-103`). No group name reaches a provider unexpanded.

Reviewer: haiku-xhigh

### [PASS] Embedded-document failures fail the step and are logged at WARNING

`_embedded_documents` converts `UnreadableFileError` into `DispatchFeedbackError` (lines 1091-1092). `execute` catches that at lines 532-534, logs it at WARNING, and returns `success=False`. `test_dispatch_revise_embed.py` and `test_revise_context.py` cover missing, directory, non-UTF-8, and out-of-rule paths. The fixture the loop-accept test now reads, `tests/pipeline/fixtures/review-slice-concerns.md`, exists.

Reviewer: haiku-xhigh

### [NOTE] `ARCHITECTURE_DIR` import removed from commit_plan.py but kept in persistence.py

The import of `ARCHITECTURE_DIR` was replaced by `architecture_doc_path`. The sibling `persistence.py` still imports `ARCHITECTURE_DIR` alongside the new helper. If nothing else in either file uses the constant, ruff will flag an unused import (F401). Confirm usage in both files.

Reviewer: haiku

### [NOTE] Test expects a WARNING naming the missing document that the changed code does not visibly emit

`_embedded_documents` converts `UnreadableFileError` into `DispatchFeedbackError` without logging. `test_a_missing_document_fails_the_step_naming_it` asserts a WARNING record naming the missing path. The logging may happen in the caller's handler, which is outside the hunk. If it does not, the failure is silent apart from the step result. Confirm where that warning is emitted.

Reviewer: haiku

### Run Digest

- Response length: 7592 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 56
- Tokens — prompt / cached / cache write / completion / reasoning: 3841815 / 3619197 / 222558 / 101097 / not computed
- Duration: 437.0 s
- Cost: $0.48
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
