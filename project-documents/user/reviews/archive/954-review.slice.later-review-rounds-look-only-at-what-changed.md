---
docType: review
layer: project
reviewType: slice
slice: later-review-rounds-look-only-at-what-changed
conventionsSource: none
projectRules: [general.md]
project: squadron
verdict: FAIL
verdictSource: stated
sourceDocument: project-documents/user/slices/954-slice.later-review-rounds-look-only-at-what-changed.md
aiModel: claude-haiku-5-5
aiProfile: sdk
status: complete
dateCreated: 20261214
dateUpdated: 20261214
reviewedSha: c865b05d3e16953b0f79e15cd65dda1ef85119b9
reviewedBlob: db78ab45fe2f4a7e31fabff01f007b34d3e949ce
reviewedBlobCurrent: false
parentBlob: 61118b2e28e8778c66be6c715c8aa295c100afd9
parentBlobCurrent: true
revision_number: 1
toolsGiven: [read_file, list_files, grep]
toolCallsMade: 88
injected:
  - key: input
    path: "project-documents/user/slices/954-slice.later-review-rounds-look-only-at-what-changed.md"
    chars: 38925
    sha256: ab4c25eac22966dd6c91c934150750fd6ae0ccec202dfb8241c6ac696dc3f247
    whole: true
  - key: against
    path: "project-documents/user/architecture/900-arch.maintenance-and-refactoring.md"
    chars: 2090
    sha256: c5b8ecf451d99b9ec36789cc49909c7e9bfc246f12e1d7b97ba9a3d605d2609c
    whole: true
filesRead:
  - "project-documents/ai-project-guide/project-guides/rules/sql.md"
  - "src/squadron/data/pipelines/P6.yaml"
  - "src/squadron/data/pipelines/P56.yaml"
  - "src/squadron/data/pipelines/P456.yaml"
  - "project-documents/user/architecture/900-slices.maintenance-and-refactoring.md"
  - "src/squadron/review/models.py"
  - "src/squadron/review/git_utils.py"
  - "src/squadron/review/parsers.py"
  - "src/squadron/review/addressed/screens.py"
  - "src/squadron/review/addressed/verification.py"
  - "src/squadron/review/addressed/models.py"
  - "src/squadron/pipeline/actions/findings_addressed/judge.py"
  - "src/squadron/pipeline/actions/findings_addressed/screens.py"
  - "src/squadron/pipeline/actions/review_outputs.py"
  - "src/squadron/pipeline/actions/review.py"
  - "src/squadron/pipeline/models.py"
  - "src/squadron/data/templates/code.yaml"
  - "src/squadron/review/builders/code.py"
  - "src/squadron/review/review_client.py"
  - "src/squadron/review/persistence.py"
  - "src/squadron/cli/commands/review.py"
  - "src/squadron/cli/commands/review_revise.py"
  - "src/squadron/pipeline/review_revise.py"
  - "src/squadron/pipeline/steps/review.py"
  - "src/squadron/pipeline/steps/loop.py"
  - "src/squadron/metrology/review_outcome_models.py"
  - "src/squadron/pipeline/actions/dispatch.py"
  - "src/squadron/pipeline/steps/phase.py"
  - "tests/metrology/test_review_category_sync.py"
  - "tests/review/test_builtin_code.py"
  - "src/squadron/events/builtin/revision_stamp.py"
  - "src/squadron/recipes/recipe_merge.py"
