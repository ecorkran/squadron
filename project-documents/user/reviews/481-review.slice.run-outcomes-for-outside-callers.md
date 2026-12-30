---
docType: review
layer: project
reviewType: slice
slice: run-outcomes-for-outside-callers
targetKind: slice
rulesSource: project
conventionsSource: none
projectRules: []
project: squadron
verdict: CONCERNS
verdictSource: stated
sourceDocument: project-documents/user/slices/481-slice.run-outcomes-for-outside-callers.md
aiModel: claude-haiku-5-5
aiProfile: sdk
status: complete
dateCreated: 20261225
dateUpdated: 20261225
reviewedSha: 3d8a171d05b112336ad546365fe9c93d46f67240
reviewedBlob: ec0519e883291d2e5494c9e2dedd5781b719a941
reviewedBlobCurrent: true
toolsGiven: [read_file, list_files, grep]
toolCallsMade: 66
injected:
  - key: input
    path: "project-documents/user/slices/481-slice.run-outcomes-for-outside-callers.md"
    chars: 32135
    sha256: dca9e4ebe4797693a6356104d616cf9ea22efec74119611326ca81f54dd26aa7
    whole: true
  - key: against
    path: "project-documents/user/architecture/480-arch.agent-facing-interface.md"
    chars: 20304
    sha256: 6523b54e8f662f76778cf4fc9fe15dbac79b6888e272cf2265584e0d6f216afc
    whole: true
filesRead:
  - "src/squadron/pipeline/run_outcome.py"
  - "src/squadron/pipeline/run_listing.py"
  - "src/squadron/pipeline/state.py"
  - "src/squadron/pipeline/pause_hook.py"
  - "src/squadron/pipeline/run_prune.py"
  - "src/squadron/pipeline/run_observer.py"
  - "src/squadron/pipeline/loader.py"
  - "src/squadron/review/git_utils.py"
  - "src/squadron/cli/commands/run.py"
  - "src/squadron/cli/commands/run_directory.py"
  - "src/squadron/pipeline/executor.py"
  - "src/squadron/pipeline/actions/cf_op.py"
  - "src/squadron/cli/commands/review_revise.py"
  - "src/squadron/cli/commands/pipelines.py"
  - "src/squadron/pipeline/steps/loop.py"
  - "tests/pipeline/test_pause_hook.py"
  - "project-documents/user/architecture/480-slices.agent-facing-interface.md"
  - "src/squadron/cli/commands/run_producer_only.py"
  - "tests/cli/test_runs_command.py"
  - "tests/cli/commands/test_run.py"
