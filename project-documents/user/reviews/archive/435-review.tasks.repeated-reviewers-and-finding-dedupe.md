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
reviewedSha: 775c05e9dd51a602c9a10e0b8ec2a8699f59a370
reviewedBlob: 8fdcb3ce7f3ff4e78dccac839bbdfaa86f8781a8
reviewedBlobCurrent: false
revision_number: 2
toolsGiven: [read_file, list_files, grep]
toolCallsMade: 96
injected:
  - key: input
    path: "project-documents/user/tasks/435-tasks.repeated-reviewers-and-finding-dedupe.md"
    chars: 29884
    sha256: e5fdb18f353e7b6420d49ec2f5e7a69494f1277daf6f51060f59463ea74ed7f9
    whole: true
  - key: against
    path: "project-documents/user/slices/435-slice.repeated-reviewers-and-finding-dedupe.md"
    chars: 26056
    sha256: 53903d83dfd11ac21155631999d84a926c492e5d87baa3827cddbbdd5e05b3ad
    whole: true
filesRead:
  - "src/squadron/recipes/recipe.py"
  - "src/squadron/recipes/recipe_runner.py"
  - "src/squadron/metrology/recall_run_models.py"
  - "src/squadron/metrology/recipe_review_models.py"
  - "src/squadron/recipes/stage_config.py"
  - "src/squadron/recipes/reviewer_options.py"
  - "src/squadron/recipes/recipe_record.py"
  - "src/squadron/recipes/model_ref.py"
  - "src/squadron/recipes/recipe_outcome.py"
  - "src/squadron/recipes/comb_call.py"
  - "tests/pipeline/test_builtin_pipelines.py"
  - "tests/recipes/test_identity_pins.py"
  - "src/squadron/data/pipelines/P4.yaml"
  - "src/squadron/data/pipelines/P5.yaml"
  - "src/squadron/data/pipelines/P45.yaml"
  - "src/squadron/data/pipelines/P456.yaml"
  - "src/squadron/data/pipelines/P56.yaml"
  - "src/squadron/recipes/recipe_merge.py"
  - "src/squadron/benchmark/recall/real_work.py"
  - "src/squadron/data/templates/comb.yaml"
  - "tests/review/test_tool_exclusions.py"
  - "src/squadron/review/templates/__init__.py"
  - "src/squadron/review/review_client.py"
  - "tests/review/test_templates.py"
  - "tests/providers/codex/test_agent.py"
  - "project-documents/user/reference/review-recall-results/20261129-dedupe/dedupe_spike.py"
  - "project-documents/user/reference/review-recall-results/20261129-dedupe/replies/context-forge-240-arch.reply.txt"
  - "project-documents/user/reference/review-recall-results/20261129-dedupe/replies/migratory-149-slice.reply.txt"
  - "tests/recipes/test_import_boundary.py"
  - "src/squadron/data/recipes/haiku-line-pass.yaml"
  - "tests/pipeline/test_classification.py"
  - "tests/pipeline/test_review_revise_integration.py"
  - "tests/pipeline/test_review_revise.py"
  - "tests/cli/commands/test_run.py"
  - "tests/cli/test_pipelines_command.py"
  - "src/squadron/pipeline/classification.py"
  - "docs/PIPELINES.md"
  - "tests/benchmark/recall/test_real_work.py"
  - "src/squadron/cli/commands/review.py"
