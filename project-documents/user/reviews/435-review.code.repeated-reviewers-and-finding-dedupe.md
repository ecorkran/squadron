---
docType: review
layer: project
reviewType: code
slice: repeated-reviewers-and-finding-dedupe
targetKind: slice
rulesSource: project
projectRules: [general.md, python.md, sql.md, testing.md]
project: squadron
verdict: CONCERNS
verdictSource: derived
sourceDocument: project-documents/user/slices/435-slice.repeated-reviewers-and-finding-dedupe.md
aiModel: haiku-line-pass
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20261129
dateUpdated: 20261129
reviewedSha: d5dd8d5d67cecf2db5a7e97fd481174ca73967a6
reviewedBlob: 4a3bb0c16338dc7323c276b151ab1c878852028b
reviewedBlobCurrent: true
injected: []
filesRead:
  - "src/squadron/recipes/dedupe.py"
  - "src/squadron/recipes/dedupe_stage.py"
  - "src/squadron/recipes/recipe_runner.py"
  - "src/squadron/pipeline/classification.py"
  - "src/squadron/pipeline/actions/review_recipe.py"
  - "src/squadron/benchmark/recall/real_work.py"
  - "src/squadron/recipes/recipe_merge.py"
  - "src/squadron/recipes/recipe_record.py"
  - "src/squadron/replay/runner.py"
  - "src/squadron/recipes/recipe.py"
  - "src/squadron/recipes/stage_config.py"
  - "src/squadron/recipes/kept_findings.py"
  - "src/squadron/recipes/comb_call.py"
  - "src/squadron/review/review_client.py"
  - "src/squadron/recipes/reviewer_options.py"
  - "src/squadron/benchmark/recall/run_plan.py"
  - "src/squadron/recipes/recipe_outcome.py"
searches:
  - "grep TemplateOutput\\.|\\.output\\b|output is|output == in /Users/manta/source/repos/manta/squadron/src"
  - "grep load_recipes\\(|benchmark_recipe_dirs\\(|RecipeReviewCall\\(|run_recipe\\( in /Users/manta/source/repos/manta/squadron/src"
  - "grep D9|no call|made no call|fewer than two|only one run|Merged/review in /Users/manta/source/repos/manta/squadron/project-documents"
  - "grep first-review-model|_replay_config|def _replay_config|\"P4\"|pipeline_name|unknown param|Unknown param|unknown parameter in /Users/manta/source/repos/manta/squadron/src"
  - "grep PIPELINE_OF_PHASE|class Phase|P4\\b|P45|P456|P56|P5\\b|P2\\b|P6\\b in /Users/manta/source/repos/manta/squadron/src/squadron/replay"
  - "grep def _parse_params|def parse_params|unknown param|not a declared|undeclared|params.*not declared|Unknown parameter|unknown_param|--param in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep model_allows_tools|call_options\\(|no_tools: bool|allowed_tools:  in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep model_allows_tools|no_tools|allowed_tools in /Users/manta/source/repos/manta/squadron/src/squadron/review/review_client.py"
  - "grep model_allows_tools|no_tools in /Users/manta/source/repos/manta/squadron/src/squadron/review"
  - "grep parse = |parse: Callable|def _parser_for|is DECISIONS|TemplateOutput\\.DECISIONS in /Users/manta/source/repos/manta/squadron/src/squadron/review"
  - "grep _collect_review\\(|parse=|def _parse_for|parse_review_output|parse_review\\( in /Users/manta/source/repos/manta/squadron/src/squadron/review/review_client.py"
  - "grep recipe_isolation_failure|tool_isolation_failure\\( in /Users/manta/source/repos/manta/squadron/src"
  - "grep tools: false|tools:false in /Users/manta/source/repos/manta/squadron/src/squadron/data"
  - "grep line-length|select\\s*=|extend-select|\\[tool\\.ruff in /Users/manta/source/repos/manta/squadron"
  - "grep ^ in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep \\.format\\( in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep ^.{105,}$ in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep ^.{105,}$ in /Users/manta/source/repos/manta/squadron/tests"
  - "grep STAGE_TEMPLATES|StageKind\\.COMB|StageKind\\.REVIEW|\\[stage\\.kind\\]|\\[s\\.kind\\]|kind\\] in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep ^def |^SYSTEM|reply.exists|exists\\(\\)|subprocess|def ask in /Users/manta/source/repos/manta/squadron/project-documents/user/reference/review-recall-results/20261129-dedupe/dedupe_spike.py"
  - "list_files project-documents/user/reference/review-recall-results/20261129-dedupe/replies/*.reply.txt in /Users/manta/source/repos/manta/squadron"
  - "grep project-documents|review-recall-results in /Users/manta/source/repos/manta/squadron/.gitignore"
  - "grep ^(async def|def|class)  in /Users/manta/source/repos/manta/squadron/src/squadron/review/review_client.py"
  - "grep def _ok_runs|ok_runs\\[0\\]|RUN_PREFIXES|MAX_REPEAT|def call_options|if stage.kind is StageKind.DEDUPE|def _counts|before = len|ok = \\[stage for stage|raw_ref is None|NOT_APPLICABLE|def _options_content|def _record_stage|def make_call|made_call in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep def verdict_from_findings|SCORED_SEVERITIES|Severity\\.FAIL|Severity\\.CONCERN in /Users/manta/source/repos/manta/squadron/src/squadron/review/parsers.py"
