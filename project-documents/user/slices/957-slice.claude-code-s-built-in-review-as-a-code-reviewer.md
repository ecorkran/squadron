---
docType: slice-design
slice: claude-code-s-built-in-review-as-a-code-reviewer
project: squadron
parent: project-documents/user/architecture/900-slices.maintenance-and-refactoring.md
dependencies:
- 434-recipe-reviews-in-pipelines
- 435-repeated-reviewers-and-finding-dedupe
- 953-a-verifier-decides-which-code-findings-gate
- 954-later-review-rounds-look-only-at-what-changed
- 955-review-precision-from-what-happened-to-each-finding
interfaces: []
dateCreated: 20261223
dateUpdated: 20261224
status: not_started
turns: 55
promptTokens: 4583309
cachedTokens: 4248293
cacheWriteTokens: 334970
completionTokens: 58048
durationSeconds: 682.7
costUsd: 4.690969
usageRounds: 1
pricedRounds: 1
usageByModel:
  claude-opus-5-6:
    rounds: 1
    costUsd: 4.6909686
    completionTokens: 58048
---

# Slice Design: claude-code-s-built-in-review-as-a-code-reviewer

## Overview

A squadron code review can be done by Claude Code's own `/code-review` command. A recipe reviewer names the command; squadron runs it through the Claude Agent SDK on the diff range it resolved, takes the structured answer, and turns each finding into a squadron finding. Everything after that (merge, round rules, outcome records, revise loop) is what exists today.

A shipped recipe, `claude-code-review`, runs it on claude-sonnet-5-6 at high effort. Once the shipped path is measured on the 123 pull requests, that recipe becomes the default code reviewer of `P6`, `P56`, `P456` and `sq review code`.

The slice plan places this work in the maintenance initiative (entry 50), as it did slices 953 to 955, whose work on the same code gate it continues. The architecture sends new feature areas elsewhere. Recipes began in the 420 initiative, but that one is for measuring models, so the plan's placement is kept.

## Value

User-facing. The default code gate finds 88% of known bugs in place of 63%, and faster, for more money a review. Numbers: `user/reference/review-recall-results/20261223-gauntlet/README.md`.

Effort: 3/5.

## Technical Scope

Included:

- A `command` reviewer option in recipes, its validation and its place in recipe and stage identity.
- Running the command through the SDK provider, with read-only tool limits.
- Turning its answer into a `ReviewResult`, and failing the review when the command did not review the diff.
- Later rounds: the round's range and the earlier findings reach the command.
- The shipped recipe `claude-code-review`, the review file line that says what ran, and docs.
- The measurement, then the new defaults.

Excluded:

- Document reviews, `sq review pr` posting, and choosing effort or model by slice size (plan entry 50).
- The defaults of `implement`, `implement-plan`, `fix-reviewed`, `review` and `sq review pr`. The first four set no `round_scope`, so a bug that predates the change would gate there.
- A shipped two-reviewer recipe (D9), and `sq benchmark recall` runs of a command reviewer (D2).

## Dependencies

### Prerequisites

- Slices 434, 435, 953, 954 and 955, all complete.
- `claude-agent-sdk>=0.2.204`, already the minimum. It bundles Claude Code 2.1.357, the version the trial ran.
- For the measurement: the sandboxes and bug set in `~/.config/squadron/gauntlet-20261223/`, and `OPENROUTER_API_KEY` for the judge.

### Interfaces Required

- `recipes.recipe_runner._run_reviewer` and `RecipeReviewCall`, the one place a recipe calls a reviewer.
- `providers.sdk` (`ClaudeSDKProvider`, `ClaudeSDKAgent`) for the connection, rate-limit retries and error types; `review.turn_capture.collect_turn` for the call deadline.
- `review.rounds.gating_scope.apply_gating_scope` (954), which reads `location` and `location_verified`.

## Architecture

### What the command does

Checked on 20261223 with the SDK's bundled Claude Code 2.1.357, on a small test repository, one trial sandbox and the trial's stored transcripts. The design rests on these facts:

| Fact | Consequence |
|---|---|
| The review runs in a subagent. Its answer is a `StructuredOutput` tool call in the message stream, with `parent_tool_use_id` set. `ResultMessage.structured_output` is empty. | Read the answer from the stream (D3). No transcript files are read. |
| When the command does not exist, the session's model answers in its place, at top level. | Only an answer from a subagent counts (D4). |
| The trial's schema had no severity key, so 315 of 637 findings carried none. With `severity` in the schema, every finding had one. | Severity, category and "was the diff read" are schema fields (D3). |
| For a range it could not read, the command gave no answer in one run and `diff_read: false` in another. | Both are a failed review (D4). |
| Text after the range reaches the reviewer. An appended system prompt does not. Newlines become spaces. | Added text goes after the range, on one line (D6). |
| A flag anywhere in that text is obeyed: a rule text containing `--fix` made the reviewer try to apply patches. | Flags in added text are broken up (D6). |
| `--max-findings all` removes the 10-finding limit. It wrote nothing to the user's Claude settings. | Always passed (D5). |
| With permission mode `dontAsk` and Bash offered but not pre-approved, read-only git commands ran. Writes, network commands and reads outside the checkout were refused (D7 lists them). | These are the tool limits (D7). |

### Component Structure

| Module | Change |
|---|---|
| `recipes/recipe.py` | `ReviewerOptions.command`, whose one allowed value is a constant; its refusals (D2); `Recipe.sends_rules`, false when every reviewer is a command. |
| `recipes/model_ref.py` | Refusals that need the alias, the template or the caller's rules (D2). |
| `recipes/recipe_runner.py`, `recipes/recipe_review.py` | `RecipeReviewCall.command_call`, optional, default `None`; `_run_reviewer` uses it for a reviewer with `command`. `recipe_review_request` sets it to `run_command_review`. |
| `recipes/recipe_record.py`, `recipes/stage_config.py`, `metrology/recall_run_models.py` | `command` in the recipe hash and stage config, only when set. `planned_stages` uses the command's own hash in place of the step template's (D8). |
| `recipes/recipe_merge.py`, `review/models.py` | The line that says what ran (D8), from a `ReviewResult` field holding the command, effort and CLI version. |
| `review/command_review/request.py` (new) | Pure: the command line from range, exclusions, earlier findings and ruling (D5, D6). |
| `review/command_review/answer.py` (new) | Pure: the answer's Pydantic models, the JSON schema, the severity table and the mapping to `ReviewFinding` (D3). |
| `review/command_review/config.py` (new) | The one builder of the `AgentConfig` with D7's limits, used by the review, the stream recorder and the live test. |
| `review/command_review/run.py` (new) | `run_command_review`, called with the same arguments as `run_review_with_profile`; returns a `ReviewResult` or raises. |
| `review/agent_call.py` (new), `review/review_client.py` | The call lifecycle, moved out of `run_review_with_profile` and used by both (D4). |
| `review/turn_capture.py` | `TurnCapture` also holds the command's answer and the CLI version. |
| `review/cited_paths.py` (new), `review/parsers.py` | `_check_cited_paths`, which sets `location_verified`, moves here with its helpers. The parser and the command review both call it. |
| `core/models.py` | `AgentConfig.command_output_schema` and `AgentConfig.unapproved_tools` (D3, D7). |
| `providers/base.py`, `providers/errors.py` | Metadata keys for the command's answer and the CLI version; `ReviewNotPerformedError(ProviderError)`. |
| `providers/sdk/provider.py`, `agent.py`, `api_error.py`, `usage.py` | Send the schema; offer the unapproved tools (D7); read the subagent as the answering agent (D3). |
| `providers/sdk/command_answer.py` (new) | What the agent reads from a command run's messages (D3), kept out of `agent.py`. |
| `cli/commands/review_recipe.py`, `pipeline/actions/review.py`, `review/models.py`, `review/persistence.py` | `projectRules` is empty and `rulesSource` is `none` when the recipe's `sends_rules` is false (D6). |
| `benchmark/recall/recipe_dirs.py` | Refuses a recipe with `command` (D2). |
| `data/recipes/claude-code-review.yaml` (new) | The shipped recipe. |
| `review-recall-results/20261223-gauntlet/review.py`, `score.py` | The `--notes` flag, failed reviews run again, the count without NOTE findings (D10). |
| `data/pipelines/P6.yaml`, `P56.yaml`, `P456.yaml`, `cli/commands/review.py` | The new defaults, last (D10). |

`run_review_with_profile` behaves as before. Only its call lifecycle moves, so that the command review does not copy it; its prompt building does not apply to a command that brings its own.

### Data Flow

