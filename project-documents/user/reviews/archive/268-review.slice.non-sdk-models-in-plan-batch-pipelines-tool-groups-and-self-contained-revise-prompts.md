---
docType: review
layer: project
reviewType: slice
slice: non-sdk-models-in-plan-batch-pipelines-tool-groups-and-self-contained-revise-prompts
projectRules: [general.md]
project: squadron
verdict: FAIL
verdictSource: derived
sourceDocument: project-documents/user/slices/268-slice.non-sdk-models-in-plan-batch-pipelines-tool-groups-and-self-contained-revise-prompts.md
aiModel: haiku-xhigh-x2
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20261210
dateUpdated: 20261210
reviewedSha: 21b80848b6a2292c1daa0f23e0cefb2055437115
reviewedBlob: 80456c41d809c508235d44cf92605619d2e8cc9e
reviewedBlobCurrent: false
injected:
  - key: input
    path: "project-documents/user/slices/268-slice.non-sdk-models-in-plan-batch-pipelines-tool-groups-and-self-contained-revise-prompts.md"
    chars: 19907
    sha256: e112a5c81758c07156093532fa6ffe16b1f86799153c0525982ca9fa0b5bb263
    whole: true
  - key: against
    path: "project-documents/user/architecture/260-arch.non-sdk-agent-tool-use-openai-compatible-agentic-loop.md"
    chars: 22441
    sha256: 312c4bee054ebb1b083afd13a7be93b1b9256a4f035e921a19aee6eee9c16952
    whole: true
filesRead:
  - "src/squadron/tools/builtin/_shared.py"
  - "src/squadron/pipeline/actions/dispatch.py"
  - "src/squadron/pipeline/steps/utils.py"
  - "src/squadron/pipeline/actions/tool_support.py"
  - "src/squadron/review/tool_support.py"
  - "src/squadron/tools/registry.py"
  - "src/squadron/tools/__init__.py"
  - "src/squadron/review/templates/__init__.py"
  - "src/squadron/pipeline/review_revise.py"
  - "src/squadron/pipeline/loop_resolve.py"
  - "src/squadron/pipeline/schema.py"
  - "src/squadron/pipeline/steps/loop.py"
  - "src/squadron/pipeline/actions/review_outputs.py"
  - "src/squadron/review/persistence.py"
  - "src/squadron/cli/commands/review.py"
  - "src/squadron/pipeline/actions/review.py"
  - "src/squadron/review/template_inputs.py"
  - "src/squadron/data/pipelines/slices-plan.yaml"
  - "src/squadron/data/pipelines/tasks-plan.yaml"
  - "src/squadron/pipeline/actions/review_fold.py"
  - "src/squadron/pipeline/actions/dispatch_rules.py"
  - "src/squadron/providers/registry.py"
  - "src/squadron/providers/loader.py"
  - "src/squadron/pipeline/usage_capture.py"
  - "src/squadron/data/pipelines/example.yaml"
  - "src/squadron/data/models.toml"
  - "tests/cli/test_command_surface.py"
  - "src/squadron/providers/base.py"
  - "project-documents/user/slices/267-slice.tool-use-discipline-and-diagnosability-for-non-sdk-agents.md"
  - "project-documents/user/architecture/180-slices.pipeline-intelligence.md"
  - "tests/pipeline/actions/test_review_action_single_file.py"
  - "src/squadron/tools/effective.py"
  - "src/squadron/cli/commands/run.py"
  - "src/squadron/integrations/context_forge.py"
  - "src/squadron/pipeline/commit_plan.py"
  - "src/squadron/providers/openai/agent.py"
  - "src/squadron/providers/sdk/tool_names.py"
  - "project-documents/user/architecture/260-slices.non-sdk-agent-tool-use-openai-compatible-agentic-loop.md"
  - "tests/pipeline/steps/test_allowed_tools_validation.py"
  - "tests/providers/sdk/test_tool_less_live.py"
  - "tests/pipeline/actions/test_dispatch_outcome_wiring.py"
  - "tests/pipeline/actions/test_dispatch.py"
  - "tests/pipeline/actions/test_dispatch_ruling.py"
  - "tests/pipeline/test_executor_loop_body.py"
  - "src/squadron/review/review_client.py"
  - "tests/tools/test_cf_tools.py"
  - "tests/conftest.py"
