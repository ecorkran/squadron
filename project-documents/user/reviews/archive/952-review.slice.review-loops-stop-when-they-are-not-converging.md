---
docType: review
layer: project
reviewType: slice
slice: review-loops-stop-when-they-are-not-converging
conventionsSource: none
projectRules: [general.md]
project: squadron
verdict: FAIL
verdictSource: stated
sourceDocument: project-documents/user/slices/952-slice.review-loops-stop-when-they-are-not-converging.md
aiModel: claude-haiku-5-5
aiProfile: sdk
status: complete
dateCreated: 20261213
dateUpdated: 20261213
reviewedSha: b99989e7a6954443be59cfce26c5f36ad3b6b3ef
reviewedBlob: e4d42fcf62aefd5d725eade5f5309525b05ea872
reviewedBlobCurrent: false
parentBlob: 6ccdf450a407990d31fc877bffcf00f8638dadbd
parentBlobCurrent: true
revision_number: 1
toolsGiven: [read_file, list_files, grep]
toolCallsMade: 80
injected:
  - key: input
    path: "project-documents/user/slices/952-slice.review-loops-stop-when-they-are-not-converging.md"
    chars: 22155
    sha256: cd4b57cbad27876f36b0064c0632334b368727031ebf34034e9786324eecd23e
    whole: true
  - key: against
    path: "project-documents/user/architecture/900-arch.maintenance-and-refactoring.md"
    chars: 2090
    sha256: c5b8ecf451d99b9ec36789cc49909c7e9bfc246f12e1d7b97ba9a3d605d2609c
    whole: true
filesRead:
  - "src/squadron/pipeline/executor.py"
  - "src/squadron/pipeline/parent_conflict.py"
  - "src/squadron/pipeline/loop_config.py"
  - "src/squadron/pipeline/loader.py"
  - "src/squadron/pipeline/steps/loop.py"
  - "src/squadron/pipeline/state.py"
  - "src/squadron/pipeline/run_outcome.py"
  - "src/squadron/review/models.py"
  - "src/squadron/pipeline/actions/review_outputs.py"
  - "src/squadron/documents/frontmatter.py"
  - "src/squadron/data/pipelines/P4.yaml"
  - "src/squadron/cli/commands/run.py"
  - "src/squadron/benchmark/replay_outcome.py"
  - "commands/agents/sq-monitor/SKILL.md"
  - "src/squadron/pipeline/review_revise.py"
  - "src/squadron/config/keys.py"
  - "src/squadron/config/manager.py"
  - "tests/cli/commands/test_run.py"
  - "src/squadron/review/parsers.py"
  - "project-documents/user/architecture/900-slices.maintenance-and-refactoring.md"
  - "tests/pipeline/test_builtin_pipelines.py"
  - "src/squadron/replay/outcome.py"
  - "src/squadron/cli/commands/review_revise.py"
