---
docType: review
layer: project
reviewType: tasks
slice: repeated-reviewers-and-finding-dedupe
conventionsSource: none
projectRules: [general.md]
project: squadron
verdict: FAIL
verdictSource: stated
sourceDocument: project-documents/user/tasks/435-tasks.repeated-reviewers-and-finding-dedupe.md
aiModel: claude-haiku-5-5
aiProfile: sdk
status: complete
dateCreated: 20261129
dateUpdated: 20261129
reviewedSha: 4d2f23519afbd02d8e02b3e607edadf990a8d669
reviewedBlob: cadc490b84df2a55951c2f92678ff620aeb4a504
reviewedBlobCurrent: false
revision_number: 1
toolsGiven: [read_file, list_files, grep]
toolCallsMade: 94
injected:
  - key: input
    path: "project-documents/user/tasks/435-tasks.repeated-reviewers-and-finding-dedupe.md"
    chars: 27194
    sha256: 337b839999195f463f1caf7385914a9e9f15ca6be6806dca3509d0b312cf7f66
    whole: true
  - key: against
    path: "project-documents/user/slices/435-slice.repeated-reviewers-and-finding-dedupe.md"
    chars: 26056
    sha256: 53903d83dfd11ac21155631999d84a926c492e5d87baa3827cddbbdd5e05b3ad
    whole: true
filesRead:
  - "project-documents/user/slices/438-slice.pause-a-review-loop-on-a-parent-conflict.md"
  - "src/squadron/recipes/recipe.py"
  - "src/squadron/recipes/recipe_runner.py"
  - "src/squadron/recipes/recipe_outcome.py"
  - "src/squadron/recipes/stage_config.py"
  - "src/squadron/recipes/reviewer_options.py"
  - "src/squadron/recipes/recipe_record.py"
  - "src/squadron/recipes/model_ref.py"
  - "src/squadron/metrology/recipe_review_models.py"
  - "src/squadron/data/recipes/haiku-line-pass.yaml"
  - "src/squadron/recipes/recipe_merge.py"
  - "src/squadron/review/review_client.py"
  - "src/squadron/review/templates/__init__.py"
  - "src/squadron/recipes/comb_call.py"
  - "tests/benchmark/recall/test_recipe.py"
  - "tests/recipes/test_identity_pins.py"
  - "tests/recipes/support.py"
  - "src/squadron/benchmark/recall/recipe_dirs.py"
  - "src/squadron/benchmark/recall/real_work.py"
  - "src/squadron/recipes/recipe_review.py"
  - "src/squadron/cli/commands/benchmark_recall_report.py"
  - "src/squadron/pipeline/classification.py"
  - "src/squadron/pipeline/actions/review_recipe.py"
  - "src/squadron/cli/commands/benchmark_recall_run.py"
  - "tests/pipeline/test_builtin_pipelines.py"
  - "tests/review/test_tool_exclusions.py"
  - "tests/review/test_templates.py"
  - "tests/providers/codex/test_agent.py"
  - "tests/review/test_review_client.py"
  - "project-documents/user/reference/review-recall-results/20261129-dedupe/dedupe_spike.py"
  - "project-documents/user/reference/review-recall-results/20261129-dedupe/README.md"
  - "tests/pipeline/test_classification.py"
  - "tests/benchmark/recall/test_real_work.py"
  - "src/squadron/data/templates/comb.yaml"
  - "tests/recipes/test_recipe_runner.py"
  - "tests/recipes/conftest.py"
  - "src/squadron/replay/runner.py"
  - "src/squadron/cli/commands/review_revise.py"
  - "src/squadron/pipeline/review_revise.py"
