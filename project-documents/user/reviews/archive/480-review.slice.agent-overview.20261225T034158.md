---
docType: review
layer: project
reviewType: slice
slice: agent-overview
conventionsSource: none
projectRules: [general.md]
project: squadron
verdict: CONCERNS
verdictSource: stated
sourceDocument: project-documents/user/slices/480-slice.agent-overview.md
aiModel: claude-haiku-5-5
aiProfile: sdk
status: complete
dateCreated: 20261224
dateUpdated: 20261224
reviewedSha: 90e38cb1411e86191b400e44022489b5a9b5ba29
reviewedBlob: da79bf7aeca39b92a7f52842afde89271b8abf44
reviewedBlobCurrent: false
toolsGiven: [read_file, list_files, grep]
toolCallsMade: 77
injected:
  - key: input
    path: "project-documents/user/slices/480-slice.agent-overview.md"
    chars: 20803
    sha256: 855db6eabd577118668935fc49df1cde791db9ff7f0c61e3489a32a6372d8359
    whole: true
  - key: against
    path: "project-documents/user/architecture/480-arch.agent-facing-interface.md"
    chars: 20006
    sha256: b80e5c5a7d231ea236ba99af039fd5e2606d1d5265a6b5940bf659b9487c0e56
    whole: true
filesRead:
  - "project-documents/user/architecture/480-slices.agent-facing-interface.md"
  - "commands/sq/review.md"
  - "commands/sq/benchmark.md"
  - "commands/sq/replay.md"
  - "commands/sq/stats.md"
  - "commands/agents/sq-review/SKILL.md"
  - "pyproject.toml"
  - "src/squadron/cli/commands/install.py"
  - "src/squadron/skills/resolver.py"
  - "src/squadron/cli/app.py"
  - "tests/cli/test_command_gate_text.py"
  - "tests/cli/test_install_commands.py"
  - "src/squadron/documents/frontmatter.py"
  - "src/squadron/skills/manifest.py"
  - "src/squadron/cli/commands/run.py"
  - "src/squadron/cli/commands/runs.py"
  - "src/squadron/pipeline/run_wait.py"
  - ".venv/lib/python3.13/site-packages/claude_agent_sdk/client.py"
  - "tests/cli/test_help.py"
  - "tests/cli/test_command_surface.py"
  - "src/squadron/skills/pack_layouts.py"
  - "README.md"
  - "commands/sq/analysis.md"
  - "/Users/manta/.cache/uv/archive-v0/Byw-22eKM5XeoOx6/hatchling/builders/plugin/interface.py"
