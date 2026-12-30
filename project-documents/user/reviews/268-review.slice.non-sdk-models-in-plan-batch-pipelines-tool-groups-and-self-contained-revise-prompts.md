---
docType: review
layer: project
reviewType: slice
slice: non-sdk-models-in-plan-batch-pipelines-tool-groups-and-self-contained-revise-prompts
conventionsSource: none
projectRules: [general.md]
project: squadron
verdict: CONCERNS
verdictSource: stated
sourceDocument: project-documents/user/slices/268-slice.non-sdk-models-in-plan-batch-pipelines-tool-groups-and-self-contained-revise-prompts.md
aiModel: claude-haiku-5-5
aiProfile: sdk
status: complete
dateCreated: 20261210
dateUpdated: 20261210
reviewedSha: d1a728da734103ec1d34cd4f6c6fb3165d9bd905
reviewedBlob: 24232e837d116d521fbfe9d5e4d308256862cbed
reviewedBlobCurrent: false
revision_number: 1
toolsGiven: [read_file, list_files, grep]
toolCallsMade: 107
injected:
  - key: input
    path: "project-documents/user/slices/268-slice.non-sdk-models-in-plan-batch-pipelines-tool-groups-and-self-contained-revise-prompts.md"
    chars: 21815
    sha256: 0ffc64d4e6f68778ac08634f610b083336c672677de13254e1719023d1a64535
    whole: true
  - key: against
    path: "project-documents/user/architecture/260-arch.non-sdk-agent-tool-use-openai-compatible-agentic-loop.md"
    chars: 23055
    sha256: faf3009cdd4d7cfa86fffcef346e1ceb4d6dd8cd317153a2a0ee38243709a31f
    whole: true
filesRead:
  - "project-documents/user/architecture/260-slices.non-sdk-agent-tool-use-openai-compatible-agentic-loop.md"
  - "src/squadron/tools/builtin/_shared.py"
  - "src/squadron/tools/registry.py"
  - "src/squadron/pipeline/steps/utils.py"
  - "src/squadron/pipeline/actions/tool_support.py"
  - "src/squadron/pipeline/actions/dispatch.py"
  - "src/squadron/pipeline/steps/loop.py"
  - "src/squadron/pipeline/loop_resolve.py"
  - "src/squadron/pipeline/review_revise.py"
  - "src/squadron/data/pipelines/slices-plan.yaml"
  - "src/squadron/data/pipelines/tasks-plan.yaml"
  - "src/squadron/pipeline/steps/phase.py"
  - "src/squadron/pipeline/actions/cf_op.py"
  - "src/squadron/review/template_inputs.py"
  - "src/squadron/review/persistence.py"
  - "src/squadron/integrations/context_forge.py"
  - "src/squadron/pipeline/actions/review_outputs.py"
  - "src/squadron/pipeline/actions/review_fold.py"
  - "src/squadron/pipeline/actions/review.py"
  - "tests/pipeline/actions/test_review_action_single_file.py"
  - "src/squadron/config/keys.py"
  - "src/squadron/providers/openai/agent.py"
  - "src/squadron/pipeline/actions/dispatch_outcome.py"
  - "src/squadron/pipeline/actions/dispatch_rules.py"
  - "src/squadron/tools/__init__.py"
  - "src/squadron/tools/models.py"
  - "src/squadron/review/tool_support.py"
  - "src/squadron/benchmark/slice_runner.py"
  - "tests/cli/test_command_surface.py"
  - "tests/docs/test_pr_doc_examples.py"
  - "tests/pipeline/steps/test_allowed_tools_validation.py"
  - "tests/pipeline/actions/test_dispatch_outcome_wiring.py"
  - "tests/pipeline/test_executor_loop_body.py"
  - "src/squadron/tools/effective.py"