searches:
  - "list_files src/squadron/tools/**/*.py in ."
  - "list_files src/squadron/pipeline/actions/*.py in ."
  - "list_files tests/live/**/*.py in ."
  - "grep READ_TOOL_NAMES|WRITE_TOOL_NAMES|BASH_TOOL_NAME|READ_FILE|LIST_FILES|GREP in src/squadron/tools"
  - "list_files tests/**/test_tool_less_live.py in /Users/manta/source/repos/manta/squadron"
  - "list_files tests/{tools,pipeline/actions,pipeline/steps,cli,live} in /Users/manta/source/repos/manta/squadron"
  - "grep DEFAULT_WRITE_STEP_TOOLS|dispatch_requires_writes|runs_squadron_tools|requires_writes in /Users/manta/source/repos/manta/squadron/src"
  - "grep ^def |^async def |^class |^[A-Z_]+ = |allowed_tools|feedback|DispatchFeedbackError|get_provider|capabilities in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/actions/dispatch.py"
  - "grep def resolve_allowed_tools|def resolve_effective_tools|def validate_allowed_tools|def unpack_inner_steps|allowed_tools|def translate_tool_names|def list_tools|def lookup in /Users/manta/source/repos/manta/squadron/src"
  - "grep StepConfig\\(|unpack_inner_steps\\(|should_inject_file_bodies|can_read_files in /Users/manta/source/repos/manta/squadron/src"
  - "grep ^from |^import |^    from squadron in /Users/manta/source/repos/manta/squadron/src/squadron/tools/cf_tools.py"
  - "grep squadron\\.pipeline|squadron\\.providers|from squadron import in /Users/manta/source/repos/manta/squadron/src/squadron/tools"
  - "grep resolve|allowed_tools|unpack_inner_steps|StepConfig\\( in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/steps/loop.py"
  - "grep resolve|RESOLVE in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/loop_config.py"
  - "grep class SliceInfo|arch_file|slice_plan|def resolve_slice_info|get_project|SliceInfo\\(|class ProjectInfo in /Users/manta/source/repos/manta/squadron/src"
  - "grep ReviewOutputKey|resolve_slice_info|outputs\\[|outputs=|input_file|against|slice_info|SliceInfo in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/actions/review.py"
  - "grep INPUT_FILES|REVIEW_FILES|UNSAVED_PARTS|def _aggregate|def _combine|def _merge|ActionResult\\( in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/actions/review.py"
  - "grep feedback|allowed_tools|review|dispatch in /Users/manta/source/repos/manta/squadron/src/squadron/data/pipelines"
  - "grep INPUT_FILES|REVIEW_FILES|UNSAVED_PARTS|ReviewOutputKey\\. in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep def get_provider|def ensure_provider_loaded|_PROVIDERS|def list_providers in /Users/manta/source/repos/manta/squadron/src/squadron/providers"
  - "grep ensure_provider_loaded\\(|import squadron\\.providers|from squadron\\.providers import|bootstrap_providers|register_provider\\( in /Users/manta/source/repos/manta/squadron/src"
  - "grep squadron\\.providers\\.(openai|sdk|codex)\\b|from squadron\\.providers import (openai|sdk|codex) in /Users/manta/source/repos/manta/squadron/src"
  - "grep openai|ensure_provider|import in /Users/manta/source/repos/manta/squadron/src/squadron/providers/__init__.py"
  - "grep app\\.command\\(|add_typer|register_commands|test_command_surface|COMMAND_SURFACE|\"tools\" in /Users/manta/source/repos/manta/squadron"
  - "grep kimi3|kimi25 in /Users/manta/source/repos/manta/squadron"
  - "grep kimi3|kimi25|^\\[models\\.|^\\[aliases|haiku-xhigh\\]|fable-medium\\] in /Users/manta/source/repos/manta/squadron/src/squadron/data/models.toml"
  - "grep app\\.command\\(|add_typer\\(|^from squadron\\.cli\\.commands in /Users/manta/source/repos/manta/squadron/src/squadron/cli/app.py"
  - "list_files tests/**/test_command_surface.py in /Users/manta/source/repos/manta/squadron"
  - "grep def test_|COMMANDS|expected|\"review\"|sorted|len\\( in /Users/manta/source/repos/manta/squadron/tests/cli/test_command_surface.py"
  - "grep \"--validate\"|validate:|\"-p\"|--param in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/run.py"
  - "grep \"project\", \"rm\"|project_app|def project_rm|\\\"rm\\\" in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "list_files docs/{COMMANDS,PIPELINES}.md in /Users/manta/source/repos/manta/squadron"
  - "list_files {CHANGELOG.md,DEVLOG.md,docs/*.md} in /Users/manta/source/repos/manta/squadron"
  - "grep SQ_LIVE|pytest\\.mark\\.skip|skipif|markers|addopts|\\blive\\b in /Users/manta/source/repos/manta/squadron"
  - "grep in place|_resolve_feedback_prompt|_resolve_prompt\\(|feedback.*review|Revise ` in /Users/manta/source/repos/manta/squadron/tests"
  - "grep class ToolDescriptor|description:|name: str|parameters:|factory: in /Users/manta/source/repos/manta/squadron/src/squadron/tools/models.py"
  - "grep Production Database Protection in /Users/manta/source/repos/manta/squadron/project-documents"
  - "grep 267|268|tool group|Tool group|20260927|\\(c\\) in /Users/manta/source/repos/manta/squadron/project-documents/user/architecture/260-slices.non-sdk-agent-tool-use-openai-compatible-agentic-loop.md"
  - "grep tool groups|Tool groups|allowed_tools.*group|group.*allowed_tools|translate_tool_names|20260927 in /Users/manta/source/repos/manta/squadron/project-documents/user"
  - "grep translate|canonical in /Users/manta/source/repos/manta/squadron/project-documents/user/slices/267-slice.tool-use-discipline-and-diagnosability-for-non-sdk-agents.md"
  - "grep group|allowed_tools|slices-plan|tasks-plan|feedback: review in /Users/manta/source/repos/manta/squadron/project-documents/user/architecture/180-slices.pipeline-intelligence.md"
  - "grep positional|required param|first_required|args\\[0\\]|pipeline_args|target_arg in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/run.py"
  - "grep passed.*accepted.*flagged|accepted.*flagged|flagged.*accepted|\"accepted\"|Passed:|flagged: in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline"
  - "grep \\.outputs == \\{|outputs == \\{|\"input_file\": |SliceInfo\\(|arch_file=|\"arch_file\": in /Users/manta/source/repos/manta/squadron/tests"
  - "grep list_tools|tools\\.lookup|validate_allowed_tools|is not registered|TemplateValidationError\\( in /Users/manta/source/repos/manta/squadron/src/squadron/review"
  - "grep from squadron\\.pipeline|import squadron\\.pipeline in /Users/manta/source/repos/manta/squadron/src/squadron/config"
  - "grep \\.yaml|Path\\(|exists\\(\\)|is_file\\(\\)|resolve_pipeline_path|load_pipeline\\( in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/run.py"
  - "grep ^ in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/actions/dispatch.py"
  - "grep 382 in /Users/manta/source/repos/manta/squadron/src/squadron/review"
  - "grep def load_pipeline|def _resolve_path|suffix|\\.yaml|Path\\(name|is_file in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/loader.py"
  - "grep get_provider\\( in /Users/manta/source/repos/manta/squadron/src"
  - "grep max_history_chars in /Users/manta/source/repos/manta/squadron/src"
  - "grep _history_chars\\s*(\\+|=)|_history_chars \\+= in /Users/manta/source/repos/manta/squadron/src/squadron/providers/openai/agent.py"
  - "list_files tests/tools/*.py in /Users/manta/source/repos/manta/squadron"
  - "list_files tests/pipeline/steps/*.py in /Users/manta/source/repos/manta/squadron"
  - "list_files tests/pipeline/actions/test_dispatch*.py in /Users/manta/source/repos/manta/squadron"
  - "list_files src/squadron/tools/**/*.py in ."
  - "grep validate_allowed_tools|unpack_inner_steps|DEFAULT_WRITE_STEP_TOOLS|dispatch_requires_writes|translate_tool_names|READ_TOOL_NAMES|requires_writes in /Users/manta/source/repos/manta/squadron"
  - "list_files src/squadron/pipeline/**/*.py in ."
  - "grep StepConfig\\( in /Users/manta/source/repos/manta/squadron/src"
  - "grep def |DispatchFeedbackError|REVISE_GUIDANCE|allowed_tools|runs_squadron_tools|can_read_files|capabilities in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/actions/dispatch.py"
  - "grep class SliceInfo|def resolve_slice_info|arch_file|slice_plan|get_project|class ProjectInfo|def resolve_slice_info in /Users/manta/source/repos/manta/squadron/src"
  - "grep ReviewOutputKey|resolve_slice_info|SliceInfo|against|INPUT_FILES|split|def |outputs\\[ in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/actions/review.py"
  - "grep SliceInfo\\b|SliceInfo\\(|slice_plan in /Users/manta/source/repos/manta/squadron"
  - "grep SliceInfo\\(|SliceInfo = |: SliceInfo|\"slice_name\":|slice_name=|\"arch_file\":|arch_file= in /Users/manta/source/repos/manta/squadron"
  - "grep fold_review_parts|CONTEXT_FILES|context_files|_outputs\\( in /Users/manta/source/repos/manta/squadron"
  - "grep allowed_tools in /Users/manta/source/repos/manta/squadron/src/squadron/review"
  - "grep ^allowed_tools:|^\\s*allowed_tools: in /Users/manta/source/repos/manta/squadron"
  - "list_files **/{slices-plan,tasks-plan}.yaml in /Users/manta/source/repos/manta/squadron"
  - "list_files **/{test_command_surface,test_tool_less_live}.py in /Users/manta/source/repos/manta/squadron/tests"
  - "list_files **/{COMMANDS,PIPELINES}.md in /Users/manta/source/repos/manta/squadron"
  - "grep 268|tool group|Tool group|allowed_tools|sq tools|self-contained|Self-contained in /Users/manta/source/repos/manta/squadron/project-documents/user/architecture/260-slices.non-sdk-agent-tool-use-openai-compatible-agentic-loop.md"
  - "grep ^from squadron|^import squadron|^\\s+from squadron\\.(pipeline|providers|review|cli) in /Users/manta/source/repos/manta/squadron/src/squadron/tools"
  - "grep ^from squadron\\.(tools|pipeline\\.steps)|^import squadron\\.tools in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline"
  - "grep resolve_step|resolve_config|RESOLVE|def validate|validate_allowed_tools|allowed_tools in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/steps/loop.py"
  - "grep CLAUDECODE in /Users/manta/source/repos/manta/squadron/src"
  - "grep \"project\"|\\[\"rm\"|project rm|\"rm\" in /Users/manta/source/repos/manta/squadron/src/squadron/integrations"
  - "grep add_typer|app\\.add_typer|command\\(\"|app\\.command\\( in /Users/manta/source/repos/manta/squadron/src/squadron/cli/app.py"
  - "grep (?i)claude_?code in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/run.py"
  - "grep project rm|project\\\", \\\"rm|\\\"project\\\", \\\"rm\\\"|project delete|project remove in /Users/manta/source/repos/manta/squadron"
  - "grep (?i)inside a claude|claude code session|CLAUDE_CODE|CLAUDECODE|running under claude in /Users/manta/source/repos/manta/squadron/src"
  - "grep in place|feedback in /Users/manta/source/repos/manta/squadron/tests"
  - "grep COMMANDS\\.md|PIPELINES\\.md|registered_commands|list_commands|CHANGELOG in /Users/manta/source/repos/manta/squadron/tests"
  - "grep can_read_files|runs_squadron_tools in /Users/manta/source/repos/manta/squadron/src"
  - "grep outputs ==|\\.outputs\\)\\s*==|outputs == \\{|assert .*\\.outputs\\b.*== \\{|fold_review_parts in /Users/manta/source/repos/manta/squadron/tests"
  - "grep TypedDict|SliceInfo\\b.*\\{\\s*$|: SliceInfo = \\{ in /Users/manta/source/repos/manta/squadron/tests"
  - "grep SliceInfo in /Users/manta/source/repos/manta/squadron/tests/recipes/test_hand_run_entry.py"
  - "grep kimi3|kimi25 in /Users/manta/source/repos/manta/squadron"
  - "grep def load_pipeline|\\.yaml|is_file|Path\\( in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/loader.py"
  - "grep d2de17d7|#211 in /Users/manta/source/repos/manta/squadron"
  - "grep default tool|default tools|(#213) in /Users/manta/source/repos/manta/squadron/CHANGELOG.md"
  - "grep d2de17d7|default tools for write|DEFAULT_WRITE_STEP_TOOLS in /Users/manta/source/repos/manta/squadron/project-documents/user"
  - "grep def get_provider|def ensure_provider_loaded|raise |_PROVIDERS|def list_providers in /Users/manta/source/repos/manta/squadron/src/squadron/providers"
  - "grep context\\.cf_client|cf_client in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/actions/dispatch.py"
  - "grep ensure_provider_loaded in /Users/manta/source/repos/manta/squadron/src"
  - "grep inject_documents|def _inject_file_contents|MAX_INJECT|max_inject|_MAX_|truncat in /Users/manta/source/repos/manta/squadron/src/squadron/review"
  - "grep _resolve_prompt\\( in /Users/manta/source/repos/manta/squadron/src"
  - "grep review|allowed_tools|expand|StepConfig|known_keys in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/steps/phase.py"
  - "grep def expand|StepConfig\\(|allowed_tools in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/executor.py"
  - "grep allowed_tools|tools\\s*=\\s*\\[|^tools: in /Users/manta/source/repos/manta/squadron/src"
  - "grep allowed_tools|\\\"tools\\\"|\\['tools'\\]|get\\(\\\"tools\\\" in /Users/manta/source/repos/manta/squadron/src/squadron/review/recipes"
  - "list_files src/squadron/**/*recipe*.py in /Users/manta/source/repos/manta/squadron"
  - "grep allowed_tools|tools in /Users/manta/source/repos/manta/squadron/src/squadron/recipes"
  - "grep class ToolDescriptor|description|name: str|factory in /Users/manta/source/repos/manta/squadron/src/squadron/tools/models.py"
  - "grep ^from squadron\\.providers\\.(openai|sdk|codex)|^import squadron\\.providers\\.(openai|sdk|codex)|providers\\.openai import|import_module\\(.*providers in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep materialize\\(|ToolNotRegisteredError in /Users/manta/source/repos/manta/squadron/src/squadron/providers/openai"
  - "grep HOME|autouse|REAL_HOME in /Users/manta/source/repos/manta/squadron/tests/_hermetic.py"
  - "grep REAL_HOME|HOME\"|setenv\\(\"HOME\"|autouse=True in /Users/manta/source/repos/manta/squadron/tests/conftest.py"
  - "grep host_cf in /Users/manta/source/repos/manta/squadron"