searches:
  - "list_files commands/**/*.md in /Users/manta/source/repos/manta/squadron"
  - "grep get_commands_source|_resolve_bundled|force-include|split_document|Run the following command and display in /Users/manta/source/repos/manta/squadron"
  - "grep def (_get_commands_source|get_commands_source|_resolve_bundled|split_document|load_skills|_load)|tomllib|Typer\\(|\"\"\"[^\"]*squadron\" *$ in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep Run the following command|startswith|commands/|twin|sq- in /Users/manta/source/repos/manta/squadron/tests"
  - "list_files src/squadron/data/* in /Users/manta/source/repos/manta/squadron"
  - "list_files {docs/*.md,CHANGELOG.md,README.md,AGENTS.md} in /Users/manta/source/repos/manta/squadron"
  - "grep disable-model-invocation|^--- in /Users/manta/source/repos/manta/squadron/commands"
  - "grep ^(---|description:|disable-model-invocation) in /Users/manta/source/repos/manta/squadron/commands/sq"
  - "grep get_commands_source|_resolve_bundled|monkeypatch.*(files|resources)|importlib\\.resources in /Users/manta/source/repos/manta/squadron/tests"
  - "grep bundle_subdirs|analysis in /Users/manta/source/repos/manta/squadron/src/squadron/skills/targets.py"
  - "grep ^def |^class |frontmatter|yaml in /Users/manta/source/repos/manta/squadron/src/squadron/skills/pack_layouts.py"
  - "grep \\.command\\(|add_typer|\"--resume\"|\"--run-id\"|\"--timeout\"|\"--json\" in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands"
  - "grep orphaned|isatty|exit_code=2|Exit\\(2\\)|ORPHANED =  in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "list_files **/P6* in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep timeout in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/run_wait.py"
  - "grep timeout in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/runs.py"
  - "grep merge|^name:|^params:|^  [a-z_]+:$ in /Users/manta/source/repos/manta/squadron/src/squadron/data/pipelines/P6.yaml"
  - "grep CONCERNS in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands"
  - "grep Verdict\\.(FAIL|CONCERNS)|Exit\\(\\s*(1|0)\\s*\\)|exit_code|verdict_exit in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/review.py"
  - "grep Multi-agent squadron|registered_commands|COMMANDS\\.md|README|--help|list_commands|typer\\.main\\.get_command in /Users/manta/source/repos/manta/squadron/tests"
  - "grep What Squadron does|It also opens|^``` in /Users/manta/source/repos/manta/squadron/README.md"
  - "grep \"--receipts-dir\"|\"--target\"|def install_commands in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands"
  - "grep def get_server_info|setting_sources|def process_alive in /Users/manta/source/repos/manta/squadron/.venv/lib"
  - "list_files **/claude_agent_sdk/__init__.py in /Users/manta/source/repos/manta/squadron/.venv"
  - "list_files **/hatchling/builders/config.py in /Users/manta/source/repos/manta/squadron/.venv"
  - "grep def project_run_lock|def _checkout_root|toplevel|rev-parse in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep def get_server_info|setting_sources:|--safe-mode|--no-session-persistence in /Users/manta/source/repos/manta/squadron/.venv/lib/python3.13/site-packages/claude_agent_sdk"
  - "grep def project_run_lock in /Users/manta/source/repos/manta/squadron/src"
  - "grep setting_sources|server_info in /Users/manta/source/repos/manta/squadron/.venv/lib/python3.13/site-packages/claude_agent_sdk"
  - "list_files **/* in /Users/manta/source/repos/manta/squadron/.venv/lib/python3.13/site-packages/claude_agent_sdk"
  - "grep ^\\s+(async )?def [a-z_]+\\(|^class |__version__|VERSION in /Users/manta/source/repos/manta/squadron/.venv/lib/python3.13/site-packages/claude_agent_sdk/client.py"
  - "grep safe-mode|no-session-persistence in /Users/manta/source/repos/manta/squadron/.venv/lib/python3.13/site-packages/claude_agent_sdk/_bundled/claude"
  - "grep version|0\\.2\\. in /Users/manta/source/repos/manta/squadron/.venv/lib/python3.13/site-packages/claude_agent_sdk/_version.py"
  - "grep setting_sources in /Users/manta/source/repos/manta/squadron/.venv/lib/python3.13/site-packages/claude_agent_sdk/types.py"
  - "grep --safe-mode in /Users/manta/source/repos/manta/squadron/.venv/lib/python3.13/site-packages/claude_agent_sdk/_bundled/claude"
  - "grep [ -~]{0,140}--safe-mode[ -~]{0,200} in /Users/manta/source/repos/manta/squadron/.venv/lib/python3.13/site-packages/claude_agent_sdk/_bundled/claude"
  - "grep [ -~]{0,60}(--bare|CLAUDE\\.md)[ -~]{0,160} in /Users/manta/source/repos/manta/squadron/.venv/lib/python3.13/site-packages/claude_agent_sdk/_bundled/claude"
  - "grep ^description:.*$ in /Users/manta/source/repos/manta/squadron/commands/agents"
  - "grep not sandboxed|unsandboxed|no sandbox in /Users/manta/source/repos/manta/squadron"
  - "grep \"--post\"|\"--tools\" in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/review_pr.py"
  - "list_files **/hatchling/builders/config.py in /Users/manta/.cache/uv"
  - "grep force_include|force-include in /Users/manta/.cache/uv/archive-v0/Byw-22eKM5XeoOx6/hatchling/builders"
  - "grep def recurse_forced_files in /Users/manta/.cache/uv/archive-v0/Byw-22eKM5XeoOx6/hatchling/builders/plugin/interface.py"
  - "grep def _exit_on|\"--param\"|\"-p\"|not sandboxed in /Users/manta/source/repos/manta/squadron"
  - "grep _app = typer\\.Typer\\( in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands"
  - "list_files src/squadron/{bundled,capabilities}.py in /Users/manta/source/repos/manta/squadron"
  - "list_files {src/squadron/cli/commands/overview.py,tests/docs/**,docs/AGENT-OVERVIEW.md} in /Users/manta/source/repos/manta/squadron"
  - "grep README|docs/|\\.md|glob|rglob|read_text in /Users/manta/source/repos/manta/squadron/tests/docs/test_pr_doc_examples.py"
  - "grep def _extract_examples|```|startswith|in line|re\\. in /Users/manta/source/repos/manta/squadron/tests/docs/test_pr_doc_examples.py"
