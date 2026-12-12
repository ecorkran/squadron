---
docType: review
layer: project
reviewType: slice
slice: usage-limit-handling-across-providers-resume-limit-types-early-pause-codex-openai-compatible
conventionsSource: none
projectRules: [general.md]
project: squadron
verdict: FAIL
verdictSource: stated
sourceDocument: project-documents/user/slices/950-slice.usage-limit-handling-across-providers-resume-limit-types-early-pause-codex-openai-compatible.md
aiModel: claude-haiku-5-5
aiProfile: sdk
status: complete
dateCreated: 20261212
dateUpdated: 20261212
reviewedSha: f07e71f5f156e4e0e15b9681ada4f8bbf233dcf5
reviewedBlob: da2882f79b687118dfd04265fefd419ff0137094
reviewedBlobCurrent: false
parentBlob: 48bf9c774034ecd197766b0699ee6b9df9e0ed74
parentBlobCurrent: true
revision_number: 2
toolsGiven: [read_file, list_files, grep]
toolCallsMade: 141
injected:
  - key: input
    path: "project-documents/user/slices/950-slice.usage-limit-handling-across-providers-resume-limit-types-early-pause-codex-openai-compatible.md"
    chars: 34492
    sha256: e02e0b2fb077378e81b37f738ad58cdb5e706c8d0b0d216c820a320206431365
    whole: true
  - key: against
    path: "project-documents/user/architecture/900-arch.maintenance-and-refactoring.md"
    chars: 2090
    sha256: c5b8ecf451d99b9ec36789cc49909c7e9bfc246f12e1d7b97ba9a3d605d2609c
    whole: true
filesRead:
  - "src/squadron/providers/sdk/rate_limit.py"
  - "src/squadron/providers/sdk/agent.py"
  - "src/squadron/pipeline/sdk_session.py"
  - "src/squadron/pipeline/failure_kind.py"
  - "src/squadron/providers/sdk/api_error.py"
  - "src/squadron/providers/errors.py"
  - "tests/providers/sdk/test_api_error_reply.py"
  - "src/squadron/providers/codex/agent.py"
  - "src/squadron/pipeline/actions/review.py"
  - "src/squadron/recipes/recipe_runner.py"
  - "src/squadron/recipes/dedupe_stage.py"
  - "src/squadron/pipeline/context_rotation.py"
  - "src/squadron/pipeline/actions/summary.py"
  - "src/squadron/metrology/audit.py"
  - "src/squadron/pipeline/run_outcome.py"
  - "src/squadron/pipeline/run_wait.py"
  - "src/squadron/cli/commands/runs.py"
  - "src/squadron/config/manager.py"
  - "src/squadron/config/keys.py"
  - ".venv/lib/python3.13/site-packages/openai_codex/errors.py"
  - ".venv/lib/python3.13/site-packages/openai_codex/generated/v2_all.py"
  - ".venv/lib/python3.13/site-packages/openai_codex/async_client.py"
  - "src/squadron/providers/openai/agent.py"
  - "src/squadron/providers/profiles.py"
  - "src/squadron/pipeline/executor.py"
  - "tests/pipeline/test_sdk_session.py"
  - "tests/providers/sdk/test_agent.py"
  - "tests/providers/codex/test_agent.py"
  - "tests/providers/test_profiles.py"
  - "project-documents/user/architecture/900-slices.maintenance-and-refactoring.md"
  - "src/squadron/pipeline/actions/compact.py"
  - "src/squadron/benchmark/production_deps.py"
  - "src/squadron/pipeline/actions/dispatch.py"
  - "src/squadron/pipeline/implement_progress.py"
  - "src/squadron/cli/commands/run.py"
  - "src/squadron/cli/commands/run_item.py"
  - "src/squadron/review/review_client.py"
  - "src/squadron/recipes/stage_run.py"
  - "tests/providers/codex/fake_sdk.py"
  - "tests/providers/codex/test_sdk_surface.py"
  - "tests/providers/openai/test_provider.py"
  - "src/squadron/providers/openai/provider.py"
  - "src/squadron/core/agent_registry.py"
  - "src/squadron/pipeline/sdk_turns.py"
  - "tests/providers/openai/test_agent.py"
  - ".venv/lib/python3.13/site-packages/openai_codex/client.py"
