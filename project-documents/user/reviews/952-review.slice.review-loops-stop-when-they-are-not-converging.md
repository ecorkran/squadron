---
docType: review
layer: project
reviewType: slice
slice: review-loops-stop-when-they-are-not-converging
conventionsSource: none
projectRules: [general.md]
project: squadron
verdict: CONCERNS
verdictSource: stated
sourceDocument: project-documents/user/slices/952-slice.review-loops-stop-when-they-are-not-converging.md
aiModel: claude-haiku-5-5
aiProfile: sdk
status: complete
dateCreated: 20261213
dateUpdated: 20261213
reviewedSha: c6bc47409f503b81dd29b541fa9d957c6aa76a0d
reviewedBlob: acf298a677a54b800e01f9705591a24390d78600
reviewedBlobCurrent: false
parentBlob: 6ccdf450a407990d31fc877bffcf00f8638dadbd
parentBlobCurrent: true
revision_number: 2
toolsGiven: [read_file, list_files, grep]
toolCallsMade: 76
injected:
  - key: input
    path: "project-documents/user/slices/952-slice.review-loops-stop-when-they-are-not-converging.md"
    chars: 22358
    sha256: 5f0d93bc496054c377c3a5d6825d47bf3bdf7b7d7490cce5b950c4c2478b7ea4
    whole: true
  - key: against
    path: "project-documents/user/architecture/900-arch.maintenance-and-refactoring.md"
    chars: 2090
    sha256: c5b8ecf451d99b9ec36789cc49909c7e9bfc246f12e1d7b97ba9a3d605d2609c
    whole: true
filesRead:
  - "src/squadron/pipeline/executor.py"
  - "src/squadron/pipeline/loop_config.py"
  - "src/squadron/pipeline/steps/loop.py"
  - "src/squadron/pipeline/parent_conflict.py"
  - "src/squadron/pipeline/run_outcome.py"
  - "src/squadron/pipeline/actions/review_outputs.py"
  - "src/squadron/pipeline/state.py"
  - "src/squadron/pipeline/review_revise.py"
  - "src/squadron/data/pipelines/P4.yaml"
  - "src/squadron/cli/commands/run.py"
  - "src/squadron/review/models.py"
  - "src/squadron/pipeline/actions/review.py"
  - "src/squadron/documents/frontmatter.py"
  - "src/squadron/config/manager.py"
  - "src/squadron/config/keys.py"
  - "src/squadron/benchmark/replay_outcome.py"
  - "tests/pipeline/test_builtin_pipelines.py"
  - "src/squadron/pipeline/loader.py"
  - "project-documents/user/architecture/900-slices.maintenance-and-refactoring.md"
  - "src/squadron/data/pipelines/P45.yaml"
  - "src/squadron/data/pipelines/P456.yaml"
  - "src/squadron/pipeline/loop_ledger.py"
  - "tests/cli/test_install_commands.py"
  - "tests/benchmark/test_replay_one.py"