searches:
  - "list_files project-documents/user/**/*480* in ."
  - "list_files **/pipeline/{state,run_outcome,run_listing,run_prune,pause_hook,loader,run_observer,executor}.py in ."
  - "list_files **/{review/git_utils,cli/commands/run,cli/commands/runs,cli/commands/pipelines,cli/commands/run_directory,cli/run_views,cli/run_recovery,prompt_renderer,actions/cf_op,events/builtin/blocked_tasks}.py in ."
  - "grep 481|run-outcomes|outcome in project-documents/user/architecture/480-slices.agent-facing-interface.md"
  - "grep def |project_dir|DefinitionLoader|cwd\\(\\)|Path\\.cwd|DEFAULT|pipelines\" in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/loader.py"
  - "grep def |git_root|rev-parse|subprocess|return None in /Users/manta/source/repos/manta/squadron/src/squadron/review/git_utils.py"
  - "grep validate_pipeline\\(|cwd=|cwd:|Path\\.cwd|getcwd|os\\.getcwd in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/loader.py"
  - "grep def |start_pause_command|working_directory|find_matching_run|pause_hook|no.pause.hook|observer\\(|_finish_run|find_git_root|load_pipeline|discover_pipelines|resolve_pipeline|checkpoint\\.reason|\\.reason\\b in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/run.py"
  - "grep def handle_flagged_resume|def handle_item_resume|_finish_run|observer=|_run_pipeline\\(|def chdir|os\\.chdir|recorded|working_directory|def _run_recorded|def move in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep enter_run_directory|def handle_flagged_resume|def handle_item_resume|def narrow_for_params|def narrow_until_for_params in /Users/manta/source/repos/manta/squadron/src"
  - "grep BLOCKED|awaits_human|pending design decision|design decision in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep def pauses_run|AWAITS_ANSWER_KINDS|class FailureKind|COST_CAP|USAGE_LIMIT =|AGENT_QUESTION|GIT_ENVIRONMENT|= \\\" in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/failure_kind.py"
  - "grep checkpoint\\s*=\\s*None|\\.checkpoint = |init_run\\( in /Users/manta/source/repos/manta/squadron"
  - "grep run_outcome import|run_listing import|checkpoint_kind|CheckpointKind|DefinitionCache|ResumeProblem|ResumePoint|ResumeKind|DefinitionLoader|checkpoint_document|list_run_summaries|plan_prune\\(|run_outcome\\( in /Users/manta/source/repos/manta/squadron"
  - "grep _parent_conflict|_not_converging|_agent_question|_display_recovery|_finish_run|_held_pause_text|_run_pipeline_sdk|_display_result|_command_line in /Users/manta/source/repos/manta/squadron/tests"
  - "grep from squadron\\.pipeline\\.(run_outcome|run_listing) import|checkpoint\\s*=\\s*None|init_run\\( in /Users/manta/source/repos/manta/squadron/src"
  - "grep plan_prune\\(|list_run_summaries\\(|run_outcome\\(|DefinitionCache\\(|checkpoint_document\\(|listing_document\\(|checkpoint_kind\\( in /Users/manta/source/repos/manta/squadron/src"
  - "grep def item_decisions|def single_each_step|class ItemDecision|ACCEPT|RETRY|class ItemResumeUnsupportedError|def check_decision|decision.*accept|accept.*loop in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep typer\\.Option\\(|\"--[a-z-]+\"|\"required\"|\\\"required\\\"|'required'|REQUIRED in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep == ?\"required\"|\"required\"\\)|REQUIRED in /Users/manta/source/repos/manta/squadron/src"
  - "list_files {docs/COMMANDS.md,CHANGELOG.md,DEVLOG*,project-documents/user/DEVLOG*,project-documents/user/**/DEVLOG*} in /Users/manta/source/repos/manta/squadron"
  - "grep \"required\" in /Users/manta/source/repos/manta/squadron/src"
  - "grep review\\.pass|on_exhaust|def _validate_gate_references|until in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/loader.py"
  - "grep Removed \\{|Removed .*run|def config_set|\"set\"|--project in /Users/manta/source/repos/manta/squadron/src/squadron/cli"
  - "grep ^params:|^  slice|^  [a-z_]+: required|^  \\w+: \\w+ in /Users/manta/source/repos/manta/squadron/src/squadron/data/pipelines/p4.yaml"
  - "grep review\\.pass|ON_EXHAUST|on_exhaust|UNTIL_KEY|def _validate_until|no review|without a review in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/steps/loop.py"
  - "grep _display_result|_display_recovery|print_stop_line|_run_pipeline\\(|_finish_run|start_pause_command|pause_hook in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep --resume in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep start_pause_command|record_step_completed|observer\\(|assert_called_once_with\\(.*_run_pipeline|assert_called_with\\(.*init_run|init_run.*assert_called|model_dump\\(\\) ==|CheckpointState\\(|COMMANDS\\.md|\"working_directory\"|ResumeProblem\\) in /Users/manta/source/repos/manta/squadron/tests"
  - "grep def get_config|TOMLDecodeError|UnicodeDecodeError|OSError|tomllib|def _load|except in /Users/manta/source/repos/manta/squadron/src/squadron/config/manager.py"
  - "grep from squadron\\.cli\\.commands\\.run import|import squadron\\.cli\\.commands\\.run|_parent_conflict\\(|_not_converging\\(|_agent_question\\(|_display_recovery|_finish_run in /Users/manta/source/repos/manta/squadron/tests"
  - "grep pipeline unavailable|RESUME_PROBLEM_MARKERS|PIPELINE_UNAVAILABLE|max_rounds in /Users/manta/source/repos/manta/squadron/src/squadron/cli/run_views.py"
  - "grep narrow_for_params|def apply_producer_only|keep|skipped in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/run_producer_only.py"
  - "grep from squadron\\.cli|import squadron\\.cli in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline"
  - "grep ^from |^import |def narrow_for_params|def producer_only_record|ProducerOnlyError in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/run_producer_only.py"
  - "grep set\\(ResumeProblem\\)|ResumeProblem\\.|== \\{\\s*$|CheckpointState\\(|checkpoint ==|assert .*checkpoint.* ==  in /Users/manta/source/repos/manta/squadron/tests"
  - "grep patch\\(\\s*[\"']squadron\\.(pipeline\\.(run_listing|run_outcome|run_prune|state|loader|pause_hook)|cli\\.(commands\\.run|run_views|commands\\.runs))\\.[a-zA-Z_]+|from squadron\\.review\\.git_utils|from squadron\\.review import in /Users/manta/source/repos/manta/squadron"
  - "grep params:\\s*dict|params:\\s*Dict|class PipelineSchema|description:\\s*str in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline"
  - "grep ON_PAUSE_COMMAND_KEY|on_pause_command|def set_config|_TRUE_SPELLINGS|def _coerce|isinstance\\(value, str\\)|tomllib\\.loads|CONFIG_KEYS\\s*[:=] in /Users/manta/source/repos/manta/squadron/src/squadron/config"