searches:
  - "grep allowed_tools in /Users/manta/source/repos/manta/squadron/src"
  - "list_files src/squadron/tools/**/*.py in /Users/manta/source/repos/manta/squadron"
  - "grep 268|non-sdk-models-in-plan in /Users/manta/source/repos/manta/squadron/project-documents/user/architecture/260-slices.non-sdk-agent-tool-use-openai-compatible-agentic-loop.md"
  - "grep 268 in /Users/manta/source/repos/manta/squadron/project-documents/user/architecture/260-slices.non-sdk-agent-tool-use-openai-compatible-agentic-loop.md"
  - "grep ^(def |async def |class |REVISE|[A-Z_]+ = )|_resolve_prompt|_resolve_feedback_prompt|_dispatch_via_agent|_dispatch_via_session|DispatchFeedbackError|can_read_files|ensure_provider_loaded|get_provider\\( in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/actions/dispatch.py"
  - "grep _resolve_prompt\\b|_resolve_feedback_prompt|_dispatch_via_agent|dispatch_requires_writes|DEFAULT_WRITE_STEP_TOOLS|\\\"feedback\\\"|'feedback' in /Users/manta/source/repos/manta/squadron"
  - "grep allowed_tools|validate_allowed|resolve|feedback in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/loop_resolve.py"
  - "grep allowed_tools|validate_allowed|_RESOLVE_OWNED|def _resolve_messages|dispatch in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/steps/loop.py"
  - "grep _RESOLVE_OWNED_KEYS|def _resolve_messages|StepConfig\\(|validate\\(|step_type=\"dispatch\"|\"dispatch\" in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline"
  - "list_files **/{slices-plan,tasks-plan}.yaml in /Users/manta/source/repos/manta/squadron/src"
  - "grep allowed_tools|revise|feedback|model|review|against|slice|arch|input|requires_writes|kind|tools in /Users/manta/source/repos/manta/squadron/src/squadron/data/pipelines/slices-plan.yaml"
  - "grep embed in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep slice_plan|ARCHITECTURE_DIR|arch_file|slice_info|class ReviewOutputKey|def review_input_files|def latest_review|def review_file|class SliceInfo|def _outputs|INPUT_FILES|AGAINST|CONTEXT_FILES|\\.md\" in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep slice_plan|ARCHITECTURE_DIR|arch_file|slice_info|removesuffix|\\.md\"|class SliceInfo|def resolve_slice_info|def resolve_arch_file in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/commit_plan.py"
  - "grep ARCHITECTURE_DIR|^def |^from|^import|^[A-Z_]+ =  in /Users/manta/source/repos/manta/squadron/src/squadron/review/persistence.py"
  - "grep class SliceInfo|arch_file|slice_plan|def resolve_slice_info|def resolve_arch_file|ARCHITECTURE_DIR in /Users/manta/source/repos/manta/squadron/src"
  - "grep ReviewOutputKey|slice_info|_resolve_slice_inputs|def |inputs\\[|outputs=|input_file in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/actions/review.py"
  - "grep \\.outputs ==|outputs == \\{|\\.outputs\\) == \\{|assert set\\(.*outputs|outputs\\.keys\\(\\)|ReviewOutputKey\\.REVIEW_FILES\\b.*== in /Users/manta/source/repos/manta/squadron/tests"
  - "list_files tests/pipeline/actions/test_review*.py in /Users/manta/source/repos/manta/squadron"
  - "grep outputs\\[|\\.outputs|REVIEW_FILE\\b|INPUT_FILE\\b in /Users/manta/source/repos/manta/squadron/tests/pipeline/actions/test_review_action_parts.py"
  - "grep \"input_file\"|\"input_files\"|\"review_files\"|INPUT_FILES|fold_review_parts|REVIEW_FILES in /Users/manta/source/repos/manta/squadron/tests"
  - "grep \"not registered|Available tools|is not registered|must be a list of tool names|\\bfeedback: review\\b|Revise `|in place\" in /Users/manta/source/repos/manta/squadron/tests"
  - "grep outputs in /Users/manta/source/repos/manta/squadron/tests/pipeline/actions/test_review_action.py"
  - "grep outputs|input_file|review_file in /Users/manta/source/repos/manta/squadron/tests/pipeline/test_loop_accept.py"
  - "grep outputs ==|outputs\\[|\\\"outputs\\\" in /Users/manta/source/repos/manta/squadron/tests"
  - "grep \\\"review_file\\\": |\\\"input_file\\\": |\\\"response\\\": .*,\\s*$|outputs\\) == |== \\{\\\"response\\\" in /Users/manta/source/repos/manta/squadron/tests"
  - "grep max_history|history_chars|budget|requires_writes|can_read_files|runs_squadron_tools|honors_empty_tools|def translate_tool_names|max_iterations|MAX_ITER|budget-exceeded|budget exceeded in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep history|max_iter|_HISTORY|requires_writes|requires-write|requires_write|write_file|squadron tools|DEFAULT|def _run_agentic|def handle_message|_BUDGET|budget in /Users/manta/source/repos/manta/squadron/src/squadron/providers/openai/agent.py"
  - "grep can_read_files|runs_squadron_tools|honors_empty_tools|class ProviderCapabilities|supports_tool_use in /Users/manta/source/repos/manta/squadron/src/squadron/providers/base.py"
  - "grep def translate_tool_names|raise|Unknown|unknown|_MAP|_CANON|^[A-Z_]+ =  in /Users/manta/source/repos/manta/squadron/src/squadron/providers/sdk/tool_names.py"
  - "grep d2de17d7 in /Users/manta/source/repos/manta/squadron/.git"
  - "grep app\\.command\\(|add_typer|typer\\.Typer|def main|register_commands|import .*commands in /Users/manta/source/repos/manta/squadron/src/squadron/cli/app.py"
  - "grep write step|default tool|DEFAULT_WRITE|d2de17d in /Users/manta/source/repos/manta/squadron/.git/logs"
  - "grep write steps|default write|DEFAULT_WRITE_STEP_TOOLS in /Users/manta/source/repos/manta/squadron/DEVLOG.md"
  - "grep commit.*(default|write|tools) in /Users/manta/source/repos/manta/squadron/.git/logs/HEAD"
  - "grep d2de17d in /Users/manta/source/repos/manta/squadron/.git"
  - "grep \\\"--validate\\\"|\\\"-p\\\"|\\\"--param\\\"|\\\"-v\\\"|\\\"--verbose\\\"|def run_command|\\\"--strict\\\" in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/run.py"
  - "grep project\\\", \\\"rm\\\"|\\\"project\\\", \\\"rm\\\"|project rm|\\\"rm\\\"|cf init|\\\"init\\\"|--no-ide|--yes in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep project|\\\"rm\\\"|\\\"init\\\"|--name|--no-ide|--yes|registry in /Users/manta/source/repos/manta/squadron/src/squadron/replay/sandbox.py"
  - "grep \\\"init\\\"|--name|--no-ide|\\\"--yes\\\"|cf_init|\\[\\\"init\\\" in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/onboard.py"
  - "grep no-ide|\"init\"|'init'|\"--name\"|\\bcf init\\b in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep class CfRegistration|def register|\\\"project\\\"|\\\"add\\\"|\\\"init\\\"|--path|--name in /Users/manta/source/repos/manta/squadron/src/squadron/replay"
  - "grep slices-plan|tasks-plan in /Users/manta/source/repos/manta/squadron/docs"
  - "grep sq run slices-plan|sq run tasks-plan|sq tools|allowed_tools in /Users/manta/source/repos/manta/squadron/project-documents/user"
  - "grep COMMANDS\\.md|PIPELINES\\.md|example\\.yaml|CHANGELOG|registered_commands|help_text|\\-\\-help|commands_list|list_commands in /Users/manta/source/repos/manta/squadron/tests"
  - "grep not registered|Available tools|ToolNotRegisteredError|validate_allowed_tools in /Users/manta/source/repos/manta/squadron/tests"
  - "grep ALLOWED_TOOLS_KEY|\"allowed_tools\"|'allowed_tools'|allowed_tools\\b.*\\[\\] in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline"
  - "grep kimi3|kimi25 in /Users/manta/source/repos/manta/squadron/src/squadron/data/models.toml"
  - "grep READ_TOOL_NAMES|WRITE_TOOL_NAMES|read-only|read only|readonly in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "list_files {CHANGELOG.md,docs/COMMANDS.md,docs/PIPELINES.md,src/squadron/cli/commands/tools.py,src/squadron/tools/groups.py,src/squadron/pipeline/actions/revise_context.py} in /Users/manta/source/repos/manta/squadron"
  - "grep list_tools|lookup\\(|is not registered|allowed_tools|def _validate|def load_template|raise ValueError|raise TemplateError in /Users/manta/source/repos/manta/squadron/src/squadron/review/templates/__init__.py"
  - "grep def test_|allowed_tools|list_tools in /Users/manta/source/repos/manta/squadron/tests/review/test_templates.py"
  - "grep ^ in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/actions/dispatch.py"
  - "grep ^ in /Users/manta/source/repos/manta/squadron/src/squadron/providers/openai/agent.py"
  - "grep ProviderCapabilities\\(|runs_squadron_tools=|can_read_files=|honors_empty_tools= in /Users/manta/source/repos/manta/squadron/src/squadron/providers"
  - "grep feedback in /Users/manta/source/repos/manta/squadron/src/squadron/data/pipelines"
  - "grep input_file|input_files|slice_info|review_input_files in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/actions/review.py"
  - "grep feedback in /Users/manta/source/repos/manta/squadron/tests"
  - "grep feedback|input_file|one_shot|_dispatch_via_agent|DispatchAction\\(\\)\\.execute|\\.execute\\( in /Users/manta/source/repos/manta/squadron/tests/pipeline/test_fix_reviewed_pipeline.py"
  - "grep feedback|input_file|DispatchAction|_dispatch_via_agent|make_context|tmp_path in /Users/manta/source/repos/manta/squadron/tests/pipeline/test_implement_plan.py"
  - "grep feedback|input_file|DispatchAction|_dispatch_via_agent|one_shot in /Users/manta/source/repos/manta/squadron/tests/pipeline/test_executor_integration.py"
  - "grep _TOOLS_SUPPRESSED_MESSAGE|_NO_WRITE_TOOL_MESSAGE in /Users/manta/source/repos/manta/squadron/src/squadron/providers/openai/agent.py"
  - "grep 382|_inject_file_contents|def _inject|should_inject_file_bodies in /Users/manta/source/repos/manta/squadron/src/squadron/review"