sectionsInDocument: 33
sectionsCovered: 24
sectionsNotCovered:
  - "D1 \u2014 The capability file"
  - "D2 \u2014 The file alone says which capability a command belongs to"
  - "D3 \u2014 Ten capabilities"
  - "D4 \u2014 What each text must contain"
  - "D5 \u2014 How command files change"
  - "D6 \u2014 The page"
  - "D7 \u2014 `sq overview` and finding the page"
  - "D8 \u2014 The README"
  - "D9 \u2014 The fresh-agent check"
effort: xhigh
turns: 78
promptTokens: 4450091
cachedTokens: 4219777
cacheWriteTokens: 230250
completionTokens: 156748
durationSeconds: 643.4
costUsd: 0.682103
costBasis: provider
runId: run-20261225-slices-plan-2a7f93be
squadronVersion: 0.26.2
findings:
  - id: F001
    severity: concern
    category: design-logic
    summary: "Replay and benchmark first lines pass the 100-character cap, so the added sentence is cut"
    location: "project-documents/user/slices/480-slice.agent-overview.md:195-196"
  - id: F002
    severity: concern
    category: design-logic
    summary: "The Codex rewrite removes the text that tells similar skills apart"
    location: "project-documents/user/slices/480-slice.agent-overview.md:193-196"
  - id: F003
    severity: concern
    category: consistency
    summary: "Each Codex \"Use when\" clause is a second, unchecked copy of `use_when`"
    location: "commands/agents/sq-review/SKILL.md:3"
  - id: F004
    severity: concern
    category: accuracy
    summary: "The exemption reason misstates how the two `/analysis:` commands are installed"
    location: "src/squadron/skills/targets.py:167"
  - id: F005
    severity: concern
    category: accuracy
    summary: "D3 names command groups, which print help when run alone, where the page needs an action"
    location: "src/squadron/cli/commands/pr.py:46-50"
  - id: F006
    severity: concern
    category: under-specification
    summary: "The whitespace rule contradicts the wrapped-sentence test case"
    location: "project-documents/user/slices/480-slice.agent-overview.md:173"
  - id: F007
    severity: concern
    category: state
    summary: "Walkthrough step 3 edits the committed catalog in place, and the restore is not guarded"
    location: "project-documents/user/slices/480-slice.agent-overview.md:351-358"
  - id: F008
    severity: concern
    category: operator-walk
    summary: "Walkthrough step 5 needs a hand-copied file and shell variables from earlier blocks"
    location: "project-documents/user/slices/480-slice.agent-overview.md:386-397"
  - id: F009
    severity: concern
    category: verification
    summary: "The check's flags may not remove project and user instructions"
    location: "project-documents/user/slices/480-slice.agent-overview.md:388-393"
  - id: F010
    severity: concern
    category: interface
    summary: "The `bundled_path()` contract is unspecified for its three callers"
    location: "project-documents/user/slices/480-slice.agent-overview.md:246-248"
  - id: F011
    severity: concern
    category: interface
    summary: "The frontmatter interface names a private helper, and a third parser exists"
    location: "project-documents/user/slices/480-slice.agent-overview.md:79-80"
  - id: F012
    severity: concern
    category: verification
    summary: "The word limit and the seven-section list have no check"
    location: "project-documents/user/slices/480-slice.agent-overview.md:307"
  - id: F013
    severity: concern
    category: contract
    summary: "481, 482 and 484 gain a page-update duty their plan entries do not give"
    location: "project-documents/user/slices/480-slice.agent-overview.md:295"
    conflictsWith: "project-documents/user/architecture/480-slices.agent-facing-interface.md"
  - id: F014
    severity: concern
    category: proportionality
    summary: "The fresh-agent check is heavier than the plan asks"
    location: "project-documents/user/slices/480-slice.agent-overview.md:272-281"
  - id: F015
    severity: note
    category: under-specification
    summary: "D1's loader error list omits the length rule and the bad-file cases"
    location: "project-documents/user/slices/480-slice.agent-overview.md:131-132"
  - id: F016
    severity: note
    category: accuracy
    summary: "D2 says the slice plan was updated, and it was not"
    location: "project-documents/user/slices/480-slice.agent-overview.md:138-140"
  - id: F017
    severity: note
    category: verification
    summary: "`get_server_info()` can return None, and the walkthrough indexes it directly"
    location: "project-documents/user/slices/480-slice.agent-overview.md:376"
  - id: F018
    severity: note
    category: metadata
    summary: "`dateUpdated` is ahead of today's date"
    location: "project-documents/user/slices/480-slice.agent-overview.md:10"
  - id: F019
    severity: pass
    category: verification
    summary: "The command and skill inventory and the twin rule match the design"
    location: "project-documents/user/slices/480-slice.agent-overview.md:81-82"
  - id: F020
    severity: pass
    category: verification
    summary: "No Claude command starts with frontmatter, and the existing tests pin content, not the first line"
    location: "project-documents/user/slices/480-slice.agent-overview.md:190-192"
  - id: F021
    severity: pass
    category: verification
    summary: "A missing force-include source fails the wheel build"
    location: "project-documents/user/slices/480-slice.agent-overview.md:244-245"