searches:
  - "list_files src/**/pipeline/{convergence,loop_config,executor,state,run_outcome,review_revise,loader}.py in ."
  - "list_files **/pipeline/steps/loop.py in ."
  - "list_files **/{review_outputs,parent_conflict}.py in ."
  - "list_files **/{frontmatter,manager,keys}.py in ."
  - "list_files **/{replay/outcome,benchmark/replay_outcome,cli/commands/run,review/models}.py in ."
  - "list_files project-documents/user/slices/{438,915,952}*.md in ."
  - "grep ^(async )?def |parent_conflict|_loop_exhaust_result|_loop_accept_decision_result|_loop_skip_result|_resume_start_iteration in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/executor.py"
  - "grep parent_conflict|ParentConflict|class CheckpointState|class RunState|def restored_action_results|def paused_|class StepState|iteration|prior_rounds in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/state.py"
  - "grep def start_ledger|resumed|def claim_actions|def collapse_completed_loop in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline"
  - "list_files src/squadron/data/pipelines/P{4,45,456}.yaml in ."
  - "grep on_parent_conflict|max:|until:|accept_if|on_exhaust|commit_each_iteration|skip_if_met|^  - |^- |name:|resolve: in /Users/manta/source/repos/manta/squadron/src/squadron/data/pipelines"
  - "grep class Severity|class Verdict|class StructuredFinding|^    [A-Z]+ = |def get_config|def check_positive_int|def split_document|def _display_recovery|def _confirm_new_run_over_conflict|def _parent_conflict|parent_conflict|question|pipeline\\.|document_max|class ConfigKey|KEYS|_CONFIG_KEYS in /Users/manta/source/repos/manta/squadron/src"
  - "grep class Severity|class Verdict|class StructuredFinding|def get_config|def check_positive_int|def split_document|def _display_recovery|def _confirm_new_run_over_conflict|parent_conflict|document_max|KEYS|conflict in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep def structured_findings|severity\\.(lower|value)|\\.lower\\(\\)|\"severity\":|severity= in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep structured_findings in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep class ConfigKey|pipeline\\.|default=None|check_positive|def _validate|def validate|int\\b.*=|value_type|kind= in /Users/manta/source/repos/manta/squadron/src/squadron/config/keys.py"
  - "grep CheckpointKind|checkpoint_kind\\(|LOOP_EXHAUSTED|loop_exhausted|PARENT_CONFLICT\\b|paused_on_parent_conflict|parent_conflict in /Users/manta/source/repos/manta/squadron"
  - "grep CheckpointKind|checkpoint_kind\\(|LOOP_EXHAUSTED|loop_exhausted|paused_on_parent_conflict|PARENT_CONFLICT_KEY|on_parent_conflict|ParentConflictBehavior|_parent_conflict_result|parent_conflict_key_errors in /Users/manta/source/repos/manta/squadron"
  - "grep def _decide|EXHAUSTED|paused_on|checkpoint|exhausted|class Outcome|def  in /Users/manta/source/repos/manta/squadron/src/squadron/replay/outcome.py"
  - "grep ^#+ |Step [0-9]|exit 3|kind|review_file|parent_conflict|loop_exhausted|hold in /Users/manta/source/repos/manta/squadron/commands/sq/monitor.md"
  - "grep ^#+ |Step [0-9]|exit 3|kind|review_file|parent_conflict|loop_exhausted|Any other checkpoint|recovery in /Users/manta/source/repos/manta/squadron/commands/agents/sq-monitor/SKILL.md"
  - "list_files project-documents/user/architecture/900-slices.maintenance-and-refactoring.md in ."
  - "grep 952|converg|not_converging|review loop|findings in /Users/manta/source/repos/manta/squadron/project-documents/user/architecture"
  - "grep 952|converg|not converging|loop_exhausted|27, 24|motivating in /Users/manta/source/repos/manta/squadron/project-documents/user/architecture/900-slices.maintenance-and-refactoring.md"
  - "grep review-loops|review loops stop|not.converging|design-approval-gate|\\(952\\)|952\\]|952\\. in /Users/manta/source/repos/manta/squadron/project-documents"
  - "list_files project-documents/user/slices/952-*.md in ."
  - "grep def round_completed|round_completed\\( in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep set\\(.*checkpoint|checkpoint.*keys\\(\\)|== \\{\\s*$|\"resets_at\"|\"reply\":|\"question\": None|assert doc ==|assert document == in /Users/manta/source/repos/manta/squadron/tests"
  - "grep parent.conflict|_print_parent_conflict|_confirm_new_run_over_conflict|_display_recovery in /Users/manta/source/repos/manta/squadron/tests/cli"
  - "grep Any other checkpoint|Pausing on a parent conflict|checkpoint kind|parent_conflict|## Changelog|^## \\[ in /Users/manta/source/repos/manta/squadron"
  - "grep Any other checkpoint|Pausing on a parent conflict|on_parent_conflict|checkpoint kind|loop_exhausted|parent_conflict in /Users/manta/source/repos/manta/squadron/docs"
  - "grep checkpoint\\\"\\]\\s*==\\s*\\{|checkpoint ==|assert checkpoint\\b|checkpoint\\) ==|keys\\(\\)\\) ==|CheckpointState\\( in /Users/manta/source/repos/manta/squadron/tests"
  - "grep CONFIG_KEYS|monitor\\.md|sq-monitor|SKILL\\.md|COMMANDS\\.md|PIPELINES\\.md in /Users/manta/source/repos/manta/squadron/tests"
  - "grep Verdict\\.UNKNOWN|verdict=\\\"UNKNOWN\\\"|\"UNKNOWN\" in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep _result_to_action|def _action_result|verdict=|verdict: str in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/actions/review.py"
  - "grep def loop_rounds|def phase_accepted|def _loop_rounds in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep docs/|PIPELINES|COMMANDS|Start a new run instead|_confirm_new_run in /Users/manta/source/repos/manta/squadron/tests"
  - "grep \"--decision\"|\"--validate\"|\"--strict\"|\"--resume\"|\"--instructions\" in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/run.py"
  - "grep strict=True|def test_.*valid|validate_pipeline\\( in /Users/manta/source/repos/manta/squadron/tests/pipeline/test_builtin_pipelines.py"
  - "grep @runs_app\\.command|@app\\.command\\(\\\"(prune|discard|abandon|close)|def prune|def discard in /Users/manta/source/repos/manta/squadron/src/squadron/cli"
  - "grep def _step_name|default name|f\"\\{step_type\\}-\\{|f\\\"\\{.*\\}-\\{idx|name=name or|name = .*or f\" in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline"
