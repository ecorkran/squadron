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
reviewedSha: 3ce363f3c4e21052322147546ce602f1ba09a47c
reviewedBlob: 832815c879c45bcdca6f8a946113e2f7c0e1521a
reviewedBlobCurrent: false
revision_number: 1
toolsGiven: [read_file, list_files, grep]
toolCallsMade: 59
injected:
  - key: input
    path: "project-documents/user/slices/480-slice.agent-overview.md"
    chars: 22699
    sha256: 741e8452755ca92f3152edb45669434382b94bedb4b628a43ae761834275756d
    whole: true
  - key: against
    path: "project-documents/user/architecture/480-arch.agent-facing-interface.md"
    chars: 20006
    sha256: b80e5c5a7d231ea236ba99af039fd5e2606d1d5265a6b5940bf659b9487c0e56
    whole: true
filesRead:
  - "src/squadron/skills/pack_layouts.py"
  - "src/squadron/cli/app.py"
  - "pyproject.toml"
  - "src/squadron/cli/commands/install.py"
  - "src/squadron/skills/resolver.py"
  - "tests/cli/test_install_commands.py"
  - "tests/cli/test_benchmark_slash_command.py"
  - "tests/cli/test_command_gate_text.py"
  - "tests/cli/test_command_surface.py"
  - "project-documents/user/architecture/480-slices.agent-facing-interface.md"
  - "src/squadron/cli/commands/onboard.py"
  - "tests/cli/test_help.py"
  - "src/squadron/documents/frontmatter.py"
  - ".venv/lib/python3.13/site-packages/claude_agent_sdk/client.py"
  - "src/squadron/cli/commands/runs.py"
  - "src/squadron/cli/commands/run.py"
  - "src/squadron/cli/commands/review_pr.py"
  - "README.md"
  - "tests/docs/test_pr_doc_examples.py"
  - "CHANGELOG.md"
  - "commands/sq/auth.md"
