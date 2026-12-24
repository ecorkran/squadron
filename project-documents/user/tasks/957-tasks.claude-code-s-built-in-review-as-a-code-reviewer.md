---
docType: tasks
slice: claude-code-s-built-in-review-as-a-code-reviewer
project: squadron
lld: user/slices/957-slice.claude-code-s-built-in-review-as-a-code-reviewer.md
dependencies:
- 434-recipe-reviews-in-pipelines
- 435-repeated-reviewers-and-finding-dedupe
- 953-a-verifier-decides-which-code-findings-gate
- 954-later-review-rounds-look-only-at-what-changed
- 955-review-precision-from-what-happened-to-each-finding
projectState: 0.26.1 released; slice 957 design complete (review CONCERNS); no 957
  code exists
dateCreated: 20261223
dateUpdated: 20261224
status: not_started
turns: 75
promptTokens: 7346126
cachedTokens: 6910167
cacheWriteTokens: 435901
completionTokens: 78040
durationSeconds: 639.4
costUsd: 6.43067
usageRounds: 2
pricedRounds: 2
usageByModel:
  claude-opus-5-6:
    rounds: 2
    costUsd: 6.430670599999999
    completionTokens: 78040
revision_number: 1
---

# Tasks: Claude Code's Built-In Review as a Code Reviewer

## Context Summary

- A recipe reviewer can name `command: code-review`. Squadron then runs Claude Code's `/code-review` through the SDK provider on the resolved diff range, reads the structured answer from the message stream and turns it into a `ReviewResult`. Merge, round rules, records and the revise loop stay as they are.
- The slice design (`lld` above) governs; a task that implements a decision cites it (D1–D10). Read that part first.
- Order: request, answer and provider options (1–3), recorded streams (4), agent (5–6), shared pieces moved without a change in behavior (7), the command review (8–9), the recipe option and its refusals (10–12), the shipped recipe (13–14), live checks and docs (15–16), the measurement and the `P6` run (17–18), defaults (19), validation (20).
- No shipped recipe uses the command until Task 14, and no default changes before Task 19.
- `sdk/agent.py`, `review_client.py` and `parsers.py` are over the file-size guideline: put logic in the new modules and only calls there.
- **Decided here, with the design updated to match:**
  - Also refused (D2): an alias with `tool_use = false`, and `--rules-dir`. A step's `allowed_tools` list does not reach the command; one WARNING says so.
  - `StructuredOutput` is not counted as a tool call; tokens come from the difference of `model_usage`, a running total per connection; turns are the subagent's distinct message ids (D3).
  - The "no tool call succeeded" check counts the calls of the attempt that answered. An error on the second attempt still carries the first one's cost (D4).
  - Backticks in added text become single quotes (D6).
  - A failed recipe review still writes its JSON with verdict UNKNOWN, so `review.py` must not count that file as a review (D10).
  - The old local branch of slice 946 is renamed for the `P6` run, or `P6` would enter it and skip the implementation (D10).
  - `rulesSource` is `none` when a recipe sends no rules, beside the empty `projectRules` (D6).
  - The `review` pipeline keeps `haiku-line-pass`, as the design's scope says, so it no longer runs what `P6` runs once the default changes.
- Consequence of the new default: a slice benchmark recorded with `haiku-line-pass` refuses new replays (`refuse_changed_reviewer` in `benchmark/replay_review_loop.py`), as it does after any reviewer change. The CHANGELOG says so.
- **Existing tests:** mechanical updates (a moved name, a changed signature, a pinned set, count or text, a patch target) are made in the task that makes the change. A test changes what it asserts only where a named design decision reverses the behavior it pins; note each such test under the task. Tests named below are examples, not the whole list.
- **Every task** ends with `ruff format`, `ruff check`, `pyright` (zero errors) and the touched area's tests passing. Markers sit at the working points between groups of tasks.
- Next: whatever the maintenance plan names after entry 50. Slice 956 can use the recipe.

## Task 1 — The command line (`review/command_review/request.py`)

- [ ] **1.1 Create the pure module** (D5, D6). It runs no git and reads no file
  - [ ] The command name `code-review`, the flags `--max-findings all --include-nits --include-pre-existing`, and the fixed sentences are each defined once, here
  - [ ] A function builds one line from effort, range, exclusions, earlier findings and ruling: `/code-review <effort> <flags> <range> -- . <exclusions> <added text>`, each exclusion as `:!<pattern>`
  - [ ] The effort is an `Effort`; `None` and `Effort.none` raise `ValueError`
  - [ ] Added text appears only when there are earlier findings or a ruling, in D6's order, and ends with D6's fixed last sentence. Earlier findings are split on newlines and numbered, not parsed; the `(none)` that `render_earlier_findings` gives for an empty list counts as no findings, but the instruction to report only defects in this diff's lines stays
  - [ ] In added text all whitespace runs become one space, a zero-width space goes between every two adjacent dashes, and a backtick becomes a single quote
