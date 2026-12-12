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
reviewedSha: 5268b467bede9964d0f7b71f541eb6b93c1a39ee
reviewedBlob: 3a624774d012c9dd059e9b85885a81f6ceb5af1b
reviewedBlobCurrent: false
parentBlob: 48bf9c774034ecd197766b0699ee6b9df9e0ed74
parentBlobCurrent: true
revision_number: 2
toolsGiven: [read_file, list_files, grep]
toolCallsMade: 109
injected:
  - key: input
    path: "project-documents/user/slices/950-slice.usage-limit-handling-across-providers-resume-limit-types-early-pause-codex-openai-compatible.md"
    chars: 38084
    sha256: 0b8e66809f813214f433d32408ac0f352d9cdb399790e0be73b014598fd48711
    whole: true
  - key: against
    path: "project-documents/user/architecture/900-arch.maintenance-and-refactoring.md"
    chars: 2090
    sha256: c5b8ecf451d99b9ec36789cc49909c7e9bfc246f12e1d7b97ba9a3d605d2609c
    whole: true
filesRead:
  - "src/squadron/providers/sdk/rate_limit.py"
  - "src/squadron/providers/errors.py"
  - "src/squadron/providers/sdk/agent.py"
  - "src/squadron/providers/sdk/api_error.py"
  - "src/squadron/pipeline/sdk_session.py"
  - "src/squadron/review/review_client.py"
  - "src/squadron/pipeline/implement_progress.py"
  - "src/squadron/pipeline/context_rotation.py"
  - "src/squadron/pipeline/actions/review.py"
  - "src/squadron/pipeline/actions/compact.py"
  - "src/squadron/recipes/recipe_runner.py"
  - "src/squadron/pipeline/failure_kind.py"
  - "src/squadron/pipeline/executor.py"
  - "src/squadron/providers/codex/agent.py"
  - "src/squadron/providers/openai/agent.py"
  - "project-documents/user/architecture/900-slices.maintenance-and-refactoring.md"
  - "src/squadron/pipeline/run_wait.py"
  - "src/squadron/config/manager.py"
  - "src/squadron/providers/profiles.py"
  - ".venv/lib/python3.13/site-packages/openai_codex/_version.py"
  - ".venv/lib/python3.13/site-packages/openai_codex/async_client.py"
  - ".venv/lib/python3.13/site-packages/openai_codex/generated/v2_all.py"
  - "src/squadron/recipes/dedupe_stage.py"
  - "src/squadron/metrology/audit.py"
  - "src/squadron/cli/commands/review.py"
  - "src/squadron/pipeline/actions/review_recipe.py"
  - "src/squadron/recipes/recipe_review.py"
  - "src/squadron/pipeline/actions/dispatch.py"
  - "src/squadron/pipeline/sdk_turns.py"
  - "src/squadron/pipeline/resolver.py"
  - ".venv/lib/python3.13/site-packages/claude_agent_sdk/types.py"
  - "tests/cli/test_runs_command.py"
  - "tests/pipeline/test_sdk_session.py"
  - "src/squadron/benchmark/bench_runner.py"
