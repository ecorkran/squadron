---
docType: review
layer: project
reviewType: code
slice: pause-a-review-loop-on-a-parent-conflict
projectRules: [general.md, python.md, sql.md, testing.md]
project: squadron
verdict: PASS
verdictSource: derived
sourceDocument: project-documents/user/slices/438-slice.pause-a-review-loop-on-a-parent-conflict.md
aiModel: haiku-line-pass
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20261130
dateUpdated: 20261130
reviewedSha: f524fcb8644e35b274bc9d0d1b68200adb2acd38
reviewedBlob: 515bfa09ab5589470c74aadfaed02cb37bbaff90
reviewedBlobCurrent: false
revision_number: 1
injected: []
filesRead:
  - "src/squadron/pipeline/parent_conflict.py"
  - "src/squadron/pipeline/executor.py"
  - "src/squadron/pipeline/state.py"
  - "src/squadron/cli/commands/run.py"
  - "src/squadron/pipeline/actions/dispatch.py"
  - "src/squadron/pipeline/actions/review_recipe.py"
  - "src/squadron/recipes/recipe_runner.py"
  - "src/squadron/recipes/reviewer_options.py"
  - "src/squadron/pipeline/actions/review.py"
  - "src/squadron/review/models.py"
  - "src/squadron/pipeline/actions/review_fold.py"
  - "src/squadron/recipes/recipe_merge.py"
  - "src/squadron/pipeline/run_outcome.py"
  - "src/squadron/data/templates/slice.yaml"
  - "docs/PIPELINES.md"
  - "docs/COMMANDS.md"
  - "project-documents/user/slices/438-slice.pause-a-review-loop-on-a-parent-conflict.md"