searches:
  - "list_files **/providers/sdk/rate_limit.py in ."
  - "grep UsageLimitReached in ."
  - "grep usage_limit|USAGE_LIMIT in ."
  - "grep UsageLimitReached|RateLimitRejected|is_usage_limit|usage_limit_stamp|from_info in ."
  - "grep def test_|^from|^import in /Users/manta/source/repos/manta/squadron/tests/providers/sdk/test_api_error_reply.py"
  - "grep claude-agent-sdk|openai-codex|openai|requires-python|ruff|pyright in ."
  - "grep ProviderRateLimitError|except ProviderError|except \\(ProviderError|RuntimeError in ."
  - "list_files **/site-packages/claude_agent_sdk/types.py in /Users/manta/source/repos/manta/squadron"
  - "list_files **/site-packages/codex*/**/*.py in /Users/manta/source/repos/manta/squadron"
  - "grep def _run_recipe_part|def timed|async def timed|failure_kind|FAILURE_KIND|usage_limit|cost_cap_stamp|context_ceiling_stamp|_stamp|metadata in ."
  - "grep async def run_recipe_part|except|ProviderError|raise  in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/actions/review_recipe.py"
  - "grep compact in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline"
  - "grep usage_limit|cost_cap_stamp|context_ceiling_stamp in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline"
  - "grep wait_for_run|WAIT_EXIT_CODES|def runs_wait|def wait|--resume|\\\"--timeout\\\"|working_directory|\\\"--json\\\" in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep resolve_sq_path|def resolve_sq_path in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep CONFIG_KEYS|def get_config|def get_typed_config|def get_positive_int_config in /Users/manta/source/repos/manta/squadron/src/squadron/config"
  - "grep class RateLimitInfo|class RateLimitEvent|rate_limit_type|resets_at|utilization|overage|five_hour|seven_day|class AssistantMessage|error:|AssistantMessageError|__version__ in /Users/manta/source/repos/manta/squadron/.venv/lib/python3.13/site-packages/claude_agent_sdk/types.py"
  - "list_files *.dist-info/METADATA in /Users/manta/source/repos/manta/squadron/.venv/lib/python3.13/site-packages"
  - "grep rate_limit_reached_type|GetAccountRateLimitsResponse|account/rateLimits/read|class RateLimitSnapshot|class RateLimitWindow|window_duration_mins|used_percent|class RateLimitReachedType|workspace_.*credits_depleted|usage_limit_reached|class TransportClosedError|class CodexRpcError|def request\\(|self\\.\u2026 in /Users/manta/source/repos/manta/squadron/.venv/lib/python3.13/site-packages/openai_codex"
  - "list_files **/*.py in /Users/manta/source/repos/manta/squadron/.venv/lib/python3.13/site-packages/openai_codex"
  - "grep rate_limit_reached_type|GetAccountRateLimitsResponse|account/rateLimits/read|class RateLimitSnapshot|window_duration_mins|class TransportClosedError|class CodexRpcError in /Users/manta/source/repos/manta/squadron/.venv/lib/python3.13/site-packages"
  - "grep (?i)ratelimit|rate_limit|credits_depleted|usage_limit in /Users/manta/source/repos/manta/squadron/.venv/lib/python3.13/site-packages/openai_codex"
  - "grep (?i)class CodexRpcError|class TransportClosedError|class CodexError|class RetryLimit|class ServerBusyError|def request|_client\\b in /Users/manta/source/repos/manta/squadron/.venv/lib/python3.13/site-packages/openai_codex"
  - "grep (?i)rate_?limit in /Users/manta/source/repos/manta/squadron/.venv/lib/python3.13/site-packages/openai_codex/generated/v2_all.py"
  - "grep _client\\b|def request|def close|def __aenter__|self\\._client\\s*= in /Users/manta/source/repos/manta/squadron/.venv/lib/python3.13/site-packages/openai_codex/async_client.py"
  - "grep def request|response_model|raise |TransportClosedError|timeout in /Users/manta/source/repos/manta/squadron/.venv/lib/python3.13/site-packages/openai_codex/client.py"
  - "grep class AsyncCodex\\b|class AsyncCodex\\(|self\\._client|_client:|_client =|def account|rate|def thread_start in /Users/manta/source/repos/manta/squadron/.venv/lib/python3.13/site-packages/openai_codex/api.py"
  - "grep except |def _respond|class |def handle_message|APIStatusError|AuthenticationError|PermissionDeniedError|RateLimitError|sends_stream_usage|import in /Users/manta/source/repos/manta/squadron/src/squadron/providers/openai/agent.py"
  - "grep sends_stream_usage|def profile_credentials|class ProviderProfile|limit_classifier|providers/openai|from squadron.providers.openai|import in /Users/manta/source/repos/manta/squadron/src/squadron/providers/profiles.py"
  - "grep class ProfileName|StrEnum|sends_stream_usage|class  in /Users/manta/source/repos/manta/squadron/src/squadron/providers/base.py"
  - "grep sends_stream_usage|profile_credentials|OpenAICompatibleAgent\\(|import|def  in /Users/manta/source/repos/manta/squadron/src/squadron/providers/openai/provider.py"
  - "grep read_cost_cap|cost_cap|COST_CAP|def _run_step|def run_step|async def |def _execute|paused|PAUSED|each|loop in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/executor.py"
  - "list_files src/squadron/pipeline/*.py in /Users/manta/source/repos/manta/squadron"
  - "grep def _execute_each_step|def _execute_fan_out|PAUSED|paused|flagged|FLAGGED|item_rerun|def _each_item in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline"
  - "grep UsageLimitReached|from squadron\\.providers\\.sdk\\.rate_limit import|USAGE_LIMIT_RESET_HORIZON_S|is_usage_limit in ."
  - "grep 950 in /Users/manta/source/repos/manta/squadron/project-documents/user/architecture/900-slices.maintenance-and-refactoring.md"
  - "grep resets_at|rejected|usage_limit|hit your|rate_limit\"|ProviderRateLimitError|ProviderError\\) in /Users/manta/source/repos/manta/squadron/tests/providers/sdk/test_agent.py"
  - "grep ProviderRateLimitError|Codex turn failed|account/rateLimits|rate_limit|RuntimeError in ."
  - "grep class Fake|def fake_|_codex|AsyncCodex|patch\\(|caplog|warning in /Users/manta/source/repos/manta/squadron/tests/providers/codex/test_agent.py"
  - "grep 402|PermissionDenied|status_code=403|status_code=429|ProviderAuthError in ."
  - "grep profile_credentials\\(|== \\{\\s*$|\"sends_stream_usage\" in ."
  - "grep CONFIG_KEYS|len\\(CONFIG_KEYS|default is None|\\.default in ."
  - "grep \"resets_at\"|\"reply\"|\"checkpoint\"\\] ==|== \\{$|assert doc ==|== expected in ."
  - "grep USAGE_LIMIT|usage_limit in /Users/manta/source/repos/manta/squadron/src/squadron/replay/outcome.py"
  - "grep USAGE_LIMIT|usage_limit|harness could not run|HARNESS_UNAVAILABLE in /Users/manta/source/repos/manta/squadron/src/squadron/benchmark/bench_runner.py"
  - "grep async def set_model|async def seed_context|async def compact|async def capture_summary|_read_turn\\(|_read_turn_with_retry\\(|unusable_reason|def close|async def shutdown in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/sdk_session.py"
  - "grep resets|usage_limit_resets|usage limit|def _step_sdk_candidate|def _paused_line|project: bool|\"--project\" in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep def print_stop_line|def _exit_code|stop line|Stopped|stopped at in /Users/manta/source/repos/manta/squadron/src/squadron/cli"
  - "grep --resume|resume|auto_resume|--timeout|--json in /Users/manta/source/repos/manta/squadron/docs/COMMANDS.md"
  - "grep typer\\.confirm|Confirm\\.ask|input\\(|prompt_yes|_confirm_|isatty|stdin in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/run.py"
  - "grep rate_limit_rejection|class DispatchTurns|def collect|def fold_result in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/sdk_turns.py"
  - "grep PAUSED|paused|usage|USAGE|def _paused_unfinished|AWAITS_ANSWER|pauses_run in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/executor.py"
  - "grep gather|create_task|TaskGroup|return_exceptions in /Users/manta/source/repos/manta/squadron/src/squadron/recipes"
  - "grep gather\\(|TaskGroup|create_task in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/actions/review_recipe.py"
  - "grep class FakeSdk|class _Fake|_client|def fake_sdk|spec= in ."
  - "grep def runs_dir|runs_dir\\b.*=|class StateManager|working_directory: str \\| None = None|usage_limit|def load\\( in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/state.py"
  - "grep usage_limit|--resume-on-limit|resume_on_limit|auto_resumes|usage_pause|limit_window|limit_early in /Users/manta/source/repos/manta/squadron/CHANGELOG.md"
  - "grep error=\"rate_limit\"|error=\\\"rate_limit\\\"|hit your|ProviderAPIError\\)|\"rate_limit\" in ."
  - "grep spec=AssistantMessage|MagicMock\\(spec=AssistantMessage|AssistantMessage\\( in ."
  - "grep \\.error\\b|error = None|parent_tool_use_id =  in /Users/manta/source/repos/manta/squadron/tests/pipeline/test_sdk_session.py"
  - "grep \\.state\\b.*AgentState\\.(failed|processing)|agent\\.state|\\.state == AgentState|state is AgentState in /Users/manta/source/repos/manta/squadron/src"
  - "grep api_error_from_reply|\\.error\\b in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/sdk_turns.py"
  - "grep api_error_from_reply in /Users/manta/source/repos/manta/squadron/src"
  - "grep Give up after SECONDS|--timeout|exit codes|Exit codes: |WAIT_HELP|_WAIT_HELP in ."
  - "grep status_code=|APIStatusError\\(|RateLimitError\\(|PermissionDeniedError\\(|AuthenticationError\\(|body=|response= in ."
  - "grep ^ in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/executor.py"
  - "grep ^ in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/sdk_session.py"
  - "grep ^ in /Users/manta/source/repos/manta/squadron/src/squadron/providers/sdk/agent.py"
  - "grep map_jsonrpc_error|def _request_raw|raise JsonRpcError|raise map_ in /Users/manta/source/repos/manta/squadron/.venv/lib/python3.13/site-packages/openai_codex/client.py"
  - "grep map_jsonrpc_error|JsonRpcError\\(|raise .*Error\\( in /Users/manta/source/repos/manta/squadron/.venv/lib/python3.13/site-packages/openai_codex/_message_router.py"