turns: 207
promptTokens: 16603175
cachedTokens: 16034198
cacheWriteTokens: 568775
completionTokens: 300065
durationSeconds: 1377.1
costUsd: 1.831181
runId: run-20261210-p4-30a04118
squadronVersion: 0.25.5
findings:
  - id: F001
    severity: fail
    category: integration
    summary: "The revise prompt treats `SliceInfo.slice_plan` as a readable path, but it is a bare Context Forge stem"
    location: "src/squadron/integrations/context_forge.py:333"
  - id: F002
    severity: fail
    category: integration
    summary: "The one-shot capability lookup calls `get_provider` before the provider is loaded"
    location: "src/squadron/providers/registry.py:22"
  - id: F003
    severity: concern
    category: under-specification
    summary: "A split tasks review loses its context files because the fold builds its outputs from scratch"
    location: "src/squadron/pipeline/actions/review_fold.py:65-82"
  - id: F004
    severity: concern
    category: under-specification
    summary: "`SliceInfo` gains a required key, but a second constructor is not in the design"
    location: "src/squadron/cli/commands/review.py:1125"
  - id: F005
    severity: concern
    category: test-coverage
    summary: "An existing test pins the exact review outputs, so it breaks under D6, contrary to the design's claim"
    location: "tests/pipeline/actions/test_review_action_single_file.py:111"
  - id: F006
    severity: concern
    category: accuracy
    summary: "D4 misdescribes the review path's injection rule and diverges from it"
    location: "src/squadron/review/tool_support.py:34"
  - id: F007
    severity: concern
    category: alignment
    summary: "Groups add a second declaration vocabulary, which the architecture rejected"
    location: "/Users/manta/source/repos/manta/squadron/project-documents/user/slices/268-slice.non-sdk-models-in-plan-batch-pipelines-tool-groups-and-self-contained-revise-prompts.md:123-131"
    conflictsWith: "project-documents/user/architecture/260-arch.non-sdk-agent-tool-use-openai-compatible-agentic-loop.md"
  - id: F008
    severity: concern
    category: under-specification
    summary: "The `loop.resolve` block bypasses the expansion the design relies on"
    location: "src/squadron/pipeline/steps/loop.py:244"
  - id: F009
    severity: concern
    category: error-handling
    summary: "Group names in review templates are never validated, so a typo is silently dropped"
    location: "src/squadron/review/templates/__init__.py:202"
    conflictsWith: "project-documents/user/architecture/260-arch.non-sdk-agent-tool-use-openai-compatible-agentic-loop.md"
  - id: F010
    severity: concern
    category: error-handling
    summary: "An older run state silently drops the parent documents from the revise prompt"
    location: "/Users/manta/source/repos/manta/squadron/project-documents/user/slices/268-slice.non-sdk-models-in-plan-batch-pipelines-tool-groups-and-self-contained-revise-prompts.md:119"
    conflictsWith: "project-documents/user/architecture/260-arch.non-sdk-agent-tool-use-openai-compatible-agentic-loop.md"
  - id: F011
    severity: concern
    category: under-specification
    summary: "The design does not restate the history-budget NFR that the new prompt falls under"
    location: "project-documents/user/slices/268-slice.non-sdk-models-in-plan-batch-pipelines-tool-groups-and-self-contained-revise-prompts.md:150"
  - id: F012
    severity: concern
    category: test-coverage
    summary: "The live acceptance test fails a passing run"
    location: "project-documents/user/slices/268-slice.non-sdk-models-in-plan-batch-pipelines-tool-groups-and-self-contained-revise-prompts.md:176"
  - id: F013
    severity: concern
    category: alignment
    summary: "The live test's teardown deletes a Context Forge record in a store the design does not name"
    location: "project-documents/user/slices/268-slice.non-sdk-models-in-plan-batch-pipelines-tool-groups-and-self-contained-revise-prompts.md:176"
  - id: F014
    severity: concern
    category: architecture
    summary: "D5 relies on a default the architecture forbids"
    location: "project-documents/user/slices/268-slice.non-sdk-models-in-plan-batch-pipelines-tool-groups-and-self-contained-revise-prompts.md:155-162"
    conflictsWith: "project-documents/user/architecture/260-arch.non-sdk-agent-tool-use-openai-compatible-agentic-loop.md"
  - id: F015
    severity: concern
    category: alignment
    summary: "D4 rejects `cf build --embed`, which the slice plan says to use"
    location: "project-documents/user/slices/268-slice.non-sdk-models-in-plan-batch-pipelines-tool-groups-and-self-contained-revise-prompts.md:153"
    conflictsWith: "project-documents/user/architecture/260-slices.non-sdk-agent-tool-use-openai-compatible-agentic-loop.md"
  - id: F016
    severity: concern
    category: testing
    summary: "`sq tools` has no test case, and the test file the design names does not fit"
    location: "project-documents/user/slices/268-slice.non-sdk-models-in-plan-batch-pipelines-tool-groups-and-self-contained-revise-prompts.md:141"
  - id: F017
    severity: concern
    category: verification
    summary: "The walkthrough's test command skips the suites the design changes"
    location: "project-documents/user/slices/268-slice.non-sdk-models-in-plan-batch-pipelines-tool-groups-and-self-contained-revise-prompts.md:277"
  - id: F018
    severity: concern
    category: verification
    summary: "The live test as written cannot see the user's models or credentials"
    location: "project-documents/user/slices/268-slice.non-sdk-models-in-plan-batch-pipelines-tool-groups-and-self-contained-revise-prompts.md:176"
  - id: F019
    severity: concern
    category: verification
    summary: "Teardown runs `cf project rm` without the flag the repo uses"
    location: "src/squadron/replay/sandbox.py:155"
  - id: F020
    severity: note
    category: accuracy
    summary: "The value claim overstates what one parameter changes"
    location: "project-documents/user/slices/268-slice.non-sdk-models-in-plan-batch-pipelines-tool-groups-and-self-contained-revise-prompts.md:42"
  - id: F021
    severity: note
    category: accuracy
    summary: "The plan-entry text D5 quotes is not in the plan, and the plan update is not in scope"
    location: "project-documents/user/slices/268-slice.non-sdk-models-in-plan-batch-pipelines-tool-groups-and-self-contained-revise-prompts.md:158-162"
  - id: F022
    severity: note
    category: accuracy
    summary: "Two dependency claims are inaccurate or unexplained"
    location: "project-documents/user/slices/268-slice.non-sdk-models-in-plan-batch-pipelines-tool-groups-and-self-contained-revise-prompts.md:66"
  - id: F023
    severity: note
    category: test-coverage
    summary: "Test coverage claims for `sq tools` are wrong or missing"
    location: "project-documents/user/slices/268-slice.non-sdk-models-in-plan-batch-pipelines-tool-groups-and-self-contained-revise-prompts.md:141"
  - id: F024
    severity: note
    category: proportionality
    summary: "Group membership duplicates constants that already exist"
    location: "project-documents/user/slices/268-slice.non-sdk-models-in-plan-batch-pipelines-tool-groups-and-self-contained-revise-prompts.md:126"
  - id: F025
    severity: note
    category: dependency-direction
    summary: "Expansion code in `schema.py` and `steps/utils.py` must import lazily"
    location: "project-documents/user/slices/268-slice.non-sdk-models-in-plan-batch-pipelines-tool-groups-and-self-contained-revise-prompts.md:84"
  - id: F026
    severity: note
    category: under-specification
    summary: "The resolve step's prompt names a different file from the one the block embeds"
    location: "project-documents/user/slices/268-slice.non-sdk-models-in-plan-batch-pipelines-tool-groups-and-self-contained-revise-prompts.md:152"
  - id: F027
    severity: note
    category: error-handling
    summary: "Encoding and directory errors on embedded files are not covered"
    location: "project-documents/user/slices/268-slice.non-sdk-models-in-plan-batch-pipelines-tool-groups-and-self-contained-revise-prompts.md:151"
  - id: F028
    severity: note
    category: alignment
    summary: "The frontmatter `interfaces` list is empty, but the body lists provided interfaces"
    location: "project-documents/user/slices/268-slice.non-sdk-models-in-plan-batch-pipelines-tool-groups-and-self-contained-revise-prompts.md:10"
  - id: F029
    severity: note
    category: correctness
    summary: "A missing context key silently yields no parent documents"
    location: "project-documents/user/slices/268-slice.non-sdk-models-in-plan-batch-pipelines-tool-groups-and-self-contained-revise-prompts.md:119"
  - id: F030
    severity: note
    category: under-specification
    summary: "The listing branch skips the existence check that D4 requires"
    location: "project-documents/user/slices/268-slice.non-sdk-models-in-plan-batch-pipelines-tool-groups-and-self-contained-revise-prompts.md:147"
  - id: F031
    severity: note
    category: alignment
    summary: "D6's rejection of cf for dispatch rests on a false premise"
    location: "project-documents/user/slices/268-slice.non-sdk-models-in-plan-batch-pipelines-tool-groups-and-self-contained-revise-prompts.md:171"
  - id: F032
    severity: note
    category: alignment
    summary: "The default-write-tools citation does not match the history"
    location: "project-documents/user/slices/268-slice.non-sdk-models-in-plan-batch-pipelines-tool-groups-and-self-contained-revise-prompts.md:67"
  - id: F033
    severity: note
    category: architecture
    summary: "Groups let a review template name `shell`"
    location: "project-documents/user/slices/268-slice.non-sdk-models-in-plan-batch-pipelines-tool-groups-and-self-contained-revise-prompts.md:47"
  - id: F034
    severity: note
    category: integration
    summary: "A module-scope import would load the whole tools package from pipeline code"
    location: "project-documents/user/slices/268-slice.non-sdk-models-in-plan-batch-pipelines-tool-groups-and-self-contained-revise-prompts.md:84"
  - id: F035
    severity: note
    category: under-specification
    summary: "`_resolve_feedback_prompt` also needs the capability"
    location: "project-documents/user/slices/268-slice.non-sdk-models-in-plan-batch-pipelines-tool-groups-and-self-contained-revise-prompts.md:110"
  - id: F036
    severity: note
    category: integration
    summary: "Context files can duplicate the target or have no target"
    location: "project-documents/user/slices/268-slice.non-sdk-models-in-plan-batch-pipelines-tool-groups-and-self-contained-revise-prompts.md:107"
  - id: F037
    severity: note
    category: failure-modes
    summary: "An undecodable document falls outside the handled failures"
    location: "project-documents/user/slices/268-slice.non-sdk-models-in-plan-batch-pipelines-tool-groups-and-self-contained-revise-prompts.md:151"
  - id: F038
    severity: note
    category: correctness
    summary: "\"Resolution failed\" is ambiguous in D6"
    location: "project-documents/user/slices/268-slice.non-sdk-models-in-plan-batch-pipelines-tool-groups-and-self-contained-revise-prompts.md:169"
  - id: F039
    severity: note
    category: operator
    summary: "The live test's pass rule depends on the model's first verdict"
    location: "project-documents/user/slices/268-slice.non-sdk-models-in-plan-batch-pipelines-tool-groups-and-self-contained-revise-prompts.md:176"
  - id: F040
    severity: note
    category: alignment
    summary: "The delimiter claim is inaccurate"
    location: "project-documents/user/slices/268-slice.non-sdk-models-in-plan-batch-pipelines-tool-groups-and-self-contained-revise-prompts.md:149"
  - id: F041
    severity: note
    category: architecture
    summary: "The SDK and Codex one-shot prompts change"
    location: "project-documents/user/slices/268-slice.non-sdk-models-in-plan-batch-pipelines-tool-groups-and-self-contained-revise-prompts.md:147"
  - id: F042
    severity: note
    category: proportionality
    summary: "Restated scope and speculative provides"
    location: "project-documents/user/slices/268-slice.non-sdk-models-in-plan-batch-pipelines-tool-groups-and-self-contained-revise-prompts.md:34-38"
  - id: F043
    severity: note
    category: testing
    summary: "Several decided cases have no Test Case line"
    location: "project-documents/user/slices/268-slice.non-sdk-models-in-plan-batch-pipelines-tool-groups-and-self-contained-revise-prompts.md:286-303"