searches:
  - "grep def (resolve_slice_diff_range|run_git|location_path|location_span|compute_diff_since|screen_byte_identical|verify_outcomes|screen_exact_match|judge_residue|latest_review|_findings_block|_validate_findings_addressed_gates|_enforce_verdict|_cell|_table|diff_touches|compute_changed_lines|expand|apply_g\u2026 in ."
  - "list_files project-documents/user/**/*900-slices* in ."
  - "grep 47|round|baseline|outcome in /Users/manta/source/repos/manta/squadron/project-documents/user/architecture/900-slices.maintenance-and-refactoring.md"
  - "list_files src/squadron/data/pipelines/{P6,P56,P456}.yaml in ."
  - "grep 954|later-review|look only at what changed|changed since in /Users/manta/source/repos/manta/squadron/project-documents/user/architecture/900-slices.maintenance-and-refactoring.md"
  - "grep class ActionResult|class ActionContext|class JudgeLegResult|async def judge_residue_core|timeout|except |metadata:|prior|template|GATE =|REVIEW =|REVIEW_CHECK|round_scope|review_range_end|outside_change|carried in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep def |_enforce_verdict\\(|_resolve_rules\\(|apply_gating|open_outcomes\\(|latest_review\\(|findings=|verdict_source|stated_verdict|_ensure_recipe|NO_GATING|not_gating|finding_reviewers in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/actions/review.py"
  - "grep review (those|the changed) files|Run `git diff|git diff|diff_exclude|optional|\\{diff\\}|changed files|def |import in /Users/manta/source/repos/manta/squadron/src/squadron/review/builders/code.py"
  - "grep diff_injection|inject.*diff|diff.*inject|\"diff\" in /Users/manta/source/repos/manta/squadron/src/squadron/review"
  - "grep diff_injection|inject_diff|def _inject|diff_files|DiffInjection\\(|git_diff|diff_text in /Users/manta/source/repos/manta/squadron/src/squadron/review/review_client.py"
  - "grep def assert_reviewable_scope|def normalize_diff_spec|def extract_diff_paths|EmptyScopeError\\( in /Users/manta/source/repos/manta/squadron/src/squadron/review/git_utils.py"
  - "grep 904|diff_files|location_verified\\s*=|location_verified= in /Users/manta/source/repos/manta/squadron/src/squadron/review"
  - "grep NO_GATING_FINDINGS_LINE|No specific findings|No gating findings|## Findings|## Recipe|^from |^import |_cell\\(|_table\\( in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep from squadron\\.recipes|import squadron\\.recipes in /Users/manta/source/repos/manta/squadron/src/squadron/review"
  - "grep see the Recipe section|NO_GATING_FINDINGS_LINE|No gating findings|No specific findings in /Users/manta/source/repos/manta"
  - "grep see the Recipe section|No gating findings|No specific findings in /Users/manta/source/repos/manta/squadron"
  - "grep def |--max|--commit|--files|--json|--diff|round_scope|review_recipe|apply_gating|\\.save_|_save in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/review.py"
  - "grep P6|def _run_revise|def build_revise|revise_loop|loop_body|\"review\"|review_step in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep max-cost|max_cost|\\\"-v\\\"|\\\"--verbose\\\"|\\\"-v\\\", \\\"--verbose\\\" in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands"
  - "grep review|_KNOWN_KEYS|known_keys in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/steps/phase.py"
  - "grep def verdict_from_findings|stated_verdict\\s*=|def impose_diff_coverage|def impose_output_coverage|verdict_source\\s*=|verdict_from_findings\\(|def _worst|worst in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep recipe_merge import|from squadron\\.recipes\\.recipe_merge import|known_keys|_KNOWN_KEYS|\\.keys\\(\\) ==|set\\(payload|structured_findings\\\"\\]|Choosing the `location|Category vocabulary|code\\.yaml|P6\\.yaml|\"review_range|metadata == in /Users/manta/source/repos/manta/squadron/tests"
  - "list_files project-documents/user/reference/review-recall-results/20261122-martian/* in ."
  - "list_files /Users/manta/.config/squadron/martian-20261122/* in ."
  - "grep optional|inputs\\.|cwd.*files.*diff|earlier in /Users/manta/source/repos/manta/squadron/tests/review/test_builtin_code.py"
  - "list_files {project-documents/user/reference/review-recall-results/ANSWERS.yaml,docs/PIPELINES.md,CHANGELOG.md,src/squadron/data/templates/code.yaml,project-documents/user/reference/review-recall-results/20261122-martian/RESULTS.md} in ."
  - "grep BACKTICKED\\s*= in /Users/manta/source/repos/manta/squadron/tests/metrology/sync_helpers.py"
  - "grep metadata in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/state.py"
  - "grep findings-addressed-cycle|\"outcomes\"|add_parser|def outcomes|@.*command\\(.*outcomes|\"outcomes\" in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep \"metadata\"|\\.metadata\\b|ActionResult\\(\\s*$|ActionResult\\(success|def .*action_result|def _result_from|def _result_to in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline"
  - "grep \"action_results\"|\"outputs\"|\\\"findings\\\"|asdict\\(|from_dict|to_dict\\( in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline"
  - "grep max.cost|\\\"--verbose\\\"|\\\"-v\\\" in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/run.py"
  - "grep \"add\", \"-A\"|\\[\"add\", \"-A\"|git add|\"-A\"|stage_all|add_all|\"add\", in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline"
  - "grep reviews|project-documents in /Users/manta/source/repos/manta/squadron/.gitignore"
  - "grep prior_iteration_step_outputs|prior_outputs=|prior_outputs\\s*=|step_outputs\\s*=|iteration= in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline"
  - "grep JUDGE_TEMPLATE_NAME\\s*=|conflicts-with in /Users/manta/source/repos/manta/squadron/src/squadron/review"
  - "grep revision_number|revisionNumber|revision number in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "list_files project-documents/user/architecture/900-arch.maintenance-and-refactoring.md in ."
  - "grep class ArtifactKind|expected_artifact_kind\\s*=|expected_artifact_kind=|CODE\\s*=|\"artifact\" in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline"
  - "grep expected_kind in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/executor.py"
  - "grep def step_artifact_kind|ARTIFACT_KEY|def artifact_kind in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline"
