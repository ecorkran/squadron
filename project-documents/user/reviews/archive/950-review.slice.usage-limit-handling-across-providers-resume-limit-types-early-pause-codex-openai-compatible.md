---
docType: review
layer: project
reviewType: slice
slice: usage-limit-handling-across-providers-resume-limit-types-early-pause-codex-openai-compatible
projectRules: [general.md]
project: squadron
verdict: FAIL
verdictSource: derived
sourceDocument: project-documents/user/slices/950-slice.usage-limit-handling-across-providers-resume-limit-types-early-pause-codex-openai-compatible.md
aiModel: haiku-xhigh-x2
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20261211
dateUpdated: 20261211
reviewedSha: 618e45f72ad78810788fc43a688b5ed5ebbe187a
reviewedBlob: d4f26d336b4632a8704fe4d25ff73a8ae9bb920b
reviewedBlobCurrent: false
parentBlob: 1407712dbd0da2b95cdf5bca6b6c5a16ab0ed890
parentBlobCurrent: false
injected:
  - key: input
    path: "project-documents/user/slices/950-slice.usage-limit-handling-across-providers-resume-limit-types-early-pause-codex-openai-compatible.md"
    chars: 31226
    sha256: bb95a2c901aa2f06d3f711227ac6b2ccd5cac06638951f8e23230b1e82e2f3bd
    whole: true
  - key: against
    path: "project-documents/user/architecture/900-arch.maintenance-and-refactoring.md"
    chars: 2090
    sha256: c5b8ecf451d99b9ec36789cc49909c7e9bfc246f12e1d7b97ba9a3d605d2609c
    whole: true
filesRead:
  - "project-documents/user/architecture/900-slices.maintenance-and-refactoring.md"
  - "src/squadron/providers/errors.py"
  - "src/squadron/providers/sdk/rate_limit.py"
  - "src/squadron/pipeline/failure_kind.py"
  - "src/squadron/pipeline/run_outcome.py"
  - "src/squadron/pipeline/sdk_session.py"
  - "src/squadron/providers/sdk/agent.py"
  - "src/squadron/pipeline/actions/review.py"
  - "src/squadron/metrology/audit.py"
  - "src/squadron/providers/openai/agent.py"
  - "src/squadron/providers/profiles.py"
  - "src/squadron/pipeline/run_wait.py"
  - "src/squadron/providers/codex/agent.py"
  - ".venv/lib/python3.13/site-packages/openai_codex/_run.py"
  - ".venv/lib/python3.13/site-packages/claude_agent_sdk/types.py"
  - ".venv/lib/python3.13/site-packages/openai_codex/generated/v2_all.py"
  - ".venv/lib/python3.13/site-packages/openai_codex/api.py"
  - "tests/pipeline/test_sdk_session.py"
  - "tests/providers/sdk/test_agent.py"
  - "tests/providers/sdk/test_api_error_reply.py"
  - "src/squadron/providers/sdk/provider.py"
  - ".venv/lib/python3.13/site-packages/openai_codex/retry.py"
  - "src/squadron/config/keys.py"
  - "src/squadron/pipeline/run_spend.py"
  - "src/squadron/pipeline/executor.py"
  - "src/squadron/cli/commands/run_directory.py"
  - "src/squadron/review/review_client.py"
  - "tests/providers/openai/test_agent.py"
  - "src/squadron/pipeline/sdk_turns.py"
  - "src/squadron/pipeline/actions/compact.py"
  - "src/squadron/pipeline/actions/review_fold.py"
  - "tests/providers/codex/fake_sdk.py"
  - ".venv/lib/python3.13/site-packages/openai_codex/_version.py"
  - ".venv/lib/python3.13/site-packages/openai_codex/errors.py"
  - ".venv/lib/python3.13/site-packages/openai_codex/async_client.py"
  - "src/squadron/cli/commands/review.py"
  - "src/squadron/cli/commands/runs.py"
  - "src/squadron/data/pipelines/implement.yaml"
  - "src/squadron/config/manager.py"
  - "src/squadron/cli/run_views.py"
  - "src/squadron/cli/commands/run.py"
  - "src/squadron/providers/sdk/api_error.py"