sectionsInDocument: 30
sectionsCovered: 30
effort: xhigh
turns: 77
promptTokens: 7056760
cachedTokens: 6765319
cacheWriteTokens: 291359
completionTokens: 171339
durationSeconds: 756.2
costUsd: 0.94687
costBasis: provider
runId: run-20261213-p4-00f4acb5
squadronVersion: 0.25.11
findings:
  - id: F001
    severity: concern
    category: internal-consistency
    summary: "Over-limit pause text tells the operator to resume the run it says not to resume"
    location: "project-documents/user/slices/952-slice.review-loops-stop-when-they-are-not-converging.md:216-219"
  - id: F002
    severity: concern
    category: operator-walkthrough
    summary: "Split advice cannot be carried out as written"
    location: "project-documents/user/slices/952-slice.review-loops-stop-when-they-are-not-converging.md:193"
  - id: F003
    severity: concern
    category: existing-code
    summary: "Replay round count is one too high for a before-round pause"
    location: "src/squadron/stats/producer_units.py:183"
  - id: F004
    severity: concern
    category: scope
    summary: "Per-round finding counts are cut from the plan without a recorded decision"
    location: "project-documents/user/slices/952-slice.review-loops-stop-when-they-are-not-converging.md:178"
    conflictsWith: "project-documents/user/architecture/900-slices.maintenance-and-refactoring.md"
  - id: F005
    severity: concern
    category: proportionality
    summary: "Overweight for a maintenance slice; cut these"
    location: "project-documents/user/slices/952-slice.review-loops-stop-when-they-are-not-converging.md"
  - id: F006
    severity: note
    category: failure-modes
    summary: "A killed loop loses all its rounds, not one"
    location: "project-documents/user/slices/952-slice.review-loops-stop-when-they-are-not-converging.md:123"
  - id: F007
    severity: note
    category: under-specification
    summary: "\"No verdict\" does not say whether UNKNOWN counts"
    location: "project-documents/user/slices/952-slice.review-loops-stop-when-they-are-not-converging.md:109"
  - id: F008
    severity: note
    category: under-specification
    summary: "The exhaustion pause replaces `on_exhaust`, and no test covers it"
    location: "project-documents/user/slices/952-slice.review-loops-stop-when-they-are-not-converging.md:124"
  - id: F009
    severity: note
    category: under-specification
    summary: "The D8 sample names a loop that P4 does not name"
    location: "project-documents/user/slices/952-slice.review-loops-stop-when-they-are-not-converging.md:212"
  - id: F010
    severity: note
    category: under-specification
    summary: "Config and path inputs have no run cwd, and null line counts are unhandled"
    location: "project-documents/user/slices/952-slice.review-loops-stop-when-they-are-not-converging.md:200-202"
  - id: F011
    severity: note
    category: failure-modes
    summary: "A split run stays paused with no defined end"
    location: "project-documents/user/slices/952-slice.review-loops-stop-when-they-are-not-converging.md:193"
  - id: F012
    severity: note
    category: integration
    summary: "The walkthrough's slice index is not unique in the plan"
    location: "project-documents/user/slices/952-slice.review-loops-stop-when-they-are-not-converging.md:269"
  - id: F013
    severity: note
    category: code-structure
    summary: "Executor file and function size"
    location: "project-documents/user/slices/952-slice.review-loops-stop-when-they-are-not-converging.md:345"
  - id: F014
    severity: note
    category: hidden-dependency
    summary: "Amoeba's handling of an unknown kind decides whether the pause holds"
    location: "project-documents/user/slices/952-slice.review-loops-stop-when-they-are-not-converging.md:55"
  - id: F015
    severity: note
    category: scope
    summary: "Counts come from run state, not from the review's frontmatter"
    location: "project-documents/user/slices/952-slice.review-loops-stop-when-they-are-not-converging.md:66"
  - id: F016
    severity: pass
    category: existing-code
    summary: "Code the design relies on is as described"
    location: "project-documents/user/slices/952-slice.review-loops-stop-when-they-are-not-converging.md#interfaces-required"
