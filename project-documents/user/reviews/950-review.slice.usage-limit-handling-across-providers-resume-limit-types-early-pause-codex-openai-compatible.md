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
dateCreated: 20261211
dateUpdated: 20261211
reviewedSha: ce7e00dcbee362229b3562c350a30b0bc69adc27
reviewedBlob: 95521d36b185ba7b160bff536a40207faade05c4
reviewedBlobCurrent: false
parentBlob: 48bf9c774034ecd197766b0699ee6b9df9e0ed74
parentBlobCurrent: false
revision_number: 1
toolsGiven: [read_file, list_files, grep]
toolCallsMade: 80
injected:
  - key: input
    path: "project-documents/user/slices/950-slice.usage-limit-handling-across-providers-resume-limit-types-early-pause-codex-openai-compatible.md"
    chars: 31396
    sha256: ad1eb88fdc23a821073e826ccca54402cd01ec8fa1258095570a8980615d314a
    whole: true
  - key: against
    path: "project-documents/user/architecture/900-arch.maintenance-and-refactoring.md"
    chars: 2090
    sha256: c5b8ecf451d99b9ec36789cc49909c7e9bfc246f12e1d7b97ba9a3d605d2609c
    whole: true
filesRead:
  - "src/squadron/providers/sdk/rate_limit.py"
  - "src/squadron/pipeline/failure_kind.py"
  - "src/squadron/providers/errors.py"
  - "src/squadron/providers/sdk/agent.py"
  - "src/squadron/pipeline/sdk_session.py"
  - "src/squadron/providers/sdk/api_error.py"
  - "tests/providers/sdk/test_api_error_reply.py"
  - "src/squadron/pipeline/sdk_turns.py"
  - "src/squadron/providers/codex/agent.py"
  - ".venv/lib/python3.13/site-packages/claude_agent_sdk/types.py"
  - ".venv/lib/python3.13/site-packages/openai_codex/_version.py"
  - ".venv/lib/python3.13/site-packages/openai_codex/async_client.py"
  - "src/squadron/providers/openai/agent.py"
  - "src/squadron/metrology/audit.py"
  - "tests/pipeline/test_sdk_session.py"
  - "src/squadron/pipeline/run_wait.py"
  - "src/squadron/cli/commands/runs.py"
  - "src/squadron/pipeline/run_outcome.py"
  - "src/squadron/pipeline/actions/review.py"
  - "src/squadron/pipeline/actions/compact.py"
  - "src/squadron/recipes/recipe_runner.py"
  - "src/squadron/pipeline/actions/dispatch.py"
  - "src/squadron/providers/profiles.py"
  - "src/squadron/config/keys.py"
  - "project-documents/user/architecture/900-slices.maintenance-and-refactoring.md"
  - "src/squadron/pipeline/actions/review_recipe.py"
