---
docType: review
layer: project
reviewType: tasks
slice: repeated-reviewers-and-finding-dedupe
conventionsSource: none
projectRules: [general.md]
project: squadron
verdict: CONCERNS
verdictSource: stated
sourceDocument: project-documents/user/tasks/435-tasks.repeated-reviewers-and-finding-dedupe.md
aiModel: claude-haiku-5-5
aiProfile: sdk
status: complete
dateCreated: 20261129
dateUpdated: 20261129
reviewedSha: 5f7aac616c8c972db76d0e3f136ab8bcb02ca654
reviewedBlob: 24676ade1df48dacad8ae5112cd7e8ceb3cabc87
reviewedBlobCurrent: false
revision_number: 2
toolsGiven: [read_file, list_files, grep]
toolCallsMade: 108
injected:
  - key: input
    path: "project-documents/user/tasks/435-tasks.repeated-reviewers-and-finding-dedupe.md"
    chars: 32219
    sha256: 5cdbf6a95970be1e5895f01967701c3fe9cbbb5e4afc9bc669496fbee4725b3f
    whole: true
  - key: against
    path: "project-documents/user/slices/435-slice.repeated-reviewers-and-finding-dedupe.md"
    chars: 26250
    sha256: ee03cfa57e69f3df639d477424e35340343b6ecd540adb730742cfed97427704
    whole: true
filesRead:
  - "src/squadron/recipes/recipe.py"
  - "src/squadron/recipes/recipe_runner.py"
  - "src/squadron/recipes/recipe_outcome.py"
  - "src/squadron/recipes/recipe_merge.py"
  - "src/squadron/recipes/recipe_record.py"
  - "src/squadron/recipes/stage_config.py"
  - "src/squadron/metrology/recipe_review_models.py"
  - "src/squadron/recipes/recipe_review.py"
  - "src/squadron/recipes/comb_call.py"
  - "src/squadron/recipes/model_ref.py"
  - "src/squadron/review/templates/__init__.py"
  - "src/squadron/review/review_client.py"
  - "src/squadron/pipeline/actions/review_recipe.py"
  - "src/squadron/pipeline/classification.py"
  - "tests/pipeline/test_builtin_pipelines.py"
  - "src/squadron/data/pipelines/P456.yaml"
  - "src/squadron/data/pipelines/P4.yaml"
  - "src/squadron/data/pipelines/P5.yaml"
  - "src/squadron/data/pipelines/P45.yaml"
  - "src/squadron/data/pipelines/P56.yaml"
  - "src/squadron/metrology/recall_run_models.py"
  - "src/squadron/benchmark/recall/real_work.py"
  - "src/squadron/benchmark/recall/recipe_dirs.py"
  - "src/squadron/cli/commands/benchmark_recall_run.py"
  - "tests/recipes/test_identity_pins.py"
  - "tests/benchmark/recall/test_recipe.py"
  - "tests/recipes/support.py"
  - "tests/review/test_tool_exclusions.py"
  - "src/squadron/data/templates/comb.yaml"
  - "project-documents/user/reference/review-recall-results/20261129-dedupe/dedupe_spike.py"
  - "src/squadron/pipeline/actions/tool_support.py"
  - "src/squadron/data/recipes/haiku-line-pass.yaml"
  - "src/squadron/data/models.toml"
  - "src/squadron/recipes/reviewer_options.py"
  - "tests/providers/codex/test_agent.py"
  - "tests/review/test_templates.py"
  - "docs/PIPELINES.md"
  - "tests/pipeline/test_classification.py"
  - "project-documents/user/reference/review-recall-results/20261129-dedupe/replies/context-forge-240-arch.reply.txt"
  - "project-documents/user/reference/review-recall-results/20261129-dedupe/replies/migratory-149-slice.reply.txt"
  - "project-documents/user/architecture/420-slices.model-benchmark.md"
  - "tests/pipeline/test_review_revise.py"
  - "src/squadron/pipeline/review_revise.py"
  - "README.md"