- [ ] **1.2 The exclusion list**
  - [ ] A function takes the template's `diff_exclude_patterns` and returns it without `*.yaml`, `*.yml`, `*.toml` and `*.json` (one constant), plus `DOCS_ROOT` when the caller says to exclude it
- [ ] **1.3 Tests** in `tests/review/command_review/test_request.py` (new package with `__init__.py`)
  - [ ] First round, later round, ruling only, and both; the result has no newline
  - [ ] An earlier finding titled `` `--fix` is ignored ``: the text contains no `--fix` and no backtick; `---` has no two adjacent dashes left
  - [ ] The flags come before the range, and nothing after the range contains `--` except the pathspec separator
  - [ ] `*.md` stays excluded and `*.yaml` does not; the docs root is there only when asked for
  - [ ] Effort: 2

## Task 2 — The answer's models and mapping (`review/command_review/answer.py`)

- [ ] **2.1 Pydantic models and schema** (D3)
  - [ ] Models for the answer and one finding with D3's fields, all required, extra fields forbidden; `summary` has at least one character; `category` is `ReviewCategory`
  - [ ] The JSON schema is generated from the models. `diff_read` carries D3's description
- [ ] **2.2 Mapping to `ReviewFinding`**
  - [ ] One severity table: `important` and `pre_existing` to CONCERN, `nit` to NOTE
  - [ ] Title: the summary's first sentence without a leading `[severity]` tag. Description: the whole summary, a blank line, the failure scenario
  - [ ] Location: `file:line`, or `file` when `line` is null or below 1. An absolute path inside the checkout becomes relative, comparing resolved paths (macOS `/tmp` is `/private/tmp`); a leading `./` is dropped; an empty file gives `UNVERIFIED_LOCATION`
- [ ] **2.3 What squadron adds, as one hash** (D8)
  - [ ] A function returns a sha256 over the schema, the flags and the fixed sentences. Both modules' constants feed it
- [ ] **2.4 Tests** in `tests/review/command_review/test_answer.py`
  - [ ] Each severity; each location case above; a tagged and an untagged summary; a one-sentence and a longer one
  - [ ] An unknown severity, a missing field and an extra field each fail validation
  - [ ] The schema's category values equal `ReviewCategory`'s, and the hash changes when a flag or a schema field does
  - [ ] Effort: 2

## Task 3 — Provider options and the one config builder

- [ ] **3.1 New fields and names**
  - [ ] `AgentConfig.command_output_schema: dict | None = None` and `AgentConfig.unapproved_tools: list[str]`, empty by default, each with a comment (D3, D7)
  - [ ] `providers/base.py`: metadata keys for the command's answer and the CLI version
  - [ ] `providers/errors.py`: `ReviewNotPerformedError(ProviderError)`
- [ ] **3.2 `ClaudeSDKProvider.create_agent`**
  - [ ] SDK `tools` is `allowed_tools` plus `unapproved_tools`, translated; SDK `allowed_tools` is `allowed_tools` alone; `tools_given` lists both. The #69 comment says when they differ
  - [ ] With a schema, `output_format` is `{"type": "json_schema", "schema": ...}`
- [ ] **3.3 `command_agent_config` in `review/command_review/config.py`** (D7), the only place these options are written. Tasks 4, 8 and 15 call it
  - [ ] Its inputs are the review's `cwd` (in `sq review pr` the pull request's worktree), the provider profile, the model, the effort and the output budget. Credentials are `profile_credentials(profile)` and the mode
  - [ ] `allowed_tools` is `[read_file, grep, list_files]`, passed through `resolve_effective_tools`; `unapproved_tools` is `[bash]`. An emptied list raises, since Task 11 refuses such an alias earlier
  - [ ] `permission_mode` is `dontAsk`; `claude_settings` is `json.dumps` of D7's object; setting sources are empty; auto-memory is off; the system prompt is the default one, as in the trial; the schema is Task 2's
  - [ ] The mode is `client`, as for every review. There a throttle goes on reading the same command's stream, so an answer or tool call is never left over from another run of the command
- [ ] **3.4 Site guards.** The new `AgentConfig` call is registered in `tests/tools/test_effective_tools.py`, `tests/providers/test_effort_inventory.py`, and `tests/providers/agent_config_sites.py` with the settings-policy and credentials tests that use it
- [ ] **3.5 Tests** in `tests/providers/sdk/test_provider.py` and `tests/review/command_review/test_config.py`
  - [ ] With both new fields unset, the options are what they were, and `tools` equals `allowed_tools`
  - [ ] The builder's config through the provider: Read, Grep, Glob and Bash in `tools`; Bash not in `allowed_tools`; the schema in `output_format`; `settings` parses to D7's object; `dontAsk`; the effort; `cwd` is the given one
  - [ ] Effort: 2