searches:
  - "list_files project-documents/user/reference/review-recall-results/20261129-dedupe/** in ."
  - "list_files src/squadron/recipes/*.py in ."
  - "grep build_recipe_record|StageKind in /Users/manta/source/repos/manta/squadron/tests"
  - "grep test_decisions_reply_gets_no_review_recovery|test_no_builtin_template_loads_claude_settings|test_every_shipped_review_template_accepted|NON_EXCLUDING_TEMPLATES|test_every_builtin_template_is_classified|test_each_omission_carries_its_reason_in_the_yaml in /Users/manta/source/repos/manta/squadron/tests"
  - "grep test_document_and_code_reviews_use_separate_params|test_builtin_pipeline_validates_and_classifies|test_builtin_pipeline_passes_strict_validation|test_recipe_no_longer_shipped_is_refused_at_the_pre_run_check|Known recipes in /Users/manta/source/repos/manta/squadron/tests"
  - "grep test_tools_false_reviewer_on_a_provider_that_keeps_its_tools|test_single_reviewer_defaults|test_fan_out_with_two_stage_comb_expands_per_reviewer|SHIPPED\\b|haiku-line-pass in /Users/manta/source/repos/manta/squadron/tests"
  - "grep PINS|SHIPPED_NAMES|REFERENCE_DIR|def test_ in /Users/manta/source/repos/manta/squadron/tests/recipes/test_identity_pins.py"
  - "list_files data/**/*.{yaml,yml} in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep review-model|_replay_config|-p in /Users/manta/source/repos/manta/squadron/src/squadron/replay"
  - "grep review-model|_replay_config|haiku-xhigh in /Users/manta/source/repos/manta/squadron/tests/replay"
  - "grep def load_recipes|def run_real_work_report|def benchmark_recipe_dirs|class RecallRefusal|load_recipes\\( in /Users/manta/source/repos/manta/squadron/src"
  - "grep load_recipes|RecallRefusal|run_real_work_report|real_work in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands"
  - "grep recipe_isolation_failure|_review_recipe_row|alias_errors|ReviewModelError\\(|member|480 in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline"
  - "grep recipe_isolation_failure in /Users/manta/source/repos/manta/squadron/src"
  - "grep StageKind\\.|\\.reviewers\\b|\\.complete\\b|RecipeStageResult\\(|ReviewerOutcome\\( in /Users/manta/source/repos/manta/squadron/src"
  - "grep Cost/review|Undecided/review|COLUMNS|row\\[\\d|\\.cells|Verdicts in /Users/manta/source/repos/manta/squadron/tests"
  - "grep class ActionResult|error: |def failed|\\.error\\b in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/actions/base.py"
  - "grep RecipeReviewCall\\(|comb_call=|recipe_review_request|run_recipe\\( in /Users/manta/source/repos/manta/squadron"
  - "grep class ActionResult in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline"
  - "grep RecipeReviewCall\\(|comb_call=|recipe_review_request\\(|run_recipe\\( in /Users/manta/source/repos/manta/squadron/src"
  - "grep RecipeReviewCall\\(|comb_call=|recipe_review_request\\(|run_recipe\\( in /Users/manta/source/repos/manta/squadron/tests"
  - "grep class TemplateOutput|GROUPS|DECISIONS|_resolve_output|def assemble_system_prompt|no_tools|TemplateOutput\\.REVIEW|def _review_recovery|recovery in /Users/manta/source/repos/manta/squadron/src/squadron/review"
  - "grep TemplateOutput|DECISIONS|parse_review_output|parse=|def _parse|ReviewParseError|raise ProviderError|raise .*Error\\( in /Users/manta/source/repos/manta/squadron/src/squadron/review/review_client.py"
  - "grep TemplateOutput\\.|\\.output is|\\.output == in /Users/manta/source/repos/manta/squadron/src"
  - "grep judge-findings-addressed|list_templates\\(\\)|Known templates|\"comb\"|'comb'|\\bcomb\\.yaml\\b in /Users/manta/source/repos/manta/squadron/tests"
  - "list_files project-documents/user/reference/review-recall-results/20261122-reading/grade/{context-forge-210-slice,context-forge-240-arch,migratory-149-slice,squadron-362-design}/* in ."
  - "list_files project-documents/user/reference/review-recall-results/20261122-reading/map.json in ."
  - "list_files project-documents/user/slices/*438* in ."
  - "grep def tool_isolation_failure|def model_allows_tools|def resolve_model_alias|\"haiku\"|^haiku|haiku-xhigh:|haiku: in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep shipped_recipes_dir\\(\\)|data_dir\\(\\) / \"recipes\"|glob\\(\"\\*\\.yaml\"\\).*recipe|\"P4\"|\"P5\"|\\\"P45\\\"|\\\"P456\\\" in /Users/manta/source/repos/manta/squadron/tests"
  - "grep haiku-solr-luna|haiku-sol-luna\\b in /Users/manta/source/repos/manta/squadron/tests"
  - "grep review-model|first-review in /Users/manta/source/repos/manta/squadron/tests"
  - "grep resolved_alias in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/classification.py"
  - "list_files tests/{recipes/test_recipe_options.py,recipes/test_recipe_merge.py,recipes/test_recipe_record.py,recipes/test_dedupe.py,recipes/test_dedupe_parity.py,recipes/test_recipe_review.py,recipes/test_stage_config.py,recipes/test_model_ref.py,benchmark/recall/test_real_work.py,benchmark/recall/test_recipe.p\u2026 in /Users/manta/source/repos/manta/squadron"
  - "grep class ScriptedReviewCall|inspect|signature|bind\\( in /Users/manta/source/repos/manta/squadron/tests/recipes/support.py"
  - "grep repeat|dedupe|first-review|haiku-xhigh-x2|Unreleased|integration_branch in /Users/manta/source/repos/manta/squadron"
  - "grep Recipe reviews|haiku-line-pass|^\\| P4|^\\| P5|^\\| P45|^\\| P456|^\\| P56|^## \\[Unreleased\\]|^### (Added|Changed) in /Users/manta/source/repos/manta/squadron"
  - "grep def run_review_with_profile|^    (no_tools|allowed_tools|max_output_tokens|model_allows_tools|alias|effort|profile|model)\\b in /Users/manta/source/repos/manta/squadron/src/squadron/review/review_client.py"
  - "grep Recipe reviews|haiku-line-pass|^\\| P4|^\\| P5|^\\| P45|^\\| P456|^\\| P56|^\\| P6|built-in|Built-in pipelines in /Users/manta/source/repos/manta/squadron/docs/PIPELINES.md"
  - "grep _SKIP_KEYS|FILE_INPUT_KEYS|def _inject|is_file\\(\\)|isfile\\( in /Users/manta/source/repos/manta/squadron/src/squadron/review"
  - "grep convention_root|INJECT_CONVENTIONS_KEY|CONVENTIONS_KEY|inject_conventions|def _inject_conventions|def _conventions in /Users/manta/source/repos/manta/squadron/src/squadron/review/review_client.py"
  - "grep review\\.inject_conventions in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep \\.call_options\\(|list\\(StageKind\\)|in StageKind\\b|len\\(StageKind\\)|\\\"--validate\\\"|\\\"--strict\\\"|\\\"--real-work\\\"|\\\"--recipe\\\"|\\\"-v\\\"|\\\"--verbose\\\" in /Users/manta/source/repos/manta/squadron"
  - "grep StageKind\\)|in StageKind\\b|StageKind\\]|Undecided|Verdicts|Cost/review|\\bCOLUMNS\\b in /Users/manta/source/repos/manta/squadron/tests"
  - "grep \\\"review\\\"|review\\b.*model|review-model|{review in /Users/manta/source/repos/manta/squadron/tests/pipeline/test_producer_only_definition.py"
  - "grep review|P4|design in /Users/manta/source/repos/manta/squadron/tests/pipeline/steps/test_phase_producer_only.py"
  - "grep TemplateOutput\\b.*\\(|list\\(TemplateOutput|\\[t\\.name for|names == |len\\(templates\\)|len\\(list_templates|== \\{\"arch\"|\\\"judge-tasks-vs-slice\\\" in /Users/manta/source/repos/manta/squadron/tests"
  - "grep integration_branch in /Users/manta/source/repos/manta/squadron/src"
  - "grep def should_inject_file_bodies|def resolve_effective_tools|def _docs_root_note in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep can_read_files\\s*=\\s*(True|False)|can_read_files=(True|False)|DOCS_ROOT\\s*=|_DOCS_ROOT_NOTE\\s*= in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep ^\\[haiku\\]|^\\[\\\"?haiku-xhigh\\\"?\\]|^\\[\\\"?haiku\\\"?\\]|^\\[[^]]*\\]\\s*$ in /Users/manta/source/repos/manta/squadron/src/squadron/data/models.toml"
  - "grep system_prompt=system_prompt|system_prompt= in /Users/manta/source/repos/manta/squadron/src/squadron/review/review_client.py"
