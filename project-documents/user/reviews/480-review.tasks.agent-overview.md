---
docType: review
layer: project
reviewType: tasks
slice: agent-overview
conventionsSource: none
projectRules: [general.md]
project: squadron
verdict: CONCERNS
verdictSource: stated
sourceDocument: project-documents/user/tasks/480-tasks.agent-overview.md
aiModel: claude-haiku-5-5
aiProfile: sdk
status: complete
dateCreated: 20261225
dateUpdated: 20261225
reviewedSha: c55cd64a764785c5f99af47ad8814a995624840c
reviewedBlob: 0b38b9b6a1b5f1391c2cf81904df94594fe62b37
reviewedBlobCurrent: false
revision_number: 2
toolsGiven: [read_file, list_files, grep]
toolCallsMade: 93
injected:
  - key: input
    path: "project-documents/user/tasks/480-tasks.agent-overview.md"
    chars: 22194
    sha256: c9870087a582afc48ab5a9df8406fb7d0e07ede274b86f02e8aebec8605ae31d
    whole: true
  - key: against
    path: "project-documents/user/slices/480-slice.agent-overview.md"
    chars: 24282
    sha256: f3876c48e4051a088ddafd91ee7063f4846c6bde37d791b9487261741b594209
    whole: true
filesRead:
  - "src/squadron/skills/targets.py"
  - "src/squadron/skills/pack_layouts.py"
  - "src/squadron/skills/resolver.py"
  - "src/squadron/cli/commands/install.py"
  - "commands/sq/auth.md"
  - "commands/sq/analysis.md"
  - "commands/sq/monitor.md"
  - "commands/sq/onboard.md"
  - "commands/sq/pr.md"
  - "commands/sq/review.md"
  - "commands/sq/run.md"
  - "commands/sq/stats.md"
  - "commands/sq/summary.md"
  - "commands/sq/replay.md"
  - "commands/sq/benchmark.md"
  - "commands/analysis/tech-debt-audit.md"
  - "commands/analysis/understand.md"
  - "tests/cli/test_benchmark_slash_command.py"
  - "tests/cli/test_install_commands.py"
  - "src/squadron/cli/app.py"
  - "pyproject.toml"
  - "tests/docs/test_pr_doc_examples.py"
  - "README.md"
  - "src/squadron/pipeline/run_lock.py"
  - "docs/PIPELINES.md"
  - "src/squadron/cli/commands/run.py"
  - "tests/cli/test_help.py"
  - "tests/cli/test_review_scope.py"
  - "tests/skills/test_understand_install_guidance.py"
  - "tests/cli/test_summary_instructions.py"
  - "tests/cli/commands/test_dispatch_run.py"
  - "src/squadron/pipeline/run_outcome.py"
  - "src/squadron/data/__init__.py"
  - "tests/skills/test_dispatcher_drift.py"
  - "tests/skills/test_dispatcher.py"
  - ".venv/lib/python3.13/site-packages/claude_agent_sdk/client.py"