searches:
  - "grep UsageLimitReached|LimitWindow|usage_limit_stamp in ."
  - "grep behave the same|both SDK paths in /Users/manta/source/repos/manta/squadron/project-documents"
  - "list_files **/*{errors,rate_limit,failure_kind,sdk_session,run_wait,limit_resume,usage_pause}*.py in /Users/manta/source/repos/manta/squadron"
  - "grep SDK paths|behave the same|950|usage.limit in /Users/manta/source/repos/manta/squadron/project-documents/user/architecture/900-slices.maintenance-and-refactoring.md"
  - "grep _skip_unparseable|_read_turn|api_error_from_reply|rate_limit_rejection|is_usage_limit|RateLimitRejected|from_info|ProviderRateLimitError|usage_limit_stamp in /Users/manta/source/repos/manta/squadron/src"
  - "grep class AssistantMessage\\b|class RateLimitInfo|rate_limit_type|AssistantMessageError|RateLimitStatus|RateLimitType|^    error:|^    utilization:|^    resets_at: in /Users/manta/source/repos/manta/squadron/.venv/lib/python3.13/site-packages/claude_agent_sdk/types.py"
  - "grep MagicMock\\(spec=AssistantMessage\\)|error = None|\\.error\\b in /Users/manta/source/repos/manta/squadron/tests/pipeline/test_sdk_session.py"
  - "grep def test_usage_limit_reply_raises_with_the_cli_notice|def test_client_mode_raises_so_no_recovery_turn_follows in /Users/manta/source/repos/manta/squadron/tests/providers/sdk"
  - "grep except\\s*\\(?\\s*(ProviderError|ProviderAPIError|ProviderRateLimitError|ProviderAuthError|BudgetExhaustedError)\\b|except\\s+Exception|except\\s*: in /Users/manta/source/repos/manta/squadron/src"
  - "grep UsageLimitReached in /Users/manta/source/repos/manta/squadron"
  - "grep pauses_run|USAGE_LIMIT|usage_limit_resets_at|def checkpoint_document|class CheckpointKind|def cost_cap_stamp|claude_agent_sdk\\.query|sdk_query\\(|from claude_agent_sdk import .*\\bquery\\b|_execute_prompt_only\\( in /Users/manta/source/repos/manta/squadron/src"
  - "grep def wait\\b|def runs_wait|\\\"wait\\\"|timeout|resume|exit_code|Exit\\(|typer.Exit|WAIT_EXIT_CODES|--json|--timeout in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/runs.py"
  - "grep owner|already running|lock|flock|RUNNING_STATUS|def resume|working_directory in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline"
  - "grep _step_sdk_candidate|def is_sdk_profile|def read_cost_cap|remaining_budget\\(|usage_pause|pool_policy ==|def _budget_exhausted_result|PoolClassificationPolicy\\.|each|loop in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep owner|working_directory|already|RUNNING_STATUS in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep def is_sdk_profile|def get_open_unit_interval_config|def get_config\\b|def get_typed_config|def read_cost_cap|def resolve_sq_path|PERSISTENT_SESSION_STEP_TYPES\\s*=|CONFIG_KEYS\\s*[:=]|^CODEX_|pipeline\\.max_cost_usd|sandbox|usage_pause in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep def is_sdk_profile|def get_open_unit_interval_config|def get_typed_config|def get_config\\b|def read_cost_cap|def resolve_sq_path|def profile_credentials|def remaining_budget|^CONFIG_KEYS|PERSISTENT_SESSION_STEP_TYPES\\s*[:=]|class LimitClassifier|class ProfileName|class ProviderProfile|MIN_VALUE|clas\u2026 in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep default=None|default=\"\"|\\\"pipeline\\.|_KEY\\b.*= in /Users/manta/source/repos/manta/squadron/src/squadron/config/keys.py"
  - "grep RateLimitReachedType|GetAccountRateLimitsResponse|rate_limit_reached_type|window_duration_mins|used_percent|resets_at|^class (CodexError|JsonRpcError|CodexRpcError|TransportClosedError|ServerBusyError|RetryLimitExceededError)|account/rateLimits/read|raise RuntimeError|def request\\b|self\\._client\\b|_\u2026 in /Users/manta/source/repos/manta/squadron/.venv/lib/python3.13/site-packages/openai_codex"
  - "grep RateLimit in /Users/manta/source/repos/manta/squadron/.venv/lib/python3.13/site-packages/openai_codex"
  - "list_files **/*.py in /Users/manta/source/repos/manta/squadron/.venv/lib/python3.13/site-packages/openai_codex"
  - "grep openai-codex|openai_codex|claude-agent-sdk|claude_agent_sdk in /Users/manta/source/repos/manta/squadron"
  - "list_files openai_codex*.dist-info/* in /Users/manta/source/repos/manta/squadron/.venv/lib/python3.13/site-packages"
  - "grep ^Version:|^Name: in /Users/manta/source/repos/manta/squadron/.venv/lib/python3.13/site-packages"
  - "grep rate.?limit|ratelimit in /Users/manta/source/repos/manta/squadron/.venv/lib/python3.13/site-packages"
  - "grep ^class (CodexError|JsonRpcError|CodexRpcError|TransportClosedError|ServerBusyError|RetryLimitExceededError|RpcError|CodexProtocolError)\\b|^class \\w+\\((CodexError|JsonRpcError|CodexRpcError)\\) in /Users/manta/source/repos/manta/squadron/.venv/lib/python3.13/site-packages/openai_codex/errors.py"
  - "grep def request|_client|class AsyncCodex\\b|class AsyncCodex\\(|RuntimeError in /Users/manta/source/repos/manta/squadron/.venv/lib/python3.13/site-packages/openai_codex"
  - "grep RateLimit|rateLimits|rate_limit|GetAccountRateLimits in /Users/manta/source/repos/manta/squadron/.venv/lib/python3.13/site-packages/openai_codex/generated/v2_all.py"
  - "grep class AsyncCodex|_client|def request|RuntimeError|def thread_start in /Users/manta/source/repos/manta/squadron/.venv/lib/python3.13/site-packages/openai_codex/async_client.py"
  - "grep RuntimeError|class TurnHandle|class AsyncTurnHandle|def run\\b|async def run\\b in /Users/manta/source/repos/manta/squadron/.venv/lib/python3.13/site-packages/openai_codex/_run.py"
  - "grep class AsyncCodex\\b|self\\._client|_client:|_client =|async def __aenter__|def __init__ in /Users/manta/source/repos/manta/squadron/.venv/lib/python3.13/site-packages/openai_codex/api.py"
  - "grep RateLimit|GetAccountRateLimits|CodexError|JsonRpcError|TransportClosedError|CodexRpcError in /Users/manta/source/repos/manta/squadron/.venv/lib/python3.13/site-packages/openai_codex/__init__.py"
  - "grep rate|Rate in /Users/manta/source/repos/manta/squadron/.venv/lib/python3.13/site-packages/openai_codex/api.py"
  - "grep Codex turn failed|RuntimeError\\(|rate_limit|test_sdk_surface|_client in /Users/manta/source/repos/manta/squadron/tests"
  - "grep def _display_recovery in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/run.py"
  - "list_files {docs/COMMANDS.md,docs/PIPELINES.md,CHANGELOG.md,tests/providers/codex/test_sdk_surface.py,tests/cli/**/test_runs*.py,tests/pipeline/test_run_wait.py} in /Users/manta/source/repos/manta/squadron"
  - "grep except ProviderError|except \\(|usage_limit|failure_kind|FAILURE_KIND in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/actions/dispatch.py"
  - "grep RecipePartAborted|\\.cause\\b in /Users/manta/source/repos/manta/squadron/src"
  - "grep def _exception_result|def _provider_failure|_save_failure_artifact\\(|return ActionResult|stamp\\(|failure_kind|FAILURE_KIND_KEY in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/actions/review.py"
  - "grep except Exception|except ProviderError|ProviderError|usage_limit|run_review|create_agent in /Users/manta/source/repos/manta/squadron/src/squadron/review/addressed/judge.py"
  - "grep DispatchTurns\\(|turns = |rate_limit_rejection in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline"
  - "grep resets_at|rejected|UsageLimitReached|ProviderRateLimitError|backoff|sleep in /Users/manta/source/repos/manta/squadron/tests/providers/sdk"
  - "grep ^ in /Users/manta/source/repos/manta/squadron/src/squadron/providers/openai/agent.py"
  - "grep ^ in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/runs.py"
  - "grep ^ in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/sdk_session.py"
  - "grep ^ in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/executor.py"
  - "grep ^ in /Users/manta/source/repos/manta/squadron/src/squadron/providers/sdk/agent.py"
  - "grep ^ in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/run.py"
  - "grep def runs_dir|runs_dir\\b.*=|def runs_dir in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/state.py"
  - "grep \"--project\"|\\\"unset\\\"|def unset|def set_command|def config_set|--project in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands"
  - "grep def test_profile_credentials_keys_and_values|sandbox|BUILT_IN_PROFILES\\s*[:=]|\"openrouter\":|ProfileName\\.OPENROUTER in /Users/manta/source/repos/manta/squadron"
  - "grep test_profile_credentials_keys_and_values|def test_client_and_config_names in /Users/manta/source/repos/manta/squadron/tests"
  - "grep except openai\\.|except \\(openai\\.|APIStatusError|RateLimitError|AuthenticationError|PermissionDeniedError in /Users/manta/source/repos/manta/squadron/src/squadron/providers/openai"
  - "grep \\.claim\\(|RuntimeError|is_live\\( in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/run.py"
  - "list_files {tests/cli,tests/metrology,tests/pipeline,tests/providers} in /Users/manta/source/repos/manta/squadron"
  - "grep def cascade_candidates in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/resolver.py"
  - "grep CONFIG_KEYS|\"checkpoint\"|checkpoint_document|Resume with|usage_limit_resets_at|limit_window|WAIT_EXIT_CODES in /Users/manta/source/repos/manta/squadron/tests"
  - "grep USAGE_LIMIT|hit_usage_limit|usage_limit in /Users/manta/source/repos/manta/squadron/src/squadron/replay/outcome.py"
  - "grep sys\\.stdin|\\binput\\(|typer\\.prompt|typer\\.confirm|isatty\\( in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep _interactive_available\\(\\)|def _interactive|interactive in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/executor.py"
  - "grep _is_interactive\\(\\) in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/executor.py"