sectionsInDocument: 17
sectionsCovered: 17
effort: xhigh
turns: 97
promptTokens: 7232219
cachedTokens: 6908647
cacheWriteTokens: 323502
completionTokens: 171933
durationSeconds: 718.7
costUsd: 0.968933
costBasis: provider
runId: run-20261129-p5-6c01f74d
squadronVersion: 0.24.38
findings:
  - id: F001
    severity: fail
    category: design-conformance
    summary: "The dedupe call's sent system prompt gets the docs-root note, and no planned test catches it"
    location: "src/squadron/review/review_client.py:268-271"
  - id: F002
    severity: concern
    category: sequencing
    summary: "The commit at Task 4 ships `repeat` and `dedupe` as accepted keys that the runner ignores"
    location: "project-documents/user/tasks/435-tasks.repeated-reviewers-and-finding-dedupe.md:91"
  - id: F003
    severity: concern
    category: spec-accuracy
    summary: "The new loop-review test as written fails for P456 and P56"
    location: "project-documents/user/tasks/435-tasks.repeated-reviewers-and-finding-dedupe.md:207"
  - id: F004
    severity: concern
    category: spec-accuracy
    summary: "`member_aliases` is a flat list, so the refusal cannot name the role"
    location: "src/squadron/recipes/model_ref.py:104-111"
  - id: F005
    severity: concern
    category: spec-accuracy
    summary: "The parity test's input is misdescribed"
    location: "project-documents/user/tasks/435-tasks.repeated-reviewers-and-finding-dedupe.md:118"
  - id: F006
    severity: concern
    category: design-conformance
    summary: "Turning on `review.inject_conventions` adds text to the dedupe prompt"
    location: "src/squadron/review/review_client.py:720-744"
  - id: F007
    severity: concern
    category: proportionality
    summary: "Task 6 bundles too much for one commit"
    location: "project-documents/user/tasks/435-tasks.repeated-reviewers-and-finding-dedupe.md:106-123"
  - id: F008
    severity: concern
    category: proportionality
    summary: "Task 9 is large, and Tasks 8, 9 and 10 share one commit"
    location: "project-documents/user/tasks/435-tasks.repeated-reviewers-and-finding-dedupe.md:150-164"
  - id: F009
    severity: note
    category: scope
    summary: "The pre-run check covers every `tools: false` reviewer, not just the dedupe alias"
    location: "src/squadron/pipeline/actions/review_recipe.py:45-62"
  - id: F010
    severity: note
    category: clarity
    summary: "`render_findings` already exists with a different format"
    location: "src/squadron/recipes/comb_call.py:47"
  - id: F011
    severity: note
    category: proportionality
    summary: "The test-helper `dedupe_call` edits are not needed"
    location: "project-documents/user/tasks/435-tasks.repeated-reviewers-and-finding-dedupe.md:152"
  - id: F012
    severity: pass
    category: coverage
    summary: "Every design success criterion maps to a task"
    location: "project-documents/user/slices/435-slice.repeated-reviewers-and-finding-dedupe.md:257-283"