searches:
  - "list_files commands/**/*.md in /Users/manta/source/repos/manta/squadron"
  - "list_files commands/agents/**/SKILL.md in /Users/manta/source/repos/manta/squadron"
  - "grep ^(---|description:) in /Users/manta/source/repos/manta/squadron/commands"
  - "grep Run the following command and display the results in /Users/manta/source/repos/manta/squadron"
  - "grep drops findings with a reason|driven by `sq onboard`|prompt-only executor|--restore in /Users/manta/source/repos/manta/squadron/commands/agents"
  - "grep ^description: in /Users/manta/source/repos/manta/squadron/commands/agents"
  - "grep _skill_frontmatter|_FrontmatterProblem|dispatch_skill_name|_claude_twins|_resolve_bundled|get_commands_source|bundled_skill_names|_skill_dir_problems in /Users/manta/source/repos/manta/squadron"
  - "grep parent\\.parent in /Users/manta/source/repos/manta/squadron/src"
  - "grep read_text|startswith|splitlines|\\.md\"|SKILL in /Users/manta/source/repos/manta/squadron/tests/cli"
  - "list_files tests/**/{test_bundled,test_capabilities,test_targets,test_pack_layouts,test_overview,test_capability_texts,test_agent_overview_page,capability_texts,doc_examples,test_pr_doc_examples}.py in /Users/manta/source/repos/manta/squadron"
  - "list_files src/squadron/**/{capabilities,bundled,overview}.py in /Users/manta/source/repos/manta/squadron"
  - "grep def data_dir|def _package_root|def models_toml|skills\\.toml|models\\.toml in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "list_files .venv/lib/python3.*/site-packages/typer/{main.py,core.py} in /Users/manta/source/repos/manta/squadron"
  - "grep def list_commands|registered_commands|registered_groups|commands\\[ in /Users/manta/source/repos/manta/squadron/.venv/lib/python3.12/site-packages/typer"
  - "grep def list_commands|registered_commands|registered_groups|commands\\[|for command_info|for sub_group in /Users/manta/source/repos/manta/squadron/.venv/lib/python3.13/site-packages/typer"
  - "grep registered_commands|registered_groups|list_commands in /Users/manta/source/repos/manta/squadron/.venv/lib/python3.13/site-packages/typer"
  - "grep registered_commands|registered_groups|def list_commands in /Users/manta/source/repos/manta/squadron/.venv/lib/python3.13/site-packages/typer/main.py"
  - "grep def list_commands in /Users/manta/source/repos/manta/squadron/.venv/lib/python3.13/site-packages/typer/core.py"
  - "grep invoke_without_command|\"--resume\"|\"--instructions\"|\"--decision\"|\"--timeout\"|\"--post\"|\"--json\"|\"--restore\"|\"--key\"|\"--run-id\"|\"-p\" in /Users/manta/source/repos/manta/squadron/src/squadron/cli"
  - "grep @(review_app|runs_app|pr_app|stats_app|replay_app|benchmark_app|onboard_app|pipelines_app|models_app|auth_app|outcome_app|review_app)\\.(command|callback)\\( in /Users/manta/source/repos/manta/squadron/src/squadron/cli"
  - "grep (replay_app|benchmark_app|onboard_app|review_app|runs_app)\\.(command|callback)\\(\\s*\"?[a-z_-]*\"?\\)?\\s*\\(?|Typer\\(|invoke_without_command in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands"
  - "list_files src/squadron/pipeline/{run_lock,run_liveness,step_notice,run_outcome,failure_kind}.py in /Users/manta/source/repos/manta/squadron"
  - "list_files src/squadron/data/pipelines/*.yaml in /Users/manta/source/repos/manta/squadron"
  - "grep Any `sq run` whose pipeline commits|Implicit resume detection|Connecting providers|^## Exit codes|Launching from another program|Context Forge|Exit codes|not sandboxed|sandbox in /Users/manta/source/repos/manta/squadron"
  - "grep ^\\s*merge\\b|merge:|merge= in /Users/manta/source/repos/manta/squadron/src/squadron/data/pipelines"
  - "grep class CheckpointKind|class FailureKind|NOT_CONVERGING|USAGE_LIMIT|AGENT_QUESTION|PARENT_CONFLICT|COST_CAP|split_advised|resets_at|cost_cap in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline"
  - "grep whose pipeline commits|worktree|exit 2|one changing|orphaned in /Users/manta/source/repos/manta/squadron"
  - "grep ^## |^###  in /Users/manta/source/repos/manta/squadron/README.md"
  - "grep ^## |^### runs wait|^### review|^### overview|^## Unreleased|\\[Unreleased\\] in /Users/manta/source/repos/manta/squadron"
  - "grep own work|reviews its own|review its own|does not review|notice in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/step_notice.py"
  - "grep billing|subscription|allowance|cost|money in /Users/manta/source/repos/manta/squadron/docs/QUICKSTART.md"
  - "grep ^## |^### runs wait|^### review|^### overview|^## review in /Users/manta/source/repos/manta/squadron/docs/COMMANDS.md"
  - "grep RunLockHeldError|project_run_lock\\(|one mutating|project lock|run lock in /Users/manta/source/repos/manta/squadron"
  - "grep changing|checkout|worktree|parallel|at once in /Users/manta/source/repos/manta/squadron/docs/PIPELINES.md"
  - "grep RunLockError|RunLockHeldError|Exit\\(code=2\\)|exit_code=2|code=2 in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/run.py"
  - "grep ^## Run lock|^### Run lock|^#+ .*[Ll]ock|Run lock in /Users/manta/source/repos/manta/squadron/docs/PIPELINES.md"
  - "list_files tests/{__init__.py,conftest.py,docs/*.py,cli/__init__.py,providers/__init__.py,skills/__init__.py} in /Users/manta/source/repos/manta/squadron"
  - "grep ^from tests[\\.a-z_]* import|^from \\.[a-z_]+ import|^from (docs|cli|skills)[a-z_.]* import|sys\\.path in /Users/manta/source/repos/manta/squadron/tests"
  - "list_files {docs/AGENT-OVERVIEW.md,src/squadron/data/capabilities.toml,src/squadron/cli/commands/overview.py,tests/cli/test_overview.py,tests/docs/doc_examples.py,tests/docs/capability_texts.py} in /Users/manta/source/repos/manta/squadron"
  - "grep Multi-agent squadron CLI|registered_commands|list_commands|\\.registered_groups|\"--help\"|README\\.md|COMMANDS\\.md|CHANGELOG|force-include|force_include|pyproject in /Users/manta/source/repos/manta/squadron/tests"
  - "grep COMMANDS\\.md|README\\.md|CHANGELOG\\.md|AGENT-OVERVIEW|force-include|tomllib\\.load.*pyproject|\\[\"--help\"\\]|'--help'|\"--help\"|Multi-agent|registered_commands|list_commands in /Users/manta/source/repos/manta/squadron/tests"
  - "grep description|Use when|first line|splitlines\\(\\)\\[0\\]|\\.split\\(\"\\\\n\"\\)\\[0\\]|lines\\[0\\] in /Users/manta/source/repos/manta/squadron/tests"
  - "grep ^import|^from in /Users/manta/source/repos/manta/squadron/src/squadron/skills/manifest.py"
  - "list_files src/squadron/commands/** in /Users/manta/source/repos/manta/squadron"
  - "grep description|Use when|SKILL\\.md|commands/sq|\"sq\"\\s*/|read_text\\(\\)\\.(startswith|splitlines)|\\.md\"\\)\\.read_text in /Users/manta/source/repos/manta/squadron/tests/skills"
  - "grep commands/sq|commands/agents|SKILL\\.md|get_commands_source|_resolve_bundled|read_text\\(\\)\\.(startswith|splitlines) in /Users/manta/source/repos/manta/squadron/tests/metrology"
  - "grep commands|SKILL|README|docs/ in /Users/manta/source/repos/manta/squadron/tests/docs"
  - "grep def get_server_info|setting_sources|class ClaudeSDKClient|class ClaudeAgentOptions in /Users/manta/source/repos/manta/squadron/.venv/lib/python3.13/site-packages/claude_agent_sdk"
  - "list_files .venv/lib/python3.13/site-packages/claude_agent_sdk/**/*.py in /Users/manta/source/repos/manta/squadron"
  - "grep get_server_info|setting_sources|class ClaudeSDKClient|class ClaudeAgentOptions in /Users/manta/source/repos/manta/squadron/.venv/lib/python3.13/site-packages/claude_agent_sdk/client.py"
  - "grep get_server_info|setting_sources|class ClaudeAgentOptions in /Users/manta/source/repos/manta/squadron/.venv/lib/python3.13/site-packages/claude_agent_sdk/types.py"
  - "grep \\bbundled_path\\b|\\bload_capabilities\\b|SkillFrontmatterError|\\bfind_mismatches\\b|\\bread_skill_frontmatter\\b|\\bagents_twin_name\\b|\\bcapability_texts\\b|\\bdoc_examples\\b in /Users/manta/source/repos/manta/squadron"
  - "grep list_commands|sorted\\(|commands_panel|for command_name in /Users/manta/source/repos/manta/squadron/.venv/lib/python3.13/site-packages/typer/rich_utils.py"