---

# Review: slice — slice 268

**Verdict:** FAIL
**Model:** haiku-xhigh-x2

## Recipe

Recipe `haiku-xhigh-x2`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh, 1 of 2 | review | haiku-xhigh | claude-haiku-5-5 | ok | 23 findings | $0.8211 |
| review haiku-xhigh, 2 of 2 | review | haiku-xhigh | claude-haiku-5-5 | ok | 30 findings | $1.0058 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 29 → 19 findings | $0.0043 |

## Findings

### [FAIL] The revise prompt treats `SliceInfo.slice_plan` as a readable path, but it is a bare Context Forge stem

The design puts `SliceInfo.slice_plan` into `CONTEXT_FILES` (design lines 107, 168) and expects the revise prompt to embed it (line 241). `get_project()` normalizes `fileArch` to `{ARCHITECTURE_DIR}/{name}.md` (context_forge.py:320-325) but passes `fileSlicePlan` through raw (line 333). `pipeline/commit_plan.py:362-366` states that Context Forge reports the plan as a bare stem and prefixes `ARCHITECTURE_DIR` before use. A raw stem read relative to `cwd` is missing, so `revise_context_block` raises `DispatchFeedbackError` (line 151). Every one-shot revise on a project with a slice plan set fails. The same unset value is normal: `commit_plan.py:363` guards it, and `template_inputs.py:44-45` drops an empty `arch_file`. The design must resolve the plan the way `commit_plan.py:363-366` does and drop empty entries. The test list (lines 287-303) uses mocked paths, so no test would catch this. Add one that uses the real `ProjectInfo` shape.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "`slice_plan` is a bare Context Forge stem, but the design embeds it as a path" (src/squadron/integrations/context_forge.py:333)