searches:
  - "grep class UsageLimitReached|class RateLimitRejected|def is_usage_limit|def usage_limit_stamp|class LimitWindow|class CheckpointKind|USAGE_LIMIT\\b in ."
  - "list_files src/**/providers/**/*.py in ."
  - "list_files src/**/pipeline/*.py in ."
  - "list_files project-documents/user/slices/*900* in ."
  - "grep UsageLimitReached|from_info\\(|RateLimitRejected|is_usage_limit|rate_limit\\b in /Users/manta/source/repos/manta/squadron"
  - "grep api_error|\\.error\\b|AssistantMessage in /Users/manta/source/repos/manta/squadron/src"
  - "grep \\.state\\b|AgentState\\. in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline"
  - "grep usage_limit_stamp\\(|USAGE_LIMIT_RESETS_AT_KEY|usage_limit_resets_at|Codex turn failed|account_timeout|rateLimits|rate_limit_reached_type|working_directory|def checkpoint_document in /Users/manta/source/repos/manta/squadron/src"
  - "grep class ProfileName|sends_stream_usage|def profile_credentials|CONFIG_KEYS\\s*[:=]|WAIT_EXIT_CODES\\s*[:=]|def wait_for_run|cost_cap|COST_CAP_KEY|max_cost_usd in /Users/manta/source/repos/manta/squadron/src"
  - "grep openai-codex|claude-agent-sdk|requires-python in /Users/manta/source/repos/manta/squadron/pyproject.toml"
  - "grep name = \"(openai-codex|claude-agent-sdk)\" in /Users/manta/source/repos/manta/squadron/uv.lock"
  - "list_files **/{openai_codex,claude_agent_sdk}/**/*.py in /Users/manta/source/repos/manta/squadron/.venv/lib"
  - "grep rate_limit_reached_type|GetAccountRateLimitsResponse|account/rateLimits/read|window_duration_mins|class RateLimitSnapshot|class RateLimitWindow|class AsyncCodex|async def request\\b|def request\\( in /Users/manta/source/repos/manta/squadron/.venv/lib/python3.13/site-packages/openai_codex"
  - "grep class RateLimitInfo|rate_limit_type|utilization|resets_at|rejected|allowed_warning|class RateLimitEvent|RateLimitStatus|RateLimitType in /Users/manta/source/repos/manta/squadron/.venv/lib/python3.13/site-packages/claude_agent_sdk/types.py"
  - "list_files openai_codex-*.dist-info in /Users/manta/source/repos/manta/squadron/.venv/lib/python3.13/site-packages"
  - "list_files claude_agent_sdk-*.dist-info in /Users/manta/source/repos/manta/squadron/.venv/lib/python3.13/site-packages"
  - "grep __version__|version\\s*=|rate_?[lL]imit|RateLimit|rateLimit in /Users/manta/source/repos/manta/squadron/.venv/lib/python3.13/site-packages/openai_codex/_version.py"
  - "grep (?i)ratelimit|rate_limit in /Users/manta/source/repos/manta/squadron/.venv/lib/python3.13/site-packages/openai_codex"
  - "grep self\\._client\\b|def request\\b|class AsyncCodex\\b|response_model in /Users/manta/source/repos/manta/squadron/.venv/lib/python3.13/site-packages/openai_codex/async_client.py"
  - "grep def request\\(|response_model|account/[a-zA-Z/]+ in /Users/manta/source/repos/manta/squadron/.venv/lib/python3.13/site-packages/openai_codex"
  - "grep self\\._client\\s*=|self\\._client\\b|class AsyncCodex\\b|class AsyncCodex\\( in /Users/manta/source/repos/manta/squadron/.venv/lib/python3.13/site-packages/openai_codex"
  - "grep class AsyncCodex|_client\\b in /Users/manta/source/repos/manta/squadron/.venv/lib/python3.13/site-packages/openai_codex/api.py"
  - "grep ProviderRateLimitError|RATE_LIMITED|except .*Error in /Users/manta/source/repos/manta/squadron/src/squadron/metrology/audit.py"
  - "grep APIStatusError|APIError|status_code|429|AuthenticationError|PermissionDeniedError|def _map|def _raise|ProviderAuthError|ProviderAPIError|^class |def __init__|^\\s+def \\w+ in /Users/manta/source/repos/manta/squadron/src/squadron/providers/openai/agent.py"
  - "grep ^ in /Users/manta/source/repos/manta/squadron/src/squadron/providers/openai/agent.py"
  - "grep ProviderRateLimitError in /Users/manta/source/repos/manta/squadron"
  - "grep usage_limit|usage limit|UsageLimit|limit_type|resets_at in /Users/manta/source/repos/manta/squadron/tests"
  - "grep resets_at|RateLimitEvent|rate_limit_info|rejected in /Users/manta/source/repos/manta/squadron/tests/providers/sdk/test_agent.py"
  - "grep ^(async )?def |^class |StepStatus\\.PAUSED|paused\\(|def paused|remaining_budget\\(|_crossed_cost_cap\\( in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/executor.py"
  - "grep pauses_run|ExecutionStatus\\.(PAUSED|WAITING|FAILED)|class ExecutionStatus|AWAITS_ANSWER_KINDS|_flag_kind\\( in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline"
  - "grep def runs_wait|def wait|\"--timeout\"|\"--json\"|wait_for_run\\(|--resume|\"--project\"|def config_set|runs_dir\\b in /Users/manta/source/repos/manta/squadron/src/squadron/cli"
  - "grep runs_dir\\b|class StateManager|def load\\( in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/state.py"
  - "grep wait|timeout|as_json|exit|checkpoint_document in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/runs.py"
  - "grep checkpoint|def listing_document|def run_outcome in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/run_listing.py"
  - "grep _PartProviderFailure\\(|cost_cap_stamp|failure_kind|FAILURE_KIND|stamp\\(|def _exception_result|metadata\\[|metadata= in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/actions/review.py"
  - "grep except ProviderError|except \\(.*ProviderError|raise _PartProviderFailure|ProviderError\\) in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep except ProviderError in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/implement_progress.py /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/context_rotation.py /Users/manta/source/repos/manta/squadron/src/squadron/recipes/dedupe_stage.py /Users/manta/source/repos/manta/squadron/src/squadron/\u2026"
  - "grep except ProviderError in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/implement_progress.py"
  - "grep except ProviderError in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/context_rotation.py"
  - "grep except ProviderError in /Users/manta/source/repos/manta/squadron/src/squadron/recipes/dedupe_stage.py"
  - "grep except ProviderError in /Users/manta/source/repos/manta/squadron/src/squadron/review/review_client.py"
  - "grep except ProviderError|HARNESS_FAILURE|dedupe_stage|dedupe|def run_dedupe|def _dedupe in /Users/manta/source/repos/manta/squadron/src/squadron/recipes"
  - "grep except ProviderError in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/actions/dispatch.py"
  - "grep except ProviderError in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/sdk_session.py"
  - "grep 950|usage.limit|usage-limit in /Users/manta/source/repos/manta/squadron/project-documents/user/architecture/900-slices.maintenance-and-refactoring.md"
  - "grep def get_open_unit_interval_config|def get_positive_int_config|def get_typed_config|def get_config in /Users/manta/source/repos/manta/squadron/src/squadron/config/manager.py"
  - "list_files {docs/COMMANDS.md,docs/PIPELINES.md,CHANGELOG.md} in ."
  - "grep \"paused_at\"|\"resets_at\"|\"checkpoint\"\\s*:|== \\{\\s*$|keys\\(\\)\\s*==|set\\(doc|set\\(payload in /Users/manta/source/repos/manta/squadron/tests"
  - "grep checkpoint_document|\\[\"checkpoint\"\\]|checkpoint\\\"\\)\\s*==|== checkpoint in /Users/manta/source/repos/manta/squadron/tests"
  - "grep Codex turn failed|RuntimeError\\(|_client|class _?Fake|AsyncCodex in /Users/manta/source/repos/manta/squadron/tests/providers/codex"
  - "grep def run_recipe_review|run_recipe_review\\(|async def timed|def timed\\( in /Users/manta/source/repos/manta/squadron/src/squadron"