sectionsInDocument: 39
sectionsCovered: 39
effort: xhigh
turns: 110
promptTokens: 9941946
cachedTokens: 9635185
cacheWriteTokens: 306659
completionTokens: 210542
durationSeconds: 915.0
costUsd: 1.125403
costBasis: provider
runId: run-20261212-p4-6ed8e585
squadronVersion: 0.25.9
findings:
  - id: F001
    severity: fail
    category: correctness
    summary: "Auto-resumed child inherits the wait's stdin, so an interactive checkpoint blocks the unattended run"
    location: "project-documents/user/slices/950-slice.usage-limit-handling-across-providers-resume-limit-types-early-pause-codex-openai-compatible.md:266"
  - id: F002
    severity: fail
    category: error-handling
    summary: "Recipe-review limits reach a branch that never stamps the pause"
    location: "project-documents/user/slices/950-slice.usage-limit-handling-across-providers-resume-limit-types-early-pause-codex-openai-compatible.md:171"
  - id: F003
    severity: concern
    category: architecture
    summary: "The session path still diverges from the one-shot path on the same rejected event, which conflicts with the plan"
    location: "project-documents/user/slices/950-slice.usage-limit-handling-across-providers-resume-limit-types-early-pause-codex-openai-compatible.md:167"
    conflictsWith: "project-documents/user/architecture/900-slices.maintenance-and-refactoring.md"
  - id: F004
    severity: concern
    category: error-handling
    summary: "Session rejection state persists across throttle retries and pre-empts the budget stop"
    location: "project-documents/user/slices/950-slice.usage-limit-handling-across-providers-resume-limit-types-early-pause-codex-openai-compatible.md:163"
  - id: F005
    severity: concern
    category: integration
    summary: "Benchmark and replay are affected by the new `usage_limit` outcome, not \"no change\""
    location: "project-documents/user/slices/950-slice.usage-limit-handling-across-providers-resume-limit-types-early-pause-codex-openai-compatible.md:319"
  - id: F006
    severity: concern
    category: error-handling
    summary: "Compact's prompt-only path is a third SDK path outside D3, and it can report a limit as success"
    location: "project-documents/user/slices/950-slice.usage-limit-handling-across-providers-resume-limit-types-early-pause-codex-openai-compatible.md:171"
  - id: F007
    severity: concern
    category: error-handling
    summary: "Another broad catch on the model path turns a limit into a verdict"
    location: "project-documents/user/slices/950-slice.usage-limit-handling-across-providers-resume-limit-types-early-pause-codex-openai-compatible.md:171"
  - id: F008
    severity: concern
    category: correctness
    summary: "D7 misstates the existing SDK-step selector, and the test at line 410 depends on the misstatement"
    location: "project-documents/user/slices/950-slice.usage-limit-handling-across-providers-resume-limit-types-early-pause-codex-openai-compatible.md:244"
  - id: F009
    severity: concern
    category: correctness
    summary: "The Codex snapshot contradicts D8's reset-time resume, and D4 does not name the snapshot field"
    location: ".venv/lib/python3.13/site-packages/openai_codex/generated/v2_all.py:10782"
  - id: F010
    severity: concern
    category: correctness
    summary: "The import path is not the package root, and the ImportError branch would hide a wrong path"
    location: "project-documents/user/slices/950-slice.usage-limit-handling-across-providers-resume-limit-types-early-pause-codex-openai-compatible.md:192"
  - id: F011
    severity: concern
    category: error-handling
    summary: "The child's inherited stderr keeps a caller's pipe open, and the child can then write to a closed pipe"
    location: "project-documents/user/slices/950-slice.usage-limit-handling-across-providers-resume-limit-types-early-pause-codex-openai-compatible.md:266"
  - id: F012
    severity: concern
    category: concurrency
    summary: "Two resumers can each spawn a child for the same reset, and the guard D8 relies on is non-atomic"
    location: "project-documents/user/slices/950-slice.usage-limit-handling-across-providers-resume-limit-types-early-pause-codex-openai-compatible.md:266"
  - id: F013
    severity: concern
    category: error-handling
    summary: "The sleep and hold loops have no handling for state reads that fail"
    location: "project-documents/user/slices/950-slice.usage-limit-handling-across-providers-resume-limit-types-early-pause-codex-openai-compatible.md:266"
  - id: F014
    severity: concern
    category: correctness
    summary: "Pre-slice paused runs show `limit_window: unknown`, a fallback that hides \"not recorded\""
    location: "project-documents/user/slices/950-slice.usage-limit-handling-across-providers-resume-limit-types-early-pause-codex-openai-compatible.md:440"
  - id: F015
    severity: concern
    category: correctness
    summary: "D1 and D9 disagree on whether `limit_type` is persisted"
    location: "project-documents/user/slices/950-slice.usage-limit-handling-across-providers-resume-limit-types-early-pause-codex-openai-compatible.md:137"
  - id: F016
    severity: concern
    category: scope
    summary: "The eight-step plan does not meet the architecture's grouped-slice rule, and it calls new capabilities hardening"
    location: "project-documents/user/slices/950-slice.usage-limit-handling-across-providers-resume-limit-types-early-pause-codex-openai-compatible.md:460"
  - id: F017
    severity: concern
    category: proportionality
    summary: "The design is sized for a feature, not for a maintenance slice"
    location: "project-documents/user/slices/950-slice.usage-limit-handling-across-providers-resume-limit-types-early-pause-codex-openai-compatible.md"
  - id: F018
    severity: concern
    category: architecture
    summary: "Readings live in a process-wide module global that the executor reads, which is a hidden dependency"
    location: "project-documents/user/slices/950-slice.usage-limit-handling-across-providers-resume-limit-types-early-pause-codex-openai-compatible.md:233"
  - id: F019
    severity: note
    category: correctness
    summary: "The early-pause call site is more than one line, and its order against the slice 947 cap is not stated"
    location: "project-documents/user/slices/950-slice.usage-limit-handling-across-providers-resume-limit-types-early-pause-codex-openai-compatible.md:244"
  - id: F020
    severity: note
    category: risk
    summary: "Early pause fires only when the CLI sends a reading, and the risk list does not say so"
    location: "project-documents/user/slices/950-slice.usage-limit-handling-across-providers-resume-limit-types-early-pause-codex-openai-compatible.md:446"
  - id: F021
    severity: note
    category: testing
    summary: "The nine mock edits are not needed"
    location: "project-documents/user/slices/950-slice.usage-limit-handling-across-providers-resume-limit-types-early-pause-codex-openai-compatible.md:298"
  - id: F022
    severity: note
    category: error-handling
    summary: "The reply check in `_read_turn` also runs during the interrupt drain"
    location: "project-documents/user/slices/950-slice.usage-limit-handling-across-providers-resume-limit-types-early-pause-codex-openai-compatible.md:163"
  - id: F023
    severity: note
    category: correctness
    summary: "A limit reported as a JSON-RPC error on turn start never reaches the Codex snapshot check"
    location: "project-documents/user/slices/950-slice.usage-limit-handling-across-providers-resume-limit-types-early-pause-codex-openai-compatible.md:180"
  - id: F024
    severity: note
    category: structure
    summary: "A second `sq` lookup duplicates `resolve_sq_path`"
    location: "project-documents/user/slices/950-slice.usage-limit-handling-across-providers-resume-limit-types-early-pause-codex-openai-compatible.md:266"
  - id: F025
    severity: note
    category: structure
    summary: "Two files the design grows exceed the size guideline"
    location: "project-documents/user/slices/950-slice.usage-limit-handling-across-providers-resume-limit-types-early-pause-codex-openai-compatible.md:476"
  - id: F026
    severity: note
    category: testability
    summary: "The walkthrough's state-file edits do not say how to find the paused action"
    location: "project-documents/user/slices/950-slice.usage-limit-handling-across-providers-resume-limit-types-early-pause-codex-openai-compatible.md:372"
  - id: F027
    severity: note
    category: operability
    summary: "A \"wait ended: paused\" WARNING is logged on every intermediate pause"
    location: "project-documents/user/slices/950-slice.usage-limit-handling-across-providers-resume-limit-types-early-pause-codex-openai-compatible.md:268"
  - id: F028
    severity: note
    category: documentation
    summary: "Frontmatter lists no dependencies, but the body consumes slice 947"
    location: "project-documents/user/slices/950-slice.usage-limit-handling-across-providers-resume-limit-types-early-pause-codex-openai-compatible.md:6"
  - id: F029
    severity: pass
    category: verification
    summary: "`UsageLimitReached` importers and the test migration match the code"
    location: "project-documents/user/slices/950-slice.usage-limit-handling-across-providers-resume-limit-types-early-pause-codex-openai-compatible.md:297"
  - id: F030
    severity: pass
    category: verification
    summary: "SDK window types, horizon and retry budget match the design"
    location: "project-documents/user/slices/950-slice.usage-limit-handling-across-providers-resume-limit-types-early-pause-codex-openai-compatible.md:169"
  - id: F031
    severity: pass
    category: verification
    summary: "The OpenAI-compatible classifier placement is correct"
    location: "project-documents/user/slices/950-slice.usage-limit-handling-across-providers-resume-limit-types-early-pause-codex-openai-compatible.md:218"
  - id: F032
    severity: pass
    category: verification
    summary: "The Codex SDK surface D4 needs exists in the locked version"
    location: "project-documents/user/slices/950-slice.usage-limit-handling-across-providers-resume-limit-types-early-pause-codex-openai-compatible.md:190"
  - id: F033
    severity: pass
    category: verification
    summary: "The D10 quote matches the plan entry"
    location: "project-documents/user/slices/950-slice.usage-limit-handling-across-providers-resume-limit-types-early-pause-codex-openai-compatible.md:291"