searches:
  - "list_files {src/squadron/data/*,src/squadron/capabilities.py,src/squadron/bundled.py,src/squadron/cli/app.py,src/squadron/cli/commands/overview.py,src/squadron/skills/pack_layouts.py,pyproject.toml,docs/*.md,CHANGELOG.md,README.md,tests/docs/*} in ."
  - "grep _skill_frontmatter|SkillFrontmatterError|get_commands_source|_resolve_bundled|SkillSourceError|force-include|bundled_path|read_skill_frontmatter in ."
  - "list_files {commands/**/*.md,tests/**/test_install_commands.py,tests/**/test_benchmark_slash_command.py,tests/**/test_command_gate_text.py,tests/**/test_command_surface.py} in ."
  - "grep _skill_frontmatter|SkillFrontmatterError|get_commands_source|_resolve_bundled|SkillSourceError|force-include|bundled_path|read_skill_frontmatter in /Users/manta/source/repos/manta/squadron"
  - "grep \\.command\\(|add_typer\\(|typer\\.Typer\\(|callback\\( in /Users/manta/source/repos/manta/squadron/src/squadron/cli"
  - "grep README|COMMANDS\\.md|CHANGELOG|Multi-agent squadron|--help|force-include|AGENT-OVERVIEW|overview in /Users/manta/source/repos/manta/squadron/tests"
  - "list_files {project-documents/user/slices/480*,project-documents/user/architecture/480*,project-documents/user/architecture/*.md,.venv/lib/python3*/site-packages/claude_agent_sdk/client.py,.venv/lib/python3*/site-packages/hatchling/builders/*.py} in ."
  - "grep get_server_info|safe-mode|no-session-persistence|setting_sources in /Users/manta/source/repos/manta/squadron"
  - "grep ^(---|description:|name:|disable-model-invocation) in /Users/manta/source/repos/manta/squadron/commands"
  - "grep get_server_info|no-session-persistence|safe-mode in /Users/manta/source/repos/manta/squadron/.venv/lib/python3.13/site-packages/claude_agent_sdk"
  - "grep server_info|def get_server|class ClaudeSDKClient in /Users/manta/source/repos/manta/squadron/.venv/lib/python3.13/site-packages/claude_agent_sdk"
  - "grep bundle_subdirs|agents_roots|def _agents_roots in /Users/manta/source/repos/manta/squadron"
  - "grep \"--resume\"|\"--run-id\"|\"--timeout\"|\"--json\"|exit_code=2|Exit\\(code=2\\)|Exit\\(2\\)|CONCERNS in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "list_files {/Users/manta/.local/bin/claude,/usr/local/bin/claude,/opt/homebrew/bin/claude,/Users/manta/.claude/local/claude,/Users/manta/.local/share/claude/versions/*} in ."
  - "grep class ClaudeSDKClient|async def get_|def get_server|ClaudeSDKClient in /Users/manta/source/repos/manta/squadron/.venv/lib/python3.13/site-packages/claude_agent_sdk/client.py"
  - "grep timeout in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/run_wait.py"
  - "grep typer\\.Exit\\(|raise Exit|exit_code|Verdict\\. in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands"
  - "grep name: P6|merge|^\\s+- name: merge|default: true in /Users/manta/source/repos/manta/squadron/src/squadron/data"
  - "grep README|COMMANDS\\.md|CHANGELOG|docs/|\"docs\"|\\.md\"\\) in /Users/manta/source/repos/manta/squadron/tests"
  - "grep ^(#{1,3} |```) in /Users/manta/source/repos/manta/squadron/README.md"
  - "grep ^#{1,3} |It also opens|Squadron does|^\\S.{0,40}$ in /Users/manta/source/repos/manta/squadron/docs/COMMANDS.md"
  - "grep It also opens|reviews pull requests|^\\*\\*(Reviews|Pipelines|Handoffs|Accounts|Using)|same commands in /Users/manta/source/repos/manta/squadron/README.md"
  - "grep Run the following command|Use when|\\\"description\\\"|description\\b.*==|startswith\\(|_FrontmatterProblem in /Users/manta/source/repos/manta/squadron/tests"
  - "grep Run the following command and display the results in /Users/manta/source/repos/manta/squadron/commands/sq"
  - "grep tomllib|skills\\.toml|models\\.toml in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep merge in /Users/manta/source/repos/manta/squadron/src/squadron/data/pipelines/P6.yaml"
  - "list_files {/Users/manta/.cache/uv/**/hatchling/builders/plugin/interface.py,/Users/manta/.cache/uv/**/hatchling/builders/wheel.py,.venv/lib/python3.13/site-packages/claude_agent_sdk/_bundled/*,.venv/lib/python3.13/site-packages/claude_agent_sdk/_internal/transport/*.py} in ."
  - "grep --safe-mode|--no-session-persistence|--bare\\b|--system-prompt in /Users/manta/source/repos/manta/squadron/.venv/lib/python3.13/site-packages/claude_agent_sdk/_bundled/claude"
  - "grep \\-\\-safe-mode in /Users/manta/source/repos/manta/squadron/.venv/lib/python3.13/site-packages/claude_agent_sdk/_bundled/claude"
  - "grep \\-\\-no-session-persistence in /Users/manta/source/repos/manta/squadron/.venv/lib/python3.13/site-packages/claude_agent_sdk/_bundled/claude"
  - "grep .{0,120}--safe-mode.{0,200} in /Users/manta/source/repos/manta/squadron/.venv/lib/python3.13/site-packages/claude_agent_sdk/_bundled/claude"
  - "grep .{0,160}(safe mode|--safe-mode)[^\\n]{0,40}(CLAUDE\\.md|memory|instructions|settings).{0,120} in /Users/manta/source/repos/manta/squadron/.venv/lib/python3.13/site-packages/claude_agent_sdk/_bundled/claude"
  - "grep .{0,200}CLAUDE\\.md auto-discovery.{0,200}|Minimal mode.{0,250} in /Users/manta/source/repos/manta/squadron/.venv/lib/python3.13/site-packages/claude_agent_sdk/_bundled/claude"
  - "grep CLAUDE_CONFIG_DIR in /Users/manta/source/repos/manta/squadron/.venv/lib/python3.13/site-packages/claude_agent_sdk/_bundled/claude"
  - "grep twin|parity|identical|same body|body of in /Users/manta/source/repos/manta/squadron/tests"
sectionsInDocument: 33
sectionsCovered: 33
effort: xhigh
turns: 60
promptTokens: 2896608
cachedTokens: 2690788
cacheWriteTokens: 205776
completionTokens: 146098
durationSeconds: 599.8
costUsd: 0.58298
costBasis: provider
runId: run-20261225-slices-plan-2a7f93be
squadronVersion: 0.26.2
findings:
  - id: F001
    severity: concern
    category: walkthrough
    summary: "Step 5 keeps calling the model after `sq overview` fails"
    location: "project-documents/user/slices/480-slice.agent-overview.md:399-410"
  - id: F002
    severity: concern
    category: verification
    summary: "The fresh-agent check's isolation is asserted, not shown"
    location: "project-documents/user/slices/480-slice.agent-overview.md:282-284, 408-410"
  - id: F003
    severity: concern
    category: under-specification
    summary: "The \"not a help-only group\" rule cannot be implemented as written, and it rejects `sq onboard`"
    location: "project-documents/user/slices/480-slice.agent-overview.md:172-174"
  - id: F004
    severity: concern
    category: consistency
    summary: "The page's per-capability entry cannot produce two of the five accepted answers"
    location: "project-documents/user/slices/480-slice.agent-overview.md:133-134, 151, 219-221, 288-289"
  - id: F005
    severity: concern
    category: test-coverage
    summary: "Nothing tests the page's command examples"
    location: "project-documents/user/slices/480-slice.agent-overview.md:416-426"
  - id: F006
    severity: concern
    category: integration
    summary: "The page's limits describe today's code, and the slices that change them are not named"
    location: "project-documents/user/slices/480-slice.agent-overview.md:236-239, 299-305"
  - id: F007
    severity: note
    category: wrong-claim
    summary: "`SkillFrontmatterError` does not exist; the parser's error is `_FrontmatterProblem`"
    location: "src/squadron/skills/pack_layouts.py:121-125"
  - id: F008
    severity: note
    category: wrong-claim
    summary: "\"An empty directory counts as missing, as it does today\" is true on one branch only"
    location: "src/squadron/cli/commands/install.py:46-54"
  - id: F009
    severity: note
    category: implementation-detail
    summary: "`typer.echo` adds a newline, so \"byte for byte\" needs a raw write"
    location: "project-documents/user/slices/480-slice.agent-overview.md:252-253, 315"
  - id: F010
    severity: note
    category: error-handling
    summary: "Failure modes for the two new read paths are not enumerated"
    location: "project-documents/user/slices/480-slice.agent-overview.md:135-136, 252-253"
  - id: F011
    severity: note
    category: test-coverage
    summary: "Loader rules miss a command that is both listed and exempt, and \"listed twice\" is ambiguous"
    location: "project-documents/user/slices/480-slice.agent-overview.md:135-136, 169-171"
  - id: F012
    severity: note
    category: wrong-claim
    summary: "The data flow shows only `commands/agents/*/SKILL.md`; the analysis Codex skills live in a second root"
    location: "project-documents/user/slices/480-slice.agent-overview.md:105"
  - id: F013
    severity: note
    category: docs
    summary: "The CHANGELOG line omits the `--ide` value Codex users need"
    location: "project-documents/user/slices/480-slice.agent-overview.md:332-333"
  - id: F014
    severity: note
    category: under-specification
    summary: "The page's section headings have no exact text, so the section test cannot be written as stated"
    location: "project-documents/user/slices/480-slice.agent-overview.md:216-230, 423"
  - id: F015
    severity: note
    category: unverified
    summary: "The force-include claim is unverified"
    location: "project-documents/user/slices/480-slice.agent-overview.md:254-255"
  - id: F016
    severity: note
    category: convention
    summary: "The page omits the frontmatter the project convention asks for"
    location: "project-documents/user/slices/480-slice.agent-overview.md:214-216"
  - id: F017
    severity: note
    category: proportionality
    summary: "Restated prose, and a superseded history sentence, can be cut"
    location: "project-documents/user/slices/480-slice.agent-overview.md:30-49, 141-144"
  - id: F018
    severity: note
    category: walkthrough
    summary: "Walkthrough steps 1 and 2 have two fragile spots"
    location: "project-documents/user/slices/480-slice.agent-overview.md:346-348, 357"
  - id: F019
    severity: pass
    category: alignment
    summary: "Architecture alignment"
    location: "project-documents/user/slices/480-slice.agent-overview.md:30-37, 303-305"
  - id: F020
    severity: pass
    category: existing-code
    summary: "Existing-code claims that hold"
    location: "project-documents/user/slices/480-slice.agent-overview.md:149-161, 200-209, 254-265"
---

# Review: slice — slice 480

**Verdict:** CONCERNS
**Model:** claude-haiku-5-5

## Findings

### [CONCERN] Step 5 keeps calling the model after `sq overview` fails

Line 399 chains the page write to the task append with `&&`. If `sq overview` fails (Test Cases line 425 covers a missing page), the append is skipped, but line 408 still runs `claude -p` on an empty `prompt.md`. The `|| echo "CHECK DID NOT RUN"` on line 410 fires only when `claude` exits non-zero. So an empty or error-text answer file can be printed as the check's answers, which contradicts line 413. Fix: guard the page write on its own (`uv run sq overview > "$check/prompt.md" || { echo "CHECK DID NOT RUN"; exit 1; }`), then append the tasks in a separate statement.

### [CONCERN] The fresh-agent check's isolation is asserted, not shown

D9 requires "no project or user instructions", and step 5 relies on `--safe-mode`. In the bundled binary (`.venv/lib/python3.13/site-packages/claude_agent_sdk/_bundled/claude`), `--safe-mode` is described in terms of hooks, plugins and auto-memory. CLAUDE.md auto-discovery is documented only for `--bare`, which also accepts only API-key auth (OAuth and keychain are never read). Squadron users sign in with subscriptions, so `--bare` is not a drop-in. A user-level `~/.claude/CLAUDE.md` could reach the model, and the check could pass for the wrong reason. Fix: point `CLAUDE_CONFIG_DIR` at an empty directory for the probe (the binary reads that variable; confirm auth still works), and record one control run with the same five tasks and no page. The check counts only if the control does not already get the tasks right.

### [CONCERN] The "not a help-only group" rule cannot be implemented as written, and it rejects `sq onboard`

D3 lists `sq onboard` for `onboard-project` (line 156). The test must check that each `sq` entry is "not a help-only group". `sq onboard` is a Typer group whose callback prints the adoption report when no subcommand is given (`src/squadron/cli/commands/onboard.py:78-96`). `sq review` is a group with no callback, so it only prints help (`src/squadron/cli/commands/review.py:118`). A test that rejects every group fails `sq onboard`. A test that accepts every group passes `sq review`. Define the rule, for example: a group passes only when its callback does work without a subcommand.

### [CONCERN] The page's per-capability entry cannot produce two of the five accepted answers

D1 says the first entry is the one to start with, and D6 section 2 asks for "the command to start with" per capability. For review-work that is `sq review code` (line 151). D9's only accepted answer for task 1 (line 288) is `sq review pr 42`, so the page as specified gets task 1 wrong by construction. Task 2 (line 289) needs `sq run P6 152`, but no part of D6 requires the page to name P6. Section 4 lists "a review loop, a custom pipeline" with no pipeline name. Fix: section 2 lists each shipped command of the capability with the task it serves, so `sq review pr <n>` appears under review-work and `sq run P6 <slice>` under run-pipeline. "First entry" becomes a default, not the only entry.

### [CONCERN] Nothing tests the page's command examples

The page's bash examples are what an agent copies: section 4's examples, and section 5's `sq runs wait <id> --timeout 0 --json` and `sq run --resume <id>`. The project's `tests/docs/test_pr_doc_examples.py:21-29` parses bash examples against the Click tree so that "examples run as written" is held mechanically, for README, COMMANDS and QUICKSTART. The page is not in that list, and the filter covers only `sq review pr` and `sq pr`. No Test Cases line covers the page. Fix: add `docs/AGENT-OVERVIEW.md` to `_DOCS`, widen the prefix to `sq`, and add one Test Cases line: every `sq` line in a bash block of the page resolves to a registered command, and each `--flag` is a registered option of it.

### [CONCERN] The page's limits describe today's code, and the slices that change them are not named

Lines 236-237 ("A run belongs to the process that started it and ends with it") and 238-239 describe the current code. Slice 482 (background runs, `project-documents/user/architecture/480-slices.agent-facing-interface.md:61-77`) makes the first statement untrue for its form. Slice 484 (background reviews, same file lines 98-113) adds review ids that section 5 would need to cover. Integration Points names only 483. The D4 test checks only `does` and `use_when`, so after 482 nothing catches a stale limit. Fix: name 482 and 484 under Provides as updating D6 sections 2 and 5 and the limit lines when they land, or scope the limits to foreground runs now.

### [NOTE] `SkillFrontmatterError` does not exist; the parser's error is `_FrontmatterProblem`

Lines 80-82 of the design name the parser's error `SkillFrontmatterError`. The existing class is `_FrontmatterProblem` (`pack_layouts.py:121`), raised at lines 136, 140 and 142 and caught in `_skill_dir_problems` at line 162. The design should say: rename the class, update that catch, and state whether the new class subclasses `SkillSourceError`. That decides whether it can escape a caller.

### [NOTE] "An empty directory counts as missing, as it does today" is true on one branch only

Line 258 of the design says the helper's empty-directory rule matches `get_commands_source()` today. Only the package branch checks `any(pkg_path.iterdir())` (`install.py:47`). The dev fallback returns `repo_root/commands` on `is_dir()` alone (`install.py:53`), and `_resolve_bundled` checks only `is_dir()` (`resolver.py:77, 89`). One helper for all three would add an emptiness rule to two branches that lack it. Development step 1 says the existing tests stay unchanged, and no test covers an empty directory, so the change would not surface. Name it as a behaviour change, or drop it.

### [NOTE] `typer.echo` adds a newline, so "byte for byte" needs a raw write

`typer.echo` and `click.echo` append a newline by default. A page that already ends in a newline gains a blank line, and the walkthrough's `diff` then fails. Say the bytes go to stdout unchanged (raw write to stdout), so the requirement is met as written.

### [NOTE] Failure modes for the two new read paths are not enumerated

`sq overview` handles only a missing page. A directory at the path, an unreadable or non-UTF-8 file, and a closed stdout (`sq overview | head -1` raises `BrokenPipeError`) all produce a traceback. `load_capabilities()` names the file only for the listed validation errors. A malformed TOML file raises `tomllib.TOMLDecodeError` without the file name, and a missing file raises `FileNotFoundError`. Add a Test Cases line for each case a user can hit. The broken pipe is the most likely.

### [NOTE] Loader rules miss a command that is both listed and exempt, and "listed twice" is ambiguous

The architecture requires each command to be "under one capability, or exempt" (`480-arch.agent-facing-interface.md:125`). Line 136 says "a command listed twice" without saying whether that means across capabilities, within one, or across the exempt list. Nothing refuses a command that is both listed and exempt. Add both cases to the loader rules and to Test Cases.

### [NOTE] The data flow shows only `commands/agents/*/SKILL.md`; the analysis Codex skills live in a second root

The Codex tree has two roots, `agents` and `analysis/agents` (`src/squadron/skills/targets.py:183`). The twins of the two exempt commands are `commands/analysis/agents/analysis-*/SKILL.md`. The test must enumerate both roots, as `_agents_roots()` does in `tests/cli/test_install_commands.py:479-486`.

### [NOTE] The CHANGELOG line omits the `--ide` value Codex users need

"installed commands get the new text with `sq install-commands`" is incomplete for Codex. A Codex install is refreshed with `sq install-commands --ide codex` (`src/squadron/cli/commands/install.py:84-88`). Name both targets.

### [NOTE] The page's section headings have no exact text, so the section test cannot be written as stated

D6 names the seven sections as bold labels, and line 423 fails a page with "a section missing or out of order". Without the heading strings the test has nothing to match. Give the exact `##` text for each section, and say how words are counted for the 1,200 limit.

### [NOTE] The force-include claim is unverified

Line 255 says a missing source "fails the build". I could not find hatchling's source to confirm this, since it is not in the uv cache or the project venv. If a missing source is silently skipped, a wheel can ship without the page, and only manual walkthrough step 1 would catch it. Verify the claim, or add an automated check that the built wheel contains `squadron/docs/AGENT-OVERVIEW.md`.

### [NOTE] The page omits the frontmatter the project convention asks for

The project's general rules say markdown documents carry YAML frontmatter. D6 says the page has none, "as in the README and docs/COMMANDS.md". Both of those also lack it, so the precedent is real. State the exception and its reason (`sq overview` prints the file whole) once.

### [NOTE] Restated prose, and a superseded history sentence, can be cut

Overview and Value restate the slice plan's Value and Scope. The first two sentences of D2 describe an earlier architecture; the current architecture already says command files do not repeat the mapping (`480-arch.agent-facing-interface.md:125`). Cut each to a line. This does not change scope.

### [NOTE] Walkthrough steps 1 and 2 have two fragile spots

Step 1 uses `repo=$PWD` and `uv build` from the current directory, but only step 5 says "Run from the repository root". Step 2's `grep "sq overview"` can miss a line that Rich wraps when output is piped. State the root for step 1, and set `COLUMNS` wide enough in step 2.

### [PASS] Architecture alignment

The design follows the architecture (`480-arch.agent-facing-interface.md:125` and the slice plan `480-slices.agent-facing-interface.md:24-37`). It has one capability file (D1), commands listed under one capability or exempt (D2 and D3), the page, `sq overview`, the README link and the package entry (D6 to D8), a comparison test that names every mismatch (D4), and the 483 contract (lines 303-305). Leaving `tools` out of the file defers to 483, as the slice plan's "the commands that provide it" does. The `parent:` field points at the slice plan, as expected.

### [PASS] Existing-code claims that hold

Checked against the code and found accurate: the 11 `commands/sq/*.md` files and 11 `commands/agents/sq-*/SKILL.md` files, with no frontmatter on the Claude side; every `sq` command in D3 exists (`review code/slice/tasks/arch/pr`, `runs wait --timeout`, `run --resume` and `--run-id`, `replay judge/report`, `stats slice`, and `onboard` as a callback group); the three quoted first lines (`benchmark.md`, `replay.md`, `stats.md`); `test_benchmark_slash_command.py:61`; `pyproject.toml:72-73`; both help texts at `app.py:48` and `app.py:108`; README lines 10-22 for D8; `CHANGELOG.md`'s `## [Unreleased]`; `sq-monitor` and `sq-run` descriptions carrying the phrases D5 says they keep; and `sdk.get_server_info()` in the installed SDK (`client.py:586`). No existing test compares a Claude command body with its Codex twin, and `test_command_gate_text.py` and `test_command_surface.py` find sections by heading, which a new first line does not change.

### Run Digest

- Response length: 23429 chars
- Response is newline-free: no
- Tool calls made: 59
- Tool calls failed: 0
- Stop reason: end_turn
- Output budget: backend default
- System prompt: preset+append
- Settings sources: none
- Reasoning characters: 0
- Effort: xhigh
- Turns: 60
- Tokens — prompt / cached / cache write / completion / reasoning: 2896608 / 2690788 / 205776 / 146098 / not computed
- Duration: 599.8 s
- Cost: $0.58 (provider)
- `## Summary` located: yes
- `## Findings` located: yes
- Finding-shaped matches — whole response: 20
- Finding-shaped matches — inside fences: 0
- Finding-shaped matches — in findings section: 20
- Finding-shaped matches — surviving validation: 20