sectionsInDocument: 38
sectionsCovered: 38
effort: xhigh
turns: 81
promptTokens: 6193206
cachedTokens: 5917657
cacheWriteTokens: 275457
completionTokens: 154181
durationSeconds: 690.8
costUsd: 0.824999
costBasis: provider
runId: run-20261212-p4-6ed8e585
squadronVersion: 0.25.9
findings:
  - id: F001
    severity: fail
    category: integration
    summary: "OpenAI-compatible classifier hook sits after the 401, 403 and 429 clauses"
    location: "src/squadron/providers/openai/agent.py:329"
  - id: F002
    severity: fail
    category: correctness
    summary: "The session path ignores the CLI's limit reply, so the two SDK paths do not match"
    location: "project-documents/user/slices/950-slice.usage-limit-handling-across-providers-resume-limit-types-early-pause-codex-openai-compatible.md:168-170"
    conflictsWith: "project-documents/user/architecture/900-slices.maintenance-and-refactoring.md"
  - id: F003
    severity: concern
    category: scope
    summary: "Early pause applies to every step, not only Claude steps"
    location: "project-documents/user/slices/950-slice.usage-limit-handling-across-providers-resume-limit-types-early-pause-codex-openai-compatible.md:246"
  - id: F004
    severity: concern
    category: error-handling
    summary: "Recipe review stages turn a usage limit into a harness failure"
    location: "src/squadron/recipes/recipe_runner.py:160"
  - id: F005
    severity: concern
    category: dependency
    summary: "Migration plan misses the tests that import the moved error, and the constructor is unspecified"
    location: "project-documents/user/slices/950-slice.usage-limit-handling-across-providers-resume-limit-types-early-pause-codex-openai-compatible.md:292"
  - id: F006
    severity: concern
    category: test-coverage
    summary: "Existing one-shot tests pin the old CLI-reply behavior and are not listed"
    location: "tests/providers/sdk/test_api_error_reply.py:85"
  - id: F007
    severity: concern
    category: error-handling
    summary: "The Codex limit read's failure set is unnamed, so the turn-failure text can change"
    location: "project-documents/user/slices/950-slice.usage-limit-handling-across-providers-resume-limit-types-early-pause-codex-openai-compatible.md:193-195"
  - id: F008
    severity: concern
    category: state
    summary: "The auto-resume child is not isolated from the wait, and its launch is unspecified"
    location: "project-documents/user/slices/950-slice.usage-limit-handling-across-providers-resume-limit-types-early-pause-codex-openai-compatible.md:266"
  - id: F009
    severity: concern
    category: correctness
    summary: "The `--timeout` bound is not carried across resumes"
    location: "project-documents/user/slices/950-slice.usage-limit-handling-across-providers-resume-limit-types-early-pause-codex-openai-compatible.md:268"
  - id: F010
    severity: concern
    category: proportionality
    summary: "The design is heavier than a maintenance slice the plan rates 3/5, and it names too little to cut"
    location: "project-documents/user/slices/950-slice.usage-limit-handling-across-providers-resume-limit-types-early-pause-codex-openai-compatible.md#technical-decisions"
  - id: F011
    severity: note
    category: scope
    summary: "\"No new subsystem\" understates the change"
    location: "project-documents/user/slices/950-slice.usage-limit-handling-across-providers-resume-limit-types-early-pause-codex-openai-compatible.md:52"
    conflictsWith: "project-documents/user/architecture/900-arch.maintenance-and-refactoring.md"
  - id: F012
    severity: note
    category: requirement
    summary: "Early-pause threshold: \"at or above\" in the design, \"above\" in the plan"
    location: "project-documents/user/slices/950-slice.usage-limit-handling-across-providers-resume-limit-types-early-pause-codex-openai-compatible.md:246"
    conflictsWith: "project-documents/user/architecture/900-slices.maintenance-and-refactoring.md"
  - id: F013
    severity: note
    category: verification
    summary: "Walkthrough step 6 checks something no artifact records"
    location: "project-documents/user/slices/950-slice.usage-limit-handling-across-providers-resume-limit-types-early-pause-codex-openai-compatible.md:379"
  - id: F014
    severity: note
    category: verification
    summary: "The live auto-resume steps depend on an early pause the design says may not happen"
    location: "project-documents/user/slices/950-slice.usage-limit-handling-across-providers-resume-limit-types-early-pause-codex-openai-compatible.md:359"
  - id: F015
    severity: note
    category: dependency
    summary: "Raising the floor also needs the lockfile specifier changed"
    location: "project-documents/user/slices/950-slice.usage-limit-handling-across-providers-resume-limit-types-early-pause-codex-openai-compatible.md:79"
  - id: F016
    severity: note
    category: state
    summary: "The one-shot limit path leaves the agent in `processing`"
    location: "src/squadron/providers/sdk/agent.py:309"
  - id: F017
    severity: note
    category: correctness
    summary: "The \"last `RateLimitInfo`\" for the CLI reply may be informational or from another window"
    location: "project-documents/user/slices/950-slice.usage-limit-handling-across-providers-resume-limit-types-early-pause-codex-openai-compatible.md:168"
  - id: F018
    severity: note
    category: architecture
    summary: "D6 misstates the inspection points and adds a hidden global"
    location: "project-documents/user/slices/950-slice.usage-limit-handling-across-providers-resume-limit-types-early-pause-codex-openai-compatible.md:239"
  - id: F019
    severity: note
    category: test-coverage
    summary: "Test Cases lines differ from the code, and two requirements have no test line"
    location: "project-documents/user/slices/950-slice.usage-limit-handling-across-providers-resume-limit-types-early-pause-codex-openai-compatible.md:387"
  - id: F020
    severity: note
    category: integration
    summary: "Adding a classifier takes an enum member as well as a class and a registry entry"
    location: "project-documents/user/slices/950-slice.usage-limit-handling-across-providers-resume-limit-types-early-pause-codex-openai-compatible.md:307"
  - id: F021
    severity: note
    category: dependency
    summary: "The Codex SDK surface is unverified here and unpinned by tests"
    location: "project-documents/user/slices/950-slice.usage-limit-handling-across-providers-resume-limit-types-early-pause-codex-openai-compatible.md:191"
  - id: F022
    severity: note
    category: structure
    summary: "The pipeline executor is over 2,650 lines, and the design adds three hooks to it"
    location: "src/squadron/pipeline/executor.py"
  - id: F023
    severity: note
    category: error-handling
    summary: "`dispatch.py` re-wraps the set-model error and drops its type"
    location: "src/squadron/pipeline/actions/dispatch.py:766"
  - id: F024
    severity: pass
    category: verification
    summary: "The design's current-behavior claims check out against the code"
    location: "project-documents/user/slices/950-slice.usage-limit-handling-across-providers-resume-limit-types-early-pause-codex-openai-compatible.md:164"
  - id: F025
    severity: pass
    category: integration
    summary: "Benchmark and replay consumers read `usage_limit` as the design says"
    location: "project-documents/user/slices/950-slice.usage-limit-handling-across-providers-resume-limit-types-early-pause-codex-openai-compatible.md:313"
  - id: F026
    severity: pass
    category: dependency
    summary: "The named interfaces exist, and the import boundaries hold"
    location: "project-documents/user/slices/950-slice.usage-limit-handling-across-providers-resume-limit-types-early-pause-codex-openai-compatible.md:83"
  - id: F027
    severity: pass
    category: requirement
    summary: "No parent NFR needs restating"
    location: "project-documents/user/slices/950-slice.usage-limit-handling-across-providers-resume-limit-types-early-pause-codex-openai-compatible.md"