searches:
  - "grep 950|947|303|usage.limit|UsageLimit|usage_limit in project-documents/user/architecture/900-slices.maintenance-and-refactoring.md"
  - "grep UsageLimitReached|from_info|RateLimitRejected|is_usage_limit|usage_limit_stamp|usage_limit_resets_at|USAGE_LIMIT in /Users/manta/source/repos/manta/squadron"
  - "list_files src/**/providers/**/*.py in /Users/manta/source/repos/manta/squadron"
  - "grep UsageLimitReached|from_info|RateLimitRejected|is_usage_limit|usage_limit_stamp|usage_limit_resets_at|USAGE_LIMIT|CheckpointKind|FailureKind in /Users/manta/source/repos/manta/squadron/src"
  - "grep usage_limit|UsageLimit|ProviderRateLimitError|usage.limit|rate_limit in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/actions"
  - "grep RateLimitEvent|rate_limit_info|rate_limit_rejection|allowed_warning|utilization in /Users/manta/source/repos/manta/squadron/src"
  - "list_files src/squadron/pipeline/actions/*.py in /Users/manta/source/repos/manta/squadron"
  - "grep except|usage|stamp|ProviderError|ProviderRateLimitError|failure_kind|FAILURE_KIND in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/actions/review.py"
  - "grep ProviderRateLimitError|ProviderAPIError\\(|status_code|429 in /Users/manta/source/repos/manta/squadron/src"
  - "grep turn\\.run|\\.run\\(|\\.stream\\(|Codex turn failed|server busy|rejected the request|RuntimeError|codex_error_info|rate_limit|account|TurnError|asyncio\\.to_thread|mode= in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "list_files **/openai_codex/**/*.py in /Users/manta/source/repos/manta/squadron"
  - "grep openai-codex|claude-agent-sdk|claude_agent_sdk|openai_codex in /Users/manta/source/repos/manta/squadron/pyproject.toml"
  - "grep __version__|version in /Users/manta/source/repos/manta/squadron/.venv/lib/python3.13/site-packages/openai_codex/_version.py"
  - "grep rateLimits|RateLimitSnapshot|GetAccountRateLimitsResponse|codex_error_info|CodexErrorInfoValue|usageLimitExceeded|rateLimitExceeded|class TurnError|window_duration_mins|used_percent|resets_at in /Users/manta/source/repos/manta/squadron/.venv/lib/python3.13/site-packages/openai_codex"
  - "grep class TurnError|codex_error_info|RateLimitSnapshot|GetAccountRateLimitsResponse|account/rateLimits|usageLimitExceeded|rateLimitExceeded|used_percent|window_duration_mins in /Users/manta/source/repos/manta/squadron/.venv/lib/python3.13/site-packages/openai_codex"
  - "list_files *.dist-info/METADATA in /Users/manta/source/repos/manta/squadron/.venv/lib/python3.13/site-packages"
  - "grep TurnError|CodexErrorInfo|codex_error_info|RateLimitSnapshot|rateLimits in /Users/manta/source/repos/manta/squadron/.venv/lib/python3.13/site-packages"
  - "grep TurnError in /Users/manta/source/repos/manta/squadron/.venv/lib/python3.13/site-packages/openai_codex"
  - "grep TurnError|codex_error_info|RateLimitSnapshot in /Users/manta/source/repos/manta/squadron/.venv/lib/python3.13/site-packages/openai_codex/generated/v2_all.py"
  - "grep rateLimits|RateLimit|used_percent|resets_at in /Users/manta/source/repos/manta/squadron/.venv/lib/python3.13/site-packages/claude_agent_sdk/types.py"
  - "grep def (run|stream|request|account|thread_start|turn)\\b|rateLimits|account/rate|rate_limits|async def request|def _request in /Users/manta/source/repos/manta/squadron/.venv/lib/python3.13/site-packages/openai_codex/async_client.py"
  - "grep def (run|stream|request|account|turn|interrupt)\\b|rateLimits|account/rate|async def |class Async in /Users/manta/source/repos/manta/squadron/.venv/lib/python3.13/site-packages/openai_codex/api.py"
  - "grep ^class (RateLimitWindow|RateLimitReachedType|GetAccountRateLimitsResponse|CodexErrorInfo)\\b|^RateLimitReachedType|^CodexErrorInfo|used_percent|window_duration_mins|resets_at in /Users/manta/source/repos/manta/squadron/.venv/lib/python3.13/site-packages/openai_codex/generated/v2_all.py"
  - "grep usageLimitExceeded|rateLimitExceeded|rate_limits:|rateLimits\"|^class CodexErrorInfoValue|^CodexErrorInfoValue in /Users/manta/source/repos/manta/squadron/.venv/lib/python3.13/site-packages/openai_codex/generated/v2_all.py"
  - "grep UsageLimitReached|from_info|rate_limit_rejection|status_code=429|status_code == 429|profile_credentials\\(|sends_stream_usage|usage_limit_stamp|limit_window|BUILT_IN_PROFILES|ProviderRateLimitError|RateLimitRejected in /Users/manta/source/repos/manta/squadron/tests"
  - "grep checkpoint_document|run_outcome\\(|WAIT_EXIT_CODES|CheckpointKind|FailureKind\\)|list\\(FailureKind|list\\(CheckpointKind|len\\(FailureKind|len\\(CheckpointKind in /Users/manta/source/repos/manta/squadron/tests"
  - "grep working_directory|max_cost_usd|get_config\\( in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep 429|RateLimitError|ProviderAPIError|UsageLimitReached|from_info|rate_limit_rejection|RateLimitRejected in /Users/manta/source/repos/manta/squadron/tests"
  - "grep profile_credentials|sends_stream_usage|== \\{|credentials ==|assert .* == \\{ in /Users/manta/source/repos/manta/squadron/tests/providers/test_profile_credentials_sites.py"
  - "grep checkpoint|resets_at|== \\{|keys\\(\\) in /Users/manta/source/repos/manta/squadron/tests/pipeline/test_run_outcome.py"
  - "grep ProviderRateLimitError|RateLimitRejected|UsageLimitReached|mode=\\\"client\\\"|mode=\"client\"|rate_limit_backoff|max_rate_limit_retries= in /Users/manta/source/repos/manta/squadron/tests/providers/sdk"
  - "grep def |ServerBusy|RetryLimit|rateLimit|rate_limit|overload in /Users/manta/source/repos/manta/squadron/.venv/lib/python3.13/site-packages/openai_codex/retry.py"
  - "grep \"mode\"|mode=\\\"client\\\"|mode=\"client\"|\"client\" in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep ServerBusyError|RetryLimitExceeded|def is_retryable_error|usage|rate|overload|-32001|server_overloaded in /Users/manta/source/repos/manta/squadron/.venv/lib/python3.13/site-packages/openai_codex/errors.py"
  - "grep COST_CAP_KEY|PAUSE_HOOK|ON_PAUSE_COMMAND_KEY|MAX_CHARS_KEY|def _validate|KNOWN|_KEYS|ConfigKey|class .*Key|register in /Users/manta/source/repos/manta/squadron/src/squadron/config"
  - "grep COST_CAP_KEY|cost_cap|max_cost|_cost_cap|def _pre_step|def _run_step|def _execute_step|each|pause_hook|on_pause|PAUSE in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/executor.py"
  - "grep CONFIG_KEYS|def get_open_unit_interval_config|def get_positive_int_config|def set_config|unknown key|Unknown config in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep def _finished_records|def _flag_kind|def _item_outcome|def _pre_flag|PAUSED|class FlagKind|def from_item|def _add_record in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline"
  - "grep def |wait_for_run|timeout|json|WAIT_EXIT_CODES|orphaned_message|typer\\.Exit|stderr|err=True|resume in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/runs.py"
  - "grep def __init__|SQ_|environ|getenv|runs_dir|expanduser|\\.squadron in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/state.py"
  - "grep \"--project\"|project: bool|\"--project\"|--global|def set_cmd|def set\\( in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/config.py"
  - "grep usage limit|resets|paused at|pause line|PAUSED|paused in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/run.py"
  - "grep except (openai\\.|openai\\.[A-Za-z]+Error|httpx\\.|ProviderError|ProviderAPIError)|except Exception in /Users/manta/source/repos/manta/squadron/src/squadron/providers/openai/agent.py"
  - "grep \"-v\"|\"--verbose\"|verbosity in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/review.py"
  - "grep status_code|RateLimit in /Users/manta/source/repos/manta/squadron/tests/providers/openai"
  - "grep status_code in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "list_files {docs/COMMANDS.md,docs/PIPELINES.md,CHANGELOG.md} in /Users/manta/source/repos/manta/squadron"
  - "grep codex\\.account_timeout_s|codex\\.turn_timeout_s in /Users/manta/source/repos/manta/squadron/src/squadron/config/keys.py"
  - "grep ^class ThreadReadResponse|^class Thread\\(|^class Turn\\( in /Users/manta/source/repos/manta/squadron/.venv/lib/python3.13/site-packages/openai_codex/generated/v2_all.py"
  - "grep ^    turns: Annotated in /Users/manta/source/repos/manta/squadron/.venv/lib/python3.13/site-packages/openai_codex/generated/v2_all.py"
  - "grep pauses_run\\(|_PAUSING_KINDS|pauses_run in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep \\\"checkpoint\\\"\\]\\s*==|checkpoint.*== \\{|keys\\(\\) ==|== sorted|set\\(.*keys|resets_at\\\"\\]|\"reply\":|\"question\": in /Users/manta/source/repos/manta/squadron/tests"
  - "grep UsageLimitReached|usage_limit|USAGE_LIMIT|is_usage_limit in ."
  - "list_files **/providers/**/*.py in ."
  - "grep 950|usage-limit|usage limit in /Users/manta/source/repos/manta/squadron/project-documents/user/architecture/900-slices.maintenance-and-refactoring.md"
  - "grep UsageLimitReached|usage_limit|USAGE_LIMIT|is_usage_limit|RateLimitRejected|ProviderRateLimitError in /Users/manta/source/repos/manta/squadron/src"
  - "grep rate_limit_rejection|class DispatchTurns|def fold_result|usage_limit|rate_limit_info|RateLimitEvent in /Users/manta/source/repos/manta/squadron/src"
  - "grep cost_cap_stamp|usage_limit_stamp|context_ceiling_stamp|def .*review|ProviderError|except  in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/actions"
  - "grep RecipePartAborted|ProviderError|except  in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/actions/review_recipe.py"
  - "grep def |run\\(|stream|class |RuntimeError|rateLimit|rate_limit|turn in /Users/manta/source/repos/manta/squadron/tests/providers/codex/fake_sdk.py"
  - "grep usage_limit|RuntimeError|turn\\.run|\\.run\\b|ServerBusy|busy|rejected in /Users/manta/source/repos/manta/squadron/tests/providers/codex"
  - "list_files .venv/lib/python3.13/site-packages/{openai_codex,claude_agent_sdk}*/**/*.py in /Users/manta/source/repos/manta/squadron"
  - "grep claude-agent-sdk|openai-codex|codex in /Users/manta/source/repos/manta/squadron/pyproject.toml"
  - "grep codex_error_info|class TurnError|CodexErrorInfoValue|rateLimits/read|class RateLimitSnapshot|GetAccountRateLimitsResponse|window_duration_mins|used_percent|class RateLimitWindow|rateLimits/updated in /Users/manta/source/repos/manta/squadron/.venv/lib/python3.13/site-packages/openai_codex"
  - "grep __version__|version\\s*=|VERSION in /Users/manta/source/repos/manta/squadron/.venv/lib/python3.13/site-packages/openai_codex/_version.py"
  - "grep (?i)rate_?limit|TurnError|error_info|class TurnResult|def stream|def run\\b in /Users/manta/source/repos/manta/squadron/.venv/lib/python3.13/site-packages/openai_codex"
  - "grep codex_error_info|class TurnError|CodexErrorInfo|rateLimits|class RateLimitSnapshot|class GetAccountRateLimitsResponse|window_duration_mins|used_percent|resets_at|class RateLimitWindow in /Users/manta/source/repos/manta/squadron/.venv/lib/python3.13/site-packages/openai_codex/generated/v2_all.py"
  - "list_files .venv/lib/python3.13/site-packages/{openai_codex,claude_agent_sdk}-*.dist-info/METADATA in /Users/manta/source/repos/manta/squadron"
  - "grep def |rateLimits|rate_limit|async def request|def stream|def run\\b|_queue|notification in /Users/manta/source/repos/manta/squadron/.venv/lib/python3.13/site-packages/openai_codex/async_client.py"
  - "grep class AsyncTurnHandle|class AsyncCodex\\b|class AsyncCodex\\(|def stream|async def run|def run\\(|async def stream|_collect_async_turn_result|def thread_start|class AsyncThread in /Users/manta/source/repos/manta/squadron/.venv/lib/python3.13/site-packages/openai_codex/api.py"
  - "grep request|_client|_sync in /Users/manta/source/repos/manta/squadron/.venv/lib/python3.13/site-packages/openai_codex/api.py"
  - "grep status_code|429|APIStatusError|RateLimit|ProviderAPIError|except |def _|max_retries|retry in /Users/manta/source/repos/manta/squadron/src/squadron/providers/openai/agent.py"
  - "grep status_code|429|rate_limit|RateLimit in /Users/manta/source/repos/manta/squadron/src"
  - "grep status_code|ProviderRateLimitError|UsageLimitReached|usage_limit|RateLimitError|rate_limit_rejection|is_usage_limit in /Users/manta/source/repos/manta/squadron/tests"
  - "grep def _make_rejected_event_gen|resets_at|rate_limit_type|utilization in /Users/manta/source/repos/manta/squadron/tests/providers/sdk/test_agent.py"
  - "grep WAIT_EXIT_CODES|def wait_for_run|def checkpoint_document|working_directory|max_cost_usd|def get_config\\b|def get_typed_config|\"--resume\"|resume:|def runs_wait|def wait\\(|--timeout|--json in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep COST_CAP|cost_cap|max_cost|def _run_step|each|async def |for .* in .*items|def run\\(|def _execute|PAUSED|paused in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/executor.py"
  - "grep ^\\s*(loop|each|fan_out|steps|- name|name): in /Users/manta/source/repos/manta/squadron/src/squadron/data/pipelines"
  - "grep ^\\s*(loop|each|fan_out|fan-out): in /Users/manta/source/repos/manta/squadron/src/squadron/data/pipelines"
  - "grep loop|each|fan in /Users/manta/source/repos/manta/squadron/src/squadron/data/pipelines/P6.yaml"
  - "grep loop|each|fan in /Users/manta/source/repos/manta/squadron/src/squadron/data/pipelines/implement.yaml"
  - "grep openrouter|kimi|minimax|class ProviderProfile|providers\\.toml|def load_profiles|def _load|limit_classifier|api_key_env|base_url in /Users/manta/source/repos/manta/squadron/src/squadron/providers/profiles.py"
  - "grep \"--project\"|def unset|def set_|\"unset\"|\"set\" in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands"
  - "grep class RateLimitInfo|rate_limit_type|utilization|resets_at|five_hour|seven_day|overage|is_using_overage|surpassed|class RateLimitEvent in /Users/manta/source/repos/manta/squadron/.venv/lib/python3.13/site-packages/claude_agent_sdk/types.py"
  - "grep ^\\s*(loop|each|fan_out)\\b|^\\s*-?\\s*(loop|each|fan_out):|pipeline\\.usage|usage_pause|max_cost_usd in /Users/manta/source/repos/manta/squadron/src/squadron/providers/openai/agent.py"
  - "grep class ConfigKey|default|def get_config|def get_typed_config|KeyError|unknown key|not a known in /Users/manta/source/repos/manta/squadron/src/squadron/config/keys.py"
  - "grep ^ in /Users/manta/source/repos/manta/squadron/src/squadron/providers/openai/agent.py"
  - "grep to_thread|run_in_executor|ThreadPool|threading\\.Thread in /Users/manta/source/repos/manta/squadron/src"
  - "grep checkpoint_kind|CheckpointKind|resets_at|usage limit|usage_limit|paused at|pause_line|def _pause in /Users/manta/source/repos/manta/squadron/src/squadron/cli"
  - "grep paused|PAUSED|resume with|--resume in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/run.py"
  - "grep reason=|def _pause_reason|def _checkpoint_reason|reason =  in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/executor.py"
  - "grep owner|already running|is running|alive|RUNNING_STATUS in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/run.py"
  - "grep owner|already|refuse|lock|RUNNING_STATUS in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/executor.py"
  - "grep \"resets_at\"|\"reply\": |\"failure\": |\\\"checkpoint\\\": \\{|== \\{\\s*$|sorted\\(.*keys|set\\(.*keys in /Users/manta/source/repos/manta/squadron/tests"
  - "grep checkpoint\"\\] == |checkpoint == |assert doc == |assert outcome == |set\\(checkpoint|set\\(doc|set\\(outcome|== \\{\\\"kind\\\"|\\\"kind\\\": \\\"usage_limit\\\" in /Users/manta/source/repos/manta/squadron/tests"
  - "grep api_error_from_reply|api_error in /Users/manta/source/repos/manta/squadron/src"
  - "grep verbosity.*typer\\.Option|\"-v\", \"--verbose\"|\"-v\" in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/review.py"