---

# Review: slice — slice 480

**Verdict:** CONCERNS
**Model:** claude-haiku-5-5

## Findings

### [CONCERN] Replay and benchmark first lines pass the 100-character cap, so the added sentence is cut

Description: D3 caps a sentence at 100 characters because Claude Code cut a longer first line to 100 (L158-159). D5 adds a second sentence to the same first line for `/sq:replay` and `/sq:benchmark`, after the shared `compare-models` sentence, which is 70 characters: "Compares models by having each redo past work and judging the results." Any useful second sentence about what is redone takes the line well past 100, so the menu cuts it. The two commands then show the same description, which Value (L44-46) is meant to prevent. Fix: split `compare-models` into two capabilities, one per command, each with its own sentence of 100 characters or fewer.

### [CONCERN] The Codex rewrite removes the text that tells similar skills apart

Description: D5 replaces the first sentence of each Codex description and says "the text that tells similar skills apart ... stay[s]". In the shipped files that text is in the first sentence: `sq-monitor` ("drops the rest with a reason, and saves a session summary", `commands/agents/sq-monitor/SKILL.md:3`) and `sq-run` ("via the prompt-only executor", `commands/agents/sq-run/SKILL.md:3`). Replacing the sentence removes the difference. `sq-replay` and `sq-benchmark` (`commands/agents/sq-replay/SKILL.md:3`, `commands/agents/sq-benchmark/SKILL.md:3`) would start with the same sentence, which L161-162 rejects for `/sq:monitor`: "One shared sentence would make the two Codex skills hard to tell apart." Fix: keep the distinguishing clause in the rewritten sentence, and apply the split from the finding above.