searches:
  - "list_files src/squadron/recipes/*.py in /Users/manta/source/repos/manta/squadron"
  - "list_files data/recipes/*.yaml in /Users/manta/source/repos/manta/squadron"
  - "list_files data/pipelines/*.yaml in /Users/manta/source/repos/manta/squadron"
  - "list_files project-documents/user/reference/review-recall-results/**/*.py in /Users/manta/source/repos/manta/squadron"
  - "list_files project-documents/user/slices/438* in /Users/manta/source/repos/manta/squadron"
  - "list_files **/recipes/*.yaml in /Users/manta/source/repos/manta/squadron/src"
  - "list_files **/pipelines/P*.yaml in /Users/manta/source/repos/manta/squadron/src"
  - "list_files **/templates/*.yaml in /Users/manta/source/repos/manta/squadron/src"
  - "list_files project-documents/user/reference/review-recall-results/20261122-reading/**/* in /Users/manta/source/repos/manta/squadron"
  - "list_files project-documents/user/reference/review-recall-results/20261129-dedupe/**/* in /Users/manta/source/repos/manta/squadron"
  - "grep class StageKind|DEDUPE|StageKind\\.|for kind in StageKind|in StageKind\\b|len\\(StageKind\\)|list\\(StageKind\\) in /Users/manta/source/repos/manta/squadron"
  - "grep members = |recipe\\.(reviewers|combs)|\\.combs\\b in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/classification.py"
  - "grep def recipe_isolation_failure|tools: false|tools is False|options\\.tools|declaration|recipe_isolation_failure\\( in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep def assemble_system_prompt|TemplateOutput\\.REVIEW|no_tools|def _resolve_output|class TemplateOutput|GROUPS|COMB\\b|\"comb\"|output: in /Users/manta/source/repos/manta/squadron/src/squadron/review"
  - "grep def (test_every_builtin_template_is_classified|test_each_omission_carries_its_reason_in_the_yaml|test_no_builtin_template_loads_claude_settings|test_every_shipped_review_template_accepted|test_decisions_reply_gets_no_review_recovery|test_document_and_code_reviews_use_separate_params|test_builtin_pip\u2026 in /Users/manta/source/repos/manta/squadron"
  - "list_files project-documents/user/reference/review-recall-recipes/*.yaml in /Users/manta/source/repos/manta/squadron"
  - "list_files tests/recipes/test_{import_boundary,stage_config,recipe_runner,recipe_merge,recipe_options,recipe_outcome,recipe_review,dedupe}*.py in /Users/manta/source/repos/manta/squadron"
  - "grep load_recipes?\\(|RecallRefusal|benchmark_recipe_dirs in /Users/manta/source/repos/manta/squadron/src"
  - "grep \\.call_options\\(|RecipePlan\\(|RecipeReviewCall\\(|RecipeStageResult\\(|ReviewerOutcome\\(|RecipeOutcome\\(|RecipeProgress\\(\\) in /Users/manta/source/repos/manta/squadron"
  - "grep def _classify_alias_set in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/classification.py"
  - "grep recipe_isolation_failure in /Users/manta/source/repos/manta/squadron"
  - "grep _plan\\(|REFUSED_ERRORS|except \\(|except RecallRefusal|except .*RecipeError in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/benchmark_recall_run.py"
  - "grep review-model|code-review-model|review:|^  [a-z-]+:|^params|^  - |name: |type: |design|tasks in /Users/manta/source/repos/manta/squadron/src/squadron/data/pipelines"
  - "grep len\\(.*(templates|TEMPLATES|builtin|list_templates)|== \\d+\\s*$|yaml\\.glob|glob\\(\"\\*\\.yaml\"\\)|templates/\\*\\.yaml in /Users/manta/source/repos/manta/squadron/tests"
  - "list_files project-documents/user/reference/review-recall-results/20261122-reading/out/{context-forge-210-slice,context-forge-240-arch,migratory-149-slice,squadron-362-design}-haiku-xhigh-*.json in /Users/manta/source/repos/manta/squadron"
  - "list_files project-documents/user/reference/review-recall-results/20261122-reading/{map.json,grade/context-forge-210-slice/hits.json,grade/context-forge-240-arch/hits.json,grade/migratory-149-slice/hits.json,grade/squadron-362-design/hits.json} in /Users/manta/source/repos/manta/squadron"
  - "grep grade|map\\.json|hits\\.json|\\*\\.json|reading|review-recall|dedupe in /Users/manta/source/repos/manta/squadron/.gitignore"
  - "list_files project-documents/user/reference/review-recall-results/20261122-reading/grade/context-forge-210-slice/* in /Users/manta/source/repos/manta/squadron"
  - "grep repeat|dedupe|reviewer_options in /Users/manta/source/repos/manta/squadron/tests"
  - "grep Undecided/review|Dedupe|Merged|COLUMNS|\\| Recipe \\||Cost/review|real_work|render_real_work|build_rows in /Users/manta/source/repos/manta/squadron/tests"
  - "grep ReviewerOptions\\(|model_fields|extra|\"repeat\"|dedupe in /Users/manta/source/repos/manta/squadron/tests/recipes/test_recipe_options.py"
  - "grep load_recipe\\(|required_stages\\(|plan_recipe\\(|planned_stages\\(|resolve_recipe\\(|find_recipe\\( in /Users/manta/source/repos/manta/squadron/src"
  - "grep ^(CONFIG_FAILURE|HARNESS_FAILURE|class StageOutcome)|OK = |CONFIG_FAILURE =|HARNESS_FAILURE = in /Users/manta/source/repos/manta/squadron/src/squadron/metrology/recall_run_models.py"
  - "grep \\.reviewers\\b|reviewer_outcome|by_alias|\\{s\\.alias|\\{s\\.reviewer|\\{r\\.reviewer|\\{o\\.reviewer in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep STAGE_TEMPLATES|set\\(StageKind|StageKind\\.__members__|output must be one of|TemplateOutput in /Users/manta/source/repos/manta/squadron/tests"
  - "list_files tests/{cli/test_review_recipe.py,pipeline/actions/test_review_recipe.py,recipes/test_recipe_outcome.py,recipes/test_recipe_record.py,recipes/test_recipe_review.py,benchmark/recall/test_recall_run_models.py} in /Users/manta/source/repos/manta/squadron"
  - "grep ^## |^### Added|Recipe reviews|haiku-xhigh|haiku-line-pass|review-model|first-review|^\\| P4|^\\| P5|^\\| P45|^\\| P456|^\\| P56|^\\| P2  in /Users/manta/source/repos/manta/squadron/docs/PIPELINES.md"
  - "grep ^## \\[Unreleased\\]|^### Added|^## \\[0\\.24\\.40\\]|^## \\[0\\.24\\.39\\] in /Users/manta/source/repos/manta/squadron/CHANGELOG.md"
  - "grep \"--model\"|\"-m\"|\"--verbose\"|\"-v\"|def review_slice|def review_command|slice in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/review.py"
  - "grep dedupe in /Users/manta/source/repos/manta/squadron/src"
  - "grep dedupe|\"--model\"|'--model' in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep dedupe in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep model.*typer\\.Option\\(|ModelOption|\"--model\", \"-m\"|\"-m\", \"--model\" in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/review.py"
  - "grep build_recipe_record|RecipeProgress\\(\\)\\.complete|\\.complete\\b.*RecipeProgress|def test_.*complete in /Users/manta/source/repos/manta/squadron/tests"
  - "grep except|REFUSED_ERRORS|RUN_ERRORS in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/benchmark_recall_label.py"
  - "grep haiku-solr-luna\\b|haiku-line-pass\\b in /Users/manta/source/repos/manta/squadron"
  - "grep ^ in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/classification.py"
  - "grep def test_document_and_code|def test_tools_false_reviewer_on_a_provider|def test_unknown_review_model|def test_unknown in /Users/manta/source/repos/manta/squadron/tests"
  - "grep review-model|code-review-model|REVIEW_MODEL_PARAM|\"model\"\\s*:\\s*\\{|KNOWN_PARAMS|known_params in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep PIPELINE_OF_PHASE|PIPELINE_FOR|_PIPELINE\\w* = |\"P4\"|\"P5\"|\"P45\"|\"P56\"|\"P456\"|\"P2\"|\"tasks\"|\"design\"|\"slice\" in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep load_pipeline|PIPELINE|pipeline_name|definition =|_MAP|P4|P5|REVISER_PARAM =|first in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/review_revise.py"
  - "grep def build_review_revise_definition|def _review_revise_steps|review_revise|kind|phase|design|tasks|review: in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands"
  - "grep \\\"(P4|P5|P45|P456|P56)\\\"|'(P4|P5|P45|P456|P56)'|run (P4|P5|P45|P456|P56)\\b in /Users/manta/source/repos/manta/squadron/src/squadron"