sectionsInDocument: 35
sectionsCovered: 28
sectionsNotCovered:
  - "D1 \u2014 Groups are a fixed mapping expanded by the two readers of `allowed_tools`"
  - "D2 \u2014 Group names and tool names share one namespace"
  - "D3 \u2014 `sq tools` is one read-only command"
  - "D4 \u2014 The revise prompt embeds its documents for a one-shot provider that cannot read files"
  - "D5 \u2014 The pipelines declare no `allowed_tools`"
  - "D6 \u2014 The review action records its context files"
  - "D7 \u2014 Acceptance is one live run made by hand"
effort: xhigh
turns: 108
promptTokens: 9253685
cachedTokens: 8958622
cacheWriteTokens: 294953
completionTokens: 160414
durationSeconds: 741.9
costUsd: 1.009126
costBasis: provider
runId: run-20261210-p4-30a04118
squadronVersion: 0.25.5
findings:
  - id: F001
    severity: concern
    category: error-handling
    summary: "D4 misdescribes the history guard, so a revise can report success with the file unchanged"
    location: "src/squadron/providers/openai/agent.py:651-670"
    conflictsWith: "project-documents/user/architecture/260-arch.non-sdk-agent-tool-use-openai-compatible-agentic-loop.md"
  - id: F002
    severity: concern
    category: scope
    summary: "D4 covers every one-shot `feedback: review` dispatch, and the no-input case is unspecified"
    location: "project-documents/user/slices/268-slice.non-sdk-models-in-plan-batch-pipelines-tool-groups-and-self-contained-revise-prompts.md:147-149"
  - id: F003
    severity: concern
    category: integration
    summary: "D6 hides a second cf call and breaks an existing test's harness"
    location: "project-documents/user/slices/268-slice.non-sdk-models-in-plan-batch-pipelines-tool-groups-and-self-contained-revise-prompts.md:170"
  - id: F004
    severity: concern
    category: architecture-alignment
    summary: "Review steps can receive `write` and `shell` groups, against the read-only review rule"
    location: "project-documents/user/slices/268-slice.non-sdk-models-in-plan-batch-pipelines-tool-groups-and-self-contained-revise-prompts.md:239"
    conflictsWith: "project-documents/user/architecture/260-arch.non-sdk-agent-tool-use-openai-compatible-agentic-loop.md"
  - id: F005
    severity: concern
    category: dry
    summary: "`DEFAULT_WRITE_STEP_TOOLS` and the new `TOOL_GROUPS` hold the same tool set"
    location: "project-documents/user/slices/268-slice.non-sdk-models-in-plan-batch-pipelines-tool-groups-and-self-contained-revise-prompts.md:125"
  - id: F006
    severity: concern
    category: dry
    summary: "The stem-to-path rule would have three copies, not one"
    location: "src/squadron/integrations/context_forge.py:322-325"
  - id: F007
    severity: concern
    category: proportionality
    summary: "The design is overweight; the cuts are duplicated prose"
    location: "project-documents/user/slices/268-slice.non-sdk-models-in-plan-batch-pipelines-tool-groups-and-self-contained-revise-prompts.md:143-155"
  - id: F008
    severity: concern
    category: error-handling
    summary: "A killed live run leaves a project in the user's Context Forge registry"
    location: "project-documents/user/slices/268-slice.non-sdk-models-in-plan-batch-pipelines-tool-groups-and-self-contained-revise-prompts.md:281-292"
  - id: F009
    severity: note
    category: architecture-alignment
    summary: "Groups expand at runtime as well as at load, which departs from the slice plan's wording"
    location: "project-documents/user/slices/268-slice.non-sdk-models-in-plan-batch-pipelines-tool-groups-and-self-contained-revise-prompts.md:127"
    conflictsWith: "project-documents/user/architecture/260-slices.non-sdk-agent-tool-use-openai-compatible-agentic-loop.md"
  - id: F010
    severity: note
    category: integration
    summary: "The `tool_use = false` path fails before the prompt is sent"
    location: "src/squadron/providers/openai/agent.py:232-235"
  - id: F011
    severity: note
    category: architecture-alignment
    summary: "The lazy-import rationale is contradicted by module-level imports"
    location: "src/squadron/pipeline/actions/dispatch.py:120"
  - id: F012
    severity: note
    category: integration
    summary: "Commit `d2de17d7` is not in this clone's git metadata"
    location: "project-documents/user/slices/268-slice.non-sdk-models-in-plan-batch-pipelines-tool-groups-and-self-contained-revise-prompts.md:66"
  - id: F013
    severity: note
    category: integration
    summary: "The review fold builds its outputs field by field, so \"copies it from the first part\" needs a new line"
    location: "src/squadron/pipeline/actions/review_fold.py:65-82"
  - id: F014
    severity: note
    category: observability
    summary: "The revise WARNING fires on expected paths in normal use"
    location: "project-documents/user/slices/268-slice.non-sdk-models-in-plan-batch-pipelines-tool-groups-and-self-contained-revise-prompts.md:154"
  - id: F015
    severity: note
    category: error-handling
    summary: "Failure modes for the embedded file reads are only partly named"
    location: "project-documents/user/slices/268-slice.non-sdk-models-in-plan-batch-pipelines-tool-groups-and-self-contained-revise-prompts.md:153"
  - id: F016
    severity: note
    category: error-handling
    summary: "An empty architecture path and a missing parent document are not handled"
    location: "project-documents/user/slices/268-slice.non-sdk-models-in-plan-batch-pipelines-tool-groups-and-self-contained-revise-prompts.md:169"
  - id: F017
    severity: note
    category: test-coverage
    summary: "The pipeline-pin test must recurse into nested steps"
    location: "project-documents/user/slices/268-slice.non-sdk-models-in-plan-batch-pipelines-tool-groups-and-self-contained-revise-prompts.md:318"
  - id: F018
    severity: note
    category: operator-walkthrough
    summary: "The live-run walkthrough uses a cf init form the code does not use, and leaves the input documents unspecified"
    location: "project-documents/user/slices/268-slice.non-sdk-models-in-plan-batch-pipelines-tool-groups-and-self-contained-revise-prompts.md:284-286"
  - id: F019
    severity: note
    category: observability
    summary: "The design does not record which documents were embedded in the revise prompt"
    location: "project-documents/user/slices/268-slice.non-sdk-models-in-plan-batch-pipelines-tool-groups-and-self-contained-revise-prompts.md:147"
  - id: F020
    severity: note
    category: architecture-alignment
    summary: "Template `allowed_tools` are not validated at load, which architecture line 76 requires"
    location: "project-documents/user/slices/268-slice.non-sdk-models-in-plan-batch-pipelines-tool-groups-and-self-contained-revise-prompts.md:54"
  - id: F021
    severity: pass
    category: integration
    summary: "The readers of `allowed_tools` are the ones the design names"
    location: "project-documents/user/slices/268-slice.non-sdk-models-in-plan-batch-pipelines-tool-groups-and-self-contained-revise-prompts.md:127-128"
  - id: F022
    severity: pass
    category: integration
    summary: "D5's premise holds in code"
    location: "project-documents/user/slices/268-slice.non-sdk-models-in-plan-batch-pipelines-tool-groups-and-self-contained-revise-prompts.md:157-164"
  - id: F023
    severity: pass
    category: integration
    summary: "D4's capability routing matches the providers"
    location: "project-documents/user/slices/268-slice.non-sdk-models-in-plan-batch-pipelines-tool-groups-and-self-contained-revise-prompts.md:143-146"
