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
dateUpdated: 20261124
status: not_started
turns: 32
promptTokens: 2635397
cachedTokens: 2511665
cacheWriteTokens: 123672
completionTokens: 39386
durationSeconds: 369.9
costUsd: 2.279998
usageRounds: 2
pricedRounds: 2
usageByModel:
  claude-opus-5-5:
    rounds: 2
    costUsd: 2.2799975
    completionTokens: 39386
revision_number: 1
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
- Precondition for Task 27 only: an amoeba slice with a long Phase 6 task file, ready for Phase 6. If none is ready when Task 27 is reached, write `BLOCKED:` under it and stop.

---

## Part A — Measurement, limits, gauge and hook

## Task 1: SDK floor and probe script — Effort 1
- [ ] In `pyproject.toml`, raise `claude-agent-sdk>=0.2.162` to `>=0.2.179`
- [ ] Run `uv lock`. The lock already resolves 0.2.179; only the specifier it records for squadron changes.
- [ ] Add `scripts/probes/context_ceiling.py` (untracked on `main` today) to the branch. It already passes `ruff format` and `ruff check`; a later ruff change to it is allowed.
- [ ] Success: the full `tests/pipeline` suite passes on the new SDK

**Commit**: `chore: raise claude-agent-sdk floor to 0.2.179 and add context ceiling probe`

## Task 2: Context readers in `providers/sdk/usage.py` (D3) — Effort 2
- [ ] Add `read_context_tokens(msg: AssistantMessage) -> tuple[int | None, bool]`, returning `(tokens, malformed)`
  - [ ] Tokens: `input_tokens` plus both cache fields, using the module's existing key constants. Same sum `read_result_usage` computes for `prompt`. Do not duplicate it: extract the sum into one helper both call. `read_result_usage` keeps reading with `_usage_int`; `read_context_tokens` reads with `_strict_int` and logs nothing.
  - [ ] Tokens are `None` when `msg.usage` is missing or has no int `input_tokens`
  - [ ] A missing cache key adds nothing. A present but malformed field adds nothing and sets `malformed`. The caller logs it once per dispatch (Task 13), not once per message.
- [ ] Add `read_context_window(response) -> int | None`: `rawMaxTokens` when it is a positive int, else `None`
- [ ] Update the module docstring: per-message usage is now read for context size only, and spend is still read from `ResultMessage` alone (D3 supersedes slice 175 D2 for context size only)
- [ ] Success: `usage.py` is still the only module that names SDK usage keys (`grep` the new code for the key strings outside it)

## Task 3: Tests for the context readers — Effort 1
- [ ] `read_context_tokens`: all three fields; no cache keys; no `usage`; no `input_tokens`; a malformed cache value adds nothing, returns `malformed=True` and logs nothing
- [ ] `read_result_usage` tests still pass after the shared-helper extraction
- [ ] `read_context_window`: positive int; zero; negative; missing key; non-int
- [ ] Success: tests pass

**Commit**: `feat: read per-request context size and the model window from the SDK`

## Task 4: Config keys (D9) — Effort 1
- [ ] Add to `src/squadron/config/keys.py`, following the existing `pipeline.*` key entries:
  - [ ] `pipeline.context_rotate_tokens`, int, default 200000
  - [ ] `pipeline.context_ceiling_tokens`, int, default 500000
  - [ ] `pipeline.context_warn_share`, float, default 0.8
- [ ] Each has a one-line description that says what the line does (D2, D9)
- [ ] Test: `get_positive_int_config` returns the two int defaults and `get_open_unit_interval_config` returns 0.8; `sq config list` output includes all three keys
- [ ] Success: tests pass

**Commit**: `feat: add context rotate, ceiling and warn config keys`

## Task 5: `ContextLimits`, `RotationCause` and `ContextGauge` (Component Structure) — Effort 3
- [ ] Create `src/squadron/pipeline/context_ceiling.py`. It imports no SDK client.
- [ ] `RotationCause` enum: `COMMIT`, `CEILING`
- [ ] `ContextLimits` (frozen dataclass): `rotate_tokens`, `ceiling_tokens`, `warn_share`
  - [ ] A classmethod reads the three keys for a cwd with the D9 readers
  - [ ] Rotate line above the ceiling raises `ProviderError` naming both keys (Data Flow step 1). Equal is valid.