searches:
  - "grep PARENT_CONFLICT|on_parent_conflict|parent_conflict in /Users/manta/source/repos/manta/squadron/src"
  - "grep PARENT_CONFLICT_RULING|_paused_on_parent_conflict|_parent_conflict_result|check_parent_conflict|parent_conflict|merged_params\\.pop|merged_params\\.setdefault in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/executor.py"
  - "grep def resume_iteration_for|def restored_action_results|def first_unfinished_step|def paused_on_parent_conflict|def _seed_resume_outputs|def _execute_loop_body|merged_params = |merged_params: dict|def finalize|def find_matching_run in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline"
  - "grep _latest_review|latest_review\\(|ruling in /Users/manta/source/repos/manta/squadron/src"
  - "grep pricing_warned|rules_content|options\\[|options\\.get|kwargs in /Users/manta/source/repos/manta/squadron/src/squadron/recipes"
  - "grep review_call=|review_call:|def recipe_review_request in /Users/manta/source/repos/manta/squadron/src"
  - "grep class Severity|class Verdict|FAIL = |CONCERN = |NOTE = |_SEVERITY_RANK|def representative|def merge_group|min\\(|sorted\\( in /Users/manta/source/repos/manta/squadron/src"
  - "grep class Severity|class Verdict|_SEVERITY_RANK|FAIL =  in /Users/manta/source/repos/manta/squadron/src"
  - "grep severity=|\"severity\":|severity\\.lower\\(\\)|severity\\.value in /Users/manta/source/repos/manta/squadron/src/squadron/review/models.py"
  - "grep findings=|\\.__dict__|asdict\\( in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/actions"
  - "grep def recipe_result|def to_action_result|findings=|structured_findings in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep line-length|line_length|\\[tool\\.ruff|E501|max-line in /Users/manta/source/repos/manta/squadron"
  - "grep def list_step_types|^from|^import in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/steps/__init__.py"
  - "grep review_outputs|^from squadron|^import in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/actions/__init__.py"
  - "grep ^.{105,}$ in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep ^.{105,}$ in /Users/manta/source/repos/manta/squadron/tests"
  - "grep ^ in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep rawCategory|raw_category|extra=.forbid|model_config in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep conflicts-with|conflicts_with|conflictsWith in /Users/manta/source/repos/manta/squadron"
  - "grep conflicts-with in /Users/manta/source/repos/manta/squadron/src/squadron/data"
  - "grep on_parent_conflict in /Users/manta/source/repos/manta/squadron/src/squadron/data/pipelines"
  - "grep \\.params = |params=merged|\\\"params\\\": |state\\.params|update_params|record_params in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep reserved_param_error|RESERVED_PARAMS in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep OVERRIDE_INSTRUCTIONS|instructions|paused_on_parent_conflict|ParentConflict|_resume_params in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/item_resume.py"
  - "grep agent_question|loop_exhausted|interactive_checkpoint|on_exhaust in /Users/manta/source/repos/manta/squadron/docs"
  - "grep each|item|batch in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/item_resume.py"
  - "grep on_parent_conflict|parent_conflict|parent-conflict|conflicts-with in /Users/manta/source/repos/manta/squadron/docs"
  - "grep Pausing on a parent conflict|agent_question|awaits_human|usage_limit in /Users/manta/source/repos/manta/squadron/docs"
  - "grep _resume_params\\(|async def _run_loop_rounds|async def _execute_loop_body|def _resolve_prompt\\(|self\\._resolve_prompt\\(|async def execute\\( in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep _resolve_prompt\\b|to_thread\\(\\s*$ in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/actions/dispatch.py"
  - "grep rawCategory|\"severity\"|allowed_keys|ALLOWED|unknown key|extra fields|findings in /Users/manta/source/repos/manta/squadron/src/squadron/events/builtin/frontmatter_gate.py"
  - "grep def _stored_findings|fields\\.fields|\\.get\\(\"findings\"\\)|\"findings\" in /Users/manta/source/repos/manta/squadron/src/squadron/metrology"
  - "grep ^def _(un)?tagged\\( in /Users/manta/source/repos/manta/squadron/tests/pipeline/test_parent_conflict_loop.py"
  - "grep \"conflicts_with\"|'conflicts_with' in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep def review_file|def review_input_files|def finding_input_file|ReviewOutputKey.REVIEW_FILE\\b in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/actions/review_outputs.py"
  - "grep D5|without instructions|no ruling|plain resume|without an answer in /Users/manta/source/repos/manta/squadron/project-documents/user/slices"
turns: 65
promptTokens: 7288158
cachedTokens: 6963738
cacheWriteTokens: 324334
completionTokens: 136417
durationSeconds: 622.9
costUsd: 0.842554
runId: run-20261130-p6-a48451dd
squadronVersion: 0.24.43
findings:
  - id: F001
    severity: note
    category: architectural-decay
    summary: "Three state-file loads per resume, plus repeated lookups"
    location: "src/squadron/pipeline/executor.py:982"
  - id: F002
    severity: note
    category: type-contract-debt
    summary: "`\"conflicts_with\"` is a literal key read in four places"
    location: "src/squadron/pipeline/parent_conflict.py#pausing_findings"
  - id: F003
    severity: note
    category: correctness
    summary: "The question may name a review file that lacks the conflict"
    location: "src/squadron/pipeline/parent_conflict.py:94"
  - id: F004
    severity: note
    category: type-contract-debt
    summary: "Test helpers lack return types, and one `type: ignore` hides a mismatch"
    location: "tests/pipeline/test_parent_conflict_loop.py:40"
  - id: F005
    severity: note
    category: architectural-decay
    summary: "Batch item resume sends instructions to every dispatch"
    location: "src/squadron/pipeline/item_resume.py:296"
  - id: F006
    severity: note
    category: documentation-drift
    summary: "Docs for the new key and kind are uncommitted"
    location: "docs/PIPELINES.md:385"
  - id: F007
    severity: pass
    category: correctness
    summary: "A ruling reaches only the paused loop"
    location: "src/squadron/pipeline/executor.py:1722"
  - id: F008
    severity: pass
    category: correctness
    summary: "Resume state ignores records that have moved on"
    location: "src/squadron/pipeline/state.py:286"
  - id: F009
    severity: pass
    category: security-hygiene
    summary: "Named files are contained to the project"
    location: "src/squadron/pipeline/parent_conflict.py:58"
  - id: F010
    severity: pass
    category: correctness
    summary: "The recipe path carries the tag and the ruling"
    location: "src/squadron/pipeline/actions/review_recipe.py:162"
  - id: F011
    severity: note
    category: other
    summary: "Unverified: sibling helpers and the `Severity` enum were not inspected"
    location: "unverified"
  - id: F012
    severity: note
    category: error-handling-observability
    summary: "A malformed severity on a tagged finding raises instead of being skipped"
    location: "src/squadron/pipeline/parent_conflict.py#pausing_findings"