turns: 192
promptTokens: 14650215
cachedTokens: 14137839
cacheWriteTokens: 512180
completionTokens: 311956
durationSeconds: 1393.5
costUsd: 1.677831
runId: run-20261212-p4-6ed8e585
squadronVersion: 0.25.9
findings:
  - id: F001
    severity: concern
    category: scope
    summary: "Early pause and auto-resume are new feature behavior in a maintenance initiative"
    location: "project-documents/user/slices/950-slice.usage-limit-handling-across-providers-resume-limit-types-early-pause-codex-openai-compatible.md:38"
    conflictsWith: "project-documents/user/architecture/900-arch.maintenance-and-refactoring.md"
  - id: F002
    severity: concern
    category: proportionality
    summary: "The design is heavier than its plan entry and the initiative's lighter-weight rule"
    location: "project-documents/user/slices/950-slice.usage-limit-handling-across-providers-resume-limit-types-early-pause-codex-openai-compatible.md"
  - id: F003
    severity: concern
    category: scope
    summary: "D7 narrows plan item (3) to session windows and drops plan item (2)'s opt-in clause, without a plan edit"
    location: "project-documents/user/slices/950-slice.usage-limit-handling-across-providers-resume-limit-types-early-pause-codex-openai-compatible.md:248"
    conflictsWith: "project-documents/user/architecture/900-slices.maintenance-and-refactoring.md"
  - id: F004
    severity: concern
    category: scope
    summary: "Plan requires live confirmation of each classifier; the design defers Kimi and MiniMax"
    location: "project-documents/user/slices/950-slice.usage-limit-handling-across-providers-resume-limit-types-early-pause-codex-openai-compatible.md:226"
    conflictsWith: "project-documents/user/architecture/900-slices.maintenance-and-refactoring.md"
  - id: F005
    severity: concern
    category: architecture
    summary: "The \"one rule\" in D3 misses the session path's error-result trigger, which an existing test pins"
    location: "src/squadron/pipeline/sdk_session.py:504-505"
  - id: F006
    severity: concern
    category: testing
    summary: "The 429 reclassification breaks an existing test the design says cannot break"
    location: "tests/providers/openai/test_agent.py:173-175"
  - id: F007
    severity: concern
    category: sequence
    summary: "The design does not say what a reactive pause leaves in the tree, and its Value section contradicts itself"
    location: "project-documents/user/slices/950-slice.usage-limit-handling-across-providers-resume-limit-types-early-pause-codex-openai-compatible.md:42"
  - id: F008
    severity: concern
    category: dependency
    summary: "`openai-codex` 0.160.0 is a prerequisite, but the project allows 0.159.3"
    location: "project-documents/user/slices/950-slice.usage-limit-handling-across-providers-resume-limit-types-early-pause-codex-openai-compatible.md:75"
  - id: F009
    severity: concern
    category: architecture
    summary: "Client mode does not raise `ProviderRateLimitError`, so the review path the design fixes is untested"
    location: "src/squadron/providers/sdk/agent.py:380-382"
  - id: F010
    severity: concern
    category: integration
    summary: "An OpenAI-compatible 429 now ends a metrology audit as RATE_LIMITED"
    location: "src/squadron/metrology/audit.py:699-713"
  - id: F011
    severity: concern
    category: sequence
    summary: "A session reading with no reset time never expires and can pause a run that cannot resume"
    location: "project-documents/user/slices/950-slice.usage-limit-handling-across-providers-resume-limit-types-early-pause-codex-openai-compatible.md:237"
  - id: F012
    severity: concern
    category: integration
    summary: "The new config key is not registered, so the walkthrough's `sq config set` fails and the executor's read raises"
    location: "project-documents/user/slices/950-slice.usage-limit-handling-across-providers-resume-limit-types-early-pause-codex-openai-compatible.md:244"
  - id: F013
    severity: concern
    category: error-handling
    summary: "A failed limits read on a `rateLimitExceeded` turn has no stated outcome"
    location: "project-documents/user/slices/950-slice.usage-limit-handling-across-providers-resume-limit-types-early-pause-codex-openai-compatible.md:189"
  - id: F014
    severity: concern
    category: proportionality
    summary: "The Codex design reads limits on every turn and copies the SDK's private collector; a failure-path read is lighter"
    location: "project-documents/user/slices/950-slice.usage-limit-handling-across-providers-resume-limit-types-early-pause-codex-openai-compatible.md:176"
  - id: F015
    severity: concern
    category: dependency
    summary: "Profile validation makes `providers/profiles.py` depend on the OpenAI limits package, and the enum's home and the route to the agent are unstated"
    location: "project-documents/user/slices/950-slice.usage-limit-handling-across-providers-resume-limit-types-early-pause-codex-openai-compatible.md:209"
  - id: F016
    severity: concern
    category: architecture
    summary: "The OpenRouter 403 rule assigns the window from the wait length, which D2 says must not decide"
    location: "project-documents/user/slices/950-slice.usage-limit-handling-across-providers-resume-limit-types-early-pause-codex-openai-compatible.md:156"
  - id: F017
    severity: concern
    category: testing
    summary: "The verification walkthrough cannot reach the auto-resume path, and step 3 cannot place its fixture"
    location: "project-documents/user/slices/950-slice.usage-limit-handling-across-providers-resume-limit-types-early-pause-codex-openai-compatible.md:366"
  - id: F018
    severity: concern
    category: integration
    summary: "Benchmark and replay consumers treat `usage_limit` as a harness absence, and the design does not mention them"
    location: "project-documents/user/slices/950-slice.usage-limit-handling-across-providers-resume-limit-types-early-pause-codex-openai-compatible.md:304"
  - id: F019
    severity: concern
    category: error-handling
    summary: "The child's stdout mechanism decides whether a timeout leaves the child running"
    location: "project-documents/user/slices/950-slice.usage-limit-handling-across-providers-resume-limit-types-early-pause-codex-openai-compatible.md:268"
  - id: F020
    severity: fail
    category: uncategorized
    summary: "A usage limit reported as an API-error reply never pauses on the one-shot path, and D3's rule cannot see it"
    location: "src/squadron/providers/sdk/api_error.py:24-41"
  - id: F021
    severity: concern
    category: uncategorized
    summary: "The compact (rotate) action has no usage-limit stamp, so a limit during a rotation fails the run"
    location: "src/squadron/pipeline/actions/compact.py:98-103"
  - id: F022
    severity: concern
    category: uncategorized
    summary: "The metrology audit stops a campaign only on `ProviderRateLimitError`, so a usage limit would no longer stop it"
    location: "src/squadron/metrology/audit.py:699-713"
  - id: F023
    severity: concern
    category: uncategorized
    summary: "The Codex tests cannot run unchanged on a `stream()` collector, because the fake exposes only `run()`"
    location: "tests/providers/codex/fake_sdk.py:105-108"
  - id: F024
    severity: concern
    category: uncategorized
    summary: "The account-limit read depends on private SDK surfaces, and the design hedges on a fact it could have checked"
    location: "project-documents/user/slices/950-slice.usage-limit-handling-across-providers-resume-limit-types-early-pause-codex-openai-compatible.md:191"
  - id: F025
    severity: concern
    category: uncategorized
    summary: "The early-pause gate skips loop bodies, where the dispatches run"
    location: "src/squadron/data/pipelines/implement.yaml:26-36"
  - id: F026
    severity: concern
    category: uncategorized
    summary: "Switching to another provider is dropped from the plan's scope without a plan change"
    location: "project-documents/user/slices/950-slice.usage-limit-handling-across-providers-resume-limit-types-early-pause-codex-openai-compatible.md:62"
  - id: F027
    severity: concern
    category: uncategorized
    summary: "Kimi daily-token exhaustion is mapped to a throttle, so a daily wait fails the run"
    location: "project-documents/user/slices/950-slice.usage-limit-handling-across-providers-resume-limit-types-early-pause-codex-openai-compatible.md:220"
  - id: F028
    severity: note
    category: docs
    summary: "Overview says Codex maps failed turns to \"server busy\""
    location: "project-documents/user/slices/950-slice.usage-limit-handling-across-providers-resume-limit-types-early-pause-codex-openai-compatible.md:34"
  - id: F029
    severity: note
    category: integration
    summary: "Overage reports `resets_at`, but the SDK gives overage its own reset time"
    location: "project-documents/user/slices/950-slice.usage-limit-handling-across-providers-resume-limit-types-early-pause-codex-openai-compatible.md:169"
  - id: F030
    severity: note
    category: architecture
    summary: "`pipeline.on_pause_command` already exists and can auto-resume any pause kind; the rejected-alternative text omits this"
    location: "project-documents/user/slices/950-slice.usage-limit-handling-across-providers-resume-limit-types-early-pause-codex-openai-compatible.md:274"
  - id: F031
    severity: note
    category: architecture
    summary: "Codex reports the reached limit and credit depletion; the design infers the window from 100 percent"
    location: "project-documents/user/slices/950-slice.usage-limit-handling-across-providers-resume-limit-types-early-pause-codex-openai-compatible.md:189"
  - id: F032
    severity: note
    category: architecture
    summary: "The SDK says clients must not infer recovery from reset times"
    location: "project-documents/user/slices/950-slice.usage-limit-handling-across-providers-resume-limit-types-early-pause-codex-openai-compatible.md:268"
  - id: F033
    severity: note
    category: proportionality
    summary: "Unused abstraction and a provides-list entry for consumers that do not exist"
    location: "project-documents/user/slices/950-slice.usage-limit-handling-across-providers-resume-limit-types-early-pause-codex-openai-compatible.md:233"
  - id: F034
    severity: note
    category: architecture
    summary: "The ledger's writes for informational SDK events are not placed"
    location: "project-documents/user/slices/950-slice.usage-limit-handling-across-providers-resume-limit-types-early-pause-codex-openai-compatible.md:237"
  - id: F035
    severity: note
    category: error-handling
    summary: "A client- or query-mode usage limit leaves the agent in `processing`"
    location: "project-documents/user/slices/950-slice.usage-limit-handling-across-providers-resume-limit-types-early-pause-codex-openai-compatible.md:165"
  - id: F036
    severity: note
    category: integration
    summary: "The review stamp's location is not named"
    location: "project-documents/user/slices/950-slice.usage-limit-handling-across-providers-resume-limit-types-early-pause-codex-openai-compatible.md:169"
  - id: F037
    severity: note
    category: architecture
    summary: "The sleep target mixes monotonic and wall-clock time"
    location: "project-documents/user/slices/950-slice.usage-limit-handling-across-providers-resume-limit-types-early-pause-codex-openai-compatible.md:268"
  - id: F038
    severity: note
    category: error-handling
    summary: "The decision checks that a working directory is recorded, but not that it exists"
    location: "project-documents/user/slices/950-slice.usage-limit-handling-across-providers-resume-limit-types-early-pause-codex-openai-compatible.md:262"
  - id: F039
    severity: note
    category: docs
    summary: "Frontmatter lists no interfaces, but the body provides three"
    location: "project-documents/user/slices/950-slice.usage-limit-handling-across-providers-resume-limit-types-early-pause-codex-openai-compatible.md:7"
  - id: F040
    severity: note
    category: sequence
    summary: "A manual resume before the reset proceeds past the threshold"
    location: "project-documents/user/slices/950-slice.usage-limit-handling-across-providers-resume-limit-types-early-pause-codex-openai-compatible.md:128"
  - id: F041
    severity: note
    category: testing
    summary: "SDK rate-limit events are sent on status change, so the share is checked only at transitions"
    location: "project-documents/user/slices/950-slice.usage-limit-handling-across-providers-resume-limit-types-early-pause-codex-openai-compatible.md:65"
  - id: F042
    severity: note
    category: docs
    summary: "\"Behaves exactly as before\" conflicts with `auto_resumes` appearing in JSON, and the reactive `limit_early` value is unstated"
    location: "project-documents/user/slices/950-slice.usage-limit-handling-across-providers-resume-limit-types-early-pause-codex-openai-compatible.md:330"
  - id: F043
    severity: note
    category: uncategorized
    summary: "The early-pause call does not fit the stamp helper's signature, and the migration list omits the tests it names"
    location: "project-documents/user/slices/950-slice.usage-limit-handling-across-providers-resume-limit-types-early-pause-codex-openai-compatible.md:279-284"
  - id: F044
    severity: note
    category: uncategorized
    summary: "The pause line that D9 changes lives in `run.py`, which the component table omits"
    location: "project-documents/user/slices/950-slice.usage-limit-handling-across-providers-resume-limit-types-early-pause-codex-openai-compatible.md:288"
  - id: F045
    severity: note
    category: uncategorized
    summary: "The new config key must be registered, or reading it raises"
    location: "project-documents/user/slices/950-slice.usage-limit-handling-across-providers-resume-limit-types-early-pause-codex-openai-compatible.md:244"
  - id: F046
    severity: note
    category: uncategorized
    summary: "The walkthrough says no commands pre-date the slice, but several do"
    location: "project-documents/user/slices/950-slice.usage-limit-handling-across-providers-resume-limit-types-early-pause-codex-openai-compatible.md:347"
  - id: F047
    severity: note
    category: uncategorized
    summary: "Walkthrough step 4 can block for a full five-hour window, and an early pause waits for that same reset"
    location: "project-documents/user/slices/950-slice.usage-limit-handling-across-providers-resume-limit-types-early-pause-codex-openai-compatible.md:372-376"
  - id: F048
    severity: note
    category: uncategorized
    summary: "After a usage limit in query mode, the agent's state stays `processing`"
    location: "src/squadron/providers/sdk/agent.py:292"
  - id: F049
    severity: note
    category: uncategorized
    summary: "The snapshot carries `rate_limit_reached_type`, which D4 does not use"
    location: "project-documents/user/slices/950-slice.usage-limit-handling-across-providers-resume-limit-types-early-pause-codex-openai-compatible.md:181"
  - id: F050
    severity: note
    category: uncategorized
    summary: "The ledger is a process-wide singleton, which is a hidden dependency"
    location: "project-documents/user/slices/950-slice.usage-limit-handling-across-providers-resume-limit-types-early-pause-codex-openai-compatible.md:233"
  - id: F051
    severity: note
    category: uncategorized
    summary: "`codex/agent.py` is about 290 lines, and the design does not say where D4's mapping goes"
    location: "src/squadron/providers/codex/agent.py:293"