sectionsInDocument: 18
sectionsCovered: 18
effort: xhigh
turns: 95
promptTokens: 8251785
cachedTokens: 7930799
cacheWriteTokens: 320908
completionTokens: 159067
durationSeconds: 671.7
costUsd: 0.974532
costBasis: provider
runId: run-20261129-p5-6c01f74d
squadronVersion: 0.24.38
findings:
  - id: F001
    severity: fail
    category: caller-regression
    summary: "Replay passes `review-model` to P4/P5, which Task 14 stops reading for the first review"
    location: "src/squadron/replay/runner.py:256"
  - id: F002
    severity: concern
    category: specification
    summary: "Task 9's \"fewer than two repeats\" condition contradicts its own parenthetical"
    location: "project-documents/user/tasks/435-tasks.repeated-reviewers-and-finding-dedupe.md:154"
  - id: F003
    severity: concern
    category: test-plan
    summary: "The dedupe test helpers build `RecipeReviewCall` without `dedupe_call`"
    location: "tests/recipes/support.py:208"
  - id: F004
    severity: concern
    category: test-plan
    summary: "Task 14 cannot parametrize `test_document_and_code_reviews_use_separate_params` over all five pipelines as written"
    location: "tests/pipeline/test_builtin_pipelines.py:65"
  - id: F005
    severity: concern
    category: coverage
    summary: "No test covers `repeat: 2` without `dedupe`"
    location: "project-documents/user/tasks/435-tasks.repeated-reviewers-and-finding-dedupe.md:158"
  - id: F006
    severity: concern
    category: coverage
    summary: "The design requires the isolation refusal in the pipeline's pre-run check, and Task 7 does not add it there"
    location: "project-documents/user/slices/435-slice.repeated-reviewers-and-finding-dedupe.md:265"
  - id: F007
    severity: concern
    category: edge-case
    summary: "`Merged/review` has no value when every dedupe stage in a row failed"
    location: "src/squadron/benchmark/recall/real_work.py:134"
  - id: F008
    severity: concern
    category: test-plan
    summary: "The parity test's inputs are underspecified"
    location: "project-documents/user/reference/review-recall-results/20261129-dedupe/dedupe_spike.py:45"
  - id: F009
    severity: concern
    category: commit-cadence
    summary: "Thirteen commit markers, placed after nearly every task"
    location: "project-documents/user/tasks/435-tasks.repeated-reviewers-and-finding-dedupe.md:90"
  - id: F010
    severity: concern
    category: file-size
    summary: "`recipe_runner.py` is already over the size guideline, and Task 9 adds to it"
    location: "src/squadron/recipes/recipe_runner.py:1"
  - id: F011
    severity: note
    category: completeness
    summary: "Task 8 names no test file, and nothing tests `build_recipe_record` today"
    location: "src/squadron/recipes/recipe_record.py:148"
  - id: F012
    severity: note
    category: docs
    summary: "The pins docstring says the opposite of the pin Task 4 adds"
    location: "tests/recipes/test_identity_pins.py:1"
  - id: F013
    severity: note
    category: test-plan
    summary: "Task 11's named pins pass unchanged"
    location: "tests/benchmark/recall/test_real_work.py:194"
  - id: F014
    severity: note
    category: specification
    summary: "`dedupe.yaml` needs `name`, `description` and `permission_mode`, which the task does not list"
    location: "src/squadron/review/templates/__init__.py:196"
  - id: F015
    severity: note
    category: test-plan
    summary: "Byte-exact parity needs the separators `prompt_for` uses"
    location: "project-documents/user/reference/review-recall-results/20261129-dedupe/dedupe_spike.py:68"
  - id: F016
    severity: note
    category: sequencing
    summary: "Task 1 assumes the task file is already committed"
    location: "project-documents/user/tasks/435-tasks.repeated-reviewers-and-finding-dedupe.md:57"
  - id: F017
    severity: note
    category: sequencing
    summary: "Task 16's BLOCKED rule covers only provider failures"
    location: "project-documents/user/tasks/435-tasks.repeated-reviewers-and-finding-dedupe.md:232"
  - id: F018
    severity: note
    category: docs
    summary: "The CHANGELOG bullet should say that `review-model` no longer covers the first review"
    location: "project-documents/user/tasks/435-tasks.repeated-reviewers-and-finding-dedupe.md:225"