sectionsInDocument: 39
sectionsCovered: 36
sectionsNotCovered:
  - "Technical Decisions"
  - "Implementation Details"
  - "Integration Points"
effort: xhigh
turns: 89
promptTokens: 8450430
cachedTokens: 8135194
cacheWriteTokens: 315142
completionTokens: 183766
durationSeconds: 853.7
costUsd: 1.029225
costBasis: provider
runId: run-20261215-p4-99ed27f3
squadronVersion: 0.25.14
findings:
  - id: F001
    severity: fail
    category: correctness
    summary: "The open check runs before the earlier-code move it depends on, and the call sites cannot run it"
    location: "project-documents/user/slices/954-slice.later-review-rounds-look-only-at-what-changed.md:157"
  - id: F002
    severity: fail
    category: correctness
    summary: "Carried findings pass through D1 and D5 again, so an open finding can stop gating"
    location: "project-documents/user/slices/954-slice.later-review-rounds-look-only-at-what-changed.md:203"
  - id: F003
    severity: fail
    category: correctness
    summary: "Each round's range contains the previous round's own review file, so no-change rounds reach the reviewer and the judge"
    location: "src/squadron/review/git_utils.py:662-683"
  - id: F004
    severity: concern
    category: correctness
    summary: "The `carried-from` round number comes from a stamp that never applies to code reviews"
    location: "src/squadron/events/builtin/revision_stamp.py:100-107"
  - id: F005
    severity: concern
    category: correctness
    summary: "Carried findings in a recipe review leave `finding_reviewers` short and break the result mapping"
    location: "src/squadron/pipeline/actions/review.py:924-934"
  - id: F006
    severity: concern
    category: correctness
    summary: "The terminal prints \"No specific findings.\" when every finding moved out"
    location: "src/squadron/cli/commands/review.py:228-255"
  - id: F007
    severity: concern
    category: correctness
    summary: "`stated_verdict` records nothing when the rule lowers the verdict"
    location: "project-documents/user/slices/954-slice.later-review-rounds-look-only-at-what-changed.md:161"
  - id: F008
    severity: concern
    category: correctness
    summary: "A finding whose line count could not be taken is not kept gating, against plan baseline (a)"
    location: "project-documents/user/slices/954-slice.later-review-rounds-look-only-at-what-changed.md:139-142"
    conflictsWith: "project-documents/user/architecture/900-slices.maintenance-and-refactoring.md"
  - id: F009
    severity: concern
    category: correctness
    summary: "The round instruction tells the reviewer to run `git diff`, which its tools do not allow"
    location: "src/squadron/data/templates/code.yaml:77"
  - id: F010
    severity: concern
    category: error-handling-observability
    summary: "A round with no reviewer call leaves no artifact, and `--max` exits 1 without one"
    location: "src/squadron/cli/commands/review_revise.py:159-160"
  - id: F011
    severity: concern
    category: error-handling-observability
    summary: "No timeout or hang handling for the judge call or the later-round reviewer call"
    location: "project-documents/user/slices/954-slice.later-review-rounds-look-only-at-what-changed.md:237"
  - id: F012
    severity: concern
    category: correctness
    summary: "The design does not say which map holds the earlier review"
    location: "project-documents/user/slices/954-slice.later-review-rounds-look-only-at-what-changed.md:181"
  - id: F013
    severity: concern
    category: correctness
    summary: "Walkthrough 2 plants a defect in a way `--max` refuses"
    location: "project-documents/user/slices/954-slice.later-review-rounds-look-only-at-what-changed.md:383"
  - id: F014
    severity: concern
    category: other
    summary: "The design is far heavier than a maintenance slice needs; cut candidates named"
    location: "project-documents/user/slices/954-slice.later-review-rounds-look-only-at-what-changed.md"
    conflictsWith: "project-documents/user/architecture/900-arch.maintenance-and-refactoring.md"
  - id: F015
    severity: note
    category: correctness
    summary: "A changed file with no hunk has no entry in the changed-line ranges and is read as untouched"
    location: "project-documents/user/slices/954-slice.later-review-rounds-look-only-at-what-changed.md:142"
  - id: F016
    severity: note
    category: correctness
    summary: "`carried-from:` needs the tag-fusion regex and the strip step, not only a reader"
    location: "project-documents/user/slices/954-slice.later-review-rounds-look-only-at-what-changed.md:104"
  - id: F017
    severity: note
    category: architectural-decay
    summary: "The verdict rule restates `verdict_from_findings`"
    location: "project-documents/user/slices/954-slice.later-review-rounds-look-only-at-what-changed.md:161"
  - id: F018
    severity: note
    category: correctness
    summary: "The exact-match screen does not say which new finding to drop"
    location: "project-documents/user/slices/954-slice.later-review-rounds-look-only-at-what-changed.md:220"
  - id: F019
    severity: note
    category: other
    summary: "D9's recall counts moved findings as raised, so the gating effect of change 1 is recorded but not decided"
    location: "project-documents/user/slices/954-slice.later-review-rounds-look-only-at-what-changed.md:275-277"
  - id: F020
    severity: note
    category: architectural-decay
    summary: "Files the design adds to are already past the size guideline"
    location: "project-documents/user/slices/954-slice.later-review-rounds-look-only-at-what-changed.md:103"
  - id: F021
    severity: note
    category: other
    summary: "The old-build question on the outcome record is answerable from the code"
    location: "project-documents/user/slices/954-slice.later-review-rounds-look-only-at-what-changed.md:320"