---

# Review: slice — slice 950

**Verdict:** FAIL
**Model:** claude-haiku-5-5

## Findings

### [FAIL] OpenAI-compatible classifier hook sits after the 401, 403 and 429 clauses

The design says the agent "asks the classifier when it catches `openai.APIStatusError` or one of its subclasses, before its existing mapping" (design L222). In `_respond`, `AuthenticationError` (L329), `PermissionDeniedError` (L331) and `RateLimitError` (L333) are caught before the generic `APIStatusError` clause (L335). A call at the `APIStatusError` clause never sees a 401, 403 or 429. The OpenRouter 403 row (design L229) and the success criterion at L323 cannot be met as written, and the classifier unit test at L408 would pass while the agent never calls it. Fix: place the call before L329, and add an agent-level test that a 403 with `resets_at` raises `UsageLimitReached`.

### [FAIL] The session path ignores the CLI's limit reply, so the two SDK paths do not match

The design applies the `rate_limit` reply rule only to the one-shot path (L168) and leaves the session with its rejected-event trigger (L170). The slice plan entry (900-slices line 518) requires "make both SDK paths behave the same." Only `providers/sdk/agent.py:204` calls `api_error_from_reply`. The CLI sends the reply as an assistant message with `error="rate_limit"`, followed by a `ResultMessage` with `is_error=True` (the pattern in `tests/providers/sdk/test_api_error_reply.py:38-53`). `_read_turn` (`src/squadron/pipeline/sdk_session.py:501-513`) raises `ProviderAPIError` on that result unless a rejected event came first. A rotation or step that hits a limit with no earlier rejected event therefore fails instead of pausing, which contradicts L321 ("a rotation that hits a usage limit pauses the run"). Fix: apply the same reply rule in the session, and add a session-path test.

