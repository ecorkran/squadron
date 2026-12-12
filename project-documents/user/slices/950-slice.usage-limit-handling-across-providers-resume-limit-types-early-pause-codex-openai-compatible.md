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
turns: 28
promptTokens: 1594396
cachedTokens: 1454426
cacheWriteTokens: 139936
completionTokens: 33655
durationSeconds: 338.5
costUsd: 3.876982
usageRounds: 1
pricedRounds: 1
usageByModel:
  claude-fable-5-2:
    rounds: 1
    costUsd: 3.8769822
    completionTokens: 33655
---

# Slice Design: usage-limit-handling-across-providers-resume-limit-types-early-pause-codex-openai-compatible

## Overview

A used-up usage limit is the one provider failure that waiting fixes. Squadron handles it in one place today: the pipeline's persistent Claude SDK session raises `UsageLimitReached` when a rejected limit resets more than 5 minutes out, and the run pauses at that step with the reset time recorded (issue #248). Everything else treats the limit as an ordinary failure:

- The one-shot SDK path (`SDKAgent`, used by reviews and single dispatches) backs off up to 10 times, about 6 minutes, then raises `ProviderRateLimitError`. A pipeline review step does not stamp the failure, so the run ends failed.
- Codex maps every failed turn to "Codex turn failed" or "server busy".
- OpenAI-compatible providers map every 429 to `ProviderAPIError`, and a credit or budget failure to an auth or API error.
- A paused run waits for a person. Run 424 (20261114) stopped mid-implement on a five-hour limit and sat until someone resumed it.

This slice makes every provider report a usage limit as the same typed error with a window type and a reset time, pauses the run on it from every path, lets `sq runs wait` resume a run after a session-length window resets, and can pause before a step when a session window is nearly used up.

## Value

- An unattended run that hits a five-hour limit continues by itself after the reset when its caller asked for that. Nothing is lost and nobody has to notice.
- A weekly, overage or credit limit pauses the run with its type in the outcome document, so the caller knows the wait is long and that a person decides.
- A review or Codex dispatch that hits a limit pauses the run instead of failing it. The step reruns on resume.
- With a threshold configured, a run stops between steps and not in the middle of one, so no half-finished implement dispatch is left in the tree.

## Technical Scope

Included:

1. One provider-neutral usage-limit error and window type (D1, D2).
2. Both Claude SDK paths raise it by the same rule; the review action stamps it so the run pauses (D3).
3. Codex: typed turn errors, and limit windows read from the runtime (D4).
4. OpenAI-compatible providers: a limit classifier per provider, selected by profile (D5).
5. A per-process ledger of the latest utilization per provider and window (D6).
6. Early pause before a step, behind a config key with no default (D7).
7. `sq runs wait --resume-on-limit` (D8).
8. Window type, utilization and the early flag in step metadata and the run outcome document (D9).

Excluded:

- Any switch to another provider or model on a limit. This slice adds no switching mechanism. A limit pauses; what runs next is a person's explicit choice.
- Changes to the 2–60 s throttle backoff or its retry budget.
- Cost caps (slice 947).
- Reading OpenRouter budgets ahead of time through `GET /api/v1/key`. Early pause covers the Claude SDK and Codex, which report utilization on their own.
- Parsing a wait out of error message text (Kimi puts it there). No classifier matches message text.
- A background or daemon resumer. Resume happens only inside a `sq runs wait --resume-on-limit` process someone started.

## Dependencies

### Prerequisites

- The #248 pause (standing fixes): `UsageLimitReached`, `FailureKind.USAGE_LIMIT`, `pauses_run`, `CheckpointKind.USAGE_LIMIT`, `usage_limit_resets_at`.
- `claude-agent-sdk` 0.2.179: `RateLimitInfo` with `rate_limit_type`, `resets_at`, `utilization`.
- `openai-codex` 0.160.0: `TurnError.codex_error_info`, `CodexErrorInfoValue`, the `account/rateLimits/read` request and `RateLimitSnapshot`.

### Interfaces Required