sectionsInDocument: 34
sectionsCovered: 32
sectionsNotCovered:
  - "D6 \u2014 `checkpoint.has_pause_command`"
  - "D7 \u2014 `project_root` and `sq runs list --project DIR`"
effort: xhigh
turns: 67
promptTokens: 5740304
cachedTokens: 5437205
cacheWriteTokens: 303029
completionTokens: 187574
durationSeconds: 765.1
costUsd: 0.906338
costBasis: provider
squadronVersion: 0.26.2
findings:
  - id: F001
    severity: concern
    category: state-sequence
    summary: "A run that dies in a later step can inherit another step's pause kind"
    location: "project-documents/user/slices/481-slice.run-outcomes-for-outside-callers.md:196-197"
  - id: F002
    severity: concern
    category: outcome-contract
    summary: "A dead resume offers `answer` but the outcome carries no question"
    location: "project-documents/user/slices/481-slice.run-outcomes-for-outside-callers.md:193-195"
  - id: F003
    severity: concern
    category: architecture
    summary: "The listing's loader does not apply producer-only or `--until` narrowing"
    location: "project-documents/user/slices/481-slice.run-outcomes-for-outside-callers.md:305-309"
  - id: F004
    severity: concern
    category: error-handling
    summary: "`_finish_run()` failure paths are unspecified, and mock-based `run()` tests reach them"
    location: "project-documents/user/slices/481-slice.run-outcomes-for-outside-callers.md:216-218"
  - id: F005
    severity: concern
    category: proportionality
    summary: "The design carries work this slice does not need"
    location: "project-documents/user/slices/481-slice.run-outcomes-for-outside-callers.md:221-224"
  - id: F006
    severity: note
    category: design-accuracy
    summary: "D4's `reason` already reads `checkpoint` for BLOCKED and pending-decision pauses"
    location: "src/squadron/pipeline/executor.py:1358"
  - id: F007
    severity: note
    category: completeness
    summary: "The component table omits the benchmark importers of moved names"
    location: "project-documents/user/slices/481-slice.run-outcomes-for-outside-callers.md:113-115"
  - id: F008
    severity: note
    category: naming
    summary: "Top-level `kind` collides with `checkpoint.kind` and `failure.kind`"
    location: "project-documents/user/slices/481-slice.run-outcomes-for-outside-callers.md:240-245"
  - id: F009
    severity: note
    category: unverified
    summary: "Amoeba's tolerance of unknown keys is asserted, not checked"
    location: "project-documents/user/slices/481-slice.run-outcomes-for-outside-callers.md:372-373"
  - id: F010
    severity: note
    category: nfr
    summary: "The NFR does not cover `--project` on older records"
    location: "project-documents/user/slices/481-slice.run-outcomes-for-outside-callers.md:409-411"
  - id: F011
    severity: note
    category: contract
    summary: "`show --json` does not define how non-string defaults serialize"
    location: "project-documents/user/slices/481-slice.run-outcomes-for-outside-callers.md:344-347"
  - id: F012
    severity: note
    category: test-coverage
    summary: "Test Cases omit states the design decides in prose"
    location: "project-documents/user/slices/481-slice.run-outcomes-for-outside-callers.md:539-548"
  - id: F013
    severity: note
    category: verification
    summary: "The verification walkthrough is a draft with unverified expected output"
    location: "project-documents/user/slices/481-slice.run-outcomes-for-outside-callers.md:424-425"
  - id: F014
    severity: pass
    category: verified-claim
    summary: "The loader's `project_dir` contract matches the design"
    location: "project-documents/user/slices/481-slice.run-outcomes-for-outside-callers.md:305-308"
  - id: F015
    severity: pass
    category: verified-claim
    summary: "The git contract for `checkout_root` is implementable as written"
    location: "project-documents/user/slices/481-slice.run-outcomes-for-outside-callers.md:279-283"
  - id: F016
    severity: pass
    category: verified-claim
    summary: "The broken-config handling in D6 is a real change"
    location: "project-documents/user/slices/481-slice.run-outcomes-for-outside-callers.md:268-269"