- [ ] `ContextGauge` (mutable dataclass), fields as listed in Component Structure: session state (`first_tokens`, `last_tokens`, warn logged, `window`, `head`, HEAD-unreadable logged); dispatch state (`limits`, `requests`, `peak_tokens`, `tokens_sum`, seen message ids); flags (`rotate_wanted`, `stop_requested`, `stopped`, `stop_cause`)
- [ ] `begin_dispatch(limits, head)`: stores both; zeroes counters, id set and all four flags
- [ ] `observe(tokens, message_id, *, enforce)`:
  - [ ] A `message_id` already in the set is skipped. A `None` id always counts as a new request.
  - [ ] Counts the request: `requests`, `peak_tokens`, `tokens_sum`, `last_tokens`; sets `first_tokens` on the connection's first request
  - [ ] Past `warn_share × window` and not yet logged on this connection: logs the WARNING from design § Log lines once
  - [ ] When `enforce` is true: past the rotate line sets `rotate_wanted`; at or over the ceiling sets `stop_requested`. When false (summary capture), neither flag is set.
- [ ] `reset_connection()`: clears session state only (first/last tokens, warn logged, window, head). Dispatch counters are kept. The HEAD-unreadable flag is not cleared: that WARNING is once per session (design § Log lines).
- [ ] Each threshold comparison is defined once on the gauge and reused
- [ ] Success: module imports cleanly; pyright clean

## Task 6: Tests for `ContextLimits` and `ContextGauge` — Effort 2
- [ ] Limits: defaults read; rotate above ceiling raises naming both keys; equal accepted
- [ ] Duplicate message ids count once; `None` id counts each time; skipped message (caller passes nothing) changes nothing
- [ ] Warn once per connection; logs again after `reset_connection`
- [ ] Rotate line sets `rotate_wanted` only; ceiling sets `stop_requested`; with `enforce=False` neither is set but the request is counted
- [ ] `first_tokens` is the first request of the connection; mean is `tokens_sum / requests`
- [ ] `reset_connection` keeps the counters and the HEAD-unreadable flag; `begin_dispatch` zeroes the counters and the flags
- [ ] Success: tests pass

## Task 7: `ContextReport`, `ContextCeilingError`, `MAX_ROTATIONS` — Effort 2
- [ ] `ContextCeilingError(ProviderError)` and `MAX_ROTATIONS = 20` (D8)
- [ ] `ContextReport` dataclass: `requests`, `peak_tokens`, `tokens_sum`, `rotations`, `ceiling_rotations`, plus the latest `window`, limits and `last_tokens` taken from the gauge
- [ ] `absorb(gauge)`: adds the gauge's `requests` and `tokens_sum`, takes the max of `peak_tokens`, copies window, limits and `last_tokens`, then zeroes the three counters on the gauge. Absorbing twice adds nothing.
- [ ] `to_dict()`: exactly the fields in design § Step metadata. `warn_tokens` is `int(warn_share × window)`. `mean_tokens` is the integer mean, and `None` when `requests` is 0. `window_tokens` and `warn_tokens` are `None` when no window was read. `rotate_tokens`, `ceiling_tokens` and `warn_tokens` are `None` when no limits were stored (the rotate-over-ceiling error fires before `begin_dispatch`). `to_dict` never raises.
- [ ] `stamp_context(metadata, report)` writes `metadata["context"] = report.to_dict()` (design § Step metadata)

## Task 8: Tests for `ContextReport` — Effort 1
- [ ] `absorb` twice adds nothing; `absorb` across two dispatches sums requests and keeps the higher peak
- [ ] `to_dict` key set equals the design's example block; zero requests gives `mean_tokens: None`
- [ ] `to_dict` after absorbing a gauge with no window and no limits returns the block with those fields `None` and does not raise
- [ ] `stamp_context` writes the block under `"context"`
- [ ] Success: tests pass

**Commit**: `feat: add context gauge, limits and report`