searches:
  - "grep ParentConflictBehavior|parent_conflict_key_errors|PARENT_CONFLICT_KEY|on_parent_conflict|LoopPauseBehavior in /Users/manta/source/repos/manta/squadron"
  - "grep class CheckpointKind|class CheckpointState|class StepResult|class RunState|def paused_parent_conflict|def parent_conflict|def _checkpoint_kind|def checkpoint_document|def _reviews in /Users/manta/source/repos/manta/squadron/src"
  - "grep def _run_loop_rounds|def _seed_resume_outputs|def _loop_exhaust_result|parent_conflict|start_iteration|def _run_loop|class ParentConflictPause|def _parent_conflict_result in /Users/manta/source/repos/manta/squadron/src"
  - "grep def latest_review|def review_input_files|def review_file|def structured_findings|class Severity|class Verdict|class StructuredFinding|def split_document|max_revisions|max-revisions|MAX_REVISIONS|document_max|checkpoint_document|CheckpointKind|not_converging|NOT_CONVERGING in /Users/manta/source/repos/manta/squadron"
  - "grep def latest_review|def review_input_files|def review_file|def structured_findings|class Severity|class Verdict|class StructuredFinding|def split_document|max-revisions|max_revisions|document_max|CheckpointKind|OTHER = in /Users/manta/source/repos/manta/squadron/src"
  - "grep CheckpointKind|checkpoint_document|paused_on_parent_conflict|parent_conflict_key_errors|ParentConflictBehavior|build_review_revise_definition|replay_outcome|_confirm_new_run_over_conflict|_display_recovery|_print_parent_conflict in /Users/manta/source/repos/manta/squadron/tests"
  - "grep def _loop_accept_decision_result|def record_decision_accept|def _loop_skip_result|ACCEPT_DECISION|def _execute_loop_body|def _execute_loop_step|_run_loop_rounds\\(|_seed_resume_outputs\\(|start_from_iteration|resume_round in /Users/manta/source/repos/manta/squadron/src"
  - "grep _display_recovery\\(|_finish_run\\(|def _finish_run|checkpoint_document\\(|run_outcome\\( in /Users/manta/source/repos/manta/squadron/src"
  - "grep PAUSED|paused|checkpoint|CheckpointKind|checkpoint_kind in /Users/manta/source/repos/manta/squadron/src/squadron/benchmark/replay_review_loop.py"
  - "grep ^#+ |Step [0-9]|exit 3|Exit 3|exit code 3|review_file|kind|loop_exhausted|parent_conflict|--decision accept|resume in /Users/manta/source/repos/manta/squadron/commands"
  - "grep parent_conflict|review_file|loop_exhausted|Step 3|resets_at|exit in /Users/manta/source/repos/manta/squadron"
  - "grep pipeline\\.|class .*Key|def |_KEYS|default in /Users/manta/source/repos/manta/squadron/src/squadron/config/keys.py"
  - "grep loop:|on_exhaust|commit_each_iteration|on_parent_conflict|until:|accept_if|max:  in /Users/manta/source/repos/manta/squadron/src/squadron/data/pipelines"
  - "grep CONFIG_KEYS|COST_CAP_KEY|pipeline\\.max_cost_usd|CONTEXT_WARN_SHARE_KEY in /Users/manta/source/repos/manta/squadron"
  - "grep def get_positive_int_config|def get_typed_config|def get_config\\b|def get_open_unit|CONFIG_KEYS in /Users/manta/source/repos/manta/squadron"
  - "grep pipeline\\.context_warn_share|CONTEXT_WARN_SHARE_KEY|pipeline\\.max_cost_usd|COST_CAP_KEY|sq config|config set|pipeline\\.background_idle_timeout_s in /Users/manta/source/repos/manta/squadron/docs"
  - "grep parent_conflict|loop_exhausted|Any other checkpoint|checkpoint\\.kind|\"kind\"|interactive_checkpoint|Recovery|recovery in /Users/manta/source/repos/manta/squadron/docs"
  - "grep checkpoint|\\\"kind\\\"|== \\{|set\\(|keys\\(\\)|parent_conflict|resume_round|PARENT_CONFLICT in /Users/manta/source/repos/manta/squadron/tests/pipeline/test_run_outcome.py"
  - "grep \"reply\":|'reply':|\"resets_at\":|\"max_rounds\":|\"question\": None|\"review_file\": None in /Users/manta/source/repos/manta/squadron/tests"
  - "grep _confirm_new_run_over_conflict|Start a new run instead|_display_recovery|_print_parent_conflict|paused_on_parent_conflict|parent_conflict in /Users/manta/source/repos/manta/squadron/tests/cli"
  - "grep def resume_iteration_for|def first_unfinished_step|def find_matching_run|def record_step_completed|findings: |findings:|class ActionResult in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline"
  - "grep Verdict\\.UNKNOWN|verdict=.*UNKNOWN|\"UNKNOWN\" in /Users/manta/source/repos/manta/squadron/src/squadron/review"
  - "grep 952|not converg|not-converg|loop_exhausted|438|915 in /Users/manta/source/repos/manta/squadron/project-documents/user/architecture/900-slices.maintenance-and-refactoring.md"
  - "grep 6ed8e585|run-20261212-p4 in /Users/manta/source/repos/manta/squadron/project-documents"
  - "grep (?i)parent.conflict|conflicts-with|on_parent_conflict|findings|470 lines|27, 24|not converging|converg in /Users/manta/source/repos/manta/squadron/project-documents/user/architecture/900-slices.maintenance-and-refactoring.md"
  - "list_files project-documents/user/slices/952* in /Users/manta/source/repos/manta/squadron"
  - "grep def unknown_key_errors|known_keys|strict in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline"
  - "grep strict=True|--strict|unknown_key_errors|known_keys in /Users/manta/source/repos/manta/squadron/tests"
  - "grep .* in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/executor.py"
  - "grep .* in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/run.py"
  - "grep .* in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/state.py"
  - "grep checkpoint|parent_conflict|kind in /Users/manta/source/repos/manta/squadron/docs/COMMANDS.md"
  - "grep loop_exhausted|LOOP_EXHAUSTED|\\.exhausted\\b|exhausted= in /Users/manta/source/repos/manta/squadron"
  - "grep ^from|^import|classify_producer_run|replay_outcome|replay\\.outcome|benchmark\\.replay_outcome|P4|run_pipeline|subprocess in /Users/manta/source/repos/manta/squadron/src/squadron/replay/runner.py"
  - "grep read_outcome\\(|ReplayOutcome\\.|class ReplayOutcome|EXHAUSTED =|COMMITTED in /Users/manta/source/repos/manta/squadron/src"
  - "grep findings=|structured_findings|asdict\\( in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/actions/review.py"
  - "grep RESOLVE_KEY|run_resolve|def .*resolve|accepted|ACCEPT_DECISION in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/loop_resolve.py"
  - "grep resolve_step|loop_resolve|_resolve_|resolve\\( in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/executor.py"
  - "grep _BUILTIN_PIPELINES\\s*=|def phase_accepted|def _loop_after|\\\"P4\\\"|\\\"P45\\\"|\\\"P456\\\" in /Users/manta/source/repos/manta/squadron"
  - "grep def phase_accepted in /Users/manta/source/repos/manta/squadron/src/squadron"
