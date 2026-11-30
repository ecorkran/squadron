---
docType: review
layer: project
reviewType: code
slice: pause-a-review-loop-on-a-parent-conflict
projectRules: [general.md, python.md, sql.md, testing.md]
project: squadron
verdict: CONCERNS
verdictSource: derived
sourceDocument: project-documents/user/slices/438-slice.pause-a-review-loop-on-a-parent-conflict.md
aiModel: haiku-line-pass
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20261130
dateUpdated: 20261130
reviewedSha: b4e89749dea47537ffa74acfdd11e7976dbd62e3
reviewedBlob: b7388ec6476a091b88ad6ecdab2419a9e804c0da
reviewedBlobCurrent: true
injected: []
filesRead:
  - "src/squadron/pipeline/parent_conflict.py"
  - "src/squadron/review/models.py"
  - "src/squadron/pipeline/actions/review_fold.py"
  - "src/squadron/pipeline/executor.py"
  - "src/squadron/cli/commands/run.py"
  - "project-documents/user/slices/438-slice.pause-a-review-loop-on-a-parent-conflict.md"
  - "src/squadron/pipeline/actions/dispatch.py"
  - "src/squadron/recipes/dedupe.py"
  - "src/squadron/review/persistence.py"
  - "src/squadron/review/parsers.py"
  - "src/squadron/pipeline/actions/review_recipe.py"
  - "src/squadron/review/review_client.py"
  - "src/squadron/recipes/reviewer_options.py"
searches:
  - "grep on_parent_conflict|conflicts-with in /Users/manta/source/repos/manta/squadron"
  - "grep class Severity|class Verdict|^    (FAIL|CONCERN|PASS|INFO)\\b in /Users/manta/source/repos/manta/squadron/src/squadron/review/models.py"
  - "grep severity in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/actions/review.py"
  - "grep findings|class ActionResult|verdict: in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/models.py"
  - "grep findings=|structured_findings|__dict__ in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/actions"
  - "grep def structured_findings|class StructuredFinding|severity:  in /Users/manta/source/repos/manta/squadron/src/squadron/review/models.py"
  - "grep merged_params|PARENT_CONFLICT_RULING|_paused_on_parent_conflict|check_parent_conflict|running_prior in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/executor.py"
  - "grep def resume_iteration_for|def first_unfinished_step|class StepState|    status: |def restored_action_results|checkpoint = None|state.checkpoint = None in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/state.py"
  - "grep \\.params\\b|params= in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/state.py"
  - "grep _resume_params\\(|implicit|init_run\\(|state\\.params|OVERRIDE_INSTRUCTIONS in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/run.py"
  - "grep implicit|no ruling|without a ruling|resume without|D5 in /Users/manta/source/repos/manta/squadron/project-documents/user/slices/438-slice.pause-a-review-loop-on-a-parent-conflict.md"
  - "grep line-length|line_length|\\[tool\\.ruff|select = |extend-select in /Users/manta/source/repos/manta/squadron"
  - "grep _latest_review|_resolve_prompt_from_prior_review|from squadron.pipeline.actions import ActionType|ActionType\\. in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/loop_resolve.py"
  - "grep ^from|^import|ActionType in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/actions/__init__.py"
  - "grep _latest_review\\b in /Users/manta/source/repos/manta/squadron"
  - "grep ^.{105,}$ in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep ^.{105,}$ in /Users/manta/source/repos/manta/squadron/tests"
  - "grep rawCategory|raw_category|locationVerified in /Users/manta/source/repos/manta/squadron/src"
  - "grep def location_path|location_path\\b|from squadron.*location|def _extract_findings in /Users/manta/source/repos/manta/squadron/src/squadron/review/parsers.py"
  - "grep def _parse_|ValueError\\(|Valid:|ExhaustBehavior\\( in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/loop_config.py"
  - "grep ruling|recipe_spent|field\\( in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/actions/review.py"
  - "grep ruling|options\\[|options\\.get|\"ruling\" in /Users/manta/source/repos/manta/squadron/src/squadron/recipes"
  - "grep conflicts-with|location:|category: in /Users/manta/source/repos/manta/squadron/src/squadron/data/templates/slice.yaml"
  - "grep \"raw_category\": |'raw_category': |\"location_verified\":  in /Users/manta/source/repos/manta/squadron/tests"
  - "grep ^\\s*(async )?def \\w+\\((?:[^()]|\\([^()]*\\))*\\):\\s*$ in /Users/manta/source/repos/manta/squadron/tests/pipeline /Users/manta/source/repos/manta/squadron/tests/review /Users/manta/source/repos/manta/squadron/tests/recipes"
  - "grep ^\\s*(async )?def \\w+\\(.*\\):\\s*$ in /Users/manta/source/repos/manta/squadron/tests/pipeline"
  - "grep _warn_loop_abandoned_on_pause|def _loop_exhaust_result|ExecutionStatus.PAUSED in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/executor.py"
  - "grep ^(async )?def (_run_loop_rounds|_execute_loop_body|check_parent_conflict|_parent_conflict_result)\\b in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline"
  - "grep files = conflicting_files|def init_run|params=params in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline"