---

# Review: tasks — slice 435

**Verdict:** FAIL
**Model:** claude-haiku-5-5

## Findings

### [FAIL] The dedupe call's sent system prompt gets the docs-root note, and no planned test catches it

Task 5 makes `assemble_system_prompt` return the dedupe template's text alone for a GROUPS template (task line 95). But `run_review_with_profile` adds text after that call. `reads_files` is `not include_bodies` (lines 253-258), and `should_inject_file_bodies` returns `False` whenever `can_read_files` is true (`src/squadron/review/tool_support.py:42-43`), regardless of `no_tools`. When `reads_files` is set, the call appends `_docs_root_note(inputs.get("cwd", "."))` (lines 270-271). The shipped `haiku` alias uses profile `sdk` (`src/squadron/data/models.toml:78-80`), and the SDK provider reports `can_read_files=True` (`src/squadron/providers/sdk/provider.py:63-65`). The dedupe call has no `cwd` input, so the note is added whenever the process directory contains `project-documents/` (`review_client.py:81-83`). That is true in this repository. The result goes to the model as `instructions=system_prompt` (line 304).

So the call sends SYSTEM plus the note. That breaks D5, "the model must get the measured system text and nothing more" (design line 149), and TR2, "the system prompt sent for the dedupe call equals the script's system text, with nothing added" (design line 277). The planned checks miss it. Task 5's test (task line 104) and Task 6's system-prompt check (task line 120) both call `assemble_system_prompt` and never inspect what reaches the provider. The fix is to skip the docs note on the GROUPS path inside `run_review_with_profile`, and to add a test that drives that function for a GROUPS template on an SDK-profile provider and asserts the `instructions` it receives equal SYSTEM exactly.