1. A review step or `sq review code` names a recipe. Classification, the empty-scope guards and `resolve_round` run as today.
2. `_run_reviewer` sees `command: code-review` and calls `run_command_review` with the step's inputs and the alias's model and effort.
3. `request.py` builds one line: `/code-review <effort> <flags> <range> -- . <exclusions> <added text>`.
4. The SDK agent sends it. The command's subagent reads the diff and the code with read-only tools and answers in the schema.
5. `answer.py` validates the answer and maps the findings. The verdict is `verdict_from_findings` over them, with source DERIVED.
6. The stage result goes through the recipe's merge, then 954's rules, the save, the recipe record and 955's outcome record, all unchanged.

### State Management

No new state. The stage config in the recipe record gains `command`, which older records lack (D8).

## Technical Decisions

### D1 — The command is a reviewer option in a recipe
Status: decided

```yaml
name: claude-code-review
reviewers: [sonnet-high]
reviewer_options:
  sonnet-high:
    command: code-review
```

A recipe can already be named wherever a code reviewer can: `sq review code --model`, `sq review pr --model`, and a pipeline's `review-model`. So one option covers both a reviewer that stands alone and one reviewer among several. The alias gives the model and the effort: `opus-high` in place of `sonnet-high` is the other measured configuration.

Rejected: a field on a model alias. An alias can also be named as a writer, judge, comb, verifier or dedupe model, and each of those would need a refusal.

### D2 — What a recipe with a command reviewer refuses
Status: decided

Each refusal names the recipe, the reviewer and the reason, and comes before any model call.

- In the recipe file: `command` with `tools: false`, or with `rules`. Neither would reach the command.
- The alias's profile is not an SDK profile.
- The alias has `tool_use = false`: the command reads the diff and the code with tools.
- The alias sets no effort, or `none`. With no level the command reuses the level the user last typed, which squadron must not depend on.
- The template is not `code`, or the review has no diff.
- The caller gave rules of its own: `--rules`, `--rules-dir`, the `default_rules` config key, or a pipeline step's `rules_content`. The command would not get it, and it must not be dropped in silence. Rules that squadron finds by itself, also through the `rules_dir` config key, which says where a project's rules are, are not a refusal (D6).
- `sq benchmark recall run`, `label` and the case-set report refuse the recipe, as they refuse `verifiers`: they call reviewers without the recipe runner.

`repeat`, `dedupe`, `combs`, `verifiers` and `keep_categories` work as for any reviewer. A step's own `allowed_tools` list does not reach the command, whose tools are D7's; one WARNING says so.

### D3 — The answer is a schema squadron defines
Status: decided

Squadron sends no copy of the command's prompt. It sends a JSON schema, generated from the Pydantic models that validate the answer:

| Field | Type | Becomes |
|---|---|---|
| `diff_read` | boolean, "true only when the diff of the review target was read" | D4 |
| `findings[].file`, `line` | string, integer or null | `location`: `file:line`, or `file` with no line. An absolute path inside the checkout is made relative. |
| `findings[].summary` | string | Title: its first sentence, without a leading `[severity]` tag. Description: the whole summary, then the failure scenario. |
| `findings[].failure_scenario` | string | Second paragraph of the description. |
| `findings[].severity` | `important`, `nit`, `pre_existing` | The table below. |
| `findings[].category` | `ReviewCategory` values | `category`. |

**Severity**, one table in `answer.py`:

| Command | Squadron | Why |
|---|---|---|
| `important` | CONCERN | See below. |
| `pre_existing` | CONCERN | 954's line ranges only classify CONCERN and FAIL. As a CONCERN the finding is placed by its lines, and the reviewer's word is not used. |
| `nit` | NOTE | The command defines it as "worth fixing but not blocking". In the trial 18 of 107 findings tagged `nit` matched a known bug, 16 of those low severity. |

`important` is CONCERN and not FAIL. The command is told to pass on doubtful findings and checks none of them, and a third of the findings tagged `important` in the trial matched no known bug. Both severities send the finding to the reviser and keep the loop going. They differ when the rounds run out: a FAIL that the reviser disputes stays open and pauses the run. With FAIL, one wrong finding could stop an unattended run. The cost is that this reviewer alone never gives a FAIL verdict, so a loop that runs out of rounds with a real `important` finding open is accepted at CONCERNS, with the finding in the review file.

**Category.** Asking for it in the schema costs no extra call. It is needed: 954's repeat check matches findings on location and category, and `sq stats outcomes` groups by it. On two test runs every finding had a fitting one. The shipped recipe has no `keep_categories`: the command looks for bugs, and what is not a bug it calls `nit`, which does not gate.