---

# Review: slice — slice 952

**Verdict:** CONCERNS
**Model:** claude-haiku-5-5

## Findings

### [CONCERN] Over-limit pause text tells the operator to resume the run it says not to resume

Line 216 says that over the limit the run is not resumed ("do not resume this run"). D6 (line 193) says the pause text says so. Lines 218-219 print `sq run --resume <run-id>` and `--decision accept` with no condition, so the over-limit output says both stop and resume. D9 (line 229) already gives the commands only when split advice does not apply. Fix: print the two command lines only when `split_advised` is false. Over the limit, print the split instruction and no resume command.

### [CONCERN] Split advice cannot be carried out as written

Line 193 ("Each part is designed by a new run") and line 216 ("start a new run for each part") do not say how a part becomes a run. P4 is started with a slice index (`src/squadron/data/pipelines/P4.yaml:5`), and its design step is phase 4 of that slice (`P4.yaml:19`). The slice document is produced by that step, not supplied to the run. Nothing in the design says how to start `sq run P4 <index>` on a part. The recovery-table row at line 260 repeats the same step. Fix: state the procedure (split the plan entry into entries with their own indices, then one `sq run P4 <index>` each), or say it is manual and name the commands.

### [CONCERN] Replay round count is one too high for a before-round pause

`_decide` sets `rounds = 1 + loop_rounds(loop)` (`src/squadron/replay/outcome.py:129`). `loop_rounds` returns `len(prior_round_results) + 1` whenever there are prior rounds. A pause before round N stores N-1 finished rounds as `prior_rounds` and an empty `action_results`. That is the shape `_parent_conflict_result` uses (`src/squadron/pipeline/executor.py:2050-2056`), and D2 copies it. The `+1` then counts a revise round that never ran. A pause before round 2 reports 3 rounds, where the reader's own convention (`replay/outcome.py:76`: the first review is round 1, each loop round adds one) gives 2. Design line 140 and Test Case line 323 check only the outcome, not the count. Also, `_decide(phase, loop)` receives no run state, so the `state.paused_not_converging(loop step)` check at line 140 needs a signature change the design does not name. Fix: count `action_results` as a round only when it is non-empty, add a Test Case that asserts `rounds` for a before-round pause, and name the signature change. The parent-conflict pause already has this defect.