---

# Review: slice — slice 950

**Verdict:** FAIL
**Model:** haiku-xhigh-x2

## Recipe

Recipe `haiku-xhigh-x2`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh, 1 of 2 | review | haiku-xhigh | claude-haiku-5-5 | ok | 34 findings | $0.8973 |
| review haiku-xhigh, 2 of 2 | review | haiku-xhigh | claude-haiku-5-5 | ok | 25 findings | $0.7756 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 35 → 27 findings | $0.0049 |

## Findings

### [CONCERN] Early pause and auto-resume are new feature behavior in a maintenance initiative

The architecture's "does not belong here" list excludes "New feature areas (use the appropriate feature initiative)" (900-arch lines 31-33). It admits "Operational" error handling that spans subsystems and only small conveniences over existing commands. D1–D5 and D9 (error normalization) fit that. D6–D8 do not: a config-gated pre-step pause, a process that sleeps and relaunches runs, and a new `--resume-on-limit` flag (lines 56–57). The architecture also asks for a "lighter-weight" process (900-arch line 41). Where this slice lives is a call for the Project Manager.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "Auto-resume and early pause are feature-sized, and the architecture routes feature areas to other initiatives" (project-documents/user/slices/950-slice.usage-limit-handling-across-providers-resume-limit-types-early-pause-codex-openai-compatible.md:49-58)