## Task 9: `rotation_hook(gauge, cwd)` (D4) — Effort 2
- [ ] In `context_ceiling.py`, return an async `PostToolUse` hook that, per call, in this order:
  1. When the tool is `background_shell_guard.BASH_TOOL`, on any thread, subagent included: reads HEAD with `read_head(cwd)` via `asyncio.to_thread`, notes whether it moved (both shas, and they differ), and stores it in `gauge.head`. A subagent's commit refreshes the stored sha, so it is never seen as a move later.
  2. Returns `{}` when the input has an `agent_id`. A subagent's tool calls never stop the dispatch.
  3. When `gauge.stop_requested`: sets `stop_cause = CEILING`, `stopped = True`, returns `continue_: False` with a `stopReason`
  4. When HEAD moved in step 1 and `rotate_wanted` is set: sets `stop_cause = COMMIT`, `stopped = True`, returns `continue_: False`
  5. Otherwise returns `{}`
- [ ] Import direction: `context_ceiling` imports `BASH_TOOL` from `background_shell_guard`. `background_shell_guard` never imports `context_ceiling` (Task 13).
- [ ] A `None` HEAD is never a move. The first `None` on a session logs the WARNING from design § Log lines once (flag on the gauge).
- [ ] Reads its input with `.get` only and raises nothing
- [ ] Never calls `client.interrupt()` (D4)

## Task 10: Tests for the hook — Effort 2
- [ ] Call the hook directly with hook-input dicts shaped as the probe prints them, `read_head` patched
- [ ] Subagent call with `stop_requested` set → `{}`
- [ ] `stop_requested` on any main-thread tool → stop, cause `CEILING`
- [ ] Bash that moves HEAD with `rotate_wanted` → stop, cause `COMMIT`; without `rotate_wanted` → `{}` and `gauge.head` updated
- [ ] Bash that does not move HEAD → `{}`; non-Bash tool → `{}` and `read_head` not called
- [ ] Unreadable HEAD twice → one WARNING, no stop; unreadable HEAD with `stop_requested` set → stop, cause `CEILING`
- [ ] Subagent Bash that moves HEAD → `{}` and `gauge.head` updated; a following main-thread Bash with no new commit, with `rotate_wanted` set, → `{}`
- [ ] Malformed input (missing keys) → `{}`, no exception
- [ ] Success: tests pass

**Commit**: `feat: add the PostToolUse rotation hook`

## Task 11: `FailureKind.CONTEXT_CEILING` and replay class — Effort 1
- [ ] `src/squadron/pipeline/failure_kind.py`: add `FailureKind.CONTEXT_CEILING` and `context_ceiling_stamp(exc)` in the shape of `cost_cap_stamp`
- [ ] `src/squadron/replay/outcome.py`: add `FailureClass.CONTEXT_CEILING` and its `_CLASS_OF_KIND` entry
- [ ] Test: `context_ceiling_stamp` stamps a `ContextCeilingError` and returns `{}` for other errors; replay classification of a step with `failure_kind: context_ceiling` returns the new class (no `KeyError`)
- [ ] Success: tests pass

**Commit**: `feat: add context ceiling failure kind and replay class`

---

## Part B — Session wiring

## Task 12: Fake clients answer `get_context_usage` (test infrastructure) — Effort 1
- [ ] `ScriptedClient` in `tests/pipeline/conftest.py` gains `get_context_usage()` returning a response with `rawMaxTokens`; the value is settable per test
- [ ] `_make_client` in `tests/pipeline/test_sdk_session.py` does the same
- [ ] `ScriptedClient` runs a `PostToolUse` hook mid-stream: it accepts an optional list of hooks, and a new `ToolCall(hook_input)` script item awaits each of them with that input before the next item plays. `scripted_session` passes nothing new; a test gives the client `rotation_hook(gauge, cwd)` built on the session's own gauge.
- [ ] Add a usage-fixture helper in `tests/pipeline/conftest.py` that builds an `AssistantMessage` with a given context sum, `message_id` and `parent_tool_use_id`, using the probe's keys
- [ ] Success: existing tests still pass

**Commit**: `test: add context usage support to SDK session fakes`