---

# Review: slice — slice 950

**Verdict:** FAIL
**Model:** claude-haiku-5-5

## Findings

### [FAIL] Auto-resumed child inherits the wait's stdin, so an interactive checkpoint blocks the unattended run

D8 starts `sq run --resume` with `start_new_session=True` and sets stdout and stderr, but says nothing about stdin, so the child inherits the wait's terminal. `_is_interactive()` is `sys.stdin.isatty()` (`src/squadron/pipeline/executor.py:379-381`). When that is true, a checkpoint shows its menu and calls `input()` (`executor.py:404-466`). In a detached session that read blocks on a prompt nobody can answer, so the run hangs until `--timeout`. The walkthrough's step 4 runs from a terminal and reaches this. Fix: D8 sets `stdin=subprocess.DEVNULL`. The child then takes the non-interactive path, which falls back to EXIT (`executor.py:414-417`). Add a test that asserts the child's stdin.

### [FAIL] Recipe-review limits reach a branch that never stamps the pause

D3 says the recipe stages re-raise `UsageLimitReached` "so it reaches the review action". Success criterion line 327 and test line 394 require the run to pause. But `run_recipe_part` wraps any exception as `RecipePartAborted` (`src/squadron/pipeline/actions/review_recipe.py:187-192`). The review action handles that wrapper at `src/squadron/pipeline/actions/review.py:243-248`. That branch builds its result through `_exception_result` (`review.py:253-284`) and stamps only `aborted.record`, never `usage_limit_stamp`. The stamp the design names is on the `ProviderError` clause (`review.py:599`), which a recipe error never reaches. As written, a recipe limit fails the step. Fix: stamp `usage_limit_stamp(aborted.error)` in `_exception_result`, which covers every branch, and name that place in D3.