`location_verified` is set by the parser's own check, `_check_cited_paths`, which both callers use. Without it 954 would treat every finding as inside the change.

**In the SDK provider.** `command_output_schema` on `AgentConfig` means "the prompt is a command whose subagent gives the answer". With it set, the agent sends the schema as `output_format`, takes the last `StructuredOutput` call from a subagent whose result was not an error, records the subagent's model as the answering model, raises a typed API error in the subagent as the review's own (today one is ignored there), and reads tokens from `model_usage`, since `usage` is zero for a command run. Usage limits need nothing new: the SDK's rate-limit events arrive in the stream of a command run too, and the agent already handles them. The CLI version comes from the session's `init` message. Every other SDK call is unchanged.

Three more facts, from a two-command session run on 20261223, decide details:

- `model_usage`, like the cost, is a running total for the connection. The agent charges the difference since the last result, or a second attempt (D4) would count the first one's tokens twice.
- `num_turns` is 0 for a command run. Turns are the subagent's distinct message ids.
- `StructuredOutput` arrives as an ordinary tool call. It is left out of the tool counts and the tool record, or a review that read nothing would have one successful call (D4).

### D4 — A run that did not review the diff is a failed review
Status: decided

`run_command_review` raises `ReviewNotPerformedError` when any of these holds:

- no subagent gave a structured answer (this covers a missing command, whose stand-in answers at top level);
- the answer does not match the schema;
- `diff_read` is false;
- no tool call succeeded. The diff is not in the prompt, so a review that read nothing cannot have seen it.

The message says which one, then the CLI's own reply (for example "Not logged in · Please run /login"). It is a `ProviderError`, so the recipe path already does the rest: the stage fails, a recipe with no other reviewer is UNKNOWN and the step fails. An empty `findings` list with none of the above is a PASS.

**One lifecycle for both kinds of review.** `agent_call.py` holds what `run_review_with_profile` does around its prompt: create the agent, apply the deadline, shut down, time and price the call, and put duration and cost on a `ProviderError`. The command review sends one turn through it for each attempt, without the recovery turn. `ReviewNotPerformedError` is raised after the reply has ended, when the agent can no longer attach what the call spent. So the command review adds what its finished attempts spent, from the `TurnCapture`, to any `ProviderError` that leaves it, and a failed review's cost counts toward the run's cap. Errors of ordinary reviews stay as they are.

**Other failures** are typed as for any SDK review, and each fails the stage and is logged at WARNING:

| Failure | Error |
|---|---|
| No complete reply within `review.call_timeout_s` | `ProviderTimeoutError` |
| The CLI process exits | `ProviderAPIError` |
| The connection drops, or a message is not valid JSON | `ProviderError` |
| The stream ends with no result message | `ReviewNotPerformedError`: the agent hands over the answer with the result message, so there is none |

When the review ended normally (a result message arrived) but no subagent gave a structured answer, the command is sent once more; a second miss is the failure above. No other failure is tried again here. All claude-sonnet-5-6 reviews so far answered (184), but one of 65 on claude-opus-5-6 wrote its findings as text, and so did one test on claude-haiku-5-5. The text is not parsed: at top level it cannot be told from a stand-in's answer. Both attempts count in the stage's cost, also when the second one ends in an error. The "no tool call succeeded" check counts only the calls of the attempt that answered, not the capture's sum over both. Docs name Sonnet and Opus as the measured models.

### D5 — The command gets squadron's range, its own exclusions, and no finding limit
Status: decided

- **Range:** the review's `diff` input, unchanged: the whole range in a first round, 954's round range in a later one. A range that ends at a tree sha, and exclusions after the range, were both tested.
- **Exclusions:** the `code` template's `diff_exclude_patterns`, except the four config formats (`*.yaml`, `*.yml`, `*.toml`, `*.json`), plus the Context Forge docs root when it exists. The trial excluded nothing, and 6 of its 254 bugs were found only through comments on files the template excludes. None of the 254 was found only through a comment on a `.md` file. The planning documents of a squadron slice would otherwise be most of the diff.
- **What is refused before the command runs** does not change. `assert_reviewable_scope` still uses the template's full list, so a diff of only documents or only config files is refused, as for every code reviewer. Any diff that passes it has a file left under the command's shorter list, unless all of them are under the docs root. In that case the docs root is not excluded.
- **`--max-findings all`:** a slice is much larger than a pull request, and a later round only looks at what the last revise changed, so a finding cut at 10 would never be seen again. In the trial 11 of 123 reviews hit the limit. Run again without it, those 11 found 79 of their 84 known bugs in place of 65 and lost none, with 14.4 comments a review; that puts the trial at 268 of 289 (92.7%). The flag is always sent, so a limit the user chose in their own sessions does not apply.
- **`--include-nits --include-pre-existing`:** on Opus 5.5 and later the command leaves these out by default. Sending both flags makes every model report the same kinds.

