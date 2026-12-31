---
docType: review
layer: project
reviewType: code
slice: choose-the-effort-for-one-review-or-one-pipeline-step
projectRules: [general.md, python.md, sql.md, testing.md]
project: squadron
verdict: CONCERNS
verdictSource: derived
sourceDocument: project-documents/user/slices/958-slice.choose-the-effort-for-one-review-or-one-pipeline-step.md
aiModel: sonnet-high-behavior
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20261230
dateUpdated: 20261230
reviewedSha: 32af1a59b5f2614c10aa9fed6748d9463dba7378
reviewedTree: baba81004d0ca549f496d398e7816c4a5e10d65b
reviewedBlob: ede03f908da8e1b755f517038cefbe9183904b81
reviewedBlobCurrent: true
parentBlob: d3eda48bc6a317417c12a1b25597830652389c77
parentBlobCurrent: true
injected: []
filesRead:
  - "src/squadron/pipeline/effort_check.py"
  - "src/squadron/pipeline/executor.py"
  - "src/squadron/pipeline/classification.py"
  - "src/squadron/pipeline/actions/summary.py"
  - "src/squadron/pipeline/loop_resolve.py"
  - "src/squadron/cli/commands/run.py"
  - "src/squadron/cli/commands/review_background.py"
  - "src/squadron/pipeline/steps/loop.py"
  - "project-documents/user/slices/958-slice.choose-the-effort-for-one-review-or-one-pipeline-step.md"
  - "src/squadron/review/default_reviewer.py"
  - "src/squadron/pipeline/actions/review.py"
searches:
  - "grep effort_levels|^\\[aliases\\.|^effort |^model  in /Users/manta/source/repos/manta/squadron/src/squadron/data/models.toml"
  - "grep def cascade_candidates|def resolve_full|def resolve\\b in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/resolver.py"
  - "grep model_override|flagged|_refuse_effort_on_resume|_check_prompt_only_efforts|find_matching_run|_handle_prompt_only_next|_handle_prompt_only_init|run_resolver|ModelResolver\\( in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/run.py"
  - "grep resolve_full|resolver\\.resolve|require_session_effort|step_effort in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep resolve|RESOLVE_KEY|effort in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/loop_resolve.py"
  - "grep background|sys\\.argv|def launch in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/review.py"
  - "grep def find_matching_run in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/state.py"
  - "grep def _resume_question|def check_no_paused_run in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep PERSISTENT_SESSION_STEP_TYPES\\s*[:=] in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/classification.py"
  - "grep RESOLVE_KEY|resolve_cfg|resolve_config|RESOLVE_ALLOWED|_RESOLVE in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline"
  - "grep effort in /Users/manta/source/repos/manta/squadron/src/squadron/cli/background"
  - "grep render_step_instructions\\(|_render_review\\( in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep _step_sdk_candidate|_session_level_asked|_claude_candidate in /Users/manta/source/repos/manta/squadron"
  - "grep effort in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/sdk_session.py"
  - "grep effort in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/run_session.py"
  - "grep effort in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/actions/review.py"
  - "grep effort in /Users/manta/source/repos/manta/squadron"
  - "grep def _review_template_model_fallback in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/classification.py"
  - "grep alias\\.get\\(\"effort\"\\)|\\[\"effort\"\\]|effort =|_METADATA_KEYS|\"cost_tier\" in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep _parse_loop_config\\(|_run_loop_resolve|_resolve_loop\\(|resolve=.*get\\(|config\\.get\\(\"loop\"\\)|\"loop\" in step\\.config|step\\.config\\[\"loop\"\\] in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline"
  - "grep slice.*958|D4|--effort in /Users/manta/source/repos/manta/squadron/docs/PIPELINES.md"
  - "list_files project-documents/user/slices/958* in ."
  - "grep \"loop\"|resolve in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/steps/phase.py"
  - "grep _run_review_command\\(|resolve_reviewer\\(|effort_flag=|recipe_review_request\\(|render_stage_section\\(|merge_recipe\\( in /Users/manta/source/repos/manta/squadron/src"
  - "grep effort in /Users/manta/source/repos/manta/squadron/src/squadron/mcp"
  - "grep _review_template\\b|def _review_template\\(|resolve_review_model_ref\\( in /Users/manta/source/repos/manta/squadron/src"
  - "grep def effort_for_session in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/usage_capture.py"
  - "grep _fan_out_aggregate|def inner_steps in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/steps"
  - "grep applies_effort in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep def sdk_effort_options in /Users/manta/source/repos/manta/squadron/src/squadron/providers/sdk/provider.py"
  - "grep effort in /Users/manta/source/repos/manta/squadron/src/squadron/providers/codex"
  - "grep _session_model|_resolve_session_model|\\.profile\\b.*sdk|_dispatch_via_session\\(|_dispatch_via_agent\\(|is_sdk_profile in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/actions/dispatch.py"
  - "grep ^async def _execute_loop|^async def _execute_loop_step|^async def _execute_loop_body|_apply_resolve|resolve_config=|_resolve_loop_notes|_resolve_notes\\( in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/executor.py"
  - "grep test_the_key|resolve.*effort|--flagged in /Users/manta/source/repos/manta/squadron/tests/cli/commands/test_run_effort.py"
  - "grep def test_an_item_resume_applies_the_param in /Users/manta/source/repos/manta/squadron/tests/cli/commands/test_run_effort.py"
  - "grep def handle_item_resume|def handle_flagged_resume in /Users/manta/source/repos/manta/squadron/src/squadron/cli"