### [CONCERN] The commit at Task 4 ships `repeat` and `dedupe` as accepted keys that the runner ignores

After Task 3, `load_recipe` accepts `repeat: 2` and `dedupe`, and `required_stages` yields the extra stages. Until Task 7, `planned_stages` (`src/squadron/recipes/stage_config.py:108-118`) iterates `required_stages` and sends the DEDUPE stage through the review branch. Until Task 9, `run_recipe` calls `_run_reviewer` once per reviewer (`src/squadron/recipes/recipe_runner.py:139`). The strict zip at `recipe_runner.py:133` still passes because the lengths match, so nothing fails. A `repeat: 2` recipe runs one review, and a `dedupe` recipe runs no dedupe. The markers at lines 91, 123 and 136 each commit one of these states. Move them to after Task 10 (line 179), or keep the new keys refused by the loader until Task 9 lands.

### [CONCERN] The new loop-review test as written fails for P456 and P56

Task 13 says every review inside a loop uses `{review-model}`, across all five pipelines. `src/squadron/data/pipelines/P456.yaml:78-88` and `P56.yaml:59-69` each have a `revise-code` loop whose review uses `{code-review-model}`, so the assertion fails for those two as written. Restrict the check to design and tasks loops, as `test_document_and_code_reviews_use_separate_params` already does with `template != "code"` (`tests/pipeline/test_builtin_pipelines.py:103`).

### [CONCERN] `member_aliases` is a flat list, so the refusal cannot name the role

Task 3 (line 72) defines `member_aliases` as aliases only. Task 7 (line 127) asks `check_recipe_members` to iterate the roles reviewer, comb and dedupe "over member_aliases", so the refusal names `dedupe '<alias>'`. The current check gets its role labels from paired tuples (`model_ref.py:106`). A flat tuple drops them, so a bad dedupe alias would be reported as `reviewer 'x'`. Either have `member_aliases` yield `(role, alias)` pairs, or keep the role-labelled tuples in `check_recipe_members` and use the flat list only in `plan_recipe` and classification.

### [CONCERN] The parity test's input is misdescribed

Task 6 says "the production input is `case["findings"]` as `RecallFinding`s." In the script, `load_case` stores `labelled[label] = finding`, where `finding` is the raw dict from the reading-set JSON (`project-documents/user/reference/review-recall-results/20261129-dedupe/dedupe_spike.py:50-62`). The flaw ids sit in a separate `flaws_of` map. Those dicts are not `RecallFinding`s. The test must convert them (label as `finding_id`, severity, title, location, description, and `content_key` and `category` if `RecallFinding` is required) before calling `render_findings`. The task should say which fields to carry. It should also say that `load_case` returns `None` for a case with no gating findings, so the 43-reply D8 check must skip those.