### [CONCERN] The session path still diverges from the one-shot path on the same rejected event, which conflicts with the plan

Plan entry 950 says "make both SDK paths behave the same" (`900-slices…md:518`). D10 (line 291) says the design now agrees. But D3 keeps a session-only trigger: `_read_turn` raises `UsageLimitReached` for an error result after any rejected event, whatever the reset time (`src/squadron/pipeline/sdk_session.py:504-505`). The one-shot path backs off on a rejected event whose reset is inside 300 s (`src/squadron/providers/sdk/agent.py:194-198`, `rate_limit.py:67`). The ruling covered only the reply rule and the classifier call, so this conflict is still open. It needs a PM ruling, or one path needs to change.

### [CONCERN] Session rejection state persists across throttle retries and pre-empts the budget stop

D3 says each path keeps the last rejected info "of the current call". In the session, `DispatchTurns` is created once per dispatch (`sdk_session.py:290`), and `rate_limit_rejection` is set at `sdk_session.py:497`. `_read_turn_with_retry` (`sdk_session.py:434-461`) retries the throttle inside that same dispatch without clearing it. `_read_turn` then checks the stale rejection before the budget subtype (`sdk_session.py:504-510`). A throttled dispatch that later stops at the run's budget therefore raises `UsageLimitReached` with an old reset time, instead of `BudgetExhaustedError` (the slice 947 cost cap). Line 167 keeps this "unchanged", so it would ship. Fix: clear `turns.rate_limit_rejection` at the start of each pass, and add the throttle-then-budget case to the test list.

