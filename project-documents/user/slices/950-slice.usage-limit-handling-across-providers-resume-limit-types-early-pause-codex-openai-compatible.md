---
docType: slice-design
slice: usage-limit-handling-across-providers-resume-limit-types-early-pause-codex-openai-compatible
project: squadron
parent: project-documents/user/architecture/900-slices.maintenance-and-refactoring.md
dependencies: []
interfaces: []
dateCreated: 20261211
dateUpdated: 20261212
status: not_started
turns: 81
promptTokens: 3440914
cachedTokens: 3116584
cacheWriteTokens: 324254
completionTokens: 83000
durationSeconds: 794.5
costUsd: 9.13341
usageRounds: 4
pricedRounds: 4
usageByModel:
  claude-fable-5-2:
    rounds: 4
    costUsd: 9.1334106
    completionTokens: 83000
revision_number: 3
---

# Slice Design: usage-limit-handling-across-providers-resume-limit-types-early-pause-codex-openai-compatible

## Overview

A used-up usage limit is the one provider failure that waiting fixes. Squadron handles it in one place today: the pipeline's persistent Claude SDK session raises `UsageLimitReached` when a rejected limit resets more than 5 minutes out, and the run pauses at that step with the reset time recorded (issue #248). Everything else treats the limit as an ordinary failure:

- The one-shot SDK path (`SDKAgent`, used by reviews and single dispatches) backs off through its retry budget, about 6 minutes, then raises `ProviderRateLimitError` (query mode) or `ProviderError` (client mode). The CLI's own "you've hit your limit" reply is raised as `ProviderRateLimitError`. A pipeline review step stamps neither, so the run ends failed.
- Codex reports every failed turn as "Codex turn failed".
- OpenAI-compatible providers report a used-up credit balance or key budget as an API or auth error.
- A paused run waits for a person. Run 424 (20261114) stopped mid-implement on a five-hour limit and sat until someone resumed it.

This slice makes these paths report a usage limit as the same typed error with a window type and a reset time, pauses the run on it, lets `sq runs wait` resume a run after a session window resets, and can pause before a step when the Claude session window is nearly used up.

## Value

A usage limit on any provider pauses the run with its window type recorded instead of failing it, and an unattended run that hits a five-hour limit continues after the reset when its caller asked for that.

## Technical Scope

This is operational hardening of existing commands: one flag on `sq runs wait`, one config key, one profile field, and corrected failure classification. It adds no new command.

Included:

1. One provider-neutral usage-limit error with a window type (D1, D2).
2. Both Claude SDK paths raise it by the same rule; the review and compact actions stamp it (D3).
3. Codex: a failed turn is checked against the account's rate-limit snapshot (D4).
4. OpenAI-compatible providers: a limit classifier chosen by profile, with OpenRouter's (D5).
5. The latest Claude SDK utilization per limit, kept in the process (D6).
6. Early pause before a step, behind a config key with no default (D7).
7. `sq runs wait --resume-on-limit` (D8).
8. Window type, utilization and the early flag in step metadata and the run outcome document (D9).

Excluded:

- Any switch to another provider or model on a limit. Nothing is built for it; a limit pauses and what runs next is a person's choice. The slice plan entry says so.
- Changes to throttle handling: the 2–60 s SDK backoff, and how an OpenAI-compatible 429 is raised (`ProviderAPIError` with status 429, unchanged).
- Cost caps (slice 947).
- Deferred to [issue #416](https://github.com/ecorkran/squadron/issues/416): the Kimi and MiniMax classifiers (no account on this machine to confirm them against), Codex utilization for early pause, and reading OpenRouter budgets ahead of time.
- A background or daemon resumer.

## Dependencies

### Prerequisites

- The #248 pause (standing fixes): `UsageLimitReached`, `FailureKind.USAGE_LIMIT`, `pauses_run`, `CheckpointKind.USAGE_LIMIT`, `usage_limit_resets_at`.
- `claude-agent-sdk` 0.2.179: `RateLimitInfo` with `rate_limit_type`, `resets_at`, `utilization`.
- `openai-codex` 0.160.0 for the `account/rateLimits/read` request and `RateLimitSnapshot.rate_limit_reached_type`. `pyproject.toml` allows 0.159.3 today; this slice raises the floor to 0.160.0, the version already locked.

### Interfaces Required

- `RunState.working_directory` (issue #303): the directory a resume runs in.
- `wait_for_run` and `WAIT_EXIT_CODES` in `pipeline/run_wait.py`.
- `ProviderProfile`, `providers.toml` loading and `profile_credentials` in `providers/profiles.py`.
- `CONFIG_KEYS` in `config/keys.py` and `get_config` for an optional key.

## Architecture

### Component Structure

| Component | Location | Role |
|---|---|---|
| `LimitWindow`, `UsageLimitReached` | `providers/errors.py` | The neutral error (moved from `providers/sdk/rate_limit.py`) |
| SDK limit rule | `providers/sdk/rate_limit.py` | One function both SDK paths call for a rejected event; maps SDK limit types to `LimitWindow` |
| SDK usage readings | `providers/sdk/usage_readings.py` (new) | Latest utilization per SDK limit type |
| Codex limits | `providers/codex/limits.py` (new) | Reads the snapshot after a failed turn and builds `UsageLimitReached` |
| `LimitClassifier`, OpenRouter classifier, registry | `providers/openai/limits.py` (new) | Turn an HTTP status error into `UsageLimitReached` |
| Early-pause check | `pipeline/usage_pause.py` (new) | Given the threshold and the readings, decides whether to pause; holds the executor's early-pause wiring |
| Limit resume | `pipeline/limit_resume.py` (new) | Decides whether a paused run may be resumed and when; drives the wait-resume loop |
| `--resume-on-limit` | `cli/commands/runs.py` | Flag on `sq runs wait`; supplies the child-process resume |

### Data Flow

Reactive pause:

```
provider signal ──> provider's limit rule ──> UsageLimitReached(window, limit_type, resets_at)
   └─> action catches the error ──> usage_limit_stamp ──> step PAUSED ──> run paused
```

Early pause (Claude SDK only):

```
SDK RateLimitEvent ──> usage readings
executor, before a top-level Claude SDK step ──> usage_pause.check(share, readings, now)
   └─> session window above threshold ──> step PAUSED before it starts, early flag set
```

Auto-resume:

```
sq runs wait <id> --resume-on-limit
  wait_for_run ──> PAUSED ──> limit_resume.decide(state, now)
     ├─ decline ──> exit 3 as today, reason on stderr
     └─ resume at T ──> sleep to T (re-reading state) ──> child `sq run --resume <id>` ──> hold until the state shows running or the child exits ──> wait_for_run again, with the time left
```

### State Management

- Usage readings are in memory, per process, not persisted. A resumed run starts with none.
- What a pause needs later is in the paused step's action metadata. `sq runs wait` reads only run state.
- No run-state schema change: the new values are metadata keys beside `usage_limit_resets_at`.

## Technical Decisions

### D1 — One usage-limit error, owned by `providers/errors.py`
Status: decided

`UsageLimitReached` moves from `providers/sdk/rate_limit.py` to `providers/errors.py`, so Codex and the OpenAI-compatible agent can raise it without importing `claude_agent_sdk`. Importers (`pipeline/failure_kind.py`, `pipeline/sdk_session.py`) change their import; no re-export is left behind.

It gains a `window: LimitWindow` attribute. The constructor is `UsageLimitReached(limit_type: str | None, resets_at: int | None, *, window: LimitWindow)`: `window` is keyword-only and required, with no default. `limit_type` stays as the provider's own label: it goes into the message, the logs and the pause record (D9), and no code branches on it. An optional keyword `notice: str | None` carries the provider's own text (the CLI's limit notice) into the message; nothing reads it. `resets_at` stays Unix seconds or `None`. The SDK-specific `from_info` constructor becomes a function in `providers/sdk/rate_limit.py`.

### D2 — `LimitWindow` decides behavior
Status: decided

`LimitWindow` is a `StrEnum` in `providers/errors.py`:

| Value | Meaning | On a pause |
|---|---|---|
| `session` | a window of one day or less | auto-resume allowed (D8); early pause applies (D7) |
| `weekly` | a window longer than a day | pause and report |
| `overage` | pay-as-you-go allowance used up or disabled | pause and report |
| `credits` | balance or prepaid credit used up; no reset | pause and report |
| `unknown` | the provider did not say | pause and report |

Each provider maps its own typed field to a window. Where a provider gives a window length (Codex), one day is the boundary, defined once beside the enum. A provider that gives a reset time but no window type or length gets `unknown`. Nothing reads message text, and nothing derives a window from how long the wait is.

Only `session` is ever resumed automatically.

### D3 — Both Claude SDK paths apply one rule; reviews and rotations pause the run
Status: decided

Verified in the code: `SDKAgent._skip_unparseable` raises `RateLimitRejected` for every rejected event and both of its modes back off through the retry budget. `SDKExecutionSession._read_turn` checks `is_usage_limit` first. The two paths differ.

**Rejected events.** One function in `providers/sdk/rate_limit.py` takes a rejected `RateLimitInfo` and the current time and returns the exception to raise: `UsageLimitReached` when `is_usage_limit` holds, `RateLimitRejected` otherwise. `_read_turn` and `_skip_unparseable` both call it. `UsageLimitReached` is not a `ClaudeSDKError`, so the agent's retry loops do not catch it.

**The CLI's limit reply (both paths).** The CLI can report a used-up limit as an assistant reply whose typed `error` is `rate_limit` (`providers/sdk/api_error.py`). The CLI retries throttles itself, so this reply means it gave up. Today only `SDKAgent` checks for it; `_read_turn` does not, and fails the turn on the error result that follows. Both now apply one rule, a second function in `providers/sdk/rate_limit.py`: each path keeps the last *rejected* `RateLimitInfo` of the current call (the session already does, in `DispatchTurns.rate_limit_rejection`; an informational event never replaces it), and for this reply raises `UsageLimitReached` with that info's window and reset time, or window `unknown` and no reset time when there is none. The CLI's notice text is passed as `notice`, so the operator still sees it. `_read_turn` checks each top-level assistant reply before collecting it.

`api_error_from_reply` stays the one place that recognizes the reply: its `rate_limit` entry is unchanged, and each path hands the `ProviderRateLimitError` it returns to the new function, which builds the `UsageLimitReached`. Both one-shot modes set the agent `failed` before a `UsageLimitReached` leaves them, as the reply path does today.

**The session's second trigger stays.** `_read_turn` also raises `UsageLimitReached` when an error result follows a rejected event, whatever the reset time. That is session-only; the one-shot path raises on the rejected event itself, so it has no such case. One correction to it: `DispatchTurns.rate_limit_rejection` is cleared at the start of each pass of `_read_turn_with_retry`. Today a rejection from an earlier, retried pass stays set, so a dispatch that was throttled and later stops at the run's budget raises `UsageLimitReached` with an old reset time in place of `BudgetExhaustedError`.

**The interrupt drain.** `_interrupt_and_drain` reads with `_read_turn(accept_error=True)`. The reply check does not run on that read: a stalled turn stays a stall.

**Windows.** `five_hour` is `session`; `seven_day`, `seven_day_opus` and `seven_day_sonnet` are `weekly`; `overage` is `overage`; a missing or unrecognized type is `unknown`, logged at WARNING with its raw value.

**Stamps.** The pipeline review action and the compact action add `usage_limit_stamp(exc)` to their failed results, as dispatch and summary do, so a limit during a review or a rotation pauses the run. The recipe review stages that catch `ProviderError` and record a harness failure (the reviewer and comb stages in `recipes/recipe_runner.py`, the dedupe stage in `recipes/dedupe_stage.py`) re-raise `UsageLimitReached` ahead of that clause, so it reaches the review action. It arrives there wrapped in `RecipePartAborted`, so the review action stamps in `_exception_result` (`pipeline/actions/review.py`), the one function every failure branch builds its result through, and not in a single `except` clause. The findings-addressed judge (`review/addressed/judge.py`) catches `Exception` and fails closed to UNKNOWN; it re-raises `UsageLimitReached` ahead of that clause too.

Out of scope: the compact action's prompt-only path (`_execute_prompt_only`, used when there is no session). It calls the SDK directly and reads no rate-limit events. A limit there fails the step as it does today.

**Metrology audit.** `metrology/audit.py` stops a campaign on `ProviderRateLimitError`. It catches `UsageLimitReached` in the same clause, so a usage limit still ends the audit as `RATE_LIMITED`.

The 300 s horizon and the throttle backoff are unchanged. `sq review` outside a pipeline keeps its exit code.

### D4 — Codex: check a failed turn against the rate-limit snapshot
Status: decided

`CodexAgent` keeps calling `turn.run()`. The SDK raises a failed turn as a bare `RuntimeError`, which the agent turns into `ProviderError("Codex turn failed: …")`. Before raising that, the agent now asks `providers/codex/limits.py` for the account's snapshot (`account/rateLimits/read`, bounded by `codex.account_timeout_s`) and reads its typed `rate_limit_reached_type`:

| `rate_limit_reached_type` | Raised |
|---|---|
| `rate_limit_reached`, either `workspace_*_usage_limit_reached` | `UsageLimitReached`, window and reset from the used-up window |
| either `workspace_*_credits_depleted` | `UsageLimitReached(credits, no reset)` |
| not set | `ProviderError("Codex turn failed: …")` as today |

The used-up window is the one at 100 percent (`primary` or `secondary`). Its type is `session` when `window_duration_mins` is one day or less, `weekly` when longer, `unknown` when absent. With no window at 100 the error has window `unknown` and no reset time.

The public `AsyncCodex` class has no method for this request. The read is `codex._client.request("account/rateLimits/read", None, response_model=GetAccountRateLimitsResponse)`, a private attribute, used in one function in `limits.py`. `GetAccountRateLimitsResponse` and `RateLimitReachedType` are imported from `openai_codex.generated.v2_all`; the package root does not export them. The snapshot read is the response's `rate_limits` field.

That function catches the failed-read set and nothing else: `TimeoutError` (the read's own bound), `CodexError` (the SDK's base error: a runtime without the request, a closed transport, an unmapped JSON-RPC code, a non-object response), `AttributeError` (the private attribute is gone) and pydantic's `ValidationError` (the response shape differs). For each it logs one WARNING and returns no snapshot, so the agent raises `ProviderError("Codex turn failed: …")` with the text unchanged. A closed transport is not handled further here: the next message's turn raises `TransportClosedError` itself and the agent drops the runtime as it does today.

Nothing is read after a successful turn, so Codex contributes no utilization to early pause (issue #416), as the slice plan entry says.

### D5 — OpenAI-compatible providers: a classifier chosen by profile
Status: decided

```python
@dataclass(frozen=True)
class HttpFailure:
    status_code: int
    error_code: str | None      # body error.code
    error_type: str | None      # body error.type
    headers: Mapping[str, str]
    body: Mapping[str, object] | None

class LimitClassifier(Protocol):
    # None: not a usage limit; the agent's existing mapping applies.
    def classify(self, failure: HttpFailure) -> UsageLimitReached | None: ...
```

Wiring:

- `LimitClassifierName` is a `StrEnum` in `providers/base.py`, beside `ProfileName`. This slice defines one value, `openrouter`.
- `ProviderProfile` gains `limit_classifier: str | None`, readable from `providers.toml`. `profiles.py` validates it against the enum only and fails loading with the valid names listed; it does not import the classifiers.
- The value reaches the provider through `profile_credentials`, in a key that is absent when the profile names no classifier, as the sandbox key is. The exact-dict test `test_profile_credentials_keys_and_values` therefore stays as it is. `providers/openai/provider.py` looks the name up in the registry in `providers/openai/limits.py` and passes the classifier to the agent's constructor. A profile with none passes `None` and nothing is classified.
- In `_respond` (`providers/openai/agent.py`) the classifier is asked for every `openai.APIStatusError`, subclasses included, ahead of the `AuthenticationError`, `PermissionDeniedError` and `RateLimitError` clauses. Those clauses sit before the generic `APIStatusError` clause today, so a call placed at that clause would never see a 401, 403 or 429. When the classifier returns `None` the existing clauses apply unchanged.

The built-in `openrouter` profile sets the field. Its rules, from OpenRouter's documentation:

| Signal | Result |
|---|---|
| 402 | `UsageLimitReached(credits, no reset)` |
| 403 with an ISO `resets_at` in the body | `UsageLimitReached(unknown, that reset time)` |
| anything else | `None` |

The slice plan requires each rule to be confirmed against a live response before it is relied on. The implementer produces each response with this machine's OpenRouter key: a 402 by requesting more output tokens than the balance covers, a 403 with a key that has a spending limit. A rule whose response cannot be produced is left out of the classifier and added to issue #416; the close-out says which.

### D6 — Latest Claude SDK utilization, kept in the process
Status: decided

`providers/sdk/usage_readings.py` holds the latest reading per SDK limit type: `utilization`, `resets_at`, `window`. One store per process, reached through a module-level accessor; tests reset it in a fixture. It is process-wide because the account is, and because `SDKAgent` instances are built inside the provider registry with no handle on the run. All access is on the event loop.

`_read_turn` and `_skip_unparseable` record every `RateLimitEvent`, informational or rejected, that carries both a utilization and a reset time. A reading whose reset time has passed is dropped when read.

### D7 — Early pause: Claude session window only, behind `pipeline.usage_pause_share`
Status: decided

New config key `pipeline.usage_pause_share`, registered in `CONFIG_KEYS` (`config/keys.py`) with no default: a fraction in (0, 1). Unset means no early pause.

The share is resolved once at run start, as `read_cost_cap` is: unset is checked first and means no early pause, and a set value is read with `get_open_unit_interval_config`, which fails the run start on a value outside (0, 1).

With the key set, the executor calls `usage_pause.check` before each top-level step, as the slice plan says ("before starting a step"), and only for a step `_step_sdk_candidate` names: one whose model, resolved through the usual cascade (the step, the CLI override, the pipeline's model, the config default), is statically known and on the SDK profile. That existing selector excludes pool references, review steps and steps for which no level of the cascade names a model, so none of those pause early. A step with no model of its own that inherits an SDK default is checked. `is_sdk_profile` is not called directly, because it is also true when there is no profile at all. A step on any other profile is never paused early: the readings are the Claude account's. Items of an `each` step and rounds of a loop are not checked in this slice: a limit inside them is caught by the reactive pause. If a `session` reading is above the share, the step does not start. The executor returns a paused step whose single action result carries the usage-limit metadata (D9) with the early flag, so the run pauses as a reactive limit pauses it. On resume the step starts over. The check runs before the slice 947 cost-cap check. The executor gets one small helper that builds the paused step result, as `_budget_exhausted_result` builds the failed one; the decision is in `usage_pause.py`.

Weekly and overage readings never pause early: stopping at 90 percent of a weekly window gives up a tenth of a week's allowance to save one step's partial work. Crossing the share on such a window logs one WARNING per run.

### D8 — `sq runs wait --resume-on-limit`
Status: decided

A flag, off by default, with no config key behind it: a run resumes by itself only when whoever waits on it says so on that command.

The command computes one deadline from `--timeout` when it starts (none when the flag is absent). Every `wait_for_run` call in the loop gets the seconds left to that deadline as its timeout, never the full value again.

When the wait sees the run paused, `limit_resume.decide(state, now, deadline)` returns a resume time or a decline with a reason. It resumes only when all hold:

- the pause's checkpoint kind is `usage_limit`;
- the window is `session`;
- a reset time is recorded;
- the run records a working directory;
- the reset time plus the margin falls before the deadline, when there is one;
- this wait has not already resumed the run for a reset time at or after this one.

A decline ends the wait as today (exit 3, the status panel or JSON), plus one stderr line with the reason.

On a resume decision the wait sleeps until the reset time plus a fixed margin (60 s, a named constant in `limit_resume.py`), re-reading state at the normal poll interval. If the state stops being that same pause, it goes back to plain waiting. At the resume time it starts `sq run --resume <run_id>` as a child process in the run's working directory. The `sq` executable is found by a small lookup in `cli/commands/runs.py` that returns `None` when there is none: the `sq` beside the running interpreter (`Path(sys.executable).parent`), so the child is the same install as the wait, else `shutil.which`. The benchmark's `resolve_sq_path` is not reused: it raises a benchmark error and belongs to another layer. The child starts in a new session (`start_new_session=True`), so a Ctrl-C on the wait does not reach it, and with `stdin=subprocess.DEVNULL`: with the wait's terminal as stdin the child would count as interactive, and a checkpoint would block on a prompt nobody answers. Its stdout and stderr are both the wait's own stderr, handed over directly and not through a pipe, so `--json` output stays one document and the child does not depend on the wait staying alive. If `sq` is not found or the spawn raises `OSError`, the wait logs a WARNING and exits 3 with the reason on stderr, and no resume is counted. The wait then holds in its own loop, polling run state and the child (`Popen.poll()`) at the normal poll interval, until the state shows `running` or the child exits. It does not call `wait_for_run` during the hold: paused is a terminal status there, so a state the child has not yet updated would end the wait at once. A child that neither exits nor sets `running` is bounded only by `--timeout`. A state read that fails during the sleep or the hold ends the wait as it does in `wait_for_run`: exit 5 for a missing run, exit 6 for an unreadable state. A child that exits while the run is still paused on that same limit ends the wait with exit 3 and the child's exit code on stderr. Otherwise the normal wait continues, and a later limit pause goes through the same decision.

The resume is injected into `limit_resume` as a callable; the CLI supplies the child-process one, tests supply a fake. `--timeout` bounds the whole command; on timeout the wait exits 4 and a started child keeps running.

Exit codes are unchanged. With the flag and `--json`, the outcome document gains `auto_resumes`; without the flag the document is as it was.

Rejected: resuming in-process (the wait is a synchronous state reader; hosting a pipeline in it mixes two commands).

### D9 — What a limit pause records
Status: decided

`usage_limit_stamp` writes, beside `failure_kind` and `usage_limit_resets_at`:

- `usage_limit_window`: the `LimitWindow` value
- `usage_limit_type`: the provider's label, when it gave one
- `usage_limit_early`: `true` on an early pause, `false` on a reactive one
- `usage_limit_utilization`: only on an early pause

The key names are constants in `pipeline/failure_kind.py`. `checkpoint_document` adds `limit_window`, `limit_early` and `utilization` to the `checkpoint` object, so `sq runs wait --json` and `sq runs list --json` show them.

`_display_recovery` (`cli/commands/run.py`) prints only the resume command today. For a usage-limit pause it gains one line ahead of that, naming the window and the reset time in local time, and for a `session` window naming `sq runs wait <id> --resume-on-limit`.

### D10 — Project Manager ruling on a parent conflict (20261212)
Status: decided

The first revision applied the CLI `rate_limit` reply rule to the one-shot path only, which conflicted with `project-documents/user/architecture/900-slices.maintenance-and-refactoring.md` ("make both SDK paths behave the same"). The Project Manager ruled on 20261212 that the design changes to agree with the parent: the session path (`_read_turn`) applies the same reply rule as the one-shot path, with a session-path test (D3), and the OpenAI-compatible classifier call goes before the 401, 403 and 429 `except` clauses so the OpenRouter 403 rule can fire, with an agent-level test (D5).

## Implementation Details

### Migration Plan

- `UsageLimitReached` moves to `providers/errors.py`; `providers/sdk/rate_limit.py` keeps the SDK rule and mapping. Importers to update: `pipeline/failure_kind.py`, `pipeline/sdk_session.py`, `tests/pipeline/test_sdk_session.py` and `tests/pipeline/actions/test_dispatch_session.py`. Each place that builds the error passes `window=`.
- Existing #248 tests for the session path keep their assertions. Besides the import and constructor changes, the nine `MagicMock(spec=AssistantMessage)` replies in `tests/pipeline/test_sdk_session.py` set `error = None`: the spec'd mock otherwise exposes a truthy `error`, and the new reply check in `_read_turn` would read every one as an API error.
- Two tests in `tests/providers/sdk/test_api_error_reply.py` pin the old CLI-reply behavior and are updated to expect `UsageLimitReached` in place of `ProviderRateLimitError`: `test_usage_limit_reply_raises_with_the_cli_notice` and `test_client_mode_raises_so_no_recovery_turn_follows`. Their other assertions stay, the CLI notice in the message included (D1's `notice`).

### API Contracts

- `sq runs wait <run_id> [--timeout S] [--json] [--resume-on-limit]`
- Config key `pipeline.usage_pause_share` (float in (0, 1); unset disables).
- `providers.toml`: `limit_classifier = "<name>"` on a profile.
- Outcome document `checkpoint` additions: `limit_window`, `limit_early`, `utilization`; top level with the flag: `auto_resumes`.

## Integration Points

### Provides to Other Slices

- `UsageLimitReached` and `LimitWindow` as the one way a provider reports a used-up limit.
- `LimitClassifier` and its registry: the classifiers deferred in issue #416 each add one `LimitClassifierName` member, one class and one registry entry.

### Consumes from Other Slices

- The #248 pause path, unchanged in shape.
- The parent-conflict pause before a loop round (`pipeline/executor.py`) as the pattern for a paused result returned before work starts. Slice 947's pre-step cost-cap result is a failure, not a pause.
- Benchmark and replay (`benchmark/bench_runner.py`, `replay/outcome.py`) already read `usage_limit` as "the harness could not run" and need no code change. Their results do change: a Codex, OpenRouter or review-step limit was a provider error before and now counts as a harness outcome, which stops a benchmark early as a Claude limit already does.

## Success Criteria

### Functional Requirements

- [ ] A rejected SDK limit resetting beyond the horizon raises `UsageLimitReached` from the one-shot path, in query mode and in client mode, without a backoff sleep.
- [ ] The CLI's `rate_limit` reply raises `UsageLimitReached` from the one-shot path and from the session path.
- [ ] A pipeline review step, a recipe review stage or a rotation that hits a usage limit pauses the run with the reset time and window recorded.
- [ ] A Codex turn that fails while the snapshot reports a reached limit pauses the run with the used-up window and its reset time.
- [ ] Each OpenRouter rule that was confirmed live pauses the run; a 429 is raised as before.
- [ ] With `pipeline.usage_pause_share` set and a session reading above it, the next top-level Claude SDK step does not start and the run pauses with `limit_early: true`.
- [ ] With the key unset, nothing is paused early.
- [ ] `sq runs wait <id> --resume-on-limit` on a session-window pause waits past the reset, resumes the run, and exits with the resumed run's outcome.
- [ ] The same command on a weekly, overage, credits or unknown pause exits 3 without resuming and says why.
- [ ] Without the flag, `sq runs wait` exits and prints as before, apart from the three new `checkpoint` fields.

### Technical Requirements

- [ ] No classifier or mapping matches on message text.
- [ ] `providers/errors.py`, `providers/profiles.py` and the OpenAI and Codex providers do not import `claude_agent_sdk`; `profiles.py` does not import `providers/openai`.
- [ ] Every new failure path (Codex limits read failed, unknown SDK limit type, unparseable OpenRouter `resets_at`, resume child failed to start, resume child exited early) logs at WARNING or above, and a test asserts the log for each.
- [ ] The Codex test fake gains the limits request and the two limit types; existing Codex agent tests pass unchanged.
- [ ] `tests/providers/codex/test_sdk_surface.py` pins `AsyncCodex._client`, its `request`, `RateLimitReachedType` and `GetAccountRateLimitsResponse`.
- [ ] `ruff format`, `ruff check` and `pyright` clean; tests for `providers`, `pipeline`, `metrology` and `cli` pass.
- [ ] `docs/COMMANDS.md` documents the flag; `docs/PIPELINES.md` documents the key, the window types and which pauses resume by themselves; CHANGELOG has an entry.

### Integration Requirements

- [ ] A run paused by an earlier squadron version loads, shows `limit_window: null` (not recorded), and resumes with a plain `sq run --resume`. `--resume-on-limit` declines it: only a recorded `session` window resumes.
- [ ] `sq runs list --json` shows the new checkpoint fields for a limit pause.

### Verification Walkthrough

New in this slice: the `--resume-on-limit` flag, the `pipeline.usage_pause_share` key and the `limit_*` fields. The other commands exist today.

1. **Limit rules (no account needed).**
   ```
   uv run pytest tests/providers tests/pipeline tests/cli tests/metrology -q
   ```
   Expect all four suites to pass; the SDK, Codex, OpenRouter, early-pause and limit-resume tests are in them. The limit-resume tests drive the wait loop with a fake clock and a fake resume, and are the proof of the resume logic when steps 3 and 4 cannot be reached.

2. **Early pause, forced with a low share.** In a scratch project on a Claude subscription:
   ```
   sq config set pipeline.usage_pause_share 0.01 --project
   sq run <a pipeline with two or more steps> <its params>
   ```
   The SDK reports utilization only when its limit status changes, so a run may get no reading. If the run completes, say so and skip steps 3 and 4. If it pauses, expect the pause line to name the `five_hour` window and its reset time, then:
   ```
   sq runs wait <run_id> --json
   ```
   Expect exit 3 and `checkpoint.kind: "usage_limit"`, `limit_window: "session"`, `limit_early: true`, a `utilization` and a `resets_at`. Unset the key.

3. **Auto-resume declined for a long window.** In the paused run's state file (in the directory `StateManager().runs_dir` reports), change the paused action's `usage_limit_window` to `weekly`, then:
   ```
   sq runs wait <run_id> --resume-on-limit
   ```
   Expect exit 3 at once and a stderr line saying a weekly window is not resumed automatically.

4. **Auto-resume on a session window.** The real reset is hours away, so set the wait by hand: in the same state file change `usage_limit_window` back to `session` and `usage_limit_resets_at` to one minute from now (Unix seconds), then:
   ```
   sq runs wait <run_id> --resume-on-limit --json
   ```
   Expect about two minutes of waiting, the resumed run's output on stderr, and one JSON document on stdout with the run's outcome and `auto_resumes: 1`. The account was never actually limited, so the resumed run proceeds.

5. **OpenRouter rules, live.** Produce the 402 and the 403 as D5 describes and confirm each pauses a one-step run with the documented window. Record any rule that could not be produced in issue #416.

### Test Cases

- SDK event `rejected`, reset 4 minutes out: throttle backoff, not a usage limit (unchanged).
- SDK event `rejected`, reset 2 hours out, query mode: `UsageLimitReached` on the first event, zero backoff sleeps.
- SDK event `rejected`, reset 2 hours out, client mode: `UsageLimitReached`, zero backoff sleeps.
- SDK event `rejected` with no reset time: throttle path, as today.
- Session path, error result after a rejected event with no reset time: `UsageLimitReached`, as the existing test pins.
- Session path, CLI `rate_limit` reply then an error result, no rejected event before it: `UsageLimitReached`, not `ProviderAPIError`.
- Recipe review whose reviewer, comb or dedupe stage raises `UsageLimitReached`: the run pauses, and no harness-failure stage is recorded.
- CLI `rate_limit` reply after a rejected `five_hour` event: `UsageLimitReached(session)` with that event's reset time, and the CLI's notice in the message.
- CLI `rate_limit` reply after a rejected `five_hour` event and then an informational `seven_day` event: still `UsageLimitReached(session)`.
- One-shot path, query mode and client mode, after a `UsageLimitReached`: the agent state is `failed`.
- CLI `rate_limit` reply with no event seen: `UsageLimitReached(unknown, no reset)`.
- SDK limit type not in the map: window `unknown`, one WARNING with the raw value.
- Metrology audit whose provider raises `UsageLimitReached`: result is `RATE_LIMITED`.
- Compact action whose rotation raises `UsageLimitReached`: the result carries the usage-limit stamp and the run pauses.
- SDK event with a utilization and no reset time: not recorded, no early pause.
- SDK event `allowed_warning` with no utilization: not recorded.
- Reading whose reset time has passed: dropped, no early pause.
- Session reading exactly at the share: no pause.
- Session reading above the share, next step on an OpenRouter profile: the step runs.
- Weekly reading above the share: no pause, one WARNING for the run.
- `pipeline.usage_pause_share` of 0, 1 or a non-number: error at run start naming the key.
- `sq config set pipeline.usage_pause_share 0.9`: accepted, and reads back.
- Session reading above the share, next step is a review, a pool reference or has no model at any cascade level: the step runs.
- Session reading above the share, next step has no model of its own and inherits an SDK default: the run pauses.
- Session dispatch throttled on a rejected event, retried, then stopped at the run's budget: `BudgetExhaustedError`, not `UsageLimitReached`.
- Recipe review part aborted by `UsageLimitReached`: the review action's result carries the usage-limit stamp.
- Findings-addressed judge whose review call raises `UsageLimitReached`: it propagates; no UNKNOWN verdict is recorded.
- Session reading above the share inside an `each` step or a loop: the next item or round runs.
- Codex failed turn, snapshot `rate_limit_reached`, one window at 100 percent: that window's type and reset time.
- Codex failed turn, snapshot `rate_limit_reached`, no window at 100 percent: window `unknown`, no reset time.
- Codex failed turn, snapshot `workspace_owner_credits_depleted`: `UsageLimitReached(credits, no reset)`.
- Codex failed turn, snapshot with no reached type: `ProviderError("Codex turn failed: …")`, as today.
- Codex failed turn and the limits read raises each of `TimeoutError`, `CodexRpcError`, `TransportClosedError`, a bare `JsonRpcError`, `AttributeError`, `ValidationError`: `ProviderError("Codex turn failed: …")` as today, one WARNING.
- Codex successful turn: no limits request is sent.
- OpenAI-compatible 429 on any profile: `ProviderAPIError` with status 429 (existing test, unchanged).
- OpenRouter 403 with `resets_at`: window `unknown`, that reset time.
- Agent on the `openrouter` profile whose call raises `openai.PermissionDeniedError` (403) with `resets_at`: `handle_message` raises `UsageLimitReached`, not `ProviderAuthError`.
- OpenRouter 403 with an unparseable `resets_at`: classifier returns `None`, one WARNING, stays an auth error.
- OpenRouter 403 with no `resets_at`: stays an auth error, no warning.
- Profile naming an unregistered classifier: profile loading fails and lists the valid names.
- Error body that is not a mapping: `HttpFailure.body` is `None`, classifier returns `None`.
- `--resume-on-limit`, pause kind `agent_question`: exit 3, not resumed.
- `--resume-on-limit`, reset time plus margin already past: resumes at once, with no sleep.
- `--resume-on-limit`, reset time after the `--timeout` deadline: exit 3 at once with that reason.
- `--resume-on-limit`, someone resumes the run by hand during the sleep: no second resume; the wait follows the running run.
- `--resume-on-limit`, resumed run pauses again with the same reset time: exit 3, not resumed again.
- `--resume-on-limit`, child exits non-zero with the run still paused: exit 3, child's exit code on stderr.
- `--resume-on-limit`, `--timeout` expires after the child started: exit 4, the child is still running.
- `--resume-on-limit --timeout 600`, resume at 400 s: the `wait_for_run` call after the resume gets a timeout of about 200 s.
- `--resume-on-limit`, state still reads paused just after the child starts: the wait holds, then follows the run once it shows `running`.
- Usage-limit pause on a `session` window: `sq run` prints the window, the reset time and the `--resume-on-limit` command before the resume line.
- `--resume-on-limit`, the child is started with stdin set to `DEVNULL`.
- `--resume-on-limit`, the state file becomes unreadable during the sleep: exit 6.
- `--resume-on-limit`, `sq` not found or the spawn raises `OSError`: exit 3 with the reason, one WARNING, `auto_resumes` is 0.
- `--resume-on-limit`, run has no recorded working directory: exit 3 with that reason.
- `--json` with a resume: stdout holds exactly one JSON document.
- `--json` without the flag: no `auto_resumes` key.
- Reactive limit pause: `limit_early` is `false` and `utilization` is null.
- State file from before this slice with a usage-limit pause: `limit_window` is null, and `--resume-on-limit` exits 3.

## Risk Assessment

### Technical Risks

- **The Codex limits read uses a private SDK attribute.** An SDK release can rename it.
- **The OpenRouter rules are documented, not yet observed.**
- **A resume that starts too early.** A provider that still rejects just after its stated reset would pause the run again.

### Mitigation Strategies

- A broken Codex read costs only the classification: the turn fails as it does today, with a WARNING.
- A rule ships only after a live response confirms it (D5). A classifier runs only on a status error, so a wrong rule cannot fail a healthy call.
- The 60 s margin, and the rule that one wait never resumes twice for the same reset time.

## Implementation Notes

### Development Approach

Suggested order, each step leaving the suite green:

1. Move `UsageLimitReached`, add `LimitWindow`, the new stamp keys and the outcome fields (D1, D2, D9).
2. SDK rule shared by both paths, the CLI limit reply, review and compact stamps, the audit clause (D3).
3. SDK usage readings (D6).
4. Config key and early-pause check (D7).
5. Codex limits read and mapping; raise the `openai-codex` floor (D4).
6. Classifier protocol, registry, profile field, OpenRouter classifier and its live checks (D5).
7. `limit_resume` and the `--resume-on-limit` flag (D8).
8. Docs, CHANGELOG, walkthrough.

Tests use fake clocks and an injected resume callable; no test sleeps or starts a real child run.

### Special Considerations

- The WARNING for an unparseable OpenRouter `resets_at` logs the status and error code only. Response bodies and headers can carry account details.
- `providers/openai/agent.py` is already 779 lines; the classifier call is one function there and the rest lives in `providers/openai/limits.py`.