---

# Review: code — slice 438

**Verdict:** PASS
**Model:** haiku-line-pass

## Recipe

Recipe `haiku-line-pass`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh | review | haiku-xhigh | claude-haiku-5-5 | ok | 12 findings | $0.8176 |
| review haiku | review | haiku | claude-haiku-5-5 | ok | 2 findings | $0.0249 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| haiku-xhigh | performance-resource | CONCERN | src/squadron/pipeline/executor.py:1960 | Synchronous filesystem checks run on the event loop |
| haiku-xhigh | architectural-decay | CONCERN | src/squadron/pipeline/executor.py:1874 | executor.py and `_run_loop_rounds` keep growing past the size guideline |

## Findings

### [NOTE] Three state-file loads per resume, plus repeated lookups

`_paused_on_parent_conflict` parses the whole run-state file only to call one method. `_seed_resume_outputs` (line 933) and `_paused_unfinished` (line 967) already parse it during the same startup, so a resume now parses it three times. Pass the loaded `RunState` to one helper. In dispatch.py, `latest_review(list(context.prior_outputs.values()))` appears three times (lines 988, 1004, 1040), so a small shared helper would remove the repeat. The `Answer with:` line in `_print_parent_conflict` (cli/commands/run.py) also duplicates the agent-question branch of `_display_recovery`.

Reviewer: haiku-xhigh

### [NOTE] `"conflicts_with"` is a literal key read in four places

Findings cross the pipeline as untyped `dict[str, object]`, and the literal `"conflicts_with"` is looked up at parent_conflict.py:49, :61 and :89, and dispatch.py:978. The loop and ruling keys are each defined once as constants, which is the pattern the project asks for. Define this key once beside `FINDING_INPUT_FILE`, or read it through one accessor.

Reviewer: haiku-xhigh

### [NOTE] The question may name a review file that lacks the conflict

`parent_conflict_question` and `check_parent_conflict` (line 117) use `review_file(review)`. For a split review, `review_fold.py:76-78` sets that to the worst part's artifact. A pausing finding can come from a different part, which its `FINDING_INPUT_FILE` tag names (`review_fold.py:94-99`). The `Review:` line can then point at a file that lacks the conflict. Shipped design loops review a single document, so this does not arise there, and no test covers a split review with a conflict. Name the tagged part's review file, or list the part files.

Reviewer: haiku-xhigh

### [NOTE] Test helpers lack return types, and one `type: ignore` hides a mismatch

`_untagged` and `_tagged` (lines 40 and 44) have no return annotation, against the rule to annotate all signatures. In `_loop_result`, `conflict_pipeline(**loop)  # type: ignore[arg-type]` hides a real mismatch: a `dict[str, object]` is unpacked into `max_rounds: int`. Give the helper typed parameters and the ignore is no longer needed.

Reviewer: haiku-xhigh

### [NOTE] Batch item resume sends instructions to every dispatch