---

# Review: slice — slice 481

**Verdict:** CONCERNS
**Model:** claude-haiku-5-5

## Findings

### [CONCERN] A run that dies in a later step can inherit another step's pause kind

Description: D2 says `unfinished_pause_kind(state, step)` "gives the kind from that step record whatever the status." The existing helper `_checkpoint_kind(step, recorded)` (`src/squadron/pipeline/run_outcome.py:223-241`) reads `parent_conflict` and `not_converging` from `state.checkpoint`, not from the step's own record. `state.checkpoint` is set only by a new pause (`src/squadron/pipeline/state.py:704`). `claim()` (`state.py:541-561`) and `finalize()` never clear it, and nothing in `src/` sets it to `None`. So if step A paused as a parent conflict, was resumed and completed, and a later step B is then killed or fails, `state.checkpoint.step == "A"` with `parent_conflict` true. A direct call `_checkpoint_kind(B_record, state.checkpoint)` returns `PARENT_CONFLICT` for B, and the test case at line 532 ("the same run dying in a later step: a plain `resume`") fails. The design also does not say what B's kind is when B has no record at all, which is the usual case when a process dies mid-step. Fix: use the checkpoint only when `checkpoint.step == step`, return the plain-resume kind when the step has no record, and say so in D2.

### [CONCERN] A dead resume offers `answer` but the outcome carries no question

Description: For an orphaned or failed run whose paused step was resumed and then killed, D2 offers `answer` (`--instructions`). `run_outcome()` fills `checkpoint` only when the status is `paused` (`src/squadron/pipeline/run_outcome.py:84-85`), so such a run has `checkpoint: null`. The caller is told which argument answers the pause but not what the agent asked, and `checkpoint.kind`, `question` and `reply` are all absent. The architecture says a paused run's outcome "says why and which argument resumes it" (`480-arch.agent-facing-interface.md` line 78), and the plan's 481 entry says a pause also says what it is waiting for (`480-slices.agent-facing-interface.md` line 40). The design should state whether `checkpoint` (or at least `question`, `reply` and `kind`) is filled from the unfinished pause record, and add a Test Cases line for it.

### [CONCERN] The listing's loader does not apply producer-only or `--until` narrowing

Description: `load_run_definition()` loads by recorded path or name and says nothing about narrowing. Every reload path must narrow. `narrow_for_params` (`src/squadron/cli/commands/run_producer_only.py:84-94`) says so itself: "Every path that reloads a pipeline for a run ... calls this." `run.py::_load_run_definition` (`src/squadron/cli/commands/run.py:253-280`) applies it with `narrow_until_for_params`. The new loader would not, which causes three problems:
1. `first_unfinished_step_of(state, full_definition)` can return a skipped step that comes before the producer. For a failed or orphaned producer-only run, `resume_options` then differs from `sq run --resume` and from `_finish_run()`, which both use the narrowed definition. That breaks the functional criterion at lines 383-384.
2. `UntilError` and `ProducerOnlyError` raised by narrowing are not in `DefinitionCache`'s error set (`src/squadron/pipeline/run_listing.py:61`), so `sq runs list` can crash on a pipeline that changed shape.
3. Layering: `narrow_for_params` lives in the CLI layer, and no module under `src/squadron/pipeline/` imports from `squadron.cli` today. The loader cannot call it without an inversion. `narrow_for_params` only calls pipeline functions (`producer_only_definition`), so it can move to `pipeline/`.
The design also has two loaders with near-identical names (`load_run_definition` here, `_load_run_definition` in `run.py`) and should say which survives. Fix: move `narrow_for_params` to the pipeline layer, have `load_run_definition` apply both narrowings, add the two errors to the cache's set, and add a Test Cases line for a producer-only run that failed in a later step.