turns: 48
promptTokens: 3794847
cachedTokens: 3484054
cacheWriteTokens: 310747
completionTokens: 107373
durationSeconds: 453.5
costUsd: 0.540546
squadronVersion: 0.24.40
findings:
  - id: F001
    severity: concern
    category: correctness
    summary: "\"Merged/review\" averages in reviews whose dedupe never ran"
    location: "src/squadron/benchmark/recall/real_work.py:151-161"
  - id: F002
    severity: concern
    category: type-contract-debt
    summary: "Dedupe reply parsed by hand, with pyright suppressions, at the model-output boundary"
    location: "src/squadron/recipes/dedupe.py:73-114"
  - id: F003
    severity: note
    category: correctness
    summary: "A dedupe that made no call reads \"0 → 0 findings\" in the review file"
    location: "src/squadron/recipes/recipe_merge.py:125-130"
  - id: F004
    severity: note
    category: architectural-decay
    summary: "Two-run assumption is hard-coded apart from `MAX_REPEAT`"
    location: "src/squadron/recipes/dedupe_stage.py:54"
  - id: F005
    severity: note
    category: documentation-drift
    summary: "`call_options` now returns a repeat-only option, against its docstring"
    location: "src/squadron/recipes/recipe.py:128-135"
  - id: F006
    severity: note
    category: architectural-decay
    summary: "The shared isolation check lives in an action module and is now imported by the classifier"
    location: "src/squadron/pipeline/classification.py:38"
  - id: F007
    severity: note
    category: architectural-decay
    summary: "`run_review_with_profile` is about 340 lines and gains another branch"
    location: "src/squadron/review/review_client.py#run_review_with_profile"
  - id: F008
    severity: note
    category: other
    summary: "`STAGE_TEMPLATES` has no entry for the new `DEDUPE` kind"
    location: "src/squadron/benchmark/recall/stage_identity.py:30"
  - id: F009
    severity: note
    category: test-debt
    summary: "Parity tests depend on a throwaway spike script, and tests import helpers from each other"
    location: "tests/recipes/test_dedupe_parity.py#_script"
  - id: F010
    severity: pass
    category: correctness
    summary: "Merged verdict cannot change under any grouping the parser accepts"
    location: "src/squadron/recipes/dedupe.py:125-129"
  - id: F011
    severity: pass
    category: correctness
    summary: "Recipe and stage identity are unchanged for recipes without `repeat` or `dedupe`"
    location: "src/squadron/recipes/recipe_record.py#recipe_hash"
  - id: F012
    severity: note
    category: other
    summary: "Enum and type names used in review_client.py are not visibly imported in the hunks"
    location: "unverified"
  - id: F013
    severity: note
    category: other
    summary: "`Any` used in a new test helper is not visibly imported"
    location: "unverified"
---

# Review: code — slice 435

**Verdict:** CONCERNS
**Model:** haiku-line-pass

## Recipe

Recipe `haiku-line-pass`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh | review | haiku-xhigh | claude-haiku-5-5 | ok | 11 findings | $0.5073 |
| review haiku | review | haiku | claude-haiku-5-5 | ok | 2 findings | $0.0333 |

## Findings

### [CONCERN] "Merged/review" averages in reviews whose dedupe never ran