A later round that changed only config files still calls no reviewer: 954 decides that with the template's list, and this slice does not change it.

### D6 — Earlier findings and a ruling go after the range; project rules do not go
Status: decided

Added text, only when there is something to say:

- **Later round:** an instruction to report only defects in the lines this diff adds or changes, then the earlier findings, numbered, and an instruction not to report them again. They come from the step's existing `earlier_findings` input, the text `render_earlier_findings` writes: one line per finding with severity, location and title. `request.py` splits it on newlines and does not parse the lines. In a test the command left out exactly the findings it was given.
- **Ruling (438):** the Project Manager's ruling, and that what it decides is not a finding.
- **Last sentence:** a fixed one, so the text never ends in something that reads as a flag.

Every `--` in added text gets a zero-width space between the dashes, the technique `builders/code.py` uses for its block label. Finding titles are written by a model and can contain `--fix`. If a flag got through anyway, D7 still refuses the write. A backtick becomes a single quote, because the command puts the whole target between backticks.

**Project rules** beyond CLAUDE.md are not sent. The command reads the CLAUDE.md files that govern the changed code by itself. It is told to report a broken rule as a `nit`, which does not gate, so sending the rules files would mostly add cost and NOTE findings.

This changes what the default gate does. Today `haiku-xhigh` gets the rules files, and a broken rule in one of the five gating categories can fail the review. With the command it no longer does, unless the broken rule is also a bug. A project that wants a rule checked by this reviewer puts it in CLAUDE.md; one that needs its rules to gate keeps `haiku-line-pass`. 

The review file must not claim rules the command never got: `projectRules` is empty and `rulesSource` is `none` when `Recipe.sends_rules` is false.

### D7 — Tool limits
Status: decided

- **Offered:** Read, Grep, Glob, Bash. **Pre-approved:** Read, Grep, Glob. Permission mode is `dontAsk`, so Claude Code runs only the Bash commands it classes as read-only and refuses the rest without asking. The command does not need the Agent or Skill tools the trial also offered: it starts its own subagent, and it reviewed normally with these four.
- **In the provider:** the SDK's `tools` is `allowed_tools` plus `unapproved_tools`, and its `allowed_tools` is `allowed_tools` alone. `tools_given` lists both. With `unapproved_tools` empty, the default, the two lists stay equal, as #69 requires; the comment there says so.
- **Reads:** `AgentConfig.claude_settings` is the JSON text `{"permissions": {"blockReadsOutsideWorkingDirectories": true}}`. The user's `pipeline.claude_settings` is read only by pipeline sessions and dispatches, never by a review, so it cannot override this.
- Setting sources are empty, there are no MCP servers and auto-memory is off, as for every review. This also means a user's or project's own `code-review` skill is never loaded in place of the built-in one.

Refused calls are normal and do not fail a review. Their count is logged at INFO.

Tested in `dontAsk` mode with Bash not pre-approved, each refused:

- **network:** `curl`, `git ls-remote`, `git fetch`, `gh api`, `ping`;
- **writes:** a redirect to a file, `rm`, `git add`, `git commit`, `git diff --output`, `git grep --open-files-in-pager`, `python3`;
- **reads outside the checkout:** `cat`, `grep` and `git diff --no-index` on `/etc/hosts`, and the Read and Grep tools.

Rejected: Claude Code's OS sandbox, which the trial used. It is not available on every machine. Without it, Bash is limited by Claude Code's own judgment of what is read-only, so the walkthrough repeats this test.

In `sq review pr` the command reads CLAUDE.md from the pull request's checkout, not from the trusted one as squadron's own reviewers do. The author of a pull request can therefore steer the findings and the verdict (see Technical Risks), within the limits above. The pull request's title and discussion are not sent. Docs say both. The default there does not change, so this applies only when someone names the recipe.

### D8 — What the review file and the record say
Status: decided

The Recipe section gains one line per finished run of a command reviewer, under the stage table (a run that failed has its "Failed stage" line instead):

> `sonnet-high` ran Claude Code's `/code-review` at high effort on claude-sonnet-5-6 (Claude Code 2.1.357).