sectionsInDocument: 39
sectionsCovered: 37
sectionsNotCovered:
  - "D5 \u2014 OpenAI-compatible providers: a classifier chosen by profile"
  - "D7 \u2014 Early pause: Claude session window only, behind `pipeline.usage_pause_share`"
effort: xhigh
turns: 142
promptTokens: 13919092
cachedTokens: 13599988
cacheWriteTokens: 318964
completionTokens: 180060
durationSeconds: 815.3
costUsd: 1.310712
costBasis: provider
runId: run-20261212-p4-6ed8e585
squadronVersion: 0.25.9
findings:
  - id: F001
    severity: fail
    category: test-compatibility
    summary: "Session-path reply rule breaks nine existing session tests, and the Migration Plan omits them"
    location: "tests/pipeline/test_sdk_session.py:274"
  - id: F002
    severity: fail
    category: test-compatibility
    summary: "`UsageLimitReached` drops the CLI notice, breaking an assertion the design says stays"
    location: "tests/providers/sdk/test_api_error_reply.py:88"
  - id: F003
    severity: concern
    category: scope
    summary: "Per-item and per-round early pause goes beyond the plan's \"before starting a step\""
    location: "project-documents/user/slices/950-slice.usage-limit-handling-across-providers-resume-limit-types-early-pause-codex-openai-compatible.md:240"
  - id: F004
    severity: concern
    category: duplication
    summary: "Early-pause step selection duplicates existing logic, and the threshold is read at the wrong point"
    location: "project-documents/user/slices/950-slice.usage-limit-handling-across-providers-resume-limit-types-early-pause-codex-openai-compatible.md:240"
  - id: F005
    severity: concern
    category: error-handling
    summary: "The Codex failed-read set omits SDK exception types, so \"text unchanged\" is false"
    location: "project-documents/user/slices/950-slice.usage-limit-handling-across-providers-resume-limit-types-early-pause-codex-openai-compatible.md:190"
  - id: F006
    severity: concern
    category: test-compatibility
    summary: "The Codex test fake does not provide the types the limits path needs"
    location: "tests/providers/codex/fake_sdk.py:115"
  - id: F007
    severity: concern
    category: test-compatibility
    summary: "The classifier name would break an exact-dict test on `profile_credentials`"
    location: "tests/providers/test_profiles.py:209"
  - id: F008
    severity: concern
    category: correctness
    summary: "\"Last RateLimitInfo\" is ambiguous, and the wrong choice misclassifies the window"
    location: "project-documents/user/slices/950-slice.usage-limit-handling-across-providers-resume-limit-types-early-pause-codex-openai-compatible.md:163"
  - id: F009
    severity: concern
    category: integration
    summary: "The wait's \"hold until running or child exits\" has no mechanism"
    location: "src/squadron/pipeline/run_wait.py:97"
  - id: F010
    severity: concern
    category: integration
    summary: "The named `sq` lookup raises a benchmark error and crosses layers"
    location: "src/squadron/benchmark/production_deps.py:71"
  - id: F011
    severity: concern
    category: test-coverage
    summary: "The pause line naming the window and reset does not exist yet"
    location: "src/squadron/cli/commands/run.py:791"
  - id: F012
    severity: concern
    category: verification
    summary: "Walkthrough step 1 does not prove what it claims"
    location: "project-documents/user/slices/950-slice.usage-limit-handling-across-providers-resume-limit-types-early-pause-codex-openai-compatible.md:352"
  - id: F013
    severity: note
    category: state
    summary: "One-shot agent state stays `processing` after a usage-limit raise"
    location: "src/squadron/providers/sdk/agent.py:292"
  - id: F014
    severity: note
    category: state
    summary: "Session raises leave the CLI's remaining result unread, and the design does not say what happens to the session"
    location: "project-documents/user/slices/950-slice.usage-limit-handling-across-providers-resume-limit-types-early-pause-codex-openai-compatible.md:163"
  - id: F015
    severity: note
    category: test-coverage
    summary: "The Codex drift-alarm test does not pin the new SDK surface"
    location: "tests/providers/codex/test_sdk_surface.py:1"
  - id: F016
    severity: note
    category: integration
    summary: "\"Benchmark and replay need no change\" hides a classification shift"
    location: "project-documents/user/slices/950-slice.usage-limit-handling-across-providers-resume-limit-types-early-pause-codex-openai-compatible.md:315"
  - id: F017
    severity: note
    category: process
    summary: "Lines 192 and 242 instruct editing the plan entry, which already says what they want"
    location: "project-documents/user/slices/950-slice.usage-limit-handling-across-providers-resume-limit-types-early-pause-codex-openai-compatible.md:242"
  - id: F018
    severity: note
    category: integration
    summary: "The slice 947 precedent is a failure result, not a pause"
    location: "src/squadron/pipeline/executor.py:811"
  - id: F019
    severity: note
    category: under-specification
    summary: "The OpenRouter `resets_at` location is not named"
    location: "project-documents/user/slices/950-slice.usage-limit-handling-across-providers-resume-limit-types-early-pause-codex-openai-compatible.md:223"
  - id: F020
    severity: note
    category: under-specification
    summary: "The review stamp site is not named"
    location: "project-documents/user/slices/950-slice.usage-limit-handling-across-providers-resume-limit-types-early-pause-codex-openai-compatible.md:169"
  - id: F021
    severity: note
    category: under-specification
    summary: "Ctrl-C on the wait and the child's output after exit are unspecified"
    location: "project-documents/user/slices/950-slice.usage-limit-handling-across-providers-resume-limit-types-early-pause-codex-openai-compatible.md:262"
  - id: F022
    severity: note
    category: integration
    summary: "`shutil.which(\"sq\")` can find a different install"
    location: "project-documents/user/slices/950-slice.usage-limit-handling-across-providers-resume-limit-types-early-pause-codex-openai-compatible.md:262"
  - id: F023
    severity: note
    category: code-structure
    summary: "The design grows two files that are already far over the size guideline"
    location: "project-documents/user/slices/950-slice.usage-limit-handling-across-providers-resume-limit-types-early-pause-codex-openai-compatible.md:466"
  - id: F024
    severity: note
    category: duplication
    summary: "Two rules would map one CLI reply"
    location: "src/squadron/providers/sdk/api_error.py:25"
  - id: F025
    severity: pass
    category: alignment
    summary: "Plan scope and SDK surfaces match the design"
    location: "project-documents/user/slices/950-slice.usage-limit-handling-across-providers-resume-limit-types-early-pause-codex-openai-compatible.md:73"