- `RunState.working_directory` (issue #303): the directory a resume runs in.
- `wait_for_run` and `WAIT_EXIT_CODES` in `pipeline/run_wait.py`.
- `ProviderProfile` and `providers.toml` loading in `providers/profiles.py`.
- `get_config` for an optional key, as `pipeline.max_cost_usd` is read today.

## Architecture

### Component Structure

| Component | Location | Role |
|---|---|---|
| `LimitWindow`, `UsageLimitReached` | `providers/errors.py` | The neutral error every provider raises (moved from `providers/sdk/rate_limit.py`) |
| `UsageLedger`, `LimitReading` | `providers/usage_ledger.py` (new) | Latest utilization per provider profile and window |
| SDK limit rule | `providers/sdk/rate_limit.py` | One function both SDK paths call for a rejected event; maps SDK limit types to `LimitWindow` |
| Codex turn collection | `providers/codex/turn_result.py` (new) | Collects a turn's stream and keeps the typed `TurnError` |
| Codex limits | `providers/codex/limits.py` (new) | Reads `RateLimitSnapshot`, maps windows, builds `UsageLimitReached` |
| `LimitClassifier` protocol and classifiers | `providers/openai/limits/` (new: `protocol.py`, one file per provider, `registry.py`) | Turn an HTTP status error into a typed limit error |
| Early-pause check | `pipeline/usage_pause.py` (new) | Reads the threshold and the ledger, decides whether to pause before a step |
| Limit resume | `pipeline/limit_resume.py` (new) | Decides whether a paused run may be resumed and when; drives the wait-resume loop |
| `--resume-on-limit` | `cli/commands/runs.py` | Flag on `sq runs wait`; supplies the child-process resume |

### Data Flow

Reactive pause (all providers):

```
provider signal ──> provider's limit rule ──> UsageLimitReached(window, limit_type, resets_at)
   └─> action catches ProviderError ──> usage_limit_stamp ──> step PAUSED ──> run paused
```

Utilization and early pause:

```
SDK RateLimitEvent / Codex RateLimitSnapshot ──> UsageLedger.record(profile, reading)
executor, before a step or batch item ──> usage_pause.check(ledger, now)
   └─> session window at or above threshold ──> step PAUSED (never started), early flag set
```

Auto-resume:

```
sq runs wait <id> --resume-on-limit
  wait_for_run ──> PAUSED ──> limit_resume.decide(state, now)
     ├─ decline (not a limit, long window, no reset time, ...) ──> exit 3 as today, reason on stderr
     └─ resume at T ──> sleep to T (re-reading state) ──> child `sq run --resume <id>` ──> wait_for_run again
```

### State Management

- The ledger is in memory, one per process, and is not persisted. A resumed run starts with an empty ledger and fills it from the first events it receives.
- What a pause needs later is in the paused step's action metadata: failure kind, reset time, window, utilization, early flag. `sq runs wait` reads only run state.
- No run-state schema change: the new values are metadata keys beside `usage_limit_resets_at`.

## Technical Decisions

### D1 — One usage-limit error, owned by `providers/errors.py`
Status: decided

`UsageLimitReached` moves from `providers/sdk/rate_limit.py` to `providers/errors.py`, so Codex and the OpenAI-compatible agent can raise it without importing `claude_agent_sdk`. Importers (`pipeline/failure_kind.py`, `pipeline/sdk_session.py`) change their import; no re-export is left behind.

It gains a `window: LimitWindow` attribute. `limit_type` stays as the provider's own label (for example the SDK's limit type or a Codex limit id), kept for the message and the logs only. `resets_at` stays Unix seconds or `None`. The SDK-specific `from_info` constructor moves out of the class into `providers/sdk/rate_limit.py` as a function.

Rejected: a separate error class per provider. Every consumer wants the same three facts.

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