sectionsInDocument: 14
sectionsCovered: 14
effort: xhigh
turns: 94
promptTokens: 4953371
cachedTokens: 4719091
cacheWriteTokens: 234216
completionTokens: 160481
durationSeconds: 638.6
costUsd: 0.737334
costBasis: provider
runId: run-20261225-tasks-plan-0c92a840
squadronVersion: 0.26.2
findings:
  - id: F001
    severity: concern
    category: test-isolation
    summary: "Task 1.2 does not say how to lay out the fake repository root"
    location: "project-documents/user/tasks/480-tasks.agent-overview.md:54-55"
  - id: F002
    severity: concern
    category: clarity
    summary: "Task 6.2 applies the \"drops what it repeats\" rule to four descriptions only"
    location: "project-documents/user/tasks/480-tasks.agent-overview.md:144-155"
  - id: F003
    severity: concern
    category: docs-accuracy
    summary: "Task 8.2 cites billing notes in docs/QUICKSTART.md that do not exist"
    location: "project-documents/user/tasks/480-tasks.agent-overview.md:193"
  - id: F004
    severity: note
    category: test-design
    summary: "Task 9.4 does not say how to make the page missing"
    location: "project-documents/user/tasks/480-tasks.agent-overview.md:224"
  - id: F005
    severity: note
    category: test-design
    summary: "Task 10.3 omits the whitespace rule D4 sets for the README"
    location: "project-documents/user/tasks/480-tasks.agent-overview.md:240"
  - id: F006
    severity: note
    category: coverage
    summary: "Task 3.3 checks the eleven names but not the fields slice 483 reads"
    location: "project-documents/user/tasks/480-tasks.agent-overview.md:97-101"
  - id: F007
    severity: note
    category: clarity
    summary: "Task 4.1 adds to a test file that no task creates"
    location: "project-documents/user/tasks/480-tasks.agent-overview.md:105"
  - id: F008
    severity: note
    category: scope
    summary: "Task 8 puts the page, fifteen code checks and three test sets in one task"
    location: "project-documents/user/tasks/480-tasks.agent-overview.md:189-203"
  - id: F009
    severity: note
    category: verification
    summary: "The Claude Code walkthrough step indexes `get_server_info()` without a None check"
    location: "project-documents/user/slices/480-slice.agent-overview.md:396-397"
  - id: F010
    severity: pass
    category: coverage
    summary: "Every success criterion and Test Cases line has a covering task"
    location: "project-documents/user/tasks/480-tasks.agent-overview.md"
  - id: F011
    severity: pass
    category: sequencing
    summary: "Sequencing, commit markers and stopping rules hold"
    location: "project-documents/user/tasks/480-tasks.agent-overview.md"
  - id: F012
    severity: pass
    category: docs-accuracy
    summary: "Names, paths and anchors the tasks cite match the code"
    location: "project-documents/user/tasks/480-tasks.agent-overview.md"
  - id: F013
    severity: pass
    category: test-coverage
    summary: "Existing tests affected by the changed texts are named, covered or unaffected"
    location: "project-documents/user/tasks/480-tasks.agent-overview.md"