searches:
  - "list_files src/squadron/recipes/*.py in ."
  - "list_files src/squadron/metrology/recipe_review_models.py in ."
  - "list_files src/squadron/review/templates/*.py in ."
  - "list_files data/templates/*.yaml in /Users/manta/source/repos/manta/squadron"
  - "list_files tests/recipes/**/*.py in ."
  - "list_files **/templates/comb.yaml in ."
  - "list_files **/recipes/haiku-*.yaml in ."
  - "list_files **/pipelines/P4*.yaml in ."
  - "list_files tests/recipes/test_recipe_record.py in ."
  - "list_files project-documents/user/reference/review-recall-results/**/* in ."
  - "grep StageKind|StageKind\\.(REVIEW|COMB) in /Users/manta/source/repos/manta/squadron"
  - "grep StageKind in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep def assemble_system_prompt|def run_review_with_profile|TemplateOutput|inject_conventions|docs.root|def _resolve_output|Write the review now|no_tools in /Users/manta/source/repos/manta/squadron/src/squadron/review"
  - "grep def _collect_review|def parse_review_output|INJECT_CONVENTIONS_KEY|def _inject_file_contents|conventions_source =|def _conventions|raise .*Error|ReviewParseError|UNKNOWN in /Users/manta/source/repos/manta/squadron/src/squadron/review"
  - "grep def should_inject_file_bodies|def resolve_effective_tools|def find_conventions|def parse_review_output in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep can_read_files=(False|True)|can_read_files: bool in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep raise  in /Users/manta/source/repos/manta/squadron/src/squadron/review/parsers.py"
  - "grep member|recipe_isolation_failure|_review_recipe_row|check_recipe_members|tools in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/classification.py"
  - "grep def test_default_code_pipelines_pass_the_pre_run_check|def test_recipe_no_longer_shipped_is_refused|def test_tools_false_reviewer_on_a_provider_that_keeps|def test_document_and_code_reviews_use_separate_params|def test_builtin_pipeline_validates_and_classifies|def test_builtin_pipeline_passes_strict\u2026 in /Users/manta/source/repos/manta/squadron/tests"
  - "list_files src/squadron/data/pipelines/*.yaml in /Users/manta/source/repos/manta/squadron"
  - "grep _replay_config|review-model|review_model|-p in /Users/manta/source/repos/manta/squadron/src/squadron/replay"
  - "grep review-model|_replay_config|P4|P5 in /Users/manta/source/repos/manta/squadron/tests/replay"
  - "grep load_recipes|RecallRefusal|benchmark_recipe_dirs|load_recipe\\b in /Users/manta/source/repos/manta/squadron/src"
  - "grep COLUMNS|\\[\\d\\]|\\[-\\d\\]|split\\(\\\"\\|\\\"\\)|Undecided|cells\\[ in /Users/manta/source/repos/manta/squadron/tests/benchmark/recall"
  - "grep def load_recipes|load_recipes\\(|benchmark_recipe_dirs\\(|class RecallRefusal in /Users/manta/source/repos/manta/squadron/src"
  - "list_files project-documents/user/reference/review-recall-results/20261129-dedupe/**/* in /Users/manta/source/repos/manta/squadron"
  - "list_files project-documents/user/reference/review-recall-results/20261122-reading/* in /Users/manta/source/repos/manta/squadron"
  - "list_files project-documents/user/reference/review-recall-results/20261122-reading/grade/* in /Users/manta/source/repos/manta/squadron"
  - "list_files **/hits.json in /Users/manta/source/repos/manta/squadron/project-documents/user/reference/review-recall-results/20261122-reading"
  - "grep context-forge-210-slice in /Users/manta/source/repos/manta/squadron/project-documents/user/reference/review-recall-results/20261122-reading/map.json"
  - "grep grade|hits\\.json|reading in /Users/manta/source/repos/manta/squadron/.gitignore"
  - "grep def tool_isolation_failure|SCORED_SEVERITIES =|def comb_input|def split_by_category in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep provider: openai|provider: codex|provider: sdk|^\\s*provider: in /Users/manta/source/repos/manta/squadron/src/squadron/data"
  - "grep honors_empty_tools=|can_read_files= in /Users/manta/source/repos/manta/squadron/src/squadron/providers"
  - "grep ProviderType\\.OPENAI\\b|provider\\s*[:=]\\s*[\"']?openai|\"openai\" in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep ReviewerOptions\\(|model_dump|\\*\\*options|vars\\(|asdict\\( in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep list\\(StageKind\\)|len\\(StageKind\\)|in StageKind\\b|list\\(TemplateOutput\\)|len\\(TemplateOutput\\)|TemplateOutput\\)|for kind in StageKind|StageKind\\)\\s*== in /Users/manta/source/repos/manta/squadron/tests"
  - "grep FINISH_REVIEW_PROMPT\\s*=|def fold_empty_turn|class EmptyFinalTurnError in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "list_files {tests/metrology/test_recipe_review_models.py,tests/benchmark/recall/test_real_work.py,tests/cli/test_review_recipe.py,tests/pipeline/actions/test_review_recipe.py,tests/pipeline/test_classification.py,tests/recipes/test_stage_config.py,tests/recipes/test_recipe_options.py,tests/recipes/test_recipe_\u2026 in /Users/manta/source/repos/manta/squadron"
  - "grep ^## \\[Unreleased\\]|^### (Added|Changed) in /Users/manta/source/repos/manta/squadron/CHANGELOG.md"
  - "grep build_recipe_record|_record_stage|recipe_record import|_Run\\b|recipe_runner import _|from squadron\\.recipes\\.recipe_runner import in /Users/manta/source/repos/manta/squadron/tests"
  - "grep Undecided/review|Verdicts|Cost/review|\\| Stage \\| Kind|Findings \\| Cost|Reviewer: |review rev|comb rev-|outcome_reason|model_dump\\(\\)\\s*==|\\.keys\\(\\)\\)?\\s*== in /Users/manta/source/repos/manta/squadron/tests"
  - "list_files project-documents/user/slices/438* in /Users/manta/source/repos/manta/squadron"
  - "grep except RecallRefusal|RecallRefusal in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands"
  - "grep \\.reviewers\\[|outcome\\.reviewers|\\.reviewers\\)|zip\\(.*reviewers in /Users/manta/source/repos/manta/squadron/src"
  - "grep \\[\\d+\\]|split\\(\\\"\\|\\\"\\)|columns|header in /Users/manta/source/repos/manta/squadron/tests/benchmark/recall/test_real_work.py"
  - "grep \\[aliases\\.haiku\\]|\\[aliases\\.haiku-xhigh\\] in /Users/manta/source/repos/manta/squadron/src/squadron/data/models.toml"
  - "grep recipe_isolation_failure\\(|def run_real_work_report|load_benchmark_recipes|def run_real_work in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep recipe_isolation_failure in /Users/manta/source/repos/manta/squadron/src"
  - "grep for stage in .*\\.stages|\\.stages\\b.*kind|record\\.stages|review\\.stages|recipe_review\\.stages in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep 20261129|Amendment in /Users/manta/source/repos/manta/squadron/project-documents/user/architecture"
  - "grep Amendment|20261129|20261118 in /Users/manta/source/repos/manta/squadron/project-documents/user/architecture/420-slices.model-benchmark.md"
  - "grep \\.params ==|params\\) ==|\"review-model\": \"|haiku-solr-luna\\b.*haiku-line-pass|haiku-line-pass.*haiku-solr-luna|sorted\\(.*recipe|Known recipes in /Users/manta/source/repos/manta/squadron/tests"
  - "grep \\{review-model\\}|review-model in /Users/manta/source/repos/manta/squadron/tests"
  - "grep PIPELINES\\.md|CHANGELOG|Unreleased in /Users/manta/source/repos/manta/squadron/tests"
  - "grep haiku-xhigh|review-model in /Users/manta/source/repos/manta/squadron"
  - "grep haiku-xhigh|review-model|haiku-line-pass in /Users/manta/source/repos/manta/squadron"
  - "grep len\\(list_templates\\(\\)\\)|len\\(_BUILTIN_PIPELINES\\)|len\\(template_files\\)|== \\d+ built-in|builtin.*count|len\\(\\s*sorted\\(\\(data_dir|glob\\(\"\\*\\.yaml\"\\)\\)\\)\\s*== in /Users/manta/source/repos/manta/squadron/tests"
sectionsInDocument: 20
sectionsCovered: 20
effort: xhigh
turns: 109
promptTokens: 10284099
cachedTokens: 9970812
cacheWriteTokens: 313175
completionTokens: 158442
durationSeconds: 679.3
costUsd: 1.087698
costBasis: provider
runId: run-20261129-p5-6c01f74d
squadronVersion: 0.24.38
findings:
  - id: F001
    severity: concern
    category: existing-code
    summary: "A dedupe call on a provider that cannot read files gets its input loop and conventions appended"
    location: "src/squadron/review/review_client.py:659"
  - id: F002
    severity: concern
    category: sequencing
    summary: "Task 6 moves `_Run` out of the runner but leaves `RecipeReviewCall` behind, which makes an import cycle"
    location: "src/squadron/recipes/recipe_runner.py:59"
  - id: F003
    severity: concern
    category: proportionality
    summary: "Task 16 bundles five separate changes and two of its test items duplicate existing or reversed tests"
    location: "project-documents/user/tasks/435-tasks.repeated-reviewers-and-finding-dedupe.md:211"
  - id: F004
    severity: concern
    category: coverage
    summary: "D11's architecture amendment is not recorded, and no task records it"
    location: "project-documents/user/architecture/420-slices.model-benchmark.md:303"
  - id: F005
    severity: concern
    category: docs
    summary: "README's \"built-in P4\" example and `-p review-model` example go stale, and Task 17 does not list README"
    location: "README.md:184"
  - id: F006
    severity: note
    category: sequencing
    summary: "Task 8 records the `haiku-line-pass` pin after Tasks 2–7 have already changed the code"
    location: "tests/recipes/test_identity_pins.py:28"
  - id: F007
    severity: note
    category: error-handling
    summary: "A groups call that ends in an empty turn is sent the \"write the review\" prompt"
    location: "src/squadron/review/review_client.py:529"
  - id: F008
    severity: note
    category: existing-code
    summary: "Task 3 says the loader requires three keys; it requires five"
    location: "src/squadron/review/templates/__init__.py:196"
  - id: F009
    severity: note
    category: existing-code
    summary: "The measured INSTRUCTIONS text uses backslash line continuations"
    location: "project-documents/user/reference/review-recall-results/20261129-dedupe/dedupe_spike.py:29"
  - id: F010
    severity: note
    category: coverage
    summary: "`merge_group`'s input and output types are not stated"
    location: "src/squadron/recipes/recipe_merge.py:63"
  - id: F011
    severity: note
    category: existing-code
    summary: "`sq review --max` inherits `first-review-model` as an inert parameter"
    location: "src/squadron/pipeline/review_revise.py:52"
  - id: F012
    severity: note
    category: proportionality
    summary: "Task 9 touches five source modules and three test files"
    location: "project-documents/user/tasks/435-tasks.repeated-reviewers-and-finding-dedupe.md:136"
  - id: F013
    severity: note
    category: commit
    summary: "The commit at line 191 covers Tasks 7–13"
    location: "project-documents/user/tasks/435-tasks.repeated-reviewers-and-finding-dedupe.md:191"
  - id: F014
    severity: pass
    category: coverage
    summary: "Success criteria map to tasks, and the code references check out"
    location: "project-documents/user/tasks/435-tasks.repeated-reviewers-and-finding-dedupe.md"
  - id: F015
    severity: pass
    category: coverage
    summary: "The parity inputs in Task 5 match the stored data"
    location: "project-documents/user/reference/review-recall-results/20261129-dedupe/replies/migratory-149-slice.reply.txt:1"
---

# Review: tasks — slice 435

**Verdict:** CONCERNS
**Model:** claude-haiku-5-5

## Findings

### [CONCERN] A dedupe call on a provider that cannot read files gets its input loop and conventions appended

Task 3 (lines 72, 82) skips only the docs-root note and the conventions file for a `GROUPS` template, and its provider test uses only `can_read_files=True`. For a provider with `can_read_files=False`, `should_inject_file_bodies` returns true (`src/squadron/review/tool_support.py:42-44`), so `_inject_file_contents` runs over every input, including `findings`. Line 664 calls `Path(value).is_file()` outside any `try`, so the rendered findings are tested as a path. The conventions file from the process working directory is also appended (`review_client.py:720-743`). The isolation check refuses only when `can_read_files` is true and `honors_empty_tools` is false (`src/squadron/pipeline/actions/tool_support.py:66-67`), so `dedupe: gpt54`, `gpt54-mini` or `codex` (`src/squadron/data/models.toml:174-209`, profile `openai`) passes every check. That breaks D5's "nothing more" (design line 149) for those aliases. The default `haiku` is on `sdk` and is unaffected. Unverified: CPython's `Path.is_file()` should re-raise `ENAMETOOLONG` for long text. Fix: state that a `GROUPS` call bypasses `_inject_file_contents`, and add a `can_read_files=False` test that asserts the prompt equals `build_prompt`'s output.

### [CONCERN] Task 6 moves `_Run` out of the runner but leaves `RecipeReviewCall` behind, which makes an import cycle

`_Run` holds a `call: RecipeReviewCall` field (`recipe_runner.py:71-81`), and `RecipeReviewCall` is defined at `recipe_runner.py:59-68`. Task 6 (line 110) moves `_Run` into `recipes/stage_run.py` and has the runner import it. Each module then needs the other at import time, so a runtime import fails. Tests import `RecipeReviewCall` from `recipe_runner` (`tests/recipes/support.py:22`, `tests/recipes/test_recipe_runner.py:19`, `tests/recipes/test_recipe_review.py:36`), so it must stay importable there. Fix: keep `RecipeReviewCall` in `recipe_runner.py` and import it under `TYPE_CHECKING` in `stage_run.py`.

### [CONCERN] Task 16 bundles five separate changes and two of its test items duplicate existing or reversed tests

Task 16 ships the recipe, changes the default of five production pipelines, rewires replay, and reverses an existing pin. The production default change (lines 213–219) would sit cleanest at its own commit point. The `sq run <name> --validate --strict` item (line 221) repeats `test_builtin_pipeline_passes_strict_validation` (`tests/pipeline/test_builtin_pipelines.py:39-41`), which already covers all five. The new `test_first_review_and_loop_reviews_use_separate_params` (line 219) overlaps the reversed `test_document_and_code_reviews_use_separate_params` (`test_builtin_pipelines.py:97-105`) for P56 and P456. Fix: split Task 16 into (a) the recipe, replay and their tests, and (b) the five pipeline defaults with their tests, and merge the two split tests into one parametrized over all five.

### [CONCERN] D11's architecture amendment is not recorded, and no task records it

Design line 217 says "The architecture's Amendment (20261129) records it." The 20261129 re-plan in 420 (lines 305–311) does not mention the production default change. Line 303 still says 435's design "waits on the measured share of document findings that are real", which the revised design denies (design lines 316–317). The task file has no step that edits 420, and Task 17 (lines 226–234) names only `docs/PIPELINES.md` and `CHANGELOG.md`. Fix: add a step that amends 420 (line 303 and the 20261129 entry), or remove the claim from D11.

### [CONCERN] README's "built-in P4" example and `-p review-model` example go stale, and Task 17 does not list README

Line 184 says "Here's the built-in `P4`, lightly trimmed", and the YAML at lines 186–209 gives `review-model` as the only review model. After Task 16, P4's design step reviews with `first-review-model`, so the example no longer matches the built-in file. Line 175 (`sq run P4 152 -p review-model=…`, "override any pipeline param") no longer reaches the design review. Fix: add README.md to Task 17.

### [NOTE] Task 8 records the `haiku-line-pass` pin after Tasks 2–7 have already changed the code

Task 8 says "Before editing, record" (line 130). By then Tasks 2–7 have changed `Recipe`, `ReviewerOptions` and `required_stages`. They leave the `haiku-line-pass` hash and keys unchanged, so the risk is low. The pin is meant to come from the pre-slice tree, so record it in Task 1 before any edit.

### [NOTE] A groups call that ends in an empty turn is sent the "write the review" prompt

After an `EmptyFinalTurnError`, `_collect_review` sends `FINISH_REVIEW_PROMPT` ("This reply must end with the complete review…", `src/squadron/review/turn_capture.py:46-50`). This happens for every output kind, because the `recover` flag gates only the ended-mid-task branch (lines 494–530). Design line 149 says a `GROUPS` call "skips review recovery", which does not cover this path. The result is a second call with the wrong instruction, then a `DedupeReplyError`. D7 handles the failure, so the cost is one extra call. Decide whether to skip the retry for non-review output, and say so in Task 3.

### [NOTE] Task 3 says the loader requires three keys; it requires five

Line 74 says the loader requires `name`, `description` and `permission_mode`. `load_template` also reads `system_prompt` and `allowed_tools` with `data[...]` (lines 198–199), so the count is wrong. The other bullets list those keys, so the implementer will include them.

### [NOTE] The measured INSTRUCTIONS text uses backslash line continuations

`INSTRUCTIONS` joins physical lines with `\` (lines 29, 32, 33, 34). Copying the lines as written keeps the backslashes and newlines. Task 3 (line 76) does not say to join them. Task 5's byte-for-byte parity test (lines 102–103) would catch the error, so this is a note, not a blocker.

### [NOTE] `merge_group`'s input and output types are not stated

Task 4 (line 89) gives the merge rule but not its types. The merged finding must be a `ReviewFinding`, because `_from` (`recipe_merge.py:63-67`) reads `ReviewerOutcome.source` (`recipe_outcome.py:86-87`), which is keyed by finding id within each run. The tie-break also needs each member's run and index. Name the types: `DedupeMember`s plus each run's `source` mapping in, one `ReviewFinding` out.

### [NOTE] `sq review --max` inherits `first-review-model` as an inert parameter

`build_review_revise_definition` copies P4's or P5's full `params` (line 52). After Task 16, `--max` carries `first-review-model` but never reads it, because its review step is the loop body's `{review-model}`. That matches D11's `--max` exception, and the existing pins (`tests/pipeline/test_review_revise.py:53, 56-63`) still hold. Nothing pins that `--max` ignores the new parameter. Add that to Task 16's unchanged-behavior list, or accept it as is.

### [NOTE] Task 9 touches five source modules and three test files

Task 9 covers `stage_config`, `model_ref`, `classification`, `review_recipe`, and the pre-run check (`pipeline/classification.py:448`), with nine test bullets. The design requires all of it, and it is one concern (every place that lists member aliases). If it runs long, split the pre-run check and the isolation change into their own task.

### [NOTE] The commit at line 191 covers Tasks 7–13

The file justifies this: a recipe loads from Task 7 but runs only from Task 13. Seven tasks and about 40 test items under one marker is coarse, but I found no intermediate point that is both working and tested. No change needed.

### [PASS] Success criteria map to tasks, and the code references check out

Each functional and technical criterion in the design (lines 261–279) maps to at least one task, and the gaps above are the exceptions. Sequencing has no cycles: data types (Tasks 2, 7) come before the runner (11–12), merge (13), report (14–15), and shipped recipe and pipelines (16). The `file:line` claims I checked match the code: `recipe_runner.py` is 327 lines, `classification.py` 823, `review_client.py:380` is the recovery gate, and the call sites at `pipeline/actions/review.py:345`, `cli/commands/review.py:781` and `benchmark_recall_{run,label,report}.py:72/77/36` exist. The named tests and `test_replay/test_runner.py:194` exist.

### [PASS] The parity inputs in Task 5 match the stored data

There are 43 replies. The `grade/<case>/hits.json` files and the `map.json` keys (`case/rNN`, with `alias`, `arm` and `run`) match what the script's `main` reads. `context-forge-240-arch` has two triples (`A1,B8,B11` and `A4,B3,B4`), and `migratory-149-slice` has a group `A8,A9,B12`, as Task 5 claims.

### Run Digest

- Response length: 26153 chars
- Response is newline-free: no
- Tool calls made: 108
- Tool calls failed: 1
- Stop reason: end_turn
- Output budget: backend default
- System prompt: preset+append
- Settings sources: none
- Reasoning characters: 0
- Effort: xhigh
- Turns: 109
- Tokens — prompt / cached / cache write / completion / reasoning: 10284099 / 9970812 / 313175 / 158442 / not computed
- Duration: 679.3 s
- Cost: $1.09 (provider)
- `## Summary` located: yes
- `## Findings` located: yes
- Finding-shaped matches — whole response: 15
- Finding-shaped matches — inside fences: 0
- Finding-shaped matches — in findings section: 15
- Finding-shaped matches — surviving validation: 15

## Resolution

- [CONCERN] Input loop and conventions on a non-reading provider: changed. Task 3 says a `GROUPS` call does not call `_inject_file_contents` at all, and its provider test repeats on `can_read_files=False`.
- [CONCERN] Import cycle from moving `_Run`: changed. Task 6 keeps `RecipeReviewCall` in `recipe_runner.py`, and `stage_run.py` imports it under `TYPE_CHECKING`.
- [CONCERN] Task 16 bundles too much and duplicates tests: changed. Split into Task 16 (recipe and its tests, own commit) and Task 17 (pipeline defaults and replay). The `--validate --strict` item is dropped. The reversed test and the new test are now one test parametrized over all five pipelines. Docs and live review are renumbered 18 and 19.
- [CONCERN] D11's architecture amendment not recorded: rejected. `420-arch.model-benchmark.md:60` (Amendment 20261129, "435 widens the 20261118 limit on production reviews") records it, including the first-review default. The reviewer read `420-slices.model-benchmark.md`, where line 303 belongs to the dated 20261123 decision record.
- [CONCERN] README examples go stale: changed. Task 18 updates the README's built-in `P4` example and the `-p review-model=` line.
- [NOTE] `haiku-line-pass` pin recorded late: changed. The pin is recorded and added in Task 1, before any code edit. Task 8 only checks it is unchanged.
- [NOTE] Empty-turn retry sends the review prompt: decided, kept. Task 3 says the one empty-final-turn retry still runs for every kind, as it does for the comb, and an unparsable reply is a D7 failure.
- [NOTE] Loader requires five keys: changed. Task 3 names `system_prompt` and `allowed_tools` as required too.
- [NOTE] INSTRUCTIONS backslash continuations: changed. Task 3 says to copy `INSTRUCTIONS` as Python evaluates it, with the continued lines joined.
- [NOTE] `merge_group` types not stated: changed. Task 4 gives `merge_group(group, sources) -> ReviewFinding`, with the `DedupeMember`s and each repeat's `ReviewerOutcome.source`.
- [NOTE] `--max` inherits an inert `first-review-model`: rejected. D11 names the `--max` exception, the existing `tests/pipeline/test_review_revise.py` pins already check the model its reviews use, and an unread param changes no behavior.
- [NOTE] Task 9 size: rejected. It is one concern the design requires (every place that lists member aliases). The review offers a split only if it runs long.
- [NOTE] Commit covering Tasks 7–13: no change. The review agrees no intermediate point is both working and tested.
- [PASS] Success criteria map to tasks: no change.
- [PASS] Parity inputs match the stored data: no change.