---

# Review: tasks — slice 435

**Verdict:** FAIL
**Model:** claude-haiku-5-5

## Findings

### [FAIL] Replay passes `review-model` to P4/P5, which Task 14 stops reading for the first review

`_replay_config` runs `sq run P4` for design and `P5` for tasks (`PIPELINE_OF_PHASE`, runner.py:53-55), with `-p review-model=<request.reviewer.alias>` (runner.py:264). That alias is the reviewer under test. Task 14 changes the phase-step review in all five pipelines to `{first-review-model}`, which defaults to `haiku-xhigh-x2`. After that change a replay's first review ignores the reviewer it was asked to measure. The design's unchanged list (slice design line 213) does not name replay, and no task or test touches `replay/runner.py`. The fix belongs in the plan: pass `first-review-model=<alias>` in the same argv and add an argv test. I checked the other `review-model` caller, `sq review <doc> --max`. It builds its first review from the loop body (`pipeline/review_revise.py:81-105`, which keeps `{review-model}`), so the design's claim holds there.

### [CONCERN] Task 9's "fewer than two repeats" condition contradicts its own parenthetical

The task says "no call ... when fewer than two repeats succeeded (no OK review stage)". "No OK review stage" means zero successes. D3 and D7 (design line 131, "when only one run succeeded") require the same skip for one success. A junior following the parenthetical would send one run's findings to the dedupe model, which would then fail as a one-run group. Say "fewer than two OK review stages".