---

# Review: slice — slice 954

**Verdict:** FAIL
**Model:** claude-haiku-5-5

## Findings

### [FAIL] The open check runs before the earlier-code move it depends on, and the call sites cannot run it

Line 157 says `apply_gating_scope` is called once, "on the final `ReviewResult`." Line 203 puts the `earlier-code` move (D5) in that call. D6 needs that move first. A `moved` finding closes only when its successor is "among the new gating findings" (lines 233–234), and line 425 requires a successor moved as `earlier-code` to leave the earlier finding open. If the open check runs first, a finding closes while its successor is outside the gate, so a real defect stops gating. Line 239 says undecided findings must stay open.
The call sites also conflict. Lines 107 and 199 put `review_rounds` before `_resolve_rules` (`src/squadron/pipeline/actions/review.py:338`). The open check needs the reviewer's new findings, and the reviewer call is at `review.py:603`. Line 107 gives `review_rounds` both range resolution and the open check, which one call site cannot do. State the order: resolve the range; run the reviewer; apply D5 to new findings; run the open check; compose carried findings; apply D1 and the verdict rule to the composed result; save.

### [FAIL] Carried findings pass through D1 and D5 again, so an open finding can stop gating

`apply_gating_scope` runs on the final result, which includes carried findings (line 244). D5 is worded for "a new finding" (line 203), and the design gives carried findings no exemption. A carried finding is open because the last revise did not fix it, and its code is often outside the last round's lines, so D5 would mark it `earlier-code` and stop it gating. D1 has the same effect: a carried finding keeps the line first cited (line 244), so after an edit shifts lines it can fall outside the changed lines and be marked `pre-existing`. The verdict then passes with the finding still open, which line 239 forbids. State that D1 and D5 do not re-classify carried findings, whose status comes from the open check, and say what a carried location means after the lines move.