D6 fills `SliceInfo.slice_plan` from `ProjectInfo.slice_plan` (design :168), and :167 says `CONTEXT_FILES` holds project-relative paths. `get_project()` normalizes `fileArch` to `ARCHITECTURE_DIR/<name>.md` (`context_forge.py:320-325`) but returns `fileSlicePlan` raw (:333). `commit_plan.py:362-366` says cf "reports the plan as a bare stem" and adds the directory and `.md` itself. Used as written, the embed reads a path that does not exist, so every non-SDK revise of a slice or tasks review fails with `DispatchFeedbackError`. An empty value (no plan or arch set) gives `""`. `cwd / ""` is the directory, so that fails as well. Normalize in one place, as `get_project` already does for arch, drop empty entries, and add an empty-value Test Case. The live run would hit this on its first revise.

### [FAIL] The one-shot capability lookup calls `get_provider` before the provider is loaded

Design line 146 says `_dispatch_via_agent` passes `get_provider(...).capabilities` into `_resolve_prompt`, and D4 applies this to every one-shot dispatch. In `_dispatch_via_agent`, `_resolve_prompt` runs at `dispatch.py:1179`. The provider's `ensure_provider_loaded` call happens later, inside `one_shot_dispatch_with_telemetry` at `dispatch.py:236-237`. `get_provider` raises `KeyError` for an unloaded provider (`registry.py:22-24`). `providers/__init__.py` imports no provider module, and the openai provider registers only when `ensure_provider_loaded` imports it (`providers/loader.py:18-24`). The SDK provider is imported by `dispatch.py:118`, so the default SDK path still works. A non-SDK dispatch in a fresh process raises `KeyError` at line 1179. `DispatchAction.execute` converts that into a failed step (`dispatch.py:537-543`). Because the lookup runs for every one-shot call, the design phase itself fails, so the batch cannot start. Every other `get_provider` call site in `src` ensures the provider first (`usage_capture.py:61-63` is the pattern). The design should call `ensure_provider_loaded` before the lookup, and read capabilities only when the step has `feedback` set.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "The capability lookup raises `KeyError` on an unloaded provider" (src/squadron/providers/registry.py:16-24)

D4 has `_dispatch_via_agent` pass `get_provider(...).capabilities` (design :146). `get_provider` raises `KeyError` for an unregistered name (`registry.py:24`), and the OpenAI provider loads lazily (`providers/loader.py:18-24`). `one_shot_dispatch_with_telemetry` calls `ensure_provider_loaded` at `dispatch.py:237`, but that runs after `_resolve_prompt` in `_dispatch_via_agent` (`dispatch.py:1179`). A process whose first model call is a revise, such as a resumed run, gets the `KeyError`, which `execute` turns into a failed step (`dispatch.py:537`). The argument is a profile, not a provider, so the lookup needs `get_profile(profile_name).provider` plus `ensure_provider_loaded`, as `usage_capture.effort_sent_by_profile` does (`usage_capture.py:56-63`). Name that helper in D4.

### [CONCERN] A split tasks review loses its context files because the fold builds its outputs from scratch

Design line 170 says a split tasks review "writes the key once", and the Component table (lines 89-90) lists only `review_outputs.py` and `actions/review.py`. `_part_result` writes `CONTEXT_FILES` per part (`review.py:861-867`), but `fold_review_parts` builds the folded `outputs` from scratch (`review_fold.py:67-81`) and drops per-part keys. Split tasks reviews are the normal `tasks` path (`template_inputs.py:63`, `fans_out=True`). Without a fold change, the revise of a split review gets no parent documents, and test line 299 fails. Add `review_fold.py` to the component table and state that `_outputs` sets `CONTEXT_FILES`.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "Split-review context is dropped by the multi-part fold" (src/squadron/pipeline/actions/review_fold.py:65-82)

D6 says a split tasks review "writes the key once; its parts share the same context files" (design :170). `_part_result` (src/squadron/pipeline/actions/review.py:851-898) builds per-part outputs, but `fold_review_parts` (review.py:396) rebuilds the folded outputs from named keys only (`review_fold.py:65-82`): response, input files, review files, input file, review file, unsaved parts. A `context_files` key set on each part is discarded. A revise of a split review then gets no parent documents, and nothing fails unless the Test Cases line at :299 is written. `review_fold.py` is absent from the Component Structure table (:80-91). The fix is to copy the key from `parts[0]` in `_outputs`, since every part shares it.

### [CONCERN] `SliceInfo` gains a required key, but a second constructor is not in the design

Design line 88 adds `slice_plan` to `SliceInfo` and names only `review/persistence.py`. `_arch_slice_info` at `cli/commands/review.py:1125-1133` builds a `SliceInfo` literal with no `get_project()` call. A required `TypedDict` key breaks it under pyright, and line 247 requires zero pyright errors. The design must choose between `NotRequired` and a value for the arch-failure artifact. An empty value is a silent fallback under the project rules, so `NotRequired` is the better choice.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "A production `SliceInfo` literal is not accounted for" (src/squadron/cli/commands/review.py:1125-1133)

D6 adds `slice_plan` as a required key of the `SliceInfo` TypedDict. Component Structure (:88) lists only `review/persistence.py`. `_arch_slice_info` in the CLI builds a `SliceInfo(...)` literal with no `slice_plan`. The new key breaks pyright, which the design requires at zero errors (:247). Name the file and say what value an arch-only `SliceInfo` should carry.

### [CONCERN] An existing test pins the exact review outputs, so it breaks under D6, contrary to the design's claim

Design line 252 says existing review tests pass without edits apart from `SliceInfo` fixtures. `test_single_task_file_review_is_unchanged` asserts the full `outputs` dict (lines 111-115). It is a tasks review whose `against` is the design file, so D6 adds `CONTEXT_FILES` and the assertion fails. Its `_SLICE_INFO` fixture (lines 35-43) also has no `slice_plan`, so reading that key raises `KeyError`. The design must list this test as an edit.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "An exact-output test breaks, and the design says nothing breaks" (tests/pipeline/actions/test_review_action_single_file.py:111-115)

