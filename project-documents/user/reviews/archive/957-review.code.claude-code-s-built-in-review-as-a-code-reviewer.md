---
docType: review
layer: project
reviewType: code
slice: claude-code-s-built-in-review-as-a-code-reviewer
projectRules: [general.md, python.md, sql.md, testing.md]
project: squadron
verdict: CONCERNS
verdictSource: derived
sourceDocument: project-documents/user/slices/957-slice.claude-code-s-built-in-review-as-a-code-reviewer.md
aiModel: sonnet-high-behavior
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20261224
dateUpdated: 20261224
reviewedSha: eb6e4398de82878305e535c1624401687a8474a7
reviewedBlob: 25e326a65591b3beb7c73203a47ad1dc45e66084
reviewedBlobCurrent: true
parentBlob: c1f841cc451d3afa1657de5e67af0ee65c2685b8
parentBlobCurrent: true
injected: []
filesRead:
  - "src/squadron/review/command_review/run.py"
  - "src/squadron/providers/sdk/agent.py"
  - "src/squadron/review/agent_call.py"
  - "src/squadron/review/command_review/request.py"
  - "src/squadron/recipes/recipe_runner.py"
  - "src/squadron/recipes/model_ref.py"
  - "project-documents/user/slices/957-slice.claude-code-s-built-in-review-as-a-code-reviewer.md"
  - "src/squadron/pipeline/classification.py"
  - "src/squadron/pipeline/loader.py"
  - "src/squadron/pipeline/prompt_renderer.py"
  - "src/squadron/pipeline/actions/review.py"
  - "src/squadron/review/turn_capture.py"
  - "src/squadron/providers/sdk/translation.py"
  - "src/squadron/review/git_utils.py"
  - "src/squadron/review/review_client.py"
  - "src/squadron/recipes/recipe_review.py"
  - "src/squadron/cli/commands/review_recipe.py"
  - "src/squadron/recipes/reviewer_options.py"
  - "src/squadron/data/templates/code.yaml"
  - "src/squadron/pipeline/actions/review_recipe.py"
  - "docs/PIPELINES.md"
  - "src/squadron/recipes/stage_run.py"
  - "docs/COMMANDS.md"