`_dedupe_cells` treats every OK dedupe stage as a success. A dedupe makes no call when one repeat failed or when the runs hold fewer than two kept findings (`src/squadron/recipes/dedupe_stage.py:47-49`). Those stages are recorded OK with no groups, so they count in the denominator as a dedupe that merged zero. Example: two reviews that each merged 2 and one review with no call give 4/3 = 1.3, not 4/2 = 2.0. The record can tell these apart, since `raw_ref` is `None` only when no call was made (`src/squadron/recipes/recipe_record.py:133-136`), but the report does not check it. `test_real_work.py` only builds OK dedupes with `raw_ref=RAW`, so the gap is untested. This follows D9's literal wording ("reviews whose dedupe stage succeeded") and D3's "recorded OK". If the intent is "reviews where dedupe ran", change the denominator to stages with `raw_ref is not None` and say so in the column note.

Reviewer: haiku-xhigh

### [CONCERN] Dedupe reply parsed by hand, with pyright suppressions, at the model-output boundary

The reply is untrusted model output, and the project rule is Pydantic for external boundaries. Here `json.loads` returns `object`, and `_raw_groups` and `_checked_group` narrow it with `isinstance`. That leaves four `# pyright: ignore` comments (lines 94, 97, 101, 103) covering five rule codes, so strict typing is suppressed exactly where untrusted data is handled. A `DedupeReply(BaseModel)` with `groups: list[list[str]]` would validate the shape. Map `ValidationError` to `DedupeReplyError`, keep the label, duplicate and one-run checks in code, and drop the pragmas. The D7 reason strings and their tests in `tests/recipes/test_dedupe.py` can be kept by mapping messages.

Reviewer: haiku-xhigh

### [NOTE] A dedupe that made no call reads "0 → 0 findings" in the review file

`_counts` uses `len(stage.findings)` for an OK dedupe. A no-call dedupe is recorded with no findings (`dedupe_stage.py:48`), so its row reads `ok | 0 → 0 findings` even when the surviving run kept findings that were never sent. Suggest "not called" to match "not merged" on failure. The cost cell already shows "—". No test pins this row.

Reviewer: haiku-xhigh

### [NOTE] Two-run assumption is hard-coded apart from `MAX_REPEAT`

`MAX_REPEAT = 2` (`recipe.py:44`) is the one run-count constant, but the dedupe path also assumes two runs: `RUN_PREFIXES = {1: "A", 2: "B"}` (`dedupe.py:24`), `label_findings(ok_runs[0].kept, ok_runs[1].kept)` (line 54), and `_ok_runs`, which keys on repeat number across all reviewers (lines 26-33). It is correct today because `Recipe._check_repeat_and_dedupe` allows dedupe with one reviewer and `MAX_REPEAT` is 2. If `MAX_REPEAT` rises, a third run is silently never grouped, where it should fail. Derive the labels from `MAX_REPEAT`, or raise when `len(ok_runs) != 2`.

Reviewer: haiku-xhigh

### [NOTE] `call_options` now returns a repeat-only option, against its docstring

The docstring promises "the options that change how *reviewer* is called; `None` when it has none". `repeat` does not change the call, but `repeat: 2` is not equal to `ReviewerOptions()`, so the method returns it. This is harmless today: `stage_config` ignores `repeat`, so identity is unchanged, and `reviewer_call_options` copies the options through. `benchmark/recall/run_plan.py:168` and `scoring.py:158` rely on this method, so either exclude `repeat` here or correct the docstring.

Reviewer: haiku-xhigh

### [NOTE] The shared isolation check lives in an action module and is now imported by the classifier

`recipe_isolation_failure` is defined in `pipeline/actions/review_recipe.py:45` and has three callers: the classifier (line 483), the CLI (`cli/commands/review.py:48`), and the review action (`pipeline/actions/review.py:345`). The pre-run planning layer now depends on an action module. There is no cycle today. Moving the function to a neutral module beside `tool_isolation_failure` would keep the layers clean.

Reviewer: haiku-xhigh

### [NOTE] `run_review_with_profile` is about 340 lines and gains another branch

The function runs from line 152 to `_collect_review` at line 490, and `review_client.py` is 905 lines. The slice adds the `adds_context` guard (lines 264-283), which is reasonable, but the function was already well past the ~50-line guideline before this change. Extracting the context-injection block would leave the GROUPS bypass in one place instead of two `if` guards. This predates the slice and is not a blocker.