### [CONCERN] Turning on `review.inject_conventions` adds text to the dedupe prompt

When `review.inject_conventions` is on, `_inject_file_contents` appends the project's conventions file under "## File Contents" to the prompt. That step is gated only on the setting, not on `include_bodies`. For the dedupe call it reads from the process directory, because no `cwd` is given. The default is `False` (`src/squadron/config/keys.py:278-281`), so the measured prompt holds by default. Task 6's byte-for-byte parity (line 119) and D5's "nothing more" hold only with the default. Either have the GROUPS path skip conventions too, or name this setting as a known exception in the task and the design.

### [CONCERN] Task 6 bundles too much for one commit

One task covers a new module with five functions and a typed error, a sample-case parity test with a subprocess guard, a 43-reply D8 test, and a system-prompt test, all under the single marker at line 123. Split it into 6a (label, render, parse and merge with their unit tests) and 6b (`call_dedupe`, parity, D8 and the system-prompt check), each with its own gate.

### [CONCERN] Task 9 is large, and Tasks 8, 9 and 10 share one commit

Task 9 carries the refactor, the `RecipeReviewCall` field, per-repeat runs, a new dedupe-stage module with four failure paths, and about six test groups. The commit at line 179 then covers Tasks 8, 9 and 10 together. Split Task 9 into 9a (the behavior-preserving refactor the task already says to do first), 9b (repeats) and 9c (the dedupe stage), and give 9a its own commit.

### [NOTE] The pre-run check covers every `tools: false` reviewer, not just the dedupe alias

Task 7 (line 130) calls `recipe_isolation_failure` on the whole recipe, and that function checks each `tools: false` reviewer before the dedupe alias. The shipped `haiku-line-pass` has `haiku` with `tools: false` (`src/squadron/data/recipes/haiku-line-pass.yaml:4-6`), so every pre-run classification of P6, `implement` and the code-review steps now runs that check. The review action already runs it and it passes, so nothing should break. The task should still say so, and name a test that keeps `haiku-line-pass` classifying.

### [NOTE] `render_findings` already exists with a different format

Task 6 (line 109) adds `render_findings` to `recipes/dedupe.py`. `comb_call.py:47` already defines one in the same package with the comb's format. Name the new function distinctly, for example `render_labeled_findings`, so an import cannot pick up the wrong one.

### [NOTE] The test-helper `dedupe_call` edits are not needed

`dedupe_call` defaults to `None` (Task 9), and only a recipe with `dedupe` needs it, so the three existing test constructions need no change. Drop the mechanical edit, or keep it only where a dedupe recipe is run.

### [PASS] Every design success criterion maps to a task

Functional criteria 1 to 12 trace to Tasks 2 to 12. Technical criteria trace to Tasks 6, 13 and 14. Integration criteria trace to Tasks 13 and 15. The design restates no NFR, so no load-test task is required. I found no scope creep, apart from the file-size refactor in Task 9, which the project guideline justifies.

### Run Digest

- Response length: 22424 chars
- Response is newline-free: no
- Tool calls made: 96
- Tool calls failed: 2
- Stop reason: end_turn
- Output budget: backend default
- System prompt: preset+append
- Settings sources: none
- Reasoning characters: 0
- Effort: xhigh
- Turns: 97
- Tokens — prompt / cached / cache write / completion / reasoning: 7232219 / 6908647 / 323502 / 171933 / not computed
- Duration: 718.7 s
- Cost: $0.97 (provider)
- `## Summary` located: yes
- `## Findings` located: yes
- Finding-shaped matches — whole response: 12
- Finding-shaped matches — inside fences: 0
- Finding-shaped matches — in findings section: 12
- Finding-shaped matches — surviving validation: 12