### [CONCERN] The dedupe test helpers build `RecipeReviewCall` without `dedupe_call`

Task 9 defaults `dedupe_call` to `None` and raises `ValueError` for a dedupe recipe run without it. But `run_scripted` (support.py:208-214), `_run` in tests/recipes/test_recipe_runner.py:66-72, and tests/recipes/test_recipe_review.py:71 all construct `RecipeReviewCall` directly and never set it. Every dedupe test built on these helpers would raise. Task 9 should say to pass `dedupe_call=call_dedupe` in each helper.

### [CONCERN] Task 14 cannot parametrize `test_document_and_code_reviews_use_separate_params` over all five pipelines as written

`_CODE_REVIEWER_PARAM` (lines 65-74) has entries only for P6, implement, implement-plan, review, P56 and P456. The test indexes it by pipeline name (line 104), so P4, P5 and P45 raise `KeyError`. Those three have no code-review step: P4 has the slice phase review and loop, P5 has tasks only, and P45 has design and tasks. The `code_models == {...}` assertion needs a case for an empty set. The document-review assertion also changes, since phase steps now use `{first-review-model}` and loops keep `{review-model}`. Task 14 says "parametrized over all five" and says nothing about either.

### [CONCERN] No test covers `repeat: 2` without `dedupe`

The design says a recipe may use `repeat` with no `dedupe`, and the review "is then the plain union" (slice design line 125). Every Task 9 test runs a dedupe recipe, and Task 3's `required_stages` test uses `dedupe: haiku`. Nothing checks that `repeat: 2` alone gives two review stages, no dedupe stage, and a merge with no groups. Split Task 9 into (a) repeats with no dedupe and (b) the dedupe stage. That also lets the repeat loop be tested first.

### [CONCERN] The design requires the isolation refusal in the pipeline's pre-run check, and Task 7 does not add it there

Design line 265 says an alias whose provider does not honor an empty tool list "is refused before any review call, by `sq review` and by the pipeline's pre-run check." Task 7 adds the dedupe alias to the member list at `pipeline/classification.py:480`, which covers only the unknown-alias case. It adds the isolation check only to `recipe_isolation_failure` (`pipeline/actions/review_recipe.py:45-65`), which runs at action time (`pipeline/actions/review.py:345`) and in the CLI (`cli/commands/review.py:781`). Either the pre-run path must run the isolation check too, with a test, or the criterion must be narrowed to match D3's existing `tools: false` path.

### [CONCERN] `Merged/review` has no value when every dedupe stage in a row failed

`_per_review` divides by a count. Task 11 averages `Merged/review` over the reviews whose dedupe stage succeeded, and shows `—` only for rows with no dedupe stage. A row where every dedupe failed has a zero denominator, so `_row_cells` would raise `ZeroDivisionError` or print a misleading `0.0`. Task 11 should specify `—` for that case and test it. The listed tests cover one failed record among successes, not an all-failed row.

### [CONCERN] The parity test's inputs are underspecified

`load_case` reads `grade/<case>/hits.json` and `grade/<case>/<slot>.json`. `main()` chooses each run's slot from `map.json`, keeping entries with alias `haiku-xhigh` and arm `new` (lines 142-147). The `out/` JSON that Task 6 implies is a different layout, and the script does not read it. The four sample cases do have `map.json`, `hits.json` and `rNN.json`, so the data is present. Task 6 should say to reproduce that slot mapping or call the script's own `load_case`. Otherwise the implementer will read the wrong files and fail the parity check for a reason unrelated to the code.

### [CONCERN] Thirteen commit markers, placed after nearly every task