The model is the one that answered.

The stage config gains `command`, and its template hash is a hash of what squadron adds (schema, flags, fixed sentences), since the `code` template is not sent. `command` enters the config key and the recipe hash only when set, so every existing key and hash stays the same.

The CLI version changes only when `claude-agent-sdk` does, because the SDK runs its own bundled Claude Code and not the user's. A test compares the installed SDK's bundled version with the one the recorded message streams came from, and fails when they differ. Its message says to record the streams again and repeat D10's measurement.

### D9 — No shipped recipe adds a second reviewer
Status: decided

Together the two found 93% against 88%, but Sonnet without the 10-finding limit reaches 93% alone (D5), and `haiku-line-pass` then adds 6 bugs. A combined recipe needs three reviewer runs, `dedupe` takes exactly two, and it would bring back the three-minute wait. A user can write a recipe that pairs the command with one other reviewer and a `dedupe`.

### D10 — The default changes only after the shipped path is measured
Status: decided

**Measurement.** `review.py` of the trial runs the recipe through `sq review code` on the 123 pull requests, twice. `judge.py` and `score.py` judge and score it as they did the trial. `review.py` today keeps only CONCERN and FAIL findings; it gains a `--notes` flag that adds NOTE, because the trial counted every finding. The flag is taken out of the arguments before the script reads its positional ones.

**Rule**, fixed before the runs. It is the plan's criterion (g), with the run-to-run spread taken as the difference between the two runs' bug counts. The path passes when the mean of the two runs is at least `268 - abs(run 1 - run 2)`. 268 is the trial with its 11 capped reviews run again without the finding limit (D5), which is what ships; the plan's 254 was measured with it.

Both runs must have all 123 reviews. A review that fails is run again by calling the script again, which skips the ones that exist. A failed recipe review still writes its JSON, with verdict UNKNOWN, so the script counts that file, and one it cannot parse, as no review and deletes it. How many failed the first time is recorded.

Recorded beside it, not part of the rule: each run's count, `score.py`'s 95% range against the published run, high-severity bugs missed, the count without NOTE findings (what gates), cost and time.

**Then one real slice.** `P6` runs slice 946 again with `-p review-model=claude-code-review -p merge=false`, in a registered worktree at the commit before its implementation. 946 is complete, its tasks touch nothing outside the repository, and nothing is merged. Its old slice branch still exists here, and `P6` would enter it and skip the implementation, so it is renamed for the run and renamed back afterwards. The run must reach its end or a normal loop pause, with every review file naming the command.

**Then the defaults:** `review-model` in `P6`, `code-review-model` in `P56` and `P456`, and `CODE_DIFF_REVIEW_MODEL`. The last is what `sq review code` and `sq review code --max` run, and it is documented as the review `P6` gates with; the plan entry names it. When the caller gives its own rules (D2) and no model, `sq review code` keeps running `haiku-line-pass`, and docs say so.

If the measurement fails the rule, the defaults stay, the result is recorded, and the rest of the slice ships.

If it cannot be finished (the sandboxes or the key are missing, the judge fails, or a review keeps failing), the defaults also stay. The trial README records how far it got and why it stopped, and the measurement and default tasks stay unchecked. Missing access gets a `BLOCKED:` line. The rest of the slice still ships.

**A machine without a Claude login** gets a failed review with the CLI's login message (D4), as it does today: `haiku-line-pass` runs on the same login.

## Integration Points

### Provides to Other Slices

- `ReviewerOptions.command`, and the recipe `claude-code-review`. Slice 956's whole-slice review can name it.
- `AgentConfig.command_output_schema`, for any later command that answers from a subagent.

### Consumes from Other Slices

- 434/435: recipe stages, merge, dedupe. A failed command stage is a failed review stage.
- 954: `apply_gating_scope`, `resolve_round` (`pipeline/actions/review_rounds.py`), and the `earlier_findings` input.
- 955: outcome records, keyed by recipe and reviewer alias, need no change.

## Success Criteria

### Functional Requirements

- `sq review code <slice> --model claude-code-review` and `sq run P6 <slice> -p review-model=claude-code-review` produce a review whose findings came from `/code-review`.
- Each condition of D4 fails the review and never gives a PASS.
- The review file names the command, the effort, the model that answered and the Claude Code version.
- In a loop, a later round sends the round's range and the earlier findings, and 954's tables and carried findings appear as for any reviewer.
- `haiku-line-pass` runs as before by name.
- The defaults of D10 change if the measurement passes, and only then.