---

# Review: slice — slice 950

**Verdict:** FAIL
**Model:** claude-haiku-5-5

## Findings

### [FAIL] Session-path reply rule breaks nine existing session tests, and the Migration Plan omits them

Design line 163 applies the one-shot CLI reply check to `_read_turn`. That check is `api_error_from_reply` (`providers/sdk/api_error.py:36-41`), which reads `message.error`. The session tests build `MagicMock(spec=AssistantMessage)` and set only `parent_tool_use_id = None`, never `error` (lines 168, 188, 221, 235, 274, 311, 407, 432, 536). `AssistantMessage.error` has a class-level default, so the spec'd mock exposes it as a truthy child. The check then builds a `ProviderAPIError`, and every one of these dispatches raises. `test_dispatch_excludes_informational_rate_limit_event` (line 255) is one of them. Today `observe_context` (`pipeline/sdk_turns.py:248`) only skips on the mock's `error`, which is why nothing fails. Design line 294 says the session tests change only in imports and constructors, which is false for this rule. Fix: set `error = None` on these mocks, or use real `AssistantMessage` objects, and list `tests/pipeline/test_sdk_session.py` in the Migration Plan.

### [FAIL] `UsageLimitReached` drops the CLI notice, breaking an assertion the design says stays

Design line 137 builds the message from `limit_type` and `resets_at` only. Line 295 says the rewritten test keeps "its other assertions". `test_usage_limit_reply_raises_with_the_cli_notice` asserts `_LIMIT_TEXT in str(caught.value)` (line 88). Today that text reaches the exception through `api_error.py:39`. The new message (`providers/sdk/rate_limit.py:83`) would not contain it. The module docstring (`api_error.py:6-7`) says the notice is carried for the operator, so this is also an operator regression. Fix: pass the notice to `UsageLimitReached` as a keyword used only in the message, or name this assertion as changed in line 295.