turns: 50
promptTokens: 4418349
cachedTokens: 4156982
cacheWriteTokens: 261301
completionTokens: 91838
durationSeconds: 407.4
costUsd: 0.499287
runId: run-20261130-p6-a48451dd
squadronVersion: 0.24.43
findings:
  - id: F001
    severity: concern
    category: correctness
    summary: "Implicit resume skips the parent-conflict question"
    location: "src/squadron/cli/commands/run.py:1606-1611"
  - id: F002
    severity: concern
    category: correctness
    summary: "Ruling lists every tagged file, not only the conflicting ones"
    location: "src/squadron/pipeline/actions/dispatch.py:1037"
  - id: F003
    severity: concern
    category: correctness
    summary: "Merged recipe test expects the tagged finding's title, but the untagged representative is kept"
    location: "tests/recipes/test_recipe_runner.py#test_a_merged_recipe_result_keeps_the_conflict_tag"
  - id: F004
    severity: note
    category: architectural-decay
    summary: "Duplicated parse and check logic"
    location: "src/squadron/pipeline/loop_config.py:147"
  - id: F005
    severity: note
    category: performance-resource
    summary: "Each resume reloads the state file several times"
    location: "src/squadron/pipeline/executor.py:653"
  - id: F006
    severity: note
    category: type-contract-debt
    summary: "Test helpers lack return annotations"
    location: "tests/pipeline/test_parent_conflict_loop.py:40"
  - id: F007
    severity: note
    category: documentation-drift
    summary: "Design doc names the wrong function"
    location: "project-documents/user/slices/438-slice.pause-a-review-loop-on-a-parent-conflict.md:101"
  - id: F008
    severity: pass
    category: correctness
    summary: "The ruling is popped after the loop's rounds"
    location: "src/squadron/pipeline/executor.py:1722"
  - id: F009
    severity: note
    category: other
    summary: "Test name says \"no record\" but the test records a paused step"
    location: "tests/pipeline/test_run_outcome.py#test_a_pause_with_no_record_and_no_markers_is_other"
---

# Review: code — slice 438

**Verdict:** CONCERNS
**Model:** haiku-line-pass

## Recipe

Recipe `haiku-line-pass`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh | review | haiku-xhigh | claude-haiku-5-5 | ok | 8 findings | $0.4695 |
| review haiku | review | haiku | claude-haiku-5-5 | ok | 2 findings | $0.0297 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| haiku-xhigh | performance-resource | CONCERN | src/squadron/pipeline/executor.py\#_run_loop_rounds | Blocking filesystem checks run inside an async loop |

## Findings

### [CONCERN] Implicit resume skips the parent-conflict question

On a TTY, a plain `sq run` with a matching paused run asks "Found a paused run (<id>). Resume?" with default yes. The prompt does not show the pause's question or review file. A parent-conflict pause resumed this way goes through `dict(match.params)`, which bypasses `_resume_params`, so no ruling is supplied. `execute_pipeline` then marks the round as answered (executor.py:653-654) and the revise runs toward the parent. D5 treats "no instructions" as a choice the Project Manager makes, but here Enter makes it with the question off screen. Fix: when the matched run's checkpoint is a parent conflict, print its question and review and withhold the implicit resume, pointing to `sq run --resume <id> --instructions "<answer>"`. The tests cover the executor's implicit path (`implicit=True` in `parent_conflict_support.py`), not this prompt.

Reviewer: haiku-xhigh