### [CONCERN] Early pause applies to every step, not only Claude steps

The design says "Early pause (Claude SDK only)" (L112) and "a run on the Claude SDK stops between steps" (L46). But D7 (L246) has the executor call `usage_pause.check` before every top-level step, item and loop round, with no provider condition. Readings are process-wide (D6, L237), so a high Claude window would stop an OpenRouter, Codex or OpenAI-compatible step that never touches the Claude account. Mixed pipelines are normal, for example a Claude implement followed by an OpenRouter review. Fix: gate the check on steps that run through the Claude SDK, and add a test where an OpenRouter step after a high Claude reading runs.

### [CONCERN] Recipe review stages turn a usage limit into a harness failure

The reviewer stage (`_run_reviewer`, L160), the comb stage (L234) and the dedupe stage (`src/squadron/recipes/dedupe_stage.py:59`) each catch `ProviderError` and record `StageOutcome.HARNESS_FAILURE`, then continue without findings. `stage_run.timed` (`src/squadron/recipes/stage_run.py:54`) passes the exception through unchanged. A usage limit raised in any of these becomes a harness-failure stage. The recipe completes with a verdict that lacks that stage, and the review returns success: no pause and no stamp. The design's stamp list (L174) and the criterion at L321 do not cover this. Fix: re-raise `UsageLimitReached` before the `ProviderError` clause in all three handlers, and add a test that a recipe review hitting the limit pauses.