---

# Review: slice — slice 268

**Verdict:** CONCERNS
**Model:** claude-haiku-5-5

## Findings

### [CONCERN] D4 misdescribes the history guard, so a revise can report success with the file unchanged

Design line 152 says that if the embedded documents approach `agent.max_history_chars`, "the existing guard ends the loop and the step fails." The code does something else. When history exceeds the limit, `_run_agentic_loop` appends a "finalize now" notice and withdraws tools for the remaining turns (`finalize_now`, lines 562-566). It then returns the model's text and does not raise. The step's outcome comes from `assess_tool_outcome`, which fails a write-required step only when it made zero tool calls (`dispatch_outcome.py:48-49`). So a revise whose first turn was a read, followed by a budget trip, returns `success=True` with the file unchanged. Architecture line 73(b) describes this same finalize-on-budget behavior, so the design contradicts the architecture too. This is rare (the documents alone must exceed 1,000,000 characters), but the design presents it as the bound. Fix: rewrite line 152 to state the real behavior, add a Test Cases line for an over-budget embedded prompt with its expected result, and decide whether a write-required revise that changed no file should fail. The current check reads only telemetry, never the file.

### [CONCERN] D4 covers every one-shot `feedback: review` dispatch, and the no-input case is unspecified

`feedback: review` revises appear in P4, P45, P456, P5, P56, P6, implement, implement-plan, fix-reviewed, findings-addressed-cycle and judge-cycle (`src/squadron/data/pipelines/*.yaml`). Only the two plan pipelines are the slice's stated target. A code review has no `input`: `review.py:866-867` sets `INPUT_FILE` only when `input` is present, and `template_inputs.py:69-71` gives the code template only `diff`. So `review_input_files` is empty (`dispatch.py:1054`), and the "Revise … in place" line is never added. D6 still records the architecture and slice plan for slice-scoped code reviews (`review.py:303-306`). Under D4 the code-fix prompt on a non-SDK model would then embed the architecture and slice plan in full with no file under revision. The design says nothing about this, and Test Cases (lines 306-318) cover only design and tasks revises. Fix: state what the block contains when there are no input files, add a Test Cases line for a code-review revise, or narrow D4 to revises that have an input file and list the other pipelines as out of scope.