### [CONCERN] Per-round finding counts are cut from the plan without a recorded decision

Plan entry 45 (line 518) says the pause "reports the per-round finding counts by severity", and its motivating example has three reviews (CONCERN 8, 10, 16). The design's `convergence` object carries only the two compared reviews (lines 169-171), and line 178 says the list of all reviews is not repeated. That list (`run_outcome._review_entry`, `src/squadron/pipeline/run_outcome.py:110-117`) has no counts. After this change, no output gives FAIL/CONCERN/NOTE/PASS counts for any round except the last two. Either report every round's counts (the data is already in `prior_round_results`), or say in D5 that the plan's per-round counts are deferred and why.

### [CONCERN] Overweight for a maintenance slice; cut these

The design runs about 345 lines: nine decisions, a 16-row component table, a 31-line Test Cases list, and a four-step walkthrough. The plan asks for two capabilities at effort 3/5, and the architecture asks for a "lighter-weight" process for maintenance (`project-documents/user/architecture/900-arch.maintenance-and-refactoring.md:41`). Cuts:
- Walkthrough items 2 and 3 (lines 274-284) run test files that the Test Cases list already names. Keep items 1 and 4.
- Prose that a Test Case already states: the WARNING sentence (line 109), the OSError and unset-key sentences (lines 202, 204), the placeholder paragraph (line 154), and the resume rows that are existing behavior (lines 188-189).
- The rename of `ParentConflictBehavior` to `LoopPauseBehavior` with an alias (line 79). It adds a second name for one enum, and the only thing it saves is editing three test imports. Keep one name.
- The `documents` list and "as sets" comparison (lines 97, 159, 172-173, 202). The design loops review one document (the slice template takes one input), so a single document field would do.
- `_print_not_converging` (line 209) duplicates `_print_parent_conflict` (`src/squadron/cli/commands/run.py:815-820`). Share the command lines.
- Functional Requirements (line 247) restates the Test Cases.

### [NOTE] A killed loop loses all its rounds, not one

Line 123 says a process killed between the decision and the pause write "costs one unchecked round". Rounds are not persisted: `RunStateRecorder.round_completed` records nothing (`src/squadron/pipeline/run_observer.py:52-53`), and the loop's StepState is written only when the step's result is recorded. A kill at any point in the loop therefore restarts it at round 1, since `_resume_start_iteration` returns 1 with no record. The killed process's round commits are then left out of the loop's collapse. This is existing behavior, but the design's kill statement covers only the decision window. Say what a kill anywhere in the loop does.

### [NOTE] "No verdict" does not say whether UNKNOWN counts

`src/squadron/review/parsers.py:142` returns `Verdict.UNKNOWN` when a verdict cannot be parsed, and that string is what `ActionResult.verdict` carries. Line 109 treats "no verdict" as not comparable, but UNKNOWN is a verdict string. A parse failure that still yields FAIL or CONCERN findings would then be compared and could pause the loop. Say whether UNKNOWN counts as no verdict, and add a Test Case line.

### [NOTE] The exhaustion pause replaces `on_exhaust`, and no test covers it

D2 makes the exhaustion pause "in place of its `on_exhaust` behavior". The default is `fail` (`src/squadron/pipeline/loop_config.py:100`), so a loop that adds the key and omits `on_exhaust` pauses instead of failing, and `on_exhaust: skip` also pauses. No Test Case covers the key with `fail` or `skip`. Add a line stating the expected result.

### [NOTE] The D8 sample names a loop that P4 does not name