Design :252 says existing review tests "pass without edits, apart from `SliceInfo` fixtures that gain `slice_plan`." This test asserts the whole outputs dict with `==`. It patches `resolve_slice_info`, so the review has a slice. The tasks template's `against` and the fixture's arch file make `CONTEXT_FILES` non-empty, so the assertion fails. The file's header (lines 3-7) says it must keep passing unedited. Decide whether the key is withheld on this path, or change a characterization test and say so in the design.

### [CONCERN] D4 misdescribes the review path's injection rule and diverges from it

Design line 147 calls `can_read_files` "the capability the review path already uses for file injection." The review path calls `should_inject_file_bodies` (`review_client.py:270-271`), which returns False whenever `read_file` is among the run's effective tools (`tool_support.py:34-44`). The design embeds the bodies even with tools (line 148). So the same model gets no bodies in a review and full bodies in a revise, which is a second injection rule beside the one in the code. It also reverses the arch's direction for reviews: arch lines 65 and 75 say a tool-enabled path should skip injection and let the model read on demand. Either reuse `should_inject_file_bodies`, or state the divergence and its prompt-size cost.

Reviewer: haiku-xhigh, run 1

Also raised in run 1: "D4 adds a second injection rule and extra prose, and should be cut to one rule" (project-documents/user/slices/268-slice.non-sdk-models-in-plan-batch-pipelines-tool-groups-and-self-contained-revise-prompts.md:143-153)

The heaviest option is used where a lighter one exists. D4 adds an embed/list rule keyed on `can_read_files` with a tools-aware variant (lines 147-148), when `should_inject_file_bodies` already exists (see the D4 finding above). Cut to one rule that reuses it. Other cuts: the `Consumes` bullet on `tool_use = false` (line 233) restates existing behavior; the closing `Special Considerations` line (330) restates D4; and the prompt-size prose is repeated in lines 150, 309 and 313. The `Interfaces Required` block (lines 71-74) repeats signatures already named in Component Structure.

Also raised in run 2: "D4 misstates how review decides injection" (src/squadron/review/tool_support.py:34-44)

D4 says embed-or-list "follows `can_read_files`, the capability the review path already uses for file injection" (design :147). The review path no longer keys on that flag alone. `should_inject_file_bodies` injects only when `can_read_files` is false and `read_file` is not among the run's effective tools. The module docstring says the per-provider flag was replaced on purpose. So review skips injection when a non-SDK model has `read_file`, the opposite of D4's "embedding happens even when the model has tools" (:148). The reasons at :148 may be right, but the design presents itself as following review's rule. Cite `should_inject_file_bodies` and state the divergence and its reason.

### [CONCERN] Groups add a second declaration vocabulary, which the architecture rejected

Architecture line 36 declares one canonical vocabulary, the squadron tool-registry names, and says a second vocabulary in the declaration layer was rejected. Line 76 makes the same point for templates. Groups (`read`, `write`, `shell`) are a second set of identifiers in pipeline YAML and templates, and the design does not address the principle. The rejection rested on a second vocabulary failing silently when unexpanded. Lines 127-128 contain the same risk, as the next two findings show. The design should either record an amendment to the architecture or justify why groups are not a second vocabulary.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "Tool groups add a second vocabulary to the declaration layer" (project-documents/user/slices/268-slice.non-sdk-models-in-plan-batch-pipelines-tool-groups-and-self-contained-revise-prompts.md:123-126)

The architecture declares "one canonical vocabulary: squadron tool-registry names" (arch :36), and :76 says canonical names "become the declaration format everywhere (templates, pipeline YAML, models.toml)." It rejected two declaration vocabularies at :36. D1 accepts `read`, `write` and `shell` as entries in templates and pipeline YAML, and never mentions the principle. The plan's entry (a) asks for groups, so the likely resolution is to record groups as an alias layer that expands to canonical names, and to amend :36. Say that in D1.

### [CONCERN] The `loop.resolve` block bypasses the expansion the design relies on

Design line 128 says expansion runs at `schema.py` and `unpack_inner_steps`, and that "everything after that sees concrete names." The loop's `resolve:` mapping is a raw dict: `_parse_resolve` (`loop_config.py:157`) returns it unchanged, `resolve_step` copies it into a dispatch config (`loop_resolve.py:72-75`), and validation builds a `StepConfig` from it (`loop.py:244-247`). `validate_allowed_tools` then rejects `read` as "not registered." The failure is loud, but a dispatch shape the design claims is covered (line 238) is rejected. Expand in `_parse_resolve` as well, and add a test line.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "Groups in a loop's `resolve:` are not expanded and fail validation" (src/squadron/pipeline/steps/loop.py:244-248)

The success criteria (:238) require a group on a dispatch step to behave like the concrete names. The loop's `resolve:` mapping is a dispatch config, but it never passes through `unpack_inner_steps` or `schema.py`. `loop_resolve.resolve_step` builds a `StepConfig` from the raw mapping (`src/squadron/pipeline/loop_resolve.py:72-75`). `_validate_resolve` runs the dispatch validator on the same raw mapping (`steps/loop.py:244-248`), so `read` fails with "not registered." The failure is loud, but the feature is incomplete. Put expansion in the shared helper and call it from both places. Component Structure (:84) and D1 (:128) list only `schema.py` and `unpack_inner_steps`, and no Test Case covers it.

### [CONCERN] Group names in review templates are never validated, so a typo is silently dropped

Design line 127 says an entry that is neither a group nor a tool "reaches `validate_allowed_tools` unchanged and gets the existing error." That is false for templates. The loader sets `allowed_tools=list(data["allowed_tools"])` (line 202) and never calls `validate_allowed_tools`. At review time, `review/tool_support.py:31` keeps only names with `tools.lookup(name) is not None`, so an unknown name is dropped without a message. The architecture requires that "an unknown canonical name is a load-time validation error, never a silent skip" (arch line 76), and the design's scope (line 47) includes validation errors for templates. Validate template entries at load, and add a test line.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "The template loader has no validation and no guard against a bare string" (src/squadron/review/templates/__init__.py:202)

D1 says a non-list value "is left alone for `validate_allowed_tools` to reject" (design :129). No validator runs on review templates. `load_template` does `list(data["allowed_tools"])`, so `allowed_tools: read` becomes `['r', 'e', 'a', 'd']`. The OpenAI agent then raises `ProviderError` listing those letters (`providers/openai/agent.py:268-273`), and the SDK path raises from `translate_tool_names`. Both fail late and cryptically. Architecture (`260-arch...md:76`) requires an unknown canonical name in a template to be "a load-time validation error, never a silent skip." The design changes this loader and never states that requirement. Add the list and name checks at load, with a Test Case, and correct :129.

### [CONCERN] An older run state silently drops the parent documents from the revise prompt

Line 119 says a run state without the key yields an empty list, and test line 296 says "no error." The reader cannot tell that case apart from a review with no `against`, where the key is also absent (line 169). A revise in that state silently lacks the architecture and slice plan, which is the gap (b) exists to close. The architecture requires that "failure modes are observable, not silent" (arch line 31), and the project rules forbid silent fallback values. Always write `CONTEXT_FILES` (possibly `[]`) so that absence means an old state, then fail the one-shot route when it is absent.

Reviewer: haiku-xhigh, run 1

### [CONCERN] The design does not restate the history-budget NFR that the new prompt falls under

Architecture line 73 sets the loop's history budget, and `agent.max_history_chars` is enforced in the agent loop (`providers/openai/agent.py:651`). An embedded three-document prompt is the first message for an agent with tools. The design says "No size cap" (line 150) and relies on a provider context-length error (line 313). It does not say whether the embedded text counts toward `max_history_chars` or what happens when it exceeds it. Restate the target here, with the failure mode.

Reviewer: haiku-xhigh, run 1

### [CONCERN] The live acceptance test fails a passing run