### [CONCERN] Per-item and per-round early pause goes beyond the plan's "before starting a step"

Plan item (3) says "pause before starting a step" (`900-slices.maintenance-and-refactoring.md:518`). Line 240 adds checks before each `each` item and each loop round, with tests at lines 403–404. Those are the executor's most intricate states. An each item's pause is recorded through the FLAGGED/PAUSED path (`pipeline/executor.py:2464-2474`, `2533-2545`), and a loop pause resumes at a round index (`executor.py:1437-1452`). The design neither justifies these sites nor describes their records. Limit the check to top-level steps for this slice, or justify the sites against the plan and specify their state.

### [CONCERN] Early-pause step selection duplicates existing logic, and the threshold is read at the wrong point

- `_step_sdk_candidate` (`pipeline/executor.py:846-850`) already answers "which step has a statically known SDK model" and excludes pool references. Reuse it. It also excludes review steps, and line 240 does not say whether reviews pause early. Decide and state it.
- Calling `is_sdk_profile` directly is wrong. It returns True for `None` (`providers/profiles.py:198`), so a step with no model would pause.
- `get_open_unit_interval_config` (`config/manager.py:167-172`) already validates a fraction in (0, 1). An unset key reads as `None`, which `get_typed_config` rejects (`manager.py:150-151`), so the unset check must come first.
- Line 94 says `usage_pause.check` "reads the threshold". Resolve it once at run start, as `read_cost_cap` is (`executor.py:620-624`). The repo keeps config I/O out of async turns (`providers/openai/agent.py:210-212`).