### [CONCERN] Each Codex "Use when" clause is a second, unchecked copy of `use_when`

Description: D4 says the overview carries `use_when` "because it is the only text that states it" (L182-183). D5 keeps each Codex description's "Use when" clause (L193-194), and all 11 shipped descriptions have one. For review-work, the sq-review clause reads "Use when the user asks for any of these to be reviewed." The catalog's `use_when` (L121) reads "Use when work needs a second opinion from another model before it is built on or merged." Codex selects the skill on the description, while the page and 483's `instructions` use the catalog sentence, so an agent gets two different "when" statements for one capability. Fix: check the Codex clause against `use_when` as well, or drop the "only text" claim and accept the drift.

### [CONCERN] The exemption reason misstates how the two `/analysis:` commands are installed

Description: L163-165 say the two exempt commands "belong to a separately installed skill pack". The Claude target's bundle subdirs are `("sq", "analysis")`, so `sq install-commands` writes `analysis/*.md`. The receipt test asserts `analysis/` files are written (`tests/cli/test_install_commands.py:231`), and the twin rule iterates them (`tests/cli/test_install_commands.py:522-529`). The exemption still works, but the reason is wrong. Fix: say they are installed by `install-commands` alongside `sq/` and are exempt because no capability covers them.

### [CONCERN] D3 names command groups, which print help when run alone, where the page needs an action

Description: Most `commands` entries are Typer groups. `sq review`, `sq pr`, `sq stats`, `sq auth`, `sq replay`, `sq benchmark`, `sq runs` and `sq pipelines` all set `no_args_is_help=True`, so run alone they print help. D6 §2 asks for "the command to start with in a shell", and D9's accepted answers use subcommands (`sq review pr 42`, `sq stats run build-7`, `sq auth status`). As written, the open-pull-request entry would send an agent to `sq pr`, which does nothing. The "every `sq` command exists" check (L168) passes on group names, so nothing catches it. Fix: list the action subcommands (`sq pr show`, `sq pr create`, `sq review pr`, `sq stats run`, `sq auth status`, `sq runs list`) and have the test resolve those paths.

### [CONCERN] The whitespace rule contradicts the wrapped-sentence test case

Description: D4 says "wrapping and YAML folding do not matter" (L173). Test Cases L401 says a Claude command whose sentence wraps over two lines fails, because Claude Code shows only the first line. Both cannot hold for the Claude first line, and the implementer has to pick one. Fix: state the rule per text. A Claude command must carry its sentence in full on the first non-blank line. A Codex description is compared after whitespace is collapsed.

### [CONCERN] Walkthrough step 3 edits the committed catalog in place, and the restore is not guarded

Description: `sed -i.bak` rewrites `src/squadron/data/capabilities.toml`, and `mv` restores it on a later line with no `&&` or trap. If the shell is interrupted between the two, the tree keeps the altered sentence and a `.bak` file is left, and nothing in the design says how to recover. The design already provides an in-memory route: the comparison takes the catalog as an argument (L184-185). Fix: make step 3 a test that passes a changed copy of the catalog, or restore with `git checkout -- src/squadron/data/capabilities.toml`, and drop the `sed` and `mv` lines.

### [CONCERN] Walkthrough step 5 needs a hand-copied file and shell variables from earlier blocks

Description: L386 hands a person the job of saving "the eight tasks of D9, without the answers, as `$out/tasks.txt`". An agent can write that file itself. The block also uses `$out` from step 1 (L335) and `cd "$out"` (L389). In a fresh shell, `cd` goes nowhere useful and `cat page.md` runs in the wrong directory. The loop does not check `claude -p`'s exit status, so a failed call (not signed in, rate-limited) prints an error that could be recorded as an answer. Fix: write the page and `tasks.txt` in one block with explicit paths (a heredoc for the tasks), and stop the loop on a nonzero exit.