turns: 54
promptTokens: 3059410
cachedTokens: 2820807
cacheWriteTokens: 238573
completionTokens: 43342
durationSeconds: 281.8
costUsd: 1.678984
runId: run-20261230-p456-7c967283
squadronVersion: 0.26.15
findings:
  - id: F001
    severity: concern
    category: correctness
    summary: "A loop's `resolve:` level is checked against a session level picked without it"
    location: "src/squadron/pipeline/classification.py:289-295"
  - id: F002
    severity: note
    category: documentation-drift
    summary: "Public helper without a docstring"
    location: "src/squadron/pipeline/effort_validation.py#has_placeholder"
  - id: F003
    severity: pass
    category: correctness
    summary: "An asked level reaches the call or is refused"
    location: "src/squadron/pipeline/resolver.py:187-217"
---

# Review: code — slice 958

**Verdict:** CONCERNS
**Model:** sonnet-high-behavior

## Recipe

Recipe `sonnet-high-behavior`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review sonnet-high | review | sonnet-high | claude-sonnet-5-6 | ok | 4 findings | $1.6790 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| sonnet-high | test-debt | CONCERN | tests/cli/commands/test_run_effort.py:108-112 | The item-resume test does not show the param is applied, and `--flagged` is untested |

## Findings

### [CONCERN] A loop's `resolve:` level is checked against a session level picked without it

`effort_check` adds a loop's `resolve` dispatch to the calls it checks (`src/squadron/pipeline/effort_check.py:185-189`). Classification has no row for it, because `LoopStepType.inner_steps` returns only `steps`. So a key on `resolve` alone never makes `session_opener` skip one-shot rows, although design D6 says a session step with the key does.

For example:

1. A first step `dispatch: {model: haiku, allowed_tools: []}`, which never uses the session.
2. A loop whose body dispatches on `sonnet-high` with no key.
3. That loop's `resolve: {model: sonnet-high, effort: high}`.

The rows are the `haiku` step and the loop body. Nothing is "asking", so the `haiku` step is picked and the session level is `None`. The check then refuses `resolve` for conflicting with a step that never uses the session. Skipping that step would give `high`, and the run would be valid.

`_session_level_asked` (`src/squadron/pipeline/executor.py:928-946`) has the same gap, because it recurses only through `body_steps`. It is a second copy of the "who runs in the session" rule, separate from `_ModelCall.in_claude_session`.

To fix it, have both places count the `resolve` dispatch, ideally through one shared step walker, and add a test for this case.

Reviewer: sonnet-high

### [NOTE] Public helper without a docstring

`has_placeholder` is imported by `effort_check.py` but has no docstring. Its rule, that any string containing `{` counts as unfilled, is worth stating.

Reviewer: sonnet-high

### [PASS] An asked level reaches the call or is refused

- **Providers:** the SDK, OpenAI and Codex providers all declare `applies_effort=True`.
- **Review fallback:** `EffortRefusedError` is not a `ModelResolutionError`, so the default-reviewer fallback in `ReviewAction._resolve_alias` cannot hide a refusal.
- **Review commands:** all five pass `effort_flag` through to `_run_review_command`.
- **Param leakage:** `step_effort` is reserved and written only for steps that have the key, so a param named `effort` does not reach other steps.

Reviewer: sonnet-high

### Run Digest

- Response length: 2700 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 54
- Tokens — prompt / cached / cache write / completion / reasoning: 3059410 / 2820807 / 238573 / 43342 / not computed
- Duration: 281.8 s
- Cost: $1.68
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
