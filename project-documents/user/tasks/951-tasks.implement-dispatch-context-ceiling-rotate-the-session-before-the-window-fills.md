---
docType: tasks
slice: implement-dispatch-context-ceiling-rotate-the-session-before-the-window-fills
project: squadron
lld: user/slices/951-slice.implement-dispatch-context-ceiling-rotate-the-session-before-the-window-fills.md
dependencies:
- 158
- 932
projectState: 0.24.38 released; slice 951 design complete (revision 2, review responses
  committed); probe script scripts/probes/context_ceiling.py untracked on main
dateCreated: 20261124
dateUpdated: 20261125
status: not_started
turns: 42
promptTokens: 4166178
cachedTokens: 4002596
cacheWriteTokens: 163500
completionTokens: 56580
durationSeconds: 533.4
costUsd: 3.240776
usageRounds: 3
pricedRounds: 3
usageByModel:
  claude-opus-5-5:
    rounds: 3
    costUsd: 3.240775699999999
    completionTokens: 56580
revision_number: 2
---

# Tasks: Implement Dispatch Context Ceiling — Rotate the Session Before the Window Fills

## Context Summary
- Slice 951 bounds the context of every dispatch that goes through `_dispatch_via_session`. It records per-request context in step metadata, warns near the window, and rotates the session at the agent's next commit past a rotate line, or at the next tool call past a ceiling. The same step then continues in the fresh session. Source: issue #394.
- Delivers, in order: Part A, the pure pieces (SDK floor, usage readers, config keys, `context_ceiling.py`, failure kind). Part B, session wiring. Part C, the rotation loop (`context_rotation.py`). Part D, dispatch integration, docs and verification.
- All decisions and contracts live in the slice design (the `lld` above). Each task cites its decision (D1–D10) or design section. Read that part of the design before starting the task. The design governs where this file is brief.
- Prerequisites: slices 158 and 932 are on `main`. `claude-agent-sdk` 0.2.179 or later is available from PyPI.
- Out of scope (design § Technical Scope): non-SDK paths, one-shot SDK dispatch (#400), the `summary` and `compact` steps' own turns, usage limits (slice 950), CLI auto-compaction (D1), touching the tree at a rotation (D7), the rerun notice (#399).
- Branch: `951-slice.implement-dispatch-context-ceiling-rotate-the-session-before-the-window-fills`, forked from the target (`cf config get git.integration_branch`, or `main` if empty).
- Every commit: `.venv/bin/ruff format`, `.venv/bin/ruff check`, `.venv/bin/pyright` (zero errors project-wide), and the tests for the touched area. Use `.venv/bin/` tools. Don't use `pytest -n`.
- Usage fixtures use the keys `scripts/probes/context_ceiling.py` prints (`input_tokens`, `cache_read_input_tokens`, `cache_creation_input_tokens`, and `rawMaxTokens` for the window). Read the probe before writing a fixture.
- LLM spend, pipeline runs, and live probes in this slice are pre-authorized.
- Precondition for Task 28 only: an amoeba slice with a long Phase 6 task file, ready for Phase 6. If none is ready when Task 28 is reached, write `BLOCKED:` under it and stop.

---

## Part A — Measurement, limits, gauge and hook

## Task 1: SDK floor and probe script — Effort 1
- [x] In `pyproject.toml`, raise `claude-agent-sdk>=0.2.162` to `>=0.2.179`
- [x] Run `uv lock`. The lock already resolves 0.2.179; only the specifier it records for squadron changes.
- [x] Add `scripts/probes/context_ceiling.py` (untracked on `main` today) to the branch. It already passes `ruff format` and `ruff check`; a later ruff change to it is allowed.
- [x] Success: the full `tests/pipeline` suite passes on the new SDK

**Commit**: `chore: raise claude-agent-sdk floor to 0.2.179 and add context ceiling probe`

## Task 2: Context readers in `providers/sdk/usage.py` (D3) — Effort 2
- [x] Add `read_context_tokens(msg: AssistantMessage) -> tuple[int | None, bool]`, returning `(tokens, malformed)`
  - [x] Tokens: `input_tokens` plus both cache fields, using the module's existing key constants. Same sum `read_result_usage` computes for `prompt`. Do not duplicate it: extract the sum of three already-read optional counts (`None` without input) into one helper both call. `read_result_usage` keeps reading with `_usage_int`; `read_context_tokens` reads with `_strict_int` and logs nothing.
  - [x] Tokens are `None` when `msg.usage` is missing or has no int `input_tokens`. A present `input_tokens` that is not an int also sets `malformed`, so the caller's once-per-dispatch log covers a dispatch whose messages are all being skipped.
  - [x] A missing cache key adds nothing. A present but malformed field adds nothing and sets `malformed`. The caller logs it once per dispatch (Task 13), not once per message.
- [x] Add `read_context_window(response) -> int | None`: `rawMaxTokens` when it is a positive int, else `None`
- [x] Update the module docstring: per-message usage is now read for context size only, and spend is still read from `ResultMessage` alone (D3 supersedes slice 175 D2 for context size only)
- [x] Success: `usage.py` is still the only module that names SDK usage keys (`grep` the new code for the key strings outside it)

## Task 3: Tests for the context readers — Effort 1
- [x] `read_context_tokens`: all three fields; no cache keys; no `usage`; no `input_tokens`; a present non-int `input_tokens` returns `(None, True)`; a malformed cache value adds nothing, returns `malformed=True` and logs nothing
- [x] `read_result_usage` tests still pass after the shared-helper extraction
- [x] `read_context_window`: positive int; zero; negative; missing key; non-int
- [x] Success: tests pass

**Commit**: `feat: read per-request context size and the model window from the SDK`

## Task 4: Config keys (D9) — Effort 1
- [x] Add to `src/squadron/config/keys.py`, following the existing `pipeline.*` key entries:
  - [x] `pipeline.context_rotate_tokens`, int, default 200000
  - [x] `pipeline.context_ceiling_tokens`, int, default 500000
  - [x] `pipeline.context_warn_share`, float, default 0.8
- [x] Each has a one-line description that says what the line does (D2, D9)
- [x] Test: `get_positive_int_config` returns the two int defaults and `get_open_unit_interval_config` returns 0.8; `sq config list` output includes all three keys
- [x] Success: tests pass

**Commit**: `feat: add context rotate, ceiling and warn config keys`

## Task 5: `ContextLimits`, `RotationCause` and `ContextGauge` (Component Structure) — Effort 3
- [x] Create `src/squadron/pipeline/context_ceiling.py`. It imports no SDK client.
- [x] `RotationCause` enum: `COMMIT`, `CEILING`
- [x] `ContextLimits` (frozen dataclass): `rotate_tokens`, `ceiling_tokens`, `warn_share`
  - [x] A classmethod reads the three keys for a cwd with the D9 readers
  - [x] Rotate line above the ceiling raises `ProviderError` naming both keys (Data Flow step 1). Equal is valid.
- [x] `ContextGauge` (mutable dataclass), fields as listed in Component Structure: session state (`first_tokens`, `last_tokens`, warn logged, `window`, `head`, HEAD-unreadable logged); dispatch state (`limits`, `requests`, `peak_tokens`, `tokens_sum`, seen message ids); flags (`rotate_wanted`, `stop_requested`, `stopped`, `stop_cause`)
- [x] `limits` is `ContextLimits | None`, `None` until the first enforcing dispatch stores one
- [x] `begin_dispatch(limits, head)`: stores both; zeroes counters, id set and all four flags
- [x] `observe(tokens, message_id, *, enforce)`:
  - [x] A `message_id` already in the set is skipped. A `None` id always counts as a new request.
  - [x] Counts the request: `requests`, `peak_tokens`, `tokens_sum`, `last_tokens`; sets `first_tokens` on the connection's first request
  - [x] Past `warn_share × window` and not yet logged on this connection: logs the WARNING from design § Log lines once. No limits or no window: no warning.
  - [x] When `enforce` is true: past the rotate line sets `rotate_wanted`; at or over the ceiling sets `stop_requested`. When false (summary capture), neither flag is set.
- [x] `reset_connection()`: clears session state only (first/last tokens, warn logged, window, head). Dispatch counters are kept. The HEAD-unreadable flag is not cleared: that WARNING is once per session (design § Log lines).
- [x] Each threshold comparison is defined once on the gauge and reused
- [x] Success: module imports cleanly; pyright clean

## Task 6: Tests for `ContextLimits` and `ContextGauge` — Effort 2
- [x] Limits: defaults read; rotate above ceiling raises naming both keys; equal accepted
- [x] Duplicate message ids count once; `None` id counts each time; skipped message (caller passes nothing) changes nothing
- [x] Warn once per connection; logs again after `reset_connection`
- [x] Rotate line sets `rotate_wanted` only; ceiling sets `stop_requested`; with `enforce=False` neither is set but the request is counted
- [x] `first_tokens` is the first request of the connection; mean is `tokens_sum / requests`
- [x] `reset_connection` keeps the counters and the HEAD-unreadable flag; `begin_dispatch` zeroes the counters and the flags
- [x] Success: tests pass

## Task 7: `ContextReport`, `ContextCeilingError`, `MAX_ROTATIONS` — Effort 2
- [x] `ContextCeilingError(ProviderError)` in `src/squadron/providers/errors.py` beside `BudgetExhaustedError`, so `failure_kind.py` does not import the gauge module. `MAX_ROTATIONS = 20` in `context_ceiling.py` (D8).
- [x] `ContextReport` dataclass: `requests`, `peak_tokens`, `tokens_sum`, `rotations`, `ceiling_rotations`, plus the latest `window`, limits and `last_tokens` taken from the gauge, plus step totals of the three background counters (`background_tasks_waited`, `background_tasks_stopped`, `background_shells_running`)
- [x] `absorb(gauge)`: adds the gauge's `requests` and `tokens_sum`, takes the max of `peak_tokens`, copies window, limits and `last_tokens` only when the gauge's value is not `None`, then zeroes the three counters on the gauge. Absorbing twice adds nothing.
- [x] `add_background(waited, stopped, shells)` adds one call's counters to the step totals. The report lives for the whole step, so the totals cover every call of the rotation loop, continuations included.
- [x] `to_dict()`: exactly the fields in design § Step metadata. `warn_tokens` is `int(warn_share × window)`. `mean_tokens` is the integer mean, and `None` when `requests` is 0. `window_tokens` and `warn_tokens` are `None` when no window was read. `rotate_tokens`, `ceiling_tokens` and `warn_tokens` are `None` when no limits were stored (the rotate-over-ceiling error fires before `begin_dispatch`). `to_dict` never raises. The background totals are not in the block.
- [x] `stamp_context(metadata, report)` writes `metadata["context"] = report.to_dict()` (design § Step metadata)
- [x] Success: module imports cleanly; pyright clean

## Task 8: Tests for `ContextReport` — Effort 1
- [x] `absorb` twice adds nothing; `absorb` across two dispatches sums requests and keeps the higher peak
- [x] `to_dict` key set equals the design's example block; zero requests gives `mean_tokens: None`
- [x] `to_dict` after absorbing a gauge with no window and no limits returns the block with those fields `None` and does not raise
- [x] `absorb` keeps a known window and limits when the gauge's are `None` (after a reconnect)
- [x] `add_background` sums over several calls; `to_dict` does not include the totals
- [x] `stamp_context` writes the block under `"context"`
- [x] Success: tests pass

**Commit**: `feat: add context gauge, limits and report`

## Task 9: `rotation_hook(gauge, cwd)` (D4) — Effort 2
- [x] In `context_ceiling.py`, return an async `PostToolUse` hook that, per call, in this order (design D4):
  1. When the tool is `background_shell_guard.BASH_TOOL`, on any thread, subagent included: reads HEAD with `read_head(cwd)` via `asyncio.to_thread`, notes whether it moved (both shas, and they differ), and stores it in `gauge.head`. A subagent's commit refreshes the stored sha, so it is never seen as a move later.
  2. Returns `{}` when the input has an `agent_id`. A subagent's tool calls never stop the dispatch.
  3. When `gauge.stop_requested`: sets `stop_cause = CEILING`, `stopped = True`, returns `continue_: False` with a `stopReason`
  4. When HEAD moved in step 1 and `rotate_wanted` is set: sets `stop_cause = COMMIT`, `stopped = True`, returns `continue_: False`
  5. Otherwise returns `{}`
- [x] Import direction: `context_ceiling` imports `BASH_TOOL` from `background_shell_guard`. `background_shell_guard` never imports `context_ceiling` (Task 13).
- [x] A `None` HEAD is never a move. The first `None` on a session logs the WARNING from design § Log lines once (flag on the gauge), through one helper that Task 15's dispatch-start read also calls.
- [x] Reads its input with `.get` only and raises nothing. Input with no `tool_name` logs one WARNING per session (flag on the gauge), because without it the commit check never runs. Steps 2 to 5 still apply to that call.
- [x] Never calls `client.interrupt()` (D4)
- [x] Success: module imports cleanly; pyright clean

## Task 10: Tests for the hook — Effort 2
- [x] Call the hook directly with hook-input dicts shaped as the probe prints them, `read_head` patched
- [x] Subagent call with `stop_requested` set → `{}`
- [x] `stop_requested` on any main-thread tool → stop, cause `CEILING`
- [x] Bash that moves HEAD with `rotate_wanted` → stop, cause `COMMIT`; without `rotate_wanted` → `{}` and `gauge.head` updated
- [x] Bash that does not move HEAD → `{}`; non-Bash tool → `{}` and `read_head` not called
- [x] Unreadable HEAD twice → one WARNING, no stop; unreadable HEAD with `stop_requested` set → stop, cause `CEILING`
- [x] Subagent Bash that moves HEAD → `{}` and `gauge.head` updated; a following main-thread Bash with no new commit, with `rotate_wanted` set, → `{}`
- [x] Malformed input (missing keys) → `{}`, no exception; two such calls log one WARNING; with `stop_requested` set the call still stops
- [x] Success: tests pass

**Commit**: `feat: add the PostToolUse rotation hook`

## Task 11: `FailureKind.CONTEXT_CEILING` and replay class — Effort 1
- [x] `src/squadron/pipeline/failure_kind.py`: add `FailureKind.CONTEXT_CEILING` and `context_ceiling_stamp(exc)` in the shape of `cost_cap_stamp`
- [x] `src/squadron/replay/outcome.py`: add `FailureClass.CONTEXT_CEILING` and its `_CLASS_OF_KIND` entry
- [x] Test: `context_ceiling_stamp` stamps a `ContextCeilingError` and returns `{}` for other errors; replay classification of a step with `failure_kind: context_ceiling` returns the new class (no `KeyError`)
- [x] Success: tests pass

**Commit**: `feat: add context ceiling failure kind and replay class`

---

## Part B — Session wiring

## Task 12: Fake clients answer `get_context_usage` (test infrastructure) — Effort 1
- [x] `ScriptedClient` in `tests/pipeline/conftest.py` gains `get_context_usage()` returning a response with `rawMaxTokens`, default 1,000,000 so every existing dispatch passes the window read (`_BudgetedClient` in `tests/load/test_sdk_budget_bound.py` inherits it), settable per test
- [x] `_make_client` in `tests/pipeline/test_sdk_session.py` does the same
- [x] `ScriptedClient` runs a `PostToolUse` hook mid-stream: it accepts an optional list of hooks, and a new `ToolCall(hook_input)` script item awaits each of them with that input before the next item plays. The gauge is created with the session, so a test attaches `rotation_hook(session.context_gauge, cwd)` to the client after `scripted_session` returns.
- [x] `scripted_session` returns `SDKExecutionSession` instead of `object`, so tests reach `context_gauge` typed
- [x] Add a usage-fixture helper in `tests/pipeline/conftest.py` that builds an `AssistantMessage` with a given context sum, `message_id` and `parent_tool_use_id`, using the probe's keys
- [x] Success: existing tests still pass

**Commit**: `test: add context usage support to SDK session fakes`

## Task 13: Required gauge, `DispatchTurns` feed, hook install — Effort 3
- [x] `SDKExecutionSession.context_gauge: ContextGauge` is a required field with no default, declared `field(kw_only=True)` because defaulted fields precede it
- [x] `DispatchTurns` takes `gauge: ContextGauge` and `enforce_ceiling: bool` as required `field(kw_only=True)` fields. Unlike `cost_meter`, the gauge has no default: a default would build a second gauge the hook never sees. `dispatch` gains the keyword parameter `enforce_ceiling: bool = True` here and builds `DispatchTurns` with the gauge and it. Task 15 adds the rest of the flag's handling.
- [x] `collect` passes each main-agent (`parent_tool_use_id is None`) `AssistantMessage`'s tokens and `message_id` to `gauge.observe(..., enforce=self.enforce_ceiling)`. A `None` token count is skipped. A `malformed` reading logs one WARNING per dispatch, guarded by a new `context_usage_warned` flag. `usage_warned` is not reused: it guards the result warning.
- [x] `SessionReply` gains `ceiling_reached: bool = False`
- [x] `background_shell_guard.pipeline_hooks(post_tool_use)` takes the built hook and adds a `PostToolUse` matcher for it with no tool filter. It takes the hook, not `(gauge, cwd)` as the design writes, so the two modules do not import each other.
- [x] `open_pipeline_session` creates one gauge, passes `rotation_hook(gauge, cwd)` to `pipeline_hooks`, and passes the same gauge to the session
- [x] Update every direct `SDKExecutionSession(...)` construction in `tests/pipeline/test_sdk_session.py` and `tests/pipeline/conftest.py` to pass a gauge
- [x] Set `context_gauge` to a real `ContextGauge` on every `AsyncMock(spec=SDKExecutionSession)` double that is dispatched through: `tests/pipeline/actions/test_dispatch_session.py`, `tests/pipeline/actions/test_dispatch_usage.py`, `tests/pipeline/test_sdk_integration.py`, `tests/pipeline/test_sdk_budget.py`, `tests/pipeline/test_sdk_wiring.py`
- [x] `tests/pipeline/test_background_shell_guard.py`: both `pipeline_hooks()` calls pass a hook; replace the `options.hooks` equality assertion with a comparison of event names and matchers
- [x] Success: `grep -rn "SDKExecutionSession(" src tests` shows no construction without a gauge; pyright clean

## Task 14: Tests for the wiring — Effort 2
- [x] The session from `open_pipeline_session` (with `ClaudeSDKClient` patched) and its installed `PostToolUse` hook share one gauge
- [x] A malformed usage field on several messages logs one WARNING in the dispatch
- [x] A stream of main-agent messages feeds the gauge; repeated `message_id` counts once; a subagent message (`parent_tool_use_id` set) is not counted
- [x] Success: tests pass, plus the full `tests/pipeline` suite

**Commit**: `feat: wire the context gauge and rotation hook into the pipeline session`

## Task 15: `dispatch(prompt, *, enforce_ceiling=True)` (Data Flow steps 1–7) — Effort 3
- [x] Step 1, with `enforce_ceiling`: read `ContextLimits` for the session's cwd, as the idle timeouts are read; read HEAD off the event loop; `gauge.begin_dispatch(limits, head)`. A `None` HEAD here logs the unreadable-HEAD WARNING through Task 9's helper, so a dispatch that makes no Bash call still logs it once.
- [x] With `enforce_ceiling=False` (summary capture, reached by the summary step, `compact()` and the rotate emit): no limits read, no HEAD read, no pre-check and no window read. Call `gauge.begin_dispatch(gauge.limits, gauge.head)` so counters and flags clear, then send the query. A failed window read or a misconfigured rotate line never fails a capture (design § Technical Scope).
- [x] Step 2: with `enforce_ceiling`, if `gauge.last_tokens` is at or over the ceiling, return `SessionReply(text="", telemetry=<empty>, ceiling_reached=True)` with no query sent, after setting all three background counters to 0. The query path zeroes two up front and sets `background_tasks_waited` in its `finally`; the pre-check sends no query, so it sets that one itself. The rotate line is not checked here.
- [x] Step 3, with `enforce_ceiling`: read the window with `read_context_window(await client.get_context_usage())` and store it on the gauge. A raised exception: `logger.exception`, then raise `ProviderError` naming the window read (`except Exception:  # noqa: BLE001`, with a comment that the SDK raises a bare `Exception` for a failed control request). A `None` also raises `ProviderError`.
- [x] Steps 4–6: build `DispatchTurns` with the gauge and `enforce_ceiling` (Task 13); settle exactly as today, background wait included. Flags stay set until `dispatch` returns.
- [x] Step 7: return `ceiling_reached = gauge.stopped`
- [x] `capture_summary` calls `dispatch(instructions, enforce_ceiling=False)`. `compact()` changes only in Task 17.
- [x] Never call `get_context_usage` from inside the hook (design § Special Considerations)
- [x] Success: `dispatch` returns for a plain stream with no config set; pyright clean

## Task 16: Session tests for the ceiling — Effort 2
- [x] A stream whose usage crosses the ceiling sets `stop_requested`; a following `ToolCall` item (Task 12) runs the hook, and the dispatch returns `ceiling_reached=True`
- [x] Pre-check: `last_tokens` over the ceiling returns `ceiling_reached` with no query sent and the three background counters at zero, including when the previous dispatch waited on an agent
- [x] A stream past the rotate line, then a Bash `ToolCall` whose input moves HEAD (`read_head` patched), returns `ceiling_reached=True` with `stop_cause == COMMIT`
- [x] `capture_summary` on a session over the ceiling sends its query and is not stopped
- [x] `capture_summary` succeeds with `get_context_usage` raising and with a rotate line above the ceiling
- [x] A stop with a background agent in the ledger waits for it as any dispatch does, then returns `ceiling_reached`
- [x] `get_context_usage` raising fails the dispatch with `ProviderError`; `rawMaxTokens` missing does too
- [x] Rotate line above the ceiling fails the dispatch with an error naming both keys
- [x] Success: tests pass, plus the full `tests/pipeline` suite

**Commit**: `feat: stop a session dispatch at the context ceiling`

## Task 17: Reconnect resets the gauge and lowers the budget (D10) — Effort 2
- [x] `_reconnect` calls `gauge.reset_connection()`
- [x] When `base_options.max_budget_usd` is set, compute the remainder (`max_budget_usd - cost_meter.last_total`) before disconnecting
  - [x] Zero or less: raise `BudgetExhaustedError` before the old client is disconnected; the session keeps its client and is not marked unusable
  - [x] Otherwise disconnect, then `self.base_options = dataclasses.replace(self.base_options, max_budget_usd=remainder)`. Never mutate the options object.
- [x] `_ensure_usable` clears `unusable_reason` before `_reconnect`. When `_reconnect` raises `BudgetExhaustedError` there, restore the previous `unusable_reason` before re-raising, so a stalled client is not marked usable.
- [x] `compact()`: when `_reconnect` raises a `ProviderError` after a capture, attach the capture's telemetry to it (`exc.telemetry`, as `continue_until_finished` does)
- [x] `actions/compact.py`: a `BudgetExhaustedError` from `session.compact()` is stamped with `cost_cap_stamp`, and its telemetry is recorded with `stamp` in `failed_metadata`, so the capture's spend counts toward the run's cap

- [x] Success: pyright clean; the existing `tests/pipeline/test_sdk_budget.py` passes

The rotate emit (`emit.py` `_emit_rotate`) and summary restore (`actions/summary.py`) also reach `_reconnect`. They log and fail the step but do not stamp `COST_CAP`; deferred to #401.

## Task 18: Tests for the reconnect budget — Effort 2
- [x] `tests/pipeline/test_sdk_budget.py`: after a reconnect the fresh client's `max_budget_usd` is the previous less the replaced connection's spend; the old options object is unchanged
- [x] Exhausted: raises `BudgetExhaustedError` and the session still holds its connected client
- [x] No budget set: reconnect unchanged
- [x] `reset_connection` was called (gauge `first_tokens` cleared, counters kept)
- [x] `_ensure_usable` on an unusable session with an exhausted budget raises and leaves `unusable_reason` set
- [x] Compact action: a `BudgetExhaustedError` after a capture yields `failure_kind: cost_cap` and its metadata records the capture's usage
- [x] `tests/load/test_sdk_budget_bound.py` passes unchanged
- [x] Success: tests pass

**Commit**: `fix: grant a rotated session only the remaining run budget`

---

## Part C — Rotation loop

## Task 19: Rotation instructions and prompt (D5, D6) — Effort 2
- [x] Create `src/squadron/pipeline/context_rotation.py`
- [x] `ROTATION_KEEP`: the four items D5 lists, addressed to the summarizer for the session that continues the step
- [x] `rotation_instructions(params, cwd) -> str`: reads `compact.template` for `cwd` and renders it with `summary_render.resolve_template_instructions(name, cwd=cwd, params=params)`. That function gains an optional `params` argument used in place of `gather_cf_params(cwd)`, so the load-and-render pattern is not copied again. `compact.instructions` is not read: nothing reads it today (#403). `ROTATION_KEEP` is appended. The template's `suffix` is not sent. A missing template raises `ProviderError` naming it, wrapping the `FileNotFoundError`.
- [x] `rotation_prompt(step_prompt, interrupted) -> str`: the fixed notice with D6's three points, then `step_prompt`, then `interrupted` only when it differs from `step_prompt`
- [x] The notice text is defined once as a constant
- [x] Success: module imports cleanly; pyright clean

## Task 20: Tests for instructions and prompt — Effort 1
- [x] `rotation_instructions`: the configured template; a template with no `{keep_section}` slot (`minimal`); a user template of the configured name in a temp `~/.config/squadron/compaction/`; a missing template raises `ProviderError`; `ROTATION_KEEP` present and the suffix absent in each
- [x] `resolve_template_instructions` without `params` behaves as before (its existing tests pass)
- [x] `rotation_prompt`: equal prompts give the step prompt once; a continuation prompt follows the step prompt
- [x] Success: tests pass

**Commit**: `feat: add rotation summary instructions and continuation prompt`

## Task 21: `dispatch_within_ceiling` (Data Flow steps 8–13) — Effort 4
- [x] Accumulator: a private `_RotationTotals` dataclass in `context_rotation.py`
  - [x] Holds the reply text parts and the combined telemetry. `add_dispatch(reply)` adds text and telemetry; `add_capture(reply)` adds telemetry only, never text; `reply()` returns the combined `SessionReply`.
  - [x] `charge(exc)` folds the spend so far into a `ProviderError`'s telemetry, as `continue_until_finished` does
  - [x] After each dispatch and each capture returns, the loop calls `report.add_background(...)` with the session's three counters. Before returning or raising, it sets the session's three attributes to the report's totals, so the step's counters cover every call of the bound callable.
- [x] Loop: `dispatch_within_ceiling(session, prompt, *, step_prompt, instructions, model_id, report) -> SessionReply`
- [x] Loop per steps 8–13. `caller_prompt` is never reassigned; each rotation sends `rotation_prompt(step_prompt, interrupted=caller_prompt)`.
- [x] `report.absorb(session.context_gauge)` in a `finally` after every `dispatch` and every `capture_summary`
- [x] Step 10 bounds: cause noted first (`gauge.stop_cause`, else `CEILING`); `first_tokens` at or over the ceiling, or `report.rotations == MAX_ROTATIONS`, raises `ContextCeilingError` naming the numbers and `pipeline.context_ceiling_tokens` (D8)
- [x] Blank summary text raises `ContextCeilingError`; nothing is seeded
- [x] `seed_context(summary.text, SeedSource.COMPACT)`, then `set_model(model_id)`. Any exception from `seed_context` is logged with `logger.exception` and re-raised as `ProviderError` with the spend so far. The catch is `except Exception` (`# noqa: BLE001`) with a comment, as `set_model` has: the SDK raises a bare `Exception` for a timed-out control request during the reconnect, not only `ClaudeSDKError`. A `ProviderError` passes through unchanged.
- [x] Log each rotation: INFO for `COMMIT`, WARNING for `CEILING`, texts per design § Log lines
- [x] Any `ProviderError` leaving the loop goes through `charge`, so it carries the spend so far, captures included
- [x] Success: each function within ~50 lines; pyright clean

## Task 22: Tests for the rotation loop — Effort 3
- [x] Use a scripted session double with a real `ContextGauge`
- [x] No rotation: one dispatch, reply passed through
- [x] Several rotations: `rotations` and `ceiling_rotations` counted by cause; the turn sent after the sixth rotation equals the one after the first
- [x] Both bounds raise `ContextCeilingError`: first request over the ceiling; `MAX_ROTATIONS` reached
- [x] Blank summary raises and `seed_context` is not called
- [x] Continuation prompt carried once after a rotation
- [x] Summary text absent from the combined reply; a JSON-reply text survives unchanged
- [x] Telemetry combined over every dispatch and capture; the three background counters summed over every dispatch and capture, and across two calls sharing one report
- [x] A capture that raises is still absorbed into the report
- [x] `seed_context` raising `ClaudeSDKError`, and raising a bare `Exception` (the SDK's control-request timeout), each become `ProviderError` carrying the capture's spend
- [x] A pre-check stop (no query) records a `CEILING` rotation, the fresh session is seeded with the captured summary text, and `requests` counts no request twice
- [x] A `CEILING` rotation logs at WARNING and a `COMMIT` rotation at INFO (`caplog`)
- [x] Success: tests pass

**Commit**: `feat: rotate the session and continue the step at the context ceiling`

---

## Part D — Dispatch integration, docs, verification

## Task 23: Dispatch callable through implement continuations — Effort 2
- [x] `implement_progress.continue_until_finished(dispatch, reply, read_progress)`: `dispatch` is a `Callable[[str], Awaitable[SessionReply]]` in place of the session
- [x] `_finish_implementation(context, dispatch, reply)` takes and forwards the callable
- [x] `tests/pipeline/test_implement_progress.py`: the `continue_until_finished(session, ...)` calls pass a dispatch callable
- [x] Success: implement-progress tests pass

## Task 24: `_dispatch_via_session` integration — Effort 3
- [x] After the model switch: create a `ContextReport` before the `try` that catches `ProviderError`. Inside that `try`, render `rotation_instructions(params, cwd)` with `asyncio.to_thread`, so a missing template fails through `_provider_failure` with the block; then bind `dispatch_within_ceiling` (e.g. `functools.partial`) to the session, step prompt, instructions, model and report
- [x] Send the step prompt through the bound callable and pass the same callable to `_finish_implementation`
- [x] Call `stamp_context` at the call site on four results, per design § Step metadata: provider failure (on the result `_provider_failure` returns), CLI-error result, unfinished-tasks failure, success. The `set_model` failure gets no block.
- [x] `_provider_failure` applies `context_ceiling_stamp(exc)` beside its two existing stamps; signature unchanged
- [x] Success: pyright clean and the existing dispatch tests pass

## Task 25: Integration tests for dispatch — Effort 2
- [x] In `tests/pipeline/actions/test_dispatch_context.py` (a new file, so `test_dispatch_session.py` stays under the size guideline; the unfinished-tasks result and the continuation test are in `tests/pipeline/test_implement_progress.py`): each of the four results carries the `context` block with the design's fields; the `set_model` failure carries none
- [x] A `ContextCeilingError` yields `failure_kind: context_ceiling` with the block
- [x] A rotation during an unchecked-items continuation sends the continuation prompt to the fresh session and the step still ends with every item checked
- [x] A background agent in the first call and none in the continuation: the step's metadata reports the first call's counters
- [x] A rotation into an exhausted budget yields `failure_kind: cost_cap` and the session still holds its connected client
- [x] A missing summary template yields a provider failure carrying the block
- [x] A reconnect failure during a rotation yields a provider failure carrying the block and the spend, the capture's included
- [x] The step's recorded usage includes the summary captures
- [x] Success: tests pass, plus the full `tests/pipeline` suite; `sq run P6 --validate`, `P56 --validate` and `P456 --validate` pass with no config set

**Commit**: `feat: enforce the context ceiling on session dispatch steps`

## Task 26: Docs and changelog — Effort 1
- [x] `docs/PIPELINES.md`: the three keys next to the existing pipeline keys, the two lines, and the `context` metadata block
- [x] `docs/COMMANDS.md` "Pipeline run config keys" table: add the three keys
- [x] `CHANGELOG.md` `[Unreleased]`: one short user-facing bullet (long implement steps rotate the session instead of failing at the window)
- [x] Run the full test suite once; ruff format, ruff check, pyright clean
- [x] Success: the suite passes and both docs list the three keys

**Commit**: `docs: document the dispatch context ceiling`

## Task 27: Verification walkthrough — Effort 2
- [x] Re-run the two probe commands from design § Verification Walkthrough; output matches the design
- [x] Create a scratch project with a small Phase 6-ready slice whose task file has several `**Commit**:` markers, as slice 947's walkthrough did. No real slice is touched.
- [x] Run walkthrough steps 2–5 with `--model haiku`. Record each step's observed log lines and `context` block.
  - [x] Step 2–3: rotation at a commit, `rotations ≥ 1`, `ceiling_rotations == 0`
  - [x] Step 4: rotation at the ceiling, `ceiling_rotations == rotations`, WARNING logged
  - [x] Step 5: failure bound, `failure_kind: context_ceiling`, `rotations: 0`, message names the key; both keys unset afterwards
- [x] Update the design's Verification Walkthrough with the commands as run and the observed output. Fix any command that turned out wrong.
- [x] Success: each step's expected output was observed, or the mismatch was fixed and the step re-run

**Commit**: `docs: record slice 951 verification walkthrough`

## Task 28: Measurement on a long amoeba implement step — Effort 2
- [x] Run the implement step of the precondition's amoeba slice at the default config
- [x] Extract the new run's `context` block and `usage` from its squadron run file, as in walkthrough step 3. The context at each rotation comes from the rotation log lines.
- [x] Build the table from Success Criteria: requests, peak and mean context, rotations, ceiling rotations, context at each rotation, cost, cost per checked item
  - [x] New run column: from its run file and log, as above
  - [x] Baseline column: the design's figures for `run-20261123-p6-ca3ac353` (497 requests, peak 976,721, mean 541,092, $35.23, 170 items). That run predates the gauge, so they were counted from its session transcript the way the gauge counts: distinct main-agent `message_id`s, the synthetic error message excluded, the same three-field sum. The two columns are therefore comparable.
- [x] Read the run for redone work after each rotation, and record how many rotations the ceiling forced
- [x] Post the table and the redone-work finding on issue #394
- [x] Add the table and the issue comment link under the measurement item in the design's Success Criteria
- [x] Success: the step finished and the results are on #394
  - Note 20261125: the step's first record ends `failed` because the Claude login expired 24 minutes after the last commit, with all 207 items checked. The run was resumed, the implement step found nothing left to do and completed, and the pipeline finished. Two defects the run showed were fixed in a27a1eef.

**Commit**: `docs: record slice 951 context ceiling measurement`