### Technical Requirements

- Severity is mapped in one table. The command's name, flags and tool name are each defined once.
- The hash pins in `tests/recipes/test_identity_pins.py` pass without edits.
- The shipped recipe is added to `SHIPPED` in `tests/benchmark/recall/test_recipe.py`.
- Tests that pin the old defaults change in the commit that changes them, for example the `P6`, `P56` and `P456` rows of `tests/pipeline/test_builtin_pipelines.py`, `tests/review/test_model_resolution.py`, the two no-model tests in `tests/cli/test_review_recipe.py`, and the reviewer of the slice benchmark in `tests/benchmark/test_slice_pipeline_end_to_end.py`. If the defaults stay, so do they.
- The request and answer modules are tested without a model. The answer tests use message streams recorded from real runs: one good answer, one with `diff_read: false`, one with no answer, one top-level answer, one login failure. The bundled version test of D8 is part of the suite.
- `ruff format`, `ruff check`, `pyright` and the tests pass.
- README, `docs/COMMANDS.md`, `docs/PIPELINES.md` and CHANGELOG describe the option, the recipe, its limits and the new default. The trial README's line saying every summary began with its severity is corrected: about half did.

### Verification Walkthrough

Draft; refined in Phase 6. Run from the repository root on the slice branch. `SQ` is the branch's own build; an installed `sq` does not have the recipe:

```bash
SQ=$PWD/.venv/bin/sq
```

1. The recipe reviews a real slice:

   ```bash
   $SQ review code 955 --model claude-code-review -v
   ```

   Expected: a verdict and findings with `path:line` locations. The review file's Recipe section has one `review sonnet-high` row and the line ``ran Claude Code's `/code-review` at high effort on claude-sonnet-5-6 (Claude Code 2.1.357)``.

2. The review changed nothing:

   ```bash
   git status --short
   ```

   Expected: only the review file of step 1 and the archived copy of the one it replaced. Restore the old file with `git restore` and delete the copy.

3. A run that cannot review is not a PASS:

   ```bash
   env -u ANTHROPIC_API_KEY -u CLAUDE_CODE_OAUTH_TOKEN CLAUDE_CONFIG_DIR=$(mktemp -d) \
     $SQ review code 955 --model claude-code-review --no-save; echo "exit $?"
   ```

   Expected: "Not logged in · Please run /login" in the failure, verdict UNKNOWN, a non-zero exit. An empty config directory was enough to hide the login on macOS.

4. The tool limits, repeated against the installed SDK. The test makes one live call on the Claude login, so it is skipped unless `SQ_LIVE_SDK=1`, as `test_tool_less_live.py` is:

   ```bash
   SQ_LIVE_SDK=1 uv run pytest tests/providers/sdk/test_command_limits_live.py -q
   ```

   Expected: passes. It asks the command to run one network command, one write and one outside read from D7's list in a scratch repository, and finds each refused and the repository unchanged.

5. The measurement, with `W` the trial's work directory, `G` its clone of the bug set and `S` its script directory:

   ```bash
   python $S/review.py $SQ $W claude-code-review 1 8 --notes
   python $S/review.py $SQ $W claude-code-review 2 8 --notes
   python $S/judge.py $G $W/claude-code-review-1-comments.jsonl $W/judge-ccr-1.jsonl 10
   python $S/judge.py $G $W/claude-code-review-2-comments.jsonl $W/judge-ccr-2.jsonl 10
   python $S/score.py $G $W claude-code-review-1=$W/judge-ccr-1.jsonl claude-code-review-2=$W/judge-ccr-2.jsonl
   ```

   Expected: 123 reviews scored in each run, and D10's rule computed from the output. The trial's judging of one run cost $3.42.

6. A real slice through `P6`, from `3bf36b69e`, the commit that added 946's design and tasks:

   ```bash
   OLD=946-slice.run-params-and-pipeline-correctness-m-scope-multi-param-p-deprecated-slices-loop-history-judge-verdicts
   git branch -m $OLD parked-957-946   # at 8f856b42, merged into main
   git worktree add ../squadron-957-p6 -b scratch-957-p6 3bf36b69e
   cd ../squadron-957-p6 && cf worktree init --name scratch-957-p6 --range 946-946 --override
   cf config set git.integration_branch scratch-957-p6
   $SQ run P6 946 -p review-model=claude-code-review -p merge=false
   ```

   Expected: every code review file has the line from step 1. If there is a second round, its file has an "Earlier findings" table. Afterwards, and after a run that was cut off, from the repository root with `OLD` set as above. A line whose object does not exist fails; go on to the next:

   ```bash
   cf worktree rm scratch-957-p6 -y
   git worktree remove --force ../squadron-957-p6
   git branch -D scratch-957-p6
   # only while parked-957-946 exists is the branch named $OLD the run's own
   if git show-ref --verify --quiet refs/heads/parked-957-946; then
     git branch -D $OLD
     git branch -m parked-957-946 $OLD
   fi
   ```