### [CONCERN] D6 hides a second cf call and breaks an existing test's harness

D6 takes the slice-plan stem from `get_project().slice_plan`, but `SliceInfo` does not carry it (`review/persistence.py:60-70`), and `resolve_slice_info` discards it (`persistence.py:180-191`). The review action therefore needs a second `cf get --json` per slice review. The design does not say where the call happens or what happens if it fails. `_resolve_slice_inputs` catches only `ValueError` and `TypeError` (`review.py:922`), so a cf error escapes. The existing test `test_review_action_single_file.py` uses `cf_client=MagicMock()` (line 78) and patches only `resolve_slice_info`. Its `get_project().slice_plan` is therefore a MagicMock, and `str()` of it becomes a repr string the helper turns into a bogus context path. The design should say that test must set `get_project().slice_plan`, and should say whether the stem comes from `resolve_slice_info` (an optional `SliceInfo` key) or from a call in the action.

### [CONCERN] Review steps can receive `write` and `shell` groups, against the read-only review rule

Functional requirement line 239 accepts groups on a `review` step, and `steps/review.py:62` validates them through the shared `validate_allowed_tools`. The architecture says reviews use a read-only subset, with "no `write_file`, no `bash`" (arch lines 22 and 96). Nothing enforces that today for explicit names either: `WRITE_TOOL_NAMES` is used only in `dispatch_outcome.py` and `openai/agent.py`. So the groups make the gap easier to reach rather than creating it. Fix: reject `write` and `shell` in the review step's validation, or record the gap as out of scope with the architecture rule.