The sample prints "Loop revise-design". P4's loop has no `name:` (`P4.yaml:23-24`), so it gets a positional default (`src/squadron/pipeline/steps/utils.py:43`). P45 and P456 name theirs (`P45.yaml:25`, `P456.yaml:32`), and the existing test helper pins `(None, "design")` for P4 (`tests/pipeline/test_builtin_pipelines.py:298`). Either add `name: revise-design` to P4 or change the sample. The name also appears in `checkpoint.step`.

### [NOTE] Config and path inputs have no run cwd, and null line counts are unhandled

D7 says "with `get_config`" (line 200). Its default `cwd="."` (`src/squadron/config/manager.py:111`) reads the process directory, not the run's. `read_cost_cap` already receives the run's cwd (`src/squadron/pipeline/executor.py:620`). Line 202 reads the document paths but does not say where they resolve from, though line 173 calls them project-relative. Line 159 defines `split_advised` as `lines` greater than the limit, which is undefined when `lines` is null (line 202). D8 (lines 211-222) also does not say what prints when `review_file` is None or `documents` is empty. Pass the run's cwd, resolve paths against it, define `split_advised` as false when `lines` is null, and specify the empty-document output.

### [NOTE] A split run stays paused with no defined end

After a split, the run stays `paused` in its state file. D6 says it "is finished with and is not resumed", but nothing enforces that: `sq run --resume` still works, and `sq runs wait` keeps returning exit 3. Name how the run is closed (for example `sq runs prune`, `src/squadron/cli/commands/runs.py:126`), or say it stays paused.

### [NOTE] The walkthrough's slice index is not unique in the plan

`sq run P4 952` depends on index 952. The plan has two entries numbered 952: entry 45 (`project-documents/user/architecture/900-slices.maintenance-and-refactoring.md:518`) and a deferred design-approval entry (line 539) whose design file does not exist. Renumber one of them in the plan, or note the clash.

### [NOTE] Executor file and function size

`src/squadron/pipeline/executor.py` is 2788 lines, and `_run_loop_rounds` runs from line 1961 to 2276 (about 315 lines). Both are well past the ~300-line and ~50-line guidance. The design adds to both (component row at line 82, and `_not_converging_result` in the executor). Special Considerations acknowledges the long function but not the file. Keep the decision and size logic in `convergence.py`, as designed, and state the existing violation.

### [NOTE] Amoeba's handling of an unknown kind decides whether the pause holds

Line 55 says Amoeba "changes nothing in that repository", and line 259 asks the docs to tell consumers not to resume an unknown kind. If Amoeba resumes any paused run, a non-converging pause gets resumed, which spends the rounds this slice exists to stop. Name this external dependency and its failure mode, and say what holds until Amoeba changes.

### [NOTE] Counts come from run state, not from the review's frontmatter

The plan (line 518, criterion c) says counts come "from the review's frontmatter". The design reads `ActionResult.findings` from run state (lines 66, 99). The data is the same, since `src/squadron/review/models.py:523-539` builds both from `structured_findings`, and run state is the better source when the review file was not saved. Say that the design departs from the plan's wording, and why.

### [PASS] Code the design relies on is as described

Checked and holding: `structured_findings` lowercases severities (`src/squadron/review/models.py:530`), and `ActionResult.findings` carries them (`src/squadron/pipeline/actions/review.py:879`). `latest_review`, `review_input_files` and `review_file` are in `review_outputs.py:62-93`. `LoopCondition.met_by_verdict` is at `loop_config.py:28`. `split_document` returns (leading, frontmatter, body) (`documents/frontmatter.py:42`). `get_config` and `check_positive_int` are at `config/manager.py:111,155`. The `question` assert in `_confirm_new_run_over_conflict` is at `cli/commands/run.py:829`. `_checkpoint_kind` order matches the design (`run_outcome.py:182-198`). P4, P45 and P456 already carry `on_parent_conflict` on their design loops (`P4.yaml:31`, `P45.yaml:33`, `P456.yaml:40`). The monitor files have the Step 3, 4 and 7 headings. The recovery row is at `docs/PIPELINES.md:1139`. No existing test asserts the checkpoint object's exact key set. The existing monitor check (`tests/cli/test_install_commands.py:1182`) forbids "Step 6" in Step 3, and the design's "Go to Step 7" passes it.