### [CONCERN] `_finish_run()` failure paths are unspecified, and mock-based `run()` tests reach them

Description: D3 says an unreadable saved state or a null option "says so" with "an error," but gives no exit code and does not say what happens when `result.run_id` is `None`. Today `_finish_run` uses the run id only for the pause hook (`run.py:792-793`), and `_display_recovery` returns early when it is `None` (`run.py:799-800`). Existing `run()` tests reach `_finish_run` with a mocked `StateManager` and a MagicMock result whose `run_id` is `None`: `tests/cli/commands/test_run.py:637-664` (`test_resume_calls_first_unfinished_step`, which asserts exit 0) and the implicit-resume tests from line 681. Under D3 those paths read state through the mock. The design's mechanical list (lines 402-404) names only the end-of-run command tests, so these tests may fail without anyone having planned for it. Fix: state that `run_id is None` prints nothing and exits as today; state the exit code for an unreadable saved state (a change for a paused run, so it must be explicit); and add these tests to the mechanical list.

### [CONCERN] The design carries work this slice does not need

Description: The slice's requirement is that resume options and the end-of-run text agree. Four parts go beyond it:
1. D3 (lines 221-224) routes the resume command through `resume_command.py` in five more places (`executor.py`, `prompt_renderer.py`, `actions/cf_op.py`, `events/builtin/blocked_tasks.py`, and the `run.py` interrupt messages), "wording unchanged." Nothing this slice requires depends on those messages. Keep `resume_command()` for `resume_options` and the end-of-run text.
2. D8's `directory_unknown` problem, `RunDirectoryUnknownError`, and the `None` default (lines 311-322, test at 553-554) exist only for 483, the one caller that passes `None`. This slice's CLI always passes the shell directory. Defer these to 483, which can check `working_directory is None` before calling.
3. The `cli/run_recovery.py` move (table row, line 111) changes no behavior. Leave the text in `run.py` unless the file is being edited anyway.
4. D9's constant for the `"required"` sentinel (lines 353-354) is a cleanup across four unrelated modules. Cut it.

### [NOTE] D4's `reason` already reads `checkpoint` for BLOCKED and pending-decision pauses

Description: `StepResult.error` is set only when the failure is waiting (`error=result.error if waiting else None`). A BLOCKED hand-off (`events/builtin/blocked_tasks.py:95`, `awaits_human=True`, no failure kind) and a pending design decision (`actions/cf_op.py:189`) are not waiting, so `_append_step` stores `reason = "checkpoint"` (`state.py:705`). The blocker text sits only on the action's `error`, which `message` reads. D4's `message` is the real addition. The rationale at lines 230-231 ("a caller learns ... not what for") describes a gap that is not there. Reword it, and pin `reason == "checkpoint"` in the BLOCKED test so no one changes it.

### [NOTE] The component table omits the benchmark importers of moved names

Description: The paragraph names `run_prune.py` and `cli/run_views.py` "among them." Not named: `src/squadron/benchmark/pause_answer.py:10` (`CheckpointKind`), `src/squadron/benchmark/replay_one.py:56` (`checkpoint_kind`), and `src/squadron/benchmark/replay_outcome.py:23` (`CheckpointKind`, `checkpoint_kind`; `usage_limit_resets_at` stays in `run_outcome`). Tests import these names too. The blanket rule covers them, but list them so an implementer does not miss one; nothing is re-exported.

### [NOTE] Top-level `kind` collides with `checkpoint.kind` and `failure.kind`