### [CONCERN] The Codex failed-read set omits SDK exception types, so "text unchanged" is false

Line 190 says the read catches its listed types "and nothing else", and that the agent then raises `Codex turn failed: …` with the text unchanged. The SDK raises other types from the same call. `JsonRpcError` is the base for JSON-RPC codes outside the mapped ranges (`openai_codex/errors.py:109`). `CodexError` is raised for a non-object response (`openai_codex/client.py:365`). Neither is caught, so `_run_turn`'s RuntimeError clause does not handle them. `handle_message` then wraps them as `Codex agent error: …` (`providers/codex/agent.py:108-111`). Fix: catch `CodexError`, the SDK base, in place of the list, keep the single WARNING, and say so. Line 436 already names SDK drift as a risk, so this is reachable.

### [CONCERN] The Codex test fake does not provide the types the limits path needs

Line 337 says the fake "gains the limits request" and existing tests pass unchanged. The fake's `types` module exports only `ReasoningEffort` and `TurnStatus` (lines 115–131). If `limits.py` imports `RateLimitReachedType` or the response model lazily, which is the pattern `codex/agent.py:202` uses, the import fails inside the failed-turn path. That `ImportError` is outside the design's caught set, so `handle_message` rewrites it as "Codex agent error". `test_failed_turn_carries_sdk_message` (`tests/providers/codex/test_agent.py:290-295`, `match="401 Unauthorized"`) then fails. Name the imports in the design and add them to the fake.