Description:
- The architecture's Scope (lines 31–33) says new feature areas "use the appropriate feature initiative", and that small conveniences over existing commands belong here. The design adds a child-process resume loop inside `sq runs wait`, a new pre-step gate in the executor, a new config key, and a provider-classifier registry. That is more than a convenience.
- The plan places the slice in maintenance, so the placement is the PM's call. The design should say why this is cross-subsystem error handling, which the architecture does place here, and not a feature. Fix: add that rationale to the Overview, or raise the placement with the PM.

### [CONCERN] The design is heavier than its plan entry and the initiative's lighter-weight rule

The plan entry is Effort 3/5 (900-slices line 518). The design has nine decisions, about eleven new modules, a child-process supervisor, and 447 lines. Cut or defer, in order:
- Kimi and MiniMax classifiers and the MiniMax HTTP-200 paragraph (lines 220–222, 226). Neither has an account on this machine, and no fixture exists. Move them to a follow-up and edit the plan entry.
- The `observed_at` field and the ledger's `limit_type` (line 233). No rule reads them.
- The hedge on the Codex generic request method (line 191). The installed SDK already exposes `request` (`openai_codex/async_client.py:132`); pick it and drop the hedge.
- The Codex per-turn read and stream collector (see the Codex finding below).
- The OpenRouter 403 length rule (see its own finding).

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "The design is heavy for a maintenance slice, and several parts can be cut or split" (project-documents/user/slices/950-slice.usage-limit-handling-across-providers-resume-limit-types-early-pause-codex-openai-compatible.md#technical-decisions)

Description:
- The architecture asks for "lighter-weight" process on maintenance work (`900-arch…md:41`). The design runs 447 lines, nine decisions, about a dozen new modules, a profile field, a config key, a child-process supervisor, and eight development steps.
- Cuts that keep plan scope:
  - Drop "Provides to Other Slices: UsageLedger readings for… a status display, a doctor check" (line 310). Nothing in the slice uses it.
  - The "Included" list (lines 49–58) and the Component Structure table (lines 88–98) repeat D1–D9. Keep one.
  - Trim the Overview and Value, which restate the plan's motivation, and keep one sentence per "Rejected" paragraph.
- Cut that removes plan scope, for the PM to decide: the Kimi and MiniMax classifiers, with the registry and the `providers.toml` field. Only a user with those accounts can exercise them (line 226). Shipping OpenRouter alone covers what this machine can test. If taken, amend plan entry (5).

### [CONCERN] D7 narrows plan item (3) to session windows and drops plan item (2)'s opt-in clause, without a plan edit

Plan item (3) says to pause before a step "when a window is above a configured threshold" (900-slices line 518). D7 pauses only for session windows (line 248). D4 says the plan entry "is edited to match" (line 185); D7 has no such edit. Line 62 also removes switching entirely. Plan item (2) says switching "is explicit opt-in," and that clause is dropped rather than met or deferred. Edit the plan entry as D4 did, or keep the plan's wording.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "Early pause is narrowed to session windows, which contradicts the plan" (project-documents/user/slices/950-slice.usage-limit-handling-across-providers-resume-limit-types-early-pause-codex-openai-compatible.md:248)

Description:
- Plan capability (3) (line 518) says to "pause before starting a step when a window is above a configured threshold". Line 248 says weekly and overage readings "never pause early".
- The reason given (a tenth of a week's allowance) is sound, but it changes the plan's scope and no plan edit is made. Fix: amend the plan entry, or apply the same key to weekly and overage readings.

### [CONCERN] Plan requires live confirmation of each classifier; the design defers Kimi and MiniMax

Plan item (5) says to "confirm each against a live response before relying on it" (900-slices line 518). Line 226 confirms Kimi and MiniMax only "when a user with those accounts hits a limit," and the risk section accepts that (line 416). Either defer both to a follow-up with the plan entry edited, or ship them and record in `docs/PIPELINES.md` that their rules are doc-only.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "Live confirmation is deferred for the classifiers, which the plan requires for each" (project-documents/user/slices/950-slice.usage-limit-handling-across-providers-resume-limit-types-early-pause-codex-openai-compatible.md:226)

Description:
- Plan (line 518) says "confirm each against a live response before relying on it." D5 confirms only OpenRouter's 429 (line 226). OpenRouter's 402 and 403 rules, and the Kimi and MiniMax rules, are documentation-only. Kimi and MiniMax are deferred to the first user who hits a limit.
- The Risk section (line 416) accepts the risk, but the deferral contradicts the plan. Fix: record the deferral in the plan entry, or leave the unconfirmed rules out of this slice.

### [CONCERN] The "one rule" in D3 misses the session path's error-result trigger, which an existing test pins

D3 (line 165) says a rejected event raises `UsageLimitReached` only when `is_usage_limit` holds, and otherwise `RateLimitRejected`. `_read_turn` also raises `UsageLimitReached.from_info(turns.rate_limit_rejection)` for any error result that follows a stored throttle (the throttle is stored at line 497, and it need not be a usage limit). `tests/pipeline/test_sdk_session.py:1551-1571` pins exactly that. The design neither keeps nor removes this trigger. A throttle's reset can be under five minutes out, so a reading like that gets reported as a usage limit. Add the trigger to D3 with its window and reset rule.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "D3's single rule leaves the error-after-rejection branch outside `is_usage_limit`, and an existing test pins that branch" (src/squadron/pipeline/sdk_session.py:504-505)

Description:
- D3 (lines 165 and 163) says the session path raises `UsageLimitReached` when `is_usage_limit` holds and `RateLimitRejected` otherwise.
- Lines 504–505 raise `UsageLimitReached` for any error result after any stored rejection, with no horizon check. `turns.rate_limit_rejection` (`sdk_turns.py:213-215`) is set on every rejection and is never cleared within a dispatch. A short throttle followed by an unrelated error result therefore pauses the run as a usage limit.
- `tests/pipeline/test_sdk_session.py:1551-1571` pins this with `resets_at=None`. D3's `is_usage_limit` requires a reset time, so under D3's rule that case becomes a throttle retry. The claim at line 295 ("existing #248 tests must pass with only import and constructor changes") is false unless the branch is kept as is.
- Fix: state that the error-after-rejection branch stays, or route it through the rule. Clear the stored rejection per attempt. Add a test for a short throttle followed by an unrelated error result.

### [CONCERN] The 429 reclassification breaks an existing test the design says cannot break

D5 (line 211) says "No code reads that status code today." `test_error_rate_limit` asserts `pytest.raises(ProviderAPIError)` and `status_code == 429`. `ProviderRateLimitError` subclasses `ProviderError`, not `ProviderAPIError` (`src/squadron/providers/errors.py:90`), so this test fails once the design lands. The migration list (lines 292–295) does not include it. Add it with the new expectation.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "An existing OpenAI-compatible test pins the 429 shape that the design says nothing reads" (tests/providers/openai/test_agent.py:173-175)

Description:
- D5 (line 211) says "No code reads that status code today" and that a 429 becomes `ProviderRateLimitError`. No source file reads `ProviderAPIError.status_code`, but this test does: `pytest.raises(ProviderAPIError)` and `exc_info.value.status_code == 429`.
- Under D5 the test fails, because `ProviderRateLimitError` is not a `ProviderAPIError`. The migration plan (lines 292–295) lists only the SDK import moves.
- Fix: list this test in the migration plan as changed by D5.

### [CONCERN] The design does not say what a reactive pause leaves in the tree, and its Value section contradicts itself

Line 42 says "Nothing is lost," line 44 says the step "reruns on resume," and line 45 says early pause keeps "no half-finished implement dispatch … in the tree." A reactive pause mid-implement (the run 424 case, line 36) leaves the same half-finished tree: uncommitted edits from an interrupted dispatch, then a fresh session that restarts the step (line 246). D8 makes that rerun unattended. State what a rerun does with uncommitted edits (for example, rely on task checkboxes and per-task commits, or refuse a dirty tree), and drop "Nothing is lost" if it is not true.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "A reactive pause mid-dispatch can leave a partial tree, and the design says only that the step reruns" (project-documents/user/slices/950-slice.usage-limit-handling-across-providers-resume-limit-types-early-pause-codex-openai-compatible.md:44)

Description:
- Line 44 says a review or Codex dispatch that hits a limit "pauses the run… The step reruns on resume." Line 45 argues that early pause avoids half-finished dispatches, but a reactive pause does not. A dispatch stopped by a limit may already have written files, and the rerun starts on that dirty tree.
- The design does not say what the rerun sees. The 951 slice decides the equivalent question for rotation (plan line 516). Fix: state whether the rerun starts clean, keeps the tree, or relies on the step's own feedback, and add a test.

### [CONCERN] `openai-codex` 0.160.0 is a prerequisite, but the project allows 0.159.3

Line 75 needs 0.160.0 for `TurnError.codex_error_info`, `CodexErrorInfoValue`, `account/rateLimits/read` and `RateLimitSnapshot`. `pyproject.toml:41` allows `openai-codex>=0.159.3,<1`, so a resolve can pick a version without those fields. The Codex agent then fails with an unhelpful error. Either confirm 0.159.3 has them or raise the floor in `pyproject.toml`, and name that step in the order at line 436.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "The design needs a newer `openai-codex` than the pinned floor allows" (pyproject.toml:41)

Description:
- Prerequisites (line 75) require 0.160.0 for `TurnError.codex_error_info` and the `account/rateLimits/read` request. `pyproject.toml:41` pins `openai-codex>=0.159.3,<1`, so a fresh install can resolve 0.159.x, and the design says nothing about raising the floor. `claude-agent-sdk>=0.2.179` (line 27) matches the design.
- Fix: raise the floor to 0.160.0 as part of the slice, or explain why 0.159.3 is enough.

### [CONCERN] Client mode does not raise `ProviderRateLimitError`, so the review path the design fixes is untested

D3 (line 163) and the Overview (line 33) say query and client modes both raise `ProviderRateLimitError` after the retry budget. Client mode does not. `_handle_client_mode` re-raises the throttle (`agent.py:372`), and the outer handler turns any `ClaudeSDKError`, including `RateLimitRejected`, into a plain `ProviderError` (`agent.py:380-382`). Reviews run client mode (`src/squadron/review/review_client.py:355`), and so does metrology audit (`src/squadron/metrology/audit.py:653`). That makes the `except ProviderRateLimitError` branch at `audit.py:699` reachable only from an API error reply (`providers/sdk/api_error.py:25`), never from an exhausted throttle. Every test the design lists (lines 384–385) uses query mode, while the success criterion at line 323 is about reviews. Add a client-mode test for the review pause, and correct lines 33 and 163.

Reviewer: haiku-xhigh, run 1

### [CONCERN] An OpenAI-compatible 429 now ends a metrology audit as RATE_LIMITED

Audit maps `ProviderRateLimitError` to `AuditRunFailure.RATE_LIMITED`, and its comment says that lets a campaign stop (lines 700–702). D5 turns every OpenRouter, Kimi and default 429 into that class, so an audit on those profiles stops on one 429 where it used to record a failed project. The Integration Points section (lines 304–316) does not mention metrology. State whether that is intended, and add a test.

Reviewer: haiku-xhigh, run 1

### [CONCERN] A session reading with no reset time never expires and can pause a run that cannot resume

`RateLimitInfo.resets_at` and `RateLimitWindow.resets_at` are optional (`claude_agent_sdk/types.py:1781`; `openai_codex/generated/v2_all.py:3646`). D6 drops a reading only once its `resets_at` has passed (line 237). D7 pauses on any session reading at or above the share, with no reset requirement (line 246). D8 declines any pause with no reset time (line 261). So a run can be early-paused by a reading that has no reset, and only a person can resume it. A stale high reading with no reset also stays in the ledger after its window has reset, and can pause a run that has room. Fix: count a session reading for early pause only if it has a reset time. Add the case to Test Cases after line 389.

Reviewer: haiku-xhigh, run 1

### [CONCERN] The new config key is not registered, so the walkthrough's `sq config set` fails and the executor's read raises

Every key must be in `CONFIG_KEYS` (`src/squadron/config/keys.py:68`). `get_config` raises `KeyError` for an unregistered key (`src/squadron/config/manager.py:113-114`), and `set_config` does the same (`manager.py:187-188`). The design never says to register `pipeline.usage_pause_share`, so walkthrough step 2 (line 357) fails and every run's pre-step check raises. Add a `ConfigKey` (float, default `None`, as `COST_CAP_KEY` is at `keys.py:222-234`). For the (0,1) check, reuse `get_open_unit_interval_config` (`manager.py:167`), which `pipeline.context_warn_share` already uses (`keys.py:254-262`).

Reviewer: haiku-xhigh, run 1

### [CONCERN] A failed limits read on a `rateLimitExceeded` turn has no stated outcome

The table makes `rateLimitExceeded` with no used-up window a throttle (`ProviderRateLimitError`, no pause; lines 181–182). Line 189 says that when the read fails, the error is raised as `UsageLimitReached(unknown, no reset)`, which pauses. For `rateLimitExceeded` with a failed read, both rules apply and give opposite results. The test at line 395 covers only `usageLimitExceeded`. Pick one outcome and add the case. `RateLimitSnapshot.rate_limit_reached_type` (`openai_codex/generated/v2_all.py:8905`) would remove the inference.

Reviewer: haiku-xhigh, run 1

### [CONCERN] The Codex design reads limits on every turn and copies the SDK's private collector; a failure-path read is lighter

The limits read runs after every turn (line 187). Its consumers are the early pause, which is off unless the key is set, and a failed turn. Each read can take up to `codex.account_timeout_s`, default 30 s (`src/squadron/config/keys.py:782-789`), a key documented for "short Codex runtime calls," not per-turn reads. D4 also replaces `run()` with a copy of the SDK's private `_collect_async_turn_result` and `_final_assistant_response_from_items` (`openai_codex/_run.py`). A lighter option keeps `turn.run()`. On its `RuntimeError`, call `thread.read(include_turns=True)` (`openai_codex/api.py:775`; `Thread.turns` at `v2_all.py:12063`; `Turn.error` at `v2_all.py:11476`) and read the failed turn's `codex_error_info`. Read limits only on a failed turn or when the early-pause key is set. First confirm that `thread/read` serves ephemeral threads, since `codex/agent.py:241` creates them ephemeral by default.

Reviewer: haiku-xhigh, run 1

### [CONCERN] Profile validation makes `providers/profiles.py` depend on the OpenAI limits package, and the enum's home and the route to the agent are unstated

D5 requires profile loading to fail for an unregistered `limit_classifier`, with the valid names listed (line 209). The registry sits in `providers/openai/limits/` (line 95). `providers/profiles.py` is shared by every provider and imports only `providers.base` (`profiles.py:9`). Validating at load therefore makes a shared module import the OpenAI package, reversing the dependency. The `LimitClassifierName` enum is not in the component table (lines 88–98). The route into the agent is also unstated: `profile_credentials` (`profiles.py:146-161`) is the single path for profile fields into agents, and it is checked at every agent-building site. Put the enum in `profiles.py` or a neutral module, and add `limit_classifier` to `profile_credentials`.

Reviewer: haiku-xhigh, run 1

### [CONCERN] The OpenRouter 403 rule assigns the window from the wait length, which D2 says must not decide

Line 158 says "The type decides, not the length of the wait." Line 156 then sets the OpenRouter 403 window from the wait length: one day or less is `session`. A 403 budget refusal that resets in three hours is therefore `session` and auto-resumes (test line 398). That contradicts D2's own principle and resumes a budget refusal unattended. Classify 403 as `unknown` (pause and report) unless the body names a window, and say so in the table at line 218.

Reviewer: haiku-xhigh, run 1

### [CONCERN] The verification walkthrough cannot reach the auto-resume path, and step 3 cannot place its fixture

Step 3 says to copy a fixture "into a scratch runs directory." No CLI option points `sq runs wait` elsewhere: `StateManager` uses `runs_dir_under(Path.home())` (`src/squadron/pipeline/state.py:379-392`), so the step needs an unstated `HOME` override or writes into the operator's real runs directory. Step 4 needs step 2's run still paused, or "the next real five-hour pause" (line 372). Step 2 says the SDK may send no reading (line 360), so step 4 may be unreachable in a session. Give a fixture with `resets_at` two minutes out and the exact invocation, and say that unit tests are the proof for the early pause.

Reviewer: haiku-xhigh, run 1

### [CONCERN] Benchmark and replay consumers treat `usage_limit` as a harness absence, and the design does not mention them

`CheckpointKind.USAGE_LIMIT` maps to `ProducerOutcome.USAGE_LIMIT` (`src/squadron/benchmark/replay_outcome.py:190-194`), which maps to `AbsenceClass.HARNESS` (`replay_outcome.py:62`). `FailureKind.USAGE_LIMIT` maps to `FailureClass.USAGE_LIMIT` (`src/squadron/replay/outcome.py:61`). D7 pauses before any limit is hit, so a benchmark producer stopped by the share is reported as a harness absence. Add these consumers to Integration Points, and say whether an early pause counts as absence or is distinct (the `limit_early` flag from D9 could decide it).

Reviewer: haiku-xhigh, run 1

### [CONCERN] The child's stdout mechanism decides whether a timeout leaves the child running

Line 268 says the child's stdout is "sent to stderr," and line 270 says that on timeout "a started child keeps running." If the wait pipes the child's stdout through a pipe it reads, the child's next write after the wait exits gets EPIPE or SIGPIPE. The run is then left `running` with a dead owner, which `sq runs wait` reports as orphaned (exit 8). Specify inheriting the wait's stderr file descriptor, not a pipe, and add a test where the wait times out during the child's run.

Reviewer: haiku-xhigh, run 1

### [FAIL] A usage limit reported as an API-error reply never pauses on the one-shot path, and D3's rule cannot see it

Description:
- D3 (lines 160–171) and the Overview (line 33) describe the one-shot path as backing off through the full retry budget and then raising `ProviderRateLimitError`. That is true only for a rejected `RateLimitEvent`.
- The CLI also reports a limit as an assistant message with `error="rate_limit"` and the notice as text (`api_error.py:3-6`). `api_error_from_reply` maps it to `ProviderRateLimitError` (`api_error.py:25, 40`), and `SDKAgent._skip_unparseable` raises it at once (`sdk/agent.py:204-209`). It is not a `ClaudeSDKError`, so no retry loop sees it. There is no backoff and no `UsageLimitReached`. The review action then fails the run, since it stamps nothing (`review.py:239-248`).
- `tests/providers/sdk/test_api_error_reply.py:80-90` pins this sequence (reply plus error result, no `RateLimitEvent`) and expects `ProviderRateLimitError`.
- The session path has the same gap. `SDKExecutionSession._read_turn` (`sdk_session.py:463-520`) never reads `AssistantMessage.error`. The notice goes into the reply text, and the `is_error` result raises `ProviderAPIError` (`sdk_session.py:511-513`) unless a rejected `RateLimitEvent` arrived first.
- So the success criterion at line 323 is not met for this documented signal.
- Fix: decide how an `error="rate_limit"` reply is classified on both paths. Without a reset time it can be `UsageLimitReached(unknown, no reset)`, which pauses and never auto-resumes under D2. Say so in D3 and add the test.

Reviewer: haiku-xhigh, run 2

### [CONCERN] The compact (rotate) action has no usage-limit stamp, so a limit during a rotation fails the run

Description:
- The Overview says a limit pauses the run "from every path" (line 38), and the data flow says each action "catches ProviderError → usage_limit_stamp" (line 106).
- `compact.py:98-103` makes a provider call (`session.compact`, a summary turn). Its failure path stamps only `cost_cap_stamp`. A usage limit there returns a failed step. D3 names only the review action.
- Placement note: the review stamp belongs in `_exception_result` (`review.py:253-284`), not at the single `ProviderError` handler. That covers the `_PartProviderFailure` branch (`review.py:239-242`, raised at line 644) and the `RecipePartAborted` branch (`review.py:243-248`), since both call it. The design should say so.
- Fix: add compact to D3 and the migration plan, and name where the review stamp goes.

Reviewer: haiku-xhigh, run 2

### [CONCERN] The metrology audit stops a campaign only on `ProviderRateLimitError`, so a usage limit would no longer stop it

Description:
- The `RATE_LIMITED` branch exists so "a campaign can stop instead of burning its remaining projects" (comment at 700–702). It catches `ProviderRateLimitError` only.
- D3 (line 165) makes the one-shot path raise `UsageLimitReached` for a long reset. That falls through to the broad handler at line 714, and the campaign continues on a failure that will repeat.
- The reply path (Finding 1) still raises `ProviderRateLimitError`, so the audit would stop for one usage-limit signal and not the other.
- The design lists no change for metrology. Fix: catch `UsageLimitReached` in the same branch, and add it to the migration plan.

Reviewer: haiku-xhigh, run 2

### [CONCERN] The Codex tests cannot run unchanged on a `stream()` collector, because the fake exposes only `run()`

Description:
- Mitigation (line 423) says "the existing Codex agent tests run unchanged against the new collector". The fake builds `turn.run` and `thread.run` only (lines 105–108). It has no `stream()` and no request method.
- About fifteen tests in `tests/providers/codex/test_agent.py` configure `fake_sdk.turn.run` (for example lines 97, 260, 292, 334, 349, 377). Switching the agent to `turn.stream()` fails them.
- Development step 5 (line 436) requires each step to leave the suite green, which cannot hold without rewriting the fake and those tests. Fix: name the fake's new surface and the rewrites in the plan.

Reviewer: haiku-xhigh, run 2

### [CONCERN] The account-limit read depends on private SDK surfaces, and the design hedges on a fact it could have checked

Description:
- Line 191 says "if the installed SDK offers no public way to send that request, the agent uses the client's generic `request` method". The installed `openai-codex` 0.160.0 offers none. `AsyncCodex` has no rate-limit method and no request method. It keeps the client as `self._client` (`.venv/lib/python3.13/site-packages/openai_codex/api.py:317`), and `request` lives on `AsyncCodexClient` (`async_client.py:132-145`). The fallback therefore reaches a private attribute.
- D4 (line 176) also reimplements the SDK's private collector (`_collect_async_turn_result`, `_final_assistant_response_from_items`, `_raise_for_failed_turn`, in `_run.py:45-135`). The design does not flag this as a dependency to watch on SDK upgrades.
- Fix: state that the read uses `_client`, pin the version it relies on, and test the collector against the SDK's own `run()` output on a recorded stream.

Reviewer: haiku-xhigh, run 2

### [CONCERN] The early-pause gate skips loop bodies, where the dispatches run

Description:
- D7 (line 246) and the Value (line 45) gate before each top-level step and each `each` item. In the shipped pipelines the code-writing dispatch sits inside a loop. `implement.yaml:35` runs `dispatch: revise` up to `max-revisions` (2) times inside `revise-code`. P6.yaml has the same shape (loop at line 32).
- The gate runs once before the whole loop, not before each round. A run that crosses the threshold mid-loop keeps dispatching, which is the half-finished implement dispatch the Value promises to prevent. Fan-out branches (`executor.py:2651`) are not gated either.
- Placement: the check must run before the lazy session connect (`executor.py:697-722`). Otherwise it connects a session for a step that never starts.
- Fix: gate loop rounds and fan-out branches too, or state the exclusion and correct the Value bullet.

Reviewer: haiku-xhigh, run 2

### [CONCERN] Switching to another provider is dropped from the plan's scope without a plan change

Description:
- Plan capability (2) (line 518) says "switching to another provider or model is explicit opt-in, never a silent fallback". Line 62 excludes it: "This slice adds no switching mechanism."
- The exclusion is reasonable, but the plan still lists it as in scope and no edit is made. Fix: edit plan entry (2) to match, or record the opt-in as a deferred item.

Reviewer: haiku-xhigh, run 2

### [CONCERN] Kimi daily-token exhaustion is mapped to a throttle, so a daily wait fails the run

Description:
- Plan line 518 says Kimi's `rate_limit_reached_error` covers "concurrency, RPM, TPM, daily tokens". Line 220 maps the whole type to `ProviderRateLimitError`. That is not a pausing kind (`pipeline/failure_kind.py:43-50`), so the run fails. The Overview (line 31) names waiting as the fix for a used-up limit, and a daily quota is one.
- The shapes cannot be split without matching message text, which line 66 forbids.
- Fix: map the type to `UsageLimitReached(unknown, no reset)`, so the run pauses (RPM bursts then pause too), or state that daily-token exhaustion fails the run.

Reviewer: haiku-xhigh, run 2

### [NOTE] Overview says Codex maps failed turns to "server busy"

Failed turns map to "Codex turn failed" (`src/squadron/providers/codex/agent.py:174-177`). "server busy" comes only from `ServerBusyError`, an RPC overload (`agent.py:153-154`). Reword.

Reviewer: haiku-xhigh, run 1

### [NOTE] Overage reports `resets_at`, but the SDK gives overage its own reset time

`RateLimitInfo` also carries `overage_resets_at` (`claude_agent_sdk/types.py:1773-1775, 1785`). `from_info` reads only `resets_at` (`src/squadron/providers/sdk/rate_limit.py:88-89`), so an overage pause may report a reset that does not belong to the overage window. Use `overage_resets_at` when the type is `overage`, or state which field is used.

Reviewer: haiku-xhigh, run 1

### [NOTE] `pipeline.on_pause_command` already exists and can auto-resume any pause kind; the rejected-alternative text omits this

The key exists (`src/squadron/config/keys.py:209-221`), runs on every `sq run` pause, and "may resume the run at once" (`src/squadron/cli/commands/run.py:786`). Line 274 presents it as hypothetical, and line 43 says a weekly pause means "a person decides." A user with the hook already resumes weekly pauses without a person. Say so in D8.

Reviewer: haiku-xhigh, run 1

### [NOTE] Codex reports the reached limit and credit depletion; the design infers the window from 100 percent

`RateLimitSnapshot.rate_limit_reached_type` names the reached limit (`openai_codex/generated/v2_all.py:8905`, enum at 3622–3627), including `workspace_*_credits_depleted`. Using it would classify credit depletion as `credits` (no reset, pause and report) instead of `unknown`.

Reviewer: haiku-xhigh, run 1

### [NOTE] The SDK says clients must not infer recovery from reset times

`ordinary_usage_allowed` says "clients must not infer recovery from percentages or reset times" (`openai_codex/generated/v2_all.py:10782-10787`). D8 resumes at reset plus 60 s, and risk line 418 accepts an early resume. Either consider the backend's permission signal or record the assumption.

Reviewer: haiku-xhigh, run 1

### [NOTE] Unused abstraction and a provides-list entry for consumers that do not exist

No rule reads `observed_at`; expiry is by `resets_at` (line 237). `limit_type` in the ledger serves only logs (line 139), so it need not be stored. "Readings for any later consumer (a status display, a doctor check)" (line 310) lists consumers that the slice does not build. Cut these.

Reviewer: haiku-xhigh, run 1

### [NOTE] The ledger's writes for informational SDK events are not placed

`_read_turn` only inspects rejected events (`src/squadron/pipeline/sdk_session.py:492`), and informational events go through `turns.collect` (line 514). `_skip_unparseable` yields informational events through (`src/squadron/providers/sdk/agent.py:199-202`). Name both write sites.

Reviewer: haiku-xhigh, run 1

### [NOTE] A client- or query-mode usage limit leaves the agent in `processing`

`UsageLimitReached` from `_skip_unparseable` passes the except clauses untouched in query mode (`src/squadron/providers/sdk/agent.py:303-325`) and client mode (`agent.py:374-382`), so `agent.state` stays `processing`. The error-reply path sets `failed` before raising (`agent.py:208`). Set `AgentState.failed` at the raise, and add it to the test D3 names.

Reviewer: haiku-xhigh, run 1

### [NOTE] The review stamp's location is not named

The review action has three failure paths that carry a `ProviderError` (`src/squadron/pipeline/actions/review.py:222-251`). The shared `_exception_result` (`review.py:253-284`) is where `usage_limit_stamp(exc)` covers all three, including `RecipePartAborted`. Name it.

Reviewer: haiku-xhigh, run 1

### [NOTE] The sleep target mixes monotonic and wall-clock time

`wait_for_run` uses `clock` (monotonic) for `--timeout` and `now` (wall time) for liveness (`src/squadron/pipeline/run_wait.py:76-78`). Reset times are Unix seconds. State that the sleep target comes from `now()` and that `clock` bounds only the whole command.

Reviewer: haiku-xhigh, run 1

### [NOTE] The decision checks that a working directory is recorded, but not that it exists

`enter_run_directory` exits 1 when the recorded directory is gone (`src/squadron/cli/commands/run_directory.py:37-42`). Without an existence check, the wait sleeps for hours and then fails the child. Add `is_dir` to the decision and a test line.

Reviewer: haiku-xhigh, run 1

### [NOTE] Frontmatter lists no interfaces, but the body provides three

`interfaces: []` conflicts with the "Provides to Other Slices" list (lines 308–310). `dependencies: []` is consistent, since 947 and #303 are done.

Reviewer: haiku-xhigh, run 1

### [NOTE] A manual resume before the reset proceeds past the threshold

A resumed run starts with an empty ledger, so a person who resumes an early pause before the reset gets no pause until a new reading arrives, and the SDK may not send one. This matches the design's stated behavior, but line 45 implies the threshold holds. Say so.

Reviewer: haiku-xhigh, run 1

### [NOTE] SDK rate-limit events are sent on status change, so the share is checked only at transitions

`RateLimitEvent` is "emitted when rate limit info changes" (`claude_agent_sdk/types.py:1794-1796`). For SDK users, a share below the transition point is never compared. The walkthrough says so (line 360), but line 65 says the SDK reports utilization "on their own." Qualify it.

Reviewer: haiku-xhigh, run 1

### [NOTE] "Behaves exactly as before" conflicts with `auto_resumes` appearing in JSON, and the reactive `limit_early` value is unstated

Line 330 says a wait without the flag behaves exactly as before. Line 272 adds `auto_resumes` to JSON output, and it does not say whether that key appears without the flag. Line 284 sets `usage_limit_early` only on early pauses, so a reactive pause shows `limit_early` as absent. The run-outcome contract says absent keys read as `None` (`src/squadron/pipeline/run_outcome.py:4-6`). State both values.

Reviewer: haiku-xhigh, run 1

### [NOTE] The early-pause call does not fit the stamp helper's signature, and the migration list omits the tests it names

Description: `usage_limit_stamp(exc)` (`pipeline/failure_kind.py:64-71`) takes an exception and returns `{}` for anything but `UsageLimitReached`. An early pause has no exception, so D9 needs a new input. Line 294 says "and their tests" without naming them: `tests/pipeline/actions/test_dispatch_session.py:396-399` and `tests/pipeline/test_sdk_session.py:1534, 1555` import from `providers.sdk.rate_limit`.

Reviewer: haiku-xhigh, run 2

### [NOTE] The pause line that D9 changes lives in `run.py`, which the component table omits

Description: `cli/commands/run.py:796-804` prints "Resume with: sq run --resume <id>", with no reason or reset time. D9 changes that line, but the Component Structure table (lines 88–98) does not list `run.py`.

Reviewer: haiku-xhigh, run 2

### [NOTE] The new config key must be registered, or reading it raises

Description: `get_config` raises `KeyError` for a key not in `CONFIG_KEYS` (`config/manager.py:113-114`). Unset keys return the registered default (the `default=None` pattern in `config/keys.py`). The design says "no default" but never says to register the key.

Reviewer: haiku-xhigh, run 2

### [NOTE] The walkthrough says no commands pre-date the slice, but several do

Description: `sq config set --project`, `sq config unset`, `sq run --resume`, `sq review -v` and `sq runs wait --json` already exist (`cli/commands/config.py:35-56`, `run.py:1240`, `review.py:1022`, `runs.py:92`). Only the flag and the key are new. Restate the sentence.

Reviewer: haiku-xhigh, run 2

### [NOTE] Walkthrough step 4 can block for a full five-hour window, and an early pause waits for that same reset

Description: Step 4 sleeps until the reset, which can be up to five hours away. D8 treats early and reactive pauses alike (line 266), so an early pause at 90% waits for a full reset even though 10% of the window is left. Both are defensible. State the expected wait in the walkthrough, and decide whether an early pause should resume on a fresh reading instead.

Reviewer: haiku-xhigh, run 2

### [NOTE] After a usage limit in query mode, the agent's state stays `processing`

Description: `_handle_query_mode` sets `processing` (line 292). A `UsageLimitReached` from `_skip_unparseable` matches no `except` clause, so the state is never set to `failed`, unlike the other raises (`agent.py:208, 304-310`). D3 says it "passes through untouched" (line 165). Say that the state becomes `failed`.

Reviewer: haiku-xhigh, run 2

### [NOTE] The snapshot carries `rate_limit_reached_type`, which D4 does not use

Description: `RateLimitSnapshot.rate_limit_reached_type` (`.venv/lib/python3.13/site-packages/openai_codex/generated/v2_all.py:8905`) reports which limit was reached. D4 infers "used up" from `used_percent == 100`. Use the field, or say why the percentage is enough.

Reviewer: haiku-xhigh, run 2

### [NOTE] The ledger is a process-wide singleton, which is a hidden dependency

Description: The SDK agents write to the ledger and the executor reads it, joined through a module-level accessor with no declared seam. The architecture's "program to interfaces" rule (Code Structure) applies. Name the accessor as the one seam, or pass the ledger through the run's services, which the executor already builds (`RunSpend`). D6 rejects the `AgentConfig` route; say why the services route is not better.

Reviewer: haiku-xhigh, run 2

### [NOTE] `codex/agent.py` is about 290 lines, and the design does not say where D4's mapping goes

Description: The file is 293 lines against the ~300-line guideline. D4's error table and limit read would add to `_run_turn_translating_errors` and `_run_turn`. Name a helper module, as the design already does for the collector.

Reviewer: haiku-xhigh, run 2

### Run Digest

- Response length: 38117 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 192
- Tokens — prompt / cached / cache write / completion / reasoning: 14650215 / 14137839 / 512180 / 311956 / not computed
- Duration: 1393.5 s
- Cost: $1.68
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