Line 176 makes the test fail when the first review passes, and says to rerun it. The acceptance criterion (line 244, "passes once") then depends on the model failing its own first review. A correct run is reported as a failure, and rerunning it costs money. Assert the revise path with a deterministic unit test (which the design already has), and make the live test pass on a zero-revise run. Keep the file-exists and counts assertions.

Reviewer: haiku-xhigh, run 1

### [CONCERN] The live test's teardown deletes a Context Forge record in a store the design does not name

`cf project rm` deletes a project record. Line 176 does not say which Context Forge store the test uses, and does not say the name is unique per run. The project rules require destructive database operations to target a database the process created or one the Project Manager designated (`project-documents/ai-project-guide/project-guides/rules/general.md:13`). A run killed before teardown leaves its project behind, and the next run may collide with it. The existing caller of `cf project rm` passes `--yes` (`src/squadron/replay/sandbox.py:155`), which the design omits. Name a throwaway store or a designated one, generate a unique project name, and say how a leaked project is found and removed.

Reviewer: haiku-xhigh, run 1

### [CONCERN] D5 relies on a default the architecture forbids

D5 says the pipelines declare no `allowed_tools` and the write-step default (`dispatch.py:243-248`) supplies tools. The architecture says the reverse: a non-SDK agent has no tools by default, "a pipeline opts in by listing tool names" (arch :36), "There is no 'all tools by default' path" (:28), and "no tools by default" (:20). The default is already documented to users (`src/squadron/data/pipelines/example.yaml:46-50`), so it is a product decision made after the architecture. The architecture has not been amended, and this slice pins the default with a test. Amend the architecture to record the write-step default as an exception, or state the deviation in D5 and where it is recorded.

Reviewer: haiku-xhigh, run 2

### [CONCERN] D4 rejects `cf build --embed`, which the slice plan says to use

Plan entry (b) (`260-slices...md:75`) says to embed "as `cf build --embed` does for the design step." D4 rejects that mechanism (:153) and embeds only on the one-shot route (:146). The design updated plan entry (c) to match its D5, but not (b), so the plan still directs the rejected mechanism. Update (b) the same way, or the implementer gets two instructions.

Reviewer: haiku-xhigh, run 2

### [CONCERN] `sq tools` has no test case, and the test file the design names does not fit

D3 says `tests/cli/test_command_surface.py` gains the command. That file covers three PR command files, each tied to a markdown section (`tests/cli/test_command_surface.py:27-31`), so `sq tools` cannot take an entry there. The plan's tests list (`260-slices...md:75`) requires an `sq tools` output test, and no Test Case line (:286-303) provides one. Add a test file for the command and a Test Case line.

Reviewer: haiku-xhigh, run 2

### [CONCERN] The walkthrough's test command skips the suites the design changes

Step 4 runs `tests/tools tests/pipeline/actions tests/pipeline/steps tests/cli`. The design changes `SliceInfo` and the review outputs, and Integration Requirements (:252) claim the existing tests pass. `SliceInfo` fixtures live in `tests/review/` (`test_persistence.py:85`, `test_template_inputs.py:22`, `test_save_target.py:30`) and in top-level `tests/pipeline/` files, and neither directory is in the command. Add them, or the "pass without edits" claim is unverified.

Reviewer: haiku-xhigh, run 2

### [CONCERN] The live test as written cannot see the user's models or credentials

D7 says to build a cf project in `tmp_path` and run `sq run slices-plan` with the alias in `SQ_LIVE_NON_SDK_MODEL`. The autouse fixture in `tests/conftest.py:42-48` sets HOME to a fresh directory unless the test has the `host_cf` marker. Under that HOME, the user's `models.toml` alias and OpenRouter credentials are invisible, so the run fails at model resolution. D7 cites `test_tool_less_live.py` as its pattern, but that file restores HOME to `REAL_HOME` itself. The closest live precedent, `tests/benchmark/test_slice_pipeline_end_to_end.py:44`, uses `pytest.mark.network` and `pytest.mark.host_cf`. Specify the marker or the HOME restore.

Reviewer: haiku-xhigh, run 2

### [CONCERN] Teardown runs `cf project rm` without the flag the repo uses

D7 has teardown run `cf project rm` on pass or fail (design :176). The only in-repo caller, `replay/sandbox.py:155`, runs `cf project rm <name> --yes`. The design's bare form is unverified, and a pytest teardown cannot answer a confirmation prompt. Use the flag the repo uses.

Reviewer: haiku-xhigh, run 2

### [NOTE] The value claim overstates what one parameter changes

Line 42 says a user can run the batch "on a cheaper or different model by changing one parameter," and line 38 says the slice "proves the whole path." But `review-model` defaults to `haiku-xhigh`, which is an SDK profile (`src/squadron/data/models.toml:87-89`; `src/squadron/data/pipelines/slices-plan.yaml:7`). The live run therefore proves a non-SDK writer with a Claude reviewer. State that `review-model` is separate, or set it in the live test.

Reviewer: haiku-xhigh, run 1

### [NOTE] The plan-entry text D5 quotes is not in the plan, and the plan update is not in scope

Line 158 quotes plan entry (c) as saying to "declare tool groups on the dispatching steps." The plan file (`260-slices…md:86`) says only that 268 depends on 263/267 "for dispatch tools and SDK name translation." I could not find the quoted text. The design's reasons for dropping that scope are correct: the session guard (`dispatch.py:721`) and the default write tools (`dispatch_rules.py:103-108`). But line 162 promises a plan-entry update that is not in Technical Scope (lines 46-53). List it there.

Reviewer: haiku-xhigh, run 1

### [NOTE] Two dependency claims are inaccurate or unexplained

Line 66 attributes `translate_tool_names` to slice 267. The 267 document says it was added by 265, and that 267 removed a dispatch guard so canonical names reach the provider (`267-slice…md:231-234`). Line 68 lists `#148` as a dependency but never says how the design uses it, although `slices-plan.yaml:19-21` shows it governs the item-reset step, which bears on the "starts clean" exclusion.

Reviewer: haiku-xhigh, run 1

### [NOTE] Test coverage claims for `sq tools` are wrong or missing

Line 141 says `tests/cli/test_command_surface.py` "gains the command." That test drift-checks slash-command markdown for `review pr`, `pr show` and `pr create` (`tests/cli/test_command_surface.py:27-31`). `sq tools` has no command file, so the entry needs a new file the design does not mention. Separately, the functional requirements for `sq tools` output (lines 240) and for the unknown-name message listing groups (line 239) have no Test Cases line (lines 286-303).

Reviewer: haiku-xhigh, run 1

### [NOTE] Group membership duplicates constants that already exist

`src/squadron/tools/builtin/_shared.py` already defines `WRITE_TOOL_NAMES` as `{write_file, bash}` (line 24) and `DEFAULT_WRITE_STEP_TOOLS` as the five-tool set (line 32). The design's `write` group is `{write_file}`, so it does not match `WRITE_TOOL_NAMES`. Line 136 tests only `read` against `READ_TOOL_NAMES`. Derive the groups from these constants, or test all three groups.

Reviewer: haiku-xhigh, run 1

### [NOTE] Expansion code in `schema.py` and `steps/utils.py` must import lazily

Importing `squadron.tools.groups` runs `squadron/tools/__init__.py`, which loads the built-in and Context Forge tools. `pipeline/steps/utils.py:82-84` imports `squadron.tools` lazily for exactly this reason. The design does not say so. State that the shared helper imports lazily.

Reviewer: haiku-xhigh, run 1

### [NOTE] The resolve step's prompt names a different file from the one the block embeds

`RESOLVE_PROMPT` asks the model to append a section to the review file (`loop_resolve.py:25-31`). The feedback line the block follows says "Revise `<design>` in place" (`dispatch.py:1056`). Line 152 adds the block to this step, and the block embeds the design, not the review file that must be edited. This conflict predates the slice, but the design extends the block to this step, so say which file the block should carry for it.

Reviewer: haiku-xhigh, run 1

### [NOTE] Encoding and directory errors on embedded files are not covered