### [FAIL] Each round's range contains the previous round's own review file, so no-change rounds reach the reviewer and the judge

`resolve_slice_diff_range` takes the range end when a review starts (`git_utils.py:697-753`, snapshot at 750–752). The review file is written after the reviewer call (`review.py:671`). The next range end comes from `_snapshot_working_tree`, which runs `git add -A` with no pathspec and honours `.gitignore`. `.gitignore` does not exclude `project-documents/`. So the round range (lines 196–198) always lists the previous round's `project-documents/user/reviews/*.md`, even when the revise changed no code. Three things follow that the design does not handle:
- (a) The no-changed-file path (line 200; test line 420) is unreachable in P6.
- (b) `compute_diff_since` (line 218) sees the file, so the judge runs every round. The "one judge call" cost in line 51 does not hold.
- (c) The reviewer's `*.md` exclusion (`code.yaml:102-103`) leaves no files, so the #265 fallback (`review_client.py:219-232`) sends the unfiltered round diff, which is the previous review. Its findings fall in lines the round adds (line 203), so they gate and can keep the loop going.
Exclude the reviews directory from round and open-check measurement, and add a test with a no-code-change round in a loop.

### [CONCERN] The `carried-from` round number comes from a stamp that never applies to code reviews

D7 defines `carried-from` as the `revision_number` of the review that first raised the finding (line 244). Walkthrough 2 (line 383) and the integration criterion (line 367) expect `revision_number: 1` in a code review file. `RevisionStampAction` stamps only a dispatch with an expected artifact kind, from iteration 1 (lines 100–107). The kinds are `DESIGN` and `TASKS` only (`src/squadron/pipeline/steps/phase.py:16-20`). `step_artifact_kind` returns None for a dispatch without `artifact:` (`steps/dispatch.py:185-195`), and P6's revise dispatch has none (`P6.yaml:41`). No review writer sets `revision_number`, so for code reviews the value does not exist. Use `context.iteration` (`pipeline/models.py:126`) and state where the review file records it.

### [CONCERN] Carried findings in a recipe review leave `finding_reviewers` short and break the result mapping

`RecipeReviewInfo.finding_reviewers` has one entry per finding (line 158). `_finding_dicts` zips findings with it using `zip(..., strict=True)`. D7 adds carried findings to `ReviewResult.findings` (line 244), but nothing says they bring their reviewers. Their reviewers are in the earlier result's finding dicts (`FINDING_REVIEWERS`, same function). P6's code review is the `haiku-line-pass` recipe (`P6.yaml:14`), so the first later round would raise `ValueError` in `_part_result`. Line 158 covers removal only. Say carried findings carry their reviewers into `finding_reviewers`, and add a test for a recipe later round with a carried finding.

### [CONCERN] The terminal prints "No specific findings." when every finding moved out

`_display_terminal` prints "No specific findings." when `result.findings` is empty and the review is neither degraded nor UNKNOWN (line 254). The design's CLI wiring says only "print the table" (line 113). The all-moved test (line 412) covers the saved file only. A single-model review whose findings all move would print the false clean line that D2 fixes in the file. Name the terminal branch in D2 and add a test for it.

### [CONCERN] `stated_verdict` records nothing when the rule lowers the verdict

Line 161 says the rule does not write `stated_verdict` and that it "keeps its #408 meaning, the reviewer's verdict when squadron raised it." #408 only raises a verdict (`src/squadron/review/parsers.py:1082-1097`), and the field is documented as "kept only when squadron raised it to the worst finding's level" (`src/squadron/review/models.py:244-246`). The rule lowers the verdict. After a FAIL is moved and the verdict drops to PASS, the artifact reads PASS, `verdictSource` DERIVED and `statedVerdict` null. The reviewer's FAIL then appears nowhere, since raw output is saved only for degraded reviews (`persistence.py:833`). Test line 408 pins the null. Either record the reviewer's verdict on lowering and change the field's contract, or name the loss and document it.

### [CONCERN] A finding whose line count could not be taken is not kept gating, against plan baseline (a)