## Task 13: Required gauge, `DispatchTurns` feed, hook install — Effort 3
- [ ] `SDKExecutionSession.context_gauge: ContextGauge` is a required field with no default, declared `field(kw_only=True)` because defaulted fields precede it
- [ ] `DispatchTurns` takes `gauge: ContextGauge` and `enforce_ceiling: bool` as required `field(kw_only=True)` fields. Unlike `cost_meter`, the gauge has no default: a default would build a second gauge the hook never sees. `dispatch` builds `DispatchTurns` with both.
- [ ] `collect` passes each main-agent (`parent_tool_use_id is None`) `AssistantMessage`'s tokens and `message_id` to `gauge.observe(..., enforce=self.enforce_ceiling)`. A `None` token count is skipped. A `malformed` reading logs one WARNING per dispatch, guarded by a flag as `usage_warned` guards `fold_result`.
- [ ] `SessionReply` gains `ceiling_reached: bool = False`
- [ ] `background_shell_guard.pipeline_hooks(post_tool_use)` takes the built hook and adds a `PostToolUse` matcher for it with no tool filter. It takes the hook, not `(gauge, cwd)` as the design writes, so the two modules do not import each other.
- [ ] `open_pipeline_session` creates one gauge, passes `rotation_hook(gauge, cwd)` to `pipeline_hooks`, and passes the same gauge to the session
- [ ] Update every direct `SDKExecutionSession(...)` construction in `tests/pipeline/test_sdk_session.py` and `tests/pipeline/conftest.py` to pass a gauge
- [ ] Set `context_gauge` to a real `ContextGauge` on every `AsyncMock(spec=SDKExecutionSession)` double that is dispatched through: `tests/pipeline/actions/test_dispatch_session.py`, `tests/pipeline/actions/test_dispatch_usage.py`, `tests/pipeline/test_sdk_integration.py`, `tests/pipeline/test_sdk_budget.py`, `tests/pipeline/test_sdk_wiring.py`
- [ ] `tests/pipeline/test_background_shell_guard.py`: both `pipeline_hooks()` calls pass a hook; replace the `options.hooks` equality assertion with a comparison of event names and matchers
- [ ] Success: `grep -rn "SDKExecutionSession(" src tests` shows no construction without a gauge; pyright clean

## Task 14: Tests for the wiring — Effort 2
- [ ] The session from `open_pipeline_session` (with `ClaudeSDKClient` patched) and its installed `PostToolUse` hook share one gauge
- [ ] A malformed usage field on several messages logs one WARNING in the dispatch
- [ ] A stream of main-agent messages feeds the gauge; repeated `message_id` counts once; a subagent message (`parent_tool_use_id` set) is not counted
- [ ] Success: tests pass, plus the full `tests/pipeline` suite

**Commit**: `feat: wire the context gauge and rotation hook into the pipeline session`

## Task 15: `dispatch(prompt, *, enforce_ceiling=True)` (Data Flow steps 1–7) — Effort 3
- [ ] Step 1: read `ContextLimits` for the session's cwd, as the idle timeouts are read; read HEAD off the event loop; `gauge.begin_dispatch(limits, head)`
- [ ] Step 2: with `enforce_ceiling`, if `gauge.last_tokens` is at or over the ceiling, return `SessionReply(text="", telemetry=<empty>, ceiling_reached=True)` with no query sent, after zeroing the three background counters as the query path does. The rotate line is not checked here.
- [ ] Step 3: read the window with `read_context_window(await client.get_context_usage())` and store it on the gauge. A raised exception: `logger.exception`, then raise `ProviderError` naming the window read (`except Exception:  # noqa: BLE001`, with a comment that the SDK raises a bare `Exception` for a failed control request). A `None` also raises `ProviderError`.
- [ ] Steps 4–6: build `DispatchTurns` with the gauge and `enforce_ceiling` (Task 13); settle exactly as today, background wait included. Flags stay set until `dispatch` returns.
- [ ] Step 7: return `ceiling_reached = gauge.stopped`
- [ ] `capture_summary` calls `dispatch(instructions, enforce_ceiling=False)`; `compact()` is unchanged
- [ ] Never call `get_context_usage` from inside the hook (design § Special Considerations)