7. The new default:

   ```bash
   $SQ run P6 955 --dry-run
   ```

   Expected: the Params line has `'review-model': 'claude-code-review'`. This is run from the repository root again.

### Test Cases

- An answer from a subagent followed by a top-level answer: the subagent's is used.
- Two subagent answers, the first refused by the schema check: the second is used.
- No structured answer, then a good one on the second attempt: the review is the second one's, and the cost is both.
- No structured answer twice: failed review.
- The first attempt reads the diff and does not answer, the second answers with no successful tool call: failed review.
- `diff_read: true`, no findings, tools used: PASS.
- `diff_read: true`, no successful tool call: failed review.
- An earlier finding titled "`--fix` is ignored": the sent text contains no `--fix`.
- A finding with `line: null`: the location is the bare path, and it gates when the file is in the diff.
- A `pre_existing` finding on a changed line: gates. On an unchanged line far from the change: moved to "Outside the change".
- An `important` finding far from any changed line: also moved.
- A diff that touches only `.md` files, or only `.yaml` files: refused before any model call, in `sq review code`, `sq review pr` and a pipeline review.
- A diff of `.py` and `.yaml` files: the `.yaml` files are not excluded from what the command is sent.
- A diff whose only reviewable files are under the docs root: the docs root is not excluded.
- A review that was not performed: the stage records its cost, duration and tool calls.
- The call passes its deadline: `ProviderTimeoutError`, and the stage fails.
- The CLI process exits mid-review: `ProviderAPIError`, and the stage fails.
- The stream ends after the answer but with no result message: not performed, and the command is not sent again.
- `--rules FILE` with `--model claude-code-review`: refused. With no model, after the default changes: `haiku-line-pass` runs with the rules.
- A two-reviewer recipe whose command reviewer fails: the recipe is incomplete and never PASS.
- A rejected rate-limit event during a command run: handled as for any SDK review, not reported as a missing answer, and the command is not sent again.

## Risk Assessment

### Technical Risks

- **The command changes with a Claude Code release**, and the default gate changes with it.
- **The answer's route is not a documented interface.** It is a tool call inside a subagent's messages, and a release could move it.
- **Broken project rules stop gating** in every pipeline that takes the new default (D6).
- **A pull request's own CLAUDE.md can steer its review** when someone names the recipe in `sq review pr`. A file that says to report nothing can produce a PASS, and `--post` would publish it.
- **More findings than the trial.** The trial capped each review at 10; a large slice will now return more, and some will be wrong. On the 11 reviews run again without the limit, 49% of the comments matched a known bug, against 42% over the whole trial.

### Mitigation Strategies

- The version changes only when `claude-agent-sdk` is updated. Every review file records it, and a test fails on the update (D8).
- `haiku-line-pass` still gets the rules files and stays available by name, and the default of `sq review pr` does not change. Docs name both limits.
- If the route moves, D4 fails every review with a clear message. `review-model: haiku-line-pass` is the way back.
- D10's measurement is made without the limit, so its share of matching comments shows the effect before the default changes.

## Implementation Notes

### Development Approach

1. Record the message streams the tests need. The request and answer modules, with tests.
2. The SDK provider and agent changes, tested on the recorded streams.
3. The shared call lifecycle and location check, moved with no change in behavior; then `run_command_review`.
4. The recipe option, refusals, identity, runner, record and review file line; the shipped recipe.
5. Later rounds through a `P6`-shaped loop with a scripted agent.
6. Docs for the option and the recipe. Walkthrough steps 1 to 4.
7. The measurement, then the `P6` run, then the defaults with their docs and CHANGELOG, as the last commit.

### Special Considerations

- `sdk/agent.py`, `review_client.py` and `parsers.py` are over the file-size guideline. Put new logic in new modules and keep only the calls there.
- Measured spend: about $35 list price per run of the 123 reviews on the Claude login, plus about $3.50 per run for the judge over OpenRouter.