Reviewer: haiku-xhigh

### [NOTE] `STAGE_TEMPLATES` has no entry for the new `DEDUPE` kind

`STAGE_TEMPLATES` is keyed by `StageKind` with entries only for REVIEW and COMB. The lookup at line 48 raises `KeyError` for DEDUPE. The case-set path cannot reach it today because `load_benchmark_recipes` refuses dedupe recipes (`recipe_dirs.py`), but neither the code nor a comment says so. The archived design review asked for either a statement or an entry.

Reviewer: haiku-xhigh

### [NOTE] Parity tests depend on a throwaway spike script, and tests import helpers from each other

`SCRIPT` and `SLOTS` are built at import time from `project-documents/.../20261129-dedupe/dedupe_spike.py` and `map.json`. `_script_groups` skips the spike's subprocess by copying the stored reply into place, which relies on the cache check in `ask` (`dedupe_spike.py:81-87`). If the spike is archived or its cache logic changes, the module fails at collection and the parity checks stop. Separately, `tests/benchmark/recall/test_repeat_dedupe_refusal.py` imports private helpers `_dedupe` and `_deduped` from `test_real_work.py`, and `tests/recipes/test_stage_config.py` imports `DEDUPE_TEMPLATE` from `test_dedupe.py`. Shared builders belong in a support module.

Reviewer: haiku-xhigh

### [PASS] Merged verdict cannot change under any grouping the parser accepts

`representative` picks the highest-severity member, and `merge_group` keeps that member. `verdict_from_findings` (`review/parsers.py:146-163`) depends only on whether any FAIL or CONCERN is present. Merging each group to its highest-severity member keeps the highest severity of every group, so the verdict over merged findings equals the verdict over unmerged findings. `test_dedupe_parity.py` checks this for the 43 stored replies.

Reviewer: haiku-xhigh

### [PASS] Recipe and stage identity are unchanged for recipes without `repeat` or `dedupe`

`recipe_hash` adds `dedupe` only when set (lines 113-114), and `_options_content` adds `repeat` only when it is not 1 (lines 122-130). `stage_config` ignores `repeat` (`stage_config.py:60-89`), so a repeated reviewer's stage key matches its single-run key. I read these paths and did not run the identity pin tests.

Reviewer: haiku-xhigh

### [NOTE] Enum and type names used in review_client.py are not visibly imported in the hunks

The new `TemplateOutput.GROUPS` checks in `assemble_system_prompt` and `run_review_with_profile` (src/squadron/review/review_client.py), and the `DiffInjection`, `ConventionsSource` and `InjectedFile` annotations in the same function, depend on imports that the shown hunks do not add. If `TemplateOutput` or those types are not already imported in that module, the module fails at import time. Confirm the import block of review_client.py.

Reviewer: haiku

### [NOTE] `Any` used in a new test helper is not visibly imported

The `_slice` helper added to tests/cli/test_review_recipe.py annotates its return type as `Any`. The hunk does not show an import for it. Confirm the module's imports.

Reviewer: haiku

### Run Digest

- Response length: 7963 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 48
- Tokens — prompt / cached / cache write / completion / reasoning: 3794847 / 3484054 / 310747 / 107373 / not computed
- Duration: 453.5 s
- Cost: $0.54
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed

## Response (20261129)

- **"Merged/review" averages in reviews whose dedupe never ran — accepted.** The average now covers only dedupe stages that made a call and succeeded; new test in `test_real_work.py`.
- **Dedupe reply parsed by hand — accepted.** The reply's JSON goes through a Pydantic model (`groups: list[list[StrictStr]]`); the pyright suppressions are gone, and the label checks are unchanged.
- **"0 → 0 findings" for a dedupe that made no call — accepted.** The stage table now says `no call`; new test in `test_recipe_merge.py`.
- **`call_options` returns a repeat-only option — accepted.** Options that set only `repeat` now give `None`, as the docstring says; new test in `test_recipe_options.py`.
- **Imports "not visibly" present in `review_client.py` and a test helper — no change.** Both are imported; pyright is clean. The reviewer saw diff hunks only.
- **Other notes — no change.** The two-run limit is the measured case (D1); the isolation check is shared by both callers by design (434); the template table, the long review function and the parity test's use of the measured script are left as they are.