## Task 16: Session tests for the ceiling — Effort 2
- [ ] A stream whose usage crosses the ceiling sets `stop_requested`; a following `ToolCall` item (Task 12) runs the hook, and the dispatch returns `ceiling_reached=True`
- [ ] Pre-check: `last_tokens` over the ceiling returns `ceiling_reached` with no query sent and the three background counters at zero
- [ ] `capture_summary` on a session over the ceiling sends its query and is not stopped
- [ ] A stop with a background agent in the ledger waits for it as any dispatch does, then returns `ceiling_reached`
- [ ] `get_context_usage` raising fails the dispatch with `ProviderError`; `rawMaxTokens` missing does too
- [ ] Rotate line above the ceiling fails the dispatch with an error naming both keys
- [ ] Success: tests pass, plus the full `tests/pipeline` suite

**Commit**: `feat: stop a session dispatch at the context ceiling`

## Task 17: Reconnect resets the gauge and lowers the budget (D10) — Effort 2
- [ ] `_reconnect` calls `gauge.reset_connection()`
- [ ] When `base_options.max_budget_usd` is set, compute the remainder (`max_budget_usd - cost_meter.last_total`) before disconnecting
  - [ ] Zero or less: raise `BudgetExhaustedError` before the old client is disconnected; the session keeps its client and is not marked unusable
  - [ ] Otherwise disconnect, then `self.base_options = dataclasses.replace(self.base_options, max_budget_usd=remainder)`. Never mutate the options object.
- [ ] `_ensure_usable` clears `unusable_reason` before `_reconnect`. When `_reconnect` raises `BudgetExhaustedError` there, restore the previous `unusable_reason` before re-raising, so a stalled client is not marked usable.
- [ ] `compact()`: when `_reconnect` raises a `ProviderError` after a capture, attach the capture's telemetry to it (`exc.telemetry`, as `continue_until_finished` does)
- [ ] `actions/compact.py`: a `BudgetExhaustedError` from `session.compact()` is stamped with `cost_cap_stamp`, and its telemetry is recorded with `stamp` in `failed_metadata`, so the capture's spend counts toward the run's cap

The rotate emit (`emit.py` `_emit_rotate`) and summary restore (`actions/summary.py`) also reach `_reconnect`. They log and fail the step but do not stamp `COST_CAP`; deferred to #401.

## Task 18: Tests for the reconnect budget — Effort 2
- [ ] `tests/pipeline/test_sdk_budget.py`: after a reconnect the fresh client's `max_budget_usd` is the previous less the replaced connection's spend; the old options object is unchanged
- [ ] Exhausted: raises `BudgetExhaustedError` and the session still holds its connected client
- [ ] No budget set: reconnect unchanged
- [ ] `reset_connection` was called (gauge `first_tokens` cleared, counters kept)
- [ ] `_ensure_usable` on an unusable session with an exhausted budget raises and leaves `unusable_reason` set
- [ ] Compact action: a `BudgetExhaustedError` after a capture yields `failure_kind: cost_cap` and its metadata records the capture's usage
- [ ] `tests/load/test_sdk_budget_bound.py` passes unchanged
- [ ] Success: tests pass

**Commit**: `fix: grant a rotated session only the remaining run budget`

---

## Part C — Rotation loop

## Task 19: Rotation instructions and prompt (D5, D6) — Effort 2
- [ ] Create `src/squadron/pipeline/context_rotation.py`
- [ ] `ROTATION_KEEP`: the four items D5 lists, addressed to the summarizer for the session that continues the step
- [ ] `rotation_instructions(params, cwd) -> str`: `compact.instructions` rendered with `render_with_params` if set; else the template named by `compact.template`, via `load_compaction_template` and `render_instructions(template, pipeline_params=params)`. `ROTATION_KEEP` is appended in both cases. The template's `suffix` is not sent. A missing template raises `ProviderError` naming it, wrapping the `FileNotFoundError`.
- [ ] `rotation_prompt(step_prompt, interrupted) -> str`: the fixed notice with D6's three points, then `step_prompt`, then `interrupted` only when it differs from `step_prompt`
- [ ] The notice text is defined once as a constant