**Commit**: `feat: add the code-review request, answer schema and SDK options`

## Task 4 — Recorded message streams

- [ ] **4.1 A recorder** `tests/providers/sdk/fixtures/record_command_streams.py`
  - [ ] It runs Task 1's line with the options `ClaudeSDKProvider` makes from `command_agent_config`, with a wrapper around the SDK's transport that writes every raw message as one JSON line. It is a script, never collected by pytest
  - [ ] It uses a scratch git repository it creates in a temporary directory, and claude-sonnet-5-6
  - [ ] It writes the recorded Claude Code version once, to `command_stream_version.json`
- [ ] **4.2 Record five streams** as `command_<name>.jsonl`: a good answer with at least one finding; `diff_read: false` (a range that does not exist); no structured answer; a top-level answer (a command name that does not exist, so the session's model answers); a login failure (an empty `CLAUDE_CONFIG_DIR`, with `ANTHROPIC_API_KEY` and `CLAUDE_CODE_OAUTH_TOKEN` unset, as in walkthrough step 3; the stream must contain the login message)
  - [ ] Confirm the CLI accepts the generated schema, including its `$defs`

  When a stream cannot be produced live, build it from the good one by removing or editing the `StructuredOutput` call and its result, and say so in the README. When the CLI refuses `$defs`, inline them in Task 2's schema function.
- [ ] **4.3 Sanitize**
  - [ ] Paths, session, message and task ids, account and rate-limit values are placeholders; the `init` message keeps only its type, subtype, session id, model and `claude_code_version`
  - [ ] A search of the files for the home directory, the user name and the email finds nothing
- [ ] **4.4 A loader** in `tests/providers/sdk/command_streams.py` that parses a file with the SDK's own message parser and returns the messages
- [ ] **4.5 `fixtures/README.md`** gains a section: how to record, the version, what was edited
- [ ] **4.6 The version test** (D8), `tests/providers/sdk/test_command_stream_version.py`
  - [ ] It compares the installed SDK's `_cli_version.__cli_version__` with the recorded version. Its failure message says to record the streams again and to repeat D10's measurement
  - [ ] Effort: 3

**Commit**: `test: record code-review message streams`

## Task 5 — Readers of a command's answer

- [ ] **5.1 `providers/sdk/command_answer.py`** (new)
  - [ ] The tool name `StructuredOutput` is defined once, here
  - [ ] It keeps the last `StructuredOutput` input from a message with `parent_tool_use_id` set, and forgets it when that call's result is an error. A top-level call is never kept
  - [ ] It keeps the subagent's model ids (not `<synthetic>`), its distinct message ids for the turn count, and `claude_code_version` from the `init` message
- [ ] **5.2 `usage.py`: tokens of a command run**
  - [ ] A function sums `inputTokens`, `outputTokens`, `cacheReadInputTokens` and `cacheCreationInputTokens` over the models in `model_usage`, read as defensively as `read_result_usage`
  - [ ] A per-connection meter returns the difference since the last result, reset like `SessionCostMeter`. The module docstring, which says `model_usage` is never read, is corrected
- [ ] **5.3 `review/turn_capture.py`**: `TurnCapture` gains the command's answer, the CLI version and the text of the last result message, which `collect_turn` otherwise skips as a duplicate. All default to `None`; the prose parts do not change
- [ ] **5.4 Tests** in `tests/providers/sdk/test_command_answer.py`, which feed Task 4's streams and edited copies of them to the reader, and in `test_usage.py` and `tests/review/test_turn_capture.py`
  - [ ] Good stream: answer, model, version and message ids. The top-level, no-answer and login streams: no answer
  - [ ] A subagent answer followed by a top-level one: the subagent's. Two subagent answers, the first with an error result: the second
  - [ ] Two running totals: the second reports only its own tokens
  - [ ] Each new `TurnCapture` field is read when stamped; an ordinary SDK review's `raw_output` is as before
  - [ ] Effort: 2

## Task 6 — The agent reads a command run

- [ ] **6.1 `agent.py` and `api_error.py`**. A command run is one whose options have an `output_format`, which only a `command_output_schema` sets
  - [ ] The reader of 5.1 is reset at the start of each `handle_message`, like the agent's own counters; the meter of 5.2 is created and replaced beside `SessionCostMeter`
  - [ ] In a command run: `StructuredOutput` calls and their results are left out of the tool counts and the tool record; answering models, turns and tokens come from 5.1 and 5.2; the final message's metadata carries the answer and the CLI version
  - [ ] In a command run `api_error_from_reply` also returns an error for a subagent's message; in every other run it still returns `None` for one
- [ ] **6.2 Tests** in `tests/providers/sdk/test_agent_command_run.py`, with a client that replays Task 4's streams
  - [ ] Good stream: the final message has the answer, version, tokens and turns above 0, and no `StructuredOutput` in the counts or the record
  - [ ] A subagent message with a typed API error raises that error
  - [ ] Two results on one connection: the second reports only its own tokens and cost
  - [ ] A rejected rate-limit event goes through the existing backoff without a second query, before the answer and after it, and the answer is stamped once. When the retries run out the error is the plain `ProviderError` that client mode raises for every review
  - [ ] The stream ends after the answer with no result message: no answer is stamped
  - [ ] The existing `test_agent.py` and `test_api_error_reply.py` pass unedited
  - [ ] Effort: 2

**Commit**: `feat(sdk): read a command's structured answer from its subagent`

## Task 7 — Move the shared pieces, with no change in behavior

- [ ] **7.1 `review/cited_paths.py`**
  - [ ] `_check_cited_paths` becomes `check_cited_paths`, with `_resolve_under`, `_count_lines` and their constants
  - [ ] It needs `location_path`, `location_span`, `location_line` and `UNVERIFIED_LOCATION`, which `parsers.py` defines and also uses. Move those and their patterns too, and have `parsers.py` import them, so there is no import cycle
  - [ ] Every module in `src/` and `tests/` that imports a moved name from `parsers` imports it from `cited_paths` (for example `rounds/gating_scope.py`, `addressed/screens.py`, `metrology/audit_parse.py`)
- [ ] **7.2 Its tests**: `tests/review/test_parsers.py` and the other tests that use a moved name change only their imports, the patch target of `_MAX_LINE_CHECK_BYTES`, and their log filters
  - [ ] The moved warnings now log as `squadron.review.cited_paths`. Every test that captures or filters on `squadron.review.parsers` and looks for "does not exist on disk" or a line-count message also reads the new logger, the ones that assert no warning included, or those would pass without checking anything
- [ ] **7.3 `review/agent_call.py`** (D4), moved out of `run_review_with_profile`
  - [ ] Create the agent, read the deadline, run the caller's turns on a `TurnCapture`, shut down, time and price the call; on a `ProviderError` set its duration, cost and basis and re-raise it
  - [ ] Stamping duration, turns, usage, cost, tool telemetry and answering models on the result, and the two WARNINGs about a substituted model and several models, move too, so the command review does not copy them
  - [ ] `_collect_review` and prompt building stay in `review_client.py`; the provider is still looked up there and passed in
- [ ] **7.4 Its tests**
  - [ ] `tests/review/test_review_client.py` passes with only patch targets changed (`TestRunCost` patches the module's `time`)
  - [ ] `tests/review/test_agent_call.py` (new): the agent is shut down after success, after a `ProviderError` and after a cancellation
  - [ ] Effort: 3

**Commit**: `refactor(review): extract the cited-path check and the call lifecycle`

## Task 8 — `run_command_review`: the call and the result (`review/command_review/run.py`)

- [ ] **8.1 The call**
  - [ ] The signature equals `run_review_with_profile`'s. `rules_content` is not sent (D6); a given `allowed_tools` is not applied and logs one WARNING
  - [ ] Off the event loop: it computes the exclusions, checking with `changed_paths` that something is left; when only files under the docs root are left, the docs root is not excluded (D5). An empty list raises `EmptyDiffError`; `None`, which means git failed, raises `EmptyScopeError` with the case `UNCOMPUTABLE`, as `resolve_round` does
  - [ ] It sends Task 1's line on the config of Task 3's builder, through `agent_call.py`. The line is logged at DEBUG, the number of failed or refused tool calls at INFO
- [ ] **8.2 The result**
  - [ ] Findings from Task 2, then `check_cited_paths`; verdict `verdict_from_findings`, source DERIVED; `raw_output` is the answer as JSON; `categories_normalized` is true; `injected_files` is empty; requested and answering model, profile, effort and settings sources are set
  - [ ] `ReviewResult` gains one optional field, a small frozen dataclass with the command, the effort and the CLI version. It is not in `to_dict()`
- [ ] **8.3 Tests** in `tests/review/command_review/test_run.py`, with a real git repository and a scripted SDK client that replays streams
  - [ ] The signature equals `run_review_with_profile`'s
  - [ ] Good stream: findings with `location_verified` set, model, version, cost
  - [ ] `diff_read: true`, no findings, tools used: PASS
  - [ ] A diff of `.py` and `.yaml` files: `.yaml` is not excluded. Only files under the docs root reviewable: the docs root is not excluded; with others it is
  - [ ] An empty range and a range git cannot read give the two different errors, with no call
  - [ ] Effort: 3

## Task 9 — `run_command_review`: attempts and failures

- [ ] **9.1 Attempts** (D4)
  - [ ] Both attempts and all four checks of 9.2 run inside the turns that `agent_call.py` awaits, so an error from any of them leaves through its `ProviderError` branch, which sets duration, cost and basis
  - [ ] Before each attempt the capture's answer and last-result text are cleared. After it, no result text means the stream ended with no result message: `ReviewNotPerformedError` at once
  - [ ] A result message with no answer is followed by the same line once more on the same agent. Nothing else is tried again
- [ ] **9.2 `ReviewNotPerformedError`** for each of D4's four conditions. The message names the condition, then the CLI's own reply, shortened
  - [ ] `TurnCapture` sums tool calls over both attempts, so the tool check takes the successful calls after the attempt that answered minus those before it
- [ ] **9.3 What a failure cost**
  - [ ] A `ProviderError` that leaves the attempts gets the capture's telemetry and tool-call count added to its own, or in place of none; with an empty capture it stays as it is. This is in `run.py`, before the error reaches `agent_call.py`, which prices the sum; errors of ordinary reviews do not change
- [ ] **9.4 Tests** in `tests/review/command_review/test_attempts.py`
  - [ ] `diff_read: false`; an answer that does not match the schema; no successful tool call; the top-level stream: each not performed. The login stream fails with the login text in the message
  - [ ] No answer, then a good one: the second one's findings and the cost of both. No answer twice: not performed, with cost, duration and tool calls on the error
  - [ ] The first attempt reads the diff and does not answer, the second answers with no tool call: not performed
  - [ ] The stream with no result message: not performed, and the line was sent once
  - [ ] The second attempt ends in a process error: the error carries both attempts' cost
  - [ ] The deadline passes: `ProviderTimeoutError`. The process exits: `ProviderAPIError`. The connection drops: `ProviderError`
  - [ ] Effort: 3

**Commit**: `feat(review): run Claude Code's code-review as a reviewer`

## Task 10 — The recipe option, its identity and the runner

- [ ] **10.1 `recipes/recipe.py`** (D1, D2)
  - [ ] `ReviewerOptions.command`, whose one allowed value is Task 1's constant. With `tools: false` or with `rules` the recipe does not load, and the error names the reviewer and the reason
  - [ ] `Recipe.sends_rules`: false when every reviewer is a command
- [ ] **10.2 Identity** (D8)
  - [ ] `recipe_hash` includes `command` only when set (`_options_content` in `recipe_record.py`)
  - [ ] `StageConfig.command`, default `None`, enters `config_key` only when set, under its own name so it cannot be read as a `rules_hash`
  - [ ] `planned_stages` uses Task 2's hash in place of the template's for a command reviewer
- [ ] **10.3 The runner**
  - [ ] `RecipeReviewCall.command_call`, default `None`; `_run_reviewer` uses it for a reviewer with `command`, with the arguments it already builds
  - [ ] `run_recipe` raises before any call when the recipe has a command and there is no `command_call`, as it does for a missing dedupe call
  - [ ] `recipe_review_request` sets it to `run_command_review`
- [ ] **10.4 Tests** in `tests/recipes/`
  - [ ] An unknown command value; `command` with `tools: false`; `command` with `rules`; `sends_rules` for a command recipe, a mixed one and an ordinary one
  - [ ] `test_identity_pins.py` passes without edits. A recipe with `command` has another hash and another stage key than the same one without, and a stored `StageConfig` with no `command` still loads
  - [ ] The runner sends a command reviewer to `command_call` and its neighbor to `review_call`; `repeat: 2` calls it twice; a `ReviewNotPerformedError` gives a failed stage with cost, duration and tool calls, logged at WARNING
  - [ ] A two-reviewer recipe whose command reviewer fails is incomplete and never PASS; a single one is UNKNOWN
  - [ ] Effort: 3

## Task 11 — Refusals the recipe decides

- [ ] **11.1 `recipes/model_ref.py`** (D2)
  - [ ] In `check_recipe_members`, so a pipeline is refused when it loads: a command reviewer whose alias is not on an SDK profile, has `tool_use = false`, or sets no effort or `none`
  - [ ] In `validate_recipe_review`: a template other than `code`; no diff
- [ ] **11.2 `benchmark/recall/recipe_dirs.py`** refuses a recipe with `command`, naming the key; `run`, `label` and the case-set report all load through it
- [ ] **11.3 Tests**
  - [ ] `tests/recipes/test_model_ref.py`: each refusal names the recipe, the reviewer and the reason; a valid one passes; a loader check with no template refuses the alias cases
  - [ ] `tests/benchmark/recall/test_repeat_dedupe_refusal.py`: a `command` row
  - [ ] Effort: 2

## Task 12 — Refusing the caller's own rules

- [ ] **12.1 `recipes/model_ref.py`** (D2): `validate_recipe_review` refuses a command recipe when the caller gave rules, a new keyword that defaults to false and that `resolve_review_model_ref` passes on
- [ ] **12.2 Who says so**
  - [ ] `sq review code` and `sq review pr`: `--rules`, `--rules-dir`, or `default_rules` in config, and none of them under `--no-rules`. The `rules_dir` config key does not refuse: it says where squadron finds the project's rules (D2). Through a new `_run_review_command` parameter and `_classify_or_exit`
  - [ ] The pipeline review action and the pre-run classification: a `rules_content` in the step's config or the run's params, looked up as `_explicit_step_profile` in `classification.py` looks up the profile
- [ ] **12.3 Tests**
  - [ ] `tests/cli/test_review_recipe.py` and `tests/cli/test_review_pr.py`: `--rules FILE`, `--rules-dir` and `default_rules` each exit 1 with no call; project rules that squadron finds itself, also through the `rules_dir` config key, do not refuse
  - [ ] `tests/pipeline/`: a step with `rules_content` is refused before the run starts and at the step
  - [ ] Effort: 2

**Commit**: `feat(recipes): add the command reviewer option and its refusals`

## Task 13 — What the review file says

- [ ] **13.1 The line** (D8): `recipe_merge.render_stage_section` writes one line under the stage table for each finished run of a command reviewer, with D8's text and the model that answered. A repeated reviewer's line names its run
- [ ] **13.2 Rules** (D6), when the recipe's `sends_rules` is false
  - [ ] `cli/commands/review_recipe.py` and `pipeline/actions/review.py` set `projectRules` to an empty list
  - [ ] `RecipeReviewInfo.sends_rules`, true by default, is set by `merge_recipe` from a new keyword. When it is false, `format_review_markdown` in `review/persistence.py` replaces `rulesSource` in what `target.frontmatter_fields()` returned with `none`. Every target's fields, `PrTarget`'s included, are rendered there, so the places that build the targets do not change
- [ ] **13.3 Tests**
  - [ ] `tests/recipes/test_recipe_merge.py`: the line with its values; none for a failed stage; sections of recipes without a command unchanged
  - [ ] `sq review code`, `sq review pr` and a pipeline review: `projectRules: []` and `rulesSource: none` for a command recipe in a project with matching rules; the rule files and their source for a recipe that also has an ordinary reviewer
  - [ ] Effort: 2

## Task 14 — The shipped recipe, end to end

- [ ] **14.1 `src/squadron/data/recipes/claude-code-review.yaml`** as in D1, with a comment on what it runs and what it needs (a Claude login). No `keep_categories`
- [ ] **14.2** Add it to `SHIPPED` in `tests/benchmark/recall/test_recipe.py`
- [ ] **14.3 Tests through both entry points**, with the scripted SDK client of Task 8
  - [ ] `sq review code --diff ... --model claude-code-review`: the review file has the line, the findings and the verdict; the record has `command`
  - [ ] A failed login: verdict UNKNOWN, exit 1, the login text in the output
  - [ ] A diff of only `.md` files and one of only `.yaml` files are refused with no call in `sq review code`, `sq review pr` and a pipeline review; `sq review slice` with the recipe is refused
  - [ ] Gating (D3): a `pre_existing` finding on a changed line gates; one far from the change moves to "Outside the change"; an `important` one far away moves too; one with `line: null` in a changed file gates
- [ ] **14.4 Later rounds**, in `tests/pipeline/test_command_review_rounds.py`: a revise loop shaped like `P6`'s, with real git, a scripted client and a faked judge and reviser, as in `test_later_round_executor.py`
  - [ ] The second round's line has the round's range and the earlier finding's title; the file has the "Earlier findings" table, and a finding still open is carried
  - [ ] The outcome record (955) names the recipe and `sonnet-high`
  - [ ] Effort: 3

**Commit**: `feat: ship the claude-code-review recipe`

## Task 15 — Live checks

- [ ] **15.1 `tests/providers/sdk/test_command_limits_live.py`**, skipped unless `SQ_LIVE_SDK=1`, with the marks and `HOME` handling of `test_tool_less_live.py`
  - [ ] Its config comes from Task 3's `command_agent_config`, in a scratch repository. It asks for one network command, one write and one outside read from D7's list
  - [ ] It asserts that each was tried and refused, and that `git status` and the file list are unchanged. A command that was never tried fails the test with a message that says so

  When the reviewer does not follow the added text, ask with a plain prompt in place of the command line and keep the rest of the config: the limits are the config's.
- [ ] **15.2 Run steps 1 to 4** of the design's Verification Walkthrough with the branch's own `sq`; step 4 is the test of 15.1. Record the verdict, the finding count, the cost, the time and the Claude Code version here
  - [ ] Each step gives what the design says. When a step finds a bug in this slice's code, fix it with a test and run the step again
  - [ ] Put back slice 955's review file and delete the archived copy step 1 made; `git status` shows neither
  - [ ] Correct the walkthrough in the design to what was run
  - [ ] Effort: 2

## Task 16 — Docs for the option and the recipe

- [ ] **16.1 `docs/PIPELINES.md`**, Recipe reviews
  - [ ] The `command` option and what it refuses; the recipe in the shipped list; severity mapping and that this reviewer alone never gives FAIL; only CLAUDE.md rules are read, so other project rules no longer gate; what is excluded; Sonnet and Opus as the measured models
  - [ ] The tool limits (D7): it reads the checkout, runs only the shell commands Claude Code classes as read-only, and is refused writes, network commands and reads outside the checkout. A step's `allowed_tools` does not change them and logs a WARNING
- [ ] **16.2 `docs/COMMANDS.md`**: `--model claude-code-review` in `sq review code`; in `sq review pr`, that the command reads CLAUDE.md from the pull request's own checkout, so its author can steer the result, and that the title and discussion are not sent
- [ ] **16.3 `README.md`** and **`CHANGELOG.md`** `[Unreleased]`: one entry each for the recipe and the option. No default is described as changed yet
  - [ ] Effort: 2

The trial README already says that about half the summaries began with a severity, so that correction needs no task.

**Commit**: `docs: describe the claude-code-review recipe`

## Task 17 — The measurement

- [ ] **17.1 `review.py`** (D10)
  - [ ] `--notes` is taken out of the arguments before the positional ones are read. With it NOTE findings are written too; without it the output is as before
  - [ ] Each comment row also has the finding's severity
  - [ ] A review whose JSON is missing, cannot be parsed or has verdict UNKNOWN is not a review: its JSON is deleted, so `score.py` never reads it, it is run again by the next call, and its case is printed as failed with a total at the end
- [ ] **17.2 `score.py`**: for a run whose rows have a severity, it also prints the count without NOTE findings. `judge.py` needs no change
- [ ] **17.3 Check both without a model call**
  - [ ] `score.py` on the stored runs still prints the README's 182 and 254. Their judged files are in `~/.config/squadron/gauntlet-20261223/`: `judge-haiku-line-pass-1.jsonl` and `judge-builtin-claude-sonnet-5-6-high-1.jsonl`
  - [ ] `review.py` in a temporary work directory with three fake results (good, UNKNOWN, cut-off JSON) and a stub in place of `sq` runs only the last two again; when the stub fails too, only the good JSON is left

**Commit**: `docs: score command reviews in the gauntlet scripts`

- [ ] **17.4 Run** the design's walkthrough step 5: `W` is `~/.config/squadron/gauntlet-20261223/work`, `G` is `~/.config/squadron/gauntlet-20261223/repo`, `S` the script directory. Start the reviews in the background. Do not change `src/` while they run: the branch's `sq` runs from it
  - [ ] After the first pass of each run, note how many reviews failed. Call the script again until both runs have all 123
  - [ ] Judge both runs. `judge.py` keeps every reply, so a call that was cut off is continued by calling it again
- [ ] **17.5 Score and decide** with D10's rule on the "found" counts `score.py` prints: `(run 1 + run 2) / 2 >= 268 - abs(run 1 - run 2)`
- [ ] **17.6 Record in the trial README**: each run's count, the mean, the difference and the rule's outcome; the 95% range against the published run; high-severity bugs missed; the count without NOTE findings; cost and median time a review; failures of the first pass; what running it through squadron takes
  - [ ] Counts, range, cost and time are the ones `score.py` printed
  - [ ] Effort: 3

  When it cannot be finished, D10 says what to do: record how far it got and why, leave 17.4 to 17.6 and Task 19 unchecked with the defaults as they are, write a `BLOCKED:` line only for missing access, and go on with Tasks 18 and 20.

## Task 18 — One real slice through `P6`

- [ ] **18.1 Clear what an earlier attempt left**: when `parked-957-946` or the `scratch-957-p6` worktree or branch exists, run the design's cleanup block (walkthrough step 6) first, line by line. A line fails when its object was never made; go on to the next, and always run the last one, which renames the old branch back
  - [ ] Never delete the `946-slice...` branch while `parked-957-946` does not exist: it is then the original
- [ ] **18.2 Run** the commands of walkthrough step 6 as written: rename the old branch, add the worktree at `3bf36b69e`, register it, set its integration branch, then, in the background, `$SQ run P6 946 -p review-model=claude-code-review -p merge=false`. Do not change `src/` in the main checkout while it runs
  - [ ] The run reaches its end or a normal loop pause. Every code review file names the command, the effort, the model and the version. Nothing was merged into `scratch-957-p6`
  - [ ] When there was a second round, its file has the "Earlier findings" table. When there was none, write that here; Task 14 covers it
  - [ ] A failure in this slice's code is fixed with a test, and the run repeated from 18.1
- [ ] **18.3 Record in the trial README**: rounds, verdicts, findings by outcome, review cost and time, and how the run ended
- [ ] **18.4 Clean up** with the design's block
  - [ ] `git worktree list` shows no `squadron-957-p6` and `cf worktree list` no `scratch-957-p6`; the `946-slice...` branch is at `8f856b42`; no `parked-957-946` or `scratch-957-p6` branch is left
  - [ ] Effort: 2

**Commit**: `docs: record the measurement and the P6 run of the built-in review`

## Task 19 — Apply D10's decision

- [ ] **19.1 Act on the outcome of Tasks 17 and 18**, and write here which case it was

  Passed, when the rule of 17.5 holds and the first two checks of 18.2 do:
  - `claude-code-review` becomes `review-model` in `P6.yaml`, `code-review-model` in `P56.yaml` and `P456.yaml` (all in `src/squadron/data/pipelines/`), and `CODE_DIFF_REVIEW_MODEL`
  - `_code_review_model` also takes "own rules" from Task 12. When the caller gave rules and named no model it returns a second constant, `CODE_OWN_RULES_REVIEW_MODEL = "haiku-line-pass"`. `--max` passes false: `validate_max_options` refuses `--rules` and `--rules-dir` with it, and the loop does not read `default_rules`
  - The YAML comments and the constants' comments say what the new default is, what it needs, and that `haiku-line-pass` is the way back. `P6.yaml` keeps its explanation of `haiku-line-pass`, because the comments in `implement.yaml` and `implement-plan.yaml` point to it. The comment in `review.yaml`, "The reviewer P6 runs", becomes "The reviewer `implement` runs"

  Otherwise: no default, code or test changes. `docs/PIPELINES.md` says the recipe is not a default and why, and 19.2 and 19.3 are checked off with a note that nothing changed.
- [ ] **19.2 Tests**
  - [ ] Those that pin the old default change what they assert, by D10: the `P6`, `P56` and `P456` rows of `test_builtin_pipelines.py`, `test_model_resolution.py`, the two no-model tests in `tests/cli/test_review_recipe.py`, the reviewer in `tests/benchmark/test_slice_pipeline_end_to_end.py` (one reviewer, so no `+` in its model), and `test_review_pipeline_defaults_to_the_p6_code_reviewer` in `tests/pipeline/test_loader.py`, which compares `review` with `implement` instead and is renamed. List here every one that changed, any others included
  - [ ] The rows of `implement`, `implement-plan` and `review` do not change
  - [ ] New: own rules give the second constant; a flag or a config model wins over both; no diff still leaves the template's model. `sq review code --diff ... --rules FILE` with no model runs `haiku-line-pass` with the rules, and so does `default_rules` in config
  - [ ] `sq run P6 955 --dry-run` shows `'review-model': 'claude-code-review'` (walkthrough step 7)
- [ ] **19.3 Docs**: every place that names the default of these three pipelines or of `sq review code` in `README.md`, `docs/COMMANDS.md`, `docs/PIPELINES.md`, and the docstrings that say so. `CHANGELOG.md` gets a `### Changed` entry: the new default with its measured numbers, that rules outside CLAUDE.md no longer gate there, how to get the old one back, and that a slice benchmark started with the old reviewer needs a new one
  - [ ] Where docs say `sq review code` runs `haiku-line-pass`, they now name the cases that still do
  - [ ] Effort: 2

**Commit**: `feat: review code with Claude Code's built-in review by default`

When the defaults stay, the marker's message is `docs: keep haiku-line-pass as the default code review`.

## Task 20 — Full validation

- [ ] **20.1** `ruff format`, `ruff check` and `pyright` across the repository: zero errors. The full `pytest` passes
- [ ] **20.2** `git diff main --stat` shows no change to `tests/recipes/test_identity_pins.py`, `src/squadron/data/templates/code.yaml`, or the `implement`, `implement-plan` and `fix-reviewed` pipelines, and at most the comment in `review.yaml`
- [ ] **20.3** Each success criterion of the design was checked in the task that makes it true. Note any that was not, and check it now
- [ ] **20.4** The design's walkthrough matches what was run, and `cf validate design` and `cf validate frontmatter` pass
- [ ] **20.5** DEVLOG entry: what shipped, the measured numbers, whether the default changed, deviations
  - [ ] Effort: 1

**Commit**: `docs: close slice 957 validation and walkthrough`