### Run Digest

- Response length: 25333 chars
- Response is newline-free: no
- Tool calls made: 76
- Tool calls failed: 0
- Stop reason: end_turn
- Output budget: backend default
- System prompt: preset+append
- Settings sources: none
- Reasoning characters: 0
- Effort: xhigh
- Turns: 77
- Tokens — prompt / cached / cache write / completion / reasoning: 7056760 / 6765319 / 291359 / 171339 / not computed
- Duration: 756.2 s
- Cost: $0.95 (provider)
- `## Summary` located: yes
- `## Findings` located: yes
- Finding-shaped matches — whole response: 16
- Finding-shaped matches — inside fences: 0
- Finding-shaped matches — in findings section: 16
- Finding-shaped matches — surviving validation: 16

## Resolution

- [concern] Over-limit pause text tells the operator to resume: changed. D8 prints the two resume commands only when `split_advised` is false; over the limit it prints the split line and no command. Test line added.
- [concern] Split advice cannot be carried out as written: changed. D6 states the manual procedure (replace the slice plan entry with one entry per part, then `sq run P4 <index>` each); the pause text and the recovery row say the same.
- [concern] Replay round count one too high for a before-round pause: changed. `loop_rounds` counts the final round only when `action_results` is not empty, `read_outcome` passes `_decide` the not-converging flag, `stats/producer_units.py` is in the component table, and a test line asserts 2 rounds for a pause before round 2.
- [concern] Per-round finding counts cut from the plan: changed. Each entry of the run JSON's top-level `reviews` gains `counts` for the four severities, so every round's counts are reported; `convergence` keeps the two compared reviews. Test line added.
- [concern] Overweight for a maintenance slice: changed. Cut walkthrough items 2 and 3, the D4 placeholder paragraph, the D6 table, the D7 unset-key sentence and the WARNING detail in D1; one enum name with no alias (three test imports listed); a single document in place of the `documents` list; the command lines share one helper with `_print_parent_conflict`; Functional Requirements shortened.
- [note] A killed loop loses all its rounds, not one: changed. The sentence claiming one unchecked round is removed.
- [note] "No verdict" does not say whether UNKNOWN counts: no change. UNKNOWN is a verdict string and is compared when it has FAIL or CONCERN findings; a NOTE does not add material.
- [note] The exhaustion pause replaces `on_exhaust`, and no test covers it: no change. D2 states the behavior; a NOTE does not add material.
- [note] The D8 sample names a loop that P4 does not name: changed. The sample reads `Loop <step>`.
- [note] Config and path inputs have no run cwd, and null line counts are unhandled: changed in part. `split_advised` is false when the line count is null (D5, with a test line). The cwd detail is left to the task breakdown.
- [note] A split run stays paused with no defined end: no change. D6 says the run is not resumed; it stays paused in its state file like any abandoned paused run.
- [note] The walkthrough's slice index is not unique in the plan: deferred. This is a slice plan fix (the Future Slices reference at line 539), outside this document.
- [note] Executor file and function size: no change. The decision and size logic are in `convergence.py`; the existing size of `executor.py` is not this slice's to fix.
- [note] Amoeba's handling of an unknown kind: no change. Amoeba is excluded from this slice; `docs/COMMANDS.md` states the rule for consumers.
- [note] Counts come from run state, not from the review's frontmatter: no change. Both are built from the same `structured_findings`, as the finding confirms.
- [pass] Code the design relies on is as described: no change needed.