Description: The document would hold `kind: "run"` at the top level, `checkpoint.kind` (the pause kind, `run_outcome.py:194`) and `failure.kind`. The architecture fixes the purpose (run or review) but not the key name. Name the top-level key for what it is, or document the three in `docs/COMMANDS.md`.

### [NOTE] Amoeba's tolerance of unknown keys is asserted, not checked

Description: "Its models of both documents ignore unknown keys" describes Amoeba, which is not in this workspace, so I could not check it. Verify it before the report, since D8 also changes `max_rounds` from `null` to a value.

### [NOTE] The NFR does not cover `--project` on older records

Description: The 2-second target covers `--all --json` with no filter. With `--project`, each older record in a new directory costs a `git rev-parse` (`run_git`, 30 s timeout, `src/squadron/review/git_utils.py:30`). That is up to one call per old run in a different directory, and no target is stated. State a target or a bound.

### [NOTE] `show --json` does not define how non-string defaults serialize

Description: `PipelineDefinition.params` is `dict[str, object]` (`src/squadron/pipeline/models.py:162`), so an unquoted YAML date or float default reaches `json.dumps` as a non-JSON type. One such default would fail the whole `list --json`, and 483 depends on this shape. Define the serialization.

### [NOTE] Test Cases omit states the design decides in prose

Description: A process killed between the pause write and the command start leaves `has_pause_command` true (lines 270-274), with no test line. The window is small, so this is a NOTE. The BLOCKED `checkpoint.message` criterion (line 387) also has no test line. Add one for each.

### [NOTE] The verification walkthrough is a draft with unverified expected output

Description: The walkthrough says it "is a draft, to be refined with real output in Phase 6." Its expected lines are predictions for code that does not exist yet. I checked the parts that exist: `pipeline.on_pause_command` is a string key (`src/squadron/config/keys.py:210-212`), so `set ... true` stores a string; `sq runs prune --yes` prints `Removed N run(s).` (`src/squadron/cli/commands/runs.py:199`); p4 has `slice: required` and `model: opus-high`; and the demo's `until: review.pass` with no review step passes validation (`src/squadron/pipeline/steps/loop.py:133-136`). Make the Phase 6 reference concrete, or mark the expected lines as unverified.

### [PASS] The loader's `project_dir` contract matches the design

Description: `_project_dir()` is `Path.cwd() / project-documents/user/pipelines` (`src/squadron/pipeline/loader.py:45-46`), and `resolve_pipeline` and `discover_pipelines` take the pipelines directory itself (`loader.py:210-270`). So `project_pipelines_dir(directory)` is one join, as D8 says. Today `sq runs wait` and `list` load by name from the caller's directory (`run_listing.py:36`), which is the bug D8 describes.

### [PASS] The git contract for `checkout_root` is implementable as written

Description: `run_git` returns `None` only when git cannot run or times out, and a non-repository gives a non-zero return code (`src/squadron/review/git_utils.py:33-47`, `114-120`). `find_git_root` returns `None` for both cases (`git_utils.py:398-407`). So `checkout_root` returning `None` only when git cannot run is implementable, and both functions can share one call.

### [PASS] The broken-config handling in D6 is a real change

Description: `get_config` calls `tomllib.load` with no catch (`src/squadron/config/manager.py:56`, `111-115`), so a broken config file raises after a pause today. The lookup catching `TOMLDecodeError` and logging is a real behavior change, and D6 states it correctly.

### Run Digest

- Response length: 26965 chars
- Response is newline-free: no
- Tool calls made: 66
- Tool calls failed: 0
- Stop reason: end_turn
- Output budget: backend default
- System prompt: preset+append
- Settings sources: none
- Reasoning characters: 0
- Effort: xhigh
- Turns: 67
- Tokens — prompt / cached / cache write / completion / reasoning: 5740304 / 5437205 / 303029 / 187574 / not computed
- Duration: 765.1 s
- Cost: $0.91 (provider)
- `## Summary` located: yes
- `## Findings` located: yes
- Finding-shaped matches — whole response: 16
- Finding-shaped matches — inside fences: 0
- Finding-shaped matches — in findings section: 16
- Finding-shaped matches — surviving validation: 16