### [CONCERN] `DEFAULT_WRITE_STEP_TOOLS` and the new `TOOL_GROUPS` hold the same tool set

`DEFAULT_WRITE_STEP_TOOLS` (`src/squadron/tools/builtin/_shared.py:32`) is the union of the `read`, `write` and `shell` members that D1 maps. The design adds a second copy and keeps the two in agreement with D2's equality test, which exists only to police the copy. The project rule is "do not duplicate logic." Fix: define the default as `expand_tool_names(["read", "write", "shell"])`, or build the groups from the existing constants, and drop the copy-checking test.

### [CONCERN] The stem-to-path rule would have three copies, not one

D6 says the stem-to-path rule "moves to one helper in `review/persistence.py` that both call" (line 170), naming only `commit_plan.py`. The same rule already exists in `get_project()` for `fileArch`: a bare name becomes `ARCHITECTURE_DIR/<name>.md` unless it already ends in `.md`. After this slice there would be three copies. The helper belongs beside `ARCHITECTURE_DIR` in `integrations/context_forge.py`, and `get_project()` should call it for `fileArch` as well. `persistence.py` already has index-based `resolve_slice_plan_file` (line 136), which the new helper should sit beside.

### [CONCERN] The design is overweight; the cuts are duplicated prose

The document is 345 lines for a 3/5 slice. Cut these:
- D4 bullets at lines 152-155 restate Test Cases 307-308 and 317 and repeat architecture line 73. The history bullet is also wrong (see the first finding). Keep only the Test Cases lines.
- Prerequisites (62-67) and Interfaces Required (69-73) list the same modules twice.
- API Contracts (184-199) restate the signatures given in prose at 124-131 and 144-146.
- Data Flow (92-114) restates D1 and D4 as diagrams. Keep one form.
- Special Considerations (342-345) repeats the Component Structure row at line 87.
- Verification step 4 (276-279) repeats Technical Requirements (250) and Integration Requirements (254).
- "No cap is added" (328) repeats D4 line 151.

### [CONCERN] A killed live run leaves a project in the user's Context Forge registry

The block registers `sq-268-scratch` in the user's cf registry (line 284) and removes it on the last line. Line 292 says to run the last two lines "whether or not the run passed," but nothing runs if the shell or `sq run` is killed. The directory and registry entry then remain. The sweep in `replay/sandbox.py` only removes projects with the `replay-` prefix (`CF_PROJECT_PREFIX`, line 49), so it would not find this one. Fix: add a `trap ... EXIT` that runs the removal and the `rm -rf`, or name the manual removal commands in the expectation.

### [NOTE] Groups expand at runtime as well as at load, which departs from the slice plan's wording

The plan's entry (line 75) says groups are "expanded at load time so validation and tool telemetry still see concrete names." D1 expands in `validate_allowed_tools` and in `resolve_allowed_tools`, and keeps the stored config as written. The arch amendment (line 36: "validated and read") matches the design, and the telemetry goal is met. The design should say that it departs from the plan's wording and why.

### [NOTE] The `tool_use = false` path fails before the prompt is sent

Design line 234 says such a model "gets the self-contained prompt and then fails the write-required check." The constructor raises `_TOOLS_SUPPRESSED_MESSAGE` before any request is made (`requires_writes` with empty `requested_tools`), so the prompt is never sent. The outcome is the same; the description is wrong.

### [NOTE] The lazy-import rationale is contradicted by module-level imports

Design line 90 says the lazy `squadron.tools` imports keep "pipeline modules" from loading the tools package at import. `dispatch.py:120` imports `squadron.tools.builtin` at module level, and `dispatch_outcome.py:19` does the same, so the package already loads whenever dispatch is imported. The lazy import is harmless, but the stated reason is wrong. Either drop the rationale or state that `dispatch.py` already imports it.

### [NOTE] Commit `d2de17d7` is not in this clone's git metadata

The design cites `d2de17d7` as the source of the default write-step set (also at lines 162 and in the architecture amendment). No `.git` log or object reference contains that hash. The behavior is in the code (`dispatch.py:243-248`, with a test at `test_dispatch_outcome_wiring.py:164`). Cite the subject line or the code location instead of a hash that cannot be checked here.