### [CONCERN] Benchmark and replay are affected by the new `usage_limit` outcome, not "no change"

Line 319 says benchmark and replay "need no change". Routing Codex, OpenAI-compatible and review-stage limits into `usage_limit` changes their recorded results. `src/squadron/benchmark/bench_runner.py:201-214` stops the whole benchmark early (status PARTIAL) on `ProducerOutcome.USAGE_LIMIT`. `src/squadron/benchmark/replay_outcome.py:62` maps that outcome to `AbsenceClass.HARNESS`. These cases were generic failures before. The design should state the change and either accept it with a test, or keep those failures out of the usage-limit path.

### [CONCERN] Compact's prompt-only path is a third SDK path outside D3, and it can report a limit as success

D3 stamps only the session branch of the compact action. With no session, `_execute_prompt_only` runs (`src/squadron/pipeline/actions/compact.py:73`). It calls `claude_agent_sdk.query` directly (`compact.py:163`), ignores rate-limit events and error replies, and catches `Exception` into a stampless failure (`compact.py:183-193`). Separately, `_await_boundary` returns normally when the stream ends without `compact_boundary` (`compact.py:159-182`). The action then returns `success=True` (`compact.py:195-203`). As far as the code shows, a limit on this path is reported as a successful compact. Bring this path under the rule, or state that it is out of scope, and fix the success-without-boundary case.

### [CONCERN] Another broad catch on the model path turns a limit into a verdict

The stamp paragraph lists the catch sites to change but omits the findings-addressed judge. It calls `run_review_with_profile` inside `except Exception` and fails closed to UNKNOWN (`src/squadron/review/addressed/judge.py:117-130`). A usage limit there becomes a verdict a human must decide, not a pause. Add `UsageLimitReached` to the re-raise list, or name the judge as out of scope.

### [CONCERN] D7 misstates the existing SDK-step selector, and the test at line 410 depends on the misstatement

Line 244 says `is_sdk_profile` "is true for no profile at all". It is true for `"sdk"` and for `None` (`src/squadron/providers/profiles.py:183-191`), so the design is right not to call it but wrong about why. Line 244 also says the selector excludes "steps with no model". `_step_sdk_candidate` returns None only when every cascade level is empty (`src/squadron/pipeline/executor.py:878-880`). `cascade_candidates` includes `cli_override`, `pipeline_model` and `config_default` (`src/squadron/pipeline/resolver.py:144-150`). A no-model step that inherits an SDK default is therefore checked. The test at line 410 ("has no model: the step runs") expects the opposite. Decide which behaviour is wanted, then restate both the reason and the test.

### [CONCERN] The Codex snapshot contradicts D8's reset-time resume, and D4 does not name the snapshot field

The installed SDK documents `ordinary_usage_allowed` as the backend's permission and says "clients must not infer recovery from percentages or reset times" (`v2_all.py:10782-10788`). D8 (line 259) resumes a used-up session window at its reset time plus 60 s, which is that inference. D4 also does not say whether it reads `rate_limits` (the single-bucket view) or `rate_limits_by_limit_id` (`v2_all.py:10799-10812`), which are different views of the same account. Fix: gate auto-resume on `ordinary_usage_allowed` being false, or justify the reset-time inference. Name the field read.

### [CONCERN] The import path is not the package root, and the ImportError branch would hide a wrong path

`RateLimitReachedType` and `GetAccountRateLimitsResponse` are not exported from `openai_codex`. They live in `openai_codex.generated.v2_all` (`v2_all.py:3622`, `:10771`; `openai_codex/__init__.py` exports neither). D4 gives no path. It also catches `ImportError` as "the installed SDK lacks" these names, but the locked 0.160.0 has them, so that branch covers a case the floor excludes. A wrong import path would turn every Codex limit into a WARNING and a plain `ProviderError`, with no classification. Name the module path, and pin it in the `test_sdk_surface.py` change (line 342).

### [CONCERN] The child's inherited stderr keeps a caller's pipe open, and the child can then write to a closed pipe

The child writes to the wait's stderr fd. A caller that reads that stream to EOF (for example `subprocess.run(..., capture_output=True)` in automation) gets EOF only when the child exits. The wait's own exit on `--timeout` (exit 4) or after a decline is therefore not seen. Once the wait's reader is gone, the child's next write fails with EPIPE, and D8 does not say what the child does then. Line 266 also says the child "does not depend on the wait staying alive", but it does depend on its stderr. Fix: send the child's output to a log file under the run directory, or state the caller-visible behaviour and the EPIPE handling.

### [CONCERN] Two resumers can each spawn a child for the same reset, and the guard D8 relies on is non-atomic