sectionsInDocument: 32
sectionsCovered: 31
sectionsNotCovered:
  - "Integration Points"
effort: xhigh
turns: 81
promptTokens: 6145413
cachedTokens: 5873696
cacheWriteTokens: 271641
completionTokens: 161245
durationSeconds: 718.1
costUsd: 0.829505
costBasis: provider
runId: run-20261213-p4-00f4acb5
squadronVersion: 0.25.11
findings:
  - id: F001
    severity: fail
    category: integration
    summary: "Shipped planning pipelines fail strict validation because `on_not_converging` is not a known loop key"
    location: "project-documents/user/slices/952-slice.review-loops-stop-when-they-are-not-converging.md:88"
  - id: F002
    severity: concern
    category: integration
    summary: "The `sq run` pause text has no data source on the in-memory result"
    location: "src/squadron/cli/commands/run.py:791-805"
  - id: F003
    severity: concern
    category: integration
    summary: "`sq replay` reads a before-round pause as FAILED, and the design names the wrong module"
    location: "src/squadron/replay/outcome.py:120-137"
  - id: F004
    severity: concern
    category: error-handling
    summary: "A `loop:` threshold of `action.success` reaches `met_by_verdict`, which raises"
    location: "project-documents/user/slices/952-slice.review-loops-stop-when-they-are-not-converging.md:160-168"
  - id: F005
    severity: concern
    category: testing
    summary: "Renaming `ParentConflictBehavior` breaks four existing test modules the design does not list"
    location: "project-documents/user/slices/952-slice.review-loops-stop-when-they-are-not-converging.md:87"
  - id: F006
    severity: concern
    category: error-handling
    summary: "The unset `pipeline.document_max_lines` default breaks the obvious reader"
    location: "project-documents/user/slices/952-slice.review-loops-stop-when-they-are-not-converging.md:209-216"
  - id: F007
    severity: concern
    category: error-handling
    summary: "The size read handles only a missing file; other read errors are unhandled"
    location: "project-documents/user/slices/952-slice.review-loops-stop-when-they-are-not-converging.md:105"
  - id: F008
    severity: concern
    category: state
    summary: "After a split, the paused run has no defined continuation"
    location: "project-documents/user/slices/952-slice.review-loops-stop-when-they-are-not-converging.md:228-234"
  - id: F009
    severity: concern
    category: proportionality
    summary: "`convergence.reviews` duplicates the run's existing `reviews`, and the design exceeds the maintenance guidance"
    location: "project-documents/user/slices/952-slice.review-loops-stop-when-they-are-not-converging.md:179-192"
  - id: F010
    severity: concern
    category: architecture
    summary: "The pipeline layer builds CLI command lines"
    location: "project-documents/user/slices/952-slice.review-loops-stop-when-they-are-not-converging.md:86"
  - id: F011
    severity: note
    category: consistency
    summary: "UNKNOWN reviews: the WARNING rule and its test disagree"
    location: "project-documents/user/slices/952-slice.review-loops-stop-when-they-are-not-converging.md:125"
  - id: F012
    severity: note
    category: docs
    summary: "The rejected three-review alternative relies on a default that users override"
    location: "project-documents/user/slices/952-slice.review-loops-stop-when-they-are-not-converging.md:132"
  - id: F013
    severity: note
    category: architecture
    summary: "\"A fresh loop has at most one review at round 1\" is not true after an earlier reviewed step"
    location: "project-documents/user/slices/952-slice.review-loops-stop-when-they-are-not-converging.md:139"
  - id: F014
    severity: note
    category: design
    summary: "The first comparison pairs reviews from two different models"
    location: "project-documents/user/slices/952-slice.review-loops-stop-when-they-are-not-converging.md:127"
  - id: F015
    severity: note
    category: state
    summary: "A kill between the decision and the pause write makes the resume skip the check"
    location: "project-documents/user/slices/952-slice.review-loops-stop-when-they-are-not-converging.md:139"
  - id: F016
    severity: note
    category: design
    summary: "The monitor's accept path stamps accept on a FAIL review without a person in the loop"
    location: "project-documents/user/slices/952-slice.review-loops-stop-when-they-are-not-converging.md:243"
  - id: F017
    severity: note
    category: docs
    summary: "Slice index 952 appears twice in the plan"
    location: "project-documents/user/slices/952-slice.review-loops-stop-when-they-are-not-converging.md:289"
  - id: F018
    severity: note
    category: architecture
    summary: "Files this design grows are far past the size guideline"
    location: "project-documents/user/slices/952-slice.review-loops-stop-when-they-are-not-converging.md:363"
  - id: F019
    severity: note
    category: integration
    summary: "Amoeba will read the new kind before it is updated"
    location: "project-documents/user/slices/952-slice.review-loops-stop-when-they-are-not-converging.md:64"
  - id: F020
    severity: note
    category: design
    summary: "Blank-line trimming differs from the plan's size criterion"
    location: "project-documents/user/slices/952-slice.review-loops-stop-when-they-are-not-converging.md:214"
    conflictsWith: "project-documents/user/architecture/900-slices.maintenance-and-refactoring.md"
  - id: F021
    severity: note
    category: design
    summary: "The pause text is unspecified for a null line count and for several documents"
    location: "project-documents/user/slices/952-slice.review-loops-stop-when-they-are-not-converging.md:228-234"
  - id: F022
    severity: pass
    category: architecture
    summary: "The convergence rule, its motivating numbers and its check positions match the plan and the executor"
    location: "project-documents/user/slices/952-slice.review-loops-stop-when-they-are-not-converging.md:117-127"