`item_params` sets `OVERRIDE_INSTRUCTIONS` unconditionally. That path is only per-item `each` resume. The loader rejects `on_parent_conflict` inside `each` (loader.py, `parent_conflict_key_errors`), so no conflict pause reaches this path today. That safety depends on the loader rule, which nothing here states. Add a comment naming the dependency, so a later change that allows loops in `each` doesn't silently route a ruling to every dispatch.

Reviewer: haiku-xhigh

### [NOTE] Docs for the new key and kind are uncommitted

The working tree documents `on_parent_conflict` (line 385), the "Pausing on a parent conflict" section (line 431), and the `parent_conflict` checkpoint kind (line 1114). `docs/COMMANDS.md:685` lists the kind as well. The session's git status snapshot shows these files as modified, and no docs hunk appears in the reviewed diff. Commit them with the code.

Reviewer: haiku-xhigh

### [PASS] A ruling reaches only the paused loop

`_execute_loop_body` pops `PARENT_CONFLICT_RULING` right after `_run_loop_rounds` returns. Nothing between the top of the function (line 1658) and that pop returns early, so the resolve dispatch and later steps never see the ruling. `_resume_params` (cli/commands/run.py:320-324) writes the answer to the ruling key only when `paused_on_parent_conflict(resume_from)` is true, so `OVERRIDE_INSTRUCTIONS`, which every later dispatch reads, is untouched. The e2e tests check P4, P45 and P456.

Reviewer: haiku-xhigh

### [PASS] Resume state ignores records that have moved on

`paused_on_parent_conflict` requires a conflict checkpoint for the step and a PAUSED latest record for that step. `_append_step` leaves a stale checkpoint in place after a COMPLETED or FAILED record, so the latest-record check is what clears it. `checkpoint_document` runs only for PAUSED status (run_outcome.py:72-73), so a stale checkpoint never reaches a non-paused outcome.

Reviewer: haiku-xhigh

### [PASS] Named files are contained to the project

The model supplies `conflicts_with`. `pausing_findings` resolves `root / named` and accepts it only if it is `is_relative_to(root)` and `is_file()`. Absolute paths, `..` traversal, and symlinks that leave the project fall back to ordinary findings. `tests/pipeline/test_parent_conflict.py` covers `../x.md`, a directory, and a missing file.

Reviewer: haiku-xhigh

### [PASS] The recipe path carries the tag and the ruling

The ruling goes into the options dict. `recipe_runner.py:150` forwards that dict as keyword arguments to every reviewer stage, the same way `pricing_warned` already travels. `conflicts_with` survives the recipe merge through `merge_group` (recipes/dedupe.py) and `structured_findings`, and `test_recipe_runner.py` covers the merged result.

Reviewer: haiku-xhigh

### [NOTE] Unverified: sibling helpers and the `Severity` enum were not inspected

Several changed lines depend on code outside the diff that I could not read: `location_path` in `parsers.py`, `_loop_errors` and `_resolve_messages` in `test_loop_validation.py`, `outcome_of` in `cli/commands/review_revise.py`, and the `Severity` and `Verdict` enums. The new `"conflicts_with" in ...` and `"on_parent_conflict" in _loop_errors(...)` assertions depend on how those helpers return values. Check them against the helpers before relying on this review.

Reviewer: haiku

### [NOTE] A malformed severity on a tagged finding raises instead of being skipped

`Severity(str(finding.get("severity")).upper())` runs for any finding that carries `conflicts_with`. If `severity` is missing or invalid, `str(None).upper()` gives `"NONE"`, and `Severity(...)` raises `ValueError` inside the loop check. The parser normally always sets severity, so this is unlikely in practice, but the check runs on the loop's hot path and a crash there would stop the run.

Reviewer: haiku

### Run Digest

- Response length: 6880 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 65
- Tokens — prompt / cached / cache write / completion / reasoning: 7288158 / 6963738 / 324334 / 136417 / not computed
- Duration: 622.9 s
- Cost: $0.84
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