The per-wait rule (line 262) does not stop two waits, or a wait plus a manual `sq run --resume`, from both spawning for the same reset. The code's guard is `RunState` claim, which checks and writes non-atomically (`src/squadron/pipeline/state.py:500-516`, with the caveat stated at line 504). `sq run` also pre-checks liveness (`src/squadron/cli/commands/run.py:296-311`). D8 names neither. Name the guard. State that a child refused by `claim` makes its wait follow the running run. Acknowledge the race.

### [CONCERN] The sleep and hold loops have no handling for state reads that fail

Both loops re-read run state, and the design says nothing about a read that fails. `wait_for_run`'s `_poll` maps `FileNotFoundError` to NOT_FOUND (exit 5) and `STATE_READ_ERRORS` to UNREADABLE (exit 6) (`src/squadron/pipeline/run_wait.py:105-117`). The new loops need the same outcomes stated explicitly.

### [CONCERN] Pre-slice paused runs show `limit_window: unknown`, a fallback that hides "not recorded"

Line 440 makes a missing `usage_limit_window` read as `unknown`. General rules forbid silent fallback values. A missing key should read as not recorded (`null`). `unknown` is also what a provider that gave no type reports (line 152), so the two cases become indistinguishable. The impact is display-only, since D8 declines any non-session window (line 258).

### [CONCERN] D1 and D9 disagree on whether `limit_type` is persisted

Line 137 says `limit_type` is "for the message and logs only". Line 280 writes it into step metadata as `usage_limit_type`. Pick one and fix the other.

### [CONCERN] The eight-step plan does not meet the architecture's grouped-slice rule, and it calls new capabilities hardening

The architecture allows a grouped slice only when each item commits separately and reverts without touching the others (`900-arch…md:39`). It also excludes new feature areas (line 33). The design's own dependencies block independent reverts. Steps 2–7 import the types step 1 moves. Step 4 reads the readings from step 3. Step 7 needs step 1's window type and step 4's early flag. The design states no per-step commit plan. Line 47 calls auto-resume, early pause and a classifier registry "operational hardening… adds no new command". Either split into three slices (classification D1–D5 and D9; early pause D6–D7; auto-resume D8), or state a commit-and-revert plan and confirm the feature/maintenance placement with the PM.

### [CONCERN] The design is sized for a feature, not for a maintenance slice

The architecture asks for a "lighter-weight" process given the maintenance nature (`900-arch…md:41`). The design has 10 decisions, 5 new modules, 53 test-case lines, 4 metadata keys, 3 checkpoint fields and a process supervisor. Line 47 describes the slice as "one flag, one config key, one profile field". Cuts, largest first:
- **D8's hold loop and the deadline split across a resume.** If `--timeout` need not bound the resumed run, a blocking child removes the hold loop, `Popen.poll` and the exit-4-with-child-running path. The plan's "exits with the resumed run's outcome" criterion still holds.
- **The user-facing `limit_classifier` field and the `LimitClassifierName` enum.** The plan requires "a single protocol, selected by provider profile" (`900-slices…md:518`). Keep the protocol, select the built-in OpenRouter classifier by profile name, and let #416 add the config surface.
- **The Codex `ImportError` branch** (line 192). The floor excludes that case.
- **D10, the Overview history (lines 32–37), the migration list that repeats D1 and the tests (297–299), and Success Criteria (321–349) that repeat Test Cases (386–440).**
- **The `notice` keyword (line 137).** Only the message reads it.

### [CONCERN] Readings live in a process-wide module global that the executor reads, which is a hidden dependency

`providers/sdk/usage_readings.py` is written by SDK agents and read by `pipeline/usage_pause.py` through a module-level accessor (D6). The executor already carries run-scoped state in `services` (`executor.py`, `services.spend.known_usd`). Line 233 says SDK agents have no handle on the run. Pass one store from the provider registry, or from run services, to both ends instead. A hidden global is what "program to interfaces" rules out.

### [NOTE] The early-pause call site is more than one line, and its order against the slice 947 cap is not stated

Returning a paused step needs a helper like `_budget_exhausted_result` (`executor.py:811-843`), which builds the StepResult, notifies the observer and returns PAUSED. The check also has to sit before the `sdk_session is None` block that holds the 947 cap check (`executor.py:699-707`). Line 318 does not say which runs first.

### [NOTE] Early pause fires only when the CLI sends a reading, and the risk list does not say so

The SDK documents `RateLimitInfo` as emitted "when rate limit state changes" (`claude_agent_sdk/types.py:1765`). The walkthrough (line 366) admits a run may get no reading. The risk list (446–448) omits this, and success criterion line 330 reads as if readings are routine. Add it as a risk with its consequence.

### [NOTE] The nine mock edits are not needed

`AssistantMessage.parent_tool_use_id` is a defaulted dataclass field (`claude_agent_sdk/types.py:1394`). A spec'd mock therefore returns a truthy child for it, and `api_error_from_reply` returns None for any reply with a parent id (`src/squadron/providers/sdk/api_error.py:36`). The new check reuses that function (line 165), so the nine mocks are not read as errors. The edit is harmless, but the stated reason is wrong.

### [NOTE] The reply check in `_read_turn` also runs during the interrupt drain

`_interrupt_and_drain` calls `_read_turn(accept_error=True)` (`sdk_session.py:560-562`) and catches only `_IdleTimeout`. A `rate_limit` reply during the drain would raise `UsageLimitReached` out of `_interrupt_and_drain`, past the `DispatchStalledError` and `session_usable` handling in `_interrupt_stalled_turn` (`sdk_session.py:535-546`). Name the drain in D3.