Each provider maps its own typed field to a window. Where a provider gives a window length, one day is the boundary, defined once as a constant beside the enum. Where a provider gives a reset time but neither a label nor a length (OpenRouter's 403), the same boundary is applied to the wait: one day or less is `session`, more is `weekly`. No mapping reads message text.

Only `session` is ever resumed automatically. The type decides, not the length of the wait, so a weekly window that happens to reset in an hour still reports to a person.

### D3 — Both Claude SDK paths apply one rule, and reviews pause the run
Status: decided

Verified in the code: `SDKAgent._skip_unparseable` raises `RateLimitRejected` for every rejected event, and its query and client modes back off through the full retry budget before raising `ProviderRateLimitError`. `SDKExecutionSession._read_turn` checks `is_usage_limit` first. The two paths differ.

One function in `providers/sdk/rate_limit.py` takes a rejected `RateLimitInfo` and the current time and returns the exception to raise: `UsageLimitReached` when `is_usage_limit` holds, `RateLimitRejected` otherwise. Both paths call it. `SDKAgent` lets `UsageLimitReached` pass through its retry loops untouched (it is a `ProviderError`, not a `ClaudeSDKError`, so the existing `except` clauses already do not catch it; a test pins this).

SDK limit types map to windows in the same module: `five_hour` is `session`; `seven_day`, `seven_day_opus` and `seven_day_sonnet` are `weekly`; `overage` is `overage`; a missing or unrecognized type is `unknown` and is logged at WARNING with its raw value.

The pipeline review action adds `usage_limit_stamp(exc)` to its failed result, as dispatch and summary already do, so a limit during a review pauses the run. `sq review` outside a pipeline keeps its exit code; its error line already carries the reset time from the exception message.

The 300 s horizon and the throttle backoff are unchanged.

### D4 — Codex: keep the typed turn error, read windows by request
Status: decided

The SDK's `turn.run()` raises a bare `RuntimeError(message)` for a failed turn and drops `TurnError.codex_error_info`. `CodexAgent` stops calling `run()` and collects `turn.stream()` itself in `providers/codex/turn_result.py`: completed items, the last token usage and the `TurnCompletedNotification`, which is what the SDK's private collector does. A failed turn is then raised from its typed error:

| `codex_error_info` | Raised |
|---|---|
| `usageLimitExceeded` | `UsageLimitReached`, window and reset from the snapshot (below) |
| `rateLimitExceeded`, snapshot shows a used-up window | `UsageLimitReached`, same |
| `rateLimitExceeded`, no used-up window | `ProviderRateLimitError` (a throttle) |
| anything else, or none | `ProviderError("Codex turn failed: …")` as today |

The slice plan said both codes map to `UsageLimitReached`. A rate-limit code with no used-up window has nothing to wait for, so it is a throttle; the plan entry is edited to match.

Windows come from the `account/rateLimits/read` request (`GetAccountRateLimitsResponse.rate_limits`), bounded by `codex.account_timeout_s`. The agent reads it after every turn, successful or failed, and records `primary` and `secondary` in the ledger (D6): utilization is `used_percent / 100`, the window is `session` when `window_duration_mins` is one day or less, `weekly` when longer, `unknown` when absent. The `account/rateLimits/updated` notification is not consumed: it arrives on the SDK's global queue, which only has a blocking read.

For a limit error, the used-up window is the one at 100 percent; with both at 100, the one that resets later, since the wait ends only then. With no window at 100, or when the read fails, the error is raised with window `unknown` and no reset time. A failed read is logged at WARNING and never changes a successful turn's result.

If the installed SDK offers no public way to send that request, the agent uses the client's generic `request` method with the generated response model.

### D5 — OpenAI-compatible providers: one classifier per provider, chosen by profile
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
    def classify(self, failure: HttpFailure) -> ProviderError | None: ...
```

`None` means "not a limit I recognize"; the agent's existing mapping then applies unchanged. `ProviderProfile` gains `limit_classifier: str | None`, a `LimitClassifierName` value, also readable from `providers.toml`. A name that is not registered fails profile loading with the valid names listed. The built-in `openrouter` profile sets it. Kimi and MiniMax are user profiles, so their users set the field. The agent builds one `HttpFailure` from `openai.APIStatusError` before its existing `except` ladder decides, and asks the profile's classifier first.

A profile with no classifier gets the `openai` classifier, which changes one thing: a 429 becomes `ProviderRateLimitError` instead of `ProviderAPIError(status_code=429)`. No code reads that status code today.

| Classifier | Signal | Result |
|---|---|---|
| `openai` (default) | 429 | `ProviderRateLimitError` |
| `openrouter` | 429 | `ProviderRateLimitError`; `Retry-After` seconds in the message when present |
| `openrouter` | 402 | `UsageLimitReached(credits, no reset)` |
| `openrouter` | 403 with an ISO `resets_at` in the body | `UsageLimitReached`, window from the wait (D2) |
| `openrouter` | 403 without `resets_at` | `None` (stays an auth error) |
| `kimi` | type `rate_limit_reached_error` | `ProviderRateLimitError` |
| `kimi` | type `exceeded_current_quota_error` | `UsageLimitReached(credits, no reset)` |
| `minimax` | error code 2056 | `UsageLimitReached(unknown, no reset)` |

Each rule comes from the provider's primary documentation, and each test fixture is the documented response body, named as documented. When a classifier's profile gets a 402, 403 or 429 it returns `None` for, the agent logs one WARNING with the status, error code and error type (no body text, no headers), so an undocumented shape shows up in a log and can become a fixture.

Live confirmation: OpenRouter's 429 shape is checked when the work reaches implementation, using the key this machine has. Kimi and MiniMax have no profile on this machine; their classifiers are confirmed when a user with those accounts hits a limit. If MiniMax turns out to send 2056 inside an HTTP 200 body, no status error is raised and its classifier never runs; that is recorded as an issue then, not worked around here.

Rejected: one classifier with per-provider branches (grows with every provider), and matching on the base URL (a proxy or a renamed profile breaks it).

### D6 — A per-process ledger of the latest utilization
Status: decided

`UsageLedger` maps `(profile name, LimitWindow)` to the latest `LimitReading(utilization, resets_at, limit_type, observed_at)`. One instance per process, reached through a module-level accessor in `providers/usage_ledger.py`; tests build their own or reset it in a fixture.

It is process-wide because the thing it describes is account-wide, and because agents are built deep inside the provider registry with no handle on the run. All writes and reads happen on the event loop; nothing crosses a thread.

Writers: both SDK paths record every `RateLimitEvent` that carries a `utilization` (informational and rejected), under the `sdk` profile; an event without one is not recorded. Codex records per D4 under its profile. Reading the ledger drops a reading whose `resets_at` has passed.

Rejected: passing a ledger through `AgentConfig` (touches every provider and call site for one consumer), and persisting readings in run state (they go stale between processes, and a stale high reading would pause a run that has room).

### D7 — Early pause: session windows only, behind `pipeline.usage_pause_share`
Status: decided

New config key `pipeline.usage_pause_share`: a fraction in (0, 1). Unset means no early pause; there is no default. A value outside the range is an error at run start.

With the key set, the executor asks `usage_pause.check` before each top-level step and before each item of an `each` step. If any `session` reading in the ledger is at or above the share, the step does not start. The executor returns a paused step whose single action result carries the usage-limit metadata (D9) with the early flag, so the run pauses exactly as a reactive limit pauses it and the step runs from its start on resume.

Weekly and overage readings never pause early. Stopping at 90 percent of a weekly window gives up a tenth of a week's allowance to save one step's partial work, and a resumed run would pause again one step later. Crossing the share on such a window logs one WARNING per run naming the window and its utilization.

The check does not work out which providers the next step calls. It considers every provider this process has called. A run that mixes providers can therefore pause before a step that would not have touched the nearly-used account; with the reset at most a day out and auto-resume available, that is accepted over inspecting step configuration.

### D8 — `sq runs wait --resume-on-limit`
Status: decided

A flag, off by default, with no config key behind it: a run resumes by itself only when the person or agent waiting on it says so on that command.

When the wait sees the run paused, `limit_resume.decide` returns either a resume time or a decline with a reason. It resumes only when all hold:

- the pause's checkpoint kind is `usage_limit`;
- the window is `session`;
- a reset time is recorded;
- the run records a working directory;
- the reset time plus the margin falls inside what is left of `--timeout`, when one is given;
- this wait has not already resumed the run for a reset time at or after this one.

A decline ends the wait exactly as today (exit 3, the status panel or JSON), plus one stderr line with the reason. An early pause and a reactive pause are treated alike.

On a resume decision the wait sleeps until the reset time plus a fixed margin (60 s, a named constant in `limit_resume.py`), re-reading state at the normal poll interval. If the state stops being that same pause (someone resumed or changed the run), it goes back to plain waiting. At the resume time it starts `sq run --resume <run_id>` as a child process in the run's working directory, with the child's stdout sent to stderr so `--json` output stays one document. It then holds until run state shows `running` or the child exits. A child that exits while the run is still paused on that same limit ends the wait with exit 3 and the child's exit code on stderr. Otherwise the normal wait continues, and a later limit pause goes through the same decision.

The resume itself is injected into `limit_resume` as a callable; the CLI supplies the child-process one, tests supply a fake. `--timeout` still bounds the whole command; on timeout the wait exits 4 and a started child keeps running, like any run nobody is waiting on.

Exit codes are unchanged. With `--json`, the outcome document gains `auto_resumes` (how many times this wait resumed the run).

Rejected: resuming in-process (the wait is a synchronous state reader; hosting a pipeline in it mixes two commands), and a `pipeline.on_pause_command` recipe (it would resume every pause kind's run without the caller asking for limits specifically).

### D9 — What a limit pause records
Status: decided

`usage_limit_stamp` writes, beside `failure_kind` and `usage_limit_resets_at`:

- `usage_limit_window`: the `LimitWindow` value
- `usage_limit_type`: the provider's label, when it gave one
- `usage_limit_utilization`: only on an early pause
- `usage_limit_early`: `true` only on an early pause

The key names are constants in `pipeline/failure_kind.py`. `checkpoint_document` adds `limit_window`, `limit_early` and `utilization` to the `checkpoint` object, so `sq runs wait --json` and `sq runs list --json` show them. A pause recorded before this slice has no window; it reads as `unknown` and is never auto-resumed.

The pause line `sq run` prints names the window and the reset time, and for a `session` window names `sq runs wait <id> --resume-on-limit`.

## Implementation Details

### Migration Plan

- `UsageLimitReached` moves to `providers/errors.py`; `providers/sdk/rate_limit.py` keeps the SDK rule and mapping. Consumers to update: `pipeline/failure_kind.py`, `pipeline/sdk_session.py`, and their tests.
- Existing #248 tests for the session path must pass with only import and constructor changes; that is the check that behavior is preserved.

### API Contracts

- `sq runs wait <run_id> [--timeout S] [--json] [--resume-on-limit]`
- Config key `pipeline.usage_pause_share` (float in (0, 1); unset disables).
- `providers.toml`: `limit_classifier = "<name>"` on a profile.
- Outcome document `checkpoint` additions: `limit_window`, `limit_early`, `utilization`; top level: `auto_resumes`.

## Integration Points

### Provides to Other Slices

- `UsageLimitReached` and `LimitWindow` as the one way a provider reports a used-up limit.
- `LimitClassifier` and its registry: a new OpenAI-compatible provider adds one file and one registry entry.
- `UsageLedger` readings for any later consumer (a status display, a doctor check).

### Consumes from Other Slices

- The #248 pause path, unchanged in shape.
- Slice 947's pre-step cost-cap result as the pattern for a step that pauses before it starts.
- Issue #303's recorded working directory; a run without one is declined for auto-resume with that reason.

## Success Criteria

### Functional Requirements

- [ ] A rejected SDK limit resetting beyond the horizon raises `UsageLimitReached` from the one-shot path without spending the retry budget, as the session path does.
- [ ] A pipeline review step that hits a usage limit pauses the run with the reset time and window recorded.
- [ ] A Codex turn failing with `usageLimitExceeded` pauses the run with the window and reset time of the used-up window.
- [ ] OpenRouter 402 and 403-with-reset pause the run; OpenRouter, Kimi and default 429s raise `ProviderRateLimitError`.
- [ ] With `pipeline.usage_pause_share` set and a session reading at or above it, the next step does not start and the run pauses with `limit_early: true`.
- [ ] With the key unset, no step is ever paused early.
- [ ] `sq runs wait <id> --resume-on-limit` on a session-window pause waits past the reset, resumes the run, and exits with the resumed run's outcome.
- [ ] The same command on a weekly, overage, credits or unknown pause exits 3 without resuming and says why.
- [ ] Without the flag, `sq runs wait` behaves exactly as before.

### Technical Requirements

- [ ] No classifier or mapping matches on message text.
- [ ] `providers/errors.py` and the OpenAI and Codex providers do not import `claude_agent_sdk`.
- [ ] Every new failure path (limit read failed, unrecognized limit shape, unknown SDK limit type, resume child exited early) logs at WARNING or above, and a test asserts the log for each.
- [ ] `ruff format`, `ruff check` and `pyright` clean; tests for `providers`, `pipeline` and `cli` pass.
- [ ] `docs/COMMANDS.md` documents the flag; `docs/PIPELINES.md` documents the key, the window types and which pauses resume by themselves; CHANGELOG has an entry.

### Integration Requirements

- [ ] A run paused by an earlier squadron version loads, shows `limit_window: unknown`, and resumes with a plain `sq run --resume`.
- [ ] `sq runs list --json` shows the new checkpoint fields for a limit pause.

### Verification Walkthrough

None of the commands below exist before this slice except `sq runs wait` without the new flag.

1. **Classifiers and mappings (no account needed).**
   ```
   uv run pytest tests/providers -k "limit" -q
   ```
   Expect the SDK, Codex and OpenAI-compatible limit tests to pass.

2. **Early pause, forced with a low share.** In a scratch project on a Claude subscription:
   ```
   sq config set pipeline.usage_pause_share 0.01 --project
   sq run <a two-step pipeline> <its params>
   ```
   The SDK reports utilization only when its limit status changes, so the first step may finish with no reading. If the run completes, the ledger never got a reading and this step shows nothing; say so and go on. If it pauses, expect the pause line to name the `five_hour` window and its reset time, then:
   ```
   sq runs wait <run_id> --json
   ```
   Expect exit 3 and `checkpoint.kind: "usage_limit"`, `limit_window: "session"`, `limit_early: true`, a `utilization` and a `resets_at`. Unset the key afterwards.

3. **Auto-resume declined for a long window.** With a run paused on a weekly limit, or a state file from a test fixture copied into a scratch runs directory:
   ```
   sq runs wait <run_id> --resume-on-limit
   ```
   Expect exit 3 at once and a stderr line saying the window is weekly and is not resumed automatically.

4. **Auto-resume on a session window.** With the run from step 2 still paused, or the next real five-hour pause:
   ```
   sq runs wait <run_id> --resume-on-limit --json
   ```
   Expect the command to sleep until 60 s after the reset time, the run's own output to appear on stderr, and a final JSON document with the resumed run's outcome and `auto_resumes: 1`.

5. **OpenRouter throttle shape, live.** Send requests through the `openrouter` profile on a free-tier model until one is refused, and confirm the failure is reported as a rate limit and no "unrecognized limit shape" warning is logged. If the warning appears, its status, code and type are the fixture to add.

6. **Codex windows.** Run one Codex review with `-v` and confirm a debug line records the primary and secondary windows read after the turn, and no warning about the limits read.

### Test Cases

- SDK event `rejected`, reset 4 minutes out: throttle backoff, not a usage limit (unchanged).
- SDK event `rejected`, reset 2 hours out, one-shot query mode: `UsageLimitReached` on the first event, zero backoff sleeps.
- SDK event `rejected` with no reset time: throttle path, as today.
- SDK limit type not in the map: window `unknown`, one WARNING with the raw value.
- SDK event `allowed_warning` with no utilization: no ledger reading, no early pause.
- Ledger reading whose reset time has passed: dropped, no early pause.
- Session reading exactly at the share: pauses.
- Weekly reading above the share: no pause, one WARNING for the run.
- `pipeline.usage_pause_share` of 0, 1 or a non-number: error at run start naming the key.
- Early pause before an item of an `each` step: the run pauses and the item is not flagged failed.
- Codex both windows at 100 percent: the later reset time is used.
- Codex `usageLimitExceeded` and the limits read times out: `UsageLimitReached(unknown, no reset)`, one WARNING.
- Codex limits read fails after a successful turn: the turn's response is returned, one WARNING.
- Codex failed turn with no `codex_error_info`: `ProviderError` with the runtime's message, as today.
- OpenRouter 403 with `resets_at` 3 hours out: window `session`; 3 days out: window `weekly`.
- OpenRouter 403 with an unparseable `resets_at`: classifier returns `None`, WARNING, stays an auth error.
- Profile naming an unregistered classifier: profile loading fails and lists the valid names.
- Error body that is not a mapping (plain text or empty): `HttpFailure.body` is `None`, classifier returns `None`.
- `--resume-on-limit`, pause kind `agent_question`: exit 3, not resumed.
- `--resume-on-limit`, reset time plus margin already past: resumes at once, with no sleep.
- `--resume-on-limit`, reset time after the `--timeout` deadline: exit 3 at once with that reason.
- `--resume-on-limit`, someone resumes the run by hand during the sleep: no second resume; the wait follows the running run.
- `--resume-on-limit`, resumed run pauses again with the same reset time: exit 3, not resumed again.
- `--resume-on-limit`, child exits non-zero with the run still paused: exit 3, child's exit code on stderr.
- `--resume-on-limit`, run has no recorded working directory: exit 3 with that reason.
- `--json` with a resume: stdout holds exactly one JSON document.
- State file from before this slice with a usage-limit pause: `limit_window` reads `unknown`.

## Risk Assessment

### Technical Risks

- **Provider shapes are documented, not observed.** The Kimi, MiniMax and OpenRouter 402/403 rules come from documentation. A wrong rule means a limit keeps failing the step as it does today; it cannot make a healthy call fail, because a classifier only runs on a status error.
- **Collecting the Codex turn stream ourselves.** It replaces the SDK's `run()` and must keep its result identical for successful turns.
- **A resume that starts too early.** A provider that still rejects just after its stated reset would pause the run again.

### Mitigation Strategies

- The unrecognized-shape WARNING turns the first real response into a fixture.
- The existing Codex agent tests run unchanged against the new collector, and one test compares its result to the SDK's `run()` result on a recorded stream.
- The 60 s margin, and the rule that one wait never resumes twice for the same reset time.

## Implementation Notes

### Development Approach

Suggested order, each step leaving the suite green:

1. Move `UsageLimitReached`, add `LimitWindow` and the new stamp keys and outcome fields (D1, D2, D9).
2. SDK rule shared by both paths; review action stamp (D3).
3. Ledger and SDK writers (D6).
4. Early-pause check and config key (D7).
5. Codex turn collection, limits read and mapping (D4).
6. Classifier protocol, registry, profile field and the four classifiers (D5).
7. `limit_resume` and the `--resume-on-limit` flag (D8).
8. Docs, CHANGELOG, live checks from the walkthrough.

Tests use fake clocks and an injected resume callable; no test sleeps or starts a real child run. `limit_resume` takes `clock`, `sleep` and `now` the way `wait_for_run` does.

### Special Considerations

- The WARNING for an unrecognized limit shape logs status, error code and error type only. Response bodies and headers can carry account details and are not logged.
- The Codex limits read adds one request per turn. It is bounded by `codex.account_timeout_s` and never fails a turn.
- `providers/openai/agent.py` is already 779 lines; the classifier call is one function there and everything else lives under `providers/openai/limits/`.