D1 keeps a finding gating when `location_verified` is false (line 139). The parser sets the field to None, not false, for a line citation whose line count could not be taken (`src/squadron/review/parsers.py:479-490`, "Location left unverified"). Such a finding passes the checks and can be moved when its span is outside the changed lines (line 141). Plan entry 47 baseline (a) says "a finding with no verifiable location keeps gating." Gate on `location_verified is not True`. The `ReviewFinding.location_verified` docstring (`src/squadron/review/models.py:104-108`) says the field is "Written, never read," which D1 makes untrue. Update it in the same change.

### [CONCERN] The round instruction tells the reviewer to run `git diff`, which its tools do not allow

Line 207 says "Run `git diff {diff}` to see what the last revision changed." The code template grants only `read_file`, `list_files` and `grep` (`code.yaml:77`). The diff reaches the model by injection (`src/squadron/review/review_client.py:727-733`). The no-tools member of the `haiku-line-pass` recipe has no shell (`P6.yaml:8-9`), so for that member the command cannot run. Say the diff is in the prompt under the diff block, and drop the command. The builder sentence D5 replaces (`src/squadron/review/builders/code.py:91-97`) has the same defect.

### [CONCERN] A round with no reviewer call leaves no artifact, and `--max` exits 1 without one

Lines 199–200 and test line 420 say a round with no changed file makes no reviewer call and the step "succeeds," with the verdict from the earlier findings. Nothing says what file is written. A round with no code change is common in normal use. `outcome_of` returns exit 1 with "the final review was not saved" when the final review has no review-file output (`review_revise.py:159-160`). So a `sq review code --max` loop that ends on such a round exits 1. State that this round still saves a review file with the carried findings, the Earlier findings table and the verdict, and what its raw output and usage record say.

### [CONCERN] No timeout or hang handling for the judge call or the later-round reviewer call

The design lists failures for git (line 218), the judge's failure and missing status line (line 237), and a provider error (test line 426). It names no time bound for the new judge call, which now sits on the code revise loop's path, and no outcome for a call that never returns. `judge_residue_core` catches `Exception` (`src/squadron/review/addressed/judge.py:125`), which covers raised errors, not hangs. The `git rev-parse` that stamps `review_range_end` (line 197) has no stated failure either. State whether the transport's timeout applies, what the review does when it fires (judge failed; residue open; WARNING), and what a failed stamp does.

### [CONCERN] The design does not say which map holds the earlier review

Line 181 finds the earlier review with `latest_review` "over the prior outputs." `latest_review` takes a sequence and returns the last REVIEW in it (`src/squadron/pipeline/actions/review_outputs.py:64-69`). The design does not say which list: `prior_outputs`, or `prior_iteration_step_outputs`. The second is the empty sentinel at iteration 1 (`src/squadron/pipeline/models.py:126-134`), so iteration 1 must read the implement step's review from `prior_outputs`, and later iterations need the previous iteration's map. The existing gate reads its earlier review by step name from `prior_iteration_step_outputs` (`src/squadron/pipeline/actions/findings_addressed/policy.py:130`). "Used the same template" needs `metadata["template"]`, which `_part_result` writes (`review.py:907`). Name the source at each iteration and the key.

### [CONCERN] Walkthrough 2 plants a defect in a way `--max` refuses

Walkthrough 2 starts "on a slice branch with a planted defect." `--max` refuses to start on a dirty tree before any review (`src/squadron/cli/commands/review_revise.py:330-331`, "working tree is not clean"). An operator who plants the defect by editing a file gets exit 1. Say the defect is committed on the slice branch before the run.

### [CONCERN] The design is far heavier than a maintenance slice needs; cut candidates named