### [CONCERN] The classifier name would break an exact-dict test on `profile_credentials`

Line 215 says the classifier name reaches the provider through `profile_credentials`, "as `sends_stream_usage` does". That key is always present. `test_profile_credentials_keys_and_values` pins the Gemini credentials as an exact dict (lines 209–213), so a new always-present key fails it. The sandbox precedent leaves the key absent when unset (`providers/profiles.py:158-160`, pinned at `tests/providers/test_profiles.py:232-236`). Specify that the key is absent when unset, and add the test to the Migration Plan.

### [CONCERN] "Last RateLimitInfo" is ambiguous, and the wrong choice misclassifies the window

Line 163 says each path "keeps the last RateLimitInfo it saw on the stream". Line 233 records every event, but the session path's existing attribute holds only rejected events (`pipeline/sdk_turns.py:215`, set at `sdk_session.py:497`). If the last event is an informational `seven_day` event, a CLI reply after a five-hour rejection becomes `UsageLimitReached(weekly)`. Weekly never auto-resumes (line 154), so a five-hour limit that resets in hours pauses for a person. Specify "last rejected info", and add a test for a reply after a rejected five-hour event followed by an informational seven-day event.

### [CONCERN] The wait's "hold until running or child exits" has no mechanism

Line 262 says the wait "holds until run state shows running or the child exits", and line 121 says it calls `wait_for_run` again. `wait_for_run` returns on any terminal status, and PAUSED is terminal (`run_wait.py:57-61`, `97-100`, `115-117`). Just after spawning, the state can still read paused. The second call then returns PAUSED at once, and the dedupe rule declines with exit 3 while the child is still starting. The hold needs its own loop that polls both the state and the child (`Popen.poll()`). Specify that loop, and say what a child that neither exits nor sets `running` does: it is bounded only by `--timeout`, under the existing running-run rules.

### [CONCERN] The named `sq` lookup raises a benchmark error and crosses layers

Line 262 names `benchmark/production_deps.resolve_sq_path` as the lookup to reuse. It raises `BenchmarkRefusal` with a benchmark-specific message when `sq` is missing (lines 71–76). It does not return None, so "logs a WARNING and exits 3" needs an adapter. Also, `cli/commands/runs.py` would import from the benchmark package for a pipeline concern. Use a small lookup in the pipeline or CLI layer that returns None, and state the behavior.

### [CONCERN] The pause line naming the window and reset does not exist yet

Line 282 describes the pause line as already naming the window and the reset time. `_display_recovery` (lines 791–805) prints only `Resume with: sq run --resume <id>` for every pause. No usage-limit line exists, and no Test Cases line covers one. Walkthrough step 2 (line 361) expects the window and reset in that line. Name the function to change, give the new text, and add a Test Cases line.

### [CONCERN] Walkthrough step 1 does not prove what it claims

Step 1 runs `pytest … -k "limit"`. That selects by test name, and the Test Cases do not require names containing "limit". Codex, OpenRouter and early-pause tests named otherwise would not run, so "expect the SDK, Codex, OpenRouter, early-pause … tests to pass" is not proved. Name the test files or a marker instead, and say which tests the step covers.

### [NOTE] One-shot agent state stays `processing` after a usage-limit raise

`_handle_query_mode` sets `processing` at line 292. The new `UsageLimitReached` raised from `_skip_unparseable` is not caught by the except clauses at lines 303–325, and `handle_message` sets no state. Client mode (lines 336–382) behaves the same way. The reply path sets `failed` explicitly (`agent.py:208`). Review callers shut the agent down in `finally` (`review/review_client.py:412-413`), which limits the effect. State the terminal state for the new raises.

### [NOTE] Session raises leave the CLI's remaining result unread, and the design does not say what happens to the session

