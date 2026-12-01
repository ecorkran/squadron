---
docType: review
layer: project
reviewType: slice
slice: design-approval-gate-no-task-file-commit-until-the-project-manager-approves-the-design
targetKind: slice
rulesSource: project
projectRules: []
project: squadron
verdict: CONCERNS
verdictSource: derived
sourceDocument: project-documents/user/slices/952-slice.design-approval-gate-no-task-file-commit-until-the-project-manager-approves-the-design.md
aiModel: haiku-xhigh-x2
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20261130
dateUpdated: 20261130
reviewedSha: 3b78f655847d29ed8be50c815fe73b235902e921
reviewedBlob: d067cd80930567ce191af135ac41e46c9407128b
reviewedBlobCurrent: false
parentBlob: 6bad5e8fb4e532fdd0cecfa0dcc0a41af4a23ae8
parentBlobCurrent: true
injected:
  - key: input
    path: "project-documents/user/slices/952-slice.design-approval-gate-no-task-file-commit-until-the-project-manager-approves-the-design.md"
    chars: 14688
    sha256: 04009563cdcc74f609a1b9b1d94802ef5d3acf81e37ff41ead33668ca16fce99
    whole: true
  - key: against
    path: "project-documents/user/architecture/900-arch.maintenance-and-refactoring.md"
    chars: 2090
    sha256: c5b8ecf451d99b9ec36789cc49909c7e9bfc246f12e1d7b97ba9a3d605d2609c
    whole: true
filesRead:
  - "src/squadron/events/builtin/review_verdict_gate.py"
  - "src/squadron/events/contexts.py"
  - "src/squadron/events/manifest.py"
  - "src/squadron/documents/frontmatter.py"
  - "src/squadron/pipeline/actions/commit.py"
  - "src/squadron/review/git_utils.py"
  - "src/squadron/cli/commands/setup_install.py"
  - "src/squadron/review/task_gate_files.py"
  - "src/squadron/review/persistence.py"
  - "src/squadron/events/builtin/document_scope.py"
  - "src/squadron/documents/schema.py"
  - "tests/events/test_manifest.py"
  - "tests/cli/commands/test_events.py"
  - "project-documents/user/architecture/900-slices.maintenance-and-refactoring.md"
  - "src/squadron/cli/commands/events.py"
  - "src/squadron/events/builtin/frontmatter_gate.py"
  - "src/squadron/events/dispatcher.py"
  - "src/squadron/events/builtin/__init__.py"
  - "tests/events/builtin/test_review_verdict_gate.py"
  - "tests/docs/test_pr_doc_examples.py"
  - "src/squadron/pipeline/actions/dispatch_io.py"
  - "src/squadron/events/builtin/usage_stamp.py"
  - "CHANGELOG.md"
  - "src/squadron/data/pipelines/P45.yaml"