### [NOTE] The review fold builds its outputs field by field, so "copies it from the first part" needs a new line

D6 (line 173) says `review_fold._outputs` "copies it from the first part." `_outputs` builds a new dict from `paths` and `worst` and copies nothing from the parts. The design should name the new line, for example `outputs[CONTEXT_FILES] = review_context_files(parts[0])`, and say it is written once.

### [NOTE] The revise WARNING fires on expected paths in normal use

D6 (line 172) deliberately writes no key for explicit-`input` reviews and for `plan`-scoped (architecture) reviews (`review.py:303-309`). Line 154 then logs a WARNING for any review that lacks the key, which covers all of those. Every revise of such a review on a non-SDK model logs a warning that says something went wrong. Fix: warn only when the review had a slice and the key is missing (a state written before this slice); log the other cases at DEBUG.

### [NOTE] Failure modes for the embedded file reads are only partly named

Missing files are named (line 153 and Test Cases 308). Unreadable or undecodable files raise `OSError` or `UnicodeDecodeError`, which are not `DispatchFeedbackError`. They fall through to the generic handler, which logs a traceback at ERROR (`dispatch.py:564-572`). A special file (FIFO or device) under the project path would block a worker thread, which is why the tools refuse special files (`tools/builtin/_shared.py:160-177`). Fix: wrap `OSError` and decoding errors in `DispatchFeedbackError`, reject special files as the tools do, and add Test Cases lines for an undecodable file.

### [NOTE] An empty architecture path and a missing parent document are not handled

`get_project()` returns `""` for `arch_file` when `fileArch` is absent (`context_forge.py:320-325`). `_arch_file` drops empty values (`template_inputs.py:44-45`), but D6 appends `slice_info["arch_file"]` unconditionally, so `""` enters `context_files` and every revise of that review fails. Separately, `FILE_INPUT_KEYS` covers only `input` and `against` (`template_inputs.py:22`). A missing slice plan therefore passes review and then fails every revise. Fix: drop empty entries, and check the slice plan's existence where the review checks its other inputs.

### [NOTE] The pipeline-pin test must recurse into nested steps

Both plan pipelines nest their dispatch, review and `resolve` steps under `each`, `loop` and phase `review:` dicts (`slices-plan.yaml:13-39`, `tasks-plan.yaml:13-42`). A test that checks only top-level steps would pass with `allowed_tools` declared inside the loop. Say that the test walks `each`, `loop`, `resolve` and the phase `review` dict.

### [NOTE] The live-run walkthrough uses a cf init form the code does not use, and leaves the input documents unspecified

The walkthrough runs `cf init --name sq-268-scratch --no-ide`. The code's own registration is `cf init --lite --no-ide --name <name>` (`replay/cf_registration.py:59`). The design may be right, but it should say why `--lite` is dropped. Lines 285-286 are placeholders: "a short architecture" and "a slice plan with one small slice" give no format. The operator cannot know what `cf.undesigned_slices` will accept. Point to an existing plan or name the required fields.

### [NOTE] The design does not record which documents were embedded in the revise prompt