Line 151 covers "missing or unreadable" files. A non-UTF-8 file or a directory path raises `UnicodeDecodeError` or `IsADirectoryError`. Neither is a `DispatchFeedbackError`, so both reach the generic handler with a traceback (`dispatch.py:564-572`). Map them to the same message.

Reviewer: haiku-xhigh, run 1

### [NOTE] The frontmatter `interfaces` list is empty, but the body lists provided interfaces

Line 10 has `interfaces: []`, while lines 227-229 provide `expand_tool_names`, `TOOL_GROUPS` and `review_context_files()`. Slice 267's frontmatter lists its interfaces in the same way.

Reviewer: haiku-xhigh, run 1

### [NOTE] A missing context key silently yields no parent documents

State says an older run state reads as an empty list, and Test Cases :296 expects "no parent documents, no error." That is a silent fallback, which the project's general rules forbid, and it sits oddly beside D4's "absence is a fault" (:151). A run paused before the upgrade would revise without its architecture and plan and report success. Either fail with a clear message or keep the empty result and log it. The likelihood is low, but the choice should be explicit.

Reviewer: haiku-xhigh, run 2

### [NOTE] The listing branch skips the existence check that D4 requires

D4 says a missing or unreadable file raises `DispatchFeedbackError` (:151). The listing branch (`can_read_files` true) reads nothing, so a context path that does not exist goes to the SDK or Codex agent, which spends turns and reports. Test Cases :297-298 cover only the embedding case. Check existence in listing mode too, or say why it is not checked.

Reviewer: haiku-xhigh, run 2

### [NOTE] D6's rejection of cf for dispatch rests on a false premise

The design says "A `dispatch` step does not otherwise need the cf client." Dispatch already uses `context.cf_client` in `_kept_outputs` (`dispatch.py:395`, `:426-432`) and in one-shot progress (`dispatch.py:865`, `:1278`). The real reason is that the revise step carries no slice index (`slices-plan.yaml:38`), while the review does. Correct the reason. `cf get` returns the current project's arch and plan without a slice index, so the choice is less obvious than the design says.

Reviewer: haiku-xhigh, run 2

### [NOTE] The default-write-tools citation does not match the history

Prerequisites (:67) and (c) (:38) attribute default write-step tools to `d2de17d7b` (#211). The archived devlog says default tools for write steps shipped in slice 945 under #213, and #211 was the issue that recorded the failures (`project-documents/user/archive/devlog/DEVLOG-2026-Q4.md:334`). The behavior exists (`dispatch.py:243-248`). Check the commit reference and cite the slice.

Reviewer: haiku-xhigh, run 2

### [NOTE] Groups let a review template name `shell`

The architecture limits reviews to a read-only subset with no `bash` (arch :22 and :96). The design expands groups in review templates (:47, :85), so `shell` becomes `bash` in a review. Nothing stops that, and nothing says the rule is enforced only by the template author. Exclude `shell` and `write` from review expansion, or state the rule.

Reviewer: haiku-xhigh, run 2

### [NOTE] A module-scope import would load the whole tools package from pipeline code

`groups.py` lives in `squadron.tools`, so importing it runs `squadron/tools/__init__.py`, which imports builtin and `cf_tools`. Component Structure (:84) puts the import in `pipeline/schema.py` and `steps/utils.py`. `steps/utils.py:82-84` imports `squadron.tools` locally and warns that a module-scope import "would change import ordering for every step type." `pipeline/summary_artifacts.py:26` already imports `squadron.tools.builtin._shared` at module scope, so the risk may be smaller than that comment implies. State which import form the design uses and why.

Reviewer: haiku-xhigh, run 2

### [NOTE] `_resolve_feedback_prompt` also needs the capability

`_resolve_feedback_prompt` is a classmethod (`dispatch.py:1036-1037`) that builds the prompt. The design passes capabilities to `_resolve_prompt` (:197) and says the feedback helper "appends the context block" (:91), but not how capabilities reach the helper. Give its signature. Also say that `_dispatch_via_session` (`dispatch.py:756`) calls `_resolve_prompt` with no capabilities, which keeps the session path unchanged.

Reviewer: haiku-xhigh, run 2

### [NOTE] Context files can duplicate the target or have no target

For an `arch` review found by slice, the `input` is the architecture doc, and `CONTEXT_FILES` would list it again, so it is embedded twice. Test Cases :300 covers only `against` equal to arch. For a code review (`diff` input, no file), the arch and plan become context with no file under revision, which yields an odd prompt. Exclude `input` values from context, and skip the block when there is no input file.

Reviewer: haiku-xhigh, run 2

### [NOTE] An undecodable document falls outside the handled failures

:151 handles missing or unreadable files. A non-UTF-8 document raises `UnicodeDecodeError`, which is not a `DispatchFeedbackError`. It reaches `execute`'s generic handler (`dispatch.py:564-572`) and fails the step with a raw message. Decide whether that is intended, and add a Test Case if it is not. Likelihood is low.

Reviewer: haiku-xhigh, run 2

### [NOTE] "Resolution failed" is ambiguous in D6

:169 says that with no resolved slice (explicit input, or "resolution failed") the list is `against` alone. In code, resolution is caught only for `ValueError` and `TypeError` (`review.py:920-924`). A `ContextForgeError` from `get_project()` fails the review step, as it does today. Say which failures give `against` alone and which fail the step.

Reviewer: haiku-xhigh, run 2

### [NOTE] The live test's pass rule depends on the model's first verdict

The test fails when the first review passes and says to "rerun," without saying who reruns or how often. A capable model that passes first time fails the test. The design also does not say how the test reads the first verdict or the revised file. The plan's acceptance (`260-slices...md:75`) also requires a revise round, so the rule matches the plan. The rerun instruction and the read path still need naming.

Reviewer: haiku-xhigh, run 2

### [NOTE] The delimiter claim is inaccurate

:149 says the `BEGIN FILE` / `END FILE` lines match "the delimiter style of the override and ruling blocks." The override block is `--- Instructions from checkpoint resolution ---` ... `--- End instructions ---` (`dispatch.py:1067-1070`), and the ruling block ends with `--- End ruling ---`. Both say "End," not "END FILE." The chosen form is fine; the claim is not.

Reviewer: haiku-xhigh, run 2

### [NOTE] The SDK and Codex one-shot prompts change

The architecture says the ClaudeSDKAgent and CodexAgent paths are unchanged (arch :32). D4's listing branch changes the one-shot prompt for SDK and Codex agents. It does not touch tool delivery, so this is not a violation, but the design should state the prompt change for those routes, since the architecture does not mention it.

Reviewer: haiku-xhigh, run 2

### [NOTE] Restated scope and speculative provides

Overview and Value restate plan entry 268 in full. Cut them to a sentence with a link. "Provides to Other Slices" (:228-229) names consumers that do not exist ("any later surface"), so drop those lines. The listing mode also adds a second code path, for one-shot SDK and Codex routes. Codex one-shot revise is reachable from pipelines, but the SDK one-shot route is rare because the LAZY policy connects a session for SDK steps (`260-slices...md:73`). Keep the mode and say why.

Reviewer: haiku-xhigh, run 2

### [NOTE] Several decided cases have no Test Case line

Missing lines for: the session route unchanged (Functional Requirement :242, pinned only indirectly by `tests/pipeline/actions/test_dispatch.py:653-704`); `resolve:` with groups (finding above); empty `slice_plan` and `arch_file` (finding above); an unknown group's error message (Functional Requirement :239); and `sq tools` output (finding above). Each fix is one line. The session-route case is already pinned by an existing test, so it is the lowest priority.

Reviewer: haiku-xhigh, run 2

### Run Digest

- Response length: 34133 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 207
- Tokens — prompt / cached / cache write / completion / reasoning: 16603175 / 16034198 / 568775 / 300065 / not computed
- Duration: 1377.1 s
- Cost: $1.83
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