### [CONCERN] Ruling lists every tagged file, not only the conflicting ones

`_apply_ruling` builds its file list with `conflicting_files(review.findings)`, which covers every tagged finding in the paused review. That includes CONCERN tags, which never pause, and paths that failed the existence check. The prompt then reads "Conflicting file(s): ..." and asks the writer to record a decision naming those files, which D7 makes the only durable record of the ruling. A CONCERN tag on an unrelated file would enter that record as a conflict. Fix: list only the findings `pausing_findings` accepts, using `context.cwd` as the root. The paused review is already in the ruled round's prior outputs, so nothing else changes.

Reviewer: haiku-xhigh

### [CONCERN] Merged recipe test expects the tagged finding's title, but the untagged representative is kept

The test scripts `rev-a` to return `review_finding("cost", Severity.FAIL)` on the first call and the tagged `review_finding("cost cap", Severity.FAIL)` on the second. The dedupe groups `["A1", "B1"]`, so A1 (the untagged "cost", repeat 1) should be the representative. `merge_group` builds the result from `kept` with `replace(kept, ...)`. The only thing that should come from B1 is `conflicts_with`, via `_merged_conflict`. The final assertion, `[("cost cap", "docs/arch.md")]`, therefore looks wrong on the title and should be `("cost", "docs/arch.md")`. I could not run the test to confirm this, so check the representative selection before changing the expectation.

Reviewer: haiku

### [NOTE] Duplicated parse and check logic

`_parse_parent_conflict` repeats the try-enum / raise-`ValueError` pattern already used for `on_exhaust` (loop_config.py:125-130) and `_parse_loop_condition`. A shared `_parse_choice(raw, enum, field)` would serve all three. In `_run_loop_rounds`, the pair `list(running_prior.values())` and `check_parent_conflict(...)` appears at two sites (executor.py:1959-1960 and 2168-2169), which a small helper would hold once.

Reviewer: haiku-xhigh

### [NOTE] Each resume reloads the state file several times

During one resume, `_paused_unfinished` (around executor.py:648), `_paused_on_parent_conflict` (executor.py:653, body at 982-994), and `_seed_resume_outputs` (executor.py:933) each call `StateManager(...).load(run_id)`. Each load parses the full run-state JSON, including every completed step's action results. Loading once and passing the `RunState` down would remove two parses. The effect on a one-shot CLI resume is small.

Reviewer: haiku-xhigh

### [NOTE] Test helpers lack return annotations

`_untagged(review_file: str)` (line 40) and `_tagged(...)` (line 44) have no `->` return type, against the project rule to type-hint all function signatures. Both return `ActionResult`, so add that annotation.

Reviewer: haiku-xhigh

### [NOTE] Design doc names the wrong function

D5 says the new param is "detected in `_paused_unfinished`". The code adds a separate `_paused_on_parent_conflict` (executor.py:982) and leaves `_paused_unfinished` unchanged, as the code's own docstring says. Update the design text to match.

Reviewer: haiku-xhigh

### [PASS] The ruling is popped after the loop's rounds

Checked by reading. `merged_params` is the same dict that later steps and the resolve dispatch read, and the pop runs after `_run_loop_rounds` and before `_resolve_final_notes`, so the ruling does not reach later steps. The ruling is not persisted: `state.py` writes params only in `init_run` (state.py:422-467), and the output of `_resume_params` goes straight to `execute_pipeline`. Also checked: `pausing_findings` cannot hit an unexpected severity, because `StructuredFinding.severity` is `f.severity.value.lower()` over the four-member `Severity` enum. The recipe fold copies finding dicts, so `conflicts_with` survives. The `latest_review` move left no stale `_latest_review` references, and `actions/__init__.py` has no circular import. Changed lines are under the configured 104-character limit.

Reviewer: haiku-xhigh

### [NOTE] Test name says "no record" but the test records a paused step

The test writes a PAUSED `StepResult` with `sm.record_step_completed`, so a step record does exist. What is absent is a parent-conflict record and any kind markers. The name should say so, for example "a_plain_pause_with_no_conflict_record_is_other".

Reviewer: haiku

### Run Digest

- Response length: 5915 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 50
- Tokens — prompt / cached / cache write / completion / reasoning: 4418349 / 4156982 / 261301 / 91838 / not computed
- Duration: 407.4 s
- Cost: $0.50
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