### [CONCERN] Migration plan misses the tests that import the moved error, and the constructor is unspecified

L292 lists two consumers. Because D1 (L140) leaves no re-export, these imports break: `tests/pipeline/actions/test_dispatch_session.py:396`, and `tests/pipeline/test_sdk_session.py:1534` and `:1555`. The design also does not give the new constructor signature. Today it is `UsageLimitReached(limit_type, resets_at)`, and `test_dispatch_session.py:399` builds `UsageLimitReached("five_hour", 1792547400)` positionally. D1 (L142) adds `window` without saying whether it comes first, is required, or defaults. A default of `unknown` would be the silent fallback the project rules forbid, and a positional `window` first would silently put `"five_hour"` into the window slot. Fix: list the test importers, and state the signature with `window` required.

### [CONCERN] Existing one-shot tests pin the old CLI-reply behavior and are not listed

`test_usage_limit_reply_raises_with_the_cli_notice` asserts `pytest.raises(ProviderRateLimitError)` (L85), and `test_client_mode_raises_so_no_recovery_turn_follows` asserts it at L124. D3 changes both to `UsageLimitReached`, so both fail. The design's "existing tests must pass" note (L293) covers only the #248 session tests. The state assertions (L90, L127) still hold if the `failed` assignment at `providers/sdk/agent.py:208` is kept. Fix: name both tests in the migration plan as updated to expect `UsageLimitReached`.

### [CONCERN] The Codex limit read's failure set is unnamed, so the turn-failure text can change

L193 says a failed read leaves the turn failure "as today" and logs one WARNING. L195 names only `AttributeError`. The read runs inside the `except RuntimeError` handler in `src/squadron/providers/codex/agent.py:174-177`, so anything it raises escapes that handler and replaces the message. Three cases are unlisted: `CodexRpcError` (a runtime without `account/rateLimits/read` returns an RPC error, which `agent.py:155-158` maps to "Codex rejected the request"); `TransportClosedError` (`agent.py:148-152`); and a validation error if the response shape differs. The project rule requires each caught exception to be named with its reason. Fix: list the caught set, state what a closed transport does, and confirm each path still ends in "Codex turn failed: …".

### [CONCERN] The auto-resume child is not isolated from the wait, and its launch is unspecified

L266 says the child "does not depend on the wait staying alive." But it is started with the wait's stderr and stdout, and no new session is specified, so it stays in the wait's process group. Ctrl-C after the child starts sends SIGINT to the child as well, which can interrupt a run mid-dispatch and leave it `running` with a dead owner. The design also does not say how `sq` is located, or what happens when the spawn fails. No failure path is listed for either. The benchmark runner already passes an explicit `sq_path` to its child (`src/squadron/benchmark/case_runners.py:38`). Fix: start the child in a new session, resolve the executable the way the benchmark runner does, and name the spawn-failure outcome (exit 3 with a reason, no resume recorded).

### [CONCERN] The `--timeout` bound is not carried across resumes

`wait_for_run` computes its deadline from `clock()` on each call (`src/squadron/pipeline/run_wait.py:89`) and takes a relative `timeout`. D8 wraps it in a loop and requires that "`--timeout` bounds the whole command" (L268) and that the reset check use "what is left of `--timeout`" (L261). But `limit_resume.decide(state, now)` (L255) takes no deadline or remaining budget. If each resume re-invokes `wait_for_run` with the full timeout, the command can outlive `--timeout`. Fix: state the `decide` signature, including the deadline or remaining seconds, and how the loop passes the remaining time to each `wait_for_run` call.

### [CONCERN] The design is heavier than a maintenance slice the plan rates 3/5, and it names too little to cut