---

# Review: tasks — slice 480

**Verdict:** CONCERNS
**Model:** claude-haiku-5-5

## Findings

### [CONCERN] Task 1.2 does not say how to lay out the fake repository root

Task 1.2 says to replace `_package_root()` with "a directory under `tmp_path`". The design (slice lines 269-270) makes the repository root the package root's `parent.parent`. If the fake package root is `tmp_path / "pkg"`, the "repository root" becomes `tmp_path.parent`, which is the per-session basetemp that every test's `tmp_path` sits in. The "found only at the repository root" and "in neither" cases would then write to or read from a directory other tests share. The task should say to build the package root two levels down, for example `tmp_path / "repo" / "src" / "squadron"`, with `commands/` placed under `tmp_path / "repo"`.

### [CONCERN] Task 6.2 applies the "drops what it repeats" rule to four descriptions only

Task 6.2 says what follows the new sentence "keeps any fact the sentence does not state, drops what it repeats". Per-file notes appear for four skills only. Five other descriptions repeat the new sentence heavily, and the list says nothing about trimming them: `commands/agents/sq-pr/SKILL.md:3` ("opens one from the current branch with a description assembled from the branch's own artifacts"), `sq-stats` (line 3, "Reports the tokens, turns, time, and cost…"), `sq-replay` (line 3), `sq-benchmark` (line 3) and `sq-review` (line 3, "Runs a squadron review — code, slice design, task plan…"). `sq-analysis` overlaps partly. Read literally, the list keeps the duplication the rule forbids. State the trim for each file, or say which parts to drop.

### [CONCERN] Task 8.2 cites billing notes in docs/QUICKSTART.md that do not exist

Searching `docs/QUICKSTART.md` for billing, subscription, allowance, cost and money finds one line, `docs/QUICKSTART.md:157`, which covers prompt-only pipelines drawing on subscription usage. There is no billing section. The claim is supported by `README.md:18` (subscriptions and API keys) and the "Connecting providers" section at `README.md:43`. The bullet should cite those instead, so the agent does not look for a section that is not there.

### [NOTE] Task 9.4 does not say how to make the page missing