The markers are at lines 90, 104, 122, 134, 148, 164, 179, 192, 201, 210, 220, 228 and 238, after Tasks 4 through 16. The rule wants markers at working, tested points, not after every task. Tasks 2–3 are plumbing that is committed with Task 4, and Tasks 5–8 are non-behavioral. A set of four or five would fit: after Task 4 (keys and shapes), after Task 9 (repeats and dedupe run end to end), after Task 11 (report), after Task 14 (pipelines), and one for docs and the live review.

### [CONCERN] `recipe_runner.py` is already over the size guideline, and Task 9 adds to it

The file is 327 lines. `reviewer_options.py:3-4` records that 437 moved code out for that reason. Task 9 adds a repeat loop and `_run_dedupe`, with its label and record glue, to the runner. Context Summary line 51 accepts that growth. Move the dedupe stage body into `recipes/dedupe.py` or a sibling module, exposing the `_Run` pieces it needs, as 437 did.

### [NOTE] Task 8 names no test file, and nothing tests `build_recipe_record` today

Task 8's label, `complete` and record tests (task file lines 143-145) name no file. No test under `tests/` references `build_recipe_record`. Name the file, for example a new `tests/recipes/test_recipe_record.py`. Task 12's tests also name no file.

### [NOTE] The pins docstring says the opposite of the pin Task 4 adds

The docstring (lines 1-8) says the pins were recorded before slice 437 and cover recipes with neither `reviewer_options` nor `keep_categories`. `haiku-line-pass` has both. The new pin is still a valid regression pin, but Task 4 should update the docstring.

### [NOTE] Task 11's named pins pass unchanged

Each pin is a row prefix that ends before the new columns: `| 1 | 0 (0) | 3.0 | 2.0 | 1.0 |`, `| duo [hhhhhhhh] | 1 | 0 (0) |` and `| 1 | 0 (0) | 3.0 | 0.0 | 3.0 |`. Inserting the columns after `Undecided/review` leaves them true. The "mechanical" bullet is not needed. Context Summary line 48 allows test edits only where needed, so say "only if a pin fails".

### [NOTE] `dedupe.yaml` needs `name`, `description` and `permission_mode`, which the task does not list

`load_template` reads `name`, `description`, `system_prompt`, `allowed_tools` and `permission_mode` with `data[...]` (lines 196-200), so a missing key raises `KeyError`. `builtin_template("dedupe")` also needs `name: dedupe`. Task 5 says to follow `comb.yaml`, but it should list these keys.

### [NOTE] Byte-exact parity needs the separators `prompt_for` uses

`prompt_for` joins `[INSTRUCTIONS, block, block, ...]` with `"\n"`. That gives a blank line after `Findings:` and one between blocks, and each block ends in a newline. `INSTRUCTIONS` ends with `Findings:\n`, so `INSTRUCTIONS + "{findings}"` gives no blank line. Task 6 requires equality with `prompt_for`, so it should state the leading newline and the block separators.

### [NOTE] Task 1 assumes the task file is already committed

Git status shows this file modified in the working tree, so Task 1's "confirm this task file is committed there" fails until the planning commit is made. Say that the planning commit comes first, as the planning cadence requires.

### [NOTE] Task 16's BLOCKED rule covers only provider failures

If the live dedupe reply fails validation, the stage is `CONFIG_FAILURE` and item 2's "Dedupe failed 0" check fails with no instruction. A failed repeat is also possible. Say to record the result as it is and report it.

### [NOTE] The CHANGELOG bullet should say that `review-model` no longer covers the first review

D11 changes what `-p review-model=X` does for design and task reviews. Users who set it to get one reviewer everywhere must now also set `first-review-model`. Task 15's bullet should say so.

### Run Digest

- Response length: 22796 chars
- Response is newline-free: no
- Tool calls made: 94
- Tool calls failed: 1
- Stop reason: end_turn
- Output budget: backend default
- System prompt: preset+append
- Settings sources: none
- Reasoning characters: 0
- Effort: xhigh
- Turns: 95
- Tokens — prompt / cached / cache write / completion / reasoning: 8251785 / 7930799 / 320908 / 159067 / not computed
- Duration: 671.7 s
- Cost: $0.97 (provider)
- `## Summary` located: yes
- `## Findings` located: yes
- Finding-shaped matches — whole response: 18
- Finding-shaped matches — inside fences: 0
- Finding-shaped matches — in findings section: 18
- Finding-shaped matches — surviving validation: 18