Both session raises (the reply raise and the rejected-event raise) stop reading the turn before the CLI's result arrives. Nothing marks the session unusable, though stalls do (`sdk_session.py:544`). The run pauses at that step, so nothing retries in-process. I did not confirm where the session is closed on pause. The design should say the session is discarded on pause.

### [NOTE] The Codex drift-alarm test does not pin the new SDK surface

This file's header says it pins the surface squadron uses against the installed SDK. Line 188 adds `AsyncCodex._client`, `request`, `RateLimitReachedType` and `GetAccountRateLimitsResponse`, and the file does not pin them. Line 436 names SDK renames as a risk. Add those four pins.

### [NOTE] "Benchmark and replay need no change" hides a classification shift

Replay and benchmark map `usage_limit` to "harness could not run" (`replay/outcome.py:61`, `benchmark/replay_outcome.py:191-195`). The new stamps move Codex, OpenRouter and review-step limits from `provider_error` into that class, which changes grading. Say so, so it is a decision.

### [NOTE] Lines 192 and 242 instruct editing the plan entry, which already says what they want

Entry 950 already says the early pause covers the session window and that Codex per-turn windows are deferred (`900-slices.maintenance-and-refactoring.md:518`). Drop the instruction, or name the wording that changes.

### [NOTE] The slice 947 precedent is a failure result, not a pause

Line 314 cites slice 947's pre-step result as the pattern for a step that pauses. `_budget_exhausted_result` returns a FAILED result (`executor.py:811-834`). The PAUSED precedent is the parent-conflict pause before a loop round (`executor.py:1437-1452`). Cite that instead.

### [NOTE] The OpenRouter `resets_at` location is not named

"An ISO `resets_at` in the body" does not name the JSON path. The live check and the unit test must pin the same path. Name it in D5.

### [NOTE] The review stamp site is not named

Line 169 says the review action adds the stamp to its failed results. Failures are built in `_exception_result` (`pipeline/actions/review.py:253-284`), which serves both the part-failure path (239–242) and the `RecipePartAborted` path (243–248). Name `_exception_result` as the single stamp site.

### [NOTE] Ctrl-C on the wait and the child's output after exit are unspecified

Ctrl-C on the wait leaves the child running in its own session and writing to the terminal. The design does not say what exit code the wait gives on interrupt, or that child output may appear after the prompt returns. State both.

### [NOTE] `shutil.which("sq")` can find a different install

A global install can differ from the one running the wait. Spawn with the running interpreter's entry point, or state that the mismatch is accepted.

### [NOTE] The design grows two files that are already far over the size guideline

`providers/openai/agent.py` is 779 lines and `pipeline/executor.py` is 2,787 lines, against the ~300-line guideline. The design adds to both: the `_respond` clauses and constructor in one, three early-pause call sites in the other. Put the classifier call and the early-pause wiring in the new modules, and say so.

### [NOTE] Two rules would map one CLI reply

`_ERROR_TYPES` still maps `rate_limit` to `ProviderRateLimitError`. After the change, one reply has two rules: this map and the new function in `rate_limit.py`. Say whether the map loses the entry or the new function calls it.

### [PASS] Plan scope and SDK surfaces match the design

The five capabilities, the non-goals (no provider switch, backoff unchanged, cost caps excluded) and the #416 deferrals match entry 950. The SDK surfaces match the installed packages: `RateLimitInfo` fields (`claude_agent_sdk/types.py:1764-1786`), the `RateLimitReachedType` members (`openai_codex/generated/v2_all.py:3622-3628`), and `RateLimitWindow.window_duration_mins` and `used_percent` (`v2_all.py:3642-3648`). `openai-codex` 0.160.0 is installed.

### Run Digest

- Response length: 22373 chars
- Response is newline-free: no
- Tool calls made: 141
- Tool calls failed: 0
- Stop reason: end_turn
- Output budget: backend default
- System prompt: preset+append
- Settings sources: none
- Reasoning characters: 0
- Effort: xhigh
- Turns: 142
- Tokens — prompt / cached / cache write / completion / reasoning: 13919092 / 13599988 / 318964 / 180060 / not computed
- Duration: 815.3 s
- Cost: $1.31 (provider)
- `## Summary` located: yes
- `## Findings` located: yes
- Finding-shaped matches — whole response: 25
- Finding-shaped matches — inside fences: 0
- Finding-shaped matches — in findings section: 25
- Finding-shaped matches — surviving validation: 25