The architecture asks for a "lighter-weight" design given the maintenance nature (Guidelines). This design has ten decisions, five new modules, two moved helpers, changes to about eighteen existing files (component table, lines 96–115), a 36-line test list, a success-criteria list (lines 335–368) that restates it, a four-step walkthrough, and effort 4/5 (line 51). Cut or defer, in order of weight:
1. The "Carried findings" table in `sq stats outcomes` (line 256). Excluding carried records from the existing tables prevents double counting. The separate table is not needed to measure the slice.
2. The "Earlier findings" table with result, decided-by and note columns (line 245). The `carried-from:` tag (line 244) and the summary line meet plan baseline (d). The decisions can go to the WARNING log.
3. The success-criteria list, which repeats decisions and test lines. Keep one list.
4. D9's decision history paragraph (line 263). It belongs in RESULTS.md or the CHANGELOG.
5. Ownership of the fenced earlier-findings block: `review/rounds/earlier.py` (line 100) and `review/builders/code.py` (line 105) both name it. Keep one.
D3's CLI wiring (line 172) is a candidate, but plan entry 47 leaves it to the design. The D9 measurement stays, since plan entry 47 and the ruling require it.

### [NOTE] A changed file with no hunk has no entry in the changed-line ranges and is read as untouched

Pure renames, mode-only changes and binary changes appear in `git diff -U0` with no hunk header. Rule 2 (line 142) moves a finding whose file "has no entry in the changed-line ranges," so a finding on a file whose mode or binary content changed is read as pre-existing. Decide that a diff path with no hunk keeps gating, or record it as an explicit empty entry, and add a pure-rename line to the test list.

### [NOTE] `carried-from:` needs the tag-fusion regex and the strip step, not only a reader

Line 104 says the parser reads `carried-from:` "as it reads `conflicts-with:`." The parser also lists `conflicts-with:` in its tag-fusion regex (`src/squadron/review/parsers.py:563`, which splits tags fused to prose) and strips the tag from the description (`parsers.py:874`). Add `carried-from:` to both, or the line leaks into the description and fused tags are missed. The parse-back test at line 431 would catch the leak.

### [NOTE] The verdict rule restates `verdict_from_findings`

The rule at line 161 ("the level of the worst remaining CONCERN or FAIL finding, or PASS") is `verdict_from_findings` (`src/squadron/review/parsers.py:150-167`). The recipe merge already calls it (`src/squadron/recipes/recipe_merge.py:136`). Name the function and reuse it.

### [NOTE] The exact-match screen does not say which new finding to drop

`screen_exact_match` (`src/squadron/pipeline/actions/findings_addressed/screens.py:133-161`) returns outcomes and residue only. Line 220 says the matching new finding is "dropped as a repeat," but nothing returned names it. Either add the mapping to the design or name a separate key for the drop.

### [NOTE] D9's recall counts moved findings as raised, so the gating effect of change 1 is recorded but not decided

Public-set recall includes `outside_change` (line 275), so a real defect that change 1 moves out of the gate still counts as recalled. The rule therefore measures whether the reviewer raises more, not whether the loop gates on more. The record of moved findings (line 278) covers the gating loss but is not part of the rule. The ruling fixes the rule, so this is a note. RESULTS should say which count each figure reports.

### [NOTE] Files the design adds to are already past the size guideline

`review/persistence.py` is over 830 lines and `pipeline/actions/review.py` is over 980, against a guideline of about 300. The design adds the outside table, the earlier table, the carried line and a new branch to persistence (line 103), and new calls in the review action (line 108). Put the table writers in `review/table_cells.py` or the new `review/rounds/` package.

### [NOTE] The old-build question on the outcome record is answerable from the code

`OutcomeFinding` is a pydantic `BaseModel` (`src/squadron/metrology/review_outcome_models.py:39`), and pydantic v2 ignores unknown fields by default, so an older build reads the record and drops `carried`. It does not skip the record. Check the store envelope (`review_outcome_store.py`) for `extra="forbid"`, then state the result here rather than defer it to the task.

### Run Digest

- Response length: 32840 chars
- Response is newline-free: no
- Tool calls made: 88
- Tool calls failed: 0
- Stop reason: end_turn
- Output budget: backend default
- System prompt: preset+append
- Settings sources: none
- Reasoning characters: 0
- Effort: xhigh
- Turns: 89
- Tokens — prompt / cached / cache write / completion / reasoning: 8450430 / 8135194 / 315142 / 183766 / not computed
- Duration: 853.7 s
- Cost: $1.03 (provider)
- `## Summary` located: yes
- `## Findings` located: yes
- Finding-shaped matches — whole response: 21
- Finding-shaped matches — inside fences: 0
- Finding-shaped matches — in findings section: 21
- Finding-shaped matches — surviving validation: 21