### [NOTE] A limit reported as a JSON-RPC error on turn start never reaches the Codex snapshot check

D4 checks only the RuntimeError path. `_run_turn_translating_errors` maps `CodexRpcError` to "Codex rejected the request" with no limit check (`src/squadron/providers/codex/agent.py:155-158`). If the runtime reports a reached limit as an RPC error, the design misses it. Verify on a live account, or check that branch too.

### [NOTE] A second `sq` lookup duplicates `resolve_sq_path`

`resolve_sq_path` (`src/squadron/benchmark/production_deps.py:71-76`) finds `sq` with `shutil.which` and raises a benchmark refusal. The design's lookup repeats the `which` step and adds the interpreter-relative candidate. Factor the lookup into a neutral helper that returns None, and have `resolve_sq_path` wrap it.

### [NOTE] Two files the design grows exceed the size guideline

The design flags `providers/openai/agent.py` (779 lines). It also grows `pipeline/sdk_session.py`, which is 813 lines, through the reply check and the rejection path (lines 163 and 167), and does not mention that. Keep the rule in `providers/sdk/rate_limit.py`, as D3 intends.

### [NOTE] The walkthrough's state-file edits do not say how to find the paused action

Steps 3 and 4 hand-edit the state file. The design does not name the file format, the path to the paused action's metadata, or how the keys nest. An operator would have to read the code to do it.

### [NOTE] A "wait ended: paused" WARNING is logged on every intermediate pause

`wait_for_run` logs a WARNING whenever it returns a non-COMPLETED outcome (`src/squadron/pipeline/run_wait.py:97-100`). D8 calls it repeatedly, so each intermediate limit pause logs "wait on run … ended: paused" while the wait carries on. Log the resume decision instead, or suppress the warning on the resume path.

### [NOTE] Frontmatter lists no dependencies, but the body consumes slice 947

`dependencies: []` conflicts with Integration Points, which consume 947's cap result (line 318). 947 is marked complete in the plan (`900-slices…md:506`), so nothing is blocked, but the frontmatter should show it.

### [PASS] `UsageLimitReached` importers and the test migration match the code

Importers are `src/squadron/pipeline/failure_kind.py:14` and `src/squadron/pipeline/sdk_session.py:64`, plus the two test files. `from_info` is called only at `sdk_session.py:496` and `:505`. `tests/pipeline/actions/test_dispatch_session.py:399` constructs the error with two positional arguments, which the keyword-only `window=` breaks, and the migration list names that file. The nine `MagicMock(spec=AssistantMessage)` sites in `tests/pipeline/test_sdk_session.py` (lines 168–536) number nine.

### [PASS] SDK window types, horizon and retry budget match the design

`RateLimitType` is `five_hour | seven_day | seven_day_opus | seven_day_sonnet | overage` (`claude_agent_sdk/types.py:1758-1760`), which matches D3's table. The 300 s horizon and the 2–60 s backoff match `rate_limit.py:30-40` and `:67`. Query mode raises `ProviderRateLimitError` (`agent.py:322-325`), and client mode raises `ProviderError` (`agent.py:380-382`).

### [PASS] The OpenAI-compatible classifier placement is correct

`_respond` (`src/squadron/providers/openai/agent.py:329-336`) has the Auth, PermissionDenied, RateLimit and APIStatusError clauses in the order D5 says. It is the only place status errors are mapped, so a classifier call ahead of those clauses sees every case.

### [PASS] The Codex SDK surface D4 needs exists in the locked version

`uv.lock` and the installed package are both 0.160.0. The package has `AsyncCodex._client` (`api.py:317`), `AsyncCodexClient.request(method, params, *, response_model)` (`async_client.py:132-138`), `RateLimitSnapshot.primary`, `secondary` and `rate_limit_reached_type` (`v2_all.py:8886-8908`), and the five `RateLimitReachedType` values D4 names (`v2_all.py:3622-3627`). A failed turn raises a bare `RuntimeError` (`_run.py:64-65`). `CodexRpcError`, `JsonRpcError` and `TransportClosedError` all derive from `CodexError` (`errors.py:6-24`).

### [PASS] The D10 quote matches the plan entry

D10 quotes "make both SDK paths behave the same" from the plan. The text matches `project-documents/user/architecture/900-slices.maintenance-and-refactoring.md:518`. The quote is accurate; the open issue is the residual divergence (see the session-path finding above).

### Run Digest

- Response length: 40456 chars
- Response is newline-free: no
- Tool calls made: 109
- Tool calls failed: 0
- Stop reason: end_turn
- Output budget: backend default
- System prompt: preset+append
- Settings sources: none
- Reasoning characters: 0
- Effort: xhigh
- Turns: 110
- Tokens — prompt / cached / cache write / completion / reasoning: 9941946 / 9635185 / 306659 / 210542 / not computed
- Duration: 915.0 s
- Cost: $1.13 (provider)
- `## Summary` located: yes
- `## Findings` located: yes
- Finding-shaped matches — whole response: 33
- Finding-shaped matches — inside fences: 0
- Finding-shaped matches — in findings section: 33
- Finding-shaped matches — surviving validation: 33