Review prompts record what was injected (#382: `review/document_injection.py`, `review/read_record.py`). The embedded revise prompt records only its source. Given the history budget and prompt-size risks, record the embedded paths and character count in the dispatch metadata, following the #382 pattern.

### [NOTE] Template `allowed_tools` are not validated at load, which architecture line 76 requires

The design's statement is accurate: `review/templates/__init__.py:202` copies `allowed_tools` without checking names. But architecture line 76 requires an unknown name in a template to be a load-time error, and that is unmet. The design should record the gap as known and out of scope, not leave it implicit.

### [PASS] The readers of `allowed_tools` are the ones the design names

`resolve_allowed_tools` is the runtime reader for dispatch (`dispatch.py:1175`), review (`review.py:320`) and summary (`summary.py:318, 369`). `classification.py:473` and `isolation_validation.py:29` compare only against `[]`. Each load-time validator calls `validate_allowed_tools` (`steps/dispatch.py:112`, `phase.py:202`, `review.py:62`, `summary.py:77`). The loop `resolve` block is validated through the dispatch validator (`steps/loop.py:238-248`) and built as a plain dict copy (`loop_resolve.py:72-75`).

### [PASS] D5's premise holds in code

A session dispatch with a non-empty `allowed_tools` fails (`dispatch.py:721-732`). A one-shot write step with no declared tools gets `DEFAULT_WRITE_STEP_TOOLS` on a provider with `runs_squadron_tools` (`dispatch.py:243-248`). Neither plan pipeline declares `allowed_tools` (no match in `data/pipelines/slices-plan.yaml` or `tasks-plan.yaml`).

### [PASS] D4's capability routing matches the providers

The openai-compatible provider declares `can_read_files=False` and `runs_squadron_tools=True` (`providers/openai/provider.py:33, 38`). Codex and SDK declare `can_read_files=True` (`codex/provider.py:25`, `sdk/provider.py:64`), so the session route and both native-file providers keep today's prompt. `ensure_provider_loaded` and `get_provider` are used as D4 describes (`dispatch.py:237, 305`). `_resolve_feedback_prompt` is a classmethod with signature `(context, explicit)` (`dispatch.py:1037`), and it raises `DispatchFeedbackError`, which `execute` turns into a failed step (`dispatch.py:527`).

### Run Digest

- Response length: 33025 chars
- Response is newline-free: no
- Tool calls made: 107
- Tool calls failed: 1
- Stop reason: end_turn
- Output budget: backend default
- System prompt: preset+append
- Settings sources: none
- Reasoning characters: 0
- Effort: xhigh
- Turns: 108
- Tokens — prompt / cached / cache write / completion / reasoning: 9253685 / 8958622 / 294953 / 160414 / not computed
- Duration: 741.9 s
- Cost: $1.01 (provider)
- `## Summary` located: yes
- `## Findings` located: yes
- Finding-shaped matches — whole response: 23
- Finding-shaped matches — inside fences: 0
- Finding-shaped matches — in findings section: 23
- Finding-shaped matches — surviving validation: 23

## Resolution

- [CONCERN] D4 misdescribes the history guard: fixed. D4 now states the real behavior (finalize notice, no more tools, result from the existing outcome check) and that the slice changes neither; a Test Cases line covers an over-budget embedded prompt. Not changed: whether a write-required revise that altered no file should fail. That check is existing behavior for every write step and outside this slice.
- [CONCERN] D4 covers every one-shot `feedback: review` dispatch: fixed. D4 embeds only when the review named a file to revise; a code-review revise keeps today's prompt. Listed under Excluded, with a Test Cases line.
- [CONCERN] D6 hides a second cf call: fixed. `SliceInfo` gains an optional `slice_plan_file` that `resolve_slice_info` fills from the `get_project()` result it already holds. No extra call; hand-built `SliceInfo` values and tests that patch `resolve_slice_info` need no change.
- [CONCERN] Review steps can receive `write` and `shell`: recorded as out of scope under Excluded. A review step already accepts `write_file` and `bash` by name; the groups reach the same tools and add no new path. Enforcing the read-only rule is not part of this slice.
- [CONCERN] `DEFAULT_WRITE_STEP_TOOLS` and `TOOL_GROUPS` hold the same set: fixed. `TOOL_GROUPS` is the one definition, in `tools/builtin/_shared.py`; `READ_TOOL_NAMES` and `DEFAULT_WRITE_STEP_TOOLS` are built from it. The copy-checking test is dropped.
- [CONCERN] The stem-to-path rule would have three copies: fixed. One helper in `integrations/context_forge.py`, called by `get_project()` for `fileArch`, by `commit_plan.py` and by `resolve_slice_info`.
- [CONCERN] The design is overweight: applied. Cut the D4 bullets that Test Cases already cover, Interfaces Required, the API signature block, the Data Flow diagrams (now two sentences), the duplicate Special Considerations line, walkthrough step 4 and the repeated "no cap" sentence.
- [CONCERN] A killed live run leaves a project in the registry: fixed. The walkthrough is one script with an `EXIT` trap that removes the entry and the directory, and names the manual commands for a shell killed outright.
- [NOTE] Groups expand at runtime as well as at load: no change. D1 already gives the reason (`loop.resolve` is built outside the load path), and the architecture amendment matches.
- [NOTE] The `tool_use = false` path fails before the prompt is sent: corrected the sentence.
- [NOTE] The lazy-import rationale: removed the sentence.
- [NOTE] Commit `d2de17d7` is not in this clone: rejected. `git cat-file -t d2de17d7` returns `commit` in this repository ("feat: give write steps default tools and a writable Codex sandbox").
- [NOTE] The review fold builds its outputs field by field: reworded. The fold writes the key once, from the first part's list.
- [NOTE] The revise WARNING fires on expected paths: no change. The prose bullet was cut with the overweight finding; the Test Cases line stays. Dispatch cannot tell an older run state from a review that was never slice-scoped.
- [NOTE] Failure modes for the embedded file reads are only partly named: no change. Missing files have Test Cases lines; no material added for a note.
- [NOTE] An empty architecture path and a missing parent document: D6 now drops empty entries, with a Test Cases line. A missing slice plan fails the revise with the path named (existing Test Cases line).
- [NOTE] The pipeline-pin test must recurse: the Test Cases line now says every depth and names the containers.
- [NOTE] The live-run walkthrough's `cf init` form and input documents: no change. The walkthrough is a draft that Phase 6 refines; no material added for a note.
- [NOTE] The design does not record which documents were embedded: rejected. New scope no requirement asks for.
- [NOTE] Template `allowed_tools` are not validated at load: no change. Excluded already states that nothing validates a template's names at load and that groups there are out of scope.
- [PASS] The readers of `allowed_tools` are the ones the design names: no change.
- [PASS] D5's premise holds in code: no change.
- [PASS] D4's capability routing matches the providers: no change.