---

# Review: slice — slice 952

**Verdict:** FAIL
**Model:** claude-haiku-5-5

## Findings

### [FAIL] Shipped planning pipelines fail strict validation because `on_not_converging` is not a known loop key

Loop keys are checked against `_KNOWN_KEYS`, a literal set in `src/squadron/pipeline/steps/loop.py:26-39` that lists `PARENT_CONFLICT_KEY` and nothing the design adds. `unknown_key_errors` (`src/squadron/pipeline/loader.py:325-333`) reports every loop key outside that set. `tests/pipeline/test_builtin_pipelines.py:46-49` runs `validate_pipeline(..., strict=True)` over every file in `data/pipelines` (`_BUILTIN_PIPELINES`, line 29). So P4, P45 and P456 with `on_not_converging: checkpoint` (design lines 97 and 151) fail that existing test, and `sq run P4 <slice> --validate --strict` fails too. The row for `steps/loop.py` says only "the existing choice check covers both keys; the D4 errors." Add `NOT_CONVERGING_KEY` to `_KNOWN_KEYS` in that row, and name the strict-validation test under Success Criteria.

### [CONCERN] The `sq run` pause text has no data source on the in-memory result

D8 (design lines 221-234) builds the pause text from the `convergence` object. That object comes from `checkpoint_document(state, ...)` (`src/squadron/pipeline/run_outcome.py:147`), which reads the state file: every round across resumes, plus the recorded checkpoint. `_display_recovery(result: PipelineResult)` is called from `_display_result` (run.py:771) and receives only in-memory `StepResult`s. The parent-conflict print works without state because `ParentConflictPause` is in memory (run.py:797-798). The design does not say that `_display_recovery` loads the run's state, what happens when that load fails, or which `load_definition` it passes. No Test Case covers the printed text; `tests/cli/commands/test_run.py:1927` is the pattern to follow.