### [CONCERN] The check's flags may not remove project and user instructions

Description: D9 requires "no project or user instructions" (L268), and step 5 gets that from `--safe-mode`. In the Claude CLI bundled with the Agent SDK (`.venv/lib/python3.13/site-packages/claude_agent_sdk/_bundled/claude`), the text I could search describes `--safe-mode` in terms of hooks and plugins. The bundled text describes `--bare` as the mode that turns off CLAUDE.md auto-discovery, and it says `--bare` reads only `ANTHROPIC_API_KEY` or `apiKeyHelper`, never OAuth or the keychain. That would rule it out for an operator signed in with a subscription. I could not run `claude --help` here, so this is unverified. Fix: confirm the flags with `claude --help`, and either name the flag that removes CLAUDE.md or say that the user's CLAUDE.md still loads.

### [CONCERN] The `bundled_path()` contract is unspecified for its three callers

Description: The helper replaces two lookups that differ. `get_commands_source()` (src/squadron/cli/commands/install.py:37-57) requires the package `commands/` directory to exist and be non-empty (`any(pkg_path.iterdir())`), falls back to the repo root, and on a miss prints and raises `typer.Exit(1)`. `_resolve_bundled()` (src/squadron/skills/resolver.py:73-94) uses `importlib.resources.as_file`, requires `is_dir()`, and raises `SkillSourceError`. The new page is a file, so an `is_dir()` check would reject it. The design does not say what the helper returns on a miss, whether it accepts files as well as directories, or how an empty directory is treated. Step 1 keeps the existing tests unchanged (L413), so a wrong unification would change install behaviour with no failing test. Fix: give the signature (for example `bundled_path(relative: str) -> Path | None`), say it accepts files and directories, and say how an empty directory is treated.

### [CONCERN] The frontmatter interface names a private helper, and a third parser exists

Description: "the skill frontmatter parsing in `skills/pack_layouts.py`" names no function. The only candidate, `_skill_frontmatter` (src/squadron/skills/pack_layouts.py:125), is private and raises the private `_FrontmatterProblem` (line 121). The tests already have a different copy, `_skill_frontmatter` in tests/cli/test_install_commands.py:504-519, which finds the fence differently and does not tolerate the leading HTML comment that `pack_layouts` does. The new test would have to import a private name across modules or add a fourth parser. Fix: name the function, make it public (or move it into `squadron.documents`), and have both the new test and `test_install_commands.py` use it.

### [CONCERN] The word limit and the seven-section list have no check

Description: Success Criteria L307 requires "the seven sections of D6 and ... within its word limit" (1,200 words, L205). No Test Case (L399-407) and no walkthrough step checks either. The limit exists because the page is loaded into an agent's context, and 481, 482 and 484 each add to the page (L295), so growth is ordinary use. Fix: add a Test Case line and a check in `tests/docs/test_capability_texts.py` that the page has the seven `##` headings in order and at most 1,200 words.

### [CONCERN] 481, 482 and 484 gain a page-update duty their plan entries do not give

Description: L295 says 481, 482 and 484 "each update the page", and L227 says 482 "changes this and updates the page". The plan's entries for those slices (plan lines 39-55, 61-77, 98-113) name no page update, and the plan says 480 provides only the capability file, read by 483 (plan line 35). Either the duty belongs in those plan entries, which changes their contract, or the design should not impose it. Fix: add the duty to those three entries with 480 as a named dependency, or remove L227 and L295 and let each slice own its page update when it is planned.

### [CONCERN] The fresh-agent check is heavier than the plan asks