## Task 20: Tests for instructions and prompt — Effort 1
- [ ] `rotation_instructions`: the configured template; `compact.instructions`; a template with no `{keep_section}` slot (`minimal`); a user template of the configured name in a temp `~/.config/squadron/compaction/`; a missing template raises `ProviderError`; `ROTATION_KEEP` present and the suffix absent in each
- [ ] `rotation_prompt`: equal prompts give the step prompt once; a continuation prompt follows the step prompt
- [ ] Success: tests pass

**Commit**: `feat: add rotation summary instructions and continuation prompt`

## Task 21: `dispatch_within_ceiling` (Data Flow steps 8–13) — Effort 4
- [ ] Signature: `dispatch_within_ceiling(session, prompt, *, step_prompt, instructions, model_id, report) -> SessionReply`
- [ ] Loop per steps 8–13. `caller_prompt` is never reassigned; each rotation sends `rotation_prompt(step_prompt, interrupted=caller_prompt)`.
- [ ] `report.absorb(session.context_gauge)` in a `finally` after every `dispatch` and every `capture_summary`
- [ ] Step 10 bounds: cause noted first (`gauge.stop_cause`, else `CEILING`); `first_tokens` at or over the ceiling, or `report.rotations == MAX_ROTATIONS`, raises `ContextCeilingError` naming the numbers and `pipeline.context_ceiling_tokens` (D8)
- [ ] Blank summary text raises `ContextCeilingError`; nothing is seeded
- [ ] `seed_context(summary.text, SeedSource.COMPACT)`, then `set_model(model_id)`. A `ClaudeSDKError` from `seed_context` is re-raised as `ProviderError` with the spend so far.
- [ ] Log each rotation: INFO for `COMMIT`, WARNING for `CEILING`, texts per design § Log lines
- [ ] Combined reply: text joins only the dispatches that sent a prompt, never summary text; telemetry sums every dispatch and capture
- [ ] Any `ProviderError` leaving the loop carries the spend so far, captures included (same pattern as `continue_until_finished`)
- [ ] Read the session's three background counters immediately after each dispatch and each capture returns, add them to the loop's sums, and set the session's attributes to the sums before returning or raising

## Task 22: Tests for the rotation loop — Effort 3
- [ ] Use a scripted session double with a real `ContextGauge`
- [ ] No rotation: one dispatch, reply passed through
- [ ] Several rotations: `rotations` and `ceiling_rotations` counted by cause; the turn sent after the sixth rotation equals the one after the first
- [ ] Both bounds raise `ContextCeilingError`: first request over the ceiling; `MAX_ROTATIONS` reached
- [ ] Blank summary raises and `seed_context` is not called
- [ ] Continuation prompt carried once after a rotation
- [ ] Summary text absent from the combined reply; a JSON-reply text survives unchanged
- [ ] Telemetry and the three background counters combined over every dispatch and capture
- [ ] A capture that raises is still absorbed into the report
- [ ] `seed_context` raising `ClaudeSDKError` becomes `ProviderError` carrying the capture's spend
- [ ] A pre-check stop (no query) records a `CEILING` rotation, the fresh session is seeded with the captured summary text, and `requests` counts no request twice
- [ ] A `CEILING` rotation logs at WARNING and a `COMMIT` rotation at INFO (`caplog`)
- [ ] Success: tests pass

**Commit**: `feat: rotate the session and continue the step at the context ceiling`

---

## Part D — Dispatch integration, docs, verification

## Task 23: Dispatch callable through implement continuations — Effort 2
- [ ] `implement_progress.continue_until_finished(dispatch, reply, read_progress)`: `dispatch` is a `Callable[[str], Awaitable[SessionReply]]` in place of the session
- [ ] `_finish_implementation(context, dispatch, reply)` takes and forwards the callable
- [ ] `tests/pipeline/test_implement_progress.py`: the `continue_until_finished(session, ...)` calls pass a dispatch callable
- [ ] Success: implement-progress tests pass