searches:
  - "list_files squadron/events/**/*.py in /Users/manta/source/repos/manta/squadron"
  - "grep DEFAULT_BINDINGS|class ReviewVerdictGateAction|class FrontmatterGate|is_under_cf_document_root|asyncio\\.to_thread in /Users/manta/source/repos/manta/squadron/squadron"
  - "grep def run_git|SLICES_DIR\\s*=|def split_document|def update_frontmatter|class DocType|TASKS\\s*= in /Users/manta/source/repos/manta/squadron/squadron"
  - "list_files **/events/**/*.py in /Users/manta/source/repos/manta/squadron"
  - "list_files **/documents/frontmatter.py in /Users/manta/source/repos/manta/squadron"
  - "list_files project-documents/user/slices/*.md in /Users/manta/source/repos/manta/squadron"
  - "grep DEFAULT_BINDINGS|class ReviewVerdictGateAction|is_under_cf_document_root|asyncio\\.to_thread|def run_git|SLICES_DIR\\s*=|def split_document|def update_frontmatter|class DocType in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep no-verify|pre-commit|commit\\.hook|hooks/|events fire in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep def resolve_slice_info|def find_design|lldReference|\\blld:|review: none|docType.*tasks|DocType\\.TASKS in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep lldReference in /Users/manta/source/repos/manta/squadron/project-documents"
  - "grep Creating the standing fixes slice|^review: none in /Users/manta/source/repos/manta/squadron"
  - "grep review: none|review:\\s*none in /Users/manta/source/repos/manta/squadron/project-documents/ai-project-guide"
  - "grep DEFAULT_BINDINGS|review-verdict-gate|design-approval|events list|len\\(.*bindings|\"disabled\" in /Users/manta/source/repos/manta/squadron/tests"
  - "list_files project-documents/user/slices/{264,265,381,914,916,917,918,919,921,922,923,926,901,905}-slice.*.md in /Users/manta/source/repos/manta/squadron"
  - "grep timeout|TimeoutError|except |raise |failed|success=False|fail_open|fail-open|def fire in /Users/manta/source/repos/manta/squadron/src/squadron/events/dispatcher.py"
  - "grep from squadron\\.review|import squadron\\.review|from squadron\\.events in /Users/manta/source/repos/manta/squadron/src/squadron/documents"
  - "grep COMMANDS\\.md|command.surface|parity|registered_commands|add_typer|app\\.command|add_command in /Users/manta/source/repos/manta/squadron"
  - "grep events\\.timeout_seconds in /Users/manta/source/repos/manta/squadron"
  - "grep COMMANDS\\.md|EVENTS\\.md|PIPELINES\\.md|registered_commands|get_command\\(|registered_groups|typer\\.main|\\\"uninstall-commands\\\"|_commit in /Users/manta/source/repos/manta/squadron/tests"
  - "grep CommitContext\\(|staged_paths|\"fire\", \"commit\"|fire\\(.*commit|events_app, \\[\\\"fire\\\", \\\"commit\\\" in /Users/manta/source/repos/manta/squadron/tests"
  - "grep \\bP456\\b|\\bP45\\b|\\bP4\\b|\\bP5\\b in /Users/manta/source/repos/manta/squadron/docs"
  - "grep 952|design-approval|design approval in /Users/manta/source/repos/manta/squadron/project-documents/user/architecture"
  - "grep core\\.hooksPath|githooks in /Users/manta/source/repos/manta/squadron"
  - "grep ^status:|^review:|^dateApproved: in /Users/manta/source/repos/manta/squadron/project-documents/user/slices"
  - "grep ^lld:|^lldReference:|^turns:|^promptTokens: in /Users/manta/source/repos/manta/squadron/project-documents/user"
  - "grep to_thread|asyncio in /Users/manta/source/repos/manta/squadron/project-documents/user/reviews"
  - "grep turns|promptTokens in /Users/manta/source/repos/manta/squadron/project-documents/user/slices/951-slice.implement-dispatch-context-ceiling-rotate-the-session-before-the-window-fills.md"
  - "grep interface parity|parity in /Users/manta/source/repos/manta/squadron"
  - "grep interface parity in /Users/manta/source/repos/manta/squadron/project-documents/ai-project-guide"
  - "grep pre-commit|--resume in /Users/manta/source/repos/manta/squadron/project-documents/user/slices/172-slice.sq-validate-docs-mechanical-frontmatter-enforcement.md"
  - "grep --resume in /Users/manta/source/repos/manta/squadron/docs/PIPELINES.md"
  - "grep (?i)(failed|fails).{0,120}resume|resume.{0,120}(failed|fails) in /Users/manta/source/repos/manta/squadron/docs/PIPELINES.md"
  - "grep events fire commit in /Users/manta/source/repos/manta/squadron/project-documents/user/slices/173-slice.user-definable-actions-on-supported-events.md"
  - "grep def squash|\"squash\"|squash_planning|PLANNING.*squash|squash.*planning in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep approve|dateApproved|design approval in /Users/manta/source/repos/manta/squadron/docs/EVENTS.md"
  - "list_files project-documents/user/tasks/*.md in /Users/manta/source/repos/manta/squadron"
  - "list_files project-documents/user/tasks/951-tasks.implement-dispatch-context-ceiling-rotate-the-session-before-the-window-fills.md in /Users/manta/source/repos/manta/squadron"
  - "list_files project-documents/user/slices/{344,100,161,305,306,344}-*.md in /Users/manta/source/repos/manta/squadron"
  - "grep class CommitContext|def is_under_cf_document_root|def split_document|def update_frontmatter|class DocType|^SLICES_DIR|def run_git|DEFAULT_BINDINGS|class ReviewVerdictGateAction|def resolve_slice_info in /Users/manta/source/repos/manta/squadron/squadron"
  - "grep no-verify|--no-verify in /Users/manta/source/repos/manta/squadron/squadron"
  - "list_files squadron/events/**/*.py in /Users/manta/source/repos/manta/squadron"
  - "list_files project-documents/user/architecture/900* in /Users/manta/source/repos/manta/squadron"
  - "list_files **/contexts.py in /Users/manta/source/repos/manta/squadron"
  - "list_files **/review_verdict*.py in /Users/manta/source/repos/manta/squadron"
  - "list_files project-documents/user/slices/*.md in /Users/manta/source/repos/manta/squadron"
  - "grep class CommitContext|def is_under_cf_document_root|def split_document|def update_frontmatter|class DocType|^SLICES_DIR|def run_git|DEFAULT_BINDINGS|class ReviewVerdictGateAction|def resolve_slice_info in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep no-verify in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "list_files src/squadron/events/**/*.py in /Users/manta/source/repos/manta/squadron"
  - "list_files src/squadron/cli/commands/*.py in /Users/manta/source/repos/manta/squadron"
  - "list_files src/squadron/pipeline/actions/commit*.py in /Users/manta/source/repos/manta/squadron"
  - "grep ^from squadron\\.|^import squadron\\.|^\\s+from squadron\\.review in /Users/manta/source/repos/manta/squadron/src/squadron/documents"
  - "grep from squadron\\.documents|import squadron\\.documents in /Users/manta/source/repos/manta/squadron/src/squadron/review"
  - "grep layer|importlinter|import-linter|forbidden|must not import|may not import in /Users/manta/source/repos/manta/squadron"
  - "grep review-verdict-gate|DEFAULT_BINDINGS|frontmatter-gate|design-approval|disabled in /Users/manta/source/repos/manta/squadron/tests"
  - "grep layer|dependency direction|depends on|may import|must not|import direction in /Users/manta/source/repos/manta/squadron/.claude"
  - "grep EVENTS\\.md|PIPELINES\\.md|COMMANDS\\.md|CHANGELOG in /Users/manta/source/repos/manta/squadron/tests"
  - "grep task_gate|tasks_gate|docType.*tasks|\"tasks\" in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep ^(lld|lldReference|dateApproved|review): in /Users/manta/source/repos/manta/squadron/project-documents/user/tasks"
  - "list_files project-documents/user/tasks/*.md in /Users/manta/source/repos/manta/squadron"
  - "grep review: none|Creating the standing fixes slice|standing fixes in /Users/manta/source/repos/manta/squadron"
  - "grep turns:|promptTokens:|^lld|^lldReference in /Users/manta/source/repos/manta/squadron/project-documents/user"
  - "grep 933|to_thread in /Users/manta/source/repos/manta/squadron/CHANGELOG.md"
  - "grep ^(turns|promptTokens|review|status|docType|lld|lldReference): in /Users/manta/source/repos/manta/squadron/project-documents/user/slices/951-slice.implement-dispatch-context-ceiling-rotate-the-session-before-the-window-fills.md"
  - "grep 952|design approval|design-approval in /Users/manta/source/repos/manta/squadron/project-documents/user/architecture/900-slices.maintenance-and-refactoring.md"
  - "grep \\bP45\\b|\\bP456\\b|\\bP4\\b|\\bP5\\b|name: P4|name: P5 in /Users/manta/source/repos/manta/squadron"
  - "list_files src/squadron/data/pipelines/*.yaml in /Users/manta/source/repos/manta/squadron"
  - "grep render_frontmatter_block|update_frontmatter\\(|write_new_file\\( in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep timeout_seconds in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep approve in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "list_files docs/*.md in /Users/manta/source/repos/manta/squadron"
  - "grep add_typer|app.command|register in /Users/manta/source/repos/manta/squadron/src/squadron/cli/app.py"
  - "grep built-in|disabled|def fire|def list|exit|Exit\\(|typer.Exit in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/events.py"
  - "grep built-in|Built-in|disable|DEFAULT|review-verdict|frontmatter-gate in /Users/manta/source/repos/manta/squadron/docs/EVENTS.md"
  - "list_files project-documents/user/slices/[0-1]*-slice.*.md in /Users/manta/source/repos/manta/squadron"
  - "list_files project-documents/user/slices/[2]*-slice.*.md in /Users/manta/source/repos/manta/squadron"
  - "list_files project-documents/user/slices/[3-8]*-slice.*.md in /Users/manta/source/repos/manta/squadron"
  - "list_files project-documents/user/slices/9*-slice.*.md in /Users/manta/source/repos/manta/squadron"
  - "grep to_thread in /Users/manta/source/repos/manta/squadron/project-documents/user"
  - "list_files project-documents/user/tasks/1*.md in /Users/manta/source/repos/manta/squadron"
  - "list_files project-documents/user/tasks/[2-3]*.md in /Users/manta/source/repos/manta/squadron"
  - "list_files project-documents/user/tasks/[4-9]*.md in /Users/manta/source/repos/manta/squadron"
  - "grep ^lldReference: in /Users/manta/source/repos/manta/squadron/project-documents/user/tasks"
  - "grep ^lld: in /Users/manta/source/repos/manta/squadron/project-documents/user/tasks"
  - "grep CommitContext\\(|run_event\\(|events fire|\"fire\", \"commit\"|\\\"commit\\\"\\]|EventType.COMMIT in /Users/manta/source/repos/manta/squadron/tests"
  - "grep docType: tasks|docType: \\\"tasks\\\"|lldReference|lld: in /Users/manta/source/repos/manta/squadron/tests"
  - "list_files project-documents/user/events.yaml in /Users/manta/source/repos/manta/squadron"
  - "grep parity|slash command|every .*command in /Users/manta/source/repos/manta/squadron/.claude"
  - "grep write_step_files\\(|_write\\(|\\.artifact\\b|artifact_kind|ArtifactKind.DESIGN in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/actions"
  - "grep ^from|^import in /Users/manta/source/repos/manta/squadron/src/squadron/review/__init__.py"
turns: 129
promptTokens: 4872518
cachedTokens: 4474903
cacheWriteTokens: 397523
completionTokens: 256156
durationSeconds: 1126.6
costUsd: 0.936057
squadronVersion: 0.24.46
findings:
  - id: F001
    severity: concern
    category: sequence
    summary: "A failed or killed `sq approve` leaves an approval no commit records, and the retry reports success"
    location: "project-documents/user/slices/952-slice.design-approval-gate-no-task-file-commit-until-the-project-manager-approves-the-design.md:79"
  - id: F002
    severity: concern
    category: migration
    summary: "A new task part for an existing unapproved slice is refused, and D5 does not say so"
    location: "project-documents/user/slices/952-slice.design-approval-gate-no-task-file-commit-until-the-project-manager-approves-the-design.md:104"
  - id: F003
    severity: concern
    category: scope
    summary: "`review: none` exempts any review-exempt slice, not only the standing container"
    location: "project-documents/user/slices/952-slice.design-approval-gate-no-task-file-commit-until-the-project-manager-approves-the-design.md:106"
  - id: F004
    severity: concern
    category: dependency
    summary: "`design_approval.py` in `documents/` imports `review/`, which inverts the package direction"
    location: "project-documents/user/slices/952-slice.design-approval-gate-no-task-file-commit-until-the-project-manager-approves-the-design.md:49"
  - id: F005
    severity: concern
    category: integration
    summary: "`sq approve` commits on whatever branch is checked out, not the integration target"
    location: "project-documents/user/slices/952-slice.design-approval-gate-no-task-file-commit-until-the-project-manager-approves-the-design.md:68"
  - id: F006
    severity: concern
    category: operator-walk
    summary: "Verification Walkthrough step 3 cannot run as written"
    location: "project-documents/user/slices/952-slice.design-approval-gate-no-task-file-commit-until-the-project-manager-approves-the-design.md:159"
  - id: F007
    severity: concern
    category: docs
    summary: "The pipeline docs name P45 and P456 but omit P56, and do not say how a refused run continues"
    location: "project-documents/user/slices/952-slice.design-approval-gate-no-task-file-commit-until-the-project-manager-approves-the-design.md:144"
  - id: F008
    severity: concern
    category: proportionality
    summary: "The design is heavier than a 2/5 maintenance slice; the cuts are named below"
    location: "project-documents/user/slices/952-slice.design-approval-gate-no-task-file-commit-until-the-project-manager-approves-the-design.md"
  - id: F009
    severity: concern
    category: state
    summary: "The gate reads the approval from the working tree, so an approval no commit records passes"
    location: "project-documents/user/slices/952-slice.design-approval-gate-no-task-file-commit-until-the-project-manager-approves-the-design.md:63"
  - id: F010
    severity: concern
    category: error-handling
    summary: "\"Already present\" is the wrong no-op test and disagrees with the gate"
    location: "project-documents/user/slices/952-slice.design-approval-gate-no-task-file-commit-until-the-project-manager-approves-the-design.md:78-79"
  - id: F011
    severity: concern
    category: state
    summary: "`sq approve` commits the whole design file, including unreviewed edits"
    location: "project-documents/user/slices/952-slice.design-approval-gate-no-task-file-commit-until-the-project-manager-approves-the-design.md:79"
  - id: F012
    severity: concern
    category: error-handling
    summary: "A repository with no commits is refused with git's error, against the decided rule"
    location: "project-documents/user/slices/952-slice.design-approval-gate-no-task-file-commit-until-the-project-manager-approves-the-design.md:93-105"
  - id: F013
    severity: concern
    category: documentation
    summary: "D5 overstates the HEAD rule: in-flight designs and renamed task files are not covered"
    location: "project-documents/user/slices/952-slice.design-approval-gate-no-task-file-commit-until-the-project-manager-approves-the-design.md:104"
  - id: F014
    severity: note
    category: uncategorized
    summary: "`update_frontmatter` also bumps `dateUpdated`, re-serializes the block, and can quote the date"
    location: "project-documents/user/slices/952-slice.design-approval-gate-no-task-file-commit-until-the-project-manager-approves-the-design.md:54"
  - id: F015
    severity: note
    category: integration
    summary: "`sq approve` commits the whole design file, including uncommitted edits"
    location: "project-documents/user/slices/952-slice.design-approval-gate-no-task-file-commit-until-the-project-manager-approves-the-design.md:98"
  - id: F016
    severity: note
    category: interfaces
    summary: "`run_git` is in `squadron.review.git_utils`; the design gives the wrong module and an unspecified message"
    location: "project-documents/user/slices/952-slice.design-approval-gate-no-task-file-commit-until-the-project-manager-approves-the-design.md:44"
  - id: F017
    severity: note
    category: dependencies
    summary: "The hook is attributed to slice 172; slice 173 repointed it"
    location: "project-documents/user/slices/952-slice.design-approval-gate-no-task-file-commit-until-the-project-manager-approves-the-design.md:38"
  - id: F018
    severity: note
    category: completeness
    summary: "Component Structure omits the CLI registration step for `sq approve`"
    location: "project-documents/user/slices/952-slice.design-approval-gate-no-task-file-commit-until-the-project-manager-approves-the-design.md:56"
  - id: F019
    severity: note
    category: error-handling
    summary: "Read and write errors are not mapped to the named refusal or to a clean `sq approve` exit"
    location: "project-documents/user/slices/952-slice.design-approval-gate-no-task-file-commit-until-the-project-manager-approves-the-design.md:53"
  - id: F020
    severity: note
    category: error-handling
    summary: "A task file with unreadable frontmatter is skipped, against the design's own \"no silent pass\" rule"
    location: "project-documents/user/slices/952-slice.design-approval-gate-no-task-file-commit-until-the-project-manager-approves-the-design.md:61"
  - id: F021
    severity: note
    category: test-coverage
    summary: "Test Cases do not cover the value forms a hand-edit can produce"
    location: "project-documents/user/slices/952-slice.design-approval-gate-no-task-file-commit-until-the-project-manager-approves-the-design.md:177"
  - id: F022
    severity: note
    category: scope
    summary: "A hand-written key passes, and the Value sentence overstates what the gate holds"
    location: "project-documents/user/slices/952-slice.design-approval-gate-no-task-file-commit-until-the-project-manager-approves-the-design.md:19"
  - id: F023
    severity: note
    category: integration
    summary: "The pairing claim cites `resolve_slice_info`, which pairs by Context Forge's index, not by file name"
    location: "project-documents/user/slices/952-slice.design-approval-gate-no-task-file-commit-until-the-project-manager-approves-the-design.md:87"
  - id: F024
    severity: note
    category: consistency
    summary: "The design cites 933 for `to_thread`, but the sibling gates it copies do not follow that rule"
    location: "project-documents/user/slices/952-slice.design-approval-gate-no-task-file-commit-until-the-project-manager-approves-the-design.md:116"
  - id: F025
    severity: note
    category: scope
    summary: "The slash command is excluded without addressing interface parity"
    location: "project-documents/user/slices/952-slice.design-approval-gate-no-task-file-commit-until-the-project-manager-approves-the-design.md:32"
  - id: F026
    severity: pass
    category: alignment
    summary: "Placement and scope match the parent plan entry"
    location: "project-documents/user/slices/952-slice.design-approval-gate-no-task-file-commit-until-the-project-manager-approves-the-design.md:16"
  - id: F027
    severity: pass
    category: integration
    summary: "Code claims about events, bindings, dispatch, the hook and pipeline commits hold"
    location: "project-documents/user/slices/952-slice.design-approval-gate-no-task-file-commit-until-the-project-manager-approves-the-design.md:37"
  - id: F028
    severity: pass
    category: test-impact
    summary: "No existing test breaks under the new binding or the new command"
    location: "project-documents/user/slices/952-slice.design-approval-gate-no-task-file-commit-until-the-project-manager-approves-the-design.md:137"
  - id: F029
    severity: note
    category: error-handling
    summary: "A task file with unparseable frontmatter is skipped and passes this gate"
    location: "project-documents/user/slices/952-slice.design-approval-gate-no-task-file-commit-until-the-project-manager-approves-the-design.md:61"
  - id: F030
    severity: note
    category: integration
    summary: "`sq approve` is not registered in the design, and its argument name drifts"
    location: "project-documents/user/slices/952-slice.design-approval-gate-no-task-file-commit-until-the-project-manager-approves-the-design.md:56"
  - id: F031
    severity: note
    category: integration
    summary: "`record_approval` writes a bare string date, and the approval diff is wider than the key"
    location: "project-documents/user/slices/952-slice.design-approval-gate-no-task-file-commit-until-the-project-manager-approves-the-design.md:54"
  - id: F032
    severity: note
    category: state
    summary: "D4 covers stamps, not a rewrite that drops the key"
    location: "project-documents/user/slices/952-slice.design-approval-gate-no-task-file-commit-until-the-project-manager-approves-the-design.md:98"
  - id: F033
    severity: note
    category: state
    summary: "A refused commit leaves the task file staged, and P45 and P456 spend the tasks step first"
    location: "project-documents/user/slices/952-slice.design-approval-gate-no-task-file-commit-until-the-project-manager-approves-the-design.md:144"
  - id: F034
    severity: note
    category: architecture
    summary: "`find_design` duplicates an existing glob, and the `resolve_slice_info` precedent is misdescribed"
    location: "project-documents/user/slices/952-slice.design-approval-gate-no-task-file-commit-until-the-project-manager-approves-the-design.md:51-52"
  - id: F035
    severity: note
    category: documentation
    summary: "\"Same shape as ReviewVerdictGateAction\" is loose"
    location: "project-documents/user/slices/952-slice.design-approval-gate-no-task-file-commit-until-the-project-manager-approves-the-design.md:55"
  - id: F036
    severity: note
    category: testing
    summary: "No test pins the new binding"
    location: "project-documents/user/slices/952-slice.design-approval-gate-no-task-file-commit-until-the-project-manager-approves-the-design.md:174"
  - id: F037
    severity: note
    category: verification
    summary: "Walkthrough step 5 assumes an `events.yaml` that this repo does not have"
    location: "project-documents/user/slices/952-slice.design-approval-gate-no-task-file-commit-until-the-project-manager-approves-the-design.md:172"
  - id: F038
    severity: note
    category: error-handling
    summary: "`dateApproved` accepts any eight-digit integer"
    location: "project-documents/user/slices/952-slice.design-approval-gate-no-task-file-commit-until-the-project-manager-approves-the-design.md:78"
  - id: F039
    severity: note
    category: scope
    summary: "Scope classification: a new workflow gate and command placed in maintenance"
    location: "project-documents/user/slices/952-slice.design-approval-gate-no-task-file-commit-until-the-project-manager-approves-the-design.md:15-16"
  - id: F040
    severity: note
    category: integration
    summary: "An approval run from a slice branch lands off the integration target"
    location: "project-documents/user/slices/952-slice.design-approval-gate-no-task-file-commit-until-the-project-manager-approves-the-design.md:68"
  - id: F041
    severity: pass
    category: integration
    summary: "Pipeline commits reach the gate through the commit hook"
    location: "src/squadron/pipeline/actions/commit.py:185-190"
  - id: F042
    severity: pass
    category: verification
    summary: "Every task file has exactly one design at its index"
    location: "project-documents/user/slices/952-slice.design-approval-gate-no-task-file-commit-until-the-project-manager-approves-the-design.md:87"
---

# Review: slice — slice 952

**Verdict:** CONCERNS
**Model:** haiku-xhigh-x2

## Recipe

Recipe `haiku-xhigh-x2`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh, 1 of 2 | review | haiku-xhigh | claude-haiku-5-5 | ok | 23 findings | $0.4490 |
| review haiku-xhigh, 2 of 2 | review | haiku-xhigh | claude-haiku-5-5 | ok | 23 findings | $0.4844 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 17 → 13 findings | $0.0027 |

## Findings

### [CONCERN] A failed or killed `sq approve` leaves an approval no commit records, and the retry reports success

The command writes the key before it commits. Line 79 says that if the commit fails the key stays written, and that a second run "changes nothing, says so, and exits 0" once the key is present. A kill between the write and the commit leaves the same state. `approval_of` reads the working-tree file (line 53) and the gate checks that read (line 64), so task-file commits pass on an approval that exists in no commit. Nothing in the design ends this state except a person running git or deleting the key by hand. The trigger is common: the 952 design itself is untracked in the session's git status, and `git commit -- <path>` on an untracked path fails with a pathspec error after the key is written. Fix: make the no-op check test the committed content (for example `git show HEAD:<path>` carries the key), commit a key that is only in the working tree, or check that the file is tracked before writing. Add Test Cases: "commit fails after key written, retry commits" and "untracked design: exits non-zero, file unchanged".

Also raised in run 2: "A failed or killed `sq approve` leaves a key that no re-run will commit" (project-documents/user/slices/952-slice.design-approval-gate-no-task-file-commit-until-the-project-manager-approves-the-design.md:79)

Reviewer: haiku-xhigh, run 1

### [CONCERN] A new task part for an existing unapproved slice is refused, and D5 does not say so

D5 says the HEAD exemption "covers every slice already in flight or finished in every project on the day it upgrades." It covers existing task files, not slices. Designs written before the upgrade have no `dateApproved`, and nothing backfills it. Any new task file for such a slice is refused: a second split part (`914` has three parts and `265` has two), or the first tasks commit for a slice whose design is in flight. The only split case in Test Cases (line 181) is the approved variant. Fix: state in D5 that a new file for an unapproved legacy design is refused and that `sq approve` is the route; state whether the upgrade is expected to approve in-flight designs; add the case "legacy design with no `dateApproved`, new split part beside a committed `-1`: refused with the D6 message".

Reviewer: haiku-xhigh, run 1

### [CONCERN] `review: none` exempts any review-exempt slice, not only the standing container

Line 106 calls `review: none` "the guide's marker for a standing container such as 990" and says such a slice "holds no decisions to approve." Four feature designs carry it: `project-documents/user/slices/361-slice.graph-contract-and-provenance.md:11`, `363-slice.concept-generation.md:11`, `364-slice.initiative-candidates.md:11` (status `in_progress`), and `906-slice.quickstart-and-onboarding-documentation.md:12`. The guide defines it as a Project Manager declaration that clears every slice-scoped review gate (`project-documents/ai-project-guide/file-naming-conventions.md:164`; guide CHANGELOG lines 679-681). Under this design, a new task part for 364 passes with no approval. The same key then carries two meanings. Fix: exempt by the reserved index (the guide reserves 990 for standing slices, `project-documents/ai-project-guide/project-guides/guide.ai-project.process.md:199`), or add a separate Project Manager-only approval-exempt key. Correct the rationale either way.

Also raised in run 2: "The `review: none` exemption is the PM's general review exemption, not a standing-container marker" (project-documents/user/slices/952-slice.design-approval-gate-no-task-file-commit-until-the-project-manager-approves-the-design.md:106)

Reviewer: haiku-xhigh, run 1

### [CONCERN] `design_approval.py` in `documents/` imports `review/`, which inverts the package direction

Line 49 places the record in `squadron/documents/`, and line 44 takes `SLICES_DIR` from `squadron.review.persistence`. Today nothing under `src/squadron/documents` imports `review` or `events`. `frontmatter.py` describes itself as "this primitives module" (`src/squadron/documents/frontmatter.py:139-152`). `review/persistence.py` pulls in a large graph (lines 8-33). The new edge makes a primitives package depend on a feature package. Fix: place `design_approval.py` in `squadron/review/` beside `SLICES_DIR` and `run_git`. Events already imports review (`src/squadron/events/builtin/review_verdict_gate.py:37`), so the gate's import is unchanged.

Also raised in run 2: "`documents/` would import from `review/`, reversing the layer edge" (project-documents/user/slices/952-slice.design-approval-gate-no-task-file-commit-until-the-project-manager-approves-the-design.md:44-49)

Reviewer: haiku-xhigh, run 1

### [CONCERN] `sq approve` commits on whatever branch is checked out, not the integration target

Line 68 defines `sq approve` as a write and then `git commit -- <path>`. The pipeline commit action refuses planning commits (design, tasks, architecture) off the integration target: `_PLANNING_SUBJECTS` (`src/squadron/pipeline/actions/commit.py:54`), `preflight` (lines 68-87), and `_check_placement` (lines 300-327, the #277 rule). The approval is a design commit, but the design applies no branch check. An approval committed on a slice branch is absent from the target where the gate and `P5` run, so the next tasks commit is refused with no visible cause. Fix: reuse `read_integration_target` and `current_branch`, refuse off the target and name the branch, and add a Test Case.

Reviewer: haiku-xhigh, run 1

### [CONCERN] Verification Walkthrough step 3 cannot run as written

Step 3 expects the commit to fail "in a scratch clone of the repo." The hook runs only when `core.hooksPath` is set, and the installer comment says "Install once with: git config core.hooksPath .githooks" (`src/squadron/cli/commands/setup_install.py:62-63`). Git does not carry that setting into a clone, so the commit succeeds without the gate. If the hook is active but cf is not registered for the clone, the run exits 2 with the cf hint (`setup_install.py:90`). Either way the step does not show what it claims. Fix: drive step 3 through `sq events fire commit -- <task file>` (same gate, no hook needed) and keep one run of the real hook as a separate check, or name the `git config` and cf setup in the step.

Reviewer: haiku-xhigh, run 1

### [CONCERN] The pipeline docs name P45 and P456 but omit P56, and do not say how a refused run continues

Line 144 says "P45 and P456 stop at the tasks commit," and line 26 gives the docs content as "`P4`, approve, `P5` is the path," which reads as unfinished. `P56` (`docs/PIPELINES.md:1027`) runs tasks and then implementation, so it commits a task file and is refused on an unapproved design. `P5` is refused in the same case, which "P4 and P5 are unchanged" does not say. A refused run is `failed`, and the documented route is `sq run --resume <run-id>` (`docs/PIPELINES.md:424`); a new run starts from the first step. Fix: name P56, state that P5 is refused until approval, and document approve-then-resume. Correct the wording at line 26.

Reviewer: haiku-xhigh, run 1

### [CONCERN] The design is heavier than a 2/5 maintenance slice; the cuts are named below

The parent plan gives 952 "Risk: Low. Effort: 2/5" (`project-documents/user/architecture/900-slices.maintenance-and-refactoring.md:520`), and the architecture asks for "lighter-weight" process in this initiative (`project-documents/user/architecture/900-arch.maintenance-and-refactoring.md:41`). The design carries six decisions, three new modules with six functions and an enum, a 19-case test list, a five-step walkthrough and four doc edits. Cuts that keep every plan requirement:
- The Verification Walkthrough (lines 146-172) repeats Test Cases (175-193) and contains the step that cannot run. Keep step 1 (`sq events list`) and drop the rest.
- "Provides to Other Slices" (lines 121-122): no slice consumes `approval_of`, and the pause step is out of scope (line 29). Drop it until a slice needs it.
- Value (lines 18-19) restates the plan's Value. Cut it to one sentence.
- `slice_index_of` (line 51) is a one-line function used once. Inline it.

None of these cuts removes a plan requirement: the plan asks for the gate, the approval record, per-project control and the docs, and the design keeps all of them.

Also raised in run 2: "Proportionality: the design is heavier than the architecture and plan allow" (project-documents/user/slices/952-slice.design-approval-gate-no-task-file-commit-until-the-project-manager-approves-the-design.md:146-172)

Reviewer: haiku-xhigh, run 1

### [CONCERN] The gate reads the approval from the working tree, so an approval no commit records passes

Data-flow step 4 reads the design from disk through `find_design` and `approval_of`. The gate therefore accepts a `dateApproved` key that was written but never committed. D1 (line 79) and D4 (line 99) say the approval is its own commit that "records exactly what was approved," and the gate does not check that. Reading the design from HEAD with the git call D5 already makes would tie the gate to the committed approval. Test Cases fix: "key on disk, absent from HEAD: refused."

Reviewer: haiku-xhigh, run 2

### [CONCERN] "Already present" is the wrong no-op test and disagrees with the gate

Line 78 says `pending`, `false` or an empty value "is not an approval." Line 79 says that if the key is present, `sq approve` changes nothing and exits 0. So `sq approve` on `dateApproved: pending` reports success, and the next commit is still refused with no explanation. An empty placeholder `dateApproved:` does the same. Fix: the no-op test is `approval_of(design) is APPROVED`, and any other value is overwritten. Test Cases fix: "`dateApproved: pending`, then `sq approve`: approved."

Reviewer: haiku-xhigh, run 2

### [CONCERN] `sq approve` commits the whole design file, including unreviewed edits

`git commit -- <path>` commits the file's working-tree content. Uncommitted edits to the design are approved with the key, which contradicts D4's "records exactly what was approved" (line 99). Fix: refuse when the design has changes beyond the key, or stage only the key line. Test Cases fix: "design with other uncommitted edits: refused, naming the file."

Reviewer: haiku-xhigh, run 2

### [CONCERN] A repository with no commits is refused with git's error, against the decided rule

D5 (line 105) says a repository with no commits "has no such files." D3 (line 93) says that if git cannot say whether a file is in HEAD, the commit is refused with git's error. On an unborn branch, `git ls-tree HEAD -- <path>` fails (git exits 128, "Not a valid object name HEAD"). The two rules then refuse a task file for an approved design in a fresh repository. Test case line 179 passes for the wrong reason. Also, `run_git` (`review/git_utils.py:36-43`) returns None, not an error, when git is missing or times out, so there is no "git's error" to show. Fix: check for HEAD first (`git rev-parse --verify -q HEAD`) and treat "no HEAD" as "no files in HEAD." State the None path and its message. Test Cases fix: "no commits, approved design: passes."

Reviewer: haiku-xhigh, run 2

### [CONCERN] D5 overstates the HEAD rule: in-flight designs and renamed task files are not covered

Line 104 says the HEAD rule "covers every slice already in flight or finished in every project on the day it upgrades." It covers only task files already in HEAD. A slice whose design exists but whose tasks are not yet written is not covered. Its first task file is new, so it is refused with the D6 message. The PM then runs `sq approve`, which stamps today's date on a design approved earlier. A rename of an existing task file is also "new," because `--diff-filter=ACMR` includes R and the new path is not in HEAD, yet line 104 says every later edit passes. Fix: state the real rule, say what the operator does at upgrade, and add Test Cases lines for an upgrade-time design with no tasks and for a rename.

Reviewer: haiku-xhigh, run 2

### [NOTE] `update_frontmatter` also bumps `dateUpdated`, re-serializes the block, and can quote the date

`update_frontmatter` sets `dateUpdated` to `today` unless the fields supply it (`src/squadron/documents/frontmatter.py:176-178`). It re-dumps the whole block with `yaml.safe_dump` at default width and drops any YAML comments (`:181`). A string `today` is written quoted (`'20261130'`) unless converted as `_unquoted_date` does for `dateUpdated` (`:130-136`). The approval commit will therefore also change `dateUpdated`, and the design should say whether `dateApproved` is an int, the file's convention. The gate accepts both forms, so this is not a defect.

Reviewer: haiku-xhigh, run 1

### [NOTE] `sq approve` commits the whole design file, including uncommitted edits

`git commit -- <path>` records the file's working-tree content, not only the key. Any uncommitted edit, such as a usage stamp, goes into the approval commit, so it does not record "exactly what was approved" (line 99). Either refuse when the file has changes other than the key, or say in D1 that it records the whole file.

Reviewer: haiku-xhigh, run 1

### [NOTE] `run_git` is in `squadron.review.git_utils`; the design gives the wrong module and an unspecified message

`commit.py` imports `run_git` from `squadron.review.git_utils` (`src/squadron/pipeline/actions/commit.py:46`). Name that module. `run_git` returns `None` on a timeout or a missing git (`src/squadron/review/git_utils.py:40-43`), so "refused with git's error" (line 93) has no error text to quote. A repository with no commits also makes `git ls-tree HEAD` exit non-zero, so D3 (line 93) and D5 (line 105) disagree about an approved design in an empty repository. State how the empty case is detected (for example `git rev-parse --verify -q HEAD`) and what message each case gives. The unapproved empty-repo case in line 179 is refused either way.

Reviewer: haiku-xhigh, run 1

### [NOTE] The hook is attributed to slice 172; slice 173 repointed it

Slice 172 created the pre-commit hook. Slice 173 changed it to call `sq events fire commit` ("Hook + installer repoint," `project-documents/user/slices/173-slice.user-definable-actions-on-supported-events.md:399`). Attribute the hook to 172 and the `sq events fire commit` call to 173.

Reviewer: haiku-xhigh, run 1

### [NOTE] Component Structure omits the CLI registration step for `sq approve`

Commands are added in `src/squadron/cli/app.py:57-90` with `app.command(...)(fn)` after an import. Line 56 lists only the module. Add the import and registration line to the component list.

Reviewer: haiku-xhigh, run 1

### [NOTE] Read and write errors are not mapped to the named refusal or to a clean `sq approve` exit

`approval_of` raises `DesignLookupError` only for unreadable frontmatter. An unreadable or non-UTF-8 design raises `OSError` or `UnicodeDecodeError`. `update_frontmatter` raises `FrontmatterError` for a missing block, a non-mapping, or an invalid `status` (`src/squadron/documents/frontmatter.py:162-179`). In the gate, an uncaught exception becomes "raised an exception" with no D6 message (`src/squadron/events/dispatcher.py:62-70`). The verdict gate already maps `OSError` and parse errors to a named violation (`src/squadron/events/builtin/review_verdict_gate.py:113-130`). Map the same errors in `approval_of`, and state `sq approve`'s exit code for each.

Reviewer: haiku-xhigh, run 1

### [NOTE] A task file with unreadable frontmatter is skipped, against the design's own "no silent pass" rule

Step 2 skips any file whose frontmatter does not give `docType: tasks`. Line 118 says every skip is a named case, and unreadable frontmatter is not named. In normal use the frontmatter gate refuses such a file in the same commit (`src/squadron/events/builtin/frontmatter_gate.py:143-159`), so the gap closes only while that gate is on. Name the case, using the verdict gate's rule for files under cf's root (`review_verdict_gate.py:89-96`), and add it to Test Cases.

Reviewer: haiku-xhigh, run 1

### [NOTE] Test Cases do not cover the value forms a hand-edit can produce

D1 (line 78) says only a date counts. In Python a YAML `true` is a `bool`, which subclasses `int`, so an `isinstance(value, int)` check would pass it. The list covers only `false`. Add cases: `dateApproved: true`, an invalid calendar date (`20261332`), and a seven-digit integer. Each should be refused.

Reviewer: haiku-xhigh, run 1

### [NOTE] A hand-written key passes, and the Value sentence overstates what the gate holds

The gate reads whatever `dateApproved` the file holds (lines 53, 64), so an agent that writes the key by hand passes. D1 says hand-editing "works" (line 81). The plan says an agent that approves the design itself is not stopped (`900-slices.maintenance-and-refactoring.md:520`), and the out-of-scope list repeats this (line 33). State that the key is the trust boundary, and qualify "holds ... alike" at line 19.

Reviewer: haiku-xhigh, run 1

### [NOTE] The pairing claim cites `resolve_slice_info`, which pairs by Context Forge's index, not by file name

`resolve_slice_info` matches `s.index == index` and `t.index == index` from `cf_client.list_slices()` and `list_tasks()` (`src/squadron/review/persistence.py:157-191`). The nearest file-name precedent is `_resolve_initiative_file` (`persistence.py:145-154`). The gate's glob is a new mechanism that does not consult Context Forge. Say so, and cite the glob precedent.

Reviewer: haiku-xhigh, run 1

### [NOTE] The design cites 933 for `to_thread`, but the sibling gates it copies do not follow that rule

`ReviewVerdictGateAction.execute` reads files synchronously (`src/squadron/events/builtin/review_verdict_gate.py:65-87`, no `to_thread`), and the frontmatter gate does the same. The 933 review asked for `to_thread` on the task-file gate (`project-documents/user/reviews/933-review.code.deterministic-task-file-gate.md:74`). Either apply the rule to the siblings in this slice, or say the new gate is the first to follow it. "Same shape" (line 55) suggests copying the sibling, so the difference should be stated.

Reviewer: haiku-xhigh, run 1

### [NOTE] The slash command is excluded without addressing interface parity

Plan items 31 and 41 name interface parity for user-facing commands, so the slash command gets the same options as the CLI (`900-slices.maintenance-and-refactoring.md:483, 506`). The design excludes a slash command for `sq approve` without addressing that convention. State the reason.

Reviewer: haiku-xhigh, run 1

### [PASS] Placement and scope match the parent plan entry

Plan item 46 (`900-slices.maintenance-and-refactoring.md:520`) assigns the gate, the approval record, per-project control, the docs and the open decisions. The design answers each: the record form, file matching, the no-design case, edit-after-approval, and the legacy and 990 exemptions (D1 to D5). The architecture's carve-out for "a subcommand that copies or initializes a file" (`900-arch.maintenance-and-refactoring.md:33`) covers `sq approve` in this initiative. No plan scope is dropped.

Reviewer: haiku-xhigh, run 1

### [PASS] Code claims about events, bindings, dispatch, the hook and pipeline commits hold

Verified: `CommitContext(cwd, staged_paths)` (`src/squadron/events/contexts.py:33-36`); `DEFAULT_BINDINGS` with the verdict gate before the new slot and `disable:` filtering (`src/squadron/events/manifest.py:61-82, 145-150`); a raised exception or timeout is a failed outcome that refuses the commit (`dispatcher.py:52-77`; default 30 s at `src/squadron/config/keys.py:554-557`); `split_document`, `update_frontmatter`, `DocType.TASKS`, `SLICES_DIR` and `is_under_cf_document_root` exist with the signatures used. `CommitAction` runs plain `git commit` with no `--no-verify` (`src/squadron/pipeline/actions/commit.py:185-190`), so the hook applies to pipeline runs as line 19 says. The 951 design carries `turns` and `promptTokens` (951 lines 13-14), and the 933 review does recommend `to_thread` (line 74). The task-file count is 186 as stated; I spot-checked 14 indices, and each has exactly one design. The cf claim (unknown keys validate clean) rests on the 951 fixture and was not checked against cf itself.

Reviewer: haiku-xhigh, run 1

### [PASS] No existing test breaks under the new binding or the new command

`tests/events/test_manifest.py` pins the post-action order and the identity of `DEFAULT_BINDINGS` (lines 46, 190-220), not a COMMIT count. `tests/cli/commands/test_events.py:93-116` checks the disabled listing, which the design keeps. No existing test fires the COMMIT gate against a real task file; the dispatcher tests use `a.md`, and `test_frontmatter_gate.py:272` uses a slice design path. The hook text is pinned by `tests/cli/test_setup_install.py`, which this slice does not change.

Reviewer: haiku-xhigh, run 1

### [NOTE] A task file with unparseable frontmatter is skipped and passes this gate

Step 2 skips a file unless `docType` is `tasks`, so a task file whose frontmatter does not parse is skipped. That breaks the design's own "no silent pass" rule (line 118). The verdict gate fails such a file under cf's root (`review_verdict_gate.py:98-102`). `squadron.frontmatter-gate` runs `cf validate frontmatter` on the same commit and should refuse it, so another binding covers the risk. Fix: fail unreadable frontmatter under cf's root, as the verdict gate does, and add a Test Cases line.

Reviewer: haiku-xhigh, run 2

### [NOTE] `sq approve` is not registered in the design, and its argument name drifts

Top-level commands are registered in `src/squadron/cli/app.py:57-90`. The design names only `cli/commands/approve.py`. The argument is `<slice>` at lines 16 and 25, `<slice-index>` at line 79, and `<index>` at line 131. Name the registration and use one argument name.

Reviewer: haiku-xhigh, run 2

### [NOTE] `record_approval` writes a bare string date, and the approval diff is wider than the key

`update_frontmatter` also stamps `dateUpdated` (`frontmatter.py:176-177`) and re-dumps the whole block at default width (`frontmatter.py:181`), which drops YAML comments. A string `"20261130"` dumps quoted. `dateCreated` and `dateUpdated` are unquoted integers (`_unquoted_date`, `frontmatter.py:130-136`), so `record_approval` should pass `int(today)`. Say the diff will show the `dateUpdated` change.

Reviewer: haiku-xhigh, run 2

### [NOTE] D4 covers stamps, not a rewrite that drops the key

D4 reasons from stamps and status changes, which `update_frontmatter` preserves. A rewrite of the design that omits the key removes the approval, and the gate fails closed at the next task commit. The design does not say whether a re-run that revises the design (P4 or P45 revise loops) keeps `dateApproved`. State that a rewrite must keep it, or that a lost approval means re-approving.

Reviewer: haiku-xhigh, run 2

### [NOTE] A refused commit leaves the task file staged, and P45 and P456 spend the tasks step first

`commit.py:176-190` runs `git add` before `git commit`, and a failed commit does not unstage, so the refused task file stays in the index and blocks later plain commits in that repo until someone unstages it. P45 runs the tasks step, its review and its revise loop before the commit (`src/squadron/data/pipelines/P45.yaml:38-54`), so a refused run has already paid for that work. The design says P45 "stops at the tasks commit" but not how it continues after `sq approve`: re-run P5, resume the run, or commit the staged file. Name one in the docs.

Reviewer: haiku-xhigh, run 2

### [NOTE] `find_design` duplicates an existing glob, and the `resolve_slice_info` precedent is misdescribed

`_resolve_initiative_file` (`review/persistence.py:145-154`) already globs `{index}-{type}.*.md` and takes the first match with a warning. `find_design` raises on more than one match, which is a reasonable change, but the design should say it is a change. Line 87 says `resolve_slice_info` "is how squadron already pairs them," but `resolve_slice_info` (`persistence.py:157-190`) pairs through the Context-Forge client's index, not a filename glob. Say why the gate does not ask cf.

Reviewer: haiku-xhigh, run 2

### [NOTE] "Same shape as ReviewVerdictGateAction" is loose

The sibling's `execute` reads files inline (`review_verdict_gate.py:65-87`). The design's `to_thread` departure is correct, since slice 933's review (F002) required it. Say the sibling has the gap so that nobody copies it.

Reviewer: haiku-xhigh, run 2

### [NOTE] No test pins the new binding

The verdict gate has `TestBuiltInBinding` (`tests/events/builtin/test_review_verdict_gate.py:49-60`), added because the gate "was registered and inert until it was bound." An unbound gate passes every commit. Test Cases fix: "`DEFAULT_BINDINGS` contains `squadron.design-approval-gate` for COMMIT."

Reviewer: haiku-xhigh, run 2

### [NOTE] Walkthrough step 5 assumes an `events.yaml` that this repo does not have

`project-documents/user/events.yaml` does not exist in this repo. Step 5 says "add ... to events.yaml," so the step must create the file with a `disable:` list. Say so.

Reviewer: haiku-xhigh, run 2

### [NOTE] `dateApproved` accepts any eight-digit integer

"Holds a date" is not checked, so `dateApproved: 99999999` counts as approval. That is not normal use, but the rule should say "parses as a calendar date," with a Test Cases line.

Reviewer: haiku-xhigh, run 2

### [NOTE] Scope classification: a new workflow gate and command placed in maintenance

The architecture excludes "new feature areas" and allows "small conveniences over existing commands, files and config" (`900-arch.maintenance-and-refactoring.md:31-34`). A commit gate for every project and a new top-level command fit the "Operational" bullet (line 29), and the plan put it here, so the placement is probably right. The design should say why it is not a feature initiative.

Reviewer: haiku-xhigh, run 2

### [NOTE] An approval run from a slice branch lands off the integration target

Planning commits belong on the integration target, and `commit.py:81-87` refuses them elsewhere (#277). `sq approve` commits a design with `docs:` and does no branch check. An approval made on a slice branch lands there, and the gate on the target still refuses. Reuse the placement check, or state that `sq approve` runs on the target.

Reviewer: haiku-xhigh, run 2

### [PASS] Pipeline commits reach the gate through the commit hook

The pipeline commit action runs `git commit` through `run_git` (`review/git_utils.py:49-61`) without `--no-verify`, so the pre-commit hook runs for pipeline commits. The Value section's claim that the gate "holds for ... pipeline runs alike" is correct.

Reviewer: haiku-xhigh, run 2

### [PASS] Every task file has exactly one design at its index

I listed all 186 task files and all 176 slice designs. Every task index has one design, and no design index repeats. Both `lld:` and `lldReference:` appear in task files, and the 951 design carries `turns` and `promptTokens` (`project-documents/user/slices/951-slice.implement-dispatch-context-ceiling-rotate-the-session-before-the-window-fills.md:13-14`). I did not run `cf validate`.

Reviewer: haiku-xhigh, run 2

### Run Digest

- Response length: 27713 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 129
- Tokens — prompt / cached / cache write / completion / reasoning: 4872518 / 4474903 / 397523 / 256156 / not computed
- Duration: 1126.6 s
- Cost: $0.94
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