Description: The plan asks for "a few example tasks" and one decline (plan line 33). D9 runs eight tasks on two models, repeats the whole check after any miss, and records every answer. Cut to five tasks: keep #1 (review), #3 (pipeline), #4 (check), #5 (hand-off) and #8 (decline). That covers each kind of request the page must route, and #2, #6 and #7 test commands already covered by the other rows.

### [NOTE] D1's loader error list omits the length rule and the bad-file cases

Description: D1 lists what `load_capabilities()` raises for (unknown key, empty value, repeated name, command listed twice). It omits the 100-character rule that D3 says the loader enforces (L158-159) and Test Cases L405 expects. It also says nothing about a missing file, a TOML syntax error, or a wrong type such as `commands = "sq review"`. A malformed file is an edit-time case, so this is a NOTE. Add the length rule to the list, and one Test Cases line for a missing or malformed file.

### [NOTE] D2 says the slice plan was updated, and it was not

Description: "The architecture and the slice plan are updated to say this." The architecture does say it (480-arch line 125). The slice plan does not say that command files carry only the sentence. Either add it to the plan or drop "and the slice plan".

### [NOTE] `get_server_info()` can return None, and the walkthrough indexes it directly

Description: `ClaudeSDKClient.get_server_info()` returns `dict | None` (`claude_agent_sdk/client.py:586-610`), and the walkthrough does `info["commands"]`. After `async with` the connection is normally made, so this is unlikely, but a guard with a clear error would make a failure readable. The methods the walkthrough needs do exist in SDK 0.2.204 (`client.py:586`, and `setting_sources` at `types.py:2967`).

### [NOTE] `dateUpdated` is ahead of today's date

Description: `dateUpdated: 20261225`, but today is 2026-12-24. Correct the date.

### [PASS] The command and skill inventory and the twin rule match the design

Description: `commands/sq/` holds 11 files and `commands/agents/sq-*/SKILL.md` holds 11 skills, with the names the design uses. The two exempt commands and their skills are under `commands/analysis/`. The twin rule is `tests/cli/test_install_commands.py:522-547`. `docs/COMMANDS.md` and `CHANGELOG.md` exist. The new files (`src/squadron/bundled.py`, `src/squadron/capabilities.py`, `src/squadron/cli/commands/overview.py`, `docs/AGENT-OVERVIEW.md`) do not exist yet, and `tests/docs/` exists with `__init__.py`.

### [PASS] No Claude command starts with frontmatter, and the existing tests pin content, not the first line

Description: None of the 11 `commands/sq/*.md` files starts with `---`, so "No frontmatter is added" holds. `tests/cli/test_command_gate_text.py` and `test_command_surface.py` check substrings and flags, so a new first line keeps them passing. `tests/cli/test_benchmark_slash_command.py:61` asserts `startswith` the old line, as D5 says. `tests/docs/test_pr_doc_examples.py` reads only `sq pr` and `sq review pr` lines inside bash fences, and the design adds none.

### [PASS] A missing force-include source fails the wheel build

Description: The hatchling in the local uv cache raises `FileNotFoundError` for a force-include source that is neither a file nor a directory (`hatchling/builders/plugin/interface.py:246-248`), so D7's claim holds. `pyproject.toml:72-73` uses the same mapping form the design adds.

### Run Digest

- Response length: 27863 chars
- Response is newline-free: no
- Tool calls made: 77
- Tool calls failed: 0
- Stop reason: end_turn
- Output budget: backend default
- System prompt: preset+append
- Settings sources: none
- Reasoning characters: 0
- Effort: xhigh
- Turns: 78
- Tokens — prompt / cached / cache write / completion / reasoning: 4450091 / 4219777 / 230250 / 156748 / not computed
- Duration: 643.4 s
- Cost: $0.68 (provider)
- `## Summary` located: yes
- `## Findings` located: yes
- Finding-shaped matches — whole response: 21
- Finding-shaped matches — inside fences: 0
- Finding-shaped matches — in findings section: 21
- Finding-shaped matches — surviving validation: 21