The architecture asks for lighter-weight maintenance process, and the plan rates this entry 3/5. The design has nine decisions, six new modules, 35 test lines and a six-step live walkthrough. Cut or defer:
- `observed_at` (L237): nothing reads it. Drop the field.
- Edge-case prose that the Test Cases already cover: L239 second sentence (tests at L393–395), L244 range error (L398), L215 "None means" (L412), L193 read failure (L405), L284 pre-slice pause (L424). Keep one test line each and cut the prose.
- The Codex "both windows at 100, the later reset" rule (L191) goes beyond the plan's item (4). Choose the window at 100, and test the tie in Test Cases.
- The Codex credits branch and the `credits` window (L188) are not named in plan item (4), which speaks of a reached limit. Decide whether they stay, or defer them to #416.
- The benchmark paragraph (L313) and the Value section (L41–48) restate other documents. Reduce each to a line.

### [NOTE] "No new subsystem" understates the change

L52 says the slice "adds no new command or subsystem, which is what the maintenance initiative's scope allows." The architecture document excludes new feature areas. The design adds five modules and a child-process supervisor. The plan places the entry in this initiative, so the Project Manager should confirm the placement. Fix: say that the auto-resume loop is a new pipeline behavior, so that the placement is explicit.

### [NOTE] Early-pause threshold: "at or above" in the design, "above" in the plan

The plan (line 518) says "above a configured threshold." D7 (L246) and its tests (L396) say "at or above." The difference is small, but the two documents should agree, or the design should say it changes the plan's wording.

### [NOTE] Walkthrough step 6 checks something no artifact records

Step 6 asks the operator to confirm "no limits request logged." D4 (L193–197) specifies no log line for that request, so the operator cannot observe it. The unit test at L406 covers the behavior. Fix: log the request at DEBUG and say so, or drop the step.

### [NOTE] The live auto-resume steps depend on an early pause the design says may not happen

L359 says "a run may get no reading," and step 2 skips steps 3–4 when the run completes. The live check of `--resume-on-limit` therefore depends on a pause that may never occur, and no step reaches a reactive usage-limit pause. Also, L46 ("stops between steps instead of in the middle of one") overstates what readings give a fresh process. Step 2 ends with "Unset the key" (L363) and gives no command. Fix: give steps 3–4 a way to create a usage-limit pause (for example, hand-set the metadata on any paused run), and name the removal command.

### [NOTE] Raising the floor also needs the lockfile specifier changed

`pyproject.toml:41` reads `openai-codex>=0.159.3,<1`, and `uv.lock:1064` records the same specifier. Raising the floor to 0.160.0 needs a `uv lock` run so the specifier and the pin agree. L79 says only "raises the floor," and the migration plan does not list the lock step.

### [NOTE] The one-shot limit path leaves the agent in `processing`

Today a rejected event reaches the `except ClaudeSDKError` clause (L309–322), which sets `failed`. `UsageLimitReached` is not a `ClaudeSDKError`, so the new raise leaves the agent in `processing` in both modes. The CLI-reply path sets `failed` itself before raising (`agent.py:208`). Fix: set `failed` at the new raise.

### [NOTE] The "last `RateLimitInfo`" for the CLI reply may be informational or from another window

D3 takes "the last `RateLimitInfo` it saw on the stream" as the window and reset time for the CLI reply. That can be an `allowed` event for another window, and the design does not say the value resets per call. Fix: use only `rejected` or `allowed_warning` events from the current call, and report `unknown` otherwise.

### [NOTE] D6 misstates the inspection points and adds a hidden global

L239 says `_read_turn` and `_skip_unparseable` "inspect" every `RateLimitEvent`. Today `_read_turn` inspects only rejected events (`src/squadron/pipeline/sdk_session.py:492`), and `_skip_unparseable` passes informational events through at DEBUG (`providers/sdk/agent.py:199`). Both need changing, and the design should say so. The process-wide store (L237) is a module-level accessor the executor reads. The reason for it (agents are built with no handle on the run) is accepted, but the design should name the alternative it rejected.

### [NOTE] Test Cases lines differ from the code, and two requirements have no test line

L387 says "an error result after a rejected event with a short reset." The existing test (`tests/pipeline/test_sdk_session.py:1551`) uses `resets_at=None`. L334 requires a test that asserts the WARNING for each new failure path, but L418 (child exits early) asserts only stderr. No line covers a Codex snapshot with no window at 100, or one with `window_duration_mins` absent (L191). Fix: correct L387 and add those lines.