searches:
  - "grep run_review_with_profile|resolve_review_model_ref|validate_recipe_review|caller_rules|caller_gave_rules in /Users/manta/source/repos/manta/squadron/src"
  - "grep ruling in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "list_files **/*{957,claude-code-review}* in ."
  - "grep command_review|run_command_review|cited_paths|_check_cited_paths|_SYNTHETIC_MODEL in /Users/manta/source/repos/manta/squadron"
  - "grep claude-code-review|command: code-review in /Users/manta/source/repos/manta/squadron"
  - "grep default_rules|rules_content in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep diff_exclude_patterns in /Users/manta/source/repos/manta/squadron"
  - "grep run_review_revise\\(|def run_review_revise|_require_branch_preconditions in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands"
  - "grep EmptyScopeError in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep tool_telemetry|claude_code_review|command_output_schema|/code-review|command: in /Users/manta/source/repos/manta/squadron/docs/PIPELINES.md"
  - "grep rules_source|rulesSource|RULES_SOURCE_FIELD|def json_fields|json_fields\\( in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep def verdict_from_findings in /Users/manta/source/repos/manta/squadron/src/squadron/review/parsers.py"
  - "grep RULES_CONTENT_KEY|\"rules_content\" in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep ReviewError|EmptyScopeError|except \\(|except [A-Z] in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/actions/review.py"
  - "grep _SENTENCE_END_RE|_title in /Users/manta/source/repos/manta/squadron/tests/review/command_review"
  - "grep _SENTENCE_END_RE|def _title in /Users/manta/source/repos/manta/squadron/src/squadron/review/command_review/answer.py"
turns: 41
promptTokens: 2284479
cachedTokens: 1992594
cacheWriteTokens: 291867
completionTokens: 23184
durationSeconds: 146.7
costUsd: 1.662958
runId: run-20261224-p6-3ec1eb34
squadronVersion: 0.26.2
findings:
  - id: F001
    severity: concern
    category: correctness
    summary: "The docs-only or config-only refusal fires in the middle of a recipe run"
    location: "src/squadron/review/command_review/run.py:154"
  - id: F002
    severity: concern
    category: correctness
    summary: "Finding titles are cut at abbreviations"
    location: "src/squadron/review/command_review/answer.py:109"
  - id: F003
    severity: note
    category: consistency-rot
    summary: "A step's `diff_exclude_patterns` does not reach the command"
    location: "src/squadron/review/command_review/run.py:153"
  - id: F004
    severity: note
    category: architectural-decay
    summary: "`RULES_CONTENT_KEY` is now defined twice"
    location: "src/squadron/pipeline/actions/tool_support.py:117"
  - id: F005
    severity: pass
    category: error-handling-observability
    summary: "An unperformed review cannot pass, and its spend is kept"
    location: "src/squadron/review/command_review/run.py:162-225"
---

# Review: code — slice 957

**Verdict:** CONCERNS
**Model:** sonnet-high-behavior

## Recipe

Recipe `sonnet-high-behavior`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review sonnet-high | review | sonnet-high | claude-sonnet-5-6 | ok | 5 findings | $1.6630 |

## Findings

### [CONCERN] The docs-only or config-only refusal fires in the middle of a recipe run

`_exclusions` calls `assert_reviewable_scope` inside `run_command_review`, so the refusal happens after the recipe has started its reviewer chains. A pipeline's own scope check does not use the template's list (`pipeline/actions/review.py:645`), so such a diff does reach this point.

`EmptyScopeError` is not a `ProviderError`, and `_run_reviewer` catches only that (`recipes/recipe_runner.py:177`). This has two effects:

- **Mixed recipes:** in a recipe with a command reviewer and an ordinary one, the `TaskGroup` cancels the sibling chain. The sibling's model call can already be in flight while the command chain waits on git in `asyncio.to_thread`. That spend is lost, and the whole recipe aborts. The design says this diff is refused before any model call.
- **Any command recipe, including the shipped one:** `run_recipe_review` logs this expected refusal as "aborted by an unexpected error", with a traceback (`recipes/recipe_review.py:219-221`). It also writes an aborted recipe record.

`test_a_diff_with_no_code_is_refused_with_no_call` covers only the single-reviewer recipe, and checks neither the log nor the record.

To fix it, run this check for command reviewers before `run_recipe_review` starts, for example beside the pipeline action's existing scope check. Add a test with a two-reviewer recipe on a `.yaml`-only diff that asserts neither reviewer is called.

Reviewer: sonnet-high

### [CONCERN] Finding titles are cut at abbreviations

`_SENTENCE_END_RE` splits after any `.`, `!` or `?` followed by whitespace. A summary such as "Rejects valid input, e.g. an empty list." gets the title "Rejects valid input, e.g.". The same happens with "i.e. " and "vs. ".

The title goes into the review file and becomes the finding's `summary`. A later round sends that summary back as the earlier finding the command must not report again (`review/command_review/request.py:64`). A truncated title gives that instruction too little to match on.

Skip common abbreviations, or require an uppercase letter or a backtick after the whitespace. Add those cases to the parametrized title test.

Reviewer: sonnet-high

### [NOTE] A step's `diff_exclude_patterns` does not reach the command

`_exclusions` reads only `template.diff_exclude_patterns`. A pipeline passes a step or run `diff_exclude_patterns` through to the inputs (`pipeline/actions/review.py:131`). That value shapes the scope check (`review.py:629`) and squadron's own prompt (`review/builders/code.py:127`).

With a command reviewer, those extra exclusions are ignored without a message. A step's `allowed_tools`, by contrast, logs a WARNING. Design D5 names the template's list, so either honour the step's patterns too or warn in the same way.

Reviewer: sonnet-high

### [NOTE] `RULES_CONTENT_KEY` is now defined twice

`recipes/reviewer_options.py:15` already defines `RULES_CONTENT_KEY = "rules_content"`, and this change adds a second one. The literal also remains at `pipeline/actions/review_recipe.py:159` and `cli/commands/review_recipe.py:82`. One definition would serve the step param and the call option, which carry the same text under the same name.

Reviewer: sonnet-high

### [PASS] An unperformed review cannot pass, and its spend is kept

`_attempt` and `_checked` raise `ReviewNotPerformedError` for each of these:

- no result message;
- no answer from a subagent after two attempts;
- an answer that does not match the schema;
- `diff_read: false`;
- no successful tool call in the attempt that answered.

`_add_spent` carries the cost of finished attempts onto whatever `ProviderError` leaves. The tests in `tests/review/command_review/test_attempts.py` cover these cases, including a timeout, a process exit and a dropped connection.

Reviewer: sonnet-high

### Run Digest

- Response length: 4130 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 41
- Tokens — prompt / cached / cache write / completion / reasoning: 2284479 / 1992594 / 291867 / 23184 / not computed
- Duration: 146.7 s
- Cost: $1.66
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