### [CONCERN] `sq replay` reads a before-round pause as FAILED, and the design names the wrong module

D3 (design line 156) says the replay runner regenerates designs with P4 and that a `not_converging` pause "ends the replay like an exhausted loop." The Component row (line 94) changes only `benchmark/replay_outcome.py`. The runner calls `read_outcome` (`src/squadron/replay/runner.py:286`), which is in `replay/outcome.py`. `_decide` maps only `loop.exhausted and not loop.accepted` to EXHAUSTED (line 130). A before-round pause has `exhausted=False` (D2 sets it only at exhaustion) and status PAUSED. `phase_accepted` returns False for a non-completed loop (`src/squadron/stats/producer_units.py:193-201`), so the pause falls through to FAILED with "loop step paused; not accepted." Name `replay/outcome.py`, say how both pause positions map, and add a Test Case. Line 342 covers only the benchmark classifier.

### [CONCERN] A `loop:` threshold of `action.success` reaches `met_by_verdict`, which raises

D1 calls `LoopCondition.met_by_verdict` on `accept_if` whenever the loop sets it. That method raises `ValueError` for `ACTION_SUCCESS` (`src/squadron/pipeline/loop_config.py:28-40`). D4 (line 166) rejects `until: action.success` but not `accept_if: action.success`, and `_validate_condition_field` (`steps/loop.py:50-62`) accepts it. P4's `until` and `accept_if` are placeholders (`P4.yaml:25-26`), which validation skips, so a resolved `action.success` would surface only at the first check, after rounds have been spent. `ActionResult.verdict` can also be None, and pyright must stay clean (line 274). Reject `accept_if: action.success`, say a placeholder that resolves to it fails the step at loop entry, and guard the None verdict.

### [CONCERN] Renaming `ParentConflictBehavior` breaks four existing test modules the design does not list

Line 87 renames the type to `LoopPauseBehavior`, and line 89 merges `parent_conflict_key_errors`. Existing tests import the old name: `tests/pipeline/test_builtin_pipelines.py:23`, `tests/pipeline/test_loop_validation.py:13` (and line 415), and `tests/pipeline/test_review_revise.py:13` (and line 111). None of the Component table, Implementation Notes or Success Criteria mention test updates. Either keep the existing name (one parser and one type can serve both keys) or list the affected tests.

### [CONCERN] The unset `pipeline.document_max_lines` default breaks the obvious reader

D7 says the key has no default and is read at every design loop's entry. The existing positive-int reader, `get_positive_int_config` (`src/squadron/config/manager.py:162-164`), calls `get_typed_config(..., int)`, which raises for None (`manager.py:146-148`). An implementer who reuses it makes every P4, P45 and P456 design loop fail at entry in the default configuration. D7 should name the reader: `get_config`, where None means unset (no check, no advice), and a set value goes through `check_positive_int` (`manager.py:155-159`). The `config/manager.py` change listed at line 95 is not needed for this.

### [CONCERN] The size read handles only a missing file; other read errors are unhandled

Data Flow step 4 reads each reviewed file with `asyncio.to_thread` at the pause. The only handling named is a missing file (Test line 336: lines null, WARNING, pause recorded). A directory at the path, a permission error, or a `UnicodeDecodeError` (the read is UTF-8) is not handled, and it would propagate out of `_run_loop_rounds` after the pause decision and fail the run partway through. Name the exception types caught, with the same null-and-WARNING handling, and add a Test Case line.