## Task 24: `_dispatch_via_session` integration — Effort 3
- [ ] After the model switch: create a `ContextReport` before the `try` that catches `ProviderError`. Inside that `try`, render `rotation_instructions(params, cwd)` with `asyncio.to_thread`, so a missing template fails through `_provider_failure` with the block; then bind `dispatch_within_ceiling` (e.g. `functools.partial`) to the session, step prompt, instructions, model and report
- [ ] Send the step prompt through the bound callable and pass the same callable to `_finish_implementation`
- [ ] Call `stamp_context` at the call site on four results, per design § Step metadata: provider failure (on the result `_provider_failure` returns), CLI-error result, unfinished-tasks failure, success. The `set_model` failure gets no block.
- [ ] `_provider_failure` applies `context_ceiling_stamp(exc)` beside its two existing stamps; signature unchanged
- [ ] Success: pyright clean and the existing dispatch tests pass

## Task 25: Integration tests for dispatch — Effort 2
- [ ] In `tests/pipeline/actions/test_dispatch_session.py`: each of the four results carries the `context` block with the design's fields; the `set_model` failure carries none
- [ ] A `ContextCeilingError` yields `failure_kind: context_ceiling` with the block
- [ ] A rotation during an unchecked-items continuation sends the continuation prompt to the fresh session and the step still ends with every item checked
- [ ] A rotation into an exhausted budget yields `failure_kind: cost_cap` and the session still holds its connected client
- [ ] A missing summary template yields a provider failure carrying the block
- [ ] A reconnect failure during a rotation yields a provider failure carrying the block and the spend, the capture's included
- [ ] The step's recorded usage includes the summary captures
- [ ] Success: tests pass, plus the full `tests/pipeline` suite; `sq run P6 --validate`, `P56 --validate` and `P456 --validate` pass with no config set

**Commit**: `feat: enforce the context ceiling on session dispatch steps`

## Task 26: Docs, changelog and verification walkthrough — Effort 2
- [ ] `docs/PIPELINES.md`: the three keys next to the existing pipeline keys, the two lines, and the `context` metadata block
- [ ] `CHANGELOG.md` `[Unreleased]`: one short user-facing bullet (long implement steps rotate the session instead of failing at the window)
- [ ] Run the full test suite once; ruff format, ruff check, pyright clean
- [ ] Re-run the two probe commands from design § Verification Walkthrough; output matches the design
- [ ] Create a scratch project with a small Phase 6-ready slice whose task file has several `**Commit**:` markers, as slice 947's walkthrough did. No real slice is touched.
- [ ] Run walkthrough steps 2–5 with `--model haiku`. Record each step's observed log lines and `context` block.
  - [ ] Step 2–3: rotation at a commit, `rotations ≥ 1`, `ceiling_rotations == 0`
  - [ ] Step 4: rotation at the ceiling, `ceiling_rotations == rotations`, WARNING logged
  - [ ] Step 5: failure bound, `failure_kind: context_ceiling`, `rotations: 0`, message names the key; both keys unset afterwards
- [ ] Update the design's Verification Walkthrough with the commands as run and the observed output. Fix any command that turned out wrong.
- [ ] Success: each step's expected output was observed, or the mismatch was fixed and the step re-run

**Commit**: `docs: document context ceiling and record slice 951 walkthrough`

## Task 27: Measurement on a long amoeba implement step — Effort 2
- [ ] Run the implement step of the precondition's amoeba slice at the default config
- [ ] Extract the `context` block and `usage` as in walkthrough step 3
- [ ] Build the table from Success Criteria: requests, peak and mean context, rotations, ceiling rotations, context at each rotation, cost, cost per checked item, beside the baseline, counted from that run's amoeba session transcript, not a squadron run file (design § Success Criteria) (`run-20261123-p6-ca3ac353`: 497 requests, peak 976,721, mean 541,092, $35.23, 170 items)
- [ ] Read the run for redone work after each rotation, and record how many rotations the ceiling forced
- [ ] Post the table and the redone-work finding on issue #394
- [ ] Add the table and the issue comment link under the measurement item in the design's Success Criteria
- [ ] Success: the step finished and the results are on #394

**Commit**: `docs: record slice 951 context ceiling measurement`