### [NOTE] Adding a classifier takes an enum member as well as a class and a registry entry

L307 says each deferred classifier adds "one class and one registry entry." D5 also requires a `LimitClassifierName` member in `providers/base.py` (L219), and profile validation uses the enum (L220). #416 therefore needs three edits. Fix: state all three.

### [NOTE] The Codex SDK surface is unverified here and unpinned by tests

The installed `.venv` `openai_codex` contains no rate-limit symbols (no `RateLimitSnapshot`, `rate_limit_reached_type` or `GetAccountRateLimitsResponse`), so D4's typed fields could not be confirmed here. `AsyncCodex._client` and `AsyncCodexClient.request(method, params, *, response_model)` do match the call at L195. `tests/providers/codex/test_sdk_surface.py` already pins the public SDK surface, but L430–436 names the private-attribute risk without a test. Fix: add the new symbols to that test, and run `uv sync` before implementing D4.

### [NOTE] The pipeline executor is over 2,650 lines, and the design adds three hooks to it

L459–460 notes that `providers/openai/agent.py` is 779 lines, but not the executor, whose functions run past line 2,650. Put the early-pause checks in helpers, and say so in the design.

### [NOTE] `dispatch.py` re-wraps the set-model error and drops its type

A failure from `session.set_model` is re-raised as a new `ProviderError`, so a `UsageLimitReached` raised there loses its type and `usage_limit_stamp` stamps nothing. The likelihood is low, because the control request is unlikely to raise a limit. Fix: re-raise typed errors unchanged, or record this as out of scope.

### [PASS] The design's current-behavior claims check out against the code

Verified: rejected events reach the backoff or raise through `_skip_unparseable` (`providers/sdk/agent.py:194-198`) and `_read_turn` (`sdk_session.py:492-498`); the 300 s horizon (`providers/sdk/rate_limit.py:67`); the retry budget totals about 362 s; client mode raises `ProviderError` (`agent.py:380-382`); the CLI reply maps to `ProviderRateLimitError` (`providers/sdk/api_error.py:25`); the Codex failure text (`providers/codex/agent.py:177`); `codex.account_timeout_s` (`config/keys.py:782`); the stamps in dispatch and summary (`dispatch.py:598`, `summary.py:401`); the audit clause (`metrology/audit.py:699`); and the pyproject floor and lock versions (`pyproject.toml:41`, `uv.lock`).

### [PASS] Benchmark and replay consumers read `usage_limit` as the design says

`src/squadron/benchmark/bench_runner.py:201` and `src/squadron/replay/outcome.py:61` treat `USAGE_LIMIT` as a harness outcome, as L313 says. `checkpoint_document` reuse by `sq runs list --json` also holds (`src/squadron/pipeline/run_listing.py:196,220`).

### [PASS] The named interfaces exist, and the import boundaries hold

`RunState.working_directory` (`pipeline/state.py:277`), `wait_for_run` and `WAIT_EXIT_CODES` (`pipeline/run_wait.py:46,70`), `ProviderProfile` and `profile_credentials` (`providers/profiles.py:24,146`), `CONFIG_KEYS` (`config/keys.py:68`), `sq runs wait --json`, `sq run --resume`, `sq config set --project`, and `StateManager.runs_dir` all exist. `providers/errors.py` and `providers/profiles.py` import no SDK, as L333 requires.

### [PASS] No parent NFR needs restating

The parent architecture document states no NFRs, so no latency or throughput targets need restating in this slice.

### Run Digest

- Response length: 34762 chars
- Response is newline-free: no
- Tool calls made: 80
- Tool calls failed: 1
- Stop reason: end_turn
- Output budget: backend default
- System prompt: preset+append
- Settings sources: none
- Reasoning characters: 0
- Effort: xhigh
- Turns: 81
- Tokens — prompt / cached / cache write / completion / reasoning: 6193206 / 5917657 / 275457 / 154181 / not computed
- Duration: 690.8 s
- Cost: $0.82 (provider)
- `## Summary` located: yes
- `## Findings` located: yes
- Finding-shaped matches — whole response: 27
- Finding-shaped matches — inside fences: 0
- Finding-shaped matches — in findings section: 27
- Finding-shaped matches — surviving validation: 27