### [CONCERN] After a split, the paused run has no defined continuation

D8 tells the PM to split the document (line 228). D9 (lines 242-243) sends the monitor to report and stop. Once a person splits the file, the paused run still points at the old path and the old review. The commands on offer are `sq run --resume` (revises the split file from a review of the unsplit one), `--decision accept` (stamps accept on the unsplit document's FAIL review, `src/squadron/pipeline/loop_accept.py:61`), or leaving the run paused. The design names no state for "split done." State what the paused run becomes, for example that work continues on new runs for each part, and whether resuming after a split is wrong.

### [CONCERN] `convergence.reviews` duplicates the run's existing `reviews`, and the design exceeds the maintenance guidance

The architecture asks for "lighter-weight" maintenance slices, sized by process cost (`900-arch.maintenance-and-refactoring.md`, Guidelines, lines 38 and 41). The design is 364 lines with nine decisions, about 20 files across 12 modules, a new public kind, a new JSON object, a config key, a monitor branch in two files, docs and a CHANGELOG. Cuts that keep the rule, placement, state fields, resume and monitor branch:
1. `convergence.reviews` (D5) duplicates the top-level `reviews` that `run_outcome()` already returns for every run (`src/squadron/pipeline/run_outcome.py:72`, built by `_reviews` at lines 81-94, with round, verdict and path). Add the fail and concern counts there, or store only the two compared reviews in the pause record. That removes the walk extraction, the `_reviews` refactor and Test line 334.
2. Split the work between the state record and the output: `split_advised` can be derived from `documents` and `max_lines` where it is printed or read.
3. Renaming `ParentConflictBehavior` and merging the validators touches slice 438's code and four test modules (see the rename finding) for readability. A shared parser with a second constant is enough.
4. Data Flow (lines 100-106), "Included" (lines 46-55) and the Component table say the same things. Patterns and Conventions (lines 247-249) repeats the constant rule. Keep one of each.
5. Edge-case prose such as the WARNING rules in D1 (line 125) and D7 (line 212) should shrink to one sentence each, since the Test Cases carry them.

### [CONCERN] The pipeline layer builds CLI command lines

The row for `pipeline/convergence.py` (line 86) includes "the message text", and D8 (line 221) puts the `sq run --resume` and `--decision accept` lines (lines 230-231) in it. The existing layer split keeps command lines in the CLI: `_print_parent_conflict` (`src/squadron/cli/commands/run.py:815-820`) prints "Answer with:", and the pipeline module builds only the question text (`src/squadron/pipeline/parent_conflict.py:83-99`). Have `convergence.py` return counts and document facts, and have `cli/commands/run.py` print the command lines.

### [NOTE] UNKNOWN reviews: the WARNING rule and its test disagree

D1 logs a WARNING only when a review has `fail + concern == 0` (line 125). Test line 328 requires a WARNING for any UNKNOWN verdict in the pair. The parser can leave a verdict UNKNOWN while findings exist on the score-decides path (`src/squadron/review/parsers.py:1028-1031`), so an UNKNOWN review can have comparable counts. Decide whether UNKNOWN is comparable, and make line 125 and line 328 say the same thing.

### [NOTE] The rejected three-review alternative relies on a default that users override

"`max-revisions` defaults to 2, so a loop has at most three reviews" holds only at the default. `-p max-revisions=3` is a documented form (`CHANGELOG.md:626`, `docs/PIPELINES.md:54`), which gives four reviews. The claim that a three-review rule "could only fire at exhaustion" is also false at 3. The two-review decision stands; the stated reason does not.

### [NOTE] "A fresh loop has at most one review at round 1" is not true after an earlier reviewed step

`prior_outputs` holds every earlier review of the run (`src/squadron/pipeline/executor.py:636`). A tasks loop after a design loop (P45) starts with the design's review in scope. D1 then returns None on the file mismatch (Test line 320), which is correct, but the first real comparison is delayed by a round. The design does not say so.

### [NOTE] The first comparison pairs reviews from two different models

The pre-loop review uses `first-review-model` (`src/squadron/data/pipelines/P4.yaml:11,21`), and the loop's reviews use `review-model` (`P4.yaml:34`). The motivating numbers come from that pair. The rule assumes the counts from both are comparable. Review models are out of scope (line 59), so say that the pre-loop review is included and why that is acceptable.

### [NOTE] A kill between the decision and the pause write makes the resume skip the check

The check decides to pause, but the pause is recorded only when the `StepResult` is written (`src/squadron/pipeline/state.py:660-670`). If the process dies in between, the state shows round N-1 committed and no pause. On resume, D2 skips the check at `iteration == start_iteration`, so round N runs unchecked. That is one spent round, and the sentence "the resumed round was already cleared by the check" is false for this window. Make the skip depend on the state instead: skip only when the step's latest record is a pause this resume answers (parent-conflict or not-converging). Otherwise run the check.

### [NOTE] The monitor's accept path stamps accept on a FAIL review without a person in the loop

When no finding is valid and important, the monitor runs `--decision accept`. That writes accept onto a FAIL-verdict review (`record_decision_accept`, `src/squadron/pipeline/loop_accept.py:61`; Context Forge gates on it, per the comment at `executor.py:2034`). The plan requires only that the monitor not resume with a plain retry. Accepting a failing document is a larger step than that. Confirm it is intended, or have the monitor report and stop, as the split branch does.

### [NOTE] Slice index 952 appears twice in the plan

The plan has entry 45, "(952) Review Loops Stop When They Are Not Converging" (`900-slices.maintenance-and-refactoring.md:518`), and a deferred entry 952 whose design file is named at line 539. That file does not exist. The walkthrough's `sq run P4 952` assumes the index is unique. Renumber one in the plan or note the clash.

### [NOTE] Files this design grows are far past the size guideline

Before this slice, `src/squadron/pipeline/executor.py` is 2787 lines, `cli/commands/run.py` 1730, `pipeline/state.py` 903, and `pipeline/run_outcome.py` 288. The design adds to all four, and the convergence builder will take `run_outcome.py` past 300. Technical Requirements check only `convergence.py` (line 274). Say where the new builders go, and whether the file-size guideline is waived for these files. Special Considerations names only `_run_loop_rounds`.

### [NOTE] Amoeba will read the new kind before it is updated

The kind is new and Amoeba "changes nothing in that repository" (line 64). The docs rule at line 279 says a consumer must not resume a kind it does not know. An Amoeba that does not follow that rule will resume each such pause with a plain retry, which spends the round this slice exists to stop. Note the ordering: update the consumer first, or accept the window explicitly.

### [NOTE] Blank-line trimming differs from the plan's size criterion

Plan entry 952, baseline (e), defines size as "the line count of its body, without frontmatter." D7 (line 214) also drops leading and trailing blank lines, so a padded body can count under the limit when the plan's count would not. The plan allows added criteria, not weaker ones. Drop the trimming, or state it as an addition with its reason.

### [NOTE] The pause text is unspecified for a null line count and for several documents

D8 shows one `Document:` line with an integer count. `lines` can be null (Test line 336), and `documents` can list several paths (D7, line 214). Specify the text for each case.

### [PASS] The convergence rule, its motivating numbers and its check positions match the plan and the executor

The rule at lines 117-123 matches plan baseline (b) and (d). Severity is read as the parent-conflict module reads it (`parent_conflict.py:64`), and `structured_findings` emits lowercase severities (`src/squadron/review/models.py:530`, `src/squadron/pipeline/actions/review.py:879`). The check runs before a round and at exhaustion, with the parent-conflict check first, as `_run_loop_rounds` does (`executor.py:2046-2050`, `2260-2270`).

### Run Digest

- Response length: 30192 chars
- Response is newline-free: no
- Tool calls made: 80
- Tool calls failed: 0
- Stop reason: end_turn
- Output budget: backend default
- System prompt: preset+append
- Settings sources: none
- Reasoning characters: 0
- Effort: xhigh
- Turns: 81
- Tokens — prompt / cached / cache write / completion / reasoning: 6145413 / 5873696 / 271641 / 161245 / not computed
- Duration: 718.1 s
- Cost: $0.83 (provider)
- `## Summary` located: yes
- `## Findings` located: yes
- Finding-shaped matches — whole response: 22
- Finding-shaped matches — inside fences: 0
- Finding-shaped matches — in findings section: 22
- Finding-shaped matches — surviving validation: 22