In a checkout, `bundled_path()` falls back to the repository root, which holds `docs/AGENT-OVERVIEW.md`. Patching only the package lookup still finds the page, and deleting the real file would damage the checkout. The test should patch `squadron.cli.commands.overview.bundled_path` (the name `overview.py` imports) or replace `_package_root()` with a directory that has no page two levels up.

### [NOTE] Task 10.3 omits the whitespace rule D4 sets for the README

D4 (slice lines 179-180) says the README, page and Codex texts have runs of whitespace collapsed before the comparison. Task 8.3 states this for the page and Task 10.3 does not for the README. The current README paragraphs are single lines, so the test passes now, but the first rewrap of the new list would break it. Add "after runs of whitespace become one space" to 10.3.

### [NOTE] Task 3.3 checks the eleven names but not the fields slice 483 reads

The design's integration requirement (slice lines 314-316 and 349) is that slice 483 can build from `load_capabilities()` alone, which needs `name`, `does`, `use_when` and `commands` on each entry. Task 3.2 returns them, but 3.3 asserts only the names. Add assertions that each entry has a non-empty `does` and `use_when` and a non-empty tuple of `commands`.

### [NOTE] Task 4.1 adds to a test file that no task creates

Task 4.1 says "Add the coverage checks to `tests/docs/test_capability_texts.py`". Nothing before it creates that file. Task 5.1 names `tests/docs/capability_texts.py`, a helper module, and the Task 5.3 and 6.3 tests have no named home. The walkthrough (slice line 377) runs `test_capability_texts.py` by name. Say that 4.1 creates it, and say where the 5.3 and 6.3 tests go.

### [NOTE] Task 8 puts the page, fifteen code checks and three test sets in one task

Task 8 is the largest task. The claim checks in 8.2 decide what the page says, so they should come first. Splitting 8.2 into its own step that records each verified claim in D6, before 8.1 writes the page, would make the order explicit. Scope does not change.

### [NOTE] The Claude Code walkthrough step indexes `get_server_info()` without a None check

The installed SDK types `get_server_info()` as `dict[str, Any] | None` (`claude_agent_sdk/client.py:586`). The step does `info["commands"]` with no guard. Inside `async with` the result is normally set, so this is unlikely to trip. If it is `None`, the failure is a `TypeError` rather than a message. Task 13.2 (task file line 274) depends on this step. Add a guard that prints an error when the result is `None`.

### [PASS] Every success criterion and Test Cases line has a covering task

- Functional: byte-for-byte wheel output (9.5, 13.2 step 1), `sq --help` (9.3, 9.4, 13.2 step 2), seven sections and word limit (8.1, 8.3), README link (10.1, 10.3), Claude Code display (5.2, 5.3, 13.2 step 4), D9 check (12).
- Technical: command coverage (4.1, 4.2), one-sentence change (10.3), the single fallback (1.5 grep), existing tests (1.5, 2.3, 5.3, 6.3), validation (13.1), COMMANDS and CHANGELOG (11).
- All nine Test Cases lines (slice lines 431-440) map to tests in 3.3, 4.2, 5.3, 6.3, 7.2, 8.3 and 9.4.

### [PASS] Sequencing, commit markers and stopping rules hold

No cycles. Helpers come before their callers (1 before 9), the parser and twin rule before their uses (2 before 6), the loader before the coverage checks (3 before 4), the helpers before the page test (7 before 8), and the page before `sq overview` and the README (8 before 9 and 10). Commit markers sit after Tasks 1, 2, 4 (covering 3 and 4), 5, 6, 7, 8, 9, 10, 11, 12 and 13, each at a point where its tests pass. No task pushes, merges or hands a step to a person.

### [PASS] Names, paths and anchors the tasks cite match the code

Checked: `get_commands_source` (`cli/commands/install.py:37`); `_resolve_bundled` and its `importlib.resources` import (`skills/resolver.py:3, 73`); its users (`metrology/audit.py:44`, `tests/metrology/test_audit_skill_sync.py:29`, `tests/cli/test_doctor_checks.py:509`); `_FrontmatterProblem` and `_skill_frontmatter` (`skills/pack_layouts.py:121, 125`), with no other users; `dispatch_skill_name` (`pack_layouts.py:112`); `bundled_skill_names` and `bundle_subdirs` (`skills/targets.py:146, 167`); the test helpers `_skill_frontmatter` and `_claude_twins` (`tests/cli/test_install_commands.py:504, 522`); the Typer help and callback docstring (`cli/app.py:48, 108`); the pyproject force-include (`pyproject.toml:72-73`); `data_dir()` (`data/__init__.py:14`); all 11 `commands/sq/*.md` files and 11 `commands/agents/sq-*/SKILL.md` files; `commands/analysis/` with its two Codex twins under `analysis/agents/`; the "Run lock" section (`docs/PIPELINES.md:1257-1259`) and its exit 2 (`cli/commands/run.py:1291`); `CheckpointKind` (`pipeline/run_outcome.py:44`); `FailureKind` (`pipeline/failure_kind.py:28`); `merge` in P6, P56 and P456; the README sections and first code block (`README.md:5, 10-22, 409-417`); `docs/COMMANDS.md` `## review` (line 5) and `## runs wait` (754); CHANGELOG `[Unreleased]` (16). The `sq` flags named in D6 and D9 exist. The exceptions are the three CONCERNs above.

### [PASS] Existing tests affected by the changed texts are named, covered or unaffected

- `tests/skills/test_dispatcher_drift.py` and `test_dispatcher.py` parse only the "Valid skills:" line of `commands/sq/analysis.md` and the Codex skill, so the new first line and description do not affect them.
- `tests/cli/test_install_commands.py:1178-1223` (monitor tests) split on section headings, so they are unaffected.
- `test_help.py`, `test_summary_instructions.py`, `test_dispatch_run.py` and `test_fix_commands.py` check only the word "squadron" or hidden commands, so the new help text does not affect them.
- `test_install_commands.py:638-640` needs the README's "### Codex sandbox approval rule", which Task 10.2 leaves alone. `tests/skills/test_understand_install_guidance.py` checks README install commands, which 10.2 does not touch.

No existing test needs a change that the file does not name.

### Run Digest

- Response length: 18522 chars
- Response is newline-free: no
- Tool calls made: 93
- Tool calls failed: 1
- Stop reason: end_turn
- Output budget: backend default
- System prompt: preset+append
- Settings sources: none
- Reasoning characters: 0
- Effort: xhigh
- Turns: 94
- Tokens — prompt / cached / cache write / completion / reasoning: 4953371 / 4719091 / 234216 / 160481 / not computed
- Duration: 638.6 s
- Cost: $0.74 (provider)
- `## Summary` located: yes
- `## Findings` located: yes
- Finding-shaped matches — whole response: 13
- Finding-shaped matches — inside fences: 0
- Finding-shaped matches — in findings section: 13
- Finding-shaped matches — surviving validation: 13

## Resolution

- **Finding 1 (concern), fixed:** Task 1.2 now sets the fake package root to `tmp_path / "repo" / "src" / "squadron"`, so the repository root stays inside the test's own directory.
- **Finding 2 (concern), fixed:** Task 6.2 now says for each of the eleven skills what stays between the sentence and the "Use when" clause. Everything else there goes.
- **Finding 3 (concern), wrong, citation made exact:** the notes exist, in the section "Claude Agent SDK usage" of `docs/QUICKSTART.md` (subscription usage and the separate Agent SDK credit). Task 8.2 said only "billing notes"; it now names that section and the README's opening paragraph.
- **Finding 4 (note), rejected:** the Context Summary already says tests replace `_package_root()`, which covers a missing page. No material is added for a note.
- **Finding 5 (note), rejected:** D4 sets the whitespace rule for the README and governs the task.
- **Finding 6 (note), rejected:** the loader refuses a missing or empty `does`, `use_when` or `commands`, and Task 3.3 tests each refusal, so a shipped file that loads has them.
- **Finding 7 (note), fixed:** Task 4.1 now says it creates `tests/docs/test_capability_texts.py`. The home of the later comparison tests is left to the implementer; the design's walkthrough names that file.
- **Finding 8 (note), rejected:** Task 8.2 already says each claim is checked before it is written down. A split would not change the work.
- **Finding 9 (note), rejected:** the result is set inside `async with`, and a `None` would stop a one-time walkthrough step with an error, not pass it.
- **Findings 10 to 13 (pass):** no change needed.
  - Finding 10: every success criterion and test case has a task.
  - Finding 11: sequencing, commit markers and stopping rules hold.
  - Finding 12: names, paths and anchors match the code.
  - Finding 13: affected existing tests are covered.
